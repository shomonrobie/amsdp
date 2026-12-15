# AMSDP — `VS-04-FU-01` Implementation Report: Scheduled Role Operations and Staff Workflow Integration (backend and permitted frontend)

**Version:** 1.0 (revised 2026-12-15 — PO review correction `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`, see **§11**) · **Date:** 2026-12-14
**Status:** **`IMPLEMENTED · TESTED — READY FOR PO REVIEW`** — **not `VERIFIED`, not `ACCEPTED`**; the PO review
**correction is applied and re-tested (§11)** and the package is returned for PO review — this report accepts nothing
**Evidence level (`.clinerules` §7):** `IMPLEMENTED · TESTED`. No deployment and no browser run were performed, so
the `VERIFIED` criteria (§8) are **not** met; acceptance (`GATE-PO-ACCEPT`) is the Product Owner's.
**Where written:** `docs/implementation/` (`.clinerules` §11).
**Authority:** the Product Owner's instruction of 2026-12-14 authorising `VS-04-FU-01` on the basis of the preparation
package (`docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md`),
with these answers recorded and followed, **and** the Product Owner's review correction of 2026-12-15
(`AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`, §11): the effective-time invariant now gates `active` and `scheduled`
rows alike, the one controlled instant is shared by settlement and resolution, and the published `VS-04`
never-early assertion was kept (and strengthened), never weakened:

| Question | Decision followed |
|---|---|
| `O-VS04FU01-1` | **Yes** — the token's `role` claim is advisory; the database decides the effective role on every request |
| `O-VS04FU01-2` | **C1** — the switched-session branch claim is retained and validated against current effective authorization on **every** request (no C2, no 12-hour lag) |
| `O-VS04FU01-4` | Sweep every **30 s**; **no** per-activation audit event (the history row is the record); structured logging plus a failure/staleness signal; the loop survives failures; readiness is **not** failed by staleness |
| `O-VS04FU01-5` | `effective_role` in the role-assignment GET is computed by the **same resolver** the auth boundary uses; existing field meanings are unchanged |
| `O-VS04FU01-6` | Only a **`scheduled`** assignment may be cancelled; an active assignment cannot be cancelled early |
| `O-VS04FU01-7` | The `/staff-roles` screen carries a **Cancel** control on a `scheduled` row only |
| `O-VS04FU01-8` | A disabled staff member's due assignments still settle; authorization still denies them; reactivation re-evaluates the current assignment |
| `O-VS04FU01-10` | **`Q-3` and `Q-5` remain `CARRIED — NOT CLOSED`**; no multi-branch non-doctor scope, no new assignment tables, no grant-only cross-branch access, no travel-time/conflict logic |
| `GATE-PROTECTED-FE` | **NOT passed** for `frontend/components/AppShell.js` and `frontend/pages/public/index.js` — **not edited**; the exact required changes are stated in §6 |

**Constraints confirmed and kept:** no schema change, no Alembic revision, no new dependency, no new container or
service, no seed, no `.env`/credential change, no change to `amsdp` or `amsdp_demo`, no `VS-05`, no deployment, no
change to `frontend/pages/login.js` (protected, untouched), no protected-file edit.

---

## 1. What was delivered

| File | Change |
|---|---|
| `backend/common/role_resolution.py` | **new** — the one shared, tenant-scoped effective-role resolver (`effective_assignment`, `resolve_effective_role`, `RoleResolutionError`) |
| `backend/common/auth.py` | `get_current_user` **and** `get_optional_user` both build the principal through one shared `_resolve_principal` helper; `SWITCHED_BRANCH_CLAIM`, `is_organization_wide_role`, `_session_branch`; the old doctor-only branch check is generalised into `_session_branch` |
| `backend/identity/staff_admin.py` | `settle_due_assignments()` sweep pass; `POST …/role-assignments/{assignment_id}/cancel`; `AssignmentCancel`; GET `effective_role`/`effective_branch_id` from the resolver; `settle_assignments` row-lock (`FOR UPDATE`) against the cancel race |
| `backend/identity/settlement.py` | **new** — `SettlementSweep`: lifespan-managed 30 s loop, guarded against failure, structured log line per non-zero pass, staleness/failure status |
| `backend/identity/main.py` | lifespan starts/stops the sweep; `install_health(..., extra_ready=…)` publishes `role_settlement` beside readiness; the branch-switch token gains `switched_branch: True` |
| `backend/common/health.py` | optional `extra_ready` callable merged into the readiness body; never changes the 503 decision |
| `backend/common/operating_branch.py` | comment only — names `_session_branch` instead of the removed helper |
| `frontend/lib/staff-roles.js` | `canCancelAssignment(row)` (pure rule) and `cancelPath(userId, assignmentId)` |
| `frontend/pages/staff-roles.js` | an assignments table with a **Cancel** control rendered only for `staff.manage` on a `scheduled` row; `409` → conflict message; success only after the request resolves |
| `frontend/lib/i18n.js` | four keys in **both** `bn` and `en`: `roleAssignmentsTitle`, `roleCancel`, `roleCancelledDone`, `roleCancelConflict` |
| `backend/tests/test_staff_invitations_and_roles.py` | 17 new tests (§7) |
| `backend/identity/tests/test_staff_admin_surface.py` | 1 new test — the `staff.manage` gate |
| `backend/tests/test_doctor_multibranch.py` | 3 new tests — the switched-session claim under C1 |
| `backend/tests/test_vs01_tenant_authorization.py` | the `V1-OPEN-1` test updated to the decided contract (see §7.4) |
| `frontend/tests/staff-roles.test.mjs` | 4 new tests (§7) |

**Not edited (protected, `GATE-PROTECTED-FE` not passed):** `frontend/components/AppShell.js`,
`frontend/pages/public/index.js`; `frontend/pages/login.js` (protected, no change proposed). `frontend/lib/auth.js`
untouched. No protected file was edited, staged or committed.

---

## 2. The resolver (`common/role_resolution.py`)

One definition, read by the auth boundary and by the role-assignment read route:

| Situation for `(staff_user_id, organization_id)` at **now** | Answer |
|---|---|
| the table does not exist yet (pre-migration) or the pair has **zero** assignment rows | `(staff_users.role, staff_users.branch_id, "staff_record")` — the load-bearing fallback for onboarding-created `org_admin`s, platform provisioning, the demo seed and fixtures |
| rows exist; a **live** row (`active` **or** `scheduled`) has `effective_from <= now` | that row — **the instant decides, not the status column** (PO correction `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`, §11). An `active` row whose `effective_from` is still ahead does **not** apply; a due-but-unsettled `scheduled` row **does**, before any sweep |
| the greatest applicable `effective_from` decides | ordering is `effective_from DESC`, so a due successor beats the tenure it supersedes; an `active` **or** `scheduled` row **before** its `effective_from` is never applicable ("never early" — asserted for both statuses) |
| `ended` / `cancelled` rows | **never** apply — an ended tenure is not resurrected and a cancelled schedule never activates |
| rows exist but **no** interval applies (all ended/cancelled, or only rows whose instant is still in the future — `active` or `scheduled`) | raises `RoleResolutionError` — the caller **fails closed**; `staff_users.role` is **not** substituted |
| the query raises | error propagates — the caller fails closed |

Every query filters on `staff_user_id` **and** `organization_id` (the token's organisation at the auth boundary; the
managed user's organisation in the read route). No other tenant column exists or was introduced (`.clinerules` §3).

## 3. The authorisation boundary (`common/auth.py`)

* `get_current_user` and `get_optional_user` both call **one** helper, `_resolve_principal(session, user, payload)`,
  so the two dependencies cannot disagree about the same person. `RoleResolutionError` becomes `403
  "role could not be resolved"` in `get_current_user` and *no principal* (`None`) in `get_optional_user` — the
  fail-closed answer for each.
* The token's `role` claim is **advisory**; the principal's `role` is the resolved one. Capability grants and doctor
  assignments continue to be loaded **per request** as before (`_load_capability_grants`,
  `_load_assigned_doctor_ids`) — untouched.
* **C1 branch:** the issuer writes `switched_branch: True` **only** in `POST /api/v1/staff/session/branch`.
  * No switched claim → `branch_id` is the **effective assignment's** branch (the staff record's on the fallback);
    the token's `branch` claim cannot drag a session back.
  * A switched claim → the chosen branch is honoured **only while it remains inside the caller's current permitted
    set** (`common.branch_scope.permitted_branches`, with `organization_wide` from the shared
    `is_organization_wide_role`), re-validated **on every request**; otherwise `403 "branch not permitted"`.
    DR-WORK-03's doctor branch picker therefore still works, and deactivating the doctor's branch assignment ends
    the switched session on the very next call (the pre-existing tests stay green and new ones pin the claim).
  * A non-doctor's permitted set is the single branch they hold, so a switched claim to another branch is refused —
    `Q-3` is not smuggled in.
* `AuthContext.is_organization_wide` now delegates to `is_organization_wide_role(self.role)` (one definition).

## 4. The settlement sweep (`identity/settlement.py`, `identity/main.py`, `identity/staff_admin.py`)

* `settle_due_assignments()` selects `status = 'scheduled' AND effective_from <= now()` — the
  `idx_staff_assignment_due (status, effective_from)` query — groups by `(organization_id, staff_user_id)` and calls
  the existing, idempotent `settle_assignments` **once per pair in its own session/transaction**. A failure is rolled
  back, counted and logged; the pass continues. A missing table (pre-migration) is a no-op.
* `settle_assignments` now reads the due rows `FOR UPDATE`: PostgreSQL re-evaluates `status = 'scheduled'` on the
  locked row version, so a row **cancelled** while settlement waits is skipped instead of being promoted; the
  existing `IntegrityError` retry and the partial unique index still arbitrate request/timer races.
* `SettlementSweep` runs in the app **lifespan** (started on startup, cancelled and awaited on shutdown). Interval
  default **30 s** (`AMSDP_ROLE_SETTLEMENT_INTERVAL_SECONDS`, clamped 1–3600). One structured log line per non-zero
  pass (`pairs`, `activated`, `failures`, `duration_ms`); a failing pass logs a traceback and increments
  `consecutive_failures` without killing the loop. **No audit row** is written per automatic activation — the
  append-only history row is the record.
* **Staleness signal:** `GET /health/ready` carries `role_settlement: {running, interval_seconds, last_success_at,
  consecutive_failures, failing, stale}` beside `{status, service}`. It contains counts and timestamps only and it
  **never** turns readiness into a 503 (`O-VS04FU01-4`).

## 5. The cancel route and the read route (`identity/staff_admin.py`)

`POST /api/v1/staff/users/{user_id}/role-assignments/{assignment_id}/cancel` — optional body `{"reason": "…"}`:

1. `staff.manage` via `require_permission` — refused `403` **before any row is loaded** (an unknown person and an
   unknown assignment are `403` too, so the refusal is not an existence oracle); unauthenticated is `401`.
2. `_managed_user` decides the tenant and branch boundary (another tenant, another branch for a branch-scoped caller,
   or an unknown person → non-disclosing `404 "not found"`, recorded by the denial middleware).
3. The assignment is looked up **inside** that scope — it must belong to that person **and** that organisation; an
   assignment id of another person is the same `404` body.
4. The row is read `FOR UPDATE`; `status != "scheduled"` → `409 "only a scheduled assignment can be cancelled"` with
   no history row and no audit row. The winner sets `status = "cancelled"`, keeps `occupies_slot = False`, appends
   **one** `cancelled` history row (actor + optional reason) and **one** `staff.role_assignment_cancelled` audit
   event (before/after, actor, reason); every earlier history row is byte-identical. Response: `_assignment_dict`.
5. A cancelled row never activates: `settle_assignments` selects only `scheduled` rows.

`GET …/role-assignments` now computes `effective_role` and `effective_branch_id` with **the same resolver**; when the
history exists but no interval applies they are `null` (an unresolved answer, never the stale staff record). Field
names and all other fields are unchanged.

## 6. Frontend — what was done, and the exact protected-file changes NOT made

### 6.1 Done (files not named by the gate)

* `frontend/lib/staff-roles.js`: `canCancelAssignment(row)` — true only for `row.status === 'scheduled'` (false for
  `active`, `ended`, `cancelled`, `null`); `cancelPath(userId, assignmentId)`.
* `frontend/pages/staff-roles.js`: a "Role assignments" table (role, status, effective at, cancel) beside the
  history; the **Cancel** button is rendered only when `mayManage && canCancelAssignment(row)`; it POSTs to the new
  route, reports `409` with the conflict sentence, claims success only after the request resolves, and reloads.
* `frontend/lib/i18n.js`: `roleAssignmentsTitle`, `roleCancel`, `roleCancelledDone`, `roleCancelConflict` in **both**
  `bn` and `en`.

### 6.2 NOT done — `GATE-PROTECTED-FE` not passed. Exact required changes:

**`frontend/components/AppShell.js`** (protected; named by the gate):

1. In `NAV` (the array at lines 14–76), immediately after the `/staff` entry
   (`{ href: '/staff', perms: ['staff.manage'], key: 'staff' },`, line 27), add:
   `{ href: '/staff-roles', perms: ['staff.manage'], key: 'staffRoles' },`
2. Add the top-level key `staffRoles` to **both** `bn` and `en` in `frontend/lib/i18n.js` (the nav renders
   `tIn(locale, n.key)`, so the key must be top-level — e.g. bn `staffRoles: 'স্টাফের ভূমিকা'`, en
   `staffRoles: 'Staff roles'`). Not added, because it is part of the same protected change.
3. An `AppShell` nav assertion in `frontend/tests/` that enumerates the nav for a role may need updating **to** this
   decision (preparation package R4) — predicted, not yet observed, because the entry is not added.

**`frontend/pages/public/index.js`** (treated as protected under `O-VS04FU01-9` until the Product Owner says
otherwise):

1. In the hero `.pub-actions` block (lines 25–29), below the three existing anchors (after line 28), add one CTA:
   `<a className="pub-btn pub-btn-secondary" href={'/onboarding?lang=' + locale}>{t('pubOnboardingCta')}</a>`
2. Add `pubOnboardingCta` to **both** language blocks of `frontend/lib/public/content.js` (beside
   `pubExploreFeatures`/`pubRequestDemo`, lines ~29–31 and ~171–173) — e.g. bn `pubOnboardingCta: 'প্রতিষ্ঠান খুলুন'`,
   en `pubOnboardingCta: 'Open your organisation'`. Not added, as it belongs to the protected change.
3. The source-contract test for the CTA in both languages (preparation package §8.1 #15) was **not written**, because
   the anchor it would assert cannot exist until the page is edited.

**`frontend/pages/login.js`**: protected; **no change proposed or made** (`O-VS04FU01-3` chose the public landing
page). `frontend/lib/auth.js`: untouched — no capability was added.

---

## 7. Tests — what was run, with real results

**Environment.** Backend suites ran from Windows against the **dedicated test database** `amsdp_test` on
`192.168.68.108:5433` as the least-privilege role `amsdp_test_runner`, through
`_tools/amsdp_test_db_env.ps1` (which sets `AMSDP_TEST_MODE=destructive`, the target and the confirm key); the probe
printed `connected database = amsdp_test; role = amsdp_test_runner; alembic revision = c4e7a1b93f28`. `amsdp`,
`amsdp_demo`, `postgres` were never opened (`.clinerules` §13.5). Frontend: `cd frontend && npm test`.

### 7.1 New tests

`backend/tests/test_staff_invitations_and_roles.py` — **19 new tests** (module total **36 passed**, 145.69 s — the
2026-12-15 figure; **§11** adds tests 18–19 and puts tests 1 and 12 on one controlled instant):

| # | Test | Property |
|---|---|---|
| 1 | `test_a_scheduled_change_is_effective_for_an_existing_token_at_t` | prep §8.1 #1 — a token issued before the change reports the old role before the instant and the new role at it, with no sweep and no re-sign-in. **§11:** one controlled instant (*t−1s* then *t*); the resolver does not settle the row and the `role-assignments` GET reports the *old* role at *t−1s* |
| 2 | `test_the_effective_role_falls_back_when_no_assignment_exists` | #2 — the staff-record fallback |
| 3 | `test_an_ended_tenure_does_not_fall_back_to_the_stale_role` | #3 — fail closed, never the stale `staff_users.role` |
| 4 | `test_the_effective_role_is_scoped_to_the_token_organization` | tenant scope — another tenant's row for the same person is never read |
| 5 | `test_both_auth_dependencies_resolve_the_same_effective_role` | R2 — `get_current_user` and `get_optional_user` agree |
| 6 | `test_the_role_assignment_read_reports_the_resolved_effective_role` | `O-VS04FU01-5` — GET `effective_role`/`effective_branch_id` from the resolver |
| 7 | `test_the_settlement_sweep_activates_only_due_rows_and_is_idempotent` | #4 — only due rows, history as the routes write it, second pass activates nothing |
| 8 | `test_a_concurrent_sweep_and_settlement_admit_one_slot_holder` | #5 — two threads, one slot holder, one `activated` per tenure |
| 9 | `test_a_disabled_staff_member_still_settles_and_reactivation_re_evaluates` | `O-VS04FU01-8` — settles while disabled, `403` "account is not active", reactivation resolves the current assignment |
| 10 | `test_a_cancelled_scheduled_assignment_never_activates` | #6 — cancel, then make it due and sweep: still cancelled, role unchanged |
| 11 | `test_cancelling_an_assignment_that_is_not_scheduled_is_refused` | #7 — `409` for `active` and for an already-cancelled row; nothing written |
| 12 | `test_a_branch_admin_cancels_only_inside_its_branch` | #8 — `200` inside, `404` outside, denial recorded |
| 13 | `test_neither_role_can_cancel_across_the_organization_boundary` | #9 — both roles, another tenant → `404` |
| 14 | `test_an_unknown_assignment_id_is_a_404` | #10 — unknown id and another person's id are byte-identical `404` |
| 15 | `test_a_cancellation_appends_one_history_row_and_rewrites_none` | #12 — earlier rows byte-identical, one `cancelled` row with actor+reason, exactly one audit event |
| 16 | `test_a_settlement_that_wins_the_row_makes_the_cancel_a_409` | the settlement/cancel race — the loser writes no history and no audit row |
| 17 | `test_two_concurrent_cancellations_leave_one_cancellation` | status-guarded concurrency — `[200, 409]`, one history row, one audit event |
| 18 | `test_a_future_dated_active_row_does_not_apply_and_the_predecessor_stands` | **§11 (PO correction)** — an `active` row whose `effective_from` is still ahead decides nothing: the resolver, `/api/v1/staff/me/context` and the role-assignment read all answer the predecessor at *t−1s*, the successor at exactly *t*, and `staff_users.role` is untouched throughout |
| 19 | `test_a_due_unsettled_scheduled_row_applies_at_its_instant_without_the_sweep` | **§11** — one controlled instant: at *t−1s* the predecessor governs; at exactly *t* the due row decides while its status is still `scheduled` and `staff_users.role` is untouched |

`backend/identity/tests/test_staff_admin_surface.py` — `test_the_cancel_route_requires_staff_manage` (prep #11):
`403` for a caller without `staff.manage` even for unknown ids, `401` unauthenticated, and a holder of `staff.manage`
reaches the scope check (`404`).

`backend/tests/test_doctor_multibranch.py` — prep #13 (C1):
`test_a_switched_session_carries_the_validated_branch_claim`, `test_role_resolution_keeps_the_doctor_branch_after_a_switch`,
`test_a_branch_claim_without_a_switch_is_not_honoured`.

`frontend/tests/staff-roles.test.mjs` — 4 new tests: `only a scheduled assignment may be cancelled` (prep #17),
`the cancel path is the server route`, `the page offers the cancel control on a scheduled row only`,
`the cancel strings exist in both locales`.

**Not written, blocked by `GATE-PROTECTED-FE`:** prep #14 (the nav offers `/staff-roles` to `staff.manage` holders and
not to others), #15 (the public onboarding CTA in both languages), #16 for the **nav** label key. (The cancel keys
are in both locales and asserted.)

### 7.2 The one pre-existing test updated to the decided contract

`backend/tests/test_vs01_tenant_authorization.py::test_a_role_change_takes_effect_only_when_the_token_is_reissued`
pinned `V1-OPEN-1` — *the role claim governs until the token expires*. That is the exact behaviour the Product Owner
changed (`O-VS04FU01-1`), and the module itself said the question was the owner's, not a test's. It is now
`test_a_role_change_takes_effect_on_the_next_request_without_reissue`: the same already-issued token is refused
`403` after the demotion, a freshly issued token agrees, and restoring the record makes the **same** token work again
(nothing was revoked — the row changed). The module docstring records the closure. No assertion was weakened; the
name changed so it cannot contradict its assertion.

### 7.3 Regression suites run, with real results

| Command (from `backend/`, after the env script) | Result |
|---|---|
| `pytest tests/test_staff_invitations_and_roles.py -q` | **34 passed** in 125.16 s |
| `pytest identity/tests/test_staff_admin_surface.py tests/test_doctor_multibranch.py -q` | **48 passed** in 52.76 s |
| `pytest organization/tests patient/tests doctor/tests audit/tests -q` | **356 passed, 1 skipped** in 682.99 s |
| `pytest identity/tests tests/test_role_coverage.py tests/test_staff_read_authorization.py tests/test_security.py tests/test_platform_admin.py tests/test_vs01_tenant_authorization.py tests/test_vs01_criterion3_forged_tenant_inputs.py tests/test_doctor_multibranch.py tests/test_operating_branch_guard.py tests/test_denial_audit.py tests/test_doctor_scope_isolation.py tests/test_read_gate_declarations.py tests/test_service_import_modes.py -q` | **345 passed** in 332.02 s |
| `frontend && npm test` | **1,113 tests: 1,111 passed, 2 skipped (pre-existing), 0 failed** — +4 on the 1,109 measured before this work |

**Re-run after the 2026-12-15 PO review correction (§11), same environment, same test database:**

| Command (from `backend/`, after the env script) | Result |
|---|---|
| `pytest tests/test_staff_invitations_and_roles.py -q -k "inactive_at_t_minus_one_second or future_dated_active or due_unsettled or effective_for_an_existing_token or settlement_sweep_activates or read_reports_the_resolved"` | **6 passed**, 30 deselected in 13.53 s — the timing/boundary and resolver-reading tests first |
| `pytest tests/test_staff_invitations_and_roles.py -q` | **36 passed** in 145.69 s |
| `pytest identity/tests tests/test_role_coverage.py tests/test_staff_read_authorization.py tests/test_security.py tests/test_platform_admin.py tests/test_vs01_tenant_authorization.py tests/test_vs01_criterion3_forged_tenant_inputs.py tests/test_doctor_multibranch.py tests/test_operating_branch_guard.py tests/test_denial_audit.py tests/test_doctor_scope_isolation.py tests/test_read_gate_declarations.py tests/test_service_import_modes.py -q` | **345 passed** in 336.31 s |
| `pytest organization/tests patient/tests doctor/tests audit/tests -q` | **356 passed, 1 skipped** in 757.32 s |
| `pytest tests/test_staff_invitations_and_roles.py -q -k "inactive_at_t_minus_one_second or future_dated_active or due_unsettled or effective_for_an_existing_token"` (after the mutations below were removed) | **4 passed**, 32 deselected in 9.37 s — the restored tree answers as before |
| **Mutation checks (§11.4, temporary: applied after the module rows and then removed; the re-run row and both regression rows above were run on the restored tree, checked with `git diff --stat`)** | mutation "trust `active`": `1 failed, 1 passed` — the future-dated-`active` test fails (`'assistant' != 'receptionist'`), the criterion-2 test passes because its successor is `scheduled`; mutation "no instant gate at all": `4 failed` — every never-early test fails |

The frontend was **not** changed by the correction and `npm test` was **not** re-run on 2026-12-15; the 1,113 figure
above is the 2026-12-14 run.

Before any edit the same three-module baseline was **61 passed**. The first run of the auth regression set produced
**237 passed, 1 failed** — the `V1-OPEN-1` test described in §7.2; after updating it to the decision, the combined
run is **345 passed** with no failures. (One run of `staff_invitations_and_roles.py` during development failed because
the new `_make_due` helper set the scheduled instant *earlier* than the tenure it supersedes; settlement correctly
refused via `ck_staff_assignment_window`. The helper was corrected to use *now*, not the product code weakened.)

### 7.4 Not run — stated, not hidden

* The **whole** `backend/tests` directory was **not** run in this session (its historic pre-existing failure count is
  not re-measured here); `appointment/tests`, `queuing/tests`, `scheduling/tests` were **not** run either — they are
  the remaining services that import `common.auth`. The suites above are the widest set executed and include the
  §8.2 list except those three service trees.
* No **browser** run, no **deployment** (`VS-04-FU-02` — the two migrations on `amsdp` — is open, so the development
  host cannot show the feature yet), hence nothing is `VERIFIED`.
* The **mutation checks** of prep §8.4 were not executed on 2026-12-14. **On 2026-12-15 two mutations were executed**
  for the effective-time gate (§11.4) and both were detected; the remaining §8.4 mutations were not run.
* The protected-file tests named above were not written.

---

## 8. Evidence level and what is not claimed

| Label | Position |
|---|---|
| **`IMPLEMENTED`** | every file in §1 exists and is reachable; routes are mounted on the identity router |
| **`TESTED`** | the named tests in §7.1 pass in this tree on `amsdp_test` (§7.3), and the frontend suite is green |
| **`VERIFIED`** | **NOT met** — no deployment, no live API call on the host, no browser run |
| **ACCEPTED** | **NOT met** — `GATE-PO-ACCEPT` is the Product Owner's; this report does not claim it |

Nothing here claims the feature is demonstrable on the development/demo host: `amsdp` still lacks the `VS-04`
migration (`VS-04-FU-02`, open), so a routine deployment could not show the routes working yet. No migration, seed or
reset was performed or requested.

**Open questions carried unchanged:** `Q-3` (may a non-doctor work across branches?) and `Q-5` (is travel time
modelled?) remain **`CARRIED — NOT CLOSED`**. Nothing in this work decides them: the branch permit set for a
non-doctor is still the single branch on the staff record, and no conflict or travel-time concept exists.

## 9. Governance and skill compliance (`.clinerules` §2 step 11, §6)

**Governance documents applied (by §4 routing):** `docs/governance/AMSDP_Docs_Index_V1.0.md` (read first);
`docs/plan/AMSDP_VS-04-FU-01_…_Preparation_Package_V1.0.md` (§3.4, §4, §6, §7, §8.1, §9.1); the `VS-04` completion
report; `docs/product/AMSDP_Business_Rules_V1.0.md` §4–8 and the adaptation of
`ai_factory/docs/agent-rules/saas-auth-and-authorisation.md`, `saas-multitenant-data.md`, `saas-api-throttling.md`
(concurrency), `saas-observability.md` (audit + redaction), `saas-cicd-workflow.md` (git safety); the relevant source
opened in this session: `common/{auth,models,permissions,branch_scope,health,audit}.py`,
`identity/{main,models,routes,staff_admin}.py`, `identity/tests/test_staff_admin_surface.py`,
`tests/{amsdp_test_support,test_staff_invitations_and_roles,test_role_coverage,test_doctor_multibranch,test_vs01_tenant_authorization,test_operating_branch_guard}.py`,
`conftest.py`, `_tools/amsdp_test_db_env.ps1`, `frontend/{lib/staff-roles.js,lib/i18n.js,pages/staff-roles.js,pages/public/index.js,components/AppShell.js,tests/staff-roles.test.mjs,lib/public/content.js}`.

**Evidence the instructions were followed:** fail-closed `404` for cross-tenant/branch on the new route; `403`
capability gate before any row; denials recorded by the existing middleware (asserted); no secret read, printed or
written (the test-DB credential was read by the harness script only); no schema change; no new dependency; history
append-only (asserted byte-identical prefix); exactly one audit event per cancellation per operation; the tenant key
remains `organization_id`; the protected files were not touched; the test database was `amsdp_test` only.

**Skills:** **none installed** in this workspace (`.clinerules` §5, re-verified); none claimed. Where the §4 routing
table names a skill slot, the governance documents above were used instead.

**Deviations and notes, named:**
1. The preparation package placed the resolver in `identity/staff_admin.py`; `common/auth.py` cannot import the
   identity package, so the shared resolver lives in **`common/role_resolution.py`** (one definition; the identity
   route and the auth boundary both import it). Same rule, layering respected.
2. The sweep was placed in a new `identity/settlement.py` module imported by `identity/main.py` (the lifespan wiring
   itself is in `main.py`), keeping the loop and its observable state in one testable object.
3. **Corrected 2026-12-15 (§11).** The 2026-12-14 draft treated an `active` row as applicable **without** re-checking
   `effective_from <= now`. The Product Owner rejected that as `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`: an assignment
   must never become effective early. `active` and `scheduled` rows are now gated identically on
   `effective_from <= now`; the `VS-04` *t−1s / t* test was moved onto one controlled instant instead of being
   weakened, and the old concession is withdrawn.
4. The existing `V1-OPEN-1` test was updated and renamed to the decided contract (§7.2).
5. `tests/test_vs01_tenant_authorization.py`'s docstring sentence "It changes no behaviour" is now historical; the
   `V1-OPEN-1` bullet records the closure.

**Correction compliance (2026-12-15, §11).** Governance documents re-read for the correction: this report, register
§131, `docs/governance/AMSDP_Docs_Index_V1.0.md`, and the source opened in this session
(`common/{role_resolution,timeutil,models,auth}.py`, `identity/{staff_admin,settlement}.py`,
`tests/test_staff_invitations_and_roles.py`, `_tools/amsdp_test_db_env.ps1`). Non-negotiables honoured: the tenant
filter and the fail-closed rules were not changed; no secret read, printed or written; no schema change; no new
dependency; the protected files untouched; tests were run on `amsdp_test` only and no result is recorded that was not
measured. The two temporary mutations were removed, the tree verified (`git diff --stat`), and the four never-early
tests re-run green before the recorded regression rows. **Skills:
none installed**; none claimed. Deviations: none beyond the already-named ones — deviation 3 is withdrawn by the
correction.

**Unresolved / open:** `VS-04-FU-02` (migrations on `amsdp`) — needed to demonstrate on the host; `GATE-PROTECTED-FE`
for the two frontend files; `Q-3`, `Q-5`; the three service test trees and the whole `backend/tests` run not
executed; the `D-PICK-1` branch proposal untouched.

## 10. References

* Preparation package: `docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md`
* Acceptance that carried `VS-04-FU-01`: `docs/decisions/AMSDP_POB-35_VS-02_VS-03_VS-04_Acceptance_and_Follow_Ups_Decision_Record_V1.0.md`
* Execution register: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§131** (build, 2026-12-14) and **§132** (PO review correction, 2026-12-15)
* Docs Index: `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 190** (build) and **Revision 191** (PO review correction)
* `VS-04` report §8.4, §8.5, §12.7.4, §12.7.5; `VS-03` report §7.3; `DR-WORK-03` decision brief (`Q-3`, `Q-5`)

---

## 11. PO review correction — `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01` (2026-12-15)

**The correction, as instructed by the Product Owner.** The 2026-12-14 implementation had a hole: §2 and §9 deviation 3
treated an `active` row as applicable without re-checking `effective_from <= now`. The Product Owner rejected that:
*an assignment must never become effective before its `effective_from`, whatever the row status says.* The correction
also required (a) the tests to be driven from **one controlled instant** rather than the wall clock, and (b) the
published `VS-04` never-early assertion to be **kept, not weakened**.

### 11.1 What changed in the code

| File | Change |
|---|---|
| `backend/common/role_resolution.py` | `LIVE_STATUSES = ("active", "scheduled")`; new `now_utc()`; the loop **skips any status outside `LIVE_STATUSES`** and returns the first row (ordered `effective_from DESC`) whose `effective_from <= moment` — **identical gating for `active` and `scheduled`**. Module and function docstrings now state that *the instant decides, not the status column*, and name this correction |
| `backend/identity/staff_admin.py` | `_now()` returns `role_resolution.now_utc()`, so settlement and resolution share **one clock**; one `monkeypatch` of that function controls both |
| `backend/tests/test_staff_invitations_and_roles.py` | tests 1 and 12 moved onto the controlled instant (the `datetime.now(...)` wall-clock hack in `stored.effective_from = …` is gone); tests 18–19 added (§7.1) |

**Unchanged:** tenant scoping (the query filter is untouched), the zero-row fallback to `staff_users.role`, the
fail-closed `RoleResolutionError`, and the single shared resolver used by both auth dependencies and the
role-assignment read.

### 11.2 Consequence, stated rather than hidden

Eligibility is now read on the **process clock**. A settled row whose `effective_from` is ahead of that clock does not
apply until the clock reaches it. This is accepted deliberately: the AMSDP services run on one host and read one clock,
and the alternative — trusting the `active` status — is the hole this correction closes.

### 11.3 Tests and evidence

See §7.3's 2026-12-15 table for the exact commands and results (`6 passed` targeted, **36 passed** module,
**345 passed** auth regression, **356 passed, 1 skipped** service suites). The `VS-04` *t−1s / t* assertion is retained
and strengthened: at *t−1s* both the resolver and `/api/v1/staff/role-assignments` answer the predecessor, and the
resolver settles nothing on the way to *t*. No assertion was weakened and no test was deleted.

### 11.4 Mutation checks actually executed

Both mutations were applied to the loop in `backend/common/role_resolution.py`, run, and then **removed**; the tree
recorded in §7.3 is the un-mutated tree (`git diff --stat`: `role_resolution.py`, `staff_admin.py`,
`test_staff_invitations_and_roles.py` only).

| Mutation | Tests selected | Result |
|---|---|---|
| trust `active` without the instant gate (the old rule) | tests 1 and 18 | **1 failed, 1 passed** — `test_a_future_dated_active_row_does_not_apply_and_the_predecessor_stands` fails (`'assistant' != 'receptionist'`); test 1 passes because its successor is `scheduled`, which the mutation still gates |
| no instant gate at all (`return row` for any live status) | tests 1, 12, 18, 19 | **4 failed** — every never-early test fails |

### 11.5 Not done in the correction

No frontend change, no `npm test` re-run (the 1,113 figure in §7.3 is the 2026-12-14 run); no migration, seed or
deployment; `VS-04-FU-02`, `GATE-PROTECTED-FE`, `Q-3`, `Q-5` remain open exactly as recorded in §8 and §9.

### 11.6 Status

**`IMPLEMENTED · TESTED — RETURNED FOR PO REVIEW`.** No `VERIFIED`, no `ACCEPTED` claim is made here; acceptance
remains the Product Owner's. The correction is recorded in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
and the Docs Index revision list in the same work package.
