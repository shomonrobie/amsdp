# AMSDP — `VS-04-FU-01` Preparation Package: Scheduled Role Operations and Staff Workflow Integration

**Version:** 1.0 · **Date:** 2026-12-14
**Status:** **`PREPARATION ONLY — PROPOSED — NOT AUTHORISED`**
**Evidence level (`.clinerules` §7):** **`INSPECTED`**. No code was written, no schema or migration touched, no
database opened, nothing built, nothing deployed. Nothing in this document is `IMPLEMENTED`, `TESTED` or `VERIFIED`.
**Authority:** the Product Owner's instruction of 2026-12-14, recorded in
`docs/decisions/AMSDP_POB-35_VS-02_VS-03_VS-04_Acceptance_and_Follow_Ups_Decision_Record_V1.0.md` — accept `VS-02`,
`VS-03` and `VS-04`, log their outstanding limitations as follow-ups, and prepare `VS-04-FU-01` **without implementing
it**.
**Where written:** `docs/plan/` — `.clinerules` §11 ratifies that folder for work-package planning material; this is a
proposal for a work package that does not yet exist, so it is not an implementation report.
**Registered:** Docs Index Revision 189 and `AMSDP_Work_Package_Execution_Register_V1.0.md` §130.

---

## 1. Purpose, scope, and how to read this package

`VS-04-FU-01` closes the two operational gaps and the two dead ends that `VS-04`'s completion report recorded and the
Product Owner accepted with the slice:

| # | The gap | Where it is recorded |
|---|---|---|
| 1 | A scheduled role change becomes effective only when a role route runs — there is no scheduler | `VS-04` report §8.5, §12.7.4 |
| 2 | There is no route that **cancels** a scheduled assignment outright | `VS-04` report §8.4, §12.7.4 |
| 3 | `/staff-roles` is reachable only by URL — it has no entry in the authenticated navigation | `VS-04` report §12.7.5 |
| 4 | `/onboarding` is reachable only by URL — nothing links to it | `VS-03` report §7.3 |

It also carries the two open questions `VS-04` could not answer — **`Q-3`** (may a non-doctor work across branches?) and
**`Q-5`** (is travel time modelled?) — for their **disposition**, not for a decision by this document. Both are quoted
verbatim in §10.4, and both remain the Product Owner's.

**How to read the labels used throughout:**

- **`[EXISTING]`** — a fact verified in the tree during this preparation, with `file:line`. It is what the code does
  today, not what it is supposed to do.
- **`[PROPOSED]`** — a change this package recommends. **It is not authorised and must not be implemented until the
  gates in §9 are passed.**
- **`[QUESTION]`** — a Product Owner decision. Numbered `O-VS04FU01-n` in §10.5.
- **`[RISK]`** — a way this could go wrong, with the mitigation proposed.

**What this package deliberately does not contain:** code, patches, an Alembic revision, a test that has been run, a
commit, a deployment step, or a claim that any of it works.

## 2. What is verified in the tree today

Every line below was opened in this session. Nothing is quoted from memory, and anything not re-read is named as cited
from its report.

| What | Where | Fact |
|---|---|---|
| The state machine's settle step | `backend/identity/staff_admin.py:105-172` | `settle_assignments(session, organization_id=, staff_user_id=, now=, actor_id="system", commit=True)`. Idempotent: it selects only `status == "scheduled"` rows with `effective_from <= moment`. It ends the current slot holder at the new row's instant, writes history, releases the slot with `session.flush()` before claiming it, then moves `staff_users.role` and `staff_users.branch_id` (`:157-161`). On `IntegrityError` it rolls back and re-runs **once**; a second failure re-raises. |
| Who calls it | `staff_admin.py:502` (`GET …/role-assignments`) and `staff_admin.py:546` (`POST …/role-assignments`) | **Two callers, both role routes.** No timer, no other caller anywhere in `backend/`. |
| The assignment table | `backend/common/models.py:478-543` | `StaffRoleAssignment`. `status` is one of `scheduled`/`active`/`ended`/`cancelled` (`:521-522`); `occupies_slot` (`:523-525`); the partial unique index `uq_staff_one_operational_role` (`:536-537`); `idx_staff_assignment_due` on `(status, effective_from)` (`:540`). |
| History | `backend/common/models.py:546-580` | `StaffRoleAssignmentHistory` — `action` is one of `created`/`activated`/`ended`/`cancelled` (`:569-570`). Append-only: there is no update or delete path in the code. |
| The authorised principal | `backend/common/auth.py:370-411` | `get_current_user` takes `role = payload.get("role")` (`:374`) — **the token claim** — and builds `AuthContext(..., role=role, ...)` (`:402`). It checks the user row and status, and loads doctor assignments and **capability grants per request** (`:385`, `393`). It does **not** read `staff_role_assignments`. |
| The same for optional auth | `backend/common/auth.py:412-445` | `get_optional_user` repeats the pattern: any change at the auth boundary must be made in both, or the two principals diverge. |
| What the token carries | `backend/identity/main.py:326-327` | `"branch": user.branch_id, "role": user.role` — the token is minted from the `staff_users` projection. |
| How long the claim lives | `backend/identity/models.py:25` | `_TOKEN_HOURS = 12`. A role claim is fixed for up to twelve hours. |
| The branch-switch re-issue | `backend/identity/main.py:394-401` | A switch re-issues a token with `"branch": target, "role": auth.role`. **No claim marks it as a chosen session branch**; `_reject_unpermitted_doctor_branch` (`common/auth.py:397`) re-validates the target per request for doctor sessions. |
| Scope helper | `backend/identity/staff_admin.py:470-483` | `_managed_user` returns the non-disclosing `404` for another tenant, for another branch (branch-scoped caller) or for an unknown id, before anything about the row is returned. |
| No scheduler exists | `backend/**`, grep `apscheduler\|celery\|cron\|BackgroundTasks\|create_task\|while True` | **No match.** No background task, no worker, no cron entry in the repository. |
| The runtime that would host one | `docker-compose.yml:63-73`, `backend/identity/Dockerfile:8` | `identity` runs `uvicorn main:app --host 0.0.0.0 --port 8000` — **one process, no `--workers`**, one container; healthcheck on `/health/ready`. Services are `db, identity, organization, patient, doctor, scheduling, appointment, queuing, audit, frontend` — **no worker service**. |
| The routes that exist | `backend/identity/staff_admin.py:246,332,486,521,612` | `POST /api/v1/staff/invitations` (202), `POST /api/v1/staff/invitations/accept` (201), `GET`/`POST /api/v1/staff/users/{user_id}/role-assignments`, `GET /api/v1/staff/me/context`. There is **no** cancel route and **no** `PATCH`/`DELETE` on an assignment. |
| `/staff-roles` today | `frontend/pages/staff-roles.js:20,216-231`, `frontend/components/AppShell.js:14-76` | The page wraps its content in `<AppShell>` and calls `GET /api/v1/staff/users` (`:55`), `GET …/role-assignments` (`:64`), `POST …/role-assignments` (`:84`). The `NAV` array has 22 entries and **none** is `/staff-roles`. |
| `/onboarding` today | `frontend/pages/onboarding.js:61,89` | **No `AppShell`** — a public page that posts to `POST /api/v1/onboarding/requests`. No page, component or lib in `frontend/` links to it. |
| Where a public link would go | `frontend/pages/public/index.js:26-28`, `frontend/pages/login.js:1-42` | The public landing page has three CTA anchors; the staff login is a 42-line form with a language toggle only. |
| Nav labels | `frontend/components/AppShell.js:216` | `{tIn(locale, n.key)}` — a new entry needs a **top-level** i18n key in both `bn` and `en`. |
| Nav assertions in tests | `frontend/tests/` — 14 modules reference `AppShell` | Several pin the nav's membership for their page. A new entry can break an existing assertion. |

**Cited from the published reports, not re-verified in this session** (`.clinerules` §12): `amsdp` at
`d1a4c7e92b38` and `amsdp_test` at `c4e7a1b93f28` (`VS-04` §8.1, §12.7.1); the test-database role `amsdp_test_runner`
and the `_tools/amsdp_test_db_env.ps1` harness (`POB-34` §6); `GATE-TESTDB` recorded **MET** in `POB-29`
Amendment A-1. **No database was opened, queried or migrated for this package.**

---

## 3. Approach and architecture impact

### 3.1 The finding that shapes the whole package

**Settlement is not the same thing as effectiveness.** `VS-04` promises that a scheduled change "activates at its
stated instant and **never early**" (`POB-10`). Today two different facts move at two different speeds:

1. **What the database records.** `settle_assignments` moves `scheduled → active`, ends the predecessor, writes history
   and copies the role into `staff_users.role`. `[EXISTING]` It runs only when a **role route** runs
   (`staff_admin.py:502, 546`) — so for a person who never opens that screen, nothing is recorded. That is the gap
   `VS-04` §8.5 named.
2. **What authorisation reads.** `get_current_user` builds the principal from **the token's `role` claim**
   (`common/auth.py:374`, `402`), minted from `staff_users.role` at sign-in (`identity/main.py:326`) and valid for
   **12 hours** (`identity/models.py:25`). `[EXISTING]` So even **after** settlement runs, an already-issued token
   still carries the previous role.

The second fact was not recorded in the `VS-04` report, and it is why this package is not "add a timer". A timer alone
closes gap 1 and leaves gap 2 open: a receptionist scheduled to become a floor assistant at 09:00 would, if already
signed in, keep the receptionist capabilities until her token expires — up to twelve hours late, and not at all if she
never signs in again. **"Activates at its stated instant" is an authorisation property, not a bookkeeping property.**
(Capability *grants* are already loaded per request — `common/auth.py:393` — so the inconsistency is confined to the
role claim.)

### 3.2 What the fix has to separate

| Concern | Question it answers | Where it belongs |
|---|---|---|
| **Effectiveness** | *What is this person's role and branch at this instant?* | derived at the **authorisation boundary** from the dated rows, on every request |
| **Settlement** | *What has been written down as having happened?* | the existing `settle_assignments`, run by a timer and by the routes as today |

Effectiveness must not depend on whether a background job happened to run; settlement is the durable record (slot
movement, the `staff_users` projection, append-only history) and may lag by seconds without the authorisation answer
being wrong.

### 3.3 Options considered

**Option A — timer only.** A periodic background settle in the `identity` service. *Closes gap 1 only*: a signed-in
person's role still does not change until the token expires (up to 12 h). **Not recommended** — it would leave the
slice's central promise unmet while appearing to fix it.

**Option B — settle-on-read in the authorisation boundary (write path).** Call `settle_assignments` from
`get_current_user`. *Correct*, but it puts a **write, a table scan and a lock** on every authenticated request in every
service that imports `common.auth`, and turns an authentication step into a data mutation. **Not recommended.**

**Option C — resolve the effective role at the authorisation boundary (read path) + settle by timer.** Derive the
effective role from the dated rows on every request and leave `settle_assignments` to record it. **Recommended.**

**Option D — derive the role per request, no timer at all.** Effectiveness would be right with no new infrastructure,
but nothing would move the slot or write the `activated` history row, and `GET …/role-assignments` would still depend
on the settle call it makes today. **Not recommended as the whole answer**; it is Option C's read half.

### 3.4 The recommended shape (Option C), in words

1. **`[PROPOSED]` Effective-role resolution at the auth boundary.** In `common/auth.py`, in **both** `get_current_user`
   and `get_optional_user`, derive the principal's role from `staff_role_assignments` for `(staff_user_id,
   organization_id = token org)` rather than trusting the token's `role` claim:
   - the row that decides is the one with the **greatest `effective_from` that is ≤ now** among rows for that pair
     whose status is `active` or `scheduled` — a due-but-unsettled row is the truth from its instant;
   - **if no such row exists**, fall back to `staff_users.role`, exactly as today. This fallback is load-bearing: it is
     what keeps every principal without a dated assignment working (`org_admin`/`super_admin` memberships created by
     onboarding or platform provisioning, seeded demo accounts);
   - the query is one indexed read on `staff_user_id` + `organization_id`, tenant-scoped by construction, and it
     **fails closed**: no row falls back, a query error refuses the request rather than granting it.
2. **`[PROPOSED]` The branch, and the one thing that must not break.** `AuthContext.branch_id` today is the token's
   `branch` claim, and DR-WORK-03's branch switch (`POST /api/v1/staff/session/branch`) deliberately re-issues a token
   for a branch the person chose for that session. Deriving `branch_id` from the assignment row would **override that
   choice**. Two sub-options for the Product Owner (§10.5, `O-VS04FU01-2`):
   - **C1 (recommended)** — add a claim to the switched token (e.g. `"switched": true`); derive `branch_id` from the
     effective assignment **unless** that claim is present, in which case the claim wins and the existing per-request
     `_reject_unpermitted_doctor_branch` check keeps validating it. Role and branch then both become effective at the
     stated instant.
   - **C2 (smaller)** — derive the **role** only; leave `branch_id` on the token claim, and record as a named
     limitation that a branch move takes effect at the next sign-in (up to 12 h). No token-shape change at all.
3. **`[PROPOSED]` A timer, in-process, for settlement only.** One guarded background loop in the `identity` service
   (`identity/main.py`, started from the app's lifespan) that every *N* seconds selects `status = 'scheduled' AND
   effective_from <= now()` — exactly what `idx_staff_assignment_due (status, effective_from)`
   (`common/models.py:540`) indexes — groups by `(organization_id, staff_user_id)` and calls the existing
   `settle_assignments` for each. **No new dependency** (no APScheduler, no Celery), **no new infrastructure** (no new
   compose service), and the partial unique index still arbitrates any race. The interval is a `[QUESTION]`
   (`O-VS04FU01-4`); 30–60 s bounds the lag without measurable load.
4. **`[PROPOSED]` The cancellation route** — `POST /api/v1/staff/users/{user_id}/role-assignments/{assignment_id}/cancel`,
   matching the existing verb-shaped precedent `POST /api/v1/appointments/{appointment_id}/cancel`
   (`backend/appointment/main.py:1690`). Gated on `staff.manage`, scoped through `_managed_user` (the non-disclosing
   `404`), cancelling **only a `scheduled` row**, writing a `cancelled` history row with actor and optional reason, and
   auditing the act. An `active` row is ended by a scheduled successor, not cancelled; whether ending an active
   assignment early should be a separate act is `O-VS04FU01-6`.
5. **`[PROPOSED]` The two links.** `AppShell.js` gains one `NAV` entry for `/staff-roles` behind
   `perms: ['staff.manage']`, with a top-level i18n key in `bn` and `en`. `/onboarding` gains a CTA on the **public**
   landing page — it is a public page with no shell, so putting it in the authenticated nav would be the wrong surface
   — with public-surface i18n keys. **Both are inside `GATE-PROTECTED-FE`** (§9).

### 3.5 Architecture impact, honestly stated

- **No new service, no new table, no new dependency, no new infrastructure** beyond one background loop inside the
  existing `identity` container.
- **One change is security-sensitive and is called that:** after §3.4.1 the token's `role` claim becomes **advisory**
  and the database row decides. That is a *tightening* — a revoked or superseded role stops working on the next request
  instead of at token expiry — and it matches how capability grants already behave. It also means a token issued
  before a demotion no longer carries the old role's power, which is the point, and why it needs the Product Owner's
  explicit approval (`O-VS04FU01-1`) rather than a quiet edit.
- **A subtlety in the fallback.** `settle_assignments` writes `staff_users.role` when a row **activates**
  (`staff_admin.py:150-161`) but **not** when it *ends* a holder. So a query that only looked at `active`/`scheduled`
  rows could resurrect a stale role for a person whose tenure has ended. The rule must be: **if the pair has any rows
  at all, the newest applicable row's role wins; fall back to `staff_users.role` only when the pair has no rows.**
- **`assigned_doctor_ids` is untouched** — it continues to load from `staff_doctor_assignments` per request
  (`common/auth.py:385`).

---

## 4. The exact surface

### 4.1 Backend routes

| Route | State | File | What changes |
|---|---|---|---|
| `POST /api/v1/staff/users/{user_id}/role-assignments/{assignment_id}/cancel` | **`[PROPOSED]` new** | `backend/identity/staff_admin.py` (a fifth `@router.*` route beside `:486`, `:521`) | `staff.manage`; `_managed_user` for the owner side and the assignment looked up **inside** that scope (another tenant, another branch or an unknown assignment id are the same `404`); `409` if the row is not `scheduled`; writes `status = "cancelled"`, a `StaffRoleAssignmentHistory` row with `action = "cancelled"`, the actor and the optional reason, and an audit event; returns the assignment in the existing `_assignment_dict` shape (`staff_admin.py:440-453`) |
| `GET /api/v1/staff/users/{user_id}/role-assignments` | `[EXISTING]` `staff_admin.py:486-518` | unchanged in shape | None required. It already returns `status` per row (`:450`), so a cancelled row is visible without a payload change. **Optional**: the response could expose the *effective* role it now derives from, so a screen never shows a value the server would not enforce — `[QUESTION]` folded into `O-VS04FU01-5` |
| `POST /api/v1/staff/users/{user_id}/role-assignments` | `[EXISTING]` `staff_admin.py:521-609` | unchanged | None required. It already refuses a second active role (`409`, pre-check + index) and schedules future changes |
| `GET /api/v1/staff/users/{user_id}/role-assignments` → settle call | `[EXISTING]` `staff_admin.py:502` | keep | The call stays: it is now a *recording* step, harmless and idempotent, and it keeps the screen consistent immediately after a write |
| `POST /api/v1/staff/session/branch` | `[EXISTING]` `identity/main.py:342-…` | token shape | Only if **C1** is chosen: the re-issued token gains the switched-branch claim |
| `POST /api/v1/staff/login` | `[EXISTING]` `identity/main.py:297-…` | token mint | None required. The minted `role`/`branch` remain as today (they become advisory under Option C, not wrong) |

### 4.2 Services and modules

| Module | State | Change |
|---|---|---|
| `backend/common/auth.py` (`get_current_user` `:370-411`, `get_optional_user` `:412-445`) | `[EXISTING]` | **`[PROPOSED]`** effective-role resolution (and branch, under C1) in **both** functions, through **one shared helper** so the two cannot drift — the same reasoning that produced `AuthContext.is_organization_wide` in `POB-32` |
| `backend/identity/staff_admin.py` | `[EXISTING]` | **`[PROPOSED]`** the cancel route; a small `effective_assignment(...)` helper that both the auth helper and settlement can share, so "which row is in force" is defined once |
| `backend/identity/main.py` (`:1-79` imports and router wiring) | `[EXISTING]` | **`[PROPOSED]`** the guarded background settlement loop, started from the app lifespan; a log line per non-zero run; a clean shutdown on app stop |
| `backend/common/audit.py` | `[EXISTING]` | unchanged; the cancel route uses `record_audit` as `create_role_assignment` does (`staff_admin.py:588-597`) |

### 4.3 Models and data

| Model | State | Change |
|---|---|---|
| `StaffRoleAssignment` (`common/models.py:478-543`) | `[EXISTING]` | **none.** `status` already allows `cancelled` (`:521-522`); `reason` (`:529`) and `superseded_by` (`:526`) already exist |
| `StaffRoleAssignmentHistory` (`common/models.py:546-580`) | `[EXISTING]` | **none.** `action` already allows `cancelled` (`:569-570`) |
| `StaffUser` (`common/models.py:241-…`) | `[EXISTING]` | **none.** `role` and `branch_id` remain the projection settlement writes |

### 4.4 Frontend files

| File | State | Change |
|---|---|---|
| `frontend/components/AppShell.js` (`NAV` `:14-76`, rendering `:215-217`) | `[EXISTING]`, **protected** | **`[PROPOSED]`** one entry `{ href: '/staff-roles', perms: ['staff.manage'], key: 'staffRoles' }`, beside `/staff` (`:27`) |
| `frontend/pages/public/index.js` (`:26-28` CTA block) | `[EXISTING]`, **see §9 on the gate** | **`[PROPOSED]`** one CTA anchor to `/onboarding`, below the three existing ones, with its label from the public-content helper |
| `frontend/pages/login.js` | `[EXISTING]`, **protected** | **none proposed.** A staff sign-in form is not the right place for a public "register your organisation" link; the landing page is. If the Product Owner prefers it there, it is a one-line addition in a protected file (`O-VS04FU01-3`) |
| `frontend/lib/i18n.js` | `[EXISTING]` | **`[PROPOSED]`** the nav label key in **both** `bn` and `en` (the file already carries the `VS-03` and `VS-04` key blocks) |
| `frontend/lib/public/content.js` (`publicT`, imported by `AppShell.js:7`) | `[EXISTING]` | **`[PROPOSED]`** the onboarding CTA label in both languages |
| `frontend/pages/staff-roles.js` | `[EXISTING]` | **optional** `[PROPOSED]`: show a **Cancel** control on a `scheduled` row only, calling the new route, and render the returned `status`. Without it the route exists but the screen still offers no way to withdraw a scheduled change (`O-VS04FU01-7`) |
| `frontend/lib/staff-roles.js` | `[EXISTING]` | **optional** `[PROPOSED]`: the rule "which rows may be cancelled" as a pure function so it can be unit-tested without a browser — the pattern `lib/staff-policy.js` already established |

---

## 5. Migration requirement

**Assessment: NO migration is expected. `GATE-MIG` is not engaged by this package.** The reasons are concrete:

| What would normally need a column or an index | Why it does not | Evidence |
|---|---|---|
| a `cancelled` state | `status` already admits `cancelled` | `common/models.py:521-522` |
| a cancellation reason and actor | `reason` on the assignment; `reason` and `actor_id` on the history row | `common/models.py:529, 573-574` |
| a `cancelled` history event | `action` already admits `cancelled` | `common/models.py:569-570` |
| "who superseded this row" | `superseded_by` exists | `common/models.py:526` |
| an index for the timer's query (`status = 'scheduled' AND effective_from <= now()`) | `idx_staff_assignment_due` is exactly `(status, effective_from)` | `common/models.py:540` |
| an index for the auth-boundary query (`staff_user_id`, `organization_id`) | `idx_staff_assignment_staff` covers `staff_user_id`; the pair is already the unique index's key | `common/models.py:536-538` |
| a "settled at" timestamp | not needed: `status`, `effective_from` and the history row's `recorded_at` answer it | `common/models.py:522, 571-575` |

**What would change the answer — and must stop at `GATE-MIG` if it does:**

- a database-level guard that a row cannot be cancelled after its instant (a `CHECK` or trigger) — a schema change,
  **not recommended** (the service check plus the status filter is the enforcement the rest of the slice uses);
- a new `cancelled_at` / `cancelled_by` column on the assignment — **not recommended**, the history row already carries
  both;
- any change to the partial unique index — **not proposed**.

**One thing that is *not* a migration and is still a database act:** applying the two existing unapplied revisions
(`b7f3c1a90d24`, `c4e7a1b93f28`) to `amsdp` is `VS-04-FU-02`, a separate follow-up with its own per-migration approval.
This package does not touch it.

---

## 6. Authorization and tenant/branch isolation

### 6.1 What the rules require, and where they are met today

| Requirement (`.clinerules` §3, Business Rules §4–8) | How it is met today | Evidence |
|---|---|---|
| the principal's org and branch come from the authenticated token, never the body | `AuthContext.organization_id` from the token's `org` claim; `branch_id` from the token's `branch` claim | `common/auth.py:374, 400-402` |
| cross-tenant / cross-branch fails closed with a non-disclosing `404` | `_managed_user` runs before any row content is returned | `staff_admin.py:470-483` |
| denials are recorded, never swallowed | service-wide denial audit middleware; `_managed_user` raises `404` and the middleware records it | `common/denial_audit.py` (per `POB-34` §9); `staff_admin.py:479, 482` |
| the tenant key is `organization_id`, one column only | every assignment row carries `organization_id`; the partial unique index is over `(staff_user_id, organization_id)` | `common/models.py:513, 536-537` |
| scope is server-derived | `_branch_for` and `_managed_user` decide from the token, not the payload | `staff_admin.py:470-483` and the `_branch_for` helper |

**Nothing in this package relaxes any of those.** The changes proposed below are all *inside* the authenticated
principal's own organisation and only narrow what a token can assert.

### 6.2 The authorization change this package proposes, in privacy terms

The proposed auth-boundary resolution (§3.4.1) reads `staff_role_assignments` **filtered by the token's
`organization_id` and the token's `sub`** — it never reads another tenant's rows and never widens a scope. Its failure
modes are the safe ones:

| Situation | Result |
|---|---|
| the pair has no dated rows (an `org_admin`, a seeded account) | fall back to `staff_users.role`, exactly as today |
| the pair has rows, the newest applicable one is due | that row's role (and, under C1, its branch) is the principal's |
| the query raises | **refuse the request**; never fall back to a broader claim |
| the token's `role` claim disagrees with the row | the **row** wins. The claim stays in the token but is no longer the authority |

### 6.3 The isolation properties the new route must hold

1. **`staff.manage`** is the capability gate (the same one `create_role_assignment` uses, `staff_admin.py:525`) — a
   read-only role is refused `403` before any row is loaded.
2. **The assignment is looked up inside the caller's scope.** `_managed_user(session, auth, user_id)` first (another
   tenant → `404`; another branch for a branch-scoped caller → `404`), then the assignment must belong to that user
   **and** to the caller's organisation. An assignment id from another tenant or another person is the *same*
   `404` — no existence oracle.
3. **Branch scope is decided by the owner's branch, not the assignment's.** With `POB-34` the boundary is the staff
   member's branch (a branch administrator cancels inside its own branch, `404` outside it; an organisation
   administrator cancels across the organisation). This matches the read and write routes already proved over HTTP
   (`VS-04` §12).
4. **Optimistic concurrency by status.** `409` when the row is not `scheduled` — a race between the timer's settlement
   and a cancellation is decided by the row's status inside the transaction, and the loser's attempt writes no
   history.
5. **The audit is the record of the act.** `record_audit(action="staff.role_assignment_cancelled", …)` with the
   assignment id, the previous status, the actor and the reason — the same shape `create_role_assignment` writes
   (`staff_admin.py:588-597`). The denied attempts are recorded by the middleware, not by the route.

### 6.4 The isolation risk this package introduces, named

**A background loop is a new kind of actor: it runs without a principal.** Every existing write path has an
authenticated caller; the settlement loop would write history rows with `actor_id = "system"`. The proposed
constraints:

- the loop is **not** exposed as a route and takes no input from a request;
- it settles **only** rows whose time has already arrived (`effective_from <= now()`), so it can never bring a change
  forward;
- it writes **no** audit row of its own (the history row is the record), *unless* the Product Owner wants one —
  `O-VS04FU01-4`;
- one log line per non-zero run, and no secret or identifier beyond counts — audit and logs stay clean of personal
  data beyond an opaque id.

---

## 7. Failure, retry, concurrency and timing

| Case | Today (`[EXISTING]`) | What the package proposes (`[PROPOSED]`) |
|---|---|---|
| **Racing settlements** | `settle_assignments` catches `IntegrityError`, rolls back and re-runs once (`staff_admin.py:121-171`); the partial unique index is the arbiter | unchanged. The timer and a request settlement may collide; the index decides, the loser re-runs and finds nothing due |
| **Timer runs while a person's change is mid-transaction** | — | the loop reads committed state only; a row inserted after its query is settled on the next pass. **No row is ever activated early**: the filter is `effective_from <= now()`, not `<` |
| **A second due row for the same person** | the loop over `due` orders by `effective_from` and ends each holder at the next row's instant (`:128-149`) | unchanged — the existing function already handles a chain |
| **Cancellation racing settlement** | — | the cancel route updates `WHERE id = … AND status = 'scheduled'`. If settlement has just moved it to `active`, the update matches nothing → `409`. If cancellation commits first, settlement's next pass does not see the row |
| **Timer dies silently** | — | `[RISK]` a background task that stops is invisible. Mitigation: the loop is wrapped so any exception is logged and the loop **restarts**, with a count of consecutive failures; `/health/ready` is left unchanged (a settlement failure must not take the service out of rotation) — `[QUESTION]` `O-VS04FU01-4` on whether readiness should report settlement staleness |
| **Timer on a restart / deploy** | — | starts again from the lifespan; anything due is settled on the first pass. **Catch-up is automatic** because the query is "everything due", not "everything due in the last N seconds" |
| **Clock** | `_now()` is `datetime.now(timezone.utc)`; a naive `effective_from` is read as UTC, never local (`_as_utc`, `staff_admin.py:69-80`) | unchanged: one clock source (the service process, UTC). **The database clock is not used** — a row's `effective_from` is compared in Python. `[RISK]` if the host clock drifts, everything moves with it; mitigation is the existing approach and no new dependency |
| **Exactly at the instant** | the comparison is `<=`; the *t−1s* / *t* test pins it (`VS-04` §2 criterion 2) | unchanged, and the auth-boundary resolution uses the same `<=` rule so a client never sees a role the server would not enforce |
| **Two replicas / workers later** | one uvicorn worker today (`identity/Dockerfile:8`) | the loop is safe under N workers: each settles what it sees, the index refuses a second slot holder, the loser re-runs. No leader election is proposed — it would be new infrastructure |
| **`settle_assignments` raising inside a request** | propagates and the request fails | unchanged; the timer's errors are caught per pair so one bad row does not stall the rest |
| **A due row whose person was deactivated** | not handled — the function does not check `status` | `[QUESTION]` `O-VS04FU01-8`: should settlement skip a `disabled` person's due rows, or settle and let the auth gate (`user.status != "active"`, `common/auth.py:382-383`) refuse them anyway. **Recommendation:** settle and let the auth gate refuse — the record of what was scheduled should not depend on the person's later status |
| **Timezone of the picker** | `VS-04` `P11` requires the picker to state the zone it means (`Asia/Dhaka`) | unchanged by this package; the API continues to receive UTC instants |

---

## 8. Test plan and acceptance criteria

### 8.1 What would be proved, and where

| # | The property | Proposed test name | Module |
|---|---|---|---|
| 1 | A scheduled change is **effective for an already-issued token** at *t*, without re-sign-in — and inactive at *t−1s* | `test_a_scheduled_change_is_effective_for_an_existing_token_at_t` | `tests/test_staff_invitations_and_roles.py` |
| 2 | A person with no dated assignment is unaffected (the fallback) | `test_the_effective_role_falls_back_when_no_assignment_exists` | same |
| 3 | A person whose tenure **ended** does not regain the old role through the fallback | `test_an_ended_tenure_does_not_fall_back_to_the_stale_role` | same |
| 4 | The sweep activates **only** rows whose instant has arrived, and is idempotent | `test_the_settlement_sweep_activates_only_due_rows_and_is_idempotent` | same |
| 5 | The sweep and a request settlement can race without a second slot holder | `test_a_concurrent_sweep_and_settlement_admit_one_slot_holder` (two threads, the existing concurrency pattern) | same |
| 6 | A cancelled scheduled assignment never activates | `test_a_cancelled_scheduled_assignment_never_activates` | same |
| 7 | Cancelling is refused with `409` for a row that is not `scheduled` | `test_cancelling_an_assignment_that_is_not_scheduled_is_refused` | same |
| 8 | A branch administrator cancels inside its branch and gets `404` outside it — and the denial is audited | `test_a_branch_admin_cancels_only_inside_its_branch` | same |
| 9 | Neither role crosses the tenant boundary on cancellation | `test_neither_role_can_cancel_across_the_organization_boundary` | same |
| 10 | An unknown or foreign assignment id is the same `404` (no oracle) | `test_an_unknown_assignment_id_is_a_404` | same |
| 11 | The cancel route is gated on `staff.manage` and refuses a read-only principal before loading a row | `test_the_cancel_route_requires_staff_manage` | `identity/tests/test_staff_admin_surface.py` |
| 12 | A cancellation writes exactly one `cancelled` history row and leaves every earlier row unmodified | `test_a_cancellation_appends_one_history_row_and_rewrites_none` | `tests/test_staff_invitations_and_roles.py` |
| 13 | A switched doctor session keeps its chosen branch after the auth change (**C1**) — or the **C2** limitation is pinned | `test_a_switched_doctor_session_branch_survives_role_resolution` | the existing doctor multi-branch module family |
| 14 | The nav offers `/staff-roles` to a role holding `staff.manage` and not to one that does not | a nav assertion in the existing `AppShell` test family | `frontend/tests/` |
| 15 | The public landing page carries the onboarding CTA, in both languages | a source-contract test beside `onboarding.test.mjs` | `frontend/tests/` |
| 16 | The new i18n keys exist in **both** `bn` and `en` | the existing key-presence assertion style | `frontend/tests/` |
| 17 | The cancel control is offered on a `scheduled` row only | a pure-function test of the rule in `lib/staff-roles.js` | `frontend/tests/staff-roles.test.mjs` |

**Suites that must stay green** — the regression guard for this change, and the ones most likely to be disturbed:
`tests/test_staff_invitations_and_roles.py`, `identity/tests/test_staff_admin_surface.py`,
`tests/test_role_coverage.py`, `tests/test_staff_read_authorization.py`, `identity/tests/test_identity.py`,
`tests/test_security.py`, the doctor multi-branch and branch-switch modules, and the **whole** `frontend` suite — which
now carries the 1109 tests `POB-34` recorded, including the 14 modules that assert `AppShell`.

### 8.2 Environment, and what each test needs

- **Database-backed tests** run against `amsdp_test` through `_tools/amsdp_test_db_env.ps1` as `amsdp_test_runner` with
  `AMSDP_TEST_MODE=destructive`, exactly as `POB-34` §6 recorded. `GATE-TESTDB` was recorded **MET** in `POB-29`
  Amendment A-1; this package does not re-open it, and **nothing runs against `amsdp`** (`.clinerules` §13.5).
- **The frontend tests** need no database.
- **The auth-boundary change lives in `common/auth.py`, which every service imports.** The widest regression set that
  can be run in the approved test environment must be run — not only the identity modules — because a role-resolution
  error would otherwise surface in another service first.
- **`VERIFIED` needs a deployment and a browser** (`VS-04-FU-03`). Nothing in this package would claim it.

### 8.3 Acceptance criteria, in the form the Product Owner can sign

1. A scheduled change is **in force for authorisation** at its stated instant, for an existing session, without
   re-sign-in — and is **not** in force one second earlier.
2. A scheduled change becomes **recorded** (status, slot, history) without any role screen being opened.
3. A scheduled assignment can be **cancelled**, and a cancelled row never activates.
4. Cancellation is refused with the non-disclosing `404` outside the caller's tenant or branch and the denial is
   audited; `403` without `staff.manage`; `409` when the row is not `scheduled`.
5. `/staff-roles` has a navigation entry and `/onboarding` has a link from the public surface — in both languages.
6. Every property above has a named test that passed in the approved test environment, and the listed regression suites
   are green.
7. No schema change, no migration, no seed, no `amsdp` access, no new dependency, no new container.
8. Any limitation that remains (the branch lag, if **C2** is chosen) is stated in the report, not hidden.

### 8.4 Mutation checks worth running (the project's own practice)

- remove the `effective_from <= now` condition from the resolution → criterion 1's *t−1s* test must fail;
- remove the status filter from the cancel route → criterion 3's *never activates* test must fail;
- return the token claim instead of the row → criterion 1's *existing token* test must fail;
- remove the `perms` gate from the nav entry → criterion 5's negative nav test must fail.

---

## 9. Gate assessment

The gate register is `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4.1. **Every gate below is
per-act** (approval for one act is never approval for the next, `.clinerules` §13.5, §15.3).

| Gate | State for `VS-04-FU-01` | Why, and what passing it would need |
|---|---|---|
| **`GATE-IMPL`** | **NOT PASSED** | the Product Owner must authorise this package and its scope. Nothing in this document is authorised to start |
| **`GATE-ARC`** | recorded **PASSED** (architecture V1.3.3 approved, `POB-28`) | no architecture revision is proposed. Whether "the token's `role` claim becomes advisory" is an *architecture* change needing a further approval, or an implementation decision inside the approved architecture, is `O-VS04FU01-1` |
| **`GATE-MIG`** | **not engaged** — no schema change is proposed (§5) | if implementation discovers a need for DDL, it **stops** and asks, per migration |
| **`GATE-TESTDB`** | recorded **MET** (`POB-29` Amendment A-1 — a least-privilege `amsdp_test_runner` against `amsdp_test`); used again by `POB-34` | not re-opened here. `amsdp` remains untouched and off-limits for destructive tests |
| **`GATE-PROTECTED-FE`** | **NOT PASSED — and it is the gate that decides the frontend half** | see §9.1 |
| **`GATE-MSG`** | **unpassed** | irrelevant to this package: nothing here sends a message. Invitations stay at `channel_unavailable` (`VS-03-FU-01`) |
| **`GATE-BIZDATA`** | would be needed for any change to live/demo business records | **none is proposed**: no organisation, branch, staff, doctor, patient, appointment or queue row is created, edited or retired. The `D-PICK-1` branch proposal remains unapproved and untouched |
| **`GATE-CRED`** | not engaged | no `.env`, credential, key or provider-secret change |
| **`GATE-SEED`** | not engaged | no seed or backfill |
| **`GATE-PUB`** | standing (`.clinerules` §14) | a docs-only commit for this package; implementation publication would follow §14 |
| **`GATE-DEPLOY`** | standing (`.clinerules` §15), **but** a deployment that would need the two unapplied migrations must stop and ask | the code change alone could be deployed ordinarily **after** the gate is passed; `amsdp` cannot take this feature without `VS-04-FU-02` (§5) |
| **`GATE-PO-ACCEPT`** | per-act, at the end | the Product Owner signs §8.3 |

### 9.1 `GATE-PROTECTED-FE`, specifically

The gate's own words (`AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md:142`):

> | **GATE-PROTECTED-FE** | Protected frontend files | the owner authorises the change to owner-authored work in flight (`AppShell.js`, `pages/login.js`, and any other file the owner declares) | per-act (`B-3`, `B-4`) |

What that means for this package:

1. **`frontend/components/AppShell.js` — protected, named by the gate.** Adding the `/staff-roles` nav entry needs the
   Product Owner's per-act authorisation for that file. There is no way to deliver the navigation integration without
   touching it: the nav list is a hard-coded array in that file (`:14-76`), and no other file controls it.
2. **`frontend/pages/login.js` — protected, named by the gate — not proposed to change** (§4.4). If the Product Owner
   wants the onboarding link there instead of on the public landing page, that is a second protected-file act
   (`O-VS04FU01-3`).
3. **`frontend/pages/public/index.js` — not named by the gate's text.** It is the page the CTA belongs on. Whether the
   owner considers it "owner-authored work in flight" is `O-VS04FU01-9`; **recommendation: treat it as protected until
   the Product Owner says otherwise**, and record the answer in the revising decision record.
4. **`frontend/lib/auth.js` — the capability mirror — is treated as protected in the record of `POB-29`** (it was the
   subject of a per-act authorisation there), and `POB-34` edited it to add `staff.manage` to `branch_admin`'s mirror
   under the directive that ordered the mirror update. **This package proposes no change to that file** — no capability
   is added by `VS-04-FU-01`, so the mirror stays as `POB-34` left it and `permissions-mirror.test.mjs` is not at risk.
   The `POB-34` edit itself is recorded there, not re-litigated here.
5. **`frontend/lib/i18n.js`, `frontend/lib/public/content.js`, `frontend/pages/staff-roles.js`,
   `frontend/lib/staff-roles.js`** are not named by the gate and were edited or created inside `VS-03`/`VS-04` without
   it. They are ordinary files for this purpose.

---

## 10. Dependencies, risks and open Product Owner questions

### 10.1 Dependencies

| Dependency | State | What it means |
|---|---|---|
| `VS-04` deliverable | **ACCEPTED** (`POB-35`) | the tables, state machine and routes this package builds on exist and are tested |
| `POB-34` branch-staff boundary | implemented, tested, published | the cancel route inherits `_managed_user`'s branch confinement; no new grant is needed (`branch_admin` already holds `staff.manage`) |
| `GATE-PROTECTED-FE` | **unpassed** | blocks the frontend half (§9.1) |
| `GATE-IMPL` | **unpassed** | blocks everything |
| test database `amsdp_test` + `amsdp_test_runner` | exists, recorded; `GATE-TESTDB` recorded **MET** | the DB-backed tests can run in the approved environment |
| `VS-04-FU-02` (migrations on `amsdp`) | **open** | **not a dependency of the code** — but it *is* a dependency of demonstrating the feature on the development/demo host, because `amsdp` does not yet have the `VS-03`/`VS-04` tables |
| `Q-3`, `Q-5` | **open** | neither blocks this package. `Q-3` would need a migration if answered "yes, a grant-only arrangement is not enough"; `Q-5` is out of scope unless answered otherwise (§10.4) |
| the doctor branch-switch mechanism (DR-WORK-03) | implemented | the branch derivation must not break it — the reason for `O-VS04FU01-2` |

### 10.2 Risks

| # | Risk | Likelihood | Mitigation / answer |
|---|---|---|---|
| R1 | **The auth-boundary change breaks a principal that has no assignment rows** (org admins, seeded accounts, tests that mint tokens directly) | medium if done naively | the fallback rule of §3.4.1 and its test (criterion 1 / test 2–3). The widest regression set must be run (§8.2) |
| R2 | **`get_current_user` and `get_optional_user` drift** | medium | one shared helper, used by both; a test that both resolve the same role for the same person |
| R3 | **The branch derivation overrides a doctor's chosen session branch** | high if C1 is implemented carelessly | the switched-token claim (C1) or C2; test 13 pins it either way |
| R4 | **An existing `AppShell` test fails when the nav grows** | high | expected, and not a defect: the assertion is updated **to** the decision, as the `POB-32` matrix pin was in `POB-34` §6.3. Named here so the failure is predicted rather than a surprise |
| R5 | **A background loop that dies is invisible** | medium | the guarded restart + a failure counter, per §7; the staleness question is `O-VS04FU01-4` |
| R6 | **The loop's query is unbounded on a large table** | low | `idx_staff_assignment_due (status, effective_from)`; a `LIMIT` per pass with the loop continuing until nothing is due; the table is small in this deployment |
| R7 | **Settlement and cancellation both act on one row** | low | status-guarded update + `409`; the existing index arbitrates slot races (§7) |
| R8 | **Token-claim semantics change is taken to be an architecture change** | medium | `O-VS04FU01-1` asks explicitly, with the recommendation that it is an implementation decision inside the approved architecture |
| R9 | **Scope creep into `Q-3`** — "while we are here, allow a receptionist two branches" | medium | `Q-3` is not this follow-up; it stays a Product Owner question (§10.4) |
| R10 | **The demo cannot show the feature** because `amsdp` lacks the two migrations | certain unless `VS-04-FU-02` is approved | stated in §10.1; no workaround is proposed inside this package |

### 10.4 `Q-3` and `Q-5` — quoted verbatim, with a disposition and a recommendation

Both were raised by `DR-WORK-03` and both remain **open**. They are quoted, not paraphrased, with the file and line
each sentence was read from. **Nothing in this package decides either of them.**

**`Q-3` — the question** (`docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md:123`):

> | **Q-3** | May a **non-doctor** staff member (receptionist, assistant) work across branches, and if so is that a new table (migration) or a grant-only arrangement? | Determines whether a migration is needed at all |

**`Q-3` — the position recorded when DR-WORK-03 was implemented** (same file, `:186`):

> | **Q-3** | **Deferred.** A non-doctor working across branches needs a new assignment table (a migration) or a grant-only arrangement, and no migration was approved | the approval's migration constraint | only the `doctor` role gains a second branch. A receptionist or assistant keeps the single branch their staff record holds — tested, not assumed |

**`Q-5` — the question** (same file, `:125`):

> | **Q-5** | Cross-branch conflict rules (a doctor cannot be in two branches at once) — is travel time modelled? | No model exists today; out of scope unless the owner says otherwise |

**`Q-5` — the position recorded when DR-WORK-03 was implemented** (same file, `:188`):

> | **Q-5** | **Out of scope, unchanged.** No travel-time or cross-branch conflict model exists | item 5 says nothing about conflicts; §5's Q-5 verdict stands | a doctor can still be booked in two branches at the same minute. Nothing in this package pretends otherwise |

**Status today.** Both are **open**. `POB-34` recorded that it did not decide them (§3: *"It does not decide `Q-3` … or
`Q-5`"*), and `VS-04`'s report and amendment do not close them.

| Question | Does it block `VS-04-FU-01`? | Which slice it really belongs to | Recommendation (the agent's, not a decision) |
|---|---|---|---|
| **`Q-3`** | **No.** This package works inside the existing single-branch-per-session model | `VS-05` (operational role surfaces) and the assignment model it inherits | **Keep it open, and keep it out of this follow-up.** The brief's own words are that a "yes" needs *either* a new assignment table (a migration under `GATE-MIG`) *or* a grant-only arrangement; both are design changes to the scope model that `VS-04` deliberately did not open. Recommend the Product Owner answers it **before `VS-05` is authorised**, not inside `VS-04-FU-01` |
| **`Q-5`** | **No.** No crossing, conflict or travel-time concept is in this package | not `VS-04`; a scheduling concern | **Keep it open and out of scope** exactly as recorded. Nothing in this package models conflicts or travel time, and the package should not be read as implying that it does |

**Why they are in this package at all.** The Product Owner asked for their **disposition**. The disposition proposed is:
**carried, not closed** — each stays an open Product Owner question, each is named as out of this follow-up's scope, and
neither is silently absorbed into "scheduled role operations".

### 10.5 Open Product Owner questions raised by this package

| ID | Question | Recommendation |
|---|---|---|
| **`O-VS04FU01-1`** | May the token's `role` claim become **advisory** — the database row deciding the role on every request? | **Yes.** It is a tightening (a superseded or revoked role stops working on the next request), consistent with how capability grants already behave, and it is the only way "activates at its stated instant" can be true for an existing session |
| **`O-VS04FU01-2`** | **C1** (derive role **and** branch; add a switched-branch claim to keep DR-WORK-03's session choice) or **C2** (derive role only; branch takes effect at next sign-in, up to 12 h)? | **C1**, if the Product Owner is content with one extra claim on a switched token. **C2** is acceptable **only** with the 12-hour branch lag recorded as a limitation |
| **`O-VS04FU01-3`** | Where should the `/onboarding` link live: the **public landing page** (recommended, it is a public page) or the staff login page? | public landing page; it avoids a second protected-file act |
| **`O-VS04FU01-4`** | The settlement interval, and whether a staleness signal is wanted (a readiness field, or an audit row per automatic activation) | 30–60 s; no audit row (the history row is the record); warn on staleness rather than failing readiness |
| **`O-VS04FU01-5`** | Should `GET …/role-assignments` also return the **effective** role the server would now derive, in addition to `staff_users.role`? | **Yes** — a screen should never show a role the server would not enforce |
| **`O-VS04FU01-6`** | May an **active** assignment be ended early by a separate act, or only by a scheduled successor? | out of scope for the first pass; the cancel route refuses a non-`scheduled` row with `409` |
| **`O-VS04FU01-7`** | Should the `/staff-roles` screen get a **Cancel** control, or is the route enough for this pass? | include it — a route nobody can reach from the UI repeats the dead-end this follow-up exists to remove |
| **`O-VS04FU01-8`** | Should the sweep skip due rows for a person who is no longer `active`? | no — settle, and let the auth gate refuse (`common/auth.py:382-383`). The scheduled record should not depend on a later status change |
| **`O-VS04FU01-9`** | Is `frontend/pages/public/index.js` a protected file under `GATE-PROTECTED-FE`? | treat it as protected until said otherwise |
| **`O-VS04FU01-10`** | **`Q-3`** and **`Q-5`**: are they dispositioned as *carried, not closed* (§10.4)? | yes — carried, both out of this follow-up's scope |

---

## 11. Sequence and estimate

**An estimate, not a commitment, and not a schedule.** It assumes the gates are passed and the questions in §10.5 are
answered; it is expressed in engineering days (eng-days) in the form the master plan uses.

| Step | Work | Depends on | Estimate |
|---|---|---|---|
| **W0** | Product Owner answers §10.5 and passes `GATE-IMPL` and `GATE-PROTECTED-FE` | — | — |
| **W1** | `effective_assignment(...)` helper + auth-boundary resolution in **both** `get_current_user` and `get_optional_user`, with the fallback rule and the C1/C2 branch decision | W0 | 1.5 |
| **W2** | The in-process settlement sweep in `identity/main.py` (guarded, logged, lifespan-managed, idempotent) | W1 (shares the helper) | 1.0 |
| **W3** | The cancel route + history row + audit + `409`/`404`/`403` behaviour | W1 | 1.0 |
| **W4** | Frontend: the `AppShell` nav entry, the public onboarding CTA, the i18n keys in `bn` and `en`, the optional Cancel control | W0 (`GATE-PROTECTED-FE`) | 0.5 |
| **W5** | Tests: the 17 properties of §8.1, the regression suites of §8.1, the four mutation checks of §8.4 | W1–W4 | 1.5 |
| **W6** | Documentation and evidence: the implementation report, the register entry, the Docs Index revision, publication under §14 | W5 | 0.5 |
| | **Total** | | **≈ 6 eng-days** |

**Sequencing notes.** W1 and W3 are independent of the frontend; the frontend half (W4) cannot start before
`GATE-PROTECTED-FE` passes, so if the Product Owner answers the backend questions first, W1–W3 can proceed and W4 wait.
**Demonstrating the result on the development/demo host needs `VS-04-FU-02`** — `amsdp` has neither the `VS-03` nor the
`VS-04` tables, so a routine deployment of this feature could not show it working until those migrations are approved
and applied. That is a reason the Product Owner may prefer to decide `VS-04-FU-02` before W5's deployment step rather
than after.

## 12. Register and index references

| Artefact | Where |
|---|---|
| This package | `docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md` |
| The acceptance that carried `VS-04-FU-01` | `docs/decisions/AMSDP_POB-35_VS-02_VS-03_VS-04_Acceptance_and_Follow_Ups_Decision_Record_V1.0.md` |
| Execution register entry | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§130** |
| Docs Index | `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 189** (including the `decisions/` table row for `POB-35`) |
| The gaps this closes | `docs/implementation/AMSDP_VS-04_Completion_Report_V1.0.md` §8.4, §8.5, §12.7.4, §12.7.5; `docs/implementation/AMSDP_VS-03_Completion_Report_V1.0.md` §7.3 |
| The gates | `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4.1 (`:133-148`) |
| `Q-3` / `Q-5` | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` `:123`, `:125`, `:186`, `:188` |
| The slices this builds on | `docs/decisions/AMSDP_POB-34_Branch_Administrator_Staff_Management_Decision_Record_V1.0.md`; `docs/implementation/AMSDP_VS-04_Completion_Report_V1.0.md` §12 |

## 13. What this package is not, and how it complies with `.clinerules`

- **Not an authorisation.** Nothing here may be implemented until `GATE-IMPL` and (for the frontend half)
  `GATE-PROTECTED-FE` are passed. `VS-05` is not authorised by it, and is not touched by it.
- **Not an implementation.** No code, no schema, no migration, no database access, no build, no deployment, no commit
  of application code.
- **Not a decision on `Q-3` or `Q-5`.** Both are quoted and carried (§10.4).
- **Governance applied (`.clinerules` §4):** documentation (§11, §12); authentication/RBAC (`saas-auth-and-authorisation.md`
  as adapted, Business Rules §7–8, `common/auth.py`, `common/permissions.py`); multi-tenant and branch isolation
  (`saas-multitenant-data.md`, the fail-closed `404`); queue/workflow transitions and concurrency
  (`saas-api-throttling.md`, adapted); audit (`saas-observability.md`, adapted); database schema assessment
  (`saas-multitenant-data.md` §4–5, `common/models.py`, the Alembic chain).
- **Skills: none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** no secret read or quoted; the principal's org and branch still come from the token;
  cross-tenant and cross-branch still fail closed with a non-disclosing `404`; denials are recorded; one tenant key;
  no capability claimed that was not verified; no test claimed as run that was not run.
- **Evidence level of this document:** `INSPECTED`. Every `[EXISTING]` claim cites a file and line opened in this
  session; anything cited from a report rather than re-read is named as such (§2, closing paragraph).
