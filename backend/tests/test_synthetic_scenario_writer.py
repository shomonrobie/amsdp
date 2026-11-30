"""W1.2 — writing the synthetic scenario: idempotency, canonical tokens, refusals.

Runs against an **isolated SQLite scratch database** built in memory from the
product's own metadata, so neither a PostgreSQL server nor the Ubuntu demo host is
involved — the programme's "use isolated scratch/test databases" rule, applied to
the generator itself.

What this module proves, and what it cannot
-------------------------------------------
* It proves the writer inserts the plan in dependency order, that a second run
  creates nothing (no duplicate rows, no burned token serial), that every queue
  token comes from ``allocate_daily_token`` and matches the plan's expected serial,
  and that the preflight refuses production, remote and non-disposable targets.
* It does **not** prove the write works on PostgreSQL: the partial unique indexes
  (`uq_doctor_one_primary`, `uq_session_room_start`, …) are enforced only there.
  That evidence needs an authorised PostgreSQL scratch database and is recorded as
  a separate, un-run step in the implementation report — not assumed here.
"""

import pathlib
import re
from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import bcrypt
import common.models                                             # noqa: F401
from common.database import Base
from common.models import (Appointment, Branch, QueueDisplay, QueueDisplayDoctor,
                           QueueEntry, QueueSequence, StaffUser)
from seed import scenario_plan as planner
from seed import scenario_spec as spec
from seed import synthetic_scenario as tool

ANCHOR = date(2026, 11, 28)

#: A short window keeps each test's write fast; the 90-day *shape* is covered by
#: the planner tests, which need no database at all.
WINDOW_DAYS = 15


@pytest.fixture(scope="module", autouse=True)
def _cheap_bcrypt():
    """Keep the scratch write fast.

    The dataset check asserts the *format* of the stored hash (a bcrypt prefix,
    never plaintext); the cost factor is a deployment property, so a test that
    writes the whole plan lowers it and restores it afterwards.  Nothing about the
    production path changes.
    """
    original = tool.BCRYPT_ROUNDS
    tool.BCRYPT_ROUNDS = 4
    try:
        yield
    finally:
        tool.BCRYPT_ROUNDS = original


@pytest.fixture(scope="module")
def plan():
    return planner.build_plan(ANCHOR, days=WINDOW_DAYS)


def _create_sqlite_schema(engine):
    """Create the product schema on SQLite, degrading PostgreSQL-only indexes.

    SQLite has no partial indexes, so a ``Index(..., unique=True,
    postgresql_where=...)`` is emitted as a plain UNIQUE index.  ``uq_doctor_one_primary``
    is the case that matters here: the product restricts *one primary branch per
    doctor*, and a plain index would forbid the two-branch doctor
    (``scn-dr-116``) from having a second branch at all.

    The unique flag is therefore dropped **only while the DDL runs** and restored
    immediately afterwards, so the model metadata other tests see is unchanged.
    This is a limitation of the scratch dialect, and it is why the PostgreSQL-only
    constraints are listed as not proven by this module in its docstring.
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


@pytest.fixture()
def engine():
    """A fresh in-memory scratch database, built from the product's metadata."""
    engine = create_engine("sqlite://")
    _create_sqlite_schema(engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture()
def session(engine):
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()


#: Test passphrase for the synthetic accounts.  A placeholder, not a credential:
#: the writer's passphrase source is injected, so no test depends on — or writes —
#: a real passphrase, and nothing here can leak into a report (§3).
PASSPHRASE = "scn-test-placeholder-passphrase"


def _write(plan, session, **kwargs):
    """``write_plan`` with the test passphrase source supplied explicitly."""
    return tool.write_plan(
        plan, session,
        password_resolver=lambda role, username: PASSPHRASE,
        **kwargs)


# ---------------------------------------------------------------------------
# The write
# ---------------------------------------------------------------------------

def test_the_writer_creates_exactly_the_planned_dataset(plan, session):
    created = _write(plan, session)
    for collection, counts in created.items():
        assert counts["created"] == counts["planned"], collection
        assert counts["existing"] == 0, collection
    check = tool.validate_dataset(plan, session)
    assert check["ok"] is True, check
    for collection, counts in check["collections"].items():
        assert counts["missing"] == 0, collection
        assert counts["unexpected"] == 0, collection


def test_the_write_is_idempotent(plan, engine, session):
    """W1.2: "repeated runs must not create uncontrolled duplicates"."""
    _write(plan, session)
    tokens_before = {row.id: row.token
                     for row in session.query(QueueEntry).all()}
    sequences_before = {(row.doctor_id, row.date): row.last_value
                        for row in session.query(QueueSequence).all()}
    appointments_before = session.query(Appointment).count()

    second = _write(plan, session)
    for collection, counts in second.items():
        assert counts["created"] == 0, collection
    assert session.query(Appointment).count() == appointments_before
    assert {row.id: row.token for row in session.query(QueueEntry).all()} == \
        tokens_before
    assert {(row.doctor_id, row.date): row.last_value
            for row in session.query(QueueSequence).all()} == sequences_before
    assert tool.validate_dataset(plan, session)["ok"] is True


def test_every_token_comes_from_the_canonical_allocator(plan, session):
    _write(plan, session)
    expected = {entry["id"]: entry for entry in plan["queue_entries"]}
    rows = session.query(QueueEntry).all()
    assert len(rows) == len(expected)
    for row in rows:
        entry = expected[row.id]
        assert row.token == planner.token_for(row.doctor_id, entry["serial"])
        assert row.token == entry["expected_token"]
        if row.appointment_id:
            appointment = session.get(Appointment, row.appointment_id)
            # The slip, the queue board and the appointment must agree.
            assert appointment.token_number == row.token


def test_the_daily_sequence_holds_the_highest_serial(plan, session):
    _write(plan, session)
    highest = {}
    for entry in plan["queue_entries"]:
        key = (entry["doctor_id"], date.fromisoformat(entry["date"]))
        highest[key] = max(highest.get(key, 0), entry["serial"])
    for key, serial in highest.items():
        row = session.get(QueueSequence, key)
        assert row is not None, key
        assert row.last_value == serial, key


def test_the_dataset_is_scoped_to_its_own_tenant_ids(plan, session):
    """Nothing the writer creates can be mistaken for a demo or real row."""
    _write(plan, session)
    for model in (Branch, Appointment, QueueEntry):
        for row_id, in session.query(model.id).all():
            assert row_id.startswith(spec.ID_PREFIX), row_id
    for row in session.query(Appointment).limit(20):
        assert row.created_by == spec.SEED_MARKER
        assert row.patient_id.startswith(f"{spec.ID_PREFIX}pat-")


def test_the_database_report_matches_the_plan(plan, session):
    _write(plan, session)
    report = tool.dataset_report(session)
    assert report["total_appointments"] == len(plan["appointments"])
    assert report["cancellation_percent"] == pytest.approx(
        planner.summarise(plan)["cancellation_percent"], abs=0.01)
    assert report["cancellation_within_band"] is True


# ---------------------------------------------------------------------------
# Staff accounts and public boards (W1.1 close-out, W1.3)
# ---------------------------------------------------------------------------

def test_staff_accounts_are_stored_as_bcrypt_hashes_only(plan, session):
    """No plaintext, and the stored hash verifies against the injected passphrase."""
    _write(plan, session)
    rows = session.query(StaffUser).all()
    assert len(rows) == len(plan["staff_users"])
    for row in rows:
        assert row.password_hash.startswith("$2"), row.id
        assert row.password_hash != PASSPHRASE
        assert bcrypt.checkpw(PASSPHRASE.encode(), row.password_hash.encode()), row.id
    assert tool.validate_dataset(plan, session)["unsafe_password_hashes"] == []


def test_every_role_exists_in_every_organisation_in_the_database(plan, session):
    """W1.1: \"each organisation has isolated users\" — proven by a real read."""
    _write(plan, session)
    for org in plan["organizations"]:
        roles = {row.role for row in session.query(StaffUser).filter(
            StaffUser.organization_id == org["id"]).all()}
        assert set(spec.STAFF_ROLES) <= roles, (org["id"], sorted(roles))
    # Every account is scoped to the organisation of its own branch or doctor,
    # which is what makes the isolation real rather than nominal.
    branch_org = {row["id"]: row["organization_id"] for row in plan["branches"]}
    for row in session.query(StaffUser).all():
        if row.branch_id:
            assert branch_org[row.branch_id] == row.organization_id, row.id


def test_every_doctor_account_has_an_assignment_row(plan, session):
    """``common.auth`` refuses the legacy column, so the assignment must exist."""
    _write(plan, session)
    from common.models import StaffDoctorAssignment
    rows = session.query(StaffDoctorAssignment).all()
    pairs = {(row.staff_user_id, row.doctor_id) for row in rows}
    for user in session.query(StaffUser).filter(StaffUser.role == "doctor").all():
        assert (user.id, user.doctor_id) in pairs, user.username


def test_the_boards_cover_every_scope_and_both_languages_in_the_database(
        plan, session):
    _write(plan, session)
    rows = session.query(QueueDisplay).all()
    assert len(rows) == len(plan["queue_displays"])
    assert {row.scope_type for row in rows} == set(spec.DISPLAY_SCOPES)
    assert {row.language for row in rows} == set(spec.DISPLAY_LANGUAGES)
    admin_ids = {row.id for row in session.query(StaffUser).filter(
        StaffUser.role == "org_admin").all()}
    for row in rows:
        # A board's creator is an org_admin of *its own* tenant.
        assert row.created_by in admin_ids, row.id
    memberships = session.query(QueueDisplayDoctor).all()
    assert len(memberships) == len(plan["queue_display_doctors"])
    doctors_boards = {row.id for row in rows if row.scope_type == "doctors"}
    assert {row.display_id for row in memberships} == doctors_boards


def test_skipping_staff_writes_no_account_and_no_creator(plan, engine):
    """``--skip-staff`` leaves the credentials table empty and the boards unowned."""
    with Session(engine) as other:
        created = _write(plan, other, skip_staff=True)
        assert created["staff_users"]["created"] == 0
        assert created["staff_users"].get("skipped") is True
        assert other.query(StaffUser).count() == 0
        assert other.query(QueueDisplay).count() == len(plan["queue_displays"])
        assert {row.created_by for row in other.query(QueueDisplay).all()} == {None}


def test_writing_staff_without_a_passphrase_source_is_refused(plan, session):
    with pytest.raises(tool.ScenarioError, match="passphrase"):
        tool.write_plan(plan, session)


def test_the_passphrase_resolver_uses_the_role_variable_and_never_echoes_it():
    calls = []

    def resolve(role, username):
        calls.append((role, username))
        return tool.password_resolver_from_env(
            env={"AMSDP_SCENARIO_PASSWORD_ASSISTANT": "assist-value",
                 "AMSDP_SCENARIO_PASSWORD": "shared-value"})(role, username)

    assert resolve("assistant", "scn-111-assist") == "assist-value"
    assert resolve("receptionist", "scn-111-recep") == "shared-value"
    with pytest.raises(tool.ScenarioError) as error:
        tool.password_resolver_from_env(env={})("doctor", "scn-doc-111")
    message = str(error.value)
    assert "AMSDP_SCENARIO_PASSWORD_DOCTOR" in message
    assert "shared-value" not in message and "assist-value" not in message


def test_the_dataset_check_reports_a_plaintext_password(plan, session):
    """A row that is not a bcrypt hash must fail the check, not pass quietly."""
    _write(plan, session)
    victim = session.query(StaffUser).first()
    victim.password_hash = "not-a-hash"
    session.commit()
    check = tool.validate_dataset(plan, session)
    assert check["ok"] is False
    assert check["unsafe_password_hashes"] == [victim.id]



# ---------------------------------------------------------------------------
# Refusals — the preflight is the safety boundary, so it gets tested
# ---------------------------------------------------------------------------

SCRATCH = "postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/amsdp_scratch"


def test_preflight_accepts_a_local_scratch_target():
    target = tool.preflight(SCRATCH, env={})
    assert target["dialect"] == "postgresql"
    assert target["database"] == "amsdp_scratch"
    assert "secret" not in target["target"], "the password must never be printed"


def test_preflight_accepts_a_sqlite_scratch_database():
    assert tool.preflight("sqlite://", env={})["sqlite"] is True


def test_preflight_refuses_production():
    with pytest.raises(tool.ScenarioError, match="production"):
        tool.preflight(SCRATCH, env={"AMSDP_ENV": "production"})


def test_preflight_refuses_a_remote_host():
    remote = "postgresql+psycopg2://amsdp:secret@192.168.68.108:5432/amsdp_scratch"
    with pytest.raises(tool.ScenarioError, match="host"):
        tool.preflight(remote, env={})
    # ...and permits it only when that exact host is named.
    assert tool.preflight(remote, allow_host="192.168.68.108",
                          env={})["host"] == "192.168.68.108"


def test_preflight_refuses_a_non_disposable_database_name():
    demo = "postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/amsdp"
    with pytest.raises(tool.ScenarioError, match="disposable"):
        tool.preflight(demo, env={})
    assert tool.preflight(demo, allow_db="amsdp", env={})["database"] == "amsdp"


def test_preflight_refuses_an_unsupported_dialect():
    with pytest.raises(tool.ScenarioError, match="dialect"):
        tool.preflight("mysql://amsdp@127.0.0.1/scratch", env={})


# ---------------------------------------------------------------------------
# The command line: safe by default
# ---------------------------------------------------------------------------

def test_apply_without_confirm_write_is_refused():
    code = tool.main(["--apply", "--target", "sqlite://", "--days",
                      str(WINDOW_DAYS), "--anchor", ANCHOR.isoformat()])
    assert code == 2


def test_plan_mode_touches_no_database(capsys):
    code = tool.main(["--plan", "--days", str(WINDOW_DAYS), "--anchor",
                      ANCHOR.isoformat()])
    assert code == 0
    out = capsys.readouterr().out
    assert "no database was touched" in out


def test_the_tool_has_no_destructive_sql():
    """Programme §0.3: no reset/truncate path in the default (or any) route."""
    source = pathlib.Path(tool.__file__).read_text(encoding="utf-8")
    assert not re.search(r"\b(DELETE\s+FROM|DROP\s+TABLE|TRUNCATE\s+TABLE)\b",
                         source, re.IGNORECASE)
    assert ".delete(" not in source
