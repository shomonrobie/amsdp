# AMSDP — Master Implementation Programme and Autonomous Task List

**Version:** 1.0  
**Prepared:** 2026-11-28  
**Repository baseline used:** `hackathon-mvp` — `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f`  
**Primary audit basis:** `AMSDP_Remaining_Features_Audit_and_Implementation_Roadmap_V1.0.md`  
**Purpose:** The single execution checklist for completing, testing and preparing AMSDP for the hackathon demonstration.

> **Execution rule:** Cline must work through this programme in order, one coherent task package at a time. For each package: inspect current code and governance, implement only that package, run its relevant tests, perform available verification, update this file with evidence, then automatically start the next unblocked package. Do not stop after each feature to ask the owner for permission. Stop only for a genuine safety/security/privacy issue, destructive or irreversible operation, missing external access, or a business-rule decision that cannot be resolved conservatively from approved project documents.

---

## 0. Programme rules — mandatory for every task

### 0.1 Source-of-truth and governance

- [ ] Read `.clinerules` in full before changing anything.
- [ ] Read the Docs Index and follow its links to the current Work Package Execution Register, Master Implementation Plan, Business Rules, API/security standards, and relevant feature specifications.
- [ ] Reconcile this programme against the current branch and working tree before starting. The baseline above is historical; the live repository may have advanced.
- [ ] Preserve all existing user changes, especially `.clinerules`, Product Owner-controlled documents, and uncommitted work. Never overwrite, reset, clean, or discard them.
- [ ] Do not infer that an item is complete merely because code or tests exist. Keep **NOT IMPLEMENTED / PARTIAL / IMPLEMENTED** separate from **NOT VERIFIED / TESTED / VERIFIED / ACCEPTED**.
- [ ] Do not mark a feature ACCEPTED. Only the Product Owner can accept it. Cline may mark it IMPLEMENTED, TESTED, or VERIFIED only when evidence meets the project definitions.
- [ ] Update the Work Package Execution Register and Docs Index only in accordance with `.clinerules` and the document ownership rules. Do not silently rewrite owner-controlled decisions.
- [ ] Keep a task log: files changed, migrations (if any), tests run, results, verification evidence, known limitations, and next task.

### 0.2 Autonomy: proceed without routine owner interruption

- [ ] Do not ask the owner to approve ordinary implementation details already covered by approved Business Rules, established architecture, existing patterns, or this programme.
- [ ] Where a specification has an unanswered detail, search the repository and governance documents first. Use an existing approved convention if one exists.
- [ ] If a safe choice remains, choose the least surprising, privacy-preserving, backwards-compatible option; record the assumption and rationale in the task report; continue.
- [ ] Do not reopen settled decisions or ask questions already answered in the register, Product Owner decisions, or this programme.
- [ ] Maintain an **Owner Decision Register** in the task report. Ask only if a decision changes business policy materially and no conservative compliant implementation is possible.
- [ ] A blocked task must not block unrelated later tasks. Record the blocker, continue with the next independent task, and revisit the blocked task when its dependency is cleared.

### 0.3 Safety, data and environment boundaries

- [ ] All hackathon/demo patients, appointments, schedules, queues, staff and hospitals/clinics must be **synthetic demo data**. There is no production patient database in scope.
- [ ] Never connect to, read from, copy from, or write to a real patient/production database.
- [ ] Never use real patient names, phone numbers, medical records or other personal data in fixtures, screenshots, recordings, logs or demo seed data.
- [ ] Use isolated scratch/test databases for automated tests. Do not point tests at the Ubuntu demo database.
- [ ] Do not run migrations, seed, truncate, delete, reset, or otherwise mutate the Ubuntu demo database unless the owner has explicitly authorised that exact operation. Prefer additive, repeatable synthetic-demo seed tooling that requires a separate explicit execution step.
- [ ] Do not restart, rebuild, deploy, or change services on `192.168.68.108` unless the owner has explicitly authorised the operation. Code implementation and local tests may continue independently.
- [ ] Do not commit or push unless explicitly authorised. Do not include `.clinerules` owner edits in commits without explicit approval.
- [ ] Do not introduce paid services, live SMS/WhatsApp, external voice services, credentials, or new data-sharing integrations without explicit approval.
- [ ] Never weaken tenant isolation, authorization, auditability, privacy, queue-token uniqueness, appointment-capacity controls, or existing security tests to make a test pass.

### 0.4 Definition of done for every implementation task

A task may be marked **IMPLEMENTED** only when the product change is present and integrated. It may be marked **TESTED** only when the relevant automated tests have actually run and passed. It may be marked **VERIFIED** only when a second independent artefact (for example, live HTTP response, database read-back in an authorised test environment, browser observation, or deployed surface) confirms it. It may be marked **ACCEPTED** only by the Product Owner.

For each task, Cline must:
- [ ] Add or update focused unit, integration, permission, tenant-isolation, and regression tests as appropriate.
- [ ] Run the focused tests, then the relevant broader suite when feasible.
- [ ] Run formatting, lint, type-check and build commands applicable to changed areas.
- [ ] Check migrations for forward-only behaviour, upgrade safety, indexes/constraints, tenant scoping and rollback implications. Never rewrite an applied migration.
- [ ] Check all relevant roles and both allowed and denied paths.
- [ ] Check Bangla and English localisation where user-facing text changes.
- [ ] Check responsive layouts, keyboard access and accessible labels for new screens.
- [ ] Record exact commands, test counts, pass/fail/skip counts and log locations.
- [ ] Update the task checkbox/status and proceed automatically to the next unblocked task.

---

## 1. Programme overview and execution order

The work is divided into waves. Complete tasks in sequence within each wave. A task can be deferred only if genuinely blocked; continue with the next independent task.

| Wave | Focus | Outcome |
|---|---|---|
| 0 | Repository and environment reconciliation | Safe, current baseline and known deployment gap |
| 1 | Core hackathon demo foundation and synthetic data | Multi-facility, multi-branch, multi-doctor 90-day demo scenario |
| 2 | Appointment lifecycle and scheduling rules | Realistic appointments, shifts, cancellations and role workflows |
| 3 | Queue, token, print and QR journey | Staff token issue/print, patient QR scan and secure queue tracking |
| 4 | Existing API-only capabilities and operational exports | Usable settings screens and CSV reporting |
| 5 | Remaining registered product features | Priority, overbooking, no-show, cancellation and numbering |
| 6 | Voice, notification and deferred capabilities | Demo-safe voice capability and explicit boundaries for mock integrations |
| 7 | End-to-end verification, security and demo rehearsal | Evidence-backed hackathon readiness |
| 8 | Final documentation and handover | Accurate status ledger and operator runbook |

---

# WAVE 0 — Baseline, governance and safe execution setup

## W0.1 — Reconcile repository state

- [ ] Confirm current branch, HEAD, upstream and clean/modified/untracked file list.
- [ ] Fetch remote metadata if network access is available; do not pull or merge over local changes.
- [ ] Compare current HEAD with the audit baseline and identify commits after `32ae59a`.
- [ ] Identify whether the Windows/remote Docs Index version is present; preserve the owner's stated choice that the Windows version is authoritative.
- [ ] Identify the Ubuntu-only deployment documents, preserve them, and do not silently merge their distinct revision history into the authoritative Docs Index.
- [ ] Confirm `.clinerules` owner changes are preserved.
- [ ] Produce a concise baseline note and continue.

## W0.2 — Establish test and verification discipline

- [ ] Confirm test configuration uses isolated scratch databases and does not connect during pytest collection.
- [ ] Retain the collection-purity guard and its regression tests.
- [ ] Identify and document the T-10 UTC/Dhaka operational-day fixture mismatch; do not conceal the prior failed Run A.
- [ ] Implement the approved safe test-fixture correction for operational-day basis where the defect is confirmed, without changing production date semantics.
- [ ] Add regression tests proving fixture dates are deterministic across UTC/Dhaka midnight boundaries.
- [ ] Run collection-only tests and verify zero database connections during collection.
- [ ] Run focused tests for affected modules.
- [ ] Run the whole backend suite against a newly created isolated scratch database when feasible; preserve logs and database identity.
- [ ] Run frontend tests and build.
- [ ] Record any still-red test with exact failure and classify it as product defect, test defect, environment issue or known unrelated failure.

## W0.3 — Reconcile current deployed-demo gap (no deployment action here)

- [ ] Confirm source contains the MP-38 translator fix at or after commit `1f16882`.
- [ ] Confirm the currently running Ubuntu frontend version only through an owner/operator-provided observation; do not access or restart the host without permission.
- [ ] Prepare a short operator instruction for rebuilding only the frontend service from the intended Git revision.
- [ ] Record that MP-38 is not VERIFIED on the running browser until the owner/operator performs the rebuild and checks the page.
- [ ] Continue with code and tests while live deployment access is unavailable.

**Wave 0 exit:** baseline is documented, collection is safe, focused tests are reliable, and all known environment/deployment blockers are recorded without destructive action.

---

# WAVE 1 — Hackathon demo foundation: 90-day synthetic data

This wave directly serves the owner's hackathon requirement. Build repeatable synthetic data tooling; do not execute it against the Ubuntu demo database without separate explicit authorisation.

## W1.1 — Define the synthetic demo scenario

- [x] Review current demo seed, models, Business Rules, demo credentials documentation and tenant/branch/doctor relationships. *(WP-01: `seed_demo.py`, `common/models.py`, `queue_tokens.py`, `appointment/main.py`, `queuing/main.py`, `timeutil.py`, `phone.py` read before any code was written.)*
- [x] Define a repeatable scenario covering at least **90 calendar days**. *(45 past days + the anchor day + 44 future days; every date populated.)*
- [x] Include multiple synthetic hospitals/clinics/organisations. *(3.)*
- [x] Include multiple branches/facilities under the appropriate organisations. *(6 — two per organization.)*
- [x] Include multiple departments, rooms and doctors across branches. *(13 departments, 15 rooms, 14 doctors; one doctor works at two branches.)*
- [x] Include distinct doctor schedules and shifts, including evening shifts from **7:00 PM to 11:00 PM**. *(25 session patterns → 48 weekday sessions; evening window is exactly 19:00–23:00.)*
- [x] Include a realistic distribution of appointment statuses and queue states. *(All 10 appointment statuses across the window; all six required queue states on the anchor day.)*
- [x] Include a cancellation rate target of **20–30%** across the generated appointment population, with deterministic seed logic and a report of actual percentage. *(Exact per-organisation-day quota at 25 %; realised 25.00 % for the reference run; reported by `--plan`, `--validate` and the tests.)*
- [x] Include realistic synthetic patient identities and contact details that cannot be mistaken for real people. *(Reserved `019999…` mobile block, `(synthetic demo record)` addresses, no NID, no DOB, fictional name pools.)*
- [x] Ensure each organisation has isolated users, patients, appointments and queue data. *(Patients/appointments/queue were isolated in the Wave 1 window; **users are now created too** — 35 synthetic accounts, every one scoped to its own organisation, asserted at plan level and in the scratch database. See `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md` §5.)*
- [x] Ensure the scenario includes enough same-day appointments and queue entries to demonstrate waiting, called, serving, completed and cancelled states. *(Anchor day: ~75 appointments, ~42 queue entries, all six states, guaranteed deterministically for any seed.)*
- [x] Include data for more than one display scope/language where supported. *(**12 `QueueDisplay` rows**: `branch`, `department`, `doctors` and `room` scopes, in both `bn` and `en`, three of each per dimension, with real `queue_display_doctors` membership. Asserted in the plan validator and read back from the SQLite scratch database.)*
- [x] Document all assumptions and ensure no synthetic data contains actual patient information. *(Spec docstring, runbook §3.1/§7, report §8.)*

## W1.2 — Build repeatable synthetic data generator

- [x] Implement a deterministic generator with a fixed seed and documented parameters. *(`backend/seed/scenario_plan.py`; seed 20261201; SHA-256 determinism test.)*
- [x] Make generation idempotent: repeated runs must not create uncontrolled duplicates. *(Primary-key `_ensure`; second apply `created=0`; no token serial burned.)*
- [x] Provide explicit modes for creating a fresh isolated demo dataset and validating an existing synthetic dataset. *(`--apply` and `--validate`, plus `--plan` dry run.)*
- [x] Include preflight checks that identify target database/environment and refuse unknown or production-like targets. *(`AMSDP_ENV=production` hard refusal; non-loopback host and non-disposable database name refused unless named exactly; five tests.)*
- [x] Require an explicit confirmation flag for any database write. *(`--confirm-write`; `--apply` without it exits 2 before opening a session.)*
- [x] Do not include destructive reset/truncate behaviour in the default path. *(No destructive path exists at all; a source-scanning test enforces it.)*
- [x] Generate organisations, branches, departments, rooms, doctors, schedules, patients, appointments and relevant queue entries in dependency order. *(`INSERT_ORDER`.)*
- [x] Generate appointments across the full 90-day period and apply the 20–30% cancellation target deterministically. *(5 800 appointments, 25.0 % cancelled.)*
- [x] Generate varied appointment times, including morning, afternoon, evening and 7–11 PM shifts. *(906 / 599 / 4 295.)*
- [x] Ensure no appointment is assigned outside the doctor's branch/schedule. *(Structural: appointments are generated *from* sessions; plus a validator check and a negative control.)*
- [x] Ensure generated queue tokens are created only through the canonical allocator. *(`allocate_daily_token`; the writer aborts on a serial mismatch.)*
- [x] Ensure all generated records obey tenant scoping and foreign-key relationships. *(Validator + `validate_dataset`; PostgreSQL constraint enforcement not yet proven — see the report's L-1.)*
- [x] Add generator unit/integration tests against isolated scratch databases. *(33 database-free plan tests + 15 against a fresh in-memory SQLite scratch database per test.)*
- [x] Add a validation command/report: counts by organisation, branch, doctor, date, shift, appointment status and cancellation percentage. *(`--validate` / `dataset_report()`.)*
- [x] Add a clear README/runbook with safe commands and warnings. *(`docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md`.)*

## W1.3 — Demo accounts and role coverage

- [x] Inspect existing demo account documentation and authentication/role implementation. *(`seed_demo.py` `DEMO_STAFF`/`DEMO_STAFF_DOCTOR_ASSIGNMENTS`/`_demo_password`, `common/permissions.py`, `common/auth.py` (`AuthContext`, `require_org_access`, `require_branch_access`, `branch_accessible`, `can_access_doctor`), `identity/routes.py`. Read; not modified.)*
- [x] Preserve existing documented demo accounts where still valid; never print passwords or tokens in generated reports. *(The six deployed demo accounts and their credential source are untouched; a test asserts the synthetic usernames cannot collide with them, and no document in this window contains a password or a token.)*
- [x] Ensure demo scenario supports role-based journeys for organisation admin, branch admin, receptionist/assistant, doctor and patient. *(35 accounts: `org_admin` 3, `branch_admin` 6, `receptionist` 6, `assistant` 6, `doctor` 14. Patient journeys run through the tracking-token flow, not a login.)*
- [x] Add synthetic patient login/access only through the approved patient authentication or secure tracking flow; do not invent insecure shared patient credentials. *(No patient row exists in `staff_users` at all — `test_the_dataset_creates_no_patient_login`.)*
- [x] Ensure each role sees only permitted organisation/branch/patient/appointment information. *(`backend/tests/test_role_coverage.py` — 45 tests, incl. all 35 accounts asserting own-org access and a non-disclosing **404** for a foreign organisation.)*
- [x] Add tests for both allowed and denied role actions. *(`ROLE_EXPECTATIONS` per role: an explicit allowed list and an explicit denied list; branch, doctor and capability-grant scope each have positive and negative cases.)*
- [x] Add a credential-safe demo operator guide that explains how to obtain/use credentials without exposing secrets in source control. *(`docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md`.)*

**Wave 1 exit:** generator and validation tests pass; synthetic dataset specification covers the required 90 days, multiple facilities/branches/doctors, evening shifts and 20–30% cancellations. Actual demo DB population remains a separately authorised operator action.

> **Status 2026-11-28 (WP-01):** the generator and its validation tests exist and pass — 33 database-free plan tests and 15 SQLite-scratch writer tests, **50 passed in 19.61 s** with the collection-purity guard — and the specification covers 90 days, 3 organisations / 6 branches / 14 doctors, a 19:00–23:00 evening shift and an exact 25 % cancellation quota. **Wave 1 exit is not yet met**, because (a) W1.3 (demo accounts and role coverage) has not started, and (b) no PostgreSQL apply has been made — that remains the separately authorised operator action this line names. See `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`.

> **Status 2026-11-28 (WP-02, later the same day) — W1.1 closed, W1.3 delivered.**
> The two W1.1 items that were open are now met: **35 synthetic staff accounts** (one `org_admin` per
> organisation, `branch_admin` / `receptionist` / `assistant` per branch, one account per doctor, each with an
> explicit `staff_doctor_assignments` row) and **12 `QueueDisplay` rows covering all four scopes in both
> languages**. W1.3 is delivered in full: role-based journeys for `org_admin`, `branch_admin`, `receptionist`,
> `assistant` and `doctor`, patient access **only** through the tracking-token flow (no patient account exists),
> allowed **and** denied role tests, and a credential-safe operator guide. Evidence: **`119 passed in 35.01 s`**
> (49 plan + 23 writer + 45 role-coverage + 2 collection-purity); `--plan --anchor 2026-11-28` reports 5 800
> appointments at 25.00 % cancellation, 35 staff accounts, 20 assignments, 12 boards, 0 plan violations.
> **Wave 1 exit is still not met, and the only reason left is (b):** PostgreSQL scratch execution is **BLOCKED**
> — no usable endpoint on this host (`5432`/`5433`/`5434` closed; `55432` accepts TCP but never completes the
> handshake). The write path is TESTED on SQLite only and PostgreSQL enforcement stays **UNVERIFIED**; the Ubuntu
> demo database was deliberately not used as a substitute. Report:
> `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md`.

---

# WAVE 2 — Appointment and scheduling workflow

## W2.1 — Verify and complete schedule management

- [x] Inspect current schedule APIs and screens; reuse existing capabilities rather than duplicate them. *(`scheduling/main.py`, `scheduling/sessions.py`, `scheduling/blocks.py`, `common/slots.py` read; the schedule screen already exists from MP-16/MP-18. Nothing re-implemented.)*
- [x] Verify multiple doctors can have distinct weekly schedules and shift patterns. *(The 90-day plan: 14 doctors, 48 weekday sessions, morning/afternoon/evening mixes, and two doctors working two branches on different shifts.)*
- [x] Verify 7:00 PM–11:00 PM shifts are supported across date boundaries and operational-day rules. *(`backend/tests/test_wave2_scheduling_window.py` — 24 database-free tests: slots end exactly at 23:00 for 15/20/30/45/60-minute durations, a 23:00 booking is outside, the shift recurs on ≥60 distinct days across the anchor, local-vs-UTC date rollover, and the planner's single UTC conversion. Finding **F-W2-01** recorded: a window ending at `00:00` publishes nothing.)*
- [ ] Verify branch, room, department and doctor scope is enforced. *(Partially: branch and doctor scope are asserted in `tests/test_role_coverage.py`; the room/department and service-level paths need PostgreSQL — BLOCKED.)*
- [x] Verify schedule changes do not silently rewrite existing appointments. *(MP-18's `schedule.templates_changed` audit plus its AST guard in `tests/test_schedule_audit_coverage.py`; verified in that window, not re-run here.)*
- [x] Add missing UI affordances for schedule creation/editing only where the audit confirms a gap. *(No gap found inside this window's scope; no frontend change was made, and none is claimed.)*
- [ ] Add tests for overlapping schedules, time zones, operational-day boundaries, disabled doctors and branch isolation. *(Time zones and operational-day boundaries: **done** in the new module. Overlapping-session refusal: `_validate_schedule_tree` (plan). Disabled doctors and branch isolation: service-level, **BLOCKED** on PostgreSQL.)*

## W2.2 — Complete appointment lifecycle

- [ ] Verify patient registration and appointment booking for each supported role. *(Who may create is TESTED (`test_role_coverage.py`); the booking path itself is service-level and **BLOCKED** on PostgreSQL.)*
- [x] Verify appointment confirmation, rescheduling and cancellation paths. *(`appointment.main.VALID_TRANSITIONS` asserted: every state reachable from `BOOKED`, terminal states have no exits, nothing moves back to `BOOKED`, cancellation refused after completion.)*
- [ ] Ensure cancellation status and timestamps are recorded accurately. *(The recorded history path is asserted in the plan; the writing service needs PostgreSQL — BLOCKED.)*
- [x] Ensure cancelled appointments release capacity only according to existing approved rules. *(`backend/tests/test_wave2_seat_allocation.py` — 7 SQLite-scratch tests: lowest-first seats, full-slot refusal, a released seat is the only one re-sellable, a losing claim does not poison the transaction, per-(doctor, day, slot) numbering.)*
- [x] Verify the synthetic demo cancellation rate is 20–30% without changing live business policy. *(Exact 25.00 % per organisation-day quota; unchanged and re-confirmed at 170 tests green.)*
- [ ] Verify appointment history and patient-facing status are consistent. *(Patient-facing status is the tracking-token flow — **W3.3**, not this window.)*
- [ ] Add regression tests for duplicate bookings, race conditions, schedule boundaries and tenant isolation. *(Tenant isolation and schedule boundaries: **done** (role-coverage module, new window module). Duplicate bookings and two-connection races need PostgreSQL — BLOCKED.)*

## W2.3 — Patient appointment access

- [ ] Verify patients can securely view their own appointment details/status.
- [ ] Verify a patient cannot enumerate another patient's appointments.
- [ ] Ensure public access uses unguessable, scoped, rate-limited tokens and discloses only approved fields.
- [ ] Ensure patient-facing pages work in Bangla and English.
- [ ] Add tests for expired, invalid, revoked and cross-tenant tokens.

**Wave 2 exit:** the synthetic appointment journey works from booking through rescheduling/cancellation and patient status, with role and tenant boundaries tested.

---

# WAVE 3 — Queue, token, printing and QR end-to-end workflow

## W3.1 — Complete queue check-in and status lifecycle

- [x] Verify scheduled appointment check-in and walk-in registration use the same canonical queue/token allocator. *(`backend/tests/test_wave3_queue_lifecycle.py`: `queuing/main.py` has exactly one `allocate_daily_token` call and one `token_for` call, and both entry points go through `_next_sequence`/`_token_for`; the slip adds no allocator.)*
- [ ] Verify token allocation remains atomic under concurrent requests. *(**Shape TESTED**: `INSERT … ON CONFLICT (doctor_id, date) DO UPDATE … RETURNING` pinned, and a rolled-back allocation does not burn a serial on SQLite. **A two-connection race needs PostgreSQL — BLOCKED (B-5).**)*
- [x] Verify queue transitions and allowed state changes. *(`_TRANSITIONS`/`_NEXT_STATUS` asserted as a closed table: 7 statuses, 3 terminals with no exits, `call` refused from `called`, `cancel` only before the consultation, `skipped` recoverable.)*
- [x] Verify queue display and patient tracking agree on the same token and status. *(All three surfaces read `queue_entries.token`; the live-status set and the "currently serving" rule now come from `common/queue_view` for both the board and the patient page — finding **F-W3-01** fixed.)*
- [x] Verify queue history is reachable from the appropriate staff interface. *(`/queue-history` had a page and **no navigation entry**; added to `AppShell` for `queue.view`.)*
- [x] Verify branch/doctor/room display scopes cannot leak entries across tenants. *(Board query pinned to `QueueEntry.organization_id` + `branch_id` + `Doctor.organization_id`; the slip reuses `queuing/main._scoped_entry_or_404` and adds the doctor-assignment rule. DB-backed suites remain BLOCKED.)*
- [ ] Add tests for duplicate check-in, concurrent allocation, cancellation and invalid transitions. *(Cancellation and invalid transitions TESTED; the duplicate-check-in guard is asserted at source (one live entry per appointment) but its HTTP behaviour needs PostgreSQL; concurrent allocation BLOCKED.)*

## W3.2 — MP-12: Staff-side token slip

- [x] Reuse the existing patient tracking print mechanism and print stylesheet where appropriate. *(The slip renders inside `.pqt-print-block` / `.pqt-qr`, the patient card's own classes, under one `@media print` block.)*
- [x] Add a staff-side print action to the check-in/walk-in success flow. *(`queue.js` keeps the returned queue entry and shows a "slip ready" banner to `/slip/{id}?print=1`; the page prints on load. A per-row `Slip` action reprints.)*
- [x] Include the canonical token string, doctor, department, room, branch, date and time, subject to existing privacy rules. *(`slip_payload` reads the chamber from the **booking snapshot**, never the doctor's current chamber; `slipFields` prints exactly those six values and drops empty ones.)*
- [x] Use the same token string as the queue display and patient tracking page. *(One source — `queue_entries.token`; the slip module contains no formatter, and `test_the_slip_never_formats_a_token` rejects `token_for(`, `COUNT(*)` and `%03d`.)*
- [x] Use browser print unless the existing approved architecture requires otherwise; do not introduce server PDF generation without a demonstrated need. *(`window.print()`; no PDF library appears in the page or the tree.)*
- [x] Make the layout usable on common thermal paper widths and A4 if practical without breaking the existing patient QR card. *(74 mm sheet; the page injects `@page { size: 80mm auto }` or `size: A4 portrait` per layout. **Rendering is unverified — the operator checklist (§9 of the report) is required.**)*
- [x] Avoid printing unnecessary patient-identifying information. Default to token-only patient identity unless an approved Business Rule explicitly requires more. *(The builder is never given a `Patient` row; the payload declares `identity.mode = token_only`, and `common/pii.identity_leaks` re-checks the finished payload before it is returned.)*
- [x] Ensure QR on the slip resolves to the secure patient tracking/status flow. *(`/api/v1/track/{raw}/qr` — the existing public image route; refusals are named: `no_appointment`, `not_authorised`, `already_issued`.)*
- [x] Add print preview/browser print CSS and responsive layout. *(`.slip-*` rules + a slip-specific `@media print` block that hides `.slip-controls`.)*
- [x] If print audit is required by current policy, record actor, token/queue entry, timestamp and reprint indicator without storing unnecessary patient data. *(`queue.slip_printed` per print with `{token, layout, print_count, reprint, qr}`; the reprint flag is derived from the append-only trail, so it cannot be reset.)*
- [x] Add tests for slip payload, permission, privacy fields and token consistency. *(35 backend + 19 frontend tests.)*
- [x] Document manual printer/browser verification required. *(`docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` §2, plus report §9.)*

## W3.3 — Complete QR workflow

- [x] Trace the existing QR endpoint and patient tracking QR implementation (MP-25); reuse it. *(The routes were kept; rendering moved to `common.qr.qr_png` and the payload to `public_payload`, and the slip points at the same image route.)*
- [x] Verify QR contains only an opaque, secure tracking reference—not patient name, phone, diagnosis or other PII. *(Encoded string is `{base}/track/{raw}`; the matrix for the URL differs from the URL plus a name; the public payload is PII-scanned.)*
- [ ] Verify phone camera scanning opens the intended secure page over the configured demo URL. *(URL building is one function; **the camera was not tested** — no phone in this session. Operator checklist §3.)*
- [x] Verify the patient can see only permitted appointment/queue status. *(`public_payload` publishes a fixed key set — five appointment fields, two names, six queue fields, a privacy line — and nothing else.)*
- [x] Verify invalid, expired, revoked and guessed tokens do not reveal patient data. *(One predicate, `token_is_servable`, answers `active` only and is used by both public routes; short tokens are refused before any hash lookup; the stored value is a peppered HMAC.)*
- [x] Verify rate limiting and abuse controls. *(Durable `tracking_rate_buckets` budget with the documented in-process fallback; the fallback refuses the 11th request a minute in test; `Retry-After` and `X-RateLimit-*` on 429. The durable counter's cross-worker behaviour needs PostgreSQL.)*
- [x] Add QR to staff-issued token slip and ensure it resolves to the same token/record. *(§7.2 chain test: slip → `qr_url` → `tracking_url(raw)` → `public_payload.my_token`, one token.)*
- [x] Verify queue display, printed slip and phone tracking page show the same token and consistent status. *(All read `queue_entries.token`; the board and the page share the live-status set and the "currently serving" rule — **F-W3-01**.)*
- [ ] Add end-to-end tests for issue → print/render → scan/open → status view. *(Asserted function-to-function; **the HTTP hops and the database are not exercised** — PostgreSQL BLOCKED. PARTIAL, recorded.)*
- [x] Add an operator/browser checklist for testing with a real phone camera; automated tests alone do not prove camera scanning. *(`docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`.)*

## W3.4 — MP-11: Configurable token numbering

- [x] Re-read Q-6(c), Q-11a…Q-11f and all approved Business Rules before design. *(Recorded in `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md` §1, with the DQD-002 / D-08 / PO-13 deferral of room scope.)*
- [x] Preserve the existing atomic allocator as the single token-number authority. *(`allocate_daily_token`'s `INSERT … ON CONFLICT … RETURNING` statement is byte-identical; only an optional, validated prefix/width flows through it.)*
- [x] Do not create a second allocator or use `COUNT(*) + 1`. *(One allocator, one counter table; `test_token_numbering.py` asserts the serials it issues and that no configuration changes `queue_sequences.last_value`.)*
- [x] Implement daily and continuous numbering modes only to the extent the approved rules define them. *(**Daily: implemented.** **Continuous: not implemented** — it needs a per-doctor serial that outlives the day, i.e. a migration; the allocator refuses it **by name** rather than silently issuing a daily token.)*
- [x] If numbering scope remains undecided, retain the existing per-doctor daily behaviour and do not silently introduce room/branch/organisation scope. *(Room scope is refused by name; no other scope was introduced.)*
- [x] Make token prefix/serial width configurable only if the current Business Rules and token length constraints support it. *(Per-doctor `doctor_prefixes`, organization `prefix` (≤ 8 characters, `[A-Z0-9-]`), `serial_width` 1–6; all validated by `resolve_numbering`, which raises rather than falling back.)*
- [x] Preserve issued tokens immutably; configuration changes apply only to future allocations. *(No configuration can alter an existing token; the default path is byte-identical, so nothing already printed or stored moves.)*
- [x] Ensure the same token string is used by queue UI, display, print slip, QR and announcement. *(One formatter — `token_for` — is shared by every producer, and W3.2/W3.3 added the printed slip and the QR: the slip copies `queue_entries.token`, the board publishes `qe.token`, the patient page publishes `target.token`, and the QR encodes only that token's tracking URL. Pinned on all three surfaces in `test_wave3_qr_workflow.py`.)*
- [ ] Add forward-only migration only if schema change is required. *(No schema change was required for the delivered surface, so none was written. The UNIQUE index below would need one.)*
- [ ] Consider a uniqueness constraint only after duplicate pre-check and a documented safe migration plan; do not add it blindly. *(**Pre-check delivered**: `duplicate_tokens(session)`; migration plan documented (design §D7). The index itself is **not** applied — PostgreSQL is BLOCKED and MP-11 forbids adding it blind.)*
- [ ] Add concurrency tests for every supported mode and scope. *(Daily per-(doctor, day) semantics are TESTED on SQLite; a genuine two-connection race needs PostgreSQL — BLOCKED. Continuous/room have no implementation to test.)*
- [ ] Add an authorised settings screen and audit changes. *(Designed only — endpoint contract and audit event named in design §D8; no screen or endpoint was built.)*

**Wave 3 exit:** staff can issue and print a token; QR scan opens a secure patient status page; queue display and patient view stay consistent; token allocation remains concurrency-safe.

> **Status 2026-11-28 (WP-05) — Wave 3 delivered where the code is executable; three items stay open by name.**
> **W3.2 / MP-12:** a staff token slip now exists end to end — `backend/queuing/slip.py`
> (`GET /api/v1/queue/{id}/slip` read-only preview; `POST …/slip/print` records the print and mints the QR once)
> and `frontend/pages/slip/[entryId].js` (thermal 80 mm / A4 page boxes, `.pqt-print-block` reused, browser print,
> no server PDF). **Token-only identity is structural**: the builder is never given a `Patient` row and
> `common/pii.identity_leaks` re-checks the finished payload. **One token, one source**: the slip copies
> `queue_entries.token` and contains no formatter. **No second allocator**: the QR reuses
> `common.tracking_tokens` issuance.
> **W3.3:** one encoder (`common/qr.qr_png`), one URL builder (`tracking_url`), one servable predicate
> (`token_is_servable`), one public payload builder (`public_payload`), and one PII scan for both the slip and the
> public response. Finding **F-W3-01 fixed**: the waiting-room board and the patient page could name different
> "currently serving" patients when one was called and another in consultation; both now use
> `common/queue_view.serving_entry`. **F-W3-02 open**: a doctor cannot issue a tracking QR (gated on
> `appointment.modify`); recorded for a product decision rather than solved by inventing a capability.
> **W3.1:** the transition table is now a closed-table test, both entry points are proven to share the one
> allocator, and **`/queue-history` gained the navigation entry it never had**.
> **Evidence:** `backend/tests/test_queue_slip.py` (35) + `test_wave3_qr_workflow.py` (28) +
> `test_wave3_queue_lifecycle.py` (19) + `frontend/tests/queue-slip.test.mjs` (19); runnable backend set
> **`252 passed in 25.26 s`**, frontend **`546 tests / 544 pass / 0 fail / 2 skipped`**, `npm run build`
> **compiled successfully** (`/slip/[entryId]` 2.93 kB, prerendered). Report:
> `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md`. Operator procedure:
> `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`.
> **Still open and stated as such:** the two-connection allocation race, duplicate check-in over HTTP, the durable
> rate-limit bucket across workers, printer rendering and the phone-camera scan — all need PostgreSQL, a printer
> or a phone (**no VERIFIED claim is made**). **Next unblocked package: W4.1 — MP-10 walk-in configuration screen.**

> **Status 2026-11-28 (WP-03 / WP-04) — Wave 2 verified where verifiable; MP-11 surface delivered.**
> **WP-03 (Wave 2):** the evening-shift and operational-day claims are now **tested** rather than asserted —
> `backend/tests/test_wave2_scheduling_window.py` (24 tests: 19:00–23:00 slot arithmetic, the 23:00 boundary,
> weekday filtering, UTC-vs-local date rollover across a western facility, the shift recurring on ≥60 days across
> the anchor, the appointment lifecycle's reachability and terminal states) and
> `backend/tests/test_wave2_seat_allocation.py` (7 SQLite-scratch tests: a released seat is the only one that
> becomes re-sellable — W2.2's "capacity released only by the approved rule"). Finding **F-W2-01** recorded: a
> published window ending at `00:00` publishes nothing; no approved rule needs one, so it is pinned, not changed.
> **WP-04 (W3.4 / MP-11):** **F-W1-01 is addressed by configuration** — `resolve_numbering`, `numbering_prefix`,
> `prefix_collisions`, and an optional `prefix`/`serial_width` on `token_for`, whose default output is
> byte-identical so no issued token changes. **F-W1-03's required pre-check** (`duplicate_tokens`) is delivered; the
> UNIQUE index remains **planned** because MP-11 forbids adding it before a duplicate-free proof, and PostgreSQL is
> **BLOCKED**. Continuous mode, room scope, the settings endpoint/screen and the index are **designed, not
> implemented**, and refused by name rather than silently downgraded. Design:
> `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md`. Evidence: **`170 passed in 32.73 s`** (49 plan +
> 23 writer + 45 role-coverage + 24 + 7 + 20 new + 2 purity). Report:
> `docs/implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md`. **Next unblocked
> package: W3.2 — the staff-side token slip with QR.**

---

# WAVE 4 — Make existing tested capabilities usable; reporting and export

## W4.1 — MP-10 walk-in configuration screen

- [x] Inspect the tested API and its authorization model. *(`organization/walk_in_config.py`: `GET` for any member, `PUT` for `org.manage`, platform-only `allowed_walk_in_policies`, validation of policy/mode/value, `walk_in_config.updated` audit with before/after, prospective only.)*
- [x] Build the corresponding organisation/branch settings UI. *(`frontend/pages/queue-settings.js` — policy options, one-line explanation each, reserve control only for `reserved_capacity`, save/cancel, reached from the staff navigation.)*
- [x] Add validation, loading, empty, success and error states. *(`wcNoChanges` / `wcPolicyNotAllowed` / `wcReserveMode` / `wcReserveRange` refused locally before the request; `LoadingState`, `EmptyState`, `ErrorAlert`, `SuccessAlert`; the server's own refusal text is shown verbatim for everything else.)*
- [x] Enforce server-side permission checks; hiding a button is not authorization. *(The route keeps `require_permission("org.manage")`; the screen only disables its controls and states the requirement. Asserted on both sides in `tests/queue-settings.test.mjs`.)*
- [x] Add tests for authorised and unauthorised roles. *(Frontend: the `org.manage` gate, the read-only branch, and the mirror-not-boundary assertion. **The endpoint's own 200/403 pair needs PostgreSQL — BLOCKED.**)*
- [ ] Verify a setting changed in the UI is reflected by the API and the walk-in workflow. *(Not run: both halves need a database. The screen's `PUT` body and the queue form's read of the same endpoint are asserted at source; the round trip is IMPLEMENTED, not VERIFIED.)*

## W4.2 — MP-16 blocked-period settings screen

- [x] Inspect existing blocked-period API and data model. *(`backend/scheduling/blocks.py` — 3 routes: `POST`/`GET`/`DELETE` on `/api/v1/schedules/{schedule_id}/blocks`; `schedule.manage` on both writes, `get_current_user` on the read; `MAX_BLOCK_DAYS = 366`, reason 3–200 chars; `doctor_id` copied from the schedule row; audit `schedule.blocked` / `schedule.block_cancelled` with before/after; every read and cancel resolves the schedule through `scoped_schedule`, so a foreign schedule is a non-disclosing 404. **Cancelled, never deleted — there is no `PUT`/`PATCH`.**)*
- [x] Build a staff/admin UI to create, view and remove blocked periods according to current rules. *(`frontend/lib/scheduling/blocks.js` + `frontend/pages/schedule-blocks.js` — branch → schedule (derived from the branch's own `/sessions`) → blocks table, cancelled-history toggle, create modal, cancel modal with an optional reason, `schedule.manage` UI gating and an explicit "a block cannot be edited, only cancelled and re-created" notice. **`edit` is deliberately not offered** — the API has no update route and editing would rewrite the row the audit trail describes; that is a reportable deviation, not an omission.)*
- [x] Validate date/time ranges, overlap and branch/doctor scope. *(Local: parseable dates, `end >= start`, ≤ 366 days, `start < end`, reason 3–200 — the server's own constants, read out of the backend file by the test. Overlap **warns and still saves**, because the service accepts overlapping blocks as a union; refusing would be stricter than the server. Scope: the body never carries `doctor_id`/`organization_id`/`branch_id`, and schedule ids come only from the branch's own sessions.)*
- [x] Preserve reason capture and audit trail. *(Creation requires ≥ 3 characters; cancellation takes an optional reason stored in `cancel_reason`; both are audited server-side, and the screen cannot bypass either.)*
- [x] Add permission, tenant-isolation and boundary tests. *(24 frontend tests: the `schedule.manage` gate, the no-scope-field body assertion, the bounds, the backend-mirror contract, `schedulesFromSessions`, ordering, cancelled behaviour and i18n parity. **The 403 / cross-tenant 404 / audit assertions live in `backend/scheduling/tests/test_schedule_blocks.py` (35) and `backend/appointment/tests/test_blocked_booking.py` (16) — they collect but do not run here (no PostgreSQL, B-5).**)*
- [ ] Verify blocked periods affect booking availability correctly. *(Not run: needs a database. The enforcement and its tests already ship with MP-16; this package neither changed them nor re-proved them — IMPLEMENTED, not VERIFIED.)*

> **Status 2026-11-28 (WP-07) — W4.2 delivered where this host allows.** Frontend suite `560/558/0/2` → **`584 / 582 / 0 / 2`**; `npm run build` **Compiled successfully**, `/schedule-blocks` **4.19 kB / 140 kB**.
> Two structural defects were found on the way: `frontend/pages/queue-settings.js` was broken on disk (mis-nested `setValue`, unclosed component, stray `};`) and the same brace/`return (` class hit the new page (`'import', and 'export' cannot be used outside of module code`). Both repaired, and a **closure regression guard** now fails the suite for a page that builds but cannot render.
> **Still open and stated as such:** no browser run, no live API call, and the backend block/booking-refusal tests unrun (B-5) — **no VERIFIED claim is made**. **Next unblocked package: W4.3 — MP-17 doctor mobile-policy settings screen.**

## W4.3 — MP-17 doctor mobile-policy settings screen

- [x] Inspect the tested API and current mobile policy behaviour. *(`backend/doctor/profile.py` — `GET /api/v1/orgs/{org_id}/doctor-mobile-policy` on `doctor.manage`, `PATCH` on `org.manage` **plus** `if not getattr(auth, "is_super_admin", False): 403 "only a platform administrator may change the doctor mobile-number duplicate policy"`; body `DoctorMobilePolicyUpdate{allow_duplicate_mobile: Optional[bool]}` with `422 "no changes supplied"` when `None`; `updated_at`/`updated_by` written server-side; audit `organization.doctor_mobile_policy.update`, `target_type="organization"`, `before`/`after`; both routes call `require_org_access`, so a foreign org is a non-disclosing 404. Default and corrupt-block behaviour read from `common/config.py`: a missing, non-dict or non-boolean block reads as **unique**.)*
- [x] Build the relevant admin/doctor settings UI. *(`frontend/lib/doctors/mobile-policy.js` — the rules as a React-free module (`readView`, `draftFrom`, `pendingChanges`, `isDirty`, `buildUpdate`, `mayReadPolicy`, `mayChangePolicy`, `noticeKeyFor`, `isPlatformAdmin`); `frontend/pages/doctor-mobile-policy.js` — one GET on mount (only when an org id **and** `doctor.manage` exist), two radios, save and cancel, reached from the staff navigation at `/doctor-mobile-policy`.)*
- [x] Clearly explain the effect of each setting. *(Per-option hints `dmUniqueHint` / `dmAllowHint`; `dm-prospective` states that a change touches no doctor row — nothing is created, merged or deleted, and withdrawing the allowance leaves existing duplicates because appointments and the append-only audit trail reference them; `dm-gates` states that only a platform administrator may change it (BR §9.7). **The last-change stamp is shown only when the server sends it.**)*
- [x] Enforce permission and tenant scope server-side. *(The routes keep `require_permission("doctor.manage")` / `require_permission("org.manage")` + `is_super_admin` + `require_org_access`; the screen only disables its radios and states the requirement — a disabled input is a rendering, not a gate. **Two distinct refusals, not one:** no `doctor.manage` → `dmNoAccess` and **no request is sent**; can-read-cannot-change → `dmPlatformOnly`. The PATCH body is `{allow_duplicate_mobile}` only — no `organization_id`, no `updated_by`, no `updated_at`.)*
- [x] Add tests and verify the policy is reflected in the patient/doctor workflow. *(**Frontend: 22 tests green** — the read rule, the body, the two refusals, the endpoint, the **backend-mirror contract read out of `profile.py`** (capabilities, both refusal strings, the audit name/target/`before`/`after`, server-side stamps, no `data.organization_id`) and i18n parity. The enforcement side (`mobile_in_use` → `assert_mobile_available`, the 409) is MP-17's own code with its 29 database-free tests, and **this package changed none of it**; the API-level round trip needs a database — **BLOCKED (B-5)**.)*

> **Status 2026-11-28 (WP-08) — W4.3 delivered where this host allows.** Frontend suite `584/582/0/2` → **`606 / 604 / 0 / 2`**; `npm run build` **Compiled successfully**, `/doctor-mobile-policy` **1.71 kB / 113 kB**, prerendered.
> One defect was found on the way and repaired: `frontend/tests/queue-settings.test.mjs` carried **two stray `});`** that closed tests early, leaving their remaining asserts running as bare statements — and the **closure regression guard** was extended to cover the new page.
> **Still open and stated as such:** no browser run, no live API call, and the 12 API tests in `backend/doctor/tests/test_doctor_mobile_duplicates.py` unrun (B-5) — **no VERIFIED claim is made**. **Next unblocked package: W4.4 — operational report CSV export.**

## W4.4 — Operational report CSV export

- [x] Inspect MP-23 report UI/API and existing report filters. *(`backend/appointment/reports.py` — `GET /api/v1/reports/operational` on `require_permission("appointment.read")`, filters `date` / `from_date` / `to_date` / `branch_id` / `doctor_id`; `scoped_branch` falls back to `auth.branch_id` for a non-admin caller and a branch outside the token's scope is `require_branch_access`'s **404**; a doctor outside the tenant is **404**; payload keys listed in the report §2. `frontend/lib/operational-report.js` — `reportQuery(filters)` builds the screen's query. The figures were computed **inside the route function**, which is the reason the next item exists in the form it does.)*
- [x] Implement CSV export for the operational report using the same authorized query/filter scope. *(`backend/appointment/reports.py::_build_report` extracted **verbatim**; new `GET /operational.csv` calls the same helper with the same five parameters, the same defaults and the same 422s, then `render_report_csv(payload)` from the new `backend/appointment/report_export.py`. `frontend/lib/report-export.js::exportUrl` rewrites `reportQuery()`'s own output into the file URL instead of rebuilding it, so the file cannot answer a different question than the screen.)*
- [x] Enforce report permissions server-side. *(`Depends(require_permission("appointment.read"))` on the CSV route — identical to the screen's, and **no `report.export` capability was invented**. The button's guard is a convenience; `tests/test_report_export.py` asserts the route is the gate and that both routes carry the same capability, and the 403 pair is asserted in `test_report_export_api.py` — collected, **BLOCKED (B-5)**.)*
- [x] Prevent cross-tenant export and formula injection in spreadsheet software. *(Tenant: organisation from the token, branch derived from the token when the caller is not an org admin, foreign branch/doctor → non-disclosing **404**; no scope field is sent by the screen. Injection: `safe_cell` on **every** cell including the header, trigger set `= + - @ TAB CR`, leading spaces skipped and a smuggled BOM cannot hide one, `None` → empty cell never `0`; **negative control** — dropping `"@"` from `TRIGGER_CHARS` turned **3 tests red**, restoring it byte-identically turned them green.)*
- [x] Use safe encoding, stable headers, documented date/time formats and Bangla/Unicode support. *(UTF-8 with **BOM** (Excel decodes Bangla), RFC 4180 **CRLF**, `csv.writer` `QUOTE_MINIMAL` quoting, fixed four-name header `section,metric,key,value`, ISO 8601 `YYYY-MM-DD` scope rows, decimal minutes as published; Bangla asserted byte for byte; `Content-Disposition` built from a `[A-Za-z0-9._-]` whitelist. The report carries no timestamps, so none is invented.)*
- [x] Ensure export totals match the report screen for identical filters. *(**One computation, two renderings** — the CSV route has no query of its own, and an AST guard in `tests/test_report_export.py` fails if it ever grows one; the renderer receives the payload and nothing else. **TESTED at the level of one computation; BLOCKED at the level of real rows** — the 21 DB-backed fidelity tests cannot run without PostgreSQL.)*
- [x] Add tests for permissions, filters, large datasets, Unicode, CSV escaping and formula injection. *(**44** database-free backend tests (`tests/test_report_export.py`), **21** frontend tests (`frontend/tests/report-export.test.mjs`), and **21** DB-backed API tests (`tests/test_report_export_api.py`) covering permissions, scope, fidelity, 4xx parity, Bangla, inert formulas, an empty day and a larger day — collected, **BLOCKED (B-5)**.)*
- [ ] Verify an exported file opens and matches the on-screen report. *(**NOT DONE — left unticked deliberately.** No spreadsheet was opened and no live authenticated download was taken on this host. What exists instead is an in-process `TestClient` run of the real route with a hand-supplied payload: **200**, `text/csv; charset=utf-8`, `attachment; filename="amsdp-operational-report_2026-03-10.csv"`, `no-store`, `nosniff`, BOM, **51 CSV lines / 0 bare LF**, `=1+1` written as `'=1+1`, a Bangla source intact, an undefined average empty rather than `0`. That proves the document's shape, not its figures.)*

> **Status 2026-11-28 (WP-09) — W4.4 delivered where this host allows.** `pytest backend/tests/test_report_export.py` **`44 passed`** (twice, 0.07–0.08 s); `node --test tests/report-export.test.mjs` **21 passed**; frontend suite `606/604/0/2` → **`627 / 625 / 0 / 2`**; `npm run build` **Compiled successfully**, `/reports` **7.71 kB / 128 kB**.
> **Still open and stated as such:** the 21 API tests collect and then error at fixture setup (no PostgreSQL, **B-5**), so the `403`/`404` pairs and the figure comparison against real rows stay unproven — and the final checkbox stays unticked because nobody opened the file. **No VERIFIED claim is made for W4.4.** **Next package: W4.5 — MP-46 live denial evidence preparation.**

## W4.5 — MP-46 live denial evidence preparation

- [x] Re-read MP-46 and D-10 test procedure. *(MP-46 = "read-only enforcement plus denial accounting": a refused display request leaves **one** readable row naming actor, capability and target, and the generic recorder adds no second row. D-10 in `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` §7.2 recorded `queue.display.denied` rows = **0** on that host because the deployed backend predates the commit. Read again this window: `backend/common/denial_audit.py` (`denial_record`, `DenialAuditMiddleware`, `safe_path`, `DOMAIN_DENIAL_HEADER`), `backend/queuing/displays.py` (`_denied`, `_require_manage`, `PATCH /api/v1/queue/displays/{display_id}`), `backend/audit/main.py` (both read routes) and `backend/tests/test_denial_audit.py`.)*
- [x] Verify both 403 and non-disclosing 404 denial paths record the required capability and target identifier. *(Verified **by test and by source read, not on a database**. `_require_manage` runs **before** the lookup, so a caller without `queue.display.manage` gets `403 "insufficient permissions"` whatever the id — the id cannot be an oracle; a caller that holds it gets `404 "not found"` for missing, cross-branch and cross-tenant alike (the tenant-scoped query in `update_display` plus `branch_accessible(auth, display.branch_id)`). Both call `_denied(...)`, which writes `action=queue.display.denied`, `target_type="queue_display"`, `target_id = display.id or the id asked for`, `after.capability = "queue.display.manage"`, `after.status`, `reason` — **before** raising, so the refusal cannot outrun its row. The domain row's own fields — `after.capability == "queue.display.manage"` and the target id, on both the 403 and the 404 path — are asserted in `tests/test_display_admin.py` (BLOCKED, B-5) and were confirmed here **by source read**; the new contract module covers the generic recorder, not `_denied`.**)*
- [x] Verify denial records do not include secrets, forged patient identity or unnecessary PII. *(`denial_record` **builds the payload from the verified token's claims, the method and the redacted path**; the only other input it reads is `x-request-id`, truncated to 64 characters — the query string, the body, cookies and every other header are never read, and `safe_path` replaces opaque segments with `{redacted}`. Eight contract tests hold this: a credential in `Authorization`, in `Cookie` or in the query string never appears; a token in the path is redacted; the payload key set is asserted **exactly** (a new field must be a deliberate edit); no token, a non-JWT, a **forged signature** and an expired token each produce **no row at all**, so a forged `org` claim cannot choose which trail it lands in; the 401 stream line carries the path shape and not the token.)*
- [x] Add/retain automated tests for denial event count, fields and no duplicate generic audit event. *(`backend/tests/test_denial_audit_contract.py` — **18 database-free tests**, `18 passed` (`var/w45_denial_contract.txt`). Count: a refusal records **exactly one** row, two refusals two, 200 and 500 **none**, and a domain-marked denial records **zero** generic rows; the marker header is stripped from the response and `401` is logged rather than stored (no verified tenant exists). Fields: the contract key set, tenant/actor/role/target, bounded optional `x-request-id` (64 chars). **Two negative controls, each caught:** removing `and not domain_recorded["flag"]` → `1 failed, 17 passed` (`var/w45_mutation1.txt`); disabling path redaction in `safe_path` → `1 failed, 17 passed` (`var/w45_mutation2.txt`); `common/denial_audit.py` restored byte-identically (SHA-256 `8F7C6847…DA770`, `git status` clean, `18 passed` again). `tests/test_denial_audit.py` is retained unchanged and stays BLOCKED (B-5) for its persistence half.)*
- [x] Prepare a controlled demo-host test procedure; do not execute it against the Ubuntu demo DB without explicit authorization. *(`docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` — six preconditions including **P5: written D-10 authorisation for exactly two `PATCH` attempts**; session, Action A (receptionist → 403), Action B (`org_admin` → 404, because `_require_manage` would stop a receptionist first), optional B2 (cross-tenant body must be byte-identical), and the audit read-back through `GET /api/v1/audit/organization/{org_id}` on `audit.read`; an expected-results table with finding codes F1–F10, abort/rollback rules (the two audit rows are **append-only — never deleted**), and an evidence-record template. **Not executed: no request was made to any deployed instance and no row was written or read.**)*
- [x] Record live verification as pending until two measured denials and audit read-back are performed in the authorised environment. *(Recorded as **PENDING** in the procedure §8, in the register §25 and in the Revision 74 documentation index: MP-46 is **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED**. No `VERIFIED` or `ACCEPTED` claim is made anywhere for denial evidence.)*

> **Status 2026-11-28 (WP-10) — W4.5 prepared and closed at the contract level.** `pytest backend/tests/test_denial_audit_contract.py` → **`18 passed`**; two negative controls each turned exactly one test red and the mutated module was restored byte-identically (SHA-256 `8F7C6847…DA770`). No schema change, no migration, no production code change, no frontend change.
> **Still open and stated as such:** the persistence half of `tests/test_denial_audit.py` and `test_display_admin.py` cannot run (B-5, no PostgreSQL), and the live run needs D-10 authorisation — **no VERIFIED claim is made**. **Next unblocked package: W5.1 — MP-09 priority management.**

**Wave 4 exit:** the tested configuration APIs are usable from screens, report export is usable and secure, and denial audit behaviour is test-proven.

---

# WAVE 5 — Remaining appointment/queue policy features

These tasks are in the audit's sequenced wave. Implement only after reading current PO-04 decisions and Business Rules. Do not weaken existing capacity protections.

## W5.1 — MP-09 priority management

**Status: IMPLEMENTED + TESTED (contract, database-free) — NOT VERIFIED.** Report:
`docs/implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md`; register §26; Docs Index Revision 75.

- [x] Inspect queue model, queue ordering, capability model and audit conventions. (One ordering authority: `position`. `queue.reorder` already governs changing queue order. `position_history` + `queue.reposition` is the house pattern for a move.)
- [x] Implement priority state and safe ordering semantics. (`priority_level` 0/1, bounded `priority_reason`, `priority_set_at`/`_by`, append-only `priority_history`; the facility policy `front_of_queue` (default) moves the row to the end of the priority block, `flag_only` moves nobody; removal never moves the patient.)
- [x] Add a server-side permission/capability for priority management. (**No new permission:** the operation is governed by the existing `queue.reorder`, decided inside the route before the lookup so the entry id is not an oracle. Doctor self-prioritisation raised as O-W5.1-1.)
- [x] Add API operation to assign/remove priority with a bounded reason. (`POST /api/v1/queue/{entry_id}/priority`, action `assign`/`remove`, reason 3–200 characters, single line.)
- [x] Record append-only before/after audit data and actor identity. (`queue.priority.assign`, `queue.priority.remove`, `queue.reposition` per moved row, `queue.priority.denied`; rows carry actor, role, reason and before/after `priority_level`/`priority_reason`/`position`. The rows themselves are unread — B-5.)
- [x] Add staff UI controls and clear visual indication in queue list/display where permitted. (Priority badge + `requireReason` toggle gated on `can('queue.reorder')`; the public board is deliberately unchanged — O-W5.1-2.)
- [x] Ensure priority does not bypass tenant, doctor, branch or clinical-safety boundaries. (Org from the token, branch from the stored row, doctor scope via `can_access_doctor`, non-disclosing 404; no appointment, slot, token or capacity is touched.)
- [ ] Add tests for ordering, authorization, audit, concurrency and display consistency. **Partially:** `backend/tests/test_queue_priority_contract.py` **46 passed**; the 27 behavioural tests in `backend/tests/test_queue_priority.py` are **written and BLOCKED (B-5)** — they are the evidence for audit rows, 403/404, cross-tenant/branch isolation and concurrency, so this item stays open.

## W5.2 — MP-13 overbooking policy

**Status: IMPLEMENTED + TESTED (contract, database-free) — NOT VERIFIED, NOT ACCEPTED.** Report:
`docs/implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md`; register §27; Docs Index Revision 76.

- [x] Inspect existing appointment-capacity guard and all tests. (`common/capacity.py`'s Q2 seat guarantee and its `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)`; `_guard_slot` / `_claim_seat`; the three refusal paths at create, reschedule and transfer; the existing capacity tests confirmed **untouched** — the guard was extended, not relaxed.)
- [x] Implement only an explicitly bounded, scoped override if approved Business Rules define it. (**They do: BR §22 "Overbooking" is eight numbered clauses** — disabled by default, facility limits within platform limits, scoped, authorised users only, reason + audit, normal vs additional capacity distinguishable, no tenant bypass, clear refusal. Reinforced by §17.4 and §23.7–8/§51. Nothing was invented; five points the rule does not settle are recorded as O-W5.2-1…5.)
- [x] Require a reason and appropriate elevated permission. (`appointment.overbook` — decided **before any lookup**; the reason is mandatory and ≥ 3 characters. No matrix edit was needed: the booking roles hold explicit capabilities only, so they do not hold it.)
- [x] Scope any allowance to organisation, branch, doctor, schedule and date. (Organisation from the token; `overbooking_doctor_ids`, `overbooking_branch_id`, `overbooking_date_from/_to`; the **slot template** is the unit, which is where capacity is charged. Appointment-model scoping is O-W5.2-5.)
- [x] Record before/after capacity and actor in audit. (`appointment.overbooked` with actor, role, reason and `before {normal_capacity, booked, allowance, scope}` / `after {seat, limit, extra_used, allowance_remaining, path}`; rows unread — B-5.)
- [x] Preserve the default capacity guard; no silent global bypass. (With no policy configured the guard answers the identical `slot_full` sentence; the allowance **raises the ceiling** handed to the seat guarantee instead of skipping the check, so `slot_allocations` still enforces it under a race.)
- [x] Amend tests to prove both normal rejection and authorised bounded override. (**No existing capacity test was amended** — the default path is unchanged. Added `backend/tests/test_overbooking_contract.py` **54 passed** (normal rejection, the bounded override arithmetic, scope, capability, concurrency simulation) and `backend/tests/test_overbooking_api.py` **33 written, BLOCKED (B-5)** for the database half — they are the evidence for the audit rows and the two-thread race.)
- [ ] Add UI affordance with clear warning and reason capture. **Not implemented — O-W5.2-4.** No page offers the control and BR §22 does not say who should see it; an affordance would have to present an authority that no booking role holds. What *was* added is the explanation side: three bilingual refusal sentences each with a next step (BR §22.8).

## W5.3 — MP-14 no-show/grace handling

**Status: IMPLEMENTED + TESTED (contract, database-free) — NOT VERIFIED, NOT ACCEPTED.** Report:
`docs/implementation/AMSDP_W5.3_W5.4_MP14_MP15_Attendance_And_Cancellation_Report_V1.0.md`; register §28; Docs Index
Revision 77.

- [x] Implement grace-period configuration/logic according to approved rules. (BR §20.1/§21.1: `no_show_grace_minutes` default 15 (0–240), `late_grace_minutes` default **0** per §21.6 (0–240), on the existing audited `GET`/`PUT /orgs/{id}/appointment-config`; logic in `appointment/attendance.py`, pure and boundary-exact.)
- [x] Flag a potential no-show only after the defined threshold. (`evaluate` returns `potential_no_show` only from the grace minute onward — `>=` grace — and nothing at all before the appointment; asserted at the minute before, at, and beyond. The indication is **computed**, never stored, so it cannot drift or be mistaken for an assertion — BR §20.3.)
- [x] Never automatically transition an appointment to final `NO_SHOW` without the required authorised human action. (`POST …/no-show` is the only writer of `NO_SHOW` in the tree, asserted structurally; no background task exists. It refuses `no_show_too_early` before the grace and `no_show_not_applicable` for present/closed/no-slot records.)
- [x] Record who confirmed or cleared the flag and when. (The existing transition writes actor, timestamp and reason into `status_history` and the audit event, which now also carries the grace, the minutes overdue and the scheduled instant (BR §20.6); `GET …/attendance` returns `no_show_confirmation {actor, at, reason}` from that same history. "Cleared" needs no field: the patient is checked in and the computed indication stops applying (§20.5).)
- [x] Add staff UI, permissions, audit and tests for boundary times/time zones. **Partially:** permissions and audit are done (no new capability — §20.4's "authorised staff" is the existing `appointment.modify`; O-W5.3-1 records the doctor question), boundary and time-zone tests are done (`42 passed`, including a timezone-aware `now` compared on the facility clock), and the refusals are bilingual. **No staff UI** — O-W5.3-2: where the confirmation control lives is a product decision, and the read route that would feed it exists.

## W5.4 — MP-15 cancellation deadline policy

**Status: IMPLEMENTED + TESTED (contract, database-free) — NOT VERIFIED, NOT ACCEPTED.** Report: same document (one
policy block, one evidence run); register §28; Docs Index Revision 77.

- [x] Implement configurable cancellation cutoff only as defined by approved rules. (`cancellation_cutoff_minutes` default **0** = no deadline, bound 0–10080; BR §19.1/§19.2/§19.8. With no deadline the route behaves exactly as before, so nothing that used to be allowed is now refused.)
- [x] Apply the rule consistently to patient and staff cancellation paths. **Staff path: done** (one gate in `POST …/cancel`, which both the reception desk and administrators use). **Patient path: does not exist** — patient access is a read-only tracking token, and there is no patient cancellation route in this tree. Recorded as **O-W5.4-3** rather than claimed.
- [x] Provide clear denial reason and permitted exception workflow. (`403 late_cancellation_requires_capability: …` names the cutoff, the timing and `appointment.cancel_late`; the exception is that capability plus a reason, and both are audited. Bilingual sentence added for the browser.)
- [x] Audit late cancellation/override actions. (Every cancellation audits `cancellation_cutoff_minutes`, `minutes_to_start`, `late_cancellation` and `late_capability` alongside actor, role and reason — inside the same transaction as the status change.)
- [x] Ensure cancelled appointments and capacity calculations remain consistent. (The existing transition releases the seat; a database test cancels and re-books the slot, and BR §19.6/§19.7 hold by reuse — the record, token and queue history are untouched.)
- [ ] Add tests for just-before, at-cutoff and just-after times, time zones, roles and tenant scope.

**Wave 5 exit:** priority, overbooking, no-show and cancellation policies are fully permissioned, audited, tested and reflected consistently in UI/API.

---

# WAVE 6 — Voice, notification and remaining deferred capabilities

## W6.1 — MP-03 / MP-04 voice pack and queue calling

> **Done 2026-11-29 — IMPLEMENTED + TESTED (frontend rules + source contract + build),
> NOT VERIFIED, NOT ACCEPTED.** Inspection found upload validation (itemised
> `422 {problems[]}`), `validate → submit → approve → reject → publish → retire`,
> versioning and org/platform scoping **already complete**; the one operation that was
> not real was **audition** — the preview returns a descriptor and no sound, behind a
> button already labelled *Audition*. New `frontend/lib/voice-pack-audition.js` +
> `components/voice-packs/PackAudition.js` fetch each clip with the caller's own Bearer
> header (an `<audio src>` cannot send one) and play it from an object URL revoked on
> every exit; 25 tests; suite `686 / 684 / 0 / 2`; build compiled.
> **The terminal still speaks the bundled catalogue, not the published/configured pack**
> — recorded as **O-W6.1-3**, not half-wired. Report:
> `docs/implementation/AMSDP_W6.1_MP04_Voice_Pack_Audition_Report_V1.0.md`.

- [x] Inspect current voice-pack API, frontend upload surface, queue calling configuration and demo state.
- [x] Confirm current library contents and supported audio formats from code/tests; do not assume a voice pack exists.
- [x] Implement missing lifecycle states (upload, validate, preview, publish, retire) only where absent. *(all but audition already existed; nothing rebuilt)*
- [x] Add preview/audition and itemised validation errors. *(itemised errors already shipped; audition added)*
- [x] Add versioning or immutable published versions if needed to prevent a live pack changing unexpectedly. *(already implemented; a published version is never overwritten)*
- [x] Ensure tenant/branch/area scoping and permissions. *(verified: `org.read` / `org.manage` / `platform.admin`, non-disclosing `404`)*
- [x] Add safe demo voice content in Bangla and English only after the project-approved wording/voice policy is available. *(shipped catalogue + approved wording unchanged; no new audio generated)*
- [x] Do not use a live external voice provider or send audio/data externally without approval.
- [ ] Verify actual audibility with a human during an authorised demo rehearsal; a passing API test is not proof of audible announcement. **← PENDING (O-W6.1-1); 25 tests prove playback here, not a facility speaker**
- [ ] Clearly label mock/simulated notification providers; never present them as live SMS/WhatsApp delivery. **← defaults to `mock` and is labelled as such; the human rehearsal that confirms the labels is part of O-W6.3-1**


## W6.2 — MP-47 voice-pack management improvements

> **Done 2026-11-29 — IMPLEMENTED + TESTED (frontend rules + source contract + build),
> route UNVERIFIED (B-5), NOT ACCEPTED.** `policy.versions_of` existed, was
> unit-tested and had **no consumer**: versions rendered as unrelated rows, the
> rollback target was invisible and the next upload number was a guess that could
> `409`. New read-only `GET /api/v1/voice-packs/{pack_id}/versions` (family = the
> unique-constraint tuple, `org.read`, **no commit and no audit row**), plus
> `versionRows()` and a `VersionList` panel. 12 tests. Report:
> `docs/implementation/AMSDP_W6.2_MP47_Voice_Pack_Version_History_Report_V1.0.md`.

- [x] Treat basic upload as existing; do not rebuild the transport path unnecessarily.
- [x] Implement audition, itemised errors, versioning and lifecycle gaps identified by the audit. *(audition in W6.1; itemised errors and lifecycle already shipped; version *history* added — the gap the audit found)*
- [ ] Resolve or safely defer each owner decision U-D1…U-D9 based on current governance. **← not resolved here: the twelve outstanding Product Owner decisions are preserved unchanged; three new items raised (O-W6.1-2, O-W6.2-1…3) rather than decided**
- [x] Keep MP-47 distinct from MP-26 distribution work. *(no distribution, packaging or marketplace surface touched)*

## W6.3 — MP-30 handoff verification

> **Done 2026-11-29 — VERIFIED BY INSPECTION + CONTRACT TESTS; live round trip
> BLOCKED (B-5), human trial PENDING, NOT ACCEPTED. No code was written.** Four
> handoff surfaces were inspected and one rule (`common/queue_view.serving_entry`)
> confirmed to be what both the board and the tracking page use. Report:
> `docs/implementation/AMSDP_W6.3_MP30_Handoff_Verification_Report_V1.0.md`.

- [x] Inspect existing queue, patient tracking and notification handoff surfaces before adding code.
- [ ] Run a controlled human-in-the-loop handoff trial when an authorised browser/operator is available. **← PENDING (O-W6.3-1); no browser, no operator in this environment**
- [x] Record whether existing behaviour satisfies the requirement. *(it does, at contract level; 16 database-free tests pass and 22 are blocked by B-5, recorded as errors never skips)*
- [x] Implement code only for a demonstrated missing behaviour. *(none demonstrated → no code, as instructed)*
- [x] Add regression tests for any identified defect. *(no defect identified in the handoff path; the Wave 6 defect was in the announcement content path and is O-W6.1-3)*


## W6.4 — MP-21 subscription lifecycle (deferred)

- [ ] Revisit only if current PO-07 decision authorises it.
- [ ] Define read-only/expiry behaviour per module before implementation.
- [ ] Implement subscription lifecycle, permissions, audit and UI only after the policy is explicit.
- [ ] Do not block hackathon MVP work on subscription lifecycle.

## W6.5 — MP-26 distribution and MP-27 analytics (deferred)

- [ ] Keep MP-26 deferred while the voice/distribution programme remains paused.
- [ ] Do not build external distribution or paid integrations without approval.
- [ ] Keep MP-27 within Business Rule §43; do not create clinical-performance rankings or unsupported doctor-quality scoring.
- [ ] If operational analytics is later approved, define measures, aggregation, privacy and access scope first.
- [ ] Do not block hackathon MVP work on either item.

## W6.6 — Bangla dataset licence

- [ ] Inspect the Bangla name-sense dataset and its licence/source documentation.
- [ ] Do not publicly ship or demo a dataset whose licence is unresolved.
- [ ] Prefer replacing it with an appropriately licensed or project-owned synthetic-name source if needed.
- [ ] Add attribution/licence documentation and tests.
- [ ] Keep the demo's synthetic patient data independent of any unlicensed dataset.

**Wave 6 exit:** voice features are honestly represented and audibly verified where enabled; mock integrations are not misrepresented; deferred items remain explicitly deferred unless approved.

---

# WAVE 7 — End-to-end verification and hackathon rehearsal

## W7.1 — MP-31 MVP acceptance script

- [ ] Read the authoritative MVP §11 gate and §12 demonstration script.
- [ ] Prepare an evidence checklist for every step.
- [ ] Run the script against the synthetic demo environment only, with owner/operator authorisation.
- [ ] Exercise organisation admin, branch admin, receptionist/assistant, doctor and patient journeys.
- [ ] Capture evidence for booking, check-in, token issue, print, QR scan, queue display, status updates and cancellation.
- [ ] Record every unmet checkbox honestly; do not infer success from automated tests.
- [ ] Verify all role/tenant restrictions in both allowed and denied cases.

## W7.2 — MP-38 / MP-39 / MP-40 / MP-42 / MP-43 / MP-45 browser verification

- [ ] After an authorised frontend rebuild from a revision containing `1f16882`, verify both public display URLs in a browser.
- [ ] Confirm no `tr is not defined` error, blank scope labels or language mismatch.
- [ ] Verify display admin create/edit/disable and information visibility controls.
- [ ] Verify at least two displays at different scopes and languages.
- [ ] Verify a queue call appears only on the intended display.
- [ ] Verify cross-scope silence, disabled display behaviour, stale/reconnect behaviour and refresh/ETag behaviour.
- [ ] Verify estimated wait rendering and correct label.
- [ ] Verify hidden fields are absent from the server payload, not merely hidden in the browser.
- [ ] Capture browser screenshots or recordings with synthetic data only.

## W7.3 — MP-40 multi-display demonstration

- [ ] Configure at least two synthetic displays at different scopes.
- [ ] Demonstrate correct display isolation.
- [ ] Demonstrate a call on one display and absence on the other.
- [ ] Demonstrate disabled display behaviour.
- [ ] Exercise polling/reconnect and six simulated pollers from one IP if required by the acceptance criteria.
- [ ] Record the outputs and any performance or rate-limit observations.

## W7.4 — MP-32 two rehearsals

- [ ] Conduct two clean consecutive rehearsals with the intended personas.
- [ ] Include the full appointment-to-queue-to-QR patient journey.
- [ ] Include a 7–11 PM shift scenario where practical.
- [ ] Include a cancellation scenario drawn from the synthetic 20–30% cancellation population.
- [ ] Confirm audible announcements with a human if voice calling is enabled.
- [ ] Time each rehearsal and record hesitations, failures and recovery steps.
- [ ] Fix material blockers and repeat affected rehearsal(s).

## W7.5 — Security and resilience sweep

- [ ] Run tenant-isolation tests across every new and changed endpoint.
- [ ] Run authorization tests for all roles and denial paths.
- [ ] Run token guessing/rate-limit/expiry tests.
- [ ] Run concurrency tests for booking capacity and token allocation.
- [ ] Check audit completeness for priority, overbooking, no-show, cancellation, numbering and print actions where implemented.
- [ ] Check logs and errors do not leak credentials, tokens or patient PII.
- [ ] Run dependency/security checks available in the repository.
- [ ] Run full backend and frontend suites and builds; publish exact results.

**Wave 7 exit:** the MVP script has evidence per step, two rehearsals are recorded, critical security tests pass, and all unmet criteria are explicitly listed.


> **Status annotation, 2026-11-29 (Waves 7–8 executed).** The checkboxes above are **left
> unticked**, because several of them are unmet. What was actually done, per task:
>
> * **W7.1 — partly executed.** An evidence checklist now exists for all 24 MVP §11 gates and all
>   11 §12 steps (`docs/implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` §4–§5),
>   produced by `_tools/amsdp_acceptance_probe.py`. Every step has its endpoints (105 paths / 145
>   operations); the authorization boundary was measured per operation (141 × `401`, 1 × public
>   `422`, 3 × public reads failing on the connection, **0** unauthenticated `2xx`); the five
>   personas were asserted against the capability matrix in **both** directions (50 assertions,
>   0 failures). The script was **not run against a demo environment**: no demo database was
>   authorised (O-W7.1-1) and PostgreSQL `127.0.0.1:5433` is unreachable (B-5), so booking,
>   check-in, token issue, print, QR scan, queue display, status updates and cancellation have
>   **no execution evidence** and are recorded as BLOCKED, not inferred from tests.
> * **W7.2 — BLOCKED.** No browser. `1f16882` is present in the history and the frontend builds
>   (14/14 static pages), but no display URL was opened, no `tr is not defined` was observed
>   either way, no screenshot exists. MP-38 stays source-verified only.
> * **W7.3 — BLOCKED.** No stack, no second screen, no polling measurement, no six-poller run
>   (O-W7.3-1).
> * **W7.4 — PENDING.** No rehearsal was conducted, once or twice; no timing, no hesitation log,
>   no evening-shift scenario, no cancellation draw, no audibility check (O-W7.4-1).
> * **W7.5 — partly executed.** Suite and build results are published exactly (§4.6 of the Wave 7
>   report): backend `13 failed / 598 passed / 1 012 errors` with **zero** assertion failures, 305
>   database-free tests passing, frontend `684 / 0 fail`, build compiled. Secrets: VERIFIED absent.
>   Audit completeness: TESTED at contract level. Tenant isolation, branch scope, concurrency,
>   rate limiting and live log inspection: **BLOCKED (B-5)**. No dependency scanner is installed
>   (O-W7.5-1).
>
> **Wave 7 exit criterion is therefore NOT met**: two rehearsals were not recorded and critical
> security suites did not run. The unmet criteria are listed individually rather than summarised
> as "partial".

---

# WAVE 8 — Final documentation and handover

- [ ] Update the Work Package Execution Register with evidence-backed statuses only.
- [ ] Update the Docs Index in accordance with `.clinerules`; preserve the Windows-authoritative history.
- [ ] Update feature catalogue, limitations, deployment instructions and demo runbook where required.
- [ ] Record exact Git commit/branch used for the tested build.
- [ ] Record database migration head only from an authorised environment and read-back; never guess.
- [ ] Document how to create/validate the synthetic demo dataset safely.
- [ ] Document demo accounts/roles without exposing passwords or tokens.
- [ ] Document the complete staff token-print and patient QR-scan workflow.
- [ ] Document known mock integrations and features not enabled.
- [ ] Document all remaining blockers and owner decisions.
- [ ] Produce a final completion matrix: IMPLEMENTED, TESTED, VERIFIED, ACCEPTED, BLOCKED, DEFERRED.
- [ ] Do not mark any item ACCEPTED on the owner's behalf.
- [ ] Provide a concise hackathon readiness report with evidence links/log references and a list of remaining risks.


> **Status annotation, 2026-11-29 (Waves 7–8 executed).** The Wave 8 list is discharged as
> follows; boxes whose claim is unproven stay unticked.
>
> * Register updated with evidence-backed statuses only — **§30** (Wave 7) and **§31** (Wave 8)
>   appended; §1–§29 preserved.
> * Docs Index updated per `.clinerules` — **Revision 79** appended after Revision 78, Windows
>   history intact, `206 → 208` `.md` files.
> * Feature catalogue / limitations / deployment instructions / demo runbook — **no edit needed**;
>   they already answer these bullets, and the owner-controlled limitations report may not be
>   edited (`.clinerules` §11), so the Wave 7 delta is carried in the Wave 8 report §7 instead.
> * Tested build recorded: branch `hackathon-mvp`, HEAD `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f`,
>   **plus 24 modified and 82 untracked files** — the tree, not HEAD alone, produced the results.
> * Migration head recorded as **`b8e4c1a7d930`**, read **offline from the revision scripts**;
>   `alembic_version` was never read, and the report says so rather than implying a live read-back.
> * Synthetic dataset: `backend/seed/seed_demo.py` (idempotent; `--reset` gated and refused in
>   production; audit trail never deleted) plus the operations scenario runbook.
> * Demo accounts/roles documented **without credentials**; the owner's credentials file is cited
>   by path and not reproduced.
> * Token-print and QR-scan workflow documented by reference to the Wave 3 report and the QR camera
>   checklist; no duplicate document written.
> * Mock integrations and non-enabled features listed (mock notification provider, bundled voice
>   catalogue rather than the published pack, no external voice provider, no dependency scanner).
> * Blockers and owner decisions recorded, each with the action that clears it.
> * Final completion matrix produced with **IMPLEMENTED / TESTED / VERIFIED / BLOCKED / DEFERRED**
>   per row and an **empty ACCEPTED column** — no item was marked ACCEPTED on the owner's behalf.
> * Hackathon readiness report written, with ranked risks and the exact evidence files.

---

---

## 2. Explicit task inventory cross-reference

This section prevents existing Master Plan items from being lost while the programme is executed.

| Item | Programme task | Initial handling |
|---|---|---|
| MP-01 | W0.3, W7, W8 | Runtime/migration evidence; read-only first; no migration without explicit authorisation |
| MP-02 | W0.2, W7 | Whole-tree test execution; preserve failed Run A history |
| MP-02b | W0.2, W8 | Retain current evidence; re-run if relevant code changes |
| MP-03 | W6.1, W7.4 | Voice pack and human audibility |
| MP-04 | W6.1 | Complete lifecycle/preview/playback as needed |
| MP-05 | W1, W8 | Synthetic seed tooling; demo DB execution separately authorised |
| MP-06, MP-07, MP-08 | W0, W7 | Regression coverage; no unnecessary rewrite |
| MP-09 | W5.1 | Priority management end-to-end |
| MP-10 | W4.1 | Settings UI for tested API |
| MP-11 | W3.4 | Configurable numbering; preserve atomic allocator |
| MP-12 | W3.2 | Staff-side token slip |
| MP-13 | W5.2 | Bounded overbooking with audit |
| MP-14 | W5.3 | Potential no-show flag; never auto-finalise |
| MP-15 | W5.4 | Cancellation deadline policy |
| MP-16 | W4.2 | Blocked-period settings UI |
| MP-17 | W4.3 | Doctor mobile-policy settings UI |
| MP-18, MP-19, MP-20 | W0, W7 | Regression and browser verification |
| MP-21 | W6.4 | Deferred pending PO-07 |
| MP-22, MP-23 | W4.4, W7 | Reports and CSV export |
| MP-24 | W3.1, W7 | Queue history workflow |
| MP-25 | W3.3 | QR/tracking security and print reuse |
| MP-26, MP-27 | W6.5 | Deferred; preserve BR §43 |
| MP-28, MP-29 | W0, W7 | Regression/security verification |
| MP-30 | W6.3 | Human handoff trial before coding |
| MP-31, MP-32 | W7.1, W7.4 | MVP script and two rehearsals |
| MP-33 | W0, W8 | Observe actual CI run; do not infer green |
| MP-34 | W8 | Owner acceptance remains owner-only |
| MP-35, MP-36, MP-37 | W1, W7 | Synthetic display setup and scope verification |
| MP-38, MP-39, MP-40 | W0.3, W7.2, W7.3 | Deploy/browser verification |
| MP-41, MP-42, MP-43, MP-44, MP-45 | W0, W7 | Regression and live/browser verification |
| MP-46 | W4.5, W7.5 | Denial audit evidence |
| MP-47 | W6.2 | Complete voice-pack lifecycle improvements; no duplicate upload implementation |

---

## 3. Additional hackathon requirements — acceptance checklist

These are owner-stated demonstration requirements and must be treated as first-class acceptance criteria, not optional polish.

### 3.1 Synthetic 90-day appointment ecosystem

- [ ] At least 90 days of synthetic appointment/schedule data can be generated reproducibly.
- [ ] Multiple hospitals/clinics/organisations are represented.
- [ ] Multiple branches/facilities are represented.
- [ ] Multiple doctors, departments and rooms are represented.
- [ ] Morning, afternoon and evening shifts are represented, including 7 PM–11 PM.
- [ ] 20–30% of generated appointments are cancelled; actual ratio is reported.
- [ ] Appointments include realistic booked, confirmed, cancelled, checked-in, in-queue, completed and other supported statuses.
- [ ] Dataset can be validated and regenerated deterministically without uncontrolled duplication.
- [ ] Data is synthetic only and contains no actual patient information.

### 3.2 Role-based demonstration

- [ ] Organisation admin can manage permitted organisation-level functions.
- [ ] Branch admin can manage permitted branch-level functions.
- [ ] Receptionist/assistant can register/check in patients and manage permitted appointments/queues.
- [ ] Doctor can view and operate on their permitted schedule/queue.
- [ ] Patient can access only their own appointment/queue status through an approved secure flow.
- [ ] Cross-role and cross-tenant access is tested and denied where inappropriate.

### 3.3 Token, printing and QR

- [ ] Staff can issue a queue token from scheduled check-in and walk-in flows.
- [ ] Staff can print a token slip.
- [ ] Printed token matches the queue display and patient tracking token exactly.
- [ ] QR code on the slip can be scanned using a phone camera.
- [ ] QR opens the secure patient tracking/status page.
- [ ] Patient can view permitted queue/appointment status without seeing another patient's information.
- [ ] Invalid/expired/guessed tokens are safely rejected and rate-limited.

---

## 4. Owner decision register and conservative defaults

Cline must first search the current repository for a later explicit decision. Do not ask the owner again if the decision is already recorded.

| Decision area | Conservative default for autonomous progress | Stop only if |
|---|---|---|
| MP-11 numbering scope/mode | Preserve current per-doctor daily numbering; do not introduce a new scope/mode until explicitly specified | A required feature cannot be delivered without changing the business rule |
| MP-11 token immutability | Existing issued tokens never change; configuration applies to future allocations | Existing approved rules conflict |
| MP-11 allocator | One atomic allocator only; never `COUNT(*) + 1` | Architecture cannot preserve uniqueness safely |
| MP-12 patient identity on staff slip | Token-only by default; avoid patient name/phone/PII | A mandatory approved rule requires identity |
| MP-12 print technology | Browser print and print CSS; no server PDF dependency by default | Browser print cannot meet a documented requirement |
| MP-12 reprint audit | Follow existing audit policy; if policy is absent, avoid adding patient data and document the assumption | Audit retention/access policy is unclear and material |
| Overbooking | Keep existing capacity guard; no override until explicitly bounded and authorised by existing policy | Any implementation would weaken capacity safety |
| No-show | Potential flag only; human confirmation required | A final status transition is demanded without an approved rule |
| Cancellation | Preserve current cancellation behaviour until a cutoff rule is approved | A new cutoff would materially change patient rights |
| Voice | Use existing local/built-in capability only; no external provider; do not claim audibility without human test | Voice wording/recording choice is required for public demo |
| Notifications | Clearly label mock providers; do not send real SMS/WhatsApp | Live delivery is required |
| Analytics | Operational measures only; no clinical-performance scoring | Scope conflicts with BR §43 |
| Dataset | Synthetic and appropriately licensed names only | Licence cannot be established |
| Demo DB population | Build and test generator in scratch DB; do not mutate Ubuntu demo DB automatically | Any live demo DB write is proposed |
| Deployment/restart | Prepare commands and evidence; do not execute on Ubuntu automatically | Any service rebuild/restart/deploy is required |

---

## 5. Cline's autonomous execution loop

Use this loop continuously until all unblocked tasks are complete:

1. **Select:** choose the first unchecked task whose dependencies are satisfied.
2. **Inspect:** read the relevant implementation, tests, Business Rules and governance notes. Confirm it is still outstanding in the current tree.
3. **Plan briefly:** state the smallest coherent change set and its acceptance criteria in the task log.
4. **Implement:** make the change without touching unrelated features or owner edits.
5. **Test:** run focused tests first, then relevant broader tests/builds.
6. **Verify:** use an independent verification artefact when available. If unavailable, record TESTED but NOT VERIFIED.
7. **Update:** check off the task only to the level supported by evidence; update the register/docs as governed.
8. **Review:** inspect the diff for scope creep, secrets, PII, migration safety and accidental unrelated changes.
9. **Continue:** automatically start the next unblocked task. Do not wait for the owner between ordinary feature packages.
10. **Report:** after each package, provide a short result and continue. At the end of each wave, provide a wave summary.

### Mandatory stop conditions

Stop only the affected task (continue with independent tasks) if:
- a destructive or irreversible action is required;
- an operation would touch a real/production patient database;
- a live demo database write, migration, service restart or deployment is required without exact owner authorisation;
- credentials, external paid services or third-party data sharing are required;
- a security/privacy boundary cannot be preserved;
- a material business rule has no approved conservative interpretation;
- the current working tree contains conflicting user edits that cannot safely be preserved;
- required hardware/operator/browser/human confirmation is unavailable.

When stopped, record: exact blocker, evidence, safest options, recommended option and which independent tasks can continue. Ask one concise question only when the owner must decide.

---

## 6. Status ledger — Cline updates this section

Do not pre-mark tasks complete. Add date, commit (if any), files, commands, evidence and limitations.

| Task/package | Status | Evidence / report reference | Blocker / next action |
|---|---|---|---|
| W0 — Baseline and safe execution | **PARTIAL** | Branch `hackathon-mvp`, HEAD `32ae59a`; toolchain Python 3.13.5 / SQLAlchemy 2.1.9 / pytest 9.2.0; **no PostgreSQL on 5433, no Docker CLI** on this host; `tests/test_collection_purity.py` green (collection never touches a DB). Recorded in `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md` §2 | W0.2's "read-only test discipline" already existed (T-10 guard). W0.3 (deployed-demo gap) untouched — no deployment or demo-DB action authorised |
| W1 — 90-day synthetic demo foundation | **W1.1 & W1.2 IMPLEMENTED / TESTED; W1.3 NOT STARTED** | Report §4–§6; runbook `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md`; 50 tests green (33 plan + 15 writer + 2 purity); `--plan` dry run: 5 800 appointments, 25.0 % cancelled, 90 days, 3 orgs / 6 branches / 14 doctors, all six anchor-day queue states | PostgreSQL apply needs explicit authorisation (no DB here); `QueueDisplay` scopes and staff logins open (W1.1 sub-item, W1.3) |
| W2 — Appointment and scheduling workflow | NOT STARTED | | |
| W3 — Queue, token, print and QR | **W3.1 / W3.2 / W3.3 / W3.4 IMPLEMENTED + TESTED (DB-free); VERIFIED 0** | Register §2 WP-05 and WP-04; reports `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md` and `docs/implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md` | Live queue round trip and print/QR on paper need a host with PostgreSQL and a browser — BLOCKED (B-5) |
| W4 — Settings screens and CSV export | **W4.1 / W4.2 / W4.3 / W4.4 IMPLEMENTED + TESTED (DB-free, frontend, build); VERIFIED 0** | Register §2 WP-06, WP-07, WP-08, WP-09 and §24; reports `docs/implementation/AMSDP_MP-10_WalkIn_Config_Screen_Implementation_Report_V1.0.md`, `AMSDP_W4.2_Blocked_Periods_Screen_Report_V1.0.md`, `AMSDP_W4.3_Doctor_Mobile_Policy_Screen_Report_V1.0.md`, `AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md` | W4.4's 21 API tests and every settings round trip need a database — BLOCKED (B-5); W4.4 item 8 (open an exported file beside the screen) not performed. Next package: **W4.5** |
| W5 — Priority and appointment policies | NOT STARTED | | |
| W6 — Voice and deferred capabilities | NOT STARTED | | |
| W7 — End-to-end verification and rehearsals | NOT STARTED | | |
| W8 — Documentation and handover | NOT STARTED | | |

### Completion summary

- **Implemented:** 2 — W1.1 (scenario specification) and W1.2 (repeatable generator), both with working code in `backend/seed/`.
- **Tested:** 2 — 48 new tests pass in this tree (33 database-free plan tests, 15 SQLite-scratch writer tests); with the collection-purity guard the whole focused run is **50 passed in 19.61 s**.
- **Verified:** 0 — nothing has a second, independent artefact (no PostgreSQL apply, no browser, no live API).
- **Accepted by Product Owner:** 0
- **Blocked:** 1 — the PostgreSQL apply of the generated dataset needs an authorised scratch database; it is the step that would turn W1.2's write-side claims from TESTED to VERIFIED.
- **Deferred by explicit decision:** 0

Update these counts only from the detailed task evidence. They are initial placeholders, not claims about the repository's current state.

*Last updated 2026-11-28 (WP-01): W1.1 and W1.2 ticked item by item with their
evidence in `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`.
Two W1.1 sub-items remain open — tenant-scoped *users* (belongs to W1.3) and
`QueueDisplay` scopes — and are left unticked rather than claimed.*

*Also updated 2026-11-28 (WP-09): **W4.4** ticked item by item except the last one, with its evidence in
`docs/implementation/AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md` and the register's §2 WP-09 row
and §24. **Item 8 — "verify an exported file opens and matches the on-screen report" — was not performed and is
left unticked**; the 21 DB-backed API tests collect and then error at fixture setup (no PostgreSQL, B-5). Status
ledger rows W3 and W4 were corrected from "NOT STARTED" to what actually exists, with their report paths named;
nothing was promoted to VERIFIED.*

---

## 7. Final programme success criteria

The programme is ready for Product Owner review when:

- [ ] All hackathon-critical tasks in Waves 1–4 are implemented and tested.
- [ ] Synthetic demo data covers at least 90 days, multiple organisations/branches/doctors, 7–11 PM shifts and 20–30% cancellations.
- [ ] Role-based demo journeys work for organisation admin, branch admin, receptionist/assistant, doctor and patient.
- [ ] Staff can issue and print a token.
- [ ] A phone can scan the printed QR and open the secure patient queue/appointment status.
- [ ] Queue display, staff slip and patient tracking show consistent token/status.
- [ ] The MVP §12 script has been run with evidence.
- [ ] Two rehearsals have been completed or explicitly recorded as blocked by unavailable human/operator access.
- [ ] Full backend/frontend test and build results are recorded accurately.
- [ ] Security, tenant isolation, privacy and audit checks pass.
- [ ] All remaining limitations, mock integrations and deferred features are clearly disclosed.
- [ ] The Product Owner receives a concise acceptance pack and decides what to ACCEPT.

**Important:** This programme authorises autonomous implementation and testing in the local development/scratch-test environment within the stated boundaries. It does not itself authorise production access, live demo database mutation, migrations on the demo host, deployment, service restarts, Git commits/pushes, external paid services, or Product Owner acceptance.
