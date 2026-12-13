"""PO decision POB-29 — organization creation is platform-level only (WPA-1 F-1).

What this module pins
---------------------
The owner decision of 2026-12-11 is narrow and absolute: *"An Organization
Admin must NOT be allowed to create another organization. Organization creation
is a platform-level responsibility."*  WPA-1 §F.1 found that
``POST /api/v1/orgs`` was gated on ``org.create``, a capability the
``org_admin`` role held (``common/permissions.py``), so a tenant administrator
could provision tenants.  Two things changed and both are asserted here:

1. the matrix — ``org.create`` is no longer a grant of ``org_admin``;
2. the route — ``organization.main.create_org`` now decides on the
   **platform capability** ``platform.admin``, not on ``org.create``.

Why it needs no database
------------------------
These are authorization *decisions*: the role matrix answers a question, and the
FastAPI dependency the route declares answers the same question for an
authenticated principal.  Both are plain Python, so this module exercises the
exact dependency object the mounted route carries — not a copy of it — by
reading the endpoint's own signature.  A refusal happens before the handler
body, so no session is opened and no row is written.

What this module does **not** prove
-----------------------------------
The 201 path for a platform administrator still needs PostgreSQL (the handler
inserts an organization and an audit row).  That assertion lives in
``organization/tests/test_organization.py`` and is **blocked by GATE-TESTDB**;
it is not duplicated here and is not claimed as passing.  Nor does this module
prove that ``install_denial_audit`` records the refusal — that middleware needs
the same database and is covered by ``tests/test_denial_audit.py``.
"""

import inspect

import pytest
from fastapi import HTTPException, params

from common.auth import AuthContext
from common.permissions import (DELEGABLE_CAPABILITIES, PERMISSIONS,
                                check)
from organization import main as organization_main

#: The capability the creation route must decide on (``common/auth.PLATFORM_ADMIN``).
PLATFORM = "platform.admin"

#: Roles that are *tenants*, not the platform.  Every one of them must be refused.
TENANT_ROLES = ("org_admin", "branch_admin", "receptionist", "doctor", "assistant")


def principal(role, grants=()):
    """An authenticated principal for *role*, as ``common.auth`` would build one."""
    return AuthContext(
        user_id=f"pob29-{role}",
        organization_id="pob29-org",
        branch_id="pob29-branch",
        role=role,
        username=f"pob29_{role}",
        locale="en",
        status="active",
        token_payload={"sub": f"pob29-{role}", "org": "pob29-org",
                       "role": role, "branch": "pob29-branch"},
        doctor_id=None,
        assigned_doctor_ids=[],
        capability_grants=list(grants),
    )


def route_dependency():
    """The dependency object the mounted ``create_org`` route actually carries.

    Read from the endpoint's signature rather than re-created, so a change to the
    route's ``Depends(...)`` is caught here instead of being silently untested.
    """
    defaults = {
        name: parameter.default
        for name, parameter in
        inspect.signature(organization_main.create_org).parameters.items()
    }
    dependency = defaults["auth"]
    assert isinstance(dependency, params.Depends), (
        "create_org no longer declares a Depends() for auth: " + repr(dependency))
    return dependency.dependency


# ---------------------------------------------------------------------------
# The route is the one mounted, and it refuses every tenant role
# ---------------------------------------------------------------------------

def test_the_creation_route_is_mounted_from_the_endpoint_under_test():
    routes = [r for r in organization_main.app.routes
              if getattr(r, "path", "") == "/api/v1/orgs"
              and "POST" in getattr(r, "methods", set())]
    assert len(routes) == 1, f"expected one POST /api/v1/orgs, found {len(routes)}"
    assert routes[0].endpoint is organization_main.create_org


@pytest.mark.parametrize("role", TENANT_ROLES)
def test_a_tenant_role_never_reaches_organization_creation(role):
    """POB-29: the endpoint refuses every tenant role — ``org_admin`` first."""
    with pytest.raises(HTTPException) as refusal:
        route_dependency()(auth=principal(role))
    assert refusal.value.status_code == 403


def test_the_platform_administrator_still_reaches_organization_creation():
    """The decision preserves authorized platform-level creation."""
    auth = principal("super_admin")
    assert route_dependency()(auth=auth) is auth


# ---------------------------------------------------------------------------
# The matrix backs the route up: org_admin no longer holds org.create
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("role", TENANT_ROLES)
def test_no_tenant_role_holds_the_platform_capability(role):
    assert check(PLATFORM, role) is False
    assert check("org.create", role) is False


def test_the_platform_administrator_keeps_both_creation_capabilities():
    assert check(PLATFORM, "super_admin") is True
    assert check("org.create", "super_admin") is True


def test_the_decision_removed_exactly_that_one_grant():
    """``org.create`` is gone from ``org_admin``; nothing else there moved.

    The rest of the list is asserted because the decision was narrow: an
    Organization Admin still administers its own tenant.
    """
    held = set(PERMISSIONS["org_admin"])
    assert "org.create" not in held
    assert {"org.read", "org.manage", "branch.manage", "facility.manage",
            "staff.manage", "audit.read"} <= held


# ---------------------------------------------------------------------------
# No grant, and no list edit, can put the capability back
# ---------------------------------------------------------------------------

def test_a_staff_grant_cannot_restore_tenant_creation():
    """An explicit grant may only widen within the closed delegable list."""
    every_delegable = [{"capability": capability}
                       for capability in DELEGABLE_CAPABILITIES]
    with pytest.raises(HTTPException) as refusal:
        route_dependency()(auth=principal("org_admin", grants=every_delegable))
    assert refusal.value.status_code == 403


def test_a_stale_org_create_grant_does_not_open_the_route():
    """A row naming ``org.create`` is useless: the route asks for the platform
    capability, which no grant can supply.
    """
    stale = [{"capability": "org.create"}]
    with pytest.raises(HTTPException) as refusal:
        route_dependency()(auth=principal("org_admin", grants=stale))
    assert refusal.value.status_code == 403


def test_neither_capability_is_delegable():
    assert "org.create" not in DELEGABLE_CAPABILITIES
    assert PLATFORM not in DELEGABLE_CAPABILITIES


def test_the_route_is_not_gated_on_org_create_alone(monkeypatch):
    """Guards against a silent regression to the pre-POB-29 gate.

    Today's denials cannot tell the two gates apart, because ``org_admin`` holds
    neither capability any more.  A hypothetical role that holds *only*
    ``org.create`` can: the old gate would have admitted it, the platform gate
    must refuse it.  The probe role exists only inside this test.
    """
    monkeypatch.setitem(PERMISSIONS, "pob29_probe", ["org.create"])
    assert check("org.create", "pob29_probe") is True
    assert check(PLATFORM, "pob29_probe") is False
    with pytest.raises(HTTPException) as refusal:
        route_dependency()(auth=principal("pob29_probe"))
    assert refusal.value.status_code == 403
