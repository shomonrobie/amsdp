"""pytest bootstrap for the AMSDP backend suite.

The suite lives in two places: ``backend/tests/`` (cross-service tests) and each
service's own ``<service>/tests/`` directory.  Both need the backend package root
on ``sys.path`` (``common.*``, the service packages) and the shared helper module
``tests/amsdp_test_support.py``.  Doing it here, once, replaces the per-file
``sys.path.insert`` dance — and it is what lets the rewritten service tests use
the same seeding/auth helpers instead of each re-deriving fixtures.

Nothing here changes application behaviour: no environment variable is set, no
fixture monkeypatches product code, and the database URL still comes from
``AMSDP_DATABASE_URL`` (``common/database.py``) so the suite can be pointed at a
throwaway database.

**Test-safety session hook — F-5, approval A-3.**
``docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`` §5.4
asks for two things this suite could not do: a session that *refuses to start*
when ``AMSDP_TEST_MODE`` does not match what it is about to do, and a **run lock**
so two suites cannot use the same target at once.

*Classification is by operation, not by file* (§5.1).  A collected module is
classed **destructive** when it carries ``@pytest.mark.destructive`` **or** when
it holds ``purge_org`` — imported by name, or reached through the shared helper
module — because that call deletes business rows.  The ``schema`` and ``seed``
markers map to the ``migrate`` and ``seed`` modes the same way.  Requiring a
marker on 31 modules instead would make the rule something a new module can
forget; deriving it from the operation cannot be forgotten.

A mismatched session raises ``pytest.UsageError``: pytest prints ``ERROR: …`` and
exits **4** *before the first test runs*, naming the password-free target and the
missing key.  A refusal is never a skip — a skipped destructive test would read as
a green run (``.clinerules`` §7).

A collection-only run (``--collect-only``) executes no test, so it needs neither
the mode nor the lock; that is what lets ``tests/test_collection_purity.py`` keep
proving that collection touches no database.

**Reserved databases and in-connection identity — D-PICK-2, 2026-12-04.**  The
three keys guarded the *deleting* operations only, so a suite pointed at ``amsdp``
could still insert fixtures there — which is how a stray test-created branch came
to exist in the development database of record.  The hook therefore refuses, for
every selection, the database names in ``common.test_safety.RESERVED_DATABASES``
(``amsdp``, ``amsdp_demo``, ``postgres``, ``template0``, ``template1``).  The
in-connection identity proof D-PICK-2 also asks for lives in
``common.test_safety.verify_session_identity`` and runs at the operation itself
(``amsdp_test_support.purge_org``, ``seed_demo.reset``): on the connection that
issues the deletes, so a guard module stays runnable here with no database.
The session refusal is a ``pytest.UsageError`` (exit 4, nothing executed), and
``--collect-only`` still works without a database.
"""

import json
import os
import socket
import sys
import tempfile
import time
import types
from datetime import datetime, timezone
from hashlib import sha256

import pytest

_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_TESTS_DIR = os.path.join(_BACKEND_DIR, "tests")

for _path in (_BACKEND_DIR, _TESTS_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from common import test_safety as guard                            # noqa: E402

#: Marker → the ``AMSDP_TEST_MODE`` a session containing such a test needs.
MARKER_MODES = {"destructive": "destructive", "schema": "migrate",
                "seed": "seed"}

#: Marker → the change class it performs, for the refusal message only.
MARKER_CLASSES = {"destructive": "C-2", "schema": "C-3", "seed": "C-4"}

#: How long a lock file may look abandoned before it is reclaimed.  A lock left by
#: a *crashed* run on this machine is reclaimed as soon as its process is gone
#: (:func:`_pid_alive`); the TTL is the backstop for the cases that cannot be
#: judged — a lock written by another host, or one whose contents are unreadable.
#: Without a reclaim path a single killed run would block every later run for
#: hours, and the only fix an operator would learn is "delete the file without
#: reading it".
LOCK_TTL_SECONDS = 6 * 60 * 60


def _pid_alive(pid):
    """Whether *pid* names a live process **on this machine**.

    ``os.kill(pid, 0)`` is not usable for this: on Windows, Python routes any signal
    other than Ctrl-C / Ctrl-Break to ``TerminateProcess``, so the usual POSIX
    liveness probe would kill the run it was asked about.  ``OpenProcess`` +
    ``GetExitCodeProcess`` answers the same question without touching the process.
    Unreadable answers are reported as *alive*: a guard that guesses "dead" is a
    guard that can steal another run's lock.
    """
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return True
    if pid <= 0:
        return True
    if os.name != "nt":
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except OSError:
            return True
        return True

    import ctypes                                    # Windows only, kept local
    query_limited_information = 0x1000               # PROCESS_QUERY_LIMITED_INFORMATION
    still_active = 259                               # STILL_ACTIVE
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(query_limited_information, False, pid)
    if not handle:
        return False                                 # no such process
    try:
        code = ctypes.c_ulong()
        if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
            return True
        return code.value == still_active
    finally:
        kernel32.CloseHandle(handle)


def _lock_is_abandoned(payload, age):
    """True when the lock may be reclaimed: its holder is gone, or it is too old."""
    if age is None:
        return True                                  # the file has already gone
    if age > LOCK_TTL_SECONDS:
        return True
    if payload.get("host") != socket.gethostname():
        return False                                 # another machine: TTL only
    return not _pid_alive(payload.get("pid"))

#: The lock this session holds, if any.  Module scope on purpose: the release
#: hook must find exactly the file this session created.
_HELD_LOCK = None


def _holds_purge(module):
    """True when *module* can call ``purge_org`` — the C-2 operation in the suite.

    Both import styles the suite uses are covered: ``from amsdp_test_support
    import purge_org`` (the name is in the module namespace) and ``import
    amsdp_test_support as support`` followed by ``support.purge_org(…)`` (a module
    object in the namespace has the attribute).  Only real modules are inspected,
    so a test double cannot make this answer a false yes.
    """
    namespace = getattr(module, "__dict__", None) or {}
    if "purge_org" in namespace:
        return True
    return any(isinstance(value, types.ModuleType)
               and callable(getattr(value, "purge_org", None))
               for value in namespace.values())


def _session_classes(items):
    """The operation classes this session actually collected (§5.1)."""
    classes, seen = set(), set()
    for item in items:
        for marker in MARKER_MODES:
            if item.get_closest_marker(marker) is not None:
                classes.add(marker)
        module = getattr(item, "module", None)
        if module is None or id(module) in seen:
            continue
        seen.add(id(module))
        if _holds_purge(module):
            classes.add("destructive")
    return classes


def _mode():
    """``AMSDP_TEST_MODE`` as the guard reads it — ``off`` when unset."""
    return str(os.environ.get(guard.ENV_MODE) or "off").strip().lower()


def _resolved_or_none():
    """The described target this session would use, or ``None``.

    The dict — not just the target string — because the reserved-database refusal
    (D-PICK-2) needs the database name as well as the password-free target.
    """
    try:
        return guard.resolve()
    except guard.TargetRefused:                 # unidentifiable target
        return None


def _lock_path(target):
    """One lock file per target, in the system temp directory."""
    digest = sha256(target.encode("utf-8")).hexdigest()[:16]
    return os.path.join(tempfile.gettempdir(), f"amsdp-test-run-{digest}.lock")


def _read_lock(path):
    """``(payload, age_seconds)`` for an existing lock file.

    The two failure modes are kept apart on purpose: an unreadable *mtime* means the
    file is already gone (``age`` is ``None``), while unreadable *contents* still
    have an age — otherwise a corrupt lock file could never be reclaimed and would
    block every later run for ever.
    """
    try:
        age = time.time() - os.path.getmtime(path)
    except OSError:
        return {"raw": "unreadable lock file"}, None
    try:
        with open(path, encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, ValueError):
        return {"raw": "unreadable lock file"}, age
    if not isinstance(payload, dict):
        return {"raw": "unreadable lock file"}, age
    return payload, age


def _describe_lock(path):
    """The lock's contents for an error message — never its path's neighbours."""
    payload, age = _read_lock(path)
    age_text = "age unknown" if age is None else f"{age / 60:.1f} min old"
    return (f"{path} ({age_text}; pid={payload.get('pid')}, "
            f"host={payload.get('host')}, target={payload.get('target')}, "
            f"mode={payload.get('mode')})")


def _acquire_lock(target, mode):
    """Create the run lock for *target*.  Returns the path, or raises."""
    global _HELD_LOCK
    path = _lock_path(target)
    payload = {"pid": os.getpid(), "host": socket.gethostname(),
               "target": target, "mode": mode, "cwd": os.getcwd(),
               "started_at": datetime.now(timezone.utc).isoformat()}
    for attempt in ("create", "reclaim"):
        try:
            with open(path, "x" if attempt == "create" else "w",
                      encoding="utf-8") as handle:
                json.dump(payload, handle)
        except FileExistsError:
            held, age = _read_lock(path)
            if _lock_is_abandoned(held, age):
                continue                         # stale: reclaim it
            raise pytest.UsageError(
                "another AMSDP suite is already using this target; two "
                "destructive runs must never overlap.\n"
                f"  held: {_describe_lock(path)}\n"
                "  Wait for it to finish. If that process is already gone (a "
                "killed run on this machine is reclaimed automatically), delete "
                "the file and re-run.") from None
        _HELD_LOCK = path
        if attempt == "reclaim":
            print(f"pytest: reclaimed an abandoned AMSDP run lock at {path} — "
                  "its holder is gone (or it is older than "
                  f"{LOCK_TTL_SECONDS // 3600}h). A previous run did not release "
                  "it.")
        return path
    raise pytest.UsageError(                    # pragma: no cover - defensive
        f"could not take the AMSDP run lock at {path}")


def _release_lock():
    """Remove the lock this session holds, if it still holds one."""
    global _HELD_LOCK
    path, _HELD_LOCK = _HELD_LOCK, None
    if not path:
        return
    try:
        os.remove(path)
    except OSError:                              # already gone: nothing to do
        pass


def pytest_collection_finish(session):
    """F-5 + D-PICK-2: refuse a mismatched or reserved-target session, take the lock.

    Runs after collection — the first moment the session knows what it actually
    contains — and before the first test executes.

    Order matters.  The reserved-database refusal comes first and applies to
    *every* selection, destructive or not: a session pointed at ``amsdp`` inserts
    fixtures through ``ensure_org`` and friends, and no key guards an insert
    (D-PICK-2).  Then the mode check, then the run lock.  The in-connection
    identity proof is not run here — it belongs to the delete operation itself
    (``common.test_safety.verify_session_identity``), which is the connection that
    actually deletes and which keeps this hook free of a database connection.
    """
    if getattr(session.config.option, "collectonly", False):
        return                                   # no test will run

    classes = _session_classes(session.items)
    required = {MARKER_MODES[name] for name in classes}
    if len(required) > 1:
        raise pytest.UsageError(
            "this selection mixes test-safety classes "
            f"({', '.join(sorted(classes))}) that need different "
            f"{guard.ENV_MODE} values ({', '.join(sorted(required))}). A process "
            "can only be in one mode: run them as separate processes "
            "(`pytest -m destructive` and `pytest -m seed`).")

    resolved = _resolved_or_none()
    target = None if resolved is None else resolved["target"]
    mode = _mode()

    if resolved is not None:
        try:
            guard.refuse_reserved_database(resolved["database"], operation="session")
        except guard.TargetRefused as refused:
            raise pytest.UsageError(
                "this session would write to a database no test may use, so it is "
                f"refused before the first test.\n  {refused}") from None

    if required:
        need = required.pop()
        if mode != need:
            raise pytest.UsageError(
                f"this selection performs a "
                f"{', '.join(MARKER_CLASSES[name] for name in sorted(classes))} "
                f"operation, so {guard.ENV_MODE}={need} is required; got "
                f"{mode!r}.\n"
                f"  target: {target or '<unresolvable — set AMSDP_DATABASE_URL>'}\n"
                f"  set {guard.ENV_MODE}={need}, {guard.ENV_TARGET}=<the target "
                f"above> and {guard.ENV_CONFIRM}=<its database name>; see "
                ".env.example.\n"
                "  Refused rather than skipped: a skipped destructive test would "
                "read as a green run.")
        if resolved is None:
            raise pytest.UsageError(
                "this selection is destructive but its database target cannot be "
                "described, so no run lock can be taken. Set AMSDP_DATABASE_URL.")
        _acquire_lock(target, mode)
        return

    # A non-destructive session does not lock, but it must not run beside a
    # destructive one: it would read a database another suite is purging.  An
    # abandoned lock does not block it — nobody is holding it.
    if target:
        path = _lock_path(target)
        if os.path.exists(path):
            held, age = _read_lock(path)
            if not _lock_is_abandoned(held, age):
                raise pytest.UsageError(
                    "a destructive AMSDP suite is running against this target, so "
                    "this session would read a database that is being purged.\n"
                    f"  held: {_describe_lock(path)}\n"
                    "  Re-run once it has finished.")


def pytest_sessionfinish(session, exitstatus):
    """Always release the lock, whatever the exit status."""
    _release_lock()


def pytest_unconfigure(config):
    """Belt and braces: release on teardown, in case no session was built."""
    _release_lock()
