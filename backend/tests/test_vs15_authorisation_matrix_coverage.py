"""VS-15 — authorisation-matrix coverage measurement over every route in the tree.

Why this module exists
----------------------
`VS-15` acceptance criterion 3 is a *measurement*, not a behaviour test:

> Every in-scope route is covered by the matrix; the uncovered count is **0**.

`WPA-1` produced the inventory by hand-checked static scan (171 definitions,
168 live operations).  That report is the map; this module is the instrument that
re-measures the territory on every run, so a route added without an authorisation
decision cannot hide behind a stale document.

How it reads the tree
---------------------
For every production module under ``backend/`` (``tests/`` directories, ``seed/``
and ``alembic/`` excluded) it parses the AST and collects every route decorator
on an object named ``app``, ``router``, ``branch_router`` or ``platform_router``.
It then reads the **declared gate** from the handler's own signature defaults —
``require_permission("…")``, ``require_any_permission("…", …)`` — or, when the
decision is made in the body, from ``check_granted``; ``get_current_user`` alone
is an authenticated route with no capability.  Reading the signature by ``ast``
(not by grepping the file) means a gate on a *sibling* handler cannot satisfy the
test for a handler that has none.

Module-level string constants are resolved, so ``require_permission(PLATFORM_ADMIN)``
and ``require_permission(PACK_SELECTION_CAPABILITY)`` classify exactly like the
literal they name.  A capability that cannot be resolved is reported as
``UNRESOLVED:<name>`` and fails — an unreadable gate is not a passing gate.

What is asserted
----------------
1. Every route is classified — the unclassified count is **0**.
2. Every declared capability is a name the matrix can grant — either an exact
   entry in ``common.permissions.PERMISSIONS`` or covered by a ``namespace.*``
   wildcard some role holds.  A capability nobody can hold is a route nobody can
   reach (WPA-1's ``DEF`` class, which the inventory found empty).
3. Authenticated routes that declare **no** capability are an enumerated,
   reviewed allow-list (self-service routes that answer about the caller's own
   token, permissions or branches — WPA-1's ``S`` class).  The assertion is set
   equality, so a *new* ungated route fails even though the old ones pass.
4. Public routes are likewise an enumerated allow-list with what protects them.
5. Every platform-plane route (``platform_router`` or a ``platform.*`` gate)
   gates on a ``PLATFORM_CAPABILITIES`` member, never on a tenant capability.

No database, no HTTP server, no import of the application: this module reads
source.  That is deliberate — the coverage claim is about the code that decides,
and it must hold in a session where PostgreSQL is unavailable.
"""

from __future__ import annotations

import ast
import pathlib
import sys
from typing import NamedTuple

import pytest

BACKEND = pathlib.Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:                 # direct run: pytest adds it itself
    sys.path.insert(0, str(BACKEND))

from common.permissions import PERMISSIONS, PLATFORM_CAPABILITIES  # noqa: E402

#: Directories that hold no production routes.
SKIP_DIRS = {"tests", "__pycache__", "alembic", "seed", ".pytest_cache"}

#: The objects a route decorator can hang on (WPA-1 §B.1).
ROUTE_OBJECTS = {"app", "router", "branch_router", "platform_router"}

#: Methods a route decorator can use.
ROUTE_METHODS = {"get", "post", "put", "patch", "delete", "head", "options",
                 "api_route"}

#: Gate kinds, in the order they are decided.
CAPABILITY = "CAPABILITY"      # require_permission(...) on the signature
SELF_OR = "SELF_OR"            # require_self_or_permission(...): self-read, else capability
ANY = "ANY"                    # require_any_permission(...) on the signature
HELPER = "HELPER"              # capability asked by a module-local Depends() helper
IN_BODY = "IN_BODY"            # check_granted(...) inside the handler
PATIENT = "PATIENT"            # patient principal token (common.patient_auth)
AUTH_ONLY = "AUTH_ONLY"        # authenticated, no capability anywhere
TOKEN_SELF = "TOKEN_SELF"      # decodes its own bearer token (token self-check)
PUBLIC = "PUBLIC"              # no authentication at all

#: Every kind a route can be classified into.
GATE_KINDS = (CAPABILITY, SELF_OR, ANY, HELPER, IN_BODY, PATIENT,
              AUTH_ONLY, TOKEN_SELF, PUBLIC)


class Route(NamedTuple):
    module: str            # path relative to backend/, posix separators
    line: int
    method: str
    path: str              # mounted path: router prefix + decorator argument
    gate: str
    capabilities: tuple[str, ...]


def _production_modules(root: pathlib.Path = BACKEND):
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]):
            continue
        yield path, rel.as_posix()


def _string_constants(tree: ast.Module) -> dict[str, str]:
    """Module-level ``NAME = "literal"`` (plain and annotated) assignments."""
    found: dict[str, str] = {}
    for node in tree.body:
        targets, value = [], None
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
            continue
        for target in targets:
            if isinstance(target, ast.Name):
                found[target.id] = value.value
    return found


def _string_collections(tree: ast.Module) -> dict[str, tuple[str, ...]]:
    """Module-level ``NAME = ("a", "b")`` collections of capability names."""
    found: dict[str, tuple[str, ...]] = {}
    for node in tree.body:
        targets, value = [], None
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        if not isinstance(value, (ast.List, ast.Tuple, ast.Set)):
            continue
        items = [item.value for item in value.elts
                 if isinstance(item, ast.Constant) and isinstance(item.value, str)]
        if len(items) != len(value.elts) or not items:
            continue
        for target in targets:
            if isinstance(target, ast.Name):
                found[target.id] = tuple(items)
    return found


def _capabilities_in(source: str, constants: dict[str, str],
                     collections: dict[str, tuple[str, ...]]) -> tuple[str, ...]:
    """Capability names asked for by ``check_granted`` / ``has_capability``.

    A helper may ask the question in a loop (``for cap in ANNOUNCE_CAPABILITIES``);
    the loop source names a module-level collection whose members are then the
    capabilities, so those are returned instead of the loop variable.
    """
    found: list[str] = []
    for call in _called_names(ast.parse(source), {"check_granted", "has_capability"}):
        if not call.args:
            continue
        resolved = _resolve(call.args[0], constants)
        if not resolved.startswith("UNRESOLVED:"):
            found.append(resolved)
            continue
        variable = resolved.split("UNRESOLVED:", 1)[1]
        marker = f"for {variable} in "
        index = source.find(marker)
        if index == -1:
            found.append(resolved)
            continue
        tail = source[index + len(marker):]
        collection = ""
        for character in tail:
            if character.isalnum() or character == "_":
                collection += character
            else:
                break
        members = collections.get(collection)
        found.append(resolved if not members else list(members))
    flat: list[str] = []
    for item in found:
        flat.extend(item if isinstance(item, (list, tuple)) else [item])
    return tuple(dict.fromkeys(flat))


def _router_prefixes(tree: ast.Module) -> dict[str, str]:
    """``router = APIRouter(prefix="…")`` → ``{"router": "…"}``."""
    prefixes: dict[str, str] = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
            continue
        if not ast.unparse(node.value.func).endswith("APIRouter"):
            continue
        prefix = ""
        for keyword in node.value.keywords:
            if (keyword.arg == "prefix"
                    and isinstance(keyword.value, ast.Constant)
                    and isinstance(keyword.value.value, str)):
                prefix = keyword.value.value
        for target in node.targets:
            if isinstance(target, ast.Name):
                prefixes[target.id] = prefix
    return prefixes


def _join(prefix: str, path: str) -> str:
    joined = f"{prefix.rstrip('/')}/{path.lstrip('/')}" if path else prefix
    return joined or "/"


def _called_names(expression: ast.AST, wanted: set[str]) -> list[ast.Call]:
    """Every call whose function name (last dotted part) is in *wanted*."""
    calls = []
    for node in ast.walk(expression):
        if isinstance(node, ast.Call):
            name = ast.unparse(node.func).split(".")[-1]
            if name in wanted:
                calls.append(node)
    return calls


def _resolve(argument: ast.AST, constants: dict[str, str]) -> str:
    if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
        return argument.value
    if isinstance(argument, ast.Name):
        return constants.get(argument.id, f"UNRESOLVED:{argument.id}")
    return f"UNRESOLVED:{ast.unparse(argument)}"


#: Capability-declaring dependency factories and the gate kind each yields.
CAPABILITY_FACTORIES = {
    "require_permission": CAPABILITY,
    "require_self_or_permission": SELF_OR,
    "require_any_permission": ANY,
}

#: Dependencies that establish an authenticated principal without naming a
#: capability (``common/auth.py``, ``common/patient_auth.py``).
AUTH_DEPENDENCIES = {
    "get_current_user", "get_optional_user",
    "require_org_access", "require_branch_access", "require_patient",
}


def _gate_of(handler: ast.AST, constants: dict[str, str],
             helpers: dict[str, ast.AST],
             collections: dict[str, tuple[str, ...]] | None = None):
    """``(gate_kind, capabilities)`` for one handler node."""
    collections = collections or {}
    arguments = getattr(handler, "args", None)
    defaults = list(getattr(arguments, "defaults", []) or [])
    defaults += [value for value in (getattr(arguments, "kw_defaults", []) or [])
                 if value is not None]

    for factory, kind in CAPABILITY_FACTORIES.items():
        for default in defaults:
            for call in _called_names(default, {factory}):
                capabilities = tuple(_resolve(arg, constants) for arg in call.args)
                if capabilities:
                    return kind, capabilities

    # A route can also delegate its gate to a module-local dependency helper
    # (queue display's ``_platform_operator``).  That helper is read, not
    # trusted: it must itself ask the matrix a capability question.
    for default in defaults:
        for depends in _called_names(default, {"Depends"}):
            for argument in depends.args:
                name = ast.unparse(argument).split("(")[0].split(".")[-1]
                if name in helpers:
                    body = ast.unparse(helpers[name])
                    capabilities = _capabilities_in(body, constants, collections)
                    if capabilities:
                        return HELPER, capabilities
                    if "require_patient" in body:
                        return PATIENT, ()
                    if "get_current_user" in body:
                        return AUTH_ONLY, ()
    # Capability decisions made in the body: either ``check_granted`` directly
    # or through a module-local helper the handler calls (``_require_manage``).
    source = ast.unparse(handler)
    body_capabilities = _capabilities_in(source, constants, collections)
    if body_capabilities:
        return IN_BODY, body_capabilities
    for call in _called_names(ast.parse(source), set(helpers)):
        helper_body = ast.unparse(helpers[ast.unparse(call.func).split(".")[-1]])
        capabilities = _capabilities_in(helper_body, constants, collections)
        if capabilities:
            return IN_BODY, capabilities

    for default in defaults:
        names = {ast.unparse(node).split(".")[-1]
                 for node in ast.walk(default) if isinstance(node, ast.Name)}
        names |= {ast.unparse(call.func).split(".")[-1]
                  for call in _called_names(default, AUTH_DEPENDENCIES)}
        if "require_patient" in names:
            return PATIENT, ()
        if names & AUTH_DEPENDENCIES:
            return AUTH_ONLY, ()

    if "get_current_user" in source or "has_capability(" in source:
        return AUTH_ONLY, ()
    if "jwt.decode(" in source:
        return TOKEN_SELF, ()
    return PUBLIC, ()


def scan(root: pathlib.Path = BACKEND) -> list[Route]:
    """Every route in the tree, with the gate its own handler declares."""
    parsed = []
    constants: dict[str, str] = {}
    collections: dict[str, tuple[str, ...]] = {}
    for path, rel in _production_modules(root):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        parsed.append((tree, rel))
        constants.update(_string_constants(tree))
        collections.update(_string_collections(tree))

    routes: list[Route] = []
    for tree, rel in parsed:
        prefixes = _router_prefixes(tree)
        helpers = {node.name: node for node in tree.body
                   if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                if not isinstance(decorator, ast.Call):
                    continue
                if not isinstance(decorator.func, ast.Attribute):
                    continue
                obj = ast.unparse(decorator.func.value)
                method = decorator.func.attr
                if obj not in ROUTE_OBJECTS or method not in ROUTE_METHODS:
                    continue
                argument = ""
                if decorator.args:
                    argument = _resolve(decorator.args[0], constants)
                methods = [method.upper()] if method != "api_route" else ["GET"]
                for keyword in decorator.keywords:
                    if keyword.arg == "path":
                        argument = _resolve(keyword.value, constants)
                    if (keyword.arg == "methods"
                            and isinstance(keyword.value, (ast.List, ast.Tuple))):
                        methods = [str(item.value).upper()
                                   for item in keyword.value.elts
                                   if isinstance(item, ast.Constant)]
                gate, capabilities = _gate_of(node, constants, helpers, collections)
                for verb in methods:
                    routes.append(Route(
                        module=rel,
                        line=decorator.lineno,
                        method=verb,
                        path=_join(prefixes.get(obj, ""), argument),
                        gate=gate,
                        capabilities=capabilities,
                    ))
    return routes


def _matrix_capabilities() -> set[str]:
    names: set[str] = set()
    for capabilities in PERMISSIONS.values():
        names.update(capabilities)
    return names


def _covered_by_matrix(capability: str) -> bool:
    return any(
        capability == held or (held.endswith("*") and capability.startswith(held[:-1]))
        for held in _matrix_capabilities()
    )


def _label(route: Route) -> str:
    return f"{route.module}:{route.line} {route.method} {route.path}"


# ---------------------------------------------------------------------------
# The reviewed allow-lists — set equality, so a new ungated route fails
# ---------------------------------------------------------------------------

#: Authenticated routes that declare **no** capability, and why each is not a
#: deficiency.  Every entry is a route that answers about the caller's own
#: identity, context or permitted branches, or a read the Product Owner's
#: decisions recorded as operational policy rather than tenant data (WPA-1's
#: ``S`` class).  A route missing from this map is a finding, not a test failure
#: to work around.
AUTH_ONLY_ALLOWED = {
    "appointment/dashboard.py GET /api/v1/dashboard/today":
        "any authenticated member; doctor/branch scope resolved in-body",
    "appointment/dashboard.py GET /api/v1/dashboard/period":
        "any authenticated member; doctor/branch scope resolved in-body",
    "appointment/worklist.py GET /api/v1/worklist/patients/{patient_id}/appointments":
        "in-body scope gates (_patient_in_scope, apply_doctor_scope)",
    "identity/main.py POST /api/v1/staff/session/branch":
        "self-service: switches the caller's own session branch",
    "identity/routes.py POST /api/v1/staff/check-permission":
        "answers about the caller's own token and permissions",
    "identity/staff_admin.py GET /api/v1/staff/me/context":
        "the caller's own context",
    "organization/doctor_name_announcement.py GET "
    "/api/v1/orgs/{org_id}/doctor-name-announcement-config":
        "operational policy read (WPA-1 F-5 documented intent)",
    "organization/doctor_name_announcement.py GET "
    "/api/v1/orgs/{org_id}/branches/{branch_id}/doctor-name-announcement-config":
        "operational policy read (WPA-1 F-5 documented intent)",
    "organization/main.py GET /api/v1/me/branches":
        "the caller's own permitted branches",
}

#: Routes that carry and validate their own bearer token.
TOKEN_SELF_ALLOWED = {
    "identity/main.py GET /api/v1/staff/validate":
        "decodes and validates the caller's own token",
}

#: Public routes — no authentication — with what protects each instead.
PUBLIC_ALLOWED = {
    "app/main.py GET /": "service root; names the service only",
    "appointment/tracking.py GET /api/v1/track/{token}":
        "tracking token is the credential; self-describing, per appointment",
    "appointment/tracking.py GET /api/v1/track/{token}/qr":
        "tracking token is the credential; QR points at the same record",
    "common/health.py GET /health":
        "liveness; no tenant data, no database access",
    "common/health.py GET /health/ready":
        "readiness; SELECT 1 only, no tenant data",
    "identity/main.py POST /api/v1/staff/login":
        "credential exchange, rate-limited (common.login_throttle)",
    "identity/staff_admin.py POST /api/v1/staff/invitations/accept":
        "invitation token is the credential",
    "organization/onboarding.py POST /api/v1/onboarding/requests":
        "onboarding request intake; reviewed on the platform plane",
    "patient/self_service.py POST /api/v1/self/login":
        "patient credential exchange, rate-limited",
    "patient/verification.py GET /api/v1/verification/channel":
        "which verification channels an organisation offers; no tenant data",
    "patient/verification.py POST /api/v1/self/verification/challenges":
        "request an OTP challenge; throttled",
    "patient/verification.py POST /api/v1/self/verification/challenges/confirm":
        "confirm an OTP challenge",
    "queuing/display.py GET /api/v1/queue/display/{org_code}/{branch_code}":
        "public waiting-room board by org/branch code; zero patient PII",
    "queuing/display.py POST /api/v1/queue/display/{org_code}/{branch_code}":
        "read-only guard: refuses every state-changing verb",
    "queuing/display.py PUT /api/v1/queue/display/{org_code}/{branch_code}":
        "read-only guard: refuses every state-changing verb",
    "queuing/display.py PATCH /api/v1/queue/display/{org_code}/{branch_code}":
        "read-only guard: refuses every state-changing verb",
    "queuing/display.py DELETE /api/v1/queue/display/{org_code}/{branch_code}":
        "read-only guard: refuses every state-changing verb",
}

#: Routes whose gate is a capability asked by a module-local ``Depends`` helper.
#: The helper is read by the scanner; this map records the reviewed expectation.
HELPER_ALLOWED = {
    "organization/platform_console.py GET /api/v1/platform/organizations":
        "platform.admin",
    "organization/platform_console.py GET /api/v1/platform/health":
        "platform.admin",
    "organization/platform_console.py POST /api/v1/platform/support-grants":
        "platform.admin",
    "organization/platform_console.py GET /api/v1/platform/support-grants":
        "platform.admin",
    "organization/platform_console.py GET "
    "/api/v1/platform/organizations/{org_id}/business-summary":
        "platform.cross_org",
}


# ---------------------------------------------------------------------------
# The measurements
# ---------------------------------------------------------------------------

#: The route count this module was reviewed against.  A change is not forbidden
#: — it is *visible*: add the route, then re-review the allow-lists above before
#: moving this number.  `VS-15` acceptance criterion 3 is the covered count;
#: this constant is what keeps a silent addition from passing unexamined.
REVIEWED_ROUTE_COUNT = 215


def _key(route: Route) -> str:
    return f"{route.module} {route.method} {route.path}"


ROUTES = scan()


def test_the_scanner_finds_the_reviewed_route_set():
    assert len(ROUTES) == REVIEWED_ROUTE_COUNT, (
        f"the tree now holds {len(ROUTES)} routes, reviewed at "
        f"{REVIEWED_ROUTE_COUNT}; re-review the allow-lists and the count")


def test_every_route_is_classified():
    """The uncovered count is 0 — VS-15 criterion 3."""
    unclassified = [_label(route) for route in ROUTES if route.gate not in GATE_KINDS]
    assert unclassified == [], unclassified


def test_every_declared_capability_is_one_the_matrix_can_grant():
    """A capability nobody holds is a route nobody can reach (WPA-1's ``DEF``)."""
    unknown = sorted({(route.capabilities, _label(route))
                      for route in ROUTES
                      for capability in route.capabilities
                      if not _covered_by_matrix(capability)})
    assert unknown == [], unknown


def test_capability_gated_routes_declare_at_least_one_capability():
    for route in ROUTES:
        if route.gate in (CAPABILITY, SELF_OR, ANY):
            assert route.capabilities, _label(route)


def test_authenticated_routes_without_a_capability_are_the_reviewed_allow_list():
    found = {_key(route) for route in ROUTES if route.gate == AUTH_ONLY}
    expected = set(AUTH_ONLY_ALLOWED)
    assert found - expected == set(), f"new ungated authenticated route: {sorted(found - expected)}"
    assert expected - found == set(), f"allow-list entry no longer matches a route: {sorted(expected - found)}"


def test_token_self_check_routes_are_the_reviewed_allow_list():
    assert {_key(r) for r in ROUTES if r.gate == TOKEN_SELF} == set(TOKEN_SELF_ALLOWED)


def test_public_routes_are_the_reviewed_allow_list():
    found = {_key(route) for route in ROUTES if route.gate == PUBLIC}
    expected = set(PUBLIC_ALLOWED)
    assert found - expected == set(), f"new public route: {sorted(found - expected)}"
    assert expected - found == set(), f"allow-list entry no longer matches a route: {sorted(expected - found)}"


def test_helper_gated_routes_ask_the_platform_plane_only():
    """The five platform-console routes: each helper asks ``platform.*``."""
    for route in ROUTES:
        if route.gate != HELPER:
            continue
        assert route.capabilities == (HELPER_ALLOWED[_key(route)],), _label(route)
        assert all(capability in PLATFORM_CAPABILITIES
                   for capability in route.capabilities), _label(route)


def test_platform_plane_routes_always_gate_on_a_platform_capability():
    for route in ROUTES:
        if "/api/v1/platform/" in route.path:
            assert route.gate in (CAPABILITY, SELF_OR, ANY, HELPER), _label(route)
            assert all(capability in PLATFORM_CAPABILITIES
                       for capability in route.capabilities), _label(route)


def test_the_scanner_reads_each_handler_not_the_file(tmp_path):
    """Negative control: a gate on one handler must not cover its sibling."""
    (tmp_path / "demo.py").write_text(
        "from fastapi import APIRouter, Depends\n"
        "from common.auth import require_permission\n"
        "router = APIRouter(prefix='/api/v1/demo')\n"
        "@router.get('/gated')\n"
        "def gated(auth=Depends(require_permission('queue.view'))): ...\n"
        "@router.get('/open')\n"
        "def open_route(auth=Depends(get_current_user)): ...\n",
        encoding="utf-8")
    rows = {row.path: row for row in scan(tmp_path)}
    assert rows["/api/v1/demo/gated"].gate == CAPABILITY
    assert rows["/api/v1/demo/gated"].capabilities == ("queue.view",)
    assert rows["/api/v1/demo/open"].gate == AUTH_ONLY
    assert rows["/api/v1/demo/open"].capabilities == ()


def main() -> None:                                     # pragma: no cover - report CLI
    routes = scan()
    print(f"routes scanned: {len(routes)}")
    by_gate: dict[str, list[Route]] = {}
    for route in routes:
        by_gate.setdefault(route.gate, []).append(route)
    for gate in GATE_KINDS:
        print(f"\n== {gate}: {len(by_gate.get(gate, []))}")
        if gate in (AUTH_ONLY, PUBLIC, IN_BODY, HELPER, TOKEN_SELF):
            for route in by_gate.get(gate, []):
                print("   ", _label(route), list(route.capabilities))
    missing = sorted({cap for route in routes for cap in route.capabilities
                      if not _covered_by_matrix(cap)})
    print("\ncapabilities not granted by the matrix:", missing)


if __name__ == "__main__":                              # pragma: no cover
    main()
