# AMSDP — O-P3A6-23: Appointment Duplicates, Calendar Week View, Voice-Pack Default and the Appointment→Consultation Workflow

> **Work package:** **O-P3A6-23** (see §1 — the commissioned label `O-P3A6-19` was **already assigned**).
> **Date:** 2026-12-09 · **Branch:** `hackathon-mvp`.
> **Grade:** **IMPLEMENTED · TESTED (frontend) · NOT VERIFIED live · NOT ACCEPTED.**
> **Workstream C is BLOCKED** on a Product Owner decision plus a data change (§5) — it is not
> implemented, and this report does not pretend otherwise.
> **Written to:** `docs/implementation/` per `.clinerules` §11. No document was migrated, so no
> manifest entry applies. Nothing was deployed, no migration was run, no database was written.

---

## 1. Task, authority and the label collision (D-1)

Four workstreams were commissioned:

| # | Workstream | Outcome |
|---|---|---|
| **A** | Prevent unintended duplicate appointments for the same doctor/branch/date/time slot | **Partly code, partly a Product Owner decision.** The server already prevents over-capacity duplicates; a real client-side counting defect was found and fixed. One residual duplicate case needs the owner (§2.1 A-9, §7 O-1) |
| **B** | Fix the calendar Week view's date range and its default time positioning | **Done** — both defects were real and are fixed |
| **C** | Make the PO-approved voice pack the resolver default | **BLOCKED.** The act required is a data/configuration change needing explicit approval (§5) |
| **D** | Author an appointment→consultation Mermaid workflow document | **Done** — `docs/architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md` |

**D-1 — the label collision.** The work was commissioned under `O-P3A6-19`. That identifier is
**already assigned** to the unapplied public-CSS radio/checkbox fix
(`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md:8523` — the queue-settings defect
investigation, where the fix was proposed and deliberately **not applied** because the stylesheet is
the owner's uncommitted work). `O-P3A6-1…O-P3A6-22` are all in use, so this package is published as
**`O-P3A6-23`**. The collision is disclosed rather than smoothed over — the treatment §118 gave its
own collision. **O-1a** asks the owner to ratify the new label.

**Constraints carried in, and honoured:** write code only — no deploy, no rebuild, no migration, no
seed, no database write; tests run are the frontend suite only (no backend suite was executed,
because a database-backed run needs the three-key guard against `amsdp_test`, and **nothing in this
package changed a backend file**); no voice-pack lifecycle or upload action; no live configuration
change; no Product Owner acceptance claimed.

---

## 2. Investigation matrix — what was found, and how it was established

### 2.1 Workstream A: is there a duplicate-appointment defect at all?

The first finding reframes the workstream: **the capacity rule is already implemented, tested and
enforced in two independent layers**, and "one appointment per doctor/branch/slot" (Option A) is
**not** the rule the project has chosen.

| # | Observation | Evidence | Verdict |
|---|---|---|---|
| A-1 | Capacity is charged to the slot **window**, not to the minute typed | `backend/appointment/main.py::_guard_slot` counts `start_time >= slot.start AND start_time < slot.end` | Established |
| A-2 | A second layer enforces it in the database | `common/capacity.py::claim_seat` → `slot_allocations` `UNIQUE (doctor, date, slot_key, seat_number)`; owner decision **Q2** | Established |
| A-3 | Count-then-insert is serialised per doctor | `_lock_doctor` — `SELECT … FOR UPDATE` on the doctor row (F-01) | Established |
| A-4 | Option A (one appointment per slot) was considered and **rejected** | `docs/architecture/AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` §3.2: "capacity-N slots stay legal, a duplicate seat number does not" | **Not the rule** |
| A-5 | Exceeding capacity is a bounded, audited exception, disabled by default | `appointment/overbooking.py` (BR §22, MP-13), `DEFAULT_OVERBOOKING_ENABLED = False`, `appointment.overbooked` audit | Established |
| A-6 | A **capacity-1** slot cannot be double-booked — the second attempt is `422 slot_full` | `_guard_slot` refusal, asserted by `appointment/tests/test_capacity_integrity.py` | Established |
| A-7 | **The booking dialog counted a booking against the minute, not the window** | `frontend/lib/calendar/grid.js::slotOf` returns the appointment's own `HH:MM`; `pages/appointments.js::slotsForBooking` counted `dayRows` by that key while the slot buttons are keyed by window start | **Defect — fixed** |
| A-8 | Consequence of A-7: a 09:07 booking was invisible to the 09:00 button, so a full slot was offered as free — and on a capacity-N slot the operator could book a window more times than they believed it held | Same code as A-7. The demo seed does contain a capacity-2 window (`seed_demo.py`, doctor `demo-dr-006`, 19:00–23:00, `max_patients: 2`) | **Defect — fixed** |
| A-9 | The same patient may hold **two seats in one capacity-N window** | No patient-level guard exists in `create_appointment`, and the existing capacity tests book the same patient into one slot deliberately (`test_capacity_integrity.py::_book(patient=PAT)`) | **Open — Product Owner decision (§7 O-1)** |

**What is not claimed.** This package added no capacity rule, changed no part of `_guard_slot`, added
no constraint and touched **no backend file**. Changing capacity semantics would reverse owner
decision Q2 and contradict the tests that encode it — exactly the "invent the rule yourself" failure
the workstream forbids.

### 2.2 Workstream B: the Week view

| # | Observation | Evidence | Verdict |
|---|---|---|---|
| B-1 | The grid opened at whatever row was **earliest**, not at the clinic's day. Demo data contains a 02:45 booking, so the calendar opened in the small hours | `frontend/components/AppointmentCalendar.js` had no scroll positioning at all; `S.wrap` is `overflow:auto; maxHeight:68vh` and `scrollTop` was never set | **Defect — fixed** |
| B-2 | The display week started on **Saturday** (`WEEK_START = 6`) while the same grid paints **Friday and Saturday** as the closed weekend | `grid.js:WEEK_START` vs `AppointmentCalendar.js:WEEKEND_DAYS = [5, 6]` | **Contradiction — fixed** |
| B-3 | Consequence of B-2: a closed day sat in the first column, and the two weekend days were **always split across two different weeks** — Friday ended one week, Saturday began the next | `weekDates` / `rangeFor` arithmetic | **Defect — fixed** |
| B-4 | The backend honours the week's `date_from`/`date_to` correctly (bounded, inclusive, ≤ 400 days) | `appointment/main.py::_calendar_window`, `list_appointments` | **No defect** |
| B-5 | `day_of_week` is 0 = Monday on both sides (`pythonWeekday` mirrors Python's `weekday()`), so schedules are not shifted by a day | `common/slots.py::templates_for_day`; `scheduling/main.py` validator "0 = Monday" | **No defect** |

### 2.3 Workstream C: the resolver default

| # | Observation | Evidence | Verdict |
|---|---|---|---|
| C-1 | Resolution precedence is organisation → platform → **nothing** (`no_voice_pack`), deliberately never guessing | `organization/voice_pack_policy.py::resolve_config` docstring and body | Established |
| C-2 | The "platform default" is a single row read by `_platform_view` | `organization/announcement_config.py::_platform_view` → `AnnouncementPlatformConfig` at `PLATFORM_ROW_ID`; absent ⇒ `{"voice_packs": {}}`, `inherited: True` | Established |
| C-3 | No pack is seeded by the schema | `alembic/versions/c4d8e2a91f60_add_voice_packs_and_platform_config.py` creates tables only; `seed_demo.py` seeds no pack | Established |
| C-4 | "Make the approved pack the default" is therefore a **business-data change to the platform configuration row**, not a code change | `.clinerules` §15.3 (*live/demo business records*, *credentials and environment*); the commissioned constraint "no live config changes" | **BLOCKED (§5)** |
| C-5 | A resolver-side "pick the newest published pack automatically" would contradict C-1's documented rule | `resolve_config` step 3: "nothing — `no_voice_pack` — never a different language, never a different persona" | **Not proposed** |

---

## 3. What changed — file by file

Five files changed (three frontend source, two test), plus one new document. **No backend, schema,
migration, configuration or dependency change.**

### 3.1 `frontend/lib/calendar/grid.js` (+136 / −11)

* **`WEEK_START` 6 → 0** (Sunday), with the contradiction recorded in the comment (B-2/B-3).
* **`slotWindowOf(schedules, iso, time)`** *(new)* — the read-side twin of
  `common/slots.py::slot_for`: returns the published window containing a time. `capacityFor` now
  delegates to it, so capacity has one definition rather than two.
* **`slotKeyOf(appt, slots)`** *(new)* — the `HH:MM` an appointment is **charged to**: the window
  start when a window contains it, else the appointment's own time (outside-session rows and days
  with no published hours keep their old behaviour).
* **`bucketAppointments(appointments, { schedules })`** — now window-aware when schedules are
  supplied; called without them it behaves exactly as before, so no existing caller changes meaning.
* **`gridTimes`** — an appointment whose minute falls **inside** a published window no longer adds a
  row of its own (that produced a blank, apparently bookable cell beside the window it had already
  consumed). Genuinely off-grid times (`02:45`, `21:37`) still get their row.
* **`focusTime({ times, dates, schedules, today, now })`** *(new)* — the row the grid should open on:
  now → first published hour → `DEFAULT_OPEN` → first row. It only ever returns a value present in
  `times`.

### 3.2 `frontend/components/AppointmentCalendar.js` (+30 / −3)

* Buckets with `bucketAppointments(appointments, { schedules })` (A-7).
* `wrapRef` + one effect keyed on `dates.join(',')|times.join(',')` that scrolls to `focusTime`'s
  row. Keyed on the range, not on every render, so it does not fight a receptionist who has
  scrolled elsewhere.
* Each gutter cell carries `data-time`, which is both the scroll target and the row's identity for
  tests.

### 3.3 `frontend/pages/appointments.js` (+29 / −7)

* `slotsForBooking` counts `dayRows` by `slotKeyOf(a, slots)` — the window — instead of `slotOf(a)`
  (A-7). The dialog's "free/full" answer and `_guard_slot` now count the same rows.
* `preferredDoctor` (the "all doctors" timetable's pick-a-doctor-with-room rule) uses the same
  window arithmetic per doctor, so a 09:07 booking is charged to 09:00 there too.
* `slotOf` is no longer imported (nothing in the page uses it).

### 3.4 Tests

* `frontend/tests/calendar-grid.test.mjs` — the week-start test rewritten for Sunday (and asserting
  the two weekend days now sit inside one week), the range expectations updated, **four new tests**:
  window resolution + charge key, window-aware bucketing with `cellState` agreeing, no duplicate row
  for a covered minute, and `focusTime`'s four-step priority.
* `frontend/tests/calendar-render.test.mjs` — `rowsOf` reads `data-time` instead of scraping
  `font-variant-numeric` out of an inline style.
* `frontend/tests/appointments-calendar-integration.test.mjs` — the page's required model imports
  now list `slotKeyOf` instead of `slotOf`.

---

## 4. Evidence — actually executed in this session

| Check | Command | Result |
|---|---|---|
| Calendar model tests | `node --test tests/calendar-grid.test.mjs` | **22 tests · 22 pass · 0 fail** (408 ms) |
| Render + integration + booking + branch modules | `node --test tests/calendar-render.test.mjs tests/appointments-calendar-integration.test.mjs tests/appointment-booking-feedback.test.mjs tests/appointment-branch-scope.test.mjs` | **39 tests · 39 pass · 0 fail** |
| Whole frontend suite | `cd frontend && npm test` (log `var/uiprobe/fe-suite.log`) | **1033 tests · 1031 pass · 0 fail · 2 skipped** (5 375 ms), **exit 0** |
| Production build | `cd frontend && npm run build` (log `var/uiprobe/fe-build.log`) | **`✓ Compiled`**, full route table, **exit 0** |
| Backend suite | **not run** | **UNRUN, not passing** — no backend file changed; a database-backed run needs the three-key guard against `amsdp_test` (§13), and this package had nothing to verify there |

**Baseline reconciliation.** Register §118 recorded the frontend suite at **1029 / 1027 / 0 / 2**;
this run is **1033 / 1031 / 0 / 2** — a delta of **+4 tests**, which is exactly the four new grid
tests (§3.4). **One caveat, stated because it affects what the total proves:** the suite runs against
the whole working tree, which also carries the owner's in-flight public-site work and its own
`frontend/tests/public-site.test.mjs` (untracked). The total therefore describes the tree, not this
package alone — the package-specific figure is the **22** in `calendar-grid.test.mjs` and the **39**
across the four calendar/booking modules. No pre-existing red was inherited and none was introduced.

**What is NOT VERIFIED.** No browser was opened. The scroll offset, the rendered week band
(Sun…Sat) and the dialog's "full" badge have **not** been observed in a running application — the
`npm run build` proves the tree compiles, not that the geometry is right. A browser run is **O-2**.
The `data-time`-based scroll arithmetic depends on `getBoundingClientRect`, which `node --test`
cannot exercise; only the pure `focusTime` decision is tested.

---

## 5. Workstream C — BLOCKED: what "make the approved pack the default" actually requires

**No code was written for C, and none should be.** The reasoning, so the owner can decide in one
reading:

1. The resolver's precedence is **organisation → platform → nothing**
   (`voice_pack_policy.resolve_config`, steps 1–3). "Nothing" is a deliberate, documented terminal
   state that produces a `no_voice_pack` warning; the terminal then speaks the built-in catalogue.
   It is not a bug to be patched — it is the rule that stops the server inventing a selection.
2. The **platform default** is one row, `AnnouncementPlatformConfig` at `PLATFORM_ROW_ID`, read by
   `announcement_config._platform_view`. No pack id is seeded, in code or by migration.
3. So making an approved pack the default means **writing that row** — which is a *business-data /
   configuration change* on the live demo database. `.clinerules` §15.3 requires explicit Product
   Owner approval for every such act, every time, and the commissioned constraint for this package
   was "no live config changes". Approval for a deployment (§15) is not approval for this.
4. I also **could not have named the approved pack as fact**: reading which pack is approved and
   published means reading the Ubuntu database (§13), and no read-only check was performed in this
   session. Writing a guessed pack id into a resolver default would be inventing a claim.

**The exact act required, ready to execute once approved:**

* Set the platform configuration with the **`org.manage` + platform-administrator** route
  (`PUT` on the platform announcement-config surface, `announcement_config.py`) naming the approved
  pack **per language** — the `voice_packs` map is language-keyed and both `bn` and `en` must be
  named deliberately, since one pack cannot serve both.
* Preconditions the owner must supply: the pack **id**, its **version**, its **language**, its
  status (`published`) and `available_to_organizations`, and the approval reference. The act is
  audited (`target_id = "<pack id>@<version>"`).
* Verification that would then be possible: `GET /api/v1/orgs/{org_id}/announcement-pack` returning
  `sources: {bn: "platform"}` and an empty `warnings` list for an organisation with no override, plus
  a human listener on a queue terminal — neither of which this package claims.

**Rejected alternative, stated so it is not proposed again:** making `resolve_config` fall back to
"the newest published pack available to the organisation" would be a silent policy change, would
make the *absence* of a configuration indistinguishable from a made one, and would contradict the
docstring that governs it (C-5). If the owner wants automatic inheritance, that is a new rule with
its own decision record, not a default to be nudged.

---

## 6. Governance and Skill Compliance (`.clinerules` §6)

| Item | Detail |
|---|---|
| **Domains routed (§4)** | **Frontend UI/components** (§4 row 1) for the calendar and booking dialog; **Queue / workflow transitions** (§4 row 7) for workstream D's state machines; **Documentation** (§4 row 10) for the two new documents. No backend, database, auth or audit domain applied, because no such file changed |
| **Documents read before acting (§2 step 3, §12)** | `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation), `docs/architecture/AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` §3 (capacity/seat authority), `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §118 and the O-P3A6 rows (identifier space + house style), `docs/product/AMSDP_Business_Rules_V1.0.md` (searched for a working-week rule — **none exists**), and the source files named throughout §2 |
| **Skills (§5)** | **None installed.** No `.clinerules/skills/`, no `.claude/skills/`, no repo `skills/`. No skill was used and none is claimed; the governance documents listed above were used instead — declared here rather than dressed up as a skill |
| **§3 non-negotiables** | No secret, token or connection string quoted; no credential read; tenant/branch authority untouched; no audit row written, altered or deleted; **no schema change**, so the forward-only Alembic rule was not engaged; no capability claimed that was not verified |
| **§9 execution boundaries** | No server started, no database touched, no destructive git operation. Commands restricted to test runs, a build, and reads |
| **§13 database** | **Untouched.** No `psql`, no `docker`, no SSH. Nothing in this package needed it |
| **§15 deployment** | **Not used.** Nothing was deployed; this report claims no deployment |
| **§7 evidence standard** | IMPLEMENTED (code exists), TESTED (named suites, real numbers §4), **VERIFIED: not claimed** — no independent artefact (browser run) exists. **NOT ACCEPTED** |

---

## 7. Deviations and open items

### Deviations (disclosed, not smoothed over)

* **D-1 — the label collision.** `O-P3A6-19` was taken; this package is `O-P3A6-23`. Every code
  comment and document written here uses `O-P3A6-23`.
* **D-2 — three test files were edited, not only source files.** Two assertions encoded the
  Saturday-start week and one required `slotOf` to be imported by the page. Changing behaviour
  without changing those tests would have left the suite asserting the old rule, so the tests were
  updated with the reason recorded inline. The test **count** rose by four; no assertion was deleted
  to make a red go green.
* **D-3 — `calendar-render.test.mjs`'s row helper now reads `data-time`.** It previously scraped the
  `font-variant-numeric:tabular-nums` declaration out of an inline style; adding an attribute broke
  that scrape (three reds, immediately), which is why the helper now reads the attribute the
  component deliberately publishes.
* **D-4 — workstream C was not implemented.** See §5. Reported as blocked, not as done.
* **D-5 — no browser run, no backend run.** The frontend suite and a production build are the whole
  of the executed evidence (§4).
* **D-6 — `WEEK_START` is a behaviour change, not a bug fix in the strict sense.** It changes which
  seven days "this week" means. The evidence for it is the internal contradiction with
  `WEEKEND_DAYS = [5, 6]` (B-2/B-3) and the absence of any owner decision naming a week start
  (`docs/product/AMSDP_Business_Rules_V1.0.md` has no such rule). The owner should ratify it (**O-3**);
  reverting is a one-line change plus the two assertions in D-2.

### Open items

| # | Item | Owner decision needed? |
|---|---|---|
| **O-1** | **The same patient may hold two seats in one capacity-N window.** Currently permitted, and the existing capacity tests rely on it. Should it be refused? | **Yes** — it is a rule, and the tests encode the current answer |
| **O-1a** | Ratify `O-P3A6-23`, or renumber it | **Yes** |
| **O-2** | Browser run: open the calendar, confirm it lands on the clinic hour, page a week, confirm the band is Sun…Sat, and confirm the dialog shows a slot as full when a 09:07 booking occupies it | Verification |
| **O-3** | Ratify the Sunday week start (D-6) | **Yes** |
| **O-4** | Workstream C: supply the approved pack (id, version, language, status, approval reference) and authorise the platform-default write (§5) | **Yes** |
| **O-5** | The demo seed publishes `max_patients: 2` on a 15-minute evening window (doctor `demo-dr-006`). Legitimate under Q2, but it is what makes a "duplicate" appear in the demo. Should the seed keep it? | **Yes** |
| **O-6** | `IN_QUEUE` is reachable (`CHECKED_IN → IN_QUEUE`) but no reviewed path writes it; `check_in_appointment` leaves the appointment at `CHECKED_IN` while creating the queue entry. Who sets it, and when? | **Yes** — recorded in the new workflow document §7 |
| **O-7** | Publish and (per §15) deploy this package; no migration is required | Routine |




