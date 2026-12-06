"""D-PICK-1 — retiring a branch, and the catalogue that must still show it.

The Product Owner authorised inactivating exactly one branch
(``907face5-2ae0-4e26-9830-81773292ecfb``, the stray duplicate ``Uttara Branch`` of
``demo-org-001``) on 2026-12-06.  That act is one ``PATCH``; what this module pins
down is the behaviour around it, because a retirement is only safe if the rest of
the product agrees about what "inactive" means.

What is asserted, and why each part matters
-------------------------------------------
* the **supported operation** performs it — ``PATCH /api/v1/branches/{id}`` with
  ``{"status": "inactive"}``, ``branch.manage``, tenant-checked, audited.  No SQL,
  no schema change, no deletion (``.clinerules`` §3 — rows are retired, never
  removed);
* the event it writes says ``active`` **before** and ``inactive`` **after**.  That
  is O-DPICK1-1's repair (``eb6a6de``) being used for the purpose it was fixed for:
  an event that read ``active → active`` would prove nothing;
* the row keeps its identity — id, code, name, address, phone, organization — so
  every historical appointment, session and audit row still resolves;
* a second retirement is a **no-op that says so** (``inactive → inactive``, one
  event), not a second imaginary change;
* an unauthorised role is refused (403) and another organization's administrator
  gets the non-disclosing 404 — the row is untouched in both cases;
* the **catalogue** keeps answering both questions: by default every branch (so an
  administrator can still see and reactivate a retired one), and with
  ``?status=active`` only the operating ones, which is what every operational
  picker asks for.  An unknown filter value is a 422, so a typo cannot silently
  hand a retired branch back to a picker;
* the **permitted set** (``/api/v1/me/branches``) no longer offers it, for an
  organization-wide role or for a branch-scoped one — that empty answer is the
  "choose an active operating branch" state the interface renders, and the switch
  endpoint validates against the same set;
* the *legitimate* operating branch stays offered throughout, which is the whole
  point of retiring the duplicate rather than the real clinic.

Database safety: this module uses ``purge_org`` and is therefore classed
destructive by ``backend/conftest.py``; it runs only against the dedicated test
database (``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``, D-PICK-2), never ``amsdp``
(``.clinerules`` §13.5).
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org, ensure_user,
                                headers, load_app, purge_org)
from common.models import AuditEvent, Branch

ORG = "o-dpick1-org"
RETIRED = "o-dpick1-retired-br"
KEPT = "o-dpick1-kept-br"
OTHER_ORG = "o-dpick1-other-org"
OTHER_BR = "o-dpick1-other-br"
ADMIN = "o_dpick1_admin"
RECP = "o_dpick1_recp"
OTHER_ADMIN = "o_dpick1_other_admin"

#: The one action these tests read.  Spelled once so a typo cannot turn a
#: "no event was written" assertion into a vacuous pass.
UPDATED = "branch.updated"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    """This module's tenant, a second tenant, and a clean slate per test."""
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(RETIRED, ORG)
    ensure_branch(KEPT, ORG)
    ensure_branch(OTHER_BR, OTHER_ORG)
    ensure_user(ADMIN, "org_admin", ORG, KEPT)
    ensure_user(RECP, "receptionist", ORG, RETIRED)
    ensure_user(OTHER_ADMIN, "org_admin", OTHER_ORG, OTHER_BR)
    purge_org(ORG)
    purge_org(OTHER_ORG)
    _set_status(RETIRED, "active")
    _set_status(KEPT, "active")
    yield
    # Reference rows (organizations, branches, staff users) stay: the audit trail
    # references them, and rewriting that trail is forbidden (.clinerules §3).
    purge_org(ORG)
    purge_org(OTHER_ORG)


def _set_status(branch_id, status):
    """Fixture setup only — the endpoint is the subject of these tests, not this."""
    with db_session() as s:
        row = s.query(Branch).filter(Branch.id == branch_id).one()
        row.status = status
        s.commit()


def _persisted(branch_id):
    """The branch row exactly as PostgreSQL holds it — the oracle."""
    with db_session() as s:
        row = s.query(Branch).filter(Branch.id == branch_id).one()
        return {"id": row.id, "organization_id": row.organization_id,
                "name": row.name, "code": row.code, "address": row.address,
                "phone": row.phone, "status": row.status}


def _updated_events(branch_id):
    """Every ``branch.updated`` payload naming *branch_id*, oldest first."""
    with db_session() as s:
        rows = (s.query(AuditEvent)
                .filter(AuditEvent.action == UPDATED,
                        AuditEvent.target_id == branch_id)
                .order_by(AuditEvent.timestamp).all())
        return [{"service": r.service,
                 "organization_id": r.organization_id,
                 "branch_id": r.branch_id,
                 "actor_id": r.actor_id,
                 "actor_role": r.actor_role,
                 "before": dict(r.before or {}),
                 "after": dict(r.after or {})} for r in rows]


def _patch(client, branch_id, body, *, user=ADMIN):
    return client.patch(f"/api/v1/branches/{branch_id}",
                        headers=headers(user), json=body)


def _retire(client, *, user=ADMIN):
    r = _patch(client, RETIRED, {"status": "inactive"}, user=user)
    assert r.status_code == 200, r.text
    return r


def _catalogue(client, *, status=None, user=ADMIN, org=ORG):
    path = f"/api/v1/orgs/{org}/branches"
    if status is not None:
        path += f"?status={status}"
    return client.get(path, headers=headers(user))


def _permitted_ids(client, *, user=ADMIN):
    r = client.get("/api/v1/me/branches", headers=headers(user))
    assert r.status_code == 200, r.text
    return [row["id"] for row in r.json()]


class TestTheRetirementOperation:
    """``PATCH /api/v1/branches/{id}`` is the authorised act, and it is audited."""

    def test_an_authorised_administrator_can_retire_a_branch(self, client):
        r = _retire(client)
        assert r.json()["status"] == "inactive"
        assert _persisted(RETIRED)["status"] == "inactive"

    def test_the_audit_event_records_active_before_and_inactive_after(self, client):
        baseline = len(_updated_events(RETIRED))
        _retire(client)
        events = _updated_events(RETIRED)
        assert len(events) == baseline + 1, "one retirement must write one event"
        event = events[-1]
        assert event["before"]["status"] == "active", (
            "the before half must be the state the row held — an event reading "
            "active -> active proves nothing (O-DPICK1-1)")
        assert event["after"]["status"] == "inactive"
        assert event["branch_id"] == RETIRED
        assert event["organization_id"] == ORG
        assert event["service"] == "organization"
        assert event["actor_role"] == "org_admin"
        assert event["actor_id"], "the event must name the actor who retired it"

    def test_the_retirement_preserves_the_branch_identity(self, client):
        before = _persisted(RETIRED)
        _retire(client)
        after = _persisted(RETIRED)
        for field in ("id", "organization_id", "name", "code"):
            assert after[field] == before[field], (
                f"{field} changed; a branch is retired, never rewritten")
        # The row is retained, not removed: the id still resolves.
        assert after["id"] == RETIRED

    def test_retiring_twice_is_a_no_op_that_says_so(self, client):
        _retire(client)
        baseline = len(_updated_events(RETIRED))
        again = _patch(client, RETIRED, {"status": "inactive"})
        assert again.status_code == 200, again.text
        assert _persisted(RETIRED)["status"] == "inactive"
        events = _updated_events(RETIRED)
        assert len(events) == baseline + 1
        assert events[-1]["before"]["status"] == "inactive"
        assert events[-1]["after"]["status"] == "inactive", (
            "a repeated retirement must not claim a second change")

    def test_an_unauthorised_role_cannot_retire_a_branch(self, client):
        # The trail is append-only (`.clinerules` §3), so events written by earlier
        # tests in this module are still there: the assertion is that this refusal
        # adds none, not that the module has written none.
        baseline = len(_updated_events(RETIRED))
        r = _patch(client, RETIRED, {"status": "inactive"}, user=RECP)
        assert r.status_code == 403, r.text
        assert _persisted(RETIRED)["status"] == "active"
        assert len(_updated_events(RETIRED)) == baseline, (
            "a refused retirement must write no branch.updated event")

    def test_another_organizations_administrator_gets_a_404(self, client):
        baseline = len(_updated_events(RETIRED))
        r = _patch(client, RETIRED, {"status": "inactive"}, user=OTHER_ADMIN)
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "not found"}
        assert _persisted(RETIRED)["status"] == "active"
        assert len(_updated_events(RETIRED)) == baseline


class TestTheCatalogue:
    """Two questions, two answers: what exists, and what may be chosen."""

    def test_the_default_catalogue_still_lists_a_retired_branch(self, client):
        _retire(client)
        ids = [row["id"] for row in _catalogue(client).json()]
        assert RETIRED in ids, ("an administrator must still be able to see — and "
                                "reactivate — a retired branch")
        assert KEPT in ids

    def test_the_operating_filter_excludes_the_retired_branch(self, client):
        _retire(client)
        rows = _catalogue(client, status="active").json()
        ids = [row["id"] for row in rows]
        assert RETIRED not in ids
        assert KEPT in ids
        assert next(r for r in rows if r["id"] == KEPT)["status"] == "active"

    def test_the_inactive_filter_returns_only_the_retired_one(self, client):
        _retire(client)
        ids = [row["id"] for row in _catalogue(client, status="inactive").json()]
        assert RETIRED in ids
        assert KEPT not in ids

    def test_an_unknown_status_filter_is_refused(self, client):
        r = _catalogue(client, status="retired")
        assert r.status_code == 422, r.text
        assert "active or inactive" in r.json()["detail"]

    def test_a_foreign_catalogue_is_still_a_non_disclosing_404(self, client):
        r = _catalogue(client, org=OTHER_ORG)
        assert r.status_code == 404
        assert r.json() == {"detail": "not found"}


class TestThePermittedSet:
    """Selection excludes a retired branch, for every kind of principal."""

    def test_an_organization_wide_role_is_no_longer_offered_it(self, client):
        _retire(client)
        ids = _permitted_ids(client)
        assert RETIRED not in ids
        assert KEPT in ids, "the legitimate operating branch must stay available"

    def test_a_branch_scoped_user_whose_branch_was_retired_is_offered_nothing(self, client):
        _retire(client)
        assert _permitted_ids(client, user=RECP) == [], (
            "an empty answer is the honest 'choose an active branch' state")
        assert _permitted_ids(client, user=ADMIN), (
            "other principals are unaffected by one branch's retirement")

    def test_the_branch_scoped_user_keeps_their_branch_while_it_is_active(self, client):
        assert _permitted_ids(client, user=RECP) == [RETIRED]

    def test_reactivation_returns_it_to_the_permitted_set(self, client):
        """The operation is reversible by a second PATCH — nothing was destroyed."""
        _retire(client)
        r = _patch(client, RETIRED, {"status": "active"})
        assert r.status_code == 200, r.text
        assert _persisted(RETIRED)["status"] == "active"
        assert RETIRED in _permitted_ids(client)
