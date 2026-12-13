"""WPA-1 `F-5` — the doctor directory: five declared reads, two documented opens.

The finding
-----------
`WPA-1` §F.5 classified seven routes as `A-DOC`: authenticated, no capability
anywhere, and the absence resting on *documented intent*.  Its argument is the
point of this module — a documentation fallback is not an authorization
decision.  The seven split in two:

* **Five doctor reads** — the directory list, one record, its photograph, its
  specialities and its branch assignments.  They were open on the argument that
  the booking and worklist screens need them, which is not a capability
  decision either.  `VS-01` criterion 1 wants each route to name exactly one
  capability, so they now declare ``doctor.read``.
* **Two announcement-configuration reads** (`WPA-1` rows 46 and 49) — the
  effective policy for a doctor *name*, at organization and at branch scope.
  These are **deliberately** open, and `F-5`'s own recommendation was a written
  record of that rather than a capability.  They are recorded in
  ``common.permissions.OPEN_BY_DECISION`` instead of in a docstring.

Why the grant ships with the gate
---------------------------------
`F-5` said ``doctor.read`` is "satisfied automatically by the three
wildcard-holding roles".  That is true of ``super_admin``, ``org_admin`` and
``branch_admin`` — and false of the other three.  ``doctor`` holds no
``doctor.*`` capability (a doctor does not manage doctors), and
``receptionist``/``assistant`` hold no ``doctor.*`` either while being exactly
the roles that open the booking and worklist screens.  A gate without those
three grants stops the clinic taking bookings and hides a doctor's own profile,
which is the `F-2.3` trap.  The grants are therefore part of the same change,
and this module refuses to let either half drift.

What this module pins
---------------------
* **The matrix:** all six tenant roles hold ``doctor.read``; the two
  non-administrative roles that gained it gain no write; and no platform role
  holds it — a platform-plane grant confers no tenant capability implicitly
  (`VS-01` criterion 6), which is why the five reads close to a platform-only
  role.
* **The declarations, structurally:** each of the five GET handlers names
  ``doctor.read`` in its own signature, and both writes keep ``doctor.manage``.
  Read with ``ast``, so a declaration on a sibling route cannot satisfy it.
* **The behaviour:** every tenant role still reads the directory, the front desk
  reads all five, the assistant's worklist read still works, a platform-only
  role is refused ``403`` on all five with the refusal recorded, and the
  receptionist still cannot *create* a doctor.
* **The two documented opens:** they are exactly the two paths `WPA-1` rows 46
  and 49 name, they still declare authentication only, and they still answer.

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

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_user, headers, load_app,
                                purge_org)
from common.denial_audit import DENIAL_ACTION
from common.models import AuditEvent
from common.permissions import (OPEN_BY_DECISION, PERMISSIONS, PLATFORM_ROLES,
                                check)

ORG = "vs01-docread-org"
BRANCH = "vs01-docread-branch"
DOCTOR = "vs01-docread-doctor"

#: One account per tenant role, plus one platform-only role.  ``platform_support``
#: is the sharpest control: it holds ``platform.cross_org`` and no tenant
#: capability at all, so a ``200`` would mean the route still decides on nothing.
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
                "doctor", "assistant")
#: The two roles the grant exists for beyond the wildcard holders.
NEWLY_GRANTED = ("receptionist", "assistant", "doctor")

#: The five declared reads: (source file, path).
READS = (
    ("doctor/main.py", "/api/v1/doctors"),
    ("doctor/main.py", "/api/v1/doctors/{doctor_id}"),
    ("doctor/profile.py", "/api/v1/doctors/{doctor_id}/photo"),
    ("doctor/profile.py", "/api/v1/doctors/{doctor_id}/specialties"),
    ("doctor/profile.py", "/api/v1/doctors/{doctor_id}/branches"),
)
#: The writes that must keep deciding on their own capability.  ``doctor.*`` is
#: the literal string the routes pass (``WPA-1`` `F-4`), and ``check`` matches it
#: exactly, so only the three wildcard-holding administrative roles pass — a
#: doctor cannot create or edit a doctor, which is the point.
WRITES = (
    ("doctor/main.py", "post", "/api/v1/doctors", "doctor.*"),
    ("doctor/main.py", "patch", "/api/v1/doctors/{doctor_id}", "doctor.*"),
)

ANNOUNCEMENT = "organization/doctor_name_announcement.py"

BACKEND = pathlib.Path(__file__).resolve().parents[1]

DENIAL_SETTLE_SECONDS = 2.0
DENIAL_POLL_SECONDS = 0.02

doctor_client = TestClient(load_app("doctor"))
org_client = TestClient(load_app("organization"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(ORG)
    ensure_branch(BRANCH, ORG)
    ensure_doctor(DOCTOR, ORG, name="Dr. Directory")
    for key, role in USERS.items():
        ensure_user(f"vs01_docread_{key}", role, ORG,
                    BRANCH if role not in ("org_admin", "platform_support") else None)
    yield {"doctor": DOCTOR}
    purge_org(ORG)


def _username(key):
    return f"vs01_docread_{key}"


# ---------------------------------------------------------------------------
# The matrix — all six tenant roles read, nobody gained a write, no platform role
# ---------------------------------------------------------------------------

def test_every_tenant_role_holds_the_directory_read():
    missing = [role for role in TENANT_ROLES if not check("doctor.read", role)]
    assert missing == [], f"{missing} would lose a directory read they have today"


@pytest.mark.parametrize("role", TENANT_ROLES)
def test_no_role_lost_the_read_it_had_as_an_open_route(role):
    """The route was open to every authenticated principal; the matrix now says so."""
    assert check("doctor.read", role) is True


@pytest.mark.parametrize("role", NEWLY_GRANTED)
def test_the_grant_is_a_read_and_brings_no_write(role):
    for capability in ("doctor.manage", "doctor.create", "doctor.verify"):
        assert check(capability, role) is False, (role, capability)


@pytest.mark.parametrize("role", sorted(PLATFORM_ROLES))
def test_a_platform_role_holds_no_tenant_directory_capability(role):
    """VS-01 criterion 6: platform authority is not tenant authority."""
    assert check("doctor.read", role) is False


# ---------------------------------------------------------------------------
# The declarations — read from each handler's own signature
# ---------------------------------------------------------------------------

def _auth_dependency(source, method, route):
    """The unparsed dependency expression on the ``auth`` parameter of *route*."""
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
            return ast.unparse(defaults["auth"]) if "auth" in defaults else None
    return "missing"


def _declared_capability(source, method, route):
    """The capability *route* declares, or ``None`` when it declares none."""
    text = _auth_dependency(source, method, route)
    if not text or text == "missing" or "require_permission(" not in text:
        return None
    inner = text.split("require_permission(", 1)[1]
    return inner.split(")", 1)[0].strip().strip("'\"")


@pytest.mark.parametrize("source,route", READS,
                         ids=[f"{p.split('/')[-1]}:{r.split('/v1/')[-1]}"
                              for p, r in READS])
def test_each_directory_read_declares_the_capability(source, route):
    assert _declared_capability(source, "get", route) == "doctor.read", (
        f"{source} {route} must declare doctor.read (WPA-1 F-5)")


@pytest.mark.parametrize("source,method,route,capability", WRITES,
                         ids=[f"{m}:{r.split('/v1/')[-1]}" for _s, m, r, _c in WRITES])
def test_each_directory_write_keeps_its_own_capability(source, method, route,
                                                       capability):
    assert _declared_capability(source, method, route) == capability


def _open_get_handlers(source):
    """Every GET handler in *source* whose ``auth`` default is authentication only.

    Returns the decorated router names, sorted — so the count *and* which routers
    carry the open read are both pinned.
    """
    tree = ast.parse((BACKEND / source).read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            if not ast.unparse(decorator.func).endswith(".get"):
                continue
            names = [a.arg for a in node.args.args]
            tail = names[len(names) - len(node.args.defaults):]
            defaults = dict(zip(tail, node.args.defaults))
            if "auth" not in defaults:
                continue
            if ast.unparse(defaults["auth"]) == "Depends(get_current_user)":
                found.append(ast.unparse(decorator.func))
    return sorted(found)


def test_the_two_documented_opens_are_exactly_the_two_open_reads():
    """`F-5`'s second half: an open route must be *recorded* as open.

    ``OPEN_BY_DECISION`` names `WPA-1` rows 46 and 49 — the organization-scope and
    branch-scope announcement reads.  This asserts the module has exactly those
    two capability-free GETs, on exactly those two routers, so the declaration and
    the code cannot drift apart in either direction.
    """
    assert sorted(OPEN_BY_DECISION) == sorted(
        ["/api/v1/orgs/{org_id}/doctor-name-announcement-config",
         "/api/v1/orgs/{org_id}/branches/{branch_id}"
         "/doctor-name-announcement-config"])
    assert _open_get_handlers(ANNOUNCEMENT) == ["branch_router.get", "router.get"]


@pytest.mark.parametrize("suffix", ["", "/branches/" + BRANCH])
def test_the_documented_opens_still_answer(seeded, suffix):
    """A decision to stay open is only real if the route is still reachable."""
    r = org_client.get(
        f"/api/v1/orgs/{ORG}{suffix}/doctor-name-announcement-config",
        headers=headers(_username("rec")))
    assert r.status_code == 200, (suffix, r.status_code, r.text)


# ---------------------------------------------------------------------------
# The behaviour — the directory still opens for everyone who needs it
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key", [k for k, r in USERS.items() if r not in PLATFORM_ROLES],
                         ids=[k for k, r in USERS.items() if r not in PLATFORM_ROLES])
def test_the_directory_list_answers_every_tenant_role(seeded, key):
    """Including the two roles the grant exists for, and the doctor itself."""
    role = USERS[key]
    r = doctor_client.get("/api/v1/doctors", headers=headers(_username(key)))
    assert r.status_code == 200, (role, r.status_code, r.text)


@pytest.mark.parametrize("key", ["rec", "oa", "ba"])
def test_the_directory_list_shows_the_doctor_to_the_roles_that_see_the_tenant(
        seeded, key):
    """Scope, not capability: an unassigned doctor or assistant sees only itself."""
    r = doctor_client.get("/api/v1/doctors", headers=headers(_username(key)))
    assert r.status_code == 200, r.text
    assert any(row["id"] == DOCTOR for row in r.json()["items"]), USERS[key]


def test_the_front_desk_reads_all_five_directory_reads(seeded):
    """The booking path: the front desk loads the doctor it is booking into."""
    key = "rec"
    ok = {200, 404}          # 404 is the honest answer for a doctor with no photo
    for path in (f"/api/v1/doctors/{DOCTOR}",
                 f"/api/v1/doctors/{DOCTOR}/photo",
                 f"/api/v1/doctors/{DOCTOR}/specialties",
                 f"/api/v1/doctors/{DOCTOR}/branches"):
        r = doctor_client.get(path, headers=headers(_username(key)))
        assert r.status_code in ok, (path, r.status_code, r.text)


def test_the_assistant_worklist_read_still_works(seeded):
    """An assistant's directory is its assigned doctors; the read is not refused."""
    r = doctor_client.get("/api/v1/doctors", headers=headers(_username("ast")))
    assert r.status_code == 200, r.text
    assert r.json()["items"] == [], (
        "an unassigned assistant must see an empty directory, not a full one")


# ---------------------------------------------------------------------------
# The behaviour — a platform-only role gains nothing (criterion 6)
# ---------------------------------------------------------------------------

PLATFORM_PATHS = ("/api/v1/doctors",
                  "/api/v1/doctors/{id}",
                  "/api/v1/doctors/{id}/photo",
                  "/api/v1/doctors/{id}/specialties",
                  "/api/v1/doctors/{id}/branches")


@pytest.mark.parametrize("path", PLATFORM_PATHS)
def test_a_platform_only_role_is_refused_every_directory_read(seeded, path):
    r = doctor_client.get(path.format(id=DOCTOR),
                          headers=headers(_username("psup")))
    assert r.status_code == 403, (path, r.status_code, r.text)


def test_the_platform_refusal_is_recorded(seeded):
    path = "/api/v1/doctors"
    target = "GET " + path
    baseline = len(_denials(ORG, target))
    r = doctor_client.get(path, headers=headers(_username("psup")))
    assert r.status_code == 403, r.text
    rows = _await_denials(ORG, baseline + 1, target)
    assert len(rows) >= baseline + 1, (
        "a refused directory read left no request.denied row (.clinerules §3)")


# ---------------------------------------------------------------------------
# The behaviour — the grant is a read, and the route still needs a token
# ---------------------------------------------------------------------------

def test_the_receptionist_still_cannot_create_a_doctor(seeded):
    r = doctor_client.post("/api/v1/doctors", headers=headers(_username("rec")),
                           json={"name": "Dr. Nope", "mobile": "01700000456"})
    assert r.status_code == 403, (r.status_code, r.text)


def test_the_directory_still_requires_a_token():
    assert doctor_client.get("/api/v1/doctors").status_code == 401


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
