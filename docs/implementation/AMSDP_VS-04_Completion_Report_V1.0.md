# AMSDP `VS-04` Completion Report — staff, invitations, memberships and effective-dated scoped roles with history

**Version:** 1.0 · **Date:** 2026-12-13 · **Slice:** `VS-04` (task list §`VS-04`, `P1`–`P13`)
**Status:** **`READY FOR PO REVIEW`** — 7 of 7 acceptance criteria met
**Evidence level (`.clinerules` §7):** **`IMPLEMENTED` · `TESTED`** — **not `VERIFIED`** (nothing deployed, no browser
driven against a deployed build) and **not `ACCEPTED`**.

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
| 4 | A branch-scoped role cannot read or write another branch: `404` plus a denial audit row | `test_a_branch_admin_cannot_read_another_branch_over_http` (live `404`, identical body to an unknown id, denial counted) and `test_the_scope_rule_confines_a_staff_manager_to_its_own_branch` (write and invite at the rule level) — see §5 for why the write half is defence in depth today | **PASS** |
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

## §5 One finding a reviewer must rule on — `VT-OPEN-3`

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
3. **`VT-OPEN-3`** (§5) is an open Product Owner decision, not a defect.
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

**Position.** `VS-04` is **`READY FOR PO REVIEW`** at 7 of 7 criteria, with one open Product Owner decision (`VT-OPEN-3`)
and one named operational gap (§8.5). `VS-02` and `VS-03` remain at `READY FOR PO REVIEW`; none of the three is marked
accepted, and no acceptance decision was requested or waited for.
