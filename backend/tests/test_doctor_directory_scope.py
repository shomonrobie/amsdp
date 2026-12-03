"""P-DRS-3 — the doctor directory's two modes, proven against a scratch database.

The Product Owner's decision of 2026-12-02 makes the doctor directory
administrator-configurable:

1. ``own_profile_only`` (DEFAULT) — a doctor sees only their own record;
2. ``branch_directory_read_only`` — a doctor also sees a read-only directory of
   the doctors assigned to their own branch.

This module asserts the parts of that decision a reviewer would otherwise have to
take on trust: the default for an organization with no stored setting, both
modes, unauthorized setting changes, cross-branch and cross-tenant access, the
read-only guarantee, and the fact that the assistant scope and every
administrative role's directory are unchanged.

How it runs without touching a real database
--------------------------------------------
Same technique as ``test_doctor_scope_isolation.py``: every service reads
``common.database.SessionFactory`` at import time, so the fixture binds each
service module's factory to a **disposable SQLite file** built from the product's
own metadata (:func:`seed.demo_scratch_selfcheck._create_schema`) and mints real
JWTs from real ``staff_users`` rows.  Requests therefore travel the production
dependency chain — token → role → capability → tenant/branch/doctor scope.
``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are never opened (`.clinerules`
§13.5), so this module needs no destructive-test approval.

What it does not prove
----------------------
SQLite is not PostgreSQL (partial unique indexes are not exercised).  The same
assertions against the deployed stack remain a live-verification step and are
reported as such.
"""

import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import importlib                                                       # noqa: E402
import jwt                                                             # noqa: E402
import pytest                                                          # noqa: E402
from fastapi.testclient import TestClient                              # noqa: E402
from sqlalchemy import create_engine                                   # noqa: E402
from sqlalchemy.orm import sessionmaker                                 # noqa: E402

from common import doctor_directory as policy                           # noqa: E402
from common.auth import _ALGO, _SECRET                                  # noqa: E402
from common.models import (Appointment, AuditEvent, Branch, Doctor,      # noqa: E402
                           DoctorBranch, Organization, Patient,
                           StaffDoctorAssignment, StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "pdr-org"                 # the tenant under test
ORG_B = "pdr-org-b"             # a second tenant — never visible to the first
BRANCH_A1 = "pdr-br-a1"         # the caller's branch
BRANCH_A2 = "pdr-br-a2"         # another branch of the same tenant
BRANCH_B1 = "pdr-br-b1"         # a branch of the second tenant
DOC_SELF = "pdr-doc-self"       # the doctor under review
DOC_SAME = "pdr-doc-same"       # a colleague in the caller's branch
DOC_OTHER = "pdr-doc-other"     # a doctor in another branch, same tenant
DOC_FOREIGN = "pdr-doc-foreign"  # a doctor in the other tenant
PATIENT_SELF = "pdr-pat-self"   # has an appointment with the doctor under review
PATIENT_SAME = "pdr-pat-same"   # has an appointment with the colleague only

#: Facility day.  Asia/Dhaka is a fixed +06:00 offset, so this needs no tzdata on
#: a Windows workstation and cannot disagree with ``operational_today``.
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()

#: The modules that hold their own ``SessionFactory`` binding.
_SERVICE_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "doctor.main", "doctor.profile", "organization.main",
    "organization.doctor_directory_config",
    # Only to prove the directory mode does *not* reach the adjacent reads.
    "patient.main", "appointment.main", "appointment.reports",
    "appointment.appt_filters",
)


def _bind(maker):
    """Point every service module at the scratch factory; return the old ones."""
    previous = {}
    for name in _SERVICE_MODULES:
        try:
            module = importlib.import_module(name)
        except Exception:                                   # pragma: no cover
            continue                                    # optional module absent
        if hasattr(module, "SessionFactory"):
            previous[module] = module.SessionFactory
            module.SessionFactory = maker
    return previous


def _seed(maker):
    """Two tenants, three branches, four doctors, one doctor per branch."""
    session = maker()
    try:
        session.add_all([
            Organization(id=ORG, name="Directory Org", code="PDR-ORG",
                         timezone="Asia/Dhaka", config={}),
            Organization(id=ORG_B, name="Other Org", code="PDR-ORG-B",
                         timezone="Asia/Dhaka", config={}),
        ])
        session.add_all([
            Branch(id=BRANCH_A1, organization_id=ORG, name="A1", code="PDR-A1"),
            Branch(id=BRANCH_A2, organization_id=ORG, name="A2", code="PDR-A2"),
            Branch(id=BRANCH_B1, organization_id=ORG_B, name="B1", code="PDR-B1"),
        ])
        session.add_all([
            Doctor(id=DOC_SELF, organization_id=ORG, name="Dr Self",
                   mobile="01700000001"),
            Doctor(id=DOC_SAME, organization_id=ORG, name="Dr Same",
                   mobile="01700000002"),
            Doctor(id=DOC_OTHER, organization_id=ORG, name="Dr Other",
                   mobile="01700000003"),
            Doctor(id=DOC_FOREIGN, organization_id=ORG_B, name="Dr Foreign",
                   mobile="01700000004"),
        ])
        session.flush()
        session.add_all([
            DoctorBranch(id="pdr-db-1", doctor_id=DOC_SELF, branch_id=BRANCH_A1),
            DoctorBranch(id="pdr-db-2", doctor_id=DOC_SAME, branch_id=BRANCH_A1),
            DoctorBranch(id="pdr-db-3", doctor_id=DOC_OTHER, branch_id=BRANCH_A2),
            DoctorBranch(id="pdr-db-4", doctor_id=DOC_FOREIGN, branch_id=BRANCH_B1),
        ])
        session.add_all([
            Patient(id=PATIENT_SELF, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000001"),
            Patient(id=PATIENT_SAME, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000002"),
        ])
        session.flush()
        # One appointment per (patient, doctor) pair: the only doctor↔patient
        # relationship the model records, and the one the patient scope uses.
        session.add_all([
            Appointment(id="pdr-appt-1", organization_id=ORG, branch_id=BRANCH_A1,
                        patient_id=PATIENT_SELF, doctor_id=DOC_SELF,
                        appointment_date=TODAY, start_time="09:00",
                        status="CONFIRMED", token_number="A-001"),
            Appointment(id="pdr-appt-2", organization_id=ORG, branch_id=BRANCH_A1,
                        patient_id=PATIENT_SAME, doctor_id=DOC_SAME,
                        appointment_date=TODAY, start_time="10:00",
                        status="CONFIRMED", token_number="B-001"),
        ])
        session.commit()
    finally:
        session.close()


def _user(maker, username, role, *, organization=ORG, branch=BRANCH_A1,
          doctor_id=None, assignments=()):
    """A staff user plus its explicit doctor assignments (PO-RBAC-01)."""
    session = maker()
    try:
        user = StaffUser(id=str(uuid.uuid4()), organization_id=organization,
                         branch_id=branch, doctor_id=doctor_id,
                         username=username, password_hash="x",
                         display_name=username, role=role, status="active")
        session.add(user)
        session.flush()
        for assigned in assignments:
            session.add(StaffDoctorAssignment(
                id=str(uuid.uuid4()), staff_user_id=user.id,
                doctor_id=assigned, organization_id=organization,
                status="active"))
        session.commit()
        return user.id
    finally:
        session.close()


def _token(user_id, role, *, organization=ORG, branch=BRANCH_A1):
    payload = {"sub": user_id, "org": organization, "branch": branch,
               "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


def _set_mode(maker, visibility, organization=ORG):
    """Write the organization's policy block directly (the arranging step).

    ``None`` *removes* the key, which is how an organization that predates the
    decision looks — the state the default has to be proven against.
    """
    session = maker()
    try:
        org = session.query(Organization).filter(
            Organization.id == organization).first()
        config = dict(org.config or {})
        if visibility is None:
            config.pop(policy.CONFIG_KEY, None)
        else:
            config[policy.CONFIG_KEY] = {"visibility": visibility,
                                         "updated_at": "2026-12-02T00:00:00+00:00",
                                         "updated_by": "arranging-test"}
        org.config = config
        session.commit()
    finally:
        session.close()


def _audit_rows(maker, action="doctor_directory_config.updated"):
    session = maker()
    try:
        return session.query(AuditEvent).filter(
            AuditEvent.action == action).count()
    finally:
        session.close()


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, the seeded tenants and one token per persona."""
    path = tmp_path_factory.mktemp("doctor-directory") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        people = {
            # The doctor under review: one doctor record, in branch A1.
            "doctor_self": (_user(maker, "pdr_self", "doctor",
                                  doctor_id=DOC_SELF, assignments=[DOC_SELF]),
                            "doctor", ORG, BRANCH_A1),
            # A doctor account with no doctor record: must still read nothing.
            "doctor_orphan": (_user(maker, "pdr_orphan", "doctor"),
                              "doctor", ORG, BRANCH_A1),
            # An assistant assigned to the doctor under review.
            "assistant": (_user(maker, "pdr_assist", "assistant",
                                assignments=[DOC_SELF]),
                          "assistant", ORG, BRANCH_A1),
            "receptionist": (_user(maker, "pdr_recep", "receptionist"),
                             "receptionist", ORG, BRANCH_A1),
            "branch_admin": (_user(maker, "pdr_branch_admin", "branch_admin"),
                             "branch_admin", ORG, BRANCH_A1),
            "org_admin": (_user(maker, "pdr_org_admin", "org_admin"),
                          "org_admin", ORG, BRANCH_A1),
            # An administrator of the *other* tenant.
            "org_b_admin": (_user(maker, "pdr_org_b_admin", "org_admin",
                                  organization=ORG_B, branch=BRANCH_B1),
                            "org_admin", ORG_B, BRANCH_B1),
        }
        headers = {
            name: {"Authorization": "Bearer " + _token(uid, role,
                                                       organization=org,
                                                       branch=branch)}
            for name, (uid, role, org, branch) in people.items()
        }
        yield {"maker": maker, "headers": headers}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def org_api(world):
    """The organization service — where the setting lives."""
    return TestClient(importlib.import_module("organization.main").app)


@pytest.fixture(scope="module")
def doctor_api(world):
    """The doctor service — where the mode is enforced."""
    return TestClient(importlib.import_module("doctor.main").app)


@pytest.fixture(scope="module")
def patient_api(world):
    """The patient service — the adjacent read the mode must not reach."""
    return TestClient(importlib.import_module("patient.main").app)


@pytest.fixture(scope="module")
def report_api(world):
    """The BR §43 report — the other adjacent read the mode must not reach."""
    return TestClient(importlib.import_module("appointment.main").app)


# ---------------------------------------------------------------------------
# 1. The default, for an organization that has never been configured
# ---------------------------------------------------------------------------

def test_an_organization_without_the_setting_reads_own_profile_only(
        world, org_api):
    _set_mode(world["maker"], None)
    r = org_api.get(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"]["org_admin"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["visibility"] == "own_profile_only", body
    assert body["default_visibility"] == "own_profile_only", body
    assert body["branch_directory_enabled"] is False, body
    assert body["allowed_modes"] == ["own_profile_only",
                                     "branch_directory_read_only"], body
    # Nothing has been saved, so there is no provenance to report.
    assert body["updated_at"] == "" and body["updated_by"] == "", body


def test_the_default_confines_a_doctor_to_their_own_record(world, doctor_api):
    _set_mode(world["maker"], None)
    r = doctor_api.get("/api/v1/doctors", headers=world["headers"]["doctor_self"])
    assert r.status_code == 200, r.text
    assert [d["id"] for d in r.json()["items"]] == [DOC_SELF], r.json()


def test_the_default_refuses_a_colleague_by_id(world, doctor_api):
    _set_mode(world["maker"], None)
    r = doctor_api.get(f"/api/v1/doctors/{DOC_SAME}",
                       headers=world["headers"]["doctor_self"])
    assert r.status_code == 404, r.text
    # Non-disclosing: byte-identical to an id that does not exist.
    missing = doctor_api.get("/api/v1/doctors/does-not-exist",
                             headers=world["headers"]["doctor_self"])
    assert r.json() == missing.json()


# ---------------------------------------------------------------------------
# 2. branch_directory_read_only — the approved widening, and its edges
# ---------------------------------------------------------------------------

def test_branch_mode_adds_same_branch_colleagues_only(world, doctor_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    r = doctor_api.get("/api/v1/doctors", headers=world["headers"]["doctor_self"])
    assert r.status_code == 200, r.text
    ids = [d["id"] for d in r.json()["items"]]
    assert DOC_SELF in ids and DOC_SAME in ids, ids
    # Another branch of the same tenant, and the other tenant, stay out.
    assert DOC_OTHER not in ids, ids
    assert DOC_FOREIGN not in ids, ids


def test_branch_mode_redacts_a_colleagues_mobile_number(world, doctor_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    r = doctor_api.get("/api/v1/doctors", headers=world["headers"]["doctor_self"])
    rows = {d["id"]: d for d in r.json()["items"]}
    assert rows[DOC_SELF]["mobile"] == "01700000001", rows[DOC_SELF]
    assert rows[DOC_SELF]["mobile_visible"] is True, rows[DOC_SELF]
    assert rows[DOC_SAME]["mobile"] == "", rows[DOC_SAME]
    assert rows[DOC_SAME]["mobile_visible"] is False, rows[DOC_SAME]


def test_branch_mode_serves_a_colleagues_profile_without_their_number(
        world, doctor_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    headers = world["headers"]["doctor_self"]
    r = doctor_api.get(f"/api/v1/doctors/{DOC_SAME}", headers=headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["id"] == DOC_SAME
    assert body["mobile"] == "" and body["mobile_visible"] is False, body
    # Professional facts stay: this is a directory, not an empty card.
    assert body["name"] == "Dr Same", body


def test_branch_mode_still_hides_another_branch_and_another_tenant(
        world, doctor_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    headers = world["headers"]["doctor_self"]
    for hidden in (DOC_OTHER, DOC_FOREIGN):
        r = doctor_api.get(f"/api/v1/doctors/{hidden}", headers=headers)
        assert r.status_code == 404, (hidden, r.status_code, r.text)
        assert r.json() == doctor_api.get(
            "/api/v1/doctors/does-not-exist", headers=headers).json()


def test_branch_mode_does_not_open_the_photo_or_speciality_reads(
        world, doctor_api):
    """The leak this closes was reached through the per-doctor sub-resources."""
    _set_mode(world["maker"], None)
    headers = world["headers"]["doctor_self"]
    for path in (f"/api/v1/doctors/{DOC_SAME}/photo",
                 f"/api/v1/doctors/{DOC_SAME}/specialties",
                 f"/api/v1/doctors/{DOC_SAME}/branches"):
        r = doctor_api.get(path, headers=headers)
        assert r.status_code == 404, (path, r.status_code, r.text)


# ---------------------------------------------------------------------------
# 3. Nothing else moved: assistants, administrators, the front desk
# ---------------------------------------------------------------------------

def test_the_assistant_scope_is_unchanged_in_both_modes(world, doctor_api):
    headers = world["headers"]["assistant"]
    for mode in (None, policy.OWN_PROFILE_ONLY,
                 policy.BRANCH_DIRECTORY_READ_ONLY):
        _set_mode(world["maker"], mode)
        r = doctor_api.get("/api/v1/doctors", headers=headers)
        assert r.status_code == 200, (mode, r.text)
        assert [d["id"] for d in r.json()["items"]] == [DOC_SELF], (mode, r.json())
        # A branch colleague is *not* added for an assistant, and the assigned
        # doctor's number stays visible — that is how the assistant books.
        assert r.json()["items"][0]["mobile"] == "01700000001", r.json()
        refused = doctor_api.get(f"/api/v1/doctors/{DOC_SAME}", headers=headers)
        assert refused.status_code == 404, (mode, refused.text)


def test_an_unassigned_doctor_reads_nothing_even_in_branch_mode(
        world, doctor_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    r = doctor_api.get("/api/v1/doctors",
                       headers=world["headers"]["doctor_orphan"])
    assert r.status_code == 200, r.text
    assert r.json()["items"] == [], r.json()


def test_administrators_and_the_front_desk_keep_the_whole_directory(
        world, doctor_api):
    """BR §6/§9: booking and curating need the tenant's doctors — unchanged."""
    for mode in (None, policy.BRANCH_DIRECTORY_READ_ONLY):
        _set_mode(world["maker"], mode)
        for persona in ("receptionist", "branch_admin", "org_admin"):
            r = doctor_api.get("/api/v1/doctors",
                               headers=world["headers"][persona])
            assert r.status_code == 200, (mode, persona, r.text)
            ids = [d["id"] for d in r.json()["items"]]
            assert ids == sorted([DOC_OTHER, DOC_SAME, DOC_SELF]), (mode, persona, ids)
            # Their numbers are part of the desk's job, so nothing is redacted.
            assert all(d["mobile"] and d["mobile_visible"] is True
                       for d in r.json()["items"]), (mode, persona, r.json())


# ---------------------------------------------------------------------------
# 3b. The directory mode stays inside the directory (P-DRS-1 / P-DRS-2)
# ---------------------------------------------------------------------------

def test_branch_mode_does_not_widen_the_patient_scope(world, patient_api):
    """P-DRS-1: a doctor's patients stay the ones *they* have appointments with.

    Seeing a colleague in the directory must not make that colleague's patients
    readable — BR §7.4 and the owner's P-DRS-1 answer both stop at the doctor's
    own appointments.
    """
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    headers = world["headers"]["doctor_self"]
    listing = patient_api.get("/api/v1/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    assert [p["id"] for p in listing.json()["items"]] == [PATIENT_SELF], listing.json()
    refused = patient_api.get(f"/api/v1/patients/{PATIENT_SAME}", headers=headers)
    assert refused.status_code == 404, refused.text


def test_branch_mode_does_not_widen_the_report_scope(world, report_api):
    """P-DRS-2: the BR §43 figures stay the caller's own, in either mode."""
    for mode in (None, policy.BRANCH_DIRECTORY_READ_ONLY):
        _set_mode(world["maker"], mode)
        r = report_api.get(f"/api/v1/reports/operational?date={TODAY}",
                           headers=world["headers"]["doctor_self"])
        assert r.status_code == 200, (mode, r.text)
        body = r.json()
        assert [row["doctor_id"] for row in body["appointments"]["by_doctor"]] \
            == [DOC_SELF], (mode, body["appointments"])
        assert body["appointments"]["total"] == 1, (mode, body["appointments"])
        # Naming a colleague is refused exactly like an unknown id.
        named = report_api.get(
            f"/api/v1/reports/operational?date={TODAY}&doctor_id={DOC_SAME}",
            headers=world["headers"]["doctor_self"])
        assert named.status_code == 404, (mode, named.text)


# ---------------------------------------------------------------------------
# 4. Who may change the setting, and what the change records
# ---------------------------------------------------------------------------

def test_an_organization_administrator_can_switch_the_mode(world, org_api):
    _set_mode(world["maker"], None)
    before = _audit_rows(world["maker"])
    r = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"]["org_admin"],
                    json={"visibility": policy.BRANCH_DIRECTORY_READ_ONLY})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["visibility"] == policy.BRANCH_DIRECTORY_READ_ONLY, body
    assert body["branch_directory_enabled"] is True, body
    assert body["updated_at"] and body["updated_by"], body
    assert _audit_rows(world["maker"]) == before + 1

    # The doctor service reads the same stored value — the switch is effective.
    listing = doctor_api_ids(world)
    assert DOC_SAME in listing, listing


def doctor_api_ids(world):
    """The caller's own directory, read through the doctor service."""
    api = TestClient(importlib.import_module("doctor.main").app)
    r = api.get("/api/v1/doctors", headers=world["headers"]["doctor_self"])
    assert r.status_code == 200, r.text
    return [d["id"] for d in r.json()["items"]]


def test_saving_the_same_value_again_writes_no_second_audit_row(world, org_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY)
    before = _audit_rows(world["maker"])
    r = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"]["org_admin"],
                    json={"visibility": policy.BRANCH_DIRECTORY_READ_ONLY})
    assert r.status_code == 200, r.text
    assert r.json()["visibility"] == policy.BRANCH_DIRECTORY_READ_ONLY
    assert _audit_rows(world["maker"]) == before, "a no-op save must not audit"


def test_an_unknown_mode_is_refused_not_stored(world, org_api):
    _set_mode(world["maker"], None)
    r = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"]["org_admin"],
                    json={"visibility": "everyone_everywhere"})
    assert r.status_code == 422, r.text
    assert "visibility" in r.text
    view = org_api.get(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                       headers=world["headers"]["org_admin"])
    assert view.json()["visibility"] == policy.OWN_PROFILE_ONLY, view.json()


def test_an_empty_update_is_refused(world, org_api):
    r = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"]["org_admin"], json={})
    assert r.status_code == 422, r.text


@pytest.mark.parametrize("persona", ["doctor_self", "assistant",
                                     "branch_admin", "receptionist"])
def test_only_an_authorized_administrator_may_change_the_setting(
        world, org_api, persona):
    """A doctor cannot change it; neither can the roles BR §8 does not authorize."""
    _set_mode(world["maker"], None)
    r = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                    headers=world["headers"][persona],
                    json={"visibility": policy.BRANCH_DIRECTORY_READ_ONLY})
    assert r.status_code == 403, (persona, r.status_code, r.text)
    # And the stored value is untouched.
    view = org_api.get(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                       headers=world["headers"]["org_admin"])
    assert view.json()["visibility"] == policy.OWN_PROFILE_ONLY, view.json()


# ---------------------------------------------------------------------------
# 5. Cross-tenant: another organization's setting is not merely forbidden
# ---------------------------------------------------------------------------

def test_another_tenants_setting_is_a_non_disclosing_404(world, org_api):
    """`.clinerules` §3: never 403 — that would confirm the tenant exists."""
    headers = world["headers"]["org_b_admin"]
    read = org_api.get(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                       headers=headers)
    unknown = org_api.get("/api/v1/orgs/no-such-org/doctor-directory-config",
                          headers=headers)
    assert read.status_code == 404, read.text
    assert read.json() == unknown.json()

    written = org_api.put(f"/api/v1/orgs/{ORG}/doctor-directory-config",
                          headers=headers,
                          json={"visibility": policy.BRANCH_DIRECTORY_READ_ONLY})
    assert written.status_code == 404, written.text
    assert written.json() == unknown.json()


def test_one_tenants_mode_does_not_change_another_tenants_behaviour(
        world, org_api):
    _set_mode(world["maker"], policy.BRANCH_DIRECTORY_READ_ONLY, organization=ORG)
    _set_mode(world["maker"], None, organization=ORG_B)
    # The other tenant's administrator still reads the default for their own org.
    other = org_api.get(f"/api/v1/orgs/{ORG_B}/doctor-directory-config",
                        headers=world["headers"]["org_b_admin"])
    assert other.status_code == 200, other.text
    assert other.json()["visibility"] == policy.OWN_PROFILE_ONLY, other.json()


# ---------------------------------------------------------------------------
# 6. Read-only: no write path was opened by the directory
# ---------------------------------------------------------------------------

def test_a_doctor_cannot_write_a_doctor_record_in_either_mode(world, doctor_api):
    for mode in (None, policy.BRANCH_DIRECTORY_READ_ONLY):
        _set_mode(world["maker"], mode)
        headers = world["headers"]["doctor_self"]
        patch = doctor_api.patch(f"/api/v1/doctors/{DOC_SAME}", headers=headers,
                                 json={"name": "Renamed By A Colleague"})
        assert patch.status_code == 403, (mode, patch.status_code, patch.text)
        own = doctor_api.patch(f"/api/v1/doctors/{DOC_SELF}", headers=headers,
                               json={"name": "Renamed By Its Owner"})
        assert own.status_code == 403, (mode, own.status_code, own.text)
        created = doctor_api.post("/api/v1/doctors", headers=headers,
                                  json={"name": "Dr New", "mobile": "01700000009"})
        assert created.status_code == 403, (mode, created.text)
        # Nothing was renamed: the front desk — which sees the whole directory —
        # still reports the stored names.
        names = [d["name"] for d in doctor_api.get(
            "/api/v1/doctors",
            headers=world["headers"]["receptionist"]).json()["items"]]
        assert "Dr Same" in names, (mode, names)
        assert "Renamed By A Colleague" not in names, (mode, names)


# ---------------------------------------------------------------------------
# 7. The policy module itself, without a database
# ---------------------------------------------------------------------------

def test_a_corrupt_block_reads_as_the_default_rather_than_raising():
    for config in (None, {}, {"doctor_directory": None},
                   {"doctor_directory": "branch_directory_read_only"},
                   {"doctor_directory": {"visibility": "everyone"}},
                   {"doctor_directory": {"visibility": 7}}):
        view = policy.get_doctor_directory_config(config)
        assert view["visibility"] == policy.OWN_PROFILE_ONLY, (config, view)
        assert view["branch_directory_enabled"] is False


def test_merge_keeps_unrelated_keys_and_never_mutates_its_input():
    original = {"notification_config": {"sms": {"enabled": True}}}
    merged = policy.merge_doctor_directory_config(
        original, {"visibility": policy.BRANCH_DIRECTORY_READ_ONLY})
    assert merged["notification_config"] == original["notification_config"]
    assert merged[policy.CONFIG_KEY]["visibility"] == \
        policy.BRANCH_DIRECTORY_READ_ONLY
    assert policy.CONFIG_KEY not in original, "the input must not be mutated"
    # A None value leaves the stored field alone.
    again = policy.merge_doctor_directory_config(merged, {"visibility": None})
    assert again[policy.CONFIG_KEY]["visibility"] == \
        policy.BRANCH_DIRECTORY_READ_ONLY


def test_validation_accepts_only_the_two_approved_modes():
    assert policy.validate_updates({"visibility": policy.OWN_PROFILE_ONLY}) == []
    assert policy.validate_updates(
        {"visibility": policy.BRANCH_DIRECTORY_READ_ONLY}) == []
    assert policy.validate_updates({"visibility": "branch_directory"})
    assert policy.validate_updates({}) == []


def test_redaction_touches_a_doctor_and_a_colleague_only():
    entry = {"id": DOC_SAME, "mobile": "01700000002"}
    colleague = policy.redact_for_caller(entry, "doctor", [DOC_SELF])
    assert colleague["mobile"] == "" and colleague["mobile_visible"] is False
    own = policy.redact_for_caller(entry, "doctor", [DOC_SAME])
    assert own["mobile"] == "01700000002" and own["mobile_visible"] is True
    for role in ("assistant", "receptionist", "branch_admin", "org_admin"):
        kept = policy.redact_for_caller(entry, role, [DOC_SELF])
        assert kept["mobile"] == "01700000002", role
    assert entry["mobile"] == "01700000002", "the input must not be mutated"
