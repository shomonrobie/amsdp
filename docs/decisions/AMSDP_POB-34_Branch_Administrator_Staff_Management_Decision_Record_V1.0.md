# AMSDP — PO Decision `POB-34`: A Branch Administrator Manages Its Own Branch's Staff

**Status:** `RECORDED · IMPLEMENTED · TESTED (2026-12-14) · NOT VERIFIED live · NOT ACCEPTED`
**Decision date:** 2026-12-14
**Recorded:** 2026-12-14
**Authority:** Product Owner directive of 2026-12-14 resolving `VT-OPEN-3`, issued to the standing AI delegation loop
**Closes:** `VS-04` open item **`VT-OPEN-3`** — recorded in `docs/implementation/AMSDP_VS-04_Completion_Report_V1.0.md` §5 and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §128.4
**Register position:** the next valid identifier after `POB-33` (2026-12-13). No earlier identifier is reused, and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the reasoning, the implementation and the evidence below are the agent's.

---

## 1. The decision, as issued

> **Resolve VT-OPEN-3 — Status: APPROVED BY PRODUCT OWNER**
>
> The Product Owner approves the following staff-management permission boundary:
>
> 1. Branch Admin may create, view, update, and manage staff only within the branch assigned to that Branch Admin.
> 2. Org Admin may create, view, update, and manage staff across the entire organization.
> 3. Branch Admin permissions must never allow access to or modification of staff belonging to another branch.
> 4. Server-side authorization and tenant/branch scope validation must enforce this boundary. Frontend visibility is not an authorization control.
>
> Record the ruling in the authoritative decision register with a valid decision identifier. Update the VS-04 permission matrix and documentation. Inspect the existing implementation; if it does not satisfy the ruling, correct it within VS-04 scope. Add positive and negative tests: Branch Admin manages staff in its assigned branch; Branch Admin cannot manage staff in another branch, **including by changing request identifiers or payload scope**; Org Admin manages staff across branches within its organization; neither role crosses the organization boundary. Run the relevant tests in the approved test environment, never against the reserved development database. Update the VS-04 report, the execution register and the Docs Index. **Do not migrate `amsdp`, deploy, or open `GATE-MIG`. Do not claim `VERIFIED` or `ACCEPTED`.**

## 2. What this decision settles

1. **The grant.** `branch_admin` holds `staff.manage`. It is the second capability added to that role by a Product Owner decision (`POB-32` added `branch.manage`), and the only thing changed in the matrix by this record.
2. **The scope is a route property, not a matrix property.** Exactly as `POB-32` established for the branch write: a role matrix answers *who may ask*, never *about which row*. Every staff route therefore confines a branch-scoped caller where the row — or the target branch — is known, and answers the **non-disclosing 404** an unknown identifier gets. Section 5 lists the routes.
3. **The read is part of the boundary, not a courtesy.** `branch_admin` already held `staff.read`, so before this decision it could read the whole organisation's roster — `email` and `mobile` included. The ruling's "view … only within the branch assigned" therefore changed `GET /api/v1/staff/users` and the capability-grant read as well, not only the writes.
4. **Capability grants stay organization authority.** A branch administrator reaches the grant route's capability gate now, but `_granting_authority` still refuses it a `403`: a delegable capability exists precisely to cross the branch boundary this role administers. That is the ruling's "never … another branch" applied to the one act whose purpose is to escape it.
5. **The role ladder is unchanged.** `can_grant_role` still refuses a role at or above the caller's own, so a branch administrator cannot create or promote a peer (`branch_admin`) or an organization administrator — it manages receptionists, assistants and doctors inside its branch.
6. **Creation is confined by default, not by omission.** A branch administrator that names no branch creates the person **in its own branch**; naming another branch is a `404`; a branch-scoped caller with no branch fails closed. Nothing organization-wide can be created from a branch-scoped session.

## 3. What it does *not* settle

- **It does not make `branch_admin` an organization administrator.** `org.manage`, `org.create`, `platform.admin` and `platform.cross_org` stay refused, pinned by tests.
- **It does not widen branch *creation*.** `POST /api/v1/branches` still requires an organization-wide principal (`POB-32`).
- **It does not widen capability grants** (§2.4), the doctor directory, or scheduling.
- **It does not decide `Q-3`** (a non-doctor staff member working across branches) or **`Q-5`** (travel time). A branch administrator still has exactly one branch per session.
- **It is not `VERIFIED`.** No deployed screen was driven. The evidence is `TestClient` against the dedicated test database plus the JS unit suite.

## 4. The question `VS-04` asked

`VS-04` `P3` named the Branch Admin (own branch) as a staff-administration actor, but the matrix gave `branch_admin` only `staff.read`: `POB-32` had deliberately withheld the write. So a branch administrator's invitation, role change and staff edits were answered `403` by the capability gate **before scope was consulted**, and the slice could prove the write confinement only at the rule — with a principal it had to build by hand. That was recorded as `VT-OPEN-3` rather than assumed either way.

The decision creates the principal that path was waiting for. The rule-level test was therefore **replaced**, not kept alongside a weaker HTTP one: the slice's own words were "the write confinement is defence in depth", and with the grant it is the reached boundary. Both halves of `VS-04` criterion 4 are now proved over HTTP.

## 5. What was changed

| Route | Change | Where the scope is decided |
|---|---|---|
| `POST /api/v1/staff/invitations` | **already scoped**, now reachable by the role | `identity.staff_admin._branch_for` — another branch, or no branch for a branch-stamped caller, is `404` |
| `POST /api/v1/staff/users/{id}/role-assignments` | **already scoped**, now reachable | `_managed_user` (the row's branch) then `_branch_for` (the payload's branch) |
| `GET /api/v1/staff/users/{id}/role-assignments` | **already scoped** | `_managed_user` |
| `POST /api/v1/staff/users` | **new**: branch resolved from the token, defaulting to it; a named branch must belong to the target organisation | `identity.main.create_staff_user` |
| `PATCH /api/v1/staff/users/{id}` | **already scoped** (the branch-scoped arm is now reachable, as its own comment anticipated) | `identity.routes.update_staff_user` |
| `GET /api/v1/staff/users` | **new**: the roster is filtered to the caller's branch; a branch-scoped caller with no branch sees `[]` | `identity.routes.list_staff` |
| `GET /api/v1/staff/users/{id}/capabilities` | **new**: branch-confined read | `identity.routes.list_capability_grants` |
| `POST`/`DELETE …/capabilities` | **unchanged**: organization authority only | `identity.routes._granting_authority` (`403`) |

The frontend moved with the server, in the same commit, because the mirror is compared with the Python matrix by `permissions-mirror.test.mjs`:

- `frontend/lib/auth.js` — `staff.manage` joins `branch_admin`'s mirror, with the grant's scope stated in the comment;
- `frontend/lib/staff-policy.js` — `manageableBranches(branches, { organizationWide, ownBranchId })`, the option list a manager may honestly be offered;
## 6. Evidence

Environment: `amsdp_test` on the Ubuntu host, reached from the Windows workstation through `_tools/amsdp_test_db_env.ps1` as role `amsdp_test_runner` (`AMSDP_TEST_MODE=destructive`, target and confirm set). **`amsdp` was read only and never written**; its `alembic_version` was read back as `d1a4c7e92b38` during this cycle, and no migration, seed or DDL was run anywhere.

### 6.1 Tests added or rewritten

| Module | What it now proves |
|---|---|
| `tests/test_staff_invitations_and_roles.py` | 17 tests (was 15). Criterion 4 is four HTTP tests: the branch administrator **invites, accepts, schedules, reads and edits** inside its own branch, and an unnamed branch defaults to it; it **cannot** name the other branch in an invitation, name it in a role change, target a person who belongs to it (even with its own branch in the payload), see that person in the roster, create into it, edit that person, or move one of its own people out; the **organization administrator** does all of it across branches; **neither role** crosses the tenant boundary on invitation, assignment, read, edit, creation or roster |
| `identity/tests/test_staff_admin_surface.py` | the "cannot manage staff at all" test is replaced by two: manages a colleague in its own branch (rename, a grantable role change, and a `403` for a role at its own level), and reaches nothing in the other branch (`404`, including moving a colleague out or making them organization-wide) |
| `tests/test_role_coverage.py` | `staff.manage` moves to `branch_admin`'s allowed column; `org.manage`, `org.create` and `platform.admin` stay denied |
| `organization/tests/test_vs02_organization_profile_and_facility.py` | the `POB-32` matrix pin no longer lists `staff.manage` as refused, and asserts the grant instead — see §6.3 |
| `frontend/tests/{branch-admin-scope,staff-policy,staff-page}.test.mjs` | the mirror grant; `manageableBranches` positive, negative, no-branch and garbage-input cases; the page contract that the dialogs receive the filtered list |

### 6.2 Executed runs (real results)

| Run | Result |
|---|---|
| `pytest tests/test_staff_invitations_and_roles.py -q` | **17 passed, 0 failed** (30.65 s) — first run on the changed code, no correction needed |
| `pytest identity/tests/test_staff_admin_surface.py identity/tests/test_capability_grants.py tests/test_staff_read_authorization.py appointment/tests/test_cross_branch_capability.py -q` | **65 passed, 0 failed** (100.10 s) |
| `pytest tests/test_role_coverage.py tests/test_security.py identity/tests/test_identity.py tests/test_org_create_authority.py tests/test_branch_read_authorization.py tests/test_onboarding_provisioning.py organization/tests/test_vs02_organization_profile_and_facility.py -q` | **1 failed, 224 passed** (178.86 s) — the failure is §6.3; after the correction the affected class ran **12 passed** (27.72 s) |
| Final combined run on the published tree, 14 modules | **338 passed, 0 failed** (382.27 s) |
| `frontend && npm test` | **1109 tests: 1107 passed, 2 skipped, 0 failed**, exit 0 (3 more than the 1106 `VS-04` carried) |
| The five touched frontend modules alone | **58 passed** |

### 6.3 The failure the work produced, and what it changed

The `POB-32` matrix pin (`test_the_matrix_grants_the_branch_tier_no_organization_power`) failed with `staff.manage`, exactly as its own docstring intended: *"Pinned as a matrix fact so a later widening is a decision rather than a quiet edit."* The decision was taken, so the assertion was **updated to the decision** — `staff.manage` is now asserted as granted, with the routes that confine it named in the test — and the organization-wide capabilities stay in the refused list. Nothing was deleted and nothing was weakened; the pin did its job.

That is the only failure this work produced. The remaining runs were green on first execution, which is why the pin is worth recording: without it, the widening would have been silent.

- `frontend/pages/staff.js` — both dialogs receive that list, and the create form's default branch comes from it. The server remains the boundary; this is DR-SCOPE-01's rule ("never offer an act that cannot succeed") applied to the second role with a scoped write.


## 7. Consequences, and what stays open

- **`branch_admin` now holds two scoped capabilities** (`branch.manage`, `staff.manage`). That makes it the worked example for every future grant to a branch-scoped role: the capability enters the matrix, and the route that spends it confines the caller where the row is known.
- **The roster narrowed.** A branch administrator used to list the whole organisation's staff. It now lists its own branch's — and its own branch's only. This is a *reduction* of what that role could read, and it is the ruling's first clause; no screen in this frontend depends on the wider list for a branch administrator (`pages/staff.js` reads the same endpoint and renders whatever it returns).
- **The screen no longer offers an act the server refuses.** The create and edit dialogs receive `manageableBranches(...)`, so a branch administrator is offered its own branch rather than a list of branches whose requests would be `404`. The server is unchanged by that: hiding a select option is not an authorization boundary.
- **`VT-OPEN-3` is closed** by this decision and the implementing commit; the `VS-04` report records the closure in its §12 amendment.
- **`Q-3` and `Q-5` remain open.** A branch administrator still has exactly one branch per session.
- **Not `VERIFIED`**: no deployment and no browser. The evidence is `TestClient` against `amsdp_test` plus the JS unit suite.

## 8. What this record does not authorise

No deployment, no migration, no seed, no DDL, no reset, and no database work against `amsdp`. No capability beyond `staff.manage` for `branch_admin`, and no widening of it beyond the caller's own branch. It does not authorise `VS-05`, and it does not accept `VS-02`, `VS-03` or `VS-04` — acceptance remains the Product Owner's act.

## 9. Governance and skill compliance

- **Applicable governance (`.clinerules` §4):** authentication/RBAC (`saas-auth-and-authorisation.md` as adapted, Business Rules §7–8, `common/permissions.py`, `common/auth.py`); backend API endpoints (`saas-application-security.md`); multi-tenant and branch isolation (`saas-multitenant-data.md`, the fail-closed 404 rule of §3); audit and denials (`saas-observability.md`, `common/audit.py`, `common/denial_audit.py`); frontend mirror and gating (`saas-frontend-ux.md`, `frontend/lib/auth.js`, `frontend/lib/staff-policy.js`, `frontend/pages/staff.js`); documentation (§11, §12).
- **Skills:** **none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** the principal's organisation and branch come from the token, never the request body; a foreign branch or tenant is a non-disclosing `404`; the principal is never trusted from a payload; denials are recorded by the service-wide middleware; no secret appears in this record; nothing is claimed as run that was not run.
- **Level reached:** `IMPLEMENTED` · `TESTED`. **Not `VERIFIED`**, **not `ACCEPTED`**.

