"""W1.1 / W1.2 — the 90-day synthetic scenario: shape, determinism and invariants.

Why this module exists
----------------------
The dataset is a *deliverable*: the hackathon demonstration stands on it.  A
generator that silently drifts — an off-schedule booking, a cancellation rate that
lands at 18 %, a token that disagrees with the queue — would be found on stage
instead of here.

Everything in this module runs **without a database**: ``seed/scenario_plan.py`` is
deliberately pure, so the whole 90-day shape across three tenants is asserted in
seconds.  The write half lives in ``tests/test_synthetic_scenario_writer.py`` and
runs against a SQLite scratch database.

The negative controls matter as much as the positive ones: a validator that never
fires is not evidence of anything, so four tests break a plan on purpose and require
the validator to notice.
"""

import copy
import hashlib
import json
import re
from datetime import date, timedelta

import pytest

from seed import scenario_plan as planner
from seed import scenario_spec as spec

#: A fixed anchor so the window (and therefore the whole dataset) is reproducible.
ANCHOR = date(2026, 11, 28)

#: ``T-<doctor_id[:6] upper>-<serial:03d>`` — the canonical display form.
TOKEN_PATTERN = re.compile(r"^T-[A-Z0-9-]{6}-\d{3}$")


@pytest.fixture(scope="module")
def plan():
    return planner.build_plan(ANCHOR)


@pytest.fixture(scope="module")
def summary(plan):
    return planner.summarise(plan)


@pytest.fixture(scope="module")
def small_plan():
    """A short window, for tests that mutate the plan (cheap to deep-copy)."""
    return planner.build_plan(ANCHOR, days=10)


def _digest(plan):
    return hashlib.sha256(
        json.dumps(plan, sort_keys=True).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

def test_the_same_seed_and_anchor_produce_an_identical_plan(plan):
    """W1.2: "implement a deterministic generator with a fixed seed"."""
    assert _digest(planner.build_plan(ANCHOR)) == _digest(plan)


def test_a_different_seed_produces_a_different_plan(small_plan):
    other = planner.build_plan(ANCHOR, seed=spec.DEFAULT_SEED + 1, days=10)
    assert _digest(other) != _digest(small_plan)
    # ...but the same *structure*: a seed changes the mood (which chamber is busy
    # when), not the tenants, branches, sessions or the window.
    for collection in ("organizations", "branches", "floors", "departments", "rooms",
                       "doctors", "doctor_branches", "schedules", "sessions",
                       "patients"):
        assert len(other[collection]) == len(small_plan[collection]), collection
    assert other["meta"]["start_date"] == small_plan["meta"]["start_date"]
    assert other["meta"]["end_date"] == small_plan["meta"]["end_date"]


def test_the_plan_is_json_serialisable(plan):
    """The CLI writes it as JSON; it must round-trip without loss."""
    encoded = json.dumps(plan, sort_keys=True)
    assert json.loads(encoded)["meta"]["scenario_id"] == spec.SCENARIO_ID


def test_the_window_rejects_an_anchor_it_cannot_represent():
    with pytest.raises(planner.PlanError):
        planner.window(ANCHOR, days=10, past_days=10)      # anchor would fall outside
    with pytest.raises(planner.PlanError):
        planner.build_plan("2026-11-28")                   # a string is not a date


# ---------------------------------------------------------------------------
# The 90-day, multi-tenant shape (W1.1)
# ---------------------------------------------------------------------------

def test_the_window_covers_ninety_continuous_days(plan, summary):
    start = date.fromisoformat(plan["meta"]["start_date"])
    end = date.fromisoformat(plan["meta"]["end_date"])
    assert (end - start).days + 1 == spec.DEFAULT_DAYS
    assert summary["days"] == spec.DEFAULT_DAYS
    assert start < ANCHOR < end
    dates = sorted(summary["appointments_by_date"])
    assert dates[0] == start.isoformat()
    assert dates[-1] == end.isoformat()
    assert len(dates) == spec.DEFAULT_DAYS, "a day with no appointment at all"


def test_more_than_one_tenant_with_branches_rooms_and_doctors(plan):
    organizations = {row["id"]: row for row in plan["organizations"]}
    branches = {row["id"]: row for row in plan["branches"]}
    rooms = list(plan["rooms"])
    departments = list(plan["departments"])
    doctors = {row["id"]: row for row in plan["doctors"]}

    assert len(organizations) >= 2, "the programme asks for multiple organisations"
    for org_id in organizations:
        org_branches = [b for b in branches.values() if b["organization_id"] == org_id]
        assert len(org_branches) >= 2, f"{org_id} has only one branch"
        for branch in org_branches:
            assert any(r["branch_id"] == branch["id"] for r in rooms), \
                f"branch {branch['id']} has no room"
            assert any(d["branch_id"] == branch["id"] for d in departments), \
                f"branch {branch['id']} has no department"
            assert any(a["branch_id"] == branch["id"]
                       for a in plan["doctor_branches"]), \
                f"branch {branch['id']} has no doctor"
    assert len(doctors) >= 10
    for doctor in doctors.values():
        assert any(d["doctor_id"] == doctor["id"] and d["is_primary"]
                   for d in plan["doctor_branches"]), \
            f"doctor {doctor['id']} has no primary branch"
        assert any(s["doctor_id"] == doctor["id"] for s in plan["sessions"]), \
            f"doctor {doctor['id']} publishes no session"


def test_every_shift_is_present_and_the_evening_runs_19_to_23(summary):
    shifts = summary["appointments_by_shift"]
    for name in spec.SHIFTS:
        assert shifts.get(name), f"no appointment in the {name} shift"
    assert spec.SHIFTS["evening"]["start_time"] == "19:00"
    assert spec.SHIFTS["evening"]["end_time"] == "23:00"


def test_every_evening_appointment_starts_between_19_and_23(plan):
    evening = [a for a in plan["appointments"]
               if planner.shift_of(a["start_time"]) == "evening"]
    assert evening, "the programme requires 19:00-23:00 appointments"
    for appointment in evening:
        assert "19:00" <= appointment["start_time"] < "23:00"


def test_patients_are_synthetic_and_unique(plan):
    mobiles = [row["mobile"] for row in plan["patients"]]
    assert len(mobiles) == len(set(mobiles)), "a synthetic mobile was reused"
    for patient in plan["patients"]:
        assert patient["mobile"].startswith(spec.SYNTHETIC_MOBILE_PREFIX)
        assert len(patient["mobile"]) == 11
        assert "national_id" not in patient
        assert "date_of_birth" not in patient
        assert spec.SYNTHETIC_ADDRESS_MARKER in patient["address"]
    for doctor in plan["doctors"]:
        assert doctor["registration_number"].startswith(spec.SYNTHETIC_BMDC_PREFIX)


def test_no_appointment_sits_outside_its_doctors_session(plan):
    sessions = {row["id"]: row for row in plan["sessions"]}
    for appointment in plan["appointments"]:
        session = sessions[appointment["session_id"]]
        assert appointment["doctor_id"] == session["doctor_id"]
        assert appointment["branch_id"] == session["branch_id"]
        assert appointment["room_id"] == session["room_id"]
        assert date.fromisoformat(appointment["appointment_date"]).weekday() == \
            session["day_of_week"]
        assert session["start_time"] <= appointment["start_time"] < session["end_time"]


def test_no_row_crosses_a_tenant_boundary(plan):
    branch_org = {row["id"]: row["organization_id"] for row in plan["branches"]}
    patient_org = {row["id"]: row["organization_id"] for row in plan["patients"]}
    doctor_org = {row["id"]: row["organization_id"] for row in plan["doctors"]}
    for appointment in plan["appointments"]:
        org_id = appointment["organization_id"]
        assert branch_org[appointment["branch_id"]] == org_id
        assert patient_org[appointment["patient_id"]] == org_id
        assert doctor_org[appointment["doctor_id"]] == org_id
    for entry in plan["queue_entries"]:
        assert patient_org[entry["patient_id"]] == entry["organization_id"]
        assert branch_org[entry["branch_id"]] == entry["organization_id"]


# ---------------------------------------------------------------------------
# Cancellations: the 20-30 % band and the per-day quota
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", [spec.DEFAULT_SEED, 7, 20260101])
def test_the_cancellation_rate_lands_inside_the_band(seed):
    plan = planner.build_plan(ANCHOR, seed=seed, days=45)
    summary = planner.summarise(plan)
    low, high = spec.CANCELLATION_BAND
    assert low <= summary["cancellation_percent"] / 100.0 <= high, \
        summary["cancellation_percent"]
    assert summary["cancellation_within_band"] is True


def test_the_cancellation_quota_is_applied_per_organisation_day(plan):
    """The band must hold *every day*, not only on average over the window."""
    totals = {}
    for appointment in plan["appointments"]:
        key = (appointment["organization_id"], appointment["appointment_date"])
        counts = totals.setdefault(key, [0, 0])
        counts[0] += 1
        if appointment["status"] == "CANCELLED":
            counts[1] += 1
    checked = 0
    for key, (total, cancelled) in sorted(totals.items()):
        if total < 4:                      # too small for a meaningful quota
            continue
        expected = int(round(total * spec.CANCELLATION_TARGET))
        # ``_guarantee_today_states`` never touches a CANCELLED row, so the quota
        # holds even on the anchor day.
        assert cancelled == expected, f"{key}: {cancelled} of {total} cancelled"
        checked += 1
    assert checked > 100, "expected most organisation-days to be checked"


def test_the_summary_reports_the_required_figures(summary):
    """W1.2: "counts by organisation, branch, doctor, date, shift, status + %"."""
    for key in ("appointments_by_organisation", "appointments_by_branch",
                "appointments_by_doctor", "appointments_by_date",
                "appointments_by_shift", "appointments_by_status",
                "queue_entries_by_status", "cancellation_percent"):
        assert key in summary, key
    assert summary["total_appointments"] == sum(
        summary["appointments_by_organisation"].values())
    assert summary["cancelled_appointments"] == sum(
        count for status, count in summary["appointments_by_status"].items()
        if status == "CANCELLED")


# ---------------------------------------------------------------------------
# Queue entries and tokens
# ---------------------------------------------------------------------------

def test_queue_tokens_are_the_canonical_allocator_format(plan):
    seen = set()
    for entry in plan["queue_entries"]:
        assert entry["expected_token"] == planner.token_for(
            entry["doctor_id"], entry["serial"])
        assert TOKEN_PATTERN.match(entry["expected_token"]), entry["expected_token"]
        assert entry["serial"] == entry["position"]
        key = (entry["doctor_id"], entry["date"], entry["serial"])
        assert key not in seen, "two entries would need the same daily serial"
        seen.add(key)


def test_queue_entries_agree_with_their_appointments(plan):
    appointments = {row["id"]: row for row in plan["appointments"]}
    for entry in plan["queue_entries"]:
        if entry["appointment_id"] is None:
            assert entry["entry_source"] == "walk_in"
            continue
        appointment = appointments[entry["appointment_id"]]
        assert appointment["doctor_id"] == entry["doctor_id"]
        assert appointment["appointment_date"] == entry["date"]
        assert appointment["patient_id"] == entry["patient_id"]
        assert appointment["status"] in ("IN_QUEUE", "IN_CONSULTATION",
                                        "COMPLETED", "CANCELLED")


@pytest.mark.parametrize("seed", [spec.DEFAULT_SEED, 3, 99, 7, 11, 2027, 12345, 777])
def test_the_anchor_day_can_demonstrate_every_queue_state(seed):
    """The programme asks the demo to show waiting, called, serving, completed and
    cancelled, so the anchor day must contain all six states — for every seed, not
    just the default one.  A 45-day window keeps eight builds cheap."""
    plan = planner.build_plan(ANCHOR, seed=seed, days=45)
    states = set(planner.summarise(plan)["anchor_day"]["queue_states"])
    missing = set(spec.QUEUE_STATES_REQUIRED_TODAY) - states
    assert not missing, f"seed {seed} is missing {sorted(missing)}"


# ---------------------------------------------------------------------------
# Vocabulary mirrors and the validator
# ---------------------------------------------------------------------------

def test_status_mirrors_match_the_services():
    """The planner must not carry a status the product cannot display or move."""
    from appointment.main import VALID_TRANSITIONS as appointment_transitions
    from queuing.main import _TRANSITIONS as queue_transitions

    assert set(planner.APPOINTMENT_STATUSES) == set(appointment_transitions)
    assert set(planner.QUEUE_STATUSES) == set(queue_transitions)


def test_the_built_plan_has_no_violations(plan):
    assert planner.validate_plan(plan) == []


def test_the_validator_catches_an_off_schedule_appointment(small_plan):
    broken = copy.deepcopy(small_plan)
    broken["appointments"][0]["start_time"] = "02:00"     # no shift, no session
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("outside the session window" in p for p in problems), problems


def test_the_validator_catches_a_tenant_leak(small_plan):
    broken = copy.deepcopy(small_plan)
    appointment = broken["appointments"][0]
    other = next(p for p in broken["patients"]
                 if p["organization_id"] != appointment["organization_id"])
    appointment["patient_id"] = other["id"]
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("patient belongs to another organization" in p for p in problems)


def test_the_validator_catches_a_cancellation_rate_outside_the_band(small_plan):
    broken = copy.deepcopy(small_plan)
    for appointment in broken["appointments"]:
        if appointment["status"] == "CANCELLED":
            appointment["status"] = "COMPLETED"
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("cancellation rate" in p for p in problems), problems


def test_the_validator_catches_a_wrong_token(small_plan):
    broken = copy.deepcopy(small_plan)
    broken["queue_entries"][0]["expected_token"] = "T-WRONG1-999"
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("expected token is not token_for" in p for p in problems)



# ---------------------------------------------------------------------------
# W1.1 close-out / W1.3 — tenant-scoped accounts and display-scope coverage
# ---------------------------------------------------------------------------

def test_every_seeded_role_is_a_real_product_role():
    """The synthetic accounts must be roles the permission matrix defines."""
    from common.permissions import PERMISSIONS

    for role in spec.STAFF_ROLES:
        assert role in PERMISSIONS, role
        assert PERMISSIONS[role], role


def test_every_organisation_has_an_account_for_every_role(plan):
    coverage = {(row["organization_id"], row["role"]) for row in plan["staff_users"]}
    for org in plan["organizations"]:
        for role in spec.STAFF_ROLES:
            assert (org["id"], role) in coverage, (org["id"], role)


def test_no_account_crosses_a_tenant_boundary(plan):
    branch_org = {row["id"]: row["organization_id"] for row in plan["branches"]}
    doctor_org = {row["id"]: row["organization_id"] for row in plan["doctors"]}
    for user in plan["staff_users"]:
        if user["branch_id"]:
            assert branch_org[user["branch_id"]] == user["organization_id"], user["id"]
        if user["doctor_id"]:
            assert doctor_org[user["doctor_id"]] == user["organization_id"], user["id"]
        assert user["email"].endswith("@" + spec.SYNTHETIC_EMAIL_DOMAIN), user["id"]


def test_branch_roles_are_branch_scoped_and_org_admins_are_not(plan):
    for user in plan["staff_users"]:
        if user["role"] == "org_admin":
            assert user["branch_id"] is None, user["id"]
        elif user["role"] in ("branch_admin", "receptionist", "assistant"):
            assert user["branch_id"], user["id"]
        if user["role"] in ("doctor", "assistant"):
            assert user["doctor_id"], user["id"]
        else:
            assert user["doctor_id"] is None, user["id"]


def test_usernames_are_globally_unique_and_every_id_is_marked(plan):
    usernames = [row["username"] for row in plan["staff_users"]]
    assert len(usernames) == len(set(usernames))
    for user in plan["staff_users"]:
        assert user["id"].startswith(spec.ID_PREFIX)
        assert user["username"].startswith(spec.ID_PREFIX)
        assert user["status"] == "active"


def test_the_plan_carries_no_credential_at_all(plan):
    """A plan is printable, dumpable and committable — this is why."""
    def keys(value):
        if isinstance(value, dict):
            for key, item in value.items():
                yield key
                yield from keys(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                yield from keys(item)

    assert not [key for key in keys(plan)
                if str(key).lower() in planner.FORBIDDEN_PLAN_KEYS]
    for user in plan["staff_users"]:
        assert set(user) == {
            "id", "organization_id", "branch_id", "doctor_id", "username",
            "display_name", "role", "email", "locale", "status"}


def test_every_doctor_has_an_account_and_an_active_assignment(plan):
    accounts = {row["doctor_id"] for row in plan["staff_users"]
                if row["role"] == "doctor"}
    assert accounts == {row["id"] for row in plan["doctors"]}
    pairs = {(row["staff_user_id"], row["doctor_id"])
             for row in plan["staff_doctor_assignments"]}
    for user in plan["staff_users"]:
        if user["doctor_id"]:
            assert (user["id"], user["doctor_id"]) in pairs, user["id"]
    for assignment in plan["staff_doctor_assignments"]:
        assert assignment["status"] == "active"
        assert assignment["id"].startswith(spec.ID_PREFIX)


def test_the_boards_cover_every_scope_and_both_languages(plan):
    assert {row["scope_type"] for row in plan["queue_displays"]} == \
        set(spec.DISPLAY_SCOPES)
    assert {row["language"] for row in plan["queue_displays"]} == \
        set(spec.DISPLAY_LANGUAGES)
    for org in plan["organizations"]:
        boards = [row for row in plan["queue_displays"]
                  if row["organization_id"] == org["id"]]
        assert {row["scope_type"] for row in boards} == set(spec.DISPLAY_SCOPES)
        assert {row["language"] for row in boards} == set(spec.DISPLAY_LANGUAGES)


def test_every_board_targets_its_own_branch(plan):
    rooms = {row["id"]: row for row in plan["rooms"]}
    departments = {row["id"]: row for row in plan["departments"]}
    for display in plan["queue_displays"]:
        assert display["id"].startswith(spec.ID_PREFIX)
        if display["scope_type"] == "department":
            assert departments[display["department_id"]]["branch_id"] == \
                display["branch_id"]
        if display["scope_type"] == "room":
            assert rooms[display["room_id"]]["branch_id"] == display["branch_id"]
        if display["scope_type"] in ("branch", "doctors"):
            assert display["department_id"] is None
            assert display["room_id"] is None


def test_every_doctors_board_lists_doctors_of_its_own_branch(plan):
    boards = {row["id"]: row for row in plan["queue_displays"]}
    at_branch = {(row["doctor_id"], row["branch_id"])
                 for row in plan["doctor_branches"]}
    memberships = plan["queue_display_doctors"]
    assert memberships
    for row in memberships:
        board = boards[row["display_id"]]
        assert board["scope_type"] == "doctors"
        assert (row["doctor_id"], board["branch_id"]) in at_branch, row
    for display in boards.values():
        if display["scope_type"] == "doctors":
            assert any(row["display_id"] == display["id"] for row in memberships)


def test_the_summary_reports_accounts_and_boards(summary):
    assert set(summary["staff_by_role"]) == set(spec.STAFF_ROLES)
    assert summary["staff_users_total"] == sum(summary["staff_by_role"].values())
    assert summary["queue_displays_total"] > 0
    assert set(summary["display_scopes"]) == set(spec.DISPLAY_SCOPES)
    assert set(summary["display_languages"]) == set(spec.DISPLAY_LANGUAGES)
    assert summary["staff_doctor_assignments_total"] > 0
    assert summary["entities"]["staff_users"] == summary["staff_users_total"]


# --- the validator must catch a broken account or board --------------------

def test_the_validator_catches_a_duplicate_serial(small_plan):
    broken = copy.deepcopy(small_plan)
    first, second = broken["queue_entries"][0], broken["queue_entries"][1]
    second["doctor_id"] = first["doctor_id"]
    second["date"] = first["date"]
    second["serial"] = second["position"] = first["serial"]
    second["expected_token"] = planner.token_for(second["doctor_id"],
                                                 second["serial"])
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("duplicate serial" in p for p in problems), problems


def test_the_validator_catches_a_role_missing_from_an_organisation(small_plan):
    broken = copy.deepcopy(small_plan)
    org_id = broken["organizations"][0]["id"]
    # *Every* receptionist of that organization, not just the first: each branch
    # has one, so removing a single account leaves the role still covered.
    broken["staff_users"] = [
        row for row in broken["staff_users"]
        if not (row["role"] == "receptionist"
                and row["organization_id"] == org_id)]
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("role coverage is not met" in p for p in problems), problems


def test_the_validator_catches_a_user_scoped_to_another_tenant(small_plan):
    broken = copy.deepcopy(small_plan)
    user = next(row for row in broken["staff_users"] if row["role"] == "receptionist")
    user["branch_id"] = next(row["id"] for row in broken["branches"]
                             if row["organization_id"] != user["organization_id"])
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("another tenant's branch" in p for p in problems), problems


def test_the_validator_catches_a_department_scope_without_a_department(small_plan):
    broken = copy.deepcopy(small_plan)
    board = next(row for row in broken["queue_displays"]
                 if row["scope_type"] == "department")
    board["department_id"] = None
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("no department" in p for p in problems), problems


def test_the_validator_catches_a_membership_from_another_branch(small_plan):
    broken = copy.deepcopy(small_plan)
    board = next(row for row in broken["queue_displays"]
                 if row["scope_type"] == "doctors")
    foreign = next(row["doctor_id"] for row in broken["doctor_branches"]
                   if row["branch_id"] != board["branch_id"])
    for row in broken["queue_display_doctors"]:
        if row["display_id"] == board["id"]:
            row["doctor_id"] = foreign
            break
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("does not work in that branch" in p for p in problems), problems


def test_the_validator_catches_a_credential_in_the_plan(small_plan):
    broken = copy.deepcopy(small_plan)
    broken["staff_users"][0]["password"] = "placeholder"
    problems = planner.validate_plan(broken, minimum_days=0)
    assert any("must never carry a credential" in p for p in problems), problems


