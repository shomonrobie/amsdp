# AMSDP — DR-WORK-01: the Doctor Day View, Upcoming Totals and Patient Appointment History

**Version:** 1.0
**Date:** 2026-12-03
**Work package:** DR-WORK-01 (first package of the doctor work-management programme)
**Status:** **IMPLEMENTED and TESTED.** Not VERIFIED on a live host, not deployed, not ACCEPTED.
**Preceded by:** DR-SCOPE-01 (`8d7f99b`, deployed) and DR-SCOPE-02 (`f97c1d3`, deployed and verified live — `docs/deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`).

---

## 1. What this package is

The Product Owner asked for a doctor-facing work surface: a day selector over the
doctor's bookings, **clickable** daily totals, the patient list behind each total
with the details a consultation needs, upcoming totals with useful date ranges,
branch-wise pending work for doctors who serve more than one branch, an
unambiguous separation of *waiting / called / in consultation / completed /
skipped / cancelled*, and — from the Patients page — one patient's previous and
upcoming appointments.

This record covers the part of that request that could be built **without a new
Product Owner decision, without a schema change, without a migration, and without
writing to any database**: the read surface. Everything in it is a *read*.

Nothing here relaxes DR-SCOPE-01 or DR-SCOPE-02. §6 is the evidence: both reports'
own suites are re-run unchanged, and the new module re-asserts the same scope
answers (own day only, colleague → 404, foreign branch → 404, unassigned → 403,
branch confined) on the new routes.

---

## 2. What was reconciled before a line was written

The instruction was explicit: do not assume a feature is absent because it was
once requested. The code was read first. What already existed:

| Requirement | Already present | Where |
|---|---|---|
| Date selection on the doctor's view | `date=YYYY-MM-DD`, facility-day default, 422 on a malformed value | `backend/appointment/dashboard.py::dashboard_today` |
| Doctor/branch scoping of the figures | `_doctor_ids` / `apply_doctor_scope`, `apply_branch_scope`, `scoped_branch_id` (new shared helper) | `dashboard.py`, `appt_filters.py` |
| Per-status queue breakdown | `common.queue_view.status_counts`, published as `queue.{waiting,called,in_consultation,skipped,active,completed}` | `common/queue_view.py` |
| Paged, filtered, sorted appointment list | `GET /api/v1/appointments/list` with `q`, `status`, `branch_id`, `doctor_id`, dates | `appointment/main.py` |
| One patient's record, doctor-scoped | `GET /api/v1/patients/{id}` → non-disclosing 404 out of scope | `patient/main.py` |
| Queue priority / reorder / reinsert | `POST /queue/{id}/priority`, `POST /queue/reorder`, `reinsert` action | `queuing/main.py`, `queuing/priority.py` |
| Appointment transfer | `POST /api/v1/appointments/{id}/transfer` | `appointment/main.py` |

What was genuinely **absent**, and is what this package adds:

1. no route returned **the patients behind a daily total** — the figures existed,
   the list did not;
2. the tiles were **not clickable**; nothing connected a figure to the rows it
   counted;
3. no route reported **upcoming/pending totals by window or by branch**;
4. the Patients page could list and page patients but **could not open one** —
   there was no previous/upcoming appointment history anywhere in the UI;
5. there was no **shared** status→bucket rule, so a list and the tile above it
   could still be computed from different definitions.

Points 1–5 are DR-WORK-01. The remaining programme work is scoped in §8 and is
**not** implemented here.

---

## 3. What was implemented

### 3.1 One counting rule (`backend/common/appointment_view.py`)

A new small module, modelled on `common/queue_view.py`:

* `APPOINTMENT_STATUSES` — the ten stored statuses;
* `STATUS_BUCKETS` / `bucket_of` — raw status → presentation bucket
  (`BOOKED` + `AWAITING_CONFIRMATION` = `scheduled`);
* `PENDING_STATUSES` — `BOOKED`, `AWAITING_CONFIRMATION`, `CONFIRMED`: booked
  and not yet arrived;
* `bucket_counts(rows)` — zero-filled counts for all nine buckets.

`dashboard.py` now calls this helper instead of its inline mapping, so the tile
and the list it opens are computed by the same code. The bucket vocabulary, the
zero-filling and every published figure are unchanged — the existing dashboard
tests are the proof (§6.2).

### 3.2 Three read routes (`backend/appointment/worklist.py`)

| Route | Answers |
|---|---|
| `GET /api/v1/worklist/day` | the appointments booked for one day: name, phone, time, recorded reason, branch, appointment status, **queue status**, token, chamber snapshot; `counts` for the whole day and `queue` per status |
| `GET /api/v1/worklist/upcoming` | pending bookings from the facility today forward: fixed 7/30/90-day windows, total, next appointment date, `by_branch`, `by_doctor` |
| `GET /api/v1/worklist/patients/{id}/appointments` | one patient's `previous` and `upcoming` visits, split on the **facility's** today, with `truncated` when the history is longer than the page |

Design points that are contract, not preference:

* **a tile opens a bucket, not a status.** The *Booked* tile counts
  `scheduled` = `BOOKED` + `AWAITING_CONFIRMATION`; filtering the list by the raw
  status would open fewer rows than the tile counted. An unknown bucket is a
  **422**, never an empty page.
* **counts describe the whole day.** `bucket` narrows `items` only, so the other
  figures stay visible and comparable while one is selected.
* **`day_total` vs `total`.** The first is the day's population, the second is
  what the selected bucket returned — both published, so "4 / 12" is readable.
* **queue status is separate from appointment status.** A `BOOKED` appointment
  whose queue entry is `called` returns `status: BOOKED`, `queue_status: called`;
  a patient not in the queue returns `""`, never a default of `waiting`.
* **the reason is what was recorded.** Joined patient-reported symptoms
  (AMSDP-SYMPTOM-01), falling back to the booking note; empty when nothing was
  recorded. Nothing is synthesised.
* **no clinical text.** There is no clinical-note table in this product; none was
  invented. The history payload deliberately omits the free-text booking
  `notes` column.
* **the horizon cannot narrow the windows.** `horizon` defaults to 90 and may be
  widened to 365; asking for less than 90 is a 422 rather than three figures
  silently capped by a shorter request.

### 3.3 Phone numbers stay gated

All three routes build rows through `appt_filters.row_context`, so
`patient_mobile` is returned only to a caller holding `patient.read` — the same
rule the calendar and the list view already applied.

### 3.4 Authorization: derived from the token, never from the query

Each route runs the existing predicates in the existing order:

1. tenant — `organization_id` from the token;
2. branch — `apply_branch_scope` / `scoped_branch_id`; a foreign branch is the
   **non-disclosing 404** `require_branch_access` gives, and a branch-scoped
   caller that names none is *narrowed to its own branch*, never widened;
3. whose — `apply_doctor_scope`: a doctor sees their assigned doctor(s), an
   unassigned doctor is a **403**, a colleague's `doctor_id` is the same 404 an
   unknown id gets;
4. patient history adds the patient-record gate (`patient.read`) **and** the
   patient-scope predicate the patient service uses (`_patient_in_scope`), so an
   identifier cannot be probed for existence.

`scoped_branch_id` is new **and shared**: `dashboard.py::_scoped_branch` now
delegates to it, so the dashboard, the reports and the work list cannot answer a
branch question three ways.

### 3.5 The screen

| File | Change |
|---|---|
| `frontend/lib/worklist/day.js` | **new** — `TILE_ACTIONS` / `TILE_ORDER` / `tileActionAt`, `dayQuery`, `upcomingQuery`, `bucketLabelKey`, `queueStatusKey`, `dayRow(s)`, `upcomingWindows`, `pendingByBranch` |
| `frontend/lib/patients/history.js` | **new** — `historyPath`, `historyPatient`, `splitHistory`, `isEmptyHistory` |
| `frontend/components/PatientHistoryPanel.js` | **new** — one panel, used by both screens |
| `frontend/pages/dashboard.js` | the six `{ label, value }` tiles are unchanged in shape and are now **buttons**; a bucket tile opens the day list for the same branch/date, the *Waiting* tile opens `/queue`; a new day table, an upcoming panel and a patient history panel |
| `frontend/pages/patients.js` | a patient name opens the same history panel |
| `frontend/lib/i18n.js` | 11 new keys in **both** languages (`stScheduled`, `dayList`, `upcomingAppts`, `nextDays`, `pendingByBranch`, `noPending`, `patientHistory`, `previousVisits`, `upcomingVisits`, `noAppointments`, `historyTruncated`) |
| `frontend/next.config.js` | the `/api/v1/worklist` rewrite (see D-W1) |

Two constraints were respected deliberately:

* the tile entries keep the exact `{ label: t('…'), value: today.<field> || 0 }`
  shape the existing `dashboard-tiles.test.mjs` parses, so DR-SCOPE-02's *Waiting
  reads `queue.waiting`* guarantee is untouched;
* the page still computes **no** date: the facility day comes from the server
  (`today.facility_today`, `day.date`, `history.facility_today`).

---

## 4. Defects found while building — and how

| # | Defect | Consequence if shipped | Fix |
|---|---|---|---|
| **D-W1** | No Next rewrite existed for `/api/v1/worklist` | Every tile and the Patients-page history would have read **Next's own 404** through the browser origin while the API was correct — the failure mode the `next-config-rewrites` scan was written for | Caught by the existing test (`unproxied API prefixes: worklist`), not by inspection; rewrite added |
| **D-W2** | The first history implementation produced "soonest first" by reversing the whole upcoming list, while the query is ordered newest-first | The farthest booking would have appeared first — a plausible-looking list in the wrong order | Found while writing the ordering assertion; replaced with an explicit sort on `(appointment_date, appointment_time)` |
| **D-W3** | `permission_check` was imported from `common.auth` (it lives in `common.permissions`) | The appointment service would not start | Caught by the first import smoke check; corrected |

No product behaviour was changed to make a test pass, and no test was weakened.

---

## 5. What is not in this package

* **no schema change, no migration** — no table, column or index was added;
* **no write route** — `worklist.py` has three `GET`s and no `commit()`, asserted
  by `doctor-worklist.test.mjs`;
* **no queue action** — priority, reorder, reinsert, cancellation, no-show and
  completion are untouched;
* **no demo data** — nothing was seeded and the Ubuntu database was not opened;
* **no deployment** — no image was rebuilt, no service restarted.

---

## 6. Tests and verification (real results)

### 6.1 Backend — new module

`backend/tests/test_doctor_worklist.py` — **27 passed** in 2.33 s. It builds a
disposable SQLite file from the product metadata, mints real JWTs from real
`staff_users` rows and travels the production dependency chain (token → role →
capability → tenant/branch/doctor scope). It covers: the doctor's own day only;
a colleague's `doctor_id` → 404 *byte-identical* to an unknown id; a foreign
branch → 404; an unassigned doctor → 403; an assistant reads their doctor's day;
a receptionist reads the branch day with phone numbers; an org admin reads every
branch and may narrow to one; bucket narrowing without count drift; unknown
bucket → 422; malformed date → 422; **the day's counts equal
`/api/v1/dashboard/today`'s for the same day and scope**, and the `queue` block is
identical; pending-only upcoming totals with 7/30/90 windows and the horizon;
`by_branch` split for an organization-wide reader; history split on the facility
today with both orders; branch/doctor confinement of history rows; today's queue
status only on today's rows; no clinical text and no `notes` key; the two 404s
indistinguishable; `truncated` when the page is short.

### 6.2 Backend — regression, because the counting rule moved

`tests/test_doctor_schedule_and_queue_scope.py` + `tests/test_doctor_scope_isolation.py`
— **63 passed** in 3.60 s. These are DR-SCOPE-01/02's own suites; they pass
unchanged against the refactored `dashboard.py`.

### 6.3 Frontend

`frontend/tests/doctor-worklist.test.mjs` — **27 passed**. Full suite
(`npm test`) — **797 tests, 795 passed, 0 failed, 2 skipped** (both skips are
pre-existing). `npm run build` — **exit 0**, 14/14 static pages generated,
`/dashboard` 7.18 kB, `/patients` 14.8 kB.

### 6.4 Not executed — and reported as such

`tests/test_operational_reports.py`, `tests/test_report_export.py` and
`tests/test_report_export_api.py` were attempted and **refused by the A-3
fail-safe harness**: they target `postgresql://amsdp@127.0.0.1:5433/amsdp` and
require `AMSDP_TEST_MODE=destructive`. The mode was not set and the target was not
touched. They are **unexecuted**, not passing (`.clinerules` §13.5).

---

## 7. What this record does not claim

* **Not VERIFIED.** No live API call and no browser run were performed against a
  deployed service. The strongest evidence here is a disposable-database suite, a
  node source-contract suite and a production build.
* **Not deployed.** The Ubuntu host remains at `f97c1d3`; nothing in this package
  is on it, and no image was rebuilt.
* **Not ACCEPTED.** P10 (the Product Owner's own browser walk-through) is
  outstanding; **DV-6**, **D-8**, **O-MP33-6** and DR-SCOPE-02's §9.1 question (a
  foreign-branch queue read answering `200` with an empty board rather than a
  404) are unchanged by this work.
* **A limitation surfaced, not fixed:** a doctor who serves two branches still
  reads **one branch per token**. `by_branch` therefore answers the multi-branch
  question for an organization-wide reader, while a doctor-scoped token is
  confined to the branch it carries. Whether a multi-branch doctor's own token
  should cover both branches is a scope change and belongs to DR-WORK-03.

---

## 8. The rest of the programme — what is left and what blocks it

| Package | Finding from this inspection | Blocker |
|---|---|---|
| **DR-WORK-02** — queue ticket actions | `priority` (`POST /queue/{id}/priority`), `reorder` (`POST /queue/reorder`) and `reinsert` already exist. **Hold**, **internal operational notes** and **queue-level transfer** do not. Appointment transfer exists at `POST /appointments/{id}/transfer` and is a different operation | Product Owner decisions: is *hold* a status or a flag on `skipped`; who may read an internal note; does a transfer notify the patient or only the desk. A new status or note table is a schema change and needs separate migration approval |
| **DR-WORK-03** — multi-branch scheduling | The model already stores per-branch schedules and sessions; availability and capacity per session exist | The token carries **one** branch. A decision is needed on whether a multi-branch doctor's token carries all their branches or the UI offers a branch picker backed by their assignments. Travel-time and cross-branch conflict rules have no model today |
| **DR-WORK-04** — schedule-change requests | Nothing exists: no request, no approval, no impact analysis | A new persisted entity plus an approval workflow — schema change, migration approval, and a PO decision on what happens to already-booked appointments (never silently cancelled or moved) |
| **DR-WORK-05** — doctor analytics | `GET /dashboard/period` is already doctor-scoped (totals, completion/no-show/cancel rates, average wait from queue timestamps) | Nothing blocking a later package; average consultation duration needs a reliable end timestamp |
| **DR-WORK-06** — synthetic demo data | Schedules, sessions, capacity and the seed exist; no generator for 4–10 appointments per doctor per day | **Explicit approval of a written plan** is required before any seed runs. Nothing was proposed or executed here |

Carried obligations, unchanged and not obscured by this work: **P10**, **DV-6**,
**D-8**, **O-MP33-6**, and DR-SCOPE-02 §9.1 (the `200`-with-empty-board
foreign-branch queue read).

---

## 9. Governance and skill compliance (`.clinerules` §6)

**Documents read before acting.** `docs/governance/AMSDP_Docs_Index_V1.0.md`
(navigation), `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`
(work-package shape, §6 WP-D/WP-F), `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
(§69–§73 and the carried open items), the DR-SCOPE-01 and DR-SCOPE-02 deployment
records, and the code itself (`appointment/dashboard.py`, `appointment/appt_filters.py`,
`appointment/main.py`, `patient/main.py`, `queuing/main.py`, `common/queue_view.py`,
`common/models.py`, `frontend/pages/{dashboard,patients,appointments}.js`,
`frontend/lib/dashboard.js`, `frontend/tests/*`).

**Skills:** none installed (verified: no `.clinerules/skills/`, `.claude/skills/` or
repo `skills/`). Governance documents were used instead, as §5 requires, and no
skill was claimed.

**Non-negotiables applied:** tenant key `organization_id` only; scope derived from
the token, never the request body; cross-tenant/cross-branch failures are
non-disclosing **404**; denials are audited by the services' existing
`install_denial_audit`; no secret logged or quoted; no schema change and therefore
no migration; no claim of VERIFIED or ACCEPTED.

**Evidence standard (§7):** IMPLEMENTED (code reachable, routes present in the
service's OpenAPI), TESTED (named suites pass in this tree, with counts), not
VERIFIED (no independent live artefact), not ACCEPTED (no owner sign-off).

---

## 10. Document control

* **Location:** `docs/implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md`
  (§11: `implementation/`, filename `AMSDP_<Topic>_<Version>.md`).
* **No migration**, no rename, no deletion; no existing document was overwritten.
* **Indexed:** `docs/governance/AMSDP_Docs_Index_V1.0.md` (`implementation/` row and
  a revision entry).
* **Register:** `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §74.
