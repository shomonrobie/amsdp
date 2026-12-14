"""W1.3 — role and tenant coverage for the synthetic demo accounts.

What this module is
-------------------
W1.3 asks for a *role-based journey* per approved role and for tests of **both
allowed and denied** role actions.  The authorization decisions live in
``common.permissions`` (the role matrix), ``common.auth.AuthContext`` (doctor and
branch scope) and the ``require_*_access`` dependency factories.  All of those are
plain Python: they take an authenticated principal and answer a question, so they
can be exercised exactly, in-process, with no database and no HTTP server.

The principals used here are **the accounts the synthetic scenario seeds** —
``seed.scenario_plan`` builds the plan, and each test derives its
:class:`AuthContext` from a real plan row (organization, branch, doctor).  So the
scope under test is the scope the dataset actually creates, and not a fixture that
was written to make the test pass.

What this module does **not** prove
-----------------------------------
That the routes *call* these helpers.  That is the job of the service tests that
need a database (``tests/test_security.py``, ``appointment/tests/``,
``queuing/tests/`` and the rest); they are not run in a window without a
PostgreSQL endpoint, and this module deliberately does not pretend otherwise.
Nor does it prove PostgreSQL-side enforcement of any constraint.
"""

from datetime import date

import pytest
from fastapi import HTTPException

from common.auth import (AuthContext, branch_accessible, require_branch_access,
                         require_org_access)
from common.permissions import (DELEGABLE_CAPABILITIES, PERMISSIONS,
                               can_grant_role, check, check_granted,
                               role_level)
from seed import scenario_plan as planner
from seed import scenario_spec as spec

#: A short window: these tests need the *accounts*, not 90 days of appointments,
#: and the 90-day shape is asserted by ``test_synthetic_scenario_plan``.
ANCHOR = date(2026, 11, 28)


@pytest.fixture(scope="module")
def plan():
    return planner.build_plan(ANCHOR, days=10)


def seeded_user(plan, role, organization_index=0):
    """The seeded account for *role*, in the *organization_index*-th tenant."""
    org = plan["organizations"][organization_index]
    candidates = [row for row in plan["staff_users"]
                  if row["role"] == role and row["organization_id"] == org["id"]]
    assert candidates, (role, org["id"])
    return candidates[0]


def auth_for(user, grants=()):
    """The principal ``common.auth`` would build for a seeded account."""
    return AuthContext(
        user_id=user["id"],
        organization_id=user["organization_id"],
        branch_id=user["branch_id"],
        role=user["role"],
        username=user["username"],
        locale=user["locale"],
        status=user["status"],
        token_payload={"sub": user["id"], "role": user["role"]},
        doctor_id=user["doctor_id"],
        assigned_doctor_ids=[user["doctor_id"]] if user["doctor_id"] else [],
        capability_grants=list(grants),
    )


#: What each seeded role may do, and one representative thing it may not.
#: The "denied" column is the interesting one: every entry is a capability the
#: *product* grants to somebody, so a denial here is a real boundary rather than
#: a spelling mistake.
ROLE_EXPECTATIONS = {
    "org_admin": (
        # POB-30 (2026-12-13) / WPA-1 F-2.4: `branch.read` joins the allowed set —
        # the tenant administrator is the role §E.4 showed had lost it while the
        # branch routes were open, so the grant is what stops the new gate being a
        # regression.
        ("org.manage", "branch.read", "branch.manage", "staff.manage",
         "facility.manage",
         "patient.create", "patient.update", "doctor.manage", "schedule.manage",
         "appointment.modify", "queue.manage", "audit.read"),
        # PO decision POB-29 (2026-12-11): organization creation is a platform
        # responsibility, so ``org.create`` now sits in the denied column.
        ("platform.admin", "platform.cross_org", "org.create"),
    ),
    "branch_admin": (
        # PO decision POB-32 (2026-12-13) / VS-02 VT-OPEN-1: a Branch
        # Administrator administers **its own** branch, so `branch.manage` moves
        # into the allowed column.  The scope is not a matrix fact — the route
        # confines it (`require_branch_access` → non-disclosing 404 for any other
        # branch) and refuses branch *creation*, which is organization-wide.
        # PO decision POB-34 (2026-12-14) / VS-04 VT-OPEN-3: the same role manages
        # **its own branch's staff**, so `staff.manage` moves here too, with the
        # same shape — the staff routes confine it to the token's branch
        # (`_branch_for`, `_managed_user`, the roster's branch filter,
        # `create_staff_user`'s branch check) and capability *grants* stay
        # organization authority.
        ("branch.read", "branch.manage", "facility.manage", "staff.read",
         "staff.manage",
         "patient.create", "appointment.modify", "queue.manage", "audit.read"),
        # Still refused: nothing organization-wide, and no platform authority.
        # `staff.manage` left this column with `POB-34`; `org.manage`,
        # `org.create` and the platform capabilities stay refused.
        ("org.manage", "org.create", "platform.admin"),
    ),
    "receptionist": (
        ("patient.create", "patient.read", "patient.search", "appointment.create",
         "appointment.modify", "appointment.check_in", "queue.checkin",
         "queue.manage", "facility.read", "symptom.read",
         # POB-30 / WPA-1 F-2.4: the booking form's branch picker is populated
         # from the branch directory.  `branch.manage` stays refused below.
         "branch.read",
         # AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1 (2026-12-04): the front
         # desk publishes a doctor's clinic sessions for its **own** branch.  The
         # capability is deliberately narrow — asserted below, in the same
         # parametrised test, that it does not bring `schedule.manage` with it.
         "schedule.session.create",
         # WPA-1 finding F-2.3 (VS-01 criterion 1, 2026-12-11): `schedule.read`
         # moved from the denied column to this one, deliberately and together
         # with the ten read gates.  Booking reads a schedule and its available
         # slots before it writes an appointment, so withholding the read while
         # gating the routes would stop the front desk taking bookings.  What the
         # move must **not** bring is asserted in the denied tuple below:
         # `schedule.manage`, `schedule.approve` and `audit.read` stay refused.
         "schedule.read"),
        ("patient.update", "staff.read", "audit.read",
         "schedule.manage", "schedule.approve", "doctor.manage", "queue.consult",
         # POB-30: the branch grant is a read; curating branches stays withheld.
         "branch.manage", "platform.admin"),
    ),
    "doctor": (
        ("patient.read", "patient.search", "schedule.read", "appointment.read",
         "appointment.create", "appointment.check_in", "queue.view",
         "queue.consult", "queue.recover", "branch.read"),
        ("patient.create", "appointment.modify", "queue.manage", "queue.reorder",
         "staff.read", "audit.read"),
    ),
    "assistant": (
        ("patient.read", "patient.search", "appointment.read",
         "appointment.check_in", "queue.view", "facility.read", "branch.read"),
        # WPA-1 F-2.3: an assistant holds no `appointment.create` and never
        # authors a session, so it reads no schedule — the exclusion is pinned
        # here and enforced by the ten read gates
        # (`tests/test_schedule_read_authorization.py`).
        ("appointment.create", "appointment.modify", "queue.consult",
         "queue.manage", "patient.create", "staff.read", "schedule.read"),
    ),
}


@pytest.mark.parametrize("role", sorted(ROLE_EXPECTATIONS))
def test_each_seeded_role_is_a_role_the_matrix_defines(role):
    assert role in PERMISSIONS
    assert role in spec.STAFF_ROLES


@pytest.mark.parametrize("role", sorted(ROLE_EXPECTATIONS))
def test_each_seeded_role_is_allowed_what_its_journey_needs(role):
    allowed, _ = ROLE_EXPECTATIONS[role]
    denied = [resource for resource in allowed if not check(resource, role)]
    assert denied == [], f"{role} is missing {denied}"


@pytest.mark.parametrize("role", sorted(ROLE_EXPECTATIONS))
def test_each_seeded_role_is_denied_what_it_must_not_hold(role):
    _, forbidden = ROLE_EXPECTATIONS[role]
    allowed = [resource for resource in forbidden if check(resource, role)]
    assert allowed == [], f"{role} must not hold {allowed}"


@pytest.mark.parametrize("role", sorted(PERMISSIONS))
def test_an_unknown_capability_is_denied_for_every_role(role):
    """Owner decision Q-1: the matrix is enumerated, never a wildcard."""
    assert check("invented.capability", role) is False
    assert check("", role) is False


# ---------------------------------------------------------------------------
# Tenant isolation — every seeded account, both directions
# ---------------------------------------------------------------------------

def test_every_seeded_account_reaches_its_own_org_and_only_its_own_org(plan):
    """The positive and the negative in one pass, for every seeded account."""
    checked = set()
    for user in plan["staff_users"]:
        auth = auth_for(user)
        assert require_org_access(user["organization_id"])(auth) is auth
        foreign = next(org["id"] for org in plan["organizations"]
                       if org["id"] != user["organization_id"])
        with pytest.raises(HTTPException) as error:
            require_org_access(foreign)(auth)
        # Non-disclosing 404, never 403: the response must not confirm that the
        # identifier exists in another tenant (§3).
        assert error.value.status_code == 404
        checked.add(user["username"])
    assert len(checked) == len(plan["staff_users"])


@pytest.mark.parametrize("role", ["branch_admin", "receptionist", "assistant"])
def test_a_branch_scoped_role_cannot_act_on_another_branch(plan, role):
    user = seeded_user(plan, role)
    auth = auth_for(user)
    own_branch = user["branch_id"]
    other_branch = next(row["id"] for row in plan["branches"]
                        if row["organization_id"] == user["organization_id"]
                        and row["id"] != own_branch)
    assert require_branch_access(own_branch)(auth) is auth
    with pytest.raises(HTTPException) as error:
        require_branch_access(other_branch)(auth)
    assert error.value.status_code == 404


def test_an_org_admin_may_act_on_any_branch_of_its_own_org(plan):
    admin = seeded_user(plan, "org_admin")
    auth = auth_for(admin)
    for branch in plan["branches"]:
        if branch["organization_id"] == admin["organization_id"]:
            assert require_branch_access(branch["id"])(auth) is auth
            assert branch_accessible(auth, branch["id"]) is True


def test_a_branch_scoped_account_is_limited_to_its_token_branch(plan):
    receptionist = seeded_user(plan, "receptionist")
    auth = auth_for(receptionist)
    assert branch_accessible(auth, receptionist["branch_id"]) is True
    foreign = next(row["id"] for row in plan["branches"]
                   if row["organization_id"] == receptionist["organization_id"]
                   and row["id"] != receptionist["branch_id"])
    assert branch_accessible(auth, foreign) is False
    # A missing target imposes no branch constraint (the caller's org filter
    # still applies), which is what the org-scoped reads rely on.
    assert branch_accessible(auth, None) is True


def test_a_missing_branch_on_a_branch_scoped_caller_is_refused(plan):
    """403 here, not 404 — it says something about the caller's own token."""
    receptionist = seeded_user(plan, "receptionist")
    with pytest.raises(HTTPException) as error:
        require_branch_access(None)(auth_for(receptionist))
    assert error.value.status_code == 403


# ---------------------------------------------------------------------------
# Doctor scope — the third axis of isolation
# ---------------------------------------------------------------------------

def test_a_doctor_reaches_only_their_own_records(plan):
    doctor = seeded_user(plan, "doctor")
    auth = auth_for(doctor)
    other = next(row["id"] for row in plan["doctors"]
                 if row["organization_id"] == doctor["organization_id"]
                 and row["id"] != doctor["doctor_id"])
    assert auth.can_access_doctor(doctor["doctor_id"]) is True
    assert auth.can_access_doctor(other) is False


def test_an_assistant_reaches_only_the_assigned_doctor(plan):
    assistant = seeded_user(plan, "assistant")
    auth = auth_for(assistant)
    assert auth.can_access_doctor(assistant["doctor_id"]) is True
    other = next(row["id"] for row in plan["doctors"]
                 if row["id"] != assistant["doctor_id"])
    assert auth.can_access_doctor(other) is False


def test_a_doctor_scope_with_no_assignment_fails_closed(plan):
    """PO-RBAC-01: an empty assignment list must not mean "every doctor"."""
    doctor = seeded_user(plan, "doctor")
    orphan = AuthContext(
        user_id=doctor["id"], organization_id=doctor["organization_id"],
        branch_id=doctor["branch_id"], role="doctor",
        username=doctor["username"], locale="en", status="active",
        token_payload={}, doctor_id=None, assigned_doctor_ids=[])
    assert orphan.can_access_doctor(doctor["doctor_id"]) is False
    assert orphan.can_access_doctor(None) is False


def test_the_front_desk_is_not_doctor_scoped(plan):
    """A receptionist books for the branch's doctors, not for one of them."""
    receptionist = seeded_user(plan, "receptionist")
    auth = auth_for(receptionist)
    in_org = [row for row in plan["doctors"]
              if row["organization_id"] == receptionist["organization_id"]]
    assert in_org
    assert all(auth.can_access_doctor(row["id"]) for row in in_org)


# ---------------------------------------------------------------------------
# Capability grants — a grant widens one capability, for one branch
# ---------------------------------------------------------------------------

def test_a_grant_widens_only_the_capability_it_names(plan):
    assistant = seeded_user(plan, "assistant")
    capability = "appointment.create_unscheduled"
    assert capability in DELEGABLE_CAPABILITIES
    assert auth_for(assistant).has_capability(capability) is False
    with_grant = auth_for(assistant, grants=[
        {"capability": capability, "branch_id": None}])
    assert with_grant.has_capability(capability) is True
    # ...and nothing else changes: the role matrix is still the ceiling.
    assert with_grant.has_capability("appointment.modify") is False
    assert check_granted("appointment.modify", "assistant", [capability]) is False


def test_a_branch_scoped_grant_does_not_answer_for_another_branch(plan):
    receptionist = seeded_user(plan, "receptionist")
    foreign = next(row["id"] for row in plan["branches"]
                   if row["organization_id"] == receptionist["organization_id"]
                   and row["id"] != receptionist["branch_id"])
    auth = auth_for(receptionist, grants=[
        {"capability": "appointment.book_cross_branch",
         "branch_id": receptionist["branch_id"]}])
    assert auth.has_capability("appointment.book_cross_branch",
                               receptionist["branch_id"]) is True
    assert auth.has_capability("appointment.book_cross_branch", foreign) is False


def test_only_the_closed_list_of_capabilities_may_be_granted():
    """``identity.routes.grant_capability`` refuses anything else with 422."""
    assert "appointment.modify" not in DELEGABLE_CAPABILITIES
    assert "staff.manage" not in DELEGABLE_CAPABILITIES
    assert "org.manage" not in DELEGABLE_CAPABILITIES
    assert len(DELEGABLE_CAPABILITIES) <= 3


@pytest.mark.parametrize("grantor,target,allowed", [
    ("super_admin", "org_admin", True),
    ("org_admin", "branch_admin", True),
    ("org_admin", "org_admin", False),
    ("branch_admin", "org_admin", False),
    ("branch_admin", "receptionist", True),
    ("receptionist", "branch_admin", False),
    ("doctor", "assistant", True),
    ("assistant", "doctor", False),
])
def test_a_role_cannot_grant_a_role_at_or_above_its_own_level(grantor, target,
                                                              allowed):
    assert can_grant_role(grantor, target) is allowed
    if not allowed:
        assert role_level(target) >= role_level(grantor)


# ---------------------------------------------------------------------------
# The patient journey has no shared login (W1.3)
# ---------------------------------------------------------------------------

def test_the_dataset_creates_no_patient_login(plan):
    """Patients reach their own record through the tracking token, not a login."""
    assert "patient" not in spec.STAFF_ROLES
    assert not [row for row in plan["staff_users"] if row["role"] == "patient"]


def test_no_synthetic_account_shadows_a_deployed_demo_account(plan):
    """``seed_demo.py`` keeps its six accounts; the scenario adds its own ids."""
    demo_usernames = {"admin", "org_admin", "br_admin", "receptionist", "doctor",
                      "assistant"}
    synthetic = {row["username"] for row in plan["staff_users"]}
    assert synthetic.isdisjoint(demo_usernames)
    assert all(name.startswith(spec.ID_PREFIX) for name in synthetic)


