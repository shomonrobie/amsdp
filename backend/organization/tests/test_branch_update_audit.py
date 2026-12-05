"""O-DPICK1-1 — ``branch.updated`` must record the state *before* the change.

The defect this module regresses
--------------------------------
``PATCH /api/v1/branches/{branch_id}`` (``organization/main.py``) applied the
update to the ORM row first and built its ``before`` dictionary **afterwards**, so
every ``branch.updated`` event the service wrote carried the *new* values in both
halves of the record.  The trail could not say what the branch was, which matters
most for the one change the D-PICK-1 assessment proposes (retiring a branch with
``{"status": "inactive"}``): the event meant to prove the before/after would have
read ``active → active``.

The oracle used here is deliberately independent of the implementation
-------------------------------------------------------------------
:func:`_persisted` reads the four mutable branch fields straight out of PostgreSQL
in a fresh session — once *before* the PATCH and once *after* it.  The assertions
compare the event's ``before``/``after`` payloads to those two observations field
for field.  That is what proves *when* the snapshot was taken: an implementation
that builds ``before`` after the ``setattr`` loop records the post-change row and
fails ``before == before_state``.  Asserting only that the two dictionaries differ
would pass even then, which is why it is not done here.

Behaviour that must **not** change
----------------------------------
Established rules this module pins down rather than redesigns:

* a no-op PATCH (no field supplied) is still audited — one event, reading
  ``before == after``, because nothing moved;
* an unparsable body is answered 422 by FastAPI and writes no ``branch.updated``
  event;
* a missing branch, a foreign-tenant branch and a caller without
  ``branch.manage`` are still refused (404/404/403 — a cross-tenant id is
  non-disclosing, ``.clinerules`` §3) and leave the row untouched;
* the branch update and its audit row share one transaction, so a failed audit
  write leaves no partially committed update behind.

The service installs a denial-audit hook (``request.denied``), so a refused call
*may* legitimately leave an audit row of that other action.  Every assertion below
therefore names the ``branch.updated`` action instead of counting rows.

Database safety: this module uses ``purge_org`` and is therefore classed
destructive by ``backend/conftest.py``; it runs only against the dedicated test
database (``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``, D-PICK-2), never ``amsdp``.
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org, uniq)
from common.models import AuditEvent, Branch

AUDIT_ORG = "o-dpick1-org"
AUDIT_BR = "o-dpick1-br"
OTHER_ORG = "o-dpick1-other"
OTHER_BR = "o-dpick1-other-br"
ADMIN = "o_dpick1_admin"
OTHER_ADMIN = "o_dpick1_other_admin"
RECP = "o_dpick1_recp"

#: The fields ``PATCH /api/v1/branches/{branch_id}`` can change, which is exactly
#: the set the service snapshots (``_BRANCH_AUDITED_FIELDS``).  Kept as a literal
#: on purpose: if the service's set drifts from the endpoint's, this module says so
#: instead of silently following it.
AUDITED_FIELDS = ("name", "address", "phone", "status")

#: The action these tests read, spelled once so a typo cannot turn a "no event"
#: assertion into a vacuous pass.
UPDATED = "branch.updated"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    """This module's own tenant, plus a second one for the isolation tests."""
    ensure_org(AUDIT_ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(AUDIT_BR, AUDIT_ORG)
    ensure_branch(OTHER_BR, OTHER_ORG)
    ensure_user(ADMIN, "org_admin", AUDIT_ORG, AUDIT_BR)
    ensure_user(OTHER_ADMIN, "org_admin", OTHER_ORG, OTHER_BR)
    ensure_user(RECP, "receptionist", AUDIT_ORG, AUDIT_BR)
    purge_org(AUDIT_ORG)
    purge_org(OTHER_ORG)
    yield
    # Reference rows (organizations, branches, staff users) stay: the audit trail
    # references them, and rewriting that trail is forbidden (.clinerules §3).
    purge_org(AUDIT_ORG)
    purge_org(OTHER_ORG)


def _persisted(branch_id):
    """The audited branch fields exactly as PostgreSQL holds them — the oracle."""
    with db_session() as s:
        row = s.query(Branch).filter(Branch.id == branch_id).one()
        return {field: getattr(row, field) for field in AUDITED_FIELDS}


def _updated_events(branch_id):
    """Every ``branch.updated`` payload naming *branch_id*, oldest first.

    Read as plain dictionaries inside the session: the assertions are about the
    stored JSON, not about a live ORM object that could still be refreshed.
    """
    with db_session() as s:
        rows = (s.query(AuditEvent)
                .filter(AuditEvent.action == UPDATED,
                        AuditEvent.target_id == branch_id)
                .order_by(AuditEvent.timestamp)
                .all())
        return [{"service": r.service,
                 "organization_id": r.organization_id,
                 "branch_id": r.branch_id,
                 "target_type": r.target_type,
                 "actor_id": r.actor_id,
                 "actor_role": r.actor_role,
                 "before": dict(r.before or {}),
                 "after": dict(r.after or {})} for r in rows]


def _latest(branch_id):
    events = _updated_events(branch_id)
    assert events, f"no {UPDATED} event was written for {branch_id}"
    return events[-1]


def _create_branch(client, name="Audit Branch"):
    """Create a branch through the API (the same path production uses)."""
    r = client.post("/api/v1/branches", headers=headers(ADMIN), json={
        "organization_id": AUDIT_ORG, "name": name,
        "code": uniq("BR").upper()})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def _patch(client, branch_id, body, *, user=ADMIN):
    return client.patch(f"/api/v1/branches/{branch_id}",
                        headers=headers(user), json=body)


class TestBranchUpdateAuditSnapshot:
    """The event must carry the branch state on either side of the change."""

    def test_before_snapshot_is_taken_before_the_mutation(self, client):
        """The regression: ``before`` is the pre-PATCH row, not the post-PATCH one.

        ``before_state`` is read from PostgreSQL *before* the request, so this
        assertion fails for any implementation that snapshots the already-mutated
        row — which is exactly what O-DPICK1-1 reported.
        """
        branch_id = _create_branch(client, name="Pre-change Branch")
        before_state = _persisted(branch_id)
        assert before_state["name"] == "Pre-change Branch"

        r = _patch(client, branch_id, {"name": "Post-change Branch"})
        assert r.status_code == 200, r.text

        after_state = _persisted(branch_id)
        assert after_state["name"] == "Post-change Branch"

        event = _latest(branch_id)
        assert event["before"] == before_state, (
            "the event's before payload is not the state the row held before the "
            "PATCH — the snapshot was taken after the mutation")
        assert event["after"] == after_state
        assert event["before"]["name"] == "Pre-change Branch"
        assert event["after"]["name"] == "Post-change Branch"
        assert event["before"] != event["after"]

    def test_every_changed_field_appears_in_both_snapshots(self, client):
        branch_id = _create_branch(client, name="Multi Old")
        before_state = _persisted(branch_id)

        r = _patch(client, branch_id, {"name": "Multi New",
                                       "address": "12 Audit Road",
                                       "phone": "+8801700000999",
                                       "status": "inactive"})
        assert r.status_code == 200, r.text

        after_state = _persisted(branch_id)
        event = _latest(branch_id)
        assert event["before"] == before_state
        assert event["after"] == after_state
        for field in AUDITED_FIELDS:
            assert event["before"][field] == before_state[field]
            assert event["after"][field] == after_state[field]
            assert event["before"][field] != event["after"][field], (
                f"{field} changed in the database but the event shows the same "
                "value on both sides")

    def test_unchanged_fields_are_identical_in_both_snapshots(self, client):
        branch_id = _create_branch(client, name="Mostly Unchanged")
        # Give the branch real values first, so "unchanged" is a value and not a
        # column default that would hide a wrong field selection.
        assert _patch(client, branch_id, {"address": "5 Audit Lane",
                                          "phone": "+8801700000123"}
                      ).status_code == 200
        before_state = _persisted(branch_id)

        assert _patch(client, branch_id, {"name": "Renamed Only"}).status_code == 200

        event = _latest(branch_id)
        assert event["before"] == before_state
        for field in ("address", "phone", "status"):
            assert event["before"][field] == before_state[field]
            assert event["after"][field] == before_state[field], (
                f"{field} was not part of the request but the event changed it")
        assert event["before"]["name"] != event["after"]["name"]

    def test_the_event_names_the_entity_tenant_and_actor(self, client):
        admin_id = ensure_user(ADMIN, "org_admin", AUDIT_ORG, AUDIT_BR)
        branch_id = _create_branch(client, name="Metadata Branch")

        assert _patch(client, branch_id, {"name": "Metadata Branch Renamed"}
                      ).status_code == 200

        event = _latest(branch_id)
        assert event["service"] == "organization"
        assert event["target_type"] == "branch"
        assert event["organization_id"] == AUDIT_ORG
        assert event["branch_id"] == branch_id
        assert event["actor_id"] == admin_id
        assert event["actor_role"] == "org_admin"


class TestBranchUpdateRefusals:
    """Refusal and no-op behaviour that the correction must not alter."""

    def test_no_op_update_is_still_audited_and_reads_as_no_change(self, client):
        """An empty body changes nothing — and the event says so truthfully.

        The pre-existing contract audits the call even when no field is supplied;
        that stays.  What changes is that the record no longer *implies* a change
        it cannot name.
        """
        branch_id = _create_branch(client, name="No-op Branch")
        before_state = _persisted(branch_id)
        written_before = len(_updated_events(branch_id))

        r = _patch(client, branch_id, {})
        assert r.status_code == 200, r.text

        assert _persisted(branch_id) == before_state
        events = _updated_events(branch_id)
        assert len(events) == written_before + 1, (
            "a no-op update is expected to be audited once")
        assert events[-1]["before"] == before_state
        assert events[-1]["after"] == before_state

    def test_invalid_body_writes_no_branch_updated_event(self, client):
        branch_id = _create_branch(client, name="Invalid Body Branch")
        before_state = _persisted(branch_id)
        written_before = len(_updated_events(branch_id))

        # ``name`` is a ``str``; an object cannot be coerced, so FastAPI answers 422
        # before the handler runs.
        r = _patch(client, branch_id, {"name": {"unexpected": "object"}})
        assert r.status_code == 422, r.text

        assert _persisted(branch_id) == before_state
        assert len(_updated_events(branch_id)) == written_before

    def test_missing_branch_is_a_404_and_writes_no_event(self, client):
        missing = "o-dpick1-missing-branch"
        r = _patch(client, missing, {"name": "Ghost Branch"})
        assert r.status_code == 404
        assert _updated_events(missing) == []

    def test_foreign_tenant_branch_is_a_404_and_is_left_untouched(self, client):
        before_state = _persisted(OTHER_BR)
        admin_id = ensure_user(ADMIN, "org_admin", AUDIT_ORG, AUDIT_BR)

        r = _patch(client, OTHER_BR, {"name": "Hijacked Branch"})
        assert r.status_code == 404, (
            "a cross-tenant branch must be a non-disclosing 404, never 403")

        assert _persisted(OTHER_BR) == before_state
        assert [e for e in _updated_events(OTHER_BR)
                if e["actor_id"] == admin_id] == []

    def test_caller_without_branch_manage_gets_403_and_no_event(self, client):
        branch_id = _create_branch(client, name="Guarded Branch")
        before_state = _persisted(branch_id)

        r = _patch(client, branch_id, {"name": "Receptionist Edit"}, user=RECP)
        assert r.status_code == 403, r.text

        assert _persisted(branch_id) == before_state
        assert _updated_events(branch_id) == []


class TestBranchUpdateTransaction:
    """The branch change and its audit row share one transaction."""

    def test_a_failed_audit_write_leaves_no_partial_update(self, client, monkeypatch):
        """If the audit store fails, the branch must not have moved either.

        Patching ``record_audit`` where the handler looks it up — the module global
        — is the only way to fail the write without touching the database, and the
        handler's own ``except``/``rollback`` is what this asserts.
        """
        import organization.main as service_main

        branch_id = _create_branch(client, name="Transaction Branch")
        before_state = _persisted(branch_id)

        def _explode(*args, **kwargs):
            raise RuntimeError("audit store unavailable")

        monkeypatch.setattr(service_main, "record_audit", _explode)
        with pytest.raises(RuntimeError):
            _patch(client, branch_id, {"name": "Never Committed"})

        assert _persisted(branch_id) == before_state, (
            "the branch update was committed even though its audit row was not")
        assert _updated_events(branch_id) == []

