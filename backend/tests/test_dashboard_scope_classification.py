"""WPA-1 `F-2.2` — the dashboard aggregates are decided by **scope**, not capability.

The finding and the decision
----------------------------
``WPA-1`` rows 135 (``GET /api/v1/dashboard/today``) and 136
(``GET /api/v1/dashboard/period``) depended on ``get_current_user`` and enforced
scope rather than a capability, and the reasoning lived in a docstring plus BR
§7.4–§7.5.  The inventory recorded both readings and refused to choose for the
owner.  The Product Owner chose (`POB-31`, 2026-12-13): **the rows are
intentionally role-scoped (`S`)** — "every role sees its own scoped dashboard" is
the decision — and **no capability is introduced** for them, because a
``dashboard.read`` granted to all six roles would be a check that can never
refuse anyone.

The classification is recorded as data in
``common.permissions.SCOPE_DECIDED_READS`` rather than only in prose, so it is
reviewable next to `OPEN_BY_DECISION`.

What this module pins
---------------------
* **The classification:** exactly the two `WPA-1` rows are recorded as
  scope-decided, and no ``dashboard.*`` capability exists in the matrix — the
  "do not introduce a new capability" half of the decision.
* **The mechanism, structurally:** each of the two handlers declares
  authentication only, and each applies **both** scope helpers.  A route that
  dropped one would still answer `200` and would answer the wrong question.
* **The behaviour:** the tenant administrator gets the organization-wide view, a
  branch-scoped principal is narrowed to its own branch even when it names none,
  a foreign branch is the non-disclosing 404, and a doctor/assistant with no
  assignment fails closed on **scope** (a 403 whose reason is the scope, not a
  missing capability).

Database safety: uses ``purge_org`` and is therefore classed destructive by
``backend/conftest.py``; it runs only against the dedicated test database
(``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never ``amsdp``
(``.clinerules`` §13.5).
"""

import ast
import pathlib
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (ensure_branch, ensure_org, ensure_user, headers,
                                load_app, purge_org)
from common.permissions import PERMISSIONS, SCOPE_DECIDED_READS, check

ORG = "vs01-dashscope-org"
BRANCH = "vs01-dashscope-branch"
BRANCH_OTHER = "vs01-dashscope-other"
ORG_FOREIGN = "vs01-dashscope-foreign"
BRANCH_FOREIGN = "vs01-dashscope-foreign-branch"

USERS = {
    "sa": "super_admin",
    "oa": "org_admin",
    "ba": "branch_admin",
    "rec": "receptionist",
    "doc": "doctor",
    "ast": "assistant",
}

SOURCE = "appointment/dashboard.py"
#: The router prefix, so a handler's decorator argument ("/today") is read as the
#: path a client actually calls ("/api/v1/dashboard/today").
ROUTER_PREFIX = "/api/v1/dashboard"
TODAY = "/api/v1/dashboard/today"
PERIOD = "/api/v1/dashboard/period"
#: The third GET in the module: capability-gated on ``audit.read``, and the
#: contrast that proves the other two are deliberate rather than accidental.
AUDIT = "/api/v1/dashboard/audit"

BACKEND = pathlib.Path(__file__).resolve().parents[1]

appointment_client = TestClient(load_app("appointment"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(ORG)
    ensure_org(ORG_FOREIGN)
    ensure_branch(BRANCH, ORG)
    ensure_branch(BRANCH_OTHER, ORG)
    ensure_branch(BRANCH_FOREIGN, ORG_FOREIGN)
    for key, role in USERS.items():
        ensure_user(f"vs01_dashscope_{key}", role, ORG,
                    None if role in ("super_admin", "org_admin") else BRANCH)
    yield
    purge_org(ORG)
    purge_org(ORG_FOREIGN)


def _username(key):
    return f"vs01_dashscope_{key}"


def _period_params(**extra):
    today = date.today()
    params = {"from_date": str(today - timedelta(days=7)),
              "to_date": str(today)}
    params.update(extra)
    return params


def _today(key, **params):
    return appointment_client.get(TODAY, headers=headers(_username(key)),
                                  params=params)


def _period(key, **params):
    return appointment_client.get(PERIOD, headers=headers(_username(key)),
                                  params=_period_params(**params))

# ---------------------------------------------------------------------------
# The classification — recorded as data, and no capability invented
# ---------------------------------------------------------------------------

def test_the_recorded_classification_is_exactly_the_two_dashboard_rows():
    assert sorted(SCOPE_DECIDED_READS) == sorted([TODAY, PERIOD])


def test_every_recorded_row_states_its_reason():
    for route, reason in SCOPE_DECIDED_READS.items():
        assert reason.strip(), route
        assert "WPA-1" in reason, (route, reason)


@pytest.mark.parametrize("role", sorted(PERMISSIONS))
def test_no_dashboard_capability_was_invented(role):
    """The second half of `POB-31`: the decision is *not* to add a capability."""
    invented = [name for name in ("dashboard.read", "dashboard.view",
                                  "dashboard.*") if check(name, role)]
    assert invented == [], (role, invented)
    assert not any(p.startswith("dashboard.")
                   for p in PERMISSIONS.get(role, [])), role


# ---------------------------------------------------------------------------
# The mechanism, structurally
# ---------------------------------------------------------------------------

def _get_handlers(source):
    tree = ast.parse((BACKEND / source).read_text(encoding="utf-8"))
    found = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            if not ast.unparse(decorator.func).endswith(".get"):
                continue
            argument = ast.unparse(decorator.args[0]) if decorator.args else ""
            found[ROUTER_PREFIX + argument.strip("'\"")] = node
    return found


def _auth_default(node):
    names = [a.arg for a in node.args.args]
    tail = names[len(names) - len(node.args.defaults):]
    defaults = dict(zip(tail, node.args.defaults))
    return ast.unparse(defaults["auth"]) if "auth" in defaults else None


def test_the_module_has_exactly_three_get_reads_and_two_are_classified():
    """The three reads, pinned — and the contrast that makes the decision legible.

    ``/audit`` in the same module is gated on ``audit.read``, so "this module just
    does not use capabilities" is not the explanation for the other two.
    """
    handlers = _get_handlers(SOURCE)
    assert sorted(handlers) == sorted([TODAY, PERIOD, AUDIT])
    audit_auth = _auth_default(handlers[AUDIT]) or ""
    assert "require_permission(" in audit_auth, audit_auth
    assert "audit.read" in audit_auth, audit_auth


@pytest.mark.parametrize("route", [TODAY, PERIOD])
def test_each_classified_read_declares_authentication_only(route):
    """No capability, deliberately - the classification *is* the absence of one."""
    assert _auth_default(_get_handlers(SOURCE)[route]) == "Depends(get_current_user)"


@pytest.mark.parametrize("route", [TODAY, PERIOD])
def test_each_classified_read_applies_both_scope_helpers(route):
    """Branch scope and doctor scope are separate questions; both are required."""
    body = ast.unparse(_get_handlers(SOURCE)[route])
    assert "_scoped_branch(" in body, f"{route} lost its branch scope"
    assert "_doctor_ids(" in body, f"{route} lost its doctor scope"


# ---------------------------------------------------------------------------
# The behaviour — the organization-wide role sees the organization
# ---------------------------------------------------------------------------

def test_the_tenant_administrator_gets_the_organization_wide_view(seeded):
    r = _today("oa")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["scope"] == "organization"
    assert body["scoped_branch_id"] in (None, "")
    assert body["doctor_scope"] is None


def test_the_period_read_answers_the_tenant_administrator(seeded):
    """``/period`` publishes figures, not a scope label; the decision is that it
    answers every role, and the narrowing is proved by the refusals below."""
    r = _period("oa")
    assert r.status_code == 200, r.text
    assert "total" in r.json()


# ---------------------------------------------------------------------------
# The behaviour — a branch-scoped principal is narrowed, never widened
# ---------------------------------------------------------------------------

def test_a_branch_scoped_receptionist_is_narrowed_when_it_names_no_branch(seeded):
    """The defect the finding described: omitting ``branch_id`` must not widen."""
    r = _today("rec")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["scope"] == "branch"
    assert body["scoped_branch_id"] == BRANCH
    assert body["branch_id"] is None, "the request named no branch; the server chose"


@pytest.mark.parametrize("route", ["today", "period"], ids=["today", "period"])
def test_a_branch_scoped_role_cannot_name_a_sibling_branch(seeded, route):
    """The narrowing is applied on **both** reads.

    A receptionist holds one branch; naming a sibling one is a branch it does not
    hold, so the answer is the non-disclosing 404 rather than figures from a
    branch it should not see.  Data-free: the refusal happens before any row is
    counted.
    """
    if route == "today":
        r = _today("rec", branch_id=BRANCH_OTHER)
    else:
        r = _period("rec", branch_id=BRANCH_OTHER)
    assert r.status_code == 404, (route, r.status_code, r.text)


def test_a_branch_admin_is_narrowed_to_its_own_branch(seeded):
    r = _today("ba")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["scope"] == "branch"
    assert body["scoped_branch_id"] == BRANCH


# ---------------------------------------------------------------------------
# The behaviour — the tenant boundary for a *named* branch
# ---------------------------------------------------------------------------

def test_a_foreign_branch_is_the_non_disclosing_404_on_today(seeded):
    r = _today("oa", branch_id=BRANCH_FOREIGN)
    assert r.status_code == 404, (r.status_code, r.text)


def test_a_foreign_branch_is_the_non_disclosing_404_on_period(seeded):
    r = _period("oa", branch_id=BRANCH_FOREIGN)
    assert r.status_code == 404, (r.status_code, r.text)


def test_a_sibling_branch_of_the_same_org_is_readable_by_its_administrator(seeded):
    """Narrowing by a named branch is a scope, not a capability refusal."""
    r = _today("oa", branch_id=BRANCH_OTHER)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["scope"] == "branch"
    assert body["scoped_branch_id"] == BRANCH_OTHER


# ---------------------------------------------------------------------------
# The behaviour — the clinical roles fail closed on scope (BR 7.4/7.5)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key,role", [("doc", "doctor"), ("ast", "assistant")])
def test_an_unassigned_clinical_role_fails_closed_on_scope(seeded, key, role):
    """The refusal is the *scope* gate, not a capability.

    A ``dashboard.read`` capability would refuse these roles for the wrong
    reason and would refuse nobody else.  The detail text is asserted so the
    difference is visible: this is BR 7.4/7.5 failing closed, which is exactly
    the mechanism `POB-31` confirmed.
    """
    r = _today(key)
    assert r.status_code == 403, (role, r.status_code, r.text)
    assert "doctor scope" in r.json()["detail"], r.text

