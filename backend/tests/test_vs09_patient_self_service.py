"""VS-09 — patient self-service discovery and booking (six acceptance criteria).

Runs against PostgreSQL ``amsdp_test`` with the real appointment application,
real patient tokens and the real staff booking path.  The patient booking and
the receptionist booking share the appointment write path, doctor row lock and
database seat claim, so the race test exercises the real mutual exclusion.
"""

import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import bcrypt
import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_schedule,
                                ensure_user, headers, load_app, purge_org)
from common.models import (Appointment, AuditEvent, DoctorBranch, Organization,
                           PatientAccount, SlotAllocation)
from common.patient_auth import mint_patient_token

ORG = "vs09-org"
ORG_B = "vs09-org-b"
BR = "vs09-br"
BR_B = "vs09-br-b"
DOC = "vs09-doc"
DOC_OTHER = "vs09-doc-b"
PAT_A1 = "vs09-pat-a1"
PAT_A2 = "vs09-pat-a2"
PAT_A3 = "vs09-pat-a3"
PAT_B1 = "vs09-pat-b1"
MOBILE_A1 = "01711111111"
MOBILE_A2 = "01722222222"
MOBILE_A3 = "01733333333"
MOBILE_B1 = "01744444444"
PASSWORD = "patientpass123"
DESK = "vs09_desk"
DATE = (date.today() + timedelta(days=30)).isoformat()


def _make_account(*, org_id, mobile, patient_id, verified=True,
                  status="active", linked=True) -> str:
    now = datetime.now(timezone.utc)
    row = PatientAccount(
        id=str(uuid.uuid4()), organization_id=org_id,
        identifier_kind="mobile", identifier_normalised=mobile,
        password_hash=bcrypt.hashpw(
            PASSWORD.encode(), bcrypt.gensalt()).decode(),
        contact_verified_at=now if verified else None,
        patient_id=patient_id if linked else None,
        patient_link_confirmed_at=now if linked else None,
        patient_link_source="staff_confirmed" if linked else None,
        status=status, token_version=1)
    with db_session() as s:
        s.add(row)
        s.commit()
    return row.id


def _token(account_id: str) -> dict:
    with db_session() as s:
        account = s.query(PatientAccount).filter(
            PatientAccount.id == account_id).first()
        tok = mint_patient_token(account)
    return {"Authorization": f"Bearer {tok}"}


def _set_flag(org_id: str, value: bool = True) -> None:
    with db_session() as s:
        org = s.query(Organization).filter(Organization.id == org_id).first()
        org.patient_self_service_enabled = value
        s.commit()


def _audit(org_id: str, action: str, target_id: str = None):
    with db_session() as s:
        q = s.query(AuditEvent).filter(
            AuditEvent.organization_id == org_id,
            AuditEvent.action == action)
        if target_id:
            q = q.filter(AuditEvent.target_id == target_id)
        return [dict(target_id=a.target_id, actor_id=a.actor_id,
                     actor_role=a.actor_role, after=a.after)
                for a in q.all()]


def _wait_for_audit(org_id: str, action: str, timeout=3.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rows = _audit(org_id, action)
        if rows:
            return rows
        time.sleep(0.05)
    return []


def _count_appointments(org_id: str) -> int:
    with db_session() as s:
        return s.query(Appointment).filter(
            Appointment.organization_id == org_id).count()


@pytest.fixture(scope="module", autouse=True)
def _world():
    for org in (ORG, ORG_B):
        purge_org(org)
        ensure_org(org)
    ensure_branch(BR, ORG)
    ensure_branch(BR_B, ORG_B)
    ensure_doctor(DOC, ORG, name="Dr. VS09 Published",
                  mobile="01790000001", speciality="Medicine")
    ensure_doctor(DOC_OTHER, ORG_B, name="Dr. VS09 Other",
                  mobile="01790000002", speciality="Surgery")
    ensure_user(DESK, "receptionist", ORG, BR)
    yield
    for org in (ORG, ORG_B):
        purge_org(org)


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("appointment"))


@pytest.fixture(autouse=True)
def _fresh(client):
    import appointment.self_booking as self_booking
    for org in (ORG, ORG_B):
        purge_org(org)
    ensure_branch(BR, ORG)
    ensure_branch(BR_B, ORG_B)
    ensure_patient(PAT_A1, ORG, name="VS09 Patient A1", mobile=MOBILE_A1)
    ensure_patient(PAT_A2, ORG, name="VS09 Patient A2", mobile=MOBILE_A2)
    ensure_patient(PAT_A3, ORG, name="VS09 Patient A3", mobile=MOBILE_A3)
    ensure_patient(PAT_B1, ORG_B, name="VS09 Patient B1", mobile=MOBILE_B1)
    with db_session() as s:
        s.add(DoctorBranch(id="vs09-db-a", doctor_id=DOC, branch_id=BR,
                           is_primary=True, status="active"))
        s.add(DoctorBranch(id="vs09-db-b", doctor_id=DOC_OTHER,
                           branch_id=BR_B, is_primary=True, status="active"))
        s.commit()
    ensure_schedule(DOC, ORG, BR, day_of_week=None, start="09:00", end="10:00",
                    duration=30, capacity=1)
    ensure_schedule(DOC_OTHER, ORG_B, BR_B, day_of_week=None, start="09:00",
                    end="10:00", duration=30, capacity=1)
    _set_flag(ORG, True)
    _set_flag(ORG_B, True)
    self_booking.reset_rate_limits()
    yield
    self_booking.reset_rate_limits()


def test_setting_off_refuses_every_patient_route_and_creates_nothing(client):
    acc = _make_account(org_id=ORG, mobile=MOBILE_A1, patient_id=PAT_A1)
    _set_flag(ORG, False)
    tok = _token(acc)
    for path in (
            "/api/v1/self/doctors",
            f"/api/v1/self/doctors/{DOC}/availability?date={DATE}",
            "/api/v1/self/appointments"):
        r = client.get(path, headers=tok)
        assert r.status_code == 403, (path, r.text)
        assert r.json()["detail"] == "SELF_SERVICE_DISABLED", (path, r.text)
    r = client.post("/api/v1/self/appointments", headers=tok, json={
        "doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
        "start_time": "09:00"})
    assert r.status_code == 403, r.text
    assert r.json()["detail"] == "SELF_SERVICE_DISABLED"
    assert _count_appointments(ORG) == 0
    denied = _wait_for_audit(ORG, "request.denied")
    assert any(row["actor_id"] == acc and row["actor_role"] == "patient"
               for row in denied)


def test_cross_tenant_and_cross_patient_never_leak(client):
    acc_a1 = _make_account(org_id=ORG, mobile=MOBILE_A1, patient_id=PAT_A1)
    acc_a2 = _make_account(org_id=ORG, mobile=MOBILE_A2, patient_id=PAT_A2)
    acc_b1 = _make_account(org_id=ORG_B, mobile=MOBILE_B1, patient_id=PAT_B1)
    a1 = _token(acc_a1)
    a2 = _token(acc_a2)
    b1 = _token(acc_b1)

    r = client.get("/api/v1/self/doctors", headers=a1)
    assert r.status_code == 200, r.text
    ids = {d["id"] for d in r.json()["items"]}
    assert DOC in ids and DOC_OTHER not in ids
    assert "01790000001" not in r.text  # doctor contact is not published
    assert MOBILE_A2 not in r.text and PAT_A2 not in r.text

    r = client.get(f"/api/v1/self/doctors/{DOC}/availability",
                   params={"date": DATE}, headers=a1)
    assert r.status_code == 200, r.text
    starts = [s["start_time"] for b in r.json()["branches"]
              for s in b["slots"]]
    assert "09:00" in starts and "09:30" in starts
    r = client.get(f"/api/v1/self/doctors/{DOC_OTHER}/availability",
                   params={"date": DATE}, headers=a1)
    assert r.status_code == 404, r.text
    r = client.get(f"/api/v1/self/doctors/{DOC}/availability",
                   params={"date": DATE, "branch_id": BR_B}, headers=a1)
    assert r.status_code == 404, r.text
    r = client.get("/api/v1/self/doctors", headers=b1)
    assert r.status_code == 200, r.text
    assert [d["id"] for d in r.json()["items"]] == [DOC_OTHER]

    # A1 books; a body-supplied patient_id must be ignored — the token wins.
    r = client.post("/api/v1/self/appointments", headers=a1, json={
        "doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
        "start_time": "09:00", "patient_id": PAT_A2})
    assert r.status_code == 201, r.text
    own_id = r.json()["id"]
    assert r.json()["booking_source"] == "online"
    with db_session() as s:
        row = s.query(Appointment).filter(Appointment.id == own_id).first()
        assert row.patient_id == PAT_A1
    r = client.post("/api/v1/self/appointments", headers=a2, json={
        "doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
        "start_time": "09:30"})
    assert r.status_code == 201, r.text
    other_id = r.json()["id"]

    r = client.get("/api/v1/self/appointments", headers=a1)
    assert r.status_code == 200, r.text
    assert [a["id"] for a in r.json()["items"]] == [own_id]
    assert other_id not in r.text
    r = client.get(f"/api/v1/self/appointments/{other_id}", headers=a1)
    assert r.status_code == 404, r.text
    assert PAT_A2 not in r.text and MOBILE_A2 not in r.text
    r = client.get(f"/api/v1/self/appointments/{own_id}", headers=b1)
    assert r.status_code == 404, r.text
    assert PAT_A1 not in r.text and MOBILE_A1 not in r.text
    r = client.post("/api/v1/self/appointments", headers=b1, json={
        "doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
        "start_time": "10:00"})
    assert r.status_code == 404, r.text
    assert _count_appointments(ORG) == 2
    assert _count_appointments(ORG_B) == 0


def test_patient_and_receptionist_race_has_one_winner(client):
    acc = _make_account(org_id=ORG, mobile=MOBILE_A1, patient_id=PAT_A1)
    tok = _token(acc)
    patient_body = {
        "doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
        "start_time": "09:00"}
    staff_body = {
        "patient_id": PAT_A2, "doctor_id": DOC, "branch_id": BR,
        "appointment_date": DATE, "start_time": "09:00"}

    def call_patient():
        return client.post("/api/v1/self/appointments", headers=tok,
                           json=patient_body)

    def call_receptionist():
        return client.post("/api/v1/appointments", headers=headers(DESK),
                           json=staff_body)

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda fn: fn(),
                                  [call_patient, call_receptionist]))
    codes = sorted(r.status_code for r in responses)
    assert codes == [201, 422], [(r.status_code, r.text) for r in responses]
    refused = next(r for r in responses if r.status_code == 422)
    assert "slot_full" in refused.text, refused.text
    assert _count_appointments(ORG) == 1
    with db_session() as s:
        seats = s.query(SlotAllocation).filter(
            SlotAllocation.doctor_id == DOC).count()
    assert seats == 1



def test_unverified_patient_cannot_reach_the_booking_action(client):
    acc = _make_account(
        org_id=ORG, mobile=MOBILE_A3, patient_id=PAT_A3, verified=False,
        status="pending_verification", linked=False)
    tok = _token(acc)
    for method, path, body in (
            ("get", "/api/v1/self/doctors", None),
            ("get", f"/api/v1/self/doctors/{DOC}/availability?date={DATE}", None),
            ("post", "/api/v1/self/appointments", {
                "doctor_id": DOC, "branch_id": BR,
                "appointment_date": DATE, "start_time": "09:00"})):
        r = (client.get(path, headers=tok) if method == "get"
             else client.post(path, headers=tok, json=body))
        assert r.status_code == 403, (path, r.text)
        assert r.json()["detail"] == "account is not active", r.text
    assert _count_appointments(ORG) == 0


def test_cancelling_frees_the_slot_exactly_once_and_rebooking_works(client):
    acc_a1 = _make_account(org_id=ORG, mobile=MOBILE_A1, patient_id=PAT_A1)
    acc_a2 = _make_account(org_id=ORG, mobile=MOBILE_A2, patient_id=PAT_A2)
    a1, a2 = _token(acc_a1), _token(acc_a2)
    body = {"doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
            "start_time": "09:00"}
    r = client.post("/api/v1/self/appointments", headers=a1, json=body)
    assert r.status_code == 201, r.text
    appt_id = r.json()["id"]

    def available_starts(token):
        r = client.get(f"/api/v1/self/doctors/{DOC}/availability",
                       params={"date": DATE}, headers=token)
        assert r.status_code == 200, r.text
        return [s["start_time"] for b in r.json()["branches"]
                for s in b["slots"]]

    assert "09:00" not in available_starts(a1)
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 1

    r = client.post(f"/api/v1/self/appointments/{appt_id}/cancel",
                    headers=a1, json={"reason": "patient requested"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "CANCELLED"
    assert r.json()["cancellable"] is False
    assert "09:00" in available_starts(a1)
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 0
        row = s.query(Appointment).filter(Appointment.id == appt_id).first()
        assert row.status == "CANCELLED"
    changes = _audit(ORG, "appointment.status_change", appt_id)
    assert len(changes) == 1 and changes[0]["actor_role"] == "patient"

    # Re-running the cancellation is a no-op: no second release, no new row.
    r = client.post(f"/api/v1/self/appointments/{appt_id}/cancel",
                    headers=a1, json={"reason": "patient requested"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "CANCELLED"
    assert len(_audit(ORG, "appointment.status_change", appt_id)) == 1
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 0

    # The freed seat is really bookable again by the next patient.
    r = client.post("/api/v1/self/appointments", headers=a2, json=body)
    assert r.status_code == 201, r.text
    assert _count_appointments(ORG) == 2


def test_discovery_and_booking_endpoints_are_rate_limited(client, monkeypatch):
    import appointment.self_booking as self_booking
    acc = _make_account(org_id=ORG, mobile=MOBILE_A1, patient_id=PAT_A1)
    tok = _token(acc)
    monkeypatch.setattr(self_booking, "DISCOVERY_LIMIT", 2)
    self_booking.reset_rate_limits()
    codes = [client.get("/api/v1/self/doctors", headers=tok).status_code
             for _ in range(3)]
    assert codes == [200, 200, 429], codes
    r = client.get("/api/v1/self/doctors", headers=tok)
    assert r.status_code == 429
    assert r.headers.get("Retry-After")

    monkeypatch.setattr(self_booking, "BOOKING_LIMIT", 1)
    self_booking.reset_rate_limits()
    body = {"doctor_id": DOC, "branch_id": BR, "appointment_date": DATE,
            "start_time": "09:00"}
    r = client.post("/api/v1/self/appointments", headers=tok, json=body)
    assert r.status_code == 201, r.text
    r = client.post("/api/v1/self/appointments", headers=tok, json={**body,
                    "start_time": "09:30"})
    assert r.status_code == 429, r.text

