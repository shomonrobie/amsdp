"""One decision point for every destructive test operation — F-1, approval A-3.

``docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md``
§5 found the pattern behind every guard this project already had: each one lives
*inside the tool that performs the operation*, and the only operation that is
genuinely dangerous — ``amsdp_test_support.purge_org``, called by 31 test
modules — had **no target check at all**.  Under the owner's decision to reuse
``amsdp`` for development *and* integration testing that is the whole risk.

This module is the single place the decision is made, so there is one thing to
review and one thing to test.  Three tool paths call it before they touch a
database:

======================  ===========  =====================================
caller                  operation    what it does without a confirmation
======================  ===========  =====================================
``seed_demo.reset()``   ``reset``    deletes every operational row (C-2)
``purge_org()``         ``purge``    deletes one tenant's rows (C-2)
``synthetic_scenario``  ``seed``     inserts synthetic rows (C-4)
======================  ===========  =====================================

The environment contract (plan §5.3) — all three keys, or the operation is
refused::

    AMSDP_TEST_MODE=destructive|seed|migrate   what may be done in this process
    AMSDP_TEST_TARGET=postgresql://amsdp@192.168.68.108:5433/amsdp_test
                                               where, character for character
    AMSDP_TEST_CONFIRM=amsdp_test              the database name, named twice

Why two location keys and not one: a single ``AMSDP_TEST_MODE=destructive`` says
*what* may be done, never *where*.  ``AMSDP_TEST_CONFIRM`` is redundant with
``AMSDP_TEST_TARGET`` **by design** — an operator who pastes the wrong DSN has to
paste the same wrong name into a second key before anything is deleted.  That is
the decision's "unmistakable", obtained without a second database.

Properties this module guarantees (plan §5.3 — read them before changing it):

* **Fail-closed.**  Unset, unparseable, unknown dialect, missing key, mismatched
  key, a DSN that names no database → :class:`TargetRefused`.  There is no branch
  in which an unset variable means "proceed".
* **No default target authorises anything.**  ``common/database.py`` conveniently
  defaults to ``127.0.0.1:5433/amsdp``; :func:`require` refuses when
  ``AMSDP_TEST_TARGET`` is absent, so that convenience can never be the thing
  that authorises a delete.  The missing key is named in the message.
* **Refusal is an error, never a skip.**  A skipped destructive test would
  silently reduce coverage and read as a green run (``.clinerules`` §7) — the
  callers let :class:`TargetRefused` propagate, and the session hook in
  ``backend/conftest.py`` turns it into a non-zero exit *before* the first test
  runs.
* **No secrets in a message.**  The target is rebuilt from the parsed URL without
  the password (as ``synthetic_scenario.preflight`` already did), so a refusal can
  be pasted into a report.
* **Nothing is relaxed.**  This is an *additional* check.  ``preflight()``'s
  production refusal, loopback rule and name pattern stay, ``reset()`` keeps
  ``AMSDP_ALLOW_DESTRUCTIVE_SEED``, and ``AMSDP_ENV=production`` gains no
  override anywhere (plan §5.5).

Read-only paths do not call :func:`require`: :func:`describe` and :func:`resolve`
describe a DSN — including a ``sqlite:`` scratch DSN — and refuse nothing.
:func:`require` refuses a ``sqlite:`` DSN for the two *delete* operations
(:data:`SQLITE_REFUSED`) and permits it for ``seed``/``migrate``, because an
isolated scratch database is safe to write and its own tests rely on that.

The same split — delete operations versus the rest — governs the protected-database
class (:data:`PROTECTED_REFUSED`): ``amsdp_demo`` can never be purged or reset, and
can still be seeded or migrated, which is what the approved demo build does.
"""

import os

from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from common import database

#: Refused for every *deleting* operation even with every key set
#: (:data:`PROTECTED_REFUSED`) — the demo must never be a test target.  Seeding it
#: or migrating it forward stays possible, because that is how the approved demo
#: build works (``_tools/init_demo_env.sh``); see :data:`PROTECTED_REFUSED`.
PROTECTED_DATABASES = frozenset({"amsdp_demo"})

#: Permitted only when all three keys are present and agree (the decision's own
#: case: ``amsdp`` reused for development *and* integration testing).
GUARDED_DATABASES = frozenset({"amsdp"})

#: The mode each operation class requires.  Indexing this dict is deliberate:
#: a ``KeyError`` here is a programming bug in a caller, never a pass.
REQUIRED_MODE = {"purge": "destructive", "reset": "destructive",
                 "migrate": "migrate", "seed": "seed"}

#: Operations a ``sqlite:`` DSN may never carry.  A scratch SQLite database is
#: isolated by construction, so seeding or migrating it is harmless and the
#: generator's own SQLite tests depend on that; deleting through it is not, because
#: "which file" cannot be confirmed by a name the way a server's database can.
SQLITE_REFUSED = frozenset({"purge", "reset"})

#: Operations the protected-database refusal applies to — the two that **delete**.
#:
#: ``PROTECTED_DATABASES`` exists for one reason: the demo must never be a *test*
#: target, and a test target is a database something purges (``.clinerules`` §13.5,
#: plan §5.5).  It was first written as an unconditional refusal, which read as a
#: stronger rule than the decision it implements and had a consequence nobody
#: wanted: ``seed_demo.py`` is *the* documented way to build the demo database
#: (``_tools/init_demo_env.sh``, ``docker-compose.demo.yml``), so refusing every
#: operation made the approved demo build impossible.  Scoping the refusal to the
#: delete operations keeps the rule's actual content — **no purge and no reset may
#: touch the demo, whatever keys are typed** — while a seed or a migration, which
#: only insert rows or move the schema forward, stays available to the operator who
#: typed all three keys.  Recorded as an owner-review item (register §63.5).
PROTECTED_REFUSED = frozenset({"purge", "reset"})

#: Every value ``AMSDP_TEST_MODE`` may take.  ``off`` is the default.
MODES = ("off", "safe", "destructive", "migrate", "seed")

ENV_MODE = "AMSDP_TEST_MODE"
ENV_TARGET = "AMSDP_TEST_TARGET"
ENV_CONFIRM = "AMSDP_TEST_CONFIRM"

#: Organisation ids a purge must never touch, whatever the target keys say.
#: ``demo-org-001`` is the seeded demo tenant; ``scn-*`` is the synthetic 90-day
#: scenario's own namespace.
PROTECTED_ORGANIZATIONS = frozenset({"demo-org-001"})
PROTECTED_ORGANIZATION_PREFIXES = ("scn-",)


class TargetRefused(RuntimeError):
    """The request was refused.  The message says what is missing or wrong.

    Never caught and turned into a skip — see the module docstring and
    ``.clinerules`` §7.
    """


def guard_level(database_name):
    """``"protected"``, ``"guarded"`` or ``"ordinary"`` for a database name.

    The two name sets are published rather than only enforced so that reports,
    runbooks and tooling can name a database's class from one place.
    """
    name = (database_name or "").strip()
    if name in PROTECTED_DATABASES:
        return "protected"
    if name in GUARDED_DATABASES:
        return "guarded"
    return "ordinary"


def describe(dsn):
    """Describe a DSN without its password.  Raises :class:`TargetRefused`.

    Returns ``{"dialect", "host", "port", "database", "sqlite", "username",
    "target"}`` — the shape ``synthetic_scenario.preflight`` already returns, plus
    the role name, and the *same* ``target`` string for the same DSN so the two
    can never disagree about what "the target" is.

    No connection is made and no environment variable is required: this is pure
    parsing, which is why the guard's own tests need no database.
    """
    try:
        url = make_url(str(dsn))
    except (ArgumentError, ValueError, TypeError) as error:
        raise TargetRefused(
            "refusing an unparseable database URL "
            f"({error.__class__.__name__}): the target cannot be confirmed, so "
            "nothing may be done to it.") from None

    dialect = url.get_backend_name()
    username = url.username or ""

    if dialect == "sqlite":
        name = url.database or ":memory:"
        return {"dialect": "sqlite", "host": "", "port": None, "database": name,
                "sqlite": True, "username": username,
                "target": f"sqlite:{name}"}

    if dialect != "postgresql":
        raise TargetRefused(
            f"refusing an unrecognised dialect {dialect!r}: the test-safety guard "
            "knows PostgreSQL and SQLite scratch databases, and an unknown "
            "dialect cannot be described, so it cannot be confirmed.")

    host = url.host or ""
    name = url.database or ""
    if not name:
        raise TargetRefused(
            "refusing a database URL that names no database: "
            f"{dialect}://{username}@{host}:{url.port or 5432}/<missing>")
    return {"dialect": "postgresql", "host": host, "port": url.port,
            "database": name, "sqlite": False, "username": username,
            "target": f"postgresql://{username}@{host}:{url.port or 5432}/{name}"}


def resolve(env=None):
    """Describe the DSN this process would use — the read-path entry point.

    ``AMSDP_DATABASE_URL`` first (what CI and ``_tools/amsdp_test_db_env.ps1``
    set), then the module-level default ``common.database`` composed from the
    environment.  Raises :class:`TargetRefused` when neither exists — and when the
    variable is *set but empty*, which is a typo, not an instruction to fall back.
    """
    env = os.environ if env is None else env
    if "AMSDP_DATABASE_URL" in env:
        dsn = str(env.get("AMSDP_DATABASE_URL") or "").strip()
        if not dsn:
            raise TargetRefused(
                "AMSDP_DATABASE_URL is set but empty: an empty DSN is a typo, not "
                "an instruction to fall back to the development default. Set it "
                "(see .env.example) and name it in AMSDP_TEST_TARGET.")
    else:
        dsn = getattr(database, "DATABASE_URL", None)
        if not dsn:
            raise TargetRefused(
                "no database target: set AMSDP_DATABASE_URL (see .env.example) and "
                "name it in AMSDP_TEST_TARGET.")
    return describe(dsn)


def require(operation, *, target=None, env=None):
    """Return the confirmed target, or raise :class:`TargetRefused`.

    Never returns on doubt.  *operation* is one of :data:`REQUIRED_MODE`'s keys;
    *target* overrides the DSN (``synthetic_scenario --target``); *env* is an
    injectable mapping so the guard can be tested without mutating the process.

    The checks run cheapest-and-most-fundamental first: production, the mode, the
    target's describability, the protected name (for the deleting operations only —
    :data:`PROTECTED_REFUSED`), then the two confirmations the operator typed.
    """
    need = REQUIRED_MODE[operation]                  # KeyError is a bug, not a pass
    env = os.environ if env is None else env

    if str(env.get("AMSDP_ENV", "")).lower() == "production":
        raise TargetRefused(
            "AMSDP_ENV=production: refused. This guard protects a development or "
            "test database; there is no override for production.")

    mode = str(env.get(ENV_MODE) or "off").strip().lower()
    if mode != need:
        raise TargetRefused(
            f"{operation} needs {ENV_MODE}={need}, got {mode!r}. "
            f"{operation} deletes or writes rows and needs the target "
            f"confirmation ({ENV_TARGET} and {ENV_CONFIRM}) as well as the mode.")

    resolved = describe(target) if target is not None else resolve(env)

    if resolved["sqlite"] and operation in SQLITE_REFUSED:
        raise TargetRefused(
            f"{operation} refused on {resolved['target']}: a SQLite scratch "
            "database cannot be confirmed by name across processes, so it is a "
            "read path only for this operation. Point it at a PostgreSQL test "
            "database.")

    if operation in PROTECTED_REFUSED and guard_level(resolved["database"]) == "protected":
        raise TargetRefused(
            f"{resolved['database']} is a protected database "
            "(PROTECTED_DATABASES): a purge or a reset is refused there even with "
            "every key set. Use a dedicated test database.")

    pinned = env.get(ENV_TARGET)
    if not pinned:
        raise TargetRefused(
            f"{ENV_TARGET} is not set: the target must be named, never derived "
            f"from a convenience default. Resolved target is "
            f"{resolved['target']} — set {ENV_TARGET}={resolved['target']} to "
            f"permit {operation}.")
    if pinned != resolved["target"]:
        raise TargetRefused(
            f"{ENV_TARGET} does not match the resolved DSN: {pinned!r} != "
            f"{resolved['target']!r}. Nothing was done; correct the key or the "
            "DSN so that they name the same database.")

    confirm = env.get(ENV_CONFIRM)
    if not confirm:
        raise TargetRefused(
            f"{ENV_CONFIRM} is not set: name the database you intend to modify "
            f"({resolved['database']!r}), which is the second key on purpose.")
    if confirm != resolved["database"]:
        raise TargetRefused(
            f"{ENV_CONFIRM} names {confirm!r} but the resolved database is "
            f"{resolved['database']!r} on {resolved['target']}. Nothing was done; "
            "name the database you are actually pointing at.")

    return resolved


def is_protected_organization(org_id):
    """True when *org_id* is a demo/synthetic tenant, or is not a usable id.

    An empty id counts as protected: a purge given no tenant would otherwise be a
    delete with no scope, which is the failure mode the helper's own contract
    test forbids.
    """
    name = str(org_id or "").strip()
    if not name:
        return True
    if name in PROTECTED_ORGANIZATIONS:
        return True
    lowered = name.lower()
    return any(lowered.startswith(prefix)
               for prefix in PROTECTED_ORGANIZATION_PREFIXES)


def refuse_protected_organization(org_id, *, operation="purge"):
    """Raise :class:`TargetRefused` when *org_id* is a protected tenant.

    F-3: the target keys confirm *which database*, never *which tenant*.  A test
    that names the demo organisation is a defect, and it must surface as a red
    test rather than as missing demo data discovered during a presentation
    (plan §5.4).
    """
    if not is_protected_organization(org_id):
        return
    raise TargetRefused(
        f"{operation} refused for organisation {org_id!r}: it is a protected "
        "tenant (PROTECTED_ORGANIZATIONS / PROTECTED_ORGANIZATION_PREFIXES). "
        "Tests own their own throwaway organisation ids; the demo and synthetic "
        "scenarios are never a test target.")
