"""VS-02 — organisation profile, organisation types and the facility hierarchy.

The slice's own acceptance criteria (``docs/plan/AMSDP_Numbered_Vertical_Slice_
Task_List_V1.0.md`` §6, VS-02 P7) are what this module asserts, in the same
order, with the same numbering:

1. every approved organisation type is creatable and *visibly distinct* — the
   value is stored, validated and returned on the read the interface renders;
2. an independent doctor's chamber is created and used with **zero floors and
   zero rooms**, and a room may exist without a floor or a department;
3. cross-tenant **and cross-branch** writes are a non-disclosing ``404`` **and
   are audited**;
4. deactivating a branch removes it from the operating selectors while staff,
   the branch row and the facility structure stay intact — record counts
   verified unchanged either side of the act;
5. a duplicate branch code is a deterministic, client-visible **409**, never a
   ``500``.

Criterion 3's cross-branch half is now proved on the **branch write** itself: PO
decision ``POB-32`` (2026-12-13, closing ``VT-OPEN-1``) granted ``branch.manage``
to ``branch_admin`` **within its own branch**, so
``PATCH /api/v1/branches/{id}`` reaches ``require_branch_access`` instead of
stopping at the capability gate.  The own-branch ``200`` / other-branch ``404``
pair in ``TestStructuralWriteScope`` is that proof, and the branch-scoped caller
is refused the **creation** of a branch — creation is organization-wide.

Two further properties belong to the slice's P4/P9 and are pinned here because
they are behaviours, not documentation:

* an organisation **status** or **type** that no reader understands is refused
  (422) instead of stored (a row at ``"Active"`` is invisible to every
  ``status == "active"`` filter);
* per-organisation settings are **stored here and activated later, never
  silently switched on**: a settings blob supplied to ``POST /api/v1/orgs`` is
  refused, and a newly provisioned organisation has doctor queue-calling
  disabled.

Vocabulary authority: ``POB-01`` (``docs/decisions/AMSDP_Owner_Decisions_
Baseline_10_December_2026_V1.0.md`` §4) names four types — Hospital, Clinic,
Diagnostic Center, Independent Doctor / Chamber.  The vertical-slice task list
writes the fourth as "independent doctor, chamber", which reads as five; the
baseline decision is the authority and ``common/config.ORG_TYPES`` carries the
four slugs, with ``"chamber"`` accepted as an **input alias** for the fourth.

Nothing here is a schema change: every table and constraint used already exists
(``5f3fce6757cf`` for organisations and branches, ``f7d2b4c6e8a1`` for the
facility hierarchy), so ``GATE-MIG`` is not engaged by this slice.

Database safety: this module uses ``purge_org`` and is therefore classed
destructive by ``backend/conftest.py``; it runs only against the dedicated test
database (``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``, D-PICK-2), never
``amsdp`` (``.clinerules`` §13.5).
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org, uniq)
from common.config import ORG_TYPES
from common.denial_audit import DENIAL_ACTION
from common.models import (AuditEvent, Branch, FacilityDepartment, FacilityFloor,
                           FacilityRoom, Organization, StaffUser)

ORG = "o-vs02-org"
BR = "o-vs02-br"
BR2 = "o-vs02-br2"
OTHER_ORG = "o-vs02-other"
OTHER_BR = "o-vs02-otherbr"
PLATFORM = "o_vs02_platform"
ADMIN = "o_vs02_admin"
BRANCH_ADMIN = "o_vs02_bradmin"
RECP = "o_vs02_recp"
OTHER_ADMIN = "o_vs02_otheradm"

#: The organization action this module reads when it wants to prove a write was
#: recorded.  Spelled once so a typo cannot turn an assertion into a vacuous pass.
ORG_UPDATED = "organization.updated"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    """This module's tenant, a second tenant, and a clean slate per test."""
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BR, ORG)
    ensure_branch(BR2, ORG)
    ensure_branch(OTHER_BR, OTHER_ORG)
    ensure_user(PLATFORM, "super_admin", ORG, BR)
    ensure_user(ADMIN, "org_admin", ORG, BR)
    ensure_user(BRANCH_ADMIN, "branch_admin", ORG, BR2)
    ensure_user(RECP, "receptionist", ORG, BR)
    ensure_user(OTHER_ADMIN, "org_admin", OTHER_ORG, OTHER_BR)
    purge_org(ORG)
    purge_org(OTHER_ORG)
    # Deactivation is a column change on a *reference* row, which the purge
    # deliberately leaves in place: a previous test's retirement must not leak
    # into this one.  Facility floors, departments and rooms are reference rows
    # for the same reason, so a test that creates one must give it a unique name
    # — otherwise the second run of this module collides with the first run's row
    # (409) rather than exercising what it meant to.
    _set_branch_status(BR, "active")
    _set_branch_status(BR2, "active")
    yield
    # Reference rows stay: the audit trail references them, and rewriting that
    # trail is forbidden (.clinerules §3).
    purge_org(ORG)
    purge_org(OTHER_ORG)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _set_branch_status(branch_id, status):
    """Fixture setup only — the endpoint is the subject of these tests."""
    with db_session() as s:
        row = s.query(Branch).filter(Branch.id == branch_id).one()
        row.status = status
        s.commit()


def _create_org(client, **overrides):
    """Provision a tenant through the platform route (POB-29)."""
    body = {"name": "VS-02 Clinic", "code": uniq("VS02").upper(),
            "address": "Dhaka"}
    body.update(overrides)
    return client.post("/api/v1/orgs", headers=headers(PLATFORM), json=body)


def _org_row(org_id):
    with db_session() as s:
        row = s.query(Organization).filter(Organization.id == org_id).one()
        return {"id": row.id, "name": row.name, "code": row.code,
                "facility_type": row.facility_type, "status": row.status,
                "config": dict(row.config or {})}


def _org_events(org_id):
    """Every ``organization.updated`` payload naming *org_id*, oldest first."""
    with db_session() as s:
        rows = (s.query(AuditEvent)
                .filter(AuditEvent.action == ORG_UPDATED,
                        AuditEvent.target_id == org_id)
                .order_by(AuditEvent.timestamp).all())
        return [{"service": r.service, "organization_id": r.organization_id,
                 "actor_id": r.actor_id, "actor_role": r.actor_role,
                 "before": dict(r.before or {}),
                 "after": dict(r.after or {})} for r in rows]


def _denials(target_id):
    """Denied-request rows for one ``"METHOD /path"`` target (Q-2)."""
    with db_session() as s:
        rows = (s.query(AuditEvent)
                .filter(AuditEvent.action == DENIAL_ACTION,
                        AuditEvent.target_id == target_id)
                .order_by(AuditEvent.timestamp).all())
        return [{"service": r.service, "organization_id": r.organization_id,
                 "actor_id": r.actor_id, "actor_role": r.actor_role,
                 "reason": r.reason, "after": dict(r.after or {})} for r in rows]


def _counts(org_id, branch_id):
    """Row counts a deactivation must not change (P7.4)."""
    with db_session() as s:
        return {
            "branches": s.query(Branch).filter(
                Branch.organization_id == org_id).count(),
            "staff": s.query(StaffUser).filter(
                StaffUser.organization_id == org_id,
                StaffUser.branch_id == branch_id).count(),
            "floors": s.query(FacilityFloor).filter(
                FacilityFloor.branch_id == branch_id).count(),
            "departments": s.query(FacilityDepartment).filter(
                FacilityDepartment.branch_id == branch_id).count(),
            "rooms": s.query(FacilityRoom).filter(
                FacilityRoom.branch_id == branch_id).count(),
        }


def _patch_branch(client, branch_id, body, *, user=ADMIN):
    return client.patch(f"/api/v1/branches/{branch_id}",
                        headers=headers(user), json=body)


# ---------------------------------------------------------------------------
# Criterion 1 — the approved organisation types
# ---------------------------------------------------------------------------

class TestOrganisationTypes:
    """``POB-01`` — four types, creatable, validated and visibly distinct."""

    @pytest.mark.parametrize("slug", ORG_TYPES)
    def test_every_approved_type_is_creatable(self, client, slug):
        r = _create_org(client, name=f"VS-02 {slug}", facility_type=slug)
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["facility_type"] == slug, (
            "the type the caller named is the type that is stored")
        assert _org_row(body["id"])["facility_type"] == slug

    def test_the_read_returns_the_type_so_the_interface_can_show_it(self, client):
        org_id = _create_org(client, facility_type="diagnostic_center").json()["id"]
        r = client.get(f"/api/v1/orgs/{org_id}", headers=headers(ADMIN))
        # The reading principal belongs to another organization, so the
        # non-disclosing 404 is the correct answer; the platform administrator
        # reads its own provisioned tenant.
        assert r.status_code == 404, r.text
        r = client.get(f"/api/v1/orgs/{org_id}", headers=headers(PLATFORM))
        assert r.status_code == 200, r.text
        assert r.json()["facility_type"] == "diagnostic_center"

    def test_an_approved_spelling_is_normalised_onto_its_slug(self, client):
        centre = _create_org(client, facility_type="Diagnostic Centre")
        assert centre.status_code == 201, centre.text
        assert centre.json()["facility_type"] == "diagnostic_center"
        chamber = _create_org(client, facility_type="Chamber")
        assert chamber.status_code == 201, chamber.text
        assert chamber.json()["facility_type"] == "independent_doctor", (
            "POB-01's 'Independent Doctor / Chamber' is one type, not two")

    def test_an_unapproved_type_is_refused_and_nothing_is_created(self, client):
        code = uniq("VS02BAD").upper()
        r = _create_org(client, code=code, facility_type="nursing_home")
        assert r.status_code == 422, r.text
        assert "facility_type must be one of" in r.json()["detail"]
        with db_session() as s:
            assert s.query(Organization).filter(
                Organization.code == code).first() is None, (
                "a refused type must not leave a provisioned organisation")

    def test_the_refusal_names_every_approved_type(self, client):
        r = _create_org(client, facility_type="polyclinic")
        detail = r.json()["detail"]
        for slug in ORG_TYPES:
            assert slug in detail, f"{slug} must be named in the refusal"

    def test_the_default_is_the_column_default_when_no_type_is_named(self, client):
        r = _create_org(client)
        assert r.status_code == 201, r.text
        assert r.json()["facility_type"] == "hospital"

    def test_the_type_can_be_changed_and_the_change_is_audited(self, client):
        before_state = _org_row(ORG)
        assert before_state["facility_type"] == "clinic"
        r = client.patch(f"/api/v1/orgs/{ORG}", headers=headers(ADMIN),
                         json={"facility_type": "diagnostic_center"})
        assert r.status_code == 200, r.text
        assert r.json()["facility_type"] == "diagnostic_center"
        assert _org_row(ORG)["facility_type"] == "diagnostic_center"
        event = _org_events(ORG)[-1]
        assert event["before"]["facility_type"] == "clinic", (
            "the before half must be the state the row held (O-DPICK1-1b)")
        assert event["after"]["facility_type"] == "diagnostic_center"
        assert event["actor_role"] == "org_admin"
        # The deactivation/rename the fixture's next test relies on must not be
        # left behind by this one.
        restored = client.patch(f"/api/v1/orgs/{ORG}", headers=headers(ADMIN),
                                json={"facility_type": "clinic"})
        assert restored.status_code == 200, restored.text

    def test_an_unapproved_type_change_is_refused_and_the_row_is_untouched(self, client):
        before_state = _org_row(ORG)
        r = client.patch(f"/api/v1/orgs/{ORG}", headers=headers(ADMIN),
                         json={"facility_type": "nursing_home"})
        assert r.status_code == 422, r.text
        assert _org_row(ORG)["facility_type"] == before_state["facility_type"]

    def test_a_staff_member_cannot_change_the_type(self, client):
        before_state = _org_row(ORG)
        r = client.patch(f"/api/v1/orgs/{ORG}", headers=headers(RECP),
                         json={"facility_type": "hospital"})
        assert r.status_code == 403, r.text
        assert _org_row(ORG)["facility_type"] == before_state["facility_type"]


# ---------------------------------------------------------------------------
# Criterion 5 — a duplicate code is a conflict, not a server error
# ---------------------------------------------------------------------------

class TestBranchCodeConflict:
    """``uq_branch_org_code`` must reach the client as a 409 (P7.5)."""

    def _create_branch(self, client, *, code, org_id=ORG, user=ADMIN,
                       name="VS-02 Branch"):
        return client.post("/api/v1/branches", headers=headers(user), json={
            "organization_id": org_id, "name": name, "code": code})

    def test_a_duplicate_code_is_a_conflict_not_a_server_error(self, client):
        code = uniq("VSC").upper()
        first = self._create_branch(client, code=code)
        assert first.status_code == 201, first.text
        second = self._create_branch(client, code=code, name="Duplicate")
        assert second.status_code == 409, (
            f"a duplicate branch code answered {second.status_code}; a client "
            "must be told what to change, never handed a 500")
        assert code in second.json()["detail"]
        with db_session() as s:
            assert s.query(Branch).filter(
                Branch.organization_id == ORG,
                Branch.code == code).count() == 1

    def test_the_conflict_is_case_insensitive(self, client):
        code = uniq("vsd").upper()
        assert self._create_branch(client, code=code).status_code == 201
        clash = self._create_branch(client, code=code.lower())
        assert clash.status_code == 409, clash.text

    def test_the_same_code_is_allowed_in_another_organization(self, client):
        code = uniq("VSE").upper()
        assert self._create_branch(client, code=code).status_code == 201
        other = self._create_branch(client, code=code, org_id=OTHER_ORG,
                                    user=OTHER_ADMIN)
        assert other.status_code == 201, (
            "uniqueness is per organization, not platform-wide: " + other.text)

    def test_a_duplicate_organization_code_is_a_conflict(self, client):
        code = uniq("VSORG").upper()
        assert _create_org(client, code=code).status_code == 201
        again = _create_org(client, code=code)
        assert again.status_code == 409, again.text
        assert code in again.json()["detail"]


# ---------------------------------------------------------------------------
# Criterion 2 — a chamber with no floors and no rooms
# ---------------------------------------------------------------------------

class TestChamberWithoutFloors:
    """``POB-02`` — a chamber must never be forced to invent levels it does not use."""

    def _chamber(self, client):
        """A brand-new chamber tenant: nothing exists in it but the branch."""
        org = _create_org(client, facility_type="independent_doctor",
                          name="VS-02 Chamber")
        assert org.status_code == 201, org.text
        org_id = org.json()["id"]
        branch = client.post("/api/v1/branches", headers=headers(PLATFORM), json={
            "organization_id": org_id, "name": "Chamber", "code": "MAIN"})
        assert branch.status_code == 201, branch.text
        return org_id, branch.json()["id"]

    def test_a_chamber_is_created_and_used_with_zero_floors_and_zero_rooms(self, client):
        org_id, branch_id = self._chamber(client)
        assert _org_row(org_id)["facility_type"] == "independent_doctor"
        tree = client.get(f"/api/v1/branches/{branch_id}/facility",
                          headers=headers(PLATFORM))
        assert tree.status_code == 200, tree.text
        body = tree.json()
        assert body["floors"] == [] and body["departments"] == []
        assert body["rooms"] == [], (
            "an empty structure is not an error — nothing may be auto-created "
            "to fill the levels the chamber does not use")
        counts = _counts(org_id, branch_id)
        assert counts["floors"] == 0 and counts["rooms"] == 0

    def test_a_chamber_branch_still_answers_every_read_that_needs_a_branch(self, client):
        """The hierarchy is optional, so no read may require it."""
        org_id, branch_id = self._chamber(client)
        for path in (f"/api/v1/branches/{branch_id}",
                     f"/api/v1/branches/{branch_id}/floors",
                     f"/api/v1/branches/{branch_id}/departments",
                     f"/api/v1/branches/{branch_id}/rooms",
                     f"/api/v1/orgs/{org_id}/branches"):
            r = client.get(path, headers=headers(PLATFORM))
            assert r.status_code == 200, f"{path} answered {r.status_code}: {r.text}"

    def test_a_room_may_exist_without_a_floor_or_a_department(self, client):
        _org_id, branch_id = self._chamber(client)
        room = client.post(f"/api/v1/branches/{branch_id}/rooms",
                           headers=headers(PLATFORM),
                           json={"name": "Consultation Room"})
        assert room.status_code == 201, room.text
        body = room.json()
        assert body["floor_id"] is None and body["department_id"] is None
        assert body["floor_name"] is None and body["department_name"] is None
        tree = client.get(f"/api/v1/branches/{branch_id}/facility",
                          headers=headers(PLATFORM)).json()
        assert [r["id"] for r in tree["rooms"]] == [body["id"]]
        assert tree["floors"] == []


# ---------------------------------------------------------------------------
# Criterion 3 — structural writes are scoped, and every denial is recorded
# ---------------------------------------------------------------------------

class TestStructuralWriteScope:
    """Cross-tenant **and** cross-branch writes: 404, audited, row untouched."""

    def test_a_foreign_tenants_branch_cannot_be_edited(self, client):
        target = f"PATCH /api/v1/branches/{BR}"
        baseline = len(_denials(target))
        r = _patch_branch(client, BR, {"name": "Hijacked"}, user=OTHER_ADMIN)
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "not found"}, (
            "a foreign branch must be indistinguishable from a missing one")
        with db_session() as s:
            assert s.query(Branch).filter(Branch.id == BR).one().name != "Hijacked"
        rows = _denials(target)
        assert len(rows) == baseline + 1, "a refused write must be recorded once"
        assert rows[-1]["organization_id"] == OTHER_ORG, (
            "the denial is attributed to the caller's own tenant, never guessed")
        assert rows[-1]["actor_role"] == "org_admin"
        assert rows[-1]["reason"] == "denied status=404"

    def test_a_branch_administrator_edits_only_its_own_branch(self, client):
        """``POB-32``: ``branch.manage`` reaches the branch in the token, no other.

        ``VS-02`` raised the question as ``VT-OPEN-1`` — *should a branch
        administrator hold ``branch.manage`` for its own branch?* — and the
        Product Owner answered **yes** (``POB-32``, 2026-12-13).  The token below
        is stamped with ``BR2``; the same caller, the same act:

        * another branch of the **same** organization (``BR``) — the
          non-disclosing ``404`` an unknown id gets, recorded once, row untouched;
        * an id that does not exist — a byte-identical refusal, so the caller
          learns nothing about which identifiers are real (``.clinerules`` §3);
        * its own branch (``BR2``) — ``200``, and the row really changes.

        The third case is what keeps the first honest: before ``POB-32`` this
        route answered ``403`` before the row was even loaded, so the scope check
        beneath it could not be reached through HTTP at all and the cross-branch
        half of criterion 3 lived on the *facility* path only.
        """
        target = f"PATCH /api/v1/branches/{BR}"
        baseline = len(_denials(target))
        foreign = _patch_branch(client, BR, {"status": "inactive"},
                                user=BRANCH_ADMIN)
        assert foreign.status_code == 404, foreign.text
        assert foreign.json() == {"detail": "not found"}, (
            "a branch outside the token's scope must be indistinguishable from "
            "a missing one")
        missing = _patch_branch(client, "o-vs02-no-such-branch",
                                {"status": "inactive"}, user=BRANCH_ADMIN)
        assert missing.status_code == 404
        assert missing.json() == foreign.json(), (
            "existing-but-foreign and non-existent must read the same")
        with db_session() as s:
            assert s.query(Branch).filter(Branch.id == BR).one().status == "active"
        rows = _denials(target)
        assert len(rows) == baseline + 1, "the refusal is recorded exactly once"
        assert rows[-1]["organization_id"] == ORG
        assert rows[-1]["actor_role"] == "branch_admin"
        assert rows[-1]["reason"] == "denied status=404"
        # The positive control: the same caller on its own branch succeeds.
        own = _patch_branch(client, BR2, {"address": "Own branch only"},
                            user=BRANCH_ADMIN)
        assert own.status_code == 200, (
            "the branch administrator must be able to administer its own "
            f"branch: {own.text}")
        assert own.json()["address"] == "Own branch only"
    def test_a_branch_administrator_with_no_branch_fails_closed(self, client):
        """A branch-stamped capability with no branch is refused, not widened.

        The token carries no branch, and the target is a real branch of the same
        organization: ``require_branch_access`` compares ``None`` with the target
        and answers the same non-disclosing ``404``.  Fails closed by
        construction — nothing in the route falls back to "the organization".
        """
        unscoped = uniq("o_vs02_nobr")
        ensure_user(unscoped, "branch_admin", ORG, None)
        r = _patch_branch(client, BR, {"status": "inactive"}, user=unscoped)
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "not found"}
        with db_session() as s:
            assert s.query(Branch).filter(Branch.id == BR).one().status == "active"

    def test_a_missing_branch_and_a_foreign_one_read_identically(self, client):
        """The 404 *body* must not tell "not here" from "not yours".

        Found while proving ``POB-32``: the branch routes raised a bare
        ``HTTPException(404)`` — detail ``"Not Found"``, FastAPI's default — while
        ``require_org_access`` and ``require_branch_access`` answer ``"not
        found"``.  The two refusals therefore differed by capitalisation, which
        is an existence oracle over the branch read (``.clinerules`` §3).  All
        four branch/organisation lookups in ``organization/main.py`` now carry
        the same body, and this pins the read path.
        """
        foreign = client.get(f"/api/v1/branches/{OTHER_BR}",
                             headers=headers(ADMIN))
        missing = client.get("/api/v1/branches/o-vs02-no-such-branch",
                             headers=headers(ADMIN))
        assert foreign.status_code == missing.status_code == 404
        assert foreign.json() == missing.json() == {"detail": "not found"}
        assert foreign.text == missing.text, "identical down to the bytes"

    def test_a_branch_administrator_cannot_create_a_branch(self, client):
        """Creation adds a branch to the **organization** — refused to the branch tier.

        ``POB-32`` grants the write half of ``branch.manage`` "within their
        assigned branch only" and forbids organization-wide privilege.  Creating
        a branch has no target branch to be confined to, so the route requires an
        organization-wide principal (``common.auth.AuthContext.
        is_organization_wide``) and answers ``403`` — the caller named its *own*
        organization, so this is a statement about its token, not a disclosure.
        """
        target = "POST /api/v1/branches"
        baseline = len(_denials(target))
        code = uniq("VS02BAD").upper()
        r = client.post("/api/v1/branches", headers=headers(BRANCH_ADMIN), json={
            "organization_id": ORG, "name": "Branch Admin Attempt",
            "code": code})
        assert r.status_code == 403, r.text
        with db_session() as s:
            assert s.query(Branch).filter(Branch.code == code).first() is None, (
                "a refused creation must leave no branch behind")
        rows = _denials(target)
        assert len(rows) == baseline + 1
        assert rows[-1]["actor_role"] == "branch_admin"
        assert rows[-1]["reason"] == "denied status=403"

    def test_an_organisation_administrator_still_creates_branches(self, client):
        """The positive control for the line above — and for ``POB-32``'s limit."""
        code = uniq("VS02OK").upper()
        r = client.post("/api/v1/branches", headers=headers(ADMIN), json={
            "organization_id": ORG, "name": "Org Admin Branch", "code": code})
        assert r.status_code == 201, r.text
        assert r.json()["code"] == code

    def test_the_matrix_grants_the_branch_tier_no_organization_power(self):
        """``POB-32`` is one capability, not a promotion — and so is ``POB-34``.

        Pinned as a matrix fact so a later widening is a decision rather than a
        quiet edit: the branch administrator writes **branches** and (since
        `POB-34`, 2026-12-14) **its own branch's staff**, and nothing
        organization-wide — and the operational roles gain no branch write.
        """
        from common.permissions import check

        assert check("branch.manage", "branch_admin") is True
        # `POB-34` / VS-04 `VT-OPEN-3`: staff management joins that grant for the
        # caller's **own** branch.  It is not organization power: the staff routes
        # confine it (`_branch_for`, `_managed_user`, the roster filter,
        # `create_staff_user`'s branch check), exactly as `require_branch_access`
        # confines `branch.manage` above.
        assert check("staff.manage", "branch_admin") is True
        for role in ("receptionist", "doctor", "assistant"):
            assert check("branch.manage", role) is False, role
        for capability in ("org.manage", "platform.admin", "platform.cross_org"):
            assert check(capability, "branch_admin") is False, capability

    def test_an_organisation_administrator_may_edit_its_own_branch(self, client):
        """The positive control for the line above: the capability exists."""
        r = _patch_branch(client, BR2, {"address": "Chattogram"}, user=ADMIN)
        assert r.status_code == 200, r.text
        assert r.json()["address"] == "Chattogram"
        assert _patch_branch(client, BR2, {"address": ""}).status_code == 200

    def test_the_branch_scope_helper_refuses_a_mismatched_branch(self):
        """The scope check ``update_branch`` applies after the capability gate.

        ``POB-32`` made this live: ``branch_admin`` now holds ``branch.manage``
        *and* carries a branch-stamped token, so the route reaches this check on
        every attempt (see ``test_a_branch_administrator_edits_only_its_own_branch``
        for the HTTP-level proof).  Pinned here as well, directly, because it is
        the single helper both the branch route and the facility routes rely on —
        a change in its contract must fail *this* test rather than silently widen
        the write path.
        """
        from fastapi import HTTPException

        from common.auth import AuthContext, require_branch_access

        def caller(role, branch_id):
            return AuthContext(user_id="u-vs02", organization_id=ORG,
                               branch_id=branch_id, role=role,
                               username="u_vs02", locale="en", status="active",
                               token_payload={})

        dependency = require_branch_access(BR)
        with pytest.raises(HTTPException) as refused:
            dependency(caller("branch_admin", BR2))
        assert refused.value.status_code == 404
        assert refused.value.detail == "not found", (
            "a branch outside the token's scope is indistinguishable from a "
            "missing one")
        assert dependency(caller("org_admin", BR2)) is not None, (
            "an org_admin may act on any branch of its own organization")
        with pytest.raises(HTTPException) as unscoped:
            require_branch_access(None)(caller("branch_admin", BR2))
        assert unscoped.value.status_code == 403, (
            "a missing target branch says something about the caller's own "
            "token, so it need not hide behind a 404")

    def test_a_branch_administrator_cannot_write_structure_into_another_branch(self, client):
        """The live cross-branch write path: ``_scoped_branch`` answers 404.

        A branch administrator *does* hold ``facility.manage``, so this is not a
        capability refusal: the request reaches the handler, the branch is
        resolved inside the tenant, and the token's branch scope refuses it.
        """
        target = f"POST /api/v1/branches/{BR}/rooms"
        baseline = len(_denials(target))
        r = client.post(f"/api/v1/branches/{BR}/rooms",
                        headers=headers(BRANCH_ADMIN), json={"name": "Ghost"})
        assert r.status_code == 404, r.text
        assert r.json() == {"detail": "not found"}
        assert _counts(ORG, BR)["rooms"] == 0, "nothing was written"
        rows = _denials(target)
        assert len(rows) == baseline + 1
        assert rows[-1]["organization_id"] == ORG, (
            "the same tenant — the confinement is the branch, not the tenant")
        assert rows[-1]["actor_role"] == "branch_admin"
        assert rows[-1]["reason"] == "denied status=404"
        # The same caller, the same act, on its own branch: 201.  Without this
        # the 404 above could be a capability refusal in disguise.  The name is
        # unique because the purge keeps facility rows (reference data).
        own = client.post(f"/api/v1/branches/{BR2}/rooms",
                          headers=headers(BRANCH_ADMIN),
                          json={"name": uniq("Own")})
        assert own.status_code == 201, own.text

    def test_a_foreign_tenants_facility_structure_cannot_be_written(self, client):
        target = f"POST /api/v1/branches/{BR}/rooms"
        baseline = len(_denials(target))
        r = client.post(f"/api/v1/branches/{BR}/rooms",
                        headers=headers(OTHER_ADMIN), json={"name": "Ghost"})
        assert r.status_code == 404, r.text
        assert len(_denials(target)) == baseline + 1

    def test_a_structural_change_is_audited_with_its_before_and_after(self, client):
        # ``purge_org`` keeps reference rows — branches, floors, rooms — because
        # the audit trail references them, so the floor code must be unique per
        # run or the second run of this module collides with the first run's row.
        created = client.post(f"/api/v1/branches/{BR}/floors",
                              headers=headers(ADMIN),
                              json={"name": uniq("Ground")})
        assert created.status_code == 201, created.text
        floor_id = created.json()["id"]
        retired = client.delete(f"/api/v1/floors/{floor_id}", headers=headers(ADMIN))
        assert retired.status_code == 200, retired.text
        with db_session() as s:
            rows = (s.query(AuditEvent)
                    .filter(AuditEvent.target_id == floor_id,
                            AuditEvent.target_type == "facility_floor")
                    .order_by(AuditEvent.timestamp).all())
        actions = [r.action for r in rows]
        assert actions == ["facility.floor.created", "facility.floor.retired"], (
            f"the structure's history must be complete and in order: {actions}")
        assert rows[0].organization_id == ORG and rows[0].branch_id == BR
        assert (rows[1].before or {})["status"] == "active"
        assert (rows[1].after or {})["status"] == "inactive", (
            "retiring is a recorded status change, never a deletion")


# ---------------------------------------------------------------------------
# Criterion 4 — deactivation preserves every other record
# ---------------------------------------------------------------------------

class TestDeactivationPreservesRecords:
    """A branch is deactivated, never deleted, and its history keeps resolving."""

    def test_deactivating_a_branch_leaves_every_other_record_in_place(self, client):
        baseline = _counts(ORG, BR)
        assert baseline["branches"] >= 2 and baseline["staff"] >= 1
        r = _patch_branch(client, BR, {"status": "inactive"})
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "inactive"
        after = _counts(ORG, BR)
        assert after == baseline, (
            "deactivation must not remove or rewrite anything: "
            f"{baseline} -> {after}")
        # The row keeps its identity, so every historical reference resolves.
        still = client.get(f"/api/v1/branches/{BR}", headers=headers(ADMIN))
        assert still.status_code == 200, still.text
        assert still.json()["name"] == r.json()["name"]
        assert still.json()["code"] == r.json()["code"]

    def test_a_deactivated_branch_leaves_the_operating_selectors(self, client):
        assert _patch_branch(client, BR, {"status": "inactive"}).status_code == 200
        operating = client.get(f"/api/v1/orgs/{ORG}/branches?status=active",
                               headers=headers(ADMIN)).json()
        assert BR not in [b["id"] for b in operating], (
            "a retired branch must not be offered for new work")
        assert BR2 in [b["id"] for b in operating]
        catalogue = client.get(f"/api/v1/orgs/{ORG}/branches",
                               headers=headers(ADMIN)).json()
        assert BR in [b["id"] for b in catalogue], (
            "the management screen must still show it, or it cannot be restored")
        permitted = client.get("/api/v1/me/branches", headers=headers(ADMIN)).json()
        assert BR not in [b["id"] for b in permitted]
        # Restore, so the next test starts from the state the fixture intends.
        assert _patch_branch(client, BR, {"status": "active"}).status_code == 200

    def test_an_unknown_status_is_refused_rather_than_stored(self, client):
        r = _patch_branch(client, BR, {"status": "retired"})
        assert r.status_code == 422, r.text
        assert r.json()["detail"] == "status must be one of active, inactive", (
            "the refusal names the vocabulary a reader understands; storing "
            "'retired' would hide the row from every status == 'active' filter")
        with db_session() as s:
            assert s.query(Branch).filter(Branch.id == BR).one().status == "active"


# ---------------------------------------------------------------------------
# P4 — settings are stored here, activated later, never silently switched on
# ---------------------------------------------------------------------------

class TestSettingsAreNotSilentlyOn:
    """Provisioning must not be a second, unaudited settings write path."""

    def test_a_settings_blob_is_refused_at_creation(self, client):
        code = uniq("VS02CFG").upper()
        r = _create_org(client, code=code, config={
            "queue_calling_config": {"doctor_queue_calling_enabled": True}})
        assert r.status_code == 422, r.text
        assert "audited" in r.json()["detail"]
        with db_session() as s:
            assert s.query(Organization).filter(
                Organization.code == code).first() is None

    def test_an_empty_settings_object_is_accepted(self, client):
        r = _create_org(client, config={})
        assert r.status_code == 201, r.text
        assert _org_row(r.json()["id"])["config"] == {}

    def test_a_new_organisation_does_not_have_doctor_queue_calling_switched_on(self, client):
        org_id = _create_org(client, facility_type="independent_doctor").json()["id"]
        r = client.get(f"/api/v1/orgs/{org_id}/queue-calling-config",
                       headers=headers(PLATFORM))
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["doctor_queue_calling_enabled"] is False, (
            "a facility type may not switch a privilege on: only the Product "
            "Owner's approved set (owner decision D) can, and it is still empty")
        assert body["default_doctor_queue_calling_enabled"] is False
