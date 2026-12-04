"""O-DRW03-2 — the organization-wide dashboard, and the boundary it must not cross.

What this proves
----------------
The Product Owner approved O-DRW03-2 on 2026-12-04: the dashboard opens
**organization-wide** for an organization-wide role, a branch selector narrows it,
the active scope is stated by the server, and every figure — tiles, the day list,
the upcoming totals and the queue summary — follows that one scope.  Four things
are pinned here against the real dependency chain (token → role → capability →
tenant/branch/doctor scope):

* an ``org_admin`` naming no branch is answered for **every branch of its own
  organization**, and the payload says so (``scope: "organization"``);
* naming one branch narrows every figure to it, and the payload says *that*;
* a **branch-scoped** role gets its own branch whether or not it names one — the
  organization-wide default is a property of the role, not of the request;
* a **named branch that is not this organization's** is the non-disclosing
  **404**, byte-identical to the answer an unknown branch gets, on ``/today``,
  ``/period``, ``/audit``, ``/day`` and ``/upcoming`` alike — never a `200` full
  of zeros, which is what ``require_branch_access`` returned for an ``org_admin``
  before the membership check existed.

A second organization is seeded with its own branch, doctor and appointments so
"the scope is the whole organization" cannot be satisfied by "the scope is
everything in the table".

How it runs without touching a real database
--------------------------------------------
The disposable-SQLite approach of ``test_doctor_multibranch``: every service
module's ``SessionFactory`` is bound to a scratch file built from the product's own
metadata, real JWTs are minted from real ``staff_users`` rows, and requests travel
the production chain.  ``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are never
opened (``.clinerules`` §13.5).

What it does not prove
----------------------
SQLite is not PostgreSQL, and no browser ran here: the rendered scope line and the
live demonstration are reported separately.  The frontend half of this work package
is ``frontend/tests/dashboard-org-scope.test.mjs``.
"""

import importlib
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import jwt                                                             # noqa: E402
import pytest                                                          # noqa: E402
from fastapi.testclient import TestClient                              # noqa: E402
from sqlalchemy import create_engine                                   # noqa: E402
from sqlalchemy.orm import sessionmaker                                 # noqa: E402

from common.auth import _ALGO, _SECRET                                  # noqa: E402
from common.models import (Appointment, Branch, Doctor, Organization,   # noqa: E402
                           Patient, QueueEntry, StaffDoctorAssignment,
                           StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "odrw2-org"
OTHER_ORG = "odrw2-other-org"

BRANCH_HQ = "odrw2-br-hq"          # the organization's head office
BRANCH_UTTARA = "odrw2-br-uttara"  # its second branch — where today's work is
BRANCH_FOREIGN = "odrw2-br-x"      # another organization's branch

DOC_HQ = "odrw2-doc-hq"
DOC_UTTARA = "odrw2-doc-uttara"
DOC_FOREIGN = "odrw2-doc-x"

PATIENT_ONE = "odrw2-pat-1"
PATIENT_TWO = "odrw2-pat-2"
PATIENT_FOREIGN = "odrw2-pat-x"    # the other organization's patient

#: The facility "today": the seeded organization runs on Asia/Dhaka, and the
#: dashboard counts the organization's own day (BR §8), so the fixture's day is
#: derived the same way the route derives it rather than from the UTC date.
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()
DAY_10 = TODAY + timedelta(days=10)
DAY_40 = TODAY + timedelta(days=40)

APPT_HQ_BOOKED = "odrw2-hq-1"
APPT_HQ_COMPLETED = "odrw2-hq-2"
APPT_UTTARA_BOOKED = "odrw2-ut-1"
APPT_UTTARA_CONFIRMED = "odrw2-ut-2"
APPT_UTTARA_QUEUED = "odrw2-ut-3"
APPT_UTTARA_PENDING_10 = "odrw2-ut-4"
APPT_HQ_PENDING_40 = "odrw2-hq-3"
APPT_FOREIGN = "odrw2-fx-1"

ENTRY_UTTARA_WAITING = "odrw2-q1"
ENTRY_HQ_CALLED = "odrw2-q2"

#: The services whose ``SessionFactory`` must point at the scratch database.
_BIND_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "common.tracking_tokens", "scheduling.sessions", "queuing.main",
    "patient.main", "appointment.main", "appointment.dashboard",
    "appointment.worklist",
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


def _appointment(appt_id, *, org=ORG, branch, doctor, patient, day, time,
                 status, source="reception"):
    return Appointment(
        id=appt_id, organization_id=org, branch_id=branch,
        patient_id=patient, doctor_id=doctor, appointment_date=day,
        start_time=time, status=status, appointment_type="scheduled",
        booking_source=source, token_number=appt_id.upper())


def _appointments():
    """Today across two branches, pending work in both, and one foreign row."""
    return [
        _appointment(APPT_HQ_BOOKED, branch=BRANCH_HQ, doctor=DOC_HQ,
                     patient=PATIENT_ONE, day=TODAY, time="09:00",
                     status="BOOKED"),
        _appointment(APPT_HQ_COMPLETED, branch=BRANCH_HQ, doctor=DOC_HQ,
                     patient=PATIENT_ONE, day=TODAY, time="10:00",
                     status="COMPLETED"),
        _appointment(APPT_UTTARA_BOOKED, branch=BRANCH_UTTARA, doctor=DOC_UTTARA,
                     patient=PATIENT_TWO, day=TODAY, time="09:15",
                     status="BOOKED"),
        _appointment(APPT_UTTARA_CONFIRMED, branch=BRANCH_UTTARA,
                     doctor=DOC_UTTARA, patient=PATIENT_TWO, day=TODAY,
                     time="09:45", status="CONFIRMED"),
        _appointment(APPT_UTTARA_QUEUED, branch=BRANCH_UTTARA,
                     doctor=DOC_UTTARA, patient=PATIENT_TWO, day=TODAY,
                     time="11:00", status="IN_QUEUE"),
        _appointment(APPT_UTTARA_PENDING_10, branch=BRANCH_UTTARA,
                     doctor=DOC_UTTARA, patient=PATIENT_TWO, day=DAY_10,
                     time="09:00", status="BOOKED"),
        _appointment(APPT_HQ_PENDING_40, branch=BRANCH_HQ, doctor=DOC_HQ,
                     patient=PATIENT_ONE, day=DAY_40, time="10:00",
                     status="CONFIRMED"),
        # Another tenant's appointment, on the same day.  An organization-wide
        # read of ORG must never count it.
        _appointment(APPT_FOREIGN, org=OTHER_ORG, branch=BRANCH_FOREIGN,
                     doctor=DOC_FOREIGN, patient=PATIENT_FOREIGN, day=TODAY,
                     time="12:00", status="BOOKED"),
    ]


def _queue_entries():
    """One waiting entry in Uttara and one called entry at HQ."""
    return [
        QueueEntry(id=ENTRY_UTTARA_WAITING, organization_id=ORG,
                   branch_id=BRANCH_UTTARA, doctor_id=DOC_UTTARA, date=TODAY,
                   position=1, token="Q-1", patient_id=PATIENT_TWO,
                   appointment_id=APPT_UTTARA_QUEUED,
                   entry_source="appointment", status="waiting",
                   status_history=[], position_history=[]),
        QueueEntry(id=ENTRY_HQ_CALLED, organization_id=ORG,
                   branch_id=BRANCH_HQ, doctor_id=DOC_HQ, date=TODAY,
                   position=1, token="Q-2", patient_id=PATIENT_ONE,
                   appointment_id=None, entry_source="walk_in",
                   status="called", status_history=[], position_history=[]),
    ]


def _seed(maker):
    session = maker()
    try:
        session.add_all([
            Organization(id=ORG, name="Org Wide Org", code="ODRW2-ORG",
                         timezone="Asia/Dhaka"),
            Organization(id=OTHER_ORG, name="Other Org", code="ODRW2-OTHER",
                         timezone="Asia/Dhaka"),
        ])
        session.add_all([
            Branch(id=BRANCH_HQ, organization_id=ORG, name="Head Office",
                   code="ODRW2-HQ"),
            Branch(id=BRANCH_UTTARA, organization_id=ORG, name="Uttara Branch",
                   code="ODRW2-UT"),
            Branch(id=BRANCH_FOREIGN, organization_id=OTHER_ORG, name="Foreign",
                   code="ODRW2-X"),
        ])
        session.add_all([
            Doctor(id=DOC_HQ, organization_id=ORG, name="Dr HQ",
                   mobile="01700000401"),
            Doctor(id=DOC_UTTARA, organization_id=ORG, name="Dr Uttara",
                   mobile="01700000402"),
            Doctor(id=DOC_FOREIGN, organization_id=OTHER_ORG, name="Dr Foreign",
                   mobile="01700000403"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000401", sex="male"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000402", sex="male"),
            Patient(id=PATIENT_FOREIGN, organization_id=OTHER_ORG,
                    name="Foreign Patient", mobile="01800000403", sex="male"),
        ])
        session.flush()
        session.add_all(_appointments())
        session.flush()
        session.add_all(_queue_entries())
        session.commit()
    finally:
        session.close()


def _user(maker, username, role, *, org=ORG, branch=None, doctor_id=None,
          assignments=()):
    """A staff user plus its explicit doctor assignments (PO-RBAC-01)."""
    session = maker()
    try:
        user = StaffUser(id=str(uuid.uuid4()), organization_id=org,
                         branch_id=branch, doctor_id=doctor_id,
                         username=username, password_hash="x",
                         display_name=username, role=role, status="active")
        session.add(user)
        session.flush()
        for assigned in assignments:
            session.add(StaffDoctorAssignment(
                id=str(uuid.uuid4()), staff_user_id=user.id,
                doctor_id=assigned, organization_id=org, status="active"))
        session.commit()
        return user.id
    finally:
        session.close()


def _token(user_id, role, *, org=ORG, branch=BRANCH_HQ):
    payload = {"sub": user_id, "org": org, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, real tokens, and every service bound to it."""
    path = tmp_path_factory.mktemp("dashboard-org-scope") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous, modules = _bind(maker)
    try:
        _seed(maker)
        users = {
            # The live defect's principal: an organization-wide role whose staff
            # record *and* token still carry one branch.  Naming no branch must be
            # answered for the whole organization.
            "org_admin": (_user(maker, "odrw2_org_admin", "org_admin",
                                branch=BRANCH_HQ), "org_admin", BRANCH_HQ),
            "branch_admin": (_user(maker, "odrw2_branch_admin", "branch_admin",
                                   branch=BRANCH_HQ), "branch_admin", BRANCH_HQ),
            "receptionist": (_user(maker, "odrw2_recep", "receptionist",
                                   branch=BRANCH_HQ), "receptionist", BRANCH_HQ),
            "doctor": (_user(maker, "odrw2_doc", "doctor", branch=BRANCH_UTTARA,
                             doctor_id=DOC_UTTARA, assignments=[DOC_UTTARA]),
                       "doctor", BRANCH_UTTARA),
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
def client(world):
    return TestClient(importlib.import_module("appointment.main").app)


def _get(client, world, path, persona, **params):
    query = "&".join(f"{k}={v}" for k, v in params.items() if v not in (None, ""))
    return client.get(path + ("?" + query if query else ""),
                      headers=world["headers"][persona])


# ---------------------------------------------------------------------------
# The organization-wide default (O-DRW03-2)
# ---------------------------------------------------------------------------

class TestOrganizationWideDefault:
    def test_an_org_admin_naming_no_branch_is_answered_for_the_organization(
            self, client, world):
        """The 0-vs-30 defect: five of today's appointments sit in **two** branches.

        The principal's staff record and token both carry Head Office — the live
        shape — and naming no branch must still be the whole organization.
        """
        body = _get(client, world, "/api/v1/dashboard/today", "org_admin").json()
        assert body["scope"] == "organization", body
        assert body["scoped_branch_id"] == "", (
            "an org-wide read names no single branch — that is what makes it org-wide")
        assert body["total"] == 5, body
        assert body["completed"] == 1, body

    def test_the_organization_view_stops_at_the_tenant_boundary(self, client, world):
        """Six appointments exist today; five are this organization's."""
        body = _get(client, world, "/api/v1/dashboard/today", "org_admin").json()
        assert body["total"] == 5, (
            "another organization's appointment was counted: " + str(body["total"]))
        branches = _get(client, world, "/api/v1/worklist/branches", "org_admin").json()
        assert sorted(row["branch_id"] for row in branches["branches"]) == sorted(
            [BRANCH_HQ, BRANCH_UTTARA]), branches["branches"]
        assert branches["totals"]["today_total"] == 5, branches["totals"]

    def test_a_branch_narrows_every_figure_and_says_so(self, client, world):
        body = _get(client, world, "/api/v1/dashboard/today", "org_admin",
                    branch_id=BRANCH_UTTARA).json()
        assert body["scope"] == "branch", body
        assert body["scoped_branch_id"] == BRANCH_UTTARA
        assert body["total"] == 3, body
        assert body["in_queue"] == 1, body

    def test_the_queue_summary_follows_the_scope(self, client, world):
        org = _get(client, world, "/api/v1/dashboard/today", "org_admin").json()
        assert org["queue"]["waiting"] == 1, org["queue"]
        assert org["queue"]["called"] == 1, org["queue"]
        assert org["queue"]["active"] == 2, org["queue"]

        hq = _get(client, world, "/api/v1/dashboard/today", "org_admin",
                  branch_id=BRANCH_HQ).json()
        assert hq["queue"]["waiting"] == 0, hq["queue"]
        assert hq["queue"]["called"] == 1, hq["queue"]
        assert hq["queue"]["active"] == 1, hq["queue"]

    def test_the_period_figures_follow_the_scope(self, client, world):
        frm = (TODAY - timedelta(days=1)).isoformat()
        args = dict(from_date=frm, to_date=TODAY.isoformat())
        org = _get(client, world, "/api/v1/dashboard/period", "org_admin", **args).json()
        assert org["total"] == 5, org
        branch = _get(client, world, "/api/v1/dashboard/period", "org_admin",
                      branch_id=BRANCH_UTTARA, **args).json()
        assert branch["total"] == 3, branch

    def test_the_activity_panel_follows_the_scope(self, client, world):
        from common.audit import record_audit
        session = world["maker"]()
        try:
            for branch_id, action in ((BRANCH_HQ, "queue.call"),
                                      (BRANCH_UTTARA, "queue.complete")):
                record_audit(session, service="queuing", org_id=ORG,
                             branch_id=branch_id, action=action,
                             target_type="queue_entry", target_id=branch_id,
                             actor_id="odrw2-auditor", actor_role="org_admin")
            session.commit()
        finally:
            session.close()
        org = _get(client, world, "/api/v1/dashboard/audit", "org_admin").json()
        assert sorted(row["branch_id"] for row in org) == [BRANCH_HQ, BRANCH_UTTARA]
        branch = _get(client, world, "/api/v1/dashboard/audit", "org_admin",
                      branch_id=BRANCH_UTTARA).json()
        assert [row["action"] for row in branch] == ["queue.complete"]


# ---------------------------------------------------------------------------
# The tenant boundary for a named branch (§3 — non-disclosing 404, never 200/0)
# ---------------------------------------------------------------------------

class TestTenantBoundary:
    def test_another_organisations_branch_is_refused_on_the_dashboard(
            self, client, world):
        response = _get(client, world, "/api/v1/dashboard/today", "org_admin",
                        branch_id=BRANCH_FOREIGN)
        assert response.status_code == 404, response.text
        assert response.json()["detail"] == "not found"

    def test_the_refusal_cannot_be_told_from_an_unknown_branch(self, client, world):
        """Byte-identical bodies: no existence oracle across tenants (§3)."""
        foreign = _get(client, world, "/api/v1/dashboard/today", "org_admin",
                       branch_id=BRANCH_FOREIGN)
        unknown = _get(client, world, "/api/v1/dashboard/today", "org_admin",
                       branch_id="odrw2-no-such-branch")
        assert foreign.status_code == unknown.status_code == 404
        assert foreign.content == unknown.content

    def test_the_period_and_activity_panels_refuse_it_too(self, client, world):
        frm = (TODAY - timedelta(days=1)).isoformat()
        period = _get(client, world, "/api/v1/dashboard/period", "org_admin",
                      branch_id=BRANCH_FOREIGN, from_date=frm,
                      to_date=TODAY.isoformat())
        assert period.status_code == 404, period.text
        audit = _get(client, world, "/api/v1/dashboard/audit", "org_admin",
                     branch_id=BRANCH_FOREIGN)
        assert audit.status_code == 404, audit.text

    def test_the_day_list_and_upcoming_refuse_it_too(self, client, world):
        day = _get(client, world, "/api/v1/worklist/day", "org_admin",
                   branch_id=BRANCH_FOREIGN, date=TODAY.isoformat())
        assert day.status_code == 404, day.text
        upcoming = _get(client, world, "/api/v1/worklist/upcoming", "org_admin",
                        branch_id=BRANCH_FOREIGN)
        assert upcoming.status_code == 404, upcoming.text

    def test_no_foreign_figure_reaches_an_organization_wide_read(self, client, world):
        """The other tenant's row is visible to *its* organization, never to ours."""
        ours = _get(client, world, "/api/v1/dashboard/today", "org_admin").json()
        assert ours["total"] == 5
        assert APPT_FOREIGN not in [
            row["appointment_id"]
            for row in _get(client, world, "/api/v1/worklist/day", "org_admin",
                            date=TODAY.isoformat()).json()["items"]]


# ---------------------------------------------------------------------------
# Branch-scoped roles: the organization-wide default is a role property
# ---------------------------------------------------------------------------

class TestBranchScopedRoles:
    @pytest.mark.parametrize("persona", ["branch_admin", "receptionist"])
    def test_a_branch_scoped_role_is_confined_even_when_it_names_none(
            self, client, world, persona):
        body = _get(client, world, "/api/v1/dashboard/today", persona).json()
        assert body["scope"] == "branch", body
        assert body["scoped_branch_id"] == BRANCH_HQ, (
            "omitting branch_id must narrow to the caller's own branch, never widen")
        assert body["total"] == 2, body

    def test_a_branch_user_naming_another_branch_of_its_own_org_is_a_404(
            self, client, world):
        response = _get(client, world, "/api/v1/dashboard/today", "receptionist",
                        branch_id=BRANCH_UTTARA)
        assert response.status_code == 404, response.text

    def test_a_doctor_still_reads_only_their_own_day(self, client, world):
        body = _get(client, world, "/api/v1/dashboard/today", "doctor").json()
        assert body["scope"] == "branch", body
        assert body["scoped_branch_id"] == BRANCH_UTTARA, body
        assert body["doctor_scope"] == [DOC_UTTARA], (
            "BR §7.4/§8.5: the doctor's day is their own, branch-wide or not")
        assert body["total"] == 3, body
        # Another branch is still the non-disclosing 404 the doctor got before.
        other = _get(client, world, "/api/v1/dashboard/today", "doctor",
                     branch_id=BRANCH_HQ)
        assert other.status_code == 404, other.text

    def test_the_day_list_follows_the_same_rules(self, client, world):
        org = _get(client, world, "/api/v1/worklist/day", "org_admin",
                   date=TODAY.isoformat()).json()
        assert org["scope"] == "organization", org["scope"]
        assert org["day_total"] == 5, org
        branch = _get(client, world, "/api/v1/worklist/day", "org_admin",
                      branch_id=BRANCH_UTTARA, date=TODAY.isoformat()).json()
        assert branch["day_total"] == 3, branch
        scoped = _get(client, world, "/api/v1/worklist/day", "receptionist",
                      date=TODAY.isoformat()).json()
        assert scoped["day_total"] == 2, scoped
        assert scoped["scoped_branch_id"] == BRANCH_HQ, scoped

    def test_the_upcoming_totals_follow_the_scope(self, client, world):
        """*Pending* is booked-and-not-yet-arrived, from the facility today forward.

        Today contributes three (`BOOKED`, `BOOKED`, `CONFIRMED`), and the two
        future bookings make five across the organization; Uttara holds three.
        """
        org = _get(client, world, "/api/v1/worklist/upcoming", "org_admin").json()
        assert org["scope"] == "organization", org["scope"]
        assert org["total"] == 5, org
        assert sorted(row["branch_id"] for row in org["by_branch"]) == sorted(
            [BRANCH_HQ, BRANCH_UTTARA]), org["by_branch"]
        branch = _get(client, world, "/api/v1/worklist/upcoming", "org_admin",
                      branch_id=BRANCH_UTTARA).json()
        assert branch["total"] == 3, branch
        assert branch["scope"] == "branch", branch["scope"]





