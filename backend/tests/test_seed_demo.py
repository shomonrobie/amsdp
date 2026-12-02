"""MP-05 — the demo seed's operational day and doctor scope, and its write guard.

Two defects this file pins:

* **GAP-03 / GAP-25 (day).** ``seed_demo`` filed the demo week and today's queue
  under ``date.today()`` — the *container's* date.  At 01:00 Dhaka that is
  yesterday, so a re-seed produced a queue nobody could see on the board and a
  week that started a day early.  The seed now asks the facility (BR §8).
* **PO-RBAC-01 (scope).** No ``staff_doctor_assignments`` row was seeded at all.
  ``common.auth._load_assigned_doctor_ids`` reads only that table and refuses the
  legacy ``staff_users.doctor_id`` fallback once the table exists, so the seeded
  doctor login could reach no doctor's queue — the demo path failed closed.

The live re-seed is **not** performed by this test: it runs against whatever
``AMSDP_DATABASE_URL`` points at (the disposable scratch database) and the seed
is idempotent, so running it twice is itself part of the assertion.

**F-2 / approval A-3 — why this module is ``@pytest.mark.seed``.**  It calls
``seed_demo.seed()``, which inserts business rows: that is the C-4 class, not
C-2.  Before the marker existed the module was collected as *safe* — its writes
were invisible to the session hook, which derives ``destructive`` from
``purge_org`` alone — so it could write seeded rows into a database no key had
ever named.  The marker lets the hook require ``AMSDP_TEST_MODE=seed`` for the
session, and a mixed selection (this module beside a purging one) is refused with
the remedy in the message.  ``seed()`` carries the same check itself, so a
script, a shell or a future test cannot reach its first INSERT unguarded.
"""
import ast
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date, datetime, timezone

import pytest

import common.timeutil as timeutil
from common import test_safety
from common.auth import AuthContext, _load_assigned_doctor_ids
from common.database import SessionFactory
from common.models import Doctor, Patient, StaffDoctorAssignment, StaffUser
from seed import seed_demo

pytestmark = pytest.mark.seed

DEMO_ORG_ID = seed_demo.DEMO_ORG["id"]
DEMO_DOCTOR_ID = "demo-dr-002"
OTHER_DOCTOR_ID = "demo-dr-001"

SEED_DSN = "postgresql+psycopg2://amsdp@127.0.0.1:5991/amsdp_seed_guard_test"
SEED_TARGET = "postgresql://amsdp@127.0.0.1:5991/amsdp_seed_guard_test"


def _clear_keys(monkeypatch):
    for name in (test_safety.ENV_MODE, test_safety.ENV_TARGET,
                 test_safety.ENV_CONFIRM, "AMSDP_ENV"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AMSDP_DATABASE_URL", SEED_DSN)


def test_demo_today_is_the_facility_day_not_the_server_day(monkeypatch):
    """2026-11-23T19:00Z is 01:00 on the 24th in Dhaka — the seed must say 24."""
    fixed_utc = datetime(2026, 11, 23, 19, 0, tzinfo=timezone.utc)

    class _FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_utc.astimezone(tz) if tz else fixed_utc.replace(tzinfo=None)

    class _ServerDate(date):
        @classmethod
        def today(cls):
            return date(2026, 11, 23)

    monkeypatch.setattr(timeutil, "datetime", _FrozenDateTime)
    # Inert after the fix; if the seed reads the server clock again it answers
    # the 23rd and the assertion fails.
    monkeypatch.setattr(seed_demo, "date", _ServerDate, raising=False)

    session = SessionFactory()
    try:
        assert seed_demo._demo_today(session) == date(2026, 11, 24)
    finally:
        session.close()


def test_seed_calls_no_server_local_date():
    """No `X.today()` call may remain anywhere in the seed module."""
    src = open(seed_demo.__file__, encoding="utf-8").read()
    offending = [
        node.lineno for node in ast.walk(ast.parse(src))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "today"
    ]
    assert offending == [], f"server-local date read at line(s) {offending}"


class _Stop(Exception):
    """Sentinel: the guard agreed and the write path was reached."""


def _refuse_session_factory(*args, **kwargs):
    raise AssertionError("seed() opened a session before the guard agreed")


def test_the_seed_refuses_before_it_opens_a_session(monkeypatch):
    """F-2: with no keys at all, nothing is opened, so nothing can be written."""
    _clear_keys(monkeypatch)
    monkeypatch.setattr(seed_demo, "SessionFactory", _refuse_session_factory)

    with pytest.raises(test_safety.TargetRefused,
                       match="seed needs AMSDP_TEST_MODE=seed"):
        seed_demo.seed()


def test_the_seed_refuses_a_target_key_that_names_another_database(monkeypatch):
    """The mode alone is not enough: the key must repeat the resolved target."""
    _clear_keys(monkeypatch)
    monkeypatch.setenv(test_safety.ENV_MODE, "seed")
    monkeypatch.setenv(test_safety.ENV_TARGET,
                       "postgresql://amsdp@127.0.0.1:5991/amsdp")
    monkeypatch.setenv(test_safety.ENV_CONFIRM, "amsdp_seed_guard_test")
    monkeypatch.setattr(seed_demo, "SessionFactory", _refuse_session_factory)

    with pytest.raises(test_safety.TargetRefused,
                       match="does not match the resolved DSN"):
        seed_demo.seed()


def test_the_seed_refuses_with_a_non_zero_exit_and_no_secret(monkeypatch):
    """A script or a shell gets a red exit, one sentence, and no credential."""
    _clear_keys(monkeypatch)

    with pytest.raises(SystemExit) as exit_info:
        seed_demo.main([])

    message = str(exit_info.value.code)
    assert "ERROR: seed refused by the test-safety guard" in message
    assert "Nothing was written" in message
    assert ".env.example" in message
    assert "secret" not in message


def test_an_agreed_target_reaches_the_write_path(monkeypatch, capsys):
    """The three keys agreeing is sufficient — the guard is a gate, not a wall."""
    _clear_keys(monkeypatch)
    monkeypatch.setenv(test_safety.ENV_MODE, "seed")
    monkeypatch.setenv(test_safety.ENV_TARGET, SEED_TARGET)
    monkeypatch.setenv(test_safety.ENV_CONFIRM, "amsdp_seed_guard_test")
    # D-4: the credential gate now runs before SessionFactory(), so an accepted
    # target must also be accompanied by a usable demonstration password.
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", "seed-test-placeholder")

    def _stop(*args, **kwargs):
        raise _Stop("reached")

    monkeypatch.setattr(seed_demo, "SessionFactory", _stop)
    with pytest.raises(_Stop):
        seed_demo.seed()

    out = capsys.readouterr().out
    assert f"Seed target confirmed: {SEED_TARGET}" in out
    assert "Credentials validated" in out


def test_the_identity_refresh_restores_descriptive_fields_and_inserts_nothing(
        monkeypatch, capsys):
    """The opt-in refresh is how an existing demo database picks up better data.

    The seed itself never overwrites an existing row, so improving the constants
    would leave an already-seeded database behind.  ``--refresh-identity`` closes
    that gap: it restores the seed's own descriptive values and changes nothing
    else.  Proven by vandalising a staff name, a doctor name and a patient name,
    then refreshing and reading the rows back.

    The vandalism targets **names**, not a field that happens to be empty in the
    constants: the first version of this test set a patient's ``age`` to ``None``,
    which for a patient who carries a date of birth is already ``None`` — so on a
    fresh database the refresh correctly found nothing to do and the assertion
    failed.  CI caught it (run 46889289540); the test now damages three fields that
    always have a value, so it is independent of what the database held before.
    """
    monkeypatch.setattr(seed_demo, "_demo_password",
                        lambda username: "seed-test-placeholder")
    seed_demo.seed()

    expected_staff = next(s["display_name"] for s in seed_demo.DEMO_STAFF
                          if s["username"] == "receptionist")
    expected_doctor = next(d["name"] for d in seed_demo.DEMO_DOCTORS
                           if d["id"] == seed_demo.DEMO_DOCTORS[0]["id"])
    expected_patient = seed_demo.DEMO_PATIENTS[0]["name"]

    session = SessionFactory()
    try:
        user = session.query(StaffUser).filter(
            StaffUser.username == "receptionist",
            StaffUser.organization_id == DEMO_ORG_ID).first()
        assert user is not None
        user.display_name = "Receptionist"          # the pre-M5 role label

        doctor = session.query(Doctor).filter(
            Doctor.id == seed_demo.DEMO_DOCTORS[0]["id"]).first()
        assert doctor is not None
        doctor.name = "Vandalised Doctor"

        patient = session.query(Patient).filter(
            Patient.organization_id == DEMO_ORG_ID,
            Patient.mobile == seed_demo.DEMO_PATIENTS[0]["mobile"]).first()
        assert patient is not None
        patient.name = "Vandalised Patient"
        session.commit()
        before = session.query(Patient).count()

        changed = seed_demo.refresh_identity(session)
        session.expire_all()

        assert changed >= 3, "the refresh did not report the rows it restored"
        assert session.query(StaffUser).filter(
            StaffUser.username == "receptionist",
            StaffUser.organization_id == DEMO_ORG_ID).first().display_name == \
            expected_staff
        assert session.query(Doctor).filter(
            Doctor.id == seed_demo.DEMO_DOCTORS[0]["id"]).first().name == \
            expected_doctor
        assert session.query(Patient).filter(
            Patient.mobile == seed_demo.DEMO_PATIENTS[0]["mobile"]).first().name == \
            expected_patient
        assert session.query(Patient).count() == before, "the refresh added a row"

        # Idempotent: a second refresh finds nothing to change.
        assert seed_demo.refresh_identity(session) == 0
    finally:
        session.close()


def test_seed_assigns_exactly_one_doctor_to_the_doctor_and_assistant(monkeypatch):
    """The seeded doctor and assistant each hold one active assignment."""
    # A placeholder, not a credential: the seed's password source is stubbed so
    # this test never depends on (or writes) a real demo password.
    monkeypatch.setattr(seed_demo, "_demo_password",
                        lambda username: "seed-test-placeholder")
    seed_demo.seed()
    seed_demo.seed()             # idempotent: the second run adds nothing

    session = SessionFactory()
    try:
        for username in ("doctor", "assistant"):
            user = session.query(StaffUser).filter(
                StaffUser.username == username,
                StaffUser.organization_id == DEMO_ORG_ID).first()
            assert user is not None, f"seeded staff '{username}' is missing"
            active = session.query(StaffDoctorAssignment).filter(
                StaffDoctorAssignment.staff_user_id == user.id,
                StaffDoctorAssignment.status == "active").all()
            assert len(active) == 1, (
                f"'{username}' holds {len(active)} active assignments, expected 1")
            assert active[0].doctor_id == DEMO_DOCTOR_ID
            assert active[0].organization_id == DEMO_ORG_ID

            # The scope the auth layer will actually load, and what it permits.
            assigned = _load_assigned_doctor_ids(session, user.id)
            assert assigned == [DEMO_DOCTOR_ID], assigned
            ctx = AuthContext(user_id=user.id, organization_id=DEMO_ORG_ID,
                              branch_id=user.branch_id, role=user.role,
                              username=user.username, locale=user.locale or "bn",
                              status=user.status or "active", token_payload={},
                              assigned_doctor_ids=assigned)
            assert ctx.can_access_doctor(DEMO_DOCTOR_ID) is True
            assert ctx.can_access_doctor(OTHER_DOCTOR_ID) is False
    finally:
        session.close()
