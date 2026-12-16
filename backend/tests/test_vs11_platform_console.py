"""VS-11 — tenant administration, platform administration and operational reporting.

Evidence for the slice's six acceptance criteria against PostgreSQL
``amsdp_test``, with the real organization, doctor, patient, queuing and
appointment apps and real JWTs:

1. each listed tenant toggle changes observable server behaviour;
2. a tenant role cannot reach any platform-console route: 404, audited;
3. a platform administrator without a grant cannot read tenant business
   records: 404, audited;
4. a support grant expires and cannot be renewed silently; entry and exit are
   audited in both trails;
5. report figures equal independently counted database rows;
6. a Branch Admin's figures cover only their branch.
"""

import time
import uuid
from datetime import date, datetime, timedelta, timezone

import bcrypt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, text

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, purge_org)
from common.models import (Appointment, AuditEvent, Branch, Doctor,
                           DoctorBranch, Organization, Patient, PatientAccount,
                           PlatformAuditEvent, PlatformSupportGrant,
                           QueueEntry, StaffDoctorAssignment, StaffUser)

ORG = "vs11-org"
ORG_B = "vs11-org-b"
BR = "vs11-br"
BR2 = "vs11-br2"
BR_B = "vs11-br-b"
DOC = "vs11-doc"
DOC2 = "vs11-doc2"
DOC_B = "vs11-doc-b"
PAT = "vs11-pat"
PAT_B = "vs11-pat-b"
ADMIN = "vs11_admin"
ADMIN_B = "vs11_admin_b"
BRANCH_ADMIN = "vs11_branch_admin"
RECP = "vs11_recp"
DOCTOR_USER = "vs11_doctor"
PLATFORM = "vs11_platform"
MOBILE = "01711223344"
PASSWORD = "vs11pass123"
DAY = date(2029, 5, 15)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _assign(username: str, doctor_id: str) -> None:
    """An active doctor assignment — what makes ``auth.doctor_scope()`` real."""
    with db_session() as s:
        user_id = s.execute(
            text("select id from staff_users where username = :u"),
            {"u": username}).scalar()
        s.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.staff_user_id == user_id).delete(
            synchronize_session=False)
        s.add(StaffDoctorAssignment(
            id=f"vs11-assign-{username}", staff_user_id=user_id,
            doctor_id=doctor_id, organization_id=ORG, status="active"))
        s.commit()


def _associate(doctor_id: str, branch_id: str) -> None:
    """A doctor's active branch association (the directory's branch membership)."""
    with db_session() as s:
        row = s.query(DoctorBranch).filter(
            DoctorBranch.doctor_id == doctor_id,
            DoctorBranch.branch_id == branch_id).first()
        if row is None:
            s.add(DoctorBranch(id=f"vs11-db-{doctor_id}-{branch_id}",
                               doctor_id=doctor_id, branch_id=branch_id,
                               status="active"))
        else:
            row.status = "active"
        s.commit()


def _set_patient_flag(org_id: str, value: bool) -> None:
    with db_session() as s:
        org = s.query(Organization).filter(Organization.id == org_id).first()
        org.patient_self_service_enabled = value
        s.commit()


def _make_account(*, org_id: str, mobile: str, patient_id: str) -> str:
    now = datetime.now(timezone.utc)
    row = PatientAccount(
        id=str(uuid.uuid4()), organization_id=org_id,
        identifier_kind="mobile", identifier_normalised=mobile,
        password_hash=bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode(),
        contact_verified_at=now, patient_id=patient_id,
        patient_link_confirmed_at=now, patient_link_source="staff_confirmed",
        status="active", token_version=1)
    with db_session() as s:
        s.add(row)
        s.commit()
    return row.id


def _audit_rows(org_id: str, action: str):
    with db_session() as s:
        return [dict(actor_id=a.actor_id, actor_role=a.actor_role,
                     target_id=a.target_id, after=a.after or {},
                     before=a.before or {})
                for a in s.query(AuditEvent).filter(
                    AuditEvent.organization_id == org_id,
                    AuditEvent.action == action).all()]


def _platform_audit_rows(action: str, target_id: str | None = None):
    with db_session() as s:
        q = s.query(PlatformAuditEvent).filter(
            PlatformAuditEvent.action == action)
        if target_id:
            q = q.filter(PlatformAuditEvent.target_id == target_id)
        return [dict(target_id=r.target_id, actor_id=r.actor_id,
                     actor_role=r.actor_role, after=r.after or {})
                for r in q.all()]


def _wait_for(predicate, timeout: float = 3.0):
    deadline = time.time() + timeout
    value = predicate()
    while not value and time.time() < deadline:
        time.sleep(0.05)
        value = predicate()
    return value


def _request_grant(client, *, org_id: str = ORG, minutes: int = 15,
                   purpose: str = "verify support entry"):
    return client.post(
        "/api/v1/platform/support-grants", headers=headers(PLATFORM),
        json={"organization_id": org_id, "module": "tenant_summary",
              "purpose": purpose, "minutes": minutes})


def _independent_counts(org_id: str) -> dict:
    with db_session() as s:
        def count(model):
            return int(s.query(func.count(model.id)).filter(
                model.organization_id == org_id).scalar() or 0)
        return {"branches": count(Branch), "staff": count(StaffUser),
                "doctors": count(Doctor), "patients": count(Patient),
                "appointments": count(Appointment),
                "queue_entries": count(QueueEntry)}


def _appointment(appt_id: str, *, branch: str, status: str,
                 day: date = DAY) -> None:
    with db_session() as s:
        s.add(Appointment(id=appt_id, organization_id=ORG, branch_id=branch,
                          patient_id=PAT, doctor_id=DOC,
                          appointment_date=day, status=status,
                          booking_source="reception",
                          appointment_type="scheduled"))
        s.commit()


def _queue_entry(entry_id: str, *, branch: str = BR, position: int = 1,
                 token: str = "V1", status: str = "waiting",
                 day: date = DAY) -> None:
    created = datetime(2029, 5, 15, 9, 0, tzinfo=timezone.utc)
    with db_session() as s:
        s.add(QueueEntry(id=entry_id, organization_id=ORG, branch_id=branch,
                         doctor_id=DOC, date=day, position=position,
                         token=token, patient_id=PAT, status=status,
                         entry_source="appointment", status_history=[],
                         created_at=created))
        s.commit()



# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def clients():
    class Services:
        organization = TestClient(load_app("organization"))
        doctor = TestClient(load_app("doctor"))
        patient = TestClient(load_app("patient"))
        queue = TestClient(load_app("queuing"))
        appointment = TestClient(load_app("appointment"))
    return Services()


@pytest.fixture(autouse=True)
def _world(clients):
    for org in (ORG, ORG_B):
        purge_org(org)
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(BR, ORG)
    ensure_branch(BR2, ORG)
    ensure_branch(BR_B, ORG_B)
    ensure_doctor(DOC, ORG, name="Dr. VS11 Self", mobile="01790000001")
    ensure_doctor(DOC2, ORG, name="Dr. VS11 Colleague", mobile="01790000002")
    ensure_doctor(DOC_B, ORG_B, name="Dr. VS11 Other", mobile="01790000003")
    ensure_patient(PAT, ORG, name="VS11 Patient", mobile="01791111111")
    ensure_patient(PAT_B, ORG_B, name="VS11 Other Patient", mobile="01791111112")
    ensure_user(ADMIN, "org_admin", ORG, None)
    ensure_user(ADMIN_B, "org_admin", ORG_B, None)
    ensure_user(BRANCH_ADMIN, "branch_admin", ORG, BR)
    ensure_user(RECP, "receptionist", ORG, BR)
    ensure_user(DOCTOR_USER, "doctor", ORG, BR)
    # The platform administrator holds ``platform.admin`` through the
    # ``super_admin`` role (Q-1: capabilities, never the role string).
    ensure_user(PLATFORM, "super_admin", ORG, None)
    _associate(DOC, BR)
    _associate(DOC2, BR)
    _assign(DOCTOR_USER, DOC)
    with db_session() as s:
        for org_id in (ORG, ORG_B):
            org = s.query(Organization).filter(
                Organization.id == org_id).first()
            org.config = {}
            org.patient_self_service_enabled = False
        s.commit()
    yield
    for org in (ORG, ORG_B):
        purge_org(org)


# ---------------------------------------------------------------------------
# 1. Every listed toggle changes observable server behaviour
# ---------------------------------------------------------------------------

def test_settings_summary_lists_the_toggles_with_plain_language_effects(clients):
    r = clients.organization.get(f"/api/v1/orgs/{ORG}/settings-summary",
                                 headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    body = r.json()
    by_key = {t["key"]: t for t in body["toggles"]}
    assert set(by_key) == {"patient_accounts", "doctor_directory_visibility",
                           "doctor_queue_calling", "reception"}
    assert {t["introduced_by"] for t in body["toggles"]} == {
        "VS-02", "VS-05", "VS-06", "VS-08"}
    for toggle in body["toggles"]:
        assert isinstance(toggle["enabled"], bool)
        for lang in ("en", "bn"):
            assert toggle["label"][lang].strip()
            assert toggle["effect"][lang].strip()
        assert toggle["setting_endpoint"].startswith(f"/api/v1/orgs/{ORG}/")
    # The defaults of a fresh organisation, read through the same readers the
    # enforcement uses.
    assert by_key["patient_accounts"]["enabled"] is False
    assert by_key["doctor_directory_visibility"]["value"]["visibility"] == \
        "own_profile_only"
    assert by_key["doctor_queue_calling"]["enabled"] is False
    assert by_key["reception"]["enabled"] is True


def test_settings_summary_is_tenant_plane_only(clients):
    # Another tenant's administrator and the platform administrator are both
    # refused non-disclosingly; the platform must use the consented path.
    for who in (ADMIN_B, PLATFORM):
        r = clients.organization.get(f"/api/v1/orgs/{ORG}/settings-summary",
                                     headers=headers(who))
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "organization not found"}



def test_patient_accounts_toggle_changes_self_service_login_behaviour(clients):
    _make_account(org_id=ORG, mobile=MOBILE, patient_id=PAT)
    body = {"organization_id": ORG, "mobile": MOBILE, "password": PASSWORD}
    off = clients.patient.post("/api/v1/self/login", json=body)
    assert off.status_code == 403, off.text
    assert off.json()["detail"] == "SELF_SERVICE_DISABLED"

    _set_patient_flag(ORG, True)
    on = clients.patient.post("/api/v1/self/login", json=body)
    # Setting on: the credential step passes; the absent SMS channel then
    # fails closed (VS-08's POB-27 rule), which is the observable difference.
    assert on.status_code == 503, on.text
    assert on.json()["detail"] == "CHANNEL_NOT_CONFIGURED"

    # The setting endpoint turns it off again and the summary follows.  The
    # route is mounted on the patient service, which owns patient accounts.
    put = clients.patient.put(
        f"/api/v1/orgs/{ORG}/patient-accounts-config",
        headers=headers(ADMIN), json={"enabled": False})
    assert put.status_code == 200, put.text
    assert put.json()["patient_self_service"]["enabled"] is False
    summary = clients.organization.get(
        f"/api/v1/orgs/{ORG}/settings-summary", headers=headers(ADMIN)).json()
    entry = next(t for t in summary["toggles"]
                 if t["key"] == "patient_accounts")
    assert entry["enabled"] is False
    assert clients.patient.post("/api/v1/self/login",
                                json=body).status_code == 403


def test_doctor_directory_toggle_changes_doctor_read_behaviour(clients):
    # own_profile_only (the default): a colleague id is a non-disclosing 404.
    r = clients.doctor.get(f"/api/v1/doctors/{DOC2}",
                           headers=headers(DOCTOR_USER))
    assert r.status_code == 404, r.text

    put = clients.organization.put(
        f"/api/v1/orgs/{ORG}/doctor-directory-config",
        headers=headers(ADMIN),
        json={"visibility": "branch_directory_read_only"})
    assert put.status_code == 200, put.text

    r = clients.doctor.get(f"/api/v1/doctors/{DOC2}",
                           headers=headers(DOCTOR_USER))
    assert r.status_code == 200, r.text
    assert r.json()["id"] == DOC2
    assert r.json()["mobile_visible"] is False, r.json()
    assert r.json()["mobile"] == "", r.json()

    summary = clients.organization.get(
        f"/api/v1/orgs/{ORG}/settings-summary", headers=headers(ADMIN)).json()
    entry = next(t for t in summary["toggles"]
                 if t["key"] == "doctor_directory_visibility")
    assert entry["enabled"] is True
    assert entry["value"]["visibility"] == "branch_directory_read_only"

    put = clients.organization.put(
        f"/api/v1/orgs/{ORG}/doctor-directory-config",
        headers=headers(ADMIN), json={"visibility": "own_profile_only"})
    assert put.status_code == 200, put.text
    assert clients.doctor.get(f"/api/v1/doctors/{DOC2}",
                              headers=headers(DOCTOR_USER)).status_code == 404


def test_doctor_queue_calling_toggle_changes_who_may_call_forward(clients):
    _queue_entry("vs11-q1", position=1, token="V1")
    # Off (the default): a doctor does not hold queue.manage.
    r = clients.queue.patch("/api/v1/queue/vs11-q1",
                            headers=headers(DOCTOR_USER),
                            json={"action": "call"})
    assert r.status_code == 403, r.text

    put = clients.organization.put(
        f"/api/v1/orgs/{ORG}/queue-calling-config",
        headers=headers(ADMIN), json={"doctor_queue_calling_enabled": True})
    assert put.status_code == 200, put.text

    r = clients.queue.patch("/api/v1/queue/vs11-q1",
                            headers=headers(DOCTOR_USER),
                            json={"action": "call"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "called", r.json()

    summary = clients.organization.get(
        f"/api/v1/orgs/{ORG}/settings-summary", headers=headers(ADMIN)).json()
    entry = next(t for t in summary["toggles"]
                 if t["key"] == "doctor_queue_calling")
    assert entry["enabled"] is True


def test_reception_toggle_changes_receptionist_access(clients):
    ok = clients.patient.get("/api/v1/patients", headers=headers(RECP))
    assert ok.status_code == 200, ok.text

    put = clients.organization.put(
        f"/api/v1/orgs/{ORG}/reception-config",
        headers=headers(ADMIN), json={"enabled": False})
    assert put.status_code == 200, put.text
    assert put.json()["reception"]["enabled"] is False

    denied = clients.patient.get("/api/v1/patients", headers=headers(RECP))
    assert denied.status_code == 403, denied.text

    summary = clients.organization.get(
        f"/api/v1/orgs/{ORG}/settings-summary", headers=headers(ADMIN)).json()
    entry = next(t for t in summary["toggles"] if t["key"] == "reception")
    assert entry["enabled"] is False



# ---------------------------------------------------------------------------
# 2. A tenant role cannot reach any platform-console route: 404, audited
# ---------------------------------------------------------------------------

def test_tenant_role_gets_404_on_every_platform_console_route_and_is_audited(
        clients):
    tenant = headers(ADMIN)
    calls = [
        clients.organization.get("/api/v1/platform/organizations",
                                 headers=tenant),
        clients.organization.get("/api/v1/platform/health", headers=tenant),
        clients.organization.get("/api/v1/platform/support-grants",
                                 headers=tenant),
        clients.organization.post(
            "/api/v1/platform/support-grants", headers=tenant,
            json={"organization_id": ORG, "module": "tenant_summary",
                  "purpose": "tenant probe", "minutes": 5}),
        clients.organization.get(
            f"/api/v1/platform/organizations/{ORG}/business-summary",
            headers=tenant),
    ]
    for response in calls:
        assert response.status_code == 404, response.text
        assert response.json() == {"detail": "not found"}, response.json()

    # The audit trail is append-only and survives the fixture's purge, so the
    # assertion is presence-based and names the caller it expects.
    rows = _wait_for(lambda: [
        row for row in _audit_rows(ORG, "request.denied")
        if str(row["target_id"]).startswith(
            ("GET /api/v1/platform", "POST /api/v1/platform"))
        and row["after"].get("status") == 404
        and row["actor_role"] == "org_admin"])
    assert len(rows) >= len(calls), "every refused platform probe must be audited"


# ---------------------------------------------------------------------------
# 3. A platform administrator without a grant cannot read business records
# ---------------------------------------------------------------------------

def test_platform_admin_without_a_grant_cannot_read_tenant_business_records(
        clients):
    platform = headers(PLATFORM)
    r = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers=platform)
    assert r.status_code == 404, r.text
    assert r.json() == {"detail": "not found"}
    denied = _audit_rows(ORG, "platform.support.denied")
    assert any(row["after"].get("reason") == "support_grant_required"
               and row["actor_role"] == "super_admin" for row in denied)
    assert _platform_audit_rows("platform.support.denied",
                                target_id=ORG), \
        "the platform trail must record the refused attempt too"

    # A fabricated grant id is refused the same non-disclosing way.
    r = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers={**platform, "X-AMSDP-Support-Access": str(uuid.uuid4())})
    assert r.status_code == 404, r.text
    assert r.json() == {"detail": "not found"}

    # An unknown organisation is a 404, never a 500 from an audit foreign key.
    r = clients.organization.get(
        "/api/v1/platform/organizations/no-such-org/business-summary",
        headers=platform)
    assert r.status_code == 404, r.text



# ---------------------------------------------------------------------------
# 4. Support grants: tenant consent, bounded time, audited entry and exit
# ---------------------------------------------------------------------------

def test_support_grant_is_consented_bounded_audited_and_reads_recorded_counts(
        clients):
    platform = headers(PLATFORM)
    # The duration is bounded at request time.
    assert _request_grant(clients.organization, minutes=61).status_code == 422
    assert _request_grant(clients.organization, minutes=0).status_code == 422

    created = _request_grant(clients.organization, minutes=15)
    assert created.status_code == 201, created.text
    grant = created.json()
    assert grant["status"] == "pending_consent"
    assert grant["expires_at"] == ""
    gid = grant["id"]

    listing = clients.organization.get(
        f"/api/v1/orgs/{ORG}/support-grants", headers=headers(ADMIN))
    assert listing.status_code == 200, listing.text
    assert [g["id"] for g in listing.json()["items"]] == [gid]

    # Neither the platform nor another tenant may consent for this tenant.
    for who in (PLATFORM, ADMIN_B):
        refused = clients.organization.post(
            f"/api/v1/orgs/{ORG}/support-grants/{gid}/consent",
            headers=headers(who))
        assert refused.status_code == 404, refused.text

    # A pending grant reads nothing: it is consent, not the request, that opens
    # the door.
    pending_read = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers={**platform, "X-AMSDP-Support-Access": gid})
    assert pending_read.status_code == 404, pending_read.text
    assert any(row["after"].get("reason") == "grant_pending_consent"
               for row in _audit_rows(ORG, "platform.support.denied"))

    # Entry: the tenant administrator consents and the grant is time-boxed.
    consented = clients.organization.post(
        f"/api/v1/orgs/{ORG}/support-grants/{gid}/consent",
        headers=headers(ADMIN))
    assert consented.status_code == 200, consented.text
    active = consented.json()
    assert active["status"] == "active"
    assert active["consented_by"]
    expires = datetime.fromisoformat(active["expires_at"])
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    remaining = (expires - datetime.now(timezone.utc)).total_seconds()
    assert 0 < remaining <= 15 * 60 + 120, remaining

    assert any(row["target_id"] == gid
               for row in _audit_rows(ORG, "platform.support.requested"))
    granted = _audit_rows(ORG, "platform.support.granted")
    assert any(row["target_id"] == gid for row in granted)
    assert _platform_audit_rows("platform.support.granted", target_id=gid)

    # Entry in use: the counts equal independently counted database rows.
    summary = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers={**platform, "X-AMSDP-Support-Access": gid})
    assert summary.status_code == 200, summary.text
    body = summary.json()
    assert body["grant_id"] == gid
    assert body["counts"] == _independent_counts(ORG)
    assert any(row["target_id"] == gid
               for row in _audit_rows(ORG, "platform.support.used"))

    # Exit by the tenant: the grant stops working and the revocation is audited.
    revoked = clients.organization.post(
        f"/api/v1/orgs/{ORG}/support-grants/{gid}/revoke",
        headers=headers(ADMIN))
    assert revoked.status_code == 200, revoked.text
    assert revoked.json()["status"] == "revoked"
    after = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers={**platform, "X-AMSDP-Support-Access": gid})
    assert after.status_code == 404, after.text
    assert any(row["target_id"] == gid
               for row in _audit_rows(ORG, "platform.support.revoked"))
    assert _platform_audit_rows("platform.support.revoked", target_id=gid)



def test_grant_expires_cannot_be_renewed_silently_and_exit_is_audited(clients):
    platform = headers(PLATFORM)
    gid = _request_grant(clients.organization).json()["id"]
    consented = clients.organization.post(
        f"/api/v1/orgs/{ORG}/support-grants/{gid}/consent",
        headers=headers(ADMIN))
    assert consented.status_code == 200, consented.text

    # Arrange the passage of time directly rather than sleeping.
    with db_session() as s:
        grant = s.query(PlatformSupportGrant).filter(
            PlatformSupportGrant.id == gid).first()
        grant.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        s.commit()

    # Any grant read sweeps the expiry and writes the exit event.
    listing = clients.organization.get(
        f"/api/v1/orgs/{ORG}/support-grants", headers=headers(ADMIN))
    row = next(g for g in listing.json()["items"] if g["id"] == gid)
    assert row["status"] == "expired"
    expired = [row for row in _audit_rows(ORG, "platform.support.expired")
               if row["target_id"] == gid]
    assert expired and expired[-1]["actor_role"] == "system"
    assert _platform_audit_rows("platform.support.expired", target_id=gid)

    # The expired grant reads nothing.
    denied = clients.organization.get(
        f"/api/v1/platform/organizations/{ORG}/business-summary",
        headers={**platform, "X-AMSDP-Support-Access": gid})
    assert denied.status_code == 404, denied.text
    assert any(row["after"].get("reason") == "grant_expired"
               for row in _audit_rows(ORG, "platform.support.denied"))

    # It cannot be renewed in place: consent on the expired row is refused.
    retry = clients.organization.post(
        f"/api/v1/orgs/{ORG}/support-grants/{gid}/consent",
        headers=headers(ADMIN))
    assert retry.status_code == 409, retry.text
    assert retry.json()["detail"] == "GRANT_NOT_PENDING"

    # A new entry needs a new request, a new identity and a fresh consent.
    fresh = _request_grant(clients.organization)
    assert fresh.status_code == 201, fresh.text
    assert fresh.json()["id"] != gid
    assert fresh.json()["status"] == "pending_consent"



# ---------------------------------------------------------------------------
# 5 & 6. Report figures reconcile with counted rows; Branch Admin confined
# ---------------------------------------------------------------------------

def test_report_figures_equal_counted_rows_and_branch_admin_is_scoped(clients):
    _appointment("vs11-a1", branch=BR, status="BOOKED")
    _appointment("vs11-a2", branch=BR, status="COMPLETED")
    _appointment("vs11-a3", branch=BR2, status="BOOKED")
    _queue_entry("vs11-rq1", branch=BR, position=1, token="R1")
    _queue_entry("vs11-rq2", branch=BR2, position=2, token="R2")

    admin = clients.appointment.get(
        f"/api/v1/reports/operational?date={DAY.isoformat()}",
        headers=headers(ADMIN))
    assert admin.status_code == 200, admin.text
    body = admin.json()
    with db_session() as s:
        db_rows = s.query(Appointment.status, func.count(Appointment.id)).filter(
            Appointment.organization_id == ORG,
            Appointment.appointment_date == DAY).group_by(
            Appointment.status).all()
        db_status = {status: int(n) for status, n in db_rows}
        db_total = sum(db_status.values())
        db_branch = int(s.query(func.count(Appointment.id)).filter(
            Appointment.organization_id == ORG,
            Appointment.branch_id == BR,
            Appointment.appointment_date == DAY).scalar() or 0)
        db_queue_total = int(s.query(func.count(QueueEntry.id)).filter(
            QueueEntry.organization_id == ORG,
            QueueEntry.date == DAY).scalar() or 0)
        db_queue_branch = int(s.query(func.count(QueueEntry.id)).filter(
            QueueEntry.organization_id == ORG,
            QueueEntry.branch_id == BR,
            QueueEntry.date == DAY).scalar() or 0)

    assert body["appointments"]["total"] == db_total == 3
    for status, count in db_status.items():
        assert body["status_counts"].get(status, 0) == count, (
            status, body["status_counts"])
    assert sum(body["status_counts"].values()) == db_total
    assert body["queue_activity"]["entries"] == db_queue_total == 2

    scoped = clients.appointment.get(
        f"/api/v1/reports/operational?date={DAY.isoformat()}",
        headers=headers(BRANCH_ADMIN))
    assert scoped.status_code == 200, scoped.text
    branch_body = scoped.json()
    assert branch_body["branch_id"] == BR
    assert branch_body["appointments"]["total"] == db_branch == 2
    assert branch_body["appointments"]["by_branch"] == [
        {"branch_id": BR, "count": 2}]
    assert branch_body["queue_activity"]["entries"] == db_queue_branch == 1

