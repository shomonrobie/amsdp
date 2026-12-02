"""The multi-branch demo dataset, written into an isolated SQLite scratch database.

Why this module exists: the owner's completion requirement is not "the seed module
contains the right constants" — it is that the resulting **database contents** hold
the organisation, the head office, every branch, every role, every doctor's
schedule, appointments and queue, and that a second run adds nothing.  Inspecting
Python cannot prove any of that, so this module writes the dataset through
``seed_demo.seed()`` into a disposable SQLite file built from the product's own
metadata and then reads it back.

What it proves, and what it cannot
----------------------------------
* It proves the writer's output: counts, per-branch and per-doctor coverage, the
  six queue states, referential integrity, no duplicates, and that every account's
  stored hash verifies against the configured demonstration password.
* It proves repeatability: the seed runs twice and the second run creates no row.
* It does **not** prove PostgreSQL behaviour — partial unique indexes and
  ``INSERT ... ON CONFLICT`` are dialect-specific.  The Ubuntu demo database is
  never touched by this module (``.clinerules`` §13.5); a PostgreSQL run of the same
  report is an operator step recorded in the deployment plan, and is reported as
  untested until it happens.

The scratch database is a temporary file removed by pytest, not ``amsdp``,
``amsdp_demo`` or ``amsdp_test``.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bcrypt
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import common.models                                             # noqa: F401
from common import test_safety
from common.database import Base
from common.models import (
    Appointment, Branch, Doctor, DoctorBranch, DoctorSpecialty, FacilityDepartment,
    FacilityFloor, FacilityRoom, Organization, Patient, QueueDisplay, QueueEntry,
    QueueSequence, Schedule, Specialty, StaffDoctorAssignment, StaffUser,
    SymptomCatalog,
)
from seed import demo_dataset_report
from seed import seed_demo

#: A placeholder, not a credential: the test supplies its own demonstration
#: password so no test depends on — or writes — a real one (.clinerules §3).
TEST_PASSWORD = "scratch-demo-passphrase"


def _create_sqlite_schema(engine):
    """Create the product schema on SQLite, degrading PostgreSQL-only indexes.

    SQLite has no partial indexes, so ``uq_doctor_one_primary`` (a unique index
    restricted to ``is_primary``) would forbid the two-branch doctor a second
    branch.  The unique flag is dropped only while the DDL runs and restored
    immediately, so the metadata other tests see is unchanged.  This is why
    PostgreSQL-only constraints stay unproven here.
    """
    restored = []
    for table in Base.metadata.tables.values():
        for index in table.indexes:
            options = getattr(index, "dialect_kwargs", {}) or {}
            if index.unique and any(key.startswith("postgresql") for key in options):
                restored.append((index, index.unique))
                index.unique = False
    try:
        Base.metadata.create_all(engine)
    finally:
        for index, unique in restored:
            index.unique = unique


def _counts(session):
    """Row counts for every table the demo seed writes."""
    models = (Organization, Branch, FacilityFloor, FacilityDepartment, FacilityRoom,
              Specialty, SymptomCatalog, StaffUser, Doctor, DoctorBranch,
              DoctorSpecialty, Patient, Schedule, Appointment, QueueEntry,
              QueueSequence, StaffDoctorAssignment, QueueDisplay)
    return {model.__tablename__: session.query(model).count() for model in models}


@pytest.fixture(scope="module")
def dataset(tmp_path_factory):
    """Seed a fresh scratch database twice and hand the tests the evidence."""
    path = tmp_path_factory.mktemp("demo-dataset") / "demo_scratch.db"
    dsn = f"sqlite:///{path.as_posix()}"
    engine = create_engine(dsn)
    _create_sqlite_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    described = test_safety.describe(dsn)

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("AMSDP_DATABASE_URL", dsn)
        patch.setenv(test_safety.ENV_MODE, "seed")
        patch.setenv(test_safety.ENV_TARGET, described["target"])
        patch.setenv(test_safety.ENV_CONFIRM, described["database"])
        patch.setenv("AMSDP_DEMO_PASSWORD", TEST_PASSWORD)
        patch.setattr(seed_demo, "SessionFactory", maker)
        patch.setattr(seed_demo, "BCRYPT_ROUNDS", 4)

        seed_demo.seed()
        session = maker()
        try:
            first = _counts(session)
        finally:
            session.close()

        seed_demo.seed()
        session = maker()
        try:
            second = _counts(session)
        finally:
            session.close()

    yield {"maker": maker, "first": first, "second": second}

    engine.dispose()


@pytest.fixture(scope="module")
def session(dataset):
    session = dataset["maker"]()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="module")
def report(session):
    return demo_dataset_report.dataset_report(session)


# ---------------------------------------------------------------------------
# 1. Organisation, head office and branches
# ---------------------------------------------------------------------------

def test_one_organisation_with_a_headquarters_and_four_operating_branches(report):
    branches = report["branches"]
    assert len(branches) == 5, branches
    kinds = {branch["kind"] for branch in branches}
    assert kinds == {"headquarters", "branch"}, kinds
    assert len([b for b in branches if b["kind"] == "headquarters"]) == 1
    assert len([b for b in branches if b["kind"] == "branch"]) == 4


def test_every_operating_branch_has_staff_doctors_appointments_and_queue(report):
    for branch in report["branches"]:
        if branch["kind"] == "headquarters":
            assert branch["doctors"] == 0, (
                "the head office is an administration address, not a chamber")
            continue
        assert branch["staff"] >= 4, branch
        assert branch["doctors"] >= 2, branch
        assert branch["appointments"] > 0, branch
        assert branch["queue"] > 0, branch


def test_no_second_organisation_was_created(session):
    assert session.query(Organization).count() == 1


# ---------------------------------------------------------------------------
# 2. Login accounts: every role, every branch, every doctor
# ---------------------------------------------------------------------------

def test_twenty_nine_active_accounts_cover_every_supported_role(report):
    staff = report["staff"]
    assert staff["total"] == 29, staff
    assert staff["active"] == staff["total"]
    assert staff["by_role"] == {
        "super_admin": 1, "org_admin": 2, "branch_admin": 4,
        "receptionist": 4, "assistant": 4, "doctor": 14,
    }, staff["by_role"]


def test_each_operating_branch_has_an_admin_a_receptionist_and_an_assistant(session):
    branches = {b.id: b for b in session.query(Branch).all()}
    users = session.query(StaffUser).filter(
        StaffUser.organization_id == seed_demo.DEMO_ORG["id"]).all()
    for branch_id in seed_demo.OPERATING_BRANCH_IDS:
        assert branch_id in branches
        roles = {user.role for user in users if user.branch_id == branch_id}
        assert {"branch_admin", "receptionist", "assistant"} <= roles, (
            branch_id, roles)


def test_every_doctor_has_its_own_login_and_explicit_doctor_scope(session, report):
    users = {user.username: user for user in session.query(StaffUser).filter(
        StaffUser.organization_id == seed_demo.DEMO_ORG["id"]).all()}
    for doctor in report["doctors"]:
        assert doctor["login"], f"{doctor['id']} has no login account"
        assert doctor["login"] in users
        user = users[doctor["login"]]
        assert user.role == "doctor", user.username
        assignments = session.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.staff_user_id == user.id,
            StaffDoctorAssignment.status == "active").all()
        assert [a.doctor_id for a in assignments] == [doctor["id"]], (
            user.username, [a.doctor_id for a in assignments])


def test_every_stored_hash_verifies_against_the_configured_password(session):
    """The accounts are real logins, not staff display names."""
    users = session.query(StaffUser).filter(
        StaffUser.organization_id == seed_demo.DEMO_ORG["id"]).all()
    assert len(users) == len(seed_demo.DEMO_STAFF)
    for user in users:
        assert user.password_hash.startswith(("$2a$", "$2b$", "$2y$")), user.username
        assert bcrypt.checkpw(TEST_PASSWORD.encode(),
                              user.password_hash.encode()), user.username


def test_assistants_are_scoped_to_one_doctor_each(session):
    assistants = session.query(StaffUser).filter(
        StaffUser.organization_id == seed_demo.DEMO_ORG["id"],
        StaffUser.role == "assistant").all()
    assert len(assistants) == 4
    for assistant in assistants:
        active = session.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.staff_user_id == assistant.id,
            StaffDoctorAssignment.status == "active").all()
        assert len(active) == 1, (assistant.username, len(active))


# ---------------------------------------------------------------------------
# 3. Doctors: assignment, schedule, appointments, queue
# ---------------------------------------------------------------------------

def test_every_doctor_has_a_branch_and_a_known_speciality(report):
    for doctor in report["doctors"]:
        assert doctor["branches"], doctor["id"]
        assert doctor["specialties"], doctor["id"]
        assert doctor["speciality"], doctor["id"]


def test_every_doctor_has_a_schedule_and_appointments_across_the_window(report):
    for doctor in report["doctors"]:
        assert doctor["schedules"] >= 1, doctor["id"]
        assert doctor["appointments_past"] > 0, doctor["id"]
        assert doctor["appointments_future"] > 0, doctor["id"]


def test_every_doctor_has_queue_entries_and_every_doctor_on_duty_is_on_todays_board(report):
    for doctor in report["doctors"]:
        assert doctor["queue"] > 0, doctor["id"]
    on_duty = [doctor for doctor in report["doctors"] if doctor["appointments_today"]]
    assert on_duty, "no doctor works today — every weekday needs a clinic"
    for doctor in on_duty:
        assert doctor["queue_today"] >= 4, (doctor["id"], doctor["queue_today"])


def test_todays_board_shows_the_live_states_for_every_doctor_on_duty(session, report):
    today = report["today"]
    states = {}
    for entry in session.query(QueueEntry).filter(QueueEntry.date == today).all():
        states.setdefault(entry.doctor_id, set()).add(entry.status)
    on_duty = [doctor["id"] for doctor in report["doctors"]
               if doctor["appointments_today"]]
    for doctor_id in on_duty:
        assert {"completed", "in_consultation"} <= states[doctor_id], (
            doctor_id, states.get(doctor_id))


def test_no_appointment_is_booked_outside_its_doctors_schedule_or_branch(report):
    integrity = report["integrity"]
    assert integrity["appointments_outside_schedule"] == []
    assert integrity["appointments_wrong_branch"] == []


def test_queue_entries_belong_to_real_appointments_except_walk_ins(report):
    assert report["integrity"]["queue_without_appointment"] == []
    assert report["integrity"]["queue_mismatched_appointment"] == []
    assert report["queue"]["walk_ins"] >= 1, (
        "the demonstration must include the walk-in flow the product supports")


# ---------------------------------------------------------------------------
# 4. The appointment window and its statuses
# ---------------------------------------------------------------------------

def test_the_window_is_at_least_ninety_days_and_covers_past_today_and_future(report):
    appointments = report["appointments"]
    assert appointments["distinct_days"] >= 90, appointments["distinct_days"]
    assert appointments["first_day"] < report["today"]
    assert appointments["last_day"] > report["today"]


def test_the_statuses_a_demonstration_must_show_all_exist(report):
    statuses = set(report["appointments"]["by_status"])
    assert {"COMPLETED", "CANCELLED", "NO_SHOW", "BOOKED", "CONFIRMED",
            "CHECKED_IN", "IN_QUEUE", "IN_CONSULTATION",
            "AWAITING_CONFIRMATION"} <= statuses, sorted(statuses)


def test_the_six_queue_states_the_demonstration_requires_appear_today(report):
    today = report["queue"]["today_by_status"]
    assert set(seed_demo.DEMO_QUEUE_STATES_REQUIRED) <= set(today), today


# ---------------------------------------------------------------------------
# 5. Patients
# ---------------------------------------------------------------------------

def test_the_patient_population_covers_sexes_children_adults_and_older_people(report):
    patients = report["patients"]
    assert patients["total"] == 60, patients["total"]
    bands = patients["by_age_band"]
    assert bands["0-12"] >= 3, bands
    assert bands["18-39"] >= 5, bands
    assert bands["60-79"] >= 3, bands
    assert patients["by_sex"].get("male", 0) >= 20, patients["by_sex"]
    assert patients["by_sex"].get("female", 0) >= 20, patients["by_sex"]
    assert bands.get("unknown", 0) == 0, bands


# ---------------------------------------------------------------------------
# 6. Integrity, duplicates, and repeatability
# ---------------------------------------------------------------------------

def test_no_referential_or_duplicate_defect_is_present(report):
    for name, rows in report["integrity"].items():
        assert rows == [], (name, rows[:5])
    for name, rows in report["duplicates"].items():
        assert rows == [], (name, rows[:5])


def test_a_second_seed_creates_no_duplicate_row(dataset):
    assert dataset["first"] == dataset["second"], {
        table: (dataset["first"][table], dataset["second"][table])
        for table in dataset["first"]
        if dataset["first"][table] != dataset["second"][table]}


def test_the_token_counter_is_not_behind_the_tokens_it_issued(session):
    """The next real check-in must not re-issue a seeded token (SEQ4-TOKEN-P1)."""
    rows = session.query(QueueEntry).all()
    highest = {}
    for entry in rows:
        key = (entry.doctor_id, entry.date)
        highest[key] = max(highest.get(key, 0), entry.position)
    sequences = {(row.doctor_id, row.date): row.last_value
                 for row in session.query(QueueSequence).all()}
    for key, value in highest.items():
        assert sequences.get(key, 0) >= value, (key, sequences.get(key), value)
