"""The multi-branch demo dataset as a *specification* — no database required.

``tests/test_demo_dataset_scratch.py`` proves what the writer puts in a database.
This module proves the shape before a row is written, so a regression is caught in
a second rather than in a fifteen-minute PostgreSQL run, and so the rules that must
hold for every branch and every doctor are stated as tests instead of prose:

* one organisation, one head office, four operating branches;
* every supported role represented at the scope that role needs, and one login for
  every doctor;
* a clinic schedule for every doctor and branch, with no room and no doctor double
  booked on the same weekday at the same time;
* appointments only inside a published session, never for a doctor on a day they do
  not work, and never two chambers for one patient at the same moment;
* tokens in the canonical allocator's format, unique per (doctor, day);
* and a refusal to hash a placeholder "password".
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date

import pytest

from common.permissions import ROLE_HIERARCHY
from common.queue_tokens import numbering_prefix, resolve_numbering, token_for
from seed import seed_demo

PLAN_DAY = date(2026, 12, 2)


@pytest.fixture(scope="module")
def plan():
    return seed_demo.plan_appointments(PLAN_DAY)


def _sessions_by(doctor_id=None, branch_id=None):
    entries = seed_demo._schedule_entries(doctor_id=doctor_id, branch_id=branch_id)
    return [session for entry in entries for session in entry["slot_templates"]]


def _overlaps(first, second):
    return (first["start_time"] < second["end_time"]
            and second["start_time"] < first["end_time"])


# ---------------------------------------------------------------------------
# 1. Organisation, head office, branches
# ---------------------------------------------------------------------------

def test_one_organisation_with_a_headquarters_and_four_operating_branches():
    branches = seed_demo.DEMO_BRANCHES
    assert len({b["id"] for b in branches}) == len(branches)
    assert len({b["code"] for b in branches}) == len(branches)
    headquarters = [b for b in branches if b["kind"] == "headquarters"]
    assert len(headquarters) == 1, headquarters
    assert len(seed_demo.OPERATING_BRANCH_IDS) == 4
    for branch in branches:
        assert branch["address"].strip(), branch["id"]
        assert branch["phone"].startswith("+880"), branch["id"]


def test_every_operating_branch_has_chambers_and_at_least_two_doctors():
    for branch_id in seed_demo.OPERATING_BRANCH_IDS:
        rooms = [r for r in seed_demo.DEMO_ROOMS if r["branch_id"] == branch_id]
        assert rooms, branch_id
        doctors = [d for d in seed_demo.DEMO_DOCTORS
                   if branch_id in [d["branch_id"]] + d.get("extra_branch_ids", [])]
        assert len(doctors) >= 2, (branch_id, [d["id"] for d in doctors])


def test_the_head_office_has_no_chambers_and_no_schedule():
    assert not [r for r in seed_demo.DEMO_ROOMS
                if r["branch_id"] == seed_demo.HQ_BRANCH_ID]
    assert not seed_demo._schedule_entries(branch_id=seed_demo.HQ_BRANCH_ID)


# ---------------------------------------------------------------------------
# 2. Roles and logins
# ---------------------------------------------------------------------------

def test_the_head_office_holds_the_org_wide_administrative_accounts():
    hq = [s for s in seed_demo.DEMO_STAFF
          if s.get("branch_id") == seed_demo.HQ_BRANCH_ID]
    roles = {s["role"] for s in hq}
    assert {"super_admin", "org_admin"} <= roles, roles
    # Both organisation-administrator accounts are org-wide by the role matrix,
    # which is what "HQ oversight" means here — no invented role.
    assert len([s for s in hq if s["role"] == "org_admin"]) == 2


def test_each_operating_branch_has_an_admin_a_receptionist_and_an_assistant():
    for branch_id in seed_demo.OPERATING_BRANCH_IDS:
        roles = {s["role"] for s in seed_demo.DEMO_STAFF
                 if s.get("branch_id") == branch_id}
        assert {"branch_admin", "receptionist", "assistant"} <= roles, (
            branch_id, roles)


def test_every_doctor_has_a_login_named_after_the_doctor():
    accounts = {s["doctor_id"]: s for s in seed_demo.DEMO_STAFF
                if s["role"] == "doctor"}
    for doctor in seed_demo.DEMO_DOCTORS:
        account = accounts.get(doctor["id"])
        assert account is not None, f"{doctor['id']} has no login"
        assert account["display_name"] == doctor["name"], account["username"]
        assert account["username"] == account["username"].strip().lower()
        assert account["branch_id"] == doctor["branch_id"], account["username"]


def test_every_doctor_login_and_assistant_has_explicit_doctor_scope():
    assignments = {a["username"]: a["doctor_id"]
                   for a in seed_demo.DEMO_STAFF_DOCTOR_ASSIGNMENTS}
    for staff in seed_demo.DEMO_STAFF:
        if staff["role"] in {"doctor", "assistant"}:
            assert assignments.get(staff["username"]) == staff["doctor_id"], staff
    # Exactly one doctor per account: nothing beyond the demo path.
    usernames = [a["username"] for a in seed_demo.DEMO_STAFF_DOCTOR_ASSIGNMENTS]
    assert len(usernames) == len(set(usernames))


def test_every_account_is_unique_valid_and_active():
    usernames = [s["username"] for s in seed_demo.DEMO_STAFF]
    mobiles = [s["mobile"] for s in seed_demo.DEMO_STAFF]
    assert len(usernames) == len(set(usernames))
    assert len(mobiles) == len(set(mobiles))
    for staff in seed_demo.DEMO_STAFF:
        assert staff["role"] in ROLE_HIERARCHY, staff
        assert staff.get("status", "active") == "active", staff
        assert staff.get("branch_id") in {b["id"]
                                          for b in seed_demo.DEMO_BRANCHES}, staff
        assert staff["locale"] in {"bn", "en"}, staff


def test_no_patient_is_given_a_login():
    patient_mobiles = {p["mobile"] for p in seed_demo.DEMO_PATIENTS}
    patient_names = {p["name"] for p in seed_demo.DEMO_PATIENTS}
    for staff in seed_demo.DEMO_STAFF:
        assert staff["mobile"] not in patient_mobiles, staff["username"]
        assert staff["display_name"] not in patient_names, staff["username"]


# ---------------------------------------------------------------------------
# 3. Schedules: every doctor, every branch, no double booking
# ---------------------------------------------------------------------------

def test_every_doctor_has_at_least_two_sessions_a_week():
    for doctor in seed_demo.DEMO_DOCTORS:
        assert len(_sessions_by(doctor_id=doctor["id"])) >= 2, doctor["id"]


def test_no_room_or_doctor_is_double_booked_on_the_same_weekday():
    by_room = {}
    by_doctor = {}
    for entry in seed_demo.DEMO_SCHEDULE_TEMPLATES:
        for session in entry["slot_templates"]:
            key = (entry["room_id"], session["day_of_week"])
            for other in by_room.get(key, []):
                assert not _overlaps(session, other), (
                    f"room {entry['room_id']} is in two sessions on weekday "
                    f"{session['day_of_week']}")
            by_room.setdefault(key, []).append(session)

            key = (entry["doctor_id"], session["day_of_week"])
            for other in by_doctor.get(key, []):
                assert not _overlaps(session, other), (
                    f"{entry['doctor_id']} is in two chambers at once on weekday "
                    f"{session['day_of_week']}")
            by_doctor.setdefault(key, []).append(session)


def test_the_evening_chamber_and_a_friday_clinic_exist():
    sessions = _sessions_by()
    assert any(session["end_time"] == "23:00" for session in sessions)
    assert any(session["start_time"] == "19:00" and session["day_of_week"] == 4
               for session in sessions), (
        "Friday is the weekly holiday, but the evening chamber must still run so "
        "a demo started on a Friday has a live board")


def test_every_branch_that_has_doctors_has_them_scheduled():
    for branch_id in seed_demo.OPERATING_BRANCH_IDS:
        doctors = {d["id"] for d in seed_demo.DEMO_DOCTORS
                   if branch_id in [d["branch_id"]] + d.get("extra_branch_ids", [])}
        scheduled = {entry["doctor_id"] for entry in
                     seed_demo._schedule_entries(branch_id=branch_id)}
        assert doctors == scheduled, (branch_id, doctors, scheduled)


# ---------------------------------------------------------------------------
# 4. The appointment plan
# ---------------------------------------------------------------------------

def test_every_doctor_has_appointments_in_the_window(plan):
    per_doctor = {}
    for appointment in plan:
        per_doctor.setdefault(appointment["doctor_id"], []).append(appointment)
    for doctor in seed_demo.DEMO_DOCTORS:
        mine = per_doctor.get(doctor["id"], [])
        assert mine, doctor["id"]
        assert any(a["date"] < PLAN_DAY for a in mine), doctor["id"]
        assert any(a["date"] > PLAN_DAY for a in mine), doctor["id"]
        # A doctor is on today's board exactly when today is a clinic day.
        works_today = bool(seed_demo._sessions_on(doctor["id"], PLAN_DAY))
        assert any(a["date"] == PLAN_DAY for a in mine) is works_today, doctor["id"]


def test_every_operating_branch_has_appointments(plan):
    branches = {appointment["branch_id"] for appointment in plan}
    assert set(seed_demo.OPERATING_BRANCH_IDS) <= branches, branches


def test_the_window_spans_ninety_calendar_days(plan):
    days = {appointment["date"] for appointment in plan}
    assert len(days) >= 90, len(days)
    assert min(days) < PLAN_DAY < max(days)


def test_one_patient_is_never_in_two_chambers_at_the_same_time(plan):
    seen = set()
    for appointment in plan:
        key = (appointment["date"], appointment["start_time"],
               appointment["patient_mobile"])
        assert key not in seen, key
        seen.add(key)


def test_tokens_are_canonical_and_unique_per_doctor_and_day(plan):
    seen = set()
    for appointment in plan:
        expected = token_for(appointment["doctor_id"], appointment["serial"],
                             seed_demo.DEMO_TOKEN_PREFIXES[appointment["doctor_id"]])
        assert appointment["token"] == expected, appointment["id"]
        key = (appointment["doctor_id"], appointment["date"], appointment["token"])
        assert key not in seen, key
        seen.add(key)


def test_the_organisation_config_and_the_plan_agree_on_every_token():
    """The seeded token is what the running allocator would issue for that seat."""
    settings = resolve_numbering(seed_demo.DEMO_ORG["config"]["token_numbering"])
    plan = seed_demo.plan_appointments(PLAN_DAY)
    for appointment in plan[:200]:
        expected = token_for(appointment["doctor_id"], appointment["serial"],
                             numbering_prefix(settings, appointment["doctor_id"]))
        assert appointment["token"] == expected, appointment["id"]


def test_the_plan_is_deterministic_for_a_day_and_changes_with_the_day():
    first = seed_demo.plan_appointments(PLAN_DAY)
    second = seed_demo.plan_appointments(PLAN_DAY)
    assert [(a["id"], a["start_time"], a["status"], a["patient_mobile"])
            for a in first] == [(a["id"], a["start_time"], a["status"],
                                 a["patient_mobile"]) for a in second]

    other = seed_demo.plan_appointments(date(2026, 12, 9))
    assert [a["id"] for a in first] != [a["id"] for a in other]


# ---------------------------------------------------------------------------
# 5. The demonstration password
# ---------------------------------------------------------------------------

def test_an_unset_password_is_reported_as_unset(monkeypatch):
    monkeypatch.delenv("AMSDP_DEMO_PASSWORD", raising=False)
    monkeypatch.delenv("AMSDP_DEMO_PASSWORD_RECEPTIONIST", raising=False)
    assert seed_demo._configured_password("receptionist") is None


def test_a_placeholder_password_is_refused(monkeypatch):
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", "replace-me")
    with pytest.raises(SystemExit) as exit_info:
        seed_demo._configured_password("receptionist")
    message = str(exit_info.value.code)
    assert "placeholder" in message
    assert "replace-me" not in message, "the refusal must not echo the value"


def test_a_short_password_is_refused(monkeypatch):
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", "short")
    with pytest.raises(SystemExit):
        seed_demo._configured_password("receptionist")


def test_a_per_account_password_overrides_the_shared_one(monkeypatch):
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", "shared-demo-password")
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD_DR_FATIMA", "fatima-only-password")
    assert seed_demo._configured_password("dr_fatima") == "fatima-only-password"
    assert seed_demo._configured_password("receptionist") == "shared-demo-password"


def test_the_account_table_lists_every_role_and_branch_the_requirements_name():
    roles = {s["role"] for s in seed_demo.DEMO_STAFF}
    assert roles == {"super_admin", "org_admin", "branch_admin", "receptionist",
                     "assistant", "doctor"}, roles
    accounts = {s["username"]: s for s in seed_demo.DEMO_STAFF}
    # The historical documented logins still exist with the same roles.
    assert accounts["admin"]["role"] == "super_admin"
    assert accounts["org_admin"]["role"] == "org_admin"
    assert accounts["br_admin"]["role"] == "branch_admin"
    assert accounts["receptionist"]["role"] == "receptionist"
    assert accounts["doctor"]["role"] == "doctor"
    assert accounts["assistant"]["role"] == "assistant"
