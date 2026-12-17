"""VS-15 — behavioural isolation sweep across every service.

`VS-15` acceptance criteria 1 and 2 (Task List §VS-15 P7):

> 1. Isolation: **zero** cross-tenant or cross-branch access succeeds.
> 2. Every attempted foreign access produced a denial audit row — count
>    attempted equals count recorded.

This module is the **expansion** of `test_vs15_cross_tenant_reconciliation.py`
(open item `VS-15-OPEN-02`).  That module makes four attempts against the
organization service only.  This one seeds a resource graph in two tenants
(organisation, branch, doctor, patient, schedule, session, appointment, queue
entry) and makes **sixty-one** verified-token foreign attempts across
**eight** services — reads, writes, transitions and a session retire — so the
behavioural sweep spans every backend service and every tenant-scoped resource
family rather than one endpoint family.

The second half of the attempt set (added 2026-12-17, after the Product Owner's
migration decisions, without touching any schema) widens the sweep to the
newer surfaces the earlier attempts did not name: staff role assignments and
capability grants (identity), the facility tree, floor list and settings
summary (organization), the patient-accounts configuration (patient) and the
appointment payment ledger (appointment).  Each uses the same seeded records
and the same `org_admin` caller, so the 404 is still the tenant gate and not a
capability refusal.

The third batch (added 2026-12-17, Product Owner instruction to expand
authorisation coverage where feasible without a deployment) adds twelve more
attempts on the remaining tenant-scoped read families — branch departments and
rooms, organisation specialties, announcement configuration and the
queue-calling configuration (organization); doctor specialties and the
registration and doctor-mobile policies (doctor); schedule blocks and requests
and doctor sessions (scheduling) — and a second write family, the appointment
**cancel** transition.  Every caller still holds the capability the route gates
on, so a 403 here would be a finding, not an answer.

The fourth batch (added 2026-12-17, Product Owner instruction to keep widening
behavioural authorisation coverage without a deployment) moves from reads to
the **write** families and the remaining sensitive reads: organisation and
branch configuration writes (organisation PATCH, reception, doctor-directory,
queue-calling and patient-accounts configuration PUTs, the doctor registration
policy PATCH), staff administration writes (user PATCH, capability grant POST,
capability revoke DELETE, role-assignment POST), the appointment lifecycle
writes (check-in, no-show, reschedule, transfer, tracking-token issuance),
the schedule and session writes (schedule PATCH, session PATCH, session retire
DELETE) and the remaining organisation reads (reception, doctor-directory,
appointment, notification and walk-in configuration, notification status,
tenant support grants).  Every write names the **own tenant's** record as the
target from a foreign ``org_admin``, so the 404 is the tenant gate and nothing
is written.  Twenty-five attempts, each with an own-tenant control where a
read exists.  The batch also adds the **role-boundary** parity probe: a foreign
``assistant``, who holds none of the gated capabilities, receives the identical
403 for a foreign id and an unknown id on six routes, and every refusal is
recorded in the caller's own tenant.

One route probed in that batch did **not** answer 404: a foreign ``org_admin``
naming another tenant's branch on ``GET /api/v1/branches/{branch}/sessions``
receives an empty list, because ``require_branch_access`` admits an
``org_admin`` to any branch id and the query is then filtered to the caller's
own organization.  No row crosses, an unknown branch id answers identically,
and the behaviour is pinned in
``test_the_branch_session_read_is_scoped_rather_than_refused`` — the same
treatment the audit target read gets.

Design rules — the same ones the reconciliation module is built on
------------------------------------------------------------------
* every attempt carries a **verified** token of a real ``org_admin`` of the
  *other* tenant, so the answer is the authorisation decision and not a missing
  identity;
* a caller who *holds* the capability and names another tenant's record must
  receive **404** — the non-disclosing status `.clinerules` §3 requires, never
  403 and never 2xx;
* one attempt leaves exactly one ``request.denied`` row, attributed to the
  **caller's** tenant and never to the tenant that was probed;
* a positive control per service proves the route answers 200 for the tenant
  that owns the record — without it a route that 404s everything would look
  like perfect isolation.

What it is still not
--------------------
A route-by-route behavioural sweep of all 215 routes.  A data-driven attempt
needs a fixture per route family; sixty-one attempts over eight services are
counted exactly and not rounded up.  The *static*
inventory of all 215 routes is proven in
`test_vs15_authorisation_matrix_coverage.py`.

Where it runs
-------------
Database-backed.  It runs against the dedicated test database only
(``_tools/amsdp_test_db_env.ps1``; `GATE-TESTDB` passed 2026-12-11) — pointing
it at ``amsdp`` or ``amsdp_demo`` is refused by ``backend/conftest.py`` before
the first test.  It purges the two fixed organizations it seeds (business rows
only), which is why the conftest classifies the module as destructive.
"""

import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,   # noqa: E402
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION, safe_path                  # noqa: E402
from common.models import (Appointment, AuditEvent, QueueEntry,           # noqa: E402
                           Schedule, ScheduleSession, StaffUser)

# --- the two tenants --------------------------------------------------------
OWN = "vs15b-own-org"
FOREIGN = "vs15b-for-org"
BRANCH_OWN = "vs15b-own-br"
BRANCH_FOREIGN = "vs15b-for-br"
DOCTOR_OWN = "vs15b-doc-own"
DOCTOR_FOREIGN = "vs15b-doc-for"
PATIENT_OWN = "vs15b-pat-own"
PATIENT_FOREIGN = "vs15b-pat-for"
SCHEDULE_OWN = "vs15b-sch-own"
SCHEDULE_FOREIGN = "vs15b-sch-for"
SESSION_OWN = "vs15b-ses-own"
SESSION_FOREIGN = "vs15b-ses-for"
APPOINTMENT_OWN = "vs15b-apt-own"
APPOINTMENT_FOREIGN = "vs15b-apt-for"
ENTRY_OWN = "vs15b-ent-own"
ENTRY_FOREIGN = "vs15b-ent-for"

USERS = {
    "own_adm": ("vs15b_own_adm", "org_admin", OWN, BRANCH_OWN),
    "for_adm": ("vs15b_for_adm", "org_admin", FOREIGN, BRANCH_FOREIGN),
    #: The role-boundary caller: a foreign ``assistant`` holds none of the
    #: capabilities the ROLE_REFUSALS probes gate on (staff.read,
    #: appointment.modify, patient.update, branch.manage, org.manage), so each
    #: is refused by the capability gate before any tenant decision.
    "for_ast": ("vs15b_for_ast", "assistant", FOREIGN, BRANCH_FOREIGN),
}

#: The facility-local operational day (the suite's fixture convention).
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()

SERVICES = ("organization", "identity", "patient", "doctor", "scheduling",
            "appointment", "queuing", "audit")
CLIENTS = {name: TestClient(load_app(name)) for name in SERVICES}


def _seed_tenant(*, org, branch, doctor, patient, schedule, session,
                 appointment, entry) -> None:
    """Create the business rows one tenant is probed through (idempotent)."""
    with db_session() as s:
        if s.query(Schedule).filter(Schedule.id == schedule).first() is None:
            s.add(Schedule(id=schedule, doctor_id=doctor, organization_id=org,
                           branch_id=branch, appointment_model="time_slot",
                           slot_templates=[]))
        if s.query(ScheduleSession).filter(
                ScheduleSession.id == session).first() is None:
            s.add(ScheduleSession(id=session, organization_id=org,
                                  branch_id=branch, schedule_id=schedule,
                                  doctor_id=doctor, day_of_week=0,
                                  start_time="09:00", end_time="13:00",
                                  slot_duration_minutes=15, max_patients=4,
                                  status="active"))
        if s.query(Appointment).filter(Appointment.id == appointment).first() is None:
            s.add(Appointment(id=appointment, organization_id=org,
                              branch_id=branch, patient_id=patient,
                              doctor_id=doctor, appointment_date=TODAY,
                              start_time="09:00", status="IN_QUEUE",
                              token_number=f"B-{org[:4].upper()}-001"))
        s.flush()
        if s.query(QueueEntry).filter(QueueEntry.id == entry).first() is None:
            s.add(QueueEntry(id=entry, organization_id=org, branch_id=branch,
                             doctor_id=doctor, date=TODAY, position=1,
                             token=f"B-{org[:4].upper()}-001",
                             patient_id=patient, appointment_id=appointment,
                             entry_source="appointment", status="waiting",
                             status_history=[], position_history=[]))
        s.commit()


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(OWN)
    ensure_org(FOREIGN)
    ensure_branch(BRANCH_OWN, OWN)
    ensure_branch(BRANCH_FOREIGN, FOREIGN)
    ensure_doctor(DOCTOR_OWN, OWN)
    ensure_doctor(DOCTOR_FOREIGN, FOREIGN)
    ensure_patient(PATIENT_OWN, OWN)
    ensure_patient(PATIENT_FOREIGN, FOREIGN)
    for username, role, org, branch in USERS.values():
        ensure_user(username, role, org, branch)
    _seed_tenant(org=OWN, branch=BRANCH_OWN, doctor=DOCTOR_OWN,
                 patient=PATIENT_OWN, schedule=SCHEDULE_OWN,
                 session=SESSION_OWN, appointment=APPOINTMENT_OWN,
                 entry=ENTRY_OWN)
    _seed_tenant(org=FOREIGN, branch=BRANCH_FOREIGN, doctor=DOCTOR_FOREIGN,
                 patient=PATIENT_FOREIGN, schedule=SCHEDULE_FOREIGN,
                 session=SESSION_FOREIGN, appointment=APPOINTMENT_FOREIGN,
                 entry=ENTRY_FOREIGN)
    yield
    purge_org(OWN)
    purge_org(FOREIGN)


def _denial_count(org_id: str) -> int:
    with db_session() as session:
        return (session.query(AuditEvent)
                .filter(AuditEvent.action == DENIAL_ACTION,
                        AuditEvent.organization_id == org_id)
                .count())


def _own_admin_id() -> str:
    with db_session() as s:
        row = s.query(StaffUser).filter(
            StaffUser.username == USERS["own_adm"][0]).first()
        return row.id


def _cover(path: str) -> str:
    """Fill a path template with the **own** tenant's identifiers — the
    records the foreign caller names."""
    return (path.replace("{org}", OWN)
                .replace("{branch}", BRANCH_OWN)
                .replace("{doctor}", DOCTOR_OWN)
                .replace("{patient}", PATIENT_OWN)
                .replace("{schedule}", SCHEDULE_OWN)
                .replace("{appointment}", APPOINTMENT_OWN)
                .replace("{entry}", ENTRY_OWN)
                .replace("{session}", SESSION_OWN)
                .replace("{user}", _own_admin_id()))


#: (label, service, method, path, body) — the whole attempt set.
#: Every caller is ``for_adm``: an organisation administrator of the *foreign*
#: tenant, which holds every capability its own tenant grants, so each answer
#: below is the tenant gate and not a capability refusal.
ATTEMPTS = [
    # organization service
    ("organisation read", "organization", "GET", "/api/v1/orgs/{org}", None),
    ("organisation branches", "organization", "GET",
     "/api/v1/orgs/{org}/branches", None),
    ("branch read", "organization", "GET", "/api/v1/branches/{branch}", None),
    ("branch write", "organization", "PATCH", "/api/v1/branches/{branch}",
     {"name": "not yours"}),
    ("branch floors read", "organization", "GET",
     "/api/v1/branches/{branch}/floors", None),
    ("branch facility tree read", "organization", "GET",
     "/api/v1/branches/{branch}/facility", None),
    ("organisation settings summary read", "organization", "GET",
     "/api/v1/orgs/{org}/settings-summary", None),
    ("branch departments read", "organization", "GET",
     "/api/v1/branches/{branch}/departments", None),
    ("branch rooms read", "organization", "GET",
     "/api/v1/branches/{branch}/rooms", None),
    ("organisation specialties read", "organization", "GET",
     "/api/v1/orgs/{org}/specialties", None),
    ("organisation announcement config read", "organization", "GET",
     "/api/v1/orgs/{org}/announcement-config", None),
    ("organisation queue calling config read", "organization", "GET",
     "/api/v1/orgs/{org}/queue-calling-config", None),
    ("organisation write", "organization", "PATCH", "/api/v1/orgs/{org}",
     {"name": "vs15b foreign probe"}),
    ("organisation reception-config read", "organization", "GET",
     "/api/v1/orgs/{org}/reception-config", None),
    ("organisation reception-config write", "organization", "PUT",
     "/api/v1/orgs/{org}/reception-config", {"enabled": True}),
    ("organisation doctor-directory-config read", "organization", "GET",
     "/api/v1/orgs/{org}/doctor-directory-config", None),
    ("organisation doctor-directory-config write", "organization", "PUT",
     "/api/v1/orgs/{org}/doctor-directory-config",
     {"visibility": "own_profile_only"}),
    ("organisation appointment-config read", "organization", "GET",
     "/api/v1/orgs/{org}/appointment-config", None),
    ("organisation notification-config read", "organization", "GET",
     "/api/v1/orgs/{org}/notification-config", None),
    ("organisation notification-status read", "organization", "GET",
     "/api/v1/orgs/{org}/notification-status", None),
    ("organisation walk-in-config read", "organization", "GET",
     "/api/v1/orgs/{org}/walk-in-config", None),
    ("organisation queue-calling-config write", "organization", "PUT",
     "/api/v1/orgs/{org}/queue-calling-config",
     {"doctor_queue_calling_enabled": True}),
    ("organisation support-grants read", "organization", "GET",
     "/api/v1/orgs/{org}/support-grants", None),
    # identity service
    ("staff user read", "identity", "GET", "/api/v1/staff/users/{user}", None),
    ("staff role assignments read", "identity", "GET",
     "/api/v1/staff/users/{user}/role-assignments", None),
    ("staff capability grants read", "identity", "GET",
     "/api/v1/staff/users/{user}/capabilities", None),
    ("staff user write", "identity", "PATCH", "/api/v1/staff/users/{user}",
     {"display_name": "vs15b foreign probe"}),
    ("staff capability grant write", "identity", "POST",
     "/api/v1/staff/users/{user}/capabilities",
     {"capability": "appointment.check_in", "reason": "vs15b foreign probe"}),
    ("staff capability revoke write", "identity", "DELETE",
     "/api/v1/staff/users/{user}/capabilities/appointment.check_in", None),
    ("staff role assignment write", "identity", "POST",
     "/api/v1/staff/users/{user}/role-assignments",
     {"role": "receptionist", "reason": "vs15b foreign probe"}),
    # patient service
    ("patient read", "patient", "GET", "/api/v1/patients/{patient}", None),
    ("patient write", "patient", "PATCH", "/api/v1/patients/{patient}",
     {"name": "not yours"}),
    ("patient accounts config read", "patient", "GET",
     "/api/v1/orgs/{org}/patient-accounts-config", None),
    ("patient accounts config write", "patient", "PUT",
     "/api/v1/orgs/{org}/patient-accounts-config", {"enabled": True}),
    # doctor service
    ("doctor read", "doctor", "GET", "/api/v1/doctors/{doctor}", None),
    ("doctor branch assignments", "doctor", "GET",
     "/api/v1/doctors/{doctor}/branches", None),
    ("doctor specialties read", "doctor", "GET",
     "/api/v1/doctors/{doctor}/specialties", None),
    ("doctor registration policy read", "doctor", "GET",
     "/api/v1/orgs/{org}/registration-policy", None),
    ("doctor mobile policy read", "doctor", "GET",
     "/api/v1/orgs/{org}/doctor-mobile-policy", None),
    ("doctor registration policy write", "doctor", "PATCH",
     "/api/v1/orgs/{org}/registration-policy", {"bmdc_required": True}),
    # scheduling service
    ("schedule read", "scheduling", "GET", "/api/v1/schedules/{schedule}", None),
    ("schedule sessions", "scheduling", "GET",
     "/api/v1/schedules/{schedule}/sessions", None),
    ("schedule blocks read", "scheduling", "GET",
     "/api/v1/schedules/{schedule}/blocks", None),
    ("schedule requests read", "scheduling", "GET",
     "/api/v1/schedules/{schedule}/requests", None),
    ("doctor sessions read", "scheduling", "GET",
     "/api/v1/doctors/{doctor}/sessions", None),
    ("schedule write", "scheduling", "PATCH", "/api/v1/schedules/{schedule}",
     {"status": "active"}),
    ("session write", "scheduling", "PATCH", "/api/v1/sessions/{session}",
     {"status": "inactive"}),
    ("session retire write", "scheduling", "DELETE",
     "/api/v1/sessions/{session}", None),
    # appointment service
    ("appointment read", "appointment", "GET",
     "/api/v1/appointments/{appointment}", None),
    ("appointment attendance", "appointment", "GET",
     "/api/v1/appointments/{appointment}/attendance", None),
    ("appointment status write", "appointment", "PATCH",
     "/api/v1/appointments/{appointment}/status", {"status": "CANCELLED"}),
    ("appointment payments read", "appointment", "GET",
     "/api/v1/appointments/{appointment}/payments", None),
    ("appointment cancel write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/cancel",
     {"reason": "vs15b foreign probe"}),
    ("appointment check-in write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/check-in",
     {"status": "CHECKED_IN", "reason": "vs15b foreign probe"}),
    ("appointment no-show write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/no-show",
     {"reason": "vs15b foreign probe"}),
    ("appointment reschedule write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/reschedule",
     {"new_date": str(TODAY), "reason": "vs15b foreign probe"}),
    ("appointment transfer write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/transfer",
     {"new_doctor_id": DOCTOR_OWN, "new_branch_id": BRANCH_OWN,
      "new_date": str(TODAY), "reason": "vs15b foreign probe"}),
    ("appointment tracking-token write", "appointment", "POST",
     "/api/v1/appointments/{appointment}/tracking-token", None),
    # queuing service
    ("queue entry transition", "queuing", "PATCH", "/api/v1/queue/{entry}",
     {"action": "call"}),
    ("queue slip read", "queuing", "GET", "/api/v1/queue/{entry}/slip", None),
    # audit service
    ("audit trail read", "audit", "GET",
     "/api/v1/audit/organization/{org}", None),
]


def _attempt(service, method, url, body, caller="for_adm"):
    client = CLIENTS[service]
    hdrs = headers(USERS[caller][0])
    return client.request(method, url, json=body, headers=hdrs)


def test_every_foreign_attempt_across_all_services_is_refused_with_404_and_recorded_once():
    """Criteria 1 and 2 reconciled over the whole attempt set.

    ``before``/``after`` bracket the set, so the claim is *attempted equals
    recorded* across the whole attempt set in eight services — no attempt
    silently swallowed, none recorded twice, and the probed tenant's trail
    untouched.
    """
    before_foreign = _denial_count(FOREIGN)
    before_own = _denial_count(OWN)

    for label, service, method, path, body in ATTEMPTS:
        url = _cover(path)
        response = _attempt(service, method, url, body)
        assert response.status_code == 404, (
            f"{label}: {method} {url} on '{service}' answered "
            f"{response.status_code}, expected the non-disclosing 404: "
            f"{response.text[:200]}")

    recorded = _denial_count(FOREIGN) - before_foreign
    assert recorded == len(ATTEMPTS), (
        f"attempted {len(ATTEMPTS)} foreign accesses across "
        f"{len(SERVICES)} services, recorded {recorded} denial rows")
    assert _denial_count(OWN) - before_own == 0, (
        "a probed tenant must never receive the caller's denial row")


def test_every_attempt_is_attributed_to_the_callers_own_tenant():
    """The rows the sweep wrote name the caller's tenant and its role.

    The recorded target is the **safe path** (`common.denial_audit.safe_path`):
    the shape of the endpoint survives, an opaque identifier — a uuid or a long
    id — is written as ``{redacted}``.  The staff-user read above names a real
    uuid, so this test is also the pin that no raw identifier from the probed
    tenant reached the audit trail.
    """
    with db_session() as session:
        rows = (session.query(AuditEvent)
                .filter(AuditEvent.action == DENIAL_ACTION,
                        AuditEvent.organization_id == FOREIGN,
                        AuditEvent.actor_role == "org_admin")
                .all())
    targets = {row.target_id for row in rows}
    for label, _service, method, path, _body in ATTEMPTS:
        expected = f"{method} {safe_path(_cover(path))}"
        assert expected in targets, f"{label}: no denial row names {expected}"
    raw_user_id = _own_admin_id()
    for row in rows:
        assert raw_user_id not in (row.target_id or ""), (
            "a probed tenant's identifier reached the caller's audit trail")
        assert row.reason == "denied status=404"
        assert (row.after or {}).get("status") == 404
        assert row.after, "the recorded row lost its after-payload"


#: Positive controls — the owner tenant reading its own records, one per
#: service.  Without these, a route that answered 404 to everything would pass
#: the sweep above.
OWN_CONTROLS = [
    ("organization", "/api/v1/orgs/{org}"),
    ("organization", "/api/v1/branches/{branch}"),
    ("organization", "/api/v1/branches/{branch}/floors"),
    ("organization", "/api/v1/branches/{branch}/facility"),
    ("organization", "/api/v1/orgs/{org}/settings-summary"),
    ("organization", "/api/v1/branches/{branch}/departments"),
    ("organization", "/api/v1/branches/{branch}/rooms"),
    ("organization", "/api/v1/orgs/{org}/specialties"),
    ("organization", "/api/v1/orgs/{org}/announcement-config"),
    ("organization", "/api/v1/orgs/{org}/queue-calling-config"),
    ("organization", "/api/v1/orgs/{org}/reception-config"),
    ("organization", "/api/v1/orgs/{org}/doctor-directory-config"),
    ("organization", "/api/v1/orgs/{org}/appointment-config"),
    ("organization", "/api/v1/orgs/{org}/notification-config"),
    ("organization", "/api/v1/orgs/{org}/notification-status"),
    ("organization", "/api/v1/orgs/{org}/walk-in-config"),
    ("organization", "/api/v1/orgs/{org}/support-grants"),
    ("identity", "/api/v1/staff/users/{user}"),
    ("identity", "/api/v1/staff/users/{user}/role-assignments"),
    ("identity", "/api/v1/staff/users/{user}/capabilities"),
    ("patient", "/api/v1/patients/{patient}"),
    ("patient", "/api/v1/orgs/{org}/patient-accounts-config"),
    ("doctor", "/api/v1/doctors/{doctor}"),
    ("doctor", "/api/v1/doctors/{doctor}/specialties"),
    ("doctor", "/api/v1/orgs/{org}/registration-policy"),
    ("doctor", "/api/v1/orgs/{org}/doctor-mobile-policy"),
    ("scheduling", "/api/v1/schedules/{schedule}"),
    ("scheduling", "/api/v1/schedules/{schedule}/blocks"),
    ("scheduling", "/api/v1/schedules/{schedule}/requests"),
    ("scheduling", "/api/v1/branches/{branch}/sessions"),
    ("scheduling", "/api/v1/doctors/{doctor}/sessions"),
    ("appointment", "/api/v1/appointments/{appointment}"),
    ("appointment", "/api/v1/appointments/{appointment}/payments"),
]


def test_the_owning_tenant_reads_the_same_records_and_writes_no_denial_row():
    """Positive controls — one per service that the sweep refused."""
    before = _denial_count(OWN)
    for service, path in OWN_CONTROLS:
        response = _attempt(service, "GET", _cover(path), None,
                            caller="own_adm")
        assert response.status_code == 200, (
            f"own-tenant control {path} on '{service}' answered "
            f"{response.status_code}: {response.text[:200]}")
    assert _denial_count(OWN) == before, (
        "an allowed read produced a denial row")


def test_an_unknown_id_is_answered_exactly_like_a_foreign_id():
    """No existence oracle: the id must not change the answer.

    Sampled on two services the sweep refused above — an existing record of
    another tenant and an id that does not exist must produce the identical
    status and body, so a caller cannot tell the two apart.
    """
    for service, foreign_path, unknown_path in (
            ("patient", f"/api/v1/patients/{PATIENT_OWN}",
             "/api/v1/patients/vs15b-no-such-patient"),
            ("appointment", f"/api/v1/appointments/{APPOINTMENT_OWN}",
             "/api/v1/appointments/vs15b-no-such-appointment")):
        foreign = _attempt(service, "GET", foreign_path, None)
        unknown = _attempt(service, "GET", unknown_path, None)
        assert foreign.status_code == unknown.status_code == 404, (
            f"{service}: {foreign.status_code} vs {unknown.status_code}")
        assert foreign.json() == unknown.json(), (
            f"{service}: the id changed the answer")


def test_the_audit_target_read_is_scoped_rather_than_refused():
    """A documented non-404: the cross-tenant target read answers an empty list.

    ``GET /api/v1/audit/{target_id}`` filters the trail by the caller's own
    organization instead of raising 404, and the handler documents that choice:
    an unknown target and a foreign target are both an empty list, so the
    endpoint is not an oracle.  Pinned here so the deliberate behaviour is not
    later read as a leak — and so a change to it is visible.
    """
    target = f"appointment {APPOINTMENT_OWN}"
    response = _attempt("audit", "GET", f"/api/v1/audit/{target}", None)
    assert response.status_code == 200, response.text
    body = response.json()
    assert isinstance(body, list), body
    for event in body:
        assert event.get("organization_id") != OWN, (
            "a foreign tenant's audit rows leaked into the caller's answer")


def test_the_branch_session_read_is_scoped_rather_than_refused():
    """A second documented non-404: the branch session list filters, never refuses.

    ``GET /api/v1/branches/{branch}/sessions`` checks branch reachability with
    ``require_branch_access``, and an ``org_admin`` passes that check for any
    branch id by design — branch scope is a within-tenant control.  The handler
    then filters every row to the caller's own organization, so a foreign
    ``org_admin`` naming the other tenant's branch receives an **empty list**.
    An unknown branch id produces the identical answer, so the endpoint is not
    an oracle and no row crosses tenants; pinned here so the deliberate
    behaviour is not later read as a leak and so a change to it is visible.
    """
    foreign = _attempt("scheduling", "GET",
                       f"/api/v1/branches/{BRANCH_OWN}/sessions", None)
    unknown = _attempt("scheduling", "GET",
                       "/api/v1/branches/vs15b-no-such-branch/sessions", None)
    assert foreign.status_code == unknown.status_code == 200, (
        f"branch sessions read: foreign {foreign.status_code}, "
        f"unknown {unknown.status_code}")
    assert foreign.json() == unknown.json() == [], (
        f"branch sessions read: {foreign.text[:200]} / {unknown.text[:200]}")


#: Role-boundary probes — a foreign caller **without** the capability.  Each
#: entry is (service, method, foreign path, unknown path, body).  The capability
#: gate answers 403 before any tenant decision, so the id must not change the
#: answer.
ROLE_REFUSALS = [
    ("identity", "GET", "/api/v1/staff/users/{user}",
     "/api/v1/staff/users/vs15b-no-such-user", None),
    ("identity", "GET", "/api/v1/staff/users/{user}/role-assignments",
     "/api/v1/staff/users/vs15b-no-such-user/role-assignments", None),
    ("appointment", "PATCH", "/api/v1/appointments/{appointment}/status",
     "/api/v1/appointments/vs15b-no-such-appointment/status",
     {"status": "CANCELLED"}),
    ("patient", "PATCH", "/api/v1/patients/{patient}",
     "/api/v1/patients/vs15b-no-such-patient", {"name": "vs15b foreign probe"}),
    ("organization", "PATCH", "/api/v1/branches/{branch}",
     "/api/v1/branches/vs15b-no-such-branch", {"name": "vs15b foreign probe"}),
    ("organization", "GET", "/api/v1/orgs/{org}/support-grants",
     "/api/v1/orgs/vs15b-no-such-org/support-grants", None),
]


def test_a_foreign_caller_without_the_capability_cannot_tell_a_foreign_id_from_an_unknown_one():
    """Role boundary: the capability gate refuses before any tenant decision.

    The ``assistant`` role of the foreign tenant holds none of the capabilities
    these probes gate on, so every attempt is answered by the capability gate
    (403) — the status a caller without the capability gets for any id.  An
    existing foreign id and an id that does not exist must give identical
    answers, so a low-privilege foreign caller learns nothing about existence;
    and every refusal is recorded in the caller's own tenant, never in the
    probed one (``.clinerules`` §3 — denials are audited, never swallowed).
    """
    before_foreign = _denial_count(FOREIGN)
    before_own = _denial_count(OWN)

    for service, method, foreign_path, unknown_path, body in ROLE_REFUSALS:
        foreign = _attempt(service, method, _cover(foreign_path), body,
                           caller="for_ast")
        unknown = _attempt(service, method, unknown_path, body,
                           caller="for_ast")
        assert foreign.status_code == unknown.status_code == 403, (
            f"{service} {method} {foreign_path}: foreign "
            f"{foreign.status_code}, unknown {unknown.status_code}: "
            f"{foreign.text[:200]}")
        assert foreign.json() == unknown.json(), (
            f"{service} {method} {foreign_path}: the id changed the answer")

    assert _denial_count(FOREIGN) - before_foreign == 2 * len(ROLE_REFUSALS), (
        "every role-boundary refusal must be recorded once in the caller's "
        "tenant")
    assert _denial_count(OWN) - before_own == 0, (
        "a probed tenant must never receive the caller's denial row")
