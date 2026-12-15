"""VS-08 — patient registration, the configurable patient-account setting,
the patient principal and the privacy boundary.

Conventions follow ``tests/test_vs07_availability_holds.py``: real apps through
``load_app``, real JWTs, PostgreSQL ``amsdp_test``, every test organisation
purged before and after.
"""

import time
import uuid
from datetime import date, datetime, timezone

import bcrypt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, purge_org)
from common.models import (Appointment, AuditEvent, Organization, Patient,
                           PatientAccount)
from common.patient_auth import mint_patient_token

ORG = "vs08-org"
ORG_B = "vs08-org-b"
ORG_NO_BRANCH = "vs08-org-nobranch"
BR = "vs08-br"
BR_B = "vs08-br-b"
ADMIN = "vs08_admin"
ADMIN_B = "vs08_admin_b"
ADMIN_NO_BRANCH = "vs08_admin_nb"
PASSWORD = "patientpass123"
MOBILE_A1 = "01711111111"
MOBILE_A2 = "01722222222"
MOBILE_B1 = "01733333333"


def _make_account(*, org_id, mobile, patient_id=None, status="pending_verification",
                  verified=False, linked=False, password=PASSWORD,
                  token_version=1) -> str:
    now = datetime.now(timezone.utc)
    row = PatientAccount(
        id=str(uuid.uuid4()), organization_id=org_id,
        identifier_kind="mobile", identifier_normalised=mobile,
        password_hash=bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode(),
        contact_verified_at=now if verified else None,
        patient_id=patient_id if linked else None,
        patient_link_confirmed_at=now if linked else None,
        patient_link_source="staff_confirmed" if linked else None,
        status=status, token_version=token_version,
    )
    with db_session() as s:
        s.add(row)
        s.commit()
    return row.id


def _set_flag(org_id: str, value: bool) -> None:
    with db_session() as s:
        org = s.query(Organization).filter(Organization.id == org_id).first()
        org.patient_self_service_enabled = value
        s.commit()


def _patient_token(account_id: str) -> dict:
    with db_session() as s:
        account = s.query(PatientAccount).filter(
            PatientAccount.id == account_id).first()
        token = mint_patient_token(account)
    return {"Authorization": f"Bearer {token}"}


def _audit_rows(org_id: str, action: str):
    with db_session() as s:
        return [dict(after=a.after, actor_id=a.actor_id, actor_role=a.actor_role,
                     target_id=a.target_id)
                for a in s.query(AuditEvent).filter(
                    AuditEvent.organization_id == org_id,
                    AuditEvent.action == action).all()]


def _wait_for_audit(org_id: str, action: str, timeout=3.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rows = _audit_rows(org_id, action)
        if rows:
            return rows
        time.sleep(0.05)
    return []


@pytest.fixture(scope="module", autouse=True)
def _world():
    for org in (ORG, ORG_B, ORG_NO_BRANCH):
        purge_org(org)
        ensure_org(org)
    yield
    for org in (ORG, ORG_B, ORG_NO_BRANCH):
        purge_org(org)


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("patient"))


@pytest.fixture(autouse=True)
def _reset_setting():
    for org in (ORG, ORG_B, ORG_NO_BRANCH):
        purge_org(org)
    ensure_branch(BR, ORG)
    ensure_branch(BR_B, ORG_B)
    ensure_doctor("vs08-doc", ORG, mobile="01799999999")
    ensure_patient("vs08-pat-a1", ORG, name="Patient A1", mobile=MOBILE_A1)
    ensure_patient("vs08-pat-a2", ORG, name="Patient A2", mobile=MOBILE_A2)
    ensure_patient("vs08-pat-b1", ORG_B, name="Patient B1", mobile=MOBILE_B1)
    ensure_user(ADMIN, "org_admin", ORG, None)
    ensure_user(ADMIN_B, "org_admin", ORG_B, None)
    ensure_user(ADMIN_NO_BRANCH, "org_admin", ORG_NO_BRANCH, None)
    _set_flag(ORG, False)
    _set_flag(ORG_B, False)
    _set_flag(ORG_NO_BRANCH, False)
    yield


def test_setting_defaults_off_and_enabling_requires_branch_and_sms(client):
    r = client.get(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    assert r.json()["patient_self_service"]["enabled"] is False
    # Foreign tenant is non-disclosing 404, not 403.
    r = client.get(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   headers=headers(ADMIN_B))
    assert r.status_code == 404, r.text
    # No branch -> refused, with an audited reason.
    r = client.put(f"/api/v1/orgs/{ORG_NO_BRANCH}/patient-accounts-config",
                   json={"enabled": True}, headers=headers(ADMIN_NO_BRANCH))
    assert r.status_code == 409, r.text
    refusals = _audit_rows(ORG_NO_BRANCH,
                           "organization.patient_self_service.enable_refused")
    assert any(row["after"]["reason"] == "branch_required" for row in refusals)
    # Branch present, SMS provider absent (today's real state) -> refused.
    r = client.put(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   json={"enabled": True}, headers=headers(ADMIN))
    assert r.status_code == 409, r.text
    assert "SMS" in r.json()["detail"]
    refusals = _audit_rows(ORG,
                           "organization.patient_self_service.enable_refused")
    assert any(row["after"]["reason"] == "sms_channel_not_configured"
               for row in refusals)
    assert client.get(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                      headers=headers(ADMIN)).json()[
        "patient_self_service"]["enabled"] is False


def test_setting_off_login_fails_closed_and_is_audited(client):
    _set_flag(ORG, False)
    account = _make_account(org_id=ORG, mobile=MOBILE_A1,
                            patient_id="vs08-pat-a1", status="active",
                            verified=True, linked=True)
    body = {"organization_id": ORG, "mobile": MOBILE_A1,
            "password": PASSWORD}
    r = client.post("/api/v1/self/login", json=body)
    assert r.status_code == 403, r.text
    assert r.json()["detail"] == "SELF_SERVICE_DISABLED"
    denied = _audit_rows(ORG, "patient.login.denied")
    assert any(row["target_id"] == account
               and row["after"]["reason"] == "self_service_disabled"
               for row in denied)
    # Unknown number and wrong password are the same generic refusal.
    r = client.post("/api/v1/self/login", json={
        "organization_id": ORG, "mobile": "01744444444",
        "password": PASSWORD})
    assert r.status_code == 401 and r.json()["detail"] == "invalid credentials"
    r = client.post("/api/v1/self/login", json={
        "organization_id": ORG, "mobile": MOBILE_A1, "password": "wrong"})
    assert r.status_code == 401 and r.json()["detail"] == "invalid credentials"
    # Setting on: the credential step passes, then POB-27's SMS OTP channel is
    # absent, so login fails closed with 503 and mints nothing.
    _set_flag(ORG, True)
    r = client.post("/api/v1/self/login", json=body)
    assert r.status_code == 503, r.text
    assert r.json()["detail"] == "CHANNEL_NOT_CONFIGURED"
    assert any(row["target_id"] == account for row in
               _audit_rows(ORG, "patient.login.channel_unavailable"))
def test_activation_requires_verified_mobile_and_link_predicate(client):
    # Unverified account cannot be linked or activated.
    pending = _make_account(org_id=ORG, mobile="01755555555")
    r = client.post(f"/api/v1/patient-accounts/{pending}/link",
                    json={"patient_id": "vs08-pat-a1"},
                    headers=headers(ADMIN))
    assert r.status_code == 409, r.text
    assert r.json()["detail"] == "LINK_NOT_PENDING"
    # Verified mobile, patient record unresolved -> staff confirms the link.
    verified = _make_account(org_id=ORG, mobile=MOBILE_A2,
                             status="pending_patient_link", verified=True)
    r = client.post(f"/api/v1/patient-accounts/{verified}/link",
                    json={"patient_id": "vs08-pat-b1"},
                    headers=headers(ADMIN))
    assert r.status_code == 404, r.text
    # Database refuses an active account without verified contact.
    with db_session() as s:
        s.add(PatientAccount(
            id=str(uuid.uuid4()), organization_id=ORG,
            identifier_kind="mobile", identifier_normalised="01777777777",
            password_hash="x", patient_id="vs08-pat-a2",
            patient_link_confirmed_at=datetime.now(timezone.utc),
            patient_link_source="staff_confirmed", status="active"))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()
    r = client.post(f"/api/v1/patient-accounts/{verified}/link",
                    json={"patient_id": "vs08-pat-a2",
                          "resolution": "ambiguous_confirmed"},
                    headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    payload = r.json()
    assert payload["status"] == "active"
    assert payload["patient_link_source"] == "staff_confirmed"
    assert payload["patient_id"] == "vs08-pat-a2"
    assert "01722222" not in payload["identifier_masked"]
    rows = _audit_rows(ORG, "patient_account.link_confirmed")
    row = next(row for row in rows if row["target_id"] == verified)
    assert row["after"]["patient_id"] == "vs08-pat-a2"
    assert row["after"]["resolution_kind"] == "ambiguous_confirmed"
    assert MOBILE_A2 not in str(row)  # never the contact value
    # Replay of the confirmation is refused.
    r = client.post(f"/api/v1/patient-accounts/{verified}/link",
                    json={"patient_id": "vs08-pat-a2"},
                    headers=headers(ADMIN))
    assert r.status_code == 409 and r.json()["detail"] == "LINK_NOT_PENDING"
    # One account per patient record.
    other = _make_account(org_id=ORG, mobile="01788888888",
                          status="pending_patient_link", verified=True)
    r = client.post(f"/api/v1/patient-accounts/{other}/link",
                    json={"patient_id": "vs08-pat-a2"},
                    headers=headers(ADMIN))
    assert r.status_code == 409, r.text
    assert r.json()["detail"] == "PATIENT_ALREADY_HAS_ACCOUNT"
def _snapshot(org_id: str):
    with db_session() as s:
        accounts = sorted(
            (a.id, a.patient_id, a.status, a.token_version)
            for a in s.query(PatientAccount).filter(
                PatientAccount.organization_id == org_id).all())
        patients = sorted(p.id for p in s.query(Patient).filter(
            Patient.organization_id == org_id).all())
        return accounts, patients


def test_disable_then_reenable_reuses_same_account_and_patient_records(
        client, monkeypatch):
    import patient.accounts as accounts_module
    monkeypatch.setattr(accounts_module, "sms_channel_configured",
                        lambda: True)
    _make_account(org_id=ORG, mobile=MOBILE_A1,
                  patient_id="vs08-pat-a1", status="active",
                  verified=True, linked=True)
    r = client.put(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   json={"enabled": True}, headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    assert r.json()["patient_self_service"]["enabled"] is True
    before = _snapshot(ORG)
    r = client.put(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   json={"enabled": False}, headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    assert _snapshot(ORG) == before
    r = client.put(f"/api/v1/orgs/{ORG}/patient-accounts-config",
                   json={"enabled": True}, headers=headers(ADMIN))
    assert r.status_code == 200, r.text
    after = _snapshot(ORG)
    assert after == before
    assert len(after[0]) == 1 and len(after[1]) == 2
    assert _audit_rows(ORG, "organization.patient_self_service.enabled")
    assert _audit_rows(ORG, "organization.patient_self_service.disabled")


def test_patient_a_cannot_read_patient_b_profile_or_appointment(client):
    _set_flag(ORG, True)
    _set_flag(ORG_B, True)
    acc_a1 = _make_account(org_id=ORG, mobile=MOBILE_A1,
                           patient_id="vs08-pat-a1", status="active",
                           verified=True, linked=True)
    acc_a2 = _make_account(org_id=ORG, mobile=MOBILE_A2,
                           patient_id="vs08-pat-a2", status="active",
                           verified=True, linked=True)
    acc_b1 = _make_account(org_id=ORG_B, mobile=MOBILE_B1,
                           patient_id="vs08-pat-b1", status="active",
                           verified=True, linked=True)
    with db_session() as s:
        s.add(Appointment(
            id="vs08-appt-a1", organization_id=ORG, branch_id=BR,
            patient_id="vs08-pat-a1", doctor_id="vs08-doc",
            appointment_date=date(2027, 4, 1), start_time="09:00",
            appointment_type="scheduled", status="BOOKED"))
        s.add(Appointment(
            id="vs08-appt-a2", organization_id=ORG, branch_id=BR,
            patient_id="vs08-pat-a2", doctor_id="vs08-doc",
            appointment_date=date(2027, 4, 1), start_time="09:15",
            appointment_type="scheduled", status="BOOKED"))
        s.commit()
    a1 = _patient_token(acc_a1)
    b1 = _patient_token(acc_b1)
    r = client.get("/api/v1/self/me", headers=a1)
    assert r.status_code == 200 and r.json()["id"] == "vs08-pat-a1"
    # Another patient's profile and appointment are non-disclosing 404s.
    r = client.get("/api/v1/self/patients/vs08-pat-a2", headers=a1)
    assert r.status_code == 404, r.text
    r = client.get("/api/v1/self/appointments/vs08-appt-a2", headers=a1)
    assert r.status_code == 404, r.text
    r = client.get("/api/v1/self/appointments/vs08-appt-a1", headers=a1)
    assert r.status_code == 200 and r.json()["id"] == "vs08-appt-a1"
    # Cross-tenant appointment is a 404 too.
    r = client.get("/api/v1/self/appointments/vs08-appt-a1", headers=b1)
    assert r.status_code == 404, r.text
    denied = _wait_for_audit(ORG, "request.denied")
    assert any(row["actor_id"] == acc_a1 and row["actor_role"] == "patient"
               for row in denied)
    # A staff token cannot use the patient plane.
    r = client.get("/api/v1/self/me", headers=headers(ADMIN))
    assert r.status_code == 403, r.text
    # Switching the organisation setting off refuses the existing token on the
    # very next request and writes no account state.
    _set_flag(ORG, False)
    r = client.get("/api/v1/self/me", headers=a1)
    assert r.status_code == 403 and r.json()["detail"] == "SELF_SERVICE_DISABLED"
    with db_session() as s:
        row = s.query(PatientAccount).filter(
            PatientAccount.id == acc_a1).first()
        assert row.status == "active"
    # A bumped token version invalidates the old token.
    _set_flag(ORG, True)
    with db_session() as s:
        row = s.query(PatientAccount).filter(
            PatientAccount.id == acc_a1).first()
        row.token_version = 2
        s.commit()
    r = client.get("/api/v1/self/me", headers=a1)
    assert r.status_code == 401, r.text
def test_staff_registration_counts_identical_with_setting_off_and_on(client):
    admin = headers(ADMIN)
    _set_flag(ORG, False)
    with db_session() as s:
        s.add(Appointment(
            id="vs08-appt-parity", organization_id=ORG, branch_id=BR,
            patient_id="vs08-pat-a1", doctor_id="vs08-doc",
            appointment_date=date(2027, 4, 2), start_time="10:00",
            appointment_type="scheduled", status="BOOKED"))
        s.commit()
    r = client.post("/api/v1/patients", headers=admin, json={
        "name": "Walk In Off", "mobile": "01712121212"})
    assert r.status_code == 201, r.text
    with db_session() as s:
        off_patients = s.query(Patient).filter(
            Patient.organization_id == ORG).count()
        off_appointments = s.query(Appointment).filter(
            Appointment.organization_id == ORG).count()
    assert off_patients == 3 and off_appointments == 1
    _set_flag(ORG, True)
    r = client.post("/api/v1/patients", headers=admin, json={
        "name": "Walk In On", "mobile": "01713131313"})
    assert r.status_code == 201, r.text
    with db_session() as s:
        on_patients = s.query(Patient).filter(
            Patient.organization_id == ORG).count()
        on_appointments = s.query(Appointment).filter(
            Appointment.organization_id == ORG).count()
    assert on_patients == off_patients + 1
    assert on_appointments == off_appointments
    r = client.get("/api/v1/patients", headers=admin)
    assert r.status_code == 200 and r.json()["total"] == on_patients


def test_duplicate_registration_is_deterministic_not_a_second_identity():
    import patient.accounts as accounts_module
    with db_session() as s:
        first, created = accounts_module.find_or_create_pending_account(
            s, organization_id=ORG, mobile="01712345678", password=PASSWORD)
        s.commit()
        first_id = first.id
    assert created is True
    with db_session() as s:
        again, created_again = accounts_module.find_or_create_pending_account(
            s, organization_id=ORG, mobile="+8801712345678",
            password=PASSWORD)
        s.commit()
        assert created_again is False
        assert again.id == first_id
        assert s.query(PatientAccount).filter(
            PatientAccount.organization_id == ORG,
            PatientAccount.identifier_normalised == "01712345678").count() == 1
    # The database itself refuses a second row for the same tenant + mobile.
    with db_session() as s:
        s.add(PatientAccount(
            id=str(uuid.uuid4()), organization_id=ORG,
            identifier_kind="mobile", identifier_normalised="01712345678",
            password_hash="x", status="pending_verification"))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()




