# AMSDP — Enhanced Multi-Dimensional Doctor Scheduling
## Requirements Analysis, Architecture Review and Implementation Proposal (V1.0)

> **Task ID:** `AMSDP-SCHEDULE-MULTIDAY-02`
> **Date:** 2026-12-04 · **Status:** **PROPOSED — awaiting Product Owner authorisation. Nothing implemented, nothing deployed, nothing accepted by this document.**
> **Authority:** Product Owner instruction of 2026-12-04, which authorises inspection, read-only checks and a proposal, and forbids code changes, migrations, writes, reseeding and deployment.
> **Predecessor:** `docs/implementation/AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md` (multi-weekday picker, commits `79e312a` / `656db8e`, Docs Index Revisions 128–129, register §86).
> **Where this file lives:** `docs/plan/` — ratified as the location for plans, roadmaps and proposals (`.clinerules` §11, Product Owner decision 2026-11-24); precedent `docs/plan/AMSDP_MP-47_Browser_Voice_Pack_Upload_Scope_Proposal_V1.0.md`.

---

## 0. Summary of the recommendation

| # | Question the Product Owner asked | Recommendation |
|---|---|---|
| 1 | Frontend orchestration or a new backend bulk endpoint? | **Frontend orchestration, plus one new *read-only* preview endpoint.** No bulk write endpoint. |
| 2 | Shared configuration or per-doctor rows? | **Per doctor × per branch configuration rows**, always. A "shared" row is a UI shortcut that expands into independent rows; the rows are what get validated and audited. |
| 3 | How should weekdays, dates and ranges interact? | **One recurrence per row: a weekday set, or an explicit date set — never silently both.** A date range bounds the row (`effective_from`/`effective_to`); it does not repeat anything. |
| 4 | Holidays and excluded dates? | **Blocks, not session edits** (they already exist and are enforced). An organisation-wide holiday calendar is **not** modelled today — that is a Product Owner decision, and it does not need a migration. |
| 5 | Multiple time periods? | **One `schedule_sessions` row per period.** Already representable; today's dialog simply publishes one window for all ticked days. |
| 6 | A schedule template? | **Not yet.** It adds a second place where hours live. Revisit only if the same matrix is re-published repeatedly. |
| 7 | Partial success and retry? | **Already a rule for days** (accepted rows are never rolled back); extend the same rule to **rows** of the matrix, with a per-row verdict and a retry that resubmits only the refused rows. |
| 8 | Accidental duplicate publishing? | Three layers: an in-flight lock, a **read-before-write `duplicate` verdict in the preview**, and the database's own partial unique index as the final word (a duplicate is reported, never merged). |
| 9 | A doctor assigned to several branches? | Allowed only for `org_admin` (`branch_accessible`), and only where an **active `doctor_branches` row** exists — the 422 already exists (`sessions.py:260`). One workflow row per branch; selecting a branch never implies another branch. |
| 10 | Interaction with DR-WORK-04? | **Complementary, not overlapping.** A DR-WORK-04 approval writes a *block* (unavailability); this feature adds *sessions* (availability). Requests can only remove hours, never add them — so this feature is the only way availability is added, and the preview must show leave that already covers a proposed row. |
| 11 | Desktop and mobile? | One column on mobile with a sticky publish bar; the matrix becomes a stacked card list; the preview table becomes per-row cards. Nothing about the flow depends on hover or width. |
| 12 | Bangla and English, accessibility? | Preserved by construction: every new string is a bilingual `i18n` key (`frontend/lib/i18n.js`, `i18n-coverage.test.mjs` enforces parity), the weekday and matrix groups are `<fieldset>`/`<legend>`, and the live browser check keeps catching what unit tests cannot (Revision 129's finding). |

**The one thing that cannot be done the way it is asked.** Requirement 2.2 / 4.B — several **specific calendar dates** that share a weekday and a start time — **cannot be stored in the current schema**. The live partial unique index `uq_session_doctor_start ON (doctor_id, day_of_week, start_time) WHERE status = 'active'` permits exactly one active session per doctor per weekday per start minute, across *all* branches and *all* dates. Two one-day sessions on Monday 7 Dec and Monday 14 Dec at 09:00 collide on it. This is deliberately surfaced in §3.2 and turned into a decision (**D-3**) rather than worked around silently.

---

## 1. Existing functionality and architecture — what the tree actually does

Everything in this section was read in this session; file and line references are to the tree at `acf88bc` (Windows) and `656db8e` (Ubuntu host).

### 1.1 Data model (`backend/common/models.py`)

| Table | Line | What it is | Key facts that constrain the design |
|---|---|---|---|
| `schedules` | 496 | One doctor's availability at one branch | `slot_templates` (JSON) is the **derived projection** the calendar and `available-slots` read; `effective_from`/`effective_to` are `Date`; **no unique constraint on `(doctor_id, branch_id)`** — verified live: 0 duplicate pairs, so the invariant holds by practice, not by schema |
| `schedule_sessions` | 521 | **The authoritative recurring clinic session**: weekday + window + chamber | `day_of_week` 0=Monday; `start_time`/`end_time` are zero-padded `HH:MM` strings (lexicographic = chronological); `room_id`, `floor_id`, `department_id`; `slot_duration_minutes`; `max_patients`; own `effective_from`/`effective_to`; `status` |
| `schedule_blocks` | 590 | Doctor unavailability — leave, breaks, closed days | A **date range** plus optional window; **enforced per doctor**, not per schedule (a block made on branch A also covers branch B); never deleted, cancelled instead |
| `schedule_change_requests` | 655 | DR-WORK-04 request + review | Approval writes an **ordinary block**; nothing in the workflow can add availability |
| `doctor_branches` | 425 | Doctor ↔ branch assignment | `(doctor_id, branch_id)` unique; `status`; one primary per doctor (partial unique index) |

Three uniqueness rules on `schedule_sessions` are the heart of this analysis. Verified **on the live database** (`pg_indexes`, read-only, 2026-12-04):

```
uq_session_schedule_slot  UNIQUE (schedule_id, day_of_week, start_time)
uq_session_room_start     UNIQUE (room_id, day_of_week, start_time)  WHERE room_id IS NOT NULL AND status='active'
uq_session_doctor_start   UNIQUE (doctor_id, day_of_week, start_time) WHERE status='active'
```

The first two are correct and desirable. The third is **date-blind**: it knows nothing about `effective_from`/`effective_to`, which is why requirement 4.B needs a decision (§3.2, D-3).

### 1.2 Write path (`backend/scheduling/sessions.py`, 33,892 B)

`POST /api/v1/schedules/{schedule_id}/sessions` (line 491) requires `schedule.manage` and then, in order:

1. `scoped_schedule()` (234) — the schedule inside the caller's **organisation**, plus `require_doctor_scope` (101): a foreign or unknown schedule is the same non-disclosing **404**;
2. `require_branch_access()` (505) — branch reachability;
3. `_require_branch_assignment()` (260) — **422** when the doctor holds no *active* `doctor_branches` row for that branch;
4. `_day`, `_window` — 422 for a malformed weekday or an inverted window;
5. `resolve_chamber()` (271) — **422** when the chamber is in another branch, retired, or contradicts the named floor/department;
6. `assert_no_conflict()` (338) — takes `SELECT … FOR UPDATE` on the **chamber row** (or the `doctor_branches` row when there is no chamber), *then* reads overlaps, and answers **409** naming the doctor or the chamber and its window;
7. insert → `sync_slot_templates()` (370, a **merge**, not a replacement) → `schedule.templates_changed` audit (only if the published windows moved) → `schedule.session.create` audit → commit; an `IntegrityError` at commit becomes **409** ("another active session already starts at this time").

Everything a bulk workflow needs already lives in steps 1–7. **This is the argument against a bulk write endpoint**: a new endpoint would have to reproduce six guards, one row lock, one projection merge and two audit events, and then invent a partial-failure contract on top — while the existing endpoint already gives per-row 409/422 and per-row audit.

### 1.3 Read path

| Route | File:line | Used for |
|---|---|---|
| `GET /api/v1/schedules/{id}/sessions` | `sessions.py:469` | one schedule's sessions |
| `GET /api/v1/branches/{id}/sessions` | `sessions.py:686` | **what `/schedules` loads** — branch-wide chamber occupancy, doctor-scope filtered |
| `GET /api/v1/doctors/{id}/sessions` | `sessions.py:720` | a doctor's sessions, optionally per branch — **the only cross-branch session read** |
| `GET /api/v1/schedules/{id}/available-slots?date_str=` | `main.py:369` | per-date slots, capacity, **blocked periods** (`blocked_periods`, `blocked_slot_count`) |
| `GET /api/v1/schedules?doctor_id=&branch_id=` | `main.py:235` | resolving the doctor's schedule for a branch |
| `GET/POST/DELETE …/blocks`, `GET/POST /schedule-requests`, `…/approve`, `…/reject`, `…/withdraw` | `blocks.py:199/244/279`, `requests.py:283…617` | leave and schedule-request workflow |

`available-slots` is the only **date-aware** availability oracle. It reads the schedule projection (`templates_for_day`), the doctor's blocks (`main.py:440`) and occupancy (`main.py:426`), and it shares `common.schedule_blocks.first_covering` with the booking guard, so the read and the write cannot disagree. It requires an **existing** `schedule_id` — which matters when previewing a doctor/branch that has no schedule yet.

Booking resolution is `backend/appointment/main.py:429` `_resolve_location`: sessions are filtered by **weekday**, by `_date_covered(row, day)` (404 — `effective_from`/`effective_to`) and by branch reachability; a time outside every covering session is a **422** ("no clinic session covers this time"). So **date-bounded sessions already work end to end** — a session with `effective_from = effective_to = 2026-12-07` publishes and books exactly that one day. That single fact is what makes requirement 4.B *partly* reachable without a migration (§3.2).

### 1.4 Permissions and scope (`backend/common/permissions.py`, `backend/common/auth.py`)

| Role | `schedule.*` capabilities | Effective session-publishing authority |
|---|---|---|
| `super_admin` | `schedule.*` (+ `platform.*`) | **yes**, any tenant it administers |
| `org_admin` | `schedule.*` | **yes**, any branch of its organisation (`branch_accessible`, `auth.py:568`) |
| `branch_admin` | `schedule.*` | **yes**, its token's branch only; another branch is a non-disclosing **404** |
| `receptionist` | **none** — `permissions.py:82-103` grants no schedule capability at all | **no** — `require_permission("schedule.manage")` answers 403 |
| `doctor` | `schedule.read`, `schedule.request` | **no** — reads own schedule, may file a request |
| `assistant` | none | **no** |

`check()` (permissions.py) matches exactly or by the `<namespace>.*` wildcard a role holds, so `schedule.*` **is** `schedule.manage`. `DELEGABLE_CAPABILITIES` (151) is a closed list — `appointment.book_cross_branch`, `appointment.create_unscheduled`, `appointment.check_in` — so `schedule.manage` **cannot be granted to an individual receptionist today**.

**This is a requirement-level conflict, not a design preference.** The Product Owner's role table gives the Receptionist multi-weekday, multi-date and multi-period scheduling "subject to existing permissions"; existing permissions forbid the receptionist from publishing a session at all. Either the requirement means *"view and prepare; an administrator publishes"*, or the matrix changes (**D-1**). I have not changed it.

`branch_accessible` matches the Product Owner's table exactly: **only `org_admin` reaches several branches in one act**; `branch_admin` and `receptionist` are pinned to their token's branch. The multi-branch requirement therefore needs **no permission change** — it needs an interface that presents the branch dimension to `org_admin` only.

### 1.5 Frontend (`frontend/pages/schedules.js`, 501 lines, 21,395 B)

- Loads `/api/v1/orgs/{org}/branches`, `/api/v1/doctors`, then per branch `/api/v1/branches/{id}/sessions` + `/api/v1/branches/{id}/facility` — **one branch at a time** (`loadBranch`, 94).
- Lists sessions grouped by weekday (`byWeekday`, 45).
- Add dialog (**multi-weekday**, `79e312a` + `656db8e`): `<fieldset class="day-group">` with `<legend>` and seven unticked checkboxes, one shared window + chamber + duration + capacity.
- `save()` (169): resolves the doctor's schedule for the branch, creates it lazily if absent (213), then **one `POST …/sessions` per ticked day** (229), collecting `created` and `failed`; accepted days are **never** rolled back; refused days stay ticked and are named with the server's reason (241–256).
- Pure helpers in `frontend/lib/facility.js` (325 lines): `WEEKDAYS`, `dayName`, `minutesOf`, `isHhmm`, `overlaps` (73, half-open), `windowConflicts` (95), `roomOptions`, `chamberText`, `activeOnly`, `toggleDay`, `dayListText`, `dayConflicts`, `sessionBodies`.
- Bilingual dictionary `frontend/lib/i18n.js` (148,295 B, 1,579 lines) — every string added by the predecessor feature exists in **both** languages.

### 1.6 Tests, and the safety boundary around them

- **Frontend** (`npm test` → `node --test tests/*.test.mjs`, 66 files; last full run **871 tests, 869 pass, 0 fail, 2 pre-existing skips**): pure node, no DOM, no database — freely runnable. `facility-doctor.test.mjs` holds the multi-day helpers (25 pass / 0 fail / 1 skip).
- **Backend** (pytest, DB-backed): `backend/scheduling/tests/test_scheduling.py` (32.1 KB), `test_schedule_blocks.py` (18.0 KB), `test_schedule_audit.py` (11.9 KB); cross-cutting `backend/tests/test_facility_doctor.py` (47.4 KB), `test_doctor_multibranch.py` (36.9 KB), `test_doctor_schedule_and_queue_scope.py` (27.9 KB), `test_doctor_scope_isolation.py` (27.9 KB), `test_schedule_change_requests.py` (33.1 KB), `test_schedule_request_contract.py` (25.8 KB), `backend/appointment/tests/test_blocked_booking.py` (10.6 KB).
- **Safety rule (`.clinerules` §13.5, binding):** these modules create and then **purge** fixed organisations. They must **not** be pointed at `amsdp`; until a dedicated test database is approved they stay **unexecuted and are reported as unexecuted** — never as passing.
- **Browser** (`_tools/amsdp_schedules_multiday_browser_check.py`, committed with `656db8e`): read-only by construction (password read in-process from the gitignored `.env`, never printed) and it **fails on any unexpected non-GET**. It is the only mechanism that has actually *rendered* the dialog, and it found the `<label>`-without-a-control defect that 26 unit tests and `next build` structurally could not.

### 1.7 Live state, measured read-only on the Ubuntu host (2026-12-04)

| Reading | Value |
|---|---|
| Host head / frontend image | `656db8e` / `a4284561e33e` (rollback tag `amsdp-frontend:pre-schedmultiday` = `b1d02feb0bb3`) |
| Schema (`alembic_version`) | `d1a4c7e92b38` — **one** row |
| `schedules` | **17** |
| `schedule_sessions` (active) | **5** (7 rows including retired) |
| `doctor_branches` (active) | **15**; doctors with **2+** branches: **1** |
| Doctor/branch pairs that actually hold sessions | 4 — *Dr. Farhana Yasmin* @ Uttara (2), *Dr. Fatima Begum* @ Main (1), *Dr. Rezaul Karim* @ Uttara (1), *Dr. Sabrina Chowdhury* @ Main (1) |
| Migration files in tree | 22 |

The demo tree is small, which is why those numbers are quotable: the only multi-branch example in this data set is one doctor with two assignments, not a matrix.

---

## 2. Gaps against the Product Owner requirements

Status vocabulary follows `.clinerules` §7: **IMPLEMENTED** = code exists and is reachable; **TESTED** = named tests pass in this tree; **VERIFIED** = a second independent artefact confirms it; **ACCEPTED** = signed by the Product Owner. Nothing in this table is ACCEPTED.

| Requirement | Today | Gap, and what closes it |
|---|---|---|
| **2.1 Multiple weekdays** | **IMPLEMENTED + TESTED + VERIFIED** (`79e312a`, `656db8e`; 11/11 live browser assertions, Revision 129) | none — but a **single shared window only** |
| **2.2 Multiple specific dates** | **Not storable for dates sharing a weekday + start** (§1.1, `uq_session_doctor_start`) | **Decision D-3.** Date-*bounded* sessions (`effective_from = effective_to`) work end to end, so a set of dates on **distinct** weekdays is fine today; a set sharing a weekday and start is refused by the index |
| **2.3 Multiple time periods** | **Representable** — one row per period; `overlaps`/`assert_no_conflict` allow touching windows (09:00–12:00 and 12:00–15:00) | UI only: the dialog publishes one window for all ticked days |
| **2.4 Multiple doctors** | **Representable** — one `schedules` row per doctor; the UI publishes one doctor per act | UI orchestration + preview; no backend change |
| **2.5 Multiple branches** | **`org_admin` only**, enforced by `branch_accessible` | UI: the branch dimension must be *absent* for `branch_admin`/`receptionist`; the server stays the boundary and already is |
| **2.6 Per doctor/branch configuration** | Data model supports it | UI matrix, one configuration row per doctor × branch |
| **2.7 Preview before publishing** | **Absent.** Only a client-side per-day warning (`dayConflicts`) built from one branch's loaded sessions | **Read-only preview endpoint** (§5.2) + preview panel (§4); the server revalidates everything again at publish time |
| **2.8 Individual results and retry** | **Partially done** — per-day `created`/`failed` for one window (`schedules.js:241-256`) | Extend the same rule to **every row** of the matrix; retry only refused rows |
| **No past-date scheduling** | **Absent** — `_date()` accepts any `YYYY-MM-DD`; nothing rejects a past `effective_from` | Client-side guard + preview verdict; a server-side refusal is optional hardening (**D-6**) |
| **Duplicate submissions** | The database refuses a duplicate start (409 from `IntegrityError`) — safe, but reported as an error | Preview `duplicate` verdict + in-flight lock; the database stays the last word |
| **Holidays / exclusions (4.C)** | **Blocks exist and are enforced** (per doctor) | A holiday *calendar* is absent (**D-4**); one date inside a weekly recurrence can only be **blocked**, not excluded from the session |
| **Server revalidates the preview (7)** | Already true of the publish path, per row | The preview must therefore be **advisory and repeatable**, never the basis on which a row is accepted |

---

## 3. The three decisive design questions

### 3.1 Frontend orchestration or a bulk backend endpoint? — orchestration, plus a read-only preview

**Recommendation: keep one `POST /schedules/{id}/sessions` per accepted row; add one read-only preview route; do not add a bulk write route.**

Evidence, from the write path read in §1.2:

1. **Every guard is per row and already returns the right code.** 409 (doctor/chamber overlap, duplicate start), 422 (branch assignment, chamber in another branch, inverted window), 403, 404 (foreign tenant/branch/schedule — non-disclosing). A batch endpoint must decide which single status a mixed batch returns; that answer is worse than N answers.
2. **Audit granularity is correct today.** One `schedule.session.create` per session, plus one `schedule.templates_changed` per schedule whose published windows moved. A batch write would either emit one event for five facts or five events from one transaction — the first is dishonest, the second is exactly what the loop does.
3. **The lock is per row** (`assert_no_conflict` → `SELECT … FOR UPDATE` on the chamber, else on the `doctor_branches` row). Holding many locks at once for one request increases deadlock surface with no user-visible gain.
4. **Partial failure is simpler at the client.** Each row's own response says what happened; a batch contract would restate the same information and the client would map it back to rows anyway.
5. **Deployment risk.** The write path is exercised by the existing dialog and by every scheduling test. A new **write** route is new attack surface on the most safety-critical scheduling code; a new **read** route is not.

**What the loop cannot do well.** The preview must say, per proposed row, whether the doctor already holds an overlapping session **in that branch and elsewhere**, whether the doctor is assigned to the branch, whether the chamber belongs to it, and whether approved leave covers the dates — using the *same* rules the write path uses. Doing that from the client needs many round trips (`/branches/{id}/sessions` per branch, `/doctors/{id}/sessions` per doctor, `/schedules?doctor_id=&branch_id=` per pair, `…/available-slots` per date) **and** a re-implementation of `overlapping_session`, `resolve_chamber` and `first_covering` in JavaScript — a second rule engine that would drift. **One read-only endpoint that calls the Python helpers is the smaller and safer surface.**

### 3.2 Multiple specific dates — what is possible, and what needs a decision

Three shapes must be distinguished:

| Shape | Example | Today |
|---|---|---|
| **(a) Contiguous range on the same weekday** | every Monday, 1 Dec – 28 Feb | **Works**: one session row with `effective_from`/`effective_to`; `_date_covered` (`appointment/main.py:404`) honours it in availability *and* booking |
| **(b) Several dates on distinct weekdays** | Sat 12 Dec, Sun 13 Dec, Tue 15 Dec | **Works**: one row per date, `effective_from = effective_to`, distinct `day_of_week` → no index collision |
| **(c) Several dates sharing a weekday and start** | Sat 12 Dec **and** Sat 19 Dec, both 09:00 | **Refused by `uq_session_doctor_start`** — `(doctor_id, day_of_week, start_time)` is unique among active rows with **no date component** |

Shape (c) is common in practice (a fortnightly Saturday clinic; "extra Saturdays in December") and is what the Product Owner's example 4.B implies. Three ways forward, with their true cost:

- **Option 1 — put the effective window in the key.** Replace `uq_session_doctor_start` with a unique index on `(doctor_id, day_of_week, start_time, coalesce(effective_from, DATE '1900-01-01'))` (chamber index likewise). *One forward-only migration replacing two indexes.* Consequences that must not be glossed: `overlapping_session` (`sessions.py:313`) and the chamber rule must become **date-range aware**, and `available-slots`/booking resolution must not publish the same window twice on the same date. This is a **conflict-rule change**, not a schema tweak.
- **Option 2 — an explicit date set.** A `schedule_session_dates` table (`session_id`, `date`) consulted by availability and booking resolution. *One migration, one new table, no change to the conflict rule* — a session's recurrence becomes "the listed dates". Cost: one more concept and every date-aware reader must consult it.
- **Option 3 — do not support shape (c).** Offer (a) and (b) and tell the operator plainly that an extra single Saturday is either a one-day session or a closed day. **Zero schema change.**

**Recommendation: Phase 6 delivers (a) and (b) with no migration; shape (c) is referred as D-3, with Option 1 preferred *if* the Product Owner confirms that one clinician may hold two active sessions on the same weekday at the same start with disjoint date ranges.** Shape (c) must not arrive as a side effect of a UI change: it is a conflict-rule change and has to be approved as one.

### 3.3 Shared configuration or per-doctor rows? — per doctor × per branch

A "shared configuration" is an **input shortcut, never a stored object.** The matrix starts as one row the operator fills in; a "copy to…" action creates additional **rows** (other doctors, other branches). Each row is validated, published and audited independently — the only shape that satisfies instruction §6 ("validate every proposed session independently", "never silently roll back successful sessions"). The alternative, one stored template applied lazily at read time, would put availability in two places; `schedules.slot_templates` already demonstrates that hazard, and MP-18 / D-1 exists precisely because a projection was once rebuilt destructively (`sessions.py:377-383`).

---

## 4. Proposed user workflows, UI and interaction sequence

### 4.1 Where it lives

**Recommendation: a dedicated `/scheduling` workspace page, linked from `/schedules`, not a rewrite of `/schedules`.** `/schedules` is the *chamber-occupancy* view — one branch, grouped by weekday — and it must stay cheap and truthful for the receptionist and the doctor; the workspace is an *authoring* surface with a preview and a results table. Keeping them apart means the existing page, its tests and its live browser check keep working untouched, and the new surface can be withdrawn by removing one route.

The navigation entry appears only when `can('schedule.manage')` — the rule `/schedules` already uses for its Add button. **Hiding it is not a security boundary** (`.clinerules` §3): every request the page makes is authorised server-side by `require_permission("schedule.manage")`, `require_branch_access` and `scoped_schedule`.

### 4.2 The four-step sequence (identical for all roles; the branch control differs)

**Step 1 — Scope.**
- `branch_admin` / `receptionist`: the branch is **fixed** to the active branch (the DR-WORK-03 switch in `AppShell` remains the only way to change it). It is rendered **disabled with its value visible**, not hidden — the operator must see which branch they are publishing into.
- `org_admin`: a **branch multi-select** offering only branches of their organisation (`/api/v1/orgs/{org}/branches`). Multiple branches is the whole of requirement 2.5 and needs no permission change.
- All roles: a **doctor multi-select** offering only doctors holding an **active `doctor_branches` row for each selected branch** — the filter the page already computes at `schedules.js:120` (`assignedDoctors`). A doctor selected for branch A but not assigned to branch B yields no row for B, and the preview says why.

**Step 2 — Configuration rows.** Each row is one *configuration*, not a session:

| Field | Control | Validation (client first, server decides) |
|---|---|---|
| Doctor | select | required; the assignment rule is the server's 422 |
| Branch | fixed select / multi-select | `org_admin` only, otherwise the token branch |
| Recurrence | radio: **Weekdays** \| **Dates** | never both (§0 question 3) |
| Weekdays | seven checkboxes in `<fieldset>`/`<legend>` | at least one when *Weekdays* is chosen |
| Dates | range picker **plus** explicit date chips | past dates refused client-side; the expansion is shown in the preview |
| Bounded by | `from` / `to` (optional) | `to >= from`; a range does not repeat anything |
| Time periods | **one or more** `start`–`end` pairs | `end > start`; touching periods allowed |
| Chamber | select (the branch's active rooms) | optional; the server's 422 for a cross-branch room |
| Slot length / capacity | number | 5–480 min; 1–500 patients (`sessions.py:524-526`) |

A **"copy this row to…"** action duplicates a row for another doctor or branch (§3.3). Row actions: duplicate, delete, reorder. **Nothing is written at this step.**

**Step 3 — Preview.** *Preview* sends every row to the read-only endpoint (§5.2) and renders the **resolved session table — one line per session that would be created**: doctor, branch, chamber, **calendar date**, weekday, start–end, slot length, capacity, and a **verdict** with its reason. Counters: *will publish · will be refused · already exists · covered by leave*. Nothing is written, and the operator may edit and preview again as often as needed.

**Step 4 — Publish.** Enabled only when a preview exists for the **current** configuration (a fingerprint of the row set changes on any edit and disables the button again — the first layer of the duplicate-submission guard). Publishing:
- posts **one row at a time**, in preview order, under an in-flight lock;
- renders a **results table**: `created` / `refused`, each with the server's own reason;
- keeps **refused rows** in the form, still selected, with **Retry refused only**, which re-previews that subset and publishes only it;
- **never** rolls back an accepted row (§8).

### 4.3 Layout, interaction and accessibility detail

- **Desktop**: two panes — configuration rows (left, ~⅔) and preview/results (right, ~⅓) — collapsing to one column below ~1024 px; the publish bar is sticky at the bottom of the form.
- **Mobile**: one column; the preview table becomes **one card per session** (date and weekday in the card header, verdict as a badge); the sticky publish bar reads `Publish N sessions`, so the size of the act is visible before it is taken.
- **Accessibility**: the weekday checkboxes keep the `<fieldset class="day-group">`/`<legend>` shape Revision 129 introduced (a live browser run found the bare-`<label>` defect that no unit test could); preview and results use `<table>` with `<caption>` and `<th scope="col">`; verdicts are **text plus colour**, never colour alone; results announce through `role="status"`, errors through `role="alert"`, matching `schedules.js:324-325`; focus moves to the results heading after publishing.
- **Bilingual**: every new string is a key in `frontend/lib/i18n.js` in **both** languages (Bangla first, the file's convention) and `i18n-coverage.test.mjs` fails when one language is missing. Weekday names reuse `dayName`/`WEEKDAYS`; **no new date formatting is invented**.
- **Empty and partial states**: a branch with no rooms still permits a session without a chamber (`room_id` is nullable and `/schedules` already offers "no chamber"); a doctor with no schedule yet shows *"a schedule will be created"* in the preview, because the publish loop creates it lazily as `schedules.js:213` does — **previewing must not create it**.

### 4.4 Role flows, one line each

- **Organisation admin**: select branches → select doctors → configuration rows per (doctor, branch) → preview across branches → publish → per-row results. The only role that ever sees more than one branch.
- **Branch admin**: branch fixed → doctors in that branch → rows → preview → publish. Another branch cannot be expressed: the control is absent **and** `branch_accessible` answers 404 if it were forced.
- **Receptionist**: today **cannot publish at all** (no `schedule.*` capability — §1.4). The page renders read-only with that reason shown unless **D-1** grants the capability; if granted, the flow is the branch admin's, confined to their branch.
- **Doctor**: no authoring surface; `/schedules` remains read-only under DR-SCOPE-02, and DR-WORK-04 remains their way to ask for anything.

---

## 5. Proposed backend/API design

### 5.1 What is *not* built

- **No bulk write endpoint.** Rationale in §3.1; the Phase-1 precedent (`79e312a`) already established the pattern and did it with **zero backend change**.
- **No new permission, role or capability.**
- **No change** to `POST /schedules`, `POST /schedules/{id}/sessions`, `PATCH/DELETE /sessions/{id}` — they keep their 409/422/404 semantics, row locks, projection merge and audit events.

### 5.2 The one new route: a read-only preview

```
POST /api/v1/scheduling/preview        (read-only; it writes nothing)
  auth: require_permission("schedule.manage")
```

`POST` is chosen for body size and shape, not for state: the route **performs no INSERT, UPDATE or DELETE and takes no lock** (the `SELECT … FOR UPDATE` of `assert_no_conflict` is replaced by plain reads through the *same* helpers). A `GET` would be identical in effect and worse to validate; if the Product Owner prefers one, nothing else changes. Whichever verb is used, a test asserts that a preview adds **no** `schedule.*` row to the audit trail.

**Request** (the whole matrix):

```json
{ "rows": [ { "doctor_id": "...", "branch_id": "...",
              "weekdays": [0,2,4], "dates": [],
              "date_from": "2026-12-07", "date_to": "2027-02-28",
              "periods": [{"start_time":"09:00","end_time":"13:00"}],
              "room_id": null, "slot_duration_minutes": 15, "max_patients": 4 } ] }
```

**Response** — one entry per **resolved session** (doctor × branch × date × period), each with a verdict from a closed vocabulary:

| verdict | Meaning | Rule in the code |
|---|---|---|
| `ok` | would be accepted | all guards pass |
| `duplicate` | an identical active session already exists | `overlapping_session` + exact day/window/chamber match |
| `doctor_overlap` | this doctor already holds an overlapping window that weekday | `overlapping_session` (`sessions.py:313`) |
| `chamber_overlap` | the chamber is already booked over that window | same function, chamber branch |
| `chamber_not_in_branch` / `chamber_retired` | invalid chamber | `resolve_chamber` (`sessions.py:271`) |
| `branch_not_assigned` | no active `doctor_branches` row | `_require_branch_assignment` (`sessions.py:260`) |
| `branch_not_permitted` | the caller may not act on that branch | `branch_accessible` (`auth.py:568`) |
| `covered_by_leave` | an active block covers the date and window | `common.schedule_blocks.first_covering` |
| `outside_effective_range` | the date falls outside the row's own bounds | the row's `date_from`/`date_to` |
| `past_date` | the date precedes today in the organisation timezone | date arithmetic |

Each entry also returns the resolved `date`, `weekday`, chamber, and — for conflict verdicts — **the conflicting row** (its window and weekday), so the operator can see *what* it clashes with. That is requirement 6's "clearly identify the doctor, branch, date, time and reason" satisfied by data rather than prose.

**Deliberate reuse, not reimplementation.** The route imports `overlapping_session`, `resolve_chamber` and `_require_branch_assignment` from `scheduling/sessions.py`, and `first_covering` from `common/schedule_blocks.py`. It does not restate a single rule, and it accepts no rule parameters of its own — if the preview and the write path can disagree, one of them is lying, and sharing the functions is the only way to make that impossible.

**Honesty about the preview.** It is **advisory**: schedules change concurrently and the publish loop revalidates every row. The UI says so in one line under the preview table rather than implying a guarantee; §8 states how drift is handled.

### 5.3 Date expansion — client, with the server checking the same set

**Client**, as a pure function in `frontend/lib/facility.js` (`expandDates({weekdays, dates, date_from, date_to}) → YYYY-MM-DD[]`), because the arithmetic is deterministic, carries no policy, and is exhaustively testable in the existing `node --test` harness with no DOM and no database. The server expands the same set for booking resolution anyway, so the preview returns **the dates it resolved** and a mismatch with the client's list is a visible defect rather than a silent one.

Guard rails: no date before today; a hard cap of **366 dates per row** (matching `MAX_REQUEST_DAYS` in `common/schedule_requests.py:74`); an empty result is refused client-side under its own i18n key and never sent.

---

## 6. Database impact — is a migration actually necessary?

| Phase | Migration? | Why |
|---|---|---|
| **1** — multi-weekday (done) | **No** | `schedule_sessions` already models a weekday; N single-day POSTs |
| **2** — multi-period per day | **No** | one row per period; `uq_session_schedule_slot` keys on `(schedule, weekday, start)`, so different starts are fine |
| **3** — preview, per-row results, retry | **No** | one new **read-only** route; no table, no column, no index |
| **4** — multiple doctors in one branch | **No** | one `schedules` row per doctor already exists |
| **5** — `org_admin` multi-branch | **No** | `branch_accessible` already permits it; branch scope is a query filter |
| **6a** — contiguous date ranges, dates on distinct weekdays | **No** | `effective_from`/`effective_to` exist on both `schedules` and `schedule_sessions`, and `_date_covered` already honours them in availability *and* booking |
| **6b** — several dates sharing a weekday **and** start (shape (c), §3.2) | **Yes — if approved (D-3)** | `uq_session_doctor_start` is date-blind; Option 1 replaces two partial unique indexes, Option 2 adds one table. Either way it is one **forward-only, idempotent** Alembic revision with a real downgrade, and it changes a **conflict rule**, so it is a decision, not a chore |
| **7** — holidays | **Only if** an organisation-wide calendar is chosen (D-4) | Per-doctor unavailability is already `schedule_blocks`; an org/branch calendar would either live in `Organization.config` JSON (typed accessors already exist in `common/config.py` — **no migration**) or in a new table (migration) |

**Nothing else in this proposal touches the schema.** The 22-revision chain, the single live head `d1a4c7e92b38` and the `amsdp` database are untouched by Phases 1–5 and 6a.

---

## 7. Permission and tenant-isolation design

### 7.1 The boundary is the server, unchanged

| Concern | Where it is enforced today | Consequence for this feature |
|---|---|---|
| Tenant | `organization_id` from the **token**, never the body (`scoped_schedule`, `sessions.py:234`); every query filters it | A workflow that names several branches must still derive the organisation from the token — the preview route takes `branch_id` per row and **never** an `organization_id` |
| Branch | `branch_accessible` (`auth.py:568`) + `require_branch_access` (`539`) | `org_admin` may pass several branches; `branch_admin`/`receptionist` get a non-disclosing **404** on any other. The preview route repeats this check **per row** and reports `branch_not_permitted` — it must not answer 200 with rows the caller may not act on |
| Doctor | `require_doctor_scope`/`apply_doctor_scope` (`sessions.py:76-109`, DR-SCOPE-02) | A doctor or assistant with no assignment reads nothing (403), and a foreign doctor is a 404. The preview route applies the same scope, so it cannot be used to probe another clinician's diary |
| Capability | `require_permission("schedule.manage")` | Unchanged; the receptionist gap is **D-1** |
| Failure shape | 404 for cross-tenant/cross-branch, 403 for a missing branch scope, 409/422 for state | Unchanged, and the preview must mimic the **verdict**, not a status code, so it cannot become an oracle that distinguishes "exists but not yours" from "does not exist" |

### 7.2 What the interface may and may not reveal

- The doctor picker offers only doctors with an active assignment for a selected branch, and only those inside the caller's doctor scope. **This is convenience, not authority**: naming a doctor outside the scope in a hand-made request still answers 404 (or `branch_not_permitted` in a preview).
- `GET /api/v1/doctors/{doctor_id}/sessions` (`sessions.py:720`) returns a doctor's sessions across branches when `branch_id` is omitted. It is the read the `org_admin` preview needs — and it is **the one route in this area whose cross-branch behaviour for a `branch_admin` I have not verified**. It is recorded as an observation (**O-2** in §11.3) that must be settled *before* the preview is built on it; the preview route will not depend on it in any case, since it queries the database directly through the shared helpers.
- A block is enforced per **doctor**, so `covered_by_leave` in a preview must be computed per doctor, not per schedule — the same asymmetry `main.py:435-439` documents.

### 7.3 Role capability summary for the new surface

| Capability | org_admin | branch_admin | receptionist (today) | receptionist (if D-1 grants) | doctor |
|---|---|---|---|---|---|
| Open `/scheduling` | yes | yes | read-only notice | yes | no (no `schedule.manage`) |
| Multi-branch rows | **yes** | no | no | no | no |
| Multi-doctor rows | yes | yes | yes (own branch) | yes | no |
| Preview | yes | yes | n/a | yes | no |
| Publish | yes | yes | **no** | yes | no |
| Anything outside the token branch | 404 | 404 | 404 | 404 | 404 |

---

## 8. Conflict detection and partial-success design

### 8.1 Every proposed session is validated independently

The publish loop calls the **unmodified** endpoint once per session. Each call therefore re-runs the six guards of §1.2 against the *current* database state — including rows the same batch created a moment earlier, because each call commits before the next begins. That is exactly the property a batch endpoint would have to fake: **row 3 of the batch sees row 1**, so an operator cannot publish two overlapping windows in one press.

### 8.2 Verdict mapping (preview advisory → publish authoritative)

| Preview verdict | What publish will do | HTTP on publish |
|---|---|---|
| `ok` | create | **201** |
| `duplicate` | create → refused by the unique index | **409** "another active session already starts at this time" |
| `doctor_overlap` | create → refused by `assert_no_conflict` | **409** "this doctor already holds HH:MM–HH:MM on <weekday>" |
| `chamber_overlap` | create → refused | **409** "this chamber is already booked …" |
| `branch_not_assigned` | create → refused before any write | **422** "doctor is not assigned to this branch…" |
| `chamber_not_in_branch` / `chamber_retired` | create → refused | **422** |
| `branch_not_permitted` | never attempted; the row cannot be built (the schedule lookup itself 404s) | **404** |
| `covered_by_leave` | **created anyway** — a session is availability, a block is unavailability; the block wins at booking time | **201**, and the preview says the declared hours are currently blocked |
| `outside_effective_range` / `past_date` | client refuses to send (guard); the server would accept a past `effective_from`, which is **D-6** | 201 if forced |

The `covered_by_leave` row is the one place the preview is deliberately **not** a refusal: publishing a session under leave is legitimate (the leave may be temporary), but the operator must see it. This is stated in the UI as a warning, not an error.

### 8.3 Partial success — the rule, restated and extended

1. **Accepted sessions are never rolled back.** Each is a real, individually audited row (`schedule.session.create`). Withdrawing it because a later row failed would delete work the operator watched succeed, and would leave a `DELETE` in the audit trail that nobody asked for.
2. **Refused sessions stay in the form**, still selected, with the server's own reason next to each.
3. **Retry resubmits only the refused rows** — which is why the preview is a separate step from publishing: retrying runs *Preview* again first, so a row that has since become valid (a chamber freed, an assignment added) is retried against current state.
4. **The summary names the act**: `Created 6 of 8 sessions · 2 refused`, with the per-row detail below it. No silent success, no silent failure, and no "something went wrong".
5. **Nothing is deleted or overwritten by this feature.** It creates sessions. Retiring one stays the existing `DELETE /sessions/{id}` on `/schedules`, a deliberate single row with its own confirmation.
6. **Concurrency.** Two operators publishing the same window: the first commits, the second gets 409 from `assert_no_conflict` (row lock) or from the partial unique index at commit. Both outcomes are reported as a refusal of *that* row; neither corrupts the other.
7. **Audit.** Each accepted row writes its own event; a refusal does **not** write a `schedule.session.create` (nothing was created) but the denial middleware (`common/denial_audit.py`, installed at `scheduling/main.py:26`) records the 403/404/422 answer. That is the existing behaviour and this feature does not relax it.

### 8.4 Duplicate-submission guards, in order

1. **Preview fingerprint** — Publish is disabled until the current configuration has been previewed.
2. **In-flight lock** — one publish at a time per page; the button is disabled while the loop runs and the loop is not re-entrant.
3. **`duplicate` verdict** — the preview marks sessions identical to existing active rows so the operator can deselect them before publishing.
4. **The database** — `uq_session_schedule_slot`, `uq_session_doctor_start`, `uq_session_room_start`. A double submit that gets past 1–3 still cannot create a second identical row; it reports 409.

No `Idempotency-Key` header or client-side receipt store is proposed: the uniqueness rules already make the write idempotent in effect, and a receipt store would be a new piece of state to keep consistent with the audit trail.

---

## 9. Test strategy

### 9.1 What can run on this workstation, and what cannot

| Layer | Where | Runs today? | Safety |
|---|---|---|---|
| Pure frontend helpers (`expandDates`, period/row assembly, verdict shaping) | `frontend/tests/*.test.mjs` via `npm test` | **yes** | no database, no DOM |
| i18n parity | `frontend/tests/i18n-coverage.test.mjs` | **yes** | |
| Page contract / a11y assertions | `a11y-page-contract.test.mjs`, `dialog-focus.test.mjs` patterns | **yes** (static contract assertions) | |
| Backend preview route + guards | pytest | **no — needs PostgreSQL** | `.clinerules` §13.5: must not point at `amsdp`; stays **unexecuted and reported as unexecuted** until a dedicated test database is approved |
| Live rendering, group names, read-only-ness | `_tools/…_browser_check.py`, extending the committed multi-day checker | **yes, read-only** | fails on any unexpected non-GET; password read in-process, never printed |

### 9.2 Named coverage against the Product Owner's list

| Requirement (instruction §9) | Where it is proved | Status now |
|---|---|---|
| All three authorised roles | pytest over `org_admin`/`branch_admin`/`receptionist`, same pattern as `test_doctor_scope_isolation.py`, `test_facility_doctor.py` | **unexecuted** (no test DB) |
| Organisation and branch isolation | those modules + `scoped_schedule`; preview tests asserting 404 for a foreign branch | unexecuted |
| Doctor-branch assignment enforcement | `_require_branch_assignment` → 422; `test_scheduling.py` covers the endpoint | unexecuted |
| Multiple weekdays | **done** — `facility-doctor.test.mjs` (`sessionBodies`, `toggleDay`, `dayConflicts`) + live browser 11/11 | **TESTED + VERIFIED** |
| Multiple dates | new `expandDates` tests: ranges, distinct weekdays, cap, past-date refusal, empty set | **to write** |
| Multiple time periods | new tests: two periods → two bodies; touching periods allowed; inverted refused | **to write** |
| Multiple doctors | new tests: matrix → N bodies, one per (doctor, branch, day, period) | **to write** |
| Multiple branches (org_admin) | pytest: `org_admin` publishes to two branches; `branch_admin` gets 404 on the second | unexecuted |
| Overlapping sessions | pytest: 409 from both arms of `assert_no_conflict`; preview `doctor_overlap`/`chamber_overlap` | unexecuted |
| Existing blocks and leave | pytest: `covered_by_leave` verdict, session still created; `test_blocked_booking.py` unchanged | unexecuted |
| Concurrent publishing | pytest: two transactions, second 409s — a true race needs two live connections, so state honestly whether it is simulated | unexecuted |
| Duplicate submissions | pytest: second identical POST → 409; preview `duplicate` | unexecuted |
| Partial failures and retry | frontend: the reducer keeping refused rows and the retry subset; pytest: one accepted + one refused in one loop | partly **to write** |
| Appointment availability after publishing | pytest: book after publishing; `available-slots` reflects the new window | unexecuted |
| Existing single-day create/edit | `test_scheduling.py` + `facility-doctor.test.mjs` — **must stay green, untouched** | frontend part runs |
| DR-SCOPE / DR-WORK regressions | `test_doctor_schedule_and_queue_scope.py`, `test_doctor_scope_isolation.py`, `test_schedule_change_requests.py` | unexecuted |
| Bangla and English | `i18n-coverage.test.mjs` + the live browser run in Bangla | **partly available** |
| Accessibility and mobile layout | `a11y.test.mjs`, `a11y-page-contract.test.mjs` + the browser check (group name, labels, focus) | **partly available** |

### 9.3 Discipline this feature must keep

- **A negative control per phase.** Before claiming a helper is tested, break it deliberately (`expandDates` returning `weekday + 1`), confirm the named test goes red, restore it byte-for-byte and record both hashes — the practice `79e312a` used.
- **The browser check stays read-only** and gains assertions rather than losing them: group names non-empty, every checkbox with an accessible name, and **no write request leaving the page** during a read-only run.
- **The live write test is a separate authorisation.** O-MD-5 (withheld for the predecessor) remains withheld; a publish against `amsdp` needs its own approval, its own before/after counts and its own disclosed audit delta.
- **No DB-backed module is reported as passing while unexecuted** (§7 evidence standard).

---

## 10. Phased implementation plan

Ordered by **safety per unit of value**, not by the instruction's tentative order: the preview comes before multi-doctor, because a matrix without a preview multiplies the ways to be wrong.

| Phase | Scope | Files touched | Migration | Est. |
|---|---|---|---|---|
| **P0 (done)** | Multi-weekday, one shared window | 4 frontend files | none | — |
| **P1** | **Multiple time periods per row** (one window → a list of windows), row editor shell | `pages/scheduling.js` (new), `lib/facility.js`, `lib/i18n.js`, tests | none | 1–1.5 d |
| **P2** | **Preview + per-row results + retry** — the read-only route, the preview panel, the results table | `backend/scheduling/preview.py` (new), the page, helpers, i18n, tests | none | 2.5–3.5 d |
| **P3** | **Multiple doctors in one branch** — matrix, copy-to, assignment-aware doctor filter | mostly frontend; the preview already accepts rows | none | 1–1.5 d |
| **P4** | **`org_admin` multi-branch** — branch column, multi-select, per-branch chamber lists | frontend + the preview's per-row branch checks (already specified) | none | 1.5–2 d |
| **P5** | **Dates** — contiguous ranges (6a) and distinct-weekday date sets, with `expandDates` | frontend + preview date expansion | none | 1.5–2 d |
| **P6** | **Dates sharing a weekday and start** — *only if D-3 approves it* | migration + date-aware `overlapping_session` + availability/booking reads | **one revision** | 3–4 d |
| **P7** | **Holidays / exclusions** — *only if D-4 answers it* | config accessors **or** a table | none **or** one | 2–3 d |
| **P8** | Optional: templates, bulk edit, bulk retire | — | none | deferred |

Total to P5 — everything except the two decision-gated phases — is **≈ 9.5–12 engineer-days**, of which ≈ 3 are backend and the rest frontend plus tests. Each phase ships independently, is deployable alone, and leaves the previous phase working: the one-phase-at-a-time discipline the predecessor used.

**Deployment shape per phase** follows the runbook already used twice: frontend-only phases rebuild `amsdp-frontend-1` alone with a retag as the rollback point; P2 adds one backend image rebuild; P6 adds one migration applied **once**, with the `alembic_version` read before and after.

---

## 11. Dependencies, risks and open observations

### 11.1 Dependencies

| Dependency | State |
|---|---|
| The single-day session endpoint and its guards | **exists, unchanged** |
| `effective_from`/`effective_to` honoured in availability and booking | **exists** (`appointment/main.py:404`) |
| Blocks / leave enforcement | **exists** (`schedule_blocks`, `first_covering`) |
| `branch_accessible` / doctor scope | **exists** |
| Bilingual dictionary and i18n parity test | **exists** |
| Read-only browser check harness | **exists** (committed with `656db8e`) |
| A dedicated test database for DB-backed tests | **does not exist** — the largest single blocker to *verifying* anything backend-side (§13.5) |

### 11.2 Risks

| # | Risk | Mitigation |
|---|---|---|
| **R1** | A large matrix issues many requests and therefore many audit events | Accept and disclose: one event per created session is correct, and a "publish 40 sessions" act *is* 40 facts. Cap the matrix (proposed 50 rows) and show the count before publishing |
| **R2** | Preview and publish can disagree if schedules change in between | The preview is advisory and states so; every row is revalidated at publish; the 409/422 the operator sees is the truth |
| **R3** | A partial publish leaves a half-configured clinic | Partial success is explicit, refused rows stay visible with reasons, and Retry is one press. Silent rollback is worse: it deletes audited work |
| **R4** | The receptionist requirement cannot be met without a permission change (**D-1**) | Refer it; do not invent a capability |
| **R5** | Shape (c) dates need a conflict-rule change (**D-3**) | Refer it; do not smuggle it in via the UI |
| **R6** | Mobile complexity | One column, cards instead of tables, sticky publish bar; verified by the browser check at a phone viewport |
| **R7** | Auto-creating a schedule as a side effect of a *preview* would be a write from a read | The preview never creates; the publish loop creates lazily exactly as `schedules.js:213` does; a test asserts the audit trail is unchanged by a preview |
| **R8** | Growing `/schedules` instead of adding a page would perturb a page that is already verified | Separate page (§4.1) |

### 11.3 Open observations (not defects claimed)

- **O-1 — `schedules` has no unique constraint on `(doctor_id, branch_id)`.** Live data has 0 duplicates, and the UI resolves "the first active one", so two active schedules for one pair would silently split sessions between them. Out of scope here, but worth a decision eventually.
- **O-2 — `GET /api/v1/doctors/{id}/sessions` without `branch_id`** returns sessions across branches and applies `require_doctor_scope` but **not** `branch_accessible` per row. For `org_admin` that is intended and necessary; for a `branch_admin` it may disclose that a doctor works in another branch. **Not verified in this session** (it would need a branch-admin login against live data), so it is recorded as an observation to verify before the preview relies on any equivalent read. The preview route proposed here queries directly and applies `branch_accessible` per row, so it does not depend on this route.
- **O-3 — past dates are accepted** by `create_session`: `effective_from` may be historical. Harmless today (a past session publishes slots for a past day) but worth a server-side refusal as hardening (**D-6**).

---

## 12. Decisions required from the Product Owner

| # | Decision | Why it blocks, and what I recommend |
|---|---|---|
| **D-1** | **Receptionist authority.** The requirement table gives receptionists multi-day/multi-date/multi-period scheduling; the matrix gives them **no** `schedule.*` capability at all, and `DELEGABLE_CAPABILITIES` cannot grant one | Blocks requirement 3 for that role. Options: **(a)** grant `schedule.manage` to `receptionist` (a business decision, not mine); **(b)** make the receptionist surface read-only — "prepare a proposal for an administrator"; **(c)** narrow the requirement. **Recommend (b)** for the hackathon: no new authority, no new surface to defend |
| **D-2** | **Bulk write endpoint** (already open as O-MD-2) | Recommend **no**. Nothing in this proposal needs one, and the loop is what preserves per-row audit and per-row 409/422 |
| **D-3** | **Dates sharing a weekday and start** (§3.2 shape (c)) | Blocks requirement 2.2/4.B in full; needs approval to change a **conflict rule** plus one migration. Recommended: **Option 1**, *only if* the Product Owner confirms one clinician may hold two active sessions on the same weekday/start with disjoint date ranges; otherwise deliver P5 and record shape (c) as a known limitation |
| **D-4** | **Holidays / excluded dates** | Blocks requirement 4.C. Options: **(a)** blocks only (exists; per doctor); **(b)** an organisation/branch holiday calendar in `Organization.config` (no migration); **(c)** a dedicated table. **Recommend (b)** if holidays must be organisation-wide, else (a) |
| **D-5** | **Schedule templates** | Not needed by any current requirement. **Recommend deferring** until the same matrix is republished routinely |
| **D-6** | **Past-date hardening** — refuse a past `effective_from` server-side | Small, but it changes an existing endpoint, so it needs approval. **Recommend yes**, with its own test and a report note |
| **D-7** | **Placement/naming** of the authoring surface: new `/scheduling` page (recommended) vs a mode inside `/schedules` | Affects navigation, i18n keys and the browser check. **Recommend the new page** |
| **D-8** | **Live write verification** (successor to O-MD-5) | Publishing against `amsdp` needs explicit approval, before/after counts and a disclosed audit delta |

**O-MD-2** is the same question as **D-2**; **O-MD-4** (the owner's own rows) is untouched by this proposal, as are the DR-WORK-04 items.

---

## 13. Governance and Skill Compliance

- **Domains identified (`.clinerules` §4):** frontend UI/UX; backend API and endpoints; multi-tenant data and org/branch isolation; permissions and authorisation; workflow transitions (DR-WORK-04 interaction); availability/dashboard reads; database schema and migrations; audit and data integrity; documentation.
- **Documents read in this session and what each was used for:** `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation, Revisions 126–129, the ratified `plan/` placement and the registration format used at the end of this file); `docs/implementation/AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md` (the predecessor's argument, evidence and open items); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (register §86 and the deployment practice); the host readings follow `.clinerules` §13 and the runbook's Amendment A-1 as that section instructs. The governing rules themselves — `.clinerules` §§1–14 — were applied directly.
- **Skills:** **none installed** (`.clinerules` §5 — no `.clinerules/skills/`, `.claude/skills/` or repository `skills/`). No skill was used and none is claimed; the governance documents above and the code itself are the material.
- **Non-negotiables checked:** the tenant key is `organization_id` only; every access decision is server-side; cross-tenant/cross-branch answers 404; nothing is deleted or rewritten; the audit trail is append-only and this proposal adds no path that removes an event; no secret, token or credential appears in this document; no migration is proposed without an explicit decision; nothing unrun is claimed.
- **Evidence standard (`.clinerules` §7):** this is a **PROPOSAL**. It records VERIFIED facts only where a second artefact exists — the live `pg_indexes` definitions and row counts, and the predecessor's live browser run — and marks everything else IMPLEMENTED / TESTED / **unexecuted** explicitly. **Nothing here is ACCEPTED.**
- **Not done, by instruction:** no application code, no migration, no database write, no reseed, no deployment, no service restart, no permission change. `amsdp` was read only — `select` statements, an index listing, and the schema revision.

---

## 14. Limitations of this analysis (stated, not glossed)

1. **No DB-backed test was executed**, so every backend claim here is a **code reading**, not a test result. `.clinerules` §13.5 forbids pointing the purging suites at `amsdp`, and no dedicated test database exists.
2. **Receptionist and branch-admin behaviour is read from the permission matrix and the route decorators**, not exercised live; verifying observation O-2 would need a branch-admin login.
3. **The live database was inspected read-only** — index definitions, row counts, and one doctor-with-two-branches count. No schedule or session row was created, changed or deleted.
4. **Effort estimates are engineer-days for one implementer** in this tree with the existing harness; they are not commitments.
5. **A proposal proposes; it does not authorise.** Implementation begins only after §12 is answered — above all **D-1** and **D-3**, which change what "done" means for requirements 3 and 2.2.

---

## 15. Publication and file record

- **Written to:** `docs/plan/AMSDP_Enhanced_Multi_Dimensional_Doctor_Scheduling_Proposal_V1.0.md` (this file), per `.clinerules` §11 — `docs/plan/` is the ratified location for plans, roadmaps and proposals; no new folder was created, nothing was moved, renamed or overwritten, and no migration-manifest entry is required.
- **Docs Index:** registered in **Revision 130**, with the measured on-disk `*.md` total under `docs/` recorded there.
- **No application file, migration, compose file, `.env` or test was touched by this task.**
