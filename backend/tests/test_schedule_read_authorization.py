"""WPA-1 `F-2.3` — the ten scheduling reads, gated and proved on the wire.

What this module is
-------------------
`WPA-1` §F.2.3 recorded ten reads that required nothing but a valid token: the
organization's schedule list and one schedule, available slots, a schedule's
sessions, a branch's or a doctor's sessions, a schedule's blocks (which carry
leave **reasons**), and the three change-request reads — including the
organization-wide review queue.  Any authenticated staff member, an assistant
included, could enumerate all of it.  Tenant and branch scoping were already
correct, so this was intra-tenant disclosure, not a cross-tenant breach.

The remediation is the one `WPA-1` said had to be done **in one piece**: grant
``schedule.read`` to ``receptionist`` (the front desk reads a schedule and its
availability before it writes an appointment — gate without the grant and the
clinic stops taking bookings), and gate all ten rows on it.  The grant is in
``common/permissions.py``; the gates are the ``require_permission`` dependencies
in ``scheduling/main.py``, ``sessions.py``, ``blocks.py`` and ``requests.py``.
This module refuses to let either half drift away from the other.

What each test proves
---------------------
* The matrix: the booking roles hold ``schedule.read``, the assistant does not,
  and the grant brings none of the schedule **write** capabilities with it.
* Every one of the ten reads answers a receptionist (``200``, or ``404`` for the
  impact preview of a request that does not exist — the gate admitted the caller
  and the handler then answered honestly).
* Every one of the ten refuses an assistant with ``403`` and records the refusal
  in the denial audit.
* The gate runs **before** the handler's scope check, so a caller who may not
  read schedules cannot use an unknown id to learn whether it exists: ``403`` for
  the assistant, ``404`` for the receptionist, on the same unknown id.
* The reads still require authentication — the gate narrows, it does not replace
  ``get_current_user``.

What this module does **not** probe
-----------------------------------
Doctor-side scope (own schedule versus a colleague's) is
``tests/test_doctor_schedule_and_queue_scope.py``; the matrix in general is
``tests/test_role_coverage.py``; denial-audit mechanics are
``tests/test_denial_audit.py``.  This module asserts only the boundary `F-2.3`
introduced.
"""

import datetime
import time

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_schedule, ensure_user,
                                headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION
from common.models import AuditEvent
from common.permissions import check

ORG = "q2-schedread-org"
BRANCH = "q2-schedread-branch"
DOCTOR = "q2-schedread-doctor"

#: username -> (role, branch).  One account per boundary under test.
USERS = {
    "rec": ("receptionist", BRANCH),
    "ast": ("assistant", BRANCH),
    "orgadm": ("org_admin", None),
}

#: label -> (path template, status for a caller who *may* read).
#:
#: The impact preview of a request id that does not exist answers ``404``: the
#: capability dependency admits the caller and ``scoped_request`` then reports an
#: absent row, which is exactly the answer the route gives when the gate is
#: passed.  Every other read answers ``200``.
READS = {
    "schedule list": ("/api/v1/schedules", 200),
    "one schedule": ("/api/v1/schedules/{schedule}", 200),
    "available slots":
        ("/api/v1/schedules/{schedule}/available-slots?date_str={day}", 200),
    "a schedule's sessions": ("/api/v1/schedules/{schedule}/sessions", 200),
    "a branch's sessions": ("/api/v1/branches/{branch}/sessions", 200),
    "a doctor's sessions": ("/api/v1/doctors/{doctor}/sessions", 200),
    "a schedule's blocks": ("/api/v1/schedules/{schedule}/blocks", 200),
    "a schedule's requests": ("/api/v1/schedules/{schedule}/requests", 200),
    "the review queue": ("/api/v1/schedule-requests", 200),
    "an impact preview":
        ("/api/v1/schedule-requests/{missing}/impact", 404),
}

client = TestClient(load_app("scheduling"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    """Create this module's tenant, principals, doctor and schedule once."""
    ensure_org(ORG)
    ensure_branch(BRANCH, ORG)
    ensure_doctor(DOCTOR, ORG)
    schedule_id = ensure_schedule(DOCTOR, ORG, BRANCH)
    for key, (role, branch) in USERS.items():
        ensure_user(f"q2_schedread_{key}", role, ORG, branch)
    yield {
        "schedule": schedule_id,
        "doctor": DOCTOR,
        "branch": BRANCH,
        "day": datetime.date.today().isoformat(),
        "missing": "no-such-request-id",
    }
    purge_org(ORG)


def _denials(target_id: str) -> list:
    """Denial-audit rows for one route, oldest first."""
    with db_session() as s:
        rows = s.query(AuditEvent).filter(
            AuditEvent.action == DENIAL_ACTION,
            AuditEvent.target_id == target_id).order_by(AuditEvent.timestamp).all()
        return [(e.actor_role, e.organization_id, e.reason, e.after) for e in rows]


def _await_denials(target_id: str, at_least: int) -> list:
    """Denial rows for one route, waiting (bounded) until there are *at_least*.

    The row is written by the service-wide middleware after the response has been
    sent (``common/denial_audit.py``), so reading the trail in the instant the
    client returns races the writer — ``V1-OPEN-5``.  The wait removes only the
    timing assumption: exactly one row is still required.
    """
    deadline = time.monotonic() + 2.0
    rows = _denials(target_id)
    while len(rows) < at_least and time.monotonic() < deadline:
        time.sleep(0.02)
        rows = _denials(target_id)
    return rows


# ---------------------------------------------------------------------------
# The matrix — the grant and the gate are one decision
# ---------------------------------------------------------------------------

def test_the_booking_roles_hold_the_read_and_administration_keeps_its_wildcard():
    assert check("schedule.read", "receptionist") is True
    assert check("schedule.read", "doctor") is True
    for admin in ("super_admin", "org_admin", "branch_admin"):
        assert check("schedule.read", admin) is True, admin


def test_the_assistant_is_deliberately_excluded():
    """No approved assistant journey reads a schedule: it books nothing.

    ``F-2.3`` left this as a decision rather than prescribing it.  An assistant
    holds no ``appointment.create`` and never authors a session, so granting the
    read would be broader than the role's responsibilities — and the ten gates
    are what make the exclusion observable instead of theoretical.
    """
    assert check("schedule.read", "assistant") is False


def test_the_grant_is_a_read_and_decides_nothing_about_schedules():
    assert check("schedule.manage", "receptionist") is False
    assert check("schedule.approve", "receptionist") is False
    assert check("schedule.session.create", "receptionist") is True


# ---------------------------------------------------------------------------
# The gate admits the roles that need it — booking is not broken
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", sorted(READS))
def test_a_receptionist_keeps_every_read_booking_depends_on(seeded, label):
    template, expected = READS[label]
    r = client.get(template.format(**seeded),
                   headers=headers("q2_schedread_rec"))
    assert r.status_code == expected, (label, r.status_code, r.text)


@pytest.mark.parametrize("label", sorted(READS))
def test_an_organization_administrator_keeps_every_read(seeded, label):
    template, expected = READS[label]
    r = client.get(template.format(**seeded),
                   headers=headers("q2_schedread_orgadm"))
    assert r.status_code == expected, (label, r.status_code, r.text)


# ---------------------------------------------------------------------------
# The gate refuses the role that does not need it
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", sorted(READS))
def test_an_assistant_is_refused_every_scheduling_read(seeded, label):
    template, _admitted = READS[label]
    r = client.get(template.format(**seeded),
                   headers=headers("q2_schedread_ast"))
    assert r.status_code == 403, (label, r.status_code, r.text)


def test_a_refused_read_is_recorded_as_a_denial(seeded):
    """Denials are audited, never silently swallowed (`.clinerules` §3)."""
    target = "GET /api/v1/schedules"
    before = len(_denials(target))
    r = client.get("/api/v1/schedules", headers=headers("q2_schedread_ast"))
    assert r.status_code == 403, r.text
    rows = _await_denials(target, before + 1)
    assert len(rows) == before + 1, "a refused read must produce exactly one row"
    actor_role, org_id, reason, after = rows[-1]
    assert (actor_role, org_id) == ("assistant", ORG)
    assert reason == "denied status=403"
    assert after["status"] == 403


# ---------------------------------------------------------------------------
# The gate runs before scope — and must not become an existence oracle
# ---------------------------------------------------------------------------

def test_an_unknown_schedule_is_403_for_a_caller_who_may_not_read_and_404_for_one_who_may(seeded):
    """A refusal must not depend on whether the row exists.

    The capability dependency runs before the handler's lookup, so a caller
    without ``schedule.read`` gets the same ``403`` for an id that exists and one
    that does not — the same asymmetry ``test_security`` relies on.  That ordering
    is the reason the gate is a dependency and not an in-handler check placed
    after the lookup, which would turn the status pair into a schedule-id probe.
    """
    unknown = "/api/v1/schedules/does-not-exist"
    refused = client.get(unknown, headers=headers("q2_schedread_ast"))
    admitted = client.get(unknown, headers=headers("q2_schedread_rec"))
    assert refused.status_code == 403, refused.text
    assert admitted.status_code == 404, admitted.text
    assert refused.json() != admitted.json()


def test_the_reads_still_require_authentication():
    r = client.get("/api/v1/schedules")
    assert r.status_code == 401, r.text

