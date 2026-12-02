"""D-4 — a failed seed leaves the database exactly as it was.

The re-seed path committed **per account**: ``_seed_staff`` called
``session.commit()`` inside its loop, so a run that failed at account 20 left
accounts 1–19 committed — a partly updated dataset with no way to tell how far it
got.  ``seed()`` now holds the only commit in the run, catches ``BaseException``
(the credential refusals are ``SystemExit``, which ``except Exception`` never
saw) and folds ``--refresh-identity`` into the same transaction.

Every test here runs against a **disposable SQLite file** built from the product's
own models (:func:`seed.demo_scratch_selfcheck._create_schema`, the same helper the
workspace self-check uses).  No server database is created, migrated, read or
written: ``.clinerules`` §13.5 keeps ``amsdp`` and ``amsdp_demo`` out of reach of a
test process, and the module is ``@pytest.mark.seed`` because it does call
``seed()`` — the C-4 class — even though its target is a temporary file.

PostgreSQL-only partial unique indexes are degraded by that helper, so this module
proves *transaction boundaries*, not server-side constraints.
"""
import ast
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bcrypt
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from common import test_safety
from common.models import (Appointment, AppointmentSymptom, Branch, Doctor,
                          Organization, Patient, QueueEntry, StaffUser,
                          TrackingToken)
from seed import seed_demo
from seed.demo_scratch_selfcheck import _create_schema

pytestmark = pytest.mark.seed

FIRST_PASSWORD = "atomicity-test-password"
ROTATED_PASSWORD = "rotated-atomicity-password"


def _scratch(monkeypatch, password=FIRST_PASSWORD):
    """A fresh SQLite file, the product schema, and an agreed seed target."""
    directory = tempfile.mkdtemp(prefix="amsdp-seed-atomicity-")
    dsn = "sqlite:///" + os.path.join(directory, "scratch.db").replace("\\", "/")
    engine = create_engine(dsn)
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    described = test_safety.describe(dsn)

    monkeypatch.setenv("AMSDP_DATABASE_URL", dsn)
    monkeypatch.setenv(test_safety.ENV_MODE, "seed")
    monkeypatch.setenv(test_safety.ENV_TARGET, described["target"])
    monkeypatch.setenv(test_safety.ENV_CONFIRM, described["database"])
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", password)
    monkeypatch.delenv("AMSDP_ENV", raising=False)
    monkeypatch.setattr(seed_demo, "SessionFactory", maker)
    monkeypatch.setattr(seed_demo, "BCRYPT_ROUNDS", 4)
    return maker


def _counts(maker):
    models = (Organization, Branch, StaffUser, Doctor, Patient, Appointment,
              QueueEntry)
    session = maker()
    try:
        return {model.__tablename__: session.query(model).count()
                for model in models}
    finally:
        session.close()


def _fail(*args, **kwargs):
    raise RuntimeError("injected failure")


def test_a_failure_after_the_writers_have_run_commits_nothing(monkeypatch):
    """The last writer fails: every pending row must vanish."""
    maker = _scratch(monkeypatch)
    monkeypatch.setattr(seed_demo, "_seed_operational_week", _fail)

    with pytest.raises(RuntimeError, match="injected failure"):
        seed_demo.seed()

    assert set(_counts(maker).values()) == {0}


def test_a_system_exit_inside_the_run_still_rolls_back(monkeypatch):
    """``SystemExit`` is not an ``Exception``: it must roll back too."""
    maker = _scratch(monkeypatch)

    def _stop(*args, **kwargs):
        raise SystemExit(2)

    monkeypatch.setattr(seed_demo, "_seed_patients", _stop)

    with pytest.raises(SystemExit):
        seed_demo.seed()

    assert set(_counts(maker).values()) == {0}


def test_a_failing_reseed_leaves_the_first_committed_state_untouched(monkeypatch):
    """The per-account commit is what this pins.

    A second run with a rotated password refreshes all 29 hashes; with the old
    ``session.commit()`` inside the staff loop the ones handled before the failure
    stayed committed.  Now the failure must revert the rotation with everything
    else.
    """
    maker = _scratch(monkeypatch)
    seed_demo.seed()
    before = _counts(maker)

    username = seed_demo.DEMO_STAFF[0]["username"]

    def _staff_row():
        session = maker()
        try:
            return session.query(StaffUser).filter(
                StaffUser.username == username,
                StaffUser.organization_id == seed_demo.DEMO_ORG["id"]).first()
        finally:
            session.close()

    original_hash = _staff_row().password_hash

    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", ROTATED_PASSWORD)
    monkeypatch.setattr(seed_demo, "_seed_patients", _fail)

    with pytest.raises(RuntimeError, match="injected failure"):
        seed_demo.seed()

    assert _counts(maker) == before
    row = _staff_row()
    assert row.password_hash == original_hash, \
        "a failed run published part of its credential rotation"
    assert bcrypt.checkpw(FIRST_PASSWORD.encode(), row.password_hash.encode())


def test_the_identity_refresh_shares_the_seeds_transaction(monkeypatch):
    """``--refresh-identity`` is the second half of one unit of work.

    Standalone it commits; under ``seed()`` it must not.  The stub below writes,
    flushes and fails: had the refresh kept its own transaction the branch rename
    would survive, because the seed's rows were already committed.
    """
    maker = _scratch(monkeypatch)
    seed_demo.seed()
    branch_id = seed_demo.DEMO_BRANCHES[0]["id"]
    expected_name = seed_demo.DEMO_BRANCHES[0]["name"]

    def _write_then_fail(session, commit=True):
        branch = session.query(Branch).filter(Branch.id == branch_id).first()
        branch.name = "Should Not Survive"
        session.flush()
        raise RuntimeError("injected refresh failure")

    monkeypatch.setattr(seed_demo, "refresh_identity", _write_then_fail)

    with pytest.raises(RuntimeError, match="injected refresh failure"):
        seed_demo.seed(with_identity_refresh=True)

    session = maker()
    try:
        assert session.query(Branch).filter(
            Branch.id == branch_id).first().name == expected_name
    finally:
        session.close()


def test_a_whole_run_with_the_refresh_commits_together(monkeypatch):
    """The positive control: one commit, both halves visible afterwards."""
    maker = _scratch(monkeypatch)
    seed_demo.seed(with_identity_refresh=True)

    counts = _counts(maker)
    assert counts[Organization.__tablename__] == 1
    assert counts[Branch.__tablename__] == len(seed_demo.DEMO_BRANCHES)
    assert counts[StaffUser.__tablename__] == len(seed_demo.DEMO_STAFF)
    assert counts[Patient.__tablename__] == len(seed_demo.DEMO_PATIENTS)
    assert counts[Appointment.__tablename__] > 0


def test_pruning_a_seeded_appointment_takes_its_tokens_and_symptoms(monkeypatch):
    """The Ubuntu failure, pinned.

    A demonstration login gave a seeded appointment a tracking token.  The next
    day's plan no longer contains that appointment, and the ORM's attempt to null
    ``tracking_tokens.appointment_id`` (NOT NULL, no ``ON DELETE``) aborted the
    seed with ``NotNullViolation``.  The prune now deletes the appointment's own
    children first.
    """
    maker = _scratch(monkeypatch)
    seed_demo.seed()

    session = maker()
    try:
        appointment = session.query(Appointment).filter(
            Appointment.organization_id == seed_demo.DEMO_ORG["id"],
            Appointment.created_by == seed_demo.SEED_ACTOR).first()
        appointment_id = appointment.id
        session.add(TrackingToken(appointment_id=appointment_id,
                                  token_hash="a" * 64, token_prefix="ABCDEFGH",
                                  status="active"))
        session.add(AppointmentSymptom(
            organization_id=seed_demo.DEMO_ORG["id"],
            appointment_id=appointment_id, kind="free_text", text_reported="fever",
            text_key="fever"))
        session.commit()
    finally:
        session.close()

    # An empty plan makes every seeded appointment stale.
    monkeypatch.setattr(seed_demo, "plan_appointments", lambda today: [])
    monkeypatch.setattr(seed_demo, "plan_queues",
                        lambda today, appointments=None: [])

    seed_demo.seed()

    session = maker()
    try:
        assert session.query(Appointment).filter(
            Appointment.created_by == seed_demo.SEED_ACTOR).count() == 0
        assert session.query(TrackingToken).filter(
            TrackingToken.appointment_id == appointment_id).count() == 0
        assert session.query(AppointmentSymptom).filter(
            AppointmentSymptom.appointment_id == appointment_id).count() == 0
    finally:
        session.close()


def test_a_demonstration_check_in_protects_its_appointment(monkeypatch):
    """The seed never deletes a row a demonstration user created.

    A queue entry added by a real staff account holds a foreign key to the
    appointment it came from.  Pruning that appointment would either fail (FK) or
    destroy the user's row, so the appointment is kept and reported instead.
    """
    maker = _scratch(monkeypatch)
    seed_demo.seed()

    session = maker()
    try:
        appointment = session.query(Appointment).filter(
            Appointment.organization_id == seed_demo.DEMO_ORG["id"],
            Appointment.created_by == seed_demo.SEED_ACTOR).first()
        appointment_id = appointment.id
        session.add(TrackingToken(appointment_id=appointment_id,
                                  token_hash="c" * 64, token_prefix="QWERTYUI",
                                  status="active"))
        session.add(QueueEntry(
            organization_id=seed_demo.DEMO_ORG["id"],
            branch_id=appointment.branch_id, doctor_id=appointment.doctor_id,
            date=appointment.appointment_date, position=1, token="HUMAN-001",
            patient_id=appointment.patient_id, appointment_id=appointment_id,
            added_by="0bc1ae3e-fb54-42eb-878a-c67d64c1d0fe"))
        session.commit()
    finally:
        session.close()

    monkeypatch.setattr(seed_demo, "plan_appointments", lambda today: [])
    monkeypatch.setattr(seed_demo, "plan_queues",
                        lambda today, appointments=None: [])

    seed_demo.seed()

    session = maker()
    try:
        assert session.query(Appointment).filter(
            Appointment.id == appointment_id).count() == 1, \
            "the seed deleted an appointment a demonstration user had checked in"
        assert session.query(QueueEntry).filter(
            QueueEntry.appointment_id == appointment_id).count() == 1
        assert session.query(TrackingToken).filter(
            TrackingToken.appointment_id == appointment_id).count() == 1
        assert session.query(Appointment).filter(
            Appointment.created_by == seed_demo.SEED_ACTOR).count() == 1, \
            "every other stale row should still have been pruned"
    finally:
        session.close()


def test_the_staff_writer_holds_no_commit_of_its_own():
    """Static guard: the loop that refreshes 29 hashes committed per account."""
    tree = ast.parse(open(seed_demo.__file__, encoding="utf-8").read())
    functions = {node.name: node for node in ast.walk(tree)
                 if isinstance(node, ast.FunctionDef)}

    def commits(node):
        return [call.lineno for call in ast.walk(node)
                if isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "commit"]

    assert commits(functions["_seed_staff"]) == [], \
        "_seed_staff must flush, never commit: it runs 29 times per re-seed"
    assert len(commits(functions["seed"])) == 1, \
        "seed() must publish the whole run with exactly one commit"
