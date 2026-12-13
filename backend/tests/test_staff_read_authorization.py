"""WPA-1 `F-2.1` — the staff record read, closed to colleagues but not to yourself.

The finding
-----------
`WPA-1` §F.2.1: ``GET /api/v1/staff/users/{user_id}`` depended on
``get_current_user`` — authentication only — while its sibling list route
required ``staff.read``.  Every authenticated role, ``assistant`` included (it
holds no ``staff.*`` capability at all), could read any colleague's ``email`` and
``mobile`` inside its own branch: a directory-PII exposure between colleagues,
not a cross-tenant one.  Tenant and branch scoping in the handler were already
correct, and a foreign organization already answered a non-disclosing ``404`` —
this was a missing capability, not an existence oracle.

Why not a bare ``staff.read`` gate
----------------------------------
`WPA-1` warned that ``staff.read`` alone is not the fix: it would cut off the
caller's **own** record if a profile screen loads it through this route, and
``doctor``, ``assistant`` and ``receptionist`` hold no ``staff.*`` capability, so
it would be a visible regression for three of six roles the moment that screen
exists.  The shape implemented is therefore *self, or* ``staff.read``
(``common.auth.require_self_or_permission``), and the frontend question the
finding left open was answered first: **no page calls this route today** — only
``frontend/pages/staff.js`` calls the staff API, and only its list, capability
and write routes — so the change is closed *and* zero-regression.

What this module pins
---------------------
* **The matrix:** ``staff.read`` is held by the three administrative roles and by
  none of the clinical or front-desk roles, and it is not delegable to one person
  (the self-allowance is the only reach a non-administrator gains).
* **The declaration, structurally:** the single-user read declares
  ``require_self_or_permission("staff.read")`` and the list route keeps
  ``require_permission("staff.read")`` — read from each handler's own signature
  by ``ast``, so a gate on a sibling route cannot satisfy the test, and the
  contrast the finding described cannot silently invert.  The write keeps
  ``staff.manage``.
* **Self:** all six roles read their own record, and the self-allowance is
  derived from the path parameter only — a query string or header naming a
  colleague changes nothing (``.clinerules`` §3).
* **Colleagues:** the three roles without the capability are refused ``403``, and
  the refusal is identical for a colleague who exists and an identifier that does
  not, so the route is not an existence oracle for the roles it excludes.
* **The directory still works for those who administer it:** ``branch_admin``
  reads a colleague in its branch, ``org_admin`` reads across branches, the
  branch confinement and the cross-tenant ``404`` are unchanged.
* **The refusal is recorded:** a ``request.denied`` row appears, and it never
  contains the identifier it was made against.

Database safety: uses ``purge_org`` and is therefore classed destructive by
``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never ``amsdp``
(``.clinerules`` §13.5).
"""

import ast
import pathlib
import re
import time
import uuid

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org, ensure_user,
                                headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION
from common.models import AuditEvent
from common.permissions import DELEGABLE_CAPABILITIES, PERMISSIONS, check

ORG = "vs01-staffread-org"
OTHER_ORG = "vs01-staffread-other-org"
BRANCH = "vs01-staffread-branch"
OTHER_BRANCH = "vs01-staffread-branch-2"

SRC = "identity/routes.py"
SINGLE = "/api/v1/staff/users/{user_id}"
LIST = "/api/v1/staff/users"

#: One account per tenant role.  ``org_admin`` carries no branch, as in
#: production, so the branch-confinement test proves the administrator exemption
#: rather than bypassing it with a lucky claim.
USERS = {
    "sa": ("super_admin", BRANCH),
    "oa": ("org_admin", None),
    "ba": ("branch_admin", BRANCH),
    "rec": ("receptionist", BRANCH),
    "doc": ("doctor", BRANCH),
    "ast": ("assistant", BRANCH),
}

#: The colleagues every read in this module is aimed at.
COLLEAGUE = "vs01_staffread_colleague"
OTHER_BRANCH_COLLEAGUE = "vs01_staffread_other_branch"
FOREIGN = "vs01_staffread_foreign"

#: Roles that may read *somebody else's* record.
DIRECTORY_ROLES = ("super_admin", "org_admin", "branch_admin")
#: Roles that may not — the three the finding exposed, and the three a bare
#: ``staff.read`` gate would have broken.
SELF_ONLY_ROLES = ("receptionist", "doctor", "assistant")

#: role -> the short key ``USERS`` is filed under, so a test can name a role.
ROLE_KEY = {role: key for key, (role, _branch) in USERS.items()}

BACKEND = pathlib.Path(__file__).resolve().parents[1]

#: The two dependency spellings this module distinguishes, quote-agnostically.
#: ``ast.unparse`` normalises string quotes, so equality on a hand-written
#: literal would pin the Python version rather than the decision.
SELF_OR = re.compile(r"require_self_or_permission\(['\"]([^'\"]+)['\"]\)")
PLAIN = re.compile(r"(?<!_or_)require_permission\(['\"]([^'\"]+)['\"]\)")

#: How long a denial row may take to appear, and how often to look.  The row is
#: written by the service-wide middleware **after** the response has been sent
#: (``common/denial_audit.py``), so a read taken in the same instant the client
#: returns can legitimately race the writer.  The read is ordered, because an
#: unordered one is what made ``V1-OPEN-5`` flake.
DENIAL_SETTLE_SECONDS = 2.0
DENIAL_POLL_SECONDS = 0.02

client = TestClient(load_app("identity"))


def _username(key):
    return f"vs01_staffread_{key}"


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BRANCH, ORG)
    ensure_branch(OTHER_BRANCH, ORG)
    ids = {}
    for key, (role, branch) in USERS.items():
        ids[key] = ensure_user(_username(key), role, ORG, branch)
    ids["colleague"] = ensure_user(COLLEAGUE, "receptionist", ORG, BRANCH)
    ids["other_branch"] = ensure_user(OTHER_BRANCH_COLLEAGUE, "receptionist",
                                      ORG, OTHER_BRANCH)
    ids["foreign"] = ensure_user(FOREIGN, "receptionist", OTHER_ORG, None)
    yield ids
    purge_org(ORG)
    purge_org(OTHER_ORG)


# ---------------------------------------------------------------------------
# Denial rows, read back from the table
# ---------------------------------------------------------------------------

def _denials(org_id, target_id=None):
    with db_session() as s:
        query = s.query(AuditEvent).filter(AuditEvent.action == DENIAL_ACTION,
                                           AuditEvent.organization_id == org_id)
        if target_id is not None:
            query = query.filter(AuditEvent.target_id == target_id)
        rows = query.order_by(AuditEvent.timestamp, AuditEvent.id).all()
        return [r.target_id for r in rows]


def _await_denials(org_id, at_least, target_id=None):
    deadline = time.monotonic() + DENIAL_SETTLE_SECONDS
    rows = _denials(org_id, target_id)
    while len(rows) < at_least and time.monotonic() < deadline:
        time.sleep(DENIAL_POLL_SECONDS)
        rows = _denials(org_id, target_id)
    return rows


# ---------------------------------------------------------------------------
# The matrix — who may read the directory, and that it cannot be handed out
# ---------------------------------------------------------------------------

def test_the_directory_capability_is_held_by_the_administrative_roles():
    holders = {role for role in PERMISSIONS if check("staff.read", role)}
    assert holders == set(DIRECTORY_ROLES), holders


@pytest.mark.parametrize("role", SELF_ONLY_ROLES)
def test_a_self_only_role_holds_no_directory_capability(role):
    assert check("staff.read", role) is False


def test_the_capability_cannot_be_delegated_to_one_person():
    """The self-allowance is the only reach a non-administrator gains here."""
    assert "staff.read" not in DELEGABLE_CAPABILITIES


# ---------------------------------------------------------------------------
# The declaration — read from each handler's own signature
# ---------------------------------------------------------------------------

def _auth_dependency(source, method, route):
    """The unparsed dependency expression on the ``auth`` parameter of *route*.

    ``None`` when the handler declares no ``auth`` default (the defect this
    module pins), ``"missing"`` when no such handler exists at all.
    """
    tree = ast.parse((BACKEND / source).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            if not ast.unparse(decorator.func).endswith(f".{method}"):
                continue
            argument = ast.unparse(decorator.args[0]) if decorator.args else ""
            if argument.strip("'\"") != route:
                continue
            names = [a.arg for a in node.args.args]
            tail = names[len(names) - len(node.args.defaults):]
            defaults = dict(zip(tail, node.args.defaults))
            if "auth" in defaults:
                return ast.unparse(defaults["auth"])
            return None
    return "missing"


def test_the_single_user_read_requires_self_or_the_directory_capability():
    declared = _auth_dependency(SRC, "get", SINGLE)
    assert declared not in (None, "missing"), declared
    # Quote style is not the subject: ``ast.unparse`` normalises it, so both
    # forms are matched by pattern rather than by string equality.
    self_or = SELF_OR.search(declared)
    assert self_or and self_or.group(1) == "staff.read", declared
    # The defect itself: authentication alone is not a decision, and a bare gate
    # would be the regression `WPA-1` warned about.
    assert "get_current_user" not in declared, declared
    assert PLAIN.search(declared) is None, declared


def test_the_list_route_keeps_the_directory_capability():
    """The contrast the finding drew must not invert in either direction."""
    declared = _auth_dependency(SRC, "get", LIST)
    plain = PLAIN.search(declared or "")
    assert plain and plain.group(1) == "staff.read", declared
    assert SELF_OR.search(declared) is None, declared


def test_the_write_keeps_its_administrative_capability():
    declared = _auth_dependency(SRC, "patch", SINGLE)
    plain = PLAIN.search(declared or "")
    assert plain and plain.group(1) == "staff.manage", declared


# ---------------------------------------------------------------------------
# Self — every role, derived from the path parameter only
# ---------------------------------------------------------------------------

SELF_CASES = [(key, role, branch) for key, (role, branch) in USERS.items()]


@pytest.mark.parametrize("key,role,branch", SELF_CASES, ids=list(USERS))
def test_every_role_reads_its_own_record(seeded, key, role, branch):
    r = client.get(f"/api/v1/staff/users/{seeded[key]}",
                   headers=headers(_username(key)))
    assert r.status_code == 200, (role, r.status_code, r.text)
    assert r.json()["id"] == seeded[key]
    assert r.json()["role"] == role


def test_the_self_read_ignores_a_query_string_or_header_naming_a_colleague(seeded):
    """The principal is the token's subject; nothing in the request moves it."""
    r = client.get(
        f"/api/v1/staff/users/{seeded['ast']}?user_id={seeded['colleague']}",
        headers={**headers(_username("ast")), "X-Org": OTHER_ORG,
                 "X-Organization-Id": OTHER_ORG})
    assert r.status_code == 200, r.text
    assert r.json()["id"] == seeded["ast"], "a request field answered for the caller"


# ---------------------------------------------------------------------------
# Colleagues — refused, without becoming an existence oracle
# ---------------------------------------------------------------------------

COLLEAGUE_CASES = [(ROLE_KEY[role], role) for role in SELF_ONLY_ROLES]


@pytest.mark.parametrize("key,role", COLLEAGUE_CASES, ids=list(SELF_ONLY_ROLES))
def test_a_role_without_the_capability_cannot_read_a_colleague(seeded, key, role):
    r = client.get(f"/api/v1/staff/users/{seeded['colleague']}",
                   headers=headers(_username(key)))
    assert r.status_code == 403, (role, r.status_code, r.text)
    assert r.json() == {"detail": "insufficient permissions"}, r.text


def test_the_refused_read_does_not_reveal_whether_the_identifier_exists(seeded):
    """The gate answers before the lookup, so both ids get the same refusal."""
    real = client.get(f"/api/v1/staff/users/{seeded['colleague']}",
                      headers=headers(_username("ast")))
    absent = client.get(f"/api/v1/staff/users/{uuid.uuid4()}",
                        headers=headers(_username("ast")))
    assert real.status_code == absent.status_code == 403
    assert real.json() == absent.json(), "a refused caller learned that an id exists"


# ---------------------------------------------------------------------------
# The directory still works for the roles that administer it
# ---------------------------------------------------------------------------

def test_a_branch_administrator_reads_a_colleague_in_its_branch(seeded):
    r = client.get(f"/api/v1/staff/users/{seeded['colleague']}",
                   headers=headers(_username("ba")))
    assert r.status_code == 200, r.text
    assert r.json()["id"] == seeded["colleague"]


def test_an_organization_administrator_reads_across_branches(seeded):
    r = client.get(f"/api/v1/staff/users/{seeded['other_branch']}",
                   headers=headers(_username("oa")))
    assert r.status_code == 200, r.text


def test_the_platform_administrator_reads_a_foreign_tenant_user(seeded):
    r = client.get(f"/api/v1/staff/users/{seeded['foreign']}",
                   headers=headers(_username("sa")))
    assert r.status_code == 200, r.text


# ---------------------------------------------------------------------------
# The scope rules the finding said were already correct — still correct
# ---------------------------------------------------------------------------

def test_a_branch_administrator_is_still_confined_to_its_branch(seeded):
    r = client.get(f"/api/v1/staff/users/{seeded['other_branch']}",
                   headers=headers(_username("ba")))
    assert r.status_code == 404, r.text


def test_another_tenant_is_still_a_non_disclosing_404(seeded):
    foreign = client.get(f"/api/v1/staff/users/{seeded['foreign']}",
                         headers=headers(_username("oa")))
    absent = client.get(f"/api/v1/staff/users/{uuid.uuid4()}",
                        headers=headers(_username("oa")))
    assert foreign.status_code == absent.status_code == 404
    assert foreign.json() == absent.json(), "the id exists somewhere else"


# ---------------------------------------------------------------------------
# The refusal is recorded, and the record carries no identifier
# ---------------------------------------------------------------------------

DENIED_TARGET = "GET /api/v1/staff/users/{redacted}"


def test_the_refusal_is_recorded_as_a_denial(seeded):
    baseline = len(_denials(ORG, DENIED_TARGET))
    r = client.get(f"/api/v1/staff/users/{seeded['colleague']}",
                   headers=headers(_username("doc")))
    assert r.status_code == 403, r.text
    rows = _await_denials(ORG, baseline + 1, DENIED_TARGET)
    assert len(rows) >= baseline + 1, (
        "a refused colleague read left no request.denied row (.clinerules §3)")


def test_the_denial_row_never_records_the_identifier(seeded):
    client.get(f"/api/v1/staff/users/{seeded['colleague']}",
               headers=headers(_username("rec")))
    _await_denials(ORG, 1, DENIED_TARGET)
    offenders = [row for row in _denials(ORG)
                 if seeded["colleague"] in row or COLLEAGUE in row]
    assert offenders == [], "an opaque identifier was written into the audit trail"


# ---------------------------------------------------------------------------
# The sibling list route — the contrast the finding drew, still true
# ---------------------------------------------------------------------------

def test_the_list_route_still_refuses_the_assistant():
    r = client.get(LIST, headers=headers(_username("ast")))
    assert r.status_code == 403, r.text


def test_the_list_route_still_admits_the_organization_administrator(seeded):
    r = client.get(LIST, headers=headers(_username("oa")))
    assert r.status_code == 200, r.text
    listed = {row["id"] for row in r.json()}
    assert seeded["colleague"] in listed, "the directory closed for its own users"
