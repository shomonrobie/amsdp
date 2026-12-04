# DR-WORK-04 — Doctor Leave and Schedule-Change Requests

| | |
|---|---|
| **Work package** | DR-WORK-04 — doctor leave and schedule-change requests |
| **Date** | 2026-12-04 (Asia/Dhaka, +06:00) |
| **Status** | **IMPLEMENTED and TESTED.** Not deployed. Not VERIFIED live. **Not ACCEPTED.** |
| **Migration** | `d1a4c7e92b38` written and reviewed — **not applied anywhere**, and applying it needs a separate Product Owner approval |
| **Location** | `docs/implementation/AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` |

`IMPLEMENTED` means the code exists and is reachable. `TESTED` means the named tests pass **in this
tree**, and the list in §8 is the run that actually happened. `VERIFIED` means a second, independent
artefact confirms it — a live API call, a browser run, a database read — and **none of that was done
here**: no service was deployed and no database was touched (`.clinerules` §13.5, §14.3). Nothing in
this document is `ACCEPTED`; that word belongs to the Product Owner.

---

## 1. What was asked

The work order set nine rules. They are quoted here as the acceptance the code has to meet, so a
reader can check the implementation against them rather than against my description of it:

1. a doctor submits a request with branch, date/time range, request type and explanation;
2. the request receives a pending status;
3. an appropriately authorised administrator reviews it;
4. the administrator approves or rejects it, with an auditable decision;
5. before approval is applied, all affected appointments are identified and the consequences shown;
6. appointments are **not** silently cancelled, transferred or rescheduled;
7. appointment ownership and history are preserved;
8. the actor, timestamps, previous values, new values and decision reason are recorded;
9. conflicting or duplicate requests are prevented.

Plus the scope rules: a doctor manages only their own requests and assigned branches; an
administrator stays inside their organization and branch authority; tests must not run destructively
against the live application database; and a migration must be prepared but **not applied** without
its own approval.

---

## 2. What already existed, and what was missing (Phase 1)

Read before writing anything: `backend/scheduling/blocks.py`, `backend/scheduling/main.py`,
`backend/scheduling/sessions.py`, `backend/common/schedule_blocks.py`,
`backend/common/schedule_sessions`-adjacent helpers, `backend/common/auth.py`,
`backend/common/permissions.py`, `backend/common/audit.py`, `backend/common/models.py`,
`backend/appointment/cancellation.py`, the `backend/tests/` patterns
(`amsdp_test_support.py`, `test_doctor_schedule_and_queue_scope.py`), and the frontend's
`lib/scheduling/blocks.js`, `pages/schedule-blocks.js`, `components/AppShell.js`, `lib/i18n.js`,
`lib/auth.js`, `tests/schedule-blocks.test.mjs`.

**Reusable, and reused rather than duplicated**

| Existing piece | What this package does with it |
|---|---|
| `schedule_blocks` table + `POST/DELETE /api/v1/schedules/{id}/blocks` (MP-16) | Approval writes **one ordinary block** through these rules. The bookable-hours read (`available-slots`) and the booking guard in `appointment` therefore need **no change at all** and cannot disagree with the request. |
| `common/schedule_blocks.covers()` | The impact query asks *that* function which bookings a request's window covers, so "affected appointment" has one definition in the tree. |
| `common/slots.is_hhmm`, `normalise_window`, `window_label` | Window validation and wording, unchanged. |
| `scheduling/blocks.scoped_schedule()` | Filing a request resolves the schedule with the **same** tenant → branch → doctor-scope order the block routes use. |
| `common/auth.branch_accessible`, `AuthContext.doctor_scope/may_read_doctor` | Branch and doctor scope on every route. |
| `common/audit.record_audit`, `install_denial_audit` | Decision events; the service already records every 403/404/422. |
| `seed.demo_scratch_selfcheck._create_schema` | The disposable-SQLite test harness the scheduling scope tests already use. |
| `lib/scheduling/blocks.schedulesFromSessions` | The screen's schedule picker, so a schedule id from another branch cannot be typed in. |

**The gap.** A doctor could not ask for anything. `POST /schedules/{id}/blocks` requires
`schedule.manage`, which only the administrative roles hold — a doctor holds `schedule.read`. There
was no record of a request, no reviewer, no decision, no reason, and no way to see what an approval
would do to the appointments already booked. That is what DR-WORK-04 adds; nothing that existed was
rewritten.

---

## 3. What was built

| File | New / edited | What it is |
|---|---|---|
| `backend/common/schedule_requests.py` | **new** | The rules, pure: the four types, the four statuses, validation codes, window overlap, duplicate detection, impact summary, enforceability. No database, no FastAPI. |
| `backend/common/models.py` | edited | `ScheduleChangeRequest` — the table, its two check constraints and its partial unique duplicate index. |
| `backend/scheduling/requests.py` | **new** | The seven HTTP routes, the audit events, the impact preview and the three decisions. |
| `backend/scheduling/main.py` | edited | Includes the new router, with the same script-mode `ImportError` fallback the blocks router uses. |
| `backend/common/permissions.py` | edited | `schedule.request` added to the **doctor** role; reviewing needs `schedule.approve`, held only through the administrative `schedule.*` namespace. |
| `backend/alembic/versions/d1a4c7e92b38_add_schedule_change_requests.py` | **new** | Forward-only, idempotent migration. **Not applied.** |
| `backend/tests/test_schedule_request_contract.py` | **new** | 38 tests, no database. |
| `backend/tests/test_schedule_change_requests.py` | **new** | 22 tests against a disposable SQLite database through the real dependency chain. |
| `backend/tests/amsdp_test_support.py` | edited | `purge_org` deletes the new rows before the blocks they reference. |
| `frontend/lib/scheduling/requests.js` | **new** | The client half: body builders, decision rules, overlap warning, reading. |
| `frontend/pages/schedule-requests.js` | **new** | The screen: file, list, review with impact, approve/reject/withdraw. |
| `frontend/lib/auth.js` | edited | `schedule.request` added to the client mirror of the server matrix (the mirror test parses both). |
| `frontend/lib/i18n.js` | edited | 58 `scr*` captions in Bangla **and** English. |
| `frontend/components/AppShell.js` | edited | Navigation entry, gated on the same two capabilities. |
| `frontend/next.config.js` | edited | `/api/v1/schedule-requests` proxied to the scheduling service. |
| `frontend/tests/schedule-requests.test.mjs` | **new** | 26 tests, no browser. |

### The seven routes

| Method and path | Capability | What it does |
|---|---|---|
| `POST /api/v1/schedules/{schedule_id}/requests` | `schedule.request` | Files a request. Scope from the schedule row; duplicate or overlapping pending request = **409**. |
| `GET /api/v1/schedules/{schedule_id}/requests` | authenticated + branch/doctor scope | That schedule's requests, optionally by status. |
| `GET /api/v1/schedule-requests` | authenticated + scope | The review queue, pending first; filters narrow, never widen. |
| `GET /api/v1/schedule-requests/{id}/impact` | authenticated + scope | **Read-only preview**: the appointments an approval would sit on, the count, and whether the window can still enforce anything. |
| `POST …/{id}/approve` | `schedule.approve` | Creates exactly one block; requires `acknowledge_impact`; writes two audit events. |
| `POST …/{id}/reject` | `schedule.approve` | Requires a reason; changes no availability. |
| `POST …/{id}/withdraw` | `schedule.request` + requester | Only the person who filed it; a decided request cannot be withdrawn. |

---

## 4. The design decisions, stated plainly

### 4.1 A request records *unavailability*; the type says why

The one fact every request records is a period in which the doctor is unavailable — dates, plus an
optional time window inside each day. `request_type` (`planned_leave`, `sick_leave`,
`adjusted_hours`, `schedule_change`) is the reason class the doctor files it under, and it is what the
created block's reason is labelled with (`planned leave: family wedding`).

### 4.2 Approving writes one block; it never edits a schedule

This is the deliberate narrowing, recorded here rather than left for a reader to discover:

* **Leave and sick leave** need nothing more than a block. Done.
* **Adjusted hours and schedule change** are expressed as the hours the doctor will **not** work — "I
  start at 10:00 next week" is filed as 09:00–10:00 unavailability for those dates, with the reason
  carrying the arrangement. Approval blocks exactly those hours.
* Moving hours *later* or into another chamber is schedule **configuration**, which already has its
  own audited administrative path (`PATCH /api/v1/schedules/{id}` and the session create/update routes,
  with room-overlap conflict checks). This workflow deliberately does **not** duplicate it: an approval
  that could fail on a room conflict halfway through a decision is a worse contract than an honest one.
  **Open item O-1** in §10 asks the Product Owner whether that second effect should exist.

### 4.3 Appointments are never touched (rules 6 and 7)

No route in `scheduling/requests.py` constructs, updates or deletes an `Appointment`. Approval adds
unavailability; the bookings already inside it are **reported** so the desk can act deliberately
through the cancellation and reschedule routes that already own those acts and their audit. Asserted
three ways: a source-level AST guard, a post-approval database check, and the `rule` sentence the
impact payload itself carries.

### 4.4 The impact gate is mechanical, not advisory (rule 5)

`GET …/impact` returns the affected appointments and their count. `POST …/approve` **requires**
`acknowledge_impact` — the count the reviewer was shown — and recomputes it server-side inside a
`SELECT … FOR UPDATE` transaction. A mismatch is a **409** naming the current count, and nothing is
written. A reviewer cannot approve a consequence set they never looked at, and two reviewers cannot
both approve off a stale count.

### 4.5 A pending request changes nothing

A block is an *enforced* fact; a request is not. Had `pending` been a block status, every availability
read and every booking guard would have had to learn a workflow state, and one forgotten filter would
have made a doctor unavailable **because they asked**. So the request is its own table, and its only
effect is the block an approval creates (`applied_block_id`).

### 4.6 Duplicate and conflicting requests (rule 9)

* **Duplicate** — same schedule, same type, same dates, same window, still pending → **409
  `duplicate_request`**. Enforced twice: a service pre-check for the readable message, and a
  **partial unique index** (`uq_request_pending_duplicate`, `WHERE status = 'pending'`, times
  coalesced because PostgreSQL treats NULLs as distinct) so a race cannot slip a second row in.
* **Conflict** — a *different* type overlapping the same doctor's hours while a request is pending →
  **409 `conflict_request`**. Overlap uses the block module's own rule: a whole-day span overlaps
  everything on its dates, two windows overlap only where the hours intersect, and touching windows
  (one ending exactly when the next begins) do **not** overlap.
* *Decided* rows may repeat history: rejecting next month's identical request must be possible.

### 4.7 A window that has already passed

BR §13.7 says a configuration change applies prospectively. A request covering only past dates is
still filed, still reviewed and still approved — a doctor may report sick leave after the fact — but
the preview says plainly that it blocks nothing (`enforceable: false`, `past_only: true`), and that
answer is stored in the decision's impact snapshot. Nobody should believe a past day was protected.

### 4.8 Only one role asks, and only another grants

`schedule.request` is a **new** capability, held by `doctor` (and by the administrative roles through
the existing `schedule.*` namespace). `schedule.approve` is a new *name* but not a new authority: it
resolves through `schedule.*`, so it is held by `super_admin`, `org_admin` and `branch_admin` — and by
**nobody else**. A doctor therefore cannot both ask and grant, and no grant can hand either capability
out (`DELEGABLE_CAPABILITIES` is unchanged; a test asserts it).

---

## 5. The rule set (one table, one place)

`backend/common/schedule_requests.py` holds every decision; the route layer only maps them to HTTP.

| Rule | Refusal code | HTTP |
|---|---|---|
| Unknown request type | `request_type_unknown` | 422 |
| Missing / malformed / inverted / >366-day date range | `start_date_required`, `date_format`, `end_before_start`, `too_long` | 422 |
| Half a window, unreadable clock, inverted window | `half_window`, `time_format`, `window_order` | 422 |
| Reason missing, shorter than 3, longer than 200 | `reason_required`, `reason_short`, `reason_long` | 422 |
| Duplicate pending request | `duplicate_request` | 409 |
| Overlapping pending request | `conflict_request` | 409 |
| Deciding a decided request | `already_decided` | 409 |
| Approval whose acknowledged count is stale | `impact_mismatch` | 409 |
| Rejection with no reason | `decision_reason_required` | 422 |
| Withdrawal by anyone but the requester | `requester_only` | 403 |
| Request/schedule outside the caller's tenant, branch or doctor scope | *(none)* — `not found` | 404 |

The 404 is deliberately indistinguishable from an unknown id (`.clinerules` §3, non-disclosing). Every
refusal passes through `install_denial_audit`, so a denial is recorded rather than swallowed.

---

## 6. Migration `d1a4c7e92b38` — prepared, **not applied**

One table, two check constraints, five indexes, no other schema change:

* `ck_request_dates_ordered` (`end_date >= start_date`) and `ck_request_window_pair`
  (`(start_time IS NULL) = (end_time IS NULL)`) — an inverted range or half a window is a database
  refusal as well as a service one;
* `uq_request_pending_duplicate` — partial unique on `WHERE status = 'pending'`, with the two time
  columns indexed through `coalesce` (`postgresql_where` **and** `sqlite_where`, so the scratch-SQLite
  suites build the same shape);
* forward-only and idempotent: `has_table` guard for the table, `CREATE INDEX IF NOT EXISTS` for every
  index, so a second `upgrade` is a no-op;
* the downgrade **refuses** while any row exists (`SELECT count(*)` before it touches the schema),
  because dropping the table would delete the record of who asked, who decided and why;
* `down_revision = 'c9a2f4b8d1e7'`, which was the single head of the chain before this revision. A test
  recomputes the graph from every file and asserts `d1a4c7e92b38` is now the **single** head (the chain
  contains one merge revision, `a9c4e1f7b2d8`, with two parents, so this is a real check rather than a
  formality).

**It has not been run against any database.** `.clinerules` §13.5 forbids pointing a schema change at
`amsdp` or `amsdp_demo` without a separate, explicit approval, and none was requested for DR-WORK-04.
Applying it is a separate act, under the approved deployment procedure (`alembic current` first, a
verified backup before any upgrade, a second `upgrade` to prove idempotency, then a catalogue re-read).
Until it is applied, the routes will fail at the first write with a missing-table error — that is the
honest state of an unapplied migration, and it is why deployment is not claimed.

---

## 7. Why the tests can run at all, and what they still do not prove

The API tests use the harness `test_doctor_schedule_and_queue_scope.py` established: a **disposable
SQLite file** created from the product's own metadata (`seed.demo_scratch_selfcheck._create_schema`),
with every service module's `SessionFactory` bound to it for the duration. Real JWTs are minted from
real `staff_users` rows, so every request travels the production chain — token → role → capability →
tenant/branch/doctor scope. `amsdp`, `amsdp_demo` and `amsdp_test` are never opened, which is why no
destructive-test approval was needed (`.clinerules` §13.5).

**What that cannot prove, and is therefore not claimed:**

* **PostgreSQL-specific behaviour.** `_create_schema` drops the UNIQUE flag from PostgreSQL-only partial
  indexes for the SQLite DDL, so the *database-level* duplicate guarantee is exercised by neither suite.
  What is asserted instead: the index exists, is unique, and carries the partial clause (contract test),
  and the service pre-check answers 409 (API test).
* **`SELECT … FOR UPDATE` under real contention.** SQLite serialises writers; two admins approving the
  same request simultaneously needs PostgreSQL. Written, not executed.
* **Any live call or browser run.** Nothing is deployed, so nothing is verified live.

---

## 8. Verification actually performed

Every figure below is a run that happened in this tree on 2026-12-04. Nothing is carried over from
another document, and nothing is inferred from a green suite elsewhere.

| Command | Result |
|---|---|
| `python -m pytest tests/test_schedule_request_contract.py -q` (from `backend/`) | **38 passed** |
| `python -m pytest tests/test_schedule_change_requests.py -q` | **22 passed** |
| both modules together | **60 passed** in 1.98 s |
| `python -m pytest tests/test_schedule_audit_coverage.py tests/test_service_import_modes.py tests/test_doctor_schedule_and_queue_scope.py -q` | **42 passed** — the scheduling audit guard, the script-mode import guard and the pre-existing schedule/queue scope suite are unregressed |
| `npm test` (whole frontend suite) | **866 tests, 864 passed, 0 failed, 2 skipped** (both skips are pre-existing `next/dist/build/swc unavailable in this install`) |
| `node --test tests/schedule-requests.test.mjs` | **26 passed** |
| `npm run build` (Next production build) | **succeeded**; `/schedule-requests` built at 6 kB |

The 38 contract tests are the rules, the permission matrix, the table's constraints, the migration's
idempotency and single-head property, and the source guards (every write route audits; every write
route asks for a capability; no scope field is read from a body; no appointment is mutated). The 22 API
tests are the workflow seen through HTTP:

`filing creates a pending request and no block` · `the doctor's own list shows it` · `a duplicate is 409`
· `an overlap of another type is 409 while a separate window is accepted` · `a colleague's schedule is
the same 404 as an unknown id` · `another branch is 404` · `a multi-branch doctor files in the branch
their session carries` · `the impact preview lists only the occupying bookings` · `a doctor cannot
approve their own request (403)` · `a stale acknowledgement writes nothing` · `approval creates exactly
one block and records the decision` · `no appointment is cancelled, moved or re-stamped` · `the
approved window is published as blocked and the next hour is not` · `a decided request cannot be
decided again` · `a rejection needs a reason and changes no availability` · `a receptionist cannot file`
· `only the requester may withdraw, and only once` · `the queue is branch-scoped while the
organization sees both` · `a branch administrator cannot open another branch's request` · `another
tenant sees nothing` · `a past window is approved as a record and enforces nothing` · `the audit trail
holds every step with its actor`.

### What is **not** verified

* No deployment, no container rebuild, no Ubuntu change of any kind.
* No live API call and no browser run against a deployed stack.
* No PostgreSQL run: the migration is unapplied and the PostgreSQL-only constraints are unexercised.
* Nothing accepted by the Product Owner.

---

## 9. Governance and Skill Compliance (`.clinerules` §6)

**Applicable governance documents, read in this session and applied**

| Domain (§4) | Documents read | How they were applied |
|---|---|---|
| Documentation routing | `docs/governance/AMSDP_Docs_Index_V1.0.md` | Read first, per §12; its `implementation/` and `plan/` rows chose this report's location and the register entry. Revision 125 records it. |
| Database schema / migrations | `.clinerules` §3, §11; `backend/common/models.py`; the migration chain (all existing revisions parsed) | Forward-only, idempotent, catalogue-guarded; refuses a destructive downgrade; head verified programmatically. |
| Backend API / service | `saas-application-security.md` (adapted); Business Rules Part II–X; `backend/common/permissions.py`; `backend/scheduling/blocks.py` as the house pattern | Scope from the token, then the schedule row; non-disclosing 404; audit on every write; refusals audited. |
| Auth / RBAC | Business Rules §7–§8, §54; `common/auth.py`; `common/permissions.py`; `frontend/tests/permissions-mirror.test.mjs` | One new capability for the doctor; reviewing reuses the administrative namespace; the client mirror was updated in the same commit and the mirror test passes. |
| Multi-tenant / multi-branch | Business Rules §4–§6; `common/branch_scope.py`; `common/auth.branch_accessible` | `organization_id` from the token only; a second branch is a 404; a two-branch doctor files per session branch; branch administrators cannot cross branches. |
| Audit | Business Rules §40; `common/audit.py` | Four submission/decision events plus the block's own `schedule.blocked`, each with actor, role, branch, before/after and reason. |
| Test safety | `.clinerules` §13.5; `common/test_safety.py`; `backend/conftest.py` | No destructive run: the API suite uses a disposable SQLite file; no `amsdp`/`amsdp_demo`/`amsdp_test` connection was opened. |
| Product rules | `docs/product/AMSDP_Business_Rules_V1.0.md` §13.7, §15, §19.6, §23.7, §40, §41, §54; `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (DR-WORK-04 row); the register's DR-WORK section | Prospective application, appointments preserved, one occupying-status vocabulary, minimised audit payload, no invented capability. |
| Git | `.clinerules` §14 | Focused commits, published to `hackathon-mvp`; the SHAs are recorded in the work-package register §83. |

**Skills.** No skill package is installed in this workspace (`.clinerules` §5 — no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). This work was done from the governance documents above, and **no
skill is claimed**.

**A governance tension, stated rather than hidden.** The DR-WORK-03 decision brief
(`docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` §7)
records that DR-WORK-02, DR-WORK-04 and DR-WORK-06 "are not to be started until their own semantics,
approvals and permissions are settled". This package was started on the Product Owner's explicit
instruction of 2026-12-04, which *is* that settlement for this package (the nine rules in §1) and is the
higher-precedence source (`.clinerules` §1 level 2). The brief's sentence is not overridden silently: it
is recorded here, and the semantics the instruction left open are listed in §10 rather than assumed.

---

## 10. What is not true, and what needs a decision

### Open items for the Product Owner

| # | Item | Why it matters |
|---|---|---|
| **O-1** | Should approving `adjusted_hours` / `schedule_change` also **edit** the schedule (session times, chamber) instead of only blocking the released hours? | Today it blocks the hours the doctor will not work and the reason carries the intended arrangement. Editing sessions is a larger, conflict-prone effect (room overlaps, `assert_no_conflict`). **Decision needed.** |
| **O-2** | Should a **receptionist** see a doctor's upcoming leave read-only, so the desk can plan? | Today the queue needs `schedule.read`, which a receptionist does not hold. A deliberate non-widening, but possibly operationally wrong. **Decision needed.** |
| **O-3** | Is a **notification** to the doctor on a decision required? | Not implemented: no notification path was in scope, and BR §35/§36 put messaging in another phase. **Decision needed.** |
| **O-4** | May `schedule.request` / `schedule.approve` be **delegated** to a named person? | Not added to `DELEGABLE_CAPABILITIES` — a grant may widen an existing authority, not invent one. **Decision needed.** |
| **O-5** | May a doctor file for a range that has **already started** (mid-leave)? | Today: yes, and the reviewer is told what can still be enforced (§4.7). If the answer is "no", it is a two-line rule. **Decision needed.** |

### Not verified, not deployed, not accepted

* Deployment to the Ubuntu host — **not requested, not performed**.
* Migration application — **needs its own approval** (§6).
* Live API and browser verification — **not done**.
* Product Owner acceptance — **not claimed**.

### Known limitations of what is implemented

* The impact preview lists at most 50 appointments in full while the count is always complete, so a
  year-long request cannot flood a browser.
* The duplicate guarantee is a partial **unique index** on exact identity, not an overlap constraint:
  overlapping-but-different requests are refused by the service, and a race could in principle admit two
  *overlapping* (not identical) pending rows. PostgreSQL `EXCLUDE` would need `btree_gist`, which this
  deployment does not have — the constraint `scheduling/sessions.py` already documents.

---

## 11. Publication

Published under `.clinerules` §14 in two commits — the implementation, then this document with its
index, register and roadmap entries — because a document cannot cite the SHA of the commit that
contains it. The code is **`67b6aeb`** (16 files, +3,957/−1); this record's own commit is recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§83** and in Docs Index **Revision 125**.

| What | Where |
|---|---|
| This report | `docs/implementation/AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` |
| Register entry | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §83 |
| Plan state | `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`, the DR-WORK-04 row |
| Index | `docs/governance/AMSDP_Docs_Index_V1.0.md`, the `implementation/` row and **Revision 125** |

---

## Addendum — the migration has now been exercised against PostgreSQL (4 December 2026)

*Appended under `.clinerules` §11: nothing above this line is rewritten. Read §9's "not verified" list
and §10's open items together with this addendum.*

### Ad-1 What changed

The Product Owner authorised the exercise this report said was outstanding, against **`amsdp_test` only**
and with the instruction to restore that database afterwards. Migration `d1a4c7e92b38` was therefore
applied, exercised and reverted. Everywhere this report says the migration **"has not been run against
any database"**, read instead:

> The migration has been run against **`amsdp_test`** and reverted (revision back to `c9a2f4b8d1e7`,
> table dropped, zero residue). It has **not** been run against `amsdp` or `amsdp_demo`.

### Ad-2 What it proved, and what it did not

| Property | Outcome |
|---|---|
| Idempotent upgrade | a second `alembic upgrade head` produced no migration line and no duplicate index |
| Partial duplicate index (`pending` only, NULL times coalesced) | `23505` on an identical pending insert and on the same window; an identical *decided* period accepted; a two-session race left exactly **one** row |
| Check constraints | `23514` for a half window (twice) and an inverted range; a single-day range accepted |
| Not-null and foreign keys | `23502` for a NULL `reason`; `23503` for an unknown doctor and an unknown `applied_block_id` |
| `SELECT … FOR UPDATE` reviewer gate | the second reviewer is refused at once (`55P03`, `NOWAIT`) or cancelled by `lock_timeout` (`55P03`); the neighbouring request stays lockable |
| Downgrade refusal | `RuntimeError` while a row exists, `alembic current` unchanged; a clean drop on the empty table |

**Not proved, and not claimed:** the **API layer** on PostgreSQL. No route was called — the review
exercises the schema and the lock primitive only. §8's 22 API backend tests and the frontend figures stay
SQLite/vitest results exactly as reported above, and **nothing in this report becomes VERIFIED live**.
**Nothing is ACCEPTED**, and the migration is **not applied to `amsdp`**.

### Ad-3 Two findings raised by the exercise

* **O-M1** — `schedule_change_requests.status` has **no CHECK constraint**: the database accepted
  `status='banana'`, and because the duplicate index is partial on `status = 'pending'`, a stray status
  also escapes duplicate protection. The four legal values live only in
  `common/schedule_requests.py`.
* **O-M2** — there is **no composite tenant key**: the database accepted
  `organization_id='demo-org-001'` with `branch_id='m6-branch'`, a branch of another organization. Reads
  stay safe (every query filters `organization_id` first), so no cross-tenant disclosure is created —
  but the tenant key is unenforced at row level.

Both are **beyond this package's approved scope** and are carried to the Product Owner; neither blocks
applying the migration. Open items **O-1 … O-5** of §10 are unaffected and remain open.

### Ad-4 Where the evidence lives

`docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md` — the full review,
with every command's output quoted verbatim (its §4, E1–E18), the restore proof (its §7), the nine gated
steps that would apply the migration to `amsdp` (its §6), and the risks that follow from a guarded
downgrade (its §8). Registered as **§84** of
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and **Amendment A-11** in
`docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`; the Docs Index revision that records it
carries both.

*End of addendum.*

---

## Deployment addendum — the migration is now applied to `amsdp`, and the feature is live (4 December 2026)

*Appended under `.clinerules` §11: nothing above this line is rewritten. Read §6 ("prepared, not applied"),
§9's "not verified" list and the first addendum together with this one.*

### De-1 What changed

The Product Owner authorised deployment of migration `d1a4c7e92b38` to the runtime database **`amsdp`** on
`192.168.68.108`, with the necessary service rebuild. Everywhere this report says the migration is
**"not applied to `amsdp`"**, or that the feature is **"not deployed"**, read instead:

> `d1a4c7e92b38` is **applied to `amsdp`** (revision `c9a2f4b8d1e7 → d1a4c7e92b38`, once, idempotent on
> re-run). `scheduling` and `frontend` were rebuilt from the published tree and are running. The workflow
> has been exercised **live** through the deployed stack. **Still not ACCEPTED.**

### De-2 What the live run proved that §8 could not

| Observation | Result |
|---|---|
| Doctor files `planned_leave` for their own schedule | `201`, row `89ed3f4f-b3a3-4ff4-b87b-3a00e9f882ba`, `pending`, whole-day, scope taken from the schedule row |
| The same request filed twice | `409 duplicate_request` — the three-way partial unique index answering through the API |
| Reviewer's queue | the request visible to `org_admin`, with the impact preview (0 affected appointments) |
| A doctor approving their own request | `403`, and **audited** as `request.denied … status=403` |
| An approval naming the wrong impact count | `409 impact_mismatch`, **nothing written** |
| Rejection with a reason | `200`, `decided_by` + `decided_at` stamped, the reason kept verbatim, **no block created** |
| A second decision | `409 already_decided` |
| Data integrity | appointments 2384, schedules 17, blocks 0, organizations 421, branches 268, staff 1748, patients 2994 — **identical**; `audit_events` +3 (submitted, rejected, denied) |
| Health | 10/10 containers healthy, 8/8 readiness `200`, `/schedule-requests` `200`, 0 error lines |
| Independent probe | `_tools/amsdp_live_readonly_check.py` → **PASSED**, 75 routes, 26/26 pages, deployed head = tree head, 0 failures |
| Suites re-run at the deployed commit | **60** backend, **26** frontend — all pass |

**Deliberately not done live:** approve. It creates a `schedule_blocks` row and would change a doctor's
availability as a *side effect* of a deployment check; its refusal path was exercised instead. So the
approval branch's live behaviour remains covered by the tests, not by this run.

### De-3 What is still not true

**Nothing is ACCEPTED.** One controlled workflow is not a suite on PostgreSQL. The pre-migration dump is
integrity-checked but **not restore-proven** (no scratch database was authorised). No load or query-plan
measurement. No browser automation — pages are proved *served*, not *rendered*.

**Two gaps are now live**, both raised by the first addendum and unchanged by deployment: **O-M1** (no `CHECK`
on `status`) and **O-M2** (no composite tenant key). Applying the migration made them operative on the real
table; it did not answer them. **O-1 … O-5** of §10 remain open.

**One row remains by design:** the rejected verification request stays in `schedule_change_requests`, because
deleting it was not authorised and would strand the audit events that name it.

### De-4 Where the evidence lives

`docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
— the full deployment and live-verification record, with the backup's checksum, the upgrade output, the live
catalogue, the eleven API checks, the count-by-count integrity proof, the probe's findings and the rollback
position. Registered as **§85** of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, **Amendment
A-12** in the master plan, and **Revision 127** of the Docs Index; the PostgreSQL review now carries an
execution-status note so its §6 procedure is no longer hypothetical.

*End of deployment addendum.*


