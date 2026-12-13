"""O-DPICK1-1b — ``organization.updated`` must record the state *before* the change.

The defect this module regresses
--------------------------------
``PATCH /api/v1/orgs/{org_id}`` (``organization/main.py``) ran its ``setattr`` loop
on the ORM row first and built the audit event **afterwards**, from the
already-mutated object:

    before={"name": org.name, "status": org.status},
    after={"name": org.name, "status": org.status},

so both halves of every ``organization.updated`` event carried the *new* values and
the ``before`` half was not a record of anything the organization ever was.  The
payload was also narrower than the endpoint: ``address``, ``timezone`` and ``locale``
can be changed here but never appeared in the event, so those changes were not
audited at all beyond a "something happened" row.

The oracle used here is deliberately independent of the implementation
---------------------------------------------------------------------
:func:`_persisted` reads the five mutable organization fields straight out of
PostgreSQL in a fresh session — once *before* the PATCH and once *after* it — and the
assertions compare the event's ``before``/``after`` payloads to those two
observations field by field.  That is what proves *when* the snapshot was taken: an
implementation that builds ``before`` after the ``setattr`` loop records the
post-change row and fails ``before == before_state``.  Asserting only that the two
dictionaries differ would pass against the defect, so it is not done here.

Behaviour that must **not** change
----------------------------------
Established rules this module pins down rather than redesigns:

* a no-op PATCH (no field supplied) is still audited — one event, reading
  ``before == after``, because nothing moved;
* an unparsable body is answered 422 by FastAPI and writes no
  ``organization.updated`` event;
* a missing organization, a foreign-tenant organization and a caller without
  ``org.manage`` are still refused (404/404/403 — a cross-tenant id is
  non-disclosing, ``.clinerules`` §3) and leave the row untouched;
* the organization update and its audit row share one transaction, so a failed
  audit write leaves no partially committed update behind.

The service installs a denial-audit hook (``request.denied``), so a refused call
*may* legitimately leave an audit row of that other action.  Every assertion below
therefore names the ``organization.updated`` action instead of counting rows.

Database safety: this module uses ``purge_org`` and is therefore classed destructive
by ``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``, D-PICK-2), never ``amsdp``.
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org)
from common.models import AuditEvent, Organization

ORG = "o-dpick1b-org"
BR = "o-dpick1b-br"
OTHER_ORG = "o-dpick1b-other"
OTHER_BR = "o-dpick1b-other-br"
ADMIN = "o_dpick1b_admin"
OTHER_ADMIN = "o_dpick1b_other_admin"
RECP = "o_dpick1b_recp"

#: The fields ``PATCH /api/v1/orgs/{org_id}`` can change, which is exactly the set
#: the service snapshots (``_ORG_AUDITED_FIELDS``).  Kept as a literal on purpose: if
#: the service's set drifts from the endpoint's, this module says so instead of
#: silently following it.
#:
#: ``facility_type`` joined the set in ``VS-02`` (POB-01): the organisation's type
#: became editable and therefore auditable, and the literal follows the endpoint —
#: which is exactly the drift this constant exists to surface.  The event's
#: ``before``/``after`` payloads are compared to the persisted row field by field,
#: so a snapshot that gained a field without the endpoint accepting it (or the
#: reverse) fails here.
AUDITED_FIELDS = ("name", "address", "timezone", "locale", "facility_type",
                  "status")


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    """This module's own tenant, plus a second one for the isolation tests."""
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BR, ORG)
    ensure_branch(OTHER_BR, OTHER_ORG)
    ensure_user(ADMIN, "org_admin", ORG, BR)
    ensure_user(OTHER_ADMIN, "org_admin", OTHER_ORG, OTHER_BR)
    ensure_user(RECP, "receptionist", ORG, BR)
    purge_org(ORG)
    purge_org(OTHER_ORG)
    yield
    # Reference rows (organizations, branches, staff users) stay: the audit trail
    # references them, and rewriting that trail is forbidden (.clinerules §3).
    purge_org(ORG)
    purge_org(OTHER_ORG)


def _persisted(org_id=ORG):
    """The audited organization fields exactly as PostgreSQL holds them — the oracle."""
    with db_session() as s:
        row = s.query(Organization).filter(Organization.id == org_id).one()
        return {field: getattr(row, field) for field in AUDITED_FIELDS}


def _updated_events(org_id):
    """Every ``organization.updated`` payload naming *org_id*, oldest first.

    Read as plain dictionaries inside the session: the assertions are about the
    stored JSON, not about a live ORM object that could still be refreshed.
    """
    with db_session() as s:
        rows = (s.query(AuditEvent)
                .filter(AuditEvent.action == UPDATED,
                        AuditEvent.target_id == org_id)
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


def _latest(org_id=ORG):
    events = _updated_events(org_id)
    assert events, f"no {UPDATED} event was written for {org_id}"
    return events[-1]


def _patch(client, body, *, org_id=ORG, user=ADMIN):
    return client.patch(f"/api/v1/orgs/{org_id}",
                        headers=headers(user), json=body)


def _seed(client, **overrides):
    """Put the module's organization into a known, fully populated state.

    Through the endpoint, so the seeding itself is an audited production-path
    write; every test reads its own ``before_state`` from PostgreSQL afterwards,
    so the seeding event is never mistaken for the one under test.
    """
    body = dict(BASE_STATE)
    body.update(overrides)
    assert _patch(client, body).status_code == 200
    return _persisted()


class TestOrgUpdateAuditSnapshot:
    """The event must carry the organization state on either side of the change."""

    def test_before_snapshot_is_taken_before_the_mutation(self, client):
        """The regression: ``before`` is the pre-PATCH row, not the post-PATCH one.

        ``before_state`` is read from PostgreSQL *before* the request, so this
        assertion fails for any implementation that snapshots the already-mutated
        row — which is exactly what O-DPICK1-1b reported.
        """
        before_state = _seed(client)
        assert before_state["name"] == "O-DPICK1b Clinic"

        r = _patch(client, {"name": "O-DPICK1b Renamed"})
        assert r.status_code == 200, r.text

        after_state = _persisted()
        assert after_state["name"] == "O-DPICK1b Renamed"

        event = _latest()
        assert event["before"] == before_state, (
            "the event's before payload is not the state the row held before the "
            "PATCH — the snapshot was taken after the mutation")
        assert event["after"] == after_state
        assert event["before"]["name"] == "O-DPICK1b Clinic"
        assert event["after"]["name"] == "O-DPICK1b Renamed"
        assert event["before"] != event["after"]

    def test_every_changed_field_appears_in_both_snapshots(self, client):
        """All six mutable fields are audited — not just the two that used to be."""
        before_state = _seed(client)

        r = _patch(client, {"name": "O-DPICK1b Renamed",
                            "address": "9 Audit Avenue",
                            "timezone": "Asia/Kolkata",
                            "locale": "bn",
                            "facility_type": "hospital",
                            "status": "inactive"})
        assert r.status_code == 200, r.text

        after_state = _persisted()
        event = _latest()
        assert event["before"] == before_state
        assert event["after"] == after_state
        for field in AUDITED_FIELDS:
            assert event["before"][field] == before_state[field]
            assert event["after"][field] == after_state[field]
            assert event["before"][field] != event["after"][field], (
                f"{field} changed in the database but the event shows the same "
                "value on both sides")

    def test_unchanged_fields_are_identical_in_both_snapshots(self, client):
        """A rename does not make the other four fields look changed."""
        before_state = _seed(client)

        assert _patch(client, {"name": "O-DPICK1b Renamed Only"}).status_code == 200

        event = _latest()
        assert event["before"] == before_state
        for field in ("address", "timezone", "locale", "status"):
            assert event["before"][field] == before_state[field]
            assert event["after"][field] == before_state[field], (
                f"{field} was not part of the request but the event changed it")
        assert event["before"]["name"] != event["after"]["name"]

    def test_the_event_names_the_entity_tenant_and_actor(self, client):
        """Identity columns of the event are unchanged by the correction."""
        admin_id = ensure_user(ADMIN, "org_admin", ORG, BR)
        _seed(client)

        assert _patch(client, {"name": "O-DPICK1b Metadata"}).status_code == 200

        event = _latest()
        assert event["service"] == "organization"
        assert event["target_type"] == "organization"
        assert event["organization_id"] == ORG
        assert event["branch_id"] is None, (
            "an organization is not a branch; the event must not invent one")
        assert event["actor_id"] == admin_id
        assert event["actor_role"] == "org_admin"


class TestOrgUpdateRefusals:
    """Refusal and no-op behaviour that the correction must not alter."""

    def test_no_op_update_is_still_audited_and_reads_as_no_change(self, client):
        """An empty body changes nothing — and the event says so truthfully."""
        before_state = _seed(client)
        written_before = len(_updated_events(ORG))

        r = _patch(client, {})
        assert r.status_code == 200, r.text

        assert _persisted() == before_state
        events = _updated_events(ORG)
        assert len(events) == written_before + 1, (
            "a no-op update is expected to be audited once")
        assert events[-1]["before"] == before_state
        assert events[-1]["after"] == before_state

    def test_invalid_body_writes_no_organization_updated_event(self, client):
        before_state = _seed(client)
        written_before = len(_updated_events(ORG))

        # ``name`` is a ``str``; an object cannot be coerced, so FastAPI answers 422
        # before the handler runs.
        r = _patch(client, {"name": {"unexpected": "object"}})
        assert r.status_code == 422, r.text

        assert _persisted() == before_state
        assert len(_updated_events(ORG)) == written_before

    def test_missing_organization_is_a_404_and_writes_no_event(self, client):
        missing = "o-dpick1b-missing-org"
        r = _patch(client, {"name": "Ghost Org"}, org_id=missing)
        assert r.status_code == 404
        assert _updated_events(missing) == []

    def test_foreign_tenant_organization_is_a_404_and_is_left_untouched(self, client):
        before_state = _persisted(OTHER_ORG)
        admin_id = ensure_user(ADMIN, "org_admin", ORG, BR)

        r = _patch(client, {"name": "Hijacked Org"}, org_id=OTHER_ORG)
        assert r.status_code == 404, (
            "a cross-tenant organization must be a non-disclosing 404, never 403")

        assert _persisted(OTHER_ORG) == before_state
        assert [e for e in _updated_events(OTHER_ORG)
                if e["actor_id"] == admin_id] == []

    def test_caller_without_org_manage_gets_403_and_no_event(self, client):
        before_state = _seed(client)
        written_before = len(_updated_events(ORG))

        r = _patch(client, {"name": "Receptionist Edit"}, user=RECP)
        assert r.status_code == 403, r.text

        assert _persisted() == before_state
        assert len(_updated_events(ORG)) == written_before


class TestOrgUpdateTransaction:
    """The organization change and its audit row share one transaction."""

    def test_a_failed_audit_write_leaves_no_partial_update(self, client, monkeypatch):
        """If the audit store fails, the organization must not have moved either.

        Patching ``record_audit`` where the handler looks it up — the module global
        — is the only way to fail the write without touching the database, and the
        handler's own ``except``/``rollback`` is what this asserts.
        """
        import organization.main as service_main

        before_state = _seed(client)
        written_before = len(_updated_events(ORG))

        def _explode(*args, **kwargs):
            raise RuntimeError("audit store unavailable")

        monkeypatch.setattr(service_main, "record_audit", _explode)
        with pytest.raises(RuntimeError):
            _patch(client, {"name": "Never Committed"})

        assert _persisted() == before_state, (
            "the organization update was committed even though its audit row was not")
        assert len(_updated_events(ORG)) == written_before


#: The action these tests read, spelled once so a typo cannot turn a "no event"
#: assertion into a vacuous pass.
UPDATED = "organization.updated"

#: The state every test starts from — six distinct values that are *not* the column
#: defaults (``""``, ``Asia/Dhaka``, ``bn``, ``active``, ``hospital``), so
#: "unchanged" is real data and a changed field cannot look changed merely because
#: a default was missing.  ``facility_type`` is named here since ``VS-02`` so the
#: seeded type is this module's, not whatever ``ensure_org`` happened to insert.
BASE_STATE = {"name": "O-DPICK1b Clinic", "address": "7 Audit Street",
              "timezone": "Asia/Dhaka", "locale": "en",
              "facility_type": "clinic", "status": "active"}
