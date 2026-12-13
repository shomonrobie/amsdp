"""WPA-1 `F-2.5` and `F-2.6` — five reads that declared no capability at all.

The finding
-----------
`WPA-1` §F.2.5 recorded three organisation-configuration reads — the doctor
directory mode, the queue-calling policy and the walk-in policy — that required
nothing while all seven of their **writes** required ``org.manage``.  §F.2.6
recorded the same for two queue reads: the live queue and its history.  Both
findings named the fix as a *declaration*, not a grant: every tenant role already
holds ``facility.read`` (the three configuration reads) and ``queue.view`` (the
two queue reads), so declaring the capability changes nobody's reach while making
the boundary explicit and future-proof — a role introduced later without
``facility.read`` would be excluded, which is the point.

What this module pins
---------------------
* **The matrix side:** all six tenant roles hold both capabilities, which is what
  makes the declaration zero-regression.
* **The route side, structurally:** each of the five GET handlers declares the
  capability, read from the handler's own signature by ``ast`` — not by grepping
  the file, so a declaration on a *sibling* route cannot satisfy the test.  A
  handler that went back to ``get_current_user`` fails here.
* **The behaviour:** the least-privileged role that holds the capability still
  reads all five (``assistant`` for the configuration reads, ``receptionist`` for
  the queue reads, whose doctor-scope rules an assistant does not satisfy).
"""

import ast
import datetime
import pathlib

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (ensure_branch, ensure_doctor, ensure_org,
                                ensure_user, headers, load_app, purge_org)
from common.permissions import check

ORG = "q2-readgate-org"
BRANCH = "q2-readgate-branch"
DOCTOR = "q2-readgate-doctor"

USERS = {"ast": ("assistant", BRANCH), "rec": ("receptionist", BRANCH)}

TENANT_ROLES = ("super_admin", "org_admin", "branch_admin", "receptionist",
                "doctor", "assistant")

#: (source file, route path as declared, capability) — one row per gated read.
DECLARATIONS = [
    ("organization/doctor_directory_config.py", "", "facility.read"),
    ("organization/queue_calling_config.py", "", "facility.read"),
    ("organization/walk_in_config.py", "", "facility.read"),
    ("queuing/main.py", "/api/v1/queue", "queue.view"),
    ("queuing/main.py", "/api/v1/queue/history", "queue.view"),
]

BACKEND = pathlib.Path(__file__).resolve().parents[1]

org_client = TestClient(load_app("organization"))
queuing_client = TestClient(load_app("queuing"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    ensure_org(ORG)
    ensure_branch(BRANCH, ORG)
    ensure_doctor(DOCTOR, ORG)
    for key, (role, branch) in USERS.items():
        ensure_user(f"q2_readgate_{key}", role, ORG, branch)
    yield {"org": ORG, "doctor": DOCTOR,
           "day": datetime.date.today().isoformat()}
    purge_org(ORG)


def _declared_capability(source: str, route: str):
    """The capability *route*'s GET handler declares, read from its signature.

    Returns ``None`` when the handler declares none (the defect this module
    pins), and ``"missing"`` when no such handler is found at all.
    """
    tree = ast.parse((BACKEND / source).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            if not ast.unparse(decorator.func).endswith(".get"):
                continue
            argument = ast.unparse(decorator.args[0]) if decorator.args else ""
            if argument.strip("'\"") != route:
                continue
            for default in node.args.defaults:
                text = ast.unparse(default)
                if "require_permission(" in text:
                    inner = text.split("require_permission(", 1)[1]
                    return inner.split(")", 1)[0].strip().strip("'\"")
            return None
    return "missing"


# ---------------------------------------------------------------------------
# The matrix side — the declaration costs nothing today
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("capability", ["facility.read", "queue.view"])
def test_every_tenant_role_already_holds_the_declared_capability(capability):
    missing = [role for role in TENANT_ROLES if not check(capability, role)]
    assert missing == [], f"{missing} would lose access to a read they have today"


# ---------------------------------------------------------------------------
# The route side — the declaration exists, on the handler that needs it
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("source,route,capability", DECLARATIONS,
                         ids=[f"{p.split('/')[-1]}:{r or '(collection)'}"
                              for p, r, _c in DECLARATIONS])
def test_the_read_declares_its_capability(source, route, capability):
    assert _declared_capability(source, route) == capability, (
        f"{source} {route or '(prefix root)'} must declare {capability!r}; "
        "WPA-1 F-2.5/F-2.6")


def test_the_writes_keep_their_administrative_capability():
    """The declaration must not be added by *moving* the write's gate."""
    for source in ("organization/doctor_directory_config.py",
                   "organization/queue_calling_config.py",
                   "organization/walk_in_config.py"):
        text = (BACKEND / source).read_text(encoding="utf-8")
        assert text.count('require_permission("org.manage")') == 1, source
    queue = (BACKEND / "queuing/main.py").read_text(encoding="utf-8")
    for capability in ("queue.checkin", "queue.reorder", "queue.manage"):
        assert f'require_permission("{capability}")' in queue, capability


# ---------------------------------------------------------------------------
# The behaviour — the least-privileged holder still reads
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("suffix", ["doctor-directory-config",
                                    "queue-calling-config",
                                    "walk-in-config"])
def test_a_role_with_no_administrative_capability_still_reads_configuration(
        seeded, suffix):
    r = org_client.get(f"/api/v1/orgs/{ORG}/{suffix}",
                       headers=headers("q2_readgate_ast"))
    assert r.status_code == 200, (suffix, r.status_code, r.text)


def test_the_front_desk_still_reads_the_live_queue(seeded):
    r = queuing_client.get(
        f"/api/v1/queue?doctor_id={DOCTOR}&date={seeded['day']}",
        headers=headers("q2_readgate_rec"))
    assert r.status_code == 200, r.text


def test_the_front_desk_still_reads_the_queue_history(seeded):
    r = queuing_client.get(
        f"/api/v1/queue/history?doctor_id={DOCTOR}&date={seeded['day']}",
        headers=headers("q2_readgate_rec"))
    assert r.status_code == 200, r.text

