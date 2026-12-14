# AMSDP `VS-04` Completion Report — staff, invitations, memberships and effective-dated scoped roles with history

**Version:** 1.0 · **Date:** 2026-12-13 · **Slice:** `VS-04` (task list §`VS-04`, `P1`–`P13`)
**Status:** **`READY FOR PO REVIEW`** — 7 of 7 acceptance criteria met
**Evidence level (`.clinerules` §7):** **`IMPLEMENTED` · `TESTED`** — **not `VERIFIED`** (nothing deployed, no browser
driven against a deployed build) and **not `ACCEPTED`**.

> **Amended 2026-12-14 — see §12.** `VT-OPEN-3` has been **decided** (PO decision `POB-34`): a branch administrator
> manages its own branch's staff. Both halves of criterion 4 are now proved over HTTP, and the evidence was re-run. The
> body below is preserved as written on 2026-12-13 except where §12 states a correction; the two figures it supersedes
> (the 15-test module and the fifteen-test frontend delta) are named there rather than silently overwritten.

> **Authorisation.** The Product Owner's batch instruction of 2026-12-13 to continue with `VS-03` and then `VS-04` without
> pausing for a separate `VS-02` acceptance decision (`AMSDP-AI-DELEGATION-LOOP-001`). `GATE-MIG` is per-migration and was
> engaged for the **dedicated test database only** — §7.1 states the one open item.

---

## §1 What the slice set out to prove

`P2`: an Org Admin invites a receptionist for branch X, schedules her to become a floor assistant from a stated instant,
and can afterwards show exactly who held which role, where, from when and until when (`POB-09`–`POB-12`, `POB-18`,
`POB-21`, `POB-23`).

## §2 Acceptance criteria — result

| # | Criterion (`P7`) | Where it is proved | Result |
|---|---|---|---|
| 1 | A second active operational role for the same person in the same organisation is rejected deterministically, proved at constraint level **including a concurrent attempt** | `test_a_second_active_operational_role_is_refused` (route, 409), `test_the_partial_unique_index_itself_refuses_a_second_slot_holder` (raw insert → `IntegrityError`), `test_two_concurrent_immediate_assignments_admit_exactly_one` (two threads → exactly one 201, one 409, one slot holder) | **PASS** |
| 2 | A scheduled assignment is inactive at *t−1s* and active at *t* | `test_a_scheduled_change_is_inactive_at_t_minus_one_second_and_active_at_t` — `settle_assignments(now=t−1s)` activates nothing and the person's role is unchanged; `settle_assignments(now=t)` activates exactly one, ends the predecessor at *t* and moves the person's role | **PASS** |
| 3 | After a change the previous assignment rows are readable **and unmodified** — row count and per-row values compared before and after | `test_history_rows_are_unmodified_by_a_later_change` — every history column is snapshotted before the change and compared for equality afterwards; the count grows by exactly three (`created`, `ended`, `activated`) and no assignment row is deleted | **PASS** |
| 4 | A branch-scoped role cannot read or write another branch: `404` plus a denial audit row | **Amended 2026-12-14 (§12):** with `POB-34` granting `staff.manage`, both halves are live — `test_a_branch_admin_cannot_read_another_branch_over_http` (read), `test_a_branch_admin_administers_staff_in_its_own_branch` (write inside its branch), `test_a_branch_admin_cannot_touch_another_branch_however_it_is_named` (seven refusals incl. payload scope), `test_an_org_admin_administers_staff_across_branches_of_its_organization`, `test_neither_role_can_cross_the_organization_boundary`. As written on 2026-12-13 the write half was `test_the_scope_rule_confines_a_staff_manager_to_its_own_branch`, proved at the rule because the capability gate answered `403` first | **PASS** |
| 5 | A staff member without a mobile number can be created and can operate whenever verification is available | `test_a_staff_member_without_a_mobile_number_can_be_created_and_sign_in` — the invitation carries no mobile, the accepted user has `mobile IS NULL`, and `POST /api/v1/staff/login` returns a token | **PASS** |
| 6 | Two staff hold the same role simultaneously without a false uniqueness error | `test_two_staff_hold_the_same_role_simultaneously` — two receptionists, two slot holders: the rule is per person, not per role | **PASS** |
| 7 | A person in two organisations is shown the active organisation explicitly, and cannot act in the other by accident | `test_a_person_in_two_organisations_is_shown_the_active_one` — `GET /api/v1/staff/me/context` names the token's organisation as active and lists the other; a tenant-scoped read against the other organisation with this token is `404` | **PASS** |

Two properties the slice states in prose are also pinned: an invitation reports `delivery: "channel_unavailable"` rather
than a fabricated success (`test_an_invitation_reports_the_channel_as_unavailable_and_stores_only_a_hash`), and a token
cannot be redeemed twice (`test_a_token_cannot_be_redeemed_twice`).

## §3 Data and schema

**Migration `c4e7a1b93f28_add_staff_invitations_and_role_assignments.py`**, `down_revision = 'b7f3c1a90d24'`.
Forward-only and idempotent; `downgrade()` drops exactly what `upgrade()` created.

| Table | Purpose | Constraint that does the work |
|---|---|---|
| `staff_invitations` | one invitation, its role and branch, the **SHA-256** of a one-time token, `status`, `expires_at`, `delivery_status` | `uq_staff_invitation_token` (one hash, one token) and `uq_staff_invitation_org_username` |
| `staff_role_assignments` | the effective-dated state machine: `scheduled` → `active` → `ended` | **`uq_staff_one_operational_role`** — `UNIQUE (staff_user_id, organization_id) WHERE occupies_slot IS TRUE`; `ck_staff_assignment_window` (`effective_to > effective_from`) |
| `staff_role_assignment_history` | append-only record of every transition, denormalised so it survives later state changes | no update, no delete, ever — a correction is a new row |

**Why two tables rather than one.** A single table cannot be both the projection that answers *"who is on duty now"* and
an immutable record: closing a tenure necessarily moves something. The slice's `P12` (append-only history, corrections as
new rows) and `P7.3` (previous rows unmodified) are satisfied together by keeping the *history* append-only and letting
the state machine carry a lifecycle that is itself fully recorded. The history table is what "retained history" means;
the state machine's historical columns — person, organisation, role, scope, branch, doctor, `effective_from` — are written
once and never rewritten.

**Why a stored slot instead of an exclusion constraint.** "At most one active operational role per person per
organisation, over time" is naturally a PostgreSQL exclusion constraint, but that needs `btree_gist`, and this platform
does not install extensions to enforce a business rule. The slot is therefore a stored fact, settled by an explicit,
idempotent step, and defended by a **partial unique index** — so two concurrent activations are decided by the database.
`settle_assignments` documents the flush it needs: both changes are pending in one transaction and the index is evaluated
per statement, so the slot must be released before it is re-claimed (§6 records that failure).

## §4 Security, tenancy and audit (`P9`)

| Requirement | How it holds |
|---|---|
| Scope is always server-derived | The organisation comes from the token; `_managed_user` and `_branch_for` compare the row's tenant and branch with the token, and answer the non-disclosing `404` an unknown id gets |
| A tenant cannot flip its own managed classification | `managed` is written by onboarding only (`VS-03`); no route in this slice writes it, and `OPERATIONAL_ROLES` excludes `org_admin`/`super_admin` outright |
| Denials are audited | The identity service's denial middleware records every `403`/`404`/`422`; the branch-negative test waits for the row to appear rather than assuming it |
| Invitation tokens are single-use, expiring and never logged | Only a SHA-256 is stored; acceptance locks the row and re-checks `status`; `expires_at` is enforced at acceptance; the raw token appears once, in the issuing response, and in no log, audit event or report |

## §5 One finding a reviewer must rule on — `VT-OPEN-3` ( **CLOSED 2026-12-14 by `POB-34`** — see §12 )

The text below is preserved as written on 2026-12-13, before the Product Owner's ruling. **`VT-OPEN-3` was decided on
2026-12-14** (`POB-34`): a branch administrator manages staff **inside its own branch only**. The write confinement is no
longer defence in depth — it is the reached boundary, proved over HTTP in §12.

`VS-04` `P3` names the **Branch Admin (own branch)** as a staff-administration actor, but the current matrix gives
`branch_admin` only `staff.read` — `POB-32` deliberately withheld `staff.manage`. So today a branch administrator cannot
invite or assign at all: the capability gate answers `403` before scope is consulted. Two consequences, both stated
rather than papered over:

* the branch confinement of the **read** is live and proved over HTTP (criterion 4, first half);
* the branch confinement of the **write** is, at present, **defence in depth** — proved by calling the route with a
  principal that holds `staff.manage` and carries a branch, exactly as `VS-02` proved its branch-write check.

Whether a branch administrator *should* administer its own branch's staff is a **Product Owner permissions decision**,
not a defect. It is recorded here as **`VT-OPEN-3`** and is not assumed either way.

## §6 Evidence — commands and real results

All database work was a `pytest` run against the **dedicated test database** `amsdp_test` on the Ubuntu host, as
`amsdp_test_runner`. The migration was applied as the database owner through the documented test-database path.

| # | Run | Result |
|---|---|---|
| 1 | `. _tools/amsdp_test_db_env.ps1 -DbUser amsdp` then `alembic upgrade head` | `Running upgrade b7f3c1a90d24 -> c4e7a1b93f28` — `amsdp_test` only |
| 2 | `pytest tests/test_staff_invitations_and_roles.py -q` (new module, 15 tests) | **15 passed, 0 failed** (20.06 s) after three corrections (§7) |
| 3 | Independent read of the database (psycopg2, no product code) | `CREATE UNIQUE INDEX uq_staff_one_operational_role ON public.staff_role_assignments USING btree (staff_user_id, organization_id) WHERE (occupies_slot IS TRUE)`; `alembic_version = c4e7a1b93f28`; three new tables present |
| 4 | `alembic check` | The **same pre-existing** drift as before this slice (`voice_packs`, `announcement_platform_config`, two nullability mismatches, `idx_rate_bucket_window`); **no** drift for the three new tables |
| 5 | `frontend && npm test` | **1106 tests: 1104 passed, 2 skipped, 0 failed**, exit 0 — 15 more than the 1091 after `VS-03`, i.e. exactly the new `staff-roles` module |
| 6 | `frontend && node --test tests/staff-roles.test.mjs` | **15 passed** (after one correction, §7) |

## §7 Failures the work produced, and what each one changed

Recorded because a run that only ever passes is a run nobody watched.

1. **`NameError: PERMISSIONS is not defined`** — the module imported `can_grant_role` but not the catalogue it validates
   against. 13 tests failed at once, which is the whole module; the import was added. A pure `ImportError` at request
   time is exactly why the route-level tests exist.
2. **A unique violation inside `settle_assignments`** — the holder was ended and the new row activated in one flush, and
   SQLAlchemy sent the `SET occupies_slot = TRUE` first, so the partial index refused it as a second holder. The fix is an
   explicit `session.flush()` between releasing and claiming the slot, with the reason recorded in the code: this is the
   constraint doing its job on an ordering mistake, not a defect in the rule.
3. **The person's role did not move when a scheduled change settled** — `settle_assignments` updated the assignment rows
   but not `staff_users.role`, so a settled change granted nothing. Fixed in the settle step, which is where a change
   becomes true.
4. **`validateChange` reported two problems for one unknown role** — "unknown" and "above your level". Changed to report
   one, because the second sentence would send an administrator looking for a permission they may hold.

No expectation was weakened; in cases 3 and 4 the behaviour was made stricter (the role now really moves; the message is
no longer misleading).

## §8 What this report does not claim, and what stays open

1. **`GATE-MIG` for `amsdp` is open.** Both new revisions (`b7f3c1a90d24`, `c4e7a1b93f28`) are applied to `amsdp_test`
   and to nothing else. `amsdp` reports **`d1a4c7e92b38`** — read read-only from the host during this cycle — and has
   **not** been migrated, seeded or reset; a deployment that needs either revision must stop and ask (`.clinerules`
   §15.3).
2. **Not `VERIFIED`.** Nothing was deployed; no browser was driven against a deployed build; `next build` was not run for
   this slice.
3. **`VT-OPEN-3`** (§5) — **CLOSED 2026-12-14 by `POB-34`**; the ruling and its evidence are in §12. It was an open
   Product Owner decision, not a defect.
4. **No cancellation endpoint.** A scheduled assignment can be superseded by a later scheduled assignment, but there is
   no route that cancels one outright. `status` already carries `cancelled` so the state exists; the endpoint does not.
   Stated because `P4` talks about changes, not about withdrawals.
5. **`settle_assignments` runs on read and on write in this slice**, not on a timer. A deployment needs a scheduled call
   (or a settle-on-read at the authorisation boundary) before a change is guaranteed to become effective for a person who
   never opens this screen. That is an operational gap, and it is named rather than hidden.
6. **No deployment** was made. `.clinerules` §15 permits a routine one; it was not needed for the slice to be reviewable.

## §9 Governance and skill compliance (`.clinerules` §2 step 11, §6)

| Item | Evidence |
|---|---|
| Documents read before coding (§12) | `docs/governance/AMSDP_Docs_Index_V1.0.md` (implementation/decision tables, Revisions 179–186); `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4 and §`VS-04`; `docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` (`D-03`, `C-03`); the `POB-21` reconciliation rows; `docs/implementation/AMSDP_VS-03_Completion_Report_V1.0.md` for the membership it builds on; `backend/common/permissions.py`, `common/auth.py`, `common/audit.py`, `common/denial_audit.py`, `identity/main.py`, `identity/routes.py`, `tests/amsdp_test_support.py`; `frontend/lib/auth.js`, `lib/staff-policy.js`, `lib/i18n.js`, `pages/staff.js`, `components/AppShell.js`, `components/ui/Alert.js`; register §126–§127 as the entry format |
| Governance domains applied (§4) | Backend API; auth/authorisation and RBAC; multi-tenant data; database schema and migrations; audit; frontend UX, a11y and i18n; documentation |
| Skills | **None installed.** None claimed. Governance documents used instead, as §5 requires |
| §3 non-negotiables | No token or secret stored, logged or committed; scope from the token only; cross-branch and cross-tenant are `404`; one tenant key; denials recorded; forward-only idempotent migration; no capability claimed that was not run |
| §7 evidence standard | `IMPLEMENTED` · `TESTED` (15 named backend tests and 15 frontend tests pass in this tree). Not `VERIFIED`, not `ACCEPTED` |
| §13.5 database safety | The module uses `purge_org` and ran only against `amsdp_test` through the three-key guard and the least-privilege role |
| §14 publication | Two commits, staged by path, diff reviewed, credential scan over staged content; SHAs in §11 |

## §10 Files touched

| File | Change |
|---|---|
| `backend/common/models.py` | **new** `StaffInvitation`, `StaffRoleAssignment`, `StaffRoleAssignmentHistory` |
| `backend/alembic/versions/c4e7a1b93f28_add_staff_invitations_and_role_assignments.py` | **new**, idempotent, forward-only |
| `backend/identity/staff_admin.py` | **new** — invitations, acceptance, effective-dated assignments, settlement, multi-organisation context |
| `backend/identity/main.py` | mounts the staff-admin router |
| `backend/tests/test_staff_invitations_and_roles.py` | **new**, 15 tests for the seven criteria |
| `frontend/lib/staff-roles.js` | **new** pure helpers (ladder mirror, Dhaka conversion, state reading) |
| `frontend/pages/staff-roles.js` | **new** staff-roles screen |
| `frontend/lib/i18n.js` | 24 keys × 2 locales |
| `frontend/tests/staff-roles.test.mjs` | **new**, 15 tests |
| `backend/common/permissions.py`, `backend/identity/main.py`, `backend/identity/routes.py` | **amended 2026-12-14** — the `POB-34` grant and the branch confinement of the staff routes (§12) |
| `frontend/lib/auth.js`, `frontend/lib/staff-policy.js`, `frontend/pages/staff.js` | **amended 2026-12-14** — the mirror grant and the scope-filtered branch pickers (§12) |
| `docs/decisions/AMSDP_POB-34_Branch_Administrator_Staff_Management_Decision_Record_V1.0.md` | **new** — the decision record that closes `VT-OPEN-3` |
| This report; the register entry; Docs Index Revision 187 | documentation |

## §11 Publication

On `hackathon-mvp`, staged by path, the complete diff reviewed, and a credential scan over the staged content clean (no
private key, no `sk-` key, no DSN carrying a password, no `AKIA` id):

| SHA | Subject |
|---|---|
| `f0d6f9b` | `feat(vs-04)` — the three models, the migration, the staff-admin router and its mount, the backend test module, the staff-roles page and helpers, the i18n keys and the frontend test module |
| `6584030` | `docs(vs-04)` — this report, register §128 and Docs Index Revision 187 |

`git push` was a fast-forward and the remote was verified with `git ls-remote origin hackathon-mvp` after the push. The
register's §128 table records both SHAs; `6584030` is identified here rather than inside itself, because a commit cannot
contain its own hash. **No deployment followed the push.**

---

**Position.** `VS-04` is **`READY FOR PO REVIEW`** at 7 of 7 criteria. `VT-OPEN-3` was **decided on 2026-12-14**
(`POB-34`, §12) and is closed; one named operational gap remains (§8.5, settlement is not on a timer). `VS-02` and `VS-03`
remain at `READY FOR PO REVIEW`; none of the three is marked accepted, and no acceptance decision was requested or waited
for.

## §12 Amendment A-1 — 2026-12-14: `VT-OPEN-3` decided (`POB-34`), criterion 4 proved at both halves over HTTP

### §12.1 The decision

The Product Owner approved the staff-management boundary on 2026-12-14: a **Branch Admin manages staff only within the
branch assigned to it**; an **Org Admin manages staff across the whole organisation**; **server-side** authorisation and
tenant/branch scope enforce it; and frontend visibility is not a control. It is recorded as **`POB-34`** in
`docs/decisions/AMSDP_POB-34_Branch_Administrator_Staff_Management_Decision_Record_V1.0.md`, and that record is the
authority for everything in this amendment. **`VT-OPEN-3` is closed.**

### §12.2 What the inspection found, and what had to change

The slice had already written the scope checks and said so: `_branch_for` and `_managed_user` confined the invitation
and role-assignment routes, and `PATCH /api/v1/staff/users/{id}` carried a branch-scoped arm whose comment read *"it stays
here so that the rule is enforced where the write happens if staff management is ever delegated"*. The grant is that
delegation, so three gaps became real and were closed:

1. **`POST /api/v1/staff/users`** took the branch from the **body** and never compared it with the token. A branch
   administrator could have created a staff member in another branch of its own organisation. The branch is now resolved
   from the token, an unnamed branch defaults to the caller's own, another branch is the non-disclosing `404`, and a
   named branch must belong to the target organisation.
2. **`GET /api/v1/staff/users`** filtered by organisation only. `branch_admin` already held `staff.read`, so it could
   read the whole organisation's roster with `email` and `mobile`. It is now filtered to the caller's branch; a
   branch-scoped caller with no branch sees an empty list rather than the organisation.
3. **`GET /api/v1/staff/users/{id}/capabilities`** was tenant-scoped but not branch-scoped, and grants name branches. It
   is now branch-confined for a branch-scoped caller.

Capability grants and revocations stay **organization authority** (`_granting_authority`, `403`): a delegable capability
exists to cross exactly the boundary this role administers. `org.manage`, `org.create` and the platform capabilities stay
withheld, and `can_grant_role` still refuses a role at or above the caller's own.

### §12.3 Tests

`tests/test_staff_invitations_and_roles.py` is now **17 tests**. Criterion 4's two rule-level tests were replaced by four
HTTP tests: the branch administrator administers its own branch (invite, accept, schedule, read, edit, and an unnamed
branch defaulting to its own); it reaches nothing in the other branch **however the branch is named** — in the invitation
payload, in a role change, by targeting a person who belongs to it with its own branch in the payload, through the
roster, by creating into it, by editing that person, or by moving one of its own people out; the organization
administrator does all of it across branches; and neither role crosses the tenant boundary on any of those routes.
`identity/tests/test_staff_admin_surface.py` replaced its "cannot manage staff at all" test with a positive and a
negative, and `tests/test_role_coverage.py` moved `staff.manage` to the allowed column.

### §12.4 Evidence — the runs, as executed

Environment: `amsdp_test` on the Ubuntu host, from the Windows workstation through `_tools/amsdp_test_db_env.ps1` as
`amsdp_test_runner` (`AMSDP_TEST_MODE=destructive`). `amsdp` was read only: `alembic_version` = **`d1a4c7e92b38`**,
unchanged; nothing was migrated, seeded or dropped anywhere.

| # | Run | Result |
|---|---|---|
| 1 | `pytest tests/test_staff_invitations_and_roles.py -q` | **17 passed, 0 failed** (30.65 s) — first run on the changed code |
| 2 | `pytest identity/tests/test_staff_admin_surface.py identity/tests/test_capability_grants.py tests/test_staff_read_authorization.py appointment/tests/test_cross_branch_capability.py -q` | **65 passed, 0 failed** (100.10 s) |
| 3 | `pytest tests/test_role_coverage.py tests/test_security.py identity/tests/test_identity.py tests/test_org_create_authority.py tests/test_branch_read_authorization.py tests/test_onboarding_provisioning.py organization/tests/test_vs02_organization_profile_and_facility.py -q` | **1 failed, 224 passed** (178.86 s) — the failure is §12.5; after the correction, that class alone: **12 passed** (27.72 s) |
| 4 | Final combined run on the published tree — the 14 modules above plus `tests/test_e2e.py`, `tests/test_platform_admin.py`, `tests/test_vs01_criterion3_forged_tenant_inputs.py` | **338 passed, 0 failed** (382.27 s) |
| 5 | `frontend && npm test` | **1109 tests: 1107 passed, 2 skipped, 0 failed**, exit 0 |
| 6 | The five touched frontend modules alone | **58 passed** |
| 7 | `frontend` mirror test | green — the JS matrix still equals the Python matrix entry for entry |

### §12.5 The one failure, and what it changed

`organization/tests/test_vs02_organization_profile_and_facility.py::TestStructuralWriteScope::test_the_matrix_grants_the_branch_tier_no_organization_power`
failed, asserting `staff.manage` was refused to `branch_admin`. That is the `POB-32` pin doing exactly what its docstring
promised — *"a later widening is a decision rather than a quiet edit"*. The decision is `POB-34`, so the assertion was
updated to it: `staff.manage` is now asserted **granted**, with the routes that confine it named in the test, and
`org.manage` / `org.create` / `platform.admin` / `platform.cross_org` remain in the refused list. The test was not
deleted and no expectation was weakened.

### §12.6 Frontend

`frontend/lib/auth.js` gained `staff.manage` for `branch_admin` (the mirror is compared with the Python matrix by
`permissions-mirror.test.mjs`, so it had to move in the same commit). `frontend/lib/staff-policy.js` gained
`manageableBranches(branches, { organizationWide, ownBranchId })`, and `pages/staff.js` now passes that filtered list to
both the create and the edit dialog and takes the create form's default branch from it — so a branch administrator is
offered the branch it may actually use, rather than one whose request the server answers `404`. That is DR-SCOPE-01's
rule; the server remains the boundary.


### §12.7 What this amendment does not claim, and what stays open

1. **`GATE-MIG` for `amsdp` is still open.** No schema change was needed for this decision — the three `VS-04` tables
   already exist — so no migration was prepared, run or stamped, and `amsdp` remains at `d1a4c7e92b38`.
2. **Not `VERIFIED`.** Nothing was deployed and no browser was driven; `next build` was not run. The evidence is
   `TestClient` against `amsdp_test` plus the JS unit suite.
3. **Not `ACCEPTED`.** Acceptance is the Product Owner's act; this amendment is the agent's record of the PO's decision.
4. **Two earlier gaps remain exactly as §8 states them:** there is no cancellation endpoint for a scheduled assignment
   (§8.4), and `settle_assignments` runs on the role routes rather than on a timer (§8.5), so a scheduled change is not
   guaranteed to take effect for a person who never opens the screen. Neither is changed by `POB-34`.
5. **`/staff-roles` and `/onboarding` are still not linked from `AppShell.js`** (`GATE-PROTECTED-FE`); unchanged.

### §12.8 Publication

On `hackathon-mvp`, staged by path, the complete diff reviewed, and a credential scan over the staged content: the only
match was the **pre-existing** synthetic test-account password constant in the test module (a context line, not an
addition) — no private key, no provider key, no DSN carrying a password.

| SHA | Subject |
|---|---|
| `58efe2a` | `feat(pob-34)` — the matrix grant, the branch confinement of the four staff routes, the rewritten and new tests, the mirror and the scope-filtered pickers |
| `docs(pob-34)` | this amendment, the decision record, register §129 and Docs Index Revision 188 — its SHA is recorded in register §129.8, because a commit cannot contain its own hash |

The `feat` commit was **amended once before it was pushed** (a PowerShell here-string artefact had put a UTF-8 BOM at the
start of the message); the published `58efe2a` is the clean commit, nothing was force-pushed, and no published history was
rewritten. `git push` was a fast-forward and the remote head was verified with `git ls-remote origin hackathon-mvp`.
**No deployment followed the push.**

