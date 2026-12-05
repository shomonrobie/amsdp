"""D-PICK-2 — the reserved databases are refused **before** anything is written.

The Product Owner's decision (2026-12-04) asks for regression tests "proving that
attempts to target protected databases fail before any write".  ``fail`` is the
easy half and :mod:`tests.test_test_safety_guard` already covers it as strings.
This module is the other half, and it is the one that matters: it proves the
**ordering**, by making any database session impossible and then asserting that
the refusal still happens.  If a future change moved the guard behind the first
query, every case here would raise ``AssertionError`` from the bomb instead of
``TargetRefused`` — a failure that names the fault instead of describing it.

Three things are asserted, and they are the three the decision names:

1. ``amsdp`` and ``amsdp_demo`` — the development database of record and the demo
   dataset — are refused for a purge (``purge_org``, the helper 31 test modules
   call) and for a reset (``seed_demo --reset``), *even with all three keys
   correct and agreeing*;
2. PostgreSQL's own databases (``postgres``, ``template0``, ``template1``) are
   refused for every operation, so no key can authorise them;
3. the refusal message names the database and the approved alternative and never
   the password, so it can be pasted into a report.

**Why nothing is imported at module level.**  ``_holds_purge`` in
``backend/conftest.py`` classes a module as destructive from its *namespace*, so
a top-level ``from tests.amsdp_test_support import purge_org`` would make this
module require ``AMSDP_TEST_MODE=destructive`` and a reachable target — in the
very window where the refusal is that there is no target to reach.  The imports
are inside the test functions for that reason, exactly like
``test_test_safety_guard.py``; the module still exercises the real helper, and it
stays runnable with no keys and no database.

Run: cd backend && python -m pytest tests/test_protected_database_refusal.py
"""

import types

import pytest

from common import test_safety as guard

#: Databases the decision reserves, by class.  Spelled out here rather than taken
#: from the guard, so a change to the guard's own list cannot silently shrink the
#: set this module proves.
RESERVED = ("amsdp", "amsdp_demo")
SERVER = ("postgres", "template0", "template1")


def _keys(monkeypatch, database, *, mode="destructive"):
    """Point the process at *database* with all three keys correct and agreeing."""
    monkeypatch.setenv(
        "AMSDP_DATABASE_URL",
        f"postgresql+psycopg2://amsdp:not-a-real-password@192.168.68.108:5433/{database}")
    monkeypatch.setenv(guard.ENV_MODE, mode)
    monkeypatch.setenv(guard.ENV_TARGET,
                       f"postgresql://amsdp@192.168.68.108:5433/{database}")
    monkeypatch.setenv(guard.ENV_CONFIRM, database)
    monkeypatch.delenv("AMSDP_ENV", raising=False)


class _NoSession:
    """A stand-in for ``SessionFactory`` that fails the test if it is ever used."""

    def __init__(self):
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        raise AssertionError(
            "a database session was opened for a refused target — the guard ran "
            "after the write path instead of before it (D-PICK-2)")


@pytest.fixture
def no_session(monkeypatch):
    """``tests.amsdp_test_support.SessionFactory`` replaced by a tripwire.

    Imported here, not at module level — see the module docstring.
    """
    from tests import amsdp_test_support as support

    bomb = _NoSession()
    monkeypatch.setattr(support, "SessionFactory", bomb)
    return bomb


@pytest.mark.parametrize("database", RESERVED)
def test_a_purge_of_a_reserved_database_is_refused_before_any_session(
        monkeypatch, no_session, database):
    """``purge_org`` — the suite's business-row deletion — never reaches the engine."""
    from tests import amsdp_test_support as support

    _keys(monkeypatch, database)
    with pytest.raises(guard.TargetRefused, match="reserved database"):
        support.purge_org("t-dpick2-" + database)

    assert no_session.calls == 0, (
        "the purge opened a session before the guard refused it")


@pytest.mark.parametrize("database", RESERVED)
def test_a_reset_of_a_reserved_database_is_refused(monkeypatch, database):
    """``seed_demo --reset`` is the other deleting operation; it is refused too."""
    _keys(monkeypatch, database)
    with pytest.raises(guard.TargetRefused, match="reserved database"):
        guard.require("reset")


@pytest.mark.parametrize("database", SERVER)
def test_the_servers_own_databases_are_refused_for_every_operation(monkeypatch,
                                                                  database):
    """No mode, no key and no operation makes ``postgres``/``template*`` usable."""
    for mode, operation in (("destructive", "purge"), ("destructive", "reset"),
                            ("seed", "seed"), ("migrate", "migrate")):
        _keys(monkeypatch, database, mode=mode)
        with pytest.raises(guard.TargetRefused, match="own databases"):
            guard.require(operation)


def test_a_refusal_names_the_database_and_never_the_password(monkeypatch):
    """A refusal is evidence: it can be quoted, so it must carry no secret."""
    _keys(monkeypatch, "amsdp")
    with pytest.raises(guard.TargetRefused) as refused:
        guard.require("purge")
    message = str(refused.value)
    assert "'amsdp'" in message
    assert "amsdp_test" in message
    assert "not-a-real-password" not in message


def test_the_approved_development_seed_path_is_untouched(monkeypatch):
    """``_tools/amsdp_autostart.sh`` seeds ``amsdp``; refusing *that* would break it.

    The refusal is scoped to the deleting operations, which keeps the approved
    build scripts working while no test process can write there — the pytest
    session hook refuses the whole session independently of these keys.
    """
    _keys(monkeypatch, "amsdp", mode="seed")
    assert guard.require("seed")["database"] == "amsdp"


def test_a_dedicated_test_database_still_purges(monkeypatch):
    """The regression that would matter most: the guard must not refuse the target
    it exists to make usable."""
    _keys(monkeypatch, "amsdp_test")
    assert guard.require("purge")["database"] == "amsdp_test"


class _WrongDatabaseSession:
    """The session ``purge_org`` would delete through, answering another name.

    ``query`` raises instead of returning rows, so a delete path that ran before
    the identity was confirmed would fail with ``AssertionError`` rather than
    quietly proceeding — the ordering is the thing under test, not the SQL.
    """

    def __init__(self, actual):
        self.actual = actual
        self.queries = 0
        self.closed = False

    def execute(self, statement, *args, **kwargs):
        return types.SimpleNamespace(scalar_one=lambda: self.actual)

    def query(self, *args, **kwargs):
        self.queries += 1
        raise AssertionError(
            "a query ran before the connection identity was confirmed (D-PICK-2)")

    def rollback(self):
        pass

    def close(self):
        self.closed = True


def test_the_connection_identity_is_confirmed_before_the_first_delete(monkeypatch):
    """The keys agree on ``amsdp_test``; the server answers ``amsdp``.  Refuse.

    This is the case the three keys cannot catch — they compare strings the
    operator typed.  The proof runs on the very session that would delete, and
    ``queries`` proves nothing was read, let alone removed, before it.
    """
    from tests import amsdp_test_support as support

    _keys(monkeypatch, "amsdp_test")
    session = _WrongDatabaseSession("amsdp")
    monkeypatch.setattr(support, "SessionFactory", lambda: session)

    with pytest.raises(guard.TargetRefused, match="reached 'amsdp'"):
        support.purge_org("t-dpick2-identity")

    assert session.queries == 0, "a delete path ran before the identity proof"
    assert session.closed is True, "the refused session must be closed"


def test_a_matching_connection_identity_lets_the_purge_proceed(monkeypatch):
    """The proof must not refuse the right database: it is a check, not a barrier."""
    from tests import amsdp_test_support as support

    _keys(monkeypatch, "amsdp_test")
    session = _WrongDatabaseSession("amsdp_test")
    monkeypatch.setattr(support, "SessionFactory", lambda: session)

    # The first query is the delete path, and this fake refuses all queries, so
    # reaching that AssertionError is the proof that identity passed.
    with pytest.raises(AssertionError, match="before the connection identity"):
        support.purge_org("t-dpick2-identity-ok")
    assert session.queries == 1
