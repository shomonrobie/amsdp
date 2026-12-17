"""VS-15 — cross-tenant refusal and denial-reconciliation on the real stack.

What this module measures
-------------------------
`VS-15` acceptance criteria 1 and 2, for the tenant and branch gates:

> 1. Isolation: **zero** cross-tenant or cross-branch access succeeds.
> 2. Every attempted foreign access produced a denial audit row — count
>    attempted equals count recorded.

Every attempt here carries a **verified** token (a real staff user of another
organisation or another branch), so the refusal is the authorisation decision
and not a missing identity.  Each attempt must answer **404** — the
non-disclosing status `.clinerules` §3 requires — and each must leave exactly
one ``request.denied`` row, attributed to the *caller's* tenant and never to the
tenant that was probed.  The two successful reads at the end are the positive
controls: without them a broken route that answered 404 to everything would
look like perfect isolation.

Where it runs
-------------
Database-backed.  It runs against the dedicated test database only
(``_tools/amsdp_test_db_env.ps1``; `GATE-TESTDB` passed 2026-12-11) — pointing
it at ``amsdp`` or ``amsdp_demo`` is refused by ``backend/conftest.py`` before
the first test.  It seeds three fixed organisations and purges only those, which
is why the conftest classifies the module as destructive.
"""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from amsdp_test_support import (db_session, ensure_branch, ensure_org,   # noqa: E402
                                ensure_user, headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION                           # noqa: E402
from common.models import AuditEvent                                     # noqa: E402

OWN = "vs15-own-org"
FOREIGN = "vs15-for-org"
BRANCH_OWN = "vs15-own-br"
BRANCH_OTHER = "vs15-oth-br"
BRANCH_FOREIGN = "vs15-for-br"

USERS = {
    "orgadm": ("vs15_orgadm", "org_admin", OWN, None),
    "rec": ("vs15_rec", "receptionist", OWN, BRANCH_OWN),
    "foradm": ("vs15_foradm", "org_admin", FOREIGN, BRANCH_FOREIGN),
}

client = TestClient(load_app("organization"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(OWN)
    ensure_org(FOREIGN)
    ensure_branch(BRANCH_OWN, OWN)
    ensure_branch(BRANCH_OTHER, OWN)
    ensure_branch(BRANCH_FOREIGN, FOREIGN)
    for username, role, org, branch in USERS.values():
        ensure_user(username, role, org, branch)
    yield
    purge_org(OWN)
    purge_org(FOREIGN)


def _denial_count(org_id: str) -> int:
    with db_session() as session:
        return (session.query(AuditEvent)
                .filter(AuditEvent.action == DENIAL_ACTION,
                        AuditEvent.organization_id == org_id)
                .count())


#: (label, method, path, caller key, expected status) — the whole attempt set.
ATTEMPTS = [
    ("foreign organisation read", "GET", "/api/v1/orgs/{foreign}", "orgadm", 404),
    ("foreign organisation branches", "GET",
     "/api/v1/orgs/{foreign}/branches", "orgadm", 404),
    ("foreign branch read", "GET", "/api/v1/branches/{foreign_branch}",
     "orgadm", 404),
    ("foreign organisation write", "PATCH", "/api/v1/orgs/{foreign}",
     "orgadm", 404),
]


def _url(path: str) -> str:
    return (path.replace("{foreign}", FOREIGN)
                .replace("{foreign_branch}", BRANCH_FOREIGN)
                .replace("{other_branch}", BRANCH_OTHER))


def test_every_foreign_attempt_is_refused_with_404_and_recorded_once():
    """Criterion 1 and criterion 2, reconciled on one counter pair.

    ``before`` is read before the first attempt and ``after`` after the last, so
    the assertion is a statement about the **set**: attempted count equals
    recorded count, with no attempt silently swallowed and no attempt recorded
    twice.
    """
    before_own = _denial_count(OWN)
    before_foreign = _denial_count(FOREIGN)

    for label, method, path, caller, expected in ATTEMPTS:
        url = _url(path)
        if method == "GET":
            response = client.get(url, headers=headers(USERS[caller][0]))
        else:
            response = client.patch(url, json={"name": "not yours"},
                                    headers=headers(USERS[caller][0]))
        assert response.status_code == expected, (
            f"{label}: {method} {url} answered {response.status_code}, "
            f"expected {expected}: {response.text[:200]}")

    recorded = _denial_count(OWN) - before_own
    assert recorded == len(ATTEMPTS), (
        f"attempted {len(ATTEMPTS)} foreign accesses, recorded {recorded} "
        "denial rows")
    assert _denial_count(FOREIGN) - before_foreign == 0, (
        "a probed tenant must never receive the caller's denial row")


def test_an_allowed_read_still_works_and_writes_no_denial_row():
    """Positive control — a suite that 404s everything would pass the sweep."""
    before = _denial_count(OWN)
    own = client.get(f"/api/v1/orgs/{OWN}", headers=headers(USERS["orgadm"][0]))
    assert own.status_code == 200, own.text
    branch = client.get(f"/api/v1/branches/{BRANCH_OWN}",
                        headers=headers(USERS["rec"][0]))
    assert branch.status_code == 200, branch.text
    assert _denial_count(OWN) == before, "an allowed read produced a denial row"


def test_a_sibling_branch_in_the_same_organisation_is_readable_by_design():
    """Organisation scope, not branch scope — a documented contract, not a leak.

    ``GET /api/v1/branches/{branch_id}`` is explicitly *"one branch, inside the
    caller's own organization"* (WPA-1 `F-2.4`, Product Owner decision `POB-30`):
    a branch is facility metadata of the tenant, and the confidentiality boundary
    is the organisation.  A branch-scoped receptionist reading a sibling branch
    of its own tenant is therefore allowed, while the same read against another
    tenant's branch is the non-disclosing 404 above.  Pinned here so the
    deliberate behaviour is not later mistaken for a cross-branch finding — and
    so that a change to it is visible.
    """
    response = client.get(f"/api/v1/branches/{BRANCH_OTHER}",
                          headers=headers(USERS["rec"][0]))
    assert response.status_code == 200, response.text
    assert response.json()["organization_id"] == OWN


def test_a_caller_without_the_capability_gets_the_same_403_for_any_id():
    """No existence oracle: a capability refusal must not depend on the id.

    The receptionist holds no ``org.read`` at all, so ``GET /api/v1/orgs/{id}``
    is refused by the capability gate *before* any row is looked up.  The refusal
    for an existing foreign organisation and for an id that does not exist must
    be the same answer (403, same body) — otherwise the endpoint would be an
    oracle telling a caller which tenant ids exist.  A capability refusal is 403;
    the 404 rule in `.clinerules` §3 governs a caller who *holds* the capability
    and names another tenant's record.
    """
    before = _denial_count(OWN)
    foreign = client.get(f"/api/v1/orgs/{FOREIGN}",
                         headers=headers(USERS["rec"][0]))
    missing = client.get("/api/v1/orgs/vs15-no-such-org",
                         headers=headers(USERS["rec"][0]))
    assert foreign.status_code == missing.status_code == 403
    assert foreign.json() == missing.json(), "the id must not change the answer"
    assert _denial_count(OWN) - before == 2, "each refusal leaves one denial row"


def test_the_recorded_denials_name_the_caller_and_the_probed_path():
    """The trail must be investigation-grade: who, which shape of endpoint."""
    with db_session() as session:
        rows = (session.query(AuditEvent)
                .filter(AuditEvent.action == DENIAL_ACTION,
                        AuditEvent.organization_id == OWN,
                        AuditEvent.actor_role == "org_admin",
                        AuditEvent.target_id == f"GET /api/v1/orgs/{FOREIGN}")
                .all())
        assert rows, "the foreign organisation read left no denial row"
        for row in rows:
            assert row.reason == "denied status=404"
            assert (row.after or {}).get("status") == 404

