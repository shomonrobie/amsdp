# AMSDP — W4.2 / MP-16 Blocked-Period Settings Screen — Implementation Report v1.0

- **Date:** 2026-11-28
- **Work package:** WP-07 (Master Implementation Programme **W4.2**, feature **MP-16**)
- **Domain(s):** frontend UI (settings), scheduling rules, tenant/branch isolation, audit preservation
- **Status, stated per artefact —** IMPLEMENTED **yes** · TESTED (frontend rules, source
  contract, production build) **yes** · TESTED (backend endpoints) **no — PostgreSQL BLOCKED (B-5)** ·
  VERIFIED **no** (no browser run and no live API call on this host)
- **Report location:** `docs/implementation/` (§11). No document was moved, renamed or overwritten;
  no migration-manifest entry is required.

---

## 1. What the package asked for, and what governs it

The programme's W4.2 checklist (lines 337–344 of
`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`) asks for a staff/admin UI
that can **create, view, edit and remove** blocked periods, validates date/time ranges, overlap and
branch/doctor scope, **preserves reason capture and the audit trail**, and proves blocked periods
affect booking availability.

Governing documents read before any code was written (§4 routing rows *Queue / scheduling* and
*Frontend UI*):

| Document | What it decided here |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §15 | A blocked period belongs to a **schedule** (hence to one doctor and one branch); it is cancelled, not deleted. |
| `docs/implementation/AMSDP_MP-16_Blocked_Periods_Report_V1.0.md` | The API contract that already exists and is the authority the screen must mirror. |
| `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3 (adapted `saas-frontend-ux.md`, `saas-multitenant-data.md`) | UI is never the safety boundary; the tenant comes from the token; no second tenant column. |
| `.clinerules` §3 | Cross-tenant access fails closed as **404**; audit events are append-only; denial is never silent. |

The API was **read, not changed**: `backend/scheduling/blocks.py` already implements BR §15 in full
(3 routes, `MAX_BLOCK_DAYS = 366`, `MIN_REASON_LENGTH = 3`, `MAX_REASON_LENGTH = 200`). This package
adds the missing screen and nothing on the server.

---

## 2. The API the screen mirrors (verified by reading the source)

| Method | Route | Authority | Notes |
|---|---|---|---|
| `POST` | `/api/v1/schedules/{schedule_id}/blocks` | `require_permission("schedule.manage")` → **403** for anyone else | 201; `end_date` defaults to `start_date`; `422` if `end_date < start_date`, if the span exceeds 366 days, or if the reason is shorter than 3 characters; `doctor_id` is copied **from the schedule row**, never from the body; audit `schedule.blocked` with `after=block_dict(row)` and the reason |
| `GET` | `/api/v1/schedules/{schedule_id}/blocks` | `get_current_user` (any authenticated member of the org) | `date_from` / `date_to` filter by **overlap**, not containment; `include_cancelled=false` by default; ordered by date, then all-day blocks first, then start time |
| `DELETE` | `…/blocks/{block_id}` | `require_permission("schedule.manage")` | **Cancels** — the row is kept with `status="cancelled"`, `cancelled_by`, `cancelled_at`, `cancel_reason`; `422` if already cancelled; audit `schedule.block_cancelled` with `before`/`after` |
| — | *(none)* | — | **There is no `PUT`/`PATCH`.** A block cannot be edited in place. |

Both `GET` and `DELETE` resolve the schedule through `scoped_schedule`, which returns **404** for a
schedule that is missing, in another organization, or outside the caller's branch scope — the
non-disclosing failure `.clinerules` §3 requires.

---

## 3. What was built

Four files, no dependency added:

1. **`frontend/lib/scheduling/blocks.js`** (new) — the React-free rules module, so the decisions are
   testable without a browser: `blocksPath` / `blocksQuery` / `blockPath` (the three URLs, built in
   one place), `validateBlock` (date parse, `end >= start`, ≤ 366 days, window `start < end`, reason
   3–200 characters), `readBlocks` (a *boolean* interpreter for a failed read, so the UI can say
   "could not read" instead of rendering "no blocks"), `schedulesFromSessions` (a schedule list
   derived from the branch's own sessions), `pendingBlock`, `overlappingBlocks` and `pendingCancel`.
2. **`frontend/pages/schedule-blocks.js`** (new) — the MP-16 screen: branch selector →
   schedule selector → blocks table, a "show cancelled" toggle, a create modal and a cancel modal.
3. **`frontend/components/AppShell.js`** — one navigation entry (`/schedule-blocks`) so the screen is
   reachable at all.
4. **`frontend/lib/i18n.js`** — ~35 `blk*` / `blockedPeriods` keys in **both** Bangla and English.

### 3.1 Three deliberate non-inventions

These are the points where the checklist asks for something the approved design does not permit.
Each was refused **by name**, not silently skipped.

| Checklist word | Built | Why |
|---|---|---|
| "edit" | **not offered** — the screen states in a notice that a block cannot be edited, only cancelled and re-created | the API has no update route, and editing a block would rewrite the record the audit trail describes. Inventing a `PATCH` would have been a new backend surface outside this package. |
| "remove" | **cancel** (`DELETE` keeps the row) | BR §15 and MP-16: cancelled blocks stay visible under the "show cancelled" toggle with their actor and reason. |
| "overlap" | **warns, then saves** | the service accepts overlapping blocks and treats them as a union of unavailable time; refusing an overlap in the browser would have been a *stricter* rule than the server, i.e. the UI inventing policy. The modal shows which existing blocks overlap and still lets the operator save. |

### 3.2 Scope and isolation decisions

- **The body never carries `doctor_id`, `organization_id` or `branch_id`.** The request is
  `{start_date, end_date?, start_time?, end_time?, reason}`; everything else comes from the schedule
  row on the server. The screen therefore cannot block a doctor who did not ask for leave.
- **Schedule ids come only from the branch's own `/sessions` response** (`schedulesFromSessions`).
  The page offers no free-text schedule id, so a cross-branch or cross-tenant schedule cannot be
  guessed from the UI.
- **`schedule.manage` gates the controls, not the truth.** Without it the screen renders read-only
  and says which permission is required; the route keeps its own `require_permission` guard. A
  disabled button is not authorization and is not presented as such.
- **Reason capture is preserved end to end.** Creation requires ≥ 3 characters (the server's own
  floor, mirrored as a constant that the test reads out of the backend source); cancellation takes an
  optional reason that lands in `cancel_reason` and in the audit event.

---

## 4. Tests and evidence

`frontend/tests/schedule-blocks.test.mjs` — **24 tests, 24 pass, 0 fail** (`var/w42_blocks_tests.txt`).
They are grouped by the claim they defend:

| Group | What is asserted |
|---|---|
| URL builders | the three paths are built from the schedule id, the query carries `date_from` / `date_to` / `include_cancelled` **only when set**, and the id is URL-encoded |
| Body scope | **no** `doctor_id`, `organization_id` or `branch_id` is ever placed in a create body — the test fails if any of the three names appears in the module's request builder |
| Bounds | `end < start` refused; a span of 367 days refused and 366 accepted; `start_time >= end_time` refused; a 2-character reason refused, 3 accepted, 201 characters refused and 200 accepted |
| Backend mirror | the test **reads `backend/scheduling/blocks.py`** and asserts the page's constants equal the server's (`366`, `3`, `200`) and that the routes it calls are `POST`/`GET`/`DELETE` on the documented paths — a change on either side turns the test red |
| Overlap semantics | two overlapping blocks are **reported** by `overlappingBlocks` and the modal is still allowed to submit; a non-overlapping block is not reported; a cancelled block is excluded from the warning set |
| Cancelled blocks | a cancelled row is hidden from the default list, kept under `include_cancelled`, shows its canceller and reason, and offers no cancel action |
| Ordering | all-day blocks sort before timed blocks on the same date, then by start time |
| `schedulesFromSessions` | derives one entry per schedule, deduplicates, ignores sessions without a schedule id, and labels with the doctor and chamber it was given — never inventing a branch |
| Page contract | the page issues **no `PUT` and no `PATCH`**; `schedule.manage` is checked in the UI *and* the server keeps its guard; the page contains no scope field of its own |
| Reachability | `/schedule-blocks` has an entry in `AppShell.js` |
| Regression guard | the page file **closes like a component file** (see §5) — this is the test that would have caught the defect below |
| i18n parity | every caption the screen uses exists in both dictionaries, and the Bangla and English `blk*` key sets are identical |

Whole frontend suite: **`tests 584 / pass 582 / fail 0 / skipped 2`** (`var/w42_fe_tests2.txt`) — up
from the 560/558/0/2 recorded for WP-06. The two skips are the standing Q-3 pair, unchanged and not
caused by this package. Production build: **`✓ Compiled successfully`, exit 0**; `/schedule-blocks`
**4.19 kB / 140 kB**, `/queue-settings` **2.52 kB / 113 kB** (`var/w42_build3.txt`).

### 4.1 What is *not* tested, and why

The DB-backed half of the contract lives in two backend files that **could not be executed on this
host**:

```
backend/scheduling/tests/test_schedule_blocks.py
backend/appointment/tests/test_blocked_booking.py
```

Both **collect** and then fail in `sqlalchemy.engine.base.Connection` at
`self.pool.connect()` — no reachable PostgreSQL (the standing **B-5** blocker:
`1 warning, 35 errors in 89.46s` for the scheduling file alone, saved to `var/w42_backend_blocks.txt`;
running both files together gives `51 errors`). They were **not** skipped, mocked or rewritten to hide
the gap. The claims they would prove — the `403` for a principal without `schedule.manage`, the
cross-tenant `404`, the audit `before`/`after` pair, and "a blocked slot is published as unavailable
and refused at booking" — therefore remain **IMPLEMENTED, unrun here**. The programme's last W4.2 line
(*"Verify blocked periods affect booking availability correctly"*) is answered by pointing at those
existing tests and the enforcement code that already ships with MP-16; it is **not** re-verified by
this package and is not claimed as such.

---

## 5. A pre-existing defect that had to be repaired first

Before any W4.2 code was written, the W4.1 deliverable `frontend/pages/queue-settings.js` was found
**structurally broken on disk**: a helper's `setValue` call was mis-nested inside the arrow function,
the component never closed, and a stray `};` sat at the end of the file. The file is untracked
(`?? frontend/pages/queue-settings.js` in `git status`), so there is no committed baseline to diff
against and no way to date the damage; what matters for this report is that the tree, not the earlier
record, is what was built and tested. Repaired at 09:59:39 and proven by the next build
(`var/w42_build0.txt`: `✓ Compiled successfully`, `/queue-settings` **2.52 kB / 111 kB**).

The same *class* of mistake then appeared in the new page. Two builds failed with

```
./pages/schedule-blocks.js
Error:
  x 'import', and 'export' cannot be used outside of module code
    ,-[E:\amsdp\frontend\pages\schedule-blocks.js:51:1]
```

(`var/w42_build.txt`, 10:04:33; again at 10:06:56 in `var/w42_build2.txt`) — a `return (` that closed
an arrow block instead of returning from it, so the component's `export default` landed inside a
function body. Fixed at 10:07:08; `var/w42_build3.txt` compiles both routes.

Because this defect is invisible to a syntax-only reader and produced *no* test failure in the 560
existing tests, a **regression guard** was added to `tests/schedule-blocks.test.mjs` (§4, "closes like
a component file"): for both `schedule-blocks.js` and `queue-settings.js` it asserts that the file ends
with the component's closing `}`, that exactly one component-level `return (` exists, and that
`</AppShell>` appears after it. A page that builds but renders nothing now fails a test.

---

## 6. Limitations and open items

1. **Nothing is VERIFIED.** No browser was run against the screen and no live API call was made; the
   host has no reachable PostgreSQL and the standing instruction was not to start services.
2. **Backend tests unrun** — `backend/scheduling/tests/test_schedule_blocks.py` (35) and
   `backend/appointment/tests/test_blocked_booking.py` (16) collect but cannot execute (B-5).
3. **No edit capability** (§3.1). If the owner wants in-place editing of a block, that is a new
   backend route with its own audit and migration review — a decision, not a screen change.
4. **The screen reads schedules from `/sessions`.** A schedule with no session cannot be reached from
   this screen. That mirrors the data model (every block is a schedule's block) but it is a
   discoverability limit worth naming: a doctor on leave whose sessions were all retired cannot be
   blocked from here.
5. **Overlap is warned, not prevented** — matching the server. Two operators blocking the same hour
   will both succeed; the union is what the availability arithmetic applies.
6. **Month-scale UI.** The screen lists blocks in a table with date filters rather than drawing a
   calendar; a calendar view is a presentation upgrade, not a correctness one, and was not invented.

---

## 7. Governance and skill compliance (§6 of `.clinerules`)

| Domain (§4 routing) | Governance applied | Evidence it was followed |
|---|---|---|
| Frontend UI | adapted `saas-frontend-ux.md`, AMSDP UI/UX assessment, shared components | reuse of `AppShell`, `Modal`, `LoadingState`, `EmptyState`, `ErrorAlert`, `SuccessAlert`, `lib/facility.js`; no new dependency; ~35 keys added to the single `lib/i18n.js` in both languages (MP-28's one dictionary preserved, asserted by the parity test) |
| Backend API / scheduling | adapted `saas-application-security.md`, Business Rules §15 | API read and **not modified**; the screen mirrors the server's constants, read out of the backend file by the test |
| Auth / RBAC | adapted `saas-auth-and-authorisation.md`, Business Rules §7–8 | `schedule.manage` gates the controls; the server's own `require_permission` guard untouched; "hidden button ≠ authorization" stated in the page and asserted in the test |
| Multi-tenant data | adapted `saas-multitenant-data.md`, `backend/common/auth.py` scope checks | org from the token, branch from the schedule row; no scope field in any body (asserted); `organization_id` remains the only tenant key |
| Audit | adapted `saas-observability.md`, Business Rules Part X | nothing written by the screen can skip the server's audit; cancel keeps the row so the trail stays complete |

- **Skills:** none installed in this workspace (`.clinerules` §5 — verified: no `.clinerules/skills/`,
  `.claude/skills/` or repo `skills/` directory). No skill was used and none is claimed; governance
  documents took the skill slot, as §4 requires.
- **Tests/verification:** as reported in §4 — 24/24 focused, 584/582/0/2 whole suite, build exit 0,
  backend blocked and stated.
- **Deviations:** the three non-inventions in §3.1 and the item in §6.3; each is reported, none is
  silently downgraded.
- **Placement:** this report is written to `docs/implementation/` per §11; no document was moved,
  renamed or overwritten, so no migration-manifest entry applies. Index update: see
  `docs/governance/AMSDP_Docs_Index_V1.0.md`.
