# AMSDP — PO Decision `POB-32`: A Branch Administrator Holds `branch.manage` for Its Own Branch Only

**Status:** `RECORDED · IMPLEMENTED · TESTED (2026-12-13) · NOT VERIFIED live · NOT ACCEPTED`
**Decision date:** 2026-12-13
**Recorded:** 2026-12-13
**Authority:** Product Owner directive `AMSDP-PO-VS02-DECISIONS-01` of 2026-12-13 to the AI delegation loop `AMSDP-AI-DELEGATION-LOOP-001`, §1
**Closes:** `VS-02` open item **`VT-OPEN-1`** — recorded in `docs/implementation/AMSDP_VS-02_Completion_Report_V1.0.md` §9 and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §125.7
**Register position:** the next valid identifier after `POB-31` (2026-12-13). No earlier identifier is reused, and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the reasoning, the implementation and the evidence below are the agent's.

---

## 1. The decision, as issued

> **1. VT-OPEN-1 — Branch Admin permissions**
>
> **Decision: APPROVED — YES**
>
> A Branch Admin must have `branch.manage` permission within their assigned branch only.
>
> Implementation requirements:
>
> - Grant `branch.manage` to the `branch_admin` role.
> - Enforce assigned-branch restrictions on every relevant operation.
> - Do not permit management of another branch.
> - Do not grant organization-wide administrative privileges.
> - Preserve existing tenant isolation and authorization checks.
> - Add positive and negative authorization regression tests.
> - Update the frontend permission mirror if required.
>
> Inspect existing implementation and architecture before making changes. Do not broaden the permission beyond this decision.

## 2. What this decision settles

1. **The grant.** `branch_admin` holds `branch.manage`. It is the only capability added to the matrix, and the only role that gained one.
2. **The scope is a route property, not a matrix property.** A role matrix answers *who may ask*; it cannot answer *about which row*. The confinement is therefore enforced where the row is known: `require_branch_access` runs in `PATCH /api/v1/branches/{id}` **after** the branch is loaded, and answers a **non-disclosing 404** for any branch outside the caller's token scope — the same body a non-existent id gets. `org_admin` (and `super_admin`, and a holder of `platform.cross_org`) is unaffected.
3. **Creation is organization-wide, and refused to the branch tier.** `POST /api/v1/branches` adds a branch to the *organization*; it has no target row to compare with the caller's branch scope, so `branch.manage` alone cannot confine it. The route now additionally requires an organization-wide principal (`AuthContext.is_organization_wide`) and answers **403** to a branch-scoped caller. That is the "do not grant organization-wide administrative privileges" instruction expressed as a check rather than as a comment.
4. **Nothing else was widened.** `org.manage`, `org.create`, `staff.manage` and every platform capability stay refused to `branch_admin`, pinned by tests.

## 3. What it does *not* settle

- **It does not make `branch_admin` an organization administrator.** No `org.*` capability, no staff administration, no tenant provisioning, no platform capability.
- **It does not widen the branch *read*.** `GET /api/v1/orgs/{org_id}/branches` and `GET /api/v1/branches/{id}` are unchanged and remain organization-scoped for every tenant role (PO decision `POB-30`).
- **It does not give a branch administrator a second branch.** One branch per session remains the model (DR-WORK-03 / Option A). A branch-stamped principal with **no** branch fails closed: `require_branch_access` compares `None` with the target and answers the same 404.
- **It does not decide `Q-3`** (a non-doctor staff member working across branches) or **`Q-5`** (travel time). Both remain open.
- **It is not `VERIFIED`.** No deployed screen was driven; the evidence is `TestClient` against the dedicated test database plus the JS unit suite.

## 4. The question the slice asked, and the two things it needed

`VS-02` found the gap while proving criterion 3 ("cross-tenant **and cross-branch** writes return 404 and are audited"). The branch *write* route already applied `require_branch_access`, but no role both held `branch.manage` and carried a branch-stamped token, so the check could not be reached through HTTP at all: `branch_admin` stopped at the capability gate with a `403`, and the live cross-branch proof had to be made on the *facility* path (where `branch_admin` does hold `facility.manage`).

The Product Owner's answer creates exactly the principal that path was waiting for, and the slice's own test had to change from "capability refusal" to "scope refusal". That is recorded in §6 rather than quietly rewritten, because it is the difference between *defence in depth* and *the live boundary*.

Two properties had to be added that a permission list cannot carry:

| Question | Mechanism | Why not the matrix |
|---|---|---|
| May this caller act across the whole organization? | `AuthContext.is_organization_wide` | A role list would have to be duplicated per route; the three-way rule (`org_admin` / `super_admin` / `platform.cross_org`) is now defined once |
| May this caller manage *this* branch? | `require_branch_access` after the row loads | The row is not known until it is loaded, and the answer must be indistinguishable from "no such branch" |

## 5. What was changed

### 5.1 `backend/common/permissions.py` — the grant

`"branch.manage"` joins `branch_admin`'s list, with the reasoning inline: the write half is scoped by the route; creation is separate and organization-wide; `org.manage`/`staff.manage`/platform capabilities stay withheld.

### 5.2 `backend/common/auth.py` — one definition of "organization-wide"

New property `AuthContext.is_organization_wide`, returning `is_org_admin or is_super_admin or can_cross_org`. It replaces the hand-written three-way expression at **three** call sites, which is why it exists:

- `organization/main.py::create_branch` (the new refusal),
- `organization/main.py::my_branches` (`organization_wide=` for `permitted_branches`),
- `identity/main.py::switch_session` (the same argument).

Behaviour at the two pre-existing sites is unchanged — the expression is the one they already used — and both are covered by existing tests.

### 5.3 `backend/organization/main.py` — the two branch-write routes

| Route | Change |
|---|---|
| `POST /api/v1/branches` | after `require_org_access`, `if not auth.is_organization_wide: raise HTTPException(403, ...)`. No branch is created, the refusal is recorded by the denial-audit hook, and the docstring states why this is a 403 rather than the 404 used for a *named* foreign row |
| `PATCH /api/v1/branches/{id}` | **no code change** — `require_branch_access` was already there. Its docstring was corrected: the paragraph that said "no role both holds `branch.manage` and carries a branch-stamped token" is now false, and it says so instead |

### 5.4 A defect found by the new tests: the 404 body was an existence oracle

`organization/main.py` raised a bare `HTTPException(404)` for a missing row while `require_org_access`/`require_branch_access` answer `"not found"`. FastAPI's default detail is `"Not Found"`, so the two refusals differed by a capital letter:

| Request (tenant administrator) | Before | After |
|---|---|---|
| `GET /api/v1/branches/{another tenant's branch}` | `404 {"detail": "not found"}` | unchanged |
| `GET /api/v1/branches/{no such branch}` | `404 {"detail": "Not Found"}` | `404 {"detail": "not found"}` |

That is an existence oracle over the branch **read**, reachable by every tenant role since `POB-30`, and it violates `.clinerules` §3 in the body even though the status code was right. All four lookups in the module (`get_org`, `update_org`, `get_branch`, `update_branch`) now raise `HTTPException(404, "not found")`, and a test asserts the two bodies are identical byte for byte.

### 5.5 Frontend — the mirror and the screen

- `frontend/lib/auth.js`: `branch.manage` added to `branch_admin` (the mirror is compared with the Python matrix by `permissions-mirror.test.mjs`, so this had to move in the same commit). Two helpers added — `isOrganizationWide(user)` and `canManageBranch(user, branch, ownBranchId)`.
- `frontend/pages/branches.js`: the **create** button is gated on `can('branch.manage', u) && isOrganizationWide(u)`; the **retire/restore** buttons are gated by `canManageBranch`, so a branch administrator is offered them only on the branch in its session, and the actions column appears only when at least one row is manageable. The server remains the boundary; this is DR-SCOPE-01's rule ("do not offer an action that cannot succeed") applied to the first role that holds a scoped write.

## 6. Evidence

Environment: `amsdp_test` on the Ubuntu host, role `amsdp_test_runner`, `AMSDP_TEST_MODE=destructive`, prepared through `_tools/amsdp_test_db_env.ps1`. `amsdp` was read only, never written.

### 6.1 The new and changed tests

| Module | What it proves |
|---|---|
| `organization/tests/test_vs02_organization_profile_and_facility.py` (5 tests added or rewritten in `TestStructuralWriteScope`) | own branch `200`; another branch of the same organization `404` with the *identical* body a missing id gets, recorded once with `actor_role=branch_admin` and `reason="denied status=404"`; a branch-stamped token with **no** branch fails closed (`404`); creation refused (`403`, no row created, denial recorded); the org administrator's creation still `201`; the matrix grants the branch tier nothing organization-wide; the branch read no longer distinguishes "missing" from "foreign" |
| `tests/test_branch_read_authorization.py` (2 tests rewritten) | the grant is in the matrix for `super_admin`, `org_admin` **and** `branch_admin`; the operational roles still hold no branch write |
| `tests/test_role_coverage.py` | `branch.manage` moved to `branch_admin`'s allowed column; `staff.manage`, `org.manage`, `org.create` and `platform.admin` stay in the denied column |
| `frontend/tests/branch-admin-scope.test.mjs` (new, 10 tests) | mirror grant, no organization-wide capability, `isOrganizationWide` per role, `canManageBranch` positive/negative/null-row cases, and that `pages/branches.js` gates creation on scope and rows on the helper |
| `frontend/tests/organization.test.mjs` (1 test rewritten) | the retire/restore assertions now pin the scope-gated markup instead of the removed `canManage&&<td>` |

### 6.2 Executed runs

| Run | Result |
|---|---|
| `pytest -q tests/test_role_coverage.py tests/test_branch_read_authorization.py organization/tests/test_vs02_organization_profile_and_facility.py` | **130 passed, 0 failed** (118.99 s) |
| Regression set: `organization/tests`, `identity/tests`, the two authorization modules above plus `test_org_create_authority.py`, `test_platform_admin.py`, `test_announcement_delivery_reference_contract.py`, `test_role_coverage.py` | **505 passed, 1 skipped, 0 failed** (771.60 s) — the skip is `organization/tests/test_voice_pack_storage.py`, `@pytest.mark.skipif(os.name == "nt", …)`, a pre-existing Windows-only skip unrelated to this change |
| Frontend `npm test` | **1078 tests: 1076 passed, 2 skipped, 0 failed** — 10 more tests than the 1068 the suite carried before this change (1066 passed + the 2 pre-existing skips), which is exactly the new module |

### 6.3 Two defects this work produced, and what each one changed

1. **The 404 body was an existence oracle** (§5.4). It was found by the new cross-branch assertion *because* that assertion compared the two bodies instead of only the status codes. Fixed in all four lookups in `organization/main.py`; pinned by `test_a_missing_branch_and_a_foreign_one_read_identically`.
2. **`canManageBranch` answered "yes" for a null row** to an organization-wide caller — the scope answer was evaluated before the existence check. Its own test caught it on the first frontend run; the helper now refuses a missing row first. Recorded because "the test found the bug" is the only reason to trust the test.

One earlier assumption also had to move, and it was **the test's** assumption, not the server's: `frontend/tests/organization.test.mjs` asserted the literal markup `canManage&&<td>`, which the scope gating replaces. The assertion was rewritten to the new markup with the reasoning inline — not deleted, and not weakened to a permissive regex.

## 7. Consequences, and what is left open

- **`branch_admin` is now the first role with a scoped *write*.** Every future capability granted to a branch-scoped role must be paired with a route-level scope check in the same way; the branch-write route is the worked example.
- **The screen no longer offers an act the server refuses.** A branch administrator sees retire/restore on its own branch only, and sees no create button; the server still answers the request correctly if a stale session tries anyway.
- **`Q-3` and `Q-5` are untouched** (cross-branch non-doctor work, travel time). A branch administrator still has exactly one branch per session.
- **The audit trail is unchanged in shape**: `branch.updated` events still carry before/after and the actor, and refusals are still `request.denied` rows.
- **Not `VERIFIED`**: no deployment, no browser. The evidence is `TestClient` against `amsdp_test` plus the JS unit suite.

## 8. What this record does not authorise

No deployment, no database change, no seed, no new capability beyond `branch.manage` for `branch_admin`, and no widening of that capability to a second branch or to branch creation. It does not authorise `VS-03`, and it does not accept `VS-02` — acceptance remains the Product Owner's act.

## 9. Governance and skill compliance

- **Applicable governance (`.clinerules` §4):** authentication/RBAC (`saas-auth-and-authorisation.md` as adapted, Business Rules §7–8, `common/permissions.py`, `common/auth.py`); backend API endpoints (`saas-application-security.md`); multi-tenant and branch isolation (`saas-multitenant-data.md`, the fail-closed 404 rule of §3); audit and denials (`saas-observability.md`, `common/audit.py`, `common/denial_audit.py`); frontend mirror and gating (`saas-frontend-ux.md`, `frontend/lib/auth.js`, `frontend/pages/branches.js`).
- **Skills:** **none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** the principal's branch comes from the token, never the request; a foreign branch is a non-disclosing `404`; a missing row is byte-identical to a foreign one; every denial is recorded; no secret appears in this record; nothing is claimed as run that was not run.
- **Level reached:** `IMPLEMENTED` · `TESTED`. **Not `VERIFIED`**, **not `ACCEPTED`**.
