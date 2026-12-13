# AMSDP — PO Decision `POB-30`: `branch.read` Is Granted to Every Tenant Role, and The Branch Reads Declare It

**Status:** `RECORDED · IMPLEMENTED · TESTED (authorization + database-backed, 2026-12-13) · NOT VERIFIED live · NOT ACCEPTED`
**Decision date:** 2026-12-13
**Recorded:** 2026-12-13
**Authority:** Product Owner instruction of 2026-12-13 to the AI delegation loop `AMSDP-AI-DELEGATION-LOOP-001` ("PO APPROVAL: F-2.4 AND F-2.2 + CONTINUOUS IMPLEMENTATION AUTHORIZATION"), §1
**Closes:** `WPA-1` finding **`F-2.4`** (Medium) — "branch reads are open, and the capability that exists for them is held by the wrong role", `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md` §F.2.4, routes 27 and 28
**Register position:** the next valid identifier after `POB-29` (registered in Docs Index Revision 179). No earlier identifier is reused and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the reasoning and the evidence below are the agent's.

---

## 1. The decision, as issued

> **1. F-2.4 — Branch reads**
>
> - Grant `branch.read` to the four additional operational roles identified in WPA-1.
> - Apply the capability gate to the identified branch-read endpoints.
> - Preserve all existing tenant, branch and resource-level scope restrictions.
> - Add authorization regression tests.

That is the whole of the decision, and it selects **option (b)** of the two `WPA-1` §F.2.4 presented: the branch directory becomes a real capability gate rather than a recorded by-design open. Everything below is either its narrow implementation or the evidence that the implementation is what the decision says.

## 2. What this decision settles

1. **The branch directory is a read that needs a capability.** Rows 27 and 28 declare `branch.read`; "any authenticated user of the organization can list its branches" stops being true.
2. **Every tenant role keeps the read it had.** `WPA-1` §E.4 warned that a gate without grants would take branch reads away from the tenant administrator, the front desk, the doctor and the assistant. The four grants are therefore part of the same change, not a follow-up.
3. **Writing a branch is untouched.** `branch.manage` is unchanged: `super_admin` and `org_admin` hold it, nobody else does. Branch creation, editing and retirement are exactly where they were.
4. **`F-2.4` needs no further product input.** What remains around the branch plane is engineering (`F-3`, `F-4`, `F-6`, `F-1.2`) and a data decision that is not this one (`D-PICK-1`).

## 3. What it does *not* settle

- **`F-3`, `F-4`, `F-6`, `F-1.2`** — capability granularity, namespace wildcards, the body-organization pattern and the triple platform definition. All still open, all structural, none touched here.
- **No fifth grant.** `WPA-1` named four roles; a fifth would be a different decision. The matrix now holds `branch.read` for exactly the six tenant roles, and a test asserts that set rather than a list of names.
- **No platform grant.** `platform_admin`, `platform_ops` and `platform_support` hold no `branch.read` and no `branch.manage`. A platform principal reaching a tenant's branch directory still needs `platform.cross_org`, which is audited (`VS-01` criterion 6).
- **`D-PICK-1`.** The proposed status change for the stray Uttara branch (`907face5-2ae0-4e26-9830-81773292ecfb`) is **not** approved by this record and is not touched by it. The retirement *feature* the decision refers to is `D-PICK-1`'s approved server-side `status` filter, which keeps working unchanged.
- **`Q-A`, `Q-O`, `Q-S`, `R-P28-1`, `D-P28-6`, `GATE-TESTDB`, `GATE-PROTECTED-FE`, the architecture versions.** Untouched.

## 4. The finding this closes — and why the gate could not ship alone

`WPA-1` §F.2.4 recorded that `GET /api/v1/orgs/{org_id}/branches` (`organization/main.py:377`) and `GET /api/v1/branches/{branch_id}` (`:414`) depended on `get_current_user` and nothing else. Scoping was already correct — the path organization is compared with the token's (`PO`), and the detail route compares the fetched branch's organization (`PB`) — so the defect was the missing declaration, not cross-tenant exposure.

The trap was the matrix. `branch.read` existed, and was held by **`super_admin` and `branch_admin` only** (the inventory's "held only by `branch_admin`" should be read with `super_admin`'s enumerated grants in view):

| Role | `branch.read` before `POB-30` | `branch.manage` |
|---|---|---|
| `super_admin` | yes | yes |
| `org_admin` | **no** | yes |
| `branch_admin` | yes | **no** |
| `receptionist`, `doctor`, `assistant` | **no** | no |

So a gate written on its own takes branch reads from **four of the six tenant roles**, including the organization administrator that has them today, and the branch switcher, the booking form's branch picker and the worklist all read that catalogue. This is the same shape as `F-2.3` in the scheduling namespace and `F-5` in the doctor namespace: **the capability exists, the holders are wrong, and the gate is only safe as half of a pair.**

## 5. What was changed

### 5.1 `backend/common/permissions.py` — four grants

`branch.read` added to `org_admin`, `receptionist`, `doctor` and `assistant`, each with the reason beside it. Nothing removed, nothing promoted, no wildcard introduced.

| Role | After `POB-30` |
|---|---|
| `org_admin` | `org.read`, **`branch.read`**, `org.manage`, `branch.manage`, … |
| `receptionist` | …, `symptom.read`, **`branch.read`**, `doctor.read`, `schedule.read`, … |
| `doctor` | `patient.read`, `patient.search`, `facility.read`, **`branch.read`**, … |
| `assistant` | `patient.read`, `patient.search`, `facility.read`, **`branch.read`**, … |

### 5.2 `backend/organization/main.py` — two gates, scopes preserved

```python
@app.get("/api/v1/orgs/{org_id}/branches")
def list_branches(
    org_id: str,
    status: Optional[str] = Query(None),
    auth: AuthContext = Depends(require_permission("branch.read")),
):
```

```python
@app.get("/api/v1/branches/{branch_id}")
def get_branch(
    branch_id: str,
    auth: AuthContext = Depends(require_permission("branch.read")),
):
```

`require_org_access(org_id)(auth)` and `require_org_access(branch.organization_id)(auth)` are **unchanged and still called**, and a test asserts that they are still in each handler: the capability decides *who may ask*, the scope check decides *which tenant's rows may come back*, and neither replaces the other. The `D-PICK-1` `status` filter with its 422 is untouched.

`GET /api/v1/me/branches` is **not** one of the two rows: it computes the caller's permitted branches from the token (`common.branch_scope.permitted_branches`) and stays authentication-only. A test pins that it still declares no capability, so a future reader does not mistake it for a missed gate.

### 5.3 `frontend/lib/auth.js` — the mirror

`branch.read` added to the same four roles, with `permissions-mirror.test.mjs` (which parses the Python matrix) enforcing both directions. The `/branches` nav entry in `components/AppShell.js` already accepts `branch.manage`, `branch.read` or `staff.read`, so the menu now agrees with the server for every role instead of relying on the third of those three.


## 6. Evidence

Every figure is from a command run on **2026-12-13** against the dedicated test database `amsdp_test` on the Ubuntu host, through `_tools/amsdp_test_db_env.ps1` (least-privilege role `amsdp_test_runner`, `AMSDP_TEST_MODE=destructive`), never `amsdp` (`.clinerules` §13.5).

| Run | Command (abbreviated) | Result |
|---|---|---|
| New `F-2.4` module | `pytest tests/test_branch_read_authorization.py -q` | **47 passed, 0 failed** |
| New `F-2.2` module | `pytest tests/test_dashboard_scope_classification.py -q` | **24 passed, 0 failed** |
| Both new modules together | the two paths | **71 passed, 0 failed** (11.85 s) |
| Branch/policy regression | `test_role_coverage` + `organization/tests/test_organization` + `test_branch_retirement` + `test_branch_update_audit` + `test_dashboard_org_scope` | **108 passed, 0 failed** (77.36 s) |
| Frontend mirror | `node --test tests/permissions-mirror.test.mjs` | **4 passed, 0 failed** |
| Frontend suite | `cd frontend && npm test` | **1052 tests: 1050 passed, 2 skipped, 0 failed** (5.43 s) |
| **Final backend combination, on the finished tree** | criterion-3 + `F-2.1` + `F-5` + `F-2.4` + `F-2.2` + VS-01 + read-gate + schedule-read + denial + denial-contract + guard + role-coverage + security + platform + org-create + `identity/tests` + `doctor/tests` | **484 passed, 0 failed** (240.92 s) |

**What the 47 tests assert, grouped.**

| Group | Assertion |
|---|---|
| Matrix | every tenant role holds `branch.read`; the holders are **exactly** the six tenant roles; the three operational recipients gain no `branch.create`/`.manage`/`.retire`; no platform role holds either capability |
| Declarations (`ast`) | each route names `branch.read` in its **own** signature; each handler still calls `require_org_access`; `/me/branches` still declares nothing |
| Behaviour — positive | all six roles list the organization's branches and read one branch; the front desk's `/me/branches` still answers |
| Behaviour — tenant boundary | a foreign organization is `404` for five roles; another tenant's branch is `404`; an unknown branch is `404`; a sibling branch of the *same* organization is readable (the catalogue is organization-scoped, not branch-scoped) |
| Behaviour — `D-PICK-1` | `?status=active` still excludes a retired branch; the unfiltered catalogue still shows it; `?status=nope` is still `422` |
| Behaviour — refusal | `platform_support` is `403` on both routes and the refusal leaves a `request.denied` row; both routes still `401` without a token |

**One design error was caught by the tests and corrected, not accommodated.** The first version of the write-authority assertion expected `branch.manage` to be absent from all four recipients; the matrix showed `org_admin` holds it (it always did), so the assertion was split — the three operational roles are asserted to gain no write, and the two administrators are asserted where the matrix actually puts them. A second correction: the module initially said `branch.read` was held by `branch_admin` **alone**, which the matrix contradicts (`super_admin` holds it), and both the test docstring and the `permissions.py` comment were corrected to say so.


## 7. Consequences, and what is left behind on purpose

- **A capability that gates something.** `branch.read` was one of the names `WPA-1` §E.2 listed as "granted but deciding nothing". It now decides two routes, which is the smallest honest use of a name that already existed.
- **The gate is refusal-capable.** Before, no role could be refused the branch directory; now a platform-only principal is. That is the difference between a declaration and a permission, and it is why `POB-30` chose (b) over (a).
- **The four grants are visible in the menu.** `AppShell` showed `/branches` to any role holding `staff.read`; it now also shows it to roles that legitimately hold the read. The page is read-only for them and its own actions are separately gated.
- **Not `VERIFIED`.** No deployed instance was called and no browser was driven. What is proved is the server's answer under `TestClient` and the mirror's parity, not a running clinic's screen.

## 8. What this record does not authorise

Publishing a commit authorises nothing about deploying it beyond `.clinerules` §15. This record authorises **no** database act (no migration, seed, reset or data change), **no** deployment, **no** change to `D-PICK-1`'s proposed data edit, and **no** further capability grant. Approval for this decision is not approval for the next one.

## 9. Open items

| Item | State |
|---|---|
| `F-2.2` | decided the same day, `POB-31` — recorded separately |
| `F-3`, `F-4`, `F-6`, `F-1.2` | open, structural, unchanged |
| `GATE-TESTDB` | met for this work: the suite ran against a dedicated test database as a least-privilege role |
| `GATE-PROTECTED-FE` | still unmet — the browser evidence this record cannot give |
| `branch_admin` cannot read its own organization (`org.read`) | `WPA-1` §E.4's finding, **unchanged and not in scope**. Closing rows 27–28 did not hide it |

## 10. Governance and skill compliance

- **Applicable governance (`.clinerules` §4):** backend API/service endpoints; authentication and RBAC (`saas-auth-and-authorisation.md` as adapted, Business Rules §7–8, `backend/common/permissions.py`); multi-tenant data (`saas-multitenant-data.md`, `backend/common/auth.py` scope checks); database-adjacent test execution (§13.5).
- **Skills:** **none installed** in this workspace (`.clinerules` §5, verified). No skill is claimed; the governance documents above are what were applied.
- **Non-negotiables honoured:** the principal is derived from the token, never the body; a foreign tenant is a non-disclosing `404`; denials are recorded and asserted; no secret, credential or connection string appears in this record or in any committed file; no migration and no schema change.
- **`WPA-1` and the Docs Index** are updated in the same cycle: `F-2.4`'s row in §F.9, the `A!` count, and Docs Index Revision 182.
- **Level reached:** `IMPLEMENTED` and `TESTED`. **Not `VERIFIED`**, **not `ACCEPTED`** (§7 of `.clinerules` — a green suite is not verification).

