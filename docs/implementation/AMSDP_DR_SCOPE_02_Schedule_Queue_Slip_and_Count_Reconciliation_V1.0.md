# AMSDP — DR-SCOPE-02: Schedule Scope, Queue Slip Visibility and Queue/Dashboard Count Reconciliation V1.0

**Work package:** DR-SCOPE-02 (follow-up to DR-SCOPE-01)
**Date:** 2026-12-03
**Author:** Cline (implementation agent)
**Status:** IMPLEMENTED and TESTED on a scratch database. **Not** VERIFIED live and
**not** ACCEPTED — see §11.
**Baseline:** `8d7f99b` (the deployed DR-SCOPE-01 commit). No migration, no seed, no
configuration change, no container restart, no deployment is part of this record.

---

## 1. What was reported, and what this record answers

The Product Owner performed further live browser verification on 2026-12-03 signed
in as the doctor account (`dr_anwar` — Dr. Anwar Hossain, doctor record
`demo-dr-004`, Dhanmondi Branch `demo-br-002`) and reported four findings:

| # | Finding | Outcome in this work package |
|---|---|---|
| 1 | `/patients` was correct — only the doctor's own patients | Confirmed a **PASS**; no change made to the working implementation |
| 2 | `/schedules` listed other doctors' sessions (Dr Sabrina Chowdhury, Dr Fatima Begum) | **Fixed** — doctor scope enforced on every schedule/session/block/availability read |
| 3 | A slip button was offered for another doctor's queue entry; clicking it showed the non-disclosing refusal | **Fixed** — the queue payload now says which entries are printable, and the screen offers only those |
| 4 | Queue page showed 1 waiting + 1 called; dashboard showed "2 waiting, 1 checked in" | **Explained and fixed** — the dashboard labelled four statuses "Waiting"; it now publishes and labels each status by name |

Nothing in this work package weakens an authorisation check. The backend refusals
the Product Owner exercised (the slip refusal and the schedule listing) remain
refusals; what changes is that the screens stop *offering* what the server would
refuse.

---

## 2. Root causes

### 2.1 Finding 2 — schedules were branch-scoped, never doctor-scoped

DR-SCOPE-01 (`8d7f99b`) introduced `AuthContext.doctor_scope()` and applied it to
the appointment, patient, queue and dashboard reads. The **scheduling** service
kept its earlier branch-only scope:

* `GET /api/v1/schedules` filtered by `organization_id` and `branch_id` only — a
  doctor listing without `doctor_id` received every doctor's schedule in the
  branch;
* `GET /api/v1/schedules/{id}`, `…/sessions`, `…/available-slots`, `…/blocks` and
  `GET /api/v1/sessions/{id}` resolved the row inside the tenant and the branch,
  then answered it — a colleague's schedule id opened the colleague's data;
* `GET /api/v1/branches/{id}/sessions` (the read the `/schedules` page actually
  calls) accepted any `doctor_id` query value and returned the branch's sessions;
* `GET /api/v1/doctors/{id}/sessions` had no scope check at all.

BR §7.4 says a doctor may view *their own* schedule; BR §8.5 requires the
assignment scope **in addition to** the role permission. The read side of the
scheduling service was simply never asked the question.

### 2.2 Finding 3 — the queue payload never said which slips were printable

The slip route has been correct since MP-12: `_entry_or_404` applies tenant,
branch **and** doctor scope and answers a foreign entry with the same
non-disclosing 404 an unknown id gets, which the slip page renders as
the "not found, or you may not view it" message. The defect was upstream of it:

* the queue list payload (`_entry_to_dict`) carried no per-entry statement about
  the caller's right to print, so the page gated the action on the *role* only
  (`canPrintSlip`), which is true for a doctor holding `queue.consult`;
* a queue read that **failed** (for example a doctor selecting a colleague in the
  picker, which the server refuses with 404) left the previously loaded rows in
  React state, each with its own slip button. The refusal appeared as an error
  banner above a table of rows that could not be acted on — the dead button the
  Product Owner clicked.

Both halves are fixed: the payload now carries `slip_available` per entry, and a
requested board that could not be read is cleared rather than kept. The
background refresher keeps its rows on purpose (QUE-006 / W2: a failed refresh
must not blank a list an operator is reading), and a stale row's slip is still
refused by the route.

### 2.3 Finding 4 — "Waiting" named one status and counted four

`/api/v1/dashboard/today` published `queue_length` = the day's live queue entries
(`waiting + called + in_consultation + skipped`). The dashboard tile labelled
**Waiting** read that figure, so one waiting and one called entry displayed as
"2 waiting" while the queue page listed the two rows by status.

Nothing was miscounted and no data was wrong. The defect was the **label**:
Q-2's rule ("`in_queue` must not stand in for the queue") had been applied one
level too shallow. `checked_in` was a third population — appointment records in
status `CHECKED_IN` — shown beside a queue figure without saying so.

The queue entries read during verification have **not** been altered, re-seeded or
deleted, and no demo data was changed to make the numbers agree.

---

## 3. Routes and endpoints affected

### 3.1 Backend — scheduling (Finding 2)

| Route | Before | After |
|---|---|---|
| `GET /api/v1/schedules` | branch scope only | branch scope **and** `apply_doctor_scope`; a foreign `doctor_id` is 404; an unassigned doctor is 403 |
| `GET /api/v1/schedules/{id}` | tenant + branch | + `require_doctor_scope` → foreign doctor 404 (byte-identical to unknown) |
| `PATCH /api/v1/schedules/{id}` | `schedule.*` + branch | + doctor scope (defence in depth; doctors hold `schedule.read` only) |
| `POST /api/v1/schedules` | `schedule.*` + branch | + `require_doctor_scope(data.doctor_id)` |
| `GET /api/v1/schedules/{id}/sessions` | via `scoped_schedule` | + doctor scope (same helper) |
| `GET /api/v1/schedules/{id}/available-slots` | tenant + branch | + doctor scope — another doctor's availability is not published to a colleague |
| `GET /api/v1/schedules/{id}/blocks` | via `scoped_schedule` | + doctor scope |
| `GET /api/v1/branches/{id}/sessions` | any `doctor_id` honoured | honours only ids inside scope; foreign id 404; unassigned doctor 403 |
| `GET /api/v1/doctors/{id}/sessions` | no doctor scope | `require_doctor_scope` before the lookup → 404 |

### 3.2 Backend — queue and dashboard (Findings 3 and 4)

| Route / module | Change |
|---|---|
| `GET /api/v1/queue` | every entry carries `slip_available` (bool); the response carries `counts` (per status + `active`), and `waiting` is the `waiting` status alone (it was `len(entries)`) |
| `POST /api/v1/queue/check-in`, `POST /api/v1/queue/enqueue`, `PATCH /api/v1/queue/{id}`, `GET /api/v1/queue/history` | the returned entry carries `slip_available` too, so the post-check-in banner obeys the same rule |
| `common/queue_view.py` | new `ALL_QUEUE_STATUSES` and `status_counts()` — the one counting rule both screens use |
| `GET /api/v1/dashboard/today` | new `queue` block: `waiting`, `called`, `in_consultation`, `skipped`, `completed`, `cancelled`, `no_show`, `active`. `queue_length` is kept and remains `active` (Q-2 compatibility) |

### 3.3 Frontend

| File | Change |
|---|---|
| `pages/schedules.js` | shows `schedulesOwnOnly` for a doctor/assistant (the list is the server's scoped answer; the page cannot widen it) |
| `pages/queue.js` | slip actions (row reprint and post-check-in banner) gated on `slipAvailable(entry, canPrintSlip)`; a failed **requested** load clears the rows; renders the `queue-counts` summary line |
| `pages/dashboard.js` | Waiting tile reads `queue.waiting`; the queue panel lists waiting / called / in-consultation / (skipped) / active / in-queue records / walk-ins, with the definition note |
| `lib/queue/slip.js` | new `slipAvailable()` — role mirror **and** the server's `slip_available === true`; a missing field hides the action |
| `lib/queue/counts.js` | new — status order, `countByStatus`, `activeQueueCount`, `queueCounts` (server wins, `active` recomputed), `queueSummary` |
| `lib/dashboard.js` | new `queueFigures(today)` — the dashboard's reading of the `queue` block, including the legacy-payload rule |
| `lib/i18n.js` | `queueActive`, `queueCountsHint`, `schedulesOwnOnly` (Bangla + English) |


---

## 4. Before and after — behaviour by role

| Caller | Call | Before | After |
|---|---|---|---|
| doctor (own assignment) | `GET /branches/{b}/sessions` | every doctor's sessions | own sessions only |
| doctor | `GET /branches/{b}/sessions?doctor_id=<colleague>` | colleague's sessions | **404** (same body as an unknown id) |
| doctor | `GET /schedules/{colleague's}` | 200 with the colleague's schedule | **404** |
| doctor | `GET /schedules/{id}/available-slots` | 200 | **404** for a colleague's schedule |
| doctor (no assignment) | `GET /schedules` | whole branch | **403** (fail closed) |
| receptionist / branch_admin / org_admin | all of the above | full branch/org view | **unchanged** |
| doctor | `GET /queue?doctor_id=<own>` | rows without a slip statement | rows, each with `slip_available: true` |
| doctor | `GET /queue/{colleague's}/slip` | 404 | **404 unchanged** — the backend rule was never the defect |
| doctor (UI) | slip button on a foreign row | offered, then refused | **not offered** |
| assistant (assigned) | own doctor's slip | 200 | **200 unchanged** |
| receptionist | any branch entry's slip | 200 | **200 unchanged** |
| doctor | `GET /dashboard/today` | tile "Waiting" = live total | tile "Waiting" = `queue.waiting`; the live total is labelled **active** |

---

## 5. Queue and dashboard reconciliation evidence

Both endpoints now compute from **one** function over the same scoped query
(`QueueEntry` for the caller's doctor(s) and branch, `date` = the facility's
operational day):

```
common/queue_view.status_counts(entries)
  → { waiting, called, in_consultation, skipped, completed, cancelled, no_show,
      active }            # active = waiting + called + in_consultation + skipped
```

* `GET /api/v1/queue` → `counts` (over the entries it lists) and `waiting`,
  `active` as named keys;
* `GET /api/v1/dashboard/today` → `queue` (over every entry of the day, so
  `completed` is meaningful) and `queue_length` = `active`.

Asserted in `backend/tests/test_doctor_schedule_and_queue_scope.py`:

| Property | Test |
|---|---|
| waiting counts only waiting; called is separate | `test_the_queue_reports_each_status_by_name` |
| dashboard and queue agree on every active status, and on the day | `test_the_dashboard_and_the_queue_agree_for_the_same_day` |
| a completed consultation leaves the active queue | `test_a_completed_consultation_leaves_the_active_queue` |
| `checked_in` is an appointment count, not a queue count | `test_checked_in_is_not_a_waiting_count` |
| no double counting of one patient's rows | `test_no_patient_is_counted_twice_in_the_active_queue` |
| yesterday is not today on either screen | `test_yesterdays_queue_is_not_todays` |

The live figures the Product Owner saw are explained by the fixture's shape: one
`waiting` entry and one `called` entry produce "Waiting 1 · Called 1 · Active 2",
where the dashboard previously printed 2 under the Waiting label. **The live
database was not queried for this record** — per `.clinerules` §13.1 the
application database is on the Ubuntu host, and reading it is a live-verification
step, not a code step. The diagnosis rests on the code path and on the Product
Owner's own observation of the two screens; §11.3 states the check that would make
it live-verified.


---

## 6. Tests added

### 6.1 Backend — `backend/tests/test_doctor_schedule_and_queue_scope.py` (new, 25 tests)

Scratch SQLite built from the product metadata; real JWTs from real
`staff_users` rows; the production dependency chain (token → role → capability →
tenant/branch/doctor scope). `amsdp`, `amsdp_demo` and `amsdp_test` are never
opened (`.clinerules` §13.5).

* schedule/session scope: own list, own schedule, foreign id 404 (byte-identical to
  unknown), colleague's `doctor_id` refused, colleague's sessions refused,
  colleague's availability refused, colleague's blocks refused, unassigned doctor
  403/404, front desk and administrators unchanged;
* **directory mode does not widen schedule access** — with
  `doctor_directory.visibility = branch_directory_read_only` on the organization,
  the doctor's session list and the colleague's schedule are unchanged;
* slips: own offered and openable, foreign not offered, foreign open refused
  (identical to unknown), foreign print refused, assistant keeps their doctor's
  workflow, receptionist keeps the branch's, administrator offered both;
* counts: the six reconciliation properties in §5.

### 6.2 Existing tests amended (behaviour deliberately changed)

| File | Change and reason |
|---|---|
| `backend/scheduling/tests/test_scheduling.py` | `test_doctor_role_may_read_but_not_write` → `test_doctor_role_may_read_their_own_but_not_write`: the fixture's doctor has no assignment, so the list now answers **403** (fail closed) instead of the whole branch. The old assertion encoded the defect. **Not executed** — that module is destructive and needs a database (§11.2). |
| `backend/tests/test_dashboard.py` | added assertions on the new `queue` block (waiting 2, skipped 1, completed 0, active == `queue_length`). **Not executed here** — requires a database (§11.2). |
| `frontend/tests/dashboard-tiles.test.mjs` | Waiting tile binding is now `queue.waiting`; the anti-alias assertions are kept. |
| `frontend/tests/queue-slip.test.mjs` | the import assertion and both slip surfaces now assert the per-entry gate. |

### 6.3 Frontend tests added (node:test, no new dependency)

* `frontend/tests/queue-slip-visibility.test.mjs` — the `slipAvailable` truth
  table (server false / missing / non-boolean / role mirror), both queue-page
  surfaces gated, the failed-load clear, and a cross-check that the backend
  publishes the same rule it enforces;
* `frontend/tests/queue-dashboard-counts.test.mjs` — counting helpers, the live
  scenario (waiting 1, called 1, active 2, completed 1), the legacy payload that is
  not re-labelled, the page bindings, and the contract with
  `common/queue_view.py`.


---

## 7. Test results — as run in this tree

| Run | Command | Result |
|---|---|---|
| New module | `pytest tests/test_doctor_schedule_and_queue_scope.py` | **25 passed** |
| Scratch-database regression set | `pytest tests/test_doctor_schedule_and_queue_scope.py tests/test_doctor_scope_isolation.py tests/test_queue_slip.py tests/test_wave3_queue_lifecycle.py tests/test_doctor_directory_scope.py tests/test_token_numbering.py tests/test_wave2_seat_allocation.py` | **173 passed** |
| Collection purity (whole backend) | `pytest --collect-only -q` | **2026 tests collected**, no import errors |
| Frontend | `cd frontend; npm test` | **770 tests, 768 pass, 0 fail, 2 skipped** |

No test was skipped to obtain a green result, and no destructive test was pointed
at `amsdp`, `amsdp_demo` or `amsdp_test`.

---

## 8. Regression results for the other roles

* **Receptionist / branch_admin / org_admin** — the full branch/org schedule and
  session view is asserted unchanged
  (`test_the_front_desk_and_administrators_keep_every_session`), and the
  receptionist's slip workflow is asserted end to end
  (`test_the_front_desk_keeps_its_slip_workflow_for_the_branch`).
* **Assistant** — assigned-doctor sessions, queue and slip keep working; a
  colleague's slip is still refused
  (`test_an_assistant_keeps_the_slip_workflow_for_their_doctor`).
* **Doctor** — own schedule, own sessions, own availability, own slip, own queue and
  own dashboard all asserted.
* **Administrators** — no doctor confinement applies
  (`AuthContext.doctor_scope()` returns `None`), so multi-branch scheduling is
  untouched.

---

## 9. What was deliberately **not** changed

* The slip route's authorization (`_entry_or_404`, `_authorise_slip`) — it was
  correct; only the payload and the screen changed.
* The patient-list behaviour from DR-SCOPE-01 — reported PASS, left alone.
* Queue records, queue positions, tokens, appointment statuses and demo seed data —
  none was modified, re-seeded or "corrected" to make the displayed numbers agree.
* `queue_length` is still published (and still means the live population) so that
  no existing consumer breaks; it is simply no longer labelled "Waiting".
* No migration, no schema change, no `.env` or credential change, no service
  restart, no deployment.

---

## 10. Files changed

| Layer | Files |
|---|---|
| Backend | `backend/common/queue_view.py`, `backend/queuing/main.py`, `backend/queuing/slip.py`, `backend/scheduling/main.py`, `backend/scheduling/sessions.py`, `backend/scheduling/blocks.py`, `backend/appointment/dashboard.py` |
| Backend tests | `backend/tests/test_doctor_schedule_and_queue_scope.py` (new), `backend/tests/test_dashboard.py`, `backend/scheduling/tests/test_scheduling.py` |
| Frontend | `frontend/pages/schedules.js`, `frontend/pages/queue.js`, `frontend/pages/dashboard.js`, `frontend/lib/queue/slip.js`, `frontend/lib/queue/counts.js` (new), `frontend/lib/dashboard.js`, `frontend/lib/i18n.js` |
| Frontend tests | `frontend/tests/queue-slip-visibility.test.mjs` (new), `frontend/tests/queue-dashboard-counts.test.mjs` (new), `frontend/tests/dashboard-tiles.test.mjs`, `frontend/tests/queue-slip.test.mjs` |
| Documentation | this record; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §72; `docs/governance/AMSDP_Docs_Index_V1.0.md` (row + Revision 114) |


---

## 11. Evidence status and what remains

### 11.1 Status of this work package

* **IMPLEMENTED** — the code exists and is reachable (collected, imported, exercised
  by the tests above).
* **TESTED** — the named tests pass in this tree, with the results in §7.
* **NOT VERIFIED** — no second independent artefact (browser run, live API call,
  deployed database read) confirms any of it. The Ubuntu host still runs `8d7f99b`.
* **NOT ACCEPTED** — nothing here is signed off by the Product Owner. P10 (the
  Product Owner's own browser walk-through) remains open and is not claimed.

### 11.2 Tests not executed here, and why

`scheduling/tests/test_scheduling.py`, `scheduling/tests/test_schedule_blocks.py`,
`scheduling/tests/test_schedule_audit.py`, `tests/test_dashboard.py`,
`tests/test_facility_doctor.py` and the other database-backed modules create and
purge business rows, so they need `AMSDP_TEST_MODE=destructive` against an
approved test database. None exists yet (`.clinerules` §13.5), so they are
reported **unexecuted**, never as passing. Two of them are the amended modules in
§6.2; their new assertions are therefore implemented, not proven.

### 11.3 Remaining live browser verification steps

1. **Deploy** (owner approval required — nothing was deployed by this package):
   rebuild and recreate `scheduling`, `queuing`, `appointment` and `frontend`.
2. Sign in as `dr_anwar` and open **`/schedules`**: only Dr. Anwar's sessions, the
   "own schedule only" note, and no Dr Sabrina / Dr Fatima rows.
3. Try the API directly: `GET /api/v1/schedules?doctor_id=<another doctor>` and
   `GET /api/v1/branches/<branch>/sessions?doctor_id=<another doctor>` → **404**.
4. Open **`/queue`**: every row's slip button opens that row's slip; no row shows a
   slip the server refuses.
5. Open **`/dashboard`**: Waiting, Called, In consultation and Active are separate
   figures; Waiting matches the number of `waiting` rows on `/queue` for the same
   doctor and day.
6. Check `/slip/<own entry>` still previews and prints, and that a receptionist
   login still prints slips for the whole branch.
7. Confirm the DR-SCOPE-01 behaviours are intact: `/patients` restricted,
   `/dashboard` scoped, `/audit` refused, `GET /api/v1/doctors` restricted.
8. Record the observed figures (doctor, branch, date, statuses) as the live
   evidence for §5 — that is what turns TESTED into VERIFIED.

---

## 12. Governance and Skill Compliance

**Precedence applied (`.clinerules` §1):** `.clinerules` non-negotiables → approved
business rules (BR §7.4/§7.5/§8.5, §14–§15, §23.7, §25, §28, §40) and the Product
Owner's instruction for this work package → governance records → adapted
engineering rules → general defaults. Q-2 (2026-11-25) and P-DRS-3 (2026-12-02) are
read as *refined*, not overturned: Q-2's anti-alias rule still holds (each figure
keeps its own label), and the directory setting still controls only directory
visibility.

**Documents read this session (`.clinerules` §2/§12):**
`docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation index, searched),
`docs/governance/AMSDP_Engineering_Governance_Assessment.md` (routing detail),
`docs/product/AMSDP_Business_Rules_V1.0.md` (BR §7–§8, §14–§15, §23, §25, §28),
`docs/product/AMSDP_MVP_SCOPE_V1.0.md`, and the DR-SCOPE-01 records
(`docs/deployment/AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md`,
`docs/implementation/AMSDP_MP-05_Demo_Seed_Doctor_Scope_and_Facility_Day_Implementation_Report_V1.0.md`).

**Routing table rows applied (§4):** Backend API; Authentication / RBAC /
permissions; Multi-tenant data (org/branch/doctor isolation); Queue / scheduling /
workflow transitions; Dashboard / analytics; Audit / denials; Documentation, plus
the Frontend UI row for the three pages and two lib modules.

**Skills:** **none installed** in this workspace (`.clinerules` §5 — verified: no
`.clinerules/skills/`, `.claude/skills/` or repo `skills/`). The governance
documents above were used instead, and no skill is claimed.

**Non-negotiables honoured (§3):**

* access is enforced server-side; org/branch/doctor scope is derived from the token
  — the queue payload's `slip_available` is a *presentation* hint and the routes
  remain the boundary;
* cross-tenant and cross-doctor access fails closed with a non-disclosing **404**
  (identical body to an unknown id, asserted in the tests);
* the tenant key remains `organization_id`; no second tenant column was introduced;
* denials are still audited (`install_denial_audit` unchanged) and no audit row was
  altered or removed;
* no secrets, tokens or credentials were read, written or logged;
* no schema change, so no migration was required.

**Evidence standard (§7):** IMPLEMENTED and TESTED only; §11 states exactly what is
unproven and why. No capability is claimed beyond the runs in §7.

**Test safety (§13.5):** every executed backend test used a disposable SQLite file;
`amsdp`, `amsdp_demo` and `amsdp_test` were never opened; no seed, migration,
reset or purge was run; no service was restarted.

**Documentation placement (§11):** written to `docs/implementation/` (implementation
report), with the register entry in `docs/plan/` and the index row/revision in
`docs/governance/`. No migration was performed, so no manifest entry is required.

**Unresolved items carried forward:** the unexecuted destructive modules (§11.2);
the live verification steps (§11.3); DV-6 (two "Uttara Branch" rows) and DV-8
(restore, not needed) from the DR-SCOPE-01 record remain owner-side and untouched
here.

