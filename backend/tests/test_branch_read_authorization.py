"""WPA-1 `F-2.4` — the branch directory declares ``branch.read`` (PO decision `POB-30`).

The finding
-----------
``WPA-1`` rows 27 (``GET /api/v1/orgs/{org_id}/branches``) and 28
(``GET /api/v1/branches/{branch_id}``) had no capability at all: any
authenticated principal of the organization could list its branches and read any
branch inside it.  Scoping was already correct (``PO``/``PB``, foreign tenants a
non-disclosing 404), so the defect was the missing declaration, not exposure.

Why the grants ship with the gate
---------------------------------
``branch.read`` existed for exactly these reads and was held by ``super_admin``
and ``branch_admin`` — nobody else.  A gate written without grants would
therefore take branch reads away
from the organization administrator, the receptionist, the doctor and the
assistant — and the branch switcher, the booking form's branch picker and the
worklist all need that list.  That is the `F-2.3` trap in a second namespace, so
`POB-30` decided the two halves as one change: four grants and two gates.

What this module pins
---------------------
* **The matrix:** exactly the six tenant roles hold ``branch.read``; the four
  recipients gain no ``branch.manage``; no platform role holds either
  (``VS-01`` criterion 6 — platform authority is not tenant authority).
* **The declarations, structurally:** each route names ``branch.read`` in its
  own signature (read with ``ast``, so a sibling's declaration cannot satisfy
  it), and both handlers still call ``require_org_access`` — the capability says
  *who may ask*, the scope check says *which tenant's rows may come back*.
* **The behaviour:** all six roles still read both routes, a foreign
  organization and a foreign branch are the non-disclosing 404, ``status=active``
  and its 422 are still server-side, and a platform-only role is refused ``403``
  with the refusal recorded (``.clinerules`` §3).
* **The neighbour is unchanged:** ``GET /api/v1/me/branches`` is *not* one of the
  two rows — it computes the caller's permitted branches from the token and
  stays authentication-only, deliberately.

Database safety: uses ``purge_org`` and is therefore classed destructive by
``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never ``amsdp``
(``.clinerules`` §13.5).
"""

import ast
import pathlib
import time

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION
from common.models import AuditEvent, Branch
from common.permissions import PERMISSIONS, PLATFORM_ROLES, check

ORG = "vs01-brread-org"
BRANCH = "vs01-brread-branch"
BRANCH_RETIRED = "vs01-brread-retired"
ORG_FOREIGN = "vs01-brread-foreign"
BRANCH_FOREIGN = "vs01-brread-foreign-branch"

#: One account per tenant role, plus one platform-only role.  ``platform_support``
#: holds ``platform.cross_org`` and no tenant capability, so a ``200`` would mean
#: the route still decides on nothing.
USERS = {
    "sa": "super_admin",
    "oa": "org_admin",
    "ba": "branch_admin",
    "rec": "receptionist",
    "doc": "doctor",
    "ast": "assistant",
    "psup": "platform_support",
}

TENANT_ROLES = ("super_admin", "org_admin", "branch_admin", "receptionist",
                "doctor", "assistant", "floor_assistant", "doctor_assistant")

SOURCE = "organization/main.py"
LIST_ROUTE = "/api/v1/orgs/{org_id}/branches"
DETAIL_ROUTE = "/api/v1/branches/{branch_id}"

BACKEND = pathlib.Path(__file__).resolve().parents[1]

DENIAL_SETTLE_SECONDS = 2.0
DENIAL_POLL_SECONDS = 0.02

org_client = TestClient(load_app("organization"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(ORG)
    ensure_org(ORG_FOREIGN)
    ensure_branch(BRANCH, ORG)
    ensure_branch(BRANCH_RETIRED, ORG)
    ensure_branch(BRANCH_FOREIGN, ORG_FOREIGN)
    with db_session() as s:
        retired = s.query(Branch).filter(Branch.id == BRANCH_RETIRED).first()
        retired.status = "inactive"
        s.commit()
    for key, role in USERS.items():
        ensure_user(f"vs01_brread_{key}", role, ORG,
                    BRANCH if role not in ("org_admin", "platform_support") else None)
    yield {"branch": BRANCH, "retired": BRANCH_RETIRED, "foreign": BRANCH_FOREIGN}
    purge_org(ORG)
    purge_org(ORG_FOREIGN)


def _username(key):
    return f"vs01_brread_{key}"


def _tenant_keys():
    return [k for k, r in USERS.items() if r in TENANT_ROLES]



# ---------------------------------------------------------------------------
# The matrix
# ---------------------------------------------------------------------------

def test_every_tenant_role_holds_the_branch_read():
    missing = [role for role in TENANT_ROLES if not check("branch.read", role)]
    assert missing == [], f"{missing} would lose a branch read they have today"


def test_the_branch_read_is_held_by_exactly_the_tenant_roles():
    """An unrecorded grant would be an authorization change of its own.

    VS-05 (`POB-06`…`POB-08`, Architecture V1.3.3 §F.3) adds the two distinct
    assisting roles to the tenant set with ``branch.read`` only — the pinned
    list grows by exactly those two and nothing else.
    """
    holders = {role for role in PERMISSIONS if check("branch.read", role)}
    assert holders == set(TENANT_ROLES)


#: The three recipients for whom the grant must be a **read only**.  ``org_admin``
#: is the fourth recipient and is deliberately excluded here: it already held
#: ``branch.manage`` before `POB-30`, and the grant changed nothing about that.
NEWLY_GRANTED_READ_ONLY = ("receptionist", "doctor", "assistant",
                           "floor_assistant", "doctor_assistant")


@pytest.mark.parametrize("role", NEWLY_GRANTED_READ_ONLY)
def test_the_grant_is_a_read_and_brings_no_write(role):
    for capability in ("branch.manage", "branch.create", "branch.retire"):
        assert check(capability, role) is False, (role, capability)


@pytest.mark.parametrize("role", ["super_admin", "org_admin", "branch_admin"])
def test_branch_curation_stays_with_the_administrators(role):
    """`POB-30` added a read; `POB-32` extended the *write* to the branch tier.

    `super_admin` and `org_admin` curate every branch of the organization.
    `branch_admin` curates **its own** and nothing else — the confinement is a
    route check (`require_branch_access`), so it is a different fact from the
    matrix and is proved live in
    `organization/tests/test_vs02_organization_profile_and_facility.py
    ::TestStructuralWriteScope`.  Keeping the grant in *this* parametrised test
    means a later removal is a deliberate decision, not a silent regression.
    """
    assert check("branch.manage", role) is True


def test_the_branch_administrator_holds_the_write_for_its_own_branch_only():
    """`branch_admin` is the role `branch.read` was created for — now the write too.

    PO decision ``POB-32`` (2026-12-13, ``VS-02`` ``VT-OPEN-1``): the matrix
    grants ``branch.manage`` so the role can administer **the branch in its
    token**.  What a role matrix cannot express is *scope*, so the grant is only
    half the decision: the route confines it, and the branch-scoped caller is
    refused branch **creation** (organization-wide).  Both halves are pinned in
    the VS-02 module; this test pins the grant itself.
    """
    assert check("branch.read", "branch_admin") is True
    assert check("branch.manage", "branch_admin") is True


@pytest.mark.parametrize("role", sorted(PLATFORM_ROLES))
def test_a_platform_role_holds_no_tenant_branch_capability(role):
    """VS-01 criterion 6: platform authority is not tenant authority."""
    assert check("branch.read", role) is False
    assert check("branch.manage", role) is False


# ---------------------------------------------------------------------------
# The declarations — read from each handler's own signature
# ---------------------------------------------------------------------------

def _handler(source, method, route):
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
            if argument.strip("'\"") == route:
                return node
    return None


def _declared_capability(source, method, route):
    node = _handler(source, method, route)
    assert node is not None, f"{source} has no {method.upper()} {route}"
    names = [a.arg for a in node.args.args]
    tail = names[len(names) - len(node.args.defaults):]
    defaults = dict(zip(tail, node.args.defaults))
    assert "auth" in defaults, f"{route} has no auth dependency"
    text = ast.unparse(defaults["auth"])
    if "require_permission(" not in text:
        return None
    inner = text.split("require_permission(", 1)[1]
    return inner.split(")", 1)[0].strip().strip("'\"")


@pytest.mark.parametrize("route", [LIST_ROUTE, DETAIL_ROUTE],
                         ids=["list", "detail"])
def test_each_branch_read_declares_the_capability(route):
    assert _declared_capability(SOURCE, "get", route) == "branch.read", (
        f"{route} must declare branch.read (WPA-1 F-2.4 / POB-30)")


@pytest.mark.parametrize("route", [LIST_ROUTE, DETAIL_ROUTE],
                         ids=["list", "detail"])
def test_each_branch_read_keeps_its_tenant_scope_check(route):
    """The gate is not a substitute for the scope check, and must not replace it."""
    body = ast.unparse(_handler(SOURCE, "get", route))
    assert "require_org_access(" in body, (
        f"{route} lost its require_org_access scope check")


def test_the_permitted_branches_read_is_not_one_of_the_two_rows():
    """``GET /me/branches`` computes the caller's set from the token; it stays open."""
    assert _declared_capability(SOURCE, "get", "/api/v1/me/branches") is None


# ---------------------------------------------------------------------------
# The behaviour — every tenant role still reads the directory
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key", _tenant_keys())
def test_every_tenant_role_still_lists_its_own_branches(seeded, key):
    r = org_client.get(f"/api/v1/orgs/{ORG}/branches",
                       headers=headers(_username(key)))
    assert r.status_code == 200, (USERS[key], r.status_code, r.text)
    rows = r.json()
    assert {row["organization_id"] for row in rows} == {ORG}
    assert BRANCH in {row["id"] for row in rows}


@pytest.mark.parametrize("key", _tenant_keys())
def test_every_tenant_role_still_reads_one_branch(seeded, key):
    r = org_client.get(f"/api/v1/branches/{BRANCH}",
                       headers=headers(_username(key)))
    assert r.status_code == 200, (USERS[key], r.status_code, r.text)
    assert r.json()["organization_id"] == ORG


def test_the_permitted_branches_endpoint_still_answers_the_front_desk(seeded):
    r = org_client.get("/api/v1/me/branches", headers=headers(_username("rec")))
    assert r.status_code == 200, r.text
    assert BRANCH in [row["id"] for row in r.json()]


# ---------------------------------------------------------------------------
# The behaviour — scope is unchanged, and still the tenant boundary
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key", ["oa", "ba", "rec", "doc", "ast"])
def test_a_foreign_organization_is_the_non_disclosing_404(seeded, key):
    r = org_client.get(f"/api/v1/orgs/{ORG_FOREIGN}/branches",
                       headers=headers(_username(key)))
    assert r.status_code == 404, (USERS[key], r.status_code, r.text)


@pytest.mark.parametrize("key", ["oa", "ba", "rec"])
def test_another_tenants_branch_is_the_non_disclosing_404(seeded, key):
    r = org_client.get(f"/api/v1/branches/{BRANCH_FOREIGN}",
                       headers=headers(_username(key)))
    assert r.status_code == 404, (USERS[key], r.status_code, r.text)


def test_an_unknown_branch_is_a_404(seeded):
    r = org_client.get("/api/v1/branches/vs01-no-such-branch",
                       headers=headers(_username("rec")))
    assert r.status_code == 404, r.text


def test_an_other_branch_of_the_same_org_is_still_readable(seeded):
    """`branch.read` is organization-scoped, not branch-scoped.

    A receptionist is confined to its token branch for *work*, but the branch
    directory is a catalogue — the same shape ``F-2.4`` described as "any
    authenticated user of the organization can list its branches", now declared.
    """
    r = org_client.get(f"/api/v1/branches/{BRANCH_RETIRED}",
                       headers=headers(_username("rec")))
    assert r.status_code == 200, r.text


# ---------------------------------------------------------------------------
# The behaviour — the D-PICK-1 status filter is still answered by the server
# ---------------------------------------------------------------------------

def test_status_active_excludes_a_retired_branch(seeded):
    r = org_client.get(f"/api/v1/orgs/{ORG}/branches?status=active",
                       headers=headers(_username("rec")))
    assert r.status_code == 200, r.text
    identifiers = {row["id"] for row in r.json()}
    assert BRANCH in identifiers
    assert BRANCH_RETIRED not in identifiers, (
        "a picker asking for active branches must not be handed a retired one")


def test_the_unfiltered_catalogue_still_shows_a_retired_branch(seeded):
    r = org_client.get(f"/api/v1/orgs/{ORG}/branches",
                       headers=headers(_username("oa")))
    assert r.status_code == 200, r.text
    assert BRANCH_RETIRED in {row["id"] for row in r.json()}


def test_an_unknown_status_is_a_422_not_a_silent_widening(seeded):
    r = org_client.get(f"/api/v1/orgs/{ORG}/branches?status=nope",
                       headers=headers(_username("oa")))
    assert r.status_code == 422, (r.status_code, r.text)


# ---------------------------------------------------------------------------
# The behaviour — a platform-only role gains nothing (criterion 6)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("path", [f"/api/v1/orgs/{ORG}/branches",
                                  f"/api/v1/branches/{BRANCH}"],
                         ids=["list", "detail"])
def test_a_platform_only_role_is_refused_both_branch_reads(seeded, path):
    r = org_client.get(path, headers=headers(_username("psup")))
    assert r.status_code == 403, (path, r.status_code, r.text)


def test_the_platform_refusal_is_recorded(seeded):
    target = "GET " + LIST_ROUTE.replace("{org_id}", ORG)
    baseline = len(_denials(ORG, target))
    r = org_client.get(f"/api/v1/orgs/{ORG}/branches",
                       headers=headers(_username("psup")))
    assert r.status_code == 403, r.text
    rows = _await_denials(ORG, baseline + 1, target)
    assert len(rows) >= baseline + 1, (
        "a refused branch read left no request.denied row (.clinerules §3)")


# ---------------------------------------------------------------------------
# The behaviour — the routes still need a token
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("path", [f"/api/v1/orgs/{ORG}/branches",
                                  f"/api/v1/branches/{BRANCH}"],
                         ids=["list", "detail"])
def test_both_branch_reads_still_require_a_token(path):
    assert org_client.get(path).status_code == 401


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
    """Denial rows for *org_id*, waiting (bounded) until there are *at_least*.

    The row is written by the service-wide middleware **after** the response is
    sent, so a read in the same instant can race it; the read is ordered because
    an unordered one is what made ``V1-OPEN-5`` flake.
    """
    deadline = time.monotonic() + DENIAL_SETTLE_SECONDS
    rows = _denials(org_id, target_id)
    while len(rows) < at_least and time.monotonic() < deadline:
        time.sleep(DENIAL_POLL_SECONDS)
        rows = _denials(org_id, target_id)
    return rows


