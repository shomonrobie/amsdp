# AMSDP — Scheduling P2: read-only preview, per-row results, retry of refused rows

**Work package:** AMSDP-SCHED-MULTI-DIM-01 — **P2**
**Version:** 1.0
**Date:** 2026-12-04
**Author:** Cline (Windows development workstation)
**Status:** implemented and tested on this tree; **not ACCEPTED** — acceptance is the Product Owner's.
**Predecessor:** `docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md`
**Authority for this phase:** Product Owner message of 2026-12-04 (A-TD-1, A-TD-2, the empty-container
extension "approved with conditions", **D-6 approved**, **P2 authorised**).

---

## 1. What this phase had to deliver, and what it may not touch

The owner's authorisation, restated as testable obligations:

| # | Obligation | Where it is met |
|---|---|---|
| 1 | A **read-only server-side preview** before publication | `POST /api/v1/branches/{id}/sessions/preview` (§3) |
| 2 | **Per-row publication results** | `markResult` / `results.rows` + the results table (§4) |
| 3 | **Retry of refused/failed rows only**, never a successful row | `retryIndices` + `markResult`'s created-is-final rule (§4) |
| 4 | **D-6**: refuse a request-supplied `effective_from` earlier than the facility operating day | `_effective_from` (§5) |
| 5 | One session POST per accepted (weekday × period) — no bulk write | unchanged from P1 (§4.3) |
| 6 | All server-side branch/doctor/chamber/conflict/audit checks and role scopes preserved | unchanged code paths, asserted (§6) |
| 7 | `/schedules` unchanged (D-7) | not opened this phase |
| 8 | The empty-container extension is bounded **and audited** | `create_schedule`'s narrow branch (§5.3) |

Explicitly **not** authorised, and not done: no migration, no seed, reset or drop, no Ubuntu deployment,
no publication against `amsdp`, no change to `/schedules`, no new product behaviour outside the four
decisions quoted above. Nothing is marked ACCEPTED.

---

## 2. What changed

| File | Change | Why it had to change |
|---|---|---|
| `backend/scheduling/sessions.py` | D-6 guard (`_effective_from`); the preview endpoint, its schemas, its closed verdict vocabulary and `_preview_verdict`; `_conflict_message` extracted so create and preview give **one** sentence for one collision | the phase's subject |
| `backend/scheduling/main.py` | the narrow container path now requires an **active doctor↔branch assignment** (owner condition); `DoctorBranch` imported | the condition is on the container, not only on the session |
| `frontend/lib/facility.js` | pure helpers: `previewGroups`, `previewPayload`, `plannedFingerprint`, `verdictsFor`, `mayPublish`, `newRun`, `markResult`, `retryIndices`, `runSummary`, `UNPREVIEWED_VERDICT`, `RETRYABLE_STATUSES` | the plan, the verdict map, the per-row record and the retry set are arithmetic that must be asserted, not described |
| `frontend/pages/scheduling.js` | preview → publish → retry (`runPreview`, `scheduleFor`, `attempt`, `publish`, `retry`); one shared write path; a status column; the summary line | the page is where the three steps become one act for the operator |
| `frontend/lib/i18n.js` | 22 keys in **both** languages | every new string is bilingual or the page is half-translated |
| `frontend/tests/scheduling-builder.test.mjs` | 7 new tests for the helpers and the page's contract; one existing assertion updated because the write path was factored (`schedules[key].id` → `schedule.id`) | the new behaviour is asserted where it can be asserted without a browser |
| `backend/tests/test_scheduling_front_desk.py` | **new module** | A-TD-2: D-1 through the API, the container boundary, D-6 and the preview |
| `backend/tests/test_schedule_audit_coverage.py` | `READ_ONLY_POST_ROUTES` (a proven allowlist for a non-writing POST) plus two guards that check an entry is really read-only, transitively | the MP-18 source guard treats every POST as a writer, so the preview made it fail — correctly. The exemption had to be earned, not declared |

`frontend/pages/schedules.js` was **not** opened (D-7).

---

## 3. The preview endpoint

```
POST /api/v1/branches/{branch_id}/sessions/preview
Authorization: Bearer <token>            # schedule.manage OR schedule.session.create
{ "doctor_id": "...", "sessions": [ {day_of_week, start_time, end_time, room_id, ...}, ... ] }
```

`200` with one verdict per proposed session:

```json
{ "branch_id": "...", "doctor_id": "...", "doctor_name": "...", "schedule_id": "" ,
  "facility_today": "2026-12-04",
  "verdicts": [ { "index": 0, "verdict": "ok", "status_code": 201, "reason": "",
                  "publishable": true, "warning": false, "day_of_week": 0,
                  "start_time": "09:00", "end_time": "12:00", "room_id": "...",
                  "effective_from": "...", "effective_to": "" } ],
  "publishable": 1, "refused": 0 }
```

### 3.1 Four design decisions, and why each is the one that holds

1. **Keyed on the branch and the doctor, not on a `schedule_id`.** The front desk's first publish has no
   schedule container yet; a preview that had to find or create one would no longer be read-only, and a
   preview that required one would be unavailable in exactly the case that needs it most. The response
   reports `schedule_id` when a container already exists, but never creates one.
2. **No row lock.** `assert_no_conflict` takes `SELECT … FOR UPDATE` to serialise writers; a pre-flight
   that did the same would let one operator's *Preview* block a colleague's commit, so the preview reads
   through `overlapping_session` instead. The consequence is stated rather than hidden: **the preview is
   advisory and publish is authoritative** — a window that becomes occupied between the two is refused at
   publish time with 409 and reported as a refusal of that row. That is the proposal's §8.2 mapping, now
   observable instead of theoretical.
3. **`publishable` is the server's own statement.** The client does not re-derive the rule from a list of
   codes; `mayPublish` accepts only `publishable === true`. A code the client has never heard of is
   therefore a *no* — the fail-closed direction. A client-side whitelist would be a second authority that
   can drift from the first.
4. **Closed verdict vocabulary.** `ok`, `covered_by_leave`, `outside_effective_range` (the three
   publishable — the last two as **warnings**); `duplicate`, `doctor_overlap`, `chamber_overlap` (409);
   `branch_not_assigned`, `past_date`, `invalid`, and the chamber family (`chamber_not_in_branch`,
   `chamber_retired`, `chamber_conflicting_parent`, `floor_*`, `department_*`) at 422. Each verdict carries
   the HTTP status publish *will* answer with, so the table and the API cannot tell two stories.

### 3.2 Two warnings are publishable on purpose

A session under an approved block is still legitimate — leave may be temporary, and a block is
unavailability that wins at booking time (MP-16) — so `covered_by_leave` is a 201 with `warning: true`.
Likewise a date-bounded session whose weekday falls outside its own effective range publishes and can
never book anything; `outside_effective_range` says so. Refusing either would be the tool inventing a
policy the product does not have.

### 3.3 A batch catches its own overlaps

The preview compares each proposal against the ones this batch already found acceptable, so a matrix that
would publish two overlapping windows is refused on its second row *before* the first is written. That is
the property the publish loop has anyway (row 3 sees row 1, because each call commits), shown in advance.

---

## 4. Per-row results and retry

### 4.1 The states

`pending` → `created` | `refused` | `failed` | `skipped`, one record per planned row, addressed by its
index in the plan (`plannedFingerprint` order) — never by the server's local batch index, which restarts at
0 for every request.

* **created** — the session exists and has its own `schedule.session.create` audit event. **Final**: never
  demoted, never re-marked, never resubmitted. Withdrawing it would delete work the operator watched
  succeed and would leave a `DELETE` in an append-only trail nobody asked for.
* **refused** — the server answered 4xx for that row; the message is the server's own sentence.
* **failed** — a transport or 5xx failure: no claim is made about whether the row exists.
* **skipped** — the preview refused it, so it was **never sent**. Kept distinct from *refused* so the
  report never claims "the server refused it" about a request that was not made.

### 4.2 Retry, and why it re-previews

`Retry` sends only the rows whose state is `refused`, `failed` or `skipped` (`retryIndices`), and it
**previews them again first** — so a row that has since become valid (a chamber freed, an assignment
added) is judged against current state rather than the state that refused it (proposal §8.3 rule 3). A
created row cannot enter the retry set by construction: `markResult` refuses to overwrite it and
`retryIndices` filters on status.

A retry is addressed by row index, so it is **refused** when the matrix has changed since the run
(`configChangedRepreview`); the honest alternative would be to guess which row the operator now means.

### 4.3 No bulk write — the constraint is unchanged

Publish still issues exactly one `POST /api/v1/schedules/{schedule_id}/sessions` per accepted
(weekday × period), through the unmodified endpoint, so every request keeps its own 409/422 guards, its row
lock, its own audit event and its place in the partial-success report. Owner decision **D-2** rejected a
bulk endpoint and this phase does not reintroduce one; the only new call is the read-only preview.

---

## 5. D-6 and the container condition

### 5.1 D-6 — a request-supplied date may not be in the past

`_effective_from` refuses an `effective_from` earlier than `operational_today(session, org_id)` — the same
facility-local convention the queue, the dashboard and the walk-in workflow already use (BR §8), derived
from `organizations.timezone` and never from the container's UTC clock. It answers **422** naming the
facility day, and writes nothing.

**Scope, stated plainly.** It applies where the proposal scoped it — the session write path
(`POST /schedules/{id}/sessions` and `PATCH /sessions/{id}`), and the same rule in the preview so the two
agree. It deliberately does **not** apply to `POST /api/v1/schedules` (the administrative container, whose
`effective_from`/`effective_to` bound the whole schedule). Widening it there would change an
administrative endpoint nobody complained about and would break the documented "declare the hours, then
add sessions" flow. **This is an open item for the owner** (O-P2-1), not a silent decision.

### 5.2 Stored history is never rewritten

Only a **request-supplied** value is judged: the guard is reached solely when the body names
`effective_from`, so an edit that moves a chamber or changes capacity cannot touch a stored past date, and
a stored historical date is returned unchanged. Both halves are asserted.

### 5.3 The empty-container condition

The owner approved the extension *with conditions*: a receptionist may create **only an empty container**,
for a doctor **assigned to the receptionist's authenticated branch**, and the act is audited. The
empty-container guard existed from P1; the **assignment condition is new** and applies to the narrow
capability only:

* `schedule.manage` is untouched — an administrator may still open a schedule and assign the branch
  afterwards (`create_session` refuses the session with 422 until it does), which is existing, tested
  behaviour;
* a container for a doctor not assigned to the token's branch is **422** with the same sentence the session
  path uses, and writes nothing;
* the container carries the **token's** organization even when the body names another;
* `schedule.created` is written, as it always was.

---

## 6. Authorisation: what is unchanged, and the one thing that moved

**Unchanged.** `schedule.manage` still opens the session route, the container route and the preview.
Retiring (`DELETE /sessions/{id}`), editing (`PATCH /sessions/{id}`), hours, chamber reassignment, branch
assignment, leave approval (`schedule.approve`) and reading (`schedule.read`) are untouched, and the front
desk is still denied every one of them.

**Fail-closed properties asserted this phase:**

| Property | Answer |
|---|---|
| Session create on a schedule in another branch of the same tenant | **404**, byte-identical to an unknown schedule id |
| Session create for another tenant | **404** |
| Preview for another branch | **404** |
| Doctor (no capability) on session create / container create / preview | **403** |
| Receptionist, container with templates / dates / another model | **403** |
| Receptionist, container for a doctor not assigned to their branch | **422**, nothing written |
| Container body naming another organization | ignored; the row carries the **token's** org |

A 403 is used where the request is authentic and simply not permitted (a clinician on a write route); a
404 wherever naming the resource would disclose another tenant's or another branch's data (`.clinerules` §3).

---

## 7. Verification and evidence

### 7.1 Backend — A-TD-1 (the five named modules), partial

The target was proved **from inside the connection** before anything ran
(`_tools/amsdp_test_db_env.ps1 -Verify`):

```
connected database = amsdp_test; alembic revision = c9a2f4b8d1e7
db/user: ('amsdp_test', 'amsdp')
```

and the schema was diffed against `common.models.Base.metadata` read-only:

```
metadata tables: 32 live tables: 34
MISSING (in metadata, not in db): ['schedule_change_requests']
EXTRA (in db, not in metadata): ['alembic_version', 'announcement_platform_config', 'voice_packs']
```

**The finding: `amsdp_test` is one revision behind head.** `d1a4c7e92b38` (`add_schedule_change_requests`)
has not been applied, so exactly one table is absent. Both PostgreSQL-backed modules purge through
`amsdp_test_support.purge_org`, which deletes that table unconditionally, so every test in them errors at
setup:

```
scheduling/tests/test_scheduling.py  → 54 errors: relation "schedule_change_requests" does not exist
```

The owner's authorisation forbids a migration, so this was **not** worked around. Requested separately as
**A-TD-5** (§9).

What did run:

| Module | Harness | Result |
|---|---|---|
| `tests/test_security.py` | `amsdp_test`, verified target | **25 passed** (40.01s) |
| `tests/test_doctor_scope_isolation.py` | disposable SQLite | **60 passed** (3.90s) — run together with the next module |
| `tests/test_schedule_change_requests.py` | disposable SQLite | (same run) |
| `scheduling/tests/test_scheduling.py` | `amsdp_test` | **blocked** — 54 errors at setup (missing table) |
| `tests/test_facility_doctor.py` | `amsdp_test` | **blocked** — same cause |

### 7.2 Backend — the new module (A-TD-2)

`backend/tests/test_scheduling_front_desk.py`, on a disposable SQLite file built from the product's own
metadata, so no protected database is opened. Results: see §7.5.

### 7.3 Frontend

Results: see §7.5.

### 7.4 What was NOT run

* Both PostgreSQL-backed A-TD-1 modules (§7.1) — **unexecuted**, request A-TD-5.
* Any database-backed test against `amsdp` or `amsdp_demo` — never attempted, never authorised.
* Concurrency of preview→publish on PostgreSQL (the row lock is a no-op on SQLite) — unrun.
* Browser-level verification of the new page against the running stack — a separate authorisation.
* No migration, seed, reset, drop or deployment was performed anywhere.

### 7.5 Results on this tree

Executed 2026-12-04 on the Windows workstation. Nothing below is estimated.

**The new module — `backend/tests/test_scheduling_front_desk.py` (A-TD-2), disposable SQLite:**

```
python -m pytest tests/test_scheduling_front_desk.py -q
31 passed in 1.92s
```

**The guard tests actually bite.** A test that passes with the feature removed proves nothing, so each
guard was neutralised in a throw-away pytest plugin (deleted afterwards, never committed) and the module
re-run:

| Neutralised | Result | Conclusion |
|---|---|---|
| `_effective_from` → `None` | **5 failed**, 26 passed | D-6 is exercised by 5 tests, including the preview's `past_date` verdict — the preview really does share the rule |
| `overlapping_session`/`first_covering` → `None` | **13 failed**, 18 passed | duplicate, doctor overlap, chamber overlap, leave warning and self-overlap are all genuinely detected |
| the container's `DoctorBranch` check → always assigned | **2 failed** (of `TestContainerBoundary`'s 8) | the PO condition on the empty-container extension is enforced by the code under test, not asserted into existence |

**A-TD-1 — the five named modules:**

```
python -m pytest tests/test_security.py -q                          → 25 passed in 51.91s
python -m pytest tests/test_doctor_scope_isolation.py -q             → 38 passed in 2.19s
python -m pytest tests/test_schedule_change_requests.py -q           → 22 passed in 2.20s
python -m pytest tests/test_facility_doctor.py -q                    → 40 errors in 1.20s
python -m pytest scheduling/tests/test_scheduling.py -q              → 54 errors in 7.53s
```

All 94 errors are the same cause, one line, quoted from `-q --tb=line`:

```
E   psycopg2.errors.UndefinedTable: relation "schedule_change_requests" does not exist
    LINE 1: DELETE FROM schedule_change_requests WHERE schedule_change_r...
```

`alembic heads` on this tree is `d1a4c7e92b38 (head)`; the verified database is `c9a2f4b8d1e7`. The
missing revision is therefore `d1a4c7e92b38`, and the purge in `amsdp_test_support.purge_org` names the
table before the scenario seed can begin. `purge_org` runs inside `db_session`, whose `__exit__` issues
`self.session.rollback()` when the body raises, so the earlier `DELETE`s in that transaction were rolled
back — **no rows were removed from `amsdp_test` by these failed runs.**

**Regression set (SQLite-backed, no changed-database dependency):**

```
python -m pytest tests/test_scheduling_front_desk.py tests/test_schedule_audit_coverage.py \
    tests/test_service_import_modes.py tests/test_doctor_schedule_and_queue_scope.py \
    tests/test_schedule_change_requests.py tests/test_doctor_scope_isolation.py -q
135 passed in 8.52s
```

**Frontend — the whole suite, not just the touched module:**

```
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/*.test.mjs
tests 891   pass 889   fail 0   skipped 2   duration_ms 2366
```

`tests/scheduling-builder.test.mjs` alone: **20 passed**, of which 7 are new in P2.

**One regression was found and fixed during this pass.** `tests/test_schedule_audit_coverage.py`'s source
guard failed with `sessions.py::preview_sessions writes with no audit` — correctly: it treats every POST
as a writer. Rather than exempt the route, the guard gained an explicit `READ_ONLY_POST_ROUTES` allowlist
that must be *earned*: two new tests scan the allowlisted route **and every same-module helper it reaches**
for `add`/`add_all`/`delete`/`commit`/`flush`/`merge`/`execute`/`record_audit` and fail if one is found,
and fail if an allowlist entry names a route that no longer exists. Pointing the allowlist at
`create_session` fails it with `create_session → .add(), .commit(), .flush(), sync_slot_templates → .add()`
— the transitive walk caught a write one call deeper, which is exactly what a hand-written exemption would
have missed. The module now reports **17 passed** (15 before, +2 for the new guards).

### 7.6 Results after O-P2-1 and A-TD-5 (2026-12-05)

The two items §7.4 listed as unrun were closed by the Product Owner on 2026-12-04 and
carried out on 2026-12-05. Both results are recorded here rather than in a new
document, because they change the same facts this report states.

**O-P2-1 — D-6 now covers `POST /api/v1/schedules`.** `create_schedule` no longer
parses its own date; it imports `sessions._effective_from`, so the facility operating
day has one implementation and the refusal is byte-identical to the session route's.
Three properties were deliberate:

* **the floor is judged after authorisation** — `branch_accessible`, the doctor
  scope, the doctor and branch lookups and the narrow-capability 403 all run first,
  so a cross-tenant caller still gets the non-disclosing 404 and a receptionist
  supplying any date still gets 403, not a date verdict;
* **it uses the token's organization**, never the body's `organization_id`, so a
  spoofed tenant cannot choose a friendlier time zone;
* **no date is invented** — an absent or empty `effective_from` still stores
  `None`, which is what keeps the PO's empty-container condition exactly as it was.

Eight tests were added to `TestScheduleRouteEffectiveFrom`: past date refused (with
the refusal quoting the *facility's* day, which is the evidence it is
`operational_today` and not the server's UTC date), today / +1 / +400 accepted, the
receptionist's container carrying no invented date (absent and explicitly empty),
the 403-before-422 ordering, and F-13's malformed-date message preserved. The module
is **39 passed** (`31` before). Neutralising the new guard in a throw-away plugin
fails exactly one test; making the date default instead of absent fails nine,
including both "no invented date" cases.

**A-TD-5 — `d1a4c7e92b38` applied to `amsdp_test`, and nowhere else.** Every
pre-condition was checked before the migration, as the approval required:
`current_database()` = `amsdp_test` (asserted inside the connection),
`alembic_version` = `c9a2f4b8d1e7`, `d1a4c7e92b38.down_revision` = `c9a2f4b8d1e7`
with a single head, and a dump whose `pg_restore --list` reads back **281** entries
with SHA-256 `5e8aba36…` identical on the container side and the host side
(262,040 bytes, stored outside the repository). The run printed
`Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests` and the
post-probe printed `alembic revision = d1a4c7e92b38`. The nine business tables
counted identically before and after (`70|72|109|219|190|103|11|0|1486`); the new
table's five indexes, two check constraints and five foreign keys were read back
with `\d`. No reset, no reseed. `amsdp` was read only and was **already at
`d1a4c7e92b38`**, so it needs no migration at all.

**What the newly-runnable modules proved — and the two defects they exposed:**

| Module | Before | Now | What changed |
|---|---|---|---|
| `tests/test_facility_doctor.py` | 40 errors | **40 passed** | one **stale expectation** corrected: it asserted the receptionist's session POST is 403, which decision **D-1** deliberately changed to 201. The test now asserts the D-1 split — publish allowed, delete and `PATCH /schedules` still 403 |
| `scheduling/tests/test_scheduling.py` | 54 errors | **54 passed** | the module's fixtures anchored on `effective_from="2026-01-01"`, which D-6 now refuses; the horizon is computed from the clock |
| `scheduling/tests/test_schedule_blocks.py` | never runnable | **35 passed** | same cause, same correction |
| `tests/test_e2e.py` | not run | **21 passed** | same cause (`BOOKING_DATE` literal moved into the future) |
| `scheduling/tests/test_schedule_audit.py`, `tests/test_announcement_delivery_set_null.py` | not run | **18 passed** | no correction needed |
| `appointment/tests/test_capacity_integrity.py`, `test_appointment_reliability.py`, `tests/test_overbooking_api.py` | not run | **71 passed** | the PostgreSQL duplicate-index and concurrency modules the owner asked for |

The SQLite regression set re-ran green at **214 passed** after every edit.

**The gap the owner asked to be reported honestly.** The three appointment modules
above are real PostgreSQL concurrency evidence — thread pools over independent
sessions, and an `IntegrityError` raised by the database rather than by a service
pre-check. The **scheduling** side still has none: no test drives two live
connections against `assert_no_conflict`'s `SELECT … FOR UPDATE`, and none forces
`uq_request_pending_duplicate` to fire. `O-P2-3` therefore **stands**, and nothing in
this report claims scheduling concurrency is verified.

---

## 8. Deviations and judgement calls

1. **The PostgreSQL-backed half of A-TD-1 could not run.** `amsdp_test` is one Alembic revision behind head
   (§7.1), and the owner's authorisation forbids a migration, so the two modules are reported **unexecuted**
   and a separate approval is requested (A-TD-5). This is the same class of error P1 corrected: a recorded
   fact that time has falsified. The strategy document records the correction.
2. **`_effective_from` was not applied to `POST /api/v1/schedules`** in this phase — see §5.1 and
   O-P2-1. **Resolved 2026-12-05:** the owner approved O-P2-1 and the floor now covers that
   route; §7.6 records what changed and what was run.
3. **The preview maps chamber refusals from the create path's own messages** (an exact-match table with a
   `chamber_invalid` fallback) rather than restructuring verified create code into a shared validator. A
   re-worded message degrades to a refusal with a generic code — never to a false `ok`. O-P2-4.
4. **`_conflict_message` was extracted** from `assert_no_conflict` so create and preview share one sentence;
   the wording is byte-identical to what the endpoint has always returned.
5. **One existing frontend test had to be updated** (`schedules[key].id` → `schedule.id`) because container
   resolution moved into `scheduleFor`. Its intent — one request per session, never a bulk write — is
   unchanged, and it now also pins the preview route.
6. **The MP-18 audit guard failed on the new route, and the guard was strengthened rather than
   exempted.** A POST that writes nothing is still a POST, so `test_schedule_audit_coverage.py`
   reported `preview_sessions writes with no audit`. The escape hatch it gained —
   `READ_ONLY_POST_ROUTES` — is itself tested: the named route is scanned with every same-module
   helper it reaches for `add`/`add_all`/`delete`/`commit`/`flush`/`merge`/`execute`/`record_audit`,
   and a stale entry (naming a route that no longer exists) also fails. Pointing it at
   `create_session` fails with `create_session → .add(), .commit(), .flush(),
   sync_slot_templates → .add()`. A hand-written comment exemption would have let that through.
7. **`.clinerules` §9 yield protocol.** This work package touches eight files, far above the two-file
   triage limit for a local-model context. It was carried out in one pass because the parts do not import
   without each other. Recorded rather than hidden.

---

## 9. Open items and approvals requested

| ID | Item | Needs |
|---|---|---|
| **A-TD-5** | Authorisation to apply the forward-only migration `d1a4c7e92b38` **to `amsdp_test` only** (no `amsdp`, no `amsdp_demo`, no reset), so the two blocked A-TD-1 modules can run — **APPROVED and EXECUTED 2026-12-05; result in §7.6. Closed.** | Product Owner |
| **O-P2-1** | Should D-6 also cover `POST /api/v1/schedules`? — **APPROVED and IMPLEMENTED 2026-12-05; result in §7.6. Closed.** | Product Owner |
| **O-P2-5** | `PATCH /api/v1/schedules/{id}` still accepts a past `effective_from`. The owner's O-P2-1 decision named three surfaces and this is not one of them, so it is reported rather than extended silently. Note the identifier: O-P2-2 below is a different item | Product Owner |
| **O-P2-2** | The preview's `schedule_id` uses the first active schedule for (doctor, branch). The schema has no unique constraint on that pair; if more than one ever exists the preview and the page could name different rows. The verdicts do not depend on which — only the effective-date defaults do | observation |
| **O-P2-3** | Concurrency between preview and publish is untested on PostgreSQL (the row lock is a no-op on SQLite) — reported as unrun, never as passing. **Still open after 2026-12-05**: the appointment-side concurrency modules now pass (71, §7.6) but nothing exercises the scheduling paths under two live connections | observation |
| **O-P2-4** | The chamber verdict mapping is textual (§8.3). A shared validator would remove the coupling; it belongs with a change to verified create code | observation |
| **O-P1-6** (carried) | Two tests anchor on the first textual occurrence of a name in `permissions.py`; still fragile, still passing | observation |

---

## 10. Governance and skill compliance

**Documents read this session.** `.clinerules` (all sections); `docs/governance/AMSDP_Docs_Index_V1.0.md`;
`docs/plan/AMSDP_Enhanced_Multi_Dimensional_Doctor_Scheduling_Proposal_V1.0.md` §§8–9 and its decision
register; `docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` §6–§8;
`docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`; and the code under change
(`scheduling/sessions.py`, `scheduling/main.py`, `common/auth.py`, `common/permissions.py`,
`common/timeutil.py`, `common/schedule_blocks.py`, `common/models.py`, `tests/amsdp_test_support.py`,
`tests/test_schedule_change_requests.py`, `_tools/amsdp_test_db_env.ps1`, `backend/conftest.py`,
`frontend/pages/scheduling.js`, `frontend/lib/facility.js`, `frontend/lib/i18n.js`,
`frontend/tests/scheduling-builder.test.mjs`). The Business Rules were reached through the modules that
enforce them (§7.4/§7.5/§8/§15/§23.3), which is stated rather than implied.

**Skills.** No skill package is installed in this workspace (`.clinerules` §5), so the routing table's
"none installed → governance docs" path applied to every domain this phase touched (backend API,
auth/RBAC, multi-tenant data, audit, frontend UX). **No skill is claimed.**

**Non-negotiables honoured.** No secret, token or credential was printed, logged or committed — the test
instrument reads the host `.env` over SSH into a process variable, and the probe prints only the database
name and revision. Denials are answered and recorded, never silently swallowed. No schema change, no
migration, no destructive operation. Nothing was marked ACCEPTED.

**Evidence grades (`.clinerules` §7).** IMPLEMENTED: §2–§6. TESTED: §7 as reported there. VERIFIED: only
where a second artefact confirms it (the run output quoted). **Not ACCEPTED**: no owner sign-off exists.

**Where this document was written.** `docs/implementation/` — the subject subfolder per `.clinerules` §11.
No document was moved or renamed, so no migration-manifest entry is required. The Docs Index was updated
in the same task, and the work package recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.

**Follow-up phase — 2026-12-05 (O-P2-1, A-TD-5).** Additive work under the same governance, recorded in
§7.6 rather than in a second report:

* Documents read: `docs/governance/AMSDP_Docs_Index_V1.0.md`, the Product Owner's consolidated P2
  instruction (decisions O-P2-1 and A-TD-5), `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`,
  `docs/deployment/AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` §3 (transport),
  `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §2.2/§3, `_tools/amsdp_test_db_env.ps1`,
  `backend/tests/amsdp_test_support.py`, and the code under change (`scheduling/main.py`,
  `scheduling/sessions.py`, `common/timeutil.py`) with the four test modules corrected.
* Skills: still none installed (`.clinerules` §5); none claimed.
* Non-negotiables: no credential printed (the instrument reads the host `.env` over SSH into a process
  variable; the probe prints only a database name and a revision); nothing was written to `amsdp`; the only
  schema change was applied to `amsdp_test` under the owner's approval and to nothing else; the audit trail
  was not touched; nothing marked ACCEPTED.
* Deviation recorded rather than hidden: the two test modules corrected on 2026-12-05 belong to earlier
  milestones, and one of them encoded a rule **D-1 had already replaced**. Correcting a test to match an
  approved owner decision is recorded as such — it is not a test adjusted to make code pass, and the
  previous assertion is quoted in §7.6 so the change can be audited.
* `/schedules`'s `PATCH` remains outside D-6 by decision, not by oversight: **O-P2-5**.
