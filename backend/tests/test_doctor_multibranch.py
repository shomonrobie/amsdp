"""DR-WORK-03 — multi-branch doctors: branch-specific sessions and a read-only overview.

What this proves
----------------
The Product Owner approved six things on 2026-12-03: branch-specific appointment
and queue tokens; a picker offering only the branches assigned to the logged-in
doctor; separate branch-specific schedule, appointment and queue views; an
optional **read-only** all-branches overview; no merging of actual queue entries
across branches; and backend enforcement of assignment and access scope.  This
module pins each of them against the real dependency chain (token → role →
capability → tenant/branch/doctor scope):

* the permitted set is computed **on the server** from ``doctor_branches``
  (active rows, same organization) unioned with the staff record's branch, and
  nothing else — an inactive assignment, another organization's branch and a
  non-doctor's second branch are all absent;
* a switch re-issues a token for a branch that was actually offered, and a branch
  that was not is the same non-disclosing 404 an unknown id gets;
* a switched token confines the appointment, queue and overview reads to that
  branch — DR-SCOPE-01/02 semantics are unchanged, so a *permitted* branch that is
  not the session's branch is still a 404;
* revoking the assignment ends the switched session on the very next request;
* the overview keeps each branch's figures and queue separate, sums only figures,
  is marked ``read_only``/``actionable: false`` and carries no patient data;
* an unassigned doctor is told so (an empty permitted set, 403 on the reads), and
  a single-branch doctor needs no extra step.

How it runs without touching a real database
--------------------------------------------
The disposable-SQLite approach of ``test_doctor_worklist``: every service module's
``SessionFactory`` is bound to a scratch file built from the product's own
metadata, real JWTs are minted from real ``staff_users`` rows, and requests travel
the production chain.  ``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are never
opened (``.clinerules`` §13.5).

What it does not prove
----------------------
SQLite is not PostgreSQL, and no browser ran here: the picker in a real browser
and a live run against the demo host are reported separately.
"""

import importlib
import os
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import jwt                                                             # noqa: E402
import pytest                                                          # noqa: E402
from fastapi.testclient import TestClient                              # noqa: E402
from sqlalchemy import create_engine                                   # noqa: E402
from sqlalchemy.orm import sessionmaker                                 # noqa: E402

from common.auth import _ALGO, _SECRET                                  # noqa: E402
from common.models import (Appointment, AuditEvent, Branch, Doctor,     # noqa: E402
                           DoctorBranch, Organization, Patient, QueueEntry,
                           StaffDoctorAssignment, StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "drw3-org"
OTHER_ORG = "drw3-other-org"
BRANCH_A = "drw3-br-a"            # Alpha — the multi-branch doctor's primary
BRANCH_B = "drw3-br-b"            # Beta  — their second active branch
BRANCH_C = "drw3-br-c"            # Gamma — an *inactive* assignment
BRANCH_X = "drw3-br-x"            # another organization's branch

DOC_MULTI = "drw3-doc-multi"      # works at A (primary) and B, C revoked
DOC_COLLEAGUE = "drw3-doc-col"    # a colleague in branch A only
DOC_SINGLE = "drw3-doc-single"    # one branch, on the staff record and assigned
DOC_NULL = "drw3-doc-null"        # no branch on the staff record, one assignment
DOC_TEST = "drw3-doc-x"           # the other organization's doctor

PATIENT_ONE = "drw3-pat-1"
PATIENT_TWO = "drw3-pat-2"

TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()
DAY_10 = TODAY + timedelta(days=10)
DAY_40 = TODAY + timedelta(days=40)

APPT_A_BOOKED = "drw3-a1"
APPT_A_CONFIRMED = "drw3-a2"
APPT_A_COLLEAGUE = "drw3-a3"
APPT_B_CHECKED_IN = "drw3-b1"
APPT_C_BOOKED = "drw3-c1"
APPT_A_PENDING_10 = "drw3-a4"
APPT_B_PENDING_40 = "drw3-b2"
APPT_C_PENDING_10 = "drw3-c2"

ENTRY_A_WAITING = "drw3-q1"
ENTRY_A_COLLEAGUE = "drw3-q2"
ENTRY_B_CALLED = "drw3-q3"

#: The services whose ``SessionFactory`` must point at the scratch database.
_BIND_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "common.tracking_tokens",
    "scheduling.main", "scheduling.sessions", "scheduling.blocks",
    "queuing.main", "queuing.slip", "queuing.priority", "queuing.recovery",
    "queuing.placement", "patient.main",
    "appointment.main", "appointment.dashboard", "appointment.worklist",
)

#: Services imported through their own directory, because ``identity`` and
#: ``organization`` resolve siblings with bare ``from models import …``.
_SERVICES = ("identity", "organization", "appointment")


def _import_service(name: str):
    """``<name>/main.py`` as a module, with its own directory on ``sys.path``.

    The same dance ``tests/amsdp_test_support.load_app`` performs: the service
    directory is on the path only while its module imports, so one service's
    ``models`` cannot shadow another's.
    """
    backend = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    directory = os.path.join(backend, name)
    sys.path.insert(0, directory)
    try:
        return importlib.import_module(f"{name}.main")
    finally:
        try:
            sys.path.remove(directory)
        except ValueError:                              # pragma: no cover
            pass


def _bind(maker):
    """Point every service's session factory at the scratch database."""
    previous = {}
    modules = {}
    for name in _SERVICES:
        modules[name] = _import_service(name)
    for name in _BIND_MODULES:
        try:
            modules[name] = importlib.import_module(name)
        except Exception:                               # pragma: no cover
            continue
    for module in list(modules.values()):
        if hasattr(module, "SessionFactory"):
            previous[module] = module.SessionFactory
            module.SessionFactory = maker
    return previous, modules


def _appointment(appt_id, *, branch, doctor, patient, day, time, status):
    return Appointment(
        id=appt_id, organization_id=ORG, branch_id=branch,
        patient_id=patient, doctor_id=doctor, appointment_date=day,
        start_time=time, status=status, appointment_type="scheduled",
        booking_source="reception", token_number=appt_id.upper())


def _appointments():
    """Today in three branches, plus pending work in three branches."""
    return [
        _appointment(APPT_A_BOOKED, branch=BRANCH_A, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=TODAY, time="09:00",
                     status="BOOKED"),
        _appointment(APPT_A_CONFIRMED, branch=BRANCH_A, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=TODAY, time="10:00",
                     status="CONFIRMED"),
        _appointment(APPT_A_COLLEAGUE, branch=BRANCH_A, doctor=DOC_COLLEAGUE,
                     patient=PATIENT_TWO, day=TODAY, time="09:30",
                     status="IN_QUEUE"),
        _appointment(APPT_B_CHECKED_IN, branch=BRANCH_B, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=TODAY, time="11:00",
                     status="CHECKED_IN"),
        _appointment(APPT_C_BOOKED, branch=BRANCH_C, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=TODAY, time="12:00",
                     status="BOOKED"),
        _appointment(APPT_A_PENDING_10, branch=BRANCH_A, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=DAY_10, time="09:00",
                     status="BOOKED"),
        _appointment(APPT_B_PENDING_40, branch=BRANCH_B, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=DAY_40, time="11:00",
                     status="CONFIRMED"),
        _appointment(APPT_C_PENDING_10, branch=BRANCH_C, doctor=DOC_MULTI,
                     patient=PATIENT_ONE, day=DAY_10, time="12:00",
                     status="BOOKED"),
    ]



def _queue_entries():
    """One entry per branch — the entries themselves are never merged."""
    return [
        QueueEntry(id=ENTRY_A_WAITING, organization_id=ORG,
                   branch_id=BRANCH_A, doctor_id=DOC_MULTI, date=TODAY,
                   position=1, token="Q-1", patient_id=PATIENT_ONE,
                   appointment_id=APPT_A_BOOKED, entry_source="appointment",
                   status="waiting", status_history=[], position_history=[]),
        QueueEntry(id=ENTRY_A_COLLEAGUE, organization_id=ORG,
                   branch_id=BRANCH_A, doctor_id=DOC_COLLEAGUE, date=TODAY,
                   position=1, token="Q-3", patient_id=PATIENT_TWO,
                   appointment_id=APPT_A_COLLEAGUE,
                   entry_source="appointment", status="waiting",
                   status_history=[], position_history=[]),
        QueueEntry(id=ENTRY_B_CALLED, organization_id=ORG,
                   branch_id=BRANCH_B, doctor_id=DOC_MULTI, date=TODAY,
                   position=1, token="Q-9", patient_id=PATIENT_ONE,
                   appointment_id=APPT_B_CHECKED_IN,
                   entry_source="appointment", status="called",
                   status_history=[], position_history=[]),
    ]


def _seed(maker):
    session = maker()
    try:
        session.add_all([
            Organization(id=ORG, name="Multi Branch Org", code="DRW3-ORG",
                         timezone="Asia/Dhaka"),
            Organization(id=OTHER_ORG, name="Other Org", code="DRW3-OTHER",
                         timezone="Asia/Dhaka"),
        ])
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="Alpha", code="DRW3-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="Beta", code="DRW3-B"),
            Branch(id=BRANCH_C, organization_id=ORG, name="Gamma", code="DRW3-C"),
            Branch(id=BRANCH_X, organization_id=OTHER_ORG, name="Foreign",
                   code="DRW3-X"),
        ])
        session.add_all([
            Doctor(id=DOC_MULTI, organization_id=ORG, name="Dr Multi",
                   mobile="01700000301"),
            Doctor(id=DOC_COLLEAGUE, organization_id=ORG, name="Dr Colleague",
                   mobile="01700000302"),
            Doctor(id=DOC_SINGLE, organization_id=ORG, name="Dr Single",
                   mobile="01700000303"),
            Doctor(id=DOC_NULL, organization_id=ORG, name="Dr NoStaffBranch",
                   mobile="01700000304"),
            Doctor(id=DOC_TEST, organization_id=OTHER_ORG, name="Dr Foreign",
                   mobile="01700000305"),
        ])
        session.flush()
        # The assignment data R-3 needed already existed — this is it.
        session.add_all([
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_MULTI,
                         branch_id=BRANCH_A, is_primary=True, status="active"),
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_MULTI,
                         branch_id=BRANCH_B, is_primary=False, status="active"),
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_MULTI,
                         branch_id=BRANCH_C, is_primary=False, status="inactive"),
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_COLLEAGUE,
                         branch_id=BRANCH_A, is_primary=True, status="active"),
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_SINGLE,
                         branch_id=BRANCH_B, is_primary=True, status="active"),
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_NULL,
                         branch_id=BRANCH_A, is_primary=True, status="active"),
            # A stale row pointing at another organization's branch.  It must
            # never enter a doctor's permitted set (the tenant key is
            # ``organization_id``, ``.clinerules`` §3).
            DoctorBranch(id=str(uuid.uuid4()), doctor_id=DOC_MULTI,
                         branch_id=BRANCH_X, is_primary=False, status="active"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000301", sex="male"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000302", sex="male"),
        ])
        session.flush()
        session.add_all(_appointments())
        session.flush()
        session.add_all(_queue_entries())
        session.commit()
    finally:
        session.close()



def _user(maker, username, role, *, branch, doctor_id=None, assignments=()):
    """A staff user plus its explicit doctor assignments (PO-RBAC-01)."""
    session = maker()
    try:
        user = StaffUser(id=str(uuid.uuid4()), organization_id=ORG,
                         branch_id=branch, doctor_id=doctor_id,
                         username=username, password_hash="x",
                         display_name=username, role=role, status="active")
        session.add(user)
        session.flush()
        for assigned in assignments:
            session.add(StaffDoctorAssignment(
                id=str(uuid.uuid4()), staff_user_id=user.id,
                doctor_id=assigned, organization_id=ORG, status="active"))
        session.commit()
        return user.id
    finally:
        session.close()


def _token(user_id, role, *, branch=BRANCH_A):
    payload = {"sub": user_id, "org": ORG, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    path = tmp_path_factory.mktemp("doctor-multibranch") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous, modules = _bind(maker)
    try:
        _seed(maker)
        users = {
            "multi": (_user(maker, "drw3_doc_multi", "doctor", branch=BRANCH_A,
                            doctor_id=DOC_MULTI, assignments=[DOC_MULTI]),
                      "doctor", BRANCH_A),
            "single": (_user(maker, "drw3_doc_single", "doctor", branch=BRANCH_B,
                             doctor_id=DOC_SINGLE, assignments=[DOC_SINGLE]),
                       "doctor", BRANCH_B),
            "null_branch": (_user(maker, "drw3_doc_null", "doctor", branch=None,
                                  doctor_id=DOC_NULL, assignments=[DOC_NULL]),
                            "doctor", None),
            "orphan": (_user(maker, "drw3_doc_orphan", "doctor", branch=None),
                       "doctor", None),
            "assistant": (_user(maker, "drw3_assist", "assistant",
                                branch=BRANCH_A, assignments=[DOC_MULTI]),
                          "assistant", BRANCH_A),
            "receptionist": (_user(maker, "drw3_recep", "receptionist",
                                   branch=BRANCH_A),
                             "receptionist", BRANCH_A),
            "org_admin": (_user(maker, "drw3_org_admin", "org_admin",
                                branch=None),
                          "org_admin", None),
        }
        headers = {name: {"Authorization": "Bearer " + _token(uid, role, branch=branch)}
                   for name, (uid, role, branch) in users.items()}
        yield {"maker": maker, "headers": headers, "engine": engine,
               "modules": modules, "users": users}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def appointment_client(world):
    return TestClient(importlib.import_module("appointment.main").app)


@pytest.fixture(scope="module")
def identity_client(world):
    return TestClient(importlib.import_module("identity.main").app)


@pytest.fixture(scope="module")
def organization_client(world):
    return TestClient(importlib.import_module("organization.main").app)



# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get(client, world, path, persona, **params):
    query = "&".join(f"{k}={v}" for k, v in params.items() if v not in (None, ""))
    url = path + ("?" + query if query else "")
    return client.get(url, headers=world["headers"][persona])


def _bearer(token):
    return {"Authorization": "Bearer " + token}


def _switch(identity_client, world, persona, branch_id):
    return identity_client.post("/api/v1/staff/session/branch",
                                headers=world["headers"][persona],
                                json={"branch_id": branch_id})


def _switched_headers(identity_client, world, persona, branch_id):
    """Switch the session and return headers that carry the newly issued token."""
    response = _switch(identity_client, world, persona, branch_id)
    assert response.status_code == 200, response.text
    return _bearer(response.json()["token"])


def _ids(payload):
    return [item["appointment_id"] for item in payload["items"]]


def _audit_rows(world, action, *, org=ORG, attempts=40):
    """Rows in the trail for *action*, waiting for the post-response writer.

    ``common.denial_audit`` records a denied request **after** the response has
    been sent, in a worker thread, so a denial row may land a moment later.  Every
    other row (``session.branch.switched``) is written inside the request.  The
    wait is bounded and fails rather than silently returning nothing.
    """
    for _ in range(attempts):
        session = world["maker"]()
        try:
            rows = (session.query(AuditEvent)
                    .filter(AuditEvent.action == action,
                            AuditEvent.organization_id == org)
                    .all())
        finally:
            session.close()
        if rows:
            return rows
        time.sleep(0.05)
    raise AssertionError(f"no {action} audit row was written for {org}")


def _set_assignment_status(world, doctor_id, branch_id, status):
    """Set one assignment's status — the revocation act this module tests."""
    session = world["maker"]()
    try:
        row = (session.query(DoctorBranch)
               .filter(DoctorBranch.doctor_id == doctor_id,
                       DoctorBranch.branch_id == branch_id)
               .first())
        assert row is not None, (doctor_id, branch_id)
        row.status = status
        session.commit()
    finally:
        session.close()


def _permitted(organization_client, world, persona):
    response = _get(organization_client, world, "/api/v1/me/branches", persona)
    assert response.status_code == 200, response.text
    body = response.json()
    assert isinstance(body, list), body
    return body



# ---------------------------------------------------------------------------
# 1. The permitted set — what the picker is offered, computed by the server
# ---------------------------------------------------------------------------

def test_a_multi_branch_doctor_is_offered_only_their_active_assignments(
        world, organization_client):
    rows = _permitted(organization_client, world, "multi")
    ids = [row["id"] for row in rows]
    # Alpha and Beta are active assignments; the staff record also holds Alpha.
    assert ids == [BRANCH_A, BRANCH_B], ids
    # Gamma's assignment is inactive and must not be offered.
    assert BRANCH_C not in ids
    # Another organization's branch never enters the set, even with a stale row.
    assert BRANCH_X not in ids
    by_id = {row["id"]: row for row in rows}
    assert by_id[BRANCH_A]["is_primary"] is True, by_id[BRANCH_A]
    assert by_id[BRANCH_B]["is_primary"] is False, by_id[BRANCH_B]
    assert by_id[BRANCH_A]["source"] == "doctor_branch", by_id[BRANCH_A]
    assert by_id[BRANCH_A]["is_staff_branch"] is True, by_id[BRANCH_A]
    assert by_id[BRANCH_A]["name"] == "Alpha", by_id[BRANCH_A]


def test_a_single_branch_doctor_is_offered_exactly_one_branch(
        world, organization_client):
    rows = _permitted(organization_client, world, "single")
    assert [row["id"] for row in rows] == [BRANCH_B], rows
    assert rows[0]["is_primary"] is True, rows[0]


def test_a_doctor_without_a_staff_branch_is_offered_their_assignment(
        world, organization_client):
    rows = _permitted(organization_client, world, "null_branch")
    assert [row["id"] for row in rows] == [BRANCH_A], rows
    assert rows[0]["is_staff_branch"] is False, rows[0]


def test_an_unassigned_doctor_is_offered_nothing(world, organization_client):
    assert _permitted(organization_client, world, "orphan") == []


def test_a_receptionist_and_an_assistant_keep_their_own_branch(
        world, organization_client):
    """Q-3 is unanswered: no non-doctor staff member is offered a second branch.

    The assistant is assigned to a doctor who works in two branches, and still
    reads one branch.  Offering more would be a product decision this package was
    not given, and would need either a migration or a grant-only arrangement.
    """
    assert [row["id"] for row in _permitted(organization_client, world, "receptionist")] \
        == [BRANCH_A]
    assert [row["id"] for row in _permitted(organization_client, world, "assistant")] \
        == [BRANCH_A]


def test_an_org_admin_is_offered_the_whole_organization(world, organization_client):
    ids = [row["id"] for row in _permitted(organization_client, world, "org_admin")]
    assert ids == [BRANCH_A, BRANCH_B, BRANCH_C], ids
    assert BRANCH_X not in ids, "another organization's branch was offered"


def test_the_permitted_list_carries_no_credential_material(
        world, organization_client):
    for row in _permitted(organization_client, world, "multi"):
        for key in ("password_hash", "token", "secret", "password"):
            assert key not in row, row




# ---------------------------------------------------------------------------
# 2. The branch-selection act — validated server-side, then a new token
# ---------------------------------------------------------------------------

def test_switching_reissues_the_token_for_the_chosen_branch(world, identity_client):
    response = _switch(identity_client, world, "multi", BRANCH_B)
    assert response.status_code == 200, response.text
    body = response.json()
    claims = jwt.decode(body["token"], _SECRET, algorithms=[_ALGO])
    assert claims["branch"] == BRANCH_B, claims
    assert claims["org"] == ORG and claims["role"] == "doctor", claims
    assert body["active_branch_id"] == BRANCH_B, body
    assert [row["id"] for row in body["permitted_branches"]] == [BRANCH_A, BRANCH_B]
    # The *session* moved, not the person: the staff record is untouched.
    assert body["user"]["branch_id"] == BRANCH_A, body["user"]


def test_a_branch_outside_the_permitted_set_is_the_unknown_404(world, identity_client):
    """An inactive assignment, a foreign branch and an unknown id answer alike."""
    bodies = []
    for target in (BRANCH_C, BRANCH_X, "drw3-no-such-branch"):
        response = _switch(identity_client, world, "multi", target)
        assert response.status_code == 404, (target, response.text)
        bodies.append(response.text)
    assert len(set(bodies)) == 1, bodies
    assert bodies[0] == '{"detail":"not found"}', bodies[0]


def test_a_receptionist_cannot_switch_to_another_branch(world, identity_client):
    """Q-3: a non-doctor's permitted set is one branch, so a switch is refused."""
    response = _switch(identity_client, world, "receptionist", BRANCH_B)
    assert response.status_code == 404, response.text


def test_an_unassigned_doctor_cannot_switch_to_any_branch(world, identity_client):
    response = _switch(identity_client, world, "orphan", BRANCH_A)
    assert response.status_code == 404, response.text


def test_a_blank_branch_is_rejected_rather_than_defaulted(world, identity_client):
    response = identity_client.post("/api/v1/staff/session/branch",
                                    headers=world["headers"]["multi"],
                                    json={"branch_id": "  "})
    assert response.status_code == 422, response.text


def test_a_successful_switch_is_audited_with_both_branches(world, identity_client):
    response = _switch(identity_client, world, "multi", BRANCH_B)
    assert response.status_code == 200, response.text
    rows = _audit_rows(world, "session.branch.switched")
    row = rows[-1]
    assert row.service == "identity", row.service
    assert row.target_type == "staff_user", row.target_type
    assert row.branch_id == BRANCH_B, row.branch_id
    assert row.before == {"branch_id": BRANCH_A}, row.before
    assert row.after == {"branch_id": BRANCH_B}, row.after
    assert row.actor_role == "doctor", row.actor_role


def test_switching_to_the_branch_already_active_writes_no_row(world, identity_client):
    before = len(_audit_rows(world, "session.branch.switched"))
    response = _switch(identity_client, world, "single", BRANCH_B)
    assert response.status_code == 200, response.text
    after = len(_audit_rows(world, "session.branch.switched"))
    assert after == before, "a no-op switch wrote an audit row"


def test_a_refused_switch_is_recorded_as_a_denial(world, identity_client):
    before = len(_audit_rows(world, "request.denied"))
    response = _switch(identity_client, world, "multi", BRANCH_C)
    assert response.status_code == 404, response.text
    rows = _audit_rows(world, "request.denied")
    assert len(rows) > before, "the refusal was not recorded"
    matching = [row for row in rows
                if row.target_id == "POST /api/v1/staff/session/branch"]
    assert matching, [(row.target_id, row.after) for row in rows]
    assert matching[-1].after.get("status") == 404, matching[-1].after



# ---------------------------------------------------------------------------
# 2b. VS-04-FU-01 (C1) — the switched branch claim survives role resolution
# ---------------------------------------------------------------------------

def test_a_switched_session_carries_the_validated_branch_claim(world, identity_client):
    """The re-issued token is marked as a *chosen* session branch."""
    from common.auth import SWITCHED_BRANCH_CLAIM

    response = _switch(identity_client, world, "multi", BRANCH_B)
    assert response.status_code == 200, response.text
    claims = jwt.decode(response.json()["token"], _SECRET, algorithms=[_ALGO])
    assert claims.get(SWITCHED_BRANCH_CLAIM) is True, claims
    assert claims["branch"] == BRANCH_B


def test_role_resolution_keeps_the_doctor_branch_after_a_switch(
        world, identity_client, appointment_client):
    """The effective-role resolver must not override DR-WORK-03's choice."""
    switched = _switched_headers(identity_client, world, "multi", BRANCH_B)
    body_b = appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                    headers=switched).json()
    assert body_b["scoped_branch_id"] == BRANCH_B, body_b["scoped_branch_id"]
    assert _ids(body_b) == [APPT_B_CHECKED_IN], body_b["items"]
    # A plain login session still resolves to the staff record's branch.
    login = _get(appointment_client, world, "/api/v1/worklist/day", "multi",
                 date=TODAY).json()
    assert login["scoped_branch_id"] == BRANCH_A


def test_a_branch_claim_without_a_switch_is_not_honoured(
        world, appointment_client):
    """The branch claim of a plain token is advisory; the record decides."""
    uid, role, _branch = world["users"]["assistant"]
    forged = _token(uid, role, branch=BRANCH_B)
    response = appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                      headers=_bearer(forged))
    assert response.status_code == 200, response.text
    assert response.json()["scoped_branch_id"] == BRANCH_A, (
        "a hand-written branch claim must not move the session")


# ---------------------------------------------------------------------------
# 3. A switched token confines every read to that one branch
# ---------------------------------------------------------------------------

def test_a_switched_token_reads_only_that_branch(world, identity_client,
                                                 appointment_client):
    headers = _switched_headers(identity_client, world, "multi", BRANCH_B)
    response = appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                      headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert _ids(body) == [APPT_B_CHECKED_IN], body["items"]
    assert body["scoped_branch_id"] == BRANCH_B, body["scoped_branch_id"]
    # The queue of the day is that branch's queue, and only that one.
    assert body["queue"]["called"] == 1, body["queue"]
    assert body["queue"]["waiting"] == 0, body["queue"]


def test_the_same_doctor_in_branch_a_reads_branch_a(world, appointment_client):
    body = _get(appointment_client, world, "/api/v1/worklist/day", "multi",
                date=TODAY).json()
    assert sorted(_ids(body)) == sorted([APPT_A_BOOKED, APPT_A_CONFIRMED]), body["items"]
    assert APPT_B_CHECKED_IN not in _ids(body), "another branch leaked"
    assert APPT_A_COLLEAGUE not in _ids(body), "a colleague's row leaked"
    assert body["scoped_branch_id"] == BRANCH_A, body["scoped_branch_id"]


def test_the_pending_totals_follow_the_session(world, identity_client,
                                               appointment_client):
    headers_b = _switched_headers(identity_client, world, "multi", BRANCH_B)
    body_b = appointment_client.get("/api/v1/worklist/upcoming",
                                    headers=headers_b).json()
    assert body_b["total"] == 1, body_b
    assert [row["branch_id"] for row in body_b["by_branch"]] == [BRANCH_B], body_b
    body_a = _get(appointment_client, world, "/api/v1/worklist/upcoming",
                  "multi").json()
    # Alpha's pending work: today's BOOKED and CONFIRMED bookings are *not yet
    # history* (``common.appointment_view.PENDING_STATUSES``), plus the one ten
    # days out — three, not one.
    assert body_a["total"] == 3, body_a
    assert [row["branch_id"] for row in body_a["by_branch"]] == [BRANCH_A], body_a


def test_a_permitted_branch_is_still_a_404_from_another_session(
        world, identity_client, appointment_client):
    """Permitted to *choose* is not permitted to read in the same request.

    The picker offers Alpha and Beta, and a session still works in exactly one of
    them: naming the other is the same non-disclosing 404 DR-SCOPE-01/02 give.
    """
    response = appointment_client.get(
        f"/api/v1/worklist/day?date={TODAY}&branch_id={BRANCH_B}",
        headers=world["headers"]["multi"])
    assert response.status_code == 404, response.text
    headers_b = _switched_headers(identity_client, world, "multi", BRANCH_B)
    response = appointment_client.get(
        f"/api/v1/worklist/day?date={TODAY}&branch_id={BRANCH_A}",
        headers=headers_b)
    assert response.status_code == 404, response.text


# ---------------------------------------------------------------------------
# 4. Revocation — the assignment, not the token, is the authority
# ---------------------------------------------------------------------------

def test_revoking_the_assignment_ends_the_switched_session(
        world, identity_client, appointment_client, organization_client):
    headers_b = _switched_headers(identity_client, world, "multi", BRANCH_B)
    assert appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                  headers=headers_b).status_code == 200
    _set_assignment_status(world, DOC_MULTI, BRANCH_B, "inactive")
    try:
        response = appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                          headers=headers_b)
        assert response.status_code == 403, response.text
        assert "branch" in response.text, response.text
        # The default session (branch Alpha) is unaffected.
        assert appointment_client.get(
            f"/api/v1/worklist/day?date={TODAY}",
            headers=world["headers"]["multi"]).status_code == 200
        # …and Beta is no longer offered, so no new session can hold it.
        ids = [row["id"] for row in _permitted(organization_client, world, "multi")]
        assert ids == [BRANCH_A], ids
        assert _switch(identity_client, world, "multi", BRANCH_B).status_code == 404
    finally:
        _set_assignment_status(world, DOC_MULTI, BRANCH_B, "active")
    # Restored: the same token works again — nothing was invalidated for ever.
    assert appointment_client.get(f"/api/v1/worklist/day?date={TODAY}",
                                  headers=headers_b).status_code == 200


# ---------------------------------------------------------------------------
# 5. The all-branches overview — read-only, figures separate, never merged
# ---------------------------------------------------------------------------

def _overview(appointment_client, world, persona):
    response = _get(appointment_client, world, "/api/v1/worklist/branches", persona)
    assert response.status_code == 200, response.text
    return response.json()


def test_the_overview_keeps_each_branch_separate(world, appointment_client):
    body = _overview(appointment_client, world, "multi")
    assert body["read_only"] is True and body["actionable"] is False, body
    assert body["active_branch_id"] == BRANCH_A, body["active_branch_id"]
    assert body["doctor_scope"] == [DOC_MULTI], body["doctor_scope"]
    rows = {row["branch_id"]: row for row in body["branches"]}
    # Gamma is not permitted (inactive assignment), so it is not a row at all.
    assert set(rows) == {BRANCH_A, BRANCH_B}, list(rows)
    alpha, beta = rows[BRANCH_A], rows[BRANCH_B]
    assert alpha["today_total"] == 2, alpha
    assert alpha["counts"]["scheduled"] == 1, alpha["counts"]
    assert alpha["counts"]["confirmed"] == 1, alpha["counts"]
    # The colleague's queued entry is at Alpha too, and is not the doctor's.
    assert alpha["queue"]["waiting"] == 1, alpha["queue"]
    assert beta["today_total"] == 1, beta
    assert beta["counts"]["checked_in"] == 1, beta["counts"]
    assert beta["queue"]["called"] == 1, beta["queue"]
    assert alpha["is_primary"] is True and alpha["is_active_branch"] is True, alpha
    assert beta["is_primary"] is False and beta["is_active_branch"] is False, beta
    assert [row["days"] for row in alpha["pending_windows"]] == [7, 30, 90]
    assert [row["count"] for row in alpha["pending_windows"]] == [2, 3, 3], alpha
    assert [row["count"] for row in beta["pending_windows"]] == [0, 0, 1], beta


def test_the_overview_totals_sum_figures_and_nothing_else(world, appointment_client):
    body = _overview(appointment_client, world, "multi")
    totals = body["totals"]
    assert totals["today_total"] == 3, totals
    assert totals["counts"]["scheduled"] == 1, totals["counts"]
    assert totals["counts"]["confirmed"] == 1, totals["counts"]
    assert totals["counts"]["checked_in"] == 1, totals["counts"]
    assert totals["queue"]["waiting"] == 1, totals["queue"]
    assert totals["queue"]["called"] == 1, totals["queue"]
    assert totals["pending_total"] == 4, totals
    assert [row["count"] for row in totals["pending_windows"]] == [2, 3, 4], totals
    # The rows and the totals describe the same data.
    assert totals["today_total"] == sum(row["today_total"]
                                        for row in body["branches"])


def test_the_overview_carries_no_patient_data(world, appointment_client):
    """Aggregating must not become a back door into another branch's patients."""
    import json
    body = _overview(appointment_client, world, "multi")
    text = json.dumps(body)
    for needle in (PATIENT_ONE, PATIENT_TWO, "Rahim Uddin", "Karim Uddin",
                   "01800000301"):
        assert needle not in text, needle


def test_the_overview_is_refused_for_an_unassigned_doctor(world, appointment_client):
    response = _get(appointment_client, world, "/api/v1/worklist/branches", "orphan")
    assert response.status_code == 403, response.text
    assert "doctor scope" in response.text, response.text


def test_the_overview_for_an_org_admin_covers_the_organization(
        world, appointment_client):
    body = _overview(appointment_client, world, "org_admin")
    assert body["doctor_scope"] is None, body["doctor_scope"]
    ids = [row["branch_id"] for row in body["branches"]]
    assert ids == [BRANCH_A, BRANCH_B, BRANCH_C], ids
    gamma = body["branches"][2]
    assert gamma["today_total"] == 1, gamma       # the appointment nobody else sees


def test_the_overview_for_a_receptionist_reads_their_own_branch(
        world, appointment_client):
    body = _overview(appointment_client, world, "receptionist")
    assert [row["branch_id"] for row in body["branches"]] == [BRANCH_A], body
    # Everybody's Alpha work, because a receptionist holds no doctor scope.
    assert body["branches"][0]["today_total"] == 3, body["branches"][0]


# ---------------------------------------------------------------------------
# 6. Regressions — DR-SCOPE-01 and DR-WORK-01 semantics are unchanged
# ---------------------------------------------------------------------------

def test_dr_scope_01_still_confines_a_doctor_to_their_own_rows(
        world, appointment_client):
    body = _get(appointment_client, world, "/api/v1/worklist/day", "multi",
                date=TODAY).json()
    assert APPT_A_COLLEAGUE not in _ids(body), "a colleague's appointment leaked"
    response = _get(appointment_client, world, "/api/v1/worklist/day", "multi",
                    date=TODAY, doctor_id=DOC_COLLEAGUE)
    assert response.status_code == 404, response.text


def test_dr_work_01_counts_still_match_the_dashboard(world, appointment_client):
    body = _get(appointment_client, world, "/api/v1/worklist/day", "multi",
                date=TODAY).json()
    dashboard = _get(appointment_client, world, "/api/v1/dashboard/today",
                     "multi", date=TODAY).json()
    for key in ("scheduled", "confirmed", "checked_in", "in_queue",
                "in_consultation", "completed", "cancelled", "no_show",
                "rescheduled"):
        assert body["counts"][key] == dashboard[key], (key, body["counts"], dashboard)
    assert body["day_total"] == dashboard["total"], (body["day_total"], dashboard)
    assert body["queue"] == dashboard["queue"], (body["queue"], dashboard["queue"])

