"""D-PICK-1 — a retired branch cannot host new operational work.

Setting ``branches.status = 'inactive'`` retires a branch; it does not make it
unusable unless something reads that column.  This module pins the two halves of the
rule implemented in ``common.operating_branch`` and
``common.branch_scope.permitted_branches``:

* **a write** from a session whose branch has been retired is refused — 403, the
  service's own sentence, and a ``request.denied`` row in the audit trail
  (``.clinerules`` §3 — denials are recorded, never swallowed);
* **a read** from the same session still works: historical rows stay visible, which
  is why the refusal is on the write path only;
* **selection** follows the same rule — the session cannot be *switched* to a
  retired branch (non-disclosing 404) and can be switched to an active one, so the
  way out is an explicit choice, never a silent one;
* **an unknown branch claim is not a retirement**: ``branch_is_operating`` answers
  "no such row" with ``True`` because the routes' own branch lookups already answer
  an unknown identifier with the non-disclosing 404.  Pinned here so a later change
  cannot quietly turn a missing row into a permission decision.

What is deliberately **not** exercised: no appointment, schedule, session, queue
entry, patient or doctor is created — the guard answers before validation, so an
empty body is enough to prove it, and this module adds no business rows to the
database.

Database safety: uses ``purge_org`` and is therefore classed destructive by
``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``, D-PICK-2), never ``amsdp``
(``.clinerules`` §13.5).
"""

import time

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org, ensure_user,
                                headers, load_app, purge_org)
from common.branch_scope import branch_is_operating, is_operating_status
from common.models import AuditEvent, Branch, StaffUser

ORG = "o-dpick1g-org"
RETIRED = "o-dpick1g-retired-br"
ACTIVE = "o-dpick1g-active-br"
#: An organization administrator whose **session** sits on the retired branch.
#: Nothing else would do: an administrative role passes every permission check, so a
#: 403 can only have come from the guard.
RETIRED_ADMIN = "o_dpick1g_retired_admin"
ACTIVE_ADMIN = "o_dpick1g_active_admin"

#: One mutating route per clinical service — the services that create operational
#: rows.  The body is deliberately empty: the guard answers before validation, so
#: the detail sentence is what proves *which* layer refused.
WRITES = (
    ("appointment", "/api/v1/appointments"),
    ("queuing", "/api/v1/queue/enqueue"),
    ("scheduling", "/api/v1/schedules"),
)

#: The guard's own sentence, spelled once.
DETAIL = "branch is not active"

#: A read that an organization administrator may always make.  Used to show the
#: refusal is a *write* rule and history stays readable.
READ = ("scheduling", "/api/v1/schedules")


@pytest.fixture(scope="module")
def apps():
    return {name: TestClient(load_app(name))
            for name in ("appointment", "queuing", "scheduling", "identity")}


@pytest.fixture(autouse=True)
def _world(apps):
    ensure_org(ORG)
    ensure_branch(RETIRED, ORG)
    ensure_branch(ACTIVE, ORG)
    ensure_user(RETIRED_ADMIN, "org_admin", ORG, RETIRED)
    ensure_user(ACTIVE_ADMIN, "org_admin", ORG, ACTIVE)
    purge_org(ORG)
    _set_status(RETIRED, "inactive")
    _set_status(ACTIVE, "active")
    yield
    _set_status(RETIRED, "active")
    purge_org(ORG)


def _set_status(branch_id, status):
    with db_session() as s:
        row = s.query(Branch).filter(Branch.id == branch_id).one()
        row.status = status
        s.commit()


def _denials(org_id, target_id=None):
    """Denial rows for *org_id*, oldest first.

    ``ORDER BY timestamp, id`` is not decoration.  This reads the audit table
    filtered by action and organisation, so **several routes of the same module**
    contribute rows to the set, and PostgreSQL may return them in any order.
    Reading ``rows[-1]`` without an explicit order is what made
    ``test_the_refusal_is_recorded_as_a_denial`` intermittent (`V1-OPEN-5`): the
    row count was always right, but the "last" row was sometimes an older **404**
    from another test in this module.  The order makes the answer deterministic,
    and ``target_id`` narrows it to the route the test is about.
    """
    with db_session() as s:
        query = s.query(AuditEvent).filter(
            AuditEvent.action == "request.denied",
            AuditEvent.organization_id == org_id)
        if target_id is not None:
            query = query.filter(AuditEvent.target_id == target_id)
        rows = query.order_by(AuditEvent.timestamp, AuditEvent.id).all()
        return [dict(r.after or {}) for r in rows]


#: How long a denial row may take to appear, and how often to look.
#:
#: The row is written by the service-wide middleware **after** the response has
#: been sent (``common/denial_audit.py`` — the record can never delay or alter a
#: refusal) and a write that fails is swallowed to a log warning, so a read taken
#: in the same instant the client returns can legitimately race the writer.  The
#: wait below is that guard.  It is **not** what made this test flake: the
#: observed failure (``V1-OPEN-5``, 2026-12-13) was ``assert 404 == 403`` — the
#: count was right and the *unordered* read handed back an older row from another
#: route.  Both fixes are kept, because both are real.
DENIAL_SETTLE_SECONDS = 2.0
DENIAL_POLL_SECONDS = 0.02


def _await_denials(org_id, at_least, target_id=None):
    """Denial rows for *org_id*, waiting (bounded) until there are *at_least*."""
    deadline = time.monotonic() + DENIAL_SETTLE_SECONDS
    rows = _denials(org_id, target_id)
    while len(rows) < at_least and time.monotonic() < deadline:
        time.sleep(DENIAL_POLL_SECONDS)
        rows = _denials(org_id, target_id)
    return rows


def _session_branch(username):
    with db_session() as s:
        return s.query(StaffUser).filter(
            StaffUser.username == username).one().branch_id


class TestTheWriteGuard:
    """A retired branch is not an operating target for new work."""

    @pytest.mark.parametrize("service,path", WRITES)
    def test_a_write_from_a_retired_branch_session_is_refused(self, apps, service, path):
        r = apps[service].post(path, headers=headers(RETIRED_ADMIN), json={})
        assert r.status_code == 403, r.text
        assert r.json() == {"detail": DETAIL}, (
            "the refusal must be the guard's, not a permission or validation error")

    @pytest.mark.parametrize("service,path", WRITES)
    def test_the_same_write_from_an_active_branch_is_not_refused(self, apps, service, path):
        r = apps[service].post(path, headers=headers(ACTIVE_ADMIN), json={})
        assert r.status_code != 403, (
            "an active session must reach the route's own checks; got "
            f"{r.status_code} {r.text}")

    def test_a_read_from_a_retired_branch_session_still_works(self, apps):
        """History stays readable — the rule is about *new* work, not the past."""
        service, path = READ
        r = apps[service].get(path, headers=headers(RETIRED_ADMIN))
        assert r.status_code == 200, r.text

    def test_the_refusal_is_recorded_as_a_denial(self, apps, caplog):
        target = "POST /api/v1/schedules"
        baseline = len(_denials(ORG, target))
        r = apps["scheduling"].post("/api/v1/schedules",
                                    headers=headers(RETIRED_ADMIN), json={})
        assert r.status_code == 403
        # `V1-OPEN-5`: read *this route's* rows in a defined order, and wait for the
        # post-response write rather than racing it.  Exactly one row is still the
        # requirement — neither the wait nor the filter weakens it.
        denials = _await_denials(ORG, baseline + 1, target)
        assert len(denials) == baseline + 1, (
            "a refusal must leave exactly one request.denied row for this route")
        assert denials[-1].get("status") == 403, (
            "the newest denial for this route is the 403 this request produced")
        swallowed = [record.getMessage() for record in caplog.records
                     if "denial audit" in record.getMessage().lower()]
        assert swallowed == [], (
            "a denial row that could not be written is not a denial recorded: "
            f"{swallowed}")

    def test_the_refusal_does_not_move_the_session(self, apps):
        """No silent branch switch: the stored branch is exactly as it was."""
        before = _session_branch(RETIRED_ADMIN)
        apps["queuing"].post("/api/v1/queue/enqueue",
                             headers=headers(RETIRED_ADMIN), json={})
        assert _session_branch(RETIRED_ADMIN) == before == RETIRED


class TestSelection:
    """The way out is an explicit choice of an active branch."""

    def test_the_retired_branch_cannot_be_selected(self, apps):
        r = apps["identity"].post("/api/v1/staff/session/branch",
                                  headers=headers(ACTIVE_ADMIN),
                                  json={"branch_id": RETIRED})
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "not found"}

    def test_an_active_branch_can_be_selected(self, apps):
        r = apps["identity"].post("/api/v1/staff/session/branch",
                                  headers=headers(RETIRED_ADMIN),
                                  json={"branch_id": ACTIVE})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["active_branch_id"] == ACTIVE
        assert body["token"]

    def test_the_permitted_set_names_only_operating_branches(self, apps):
        r = apps["identity"].post("/api/v1/staff/session/branch",
                                  headers=headers(ACTIVE_ADMIN),
                                  json={"branch_id": ACTIVE})
        assert r.status_code == 200, r.text
        ids = [row["id"] for row in r.json()["permitted_branches"]]
        assert ACTIVE in ids
        assert RETIRED not in ids


class TestTheStatusRule:
    """The rule itself, so its edges are pinned rather than implied."""

    def test_a_null_status_reads_as_operating(self):
        assert is_operating_status(None) is True
        assert is_operating_status("active") is True
        assert is_operating_status("inactive") is False

    def test_the_helper_answers_from_the_row(self):
        with db_session() as s:
            assert branch_is_operating(s, ACTIVE) is True
            assert branch_is_operating(s, RETIRED) is False

    def test_an_unnamed_or_unknown_branch_is_not_a_retirement(self):
        with db_session() as s:
            assert branch_is_operating(s, "") is True
            assert branch_is_operating(s, None) is True
            assert branch_is_operating(s, "no-such-branch") is True
