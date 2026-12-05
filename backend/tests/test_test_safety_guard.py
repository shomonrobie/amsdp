"""The test-safety guard — F-1…F-5, approval A-3, and its own refusal behaviour.

Every case in plan §5.6 lives here except F-3's ``purge_org("demo-org-001")``,
which is asserted in ``test_purge_org_safety.py`` because it must be proven through
the helper that actually deletes rows.  Nothing in this module connects to a
database: the guard's job is a decision about *strings* (the mode, the two
location keys, the DSN, the organisation id), and a test that needed PostgreSQL to
prove a refusal would be unable to run in the window where the refusal matters.

The refusals are asserted as exceptions, never as skips: a guard whose test skips
is a guard nobody has tested (``.clinerules`` §7).

The session-level half is driven directly — ``conftest.pytest_collection_finish``
called with a fake session — rather than by spawning a pytest child process: the
hook's whole job happens before the first test, so a child process would prove the
exit code and nothing about which selection triggered it.
"""

import json
import os
import socket
import sys
import time
import types
import uuid
from pathlib import Path

import pytest

from common import test_safety as guard

# A guarded database (the decision's own case) and an ordinary dedicated test
# database.  The password is a literal because it proves the point of the next
# test: it must never appear in a refusal message.
GUARDED_DSN = "postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/amsdp"
GUARDED_TARGET = "postgresql://amsdp@127.0.0.1:5433/amsdp"
TEST_DSN = "postgresql+psycopg2://amsdp:secret@192.168.68.108:5433/amsdp_test"
TEST_TARGET = "postgresql://amsdp@192.168.68.108:5433/amsdp_test"


def _allowed(dsn=TEST_DSN, *, mode="destructive", target=TEST_TARGET,
             confirm="amsdp_test"):
    """The three keys, all agreeing with *dsn* — the permitted case."""
    return {"AMSDP_DATABASE_URL": dsn, guard.ENV_MODE: mode,
            guard.ENV_TARGET: target, guard.ENV_CONFIRM: confirm}


# ---------------------------------------------------------------------------
# describe() / resolve(): the read path
# ---------------------------------------------------------------------------

def test_describe_names_the_target_without_the_password():
    resolved = guard.describe(GUARDED_DSN)
    assert resolved["target"] == GUARDED_TARGET
    assert resolved["database"] == "amsdp"
    assert resolved["host"] == "127.0.0.1"
    assert resolved["port"] == 5433
    assert resolved["username"] == "amsdp"
    assert resolved["sqlite"] is False
    assert "secret" not in resolved["target"]


def test_describe_defaults_a_missing_port_to_5432():
    resolved = guard.describe("postgresql://amsdp@db/amsdp")
    assert resolved["target"] == "postgresql://amsdp@db:5432/amsdp"


def test_describe_accepts_a_sqlite_scratch_database():
    resolved = guard.describe("sqlite://")
    assert resolved["sqlite"] is True
    assert resolved["target"] == "sqlite::memory:"


@pytest.mark.parametrize("dsn", ["", "not a url", "://nonsense",
                                 "postgresql://amsdp@127.0.0.1:5433"])
def test_describe_refuses_a_dsn_it_cannot_name(dsn):
    with pytest.raises(guard.TargetRefused):
        guard.describe(dsn)


def test_describe_refuses_an_unknown_dialect():
    with pytest.raises(guard.TargetRefused, match="dialect"):
        guard.describe("mysql://amsdp@127.0.0.1/amsdp_test")


def test_resolve_prefers_the_environment_dsn():
    env = {"AMSDP_DATABASE_URL": TEST_DSN}
    assert guard.resolve(env)["target"] == TEST_TARGET


def test_resolve_falls_back_to_the_module_default():
    resolved = guard.resolve({})
    assert resolved["dialect"] == "postgresql"
    assert resolved["database"]


# ---------------------------------------------------------------------------
# require(): the decision itself — plan §5.6 cases 1–11
# ---------------------------------------------------------------------------

def test_case_1_an_unset_mode_refuses_a_purge():
    env = {"AMSDP_DATABASE_URL": TEST_DSN, guard.ENV_TARGET: TEST_TARGET,
           guard.ENV_CONFIRM: "amsdp_test"}
    with pytest.raises(guard.TargetRefused, match="AMSDP_TEST_MODE=destructive"):
        guard.require("purge", env=env)


def test_case_2_safe_mode_refuses_a_purge():
    with pytest.raises(guard.TargetRefused, match="got 'safe'"):
        guard.require("purge", env=_allowed(mode="safe"))


def test_case_3_a_destructive_mode_without_the_target_key_is_refused():
    env = _allowed()
    del env[guard.ENV_TARGET]
    with pytest.raises(guard.TargetRefused, match="AMSDP_TEST_TARGET is not set"):
        guard.require("purge", env=env)


def test_case_4_a_mismatched_target_key_is_refused():
    # The key names the application database, the DSN names the test one: the
    # exact mistake the two-key design exists to catch.
    env = _allowed(dsn=TEST_DSN, target=GUARDED_TARGET, confirm="amsdp_test")
    with pytest.raises(guard.TargetRefused, match="does not match the resolved"):
        guard.require("purge", env=env)


def test_case_5_a_confirm_key_naming_another_database_is_refused():
    env = _allowed(confirm="amsdp")
    with pytest.raises(guard.TargetRefused, match="resolved database is 'amsdp_test'"):
        guard.require("purge", env=env)


def test_case_5b_a_missing_confirm_key_is_refused():
    env = _allowed()
    del env[guard.ENV_CONFIRM]
    with pytest.raises(guard.TargetRefused, match="AMSDP_TEST_CONFIRM is not set"):
        guard.require("purge", env=env)


def test_case_6_a_guarded_database_is_refused_for_a_purge_even_with_every_key():
    """D-PICK-2 (Product Owner, 2026-12-04) changed this case's answer.

    Until the decision, ``amsdp`` was *guarded*: all three keys agreeing released
    a purge on it, which is how test-created rows reached the development
    database of record.  The keys confirm *where* a test may act, never that the
    database is one a test may delete business rows in, so the purge is now
    refused.  ``guard_level`` still calls it ``guarded`` rather than
    ``protected`` because the approved development build seeds it.
    """
    env = _allowed(dsn=GUARDED_DSN, target=GUARDED_TARGET, confirm="amsdp")
    with pytest.raises(guard.TargetRefused, match="reserved database"):
        guard.require("purge", env=env)
    assert guard.guard_level("amsdp") == "guarded"
    assert "amsdp" in guard.RESERVED_DATABASES


def test_case_6b_the_guarded_database_may_still_be_seeded_and_migrated():
    """The approved development build seeds ``amsdp`` (_tools/amsdp_autostart.sh)."""
    for mode, operation in (("seed", "seed"), ("migrate", "migrate")):
        env = _allowed(dsn=GUARDED_DSN, target=GUARDED_TARGET, confirm="amsdp",
                       mode=mode)
        assert guard.require(operation, env=env)["database"] == "amsdp"


@pytest.mark.parametrize("database", ["amsdp_demo", "postgres", "template0",
                                      "template1"])
def test_case_6c_every_reserved_name_is_refused_for_a_purge(database):
    """The demo dataset and the server's own databases, whatever the keys say."""
    env = _allowed(dsn=f"postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/{database}",
                   target=f"postgresql://amsdp@127.0.0.1:5433/{database}",
                   confirm=database)
    with pytest.raises(guard.TargetRefused, match="reserved database|own databases"):
        guard.require("purge", env=env)


@pytest.mark.parametrize("database", ["postgres", "template0", "template1"])
def test_case_6d_the_servers_own_databases_are_refused_for_every_operation(database):
    """A seed or a migration onto a template is never a legitimate act."""
    for mode, operation in (("seed", "seed"), ("migrate", "migrate")):
        env = _allowed(dsn=f"postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/{database}",
                       target=f"postgresql://amsdp@127.0.0.1:5433/{database}",
                       confirm=database, mode=mode)
        with pytest.raises(guard.TargetRefused, match="own databases"):
            guard.require(operation, env=env)


def test_case_6e_an_ordinary_test_database_is_still_permitted():
    """The refusal is a name list, not a blanket one: amsdp_test still works."""
    assert guard.require("purge", env=_allowed())["database"] == "amsdp_test"
    assert guard.guard_level("amsdp_test") == "ordinary"
    assert guard.guard_level("amsdp_ci_test") == "ordinary"


def test_case_6f_the_reserved_class_is_published_and_closed():
    """A new reserved name cannot be added without the session hook seeing it."""
    assert guard.RESERVED_DATABASES == (guard.PROTECTED_DATABASES
                                        | guard.GUARDED_DATABASES
                                        | guard.SERVER_DATABASES)
    assert guard.RESERVED_DATABASES == {"amsdp", "amsdp_demo", "postgres",
                                        "template0", "template1"}


def test_case_6g_the_session_refusal_covers_every_reserved_name():
    """``operation="session"`` refuses the dev/demo databases as well."""
    for database in sorted(guard.RESERVED_DATABASES):
        with pytest.raises(guard.TargetRefused):
            guard.refuse_reserved_database(database, operation="session")
    assert guard.refuse_reserved_database("amsdp_test", operation="session") is None


def test_case_7_a_protected_database_is_refused_even_with_every_key():
    env = _allowed(dsn="postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/amsdp_demo",
                   target="postgresql://amsdp@127.0.0.1:5433/amsdp_demo",
                   confirm="amsdp_demo")
    with pytest.raises(guard.TargetRefused, match="reserved database"):
        guard.require("purge", env=env)
    assert guard.guard_level("amsdp_demo") == "protected"


DEMO_DSN = "postgresql+psycopg2://amsdp:secret@127.0.0.1:5433/amsdp_demo"
DEMO_TARGET = "postgresql://amsdp@127.0.0.1:5433/amsdp_demo"


def test_case_7b_the_demo_database_may_be_seeded_with_every_key():
    """The approved demo build seeds it (`_tools/init_demo_env.sh`), so a seed passes.

    Before the refusal was scoped to the deleting operations, this case was also
    refused — which made the documented demo build impossible.  The rule that
    matters (the demo is never a *test* target) is unchanged and is the next test.
    """
    env = _allowed(dsn=DEMO_DSN, target=DEMO_TARGET, confirm="amsdp_demo",
                   mode="seed")
    assert guard.require("seed", env=env)["database"] == "amsdp_demo"


def test_case_7c_the_demo_database_is_still_refused_for_a_reset():
    env = _allowed(dsn=DEMO_DSN, target=DEMO_TARGET, confirm="amsdp_demo")
    with pytest.raises(guard.TargetRefused, match="reserved database"):
        guard.require("reset", env=env)


def test_case_7d_the_protected_operations_are_exactly_the_deleting_ones():
    """A new operation cannot quietly become delete-free or delete-permitted."""
    assert guard.PROTECTED_REFUSED == guard.SQLITE_REFUSED == {"purge", "reset"}
    assert set(guard.PROTECTED_REFUSED) <= set(guard.REQUIRED_MODE)
    assert {"seed", "migrate"}.isdisjoint(guard.PROTECTED_REFUSED)


def test_case_8_production_is_refused_with_every_key_correct():
    env = _allowed()
    env["AMSDP_ENV"] = "production"
    with pytest.raises(guard.TargetRefused, match="production"):
        guard.require("purge", env=env)


@pytest.mark.parametrize("dsn", ["", "not a url", "mysql://amsdp@h/amsdp_test"])
def test_case_9_an_unusable_dsn_is_refused_and_never_defaulted(dsn):
    env = _allowed(dsn=dsn)
    with pytest.raises(guard.TargetRefused):
        guard.require("purge", env=env)


def test_case_10a_sqlite_is_refused_for_a_purge():
    env = _allowed(dsn="sqlite:///scratch.db", target="sqlite:scratch.db",
                   confirm="scratch.db")
    with pytest.raises(guard.TargetRefused, match="read path only"):
        guard.require("purge", env=env)


def test_case_10b_sqlite_is_readable_and_seedable_with_the_keys():
    env = _allowed(dsn="sqlite:///scratch.db", target="sqlite:scratch.db",
                   confirm="scratch.db", mode="seed")
    assert guard.resolve(env)["sqlite"] is True
    assert guard.require("seed", env=env)["target"] == "sqlite:scratch.db"


def test_case_11_a_refusal_never_prints_the_password():
    env = _allowed(confirm="amsdp")
    with pytest.raises(guard.TargetRefused) as refused:
        guard.require("purge", env=env)
    message = str(refused.value)
    assert "secret" not in message
    assert "amsdp@192.168.68.108:5433/amsdp_test" in message


def test_an_unknown_operation_is_a_bug_not_a_pass():
    """A misspelt operation name must not fall through to "allowed"."""
    with pytest.raises(KeyError):
        guard.require("purgee", env=_allowed())


# ---------------------------------------------------------------------------
# Protected organisation ids — F-3's tenant half
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("org_id", ["demo-org-001", "scn-001", "SCN-002",
                                    "", None, "   "])
def test_a_protected_organisation_id_is_recognised(org_id):
    assert guard.is_protected_organization(org_id) is True
    with pytest.raises(guard.TargetRefused, match="protected tenant"):
        guard.refuse_protected_organization(org_id)


def test_an_ordinary_organisation_id_is_not_protected():
    assert guard.is_protected_organization("t-purge-abc123") is False
    assert guard.refuse_protected_organization("t-purge-abc123") is None


# ---------------------------------------------------------------------------
# The connection's own answer — D-PICK-2's identity proof
# ---------------------------------------------------------------------------

class _FakeSession:
    """A session that answers one question and records what was asked."""

    def __init__(self, actual=None, error=None):
        self.actual = actual
        self.error = error
        self.statements = []

    def execute(self, statement, *args, **kwargs):
        self.statements.append(str(statement))
        if self.error is not None:
            raise self.error
        return types.SimpleNamespace(scalar_one=lambda: self.actual)


def test_the_identity_proof_asks_the_connection_for_current_database():
    """The answer comes from the server, not from the environment string."""
    session = _FakeSession(actual="amsdp_test")
    assert guard.verify_session_identity(session,
                                         guard.describe(TEST_DSN)) == "amsdp_test"
    assert session.statements == ["select current_database()"]


def test_the_identity_proof_refuses_a_connection_that_reached_another_database():
    """The redirect case: the keys say one name, the server says another."""
    session = _FakeSession(actual="amsdp")
    with pytest.raises(guard.TargetRefused, match="reached 'amsdp'"):
        guard.verify_session_identity(session, guard.describe(TEST_DSN))


def test_the_identity_proof_refuses_when_the_question_cannot_be_asked():
    """An unverifiable target is not a safe target — and no password leaks."""
    session = _FakeSession(error=OSError("could not connect to postgresql://"
                                         "amsdp:secret@192.168.68.108:5433/amsdp_test"))
    with pytest.raises(guard.TargetRefused, match="not a safe target") as refused:
        guard.verify_session_identity(session, guard.describe(TEST_DSN))
    assert "secret" not in str(refused.value)


# ---------------------------------------------------------------------------
# The session hook — F-5, driven directly instead of through a child pytest
# ---------------------------------------------------------------------------

HOOK_HOST = "127.0.0.1:5991"

#: Every pseudo-target this process has handed out.  The fixture asserts against
#: it, so a refactor that dropped the random suffix turns red on the *second* test
#: that uses the fixture instead of waiting for a concurrent run to collide.
_ISSUED_TARGETS = set()


def _unique_hook_target():
    """``(database, target, dsn)`` for a pseudo-target nothing else has used."""
    database = f"amsdp_hook_test_{uuid.uuid4().hex[:12]}"
    return (database,
            f"postgresql://amsdp@{HOOK_HOST}/{database}",
            f"postgresql+psycopg2://amsdp:secret@{HOOK_HOST}/{database}")


def _hooks_module():
    """The already-imported ``backend/conftest.py``, found by its path.

    ``conftest`` is imported by pytest under a name that depends on how the run
    was invoked, so the module object is located by file rather than by name — a
    test that imported ``conftest`` by name would pass in one layout and fail in
    the other without saying anything about the hook.
    """
    expected = Path(__file__).resolve().parents[1] / "conftest.py"
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if path and Path(path).resolve() == expected:
            return module
    raise AssertionError(f"{expected} was not imported by this session")


@pytest.fixture
def hook_target():
    """A pseudo-target no other test — and no other pytest process — can name.

    Report §8.7: every lock test in this module used one fixed pseudo-target, so
    its lock file was a *shared* file.  Two pytest processes running this module
    at once (``-n``, two terminals, a CI matrix) therefore fought over the same
    ``%TEMP%/amsdp-test-run-<digest>.lock``: one process held it while the other
    asserted it did not exist, and the failure said nothing about the guard.  The
    lock path is derived from a hash of the target, so a per-test database name
    removes the shared resource instead of serialising the suite — the tests keep
    their meaning and stop depending on what else is running.

    The teardown removes that target's lock file, so a test that leaves one
    behind cannot become the next test's ``FileExistsError`` either.
    """
    module = _hooks_module()
    database, target, dsn = _unique_hook_target()
    assert database not in _ISSUED_TARGETS, (
        "the isolation fixture handed out a duplicate pseudo-target — the lock "
        "file would be shared again and this module would be unsafe beside a "
        "second pytest process")
    _ISSUED_TARGETS.add(database)
    try:
        yield types.SimpleNamespace(target=target, dsn=dsn, database=database)
    finally:
        module._release_lock()
        try:
            os.remove(module._lock_path(target))
        except OSError:
            pass


def _configure(monkeypatch, hook_target, *, mode="destructive"):
    """Point the session at *hook_target* with all three keys agreeing."""
    monkeypatch.setenv("AMSDP_DATABASE_URL", hook_target.dsn)
    monkeypatch.setenv(guard.ENV_MODE, mode)
    monkeypatch.setenv(guard.ENV_TARGET, hook_target.target)
    monkeypatch.setenv(guard.ENV_CONFIRM, hook_target.database)
    monkeypatch.delenv("AMSDP_ENV", raising=False)


@pytest.fixture
def hooks():
    """The hook module, with the session's run lock released whatever the test does.

    Tests in this module write lock files by hand (a dead holder, a live one, an
    old one inside the TTL), so the fixture also releases the lock the hook itself
    took — otherwise one test's leftover file becomes the next test's
    ``FileExistsError``.  Removing the *file* is ``hook_target``'s job, because
    only that fixture knows which target the test used.
    """
    module = _hooks_module()
    try:
        yield module
    finally:
        module._release_lock()


class _Item:
    """The two attributes ``pytest_collection_finish`` reads from a test item."""

    def __init__(self, module, markers=()):
        self.module = module
        self._markers = frozenset(markers)

    def get_closest_marker(self, name):
        return True if name in self._markers else None


def _module(name, **attributes):
    module = types.ModuleType(name)
    for key, value in attributes.items():
        setattr(module, key, value)
    return module


def _session(items, *, collectonly=False):
    option = types.SimpleNamespace(collectonly=collectonly)
    return types.SimpleNamespace(items=list(items),
                                 config=types.SimpleNamespace(option=option))


def _purge_module(name="fake_purging_module"):
    return _module(name, purge_org=lambda org_id: None)


def _support_module():
    """``import amsdp_test_support as support`` — the second import style."""
    return _module("fake_support", purge_org=lambda org_id: None)


def test_a_module_holding_purge_org_is_classed_destructive(hooks):
    direct = _module("direct", purge_org=lambda org_id: None)
    through = _module("through", support=_support_module())
    plain = _module("plain", helper=lambda: None)

    assert hooks._holds_purge(direct) is True
    assert hooks._holds_purge(through) is True
    assert hooks._holds_purge(plain) is False
    assert hooks._session_classes([_Item(direct)]) == {"destructive"}
    assert hooks._session_classes([_Item(through)]) == {"destructive"}
    assert hooks._session_classes([_Item(plain)]) == set()


def test_the_declared_markers_are_classed_by_the_hook(hooks):
    item = _Item(_module("declared"), markers=("seed",))
    assert hooks._session_classes([item]) == {"seed"}
    schema = _Item(_module("declaring_schema"), markers=("schema",))
    assert hooks._session_classes([schema]) == {"schema"}


def test_every_safety_marker_is_registered_in_pytest_ini(pytestconfig, hooks):
    """F-6: the markers are declared, so a typo cannot silently exempt a module."""
    declared = set()
    for entry in pytestconfig.getini("markers"):
        declared.add(entry.split(":", 1)[0].strip())
    assert set(hooks.MARKER_MODES) <= declared, (
        "every marker the session hook relies on must be registered in "
        f"backend/pytest.ini; registered: {sorted(declared)}")
    assert hooks.MARKER_MODES == {"destructive": "destructive",
                                  "schema": "migrate", "seed": "seed"}, (
        "the marker → mode mapping is the contract in plan §5.1")


def test_a_destructive_selection_without_the_keys_is_refused(hooks, monkeypatch,
                                                            hook_target):
    for name in (guard.ENV_MODE, guard.ENV_TARGET, guard.ENV_CONFIRM, "AMSDP_ENV"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AMSDP_DATABASE_URL", hook_target.dsn)

    with pytest.raises(pytest.UsageError, match="AMSDP_TEST_MODE=destructive"):
        hooks.pytest_collection_finish(_session([_Item(_purge_module())]))


def test_a_destructive_selection_in_the_wrong_mode_is_refused(hooks, monkeypatch,
                                                             hook_target):
    _configure(monkeypatch, hook_target, mode="safe")

    with pytest.raises(pytest.UsageError, match="got 'safe'"):
        hooks.pytest_collection_finish(_session([_Item(_purge_module())]))


def test_a_session_aimed_at_the_development_database_is_refused(hooks, monkeypatch):
    """D-PICK-2: fixture INSERTs were never keyed, so the whole session is refused.

    No mode, no keys, no ``purge_org`` — a plain read-and-write module is enough,
    because ``ensure_org`` and friends insert as soon as a test runs.  This is the
    case that would have caught the stray test-created branch in ``amsdp``.
    """
    for name in (guard.ENV_MODE, guard.ENV_TARGET, guard.ENV_CONFIRM, "AMSDP_ENV"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AMSDP_DATABASE_URL",
                       "postgresql+psycopg2://amsdp:secret@192.168.68.108:5433/amsdp")

    with pytest.raises(pytest.UsageError, match="no test may use"):
        hooks.pytest_collection_finish(_session([_Item(_module("reader"))]))


def test_a_reserved_database_is_refused_before_the_mode_is_even_consulted(
        hooks, monkeypatch):
    """The refusal cannot be bought back with a correct AMSDP_TEST_MODE."""
    monkeypatch.setenv("AMSDP_DATABASE_URL",
                       "postgresql+psycopg2://amsdp:secret@192.168.68.108:5433/amsdp_demo")
    monkeypatch.setenv(guard.ENV_MODE, "destructive")
    monkeypatch.setenv(guard.ENV_TARGET, "postgresql://amsdp@192.168.68.108:5433/amsdp_demo")
    monkeypatch.setenv(guard.ENV_CONFIRM, "amsdp_demo")
    monkeypatch.delenv("AMSDP_ENV", raising=False)

    with pytest.raises(pytest.UsageError, match="amsdp_demo"):
        hooks.pytest_collection_finish(_session([_Item(_purge_module())]))


def test_a_mismatched_selection_is_refused_rather_than_guessed(hooks, monkeypatch,
                                                              hook_target):
    _configure(monkeypatch, hook_target)

    with pytest.raises(pytest.UsageError, match="mixes test-safety classes"):
        hooks.pytest_collection_finish(_session([
            _Item(_purge_module()), _Item(_module("seeder"), markers=("seed",))]))


def test_a_matching_session_takes_and_then_releases_the_run_lock(hooks, monkeypatch,
                                                                hook_target):
    _configure(monkeypatch, hook_target)
    path = hooks._lock_path(hook_target.target)
    assert not os.path.exists(path)

    hooks.pytest_collection_finish(_session([_Item(_purge_module())]))
    assert os.path.exists(path), "a destructive session must hold the run lock"
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    assert payload["target"] == hook_target.target
    assert payload["mode"] == "destructive"
    assert "secret" not in json.dumps(payload)

    hooks.pytest_sessionfinish(None, 0)
    assert not os.path.exists(path), "the lock must not outlive the session"


def test_a_second_destructive_session_cannot_take_the_same_target(hooks, monkeypatch,
                                                                 hook_target):
    _configure(monkeypatch, hook_target)
    hooks.pytest_collection_finish(_session([_Item(_purge_module())]))

    with pytest.raises(pytest.UsageError, match="already using this target"):
        hooks.pytest_collection_finish(_session([_Item(_purge_module())]))


def test_a_read_only_session_is_refused_while_a_destructive_one_runs(hooks,
                                                                    monkeypatch,
                                                                    hook_target):
    _configure(monkeypatch, hook_target)
    hooks.pytest_collection_finish(_session([_Item(_purge_module())]))

    monkeypatch.setenv(guard.ENV_MODE, "safe")
    with pytest.raises(pytest.UsageError, match="being purged"):
        hooks.pytest_collection_finish(_session([_Item(_module("reader"))]))


def test_a_stale_run_lock_is_reclaimed(hooks, monkeypatch, hook_target):
    _configure(monkeypatch, hook_target)

    path = hooks._lock_path(hook_target.target)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"pid": 1, "target": hook_target.target}, handle)
    dead = time.time() - (hooks.LOCK_TTL_SECONDS + 60)
    os.utime(path, (dead, dead))

    hooks.pytest_collection_finish(_session([_Item(_purge_module())]))
    assert os.path.exists(path)


def test_a_lock_left_by_a_dead_process_is_reclaimed_immediately(hooks, monkeypatch,
                                                               hook_target):
    """A killed run must not block the next one for the whole TTL."""
    _configure(monkeypatch, hook_target)

    path = hooks._lock_path(hook_target.target)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"pid": 999999, "host": socket.gethostname(),
                   "target": hook_target.target, "mode": "destructive"}, handle)

    assert hooks._pid_alive(999999) is False
    assert hooks._pid_alive(os.getpid()) is True
    hooks.pytest_collection_finish(_session([_Item(_purge_module())]))
    with open(path, encoding="utf-8") as handle:
        assert json.load(handle)["pid"] == os.getpid()


def test_a_lock_held_by_a_live_process_is_not_stolen(hooks, monkeypatch,
                                                    hook_target):
    """The reclaim path must never take a lock from a run that is still going."""
    _configure(monkeypatch, hook_target)

    path = hooks._lock_path(hook_target.target)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"pid": os.getpid(), "host": socket.gethostname(),
                   "target": hook_target.target, "mode": "destructive"}, handle)

    with pytest.raises(pytest.UsageError, match="already using this target"):
        hooks.pytest_collection_finish(_session([_Item(_purge_module())]))


def test_a_lock_from_another_machine_is_only_reclaimed_by_age(hooks):
    """Liveness cannot be judged across hosts, so only the TTL applies."""
    live_elsewhere = {"pid": 1, "host": "some-other-pc"}
    assert hooks._lock_is_abandoned(live_elsewhere, 60) is False
    assert hooks._lock_is_abandoned(live_elsewhere, hooks.LOCK_TTL_SECONDS + 1) is True
    assert hooks._lock_is_abandoned({"pid": 999999, "host": socket.gethostname()},
                                    60) is True


def test_a_collection_only_run_needs_no_keys(hooks, monkeypatch, hook_target):
    """``--collect-only`` executes nothing, so it must stay usable without a DB."""
    for name in (guard.ENV_MODE, guard.ENV_TARGET, guard.ENV_CONFIRM):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AMSDP_DATABASE_URL", hook_target.dsn)

    hooks.pytest_collection_finish(
        _session([_Item(_purge_module())], collectonly=True))
    assert not os.path.exists(hooks._lock_path(hook_target.target))


def test_two_targets_never_share_a_lock_file(hooks, hook_target):
    """Report §8.7's actual fault: the lock file is per *target*, not per suite.

    The path is a hash of the target, so two runs against different databases
    must never collide — which is what makes a per-test pseudo-target sufficient
    isolation.  If this ever fails, the digest has stopped distinguishing
    targets and every other test in this module is unsafe beside a second run.
    """
    other = hook_target.target.replace(hook_target.database,
                                       hook_target.database + "_other")
    assert hooks._lock_path(hook_target.target) != hooks._lock_path(other)


def test_the_isolation_helper_is_random_and_correctly_shaped():
    """200 calls, 200 distinct targets — a constant would fail here.

    The fixture keeps its own assertion (``_ISSUED_TARGETS``); this proves the
    generator it uses cannot repeat, which is the property that makes the lock
    file private to one test in one process.
    """
    drawn = {_unique_hook_target() for _ in range(200)}
    assert len(drawn) == 200
    for database, target, dsn in drawn:
        assert database.startswith("amsdp_hook_test_")
        assert len(database) == len("amsdp_hook_test_") + 12
        assert target == f"postgresql://amsdp@{HOOK_HOST}/{database}"
        assert dsn.endswith("/" + database)
        assert "secret" in dsn          # a credential the refusal must never print
