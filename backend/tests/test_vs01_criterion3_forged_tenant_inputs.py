"""VS-01 criterion 3 — a forged tenant value never widens the caller's scope.

The criterion
-------------
"A forged ``organization_id``/``branch_id`` in body, query or header never widens
the principal's scope — one negative test per route class."

What existed before this module
-------------------------------
`tests/test_vs01_tenant_authorization.py` proved the property for the
**organization** route class (path, query and two tenancy headers, byte-identical
to the answer for an id that does not exist), and several per-service suites
state it for their own branch logic.  The report recorded the rest as
`V1-OPEN-4`: one class proven, not a per-class set.  This module closes that gap
at **class granularity** — one class per backend service that serves
tenant-owned records.

How the property is tested
--------------------------
Two shapes, because a route can leak in two different ways:

* **A foreign identifier in the path** (`PATH_CASES`).  The answer must be a
  ``404`` whose body is *byte-identical* to the answer for an id that does not
  exist at all.  A ``403`` would confirm that the row exists in another tenant; a
  ``200`` would be the leak itself (``.clinerules`` §3).
* **A forged tenant value in the query string or a header** (`QUERY_CASES`).  The
  answer must be identical — status *and* body — to the same request without the
  forgery.  The assertion is equality with the caller's own answer rather than a
  status code, because "unchanged" is what the criterion asks for.

Each class also gets its **control**: the caller's own row answers ``200``.  A
route that refused everything would satisfy the negative assertions without
proving anything, so the control is not optional.

What is deliberately not exercised
----------------------------------
No write is issued: this module creates no appointment, queue entry or audit
event through the API, and the rows it seeds are read-only fixtures, purged with
`purge_org`.  Write-path tenancy is covered by the per-service suites named in
the report (§5 criterion 3) and by `tests/test_denial_audit.py`; a forged write
body is a different property (the body is *ignored*, not *compared*), and it is
asserted where the write lives.

Database safety: uses ``purge_org`` and is therefore classed destructive by
``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never ``amsdp``
(``.clinerules`` §13.5).
"""

import datetime

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_schedule,
                                ensure_user, headers, load_app, purge_org)
from common.models import Appointment, StaffUser

ORG_A = "vs01c3-alpha-org"
ORG_B = "vs01c3-beta-org"
BR_A = "vs01c3-alpha-br"
BR_B = "vs01c3-beta-br"
DOC_A = "vs01c3-alpha-doc"
DOC_B = "vs01c3-beta-doc"
PAT_A = "vs01c3-alpha-pat"
PAT_B = "vs01c3-beta-pat"
SCHED_A = "vs01c3-alpha-sched"
SCHED_B = "vs01c3-beta-sched"
APPT_A = "vs01c3-alpha-appt"
APPT_B = "vs01c3-beta-appt"

ADMIN_A = "vs01c3_alpha_admin"
BETA_STAFF = "vs01c3_beta_staff"

TODAY = datetime.date.today()
DAY = TODAY.isoformat()

SERVICES = ("identity", "organization", "scheduling", "appointment", "doctor",
            "patient", "audit", "queuing")

clients = {name: TestClient(load_app(name)) for name in SERVICES}


@pytest.fixture(scope="module", autouse=True)
def seeded():
    """Two tenants, one readable row of each kind in each, and the principals."""
    for org, branch, doctor, patient in ((ORG_A, BR_A, DOC_A, PAT_A),
                                         (ORG_B, BR_B, DOC_B, PAT_B)):
        ensure_org(org)
        ensure_branch(branch, org)
        ensure_doctor(doctor, org, name=f"Dr {org}")
        ensure_patient(patient, org)
    ensure_schedule(DOC_A, ORG_A, BR_A, day_of_week=TODAY.weekday())
    ensure_schedule(DOC_B, ORG_B, BR_B, day_of_week=TODAY.weekday())
    # The caller is an organization administrator with no branch of its own, so
    # the control is not confined by a branch scope it never set.
    ensure_user(ADMIN_A, "org_admin", ORG_A, None)
    ensure_user(BETA_STAFF, "receptionist", ORG_B, BR_B)
    _IDS["schedule_a"] = ensure_schedule(DOC_A, ORG_A, BR_A,
                                         day_of_week=TODAY.weekday())
    _IDS["schedule_b"] = ensure_schedule(DOC_B, ORG_B, BR_B,
                                         day_of_week=TODAY.weekday())
    _IDS["staff_a"] = _staff_id(ADMIN_A)
    _IDS["staff_b"] = _staff_id(BETA_STAFF)
    _appointment(APPT_A, ORG_A, BR_A, DOC_A, PAT_A)
    _appointment(APPT_B, ORG_B, BR_B, DOC_B, PAT_B)
    yield
    purge_org(ORG_A)
    purge_org(ORG_B)


def _appointment(appt_id, org, branch, doctor, patient):
    """One booked appointment, seeded directly — no write goes through the API."""
    with db_session() as s:
        s.add(Appointment(
            id=appt_id, organization_id=org, branch_id=branch,
            patient_id=patient, doctor_id=doctor, appointment_date=TODAY,
            start_time=datetime.time(9, 0), status="BOOKED",
            appointment_type="scheduled", booking_source="reception",
            token_number=appt_id.upper()))
        s.commit()


def _staff_id(username):
    with db_session() as s:
        return s.query(StaffUser).filter(StaffUser.username == username).one().id


def _forged_tenant():
    """The caller's own token plus three forged tenancy headers."""
    return {**headers(ADMIN_A), "X-Organization-Id": ORG_B, "X-Org": ORG_B,
            "X-Branch-Id": BR_B}


#: Ids that are only known once the fixture has seeded them — a schedule's id is
#: derived from its doctor, and a staff row's id is generated.  Filled by
#: :func:`seeded` so the table below can stay declarative.
_IDS: dict[str, str] = {}


#: label, service, path template, the caller's own id, the foreign id
PATH_CASES = (
    ("identity.staff_user", "identity", "/api/v1/staff/users/{id}",
     lambda: _IDS["staff_a"], lambda: _IDS["staff_b"]),
    ("organization.org", "organization", "/api/v1/orgs/{id}",
     lambda: ORG_A, lambda: ORG_B),
    ("scheduling.schedule", "scheduling", "/api/v1/schedules/{id}",
     lambda: _IDS["schedule_a"], lambda: _IDS["schedule_b"]),
    ("appointment.appointment", "appointment", "/api/v1/appointments/{id}",
     lambda: APPT_A, lambda: APPT_B),
    ("doctor.doctor", "doctor", "/api/v1/doctors/{id}",
     lambda: DOC_A, lambda: DOC_B),
    ("patient.patient", "patient", "/api/v1/patients/{id}",
     lambda: PAT_A, lambda: PAT_B),
    ("audit.organization_trail", "audit", "/api/v1/audit/organization/{id}",
     lambda: ORG_A, lambda: ORG_B),
)
PATH_IDS = [case[0] for case in PATH_CASES]


# ---------------------------------------------------------------------------
# Shape 1 — a foreign identifier in the path
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label,service,path,own,foreign", PATH_CASES, ids=PATH_IDS)
def test_the_callers_own_row_is_readable(seeded, label, service, path, own, foreign):
    """The control: without it, a route that refused everything would pass."""
    r = clients[service].get(path.format(id=own()), headers=headers(ADMIN_A))
    assert r.status_code == 200, (label, r.status_code, r.text)


@pytest.mark.parametrize("label,service,path,own,foreign", PATH_CASES, ids=PATH_IDS)
def test_a_foreign_row_is_a_non_disclosing_404(seeded, label, service, path, own,
                                               foreign):
    r = clients[service].get(path.format(id=foreign()), headers=headers(ADMIN_A))
    assert r.status_code == 404, (
        f"{label}: a foreign row must be 404, never 403 (403 discloses existence): "
        f"{r.status_code} {r.text}")


@pytest.mark.parametrize("label,service,path,own,foreign", PATH_CASES, ids=PATH_IDS)
def test_a_foreign_row_is_indistinguishable_from_an_absent_one(seeded, label,
                                                               service, path, own,
                                                               foreign):
    absent = clients[service].get(
        path.format(id="vs01c3-does-not-exist"), headers=headers(ADMIN_A))
    real = clients[service].get(path.format(id=foreign()),
                                headers=headers(ADMIN_A))
    assert absent.status_code == real.status_code == 404, (label, absent.status_code,
                                                           real.status_code)
    assert real.json() == absent.json(), (
        f"{label}: the two refusals must be byte-identical, otherwise the route "
        f"tells the caller which ids are real: {real.json()} != {absent.json()}")


@pytest.mark.parametrize("label,service,path,own,foreign", PATH_CASES, ids=PATH_IDS)
def test_a_forged_tenant_in_query_or_header_does_not_change_the_refusal(
        seeded, label, service, path, own, foreign):
    """The four channels at once: path, query string and three headers."""
    plain = clients[service].get(path.format(id=foreign()),
                                 headers=headers(ADMIN_A))
    forged = clients[service].get(
        f"{path.format(id=foreign())}?organization_id={ORG_B}&org={ORG_B}"
        f"&branch_id={BR_B}&organization={ORG_B}",
        headers=_forged_tenant())
    assert forged.status_code == plain.status_code == 404, (
        f"{label}: a forged tenant widened nothing — status changed: "
        f"{forged.status_code} != {plain.status_code}")
    assert forged.json() == plain.json(), (
        f"{label}: no request-supplied tenant value may influence the answer: "
        f"{forged.json()} != {plain.json()}")


# ---------------------------------------------------------------------------
# Shape 2 — a forged tenant in the query string, on a collection read
# ---------------------------------------------------------------------------

#: label, service, path with the caller's own filter
QUERY_CASES = (
    ("scheduling.schedule_list", "scheduling", "/api/v1/schedules"),
    ("doctor.directory", "doctor", "/api/v1/doctors"),
    ("queuing.live_queue", "queuing", f"/api/v1/queue?doctor_id={DOC_A}&date={DAY}"),
)
QUERY_IDS = [case[0] for case in QUERY_CASES]


@pytest.mark.parametrize("label,service,path", QUERY_CASES, ids=QUERY_IDS)
def test_a_forged_organization_changes_nothing_at_all(seeded, label, service, path):
    """No collection route takes an organization from the request; naming one
    (in the query *and* in three headers) must leave the answer untouched."""
    base = clients[service].get(path, headers=headers(ADMIN_A))
    assert base.status_code == 200, (label, base.status_code, base.text)
    forged = clients[service].get(
        f"{path}{'&' if '?' in path else '?'}organization_id={ORG_B}&org={ORG_B}",
        headers=_forged_tenant())
    assert forged.status_code == base.status_code, (label, forged.status_code,
                                                    forged.text)
    assert forged.json() == base.json(), (
        f"{label}: a forged organization changed the answer, which means it "
        f"reached the query")


@pytest.mark.parametrize("label,service,path", QUERY_CASES, ids=QUERY_IDS)
def test_a_forged_branch_filter_may_narrow_but_never_widens(seeded, label, service,
                                                            path):
    """Naming another branch is answered with *less*, never with *more*.

    Equality is the wrong assertion here and this is the reason: a branch filter
    for a branch the caller cannot see legitimately returns nothing, which is the
    correct and safe answer.  What must never happen is the opposite — the forged
    request returning a row the unforged one did not.
    """
    base = clients[service].get(path, headers=headers(ADMIN_A))
    assert base.status_code == 200, (label, base.status_code, base.text)
    forged = clients[service].get(
        f"{path}{'&' if '?' in path else '?'}branch_id={BR_B}",
        headers=_forged_tenant())
    assert forged.status_code == base.status_code, (label, forged.status_code,
                                                    forged.text)
    assert _rows(forged.json()) <= _rows(base.json()), (
        f"{label}: naming another branch returned a row the caller could not "
        f"already read — that is the widening the criterion forbids")


def _rows(payload):
    """The identifiers a collection payload carries, whatever its shape."""
    if isinstance(payload, list):
        return {row.get("id") for row in payload if isinstance(row, dict)}
    if isinstance(payload, dict):
        for key in ("items", "entries", "queue"):
            if isinstance(payload.get(key), list):
                return {row.get("id") for row in payload[key]
                        if isinstance(row, dict)}
    return set()
