# AMSDP — Remaining Features Audit and Implementation Roadmap

**Version 1.0 — 2026-11-28**
**Repository:** `e:\amsdp` · **Branch:** `hackathon-mvp` · **HEAD:** `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f`
**Nature of this document:** read-only audit and forward plan. **Nothing in the product tree was created, edited,
deleted, committed, migrated, seeded or executed by this audit.**

---

## 1. Purpose, scope, method — and what this report is not

### 1.1 Purpose

The owner asked for a single document that answers, for **every** work package in the programme
(**MP-01 → MP-46, plus MP-02b**, and the two items the programme had parked out of the main inventory —
**MP-11 token numbering modes** and **MP-12 printed token layout**):

1. **What exists** in the product tree today, cited to file and line.
2. **What does not exist**, proven by search rather than by assumption.
3. **What the evidence grade actually is** — the difference between "code exists", "tests pass", "a second
   artefact confirmed it", and "the owner has accepted it".
4. **What remains**, as concrete work with a definition of done.
5. **In what order** the remainder should be done, and **what the owner has to decide** first.

### 1.2 Scope

- **In scope:** MP-01 … MP-46, MP-02b, MP-11, MP-12 (promoted into the main inventory here), MP-47 (registered
  after MP-46; carried for completeness), and any remaining capability the register does not contain.
- **Out of scope:** re-grading any item, editing the Work Package Execution Register, editing any
  Product-Owner-controlled document, running migrations, seeding, deploying, or executing test suites.

### 1.3 Method

| Step | What was done | Output |
|---:|---|---|
| 1 | Governance read (`.clinerules` §2 step 3 / §12): Docs Index, then the documents it maps | §2.2 |
| 2 | Baseline captured from git: branch, HEAD, tracking position, working tree, commits since the 26 Nov audit baseline `fd4d365` | §2.1 |
| 3 | Register and plan read for the authoritative item list, status tally and definitions | §4 |
| 4 | **Capability searches** over the product tree (177 non-test files under `backend/` + `frontend/`, excluding `node_modules`, `.next`, `__pycache__`, `tests/`) for every absent-or-present question: numbering, priority, overbooking, grace, cancellation deadline, subscription, handoff, distribution, analytics, print, QR, export, delivery provider | §4, §6, §7, §9 |
| 5 | Targeted reads of the code that carries each implemented item (models, routes, pages, `@media print`, payload fields) | §4, §8 |
| 6 | Cross-check of every status claim against the latest governance window (register §23, Docs Index Revision 64) rather than against the 26 Nov audit | §4.3 |

### 1.4 What this report is not

It is **not** a promotion, an acceptance, or a re-grading of any work package. It is **not** a substitute for
execution: no database was opened, no service was dialled, no browser was opened, no suite was run. Where this
report says "TESTED", it is quoting a recorded execution from the register with its date and log; where it says
"NOT IMPLEMENTED", it is reporting a search of the tree at HEAD. §14 lists every limit of the method.

---

## 2. Baseline

### 2.1 Repository state at the time of this audit

| Fact | Value |
|---|---|
| Branch | `hackathon-mvp` |
| HEAD | `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f` — *docs: OA-1 manifest, T-10 and OA-8/B-2 plans, reconciliation and deviation* |
| Upstream | `origin/hackathon-mvp`; `rev-list` count **0 ahead / 0 behind** the local tracking ref (no fetch performed in this audit) |
| Working tree | ` M .clinerules` · ` M docs/governance/AMSDP_Docs_Index_V1.0.md` · ` M docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` · **7 untracked** documents (§2.3) |
| Audit baseline of record | `fd4d365` — *docs: pin the verified push point (1f303d1)* (26 Nov) |
| Commits since that baseline | **9** — `31fcb45`, `62b2fac`, `f41a6ac`, `71226e8`, `d721178`, `ffc3346`, `1f16882`, `c6886cf`, `32ae59a` |
| Migration head of record | `e1b7c4a9d236` (chain printed in register §15.2: `… c4d8e2a91f60 → b2e5c7d91a04 → d3f5a7b91c24 → e1b7c4a9d236`) — **quoted, not re-derived here** |
| Documentation tree | **184** `.md` files under `docs/` before this report (counted); this report makes **185** |

**Why the 26 November audit is not the source of truth.** The audit of record
(`docs/implementation/AMSDP_Master_Roadmap_V1.1_Full_Implementation_Audit_V1.0.md`) was written against a tree
that has since moved by nine commits, one of them the feature commit `31fcb45`. This audit re-derived every
status from the tree at HEAD and from the latest governance window, and marks each place where the reading
differs (§5.3).

### 2.2 Documents read for this audit

| Document | Why it was read |
|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revisions 60–**64**) | Mandatory navigation step; Revision 64 is the newest governance state and post-dates the register's §23 |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§2–§7, §15.2, §17.2–§17.6, §23) | The authoritative status ledger, the 48-row tally, the executed-suite numbers, the CI diagnosis |
| `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (rows 208–296, 541–566, 734–736, 808–901) | The definition of every MP item, its priority, dependencies, acceptance criteria and estimate |
| `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` (§2, §5–§9, §13) | The newest measured facts about the **running** instance — host, database, credentials, MP-38 deployed defect, MP-04 emptiness, MP-46 zero rows |
| `docs/product/AMSDP_Business_Rules_V1.0.md` | BR §9.6–§9.8, §15, §19, §25, §31, §32, §39, §43, §52, §53 — the rules MP-11/MP-12/MP-13–15/MP-21/MP-23 must satisfy |
| `.clinerules` (§1–§12) | Precedence, non-negotiables, routing, output location (§11), reading policy (§12) |

### 2.3 Uncommitted documents visible to this audit

Seven documents exist in the working tree and are **not** in any commit — six from earlier work, plus this report:
`deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md`,
`implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md`,
`implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md`,
`plan/AMSDP_OA1_Report_Sixth_Commit_Manifest_V1.0.md`,
`testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md`,
`testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` — plus this report. Their uncommitted state
changes no product finding below, but it does mean **the newest evidence is not yet in history** (§13.5).

---

## 3. Status vocabulary and evidence rules

### 3.1 Implementation status (what exists)

| Status | Meaning (strict) |
|---|---|
| **NOT IMPLEMENTED** | No product code carries the capability. Proven by a search of the tree at HEAD whose pattern set is stated, not by absence of memory. |
| **PARTIALLY IMPLEMENTED** | Some of the capability exists and is reachable; at least one named element of its definition is absent, API-only, or unreachable from a user surface. |
| **IMPLEMENTED** | The capability exists and is reachable from a route or a screen. Says nothing about whether it was ever exercised. |

### 3.2 Evidence grade (what has been proven about it)

| Grade | Meaning |
|---|---|
| **NOT VERIFIED** | Code exists; no test executed in a recorded run. |
| **TESTED** | Named tests pass in this tree, quoted with the run's date and figures. |
| **VERIFIED** | A **second, independent** artefact confirms it — a live HTTP call, a database read-back, a deployed surface. |
| **ACCEPTED** | The Product Owner has signed it. **Nothing in the MP set is ACCEPTED.** |
| **BLOCKED** | The remaining evidence needs an authorisation, a credential, a runtime or a host that does not exist in the executing session. |
| **DEFERRED / SEQUENCED** | Parked by owner decision — PO-01/04/06/07/09, Q-6(c) — not by the agent. |
| **REQUIRES RECONSIDERATION** | The stated blocker is no longer the real one, or a newer measurement changed what "remaining" means. Used only where §5.3 shows the register's words are now inaccurate. |

### 3.3 The rules this audit held itself to

1. **A green suite is not VERIFIED** — the register's own rule, restated in `.clinerules` §7, applied unchanged.
2. **Absence is proven by search, and the pattern set is published** (§9.1 lists every pattern and its hit count).
3. **A recorded run is quoted with its date and figures**, never re-worded into a stronger claim.
4. **A deployed defect does not become a code defect** and vice versa — MP-38 is the live case (§4.3).
5. **No item is promoted and no item is demoted**, except where a later measurement genuinely lowered it — and
   that is stated as a lowering, with its source.

---

## 4. The complete inventory — MP-01 … MP-46, MP-02b, MP-47

### 4.1 How to read the matrix

- **Implementation** is what the tree at HEAD contains (searched, and for implemented rows read at file:line).
- **Grade** is the strongest evidence that exists, quoting the register's own run where one is recorded.
- **Remaining** is the work needed for the item to reach ACCEPTED.
- Rows are in identifier order; priority is in §11. Nothing here is a new grade.

### 4.2 Matrix

| ID | Item | Implementation at HEAD | Grade | Remaining |
|---|---|---|---|---|
| **MP-01** | Prove the runtime; never re-apply an applied migration | Runtime **proven**: the running stack was identified on 28 Nov — `3100` frontend, services `8110`–`8117`, Postgres `5433`, database positively identified as the **demo** set from inside the application (`demo-org-001`/`UPH-001`, seed display ids `demo-disp-br1-cardio`/`-main`). Live `alembic_version` **still unread** | **PARTIAL — BLOCKED (B-4)** | One credential read of `alembic_version`, then — only if it is behind — an authorised conditional `upgrade` |
| **MP-02** | Whole-tree re-baseline + Phase-2 regression sweep | Two whole-suite runs on two databases: **`1061 passed, 0 failed`** (541.58 s) and **`1061 passed, 0 failed`** (542.27 s) on a pristine DB | **PARTIAL — TESTED** | Run C (`testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md`) has never been executed; Run A was **not green** (37 failures) and is not re-labelled |
| **MP-02b** | Cancel / reschedule / no-show regression sweep | Carried by the same suite; the Phase-2 paths have their own tests | **TESTED** | Nothing beyond MP-02's own outstanding run |
| **MP-03** | QUE-006 runtime closure — announce from the staff board against the live stack | Announcement surface live (12 voice-pack paths on `8111`; `announcement-config` resolves to `builtin` with explicit `no_voice_pack`); queue calling **switched off** for the demo org; pack library **empty** | **IMPLEMENTED — BLOCKED** | A published pack, calling enabled, a queue entry to call, a human confirming audibility (closes B-8). Its blocker is *inventory*, not code |
| **MP-04** | W3 voice-pack admin surface (preview / publish / retire) | 12 scoped endpoints live and correct for an empty library; `frontend/pages/voice-packs.js` uploads via `FormData` | **PARTIAL — TESTED** | One pack through the lifecycle, then preview and playback. Playback is **BLOCKED** on audio output |
| **MP-05** | Demo seed — `staff_doctor_assignments` + facility day | `backend/seed/seed_demo.py`; verified by `psql` read-back and a live 200/404 pair | **VERIFIED (scratch DB only)** | The same seeding against the demo database is **B-1** — forbidden without an authorisation for that act |
| **MP-06** | Facility-local operational day in `display.py` | `operational_today(session, org)` from `organizations.timezone`; 2 discriminating tests | **TESTED** | Nothing; B-3's live midnight observation would lift the grade but is not outstanding work on the item |
| **MP-07** | Dashboard "Waiting" tile bound once | Fixed; 3 tile tests | **TESTED** | Nothing |
| **MP-08** | Recall transition (`called → called`), announcement-safe | 9 tests in `TestQueueRecall` + 3 event tests; duplicate `call` still 422 | **TESTED** | Nothing |
| **MP-09** | **Priority** assign/remove: permission, field, endpoint, audit, queue badge | **NOT IMPLEMENTED.** `\bpriority\b` over **178** non-test product files (§9.1) → **0 hits**. No column, no route, no badge | **SEQUENCED (PO-04)** | The whole item: column + migration, capability, PATCH route, audit before/after, badge in `queue.js` and on the board |
| **MP-10** | Walk-in policy configuration per facility | `walk_in_config` GET/PUT, four genuinely distinct policies (`end_of_queue`, `first_come`, `reserved_capacity`, `staff_placement`), audited; 38 tests | **TESTED** | No screen configures it — the setting is reachable only by API (§9.3) |
| **MP-11** | **Token numbering modes (daily / continuous) and scope (doctor / room)** | **NOT IMPLEMENTED** — full analysis in §6 | **DEFERRED (Q-6(c))** | The whole item; the room-scope half needs its own queue-model design (§6.5) |
| **MP-12** | **Printed token layout (browser print, no PII)** | **PARTIALLY IMPLEMENTED** — the print *mechanism* exists, but on the patient tracking slip, not on a staff-issued token; see §7 | **DEFERRED (gated on MP-11)** | Staff-side layout, the numbering to print, paper-size decision (§7.5) |
| **MP-13** | Overbooking: config (off by default), per-doctor/schedule/date limits, reason, audit | **NOT IMPLEMENTED.** `overbook` matches **two lines, both comments** — `backend/appointment/main.py:1408` and `:1444` — sitting on the **F-04 capacity guard that prevents** overbooking. There is no allowance mechanism anywhere | **SEQUENCED (PO-04)** | The whole item, and it is a deliberate, auditable reversal of an existing guard — it needs the owner's rule text, not just a switch |
| **MP-14** | No-show / late-arrival grace + *potential* flag (never an automatic `NO_SHOW`) | **NOT IMPLEMENTED.** `grace` matches **3 lines, all in one file** — `backend/common/notifications/hooks.py:36-37` (`SCHEDULE_GRACE = timedelta(seconds=30)`, reminder scheduling) and `:118` where it is applied | **SEQUENCED (PO-04; depends MP-13)** | The whole item |
| **MP-15** | Cancellation deadline / restriction policy | **NOT IMPLEMENTED.** `cancellation_deadline\|cutoff_minutes\|cancel_window` → **0 hits** | **SEQUENCED (PO-04; depends MP-14)** | The whole item |
| **MP-16** | Blocked periods (BR §15) | `schedule_blocks` model + migration `b2e5c7d91a04`, `POST/GET/DELETE /schedules/{id}/blocks`, `blocked` flags and `blocked_periods` on `available-slots`, `_guard_blocked` on create/reschedule/transfer, `override_block` with mandatory reason, one shared pure module `common/schedule_blocks.py`; 51 tests | **TESTED** | No screen creates a block — API-only (§9.3) |
| **MP-17** | Doctor mobile duplicate allowance (BR §9.7) | `mobile_in_use` / `assert_mobile_available`, `organizations.config["doctor_mobile_policy"]`, `GET/PATCH /orgs/{id}/doctor-mobile-policy`, audited; default unique, prospective withdrawal, org-scoped lookup | **TESTED** (29 DB-free + 11/12 API; D-2 closed) | No screen exposes the policy (§9.3); 1 API case remains red-by-design assertion of the two-gate 403 |
| **MP-18** | Schedule-edit audit | `audit_template_projection(...)` routes all three session endpoints through `schedule.templates_changed` with before/after; AST guard fails any write route without an audit call | **TESTED** (static guard + decision; 13 DB-free) | The 12 PostgreSQL cases collect and run only with a database (they did pass 8/12 once, D-1 then closed) |
| **MP-19** | Staff and permission management UI | Full lifecycle screen; rules extracted to `frontend/lib/staff-policy.js`; 26 frontend tests; no backend production file changed | **TESTED (frontend)** | Identity suite `71 passed, 4 errors` (D-3, non-reproducing). A browser pass would settle the UI half |
| **MP-20** | Doctor-assignment editor (multi-doctor for assistants) | Inside the MP-19 edit dialog; `doctor_ids` diffed against the last server row; audit `staff.doctor_assignment_changed` | **TESTED (client)** | Same identity-suite caveat as MP-19 |
| **MP-21** | Subscription lifecycle: model, controls, expiry → read-only, renewal | **NOT IMPLEMENTED.** `subscription` matches **one prose line** (`frontend/lib/announcements/controller.js:371`, an unsubscribe comment); `plan_expires` → **0**. No model, no column, no enforcement | **DEFERRED (PO-07)** | The whole item, including the decision of what "read-only" means per module |
| **MP-22** | Dashboard completion: branch/date selectors, queue panel, quick actions, recent activity | Branch selector filtered by `lib/dashboard.js::selectableBranches`, validated `date=YYYY-MM-DD` (422 on garbage), today's queue panel, quick actions, `/dashboard/audit` panel, `facility_today` in the payload; 28 tests | **TESTED** | Blueprint §2 was never read line-by-line (report O-2); a browser pass on the two selectors |
| **MP-23** | Operational reports per BR §43 | `backend/appointment/reports.py`, module docstring naming BR §43 and its prohibitions (no money, no doctor grading); utilisation, status counts, walk-ins, queue activity, booking sources, reconciliation block; `frontend/pages/reports.js` | **TESTED** — `tests/test_operational_reports.py` **16 passed** | No export (§9.4); no scheduled or emailed report; a browser pass |
| **MP-24** | Queue history screen consuming `/queue/history` | `frontend/pages/queue-history.js` + `backend/tests/test_queue_history.py` (**8 test functions**) on top of 8 pre-existing queue tests (`test_queue.py:1141`–`:1250`) | **TESTED** | Branch-scoped 404 is asserted server-side; a browser pass |
| **MP-25** | Tracking hardening: DB rate limit, ETA always labelled "estimated", QR print flow | `common/rate_limit.py::hit()` (one `INSERT … ON CONFLICT`), `tests/test_tracking_rate_limit.py` **5** + `tests/test_tracking_tokens.py` **17**; QR issued in `backend/appointment/tracking.py`; printable QR token card on `frontend/pages/track/[token].js` (`window.print()`, `.pqt-qr`, `@media print` at `global.css:96`) | **TESTED** | Nothing on the item itself; a printer/paper decision is shared with MP-12 (§7.5) |
| **MP-26** | W5 server-side distribution API | **NOT IMPLEMENTED.** `distribution` matches **one prose line** (`frontend/lib/bangla-name-sense/dataset.js:23`, a licence note); no route, no service, no screen | **DEFERRED (P3, voice programme paused)** | The whole item, and it is meaningful only once MP-03/MP-04 have a live pack |
| **MP-27** | Analytics suite per the Blueprint | **NOT IMPLEMENTED.** `analytics` matches **3 prose lines only** — a docstring (`reports.py:7`), and two column comments (`models.py:685`, `:824`); no endpoint, no screen | **DEFERRED (PO-06)** | Not definable until the seven open product decisions are taken. **Scope warning:** BR §43 forbids clinical-performance analytics, so a future analytics suite must not be able to grade a doctor |
| **MP-28** | Unify i18n into `frontend/lib/i18n.js` | 173 page-local keys moved verbatim, 505 keys per language, 206 call sites converted, 9 runtime keys namespaced; `tests/i18n-coverage.test.mjs` 7 tests | **TESTED** | Nothing on the item |
| **MP-29** | Responsive, touch and a11y pass | 17 new tests; the keyboard reorder defect was **real and total** (`DataTable` never passed the row index) and is fixed; D-1 and D-2 closed; D-4 (UUID ordering) fixed | **TESTED** | Nothing recorded as outstanding |
| **MP-30** | Staff handoff | **NOT IMPLEMENTED as a distinct capability.** `handoff` → **0 hits**. PO-01 is closed and the plan defines the item as *verification of the existing handoff surfaces* (queue state, PQT, notifications) | **BLOCKED on live evidence** | Execute that verification against the running stack with a human in the loop — code may then be unnecessary, which only a real handoff trial can establish |
| **MP-31** | End-to-end acceptance run of MVP §11 gate + §12 demonstration script | The end-to-end journey is covered by tests (`tests/test_e2e.py`, **21 test functions**) — that is a *suite*, not the §12 script | **NOT EXECUTED — BLOCKED** | The §12 script against the live stack with an artefact per step and every §11 checkbox evidenced or explicitly unmet. **The stack is now reachable** (28 Nov); what is missing is a browser and an authorisation |
| **MP-32** | Demo rehearsal, twice, with the real personas, timed | Never held | **NOT EXECUTED — BLOCKED** | Two clean consecutive runs; every hesitation recorded; audibility confirmed by a human (B-8). Depends on MP-31 |
| **MP-33** | CI first green run, or a recorded BLOCKED | Workflow `.github/workflows/ci.yml` has two jobs; the recorded cause of the red frontend job — a committed `patients.js` predating the refactored test — is **removed at HEAD** (tokens present, 1 match each). Node pin: CI 22, local 24.12.0 | **BLOCKED on an observable CI run** | Push half **appears discharged** (§5.3); the remaining half is one run observed in the GitHub UI. The recorded diagnosis is an inference, not a green run |
| **MP-34** | Documentation truth-up: Limitations report `:12`, Feature Catalogue §H.1, plan index registration | `docs/demo/AMSDP_Limitations_Report_V1.0.md:23` carries the correction — *"'In-memory storage' is false of the current tree"* — the owner-controlled line `:12` is preserved by design | **IMPLEMENTED — awaiting acceptance** | Owner's review/acceptance, plus the two residual `in-memory` mentions (`:12` and `:90`) it cannot rewrite |
| **MP-35** | Display registry (`queue_displays` + `queue_display_doctors`, forward-only revision) | Two models + revision `d3f5a7b91c24`; `tests/test_seed_demo.py` **3 passed**. The outstanding "seed of two demo displays" is **now evidenced live**: `GET /api/v1/queue/displays` on the demo host returns `demo-disp-br1-cardio` and `demo-disp-br1-main`, matching `seed_demo.py:154,:168` | **TESTED** (seed outstanding item now closed by live observation) | A browser pass; nothing on the model |
| **MP-36** | Display resolution and server-side scope in the public route | `?display=<code>` resolver + SQL scope; unknown / cross-branch / cross-org / disabled all return 404 non-disclosing (`display.py:408`, `_scope_predicate`) | **TESTED** — `tests/test_multidisplay.py` **34 passed** (28 test functions, parametrised) | Browser pass (§14) |
| **MP-37** | Department scope and room label | Department resolved through `doctor_branches.room_id → facility_rooms.department_id` | **TESTED** | Browser pass; F-03b remains an *observed gap*, not a demonstrated defect |
| **MP-38** | Configured language and TV-scale presentation | Server returns `display.language`; the board uses it below `?lang=`; i18n strings verified in source (`dispScope…`, `dqdsNowServing`, bn+en). **The fix `1f16882` is in source at HEAD and NOT deployed** | **TESTED in source — FAILS on the running instance** | Rebuild/redeploy `3100` from a revision ≥ `1f16882` (the single highest-value action in the programme — §12), then the browser check. Two sub-checks (no cross-display bleed, no blank labels) cannot close while the queue is empty |
| **MP-39** | Display administration (`queue.display.manage`, list/create/patch, audit) | Three routes, capability inside `queue.*`, before/after audit; `frontend/pages/queue-displays.js` + `frontend/lib/displays.js` (carries the MP-45 field flags) | **TESTED** — `tests/test_display_admin.py` **13 passed** | A browser pass on the admin screen |
| **MP-40** | Multi-display demonstration and acceptance | **Never demonstrated.** No capture, no recording, no load output | **NOT EXECUTED — BLOCKED** | Two or more displays at different scopes and languages, a call, a cross-scope silence, a disabled display, six simulated pollers from one IP, stale/reconnect behaviour; AC-09 and AC-12 met by artefacts. Blocked upstream by MP-38's deployment |
| **MP-41** | Room-scoped displays (`scope_type='room'` + `room_id`) | CHECK-enforced scope; an empty room is empty, never "all" | **TESTED** | Browser pass |
| **MP-42** | Estimated waiting time from measured means (≥ 3 completions) else `AMSDP_AVG_SERVICE_MINUTES` | Implemented in the projection; label localised | **TESTED (payload)** | Rendering verified only in source — MP-38's deployed build blocks the DOM check |
| **MP-43** | Refresh on change: board version, weak `ETag`, `304` | `board_version` hash of the projection + `ETag`/`304`; **observed live** on the demo host: `ETag` + `max-age=10` honoured | **TESTED (API), with a live observation** | The page's no-re-render behaviour needs a browser |
| **MP-44** | Facility-local operational day on the display path | `operational_today(...)`; `date.today()` removed from the display path (`common/timeutil.py:26`); 2 discriminating tests incl. a pinned-clock rollover | **TESTED** | The live midnight observation (B-3); **F-03a** (fixtures using the host day) is a *test-side* defect, unremediated by design |
| **MP-45** | Facility-controlled public-display information (`show_room`, `show_estimated_wait`, `show_waiting_count`, `footer_text`) | Suppression enforced server-side — a switched-off field is **absent from the payload**, not merely hidden; admin flags in `lib/displays.js` / `queue-displays.js` | **TESTED (server-side)** | Browser pass on the admin controls |
| **MP-46** | Read-only enforcement + denial accounting (`405` + `Allow: GET`, `queue.display.denied`) | Shared denial machinery: one row per refusal, marker stripped, no duplicate `request.denied`, no PII attribution from a forged token; both display denial paths record capability + target id (`ffc3346`) | **TESTED** — `tests/test_denial_audit.py` **8 passed**, plus MP-39 coverage | **The domain row has never been produced on the live instance**: 0 `queue.display.denied` rows; all 78 `request.denied` rows are generic with no capability. Needs D-10's two measured denials |
| **MP-47** | Browser-based voice-pack upload (12 scoped areas U-01…U-12) | **PROPOSED**, not implemented — but a **basic upload surface already exists** (`frontend/pages/voice-packs.js`, `POST /api/v1/voice-packs`, 12 paths), so the remaining scope is auditioning, itemised error reporting, versioning and the nine owner decisions, **not transport** | **PROPOSED — REQUIRES RECONSIDERATION** of its greenfield framing | U-D1…U-D9, then the areas beyond plain upload |

### 4.3 Four readings that differ from the register's own words

| # | The register says | The tree/measurement says | Effect |
|---|---|---|---|
| 1 | MP-33: "ahead 5 and unpublished; push remains" (§22/§23) | `rev-list origin/hackathon-mvp..HEAD` = **0**; `origin/hackathon-mvp` is at `32ae59a` — the five OA-1 commits **are** in the tracking ref | The **push half is discharged** as far as this host can tell; only "one observable CI run" remains. A `fetch` is needed to confirm the remote itself |
| 2 | MP-26 / MP-27 "deferred" | Still deferred — and `analytics` / `distribution` return **0 product hits**, so there is no partial implementation to inherit | A future decision starts from zero (§11) |
| 3 | MP-35 "seed of two demo displays outstanding" | The demo host **serves** those two display ids | The item's last outstanding element closes by observation |
| 4 | MP-12 / MP-11 "deferred, nothing exists" | A **complete print mechanism** exists and is tested — on the patient tracking slip (§7) | MP-12 is *partially* implemented, and its remaining work is smaller than the register implies |

---

## 5. Counts — and how they relate to the register's tally

### 5.1 The set audited: 48 items

MP-01 … MP-46 (**46**) + MP-02b (**1**) + MP-47 (**1**) = **48**. MP-11 and MP-12 are inside MP-01…MP-46 and are
given their own sections here (§6, §7) because the owner asked for them by name and because the register had
parked them outside the executable queue.

### 5.2 By evidence grade — unchanged from the register's corrected tally

| Class | Count | Items |
|---|---:|---|
| **TESTED** (incl. MP-05, which is **VERIFIED** on a scratch database) | **28** | MP-02b, 05, 06, 07, 08, 10, 16, 17, 18, 19, 20, 22, 23, 24, 25, 28, 29, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46 |
| **PARTIAL** | **3** | MP-01, MP-02, MP-04 |
| **BLOCKED / NOT EXECUTED** | **6** | MP-03, MP-30, MP-31, MP-32, MP-33, MP-40 |
| **IMPLEMENTED — awaiting acceptance** | **1** | MP-34 |
| **SEQUENCED** (authorised after a clean rehearsal; not started) | **4** | MP-09, MP-13, MP-14, MP-15 |
| **DEFERRED** | **5** | MP-11, MP-12, MP-21, MP-26, MP-27 |
| **PROPOSED** | **1** | MP-47 |
| **ACCEPTED** | **0** | — |
| **Total** | **48** | |

### 5.3 By what the tree actually contains

| Reality | Count | Items |
|---|---:|---|
| **No product code at all** (search-proven, §9.1) | **10** | MP-09, MP-11, MP-13, MP-14, MP-15, MP-21, MP-26, MP-27, MP-30, MP-47 |
| **Partially present** — mechanism exists, the named surface does not | **1** | MP-12 |
| **Process / verification / documentation items** (no feature to build) | **8** | MP-01, MP-02, MP-02b, MP-31, MP-32, MP-33, MP-34, MP-40 |
| **Present and reachable** | **29** | MP-03, 04, 05, 06, 07, 08, 10, 16, 17, 18, 19, 20, 22, 23, 24, 25, 28, 29, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46 |
| **Total** | **48** | |

**The number that matters for planning is 11** — the ten absent features plus MP-12's missing staff-side surface.
Everything else is a *verification, inventory or deployment* act, not new product design (`MP-x`), and that
distinction is what §11's wave order is built on.

### 5.4 Where this audit disagrees with the register — stated plainly

| Item | Register | This audit | Why |
|---|---|---|---|
| MP-33's push half | outstanding | **appears discharged** (tracking ref at HEAD) | `rev-list` **0/0**; register §22/§23 predate the push |
| MP-35's seed element | outstanding | **closed by live observation** | the demo host serves both seed display ids |
| MP-12's implementation | deferred, nothing | **PARTIALLY IMPLEMENTED** (grade unchanged) | `track.pqt-*` print card + `window.print()` + `@media print` exist |
| MP-47's framing | greenfield PROPOSED | **PROPOSED, but transport already exists** | `voice-packs.js` + 12 live paths |
| MP-11's blocker | Q-6(c) room scope | **unchanged, and now the *only* blocker** | mode/scope design is decidable without room scope (§6.5) |

None of these is a promotion. Two of them (MP-35, MP-33) move *towards* closure; none moves towards ACCEPTED.

---

## 6. MP-11 — Token numbering modes: what exists, what is missing

MP-11 is the item the owner singled out. It is **not** a greenfield design exercise: a working, concurrency-safe
token allocator already exists and is the single authority for queue tokens. The gap is **configuration**
(both modes) and **scope** (beyond one doctor).

### 6.1 What the Business Rules require

`backend/common/queue_tokens.py:3` states the requirement in its own words: *"BR §24–§31: a queue token identifies
one patient for one doctor on one day, so the token must be issued exactly once."* Two modes are in scope for the
programme — **daily** (resets each operational day) and **continuous** (a single running series that does not reset)
— together with a scope choice (organisation / branch / doctor / room). The register's open question is **Q-6(c):
room scope**, and it is the only part of MP-11 that is genuinely undecided.

### 6.2 What the tree contains today — verified

| Element | Where | What it does |
|---|---|---|
| Atomic allocator | `common/queue_tokens.py:25-43` | `INSERT INTO queue_sequences (doctor_id, date, last_value) … ON CONFLICT (doctor_id, date) DO UPDATE SET last_value = last_value + 1 RETURNING last_value` — one statement, no read-then-write race |
| Token format | `common/queue_tokens.py:20-22` | `f"T-{doctor_id[:6].upper()}-{serial:03d}"` — hard-coded prefix, 3-digit zero-padded serial |
| Counter table | `common/models.py:948` `class QueueSequence`, `__tablename__ = "queue_sequences"` | `(doctor_id, date)` is the counter key |
| Migration | `alembic/versions/ccf34da72c1b_add_queue_sequences.py:24` | forward-only table creation |
| Call sites | `queuing/main.py:194` (queue service, used at `:327` and `:447`) and `appointment/main.py:1531` (scheduled check-in) | **exactly two producers**, both through the one allocator |
| Regression that motivated it | `queue_tokens.py:9-15` finding **SEQ4-TOKEN-P1** | check-in once used `count(*) + 1` and issued a duplicate live token for the same doctor/day — a patient-identification hazard on the DQD and printed slips |

That history matters for the roadmap: **any change to numbering modes must not reintroduce a second counter**.
The allocator's invariant — every enqueue allocates through `allocate_daily_token`, never through a table count — is
load-bearing and is already documented in the module docstring.

### 6.3 What is missing

| Gap | Evidence | Consequence |
|---|---|---|
| **Continuous mode** | the counter key is `(doctor_id, date)`; `date` is always supplied, and both call sites pass the operational day | a series that must not reset is **not expressible** — MP-11's second mode does not exist |
| **Scope other than per-doctor** | the counter key and the token string both key on `doctor_id` only (`queue_tokens.py:34`, `:22`) | org/branch/room-scoped numbering is not expressible; **Q-6(c)** stays open |
| **Configurable format** | prefix `T-` and width `03d` are literals | no per-facility prefix, no width control, no padding policy |
| **Mode is not data** | `\bpriority\b` → 0 hits; no numbering/facility-preference column anywhere; no settings screen | nothing can be switched per organisation without a schema change |
| **Reset policy beyond the date key** | reset is an emergent property of the key, not a policy | no "reset at a stated time", no manual reset, no carry-over |
| **Foreign keys on the counter** | `queue_sequences` is keyed by `doctor_id`/`date` only | a counter row outlives its doctor; there is no `organization_id` on the counter, so it is the one queue table **not** tenant-keyed |

Note on that last row, stated precisely: `QueueSequence` is `doctor_id` (PK, FK → `doctors.id`) + `date` (PK) +
`last_value` (`models.py:957-959`). Tenant isolation is therefore **indirect**, through the `doctors` row, not
absent — acceptable in practice, but it means an allocator change that ever accepts a caller-supplied
`doctor_id` without the existing scope checks would be the first place a cross-tenant bug could appear.

### 6.4 Structural risk that MP-11 must not make worse

`QueueEntry.token` is `String(50), nullable=False` with **no uniqueness constraint** (`models.py:925`; no
`UniqueConstraint` in the `QueueEntry` block). Token uniqueness today rests entirely on the allocator discipline
described above. Two consequences:

1. **A format change is safe; a second counter is not.** Any MP-11 implementation that adds, say, a room-scoped
   series must route through `allocate_daily_token` (generalised), never through a fresh `count(*)`.
2. **A cheap structural strengthening is available and is *not* part of MP-11**: a forward-only migration adding
   `UNIQUE (organization_id, doctor_id, date, token)` would make SEQ4-TOKEN-P1 *impossible* rather than *avoided*.
   It requires a duplicate pre-check across existing rows first, and a deliberate decision to fail an insert rather
   than accept a collision. This is offered as an option — it is **not** implemented and **not** in the register.
3. `String(50)` bounds any configurable format, including a per-facility prefix and a 4-digit serial.

### 6.5 The decisions MP-11 actually needs (none of them technical)

*Numbered `Q-11a…Q-11f`, not `D-…`: `D-1 … D-10` are already the register's defect identifiers, and a second meaning
for the same prefix would be exactly the kind of ambiguity this report exists to remove.*

| ID | Question | Why it must be answered first |
|---|---|---|
| **Q-11a** | Is the pilot's default **daily** or **continuous**? | decides whether the counter key keeps `date` at all |
| **Q-11b** | Resolve **Q-6(c)**: is numbering per doctor (today), per room, per branch, or per organisation? | decides the counter key *and* the token string; room scope pulls in `facility_rooms` |
| **Q-11c** | Does the `${doctor_id[:6]}` segment stay? Is the serial 3 digits, and what happens at 1000? | the demo already prints tokens; a change is visible to patients |
| **Q-11d** | In continuous mode, what — if anything — resets the series? | "continuous" is undefined until this is answered |
| **Q-11e** | Does a mode change apply to tokens already issued? | recommendation: **no** — an issued token is immutable; the change applies to subsequent allocations only |
| **Q-11f** | Must the printed slip (MP-12) and the DQD show the identical string? | recommendation: **yes**, one authority (`token_for`) feeding screen, slip and announcement |

### 6.6 What MP-11 would take, once §6.5 is answered

Small: a facility/organisation preference for `(mode, scope, prefix, width)`; a generalised allocator keyed on the
chosen scope; `token_for` reading prefix/width; one forward-only migration; tests for the counter under
concurrency in both modes; and a settings surface. The heavy part is **not** the code — it is Q-11b, because room
scope interacts with the room-scoped displays (MP-41) and with Q-6. Everything already in place — the atomic
upsert, the two call sites, the operational-day input — is reusable as-is. **Estimated effort: small, and it should
not be scheduled before the demo path is closed.**

---

## 7. MP-12 — Printable tokens for staff: what exists, what is missing

### 7.1 A complete print mechanism already exists — on the patient-facing page

| Element | Where | Detail |
|---|---|---|
| Print action | `frontend/pages/track/[token].js:77-82` | `function printCard()`, `window.print()` inside `try`, with the deliberate comment *"Print is a browser action, never a server one: the page already on screen is what comes out of the printer"* |
| Printable block | same file `:150-161` | `.pqt-print-block`, `<img className="pqt-qr">` from `/api/v1/track/{token}/qr`, token number, `pqtPrint` button, `pqtPrinted` confirmation state |
| Print stylesheet | `frontend/styles/global.css:96-103` | `@media print` resets background/shadow, **hides `button`, `nav`, `.dqds-lang`**, keeps `page-break-inside:avoid` on the block, sizes the QR at 120×120 |
| Privacy principle, already written down | `track/[token].js:12-14` | *"the print layout keeps the token and the QR and drops the screen-only furniture. Nothing printed here identifies the patient."* |

So the *mechanism* — a print-safe layout, a QR, a token string, a suppressed control set — is **implemented and
reachable**, and `tests/` cover the QR endpoint and the tracking page. MP-12's grade stays **DEFERRED** because the
feature the register asks for is *staff-issued* printing at the point of registration, and that surface does not
exist: there is no print control on the check-in / walk-in / queue screens, and no screen-issued slip at all.

### 7.2 Gap analysis

| MP-12 requirement | Status | Evidence |
|---|---|---|
| Print a token from the **staff** side (registration, check-in, walk-in) | **ABSENT** | measured: `\bprint\b` across `frontend/pages`, `components`, `lib` matches **one page only** — `track/[token].js` (plus one i18n key and one unrelated code comment). No staff surface has a print control |
| Slip content: token, doctor, department, room, branch, date/time | **ABSENT on a slip**; the same data is available in queue payloads | `room_payload` / queue entry payloads already carry doctor, room, branch (`queuing/main.py`) |
| Branding / footer | **PARTIAL** — `footer_text` exists for the **display** only (MP-45), not for a slip | `queue_displays.footer_text` |
| Paper size (thermal 58/80 mm vs A4) | **ABSENT** — no `@page`, no `58mm`/`80mm`/`thermal`/`A4` anywhere in product files (**0 hits**) | measured search, §9.1 |
| Server-side PDF generation | **ABSENT** — no `reportlab`/`weasyprint`/`pdfkit`/`jspdf`; the only `pdf` match is a comment about a renamed file (`doctor/profile.py:453`) | measured search |
| Print preview | **ABSENT** (browser print dialog only) | — |
| Reprint / reprint audit | **ABSENT** — printing writes no audit row and leaves no record | by inspection of the print handler: `setPrinted(true)` is local state only |
| i18n on the slip | **PARTIAL** — `pqtTitle`, `pqtPrint`, `pqtPrinted`, `pqtQrAlt`, `pqtPrintHint` are in `frontend/lib/i18n.js` (bn + en) | MP-28's unification |
| Token string authority | **PRESENT** — `common/queue_tokens.py::token_for` | must be the single source (§6.5 Q-11f) |

### 7.3 Decisions MP-12 needs

*Numbered `Q-12a…Q-12f`, same convention as §6.5.*

| ID | Question | Note |
|---|---|---|
| **Q-12a** | **Thermal roll (58/80 mm) or A4, or both?** | decides the entire layout approach; a thermal receipt and an A4 page are different documents |
| **Q-12b** | Does the staff slip carry the **patient name**, or token-only like the tracking card? | the existing precedent deliberately prints nothing that identifies the patient; reversing it is a product and privacy decision, not a styling one |
| **Q-12c** | Browser print only, or a server-rendered PDF for a fixed layout? | browser print needs no dependency and reuses §7.1; a PDF needs a new library and a new failure mode |
| **Q-12d** | What is on the slip beyond the token — doctor, department, room, date, time, footer, QR? | reuses data already in the queue payload |
| **Q-12e** | Is a reprint audited, and by whom? | a printed token is a physical artefact leaving the building; BR Part X's append-only rule suggests *yes* |
| **Q-12f** | Does the announcement (MP-03/MP-14) and the DQD use the identical string as the slip? | ties to Q-11f |

### 7.4 Reuse rather than rebuild

The honest roadmap position is that MP-12 is **~30% present**: print-safe CSS, a QR endpoint, a token authority and
localised strings all exist. The remaining work is a staff-facing slip route/component, a print button on the
check-in and walk-in surfaces, the field set from Q-12d, a paper decision (Q-12a) and — if Q-12e says yes — an audit
row. That is **small-to-medium**, and it is downstream of MP-11's Q-11c/Q-11f so that a printed token cannot
disagree with the screen.

### 7.5 One decision is shared with MP-25

MP-25 (tracking hardening) already ships a printable QR card for **patients**. MP-12 prints for **staff**. If Q-12a
is "thermal roll", both surfaces should share one print stylesheet and one paper width, or the programme will
maintain two incompatible print layouts. This is the only place where two register items are cheaper together than
apart.

---

## 8. Evidence detail — what this audit actually ran

### 8.1 Executed, with real results

| Act | Command / method | Result |
|---|---|---|
| Repository baseline | `git status -sb`, `git rev-parse HEAD`, `git rev-list --left-right --count origin/hackathon-mvp...HEAD`, `git log --oneline` | branch `hackathon-mvp`, HEAD `32ae59a`, **0 ahead / 0 behind**, nine commits since the audit baseline `fd4d365` |
| Document census | recursive listing of `docs/**/*.md` | **184** documents before this report, **185** after |
| Capability search set | 19 patterns over **178** non-test product files (§9.1) | hit counts recorded verbatim in §9.1; every non-zero hit opened and classified as *implementation* or *prose* |
| Frontend print census | `\bprint\b` over `frontend/pages`, `components`, `lib` | **one page** (`track/[token].js`) + one i18n key + one unrelated comment |
| Export census | `\bcsv\b`, `StreamingResponse`, `application/vnd`, `download` | **0 / 0 / 0** functional hits → no export capability of any form exists (§9.4) |
| Token authority read | `common/queue_tokens.py` (43 lines, read in full), `models.py:944-975`, call-site grep | allocator, format, counter key and **exactly two** producers (MP-11, §6.2) |
| Print mechanism read | `track/[token].js:12-14,77-82,147-161`, `global.css:96-103` | print block, `window.print()`, `@media print` (MP-12, §7.1) |
| Notification channel census | `whatsapp` (21 lines) opened and classified | WhatsApp/SMS are **real code paths with mock providers** (`common/notifications/providers.py:5`) |

**Scope reconciliation.** §2 of this report quoted *177* non-test product files from the opening sweep; the
re-measured count under the explicit scope defined in §9.1 is **178**. The difference is one file crossing the
`test_`-prefix boundary, not a change in the tree (HEAD is unchanged during this audit). §9.1's definition and
counts are authoritative for every figure in this report.

### 8.2 Not executed — and exactly what it blocks

No database was queried, no service was started, no test suite was run, and no browser was opened. That is a
deliberate boundary (§9 of `.clinerules`: write code and read evidence; do not spin up the stack on this host).
Consequences, stated as limits rather than excuses:

- **Nothing in this audit is VERIFIED by this audit.** Every TESTED claim is quoted from a recorded run, cited by
  test file and count. Where a grade says *VERIFIED*, a second artefact exists (a `psql` read-back, a live 200/404
  pair) — and it is named.
- **MP-01's `alembic_version`** could not be read without a credential the audit is not authorised to use (B-4).
- **MP-03 / MP-04 playback** could not be exercised: the pack library is empty, queue calling is off for the demo
  organisation, and this host has no audio output.
- **MP-31 / MP-32 / MP-40** cannot be executed at all from here: they require a browser, a human in the room, a
  timed rehearsal, and for MP-40 a second display at a different scope.
- **MP-38's deployment state** is world-readable from source (`1f16882` present at HEAD) but the *running* frontend
  has never been proven to include it — that needs one request against `3100` and a DOM check.

### 8.3 Live observations this audit inherits (not made here)

The following are quoted from the 28 Nov live checks recorded in
`docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md`, and are used above as evidence **only with
that attribution**:

1. `GET /api/v1/queue/displays` returned the two seeded display ids — closes MP-35's last outstanding element.
2. The public display endpoint returned a weak `ETag` and honoured `max-age=10` / `304` — MP-43's API half.
3. Audit rows on the live database: **78** `request.denied`, **0** `queue.display.denied` — MP-46's domain row has
   never been produced in reality.
4. Queue calling is switched off for the demo organisation and the voice-pack library is empty — MP-03's blocker.
5. The frontend on `3100` is older than `1f16882` — MP-38 fails on the running instance.

Any of these that a reader needs to rely on should be re-measured at the moment of use; they are observations, not
permanent facts, and they carry a date for that reason.

---

## 9. Gaps the register does not list

### 9.1 The published search pattern set (so anyone can re-run it)

**Scope definition** — reproduced exactly, because a search is only evidence if its scope is stated:

```
backend/**/*.py + frontend/**/*.{js,mjs,css}
  excluding:  **/node_modules/**, **/.next/**, **/tests/**,
              __pycache__, any path matching **/test_*, *.test.mjs
files in scope: 178        HEAD: 32ae59a
```

| # | Pattern | Hits | Classification of every hit |
|---:|---|---:|---|
| 1 | `\bpriority\b` | **0** | — MP-09 has no implementation of any kind |
| 2 | `numbering` | 1 | prose only — `frontend/lib/facility.js:10` (weekday-numbering comment) |
| 3 | `continuous` | **0** | MP-11's continuous mode is absent |
| 4 | `overbook` | 2 | prose only — `appointment/main.py:1408`, `:1444`, both on the guard that **prevents** it |
| 5 | `grace` | 3 | one constant + two comments, all in `common/notifications/hooks.py:36,37,118` |
| 6 | `cancellation_deadline` | **0** | MP-15 absent |
| 7 | `cutoff_minutes` | **0** | MP-15 absent |
| 8 | `cancel_window` | **0** | MP-15 absent |
| 9 | `subscription` | 1 | prose only — `announcements/controller.js:371` |
| 10 | `plan_expires` | **0** | MP-21 absent |
| 11 | `distribution` | 1 | prose only — `bangla-name-sense/dataset.js:23` (a licence note — see §9.2 item 5) |
| 12 | `analytics` | 3 | prose only — `reports.py:7`, `models.py:685`, `:824` |
| 13 | `handoff` | **0** | MP-30 has no code; it is a verification task |
| 14 | `thermal` | **0** | no paper concept anywhere |
| 15 | `@page` | **0** | no print page box declared |
| 16 | `reportlab` | **0** | no server-side PDF |
| 17 | `weasyprint` | **0** | no server-side PDF |
| 18 | `waitlist` | **0** | not a register item; recorded to show the search is live |
| 19 | `whatsapp` | **21** | **real implementation** — channels, org config, providers (mock), UI toggles |

Three further censuses, run separately and quoted in §7.2 and §9.4:

| Census | Scope | Result |
|---|---|---|
| `\bprint\b` | `frontend/pages`, `frontend/components`, `frontend/lib` | 1 page (`track/[token].js`), 1 i18n key (`i18n.js:861`), 1 unrelated comment (`operational-report.js:56`) |
| `\bcsv\b` / `StreamingResponse` / `application/vnd` | the 178-file scope | **0 / 0 / 0** |
| `walk_in_config` / `blocks` / `doctor_mobile\|mobile_policy` | `frontend/**/*.js` | **0 / 3 (all i18n "never blocks") / 0** |

**What the set proves and does not prove.** A zero hit is strong evidence of absence for a *named capability* —
you cannot implement priority assignment without the word or an equivalent column, and no equivalent column exists.
A non-zero hit is **not** evidence of implementation: of the **7** patterns that hit, **5 are pure prose**
(`numbering`, `overbook`, `subscription`, `distribution`, `analytics`), one is a reminder constant (`grace`), and only
### 9.2 Six gaps that are not rows in the register

**1. Nothing can leave the system.** There is no export of any kind — not CSV, not XLSX, not PDF (0 / 0 / 0 in §9.1).
The operational report (MP-23) and the queue history (MP-24) are screens only. For a hospital pilot this is a real
operational gap: a manager cannot send a day's figures to anyone, and an inspection cannot be answered from an
extract. It is **not** an MP item, so it has never been prioritised.

**2. The notification channels are simulated.** `common/notifications/providers.py:5` states it plainly: *"Real
WhatsApp/SMS delivery is blocked on product-owner approval (provider, …)"*. The whole apparatus — channel config,
per-organisation toggles, reminder hooks, provider health — is implemented and tested, and the UI even labels it
*"Mock only — no live WhatsApp/SMS provider is configured."* This is **honest**, not broken. The risk is a demo that
implies live messaging. It must stay in the Limitations report (§13.4).

**3. Three graded capabilities are unreachable from the UI.** MP-10 (walk-in policy), MP-16 (blocked periods) and
MP-17 (doctor-mobile policy) are all TESTED at the API, and **none has a screen** (`walk_in_config` → 0,
`doctor_mobile|mobile_policy` → 0, `blocks` → 0 functional hits in `frontend/**`). A capability that only a `curl`
call can reach is not usable by a receptionist, and it is not demonstrable to an evaluator. The register's grade is
defensible (the code is tested) but incomplete as a statement of readiness. **Recommendation: a settings surface is
worth more than any new feature in wave 3.**

**4. `QueueEntry.token` has no uniqueness constraint** (`models.py:925`) and `queue_sequences` carries no tenant
column (§6.4). Token uniqueness is a *discipline*, not a *constraint*. Cheap to harden; not in the register.

**5. The Bangla name dataset's licence is explicitly unresolved.** `frontend/lib/bangla-name-sense/dataset.js:23`
carries `license: 'UNCONFIRMED — provenance and redistribution rights must be confirmed before publishing'`. Any
shipped or demoed build that includes this dataset is distributing material whose rights are unconfirmed. This is a
**product/legal blocker**, it is already documented in the code, and it is not on any register — it should be an
owner decision before the next public demo, not after.

**6. Overbooking (MP-13) means weakening a tested invariant.** The F-04 capacity guard (`appointment/main.py:1408`,
`:1444`) *prevents* overbooking and is covered by tests. Implementing MP-13 is not "add a flag": it is a deliberate,
audited exception to a guard the suite currently asserts. The register lists MP-13 as sequenced but does not note that
its implementation **will require amending existing capacity tests** — a change that must be visible in review, never
silently.

### 9.3 The API-only settings surfaces, as a table

| Capability | Endpoint | Screen | Consequence |
|---|---|---|---|
| Walk-in policy (MP-10) | `walk_in_config` GET/PUT, 4 policies | **none** | reception cannot choose how walk-ins are placed |
| Blocked periods (MP-16) | `POST/GET/DELETE /schedules/{id}/blocks` | **none** | a doctor's leave cannot be entered by staff |
| Doctor-mobile duplicate policy (MP-17) | `GET/PATCH /orgs/{id}/doctor-mobile-policy` | **none** | an org admin cannot withdraw the uniqueness rule without an API client |
| Display administration (MP-39) | 3 routes | **present** (`queue-displays.js`) | this one *was* built with its screen — proof the gap is accidental, not architectural |

### 9.4 Export, specifically

No export capability exists for reports, queue history, audit, patients or appointments. The verification is
mechanical: `\bcsv\b` **0**, `StreamingResponse` **0**, `application/vnd` **0** across the 178-file scope. If the
programme wants one high-value, low-risk increment outside the register, **CSV export of the operational report is
the best candidate** — it touches no queue logic, no scheduling, no auth surface beyond the existing route guard, and
it converts a screen into a usable artefact.

---

## 10. What is missing, by kind of surface

Consolidated so a reviewer can see the shape of the remaining work rather than 48 separate judgements. Everything
below is **absent at HEAD** unless it says otherwise; proposed names are marked *proposed* and are not claims.

### 10.1 Screens that do not exist

| Screen | Needed by | Note |
|---|---|---|
| Staff-issued token slip + print control | MP-12 | print *mechanism* exists on the patient page only (§7) |
| Token-numbering settings | MP-11 | nothing to configure today |
| Walk-in policy settings | MP-10 | 4 tested policies, no UI (§9.3) |
| Blocked-periods editor | MP-16 | tested endpoints, no UI |
| Doctor-mobile policy toggle | MP-17 | tested endpoint, no UI |
| Priority control on the queue board | MP-09 | no column, no badge, no control |
| Overbooking configuration | MP-13 | none |
| No-show / grace configuration | MP-14 | none |
| Cancellation-deadline configuration | MP-15 | none |
| Subscription controls | MP-21 | none, and no model to control |
| Analytics | MP-27 | deferred by PO-06 |
| Voice-pack audition / itemised errors | MP-47 | plain upload exists |

### 10.2 Endpoints that do not exist

`PATCH /queue/{id}/priority` (*proposed*), numbering settings `GET/PATCH` (*proposed*), overbooking config, no-show
config, cancellation policy, subscription lifecycle, distribution (MP-26), analytics (MP-27), and **any export
endpoint for any resource** (§9.4). No print endpoint is required — print is a browser act by design
(`track/[token].js:77`).

### 10.3 Permissions that do not exist

Existing convention is dotted capabilities checked server-side (`queue.display.manage` is the model to copy; it is
enforced in `backend/common/permissions.py` + route guards). Absent, and therefore *proposed*:
`queue.priority.manage`, `queue.numbering.manage`, `appointment.overbook.manage`, `appointment.policy.manage`
(grace + cancellation), `org.subscription.manage`, `report.export`, `analytics.view`.

Two rules must hold for each of them, and they are already the project's rules — a UI that hides a button is not
authorisation (§3 non-negotiables), and a denial must be audited, not swallowed (MP-46's machinery is the template).

### 10.4 Audit events that do not exist

| Event (*proposed* naming) | For | Why it matters |
|---|---|---|
| `queue.priority_assigned` / `_removed` | MP-09 | priority changes the order patients are seen — the most audit-worthy act in a queue |
| `queue.numbering_changed` | MP-11 | changes what every subsequent patient is called |
| `appointment.overbooked` | MP-13 | an exception to a safety guard must name its reason and its author |
| `appointment.no_show_flagged` | MP-14 | a *potential* flag, never an automatic `NO_SHOW` — the distinction must be in the trail |
| `appointment.cancelled_late` | MP-15 | a restricted cancellation is a policy decision, not a plain cancel |
| `subscription.changed` / `_expired` | MP-21 | a tenant's access changing must be attributable |
| `queue.slip_printed` | MP-12, **only if Q-12e says yes** | a token leaving the building on paper |

MP-09's absence of an audit template is the sharpest of these: a priority system without an append-only record of who
raised whom is worse than no priority system.

### 10.5 Validation rules that do not exist

Bound reasons (overbooking, priority, block override — the last of which *does* exist and is the precedent: a
mandatory reason string), numeric bounds (overbook limits per doctor/schedule/date; grace minutes; cancellation
cutoff minutes), serial width bounds (MP-11's `:03d` vs `String(50)`), and a mandatory facility/doctor/schedule
scope on any overbooking allowance. The existing `override_block` handler is the pattern to copy: reason required,
recorded, audited.

### 10.6 Exports

None. See §9.4.

---

## 11. Prioritised implementation order

The order is not "cheapest first" and not "the owner's list order". It is **what makes the next verification
possible**, because this programme's binding constraint is evidence, not code (`28 TESTED, 0 ACCEPTED`).

### 11.1 Wave 0 — remove the blockers that cost nothing but a decision

| # | Action | Blocks | Effort |
|---|---|---|---|
| 0.1 | **Rebuild/redeploy the frontend on `3100` from a revision ≥ `1f16882`** | MP-38 fails on the running instance; MP-40 cannot start | minutes |
| 0.2 | Authorise one read of `alembic_version` (B-4) | MP-01 | minutes |
| 0.3 | Authorise the demo-database seed (B-1) **or** record it as permanently declined | MP-05's live half, MP-03's data | decision |
| 0.4 | Commit the 7 untracked docs + 3 modified files (§13.5) | the audit trail itself | minutes |

0.1 is the single highest-value act in this report: a shipped fix is currently invisible on the only running
system, and every display-related verification (MP-38, MP-40, part of MP-42) is blocked behind it.

### 11.2 Wave 1 — convert TESTED into VERIFIED (no new features)

MP-31 (§12 script against the live stack, one artefact per step) → MP-30 (handoff trial, human in the loop) →
MP-32 (two timed rehearsals) → MP-40 (multi-display demonstration, after 0.1) → MP-33 (observe one CI run) →
MP-34 (owner accepts the documentation truth-up). **No product code.** This wave is where ACCEPTED is earned.

### 11.3 Wave 2 — make the demo's own claims true (inventory and data, still no new features)

MP-03 needs a **published voice pack** and **queue calling switched on** for the demo organisation; MP-04 then needs
one pack taken through preview → publish → retire. Both are configuration and content, not development — but they
require an owner decision on *what the pack says* (language, wording, who records it, whether a synthetic voice is
acceptable for a demo). Until that decision exists, the announcement feature is code without a voice.

### 11.4 Wave 3 — make what already exists usable (small, high value)

1. **Settings screens for MP-10, MP-16, MP-17** — three tested capabilities that no human can currently reach (§9.3).
2. **CSV export of the operational report** — the highest-value increment outside the register (§9.4).
3. **MP-12 staff token slip**, after Q-12a…f; shares a stylesheet with MP-25's patient card (§7.5).
4. **MP-46's live denial evidence** (the register's **D-10**: two measured denials) — one `queue.display.denied` row, produced and read
   back, closes a security claim that is presently only a test.

### 11.5 Wave 4 — the sequenced product features, in dependency order

| Order | Item | Why here |
|---:|---|---|
| 1 | **MP-09 priority** | self-contained (column, route, capability, audit, badge); no other item depends on it; the audit event is the point of the feature |
| 2 | **MP-13 overbooking** | changes a tested safety guard; needs the owner's rule text and an amended test suite (§9.2 item 6) |
| 3 | **MP-14 no-show / grace** | depends on MP-13's date/limit vocabulary; must never auto-set `NO_SHOW` |
| 4 | **MP-15 cancellation deadline** | depends on MP-14's policy surface |
| 5 | **MP-11 numbering modes** | only after Q-11a…f; cheap to build, expensive to get wrong because tokens are printed and spoken |

### 11.6 Wave 5 — deferred until a decision exists

MP-21 (subscription, PO-07), MP-26 (distribution, voice programme paused), MP-27 (analytics, PO-06 — and bounded by
BR §43's prohibition on clinical-performance analytics), MP-47 (voice-pack upload beyond plain transport — and blocked
with MP-26 by the same programme pause).

### 11.7 The five work packages that carry most of the value

| WP | Objective | Contents | Depends on | Done when (evidence, not opinion) |
|---|---|---|---|---|
| **A** | Running system matches HEAD | rebuild `3100` from ≥ `1f16882`; one DOM check of the display page | an operator with deploy rights | the running display page shows the configured language and labels no longer render blank — captured |
| **B** | MVP §11 gate answered | execute the §12 script step by step against the live stack | A; browser; authorisation | every §11 checkbox has an artefact, or is explicitly recorded unmet with a reason (MP-31) |
| **C** | Existing capability becomes usable | settings screens for MP-10/16/17 + CSV export of the operational report | nothing | a receptionist/admin performs each setting in the browser; an exported file opens and matches the screen |
| **D** | Printed token for staff | staff slip + print control on check-in/walk-in, one paper decision shared with MP-25 | Q-12a…f, Q-11c/f | a slip is printed from the browser, carries the same token string as the DQD, and prints no PII if Q-12b says token-only |
| **E** | Priority, end to end | column + migration, capability, `PATCH`, audit before/after, badge in queue UI and on the DQD | PO-04 | a denial is audited, an assignment is audited with before/after, and the board reflects the new order |

---

## 12. Decisions the owner has to make

Grouped by who else is waiting on them. Existing identifiers are reused exactly (`B-n` = blocker, `PO-n` = product
decision, `Q-n` = open question); new ones are prefixed `PD-` so they cannot be confused with the register's list.

### 12.1 Decisions that release work already done

| ID | Decision | Releases | If deferred |
|---|---|---|---|
| **B-4** | authorise one read of `alembic_version` on the demo database | MP-01 → ACCEPTED | the migration state of the only running system stays unknown |
| **B-1** | authorise the demo-database seed, or decline it permanently | MP-05's live half | the demo's data provenance stays scratch-only |
| **PD-1** | a deploy window to rebuild the frontend from a revision ≥ `1f16882` | MP-38, MP-40, part of MP-42 | a shipped fix stays invisible; the display language regression persists on screen |
| **PD-2** | a browser session and authorisation to run the MVP §12 script | MP-31, then MP-32 | the §11 gate cannot be answered; nothing reaches ACCEPTED |
| **PD-3** | access to observe one CI run | MP-33 | CI stays "believed fixed", not green |
| **PD-4** | the register's **D-10** experiment: produce two measured denials | MP-46 | the domain denial row (`queue.display.denied`) never exists in reality |
| **PD-7** | commit the working tree (3 modified + 7 untracked docs) | this report's own audit trail (§13.5) | the audit's inputs remain uncommitted |

### 12.2 Product decisions that gate new work

| ID | Decision | Gates |
|---|---|---|
| **PO-04** | rule text for priority, overbooking, no-show and cancellation restriction | MP-09 (first), then MP-13 → MP-14 → MP-15 |
| **Q-6(c)** + **Q-11a/b** | numbering scope (doctor / room / branch / org) and the numbering mode pair | MP-11, and the room-scope half of the display story |
| **Q-11c/d/e** | token format, continuous-mode reset definition, retroactivity | MP-11 |
| **Q-12a/b/c** | paper size, whether the staff slip carries patient identity, browser-print vs PDF | MP-12 |
| **Q-12d/e** | slip field set and whether reprints are audited | MP-12 |
| **B-8** | a human confirming announcement audibility | MP-03, MP-04 |
| **PD-9** | the voice pack: what it says, in which language, recorded by whom, synthetic voice acceptable? | MP-03, MP-04 |
| **PO-06** | what "analytics" means, within BR §43's prohibition | MP-27 |
| **PO-07** | what "read-only" means per module on expiry | MP-21 |
| **PD-5** | the Bangla name dataset's unresolved licence (`dataset.js:23`) | shipping or publicly demoing that library |
| **PD-6** | whether CSV export of the operational report is wanted | the one high-value increment outside the register |
| **PD-8** | whether settings screens for MP-10/16/17 are in scope | three tested capabilities remaining unreachable |

**If only three decisions can be taken today: PD-1, PD-2, PD-9.** They unlock the most evidence per unit of owner
time: a redeploy, a browser run, and a voice pack. Everything else can wait a week without cost.

---

## 13. Risks and observations

### 13.1 The running system is older than the source — highest risk in the report

`1f16882` (display language fix) is at HEAD and **not** on the instance serving `3100`. A reviewer looking at the
product today sees a defect that has already been fixed. This is the classic evidence inversion: the code is right,
the demonstration is wrong, and no amount of further development changes what the evaluator sees.

### 13.2 28 TESTED, 0 ACCEPTED

The programme's constraint is not engineering capacity. It is that no item has been signed off, and several large
items (MP-31, MP-32, MP-40) are *verification acts that have never been performed*, not features that have never been
written. More code does not move this number; a browser, a human and an authorisation do.

### 13.3 Mock providers must never be demoed as live

Notification delivery is simulated by design (`providers.py:5`), and the UI says so. A demo script that promises
"the patient gets a WhatsApp" would be a false claim about a real capability. The Limitations report already covers
this; the demo script must too.

### 13.4 Residual documentation untruths are owner-controlled

`docs/demo/AMSDP_Limitations_Report_V1.0.md:12` and `:90` still say "in-memory storage", which is false of the
current tree; `:23` carries the correction but cannot rewrite the owner-controlled lines. This is a **known,
recorded, deliberate** residual — not an oversight — and it should be closed by the owner, not by an agent.

### 13.5 The audit's own inputs are uncommitted

At the time of writing, `git status` shows **3 modified** tracked files — `.clinerules`,
`docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — and **7
untracked** documents under `docs/`. Two consequences worth stating:

1. **The register's latest state exists only in the working tree.** Any conclusion in this report that depends on the
   register (§5.4, §11) is a conclusion about the *uncommitted* file. That is legitimate but it must be said, because
   a clone of `origin/hackathon-mvp` does not contain it.
2. **This report is itself one of the untracked files** until someone commits it. An uncommitted audit is an audit
   that can be lost by a single `git clean`. It is also, in practice, the most likely candidate for the destructive
   command `.clinerules` §9 forbids — which is exactly why it should be committed promptly with a message stating
   it is read-only analysis.

The `.clinerules` modification is a governance document carrying uncommitted changes; that is the owner's to review,
not an agent's to commit.

### 13.6 Node version drift between CI and this host

CI pins Node **22**; the local runtime is **24.12.0**. A locally green frontend suite is therefore not proof of a
green CI run — it is evidence about a different runtime. This is one more reason MP-33's grade cannot be lifted by
local work.

### 13.7 The demo's remaining checks depend on data, not code

Several sub-checks cannot close while the queue is empty and calling is off: the display's "no cross-display bleed"
and "no blank labels" observations (MP-38), the announcement audibility (MP-03), MP-40's call/quiet pair. These are
**data and configuration** dependencies. A programme that keeps writing code while the demo database is empty is
writing code nobody can see working.

---

## 14. Method and its limits

| # | Limit | Why it matters |
|---:|---|---|
| 1 | **Nothing was executed.** No DB, no service, no test run, no browser (§8.2). | every grade in this report is *inherited*. It can be wrong in the same way the source it quotes was wrong. |
| 2 | **Grades were not re-earned.** TESTED/VERIFIED are quoted with their run and count. | a quoted "16 passed" is a quote; the run happened, but not here. |
| 3 | **Search finds names, not behaviours.** | a capability implemented under entirely different vocabulary would be missed. Mitigation: every non-zero hit was opened and classified, and three structural reads (`queue_tokens.py`, the print block, the model block) were done line-by-line rather than by search. |
| 4 | **The register was taken as the definition of each item.** | if the register mis-scopes an item, this audit mis-measures it. §4.3 flags the four cases where the register's own words disagree with the tree. |
| 5 | **The Business Rules were used as cited, not read cover-to-cover this session.** | claims of the form "BR §43 forbids X" rest on the module docstring and the register's citation, not on a fresh full read. |
| 6 | **Observations are time-stamped.** | the live figures in §8.3 are 28 Nov; the git figures are HEAD `32ae59a`. Re-measure before relying. |
| 7 | **No independent second reader.** | by the project's own §7 standard, VERIFIED needs a second artefact. This report is a *single* artefact: it is analysis, and it does not verify anything. |
| 8 | **Document census counts `.md` files only.** | an unindexed `.docx`/`.pdf` in `docs/` would not appear in the 185. |

---

## 15. Governance and skill compliance

**Domains routed** (`.clinerules` §4): documentation reading/writing (§11/§12), audit and reporting
(`saas-observability.md` as adapted — redaction and denial recording), multi-tenant data and migrations (the
MP-11 counter analysis, §6.4), frontend surface analysis (§9.3), backend surface analysis (§10.2–§10.5),
authentication/permissions (§10.3).

**Documents read this session:** `docs/governance/AMSDP_Docs_Index_V1.0.md` (the index, first, as §12 requires);
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`; `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`;
`docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md`; the Business Rules index; `.clinerules`; plus
the source files cited by `file:line` throughout.

**Skills:** **none installed**. Per `.clinerules` §5 there are no skill packages in this workspace, so this task ran
on the governance documents and the routing table — stated here rather than implied otherwise.

**Non-negotiables observed:** no secret, token or credential was read into this report or quoted from it; no product
file was edited; no migration was created or applied; no destructive git command was run; the audit trail was not
touched; the cross-tenant semantics described (404-not-403) are reported as the code implements them, not changed.
Nothing in this report is ACCEPTED, and no item was re-graded upwards (`§5`, `§7` of the evidence standard).

**Placement:** this report is written to `docs/implementation/` under the `AMSDP_<Topic>_<Version>.md` convention. The
destination filename was checked before writing; the file did not previously exist, so nothing was overwritten and no
migration-manifest entry is required. The navigation index is updated in the same task, as §12 obliges.

**Evidence standard applied:** IMPLEMENTED = reachable code, evidenced by `file:line`. TESTED = a named test file with
a recorded pass count. VERIFIED = a second artefact (a `psql` read-back, a live 200/404 pair, a live API response),
named. ACCEPTED = **zero**. Nothing in this report claims otherwise.

