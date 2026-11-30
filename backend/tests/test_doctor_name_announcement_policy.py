"""Doctor's name in queue announcements — the resolver (2026-11-30).

The product-owner decision *Include Doctor's Name in Queue Announcements*
supersedes the earlier rule that kept doctors' names out of the spoken
announcement (OD-3 / ANN-007). What makes that safe is the resolution order and
the fact that the default is **off**:

    branch override → Organization Admin value → AMSDP Admin policy → disabled

These tests are pure: no database, no HTTP. The administration endpoints are
covered in ``backend/organization/tests/test_doctor_name_announcement_api.py``
and the queue-entry payload in
``backend/queuing/tests/test_queue_doctor_name_announcement.py``.
"""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from common.config import (
    DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY,
    DOCTOR_NAME_ANNOUNCEMENT_DEFAULT,
    DOCTOR_NAME_ANNOUNCEMENT_INHERIT,
    DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
    DOCTOR_NAME_ANNOUNCEMENT_PLATFORM,
    doctor_name_announcement_org_effective,
    get_doctor_name_announcement_config,
    merge_doctor_name_announcement_config,
)
from common.models import Branch, Organization
from organization.doctor_name_announcement import (
    BranchPolicyUpdate,
    OrganizationPolicyUpdate,
    PlatformPolicyUpdate,
)
from queuing.announcement_policy import announcement_fields, policies_for_entries


def _org(value, **extra):
    """An organization ``config`` with one organization-scope slot written."""
    block = {DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: value}
    block.update(extra)
    return {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: block}


def _platform(value, **extra):
    block = {DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: value}
    block.update(extra)
    return {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: block}


def _branch(value):
    """A branch ``config``: ``value=None`` means no override (inherit)."""
    block = {} if value is None else {"include_doctor_name": value}
    return {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: block}


class TestSafeDefault:
    def test_an_unconfigured_organization_does_not_speak_names(self):
        policy = get_doctor_name_announcement_config()
        assert DOCTOR_NAME_ANNOUNCEMENT_DEFAULT is False
        assert policy["include_doctor_name"] is False
        assert policy["source"] == "default"
        assert policy["default_include_doctor_name"] is False

    def test_absent_configs_read_the_same_way_as_empty_ones(self):
        empty = get_doctor_name_announcement_config({}, {})
        for org_config, branch_config in ((None, None), ({}, None), (None, {})):
            policy = get_doctor_name_announcement_config(org_config, branch_config)
            assert policy == empty

    def test_a_malformed_block_is_ignored_not_trusted(self):
        """A corrupt JSON blob must never switch a spoken identity on."""
        for org_config in ({"doctor_name_announcement_config": "enabled"},
                           {"doctor_name_announcement_config": [True]},
                           {"doctor_name_announcement_config": 1}):
            policy = get_doctor_name_announcement_config(org_config, {})
            assert policy["include_doctor_name"] is False
            assert policy["source"] == "default"

    def test_a_non_boolean_stored_value_is_ignored(self):
        """``"true"`` and ``1`` are not booleans — they are not coerced to on."""
        for stored in ("true", "yes", 1, 0, [], {}):
            policy = get_doctor_name_announcement_config(_org(stored), {})
            assert policy["include_doctor_name"] is False, stored
            assert policy["source"] == "default"
            assert policy["organization"]["value"] is None


class TestOrganizationScope:
    def test_the_organization_admin_value_wins_over_the_platform_policy(self):
        """Requirement 2.3: it "must not be silently overwritten"."""
        policy = get_doctor_name_announcement_config(
            {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY:
             {DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: False,
              DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True}}, {})
        assert policy["include_doctor_name"] is False
        assert policy["source"] == "organization"
        assert policy["platform"]["value"] is True, "the AMSDP Admin's slot survives"

    def test_the_platform_policy_applies_while_the_organization_is_silent(self):
        policy = get_doctor_name_announcement_config(_platform(True), {})
        assert policy["include_doctor_name"] is True
        assert policy["source"] == DOCTOR_NAME_ANNOUNCEMENT_PLATFORM
        assert policy["organization_source"] == DOCTOR_NAME_ANNOUNCEMENT_PLATFORM

    def test_a_malformed_organization_value_falls_through_to_the_platform(self):
        policy = get_doctor_name_announcement_config(
            {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY:
             {DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: "true",
              DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True}}, {})
        assert policy["include_doctor_name"] is True
        assert policy["source"] == DOCTOR_NAME_ANNOUNCEMENT_PLATFORM

    def test_the_two_slots_are_reported_with_their_provenance(self):
        policy = get_doctor_name_announcement_config(
            {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY:
             {DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True,
              "platform_updated_at": "2026-11-30T10:00:00",
              "platform_updated_by": "admin-1"}}, {})
        assert policy["platform"] == {"value": True,
                                      "updated_at": "2026-11-30T10:00:00",
                                      "updated_by": "admin-1"}
        assert policy["organization"] == {"value": None, "updated_at": "",
                                          "updated_by": ""}

    def test_the_organization_helper_reports_the_source(self):
        assert doctor_name_announcement_org_effective({}) == (False, "default")
        assert doctor_name_announcement_org_effective(_platform(True)) == (
            True, DOCTOR_NAME_ANNOUNCEMENT_PLATFORM)
        assert doctor_name_announcement_org_effective(_org(False)) == (
            False, DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION)


class TestBranchPrecedence:
    def test_an_explicit_branch_value_wins_and_says_so(self):
        policy = get_doctor_name_announcement_config(_org(False), _branch(True))
        assert policy["include_doctor_name"] is True
        assert policy["source"] == "branch"
        assert policy["branch_value"] == "enabled"
        assert policy["branch_overrides_organization"] is True

    def test_an_explicit_branch_false_is_not_inherit(self):
        """Disabled-on-purpose and following-the-organization are two states."""
        explicit = get_doctor_name_announcement_config(_org(True), _branch(False))
        inherited = get_doctor_name_announcement_config(_org(True), _branch(None))
        assert explicit["include_doctor_name"] is False
        assert explicit["source"] == "branch"
        assert explicit["branch_value"] == "disabled"
        assert inherited["include_doctor_name"] is True
        assert inherited["source"] == DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION
        assert inherited["branch_value"] == DOCTOR_NAME_ANNOUNCEMENT_INHERIT
        assert inherited["branch_overrides_organization"] is False

    def test_an_inherited_branch_follows_a_later_organization_change(self):
        branch = _branch(None)
        before = get_doctor_name_announcement_config(_org(True), branch)
        after = get_doctor_name_announcement_config(_org(False), branch)
        assert (before["include_doctor_name"], after["include_doctor_name"]) == (
            True, False)

    def test_an_explicit_branch_value_survives_a_later_organization_change(self):
        branch = _branch(True)
        before = get_doctor_name_announcement_config(_org(True), branch)
        after = get_doctor_name_announcement_config(_org(False), branch)
        assert before["include_doctor_name"] is True
        assert after["include_doctor_name"] is True
        assert after["source"] == "branch"

    def test_a_malformed_branch_value_inherits_instead_of_guessing(self):
        """Only ``True``/``False`` are decisions; anything else means inherit."""
        for stored in ("true", "enabled", 1, 0):
            policy = get_doctor_name_announcement_config(_org(True), _branch(stored))
            assert policy["include_doctor_name"] is True, stored
            assert policy["branch_value"] == DOCTOR_NAME_ANNOUNCEMENT_INHERIT

    def test_a_branch_can_inherit_all_the_way_down_to_the_default(self):
        policy = get_doctor_name_announcement_config({}, _branch(None))
        assert policy["include_doctor_name"] is False
        assert policy["source"] == "default"
        assert policy["branch_value"] == DOCTOR_NAME_ANNOUNCEMENT_INHERIT



class TestMerge:
    def test_an_organization_write_leaves_the_platform_slot_alone(self):
        start = _platform(True, platform_updated_by="admin-1",
                          platform_updated_at="2026-11-30T09:00:00")
        merged = merge_doctor_name_announcement_config(
            start, False, scope=DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
            actor="org-admin-1", at="2026-11-30T11:00:00")
        block = merged[DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY]
        assert block[DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION] is False
        assert block["organization_updated_by"] == "org-admin-1"
        assert block[DOCTOR_NAME_ANNOUNCEMENT_PLATFORM] is True
        assert block["platform_updated_by"] == "admin-1"
        assert block["platform_updated_at"] == "2026-11-30T09:00:00"

    def test_a_platform_write_leaves_the_organization_slot_alone(self):
        start = _org(False, organization_updated_by="org-admin-1")
        merged = merge_doctor_name_announcement_config(
            start, True, scope=DOCTOR_NAME_ANNOUNCEMENT_PLATFORM,
            actor="amsdp-admin", at="2026-11-30T12:00:00")
        block = merged[DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY]
        assert block[DOCTOR_NAME_ANNOUNCEMENT_PLATFORM] is True
        assert block[DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION] is False
        assert block["organization_updated_by"] == "org-admin-1"
        policy = get_doctor_name_announcement_config(merged, {})
        assert policy["include_doctor_name"] is False
        assert policy["source"] == DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION

    def test_clearing_the_organization_slot_hands_it_back_to_the_platform(self):
        merged = merge_doctor_name_announcement_config(
            _org(False, organization_updated_by="org-admin-1"), None,
            scope=DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION)
        assert merged == {}
        on_platform = merge_doctor_name_announcement_config(
            {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY:
             {DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: False,
              DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True}}, None,
            scope=DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION)
        assert get_doctor_name_announcement_config(on_platform, {})[
            "source"] == DOCTOR_NAME_ANNOUNCEMENT_PLATFORM

    def test_a_branch_write_then_its_removal_returns_it_to_inherit(self):
        written = merge_doctor_name_announcement_config(
            {}, True, scope="branch", actor="org-admin-1",
            at="2026-11-30T13:00:00")
        assert get_doctor_name_announcement_config({}, written)[
            "branch_value"] == "enabled"
        cleared = merge_doctor_name_announcement_config(
            written, None, scope="branch", actor="org-admin-1",
            at="2026-11-30T14:00:00")
        policy = get_doctor_name_announcement_config(_org(True), cleared)
        assert policy["branch_value"] == DOCTOR_NAME_ANNOUNCEMENT_INHERIT
        assert policy["include_doctor_name"] is True
        assert policy["source"] == DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION
        assert policy["organization"]["value"] is True

    def test_the_input_config_is_not_mutated(self):
        start = _org(True)
        snapshot = {DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: dict(
            start[DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY])}
        merge_doctor_name_announcement_config(
            start, False, scope=DOCTOR_NAME_ANNOUNCEMENT_PLATFORM)
        assert start == snapshot

    def test_an_unrelated_config_key_is_preserved(self):
        merged = merge_doctor_name_announcement_config(
            {"queue_calling_config": {"doctor_queue_calling_enabled": True},
             "timezone": "Asia/Dhaka"}, True, scope="branch")
        assert merged["queue_calling_config"] == {
            "doctor_queue_calling_enabled": True}
        assert merged["timezone"] == "Asia/Dhaka"

    def test_an_unknown_scope_is_a_programming_error(self):
        with pytest.raises(ValueError):
            merge_doctor_name_announcement_config({}, True, scope="ward")



class _FakeQuery:
    def __init__(self, owner, rows):
        self._owner, self._rows = owner, rows

    def filter(self, _criterion):
        self._owner.queries += 1
        return self

    def all(self):
        return self._rows


class _FakeSession:
    """Just enough of ``Session`` to prove the resolution is batched."""

    def __init__(self, orgs=(), branches=()):
        self.orgs, self.branches, self.queries = list(orgs), list(branches), 0

    def query(self, model):
        rows = self.orgs if model is Organization else self.branches
        return _FakeQuery(self, rows)


class TestQueueEntryPolicy:
    def test_the_payload_fields_are_always_present(self):
        assert announcement_fields(None) == {
            "include_doctor_name": False, "doctor_name_policy_source": "default"}
        assert announcement_fields({"include_doctor_name": True,
                                    "source": "branch"}) == {
            "include_doctor_name": True, "doctor_name_policy_source": "branch"}

    def test_a_page_of_entries_resolves_each_pair_from_one_query_per_model(self):
        org = SimpleNamespace(id="org-1", config=_org(True))
        branch = SimpleNamespace(id="br-1", config=_branch(False))
        other = SimpleNamespace(id="br-2", config={})
        session = _FakeSession([org], [branch, other])
        entries = [SimpleNamespace(organization_id="org-1", branch_id="br-1"),
                   SimpleNamespace(organization_id="org-1", branch_id="br-2")]

        policies = policies_for_entries(session, entries)

        assert session.queries == 2, "one query per model, not per entry"
        assert policies[("org-1", "br-1")]["include_doctor_name"] is False
        assert policies[("org-1", "br-1")]["source"] == "branch"
        assert policies[("org-1", "br-2")]["include_doctor_name"] is True
        assert policies[("org-1", "br-2")]["source"] == (
            DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION)

    def test_an_empty_page_resolves_nothing(self):
        session = _FakeSession()
        assert policies_for_entries(session, []) == {}
        assert policies_for_entries(session, None) == {}
        assert session.queries == 0


class TestMalformedBodiesAreRefused:
    """The contract is *strictly* a boolean; Pydantic would otherwise coerce it.

    Found by CI (register §50). The API tests that assert these ``422``s live in
    ``organization/tests/test_doctor_name_announcement_api.py``, but they need
    PostgreSQL and had therefore never been executed — while Pydantic's lax mode
    was turning ``"true"``, ``"yes"``, ``"on"`` and ``1`` into ``True`` before
    the route's own ``_strict_flag`` could see them. These cases need no
    database, so the guard is executable on any host.
    """

    @pytest.mark.parametrize("value", ["true", "false", "yes", "on", "1", 1, 0])
    def test_the_organization_surface_refuses_a_coerced_value(self, value):
        with pytest.raises(ValidationError):
            OrganizationPolicyUpdate(include_doctor_name=value)

    @pytest.mark.parametrize("value", ["on", "enabled", "TRUE", 1, 0])
    def test_the_branch_surface_refuses_a_value_that_is_not_a_decision(
            self, value):
        with pytest.raises(ValidationError):
            BranchPolicyUpdate(include_doctor_name=value)

    @pytest.mark.parametrize("value", ["yes", "no", 1, 0])
    def test_the_platform_surface_refuses_a_malformed_value(self, value):
        with pytest.raises(ValidationError):
            PlatformPolicyUpdate(include_doctor_name=value,
                                 organization_ids=["o"])

    def test_the_real_decisions_still_validate_on_every_surface(self):
        assert OrganizationPolicyUpdate(
            include_doctor_name=True).include_doctor_name is True
        assert OrganizationPolicyUpdate(
            include_doctor_name=False).include_doctor_name is False
        assert OrganizationPolicyUpdate().include_doctor_name is None
        for value, expected in ((True, True), (False, False),
                                (DOCTOR_NAME_ANNOUNCEMENT_INHERIT, "inherit")):
            assert BranchPolicyUpdate(
                include_doctor_name=value).include_doctor_name == expected
            assert PlatformPolicyUpdate(
                include_doctor_name=value,
                organization_ids=["o"]).include_doctor_name == expected

