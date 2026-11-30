"""Policy API for *Include Doctor's Name in Queue Announcements* (2026-11-30).

The product-owner decision supersedes OD-3 / ANN-007. This module covers the
administration surfaces and their authorization matrix:

* the Organization Admin's organization-wide value (``org.manage``),
* the per-branch override — inherit / enabled / disabled (``org.manage``),
* the AMSDP Admin's organization-level policy (``platform.admin``),

and the two requirements that are easy to get wrong: an Organization Admin's
decision is never silently overwritten by a platform write, and a foreign
organization or branch is a non-disclosing **404**, never 403.

The resolver itself is tested without a database in
``backend/tests/test_doctor_name_announcement_policy.py``; the queue-entry
payload in ``backend/queuing/tests/test_queue_doctor_name_announcement.py``.
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                               ensure_user, headers, load_app)
from common.models import AuditEvent, Branch, Organization, PlatformAuditEvent

ORG = "dna-org"
BRANCH = "dna-branch"
BRANCH2 = "dna-branch-2"
OTHER_ORG = "dna-other-org"
OTHER_BRANCH = "dna-other-branch"
ADMIN = "dna_admin"
OTHER_ADMIN = "dna_other_admin"
PLATFORM = "dna_platform_admin"
DOCTOR = "dna_doctor"
RECP = "dna_recp"

ORG_PATH = f"/api/v1/orgs/{ORG}/doctor-name-announcement-config"
PLATFORM_PATH = "/api/v1/platform/doctor-name-announcement-config"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BRANCH, ORG)
    ensure_branch(BRANCH2, ORG)
    ensure_branch(OTHER_BRANCH, OTHER_ORG)
    ensure_user(ADMIN, "org_admin", ORG, BRANCH)
    ensure_user(OTHER_ADMIN, "org_admin", OTHER_ORG, OTHER_BRANCH)
    ensure_user(PLATFORM, "super_admin", ORG)
    ensure_user(DOCTOR, "doctor", ORG, BRANCH)
    ensure_user(RECP, "receptionist", ORG, BRANCH)
    _reset()
    yield
    # The reference rows stay (the audit trail points at them); the policy blocks
    # return to "nothing configured" so no other module inherits these edits.
    _reset()


def _reset():
    with db_session() as s:
        for org in s.query(Organization).filter(
                Organization.id.in_([ORG, OTHER_ORG])).all():
            org.config = {}
        for branch in s.query(Branch).filter(
                Branch.organization_id.in_([ORG, OTHER_ORG])).all():
            branch.config = {}
        s.commit()


def _branch_path(branch_id=BRANCH, org_id=ORG):
    return (f"/api/v1/orgs/{org_id}/branches/{branch_id}"
            f"/doctor-name-announcement-config")


def _get(client, path=ORG_PATH, user=ADMIN):
    return client.get(path, headers=headers(user))


def _put(client, path=ORG_PATH, user=ADMIN, value=True):
    return client.put(path, headers=headers(user),
                      json={"include_doctor_name": value})


def _branch_of(body, branch_id=BRANCH):
    return next(b for b in body["branches"] if b["branch_id"] == branch_id)


def _last_audit(action, target_id):
    with db_session() as s:
        return s.query(AuditEvent).filter(
            AuditEvent.action == action,
            AuditEvent.target_id == target_id,
        ).order_by(AuditEvent.timestamp.desc()).first()


class TestOrganizationScope:
    def test_the_default_is_disabled_and_says_so(self, client):
        r = _get(client)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["include_doctor_name"] is False
        assert body["source"] == "default"
        assert body["default_include_doctor_name"] is False
        assert body["organization"]["value"] is None
        assert body["platform"]["value"] is None

    def test_every_branch_is_listed_as_inheriting(self, client):
        body = _get(client).json()
        assert {b["branch_id"] for b in body["branches"]} >= {BRANCH, BRANCH2}
        for branch in body["branches"]:
            assert branch["branch_value"] == "inherit"
            assert branch["branch_overrides_organization"] is False
            assert branch["include_doctor_name"] is False
        assert body["branch_summary"]["inheriting"] == len(body["branches"])
        assert body["branch_summary"]["effective_enabled"] == 0

    def test_any_member_of_the_organization_may_read_it(self, client):
        for user in (ADMIN, DOCTOR, RECP):
            assert _get(client, user=user).status_code == 200, user

    def test_the_organization_admin_can_enable_it_and_says_who_did(
            self, client):
        r = _put(client, value=True)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["include_doctor_name"] is True
        assert body["source"] == "organization"
        assert body["organization"]["value"] is True
        assert body["organization"]["updated_by"], "the change must name its actor"
        assert body["organization"]["updated_at"]

    def test_the_change_is_audited_with_before_and_after(self, client):
        _put(client, value=True)
        evt = _last_audit("doctor_name_announcement_config.updated", ORG)
        assert evt is not None
        assert evt.before == {"include_doctor_name": False, "source": "default"}
        assert evt.after == {"include_doctor_name": True, "source": "organization"}
        assert evt.actor_id

    def test_it_can_be_turned_off_again(self, client):
        assert _put(client, value=True).json()["include_doctor_name"] is True
        body = _put(client, value=False).json()
        assert body["include_doctor_name"] is False
        assert body["source"] == "organization", "an explicit off is not 'default'"

    def test_clearing_the_organization_value_returns_it_to_the_default(
            self, client):
        _put(client, value=True)
        r = client.delete(f"{ORG_PATH}/organization", headers=headers(ADMIN))
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["include_doctor_name"] is False
        assert body["source"] == "default"
        assert body["organization"]["value"] is None
        assert _last_audit("doctor_name_announcement_config.cleared",
                           ORG) is not None

    def test_only_the_organization_admin_may_write_it(self, client):
        for user in (DOCTOR, RECP):
            assert _put(client, user=user, value=True).status_code == 403, user
        assert _get(client).json()["include_doctor_name"] is False

    def test_a_missing_value_is_a_422(self, client):
        r = client.put(ORG_PATH, headers=headers(ADMIN), json={})
        assert r.status_code == 422, r.text

    def test_a_non_boolean_value_is_a_422(self, client):
        for value in ("true", 1, "yes"):
            r = _put(client, value=value)
            assert r.status_code == 422, (value, r.text)
        assert _get(client).json()["include_doctor_name"] is False



class TestTenantScope:
    def test_a_foreign_organization_is_a_non_disclosing_404(self, client):
        foreign = f"/api/v1/orgs/{OTHER_ORG}/doctor-name-announcement-config"
        assert _get(client, foreign).status_code == 404
        assert _put(client, foreign, value=True).status_code == 404
        assert client.delete(f"{foreign}/organization",
                             headers=headers(ADMIN)).status_code == 404
        assert _get(client, foreign, OTHER_ADMIN).json()[
            "include_doctor_name"] is False

    def test_an_unknown_organization_is_a_404_even_for_the_platform(
            self, client):
        ghost = "/api/v1/orgs/dna-no-such-org/doctor-name-announcement-config"
        assert _get(client, ghost, PLATFORM).status_code == 404

    def test_another_organizations_branch_is_a_404_through_this_org(self, client):
        path = _branch_path(OTHER_BRANCH)
        assert _get(client, path).status_code == 404
        assert _put(client, path, value=True).status_code == 404

    def test_a_branch_that_does_not_exist_is_a_404(self, client):
        path = _branch_path("dna-no-such-branch")
        assert _get(client, path).status_code == 404
        assert _put(client, path, value=True).status_code == 404

    def test_the_platform_administrator_can_read_any_organization(self, client):
        path = f"/api/v1/orgs/{OTHER_ORG}/doctor-name-announcement-config"
        assert _get(client, path, PLATFORM).status_code == 200


class TestBranchOverride:
    def test_a_branch_can_enable_it_against_a_disabled_organization(self, client):
        r = _put(client, _branch_path(), value=True)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["include_doctor_name"] is True
        assert body["source"] == "branch"
        assert body["branch_value"] == "enabled"
        assert body["branch_overrides_organization"] is True
        assert body["organization_include_doctor_name"] is False
        assert body["updated_by"], "the change must name its actor"

    def test_a_branch_can_disable_it_against_an_enabled_organization(
            self, client):
        _put(client, value=True)
        body = _put(client, _branch_path(), value=False).json()
        assert body["include_doctor_name"] is False
        assert body["source"] == "branch"
        assert body["branch_value"] == "disabled"
        assert body["organization_include_doctor_name"] is True

    def test_inherit_follows_the_organization_and_a_later_change(self, client):
        _put(client, value=True)
        body = _put(client, _branch_path(), value="inherit").json()
        assert body["branch_value"] == "inherit"
        assert body["branch_overrides_organization"] is False
        assert body["include_doctor_name"] is True
        assert body["source"] == "organization"

        _put(client, value=False)
        row = _branch_of(_get(client).json())
        assert row["include_doctor_name"] is False
        assert row["branch_value"] == "inherit", "still inherited, not disabled"

    def test_an_explicit_branch_value_survives_a_later_organization_change(
            self, client):
        _put(client, _branch_path(), value=True)
        _put(client, value=False)
        row = _branch_of(_get(client).json())
        assert row["include_doctor_name"] is True
        assert row["source"] == "branch"
        assert row["branch_value"] == "enabled"

    def test_the_summary_counts_overrides_and_effective_values(self, client):
        _put(client, _branch_path(), value=True)
        _put(client, _branch_path(BRANCH2), value=False)
        summary = _get(client).json()["branch_summary"]
        assert summary["override_enabled"] == 1
        assert summary["override_disabled"] == 1
        assert summary["inheriting"] == summary["total"] - 2
        assert summary["effective_enabled"] == 1

    def test_the_branch_change_is_audited(self, client):
        _put(client, _branch_path(), value=True)
        evt = _last_audit("doctor_name_announcement_config.branch_updated", BRANCH)
        assert evt is not None
        assert evt.organization_id == ORG
        assert evt.branch_id == BRANCH
        assert evt.before["branch_value"] == "inherit"
        assert evt.after["branch_value"] == "enabled"
        assert evt.actor_id

    def test_only_the_organization_admin_may_write_a_branch(self, client):
        for user in (DOCTOR, RECP):
            r = _put(client, _branch_path(), user=user, value=True)
            assert r.status_code == 403, user
        assert _branch_of(_get(client).json())["branch_value"] == "inherit"

    def test_a_branch_value_that_is_not_a_decision_is_a_422(self, client):
        for value in ("on", "enabled", 1):
            assert _put(client, _branch_path(), value=value).status_code == 422, value



class TestPlatformPolicy:
    def test_only_the_platform_administrator_may_read_it(self, client):
        assert _get(client, PLATFORM_PATH, ADMIN).status_code == 403
        assert _get(client, PLATFORM_PATH, DOCTOR).status_code == 403
        r = _get(client, PLATFORM_PATH, PLATFORM)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["default_include_doctor_name"] is False
        ids = {row["organization_id"] for row in body["organizations"]}
        assert {ORG, OTHER_ORG} <= ids

    def test_only_the_platform_administrator_may_write_it(self, client):
        for user in (ADMIN, DOCTOR):
            r = client.put(PLATFORM_PATH, headers=headers(user),
                           json={"include_doctor_name": True,
                                 "organization_ids": [ORG]})
            assert r.status_code == 403, user
        assert _get(client).json()["include_doctor_name"] is False

    def test_a_platform_policy_takes_effect_for_a_silent_organization(
            self, client):
        r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                       json={"include_doctor_name": True,
                             "organization_ids": [ORG]})
        assert r.status_code == 200, r.text
        row = next(x for x in r.json()["organizations"]
                   if x["organization_id"] == ORG)
        assert row["platform_value"] is True
        assert row["organization_value"] is None
        assert row["include_doctor_name"] is True
        assert row["source"] == "platform"
        assert row["organization_overrides_platform"] is False

        body = _get(client).json()
        assert body["include_doctor_name"] is True
        assert body["source"] == "platform"
        assert body["platform"]["value"] is True

    def test_the_platform_policy_never_overwrites_an_organization_decision(
            self, client):
        """The requirement that made two slots necessary (2026-11-30)."""
        _put(client, value=False)
        r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                       json={"include_doctor_name": True,
                             "organization_ids": [ORG]})
        assert r.status_code == 200, r.text
        row = next(x for x in r.json()["organizations"]
                   if x["organization_id"] == ORG)
        assert row["organization_value"] is False, "the decision survives"
        assert row["platform_value"] is True
        assert row["include_doctor_name"] is False
        assert row["source"] == "organization"
        assert row["organization_overrides_platform"] is True

        body = _get(client).json()
        assert body["include_doctor_name"] is False
        assert body["source"] == "organization"
        assert body["platform"]["value"] is True

    def test_withdrawing_the_platform_policy_restores_the_safe_default(
            self, client):
        client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                   json={"include_doctor_name": True, "organization_ids": [ORG]})
        r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                       json={"include_doctor_name": "inherit",
                             "organization_ids": [ORG]})
        assert r.status_code == 200, r.text
        row = next(x for x in r.json()["organizations"]
                   if x["organization_id"] == ORG)
        assert row["platform_value"] is None
        assert row["include_doctor_name"] is False
        assert row["source"] == "default"

    def test_an_unknown_organization_id_is_refused_not_skipped(self, client):
        r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                       json={"include_doctor_name": True,
                             "organization_ids": [ORG, "dna-no-such-org"]})
        assert r.status_code == 404, r.text
        assert _get(client).json()["platform"]["value"] is None, "nothing written"

    def test_an_empty_id_list_is_a_422(self, client):
        for ids in ([], ["", 7]):
            r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                           json={"include_doctor_name": True,
                                 "organization_ids": ids})
            assert r.status_code == 422, (ids, r.text)

    def test_a_malformed_value_is_a_422(self, client):
        r = client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                       json={"include_doctor_name": "yes",
                             "organization_ids": [ORG]})
        assert r.status_code == 422, r.text

    def test_the_platform_write_is_recorded_in_the_platform_audit_trail(
            self, client):
        client.put(PLATFORM_PATH, headers=headers(PLATFORM),
                   json={"include_doctor_name": True, "organization_ids": [ORG]})
        with db_session() as s:
            evt = s.query(PlatformAuditEvent).filter(
                PlatformAuditEvent.action ==
                "doctor_name_announcement_config.platform_updated",
            ).order_by(PlatformAuditEvent.timestamp.desc()).first()
            assert evt is not None
            assert evt.after["platform_values"][ORG] is True
            assert evt.actor_id

