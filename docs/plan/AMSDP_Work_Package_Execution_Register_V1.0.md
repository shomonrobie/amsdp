# AMSDP — Work-Package Execution Register V1.0

**Status:** ACTIVE · **Maintained by:** executing agent, updated at the end of every work-package window ·
**Authoritative task list:** `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (as amended by
Appendix E, Amendment A-2). **This register does not create, renumber or re-scope tasks.** It records the
*execution state* of the tasks that have actually been worked, and the items that are waiting on a decision or on
access this host does not have.

**Written:** 24 November 2026, Windows development checkout (`E:\amsdp`).

---

## 1. What this register is, and what it is not

- **It is** the running state of the plan: which work packages are IMPLEMENTED, TESTED or VERIFIED, where the
  evidence lives, and what is blocked.
- **It is not** a second plan. Priorities, dependencies and estimates live in the master plan and are not
  restated here.
- **It is not evidence in itself.** Every row points at a log or a report that carries the evidence. A row here
  claiming TESTED without such a pointer is a defect in this register.
- **Evidence vocabulary** is the plan's own (§7 of `.clinerules`): IMPLEMENTED = code exists and is reachable;
  TESTED = named tests pass in this tree; VERIFIED = a second, independent artefact confirms it; ACCEPTED = the
  Product Owner has signed it. Nothing in this register is ACCEPTED.

---

## 2. Executed work packages

| Task | Scope actually executed | State | Evidence | Report |
|---|---|---|---|---|
| **MP-02** (prerequisite) | Whole-tree backend baseline on the scratch database, then the same tree again after the MP-05/06/07 changes | **TESTED** | baseline `791 passed, 0 failed in 745.12s` → `runs/backend-baseline-2026-11-24.log`; final **`796 passed, 0 failed in 816.87s`** → `runs/backend-final-2026-11-24.log`. 791 + 5 = 796 (3 MP-05 tests, 2 MP-06 tests); no test removed, no failure suppressed | — |
| **MP-05** | Demo seed: one `staff_doctor_assignments` row per demo staff account (doctor **and** assistant → `demo-dr-002`), and the demo queue written on the **facility** day, not the server day | **VERIFIED — scratch DB only** | `psql` read-back (`assistant\|demo-dr-002\|active\|demo-org-001`); `runs/evidence-mp05-verification.log`: own queue **200** (`waiting=3`, `Dr. Kamal Hossain`), another doctor's queue **404** for both accounts; 3 tests in `backend/tests/test_seed_demo.py`; suite green | `implementation/AMSDP_MP-05_…_V1.0.md` |
| **MP-06** | DQDS board reads the **facility** operational day (`operational_today` → `organizations.timezone`), not `date.today()` | **TESTED** | 2 tests in `backend/tests/test_dqds.py`; file alone **26 passed**; mutation with the defect restored **2 failed, 24 passed**, both failures being the day tests (`runs/evidence-mp06-mutation.log`); `display.py` restored byte-identically (SHA-256 `3F9FD047…95E73`) | `implementation/AMSDP_MP-06_…_V1.0.md` |
| **MP-07** | Dashboard **Waiting** tile bound exactly once (the double binding made one tile consume two payload fields) | **TESTED** | frontend suite baseline `360 tests / 356 pass / 2 fail / 2 skipped` → after `363 / 359 / 2 / 2` (arithmetic closes); mutation with the defect restored fails with `duplicate tile binding: scheduled, checked_in, checked_in, completed, cancelled, no_show — 5 !== 6` (`runs/evidence-mp07-mutation.log`); `dashboard.js` restored and hash-verified | `implementation/AMSDP_MP-07_…_V1.0.md` |
| **MP-08** | **Announcement-safe recall**, implemented as the owner's **option (a)**: an explicit `recall` action (`called → called`) that is *separate* from `call`, so a duplicated `call` is still refused 422 and still cannot announce twice | **TESTED** | 9 new tests in `backend/queuing/tests/test_queue.py::TestQueueRecall` (distinct `qce:` id + later index, two delivery rows, superseded event **409**, `queue.call` **and** `queue.recall` both audited, position/token/`position_history` unchanged, duplicate `call` still **422** after a recall, `recall` from `waiting` **422**, doctor without `queue.manage` **403**, doctor with `doctor_calling_enabled` **200 → `call_count == 2`**); 3 new tests in `backend/queuing/tests/test_queue_events.py`; whole backend suite **`808 passed, 0 failed in 756.71s`** (baseline 796 + 12); mutation (`"recall"` removed from `_TRANSITIONS["called"]`) → **`6 failed, 4 passed`**, restored byte-identically (SHA-256 `1315700B…736D` unchanged); frontend suite `373 / 369 / 2 / 2`, queue trio **55 passed**, both remaining reds still only the known Q-3 pair | `implementation/AMSDP_MP-08_…_V1.0.md` |
| **MP-10** | **Walk-in placement policy** (BR §25), moved from a per-request parameter to a **facility setting**, and the four policies made genuinely distinct: `end_of_queue` appends; `first_come` orders by a recorded `arrived_at`; `reserved_capacity` fills a real pool (count, or % of the doctor's published seats); `staff_placement` validates the position staff choose. New `GET`/`PUT /api/v1/orgs/{id}/walk-in-config` (read for staff, write for `org.manage`, platform-admin-only option set), audited `walk_in_config.updated` before/after, and a placement decision recorded inside `queue.enqueue` | **TESTED** | 38 new backend tests (15 `test_walk_in_placement.py`, 23 `test_walk_in_config.py`) + 6 rewritten in `test_queue.py::TestWalkInPolicies`; whole backend suite **`847 passed, 0 failed in 1292.53s`** (`runs/backend-mp10-2026-11-24.log`, 808 + 39); mutation (reserved-pool branch disabled) → **`2 failed, 13 passed`** (`runs/evidence-mp10-mutation.log`), restored byte-identically (SHA-256 `A59B61E7…3819` unchanged), module re-ran **15 passed**; frontend `383 / 379 / 2 / 2` (only the Q-3 pair red), MP-10 module **10 passed** | `implementation/AMSDP_MP-10_…_V1.0.md` |
| **MP-33** | **CI truth**: does a pipeline exist, has it ever been green, and what is the state of the current tip — recorded from the GitHub Actions API instead of asserted | **VERIFIED (state recorded)** | 28 `CI` runs exist, **4 green**; the most recent green is **run #5, 2026-11-14** (`https://github.com/shomonrobie/amsdp/actions/runs/43613057907`); the latest, **run #28, 2026-11-23**, is **red** with the **backend job green** (`Apply migrations` + full pytest) and the **frontend job red at step 6 `Run frontend tests`, exit 1**. Local equivalents run in this window: `alembic current` = `c4d8e2a91f60 (head)`, backend `847 passed`, `npm run build` **success**, `npm test` `383 / 379 / 2 / 2` | `implementation/AMSDP_MP-33_…_V1.0.md` |
| **MP-16** | **Blocked periods** (BR §15, gap-audit GAP-12/F-20 — the capability was **absent**, not broken): new `schedule_blocks` table (date range + optional window, reason, status, cancellation actor) with a forward-only idempotent migration; `POST`/`GET`/`DELETE /api/v1/schedules/{id}/blocks` (write = `schedule.manage`, read = branch-scoped staff, every write audited `schedule.blocked` / `schedule.block_cancelled`); `available-slots` publishes `blocked: true` + zero availability per slot plus `blocked_periods`/`blocked_slot_count`; `_guard_blocked` refuses bookings in create, **reschedule and transfer** with `blocked_period: …` (422), and the authorised exception is `override_block` gated on `schedule.manage` with a mandatory reason, audited as `appointment.block_override` in the booking's own transaction. One shared pure module (`common/schedule_blocks.py`) so the read and the write cannot disagree; an unreadable stored window degrades to whole-day instead of 500 | **TESTED** | 51 new tests (35 `scheduling/tests/test_schedule_blocks.py`, 16 `appointment/tests/test_blocked_booking.py`), targeted suites **`279 passed in 297.60s`** (`runs/backend-mp16-appt-sched.log`); mutation (`covers()` stops blocking a windowed period) → **`7 failed, 44 passed`** across **both** services (`runs/backend-mp16-mutation.log`), restored byte-identically (SHA-256 `691413D8…0332`); migration applied on the dev DB **and** as a whole chain on an empty scratch DB `amsdp_mp16_scratch`, second run **0** revisions (idempotent), schema read back from `pg_catalog` (16 columns, 3 indexes, `ck_block_dates_ordered` + 4 FKs); whole backend suite quoted in the report §4.4 — **`898 passed, 0 failed in 638.45s`** (`runs/backend-mp16-2026-11-24.log`, 847 + 51) | `implementation/AMSDP_MP-16_…_V1.0.md` |
| **MP-19** | **Staff and permission management UI** (GAP-17 / F-09 / F-06). The roster read-only screen was replaced by the full lifecycle: create, edit (display name, e-mail, mobile, language, **role**, **branch scope**, status), **capability grants** from the server's delegable catalogue with per-row grant/revoke and branch-scoped revocation, and **deactivate/reactivate as a two-step status change** (never a delete). The screen's rules were extracted to `frontend/lib/staff-policy.js` (`ROLE_LEVEL`, `grantableRoles`, `mayGrantCapabilities`, `needsBranch`, capability label keys, create pre-flight, roster filter) so they can be asserted without a browser; the page offers only roles strictly below the caller's and cannot grant beyond `DELEGABLE_CAPABILITIES`; a save sends only the fields that changed, so no audit row is written for a no-op. A leftover `getServerSideProps` stub was removed so the route prerenders like its neighbours. **No backend production file changed** — the API surface and every rule already existed | **TESTED (frontend) — backend suites UNRUN here** | 12 rule tests (`tests/staff-policy.test.mjs`) + 14 new wiring/mirror/i18n tests (`tests/staff-page.test.mjs`), both green — **26 passed**; frontend suite **`383 / 379 / 2 / 2` → `409 / 405 / 2 / 2`** (+26 tests, +26 passes — the two staff modules; the two reds are the pre-existing Q-3 pair, unchanged); mutation (branch scope removed from revoke, the D6 defect) → **`1 failed, 13 passed`**, `staff.js` restored **byte-identically** (SHA-256 `600BB633…9888`); `npm run build` **✓ Compiled successfully**, `/staff` 5.71 kB / 125 kB and now prerendered instead of `ƒ (Dynamic)`; every `t(…)` key proven present in **both** `bn` and `en`; `ROLE_LEVEL` and `CAPABILITY_LABEL_KEYS` pinned against `backend/common/permissions.py`. **Not run in this window:** the 31 identity tests (`test_staff_admin_surface.py` 15, `test_capability_grants.py` 16) — `py_compile` **OK**, `pytest` stops at collection because this Windows checkout has no reachable PostgreSQL; no browser/E2E harness exists | `implementation/AMSDP_MP-19_…_V1.0.md` |
| **MP-20** | **Doctor-assignment editor (multi-doctor for assistants)**, delivered inside the MP-19 edit dialog: one checkbox per active doctor (`staff-doctor-<id>`), saved as `doctor_ids` in the same `PATCH`, diffed against the row the server last sent so only a real change is sent. Grants and assignments are read per request (`common/auth.py`), so a revocation takes effect on the next request without reissuing a token; a cross-organization doctor is refused by the PATCH's own validation (404/422), not by the screen | **TESTED (client) — backend UNRUN here** | Covered by the same run and the same 26 green frontend tests (§4.3 items 4, 11 and the `assignedDoctorIds` fallback in `staff-policy.test.mjs`); the audit event `staff.doctor_assignment_changed` and the cross-org refusal are asserted by the 31 identity tests that **could not be executed on this host** — recorded as unrun, not as passing | `implementation/AMSDP_MP-19_…_V1.0.md` |
| **MP-17** | **Doctor mobile duplicate allowance** (BR §9.6–§9.8, GAP-13 / F-17). The uniqueness rule existed **twice**, inline in `create_doctor` and `update_doctor`, and had no switch at all — BR §9.7's platform-level allowance could not be granted. The rule now lives in one helper (`mobile_in_use` + `assert_mobile_available` in `doctor/profile.py`) that both write paths call, backed by a policy block in `organizations.config["doctor_mobile_policy"]` (`common/config.py`) and a new `GET`/`PATCH /api/v1/orgs/{id}/doctor-mobile-policy`: read for `doctor.manage`, write for `org.manage` **plus** `is_super_admin` → `403` for anyone else, audited `organization.doctor_mobile_policy.update` with before/after. Default is **unique**; a missing, non-dict or non-boolean block reads as unique; withdrawal is **prospective** (no doctor row is merged, deleted or deactivated). BR §9.8 is untouched by the switch: the lookup is org-scoped, so the same number stays free at another tenant either way. **No schema change, no migration, no frontend file** | **TESTED (policy + enforcement decision) — API tests UNRUN here** | 23 DB-free policy tests (`backend/tests/test_doctor_mobile_policy.py`) + 6 DB-free enforcement-decision tests (`backend/tests/test_doctor_mobile_enforcement.py`) → **`29 passed in 2.08s`**; negative control (`doctor_mobile_must_be_unique` mutated to `return False`) → **`23 failed, 6 passed`**, `common/config.py` restored **byte-identically** (SHA-256 `C4A667B7…FDF9`, re-run `29 passed`); `py_compile` **exit 0** on all six files; the 12 API tests in `doctor/tests/test_doctor_mobile_duplicates.py` **collect** (`12 tests collected in 2.40s`) but **did not run** — `5433` refused, the same environment blocker as O-1, so the `403` gate, the audit `before`/`after` and both cross-tenant cases stay unproven here | `implementation/AMSDP_MP-17_…_V1.0.md` |
| **MP-18** | **Schedule-edit audit** (BR Part X; *verify, implement if absent*). The `schedule.*` endpoints were already audited with before/after (owner decision Q5); the verification found the gap **elsewhere**: `scheduling/sessions.py::sync_slot_templates` rebuilds `schedules.slot_templates` — the projection `available-slots` and the calendar read — on **every** session create, edit and retire, so those three endpoints changed a **`schedules` row with no `schedule.*` audit event at all**. Fixed by routing all three through a new `audit_template_projection(...)`, which rebuilds the projection and records `schedule.templates_changed` against the **schedule's** id with `before`/`after` windows — only when the published windows or their capacity actually moved (a re-chamber or a duration tweak is recorded once, on the session). No other service writes `schedules`/`schedule_sessions` (searched). Existing event names, payloads and permissions unchanged | **TESTED (static guard + decision) — behavioural tests UNRUN here** | 13 DB-free tests (`backend/tests/test_schedule_audit_coverage.py`): the `windows_map` derivation (canonical key, default capacity, unusable templates skipped), the projection decision (one event on a move, **none** when unchanged), and an **AST guard** that fails if any write route in `scheduling/*.py` lacks an audit call with `after=`, or if anything but the helper calls `sync_slot_templates` → **`13 passed in 1.89s`**; negative control (a session path reverted to a bare `sync_slot_templates`) → **`1 failed, 12 passed`**, and notably the *route-level* guard stayed green — which is why the second guard exists; `sessions.py` restored **byte-identically** (`1541A5C8…1E33`) and re-run green; `py_compile` **exit 0**. **Not run here:** the 12 DB tests in `scheduling/tests/test_schedule_audit.py` (8 pre-existing + 4 new `TestScheduleProjectionAudit`) **collect** (`12 tests collected`) but cannot execute — no PostgreSQL on this host | `implementation/AMSDP_MP-18_…_V1.0.md` |
| **MP-28** | **Unified internationalization** (GAP-23 / F-59; the audit's "three i18n mechanisms" was accurate). The five screens that still translated through their own tables (`index`, `orgs`, `branches`, `patients`, `appointments`) each carried `const L = { bn: {...}, en: {...} }` plus a local `T()` and its own copy of the locale read. All **173** keys (8 / 7 / 9 / 15 / **134**) were moved **verbatim** into `frontend/lib/i18n.js` under per-screen namespaces (`home*`, `org*`, `brn*`, `pat*`, `apt*`); **206** literal call sites became `t('…')` and the **9** runtime-built keys in `appointments.js` (`REFUSAL_KEYS`, `typeLabelKey`, `typeBadgeKey`, the list view, the match banner) go through a six-line `aptKey` namespace helper so they cannot silently fall back. Five hard-coded English strings became keys (`createFailed`, `searchFailed`, `registerFailed`, `male`, `female`), `Cancel`/`Save`/`Loading...` now use the shared keys, the login toggle calls `setLocale`, and two duplicated `active`/`inactive` declarations were removed. **No page-local dictionary remains**; the dictionary holds **505 keys in each language**; **no schema change, no migration, no dependency** | **TESTED (frontend)** | New coverage suite `tests/i18n-coverage.test.mjs` — **7 tests, all green**: key parity (505 = 505, with a floor assertion so an emptied dictionary cannot pass), no empty/silent values, no duplicate declaration in either block, no page-local dictionary or translator anywhere in `pages/` + `components/`, every literal page key present in **both** languages (>250 references scanned), every runtime-built refusal/type key resolvable, unknown key returns itself. Negative control (one Bangla declaration renamed) → **2 tests red** with the exact missing key named, `lib/i18n.js` restored **byte-identically** (`E19FED20…4453`). Full suite `434/430/2/2` → **`441/437/2/2`** (+7, all pass; the two reds remain the Q-3 pair). `npm run build` **✓ Compiled successfully**, exit 0. Eight existing source-contract tests were re-pointed at the new mechanism, none deleted or loosened — report §6 lists each | `implementation/AMSDP_MP-28_Unified_Internationalization_Implementation_Report_V1.0.md` |
| **MP-01** (dependency verification) | **Prove the runtime — never re-apply an applied migration.** Read-only reconciliation from this host: live deployment **reachable** (`:8110`/`:3100` HTTP 200, `:5433` open, `:22` refused); **no live DB credential** (`POSTGRES_PASSWORD`/`AMSDP_DATABASE_URL` unset, `.env.local` holds API keys only; a connect attempt fails `fe_sendauth: no password supplied`), so the live `alembic_version` **cannot be read** and nothing was run against it. Static graph: **17 revisions, single head `b2e5c7d91a04`** — the plan's recorded live revision `c4d8e2a91f60` is **no longer head**, and this host cannot tell whether the live DB is one revision behind the tree or was migrated again. Also found the real PostgreSQL blocker: the database lives on **127.0.0.1:55432**, not 5432/5433/5434 | **BLOCKED (B-4)** — HTTP runtime proven, schema revision unproven | Commands and outputs quoted in the reconciliation report §1–§2; a **new isolated database** `amsdp_verify_2829` was created and the whole chain applied from empty to `b2e5c7d91a04 (head)`, exit 0 | `implementation/AMSDP_PostgreSQL_Verification_and_MP-01_Reconciliation_Report_V1.0.md` |
| **MP-22** | **Dashboard completion** (Blueprint §2; MP-07 successor). The screen was six figures and nothing else. It now carries a **branch selector** (fed by `GET /orgs/{id}/branches`, filtered through the new `lib/dashboard.js::selectableBranches` so a branch-scoped user is offered **only their own branch** — and an empty list, never "all", when it is absent), a **date selector** that is a real server question (`GET /api/v1/dashboard/today` gained a validated `date=YYYY-MM-DD`, **422** on anything else, defaulting to the facility's `operational_today` per BR §8), the six MP-07 tiles untouched, a **today's queue panel** (`queue_length`, `walk_ins`, per-doctor breakdown), **quick actions** (role-shaped navigation, not authority) and a **recent activity** panel reading `/api/v1/dashboard/audit` (unknown actions render as their own slug rather than disappearing). Response also reports `facility_today` so the screen can state which calendar the day belongs to. 13 i18n keys added in `bn` **and** `en` | **TESTED (frontend) — endpoint tests UNRUN here** | 15 new rule tests (`tests/dashboard-policy.test.mjs`) + 10 new source-contract tests (`tests/dashboard-page.test.mjs`) + MP-07's 3 tile guards still green → **`tests 28 · pass 28 · fail 0`**; frontend suite `409/405/2/2` → **`434/430/2/2`** (+25 tests, +25 passes; the two reds remain the Q-3 pair — dataset hash `6f69a0ef…7779` vs recorded `ac037c24…e51e`, and `calendar-render.test.mjs` failing to load); negative control (`selectableBranches` widened to every branch) → policy module **red** on the roster-mismatch case (expected `[]`, received both branches), `lib/dashboard.js` restored **byte-identically** (`9C20CF10…F335`) and re-ran **28/28**; `npm run build` **✓ Compiled successfully**, `/dashboard` prerendered, **6.6 kB / 99.8 kB**, exit 0 — after a first build that **failed** (`ReferenceError: user is not defined`, a declaration stranded outside the component by my own edit; disclosed in report §4.4). **Not run here:** the 6 new cases in `backend/tests/test_dashboard.py` (explicit day, `facility_today`, four unparseable inputs) — the module connects at import, so collection stops without PostgreSQL. **Blueprint §2 was not read line by line** (report O-2) | `implementation/AMSDP_MP-22_…_V1.0.md` |
| **WP-01** (Master Programme **W1.1 + W1.2**) | **90-day synthetic demo dataset** — specification, deterministic planner, CLI/writer and runbook. Three tenants, six branches, 15 rooms, 14 doctors, 48 weekday sessions including a **19:00–23:00** evening shift, 90 days of appointments at an exact **25 % per-organisation-day cancellation quota**, and queue entries covering all six anchor-day states. Tokens come only from `allocate_daily_token`, and a serial mismatch aborts the write. `--plan` opens no database; `--apply` demands `--confirm-write` and a scratch target; `--validate` is read-only; there is **no destructive path at all**, and a source-scanning test enforces that. | **W1.1 / W1.2 IMPLEMENTED + TESTED (SQLite scratch); no PostgreSQL apply; W1.3 not started** | 33 database-free plan tests + 15 SQLite-scratch writer tests = **50 passed in 19.61 s** (with the collection-purity guard); `--plan --anchor 2026-11-28` → 5 800 appointments, 1 450 cancelled = 25.0 %, 306 queue entries | `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`; runbook `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` |
| **WP-03** (Master Programme **W2.1 + W2.2**) | **Wave 2 verification where the code is verifiable without a server.** The evening shift is now tested rather than described: 19:00–23:00 publishes slots ending exactly at 23:00 for 15/20/30/45/60-minute durations, a 23:00 booking is outside the window, a Monday-only evening shift stays off Wednesday, a booking at 19:07 folds into 19:00, the shift recurs on ≥60 distinct days across the anchor, and local-vs-UTC date rollover is demonstrated for a western facility while the planner converts to UTC exactly once. The appointment lifecycle is asserted as a graph (every state reachable from `BOOKED`, four terminal states with no exits, nothing returns to `BOOKED`, cancellation refused after completion). Capacity release is tested against the real `common.capacity` on a scratch database: seats fill lowest-first, a full slot refuses, **a released seat is the only one that becomes re-sellable**, and a losing claim does not poison the caller's transaction. | **TESTED (database-free + SQLite scratch); service-level paths BLOCKED (B-5)** | **`24`** new tests in `tests/test_wave2_scheduling_window.py` + **`7`** in `tests/test_wave2_seat_allocation.py`; whole runnable set **`170 passed in 32.73 s`**; finding **F-W2-01** recorded (a window ending at `00:00` publishes nothing — pinned, not changed, because no approved rule needs one) | `docs/implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md` §3 |
| **WP-04** (Master Programme **W3.4 / MP-11**) | **Configurable token numbering — findings F-W1-01 and F-W1-03.** The prefix stopped being a derivation and became *configuration*: `resolve_numbering` validates `mode` / `scope` / `prefix` / per-doctor `doctor_prefixes` / `serial_width` and raises rather than falling back; `numbering_prefix` applies doctor → organization → historic derivation; `prefix_collisions` detects the F-W1-01 case and can check a *proposed* configuration; `token_for` gains an optional prefix and width whose defaults are **byte-identical**, so no issued token moves. `duplicate_tokens` is the read-only pre-check MP-11 demands before any UNIQUE index. The canonical allocator's SQL is untouched — one counter, one authority, no `COUNT(*)`. **Refused by name, never downgraded:** continuous mode (needs a migration) and room scope (deferred by DQD-002 / D-08). | **ADDRESSED + TESTED (F-W1-01); PRE-CHECK TESTED (F-W1-03); index and continuous mode DESIGNED, NOT IMPLEMENTED** | **`20`** new tests in `tests/test_token_numbering.py` — including all 14 synthetic doctors colliding on `SCN-DR` and a per-doctor map removing the collision, the allocator still issuing `(1, T-SCN-DR-001)` / `(2, T-SCN-DR-002)`, `queue_sequences.last_value` unaffected by configuration, a planted duplicate found, and the same string under two doctors *not* flagged. Whole runnable set **`170 passed in 32.73 s`** | `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md`; report §5 |
| **WP-07** (Master Programme **W4.2 / MP-16 screen**) | **Blocked-period settings screen.** The API already implemented BR §15 in full (`POST`/`GET`/`DELETE /api/v1/schedules/{id}/blocks`, `schedule.manage` on the two writes, `get_current_user` on the read, `MAX_BLOCK_DAYS = 366`, reason 3–200 chars, `doctor_id` copied from the schedule row, audit `schedule.blocked` / `schedule.block_cancelled` with before/after), so the screen is a mirror and not a second authority: the rules live in a React-free `frontend/lib/scheduling/blocks.js` (URL builders, date/window/reason validators, `readBlocks`, `schedulesFromSessions`, `pendingBlock`, `overlappingBlocks`, `pendingCancel`), and `frontend/pages/schedule-blocks.js` is branch → schedule → blocks, with a cancelled-history toggle, a create modal that **warns about overlap and still saves** (the service accepts overlaps as a union), and a cancel modal with an optional reason. **Three deliberate non-inventions, named not skipped:** no *edit* (there is no update route; a block is cancelled and re-created), *remove* means cancel (the row and its audit stay), and overlap is warned rather than refused because refusing would be a stricter rule than the server's. The body never carries `doctor_id` / `organization_id` / `branch_id`, and schedule ids come only from the branch's own `/sessions`, so neither a foreign doctor nor a foreign schedule can be named from the UI. Nav entry `/schedule-blocks` added; ~35 `blk*` keys added to the one i18n dictionary in **both** languages. **Found and repaired on the way:** `frontend/pages/queue-settings.js` was structurally broken on disk (mis-nested `setValue`, unclosed component, stray `};`) and the same brace/`return (` class of defect then hit the new page (`'import', and 'export' cannot be used outside of module code`) — a **closure regression guard** was added to the suite so a page that builds but renders nothing now fails a test | **IMPLEMENTED + TESTED (frontend rules + source contract + production build); nothing VERIFIED; backend tests BLOCKED (B-5)** | **24** tests in `frontend/tests/schedule-blocks.test.mjs` — including a test that **reads `backend/scheduling/blocks.py`** to prove the page mirrors `366 / 3 / 200` and the POST/GET/DELETE route shapes, and a body-scope test that fails if any scope field appears in a create body; frontend suite `560/558/0/2` → **`584 / 582 / 0 / 2`**; `npm run build` **Compiled successfully**, `/schedule-blocks` **4.19 kB / 140 kB**; `backend/scheduling/tests/test_schedule_blocks.py` (35) and `backend/appointment/tests/test_blocked_booking.py` (16) **collect but cannot run** — `1 warning, 35 errors in 89.46s` at setup, no reachable PostgreSQL, so the 403, the cross-tenant 404, the audit pair and "a blocked slot is refused at booking" stay unproven here | `docs/implementation/AMSDP_W4.2_Blocked_Periods_Screen_Report_V1.0.md` |
| **WP-06** (Master Programme **W4.1 / MP-10 screen**) | **Walk-in placement settings screen.** The API already implemented BR §25 in full, so the screen is a mirror and not a second authority: the options offered are the server's `allowed_walk_in_policies`, the reserve control appears only for `reserved_capacity` and is bounded by the server's `limits`, a save carries the **changed fields only** (a no-op writes no audit row), and the server's own refusal text is shown verbatim. The platform-only option set is never built by the screen; the organization comes from the token; `org.manage` gates the controls **and** the route. Two defects were caught by the tests before the screen shipped: a double-normalisation bug that made a no-op save look like a change, and a reserve value that was silently truncated from `2.5` to `2`. | **IMPLEMENTED + TESTED (frontend rules + source contract + production build); round trip UNVERIFIED — PostgreSQL BLOCKED (B-5)** | **14** tests in `tests/queue-settings.test.mjs`; frontend suite `546/544/2/2` → **`560 / 558 / 0 / 2`**; `npm run build` **Compiled successfully**, `/queue-settings` **1.25 kB**; the `PUT` 200/403 pair and the "setting is reflected in the walk-in workflow" step need a database and stay unproven | `docs/implementation/AMSDP_MP-10_WalkIn_Config_Screen_Implementation_Report_V1.0.md` |
| **WP-05** (Master Programme **W3.2 + W3.3 + W3.1**) | **Staff-side token slip and the complete QR workflow.** The slip is *derived*, never allocated: `queuing/slip.py` serves a read-only preview (`GET /api/v1/queue/{id}/slip`) and an audited print (`POST …/slip/print`) whose payload copies `queue_entries.token` byte-for-byte and reads the chamber from the **booking snapshot**. Print audit `queue.slip_printed` records actor, entry, token, layout and a reprint flag **derived from the append-only trail**. Identity is token-only **by construction** — the builder is never given a `Patient` row, the payload declares `identity.mode = token_only`, and `common/pii.identity_leaks` re-checks the finished payload. The QR is issued through `common.tracking_tokens` (the existing issuance code, extracted to one implementation) and rendered by `common.qr.qr_png`; the slip prints via the browser, in a 74 mm sheet with per-layout `@page` (80 mm thermal / A4), reusing `.pqt-print-block` / `.pqt-qr`. W3.3 collapsed four duplicated decisions into one each: the encoder, the URL builder (`tracking_url`), the servable predicate (`token_is_servable`) and the public payload (`public_payload`). **Finding F-W3-01 fixed**: the board and the patient page could name different "currently serving" patients (one called, one in consultation); both now use `common/queue_view.serving_entry`. **F-W3-02 open**: a doctor cannot issue a tracking QR (`appointment.modify`) — a product decision, not an invented capability. W3.1: closed-table transition tests, one allocator proven for both entry points, and `/queue-history` given the navigation entry it never had. | **IMPLEMENTED + TESTED (database-free + SQLite scratch + production build); nothing VERIFIED; PostgreSQL BLOCKED (B-5)** | **35** tests in `tests/test_queue_slip.py` + **28** in `tests/test_wave3_qr_workflow.py` + **19** in `tests/test_wave3_queue_lifecycle.py` = **82** new backend tests; runnable set **`252 passed in 25.26 s`** (170 + 82); **19** frontend tests in `tests/queue-slip.test.mjs`; frontend suite `527/525/2/2` → **`546 / 544 / 0 / 2`**; `npm run build` **compiled successfully**, `/slip/[entryId]` **2.93 kB** prerendered (after a first build that failed on my own misplaced `return`, disclosed in report §7.5). **Unrun here:** the two slip routes over HTTP, duplicate check-in over HTTP, the two-connection allocation race, the durable rate-limit bucket across workers, printer rendering and the phone-camera scan | `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md`; checklist `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` |
| **WP-02** (Master Programme **W1.1 close-out + W1.3**) | **Tenant-scoped demo accounts and role coverage.** The two open W1.1 items are closed: **35 synthetic staff accounts** derived from the spec (`org_admin` 3, `branch_admin` 6, `receptionist` 6, `assistant` 6, `doctor` 14; every doctor with an explicit `staff_doctor_assignments` row) and **12 `QueueDisplay` rows** — `branch`, `department`, `doctors` and `room` scopes × `bn`/`en`, with real `queue_display_doctors` membership. W1.3 delivered: five role journeys, **patient access only through the tracking-token flow** (no patient account exists), allowed **and** denied role tests, and a credential-safe operator guide. Passphrases are resolved at write time from `AMSDP_SCENARIO_PASSWORD_<ROLE>` and stored as bcrypt hashes only — the plan carries **no** credential, and the planner scans itself to prove it. `seed_demo.py` and its six deployed accounts are untouched. **No schema change, no migration, no frontend file, no service restart.** | **W1.1 closed; W1.3 IMPLEMENTED + TESTED (database-free + SQLite scratch); PostgreSQL BLOCKED (B-5)** | **`119 passed in 35.01 s`** = 49 database-free plan tests (+16) + 23 SQLite-scratch writer tests (+8) + **45 new role/tenant tests** + 2 collection-purity tests; `--plan --anchor 2026-11-28` → 35 accounts, 20 assignments, 12 boards (branch 3 / department 3 / doctors 3 / room 3; bn 6 / en 6), 6 memberships, 0 plan violations; the 5 800-appointment / 25.00 % shape is unchanged | `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md`; guide `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md` |
| **WP-08** (Master Programme **W4.3 / MP-17 screen**) | **Doctor mobile duplicate-policy settings screen.** MP-17 shipped the rule (`GET`/`PATCH /api/v1/orgs/{id}/doctor-mobile-policy`, read for `doctor.manage`, write for `org.manage` **plus** `is_super_admin`, audited `organization.doctor_mobile_policy.update`) with no screen, so the allowance could only be changed by hand. The screen is a mirror, not a second authority: the rules are a React-free `frontend/lib/doctors/mobile-policy.js` (`DEFAULT_ALLOW_DUPLICATE = false`, `POLICY_OPTIONS` unique/allow with hint keys, `policyPath`, `readView`, `draftFrom`, `pendingChanges`, `isDirty`, `buildUpdate`, `mayReadPolicy` / `mayChangePolicy`, `noticeKeyFor`), and `frontend/pages/doctor-mobile-policy.js` is one GET on mount, two radios, a save and a cancel. **The read rule comes from the server, never from the screen:** only a literal `true` counts as *allow* — a missing, non-object or non-boolean block reads as *unique*, mirroring `get_doctor_mobile_policy`, and the radio is *not* the authorization (a disabled input is a rendering, not a gate). **Two distinct refusals, named rather than merged:** no `doctor.manage` → the screen states it cannot read the rule and issues no request; can-read-cannot-change → radios disabled and BR §9.7 stated in the server's own terms. The PATCH body carries `allow_duplicate_mobile` and nothing else — no `organization_id`, no `updated_by`, no `updated_at` — and a save is offered only when the draft differs, so a no-op writes no audit row. The screen states in both languages that a change is **prospective** (no doctor row is created, merged or deleted; withdrawing the allowance leaves existing duplicates because appointments and audit reference them). Nav entry `/doctor-mobile-policy` added for `doctor.manage` / `org.manage`; **19** `dm*` keys in **both** `bn` and `en`. **Found and repaired on the way:** `frontend/tests/queue-settings.test.mjs` carried two stray `});` that had closed tests early, so its asserts were running as bare statements at file scope — repaired, and the closure guard extended to the new page | **IMPLEMENTED + TESTED (frontend rules + server mirror + source contract + production build); round trip UNVERIFIED — PostgreSQL BLOCKED (B-5)** | **22** tests in `tests/doctor-mobile-policy.test.mjs`, all green — including backend-mirror asserts read from `backend/doctor/profile.py` (the two route capabilities, the `only a platform administrator may change the doctor ` refusal, `"no changes supplied"`, the audit name/target/`before`/`after`, `updated_at`/`updated_by` set server-side, the org-scoped `require_org_access` check, and the absence of `data.organization_id`) and i18n parity (every used key present and non-empty in both languages); frontend suite **`606 / 604 / 0 / 2`** (`var/w43_fe_tests.txt`; 584 + 22); `npm run build` **Compiled successfully**, `/doctor-mobile-policy` **1.71 kB / 113 kB** (`var/w43_build.txt`). **Not run here:** the 12 API tests in `backend/tests/test_doctor_mobile_duplicates.py` and any live browser round trip — `5433`/`55432` unreachable, so the `403` gate, the audit `before`/`after` and the persisted `updated_at` stay unproven | `docs/implementation/AMSDP_W4.3_Doctor_Mobile_Policy_Screen_Report_V1.0.md` |
| **WP-09** (Master Programme **W4.4 / MP-23 export**) | **Operational report CSV export** (BR §43). The report was readable on screen and could not leave it. The figures are now **computed once** — `reports.py::_build_report` was extracted verbatim and both `GET /operational` and the new `GET /operational.csv` call it — and rendered by a new `appointment/report_export.py` (fixed `section,metric,key,value` header, UTF-8 **BOM** for Excel, RFC 4180 **CRLF**, `csv.writer` quoting, `safe_cell` neutralising `= + - @ TAB CR` after leading spaces and through a smuggled BOM, `None` as an **empty cell and never `0`**, whitelisted `download_filename` / `content_disposition`). The route adds **download headers only** — `no-store`, `nosniff` — and keeps `require_permission("appointment.read")`, the same five validated filters and the same 422s; **no `report.export` capability was invented**. The browser never assembles a file: `lib/report-export.js` rewrites `reportQuery()`'s own output into the file URL, reads the server's filename, maps each refusal to its own message and saves the server's blob verbatim, returning `false` when there is no document instead of claiming a download | **IMPLEMENTED + TESTED (DB-free backend, frontend, build) — the 21 API tests, the live figure comparison and the open-the-file check are BLOCKED (B-5) / NOT VERIFIED** | `backend/tests/test_report_export.py` — **`44 passed`** (`var/w44_be_tests.txt`; 0.08 s on the re-run), including an AST guard that fails if the CSV route grows a query of its own; **negative control** (`"@"` removed from `TRIGGER_CHARS`) → **`3 failed, 41 passed`**, restored byte-identically (SHA-256 `1D8AF8F2…76FB` before and after), re-ran **44 passed**; `frontend/tests/report-export.test.mjs` **21 passed**, and the full frontend suite **`627 / 625 / 0 / 2`** (from `606 / 604 / 0 / 2`, +21); `npm run build` **Compiled successfully**, `/reports` **7.71 kB / 128 kB** (`var/w44_build.txt`); an in-process `TestClient` run of the real route returned **200**, `text/csv; charset=utf-8`, `attachment; filename="amsdp-operational-report_2026-03-10.csv"`, `no-store`, `nosniff`, BOM, **51 CSV lines and 0 bare LF**, wrote `=1+1` as `'=1+1`, kept a Bangla booking source intact and an undefined average empty rather than `0`. **Not run:** `backend/tests/test_report_export_api.py` collects **21 tests** but every one errors at fixture setup (PostgreSQL unreachable) — BLOCKED, not passing | `implementation/AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md` |
| **WP-10** (Master Programme **W4.5 / MP-46 denial evidence**) | **Denial accounting, pinned where no database is needed.** MP-46's evidence requirements — how many rows per refusal, which fields, no duplicate generic row, and no credential or forged identity anywhere in them — are properties of two pure pieces: `common/denial_audit.denial_record` (payload construction from the **verified token's claims**, the method, a redacted path truncated to 200 characters, and an `x-request-id` truncated to 64 — nothing else from the request is read) and `DenialAuditMiddleware` (the single recording site, which strips its own `x-amsdp-denial-audit` marker and skips the generic row when a domain route already wrote one). A new `backend/tests/test_denial_audit_contract.py` pins both with **no session at all**, so the contract keeps its guard while **B-5** keeps the persistence half unrun. It also states, from source, what the live run must confirm: `_require_manage` runs **before** the tenant-scoped lookup, so a caller without `queue.display.manage` gets `403 "insufficient permissions"` whatever id it names, and a caller that holds it gets `404 "not found"` identically for missing, cross-branch and cross-tenant — and `_denied` writes its row **before** raising, so a refusal cannot outrun its row. **No production code change, no schema change, no migration, no frontend change; `common/denial_audit.py` was mutated twice for negative control and restored byte-identically (SHA-256 `8F7C6847…DA770`, `git status` clean)** | **IMPLEMENTED + TESTED (contract, database-free) — live denial evidence PENDING (D-10 authorisation) and the persistence half BLOCKED (B-5); NOT VERIFIED** | `backend/tests/test_denial_audit_contract.py` — **`18 passed`** (`var/w45_denial_contract.txt`): one row per refusal, two refusals two rows, 200/500 none, a domain-marked denial **zero** generic rows, the marker header absent from the response, `401` logged instead of stored, the payload key set asserted **exactly**, and no token/cookie/query-string/PII in any row — including **no row at all** for a missing token, a non-JWT, an expired token or a **forged signature**; negative controls: marker suppression removed → `1 failed, 17 passed` (`var/w45_mutation1.txt`), path redaction disabled → `1 failed, 17 passed` (`var/w45_mutation2.txt`) | `testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md`; `implementation/AMSDP_W4.5_MP46_Denial_Evidence_Contract_Report_V1.0.md` |
| **WP-11** (Master Programme **W5.1 / MP-09**) | **Priority management** (BR §28) implemented end to end without inventing a permission or a second ordering authority. State is five additive columns on `queue_entries` (`priority_level` 0/1 — **not** a severity scale, §28.5; `priority_reason` bounded 3–200; `priority_set_at`/`_by`; append-only `priority_history`). Ordering is still `position`: under the facility policy `front_of_queue` (default) an assignment moves the row to the **end of the existing priority block** through the ordinary path — `position_history` plus one `queue.reposition` audit row per moved row — and under `flag_only` it moves nobody; **removal never moves the patient** (§27.4/§27.6). One route `POST /api/v1/queue/{entry_id}/priority` (`assign`/`remove`, bounded single-line reason) answering 403 → 404 → 422 in that order, with `queue.priority.assign`/`.remove` audit rows carrying actor, role, reason and before/after `{priority_level, priority_reason, position}`, and `queue.priority.denied` for every refusal (one row, `X-AMSDP-Denial-Audit`). Capability is the matrix's **`queue.reorder`**, decided inside the route before the lookup; **no new capability, no matrix edit**. Facility policy read through `get_priority_policy` (never raises, never widens) and written on the existing queue-policy `PUT` (`org.manage`, audited). Frontend: a Priority badge and a `requireReason` toggle gated on `can('queue.reorder')`, plus the policy radios on `/queue-settings`; 21 i18n keys in both languages. The public board is deliberately **unchanged** — it reads `position` and publishes no clinical flag | **IMPLEMENTED + TESTED (contract, database-free) — 27 behavioural tests BLOCKED (B-5); NOT VERIFIED** | `backend/tests/test_queue_priority_contract.py` — **`46 passed in 1.54 s`** (`var/w51_contract_tests.txt`): action parsing, the bounded reason (incl. Bangla, CR/LF/TAB), the insertion point, `plan_move` on a **gapped** queue (unique, order-preserving), the payload, the role matrix answering yes/no and that **no capability contains "priority"**, the policy fallbacks, exactly one route, "orders by position and nothing else", the five columns and the migration's `f2c8d1a4b907 → e1b7c4a9d236` idempotent chain. `backend/tests/test_queue_priority.py` — **`27 errors in 88.50 s`**, every one at fixture setup, `postgresql+psycopg2://amsdp@127.0.0.1:5433 … Connection refused` (`var/w51_db_tests.txt`) — BLOCKED, not skipped. `tests/test_queue_priority_contract.py tests/test_denial_audit_contract.py` → **`64 passed`**; `tests/ --collect-only` → **`781 collected`**. Frontend `tests/queue-priority.test.mjs` **12 passed**; whole suite **`639 / 637 / 0 / 2`**; `npm run build` **Compiled successfully**, `/queue` 20.2 kB / 155 kB, `/queue-settings` 3.04 kB / 115 kB. **Not applied:** the migration; **not run:** any browser session, service start, deploy, commit or push | `implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md` |
| **WP-12** (Master Programme **W5.2 / MP-13**) | **Controlled overbooking** (BR §22) implemented as the approved rule it already was — *not* as a new policy. BR §22 is eight explicit clauses (configurable and disabled by default; facility limits within platform limits; scoped by doctor/schedule/date/branch/model; only authorised users; reason + audit; normal capacity distinguishable from additional; no tenant bypass; clear refusal), reinforced by **§17.4** ("unless authorized overbooking applies") and **§23.7–8/§51** (atomic capacity, concurrency-safe). Design: `limit = capacity + allowance` is handed to the *existing* seat guarantee, so `slot_allocations`' `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)` still refuses two racing transactions — the guard is **extended, never skipped**, and with no policy configured it answers the identical `slot_full` sentence it always did (existing capacity tests untouched). New capability **`appointment.overbook`** required **no matrix edit**: receptionist/doctor/assistant hold explicit capabilities only, so the people who book cannot overbook, while `branch_admin`/`org_admin`/`super_admin` (who configure the limit per §22.2) hold `appointment.*` — the split the rule assumes, asserted by contract tests and deliberately **not** added to `DELEGABLE_CAPABILITIES` (**O-W5.2-1**). Two additive columns (`is_overbook` `NOT NULL DEFAULT false`, `overbook_reason` 200) + migration `b8e4c1a7d930` on the W5.1 head `f2c8d1a4b907`; one `appointment.overbooked` audit event per act with actor, role, reason and `before {normal_capacity, booked, allowance, scope}` / `after {seat, limit, extra_used, allowance_remaining, path}`. Enforced identically on **booking, reschedule and transfer** through one gate → plan → record trio, with the allowance always read from the organization's policy, never from the request; the capability is decided **before** any lookup. Policy written on the existing audited `GET`/`PUT /orgs/{id}/appointment-config` (`org.manage`), bounded `1..5`, validated against this tenant's own doctors/branches, with a **merge hazard found and closed**: a later `unscheduled_daily_limit` write would have erased the overbooking policy | **IMPLEMENTED + TESTED (contract, database-free) — 33 behavioural tests BLOCKED (B-5); NOT VERIFIED** | `backend/tests/test_overbooking_contract.py` — **`54 passed in 0.74 s`**: defaults and bounds, eleven malformed blocks, four scope dimensions, `limit = capacity + allowance` over a matrix, a simulated 20-request race filling exactly `capacity + allowance` seats, the capability matrix, the three §22.8 refusals, the three routes' wiring, the unchanged `slot_full` text, model + migration chain; **two real defects found by the tests and fixed** (a corrupt config block raised `AttributeError`; a malformed date bound was silently treated as *no* bound — both now fail closed). `test_overbooking_api.py` **`33 errors in 81.91 s`**, all at fixture setup (`127.0.0.1:5433`), **BLOCKED (B-5)**. W5.1 + W4.5 contracts re-ran green alongside (**`118 passed`**); `--collect-only` over `backend/tests` + `backend/appointment/tests` → **`1050 collected`**. Frontend `tests/overbooking-refusal.test.mjs` **6 passed**; whole suite **`645 / 643 / 0 / 2`** (one existing refusal-code count raised 17 → 20 with the reason written into the test); `npm run build` **Compiled successfully** (`var/w52_*`). Route probe (no database): all three surfaces **`401`** | `docs/implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md` |
| **WP-13** (Master Programme **W5.3 / MP-14 + W5.4 / MP-15**) | **No-show grace and the cancellation deadline** — two rules about *time*, implemented together because they share one policy block, one module pattern and one hazard. BR §20/§21 and §19 are already explicit, so nothing was invented. Two pure modules that **cannot change a status**: `appointment/attendance.py` (`evaluate` at any boundary minute, `inapplicable_reason` → `closed`/`present`/`no_slot`, two refusals) and `appointment/cancellation.py` (`evaluate`, `late_message`). The indication is **computed from the stored row, the configured grace and the facility clock**, never stored — which is what makes BR §20.3 (never assert a patient failed to attend) structural: the only writer of `NO_SHOW` is the staff route, asserted in the tree. `POST …/no-show` keeps `appointment.modify` (BR §20.4's "authorised staff" — **no new capability invented**) + reason, and now refuses `no_show_too_early` before the grace and `no_show_not_applicable` for a present/closed/no-slot record. `POST …/cancel` keeps its two requirements and adds §19.4's elevated permission **inside a configured deadline only** — `appointment.cancel_late`, held by the administrative roles via `appointment.*`, **no matrix edit**, not delegable (O-W5.4-1); with no deadline (the default, `0`) BR §19.8 keeps today's behaviour. New `GET …/attendance` returns the indication with its graces plus `no_show_confirmation {actor, at, reason}` read from `status_history`. `_apply_status_transition(detail=)` takes **server-computed** numbers and `AppointmentStatusUpdate` has no `detail` field, so a body cannot write to the append-only trail; `_write_status`/`_finish_status_change` keep F-07's single write. Three policy keys on the existing audited endpoint (grace 15, late grace **0** per §21.6, cutoff **0** per §19.8) with all four policy groups written every time — W5.2's erasure hazard extended and closed | **IMPLEMENTED + TESTED (contract, database-free) — 17 behavioural tests BLOCKED (B-5); NOT VERIFIED** | `backend/tests/test_attendance_cancellation_contract.py` — **`42 passed`**: every boundary asserted exactly (including *at* the grace and *at* the cutoff), present/closed/no-slot, timezone-aware-`now` equivalence, malformed config, capability matrix, and the structural guarantees (one `NO_SHOW` writer, no `detail` on the model, both gates carrying their numbers). Four contract suites together **`160 passed in 1.88 s`** (`var/w53_contract_tests.txt`). `test_attendance_cancellation_api.py` **`17 errors in 43.74 s`**, all at fixture setup (`127.0.0.1:5433`), **BLOCKED (B-5)**. **Two defects found by the tests and fixed:** a negative overdue clamped to zero made a patient "late" *before* their appointment under a zero late grace; and the cutoff boundary was under-specified until a test forced it (now: *at* the cutoff is ordinary, one minute nearer is late). Frontend `tests/attendance-refusal.test.mjs` **4 passed**; whole suite **`649 / 647 / 0 / 2`** (count guard 20 → 23, reason recorded); `npm run build` **Compiled successfully**; route probe **`401`** on all four surfaces | `docs/implementation/AMSDP_W5.3_W5.4_MP14_MP15_Attendance_And_Cancellation_Report_V1.0.md` |
| **WP-14** (Master Programme **W6.1 / MP-04**) | **Voice-pack audition — the operation that was a label.** Inspection first: upload validation (itemised `422 {problems[]}`), `validate → submit → approve → reject → publish → retire` (one audit action per step, approval `platform.admin` only), versioning (unique `(org, language, voice_name, version)`, `next_version`, `409` on overwrite), platform/organization scoping (non-disclosing `404`), Bangla/English assets, and the queue call → per-entry announcement claim (server `call_event_id`) were **already complete**. The gap was **audition**: `GET …/preview` returns a descriptor and no sound, while the button was already labelled *Audition*. The blocker is technical and was documented rather than worked around: the asset route is Bearer-authenticated, so `<audio src>` would be `401` — the bytes are fetched with the caller's own header and played from an object URL revoked on every exit. New `frontend/lib/voice-pack-audition.js` (**13 199 B / 382 lines**, pure: `auditionPath` with `SEGMENT_RE` parity against `voice_pack_policy.SAFE_SEGMENT_RE`, `auditionClips`, `createAuditionController` with single-flight + `BUSY` + stop-cancels-the-fetch), `components/voice-packs/PackAudition.js` (**6 663 B / 167 lines**, controller created after mount, honest "not proof of audibility" sentence), 14 i18n keys in both languages. **Backend unchanged.** The terminal still speaks the bundled catalogue, not the published/configured pack — raised as **O-W6.1-3** with the prefetch-vs-per-call decision, not half-wired | **IMPLEMENTED + TESTED (frontend rules + source contract + production build) — audibility PENDING, NOT VERIFIED, NOT ACCEPTED** | `tests/voice-pack-audition.test.mjs` — **25 passed** (`var/w61_audition_tests.txt`); frontend suite `649 / 647 / 0 / 2` → **`674 / 672 / 0 / 2`**; `npm run build` **Compiled successfully**, `/voice-packs` **10.2 kB / 132 kB**; `test_voice_pack_policy.py` **`50 passed in 0.13 s`**; `test_voice_packs_api.py` **BLOCKED (B-5)** | `docs/implementation/AMSDP_W6.1_MP04_Voice_Pack_Audition_Report_V1.0.md` |
| **WP-15** (Master Programme **W6.2 / MP-47**) | **The version history nobody could see.** `policy.versions_of` existed and was unit-tested with **no consumer**, so `v1 published` and `v2 draft` rendered as two unrelated packs, the rollback target was invisible, and the number the next upload would take was a guess that could `409`. New read-only `GET /api/v1/voice-packs/{pack_id}/versions` (`voice_packs.py` **34 376 B / 772 lines**): family = the **unique-constraint tuple**, `_visible_or_404` first, `org.read` (the capability the library list already requires — **no new capability**), `policy.versions_of` + `policy.next_version` + `policy.check_selectable` per caller, and **no `commit`, no audit write** (a read must not touch the trail). Frontend: `versionRows(history, selectedId)` in `lib/voice-pack-admin.js` (**15 366 B / 398 lines**) orders newest-first, labels from server flags, and documents its one fallback (an older server without `current` → the id on screen); `VersionList` in `pages/voice-packs.js` (**25 878 B / 637 lines**) renders history + next version; the history is a **second independent read** whose failure cannot hide the pack. Scope deliberately not duplicated: no upload form (O-W6.1-2), no second rollback button (O-W6.2-1) | **IMPLEMENTED + TESTED (frontend rules + source contract + production build) — route UNVERIFIED (B-5), NOT ACCEPTED** | `tests/voice-pack-versions.test.mjs` — **12 passed** (`var/w62_versions_tests.txt`); frontend suite **`686 / 684 / 0 / 2`** (+12); `npm run build` **Compiled successfully**, `/voice-packs` **10.6 kB / 133 kB**; `test_voice_pack_policy.py` **50 passed** | `docs/implementation/AMSDP_W6.2_MP47_Voice_Pack_Version_History_Report_V1.0.md` |
| **WP-16** (Master Programme **W6.3 / MP-30**) | **Handoff: verification, and deliberately no code.** MP-30 is defined by PO-01 (`AMSDP_Phase_Model_V1.1.md`) as verification of the existing handoff surfaces with **no new clinical feature**, so the window inspected four surfaces and wrote nothing: front desk → clinician (`queuing/main.py` `_TRANSITIONS`/`ACTIVE_STATUSES`), call identity → announcement (`queuing/events.py`, `queuing/announcements.py` claim), clinician → patient on wall **and** phone from one rule (`common/queue_view.serving_entry` imported by both `queuing/display.py` and `appointment/tracking.py` — F-W3-01 already closed), and the async notification handoff (`common/notifications/*`, platform allow-list default **`mock`**, so nothing leaves the host without authorisation). **No missing behaviour was demonstrated**, so W6.3's "implement only for a demonstrated gap" produced no change; the one real gap found in Wave 6 is in the announcement *content* path (**O-W6.1-3**), not the handoff path | **VERIFIED BY INSPECTION + CONTRACT TESTS — live round trip BLOCKED (B-5), human handoff trial PENDING, NOT ACCEPTED** | `queuing/tests/test_queue_events.py` **`16 passed in 0.03 s`**; `tests/test_tracking_tokens.py` **17 errors** and `tests/test_tracking_rate_limit.py` **5 failed**, every one a PostgreSQL refusal at `127.0.0.1:5433` (`var/w63_handoff_tests.txt`); frontend queue/board/tracking contracts inside **`686 / 684 / 0 / 2`** | `docs/implementation/AMSDP_W6.3_MP30_Handoff_Verification_Report_V1.0.md` |











**ENVIRONMENT CORRECTION, 2026-11-28 (WP-01 window) — `55432` is listening but not
answering.** The note below records that port `55432` answered for an earlier window.
On this host today the socket still **accepts** a TCP connection but the PostgreSQL
handshake never completes (`psycopg2`: `connection to server at "127.0.0.1", port 55432
failed: timeout expired`, with `connect_timeout=4`), and `5432`/`5433`/`5434` are closed.
That is what a stale port-forward with no live backend looks like. **Consequence for
WP-01:** the 90-day synthetic dataset was proven against an **in-memory SQLite scratch
database**, not PostgreSQL, and no row of it is graded VERIFIED. Do not treat a
successful socket probe as evidence that a database is usable.

**Why MP-05 is VERIFIED and MP-06/MP-07 are not.** MP-05 has a second, independent artefact: rows read back
from the database *and* a live HTTP `200`/`404` pair produced by the app's own client against that database.
MP-06 and MP-07 have discriminating tests and mutation evidence but no independent observation of the deployed
system, so they stop at TESTED. Nothing here is upgraded on the strength of a green suite.

**SUPERSEDING EVIDENCE, 2026-11-24 (later window) — a PostgreSQL database was available all along.**
Every row above that says its behavioural tests "could not run — no PostgreSQL on this host" was measured against
ports `5432`/`5433`/`5434`. The project's own MP-16 report records the DSN it used:
`postgresql+psycopg2://amsdp@127.0.0.1:55432/amsdp`. Port **55432** answers, at revision **`b2e5c7d91a04` (head)**.
A fresh, isolated database (`amsdp_verify_2829`) was created and migrated from the first revision for this window, and
the tests that had never run were executed against it:

| Suite | Result | Effect on the row above |
|---|---|---|
| `backend/tests/test_dashboard.py` (MP-22) | **12 passed** | endpoint half now green — after the D-0 fix below |
| `backend/doctor/tests/test_doctor_mobile_duplicates.py` (MP-17) | **11 passed, 1 failed** | **D-2**, open: an org admin gets a generic 403 instead of the platform-admin refusal |
| `backend/scheduling/tests/test_schedule_audit.py` (MP-18) | **8 passed, 4 failed** | **D-1**, open: the projection audit fires twice or when nothing moved. MP-18's grade is **reduced** to TESTED (static guard only) |
| `backend/identity/tests` (O-1, MP-19/20) | **71 passed, 4 errors** | **D-3**, open: four `TestDoctorLink` fixtures assume another test's seed and fail on a clean database |

One product defect was found and **fixed** in this window: `GET /api/v1/dashboard/today?date=2026-1-5` returned 200
because `strptime` accepts unpadded fields; it now requires an exact `YYYY-MM-DD` round-trip and the file's 12 tests
pass. Details, commands and outputs: `docs/implementation/AMSDP_PostgreSQL_Verification_and_MP-01_Reconciliation_Report_V1.0.md`.
**MP-02 is satisfied as of 2026-11-25, and this note is the only place that says so.** Its acceptance cell is "every
test executed; every failure named with cause; no pass claimed without output". That is now true of the whole tree:
backend **`979 passed, 0 failed in 823.50s`** against `amsdp_verify_2829` (MP-29 row), frontend **`458/454/2/2`** with
both remaining failures named, diagnosed and traced to the test harness rather than to a feature (decision pack §4.2).
The MP-02 row above keeps its own window's 796 figure; the row was not rewritten. **Satisfied is not ACCEPTED** — the
grade stays TESTED.

**No grade above is rewritten retroactively** — the rows keep their window's words, and this note carries what
supersedes them. Nothing was promoted to VERIFIED; one grade fell.

---

## 3. Blocked — needs the Product Owner, not an agent

| ID | Item | Why it is blocked | What would unblock it |
|---|---|---|---|
| **B-1** | **Live demo re-seed** (`backend/seed/seed_demo.py` against the deployed database) | It is a state-changing production action, and the master plan **forbids** it: Amendment A-2 §E.5 — *"Do not restore or reseed the live database… restoring production is not authorised by any document."* This host also has no container access to the deployment and no live DB credential | An explicit owner authorisation for that specific act, issued with deployment access. Until then the live `staff_doctor_assignments` table stays empty and the live doctor login reaches no queue |
| **B-2** | **D8 live runtime verification** | No live credential and no reachable browser from this host | A credential and a reachable environment, or an owner-run verification whose output is returned |
| **B-3** | **Live DQDS midnight observation** (the real 23:59→00:00 Dhaka boundary) | Same as B-2; the rollover is currently proven only by a pinned-clock test | A boundary observation on a live or reconstructed environment |
| **B-4** | **Live database revision read — MP-01's remaining half** | The live deployment is reachable (`:8110`, `:3100` HTTP 200; `:5433` open), but **no database credential exists on this host**: `POSTGRES_PASSWORD` / `AMSDP_DATABASE_URL` are unset, `.env.local` holds API keys only, and a connect attempt returns `fe_sendauth: no password supplied`. The plan forbids an unconditional upgrade | The credential, plus owner authorisation for MP-01's conditional `upgrade`. **Correction, 2026-11-25 (decision pack §2.1/§4.1):** the drift is smaller than this row first suggested — the **committed** tree's head is `c4d8e2a91f60`, which *is* the recorded live revision; the working tree is one revision ahead only because MP-16's `b2e5c7d91a04` migration is **untracked**. A live migration is therefore a consequence of committing the work packages, not a pre-existing gap. The read is still required to confirm the live value from the system itself. **Read taken, 2026-11-30 (§38):** the live value is **`e1b7c4a9d236`**, obtained over SSH with `docker compose exec -T db psql` — no credential on this workstation was needed, so the *read* half of B-4 is closed and the 2026-11-25 figures above are superseded. The live value equals the head of the **committed** tree at `HEAD 32ae59a` (nineteen tracked version files); the **working tree** is two migrations ahead, both untracked (W5.1's `f2c8d1a4b907`, W5.2's `b8e4c1a7d930`). The *migration* half of B-4 remains **open and unauthorised** (§13.5) |

These are recorded as blocked, not as done. No claim in any report depends on them succeeding.

---

## 4. Decisions owed by the Product Owner

| ID | Question | Why it matters now | Where it is described |
|---|---|---|---|
| **Q-1** | Two server-local reads outside the queue board: `backend/patient/main.py:80` (`today = today or _date.today()`) and `:50` (`if d > _dt.now().date()`). Fold into **MP-44**, or raise a new task? | MP-06 fixed the queue/display path and MP-05 the seed; the patient module still answers the *server* day, so one surface remains inconsistent with the facility day | MP-06 report §5, item 3 |
| **Q-2** | "Waiting" semantics: the endpoint publishes **both** `in_queue` (appointment rows with status `IN_QUEUE`) and `queue_length` (live `queue_entries` rows). The plan prescribes `in_queue`, and that is what MP-07 bound. A walk-in with no appointment row raises `queue_length` but not `in_queue`. Which is the contract? | It is a payload-contract decision, not a styling one: if "Waiting" is meant to match the DQDS `patients_waiting`, the field becomes `queue_length` — a one-line change plus the same test, but it must be decided once | MP-07 report §5, item 1 |
| **Q-3** | Two frontend tests are red **before and after** every window: `banglanamesense-dataset` and `calendar-render`. **Diagnosed (MP-33):** the first is a *provenance mismatch* — `frontend/data/bangla_name_sense.json` hashes to `6f69a0ef…7779` while `lib/bangla-name-sense/dataset.js` records `ac037c24…e51e`, and the file is tracked, not missing; the second fails to load at all. Same two are what CI's frontend job trips on (inference — the run log needs an authenticated token) | Now a decision, not a triage: either the dataset was regenerated deliberately (update `DATASET_SOURCE` **and** re-record provenance) or it was corrupted (restore the file). Updating the hash just to go green is the anti-pattern MP-33 forbids, so neither was done | §5 below, MP-33 report §5 |
| **Q-4** | The working tree carries uncommitted **owner** edits to two owner-controlled documents (the PO-13 amendment to §33 in `docs/product/AMSDP_Business_Rules_V1.0.md` and `docs/AMSDP_Business_Rules_V1.1.md`, +67 lines each) and to `.clinerules` | Not authored in this window, and §11 makes those documents read-only to agents. They must be committed, revised or reverted by the owner, not by an agent | §6 below |
| **Q-5** | ~~**MP-08 conflicts with a shipped, passing test.**~~ **CLOSED — owner chose option (a), explicit `recall`** (decision recorded 2026-11-24). `recall` was added as its own action (`called → called`), `call` from `called` **stays 422**, and the invariant in `backend/queuing/events.py` was rewritten to state that recall is a chosen, separate, audited action rather than a retried `call` | The conflict was real and is now resolved without weakening the announcement-duplication guard: the 422 test still passes, and the recall path has its own 9 tests | §9 below (kept as the record of the conflict), MP-08 report §3–§4 |
| **Q-6** | **RESOLVED — owner chose option (c), 2026-11-24 (see the note under this table).** **MP-11 was internally contradicted by its own plan.** BR §31.1/§52 require the numbering scope to be selectable "doctor **or room**", and MP-11's acceptance cell says "scope (doctor / room)"; but the same plan's §10 defers *"Room on the queue entry and room-scoped token numbering … an independent queue-model change"*, and the daily/continuous modes need a counter that survives either a date reset (`continuous`) or a scope change (`room`), which the current `queue_sequences(doctor_id, date)` primary key cannot express | MP-11 is the next non-gated task in plan order (MP-10 done). **Options:** (a) deliver the modes half now against a derived room (`doctor_branches.room_id`, as MP-37 does) with one forward-only migration for a scope-aware counter; (b) defer the room half and deliver daily/continuous only; (c) keep MP-11 waiting until the queue-model change the §10 row names. The choice changes numbering behaviour and a schema, so it is the owner's | MP-10 report §5 item 8, plan §10, BR §31 |
**Q-6 resolved — Product Owner decision, 2026-11-24.** Option **(c)** was selected: **MP-11 stays deferred** until
the queue model properly supports room-scoped token numbering. The decision carries three binding consequences:

1. **The requirement is not withdrawn.** BR §31.1/§52's "doctor **or room**" scope and MP-11's acceptance cell stay
   in force. MP-11 must not be implemented as doctor-only and closed as complete.
2. **`doctor_branches.room_id` is not accepted as a proxy for room scope.** The room-assignment semantics,
   cardinality (can two doctors share a room at different hours? can one doctor hold two rooms concurrently?) and
   the sequence-sharing rules must be established *first*; the derived-room shortcut in option (a) is closed.
3. **The work is outstanding, not done.** Room-scoped numbering needs its own queue-model design plus a
   forward-only migration; it remains unowned by any completed task until that design exists.

No schema column was added for MP-11 in this window, and MP-11 has not been marked TESTED or delivered anywhere.
Work continued with the next executable task under §7.

---

## 5. Frontend suite state (recorded, not resolved)

| Run | Tests | Pass | Fail | Skipped | Log |
|---|---:|---:|---:|---:|---|
| Baseline (before the MP-07 change) | 360 | 356 | 2 | 2 | `runs/frontend-baseline-2026-11-24.log` |
| After the MP-07 change | 363 | 359 | 2 | 2 | `runs/frontend-suite-2026-11-24-post-fix.log` |
| After the MP-08 change | 373 | 369 | 2 | 2 | console run of `npm test` in `frontend/`, 2026-11-24 (10 new recall tests) |
| After the MP-10 change | 383 | 379 | 2 | 2 | console run of `npm test` in `frontend/`, 2026-11-24 (10 new walk-in-policy tests) |
| After the MP-19 + MP-20 change | 409 | 405 | 2 | 2 | `npm test` in `frontend/`, 2026-11-24 (`26` new staff tests: 12 `staff-policy.test.mjs` + 14 `staff-page.test.mjs`) |
| After the MP-22 change | 434 | 430 | 2 | 2 | `npm test` in `frontend/`, 2026-11-24 (`25` new dashboard tests: 15 `dashboard-policy.test.mjs` + 10 `dashboard-page.test.mjs`; `dashboard-tiles.test.mjs` unchanged and still green) |
| After the MP-28 change | 441 | 437 | 2 | 2 | `npm test` in `frontend/`, 2026-11-24 (`7` new i18n-coverage tests; the two reds remain the Q-3 pair) |
| After the MP-29 change | 458 | 454 | 2 | 2 | `npm test` in `frontend/`, 2026-11-25 (`17` new a11y tests: 8 `a11y.test.mjs` + 9 `a11y-page-contract.test.mjs`; the two reds remain the Q-3 pair, unchanged) |


The same two tests fail in every run — `banglanamesense-dataset` and `calendar-render` — so no change so far has
introduced a new red. **MP-29 added 17** — 8 in `a11y.test.mjs`, which imports `lib/a11y.js` and exercises the real decision functions, and 9 in `a11y-page-contract.test.mjs`, which proves the sheet and the markup follow them. The three added tests in the MP-07 run, the ten added in the MP-08 run and the ten added in the
MP-10 run are the only additions. The MP-19 window added **26**: the delta `383 → 409` is entirely the two staff
modules, and both are green (`node --test tests/staff-policy.test.mjs tests/staff-page.test.mjs` → **26 passed in
0.17 s, exit 0**). The MP-10 frontend module alone (`node --test tests/queue-walk-in-policy.test.mjs`)
is **10 passed, 0 failed**; unlike its neighbours it exercises real imported code (`lib/queue/walk-in.js`) and only
part of it is source-contract.

**Limitation that must not be forgotten:** the frontend tests here are **source-contract** tests — regular
expressions over the page source. The repository ships no DOM renderer, so "the tile is bound once" is proven
about the source text, not about a rendered page. A green frontend suite is therefore weaker evidence than a
green backend suite, and is labelled TESTED, never VERIFIED.

**MP-17 changed no frontend file**, so the suite stands at the MP-19 figure (`409 / 405 / 2 / 2`) and no frontend
run was made in that window. Its tests are backend-side and DB-free (§2).

---

## 6. Working-tree observations (§9 compliance)

- The changes made in this window are: `backend/seed/seed_demo.py`, `backend/tests/test_seed_demo.py` (new),
  `backend/queuing/display.py`, `backend/tests/test_dqds.py`, `frontend/pages/dashboard.js`,
  `frontend/tests/dashboard-tiles.test.mjs` (new), the three implementation reports and this register.
- Present **before** this window and deliberately **not touched**: `.clinerules` (3 lines),
  `docs/product/AMSDP_Business_Rules_V1.0.md` and `docs/AMSDP_Business_Rules_V1.1.md` (the PO-13 §33 scope
  amendment, +67 lines each), plus the multi-display documents added with that decision.
  No staging, reverting or cleaning was performed; no file carrying someone else's uncommitted work was
  modified.
- **MP-08 window (this addendum), changes made:** `backend/queuing/events.py`, `backend/queuing/main.py`,
  `backend/queuing/tests/test_queue.py`, `backend/queuing/tests/test_queue_events.py`,
  `frontend/lib/queue/queue-call.js`, `frontend/lib/announcements/queue-transitions.js`,
  `frontend/pages/queue.js`, `frontend/lib/i18n.js`, `frontend/tests/queue-call-control.test.mjs`, the MP-08
  implementation report and this register. `backend/queuing/main.py` was mutated once for the negative control and
  restored from a byte copy — SHA-256 `1315700B…736D` before and after. Nothing was staged or reverted; the owner
  edits listed above remain untouched.
- **MP-10 window (this addendum), changes made:** `backend/common/config.py`, `backend/queuing/placement.py` (new),
  `backend/queuing/main.py`, `backend/organization/walk_in_config.py` (new), `backend/organization/main.py`,
  `backend/queuing/tests/test_queue.py`, `backend/queuing/tests/test_walk_in_placement.py` (new),
  `backend/organization/tests/test_walk_in_config.py` (new), `frontend/lib/queue/walk-in.js` (new),
  `frontend/pages/queue.js`, `frontend/lib/i18n.js`, `frontend/tests/queue-walk-in-policy.test.mjs` (new), the MP-10
  implementation report, the Docs Index annex and this register. No schema change and no migration. One file was
  mutated for the negative control and restored from a byte copy (SHA-256 recorded in the MP-10 report §3.3).
  Nothing was staged or reverted; the owner edits listed above remain untouched.
- **MP-17 window (this addendum), changes made:** `backend/common/config.py`, `backend/doctor/profile.py`,
  `backend/doctor/main.py`, `backend/tests/test_doctor_mobile_policy.py` (new),
  `backend/tests/test_doctor_mobile_enforcement.py` (new),
  `backend/doctor/tests/test_doctor_mobile_duplicates.py` (new, unrun), the MP-17 implementation report, the Docs
  Index annex and this register. No schema change, no migration, no frontend file, no dependency. One file
  (`backend/common/config.py`) was mutated once for the negative control and restored from a byte copy
  (SHA-256 `C4A667B7…FDF9` before and after). Nothing was staged or reverted; the owner edits listed above remain
  untouched.
- **MP-18 window (this addendum), changes made:** `backend/scheduling/sessions.py`,
  `backend/scheduling/tests/test_schedule_audit.py`, `backend/tests/test_schedule_audit_coverage.py` (new), the MP-18
  implementation report, the Docs Index annex and this register. No schema change, no migration, no frontend file, no
  dependency, and every existing event name and payload left as it was. One file
  (`backend/scheduling/sessions.py`) was mutated once for the negative control and restored from a byte copy
  (SHA-256 `1541A5C8…1E33` before and after). Nothing was staged or reverted.
- **MP-28 window (this addendum), changes made:** `frontend/lib/i18n.js` (+173 keys per language, +5 shared keys,
  −2 duplicate declarations), `frontend/pages/{index,orgs,branches,patients,appointments}.js` (local dictionaries and
  `T()` removed, `t()` imported, runtime keys namespaced through `aptKey`, hard-coded strings keyed),
  `frontend/tests/i18n-coverage.test.mjs` (new), and five existing test files re-pointed at the same mechanism
  (`symptom-picker-contract`, `appointment-booking-feedback`, `appointments-calendar-integration`,
  `banglanamesense-integration`, plus the new coverage file), the MP-28 report, the PostgreSQL verification report, the
  Docs Index annexes and this register. **No schema change, no migration, no dependency, no backend file** — except
  `backend/appointment/dashboard.py`, where the D-0 date-padding defect found by the now-runnable endpoint tests was
  fixed. `lib/i18n.js` was mutated once for the negative control and restored from a byte copy (SHA-256
  `E19FED20…4453` before and after). Nothing was staged or reverted.
- **Evidence window (same date), database:** created `amsdp_verify_2829` on `127.0.0.1:55432` and migrated it from
  empty to `b2e5c7d91a04 (head)`. The development `amsdp` database and the live deployment were not touched; nothing
  was migrated on an existing database. The database was left in place so the runs can be reproduced.

- **MP-22 window (this addendum), changes made:** `backend/appointment/dashboard.py`,
  `backend/tests/test_dashboard.py`, `frontend/lib/dashboard.js` (new), `frontend/pages/dashboard.js`,
  `frontend/lib/i18n.js`, `frontend/tests/dashboard-policy.test.mjs` (new),
  `frontend/tests/dashboard-page.test.mjs` (new), the MP-22 implementation report, the Docs Index annex and this
  register. No schema change, no migration, no dependency. One file (`frontend/lib/dashboard.js`) was mutated once for
  the negative control and restored from a byte copy (SHA-256 `9C20CF10…F335` before and after). One self-inflicted
  build failure is recorded in the report §4.4 rather than omitted. Nothing was staged or reverted.

- **MP-29 window (2026-11-25), changes made:** `frontend/lib/a11y.js` (new), `frontend/tests/a11y.test.mjs` (new),
  `frontend/tests/a11y-page-contract.test.mjs` (new), `frontend/components/ui/DataTable.js`,
  `frontend/pages/queue.js`, `frontend/lib/i18n.js` (+3 keys × 2 languages), `frontend/styles/global.css`, and the
  inherited MP-02 / D-4 backend fixes: `backend/scheduling/sessions.py`,
  `backend/tests/test_schedule_audit_coverage.py`, `backend/doctor/tests/test_doctor_mobile_duplicates.py`,
  `backend/organization/tests/test_queue_calling_config.py`, `backend/queuing/tests/test_walk_in_placement.py`, the
  MP-29 report, the Docs Index annex and this register. **No schema change, no migration, no dependency, and no
  negative-control mutation** — the 17 new tests each assert a named rule, but no file was mutated to prove them
  discriminating, so that step is absent rather than claimed. Nothing was staged, committed, reverted or stashed; the
  tree carries the earlier windows' uncommitted work plus this window's, **98** dirty entries at close
  (`git status --porcelain`).

---

## 7. Next eligible work

Reading §2–§4, the plan's own order makes the next candidates the tasks that depend on MP-05/06/07 being
green — end-to-end acceptance and the rehearsals — but each of those needs B-2 or B-1 to be unblocked first.
Without them the executable next step is the next self-contained plan task whose acceptance criterion is
provable in this tree. **This register deliberately does not choose it:** the selection is made by reading the
master plan, and the chosen task is added to §2 when it is worked.

**MP-11 is now formally deferred, not waiting.** Its `P1` row sits behind the owner's **Q-6 option (c)** decision
of 2026-11-24 (note under §4): it must not be implemented doctor-only, `doctor_branches.room_id` is not accepted as
a proxy for room scope, and room-scoped numbering remains outstanding work that needs its own queue-model design and
migration. Nothing in this register re-opens it until that design exists.

**The MP-16 window** selected **MP-16 (blocked periods)** — `P1`, no unmet dependency, and the last `P1` task in
WP-D that needed no decision. That window is recorded in §2 and in the report; the work is `TESTED`, and the two
design questions it opened (walk-in arrivals, branch-level blocks, delegable override) are listed in the report §5
as items the owner may decide, not as gates.

**The MP-19 window** selected **MP-19 and MP-20 together** — both `P1`, MP-19 depends only on MP-02 (satisfied) and
MP-20 depends on MP-19; the doctor-assignment editor is a section of the same dialog, so building them separately
would have meant writing the dialog twice. That window is recorded in §2. Its grade is deliberately **TESTED
(frontend) / backend unrun**: the page, its rules and its wiring are proven, but this host had no PostgreSQL and the
repository has no browser harness, so no live request and no click happened. The report says this in its own words
(§4.7, §4.8) rather than implying more.

**The MP-17 window** selected **MP-17 (doctor mobile duplicate allowance)** — the next task in the register's own
"executable right now" list, `P2` with MP-02 satisfied. Its grade is deliberately **TESTED (policy + enforcement
decision)**: 29 DB-free tests pass and a 23-failure negative control proves they are not vacuous, but the 12
API-level tests **collect and do not run** on this host, so no endpoint was exercised. The report says this in
§4.3/§4.6 rather than implying the feature is verified.

**The MP-18 window** selected **MP-18 (schedule-edit audit)** — the next task in the register's own list. It was a
*verify-then-implement* task, and the verification earned its keep: the `schedule.*` endpoints were already audited
(Q5), but the three **session** endpoints silently rewrote `schedules.slot_templates` — the projection
`available-slots` and the calendar read — with no `schedule.*` row at all. All three now go through
`audit_template_projection`, which records `schedule.templates_changed` against the schedule, only when the
published windows actually moved. Its grade is **TESTED (static guard + decision)**: 13 DB-free tests pass, a
negative control fails exactly one of them, and the 12 PostgreSQL tests (8 pre-existing + 4 new) **collect but do
not run** here.

**The MP-22 window** selected **MP-22 (dashboard completion)** — the next non-gated task. The screen gained the two
selectors, the queue panel, quick actions and recent activity; the only server change was `date=` on
`/api/v1/dashboard/today` (validated, 422 on garbage, defaulting to the facility day). Grade:
**TESTED (frontend) — endpoint tests unrun**: 28 dashboard tests green, the frontend suite moved
`409/405/2/2 → 434/430/2/2` with no new red, a negative control proves the branch-scope rule is enforced by test, and
the build compiles with `/dashboard` prerendered. The six new PostgreSQL cases were written and could not run.
**Blueprint §2 was not read line by line** — recorded as report O-2 rather than papered over.

**The MP-28 window** selected **MP-28 (unify i18n)** — no dependencies (`—` in the plan), and fully provable on this
host without a database. 173 keys from five page-local dictionaries moved verbatim into `lib/i18n.js`, nine runtime
keys namespaced, and a seven-test coverage suite added that fails when a key is missing (proven by a one-sided
mutation that turned it red). Frontend suite `434/430/2/2 → 441/437/2/2`, build exit 0. Grade **TESTED (frontend)**.

**The evidence window (same date)** did what three earlier windows said was impossible: it found the database. The
local PostgreSQL is on **55432**, not 5433 — a fact already recorded in the MP-16 report's own command. An isolated
database was created and the whole chain applied to `b2e5c7d91a04 (head)`, then the never-run suites were executed:
MP-22's six endpoint cases **pass** (after the D-0 date-padding fix), MP-17 is **11/12** (D-2 open), MP-18 is **8/12**
(D-1 open, grade reduced), identity is **71 passed / 4 setup errors** (D-3 open). MP-01 itself stays **BLOCKED** on
**B-4** — the *live* database still cannot be read without a credential.

**The MP-29 window** selected **MP-29 (responsive/touch/a11y)** — no dependencies — and closed the three reds the
evidence window left open. The accessibility pass found that the queue's reorder was not merely hard to use with a
keyboard: it was **broken for every input device** (`DataTable` never passed the row index, so the arrows sent
`undefined` in `entry_ids` and the server refused every move). 17 new tests, no new dependency. **D-1** is closed
(`"session_id" in template` — key presence, not truthiness) and **D-2** is closed (the two-gate 403 contract asserted, no
product change). The first full backend run then exposed **D-4**: `.order_by(AuditEvent.id.desc())` sorts a **UUID
string** lexicographically, so two tests read an *arbitrary* audit event rather than the newest — green on a fresh
database, red on its second run; both fixed to `timestamp.desc()`. **D-3 does not reproduce** and is not claimed fixed.
Backend suite **`979 passed, 0 failed in 823.50s`**; frontend `441/437/2/2 → 458/454/2/2`. Grade **TESTED**.

**What is executable right now, without a decision: nothing left in the plan.** With MP-29 landed this window, every
remaining row is gated, deferred or blocked by a dependency that is itself gated:

| Row | State | Why |
|---|---|---|
| MP-12 (printed token) | GATED | depends on **MP-11**, deferred under Q-6 (c) |
| MP-14 (no-show / late grace) | GATED | depends on **MP-13**, gated on **PO-04** |
| MP-15 (cancellation deadline) | GATED | depends on **MP-14**, which depends on MP-13 |
| MP-21, MP-27, MP-30, MP-34 | GATED | owner decisions **PO-01/04–12** |
| MP-24, MP-25, MP-35…MP-40 | BLOCKED | **MP-01 → B-4** (no live database credential) |
| MP-26 | DEFERRED | plan §10 (`P3`, voice programme paused) |

So the next step is an **owner decision**, not another implementation: PO-04 (overbooking/grace surface) unblocks the
MP-13 → MP-14 → MP-15 chain, PO-09 unblocks MP-34, PO-01 unblocks MP-30, and B-4 unblocks the MP-01 family. The
agent-owned work that remains without a decision is **D-3's fixture coupling** (needs a fresh database to reproduce) and
the **Q-3 pair** — which the decision window then diagnosed as two test-harness defects rather than a provenance
question (below, and decision pack §4.2).

**The decision window (2026-11-25)** produced
`implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` — every open gate (PO-01, PO-03…PO-12) plus B-1…B-4,
Q-1…Q-4, O-3, Q-3 and D-3, each with evidence, one recommendation, its alternatives and a copy-paste response line.
**It decides nothing**; it is the request. Two of its findings change the paragraph above:

- **Q-3 needs no choice between "reconcile the hash" and "re-record" — both would be wrong.** The dataset's committed
  blob is byte-identical to the recorded provenance (80,517 bytes, `ac037c24…e51e`); the failure is the Windows
  `autocrlf` checkout, and `calendar-render` is a `file://`/ESM path bug that makes all nine of its tests pass once
  corrected. Both are harness repairs, not product defects (decision pack §4.2).
- **D-3 remains non-reproducing** and is now scoped as an investigation on a freshly migrated database, with no fixture
  edit before a reproduction exists (decision pack §4.3).

**Nothing is executable until the owner answers**, and the register does not pre-empt the answers: the recommended order
in the pack is B-4 and PO-10 first (they unblock ≈ 20.5 engineer-days of already-approved multi-display work), then the
documentation-level answers (PO-09/PO-03/PO-11/PO-12), then PO-04/PO-07, PO-01 and PO-08.

### 7.1 Decision outcomes applied — 2026-11-25 (evening window)

The Product Owner answered every gate in §7 above, in writing. The record is
`decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`. **The table at §7 is left exactly as it
stood before the answers** — it is the evidence of what was blocked and why — and this table is the
state that replaces it.

| Gate | State now | Consequence recorded |
|---|---|---|
| **PO-01** | **CLOSED** | `product/AMSDP_Phase_Model_V1.1.md` publishes Phases 4/5/6 (names, scope, exit criteria, Product Owner as accepting authority); **MP-30** is defined as verification of the existing handoff surfaces; **M-8** now has a definition |
| **PO-03** | **CLOSED** | SYM-001 ratified as approved **P1** by dated annotation in MVP Scope §7 and catalogue §H; **no code changed** |
| **PO-04** | **CLOSED** | MP-09 → MP-13 → MP-14 → MP-15 authorised **after the first clean rehearsal**, which has not yet happened; the order is fixed |
| **PO-05** | **SUPERSEDED for MP-04 (26 Nov 2026)** | MP-04 was re-opened by the Product Owner's **Option B** decision (`docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md`); **MP-26 remains deferred**, and no other row moves |
| **PO-06** | **CLOSED** | MP-27 stays deferred; the 17-criterion Analytics Specification is recorded as **not approved** |
| **PO-07** | **CLOSED** | MP-21 stays deferred; this row governs PO-04's subscription clause |
| **PO-08** | **CLOSED** | **D-5** forward-only numbering adopted (first application **Revision 49**); **O-2** no facility scope; **POD-2** closed; **POD-7** executed (one file, list recorded); **POD-11 = Faria Bushra**; D-3, D-7, POD-6, POD-1/3/8/9/10 carried |
| **PO-09** | **CLOSED** | Annotations applied to Limitations Report §1, catalogue §H and §H.1, MVP §7 — dated, additive, original text preserved |
| **PO-10** | **CLOSED as an approach; execution pending** | `deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md`. **The `:5433` exposure is still open** — no step was executed |
| **PO-11** | **CLOSED** | Doctor ↔ branch contract ratified (decision record §2.10); no code, no migration |
| **PO-12** | **CLOSED** | `plan/AMSDP_Feature_Key_Register_V1.0.md` — 26 `F-nn` keys, catalogue IDs unchanged |
| **Q-3** | **CLOSED** | Both harnesses repaired, **expected values untouched**; `9/9` and `9/9`; frontend suite **466 / 464 pass / 0 fail / 2 skipped** |
| **Q-4** | **CLOSED** | The §33 PO-13 amendment committed by the agent after verifying the diff is §33-only; `.clinerules` left untouched |
| **O-3** | **CLOSED** | Path-grouped commits made; **nothing pushed** |
| **D-3** | **OPEN — investigated** | Reproduces only as a *collection* error: `test_identity.py` does database work at import and there is no PostgreSQL on `127.0.0.1:55432` or `:5432`. No fixture changed |
| **B-4** | **OPEN** | Owner selected "other"; **no live database read, migration or reseed was performed** |
| **Q-1, Q-2** | **OPEN** | Not approved in this window; no code changed |
| **B-1, B-2, B-3** | **OPEN** | Withheld by the brief |

**Task status delta — nothing is promoted on assumption.**

| Task | Was | Now | Evidence |
|---|---|---|---|
| **MP-30** | GATED (undefined) | **IMPLEMENTATION-READY as a verification task** | Definition published; its negative-path checks are executable, but it cannot close until MP-25's acceptance cell is met (B-4) |
| **MP-34** | GATED (PO-09) | **IMPLEMENTED — awaiting owner review** | The annotation set, the PO-11 note and the PO-12 register are all applied; two residual items: the register's V2.5 family column (**R-1**) and **QUE-005**, the one surviving P0 |
| **MP-33** | GATED | **BLOCKED on push + an observable CI run** — OA-1 **local commits are complete** (5 commits, `71226e8..32ae59a`, unpushed); CI cannot first go green on work it cannot see, and O-3 still forbids pushing |
| **MP-09, MP-13, MP-14, MP-15** | GATED | **AUTHORISED, NOT STARTED** | PO-04 gates them on the first clean rehearsal |
| **MP-24, MP-25, MP-35…MP-46** | BLOCKED (B-4) | **BLOCKED (B-4)** unchanged | No credential; PO-10's window is the access path |
| **MP-04** | Voice-pack administration UI (W3) | **IMPLEMENTED, TESTED (frontend), BUILT — not browser-verified** | 26 Nov 2026 **Option B**. `frontend/tests/voice-pack-admin.test.mjs` **17 pass**, `frontend/tests/permissions-mirror.test.mjs` **4 pass**; `next build` exit 0 with `/voice-packs` (7.91 kB) in the route table. Five defects closed in the second pass (report §0): the page was unreachable for `org_admin` (`org.read` missing from the client mirror); `super_admin` was refused on a tenant's pack, leaving `pending_review` unapprovable from any screen; the refusal-translation table keyed on machine tags the policy never emits; the "inherited" hint read a field the organisation route never sends; and rollback had no caller. `organization/tests/test_voice_packs_api.py` **NOT EXECUTED** (no PostgreSQL) | `AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` §2, §5 |
| **MP-21, MP-26, MP-27** | Subscription, W5 installer, Analytics | **DEFERRED** | PO-05 (MP-26 only), PO-06, PO-07 |
| **MP-11, MP-12** | DEFERRED (Q-6 c) | **DEFERRED** unchanged | Not reopened by any decision in this window |

> **Reconciled 2026-11-27, after PO-DEC-01** — additive; the table above is not rewritten (T-3, T-4 and
> RO-04, under Product Owner authorisation **OA-2**).** Four lines above name a gate that has since closed, so
> their "Was" column now reads a state that gates nothing:
>
> - **MP-30** — **PO-01 is CLOSED** (Phases 4/5/6 published in `product/AMSDP_Phase_Model_V1.1.md`). MP-30 is
>   **IMPLEMENTATION-READY as a verification task** and is **BLOCKED** on live evidence (its negative-path
>   checks need a running stack and MP-25's acceptance cell), **not GATED** on an owner decision.
> - **MP-34** — **PO-09 is CLOSED.** MP-34 is **IMPLEMENTED — awaiting Product Owner review**, and is **not
>   accepted**: the annotation set, the PO-11 note and the PO-12 register are applied. The "GATED (PO-09)"
>   wording is stale. Residual items: the V2.5 family column (**R-1**) and **QUE-005**, re-classified in §17.3
>   as implementation-present / acceptance-outstanding rather than a code defect.
> - **MP-33** — **not** gated on an owner decision and **not** closed: **BLOCKED on push authorisation and an
>   observable CI run**. OA-1's local commits are now **complete** (five commits, `71226e8..32ae59a`, unpublished), so
>   the commit half of the old blocker is discharged; what remains is a push (O-3 still withholds it) and a CI run that
>   can observe the branch. No MP-33 code changed. Corrected 2026-11-28 (§23).
> - **MP-09, MP-13, MP-14, MP-15** — **SEQUENCED**, not GATED: PO-04 authorises them on the first clean
>   rehearsal; none has occurred, so they are not started.
>
> "Nothing is promoted on assumption" still holds: every line above re-classifies against an **existing owner
> decision**. No evidence was added, so no status moves under `.clinerules` §7.

**What is executable after this window: still nothing that is not blocked.** Every remaining row needs
either the maintenance window (B-4 / PO-10), the first clean rehearsal (PO-04), or a push (MP-33).
The difference is that the *documentation* debt is now paid and the *decisions* are on record, so the
next window can start work instead of writing another request.



---

## 8. Change log

| Date | Change |
|---|---|
| 2026-11-24 | Register created. MP-02, MP-05, MP-06, MP-07 recorded with their real evidence; B-1…B-3 and Q-1…Q-4 opened; frontend baseline reds recorded. Q-5 opened after reading MP-08 against the shipped queue tests, **before** any MP-08 code was written |
| 2026-11-24 | **Q-5 answered by the Product Owner: option (a), explicit `recall`.** MP-08 implemented and recorded in §2 as TESTED with its full evidence (backend `808 passed`, mutation `6 failed`, frontend `373/369/2/2`); Q-5 closed in §4; §9 kept verbatim as the record of the conflict and annotated with the resolution; frontend suite table extended with the MP-08 run. Implementation report written to `docs/implementation/AMSDP_MP-08_Announcement_Safe_Recall_Implementation_Report_V1.0.md` |
| 2026-11-24 | **MP-10 worked** (next non-gated task after MP-08; MP-09/MP-13 remain gated by PO-04). Recorded in §2 as TESTED: 38 new backend tests + 6 rewritten, whole tree `847 passed, 0 failed in 1292.53s`, mutation `2 failed, 13 passed` restored byte-identically, frontend `383/379/2/2` (only the pre-existing Q-3 pair). §5 gained the MP-10 frontend row; §6 lists the MP-10 file set; §7 now names MP-11 as the next eligible task with its two constraints. Report: `docs/implementation/AMSDP_MP-10_Walk_In_Policy_Configuration_Implementation_Report_V1.0.md`; Docs Index annex added (count 138 → 139) |
| 2026-11-24 | **MP-33 worked** in the same window, because MP-11's room scope is blocked by the plan's own §10 deferral (see §7). CI state read from the public GitHub Actions API: 28 runs, 4 green (latest green run #5, 2026-11-14), latest run #28 red with the backend job **green** and `Run frontend tests` red. Q-3 upgraded from "untriaged" to **diagnosed** (dataset provenance mismatch + a test file that does not load), with the two options that would close it. Report: `docs/implementation/AMSDP_MP-33_CI_First_Green_Run_Report_V1.0.md`; Docs Index annex added (count 139 → 140) |
| 2026-11-24 | **Q-6 answered by the Product Owner: option (c), MP-11 deferred.** Recorded in §4 with its three binding consequences: the BR §31.1/§52 "doctor **or room**" requirement stays in force and MP-11 must not be delivered doctor-only; `doctor_branches.room_id` is **not** accepted as a proxy (room-assignment semantics, cardinality and sequence-sharing rules must be established first); room-scoped numbering remains outstanding work requiring its own queue-model design and migration. No schema column was added. §7 rewritten accordingly |
| 2026-11-24 | **MP-16 worked** (next executable `P1` after MP-11's deferral). Recorded in §2 as TESTED: 51 new tests, targeted suites `279 passed in 297.60s`, mutation `7 failed, 44 passed` across both services and restored byte-identically, migration `b2e5c7d91a04` applied on the dev DB and as a whole chain on a fresh scratch DB (second run a no-op), whole backend suite quoted in the report. §7 now names MP-19 as the next eligible task. Report: `docs/implementation/AMSDP_MP-16_Blocked_Periods_Report_V1.0.md`; Docs Index annex added (count 140 → 141) |
| 2026-11-24 | **MP-19 + MP-20 worked together** (both `P1`; MP-20's editor is a section of MP-19's dialog). Recorded in §2 as **TESTED (frontend)**: 12 rule tests + 14 new wiring/mirror/i18n tests = **26 passed**; frontend suite `383/379/2/2` → **`409/405/2/2`** (+26, all passes; only the pre-existing Q-3 pair red — the dataset-hash assertion plus `calendar-render.test.mjs` failing to load with `ERR_UNSUPPORTED_ESM_URL_SCHEME`); mutation (revoke loses its branch scope) → **`1 failed, 13 passed`**, `pages/staff.js` restored **byte-identically** (`600BB633…9888`); `npm run build` **✓ Compiled successfully** with `/staff` prerendered (`●`, 5.71 kB) after the leftover `getServerSideProps` stub was removed. **Deliberately not upgraded:** the 31 identity tests (`test_staff_admin_surface.py` 15, `test_capability_grants.py` 16) **collect cleanly** but **could not run** — `test_identity.py` aborts at import with `connection to server at "127.0.0.1", port 5433 failed` — and there is no browser/E2E harness, so no click and no live request happened; §2 says so and §7 records MP-17 as next. Report: `docs/implementation/AMSDP_MP-19_Staff_and_Permission_Management_Implementation_Report_V1.0.md`; Docs Index annex added (count 141 → 142) |
| 2026-11-24 | **MP-17 worked** (next task in the register's own executable list; `P2`, MP-02 satisfied). Recorded in §2 as **TESTED (policy + enforcement decision)**: 23 DB-free policy tests + 6 DB-free enforcement-decision tests → **`29 passed in 2.08s`**; negative control (`doctor_mobile_must_be_unique` → `return False`) → **`23 failed, 6 passed`**, `common/config.py` restored **byte-identically** (`C4A667B7…FDF9`) and re-run green; `py_compile` **exit 0**. **Deliberately not upgraded:** the 12 API tests (`doctor/tests/test_doctor_mobile_duplicates.py`) **collect** but **cannot run** — no PostgreSQL on this host — so the `403` gate, the audit `before`/`after` and both cross-tenant cases are unproven here. No schema change, no migration, no frontend file. §5 notes the frontend figure is unchanged; §7 advances to **MP-18**. Report: `docs/implementation/AMSDP_MP-17_Doctor_Mobile_Duplicate_Allowance_Implementation_Report_V1.0.md`; Docs Index annex added (count 142 → 143) |
| 2026-11-24 | **MP-18 worked** (next task in the register's list; a *verify-then-implement* task, and the verification found the gap in an unexpected place). Recorded in §2 as **TESTED (static guard + decision)**: the three session endpoints silently rewrote `schedules.slot_templates` with no `schedule.*` audit row; they now go through `audit_template_projection`, which records `schedule.templates_changed` on the schedule and only when the published windows moved. Evidence: 13 DB-free tests (`backend/tests/test_schedule_audit_coverage.py`) → **`13 passed in 1.89s`**, including an AST guard over every write route; negative control (a session path reverted to a bare `sync_slot_templates`) → **`1 failed, 12 passed`** — and the route-level guard alone stayed green, which is the point; `sessions.py` restored **byte-identically** (`1541A5C8…1E33`); `py_compile` **exit 0**. **Not run here:** the 12 PostgreSQL tests in `scheduling/tests/test_schedule_audit.py` (8 + 4 new) collect but cannot execute — no database on this host. No schema change, no migration, no frontend file. §7 advances to **MP-22**. Report: `docs/implementation/AMSDP_MP-18_Schedule_Edit_Audit_Implementation_Report_V1.0.md`; Docs Index annex added (count 143 → 144) |
| 2026-11-24 | **MP-28 worked** (unify i18n; no dependencies). Recorded in §2 as **TESTED (frontend)**: the five page-local `{bn,en}` dictionaries (173 keys: 8/7/9/15/134) moved **verbatim** into `frontend/lib/i18n.js` under `home*`/`org*`/`brn*`/`pat*`/`apt*`, 206 literal call sites rewritten to `t('…')`, the 9 runtime-built keys namespaced through `aptKey`, five hard-coded English strings keyed, two duplicate `active`/`inactive` declarations removed. New `tests/i18n-coverage.test.mjs` **7/7 green**; negative control (one Bangla key renamed) → **2 red** with the missing key named, `lib/i18n.js` restored byte-identically (`E19FED20…4453`); suite `434/430/2/2` → **`441/437/2/2`** (only the Q-3 pair red); `npm run build` ✓. Eight existing source-contract tests re-pointed at the new mechanism, none deleted. §5 gained the MP-28 row; §6 the file set. Report: `implementation/AMSDP_MP-28_Unified_Internationalization_Implementation_Report_V1.0.md`; Docs Index annex added (count 145 → 146) |
| 2026-11-24 | **MP-01 dependency verification + the PostgreSQL correction.** §3 gained **B-4** (live DB credential): the live deployment answers on `:8110`/`:3100`/`:5433` but no credential exists here (`fe_sendauth: no password supplied`), so the live `alembic_version` stays unread and the plan's `c4d8e2a91f60` cannot be confirmed — note the tree's head is now `b2e5c7d91a04`. **The blocker quoted in every earlier row was wrong**: the local database is on **`127.0.0.1:55432`** (the DSN MP-16's own report records), at `b2e5c7d91a04`. An isolated `amsdp_verify_2829` was created and migrated from empty to head (exit 0), then the never-run suites were run: dashboard **12 passed** (after fixing D-0: `?date=2026-1-5` returned 200 because `strptime` accepts unpadded fields — now an exact round-trip), MP-17 **11 passed / 1 failed** (D-2), MP-18 **8 passed / 4 failed** (D-1, **grade reduced** to static guard only), identity **71 passed / 4 errors** (D-3, fixture isolation). A superseding-evidence note sits under §2; no row above was rewritten. Report: `implementation/AMSDP_PostgreSQL_Verification_and_MP-01_Reconciliation_Report_V1.0.md`; Docs Index annex added (count 146 → 147) |
| 2026-11-24 | **MP-22 worked** (dashboard completion; next non-gated task after MP-18). Recorded in §2 as **TESTED (frontend)**: branch selector (own branch only, empty rather than everything when absent), real server-side date selector (`date=` on `/api/v1/dashboard/today`, 422 on garbage, facility-day default), today's queue panel, quick actions and recent activity; 13 i18n keys in both languages. Evidence: 15 rule tests + 10 source-contract tests + MP-07's 3 tile guards → **`28 passed`**; suite `409/405/2/2` → **`434/430/2/2`** (+25 all-pass, reds unchanged = Q-3 pair); negative control (`selectableBranches` widened) → **red**, file restored byte-identically (`9C20CF10…F335`); `npm run build` **✓ Compiled successfully**, `/dashboard` prerendered 6.6 kB / 99.8 kB, exit 0 (first build **failed** with `ReferenceError: user is not defined` — disclosed in report §4.4). **Not run here:** 6 PostgreSQL cases in `backend/tests/test_dashboard.py`. **Blueprint §2 not read line by line** (report O-2). §5 gained the MP-22 suite row; §7 advances to MP-25/MP-28/MP-29 pending dependency check. Report: `docs/implementation/AMSDP_MP-22_Dashboard_Completion_Implementation_Report_V1.0.md`; Docs Index annex added (count 144 → 145) |
| 2026-11-25 | **Decision window: the Product Owner Decision Pack was written** — `implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` (99,460 bytes, 1,127 lines; Docs Index annex added, count 148 → 149). It consolidates **PO-01, PO-03 … PO-12** (PO-02/PO-13 explicitly not reopened) with **B-1…B-4, Q-1…Q-4, O-3, Q-3, D-3** into one card per item — evidence, one recommendation, alternatives, a copy-paste response line, and the tasks each answer releases — plus a response sheet (§5) and a dependency map (§6). **It decides nothing and closes no gate.** New evidence it records: **Q-3 is two harness defects, not product defects** (dataset: committed blob is 80,517 bytes and hashes to the recorded `ac037c24…e51e`, `git ls-files --eol` `i/lf w/crlf`, `core.autocrlf=true`, no `.gitattributes`; calendar-render: raw Windows paths to the ESM loader, and a corrected probe passes all 9 tests); **the committed tree's migration head is `c4d8e2a91f60`, matching the recorded live revision**, the working tree being one ahead only because `b2e5c7d91a04` is untracked (B-4 row corrected); the Feature Catalogue §H.1 "P0 scope defects" are stale in the product's favour (branch scope enforced at `queuing/main.py:191–203`, `:297–300`, `:422–426`); and the Limitations Report §12 still claims in-memory storage with no PostgreSQL (PO-09 evidence). §2 gained the **MP-02 satisfied** note; §7 gained the decision-window note. **Nothing staged, committed, reverted or stashed** — 98 dirty entries at the window's start, 98 again after the probe file was removed, and 99 at close, the extra entry being this report itself (O-3). Report §8.5 lists every command executed, including the two individual test files run and the one temporary probe file created inside `frontend/tests/` and removed in the same window |
| 2026-11-25 | **MP-29 worked** (responsive/touch/a11y; no dependencies) **and the MP-02 reds closed.** Recorded in §2 as **TESTED (frontend) + TESTED (backend, PostgreSQL)**: `frontend/lib/a11y.js` (new, 7 exports), `DataTable` now passes the row index (`c.render(row, ri)`, `rowProps(row, ri)`), the queue reorder goes through the tested `moveWithin` on **Alt+Arrow** with named arrows, `disabled` ends and an `aria-live` announcement, 3 i18n keys × 2 languages, and a `global.css` block (`.sr-only`, hover↔focus twins, 44 px floor, 360 px layout). **The pass found the reorder was broken for every input device**, not merely unusable by keyboard. Evidence: `a11y.test.mjs` + `a11y-page-contract.test.mjs` → **`17 passed`**; frontend suite `441/437/2/2` → **`458/454/2/2`** (Q-3 pair only); **D-1** closed (`"session_id" in template`), **D-2** closed (two-gate 403 contract, `ORGADMIN` fixture), **D-4** found and fixed (`.order_by(AuditEvent.id.desc())` over a UUID string → `timestamp.desc()`, two files), **D-3 not reproducible** and not claimed fixed; whole backend suite **`979 passed, 0 failed in 823.50s`** after being `5 failed, 972 passed` at MP-02. No schema change, no migration, no dependency, **no negative-control mutation** (disclosed), **nothing staged or committed** (O-3). §5 gained the MP-29 row; §6 the MP-29 file set; §7 now records that **every remaining work package is gated, deferred or blocked**. Report: `implementation/AMSDP_MP-29_Responsive_Touch_and_Accessibility_Implementation_Report_V1.0.md`; Docs Index annex added (count 147 → 148) |
| 2026-11-26 | **PO-D1 decided by the Product Owner: Option C — browser-based voice-pack upload becomes its own work package.** Recorded in §13; decision record `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` §7 (additive, §1–§6 untouched). **MP-04's scope is unchanged** and its report's declared deviation is closed (`AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` §2.1, §9.3, §12). New package **MP-47** opened as **PROPOSED** with a twelve-area scope, reuse inventory, dependency list, nine open owner decisions and twelve acceptance criteria: `docs/plan/AMSDP_MP-47_Browser_Voice_Pack_Upload_Scope_Proposal_V1.0.md`. No code, schema, migration or configuration changed; nothing staged, committed or pushed |
| 2026-11-26 | **Authorised commit + push to `hackathon-mvp`, and the Ubuntu migration assessment.** Recorded in **§14**. The reviewed working tree (46 entries: 17 authorised modifications + 28 new files + the owner's own `.clinerules` edit) was committed in two parts — **`31fcb45`** (36 code/test files) and **`62b2fac`** (9 documentation files) — and pushed: `fd4d365..62b2fac`, verified after a fetch as `HEAD = origin/hackathon-mvp = 62b2facd670583d84712151210dc7de3fb94f647`, 0 ahead / 0 behind. `.clinerules` **not staged**; nothing force-pushed, no history rewritten, no other branch. Review before staging: secret scan **0 real hits** (2 documentation false positives), **0** debug residue, no generated artefact. Evidence: frontend **526 / 524 pass / 0 fail / 2 skipped**, `npm run build` ✓ with `/reports`, `/queue-displays`, `/queue-history`, `/voice-packs` in the route table, backend `py_compile` exit 0 + imports OK + **34 tests collected (not executed)**. Migration position: Ubuntu `c4d8e2a91f60` → head **`e1b7c4a9d236`** through `b2e5c7d91a04` → `d3f5a7b91c24`, all three additive. **No migration executed, no reseed, no container touched.** Report: `deployment/AMSDP_Hackathon_MVP_Push_and_Ubuntu_Verification_Handover_V1.0.md` |

| 2026-11-25 | **Q-1 and Q-2 answered by the Product Owner: both APPROVED as recommended, plus a push authorisation and a demo-data authorisation** (decision record §11, Addendum A-1; plan Appendix G, Amendment A-4). Worked in the same window: **Q-1** — `backend/patient/main.py` no longer reads the host clock (the future-DOB check and the age both resolve through `common.timeutil.operational_today`, once per request), 12 new DB-free tests + a source guard; **Q-2** — the Waiting tile now reads `queue_length` and `in_queue` stays visible under its own label, one new PostgreSQL test proving the two populations differ by the appointment-less walk-ins. Evidence, negative controls, commits and the pushed remote tip: **§10**. Q-1/Q-2 rows in §4 are **superseded by §10, not edited**. Report: `implementation/AMSDP_Q1_Q2_Facility_Day_And_Dashboard_Counts_Report_V1.0.md`; Docs Index annex added (Revision 50) |
| 2026-11-25 | **Multi-display public surface worked** (WP-C.2 / WP-C.3; the largest genuinely-unimplemented authorised block). Recorded in **§11** as IMPLEMENTED + TESTED: registry models and revision `d3f5a7b91c24`, `?display=` resolution with SQL scope, department and room scope, measured estimate, `ETag`/`304`, server-side field suppression, GET-only guard and throttled disabled-display audit. Evidence: 34 new tests (`backend/tests/test_multidisplay.py`), whole backend **`1027 passed, 0 failed in 630.62s`** (`993 + 34`), frontend `467 / 465 / 0 / 2`, three negative controls (4 / 1 / 2 failures) each restored byte-identically, and one latent cross-join defect found by a SQLAlchemy warning and fixed with a regression test. The migration head is corrected to **`b2e5c7d91a04`** (plan Amendment A-5, Appendix H). MP-38/39/40 remain not started / **BLOCKED (B-4)**; `queue.display.denied` remains with MP-39. B-4 decision brief written to `deployment/AMSDP_B4_Database_Access_Decision_Brief_V1.0.md`. Report: `implementation/AMSDP_Multi_Display_DQDS_Public_Surface_Implementation_Report_V1.0.md`; Docs Index annex added (Revision 51) |
| 2026-11-27 | **The backend suites were executed for the first time in this checkout, on a disposable database.** Recorded in **§15**. Local PostgreSQL **16.4** on `127.0.0.1:55432` (corrected 2026-11-27 under Product Owner authorisation **OA-2** / audit **F-13**; this row originally read "17"); a new empty database **`amsdp_verify_1127`** migrated **zero → head** (`alembic current` → `e1b7c4a9d236 (head)`; `alembic heads` → one head); the developer database and the Ubuntu deployment neither migrated nor reseeded (§15.1 carries the corrected wording: earlier `amsdp`-targeted dashboard runs exist in retained shell history with unestablished timing). Result: **`1061 passed, 0 failed in 541.58s`**. Five **test** defects found and fixed, **no product file modified**: (1) `test_operational_reports.py` — the module's own `purge_org()` deleted the patient a module-scoped fixture had created; (2) `test_operational_reports.py` — `_queue_entry()` omitted the `NOT NULL` `token` and `patient_id`; (3) `test_display_admin.py` — the public board was addressed by row id instead of the upper-cased facility code (five call sites, corrected 2026-11-27 per audit F-05); (4) `test_display_admin.py` — **MP-45's field-visibility assertion was vacuous** (it asserted absence from a body with no doctor row) and now seeds a `called` and a `waiting` entry and asserts the row is present first; (5) `test_tracking_tokens.py` — MP-25's durable budget made the module's `_RATE.clear()` a no-op reset, so the suite exhausted the ten-per-minute budget and its own later assertions met `429`; an autouse fixture now clears `_RATE` **and** the `pqt:%` rows, and the limit is unchanged. `test_tracking_tokens.py` re-run **3×** (17 passed each) and `test_display_admin.py` **2×** (13 each), because the two that mattered were second-run defects. **Nothing committed, pushed, deployed or reseeded**; `.clinerules` untouched; no frontend run in this window |








---

## 9. Why MP-08 was not started (recorded at the point of conflict, not after)

MP-08's acceptance criterion is: *"Two calls for one entry produce two delivery rows with distinct `qce:` keys;
both audited; position unchanged."* Every ingredient of that exists today **for the two-step path**, and the
event identity already behaves correctly: `test_recall_gets_a_new_event_id` proves a recall through
missed-turn → recover → call yields a *different* `qce:` id and `call_count == 2`. What the plan adds is the
**single-step** transition `called → called`.

Implementing it literally means deleting the guarantee in
`test_duplicate_call_request_creates_no_second_event`: today, a retried or double-submitted `POST …/{"action":
"call"}` is refused with 422, so it cannot produce a second history record, a second `qce:` id, a second
delivery row or a second audible announcement. `backend/queuing/events.py` (lines 21–28) states that protection as
a design property. Trading it away for a one-word plan line would weaken exactly what MP-08 calls
"announcement-safe".

Three implementation options were identified, none of which was executed, because the choice changes business
behaviour:

| Option | What it is | Cost | Verdict |
|---|---|---|---|
| **(a) explicit `recall` action** | Add `"recall"` to `_TRANSITIONS["called"]`, map it to status `called`, record `action: "recall"` in `status_history`, and count `call` **and** `recall` records in `queuing.events.call_events`. `call` from `called` stays **422**; duplicates still cannot announce twice; the recall is a distinct, audited event with its own `qce:` id; the missed-turn path keeps working | 4 files (transition, events, UI control, tests) + one i18n key | Recommended: satisfies MP-08's intent, preserves the invariant, keeps both existing tests green |
| **(b) allow `call` from `called`** | The plan's literal wording: `"called"` gains `"call"` | 2 files | **Rejected as unsafe on its own**: a duplicated request becomes a duplicate announcement, and the 422 test must be deleted |
| **(c) keep two-step, add UI only** | No transition change; a "Recall" button performs missed-turn → recover → call | 1 file + i18n | Cheapest, and already fully supported by the server — but it records a *missed turn* on a patient who did not miss one, which is a data-quality cost |

The decision is owed by the Product Owner (Q-5). No MP-08 code exists in the tree.

### Resolution (annotated after the decision — the text above is left as written)

The Product Owner chose **option (a)**. It is implemented: `RECALL_ACTION = "recall"` and
`CALL_ACTIONS = ("call", "recall")` in `backend/queuing/events.py`; `"recall"` added to
`_TRANSITIONS["called"]` and `_NEXT_STATUS` in `backend/queuing/main.py`; the permission gate now reads
`elif data.action in ("call", "recall")`; the audit record is derived from the submitted action, so a recall writes
`queue.recall` and a first call still writes `queue.call`. `call` from `called` is unchanged at **422** and its test
still passes, so the announcement-duplication guard argued for here was not traded away. The frontend offers a
separate Recall control for `status === 'called'`, and the announcement tracker now also treats a **new
`call_event_id`** as a new call, because a recall never changes the status. Evidence: §2 MP-08 row and
`implementation/AMSDP_MP-08_Announcement_Safe_Recall_Implementation_Report_V1.0.md`. Q-5 is closed.

---

## 10. Q-1 and Q-2 closed — executed under decision record Addendum A-1 (25 November 2026)

§4's **Q-1** and **Q-2** rows are **superseded by this section and left exactly as written**. They were
written when the answer was unknown; rewriting them would erase the evidence that the question was real.

| ID | Decision | What was executed | Evidence |
|---|---|---|---|
| **Q-1** | **APPROVED** — fold the two patient-service date reads into **MP-44** | `backend/patient/main.py`: `_validate_dob` used `datetime.now().date()` and `_age_from_dob` used `date.today()` — both the **host** clock, while the queue board, dashboard and display already used `organizations.timezone`. Both now resolve through `common.timeutil.operational_today`, read **once per request** and threaded into `_patient_to_dict` (so the list endpoint does not issue one organization lookup per patient). Field names, formats, allowed values and status codes are unchanged; `today` is an optional parameter, so no existing caller or test changed | `backend/patient/tests/test_patient_facility_day.py` — **12 new tests** (zone-not-host with UTC+14 vs UTC−11, tomorrow-here-is-today-there, today-allowed/tomorrow-422/malformed/empty, birthday turnover, leap-day anniversary, default-to-facility-day, AST clock guard, one-read-per-request guard). Negative control (server clock restored) → **`1 failed, 11 passed`**, file restored byte-identically (`True`) |
| **Q-2** | **APPROVED as proposed** — Waiting = `queue_length`, In queue = `in_queue` | `frontend/pages/dashboard.js`: the **Waiting** tile now reads `today.queue_length` (it read `in_queue`); `in_queue` remains on the page in the queue panel under its **own** label (`inQueueRecords`, bn + en). `backend/appointment/dashboard.py`: the payload contract is now documented at the module and endpoint level, and `QUEUE_ACTIVE` states why `skipped` still counts. **The counts themselves were already correct** — no formula changed, because the defect was the binding, not the arithmetic | Data inspected before changing anything: `queuing.enqueue_patient` stores a walk-in with `appointment_id = NULL`, so an appointment-less patient raises `queue_length` only — the model genuinely supports the distinction, so **no limitation had to be recorded**. New PostgreSQL test `test_waiting_and_in_queue_are_different_populations` (in_queue 1 / queue_length 3 across IN_QUEUE, CHECKED_IN, BOOKED, waiting walk-in, skipped, completed and another-day states) + `test_a_queue_entry_from_another_day_is_not_todays_waiting`. Negative controls: `skipped` removed from `QUEUE_ACTIVE` → **test red at `queue_length == 3`**; tile re-aliased to `in_queue` → **`2 pass / 2 fail`**; both files restored byte-identically (`True`) |

**Database the runs used.** The suite was pointed at the **local development PostgreSQL** on
`127.0.0.1:55432` (`dbname=amsdp`, `user=amsdp`, server `16.4` compiled by MSVC, `inet_server_addr()`
= `127.0.0.1/32`) — identified before use by reading `information_schema`, `alembic_version`
(`b2e5c7d91a04`, matching the working tree) and row counts (31 tables; 141 organizations, almost all
pytest fixtures such as `conc_org_*`, `foreign_org_*`, `m6-org`). It is **not** the owner's Ubuntu
database on `:5433` and **not** a production database. No writes outside the tests' own fixture
organizations, no DDL, no migration, no reseed.

**What is still not claimed.** No `VERIFIED` and no `ACCEPTED`: no browser session and no live API call
against the deployment happened in this window (**B-2**), the midnight rollover was not observed
(**B-3**), and the demo-data authorisation was **not exercised** — the existing development data was
sufficient, and recording that is better than manufacturing rows to justify an authority.

**The push, verified.** The three path-grouped commits `e23a2ce` (backend, 4 files), `516e46b`
(frontend, 3 files) and `6fa7e6f` (docs) were pushed to **`origin/hackathon-mvp`** and nothing else:
`a4ddc2c..6fa7e6f  hackathon-mvp -> hackathon-mvp`. After a `git fetch`, local `HEAD` and
`origin/hackathon-mvp` were both **`6fa7e6fc2490bf8f0e49728d941fd742b575591a`** with
`git rev-list --left-right --count` reporting **`0  0`**. That hash is the **verification point**. The
docs-only commits that came after it — the post-push note in report §7.3 (`a1a0bdb`) and the removal of
the push marker (`29edc41`), plus the commit carrying this sentence — contain **no code change**: the
backend and frontend commits `e23a2ce` and `516e46b` are untouched, so what was verified is what ship.
22 commits went up in that push (the 19 that
had accumulated from the MP-05…MP-33 work plus these 3); the range was scanned for key/token patterns
before it left the machine and matched nothing. **`.clinerules` remains uncommitted** — its change is
the owner's own `docs/plan/` ratification note, not an agent edit — and it is now the only modified
tracked file in the tree.

<!-- §10 added 2026-11-25 under decision record Addendum A-1; §4 rows left as written (append-only). -->

## 11. Multi-display public surface executed — WP-C.2 / WP-C.3 (25 November 2026)

Executed under the Product Owner's autonomous completion instruction. Plan
responses: **Amendment A-5** (Appendix H) corrects the migration head, records the
status changes and clarifies what B-4 does and does not block. Report:
`docs/implementation/AMSDP_Multi_Display_DQDS_Public_Surface_Implementation_Report_V1.0.md`.

> **Status note (added 2026-11-27 — pointer only; nothing below is rewritten).** The statuses in the table
> are those of **25 November 2026**. **§15** records the 27 November backend execution on a scratch
> database and is the **authoritative source for the 27 November backend status**: MP-39 moved from UNRUN
> to backend TESTED (13 passed) and MP-46 from PARTIAL/UNRUN to backend TESTED. MP-38 and MP-40 remain not
> started. Read this section as history, not as current state.

| Task | Deliverable | Status |
|---|---|---|
| **MP-35** | `QueueDisplay` + `QueueDisplayDoctor` models; revision `d3f5a7b91c24` (`down_revision = b2e5c7d91a04`) creating `queue_displays` and `queue_display_doctors`; `UNIQUE (branch_id, code)`; CHECKs on scope/language/status plus two half-configuration guards; three indexes | **IMPLEMENTED, TESTED** (demo seed outstanding) |
| **MP-36** | `?display=<code>` resolver; scope as a SQL predicate; unknown / cross-branch / cross-org / disabled → the identical 404; the two-segment board's payload unchanged | **IMPLEMENTED, TESTED** |
| **MP-37** | department scope through `doctor_branches.room_id → facility_rooms.department_id`; nullable `room_name` | **IMPLEMENTED, TESTED** |
| **MP-41** | `scope_type='room'` + `room_id`, CHECK-enforced; empty room is empty | **IMPLEMENTED, TESTED** |
| **MP-42** | estimate from ≥ 3 completed consultations (mean, from `status_history`), else `AMSDP_AVG_SERVICE_MINUTES`; `int ≥ 1`; `estimate: true` | **IMPLEMENTED, TESTED** (payload) |
| **MP-43** | `board_version` over the projection only; weak `ETag`; `If-None-Match` → `304`, no body | **IMPLEMENTED, TESTED** (API) |
| **MP-44** | `operational_date` + `timezone` published on a configured board | **IMPLEMENTED, TESTED** (display slice) |
| **MP-45** | `show_room` / `show_estimated_wait` / `show_waiting_count` / `footer_text` enforced in the body builder | **IMPLEMENTED, TESTED** (server side) |
| **MP-46** | GET-only guard (`405`, `Allow: GET`, `no-store`); throttled `queue.display.disabled_requested`; zero audit rows for anonymous unknown codes | **PARTIAL** — `queue.display.denied` stays with MP-39 |
| **MP-38 / MP-39 / MP-40** | frontend language/typography, admin surface, demonstration | **not started / BLOCKED (B-4)** |

**Tests and controls.** `backend/tests/test_multidisplay.py` — 34 tests, all
passing; whole-tree backend **1027 passed / 0 failed in 630.62s** (`993 + 34`);
frontend **467 tests, 465 passed, 0 failed, 2 skipped**. Three negative controls
(scope filter removed → 4 failed; `room_name` always published → 1 failed;
`updated_at` inside the version → 2 failed), each restored byte-identically
(SHA-256 `True`). One latent defect was found by a SQLAlchemy warning during the
first green run — an estimate query filtered by `Doctor.id` inside a
`queue_entries` query cross-joined and multiplied samples — and was fixed with a
regression test.

**Database.** Local development PostgreSQL, `127.0.0.1:55432`, revision
`b2e5c7d91a04` → `d3f5a7b91c24`. `alembic current` was read **before** the
upgrade; the second `upgrade head` was a no-op; a schema snapshot (31 → 33 tables,
**zero** existing tables changed) replaced a dump because no `pg_dump` binary
exists on this host — disclosed, not glossed. The owner's deployment was **not**
contacted, opened, rebound or migrated.

**The push, verified.** Two path-grouped commits were pushed to
**`origin/hackathon-mvp`** and nothing else: `082e2a0` (backend — models,
migration, resolver and the 34-test file; 4 files, 1,289 insertions, 23
deletions) and `1f303d1` (docs — the report, the B-4 brief, Amendment A-5, this
section and Docs Index Revision 51). The remote answered
`0bd8059..1f303d1  hackathon-mvp -> hackathon-mvp`; after `git fetch`, local
`HEAD` and `origin/hackathon-mvp` were both
**`1f303d1502819f45a0e27793c1e75f1a7c9c3c29`**, and
`git rev-list --left-right --count` reported **`0  0`**. That hash is the
verification point. No force-push, no history rewrite, no tag, no other branch.
The two commits were scanned for key/token patterns before they left the machine
(`BEGIN … PRIVATE KEY`, `ghp_`, `sk-…`, `AKIA…`): **0 matches**. `.clinerules`
remains uncommitted — the only modified tracked file, and its change is the
owner's own `docs/plan/` ratification note.

<!-- §11 added 2026-11-25; §10 and every earlier section left as written. -->




---

## 12. Window of 26 November 2026 — controlled implementation after the roadmap audit

**Baseline:** `hackathon-mvp` @ `fd4d3656738dfef0885cfc86307903305aa2f08d`, working tree carrying only the
owner's `.clinerules` edit and the (then uncommitted) audit report. **Nothing was committed or pushed in this
window**; every state below is working-tree state.

**Environment, stated once for the whole section:** this Windows checkout has **no PostgreSQL** on `:5433` and
**no Docker**, so no backend test could be executed and no migration could be applied — not even to a local
database. Frontend tests run on Node 24.12.0, and additionally on **Node 22.23.5** (CI's major) fetched through
`npx`, which is what made the CI defect reproducible.

| Task | Scope actually executed | State | Evidence | Report |
|---|---|---|---|---|
| **MP-02 / MP-33** (CI truth) | Root cause of the red frontend job found **and fixed**: two test files had an unclosed `test()` callback, so later tests were nested inside a finished parent. Node 24 tolerates it; Node 22 cancels them (`cancelledByParent`) — CI failed in ~1 s at `Run frontend tests` while `npm ci` and `next build` had both passed | **IMPLEMENTED, TESTED locally — CI unproven** | Run `45651581256` (#34): backend job `succeeded` (8m 16s), frontend job `failed` at step 6 only; local reproduction under Node 22.23.5 → **2 fail, 13 cancelled**; after the fix **493 / 491 / 0 / 0 / 2** on Node 22 **and** Node 24 | `implementation/AMSDP_Controlled_Implementation_Execution_Report_V1.0.md` §4.1, §6 |
| **MP-39** | Display administration: `queue.display.manage` (inside `queue.*`, no new role, delegable set untouched), `GET/POST /api/v1/queue/displays` + `PATCH /api/v1/queue/displays/{id}`, one audit row per write with before/after, an admin page with a copyable display URL, pure rules in `frontend/lib/displays.js` | **IMPLEMENTED** — backend tests authored, **UNRUN** | `frontend/tests/display-admin.test.mjs` **11 pass**; `backend/tests/test_display_admin.py` **13 collected**; `py_compile` OK; route table shows the three paths | same report §4.2 |
| **MP-46** | `queue.display.denied` on the write routes, one row per denial: the specific row is written before the refusal, and `common/denial_audit.py` strips the internal marker and skips its generic `request.denied` row (Q-2 §10 / AC-21). Anonymous probes still write nothing | **IMPLEMENTED** — **UNRUN** | As MP-39; the duplicate-suppression assertion lives in the same module | same report §4.2, §8 |
| **MP-38 / MP-37 / MP-42 / MP-43 / MP-45** (page halves) | Board rewritten: `?lang=` → configured `display.language` → device preference **only** when no display is configured (so clearing a browser changes nothing); display name in the header; `clamp()` TV typography with the token largest; room label with an em dash; estimate with `≈` and the words "estimated wait"; facility footer; `If-None-Match` / `304` with no state change | **IMPLEMENTED, TESTED** | `frontend/tests/display-board.test.mjs` **9 pass**; `npm run build` ✓ | same report §4.3 |
| **MP-28** (residue) | The board's and the tracking page's page-local `{bn,en}` dictionaries removed into `lib/i18n.js`; the shared coverage test now enforces both | **IMPLEMENTED, TESTED** | 493-test suite green on both Node majors; `i18n-coverage.test.mjs` unchanged and passing | same report §4.3 |
| **MP-35** (seed) | `DEMO_DISPLAYS` + `_seed_displays()`: two boards in one branch, different language, scope and footer; idempotent, organisation pinned to `DEMO_ORG` | **IMPLEMENTED — not executed** | Module compiles and imports; `DEMO_DISPLAYS` reads back as `['cardio','main-hall']` in `demo-br-001`. **No database was available, and no live database was touched** | same report §4.4 |
| **MP-24** | Queue-history screen consuming the existing `/api/v1/queue/history`, with a query builder that omits empty filters, a tally that never re-classifies, and pagination | **IMPLEMENTED, TESTED (frontend)** | `frontend/tests/queue-history.test.mjs` **6 pass**; the test also asserts the route still owns scope, 404 and "every status" | same report §4.5 |
| **MP-25** | Durable, cross-process rate budget (`tracking_rate_buckets` + `common/rate_limit.py::hit()`, one `INSERT … ON CONFLICT`), wired into the tracking route with a documented in-process fallback; `estimate` flag in the payload; printable token card with QR | **IMPLEMENTED, partially TESTED** | Migration `e1b7c4a9d236` (`down_revision='d3f5a7b91c24'`, single head verified with `ScriptDirectory`) executed on a **scratch SQLite** DB: table created, second `upgrade head` a no-op, `downgrade` clean. `backend/tests/test_tracking_rate_limit.py` **5 collected, UNRUN** (no PostgreSQL) | same report §4.6 |
| **MP-23** | `backend/appointment/reports.py` — one endpoint, five BR §43 dimensions, a `reconciliation` block, token-derived branch scope, `percent: null` without published capacity. **Plus the report screen Option A requires**: `frontend/pages/reports.js` (day/period, branch, doctor) and `frontend/lib/operational-report.js` | **IMPLEMENTED; compiled; frontend TESTED and BUILT; 16 backend tests collected, NOT executed** | `py_compile` exit 0; `pytest --collect-only` → *16 tests collected*; an attempted run fails at fixture setup with `psycopg2.OperationalError … port 5433 … Connection refused` — **no database on this host**. `frontend/tests/operational-report.test.mjs` **12 pass**; `next build` exit 0 with `/reports` (6.8 kB) | `AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` §3, §5 |
| **MP-09, MP-13, MP-14, MP-15, MP-30** | Deliberately not started: PO-04 + the rehearsal gate, and PO-01 respectively | **unchanged** | Report §3 | same report §3, §11 |

**What this window did not do.** It did not commit, push, deploy, reseed, or reach any database; it did not
apply `d3f5a7b91c24` or `e1b7c4a9d236` anywhere; it did not mark anything TESTED on the backend, VERIFIED or
ACCEPTED; and it did not answer any Product Owner question.

<!-- §12 added 2026-11-26; §11 and every earlier section left as written. -->

---

## 13. Window of 26 November 2026 (second) — PO-D1 decided; MP-47 opened

**Nothing in §1–§12 is rewritten.** This section records one Product Owner decision and the work package it creates.
The change-log row of the same date sits in §8.

### 13.1 Decision applied

| Field | Value |
|---|---|
| Decision | **PO-D1 — Option C**: browser-based voice-pack upload is managed through a **separate work package** |
| Date | 26 November 2026 |
| Recorded | `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` **§7** (new section; §1–§6 preserved verbatim) |
| Rationale (owner) | "Preserve the approved MP-04 scope and manage the additional upload capability independently." |
| Closes | **PO-D1** as raised in the MP-04 report §9.3 — the register never carried it as a row of its own, so no §4 row is retired |

### 13.2 New work package

| Task | Scope | State | Evidence / document |
|---|---|---|---|
| **MP-47** | **Browser-based voice-pack upload.** Twelve scoped areas (U-01…U-12): the upload surface, existing format/size ceilings, file validation and itemised error reporting, pre-submission auditioning, version creation inside the existing lifecycle, roles/capabilities, org and platform scope restrictions, audit and traceability, secure handling and storage, failure and recovery, frontend/backend tests, browser acceptance. Reuse-first: the recommended transport is the **existing** `POST /api/v1/voice-packs` contract, so no backend change is proposed | **PROPOSED** — Product Owner-authorised as its own package; awaiting nine owner decisions (U-D1…U-D9), a specification, and implementation authorisation. **Not implemented, not tested, not accepted** | `docs/plan/AMSDP_MP-47_Browser_Voice_Pack_Upload_Scope_Proposal_V1.0.md` (§2 scope, §4 options, §5 dependencies, §6 risks, §7 open decisions, §8 negative paths, §9 tests, §10 acceptance) |

**Identifier justification.** MP-47 is the next free identifier: `MP-01…MP-46` are all in issue (highest **MP-46**,
in this register and in `AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`), and a repository-wide search found no
occurrence of `MP-47`, `MP-48`, `MP-49` or `MP-5x` anywhere in `docs/`, `backend/` or `ai_factory/docs/`.

### 13.3 MP-04 — scope unchanged, and now confirmed

| Task | Position |
|---|---|
| **MP-04** (voice-pack admin UI) | **Scope unchanged.** Browser upload is **excluded** from MP-04 by Product Owner decision, not by agent preference. The exclusion is no longer a declared deviation (MP-04 report §10), and MP-04 must be assessed and accepted against its existing approved requirements **without** treating the missing upload form as a defect |
| **MP-23** (BR §43 reporting) | **Scope unchanged** by PO-D1 |
| Status of both | Unchanged: MP-04 = IMPLEMENTED · frontend TESTED · BUILD VERIFIED · not browser-verified · not accepted. MP-23 = IMPLEMENTED · frontend TESTED · BUILD VERIFIED · backend **NOT EXECUTED** · not accepted |

> **Status note (added 2026-11-27 — pointer only; the row above is left as written).** MP-23's backend
> **NOT EXECUTED** was closed on 27 November 2026: **§15** records 16 passing backend tests and is the
> authoritative source for that status. MP-04 is genuinely unchanged, as the row says. Nothing here is
> upgraded beyond TESTED, and nothing is VERIFIED or ACCEPTED.

### 13.4 What MP-47 needs before any code is written

1. Answers to **U-D1…U-D9** (proposal §7) — containers offered in the browser, transport at the documented ceilings,
   storage location and quota, retention of superseded assets, whether `422` refusals are audited, whether an
   `org_admin` may upload, manifest handling, checksum confirmation, and route placement.
2. A specification that turns U-01…U-12 into requirement statements traceable to the acceptance criteria.
3. **Explicit implementation authorisation** — PO-D1 approves the *package*, not the build.

### 13.5 What this window did not do

No code, test, schema, migration, seed, container or configuration was changed. The existing suites were re-run only
to prove the documentation amendment changed no behaviour (frontend **526 tests / 524 pass / 0 fail / 2 skipped**;
`pytest --collect-only` **16 collected**; backend execution still blocked — no PostgreSQL on this host). Nothing was
staged, committed, pushed, migrated, reseeded or deployed, and no Product Owner question beyond PO-D1 was answered.

<!-- §13 added 2026-11-26; §12 and every earlier section left as written. -->

---

## 14. Authorised commit, push and Ubuntu handover (2026-11-26)

Added after §13 on the Product Owner's instruction *"AMSDP — Authorisation to Prepare Commit, Push and Ubuntu Verification"*. §1–§13 are left exactly as written; nothing above is re-labelled by this section.

### 14.1 What was committed and pushed

| | |
|---|---|
| Code commit | **`31fcb458ddd8d8c9022d6d72e7cb3ccdac70b60c`** — 36 files (MP-23, MP-25, MP-39, MP-46, MP-35, MP-38/41/45, MP-24, MP-04, MP-28, MP-02/MP-33) |
| Documentation commit | **`62b2facd670583d84712151210dc7de3fb94f647`** — 9 files (decision record, MP-23/MP-04 reports, execution report, roadmap audit, MP-47 proposal, this register's §13, docs index Revision 52) |
| Push | `git push origin hackathon-mvp` → **`fd4d365..62b2fac`**, then docs-only **`62b2fac..f41a6ac`** (this section's record) and the correction commit that follows it |
| Verified after the push | `HEAD` = `origin/hackathon-mvp`, `0 ahead, 0 behind` after a fetch; the code tip `62b2fac` is an ancestor of the tip, which is the check the handover report §7.2 uses instead of a hardcoded SHA. The only remaining working-tree entry is ` M .clinerules` (the Product Owner's own edit, deliberately not staged) |
| Excluded on purpose | `.clinerules`; `frontend/.next` and `frontend/.audio-originals-backup` (ignored build/backup output); no unrelated, unexplained or owner-owned file was staged |

Attribution, per-file, is in the handover report §2: staging was **by explicit path**, never `git add -A`.

### 14.2 Migration position — Ubuntu versus the code

| | Revision |
|---|---|
| Ubuntu demo database (Product Owner-reported) | `c4d8e2a91f60` |
| Head of the committed tree | **`e1b7c4a9d236`** |
| Required path | `b2e5c7d91a04` → `d3f5a7b91c24` → `e1b7c4a9d236` — **three revisions, single head, no branch, no merge** |

All three are **additive**: they create `schedule_blocks`, `queue_displays` + `queue_display_doctors`, and `tracking_rate_buckets`, with their indexes and checks; **no existing table, column, constraint, index or row is modified**, and each is idempotent and reversible. The demo data is therefore compatible, with two consequences worth stating: the new boards and blocks start **empty** (correct defaults), and the demo seed is **not** run by a migration.

**Nothing was migrated, reseeded, rebuilt or restarted.** The assessment, the backup requirement (`_tools/pg_backup.sh` before any upgrade), the risk register **R-M1…R-M6** and the exact Ubuntu commands are in `deployment/AMSDP_Hackathon_MVP_Push_and_Ubuntu_Verification_Handover_V1.0.md` §6–§7.

### 14.3 Status after this window

- **MP-04** — IMPLEMENTED · frontend TESTED · BUILD VERIFIED · **not browser-verified** · not accepted. Scope unchanged by PO-D1.
- **MP-23** — IMPLEMENTED · frontend TESTED · BUILD VERIFIED · backend **NOT EXECUTED** · not accepted.
- **MP-38 / MP-39 / MP-41 / MP-45** — code committed; **not browser-verified**; the public board and the admin screen both need `d3f5a7b91c24` applied before they can be checked.
- **MP-47** — **PROPOSED**. Nine decisions (U-D1…U-D9), no specification, no implementation authorisation.
- **Nothing is ACCEPTED**, and the backend suite has **not** been executed anywhere in this window.

### 14.4 What §14 does not claim

It does not claim the migration works (it was never run), that the backend is green (34 tests collected, none executed), or that any screen works in a browser. Each of those needs the Ubuntu checklist in the handover report §8, run under a separate authorisation for the migration window.

<!-- §14 added 2026-11-26; §13 and every earlier section left as written. -->


---

## 15. Backend execution on a scratch database (27 November 2026)

**Why this section exists.** §12 and §14 both recorded the same blocker and the same honest consequence:
**no backend test had ever been executed in this checkout**, so MP-23, MP-25, MP-39, MP-45 and MP-46 stood at
*IMPLEMENTED, UNRUN*. That blocker was never a product defect — it was "there is no database on this host".
A PostgreSQL **16.4** server is listening on `127.0.0.1:55432` in this window (corrected 2026-11-27 under OA-2 / audit F-13; the §15.1 annotation below carries the finding and is now **executed**), so the blocker was closable, and this
section records the attempt, the five defects it exposed, and the result.

**Nothing was committed or pushed.** The baseline is the docs tip **`71226e8`** plus, at close, three modified
tracked files: the owner's own `.clinerules` edit (untouched, as §11 requires) and the three test files named
in §15.3. **No product file was modified in this window** — every defect found was in a test.

### 15.1 Environment and database, stated exactly

| | |
|---|---|
| Host | Windows checkout, `E:\amsdp`, `.venv` Python |
| PostgreSQL | **16.4**, listening on `127.0.0.1:55432` (verified this window; **corrected 2026-11-27 under OA-2 / audit F-13** — the row read "17") |
| Database used | **`amsdp_verify_1127`** — an **empty** database created for this window; then a **second run on a separate scratch database, `amsdp_verify_1127b`**, to repeat the whole suite without inherited rows. **Corrected 2026-11-27 under OA-2 / audit F-08:** no retained artefact records that database being created or migrated — the retained `amsdp_dbs.txt` (11:20:38) predates its existence — so "created empty and migrated zero → head" is **not claimed**; the second green run is real, its creation and migration transcript is **missing** |
| Database **not** used | the developer database `amsdp` on the same server, and the Ubuntu deployment (`c4d8e2a91f60`). Neither was **migrated or reseeded** in this window, and neither carried a whole-suite run. **Corrected 2026-11-27 (audit F-01):** an earlier version of this row said the developer database was "neither contacted, opened nor migrated"; three earlier dashboard test invocations against `…/amsdp` do remain in retained shell history, and their exact timing and any effect on that database are **not** established by the available evidence. The Ubuntu deployment was not contacted, opened or migrated |
| Connection override | `AMSDP_DATABASE_URL=postgresql+psycopg2://amsdp@127.0.0.1:55432/amsdp_verify_1127` for every command below |
| Migration | `alembic upgrade head` from **zero** on the empty database; `alembic current` → **`e1b7c4a9d236 (head)`**; `alembic heads` → **one** head, `e1b7c4a9d236` |
| Docker | not used; no container, no compose service, no deployment artefact touched |

The zero-to-head run is the first time the three additive revisions (`b2e5c7d91a04` → `d3f5a7b91c24` →
`e1b7c4a9d236`) have been applied as a **chain from an empty database**. It is evidence for the migrations
themselves on a disposable database; it is **not** evidence for the Ubuntu upgrade path, which remains the
handover report §8 checklist.

> **Audit annotations (independent audit, 2026-11-27 — additive; the table above is not otherwise rewritten).**
>
> 1. **Engine version (audit F-13).** The row above says PostgreSQL **17**. Three local artefacts say
>    otherwise: `…\AppData\Local\amsdp\pgdata\PG_VERSION` = `16`, `pgsql\bin\pg_config.exe --version` =
>    `PostgreSQL 16.4`, and `pg.log` line 1 = `starting PostgreSQL 16.4 …` with no restart since
>    2026-11-24 10:59:53. The executions are therefore evidence on **PostgreSQL 16.4**. The same "17"
>    appears in the §8 change-log row for 2026-11-27 and in Docs Index Revision 54. The correction is
>    **not** applied here because this phase did not authorise it; it is requested in
>    `docs/audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` §13 (A-2).
> 2. **Second-database provenance (audit F-08).** No retained artefact records `amsdp_verify_1127b` being
>    created or migrated, and `amsdp_dbs.txt` (11:20:38) predates its existence. The second green run is
>    real; "created empty and migrated zero → head" is the narrative, not a captured fact. Read it as "a
>    second run on a separate scratch database".
> 3. **Rate-limit fixture (audit F-04).** The `pqt:%` reset added to `tests/test_tracking_tokens.py`
>    deletes rows across the whole shared test database and clears a process-global dict. It is correct
>    for a single-process run; it is **not** concurrency evidence, and `pytest-xdist` should not be
>    introduced on `backend/tests/` until that is scoped.
> 4. **Evidence.** Artefact inventory, SHA-256 digests and a claim-by-claim grading:
>    `docs/testing/AMSDP_Backend_Execution_Evidence_27Nov2026_V1.0.md`. Full audit:
>    `docs/audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` (verdict: **PASSED WITH CONDITIONS**).

### 15.2 The result

**Whole backend suite: `1061 passed, 0 failed in 541.58s (0:09:01)`** — one process, `-q --tb=line`, against
`amsdp_verify_1127`. Every collected test ran; none was skipped, deselected or xfailed.

The modules that carry the work packages this section is about, each executed as its own run as well as inside
the whole-suite run:

| Module | Result | What it now proves |
|---|---|---|
| `tests/test_operational_reports.py` | **16 passed** | MP-23's five BR §43 dimensions, reconciliation block and token-derived branch scope |
| `tests/test_display_admin.py` | **13 passed** | MP-39's three routes, `queue.display.manage`, before/after audit, plus MP-45's field suppression and MP-46's `queue.display.denied` row |
| `tests/test_multidisplay.py` | **34 passed** | MP-35…MP-45's public surface: scope, estimate, `ETag`/`304`, room and department scope |
| `tests/test_denial_audit.py` | **8 passed** | MP-46's shared machinery: one row per refusal, marker stripped, no duplicate `request.denied`, no PII attribution from a forged token |
| `tests/test_tracking_rate_limit.py` | **5 passed** | MP-25's durable budget through `common/rate_limit.py::hit()` — one `INSERT … ON CONFLICT` |
| `tests/test_tracking_tokens.py` | **17 passed** | MP-25's durable budget as the limiter the tracking route actually charges (see §15.3 defect 5) |
| `tests/test_seed_demo.py` | **3 passed** | MP-35's demo seed executes against a real schema, idempotent, organisation-pinned |
| `tests/test_queue_room_snapshot.py` | **15 passed** | the room snapshot the board reads |
| `tests/test_dqds.py` | **26 passed** | the historic board's own contract, unchanged by MP-45 |
| `tests/test_e2e.py` | **21 passed** | the end-to-end booking → queue journey |

Repeatability was checked rather than assumed: `tests/test_tracking_tokens.py` was executed **three times in a
row (17 passed each)** and `tests/test_display_admin.py` twice (**13 passed each**) after the fixes in §15.3,
because the two defects that mattered were *second-run* defects.

The whole-suite run was then repeated on a **second, pristine database** — `amsdp_verify_1127b`, created empty in
this window and migrated zero → head, so the chain was printed revision by revision (`… c4d8e2a91f60` →
`b2e5c7d91a04` → `d3f5a7b91c24` → `e1b7c4a9d236`) — with the same command:

**`1061 passed, 0 failed in 542.27s (0:09:02)`.**

The first run inherited rows from the per-file rollout; the second inherited nothing. Both agree, so the green
result does not depend on leftover data — which is precisely the failure mode defect 5 belonged to.

**Display-admin denial coverage was checked rather than assumed**, because MP-46's rows are asserted in
three places and it would be easy to claim one while only another exists: `tests/test_display_admin.py`
holds the **route-specific** assertions (`queue.display.denied` written exactly once per refused write,
attributed to the caller's own organisation, with no second generic `request.denied`);
`tests/test_denial_audit.py` holds the shared middleware machinery (marker stripped, header not leaked, no
PII from a forged token); and `tests/test_multidisplay.py` holds the **public-surface** half — the
disabled-display throttle (`test_a_disabled_display_404s_identically_and_is_audited_once`: one
`queue.display.disabled_requested` row for repeated requests) and the anonymous-probe rule
(`test_unknown_codes_write_no_audit_rows`: 100 probes, zero rows), plus the `405` verb refusal. All three
modules ran green, and no test was added for MP-46 in this window.

> **Audit note (2026-11-27, F-02 — this supersedes nothing above; it qualifies it.)** "No coverage gap" holds
> for **AC-21**, which counts rows. It does **not** hold for the full text of **MD-19**, which lists
> `queue.display.denied` as carrying "actor, **capability**, org/branch": no capability identifier is
> persisted and no test asserts one (a search for `capability` in all three modules returns zero matches).
> MP-46 therefore stays **TESTED**, and the question is with the Product Owner:
> `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md`. See also
> `docs/audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` §8.

### 15.3 The five defects the execution exposed

All five are **test** defects. None is a product defect, and none was visible by reading code that looked
correct: each is a false assumption that only fails when the suite actually runs.

1. **`tests/test_operational_reports.py` — a module-scoped fixture wiped by the module's own purge.**
   `purge_org()` deletes `patients` (business rows) but deliberately keeps the organisation, branch, doctor and
   staff reference rows, so the module-scoped `ensure_patient` was erased by the first test and every later test
   ran without its patient. The patient is now re-created inside the autouse `clean` fixture.
2. **`tests/test_operational_reports.py` — a fixture that omitted two `NOT NULL` columns.**
   `_queue_entry()` inserted a `queue_entries` row without `token` and `patient_id`. The schema refuses it, so the
   fixture now supplies `token=f"T{position}"` and `patient_id=PATIENT`. The insertion error had been read as a
   report failure, which is why the distinction mattered.
3. **`tests/test_display_admin.py` — the public board addressed by the wrong identifier.**
   The route is `/api/v1/queue/display/{ORG_CODE}/{BR_CODE}` and resolves the **upper-cased facility code**, not
   the row id. **Five** call sites passed lower-case ids (`test_display_admin.py:226, 231, 296, 309, 310` — the
   `public`, `historic`, `quiet`, `switched-off` and `no-such-board` requests; an earlier version of this
   paragraph said four — corrected 2026-11-27, audit F-05). `ORG_CODE` / `BR_CODE` now derive from `ORG.upper()` /
   `BR.upper()`.
4. **`tests/test_display_admin.py` — MP-45's field-visibility assertion was vacuous.**
   The test asserted that switched-off fields were absent from a public body that contained **no doctor row at
   all**: the body lists a doctor only when that doctor has a queue entry on the facility's day, so "absent" was
   trivially true and the test could not have failed even if MP-45 were broken. It now seeds one `called` and one
   `waiting` entry (the body publishes a token **only** for the currently-served patient, never for a merely
   waiting one), asserts the row is really present — `assert "D-001" in raw` — and only then asserts that the
   switched-off fields are missing. `_purge()` gained the matching `queue_entries` / `patients` deletes, in FK
   order, because the module's business rows are now its own.
5. **`tests/test_tracking_tokens.py` — the reset hook stopped resetting when MP-25 landed.**
   The module was written when the tracking budget was the in-process `_RATE` dict, so three tests called
   `_RATE.clear()` to make their window deterministic. MP-25 moved the budget into `tracking_rate_buckets`, one
   durable row per `pqt:<ip>`. `_RATE.clear()` therefore became a **no-op reset**: the seventeen tests share one
   `testclient` address, the ten-per-minute budget was exhausted by the module itself, and later assertions met
   `429` where they expected `200` / `404`. Two suites — `test_tracking_rate_limit.py` and this module — were green
   in isolation and contradictory together. The fix keeps the limit intact and restores hermeticity: an autouse
   fixture calls `_reset_tracking_budget()`, which clears `_RATE` **and** the `pqt:%` rows before each test, and
   the three inline `_RATE.clear()` calls were replaced by it. **The limit is not weakened** — the budget is still
   charged, still asserted, and the 12-request test still requires its `429`.

Defect 5 is the one worth carrying forward: it is what an unexecuted suite hides. MP-25's own tests and the
pre-existing M9-B tests each passed alone and disagreed together, and only a **whole-suite** run could show it.

### 15.4 Status after this window

| Task | Before | After | What is still missing |
|---|---|---|---|
| **MP-23** | IMPLEMENTED · frontend TESTED · BUILD VERIFIED · backend **NOT EXECUTED** | IMPLEMENTED · frontend TESTED · **backend TESTED (16 passed)** · BUILD VERIFIED | VERIFIED, ACCEPTED |
| **MP-39** | IMPLEMENTED · backend **UNRUN** | IMPLEMENTED · frontend TESTED (11) · **backend TESTED (13)** | VERIFIED, ACCEPTED |
| **MP-45** | IMPLEMENTED · TESTED (server side, unrun) | IMPLEMENTED · **backend TESTED**, and the visibility test is now **non-vacuous** | VERIFIED, ACCEPTED |
| **MP-46** | PARTIAL · **UNRUN** | IMPLEMENTED · **backend TESTED** (8 denial-audit + the display-denial assertions) | VERIFIED, ACCEPTED |
| **MP-25** | IMPLEMENTED · partially TESTED · rate budget **UNRUN** | IMPLEMENTED · **backend TESTED** (5 + 17) · the durable budget is the limiter actually in force | a multi-worker deployment run, VERIFIED, ACCEPTED |
| **MP-35** (seed) | IMPLEMENTED — not executed | IMPLEMENTED · **seed executed** (`3 passed`) | the demo-data authorisation still unexercised |

**MP-04 is unchanged** — it has no backend surface in this window's suites, and §13.3's "not browser-verified,
not accepted" stands.

### 15.5 What §15 does not claim

- **No VERIFIED.** Nothing here is a browser session, a live API call against the deployment, or a database read
  of the demo data. §7's evidence standard is untouched: a green suite is TESTED, not VERIFIED.
- **No ACCEPTED.** Acceptance is the Product Owner's, and no question was asked or answered in this window.
- **No CI.** Nothing was pushed, so no workflow ran; the code is unverified by CI until a push happens, and
  §14.1's pushed tip `62b2fac` remains the last CI-relevant commit.
- **No frontend run.** The frontend suites were not re-executed; their last recorded state stands (§14:
  526 / 524 pass / 0 fail / 2 skipped). This window touched no frontend file.
- **No migration outside the scratch databases.** `amsdp_verify_1127` and `amsdp_verify_1127b` are disposable and
  are **not** the developer database, the demo database or the deployment.
- **Not a claim that the five defects were the only ones.** They are the ones the suites showed; the basis for
  that claim is the 1,061-test run, not a reading of the code.

<!-- §15 added 2026-11-27; §14 and every earlier section left exactly as written at that time. The audit
     corrections of 2026-11-27 (findings F-01, F-03, F-05, F-06) afterwards amended §8, §11 and §13.3 and added
     the annotations under §15.1 and §15.2. No status was changed. See
     docs/audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md. -->


---

## 16. Window of 27 November 2026 (second) — F-02 closed, MP-38 defect fixed, backlog re-derived

**Nothing in §1–§15 is rewritten.** This section records implementation work executed after commit
`31fcb45` and after the 27 November audit. Report:
`docs/implementation/AMSDP_MP-46_MP-38_Compliance_Implementation_Report_V1.0.md`.

### 16.1 Baseline

| Field | Value |
|---|---|
| Branch / HEAD | `hackathon-mvp` @ `71226e8` (unchanged at the end: nothing was committed) |
| Pre-existing modifications | All preserved; the `.clinerules` owner edit untouched |
| Disposable database | **new** `amsdp_verify_1128`, migrated zero → head (`e1b7c4a9d236`, single head) |
| No other database | `amsdp`, `amsdp_verify_1127`, `amsdp_verify_1127b`, `amsdp_mp16_scratch`, `amsdp_verify_2829` untouched |

### 16.2 Work executed

| Item | Change | State |
|---|---|---|
| **MP-46** (finding **F-02**) | `displays.py::_denied()` now records `after["capability"] = "queue.display.manage"` on **both** call sites (403 capability refusal and 404 non-owned row), completing the MD-19 triple. No migration: `audit_events.after` is JSON | **IMPLEMENTED, TESTED** |
| **MP-38** (new finding **MP-38-D1**) | The public board threw a `ReferenceError` — and rendered blank — for **every non-branch display**, because `scopeLabel(display,T)` passed an undefined `T` to a module-scope helper that referenced the component's `tr`. The translator is now a parameter (`scopeLabel(display,tr)`). This affected the **seeded `cardio` department board**, i.e. the demonstration | **IMPLEMENTED, TESTED** |
| **MP-24** | New `backend/tests/test_queue_history.py` (8 tests). **Corrected 2026-11-27 under OA-2 / RO-01:** the route was **not** untested — `backend/queuing/tests/test_queue.py:1141`–`:1250` already carried **eight** queue-history tests, including four non-disclosing **404** assertions. The new file adds *different* coverage: every status including `completed`, the `?status=` filter without re-classification, an invalid-date **422**, and a foreign doctor id | **TESTED — backend coverage extended, not created** |

### 16.3 Evidence

| Run | Result |
|---|---|
| Focused display band, before and after the edits | **73 passed** / **73 passed** |
| `tests/test_queue_history.py` | **8 passed** |
| Negative control A (branch check disabled) | **2 failed** → restored, SHA-256 match |
| Negative control B (status filter disabled) | **1 failed** → restored, SHA-256 match |
| Whole backend suite, after the MP-46/MP-38 changes | **1061 passed, 0 failed** (882.22s) |
| Whole backend suite, including the new module | **1069 passed, 0 failed** |
| Frontend | **527 tests · 525 pass · 0 fail · 2 skipped**; `display-board.test.mjs` 10 pass (was 9) |
| Frontend guard vs pre-fix source | **3/3 assertions fail** — the guard is effective |

### 16.4 Re-derived statuses that differ from the audit of 26 November

The audit was written at `fd4d365`; commit `31fcb45` landed after it. Re-checking the tree at
`71226e8` shows its multi-display matrix (§H.4) is materially stale:

| Item | §H.4 said | Tree at `71226e8` |
|---|---|---|
| **MP-39** | NOT IMPLEMENTED | IMPLEMENTED, TESTED (13 backend + 11 frontend) |
| **MP-38** | NOT IMPLEMENTED | IMPLEMENTED; **defective** until §16.2 |
| **MP-46** | 3/4, `queue.display.denied` absent | IMPLEMENTED, TESTED; MD-19 field now complete |
| **MP-35** | seed deliverable outstanding | IMPLEMENTED (`DEMO_DISPLAYS`, `_seed_displays`) |
| **MP-37 / MP-42 / MP-43 / MP-45** | page half absent | page halves implemented and asserted |
| **MP-24** | TESTED (frontend) | backend now TESTED as well |

**Re-derived counts (47 items):** 28 TESTED, 3 PARTIAL, 5 BLOCKED, 2 GATED, 5 DEFERRED,
4 SEQUENCED. **No unblocked feature work remains in the multi-display band.** The full table is §8 of
the report.

### 16.5 What this window did not do

It did not commit, push, deploy, reseed or migrate anything outside `amsdp_verify_1128`; it did not
start or stop a container; it did not run a browser, so **nothing became VERIFIED**; it did not touch
`.clinerules`; it introduced **no parallel test execution** (audit A-3 untouched); and it did **not**
correct the "17" documentation error of **F-13** — the server was observed reporting 16.4, and the
wording fix remains behind its own authorisation at the time of writing — **it was authorised later the same day by the Product Owner (OA-2) and has since been applied; see §17.2 and §17.4**.

<!-- §16 added 2026-11-27; §15 and every earlier section left exactly as written. -->

---

## 17. PO-DEC-01, the OA-2 correction package and the CI investigation (27 November 2026, later)

**Authority.** Product Owner response to the consolidated decision pack, **2026-11-27**:

- **PO-DEC-01** — MD-19 / MP-46 / F-02: **Option A, persist the capability field**.
- **OA-2 — APPROVED with limited scope**: documentation-only corrections — RO-01, RO-04, RO-05, RO-07, T-3, T-4,
  T-5, T-7, T-8, F-13, and F-08/RO-03.
- **T-1** — investigate the existing frontend CI failure *using available evidence, without committing or
  pushing*.
- **OPC-1…OPC-4** — interpretation confirmations (queue targeting remains doctor-set; labelled minute estimate;
  caller/target branch via `target_id`; PO-02 stays open).
- **Not granted:** **OA-1** and **OA-3…OA-8**; **PO-DEC-02…PO-DEC-11** (MP-47) remain deferred until the
  demonstration is complete; MP-11/12/21/26/27 stay deferred; MP-09/13/14/15 stay sequenced; **O-1** is not
  authorised.

**Scope discipline.** Documentation only. §1–§16 are preserved; **four factual sentences** inside them are
corrected in place because OA-2 names them (F-13 three times, F-08 once), each marked with its authority and the
wording it replaced. Everything else in this package is **appended**. No file under `backend/` or `frontend/`,
no test, no migration, no configuration, no database and no deployment was touched, and **nothing was staged,
committed, pushed or reseeded**.

### 17.1 The decision — PO-DEC-01 (MD-19 capability field)

| | |
|---|---|
| **Question** | Does MD-19 require the capability identifier to be **persisted**, or is "capability" a description of what the denial is about? |
| **Answer** | **Option A — persist it.** The field is required; `after.capability = "queue.display.manage"` on both denial paths is **approved**; no specification amendment and no code change follow from the decision |
| **Decision record** | `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md` **§11** |
| **Effect on MP-46** | **None on status.** MP-46 stays **TESTED** — still **not VERIFIED**, **not ACCEPTED** |
| **Effect on MD-19** | **None.** No amendment, no Appendix E edit, no deviation row; Option B and Option C are not adopted |
| **Effect on code/tests/schema** | **None.** No file changed to record the answer |

**The sequence is recorded, not laundered.** `_denied()` gained the field in this day's second window **before**
any answer existed, while the implementation report §4.1/§9 recorded that no Product Owner decision was
required — an agent reconciliation, not an owner decision. Option A ratifies the **content that resulted**; it
does **not** convert the earlier write into an authorised act. Preserved as **RO-02** in
`docs/audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` §3.2.

### 17.2 Status corrections and the corrected backlog tally (RO-04, RO-05, T-3, T-4)

| Item | Label in §13.3 / §16.4 | Corrected reading (authority) |
|---|---|---|
| **MP-30** | GATED (undefined) | **IMPLEMENTATION-READY as a verification task; BLOCKED on live evidence** — **PO-01 is CLOSED** (T-3) |
| **MP-34** | GATED (PO-09) | **IMPLEMENTED — awaiting Product Owner review/acceptance** — **PO-09 is CLOSED** (T-4, RO-04) |
| **MP-33** | GATED / BLOCKED on CI | **BLOCKED on push + an observable CI run** — OA-1 local commits **complete** (`71226e8..32ae59a`, 5 commits, unpublished); remote CI cannot observe an unpublished branch; no owner decision outstanding, no code defect (RO-04) |
| **MP-09, MP-13, MP-14, MP-15** | GATED (PO-04) | **SEQUENCED** — PO-04 authorises them on the first clean rehearsal; none has occurred |
| **QUE-005** | "the one surviving P0" | **Implementation present; acceptance outstanding** — the reorder guard at `backend/queuing/main.py:651`–`:668` validates permission, organisation scope and queue homogeneity (T-8) |
| **MP-24 coverage** | "no backend test existed" | **Eight queue-history tests already existed** at `backend/queuing/tests/test_queue.py:1141`–`:1250`; the 27 Nov file extends coverage (RO-01) |

**Corrected tally — 48 rows, 0 GATED** (replacing §16.4's "47 items … 2 GATED"):

| Class | Count | Items |
|---|---:|---|
| **TESTED** | 28 | MP-16, 23, 24, 25, 28, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46 (16) + MP-02b, 05, 06, 07, 08, 10, 17, 18, 19, 20, 22, 29 (12) |
| **PARTIAL** | 3 | MP-01, 02, 04 |
| **BLOCKED** | 6 | MP-03, **30**, 31, 32, 33, 40 |
| **IMPLEMENTED — awaiting acceptance** | 1 | MP-34 |
| **SEQUENCED** | 4 | MP-09, 13, 14, 15 |
| **DEFERRED** | 5 | MP-11, 12, 21, 26, 27 |
| **PROPOSED (deferred by PO-D1)** | 1 | **MP-47** |
| **GATED** | **0** | — |
| **Total** | **48** | 16+12+3+6+1+4+5+1 = **48** |

**Why 48 and not 47.** The earlier tally counted **MP-02b** (a named sub-item of MP-02) as its own row and
**omitted MP-47** — which `MP-47` occurs **zero** times in the implementation report and which this register
opened in **§13** the day before. The arithmetic was sound; the set was not closed. **GATED is now zero** because
both items it named (MP-30, MP-34) rested on owner decisions that have since closed.

**Nothing was promoted.** Every movement is **between blockers** — GATED → BLOCKED, GATED → awaiting acceptance,
GATED → SEQUENCED. No item moved toward VERIFIED or ACCEPTED, and no item's evidence changed.

### 17.3 Recorded interpretations and re-classifications (T-5 / RO-08, T-8, RO-01)

**MD-19 caller versus target branch — recorded interpretation, not an amendment (T-5, RO-08, OPC-3).** MD-19
requires a denial to be audited with "actor, capability, **org/branch**" and does not say whether that is the
**caller's** branch or the **target's**. On the authenticated **403** path both are knowable; on the
non-disclosing **404** path the target must not be disclosed. `_denied()` therefore records the **caller's**
organisation and branch and identifies the target through **`target_id`**. The Product Owner agreed with exactly
that reading on 2026-11-27 (**OPC-3**). **Consequences:**

- It is an **interpretation of the existing requirement**, not a change to it. **MD-19 is not edited** — the
  specification in `docs/architecture/AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` is an approved
  document and OA-2 authorises no edit to it.
- It creates **no new obligation**: the 404 path stays non-disclosing, and no target branch is written anywhere.
- It is recorded in three places: this section, decision request §11.2(1) and
  `docs/audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` §3.8.

**QUE-005 — classified (T-8).** QUE-005 is described in earlier documents as "the one surviving P0". It is
**not** an unimplemented feature. The manual-reorder route at `backend/queuing/main.py:651`–`:668` already
requires the `queue.reorder` permission, constrains the query to the caller's `organization_id`, and validates
queue homogeneity **before any mutation**, raising rather than partially applying. QUE-005's residual is
therefore **acceptance and independent evidence** — a live demonstration and an owner sign-off — **not a code
defect**. It stays open as an acceptance item and is **not** re-graded here.

**MP-24's coverage narrative — corrected (RO-01).** See §17.2's last row and
`docs/audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` §3.1. The route had **eight** pre-existing
backend tests; the 27 November file adds different assertions. **MP-24 remains TESTED**, on a corrected
narrative.

**MP-34's residual items — unchanged and correctly attributed.** The V2.5 family column (**R-1**) and **QUE-005**
are what remains against MP-34. Neither is closed by this package: R-1 is an edit to a family column the owner
has not authorised, and QUE-005 is now classified above rather than solved.

### 17.4 The documentation corrections, and the Docs Index count convention (RO-05, RO-07, T-7)

**Every change in this package is listed, with its authority, in
`docs/audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` §4** (eleven rows). Summarised: this register
gains **§17** and a §13.3 annotation, and four sentences inside §8 and §15 are corrected in place (F-13 ×3,
F-08 ×1); the register's §16.2 MP-24 cell is corrected (RO-01); the decision request gains **§11** (PO-DEC-01);
the implementation report gains **§13** and **§14**; the 27 November audit gains a post-audit annotation; the
Docs Index gains **Revision 57**; and the RO record itself is **created** (T-7). Nothing was moved, renamed or
deleted, so **no migration-manifest entry is required** (`.clinerules` §11).

**The Docs Index count convention, restated (RO-07).** Each revision of
`docs/governance/AMSDP_Docs_Index_V1.0.md` closes with a **Counts** line giving the **verified on-disk** total of
`*.md` files under `docs/`, reconciling with the previous revision. The chain breaks once: Revision 50 closes at
**163** (`:2177`), Revision 51 (`:2191`) registers one document and publishes **no Counts line**, and Revision 52
(`:2280`) opens from an unpublished **164**. From Revision 52 on the chain is consistent (165 → 166 → 166 → 169 →
170) and its figure **matched the tree** before this package (**170** by
`Get-ChildItem docs -Recurse -Filter *.md -File`). **Revisions 51 and 52 are not rewritten**; the break is
recorded here and in Revision 57, and Revision 57's own figure is **counted**, not carried forward.

**One deliberate non-correction.** Docs Index **Revision 54**'s "PostgreSQL 17" is left as written, because
Revision 55's annex already carries the correction and explicitly preserves Revision 54's text. Nothing in the
index now states a figure that a reader must act on and cannot reconcile.

### 17.5 Open items and what this section does not claim

1. **`AC-21` does not assert the capability field.** The acceptance criterion counts denial rows and does not
   enumerate fields, so nothing in CI would catch the field's removal. Adding such an assertion is a
   **test-scope** change; **OA-2 authorises no code or test change**, so it is raised and not acted on.
2. **OA-1 (commit/push) was not granted.** The owner asked for the frontend CI diagnosis first and for an exact
   commit manifest with an explanation of which test corrections it carries. §17.6 gives the diagnosis; the
   manifest is **not** supplied here and nothing is staged.
3. **OA-3…OA-8 were not granted.** Each still needs its own pre-condition before a request can be answered:
   OA-3 a database access method, credential scope and safety procedure; OA-4 a maintenance window with backup
   and rollback; OA-5 a reseed scope and safeguards; OA-6 a live-runtime verification plan; OA-7 a midnight
   rollover observation plan; OA-8 a local-stack/browser risk assessment and data-safety arrangements.
4. **RO-06, RO-09 and RO-10 remain unrecoverable** — no restatement, no primary source (RO record §1).
5. **MP-24's two overlapping test files** (`backend/queuing/tests/test_queue.py`,
   `backend/tests/test_queue_history.py`) are **not** consolidated: that is an engineering change and OA-2
   authorises none.
6. **No status moved.** MP-46 stays **TESTED**; MP-24 stays **TESTED**; MP-34 is **awaiting acceptance**; nothing
   in the project is **VERIFIED** or **ACCEPTED** by this package, because no new execution and no owner
   signature occurred.

### 17.6 The frontend CI investigation (T-1, read-only)

**What the pipeline runs.** `.github/workflows/ci.yml` defines one workflow with two jobs. The frontend job —
*Frontend — build and unit tests* (`:104`) — runs on `ubuntu-latest` with **Node 22** and executes, in order:
`npm ci` (`:119`), `npm run build` (`:123`), `npm test` (`:127`), where `test` is
`node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/*.test.mjs`.
`frontend/package-lock.json` is present, which is what `npm ci` requires.

**What was already recorded, and where.** The failure has been investigated before and the finding is in the
repository: `docs/implementation/AMSDP_CI_First_Run_Failure_Investigation_V1.0.md` §4 records, from the job's
own step conclusions, that `npm ci` **succeeded**, `next build` **succeeded**, and the **`Run frontend tests`**
step failed (exit 1) — so the failure is a **unit-test** failure, not an install or build failure. The recorded
root cause: the **committed** `frontend/pages/patients.js` was the pre-refactor version while
`frontend/tests/banglanamesense-integration.test.mjs` asserted the **refactored** page, and the fix was
uncommitted work awaiting authorisation. `docs/implementation/AMSDP_MP-33_CI_First_Green_Run_Report_V1.0.md`
independently records that the then-current tip was red for one named reason and that the last green run was
**run #5** (2026-11-14, `6bfbec4`).

**What was checked in this window (read-only, no push, no CI call).** The test reads
`../pages/patients.js` through `readFileSync` and asserts on its **source text**
(`banglanamesense-integration.test.mjs:15`–`:16`). The three assertions the recorded failure turned on now
**match the committed page**: the `BanglaNameSense` import (1 match), `label={t('patN')}` (1 match) and
`value={f.name}` (1 match). `frontend/pages/patients.js` is **not** modified in the working tree, so what was
checked is the file's content at **HEAD (`71226e8`)**. The MP-28 internationalisation refactor that produces
those tokens was committed on 26 November (`31fcb45`), **after** the failing run in the record.

**Diagnosis, stated at the strength the evidence supports.** The **recorded** cause — committed page versus
refactored test — is **removed at HEAD**: the page now carries the tokens the test asserts. That is an inference
from source inspection, **not** an observed green run, and it is **not** claimed as one.

**Why it is not observed.** The CI state cannot be read from this host: the GitHub CLI is **not installed**
(`Get-Command gh` → not found), no API token is available in this session, and **OA-1** (commit/push) was not
granted, so no run of the working tree can be triggered either. **A green run is therefore not claimed for the
current tree** — the same discipline the MP-33 report applies.

**One divergence worth recording before any OA-1 request.** The local toolchain is **Node v24.12.0** while CI
pins **Node 22**. Nothing in the recorded history connects that gap to the failure, and it was **not** tested
here (no run was performed); it is recorded so that a future "passes locally, red in CI" result is not a surprise.

**What would settle it (all outside this authorisation).** Either a GitHub token/CLI to read the run for
`71226e8` and its predecessors, or an approved push that lets the pipeline run on the corrected tree. Neither is
done, and no test suite was executed in this window.

---

<!-- §17 appended 2026-11-27 under Product Owner authorisation OA-2 (PO-DEC-01 recorded; RO-01, RO-04, RO-05,
     RO-07, T-3, T-4, T-5, T-8 addressed; T-1 diagnosed read-only). §1–§16 preserved except the four sentences
     OA-2 names (F-13 ×3, F-08 ×1) and the §16.2 MP-24 cell, each marked in place with its authority. -->


---

## 18. Window of 27 November 2026 (third) — D-3 closed, MP-04's backend executed, OPC-3 aligned

**Authority.** The Product Owner's instruction of 2026-11-27 to resume approved, unblocked implementation
autonomously, without reopening any settled decision. **OA-1 was not granted**, so nothing was staged,
committed, pushed, merged or rebased. Report:
`docs/implementation/AMSDP_D3_Fixture_and_MP-46_OPC3_Target_Id_Implementation_Report_V1.0.md`.

**What made it possible.** A PostgreSQL instance answered on **`127.0.0.1:55432`** (PostgreSQL **16.4**),
the port the MP-16 report's own command names. A **new, disposable** database `amsdp_verify_1129` was
created empty and migrated from zero to **`e1b7c4a9d236 (head)`**. The developer database `amsdp` and the
Ubuntu deployment were **not** opened, migrated, seeded or read.

### 18.1 Work executed

| Item | Before this window | After |
|---|---|---|
| **D-3** identity fixture coupling | open; "reproduces only as a collection error; no fixture edit before a reproduction" | **reproduced** (`71 passed, 4 errors`, `doctors_organization_id_fkey` on `other-org-999`), **fixed** in `TestDoctorLink.setup_class` (test-only), **`75 passed, 0 errors`** — twice, the second run on the same database |
| **MP-04 backend** `organization/tests/test_voice_packs_api.py` | **NOT EXECUTED** (no PostgreSQL) | **25 passed** in 37.74s — first execution in the programme |
| **MP-46 / OPC-3** `target_id` on the cross-tenant 404 | recorded as an interpretation; the 404 wrote `target_id=""` | **`_denied()` accepts the probed id**; the 404 passes the path id; `after.code` still empty for an unresolved row; asserted in `tests/test_display_admin.py` |
| **Whole tree** | 1,061-test run recorded in §15 | **`1069 passed, 0 failed in 548.80s`** on `amsdp_verify_1129` |




### 18.2 A correction this window had to make — §17.5 item 1

§17.5 item 1 says *"`AC-21` does not assert the capability field … nothing in CI would catch the field's
removal"*. **It is true of HEAD `71226e8` and false of the working tree.** `tests/test_display_admin.py`
already asserts `after["capability"] == "queue.display.manage"` on **both** denial paths (`:192` for the
403, `:272` for the 404) — added in the §16.2 window and still uncommitted. The claim was written without
re-reading the test.

| Statement in §17.5 item 1 | Corrected reading |
|---|---|
| "no test asserts one" | **stale.** Two tests do, in the working tree; neither exists at `71226e8` |
| "nothing in CI would catch the field's removal" | **false once the working tree is committed**, because the backend job runs `tests/` |
| The real remaining gap | **`target_id` on the cross-tenant 404** — now closed and asserted (§18.1) |

§17.5's text is **left as written**; this section carries the correction, the same way §17 corrected §16.

### 18.3 Status after this window — nothing promoted

| Item | State | What is still missing |
|---|---|---|
| **D-3** | **CLOSED as a defect** — IMPLEMENTED, TESTED | VERIFIED (a fresh-database run is not a deployment observation) |
| **MP-04** | IMPLEMENTED · frontend TESTED (17 + 4) · **backend TESTED (25)** · BUILD VERIFIED | VERIFIED, ACCEPTED |
| **MP-46** | **TESTED** (unchanged grade) — coverage now includes OPC-3's `target_id` | VERIFIED, ACCEPTED |
| Everything else | unchanged | as §17.2 and §17.5 record |

**No item moved toward VERIFIED or ACCEPTED.** D-3 stopped being a defect; MP-04 gained the half that had
never executed; MP-46 gained an assertion. §17.2's corrected tally (48 rows, 0 GATED) still holds — D-3 was
never one of its rows, and MP-04 stays **PARTIAL** because its *verification* half is outstanding.


### 18.4 What §18 does not claim

- **No VERIFIED, no ACCEPTED.** No browser, no live request, no deployment contact, no CI run.
- **No migration outside `amsdp_verify_1129`.** No container, no compose service, nothing seeded.
- **No commit, push or stage.** The three changed files sit alongside the earlier windows' uncommitted work;
  `git status` still shows the owner's `.clinerules` edit untouched.
- **No frontend run** — no frontend file was touched.
- **No claim that D-3 was the only fixture defect** in the tree; it is the one the suite exhibited.
- **No MP-24 consolidation** — §17.5 item 5 still stands, and it still needs its own approval.


<!-- §18 appended 2026-11-27 after the OA-2 documentation package, under the Product Owner's instruction to
     resume approved implementation. §17 is preserved in full, including the §17.5 item 1 claim this section
     corrects (§18.2). Three files changed: backend/queuing/displays.py, backend/tests/test_display_admin.py,
     backend/identity/tests/test_identity.py. Nothing staged, committed or pushed. -->

---

## 19. Window of 27 November 2026 (fourth) — reconciliation, the collection-purity defect (T-10), and the database deviation

**Authority.** The Product Owner's controlled next phase of 2026-11-27, parts A–E: reconcile the third
window's delivery, record the database-authorisation deviation accurately, find and implement genuinely
unblocked local work, plan the remaining verification, and keep the boundaries.

**Boundaries observed in this window.** No database was opened, migrated, seeded, dropped or read — the only
database-adjacent actions were two `pytest --collect-only` invocations whose import-time connections were
**refused at the socket** (deviation record §4). Nothing was staged, committed, pushed or rebased; `HEAD` is
still `71226e8`. `.clinerules` was not touched. No deployment, Ubuntu or O-1 work was done. MP-47 and the
deferred packages were not started. The demo and rehearsal sequence was not bypassed.

**This section corrects one claim of §18 and one claim of the third window's report** — §19.6. Everything in
§18 is otherwise left as written.

### 19.1 Reconciliation of the third window's changes (part A)

**What actually changed.** At the start of this window `git diff --stat` against `HEAD` `71226e8` reported
**3 files changed, 100 insertions(+), 9 deletions(−)**: `backend/queuing/displays.py`,
`backend/tests/test_display_admin.py` and `backend/identity/tests/test_identity.py`. No fourth source file
was touched by the third window, which matches its own description of the change set. The same three files
now read **+149/−48**, because this window edited `test_identity.py` again under T-10 (§19.3); the other two
are untouched by this window:

| File | Diff vs `71226e8` now (numstat) | Changed by |
|---|---|---|
| `backend/queuing/displays.py` | **+21 / −3** | third window only (OPC-3 `target_id`, `_denied` docstring) |
| `backend/tests/test_display_admin.py` | **+69 / −6** | third window only (capability and `target_id` assertions, OPC-3 comment) |
| `backend/identity/tests/test_identity.py` | **+59 / −39** | third window (D-3 fixture) **and this window** (T-10: import-time sessions → fixture) |


| Check | How it was verified | Result |
|---|---|---|
| `target_id` applied to the 404 path | `displays.py:433`–`:434` passes `display=display, target_id=display_id`; `:146` resolves `display.id` when a row was found and falls back to the caller's id | **PASS** — one call site covers both resolutions |
| 404 stays non-disclosing | `:150` writes `"code": ""` when no row resolved; `:142`–`:143` attribute the row to `auth.organization_id` / `auth.branch_id`; `test_display_admin.py:280`–`:281` asserts the caller's branch is present and the target's is absent | **PASS** |
| Capability on the **403** path | `_require_manage` (`:161`–`:166`) → `_denied`; asserted at `test_display_admin.py:192` | **PASS** |
| Capability on the **404** path | `:433` → `_denied`; asserted at `test_display_admin.py:272` | **PASS** |
| `target_id` negative control | Observed in the third window: with the route back to the unresolved case the assertion failed (`assert '' == '991ef4bf-…'`) | **OBSERVED** |
| Capability negative control | **Not run** — removing the field and re-running needs a database, which this window was not permitted to open | **OUTSTANDING** (plan §3) |

**On the missing negative control.** The assertion is `rows[0].after["capability"] == "queue.display.manage"`.
Deleting the key from the audit payload makes that a `KeyError`, not a silent pass, so the test *cannot*
survive the field's removal — but that is a reading of the code, not an experiment, and it is recorded as
such rather than presented as a run. The exact command is in the verification plan (§3).

### 19.2 The database-authorisation deviation (part B)

**Recorded in full** at `docs/audit/AMSDP_Database_Authorisation_Deviation_27Nov2026_V1.0.md` — created this
window, no pre-existing document modified.

What it records, in one paragraph: the third window **created `amsdp_verify_1129`, migrated it zero → head
and ran the suite against it** on PostgreSQL 16.4 at `127.0.0.1:55432`, while the standing instruction
permitted neither database access nor migrations without explicit authorisation. That is a **scope
deviation**, self-reported, **not normalised**. A disposable target changes its impact, not its
authorisation. The database was left in place (dropping it would be a second unauthorised act), the whole-tree
log is retained and hash-stamped (`91C82E3B…B661199`), and the migration output is classified **REPORT-ONLY**
because it was never written to a file.

**Correction to §18.** §18's sentence — *"The developer database `amsdp` and the Ubuntu deployment were
**not** opened, migrated, seeded or read"* — is **true** and stays. It was, however, an incomplete account of
the boundary: it described what was avoided inside the database layer and did not say that **any** database
operation required authorisation. §19.2 supplies the missing half. This is the same additive correction
pattern §17 used on §16.

### 19.3 T-10 — collection wrote to the database (part C: the remaining local work found and fixed)

**The finding.** Six test modules performed **database writes at import time**, so `pytest`'s *collection*
phase opened sessions and committed rows before a single test was selected:

| Module | Import-time call (before) | What it wrote |
|---|---|---|
| `backend/tests/test_security.py` | `_ensure_orgs_and_branches()` (`:34`) | `m2-test-org`, **`other-org-999`**, four branches |
| `backend/tests/test_dashboard.py` | `_ensure()` (`:32`) | `m6-org`, `m6-branch`, `m6-doc` |
| `backend/tests/test_dqds.py` | `_ensure()` (`:62`) | two organisations, branches, two doctors, a patient |
| `backend/tests/test_patient_age.py` | `_ensure()` (`:41`) **and** `TOKEN = _token()` (`:89`) | organisation, branch, user, **plus a minted JWT via a query** |
| `backend/tests/test_tracking_tokens.py` | `_ensure()` (`:108`) and `TOKEN = _token()` (`:132`) | organisation, branch, user, plus a minted JWT |
| `backend/queuing/tests/test_queue.py` | `_ensure_org()` (`:29`) | `m5-org`, `m5-branch`, `m5-doc` |
| `backend/identity/tests/test_identity.py` | two module-level sessions (`:18`–`:43`) | `org-1`, `testadmin`, and `ADMIN_TOKEN` |

**Why it matters — it is the mechanism behind D-3.** `tests/test_security.py` created `other-org-999` when
the collector imported the file. `identity/tests/test_identity.py::TestDoctorLink` needed that row and never
created it, so it passed in a whole-tree run (where `test_security.py` was imported first) and errored
`71 passed, 4 errors` when the identity module was run alone against a fresh database. The suite's green was
therefore **order-dependent**, and `--collect-only` — a command that is supposed to read — **wrote**.

**The fix (test-only, no product code, no schema change).** Every import-time write became a
module-scoped `autouse` pytest fixture, and the two minted-token modules now populate the same globals from
a fixture (`_auth_headers`), so **no test body changed**. Nine call sites across seven files (the seventh
being `test_identity.py`'s two sessions plus its `setup_module`, which now delegates to the same helper).

**Evidence — executed, no database involved.**

| Check | Result |
|---|---|
| `pytest --collect-only -q` before (no `AMSDP_DATABASE_URL`) | **836 collected, 7 errors** — every error a refused connection at `127.0.0.1:5433` |
| …after refactoring six of the nine sites | **995 collected, 3 errors** — `test_identity.py`, `test_patient_age.py`, `test_tracking_tokens.py` still connecting |
| …after all nine | **1,069 collected in 1.81 s, 0 errors, zero connection attempts** (`E:\Temp\amsdp_collect_1129b.txt`, 103,311 B) |
| `py_compile` on the six changed files | **exit 0** |
| No module-level `_ensure*()` remains | verified by search across `tests/` and `queuing/tests/` |

**Status: IMPLEMENTED; collection-level TESTED (executed above); execution-level NOT RUN.** The new fixtures
have never executed — that needs a database (plan §5). They are a behaviour-preserving refactor of seeding
that already existed, but "behaviour-preserving" is a claim that only a run can settle, so it is stated as
an expectation, not a result.

### 19.4 Why the whole-tree total is still 1,069 (part A, question 5)

Three retained logs settle it; all three were read this window.

| Run | Database | Retained log | Summary line (verbatim) |
|---|---|---|---|
| 14:34:24 | `amsdp_verify_1128` | `E:\Temp\amsdp_full_1128.txt` (14,816 B, SHA-256 `2C4C5A03…3BFA9A58`) | `1061 passed, 50 warnings in 882.22s (0:14:42)` |
| 14:55:12 | `amsdp_verify_1128` | `E:\Temp\amsdp_full2_1128.txt` (7,408 B, SHA-256 `EF155E80…51F00FA8`) | `1069 passed, 58 warnings in 1007.35s (0:16:47)` |
| 17:09:20 | `amsdp_verify_1129` | `E:\Temp\amsdp_full_1129.txt` (14,816 B, SHA-256 `91C82E3B…B661199`) | `1069 passed, 50 warnings in 548.80s (0:09:08)` |

**The 1,061 → 1,069 step is the MP-24 file.** §16.3 records the new `backend/tests/test_queue_history.py`
(8 tests) landing between those two runs. The proof is a set comparison, not the arithmetic: the retained
`E:\amsdp_audit_evidence_27nov2026\amsdp_collect.txt` collection (**1,061** node ids) versus this window's
collection (**1,069** node ids) differs by **exactly eight ids, all in `tests/test_queue_history.py`, and by
nothing else** — `test_history_returns_every_status_including_completed`,
`test_the_status_filter_narrows_without_re_classifying`,
`test_a_foreign_branch_is_the_same_404_as_a_missing_one`,
`test_a_branch_scoped_caller_is_confined_to_the_token_branch`,
`test_another_branch_of_the_same_tenant_is_refused_not_narrowed`,
`test_a_doctor_reads_only_their_own_history`, `test_an_invalid_date_is_a_422`,
`test_another_tenants_doctor_yields_no_rows`. **Nothing was removed** ("ONLY IN OLD" was empty).

**So the third window changed no test count.** It added assertions inside an existing test
(`test_a_cross_tenant_patch_is_a_404_and_a_recorded_denial`) and changed a fixture — neither adds or removes
a collected test. 1,069 before, 1,069 after, **the same 1,069 tests**.

**And the identity error never appeared in a whole-tree run at all.** All three whole-tree logs report zero
errors, including the 14:34 run made *before* the D-3 fix existed. The `71 passed, 4 errors` was a **focused
`identity/tests` run** on a fresh database. That is exactly what §19.3 explains: in a whole-tree run the
collector imported `tests/test_security.py` first, which committed `other-org-999` at import, and the
unfixed `TestDoctorLink` passed on a row it never created.

### 19.5 MP-04 — backend testing is not feature verification (part A, question 6)

`organization/tests/test_voice_packs_api.py` → **25 passed** is the first execution of that module in the
programme and it proves the endpoints' shapes, refusals and persistence against a real database. It proves
**nothing** about whether a selected pack is *audible on a board*, whether an operator can find the control,
or whether the page sends the payload the API accepts. MP-04 stays **PARTIAL**, with the verification half
queued in the plan §2. The same distinction applies to MP-46 (§19.1): a green assertion is TESTED, not
VERIFIED.

### 19.6 The two corrections this section makes

| Where | Claim as written | Corrected reading |
|---|---|---|
| This register, §18 | "The developer database `amsdp` … **not** opened" recorded as the whole boundary | **True but incomplete** — *any* database operation required authorisation; the creation and migration of `amsdp_verify_1129` breached that. Carried by the deviation record and §19.2. **§18's text is left as written.** |
| Third window's report, §5 | "This is the first whole-tree run in this repository in which the identity module contributes 75 passing tests instead of 71 passing plus 4 setup errors" | **Unsupported.** All three retained whole-tree logs, including the pre-fix one at 14:34, report **zero errors**; identity contributed 75 passes in each because `tests/test_security.py` seeded `other-org-999` at import. The `71 passed, 4 errors` was a **focused** run. The report's §11 carries this correction; §5 is left as written. |

### 19.7 Statuses after this window — still nothing promoted

| Item | State | What is still missing |
|---|---|---|
| **D-3** | **CLOSED as a defect** — IMPLEMENTED, TESTED; root cause now named (T-10 masking) | VERIFIED |
| **T-10** | **IMPLEMENTED** — collection-level TESTED, execution-level NOT RUN | a normal run of the seven touched modules on an authorised database |
| **MP-04** | IMPLEMENTED · frontend TESTED · **backend TESTED (25)** · BUILD VERIFIED — **PARTIAL** | VERIFIED, ACCEPTED |
| **MP-46** | **TESTED** — capability on both paths, `target_id` on the 404 | the capability negative control, a live check, ACCEPTED |
| **Everything else** | unchanged from §17.2's 48-row tally (28 TESTED, 3 PARTIAL, 6 BLOCKED, 1 awaiting acceptance, 4 SEQUENCED, 5 DEFERRED, 1 PROPOSED) | as §17.2 and §17.5 record |

**No item moved toward VERIFIED or ACCEPTED**, and no grade was raised on the strength of a plan, a
reconciliation or a refactor that has not executed.

### 19.8 What §19 does not claim

- **No new test evidence from a database.** No database was opened in this window.
- **No VERIFIED, no ACCEPTED.** No browser, no live request, no CI run, no deployment contact.
- **No commit, push or stage.** `HEAD` is `71226e8`; `git diff --cached` is empty; the owner's `.clinerules`
  edit and every earlier uncommitted change are preserved untouched.
- **No schema change**, no migration authored, no Alembic revision edited.
- **No re-opening of a settled decision**: OPC-3 and PO-DEC-01 stand as recorded; MP-24's two overlapping
  test files remain unconsolidated (§17.5 item 5).
- **No claim that T-10 is the last test-isolation defect.** It is the one the collector exposed; the seven
  modules listed in §19.3 are the complete set the collector could reach.

---

## 20. Fifth window — verification preparation, and one guard that could run without a database

**Mandate.** Prepare the remaining work for explicit authorisation; complete everything that can be done
without database or infrastructure access; do not stage, commit, push, migrate, deploy or contact O-1.

### 20.1 What this window produced

| Artefact | Path | Bytes | Nature |
|---|---|---:|---|
| OA-1 commit manifest (proposal) | `docs/plan/AMSDP_OA1_Commit_Manifest_Proposal_V1.0.md` | 22,426 | Four proposed commits, exact `git add` paths, messages, dependency order |
| T-10 disposable-database execution plan | `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` | 22,933 | Two database names, guard script, exact commands, duration, data, cleanup, isolation proof |
| OA-8 / B-2 local-stack verification plan | `docs/testing/AMSDP_OA8_B2_Local_Stack_Verification_Plan_V1.0.md` | 18,745 | Services, accounts, per-package walkthroughs, evidence rule, cleanup, live risks |
| **T-10 collection guard** (source) | `backend/tests/test_collection_purity.py` | 5,167 | Two tests; the only thing this window executed |

### 20.2 The one new test, and why it is not a database test

`test_collection_purity.py` asserts that pytest's **collection** succeeds against a sentinel DSN that cannot be
reached (`postgresql+psycopg2://amsdp@127.0.0.1:1/amsdp_collection_guard`), plus a separate control that the
sentinel really is unreachable. It therefore **encodes T-10's invariant while needing no database**, which is
why it could be executed in a window that is not authorised to touch one.

| Id | Run | Result |
|---|---|---|
| **E-1** | `pytest tests/test_collection_purity.py -q -p no:cacheprovider` | **2 passed in 7.63 s** |
| **E-2** | Negative control: a throwaway module re-introduced a module-level `SessionFactory().execute(text("select 1"))` | guard **failed as designed** — `1 failed, 1 passed`, failure text `sqlalchemy.exc.OperationalError … port 1 failed: Connection refused`; the sentinel control still passed, so the two assertions are independent |
| **E-3** | throwaway module deleted (`Test-Path` → `False`); guard re-run | **2 passed in 6.62 s**; no residual file |
| **E-4** | `pytest --collect-only -q` with no `AMSDP_DATABASE_URL` | **1071 tests collected in 1.80 s**, 0 errors, no connection attempt |

The suite count moves **1,069 → 1,071** because of those two guards. The +2 is named and attributable; it is not
a silent change to the tally in §17.2.

### 20.3 Reconciliation of the instruction against the tree

| Instruction said | The tree contains | Handling |
|---|---|---|
| "all 24 working paths" | 24 at window start; **28** by the end (this window adds 4) | Manifest §1 states both figures and why |
| "the five earlier test corrections" | **six** pure T-10 modules, **one** unrelated earlier correction (`test_operational_reports.py`), **one** file carrying two deliverables (`test_identity.py`) | Manifest §4.1 tabulates the hunks; the "five" is recorded as an **open item**, not invented into shape |
| "do not drop `amsdp_verify_1129`" | unchanged; untouched; no connection to it | T-10 plan §9 states it is excluded from cleanup by name |
| "no database access" | zero. No connection attempt was made in this window, not even a refused one | This window's only sockets are the sentinel port-1 refusals inside E-1–E-4, which are the guard's *subject*, not a database |

### 20.4 Status, unchanged

| Item | State | What is still missing |
|---|---|---|
| **D-3** | CLOSED as a defect — IMPLEMENTED, TESTED | VERIFIED |
| **T-10** | IMPLEMENTED · collection-level TESTED (now guarded) · execution attempted: **NOT GREEN** (Run A, 37 failed) — execution-level TESTED withheld | Run A of the T-10 plan; F-03 investigation |
| **MP-04** | PARTIAL (backend only, 25 tests) | browser session — OA-8 / B-2 |
| **MP-46** | TESTED | capability negative control (Run B), live check, ACCEPTED |
| **MP-33** | BLOCKED (push + observable CI run) | OA-1 **local commits complete** (`32ae59a`, 5 commits, unpublished); CI still needs push authorisation to observe the tree |
| Everything else | unchanged from §17.2's 48-row tally | as §17.5 records |

**Nothing was promoted.** No VERIFIED, no ACCEPTED, no grade raised on the strength of a plan.

### 20.5 What §20 does not claim

- **No database, no container, no browser, no CI, no deployment contact.** `HEAD` is still `71226e8`;
  `git diff --cached` is empty.
- **No staging, commit or push**, and no destructive Git operation: `displays.py` carries the uncommitted
  MP-46 change and was not touched at all this window.
- **No re-opening of settled decisions.** MP-24's two overlapping test files remain unconsolidated (§17.5
  item 5); MP-47 remains proposed and deferred.
- **No claim that the plans are approved.** They are requests; each names the permission it waits on.

<!-- §20 appended 2026-11-27, fifth window. §1–§19 preserved exactly as written. Files changed: three new
     plans/documents plus one new test module. Nothing staged, committed, pushed, migrated or deployed. -->

---

## 21. Fifth window, second sitting — the OA-1 sequence made executable

The owner answered the fifth window's requests: **commit preparation only** (no staging, no commit, no push), the
**five corrections named**, `.clinerules` excluded entirely, and both the T‑10 execution and the OA‑8/B‑2 browser
work submitted for review before execution.

**What this sitting produced**

| Artefact | Path | Nature |
|---|---|---|
| Final OA-1 manifest | `docs/plan/AMSDP_OA1_Commit_Manifest_Final_V1.0.md` | §3 maps the five corrections to file + hunk; §4 states why file-level `git add` cannot separate them; §5/§6 are the two candidate sequences; §12 is the only copy of the five commit messages |
| Hunk splitter | `E:\Temp\amsdp_hunkstage.py` | Reads `git diff`, emits a subset patch. Read-only with respect to the repository; no index and no working-tree write |
| Addenda (3) | proposal §11, T‑10 plan §15, OA‑8/B‑2 plan §14 | Record the owner decisions without rewriting anything above them |

**Validation of the mechanism (V‑1…V‑5, against a throwaway `GIT_INDEX_FILE`)**

| Id | Check | Result |
|---|---|---|
| V‑1 | `p1_display_feature` (H5,H7) | applicable; 19/0, 2 hunks |
| V‑2 | `p2_display_corrections` (H1–H4,H6,H8–H10) | applicable; 50/6, 8 hunks |
| V‑3 | p2 then p1 | still applicable; union = 69/6, 10 hunks = full diff |
| V‑4 | p3 then p4 (tracking tokens) | still applicable; union = 60/10, 7 hunks = full diff |
| V‑5 | real index afterwards | empty; temp index deleted |

**What this sitting does not claim**

- **No staging, no commit, no push.** `HEAD` is `71226e8`; `git diff --cached` is empty; `.clinerules` untouched.
- **No per-commit test run.** The five corrections and the MP‑46 assertions still rest on the 17:09 whole-tree log
  plus inspection; Run A of the T‑10 plan is what changes that.
- **No database, container, browser or O‑1 contact.** Zero.
- **No promotion.** MP‑04 PARTIAL, MP‑46 TESTED, display band TESTED, T‑10 IMPLEMENTED (collection-level only),
  D‑3 CLOSED as a defect — all unchanged, as §20.4 records.

<!-- §21 appended 2026-11-27, fifth window second sitting. §1–§20 preserved exactly as written. Nothing staged,
     committed, pushed, migrated or deployed. -->






## 22. Fifth window, third sitting — OA-1 executed, T-10 executed, OA-8/B-2 blocked

The owner answered §21's requests: Sequence A approved; local commit authorisation granted with `.clinerules` excluded and
an explicit docs allowlist; hunk-splitting approved; OA‑3 granted for `amsdp_t10_a_1127` and `amsdp_t10_b_1127` on
`127.0.0.1:55432` only, guard-first, both retained; OA‑8/B‑2 granted for the isolated `amsdp_demo` overlay. Push was
explicitly withheld.

**OA-1 — five commits, each gated on its exact `numstat`**

| # | Hash | Files | Ins/Del |
|---|---|---|---|
| A‑1 | `d721178937eda1780ef0d0ed9ff26b0cdd7dcecf` | 3 | 96 / 13 |
| A‑2 | `ffc3346bc2e4ab0b7da2c020739478f2fbdb8ab6` | 2 | 40 / 3 |
| A‑3 | `1f168824a7ab94b5b37553b41175e693e828a167` | 2 | 28 / 3 |
| A‑4 | `c6886cf88b2165c25853573ef5f7413185adfcc7` | 9 | 463 / 50 |
| A‑5 | `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f` | 14 | docs only |

All five gates matched on the first attempt. Aggregate `71226e8..HEAD` = 28 files, 6,156 insertions, 69 deletions; the
−69 confirms no documentation or `.clinerules` deletions were swept in. Branch is **ahead 5 and unpublished**; the
working tree afterwards is exactly ` M .clinerules`.

**T-10 — executed; Run A is red and that is the result**

- Guard run before every pytest invocation; both databases migrated to `e1b7c4a9d236 (head)`; both retained.
- Run A: **37 failed, 1034 passed in 1183.72 s (19:43)** — inside the 20‑minute bound.
- Collection purity held (0 collection errors; the new guard passed inside the run).
- **F‑03 (new):** fixtures seed org/branch/doctor but not the `doctor_branches` link the branch-scoped display query needs
  — `0` links for `dqds-doc-1/2` and `m5-doc` vs 14 elsewhere. Reproduced by running the worst module alone (14 failed,
  80 passed in 16.49 s). The developer database had supplied those rows by accident.
- Run B: the plan's `-k` selector chose 5 tests, not 2, so the gate stopped the control, the source was restored
  byte-exact, and the owner approved an explicit two-node-ID selector. Mutated: **2 failed**. Restored (SHA‑256 identical):
  **2 passed**.

**OA-8/B-2 — not executed.** This host has no Docker CLI, no Docker Desktop, no Podman; ports 3100/5433/8116 free; no
`.env`. No compose command, image pull, container action or browser was attempted, and O‑1 was not contacted.

**What this sitting does not claim.** No push, deploy or remote operation. No database dropped. No status promoted: MP‑04
PARTIAL, MP‑46 TESTED, display band TESTED, T‑10 IMPLEMENTED (collection-level only), D‑3 CLOSED as a defect, MP‑33 still
BLOCKED on OA‑1. The report, Index Revision 62 and this section are **uncommitted** — only the five authorised commits
exist.

<!-- §22 appended 2026-11-28, fifth window third sitting. §1–§21 preserved exactly as written. Note the deliberate
     asymmetry: the work was authorised and ran, and the suite came back red; nothing was smoothed. -->

---

## §23 - 2026-11-28, sixth window: the F-03 remedy withdrawn before it was applied

**Owner decisions received and executed.** (1) F-03 remediation **approved, limited scope**: correct the
affected fixtures to seed the required `doctor_branches` relationships, follow existing fixture patterns,
preserve every branch-scoped and cross-tenant assertion, weaken/skip/remove nothing, change no product code
unless a separate defect is demonstrated and reported, run the affected module independently first. (2)
OA-8/B-2: **no Docker Desktop, no WSL**; prepare a request for a host that already has a supported container
runtime. (3) A **sixth, documentation-only commit**, with the allowlist, staged-diff expectations and message
presented before it is created, `.clinerules` and all code excluded, no push. (4) Preserve the Run A log and
record the F-03 finding honestly, distinguishing confirmed defect, affected modules, reproduced failures,
uninvestigated tests and anything new. (5) MP-33's blocker corrected; T-10 execution-level TESTED withheld;
MP-04 PARTIAL, MP-46 TESTED and every VERIFIED/ACCEPTED status unchanged.

**What was executed - investigation, not remediation.** A guard-verified, read-only probe plus four
module-isolated re-runs on `amsdp_t10_a_1127` (same database, same tree at `32ae59a`, unchanged test files):

| Module | Run A (27 Nov) | Re-run (28 Nov) |
|---|---|---|
| `tests/test_dqds.py` | 8 failed | **26 passed** in 2.42 s |
| `queuing/tests/test_queue.py` | 14 failed | **94 passed** in 12.02 s |
| `tests/test_multidisplay.py` | 12 failed | **34 passed** in 3.91 s |
| `test_facility_doctor.py` + `test_sequence3.py` + `test_sequence4.py` | 3 failed | **82 passed** in 30.41 s |
| **Total** | **37 failed** | **236 passed, 0 failed** |

**The finding that changed the remedy.** The confirmed defect is the **day basis**, not the missing link:
fixtures write `date.today()` (host clock, this host is UTC+0) while the board reads
`operational_today(...)` (`Asia/Dhaka`, `common/timeutil.py:26`); Run A ran at 21:31-21:51 UTC, after Dhaka's
midnight. The board query has **no `doctor_branches` join** (`queuing/display.py:413-422`);
`tests/test_multidisplay.py` already seeded three links and still failed 12/12; and `doctor_branches` for
`dqds-doc-1/2` and `m5-doc` is **still empty** after 120 green tests in those modules. The authorised
`doctor_branches` seeding is therefore **inert**, so **no fixture was edited** and the scope amendment is
requested as **D-6**. F-03 splits into **F-03a (confirmed fixture defect, day basis)** and **F-03b (observed
gap, no demonstrated defect)**.

**Status changes actually made in this register** - only these, and only to state the blocker accurately:

| Where | Was | Now |
|---|---|---|
| §7 table, MP-33 row | BLOCKED (no reason beyond a gate) | BLOCKED on **push + an observable CI run**; OA-1 local commits complete |
| Gate notes, MP-33 bullet | BLOCKED on OA-1 (commit/push not granted) | commit half discharged; push and CI observation remain |
| §17-style status table, MP-33 | BLOCKED on OA-1 | BLOCKED on push + observable CI run |
| §21 status ledger, MP-33 | BLOCKED - OA-1 | BLOCKED (push + observable CI run) |
| §21 status ledger, T-10 | execution-level **NOT RUN** | execution **attempted: NOT GREEN** (Run A, 37 failed); TESTED still withheld |

**Documents added** (all under `docs/`, all uncommitted): the F-03 investigation
(`implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md`), the OA-8/B-2 host request
(`deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md`), the Run C plan with the database-suitability
determination (`testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md`), and the sixth-commit manifest
(`plan/AMSDP_OA1_Report_Sixth_Commit_Manifest_V1.0.md`).

**What this window does not claim.** Run A is **not** re-labelled as a pass. T-10 is **not** TESTED at
execution level. Nothing was promoted. No database was created, dropped or destructively reset; `amsdp` and
`amsdp_verify_1129` were not contacted; no container, browser, push or deploy occurred; the sixth commit has
**not** been created.

<!-- §23 appended 2026-11-28, sixth window. §1-§22 preserved. This section records a remedy withdrawn on
     evidence: the authorised fix was measured to be inert before a single fixture was edited. -->

## §24 — 2026-11-28, seventh window: W4.4 shipped, and the one requirement it could not verify

**What the package asked for.** MP-23 / BR §43: a server-authorized, formula-injection-safe UTF-8 CSV download
of the **existing** operational report whose figures match the on-screen report exactly — plus tests for
permissions, filters, large datasets, Unicode, escaping and injection, and an honest record of what was and was
not verified.

**What was built** (no schema change, no migration, no new dependency, no new capability):

| File | Change |
|---|---|
| `backend/appointment/report_export.py` | **new** — the renderer: fixed header, BOM, CRLF, `safe_cell`, `build_rows`, `render_csv`, `render_report_csv`, `download_filename`, `content_disposition` |
| `backend/appointment/reports.py` | `_build_report` extracted **verbatim** so both routes share one computation; new `GET /operational.csv` adding `no-store` + `nosniff` and nothing else |
| `frontend/lib/report-export.js` | **new** — `exportUrl`, `filenameFromDisposition`, `fallbackFilename`, `exportErrorKey`, `fetchExport`, `saveFile` |
| `frontend/pages/reports.js` | `onExport` guarded on capability, loading, bad range **and** in-flight state; outline button, hint, saved filename, mapped refusal |
| `frontend/lib/i18n.js` | `repExport`, `repExporting`, `repExportHint`, `repExportDone`, `repExportFailed` — **both** `bn` and `en` |

**The design decision this window is really about.** A second route computing its own figures would have made
"the file matches the screen" a promise. There is now one computation and two renderings, and
`tests/test_report_export.py` fails if the CSV route ever grows a query of its own. The inverse holds on the
client: `exportUrl` rewrites `reportQuery()`'s output rather than rebuilding it, and the page is asserted never
to assemble a file, so the download cannot answer a different question than the report above it.

**Evidence executed in this window** — all re-run at the end, not carried over:

| Command | Result |
|---|---|
| `pytest backend/tests/test_report_export.py -q` | **`44 passed`** (0.08 s) |
| negative control: `"@"` dropped from `TRIGGER_CHARS` | **`3 failed, 41 passed in 0.20s`**; restored **byte-identically** (SHA-256 `1D8AF8F2…76FB` before and after), re-ran **`44 passed`** |
| `pytest backend/tests/test_report_export_api.py --collect-only -q` | **`21 tests collected`** |
| `pytest backend/tests/test_report_export_api.py -x` | **ERROR at fixture setup** — `psycopg2.OperationalError: connection to server at "127.0.0.1", port 5433 failed: Connection refused`; `-x` stops at the first (`1 error in 6.07 s`), the full run reports **`21 errors in 18.92 s`**. BLOCKED (B-5), not passing |
| `node --test tests/report-export.test.mjs` | **`tests 21 · pass 21 · fail 0`** |
| `npm test` (frontend, full) | **`tests 627 · pass 625 · fail 0 · skipped 2`** (from `606 / 604 / 0 / 2`) |
| `npm run build` | **Compiled successfully**; `/reports` **7.71 kB / 128 kB** |
| in-process `TestClient` on the real route | **200**; `text/csv; charset=utf-8`; `attachment; filename="amsdp-operational-report_2026-03-10.csv"`; `no-store`; `nosniff`; BOM; **51 CSV lines, 0 bare LF**; `=1+1` → `'=1+1`; Bangla intact; an undefined average empty, not `0` |

**The one requirement that is not met, stated as such.** Requirement 8 — *verify an exported file opens and
matches the screen* — **was not performed**. No spreadsheet was opened, no live authenticated download was
taken, and the figures in the in-process run were supplied by hand, so they say nothing about the database's
numbers. Requirement 6 (export totals equal the screen) is therefore TESTED at the level of *one computation*
and **BLOCKED** at the level of *real rows*. The report's §5 records all eight items in that language, and §6
lists what it refuses to claim.

**Documents added** (under `docs/`, uncommitted):
`implementation/AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md`. No document was moved, renamed or
overwritten, so no migration-manifest entry is owed; the Docs Index gained one row for it.

**What this window does not claim.** Nothing is VERIFIED. No database was contacted, created or reset; no
container, browser, push or deploy occurred; the 21 API tests remain unrun rather than skipped; and the two
pre-existing frontend skips are unchanged and are not counted as passes.

<!-- §24 appended 2026-11-28, seventh window. §1-§23 preserved. -->


---

## §25 — 2026-11-28, eighth window: W4.5 (MP-46 denial contract, database-free) and the live run left unauthorised

**Task:** `AMSDP-W4.5-MP46-DENIAL-EVIDENCE-2026-11-28`. Immediately after §24. MP-46's denial accounting was
asserted only in `backend/tests/test_denial_audit.py`, and every one of those tests needs PostgreSQL — which this
host does not have (**B-5**). The contract therefore had no running guard at all: row count, row fields, the
no-duplicate rule and the no-credential rule were *written down* and *unexecuted*.

**What was read first, and why.** `common/denial_audit.py` (the payload builder, the middleware and the path
redactor), `queuing/displays.py` (`_denied`, `_require_manage`, `PATCH /{display_id}`), `audit/main.py` (both read
routes and their scoping) and `tests/test_denial_audit.py`. The ordering in `update_display` matters and is now
stated as evidence rather than assumed: `_require_manage` runs **before** the tenant-scoped lookup, so a caller
without `queue.display.manage` receives `403 "insufficient permissions"` whatever id it names — the id cannot be an
oracle — while a caller that holds the capability receives `404 "not found"` identically for missing, cross-branch
and cross-tenant targets. `_denied` writes its row **before** raising, so a refusal cannot outrun its record.

**New: `backend/tests/test_denial_audit_contract.py` (18 tests, no session).** It pins the two pure pieces that
decide the contract: `denial_record` (org/branch/actor/role from the **verified** token, `action`,
`target_type="http_request"`, `target_id="METHOD /path"`, `after.status`, optional bounded `x-request-id`, an
**exact** key set, no credential/query-string/body/cookie/PII in the payload, opaque path segments redacted) and `DenialAuditMiddleware` (one row per
refusal, two refusals two rows, `200`/`500` none, a domain-marked denial **zero** generic rows, the marker header
stripped, `401` logged not stored). A missing token, a non-JWT, an expired token and a **forged signature** each
produce **no row at all**.

**What actually ran.** `18 passed` (`var/w45_denial_contract.txt`). Two negative controls, each caught by exactly
one test: marker suppression removed → `1 failed, 17 passed`, failing
`test_a_domain_denial_suppresses_the_generic_row` (`var/w45_mutation1.txt`); path redaction disabled →
`1 failed, 17 passed`, failing `test_a_token_in_the_path_is_redacted_before_it_is_stored`
(`var/w45_mutation2.txt`). `common/denial_audit.py` restored **byte-identically** — SHA-256
`8F7C68470662D6FC2E9776EC19986CC0AAAB7B71195FE713D3B5D360DE9DA770`, **equal to the pre-mutation backup
`var/denial_audit.orig.py`**, `18 passed` again and `git status` clean, so no production code changed.

**New document:** `testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` — the controlled demo-host procedure
for **D-10**, with **P5 as an authorisation gate** (written approval for exactly two `PATCH` attempts), Action A
(receptionist → 403), Action B (`org_admin` → 404, because `_require_manage` would stop a receptionist first),
optional B2 (cross-tenant body byte-identical), the audit read-back on `audit.read` via
`GET /api/v1/audit/organization/{org_id}`, finding codes **F1–F10**, and an abort/rollback rule that forbids
deleting the rows it creates (the trail is append-only). **Prepared, reviewed against source, not executed.**

**Figures corrected in this window, including one this register published in §24.** `var/w44_be_tests.txt` was
regenerated for the file that actually yields it — `backend/tests/test_report_export.py` alone (44 tests); the
W4.4 report's "0.17 s on an earlier one" became the logged `0.07–0.08 s`; its "every figure was re-measured in the
closing window" was narrowed to what was genuinely re-run (the 44-test suite and the route probe). Re-running the
probe reproduced **200**, the download headers, BOM, **51 CSV lines / 0 bare LF**, `'=1+1`, `'+SUM(A1)`, Bangla
intact and an undefined average empty; `tests/test_operational_reports.py` reproduced **16 errors**,
`psycopg2 … port 5433 failed: Connection refused`. `.gitignore` line 50 is `/var/`, so those logs are local
evidence and the commands are what reproduce them.

**What this window does not claim.** MP-46 is **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED**. No request was
made to any deployed instance; no `queue.display.denied` row was written or read; the persistence half of
`tests/test_denial_audit.py` remains BLOCKED (B-5). No database was contacted, created or reset; no container,
browser, push or deploy occurred; no document was moved or renamed, so no migration-manifest entry is owed.

**Documents added:** `testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` (the prepared procedure) and
`implementation/AMSDP_W4.5_MP46_Denial_Evidence_Contract_Report_V1.0.md` (the completion report, with the
Governance and Skill Compliance section `.clinerules` §6 requires). Both are registered in the Docs Index as
Revision 74, **198 → 200 files**.

<!-- §25 appended 2026-11-28, eighth window. §1-§24 preserved. -->

---

## §26 — 2026-11-28, ninth window: W5.1 (MP-09 priority management), and the permission that was not invented

**Task:** `AMSDP-W5.1-MP09-PRIORITY-2026-11-28`. Immediately after §25. Wave 5 opens with priority because the three
packages behind it (W5.2 overbooking, W5.3 no-show grace, W5.4 cancellation cutoff) each need an authorised, audited
exception on a queue row, and priority is the simplest one to get right first.

**What was read first, and the two facts that shaped the design.** BR §26–§28 (priority entries are a queue content
type; a manual move records previous/new position, actor, time and reason; §28.5 *AMSDP does not assess or triage
clinical urgency*; §28.6 ordering is facility policy), `common/models.py` (`QueueEntry` already keeps
`status_history` and `position_history`), `queuing/placement.py` (`_shift_from` is the house position-change path),
`queuing/recovery.py` (`_scoped_entry` lock + scope → non-disclosing 404), `queuing/main.py`
(`order_by(QueueEntry.position)`, doctor/assistant scoping), `queuing/displays.py` (the MP-46 denial pattern) and
`common/permissions.py` (the matrix). Two facts decided everything:

1. **The queue has exactly one ordering authority — `position`.** The staff list, the public board
   (`order_by(Doctor.name, QueueEntry.position)`) and the patient page all read it. A `priority` sort key would let
   the board and the desk disagree, so priority either writes a position or writes nothing.
2. **`queue.reorder` already means "change the order of this queue".** A new `queue.priority` would be vocabulary
   BR §28 never approved.

**The capability decision.** `PRIORITY_CAPABILITY = "queue.reorder"`. Receptionist, branch_admin and org_admin may
therefore prioritise; a doctor and an assistant may not — the matrix's existing answer for reordering, not a rule
invented here. No `PERMISSIONS` edit, no `DELEGABLE_CAPABILITIES` entry, and a contract test asserts that no capability
anywhere contains the word "priority". Whether a **doctor** should prioritise their own patient is raised as
**O-W5.1-1**, and a separable per-facility priority grant (BR §28.1/§28.2 read strictly) as **O-W5.1-3** — neither is
assumed.


**New: `backend/queuing/priority.py` (`23 565 B / 493 lines`).** One route,
`POST /api/v1/queue/{entry_id}/priority` (`assign` / `remove`) answering **403 before any lookup** (so a foreign id
cannot be an oracle), then **404** for a missing, foreign-tenant, foreign-branch or foreign-doctor entry, then **422**
for a finished entry, a repeat action or an invalid reason. Five additive columns on `queue_entries`
(`priority_level` 0/1 — *not* a scale, §28.5; `priority_reason` 3–200 characters, one line; `priority_set_at`/`_by`;
append-only `priority_history`) and one forward-only idempotent migration, `f2c8d1a4b907`, on the head `alembic heads`
reported (`e1b7c4a9d236`). Under `front_of_queue` (the default) an assignment moves the row to the **end of the
existing priority block** — a new emergency does not leapfrog one already recorded — through `position_history` plus
one `queue.reposition` row per moved row; under `flag_only` nothing moves. **Removal never moves the patient**
(§27.4/§27.6: a remembered position restored by whoever clicked *remove* would be an unauthorised reorder). Audit:
`queue.priority.assign`, `queue.priority.remove`, `queue.reposition` (per moved row) and `queue.priority.denied`, each
with actor, role, reason and before/after `{priority_level, priority_reason, position}`; one denial, one row via
`X-AMSDP-Denial-Audit`.

**Facility policy, on the existing route.** `common/config.py` gains `PRIORITY_POLICIES`, `DEFAULT_PRIORITY_POLICY` and
`get_priority_policy()` (never raises, never widens); `organization/walk_in_config.py` accepts and validates
`priority_policy` on the existing `PUT /api/v1/orgs/{id}/walk-in-config` (`org.manage`, audited with before/after), so
the facility decides what BR §28.6 says it decides — without a new endpoint or a renamed one.

**Frontend.** `frontend/lib/queue/priority.js` holds the React-free rules (actions, reason bounds mirrored from the
server, `priorityBody`, `isPrioritised`, policy choices); `/queue` gains a Priority badge (reason in the tooltip for
staff who may manage it) and a `requireReason` toggle gated on `can('queue.reorder')`; `/queue-settings` gains the two
policy radios; **21** i18n keys land in both `bn` and `en`. The public board is **deliberately unchanged** — it is
unauthenticated, "subject to permissions" cannot apply to it, and publishing "this token is an emergency" is a
clinical disclosure §28.5 does not license (**O-W5.1-2**).


**What actually ran.** Contract suite `backend/tests/test_queue_priority_contract.py` — **`46 passed in 1.54 s`**
(`var/w51_contract_tests.txt`). Behavioural suite `backend/tests/test_queue_priority.py` — **`27 errors in 88.50 s`**,
every one at fixture setup, `postgresql+psycopg2://amsdp@127.0.0.1:5433 … Connection refused`
(`var/w51_db_tests.txt`) — **BLOCKED (B-5)**, recorded as errors rather than skipped. `tests/ --collect-only` →
**`781 collected`**, no collection error. W4.5's contract re-ran green alongside (**`64 passed`**). Frontend
`tests/queue-priority.test.mjs` **12 passed**; whole suite **`639 / 637 / 0 / 2`**; `npm run build` **Compiled
successfully**, `/queue` 20.2 kB / 155 kB and `/queue-settings` 3.04 kB / 115 kB (`var/w51_build.txt`). An in-process
route probe with no credential returned **`401 authentication required`** on `POST` and **`405`** on `GET` — the route
is mounted, method-restricted, and authentication is the first gate (the denial middleware logged that `401` rather
than storing it, since there is no verified tenant).

**What this window does not claim.** MP-09 is **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED** and **not
ACCEPTED**. The 27 tests that would prove persistence, audit rows, the 403/404 paths, cross-tenant/cross-branch
isolation, the appointment-untouched assertion and two concurrent assignments **did not execute**; no browser session
was run; the migration is **unapplied**, and offline rendering is unavailable in this venv (`psycopg2` present,
`psycopg` absent). No database was contacted, created or reset; no service was started, restarted or deployed; nothing
was committed or pushed; no document was moved or renamed, so no migration-manifest entry is owed.

**Documents added:** `implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md` (the completion report, with
the Governance and Skill Compliance section `.clinerules` §6 requires). Registered in the Docs Index as Revision 75,
**200 → 201 files**.

<!-- §26 appended 2026-11-28, ninth window. §1-§25 preserved. -->


## §27 — 2026-11-28, tenth window: W5.2 (MP-13 controlled overbooking), and the guard that was extended instead of relaxed

**Task:** `AMSDP-W5.2-MP13-OVERBOOKING-2026-11-28`. Immediately after §26.

**Read first, and the question that was answered before any design.** BR §16–§23 (in which **§22 "Overbooking" is
eight numbered clauses**), §51 and §78; `common/capacity.py` (the Q2 seat guarantee and its `UNIQUE` constraint);
`appointment/main.py` (`_guard_slot`, `_claim_seat`, and the three refusal paths at create / reschedule / transfer);
`organization/appointment_config.py` (the existing audited policy surface); `common/config.py`
(`MAX_UNSCHEDULED_DAILY_LIMIT`, the sibling bound); `common/permissions.py`; and
`AMSDP_Remaining_Features_Audit_and_Implementation_Roadmap_V1.0.md`, which warned that MP-13 "means weakening a tested
invariant" and "will require amending existing capacity tests".

**Does an approved bounded rule already exist? Yes.** §22.1 disabled by default · §22.2 facility limits *within
Super Admin limits* · §22.3 scoped by doctor/schedule/date/branch/model · §22.4 only authorised users · §22.5 reason +
audit · §22.6 normal capacity distinguishable from additional · §22.7 no tenant bypass, no invalid assignment ·
§22.8 clear refusal when disabled or exhausted. The window's requirements and the rule's clauses coincide; nothing was
invented, and where the rule is **silent** the report records five decisions instead of choosing: whether the capability
is delegable (**O-W5.2-1**), the numeric ceiling (**O-W5.2-2**), walk-in registrations (**O-W5.2-3**), the interface
(**O-W5.2-4**) and appointment-model scoping (**O-W5.2-5**).

**The design, in one sentence.** Overbooking raises the *number* the capacity guard is told
(`limit = capacity + allowance`) and hands that same number to `claim_seat`, so the database's unique-seat constraint
keeps enforcing a hard ceiling and two racing requests still cannot take the same seat — the guard is extended, never
skipped, and with no policy configured it returns the identical `slot_full` sentence it always did.

**New: `backend/appointment/overbooking.py` (`10 976 B / 230 lines`)** — no FastAPI, no SQLAlchemy, no database:
`effective_capacity`, `resolve_allowance` (returns `0` when disabled, out of scope, or the policy is malformed),
`overbook_decision` (the single arithmetic the guard and the seat claim share), `scope_label`, and the three §22.8
refusals. Bounds live in `common/config.py` (`MAX_OVERBOOKING_ALLOWANCE = 5`), where the sibling
`MAX_UNSCHEDULED_DAILY_LIMIT` already lives.

**The permission.** `appointment.overbook` is a new *name*, not a new kind of authority, and **no matrix edit was
needed**: `receptionist`, `doctor` and `assistant` hold only explicit capabilities, so the people who book are exactly
the people who may not overbook, while `branch_admin`/`org_admin`/`super_admin` hold `appointment.*` and therefore do —
the split §22.2 assumes. It is decided **before any lookup**, so a foreign id cannot be an oracle, and it was
deliberately **not** added to `DELEGABLE_CAPABILITIES`.

**Three paths, one rule.** `_overbook_gate` (capability + reason, before any database work) → `_overbook_plan`
(the allowance from the organization's policy, resolved for that doctor/branch/date) → `_guard_slot(overbook=…)` →

**Audit and schema.** `appointment.overbooked` carries actor, role, reason and
`before {normal_capacity, booked, allowance, scope}` / `after {seat, limit, extra_used, allowance_remaining, path}`;
`appointment.created`/`.rescheduled`/`.transferred` gained `is_overbook`. Two additive columns
(`is_overbook` `NOT NULL DEFAULT false`, `overbook_reason` 200) and migration `b8e4c1a7d930`, forward-only and
idempotent on the head `f2c8d1a4b907`. `slot_allocations` and its constraint were **not** touched.

**The policy surface, reused.** Six `overbooking_*` fields on the existing audited
`GET`/`PUT /api/v1/orgs/{id}/appointment-config` (`org.read`/`org.manage`): allowance `1..5`, dates `YYYY-MM-DD` and not
reversed, and a doctor/branch that is not this tenant's is a 422 rather than a silently inert scope. **A merge hazard
was found and closed here:** `merge_appointment_config` rebuilds the block from the known unscheduled keys, so a later
`unscheduled_daily_limit` write would have erased the overbooking policy; the endpoint now writes the full overbooking
set every time, and a test asserts it.

**What actually ran.** Contract suite **`54 passed in 0.74 s`** — and it found two real defects that were fixed rather
than asserted around: a non-object config block raised `AttributeError` (a booking would have answered 500), and a
malformed date bound was silently treated as *no* bound (widening the scope); both now fail closed. Behavioural suite
**`33 errors in 81.91 s`**, every one at fixture setup (`127.0.0.1:5433 … Connection refused`) — **BLOCKED (B-5)**,
recorded as errors, not skips. W5.1 and W4.5 contracts re-ran green alongside (**`118 passed`**); `--collect-only` over
`backend/tests` + `backend/appointment/tests` → **`1050 collected`**. Frontend **`6 passed`** in the new refusal suite,
whole suite **`645 / 643 / 0 / 2`**, `npm run build` **Compiled successfully**. A database-free route probe returned
**`401`** on all three surfaces, and `app.openapi()` renders with `override_overbook` on all three request models.

**What this window does not claim.** MP-13 is **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED**, **not ACCEPTED**.
The 33 tests that would prove persistence, the audit before/after, the 403/404 answers, scope enforcement, tenant
isolation and the two-thread race **did not execute**; no browser session was run; the migration is **unapplied**. No
database was contacted, created or reset; no service was started, restarted or deployed; nothing was committed or
pushed; no document was moved or renamed, so no migration-manifest entry is owed.

**Documents added:** `implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md`. Registered in the Docs Index as
Revision 76, **201 → 202 files**.

<!-- §27 appended 2026-11-28, tenth window. §1-§26 preserved. -->

`_apply_overbooking` (row flags + one audit event), wired identically into booking, reschedule and transfer — BR §17.4
names transfers explicitly ("unless authorized overbooking applies"). The allowance is **never** taken from the request.
An `unscheduled` appointment cannot also ask for overbooking: it already draws on a different bounded pool.


## §28 — 2026-11-28, eleventh window: W5.3 + W5.4 (MP-14 no-show grace, MP-15 cancellation deadline), and the fact that is computed rather than stored

**Task:** `AMSDP-W5.3-W5.4-MP14-MP15-2026-11-28`. Immediately after §27.

**Read first.** BR §18.1 (the lifecycle that allows `NO_SHOW` only from `CONFIRMED`), §19 (cancellation), §20
(no-show), §21 (late arrival); `appointment/main.py` (`update_appointment_status`, `mark_no_show`,
`cancel_appointment`, `_apply_status_transition`); `appointment/tracking.py` (is there a patient cancellation path?);
`common/timeutil.operational_now` (the facility clock, BR §8); `common/config.py`; `organization/appointment_config.py`;
and the W5.2 report for the merge hazard.

**Both rules were already approved.** §20 is seven clauses (configured grace; flag a *potential* no-show after it;
never assert non-attendance; staff confirms; staff may correct; record actor/time/reason; keep the history), §21 is six
(the grace, the late *indicator*, lateness never cancels, staff decides, and **zero minutes** when unconfigured), §19 is
eight (configurable policy, deadlines **and exceptional permissions**, routine permission, **higher permission** for a
late cancellation according to facility configuration, a reason, history preserved, and **cancel any time when no
deadline is configured**). Two of the three defaults are therefore zero because the rules say so, not because nothing
was chosen.

**The design decision that mattered.** The late/potential-no-show indication is **computed** from the stored row, the
configured grace and the facility clock — never stored. BR §20.3 forbids the system asserting that a patient failed to
attend, and a stored flag is exactly the artefact that could be mistaken for an assertion; a computed indication cannot
be, and §20.5's "correct the flag" needs no field at all (the patient is checked in and the question stops applying).
The only writer of `NO_SHOW` is the staff route, and a contract test asserts that from the tree.

**New: `appointment/attendance.py` (`7 220 B / 149 lines`) and `appointment/cancellation.py` (`4 876 B / 102 lines`)** —
no FastAPI, no SQLAlchemy, and no way to change a status. `evaluate` takes the "now" it is given, so every boundary
minute is testable exactly.

**The two gates.** `POST …/no-show` keeps `appointment.modify` — BR §20.4's "authorised staff", already enforced by the
route's dependency, and **no new capability was invented** — plus a reason, and now refuses `no_show_too_early` before
the grace has elapsed and `no_show_not_applicable` for a present, closed or no-slot record. `POST …/cancel` adds
§19.4's elevated permission **only inside a configured deadline**: `appointment.cancel_late`, held by the administrative
roles through `appointment.*` (again **no matrix edit**) and deliberately not delegable (**O-W5.4-1**); with no deadline
the route behaves exactly as before (**§19.8**).

**Audit, and what a client may not write.** `_apply_status_transition` gained an optional `detail` dict merged into the
event, and `AppointmentStatusUpdate` has **no** `detail` field: the numbers come from the route that holds the policy,
so a request body cannot write to an append-only trail. `_write_status` / `_finish_status_change` were hoisted so the
two gates reach the single F-07 write rather than re-implementing it.

**What actually ran.** `test_attendance_cancellation_contract.py` — **`42 passed`**, and it found two real defects: a
negative overdue clamped to zero made a patient "late" *before* their appointment under a zero late grace, and the cutoff
boundary was under-specified until the test forced it (now *at* the cutoff is ordinary, one minute nearer is late). The
four contract suites together are **`160 passed in 1.88 s`** (`var/w53_contract_tests.txt`). The behavioural suite
`test_attendance_cancellation_api.py` is **`17 errors in 43.74 s`**, all at fixture setup
(`127.0.0.1:5433 … Connection refused`, `var/w53_db_tests.txt`) — **BLOCKED (B-5)**, errors not skips. Frontend
`tests/attendance-refusal.test.mjs` **4 passed**; whole suite **`649 / 647 / 0 / 2`**; `npm run build` **Compiled
successfully**. Route probe with no credential: **`401`** on all four surfaces.

**What this window does not claim.** MP-14 and MP-15 are **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED**, **not
ACCEPTED**. Seventeen behavioural tests did not execute, no browser session was run, no screen configures the graces or
offers the confirmation, and no migration was needed (the indication is computed; the history already existed). Six
owner decisions are raised, including **O-W5.4-3**: the window asks for consistency between patient and staff
cancellation and **there is no patient cancellation route in this tree** — that half of the requirement is unmet for a
path that does not exist, and says so instead of quietly claiming it. No database was contacted; no service was
started, restarted or deployed; nothing was committed or pushed; no document was moved or renamed.

**Documents added:** `implementation/AMSDP_W5.3_W5.4_MP14_MP15_Attendance_And_Cancellation_Report_V1.0.md`. Registered in
the Docs Index as Revision 77, **202 → 203 files**.

<!-- §28 appended 2026-11-28, eleventh window. §1-§27 preserved. -->


## §29 — 2026-11-29, twelfth window (Wave 6): W6.1 audition, W6.2 version history, W6.3 handoff verification

**Tasks:** `AMSDP-W6.1-MP04-2026-11-29`, `AMSDP-W6.2-MP47-2026-11-29`,
`AMSDP-W6.3-MP30-2026-11-29`. Continuing the same session as §28; §1–§28 preserved.

**Read first.** `docs/governance/AMSDP_Docs_Index_V1.0.md`; the QUE-006 / W3 voice-pack
set (`organization/voice_packs.py`, `organization/voice_pack_policy.py`,
`organization/announcement_config.py`, `queuing/announcements.py`); the announcement
front end (`lib/announcements/*`, `components/queue/QueueAnnouncements.js`,
`pages/queue.js`, `pages/voice-packs.js`); MP-30's definition in
`docs/product/AMSDP_Phase_Model_V1.1.md` and PO-01 in
`docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`; `common/queue_view.py`,
`common/tracking_tokens.py`, `appointment/tracking.py`, `common/notifications/providers.py`.

**The pattern of the window: three of the four requested operations already existed.**
MP-04's requested list was *upload validation, preview/audition, publish, retire and
versioning*. Upload validation (itemised `422 {problems[]}`), publish, retire and
versioning were all already implemented and audited, so re-implementing any of them
would have been duplication. The one operation that was **not** real was audition:
`GET …/preview` returns a descriptor, and the button was already labelled *Audition*.
A reviewer could approve a voice they had never heard — in a lifecycle whose whole
point is that approval precedes publication.

**The constraint that shaped the design.** The asset route is
`require_permission("queue.view")` — a **Bearer header**. An `<audio src="…">` cannot
send one, so the straightforward implementation returns `401`. The bytes are therefore
fetched with the caller's own credential and handed to the media element as an object
URL, revoked on every exit path. No new route, no public URL, no shareable link, and
the server's authorisation untouched. This is the same constraint that stops the queue
terminal from speaking a published pack, which is why that gap is recorded
(**O-W6.1-3**) rather than half-wired: it changes the live announcement path and could
only be verified by a listening test this environment cannot run.

**The dead function.** `policy.versions_of` was written, documented and unit-tested,
and **nothing consumed it**. The library listed versions as unrelated rows; the
rollback target was invisible; the next upload number was a guess that could `409`.
`GET /api/v1/voice-packs/{pack_id}/versions` now serves it — family = the
unique-constraint tuple, `_visible_or_404` first, `org.read` (no new capability), and
**read-only: no commit, no audit row**, which the test suite asserts from source.
The screen renders the server's flags and adds no verdict of its own.

**Verification without invention.** MP-30 is *verification* by definition (PO-01), so
W6.3 produced no code: four handoff surfaces were inspected, one rule
(`common/queue_view.serving_entry`) was confirmed to be what both the board and the
tracking page use, and the notification handoff was confirmed to default to the
`mock` provider so nothing leaves the host. 16 database-free tests pass; 22 are blocked
by B-5; the human handoff trial is **PENDING** and is not reported as passed.

**What was not done, deliberately.** No upload screen (**O-W6.1-2**), no second
rollback button (**O-W6.2-1**), no re-submission rule for a rejected version
(**O-W6.2-2**), no patient-side handoff action (**O-W6.3-3**, consistent with
O-W5.4-3), no external voice provider, no deployment, no service restart, no commit or
push, and no access to the Ubuntu demo database.

**Evidence.** `tests/voice-pack-audition.test.mjs` **25 passed**; `tests/voice-pack-versions.test.mjs`
**12 passed**; frontend suite `649 / 647 / 0 / 2` → `674 / 672 / 0 / 2` → **`686 / 684 / 0 / 2`**;
`npm run build` **Compiled successfully** (`/voice-packs` 10.2 kB → 10.6 kB);
`test_voice_pack_policy.py` **`50 passed in 0.13 s`**; `queuing/tests/test_queue_events.py`
**`16 passed`**; `test_tracking_tokens.py` **17 errors** and `test_tracking_rate_limit.py`
**5 failed**, all `psycopg2.OperationalError … 127.0.0.1:5433 … Connection refused`.
Scratch: `var/w61_audition_tests.txt`, `var/w61_frontend_suite.txt`, `var/w61_build.txt`,
`var/w62_versions_tests.txt`, `var/w62_frontend_suite.txt`, `var/w62_build.txt`,
`var/w63_handoff_tests.txt`.

**Deferred, by instruction rather than by omission.** W6.4 (MP-21 subscription
lifecycle) stays deferred until PO-07 authorises it; W6.5 (MP-26 distribution) stays
deferred until explicitly authorised; MP-27 analytics stays inside Business Rule §43
with **no clinical-performance scoring**; and the Bangla dataset licensing question must
be resolved before any uncertain dataset enters a public demo. None of the four was
started in this window, and none is reported as started. The twelve outstanding Product
Owner decisions are preserved unchanged; this window **added** open items (O-W6.1-1…4,
O-W6.2-1…3, O-W6.3-1…4) instead of choosing any of them.

**Documents added:** `implementation/AMSDP_W6.1_MP04_Voice_Pack_Audition_Report_V1.0.md`,
`implementation/AMSDP_W6.2_MP47_Voice_Pack_Version_History_Report_V1.0.md`,
`implementation/AMSDP_W6.3_MP30_Handoff_Verification_Report_V1.0.md` — registered in the
Docs Index as Revision 78, **203 → 206 files**.

<!-- §29 appended 2026-11-29, twelfth window. §1-§28 preserved. -->




## §30 — 2026-11-29, thirteenth window (Wave 7): the acceptance script, and the boundary measured without a database

**Tasks:** `AMSDP-W7.1-MP31-2026-11-29` to `AMSDP-W7.5-SWEEP-2026-11-29`.
**Read first.** `docs/governance/AMSDP_Docs_Index_V1.0.md`; the programme's W7.1–W7.5 blocks and
the MP cross-reference table; MVP §11 (24 gate checkboxes) and §12 (11 demonstration steps);
`backend/common/permissions.py`; `backend/appointment/main.py`.

**The problem of the window.** Wave 7 asks for a click-through demonstration, two rehearsals and
browser verification. This environment has **no database** (B-5), **no browser**, **no printer**,
**no camera, no speakers and no person**. The risk was not "no evidence"; it was **inventing**
evidence. So the window built a harness that can only report what it measured.

**The harness.** `_tools/amsdp_acceptance_probe.py` (new, ~330 lines, no product code touched)
builds each service's **OpenAPI schema in its own subprocess**, probes every operation once with
no credential, and asserts the persona matrix in both directions. One finding changed an earlier
draft: `app.routes` yields `_IncludedRouter` wrappers with no `path` on this FastAPI version, so a
naive walk reported **47 API routes** and silently missed every mounted sub-router (reports,
tracking, dashboard, symptoms, displays, slips). The schema reports **105 paths / 145 operations**.
The 47-route figure was wrong and appears in no report.

**What was measured.** 141 of 145 operations answer `401` without a credential; `POST
/api/v1/staff/login` answers `422` (public, empty body, by design); **three** public reads —
`/api/v1/track/{token}`, `/api/v1/track/{token}/qr`, `/api/v1/queue/display/{org_code}/{branch_code}`
— reach their handler and fail on the connection; **zero** operations returned data unauthenticated.
50 capability assertions across five personas, allowed **and** denied, all pass. All 11 §12 steps
and all 10 named milestone surfaces have the endpoints they need. That is IMPLEMENTED evidence and
nothing more: it says the journey *can* be attempted, not that it worked.

**The correction worth recording.** The first draft of the persona table listed `queue.manage` as
forbidden to the receptionist. It is not — BR §27 puts no-show and cancellation on the front desk,
and the matrix grants it. The **test** was corrected to the code; the code was not bent to the
test. That direction is the whole point of `.clinerules` §1 precedence.

**Evidence.** Whole backend tree: **13 failed, 598 passed, 1 012 errors in 1 876.05 s** — and
**zero** assertion-failure lines in the log; every failure block shows
`Engine(postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp)` and 4 106 `Connection refused`
mentions. Database-free suites: `42 + 18 + 54 + 46 + 45 + 2 + 15` = **222**, plus
`20 + 35 + 28` = **83** (token numbering, queue slip, QR workflow) = **305 passed**. Frontend:
**686 tests · 684 pass · 0 fail · 2 skipped**; `npm run build` **Compiled successfully**, 14/14
static pages. `alembic heads` → **`b8e4c1a7d930`**, single head. `git ls-files` shows no `.env`
tracked; the only secret-shaped strings are synthetic fixtures in `ai_factory` tests. Commit
`1f16882` (the MP-38 translator fix) **is** in this history. Scratch:
`var/w7_backend_full.txt`, `var/w7_frontend_tests.txt`, `var/w7_frontend_build.txt`,
`var/w7_alembic_heads.txt`, `var/w7_acceptance_report.json`, `var/w7_check.txt`,
`var/w7_probe/*.json`.

**W7.2, W7.3, W7.4 are BLOCKED and are not dressed up.** No browser session, no second display, no
polling measurement, **no rehearsal at all**, no audible check. MP-38 stays source-verified only.

**Documents added:** `implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md`
(**26 987 B / 343 lines**) — registered in the Docs Index as Revision 79.

**Open items added:** O-W7.1-1 (no authorised demo database), O-W7.2-1 (browser for MP-38),
O-W7.3-1 (six-poller load unmeasured), O-W7.4-1 (rehearsals and audibility), O-W7.5-1 (no
dependency scanner), O-W7.5-2 (the 1 025 blocked tests prove nothing either way).

<!-- §30 appended 2026-11-29, thirteenth window. §1-§29 preserved. -->


## §31 — 2026-11-29, fourteenth window (Wave 8): handover, and a completion matrix with an empty ACCEPTED column

**Tasks:** `AMSDP-W8-DOCS-2026-11-29`. Same session as §30; §1–§30 preserved.

**What the window is for.** Wave 8 is the last window: record the build that was tested, point at
the documents that already exist instead of duplicating them, write the completion matrix, and
stop. It added **no product code** — only one harness in §30 and two documents across §30/§31.

**The build that was actually tested.** Branch `hackathon-mvp`, HEAD
`32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f`, with **24 modified and 82 untracked** files in the
tree. Every Wave 7 result came from that tree, not from HEAD alone — a distinction a reader
reproducing the build needs, because `32ae59a` on its own does not contain the Wave 1–7 delivery.
No commit, push, tag or deployment was performed in this window or the previous one.

**The migration head, and what it does not mean.** `alembic heads` → **`b8e4c1a7d930`**, one head,
linear chain. It was read **offline from the revision scripts**. The `alembic_version` table was
never read: B-5 and no authorised environment. A single head proves the chain does not fork; it
does not prove any database has applied it.

**Documentation reuse over duplication.** The synthetic dataset (`backend/seed/seed_demo.py`,
idempotent, `--reset` gated by `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` and refused when
`AMSDP_ENV=production`, audit trail never deleted), the stack runbooks, the QR camera checklist,
the operator guide and the Wave 3 token-slip report already answer W8's documentation bullets.
The window **cited** them rather than writing near-copies, per `.clinerules` §11.

**Owner-controlled documents were cited, not edited.** `AMSDP_Limitations_Report_V1.0.md`,
`AMSDP_Demo_Credentials_V1.0.md`, the MVP scope, the Business Rules and the system architecture
were all left byte-identical. No credential appears in either new report.

**The matrix.** Every row carries IMPLEMENTED / TESTED / VERIFIED / BLOCKED / DEFERRED, and the
**ACCEPTED column is empty for every row** — MP-34 makes acceptance the owner's act, and neither
wave performed it.

**Documents added:** `implementation/AMSDP_Wave8_Documentation_Handover_and_Readiness_Report_V1.0.md`
(**20 974 B / 312 lines**). Docs Index Revision 79 records both Wave 8 documents.

**Open items added:** none beyond §30's O-W7 set; the Wave 8 report restates them with the owner
action each one needs.

<!-- §31 appended 2026-11-29, fourteenth window. §1-§30 preserved. Final programme window. -->


## §32 — 2026-11-29, readiness window after Wave 8: the blocker register, and the port nobody looked at

> **Read with §33.** This entry's framing — that `127.0.0.1:55432` was "the port nobody looked at" and a
> candidate target — was superseded the same day. The application runs on the Ubuntu host at
> `192.168.68.108`, and 55432 is a **Windows-local historical** instance that can say nothing about the
> deployment. §33 records the correction. This entry is left exactly as written.

**Task:** Wave 7 blocker resolution and verification readiness. §1–§31 preserved; nothing
re-executed, nothing re-authorised, nothing accepted.

**What the window was allowed to do, and did.** Read files, read `git`, list processes and services,
and open TCP connections that send no application data. It did **not** connect to any database,
create or migrate anything, install a package, start a service, contact the Ubuntu host, rebuild,
deploy, commit or push. Those limits are why §3's register is a plan rather than a result.

**Finding 1 — the important one.** B-5 has been described since Wave 4 as "PostgreSQL unreachable".
Measured: `127.0.0.1:5433` is **closed** (it is what `common/database.py`, `docker-compose.yml` and
`.github/workflows/ci.yml` all default to); `127.0.0.1:55432` is **OPEN**, 3 of 3 probes, and
Register §15.1 plus the D3 report record a **whole-suite green pass and `alembic upgrade head`
against PostgreSQL 16.4 on 55432** using disposable databases. The suite was pointed at a closed
port; it was never pointed at the open one in a W7 window. **B-5 is an authorisation and DSN-scoping
blocker, not a missing-server blocker** — which makes the wrong fix (running against `amsdp`)
dangerous in a way the earlier framing hid. The listener's version and roles stay **unverified**: a
TCP handshake does not identify a database.

**Finding 2 — browser.** No Playwright / Puppeteer / Cypress / jsdom; devDependencies are
`autoprefixer`, `postcss`, `tailwindcss`. 55 `node:test` modules assert pure logic and static page
contracts; none renders a page. W7.2 needs an owner-approved dependency or a human.

**Finding 3 — dependency scanning.** No scanner in any `requirements*.txt`, none in
`backend/requirements-dev.txt` (`alembic`, `pytest`, `httpx`), none in CI, no Dependabot. CI runs
install → `alembic upgrade head` → `pytest`, and `npm ci` → `build` → `test`, and no lint gate.
O-W7.5-1 confirmed, not resolved.

**Finding 4 — backup/restore.** `_tools/pg_backup.sh` / `pg_restore_test.sh` are container-bound
(`AMSDP_DB_CONTAINER`, default `amsdp-db-1`) so client and server versions match. Docker absent, no
host `pg_dump`/`psql`. MVP §11's "documented **and tested**" clause therefore has a prerequisite the
55432 finding does not touch.

**Re-derived baseline.** `hackathon-mvp` @ `32ae59a`, tree **107 entries (24 modified, 83
untracked)** — W8 recorded 106; the delta is the Wave 8 report itself. (108 once this window's plan
file was written.) All seven `var/w7_*` evidence files present. 72 test modules; **49** in the ERROR/FAILED summary, **23** demonstrably
database-independent; 1 025 blocked = 1 012 errors + 13 failures (7 + 5 + 1 in three modules); **0**
assertion failures. No `pytest.ini`/`pyproject.toml`/`setup.cfg` in `backend/`, and **0** `pytest.mark.db`
markers, so database-free selection is by module path only.

**One published correction.** Wave 7 §6.1 said `test_multidisplay.py` produced "26 errors"; the log
has **34**. Corrected in place, with a pointer to the plan's §2.5, rather than rewritten quietly.

**Documents added:** `implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
(**32 300 B / 387 lines**) — nine blockers (B-1 … B-9), ten dependency-ordered steps, five tasks
runnable with no blocker cleared, and a four-part exit definition. Docs Index Revision 80.

**Statuses.** Nothing moves toward VERIFIED. B-1/B-2/B-3 need an owner-authorised disposable
database; B-4 needs Docker or host client binaries; B-5 needs a browser decision; B-6 needs a stack;
B-7 needs two people in a room at 7–11 PM; B-8 needs a decision that is not a pass; B-9 needs a named
host. **Wave 7 remains NOT ACCEPTED** (`docs/implementation/…Readiness_Plan_V1.0.md` §8).

<!-- §32 appended 2026-11-29, readiness window. §1–§31 preserved. -->

## §33 — 2026-11-29, architecture correction: the application runs on Ubuntu, and the blocker register named the wrong host

**Task:** revise the Wave 7 blocker-resolution plan for the real Windows/Ubuntu split. §1–§32 preserved;
nothing re-executed, nothing re-authorised, nothing accepted.

**What the window was allowed to do, and did.** Read files and `git`; inventory local tooling; and open
TCP connections to `192.168.68.108` that send no application data. It did **not** connect to any database,
run any SQL, create, migrate, seed or drop anything, install a package, log in, make an HTTP request to the
demo instance, restart or rebuild a service, or commit. That is why this entry records a correction and a
proposal rather than a result.

**The correction.** §32 and the plan it registered both treated PostgreSQL as a property of this Windows
workstation and read `127.0.0.1:55432` as *the* database. **The application runs on the owner's Ubuntu PC
at `192.168.68.108`;** Windows is the development workstation. `127.0.0.1:55432` is reclassified as
**historical evidence** — a local PostgreSQL 16.4 used by earlier windows for disposable-database runs
(§15.1) — and no runtime claim may rest on it. `127.0.0.1:5433` being closed on Windows is not evidence
about the deployment; the same port number on Ubuntu **is** the demo database.

**Measured this window (TCP `connect()` only — no credential, no protocol data, no HTTP).**
`192.168.68.108:` `22` **closed, so there is no SSH listener**; `5432` closed; **`5433` open** (the
published PostgreSQL — `docker-compose.yml` maps `5433:5432`); `5434` closed; `55432` closed; `3100` open
(frontend); `8110` open (service tier). Local tooling: no `psql`, `pg_dump`, `pg_restore` or `docker`;
`ssh` client present; `psycopg2` 2.9.13 present in `.venv`. **Established:** PostgreSQL runs on Ubuntu and
is LAN-reachable, the application tier is up, and **no second database instance exists**. **Not
established:** the version, the roles, the database list, whether `amsdp_demo` is still the running
database, and the runtime Alembic head — each needs an authenticated connection or a command run on the
host by someone entitled to run it.

**What that changed in the register.** **B-9** ("which host?") is **closed as a question** — it was never a
resource, only an ambiguity. **B-2** no longer depends on B-1: the deployment's head must be read from
`amsdp_demo` (owner-run, Option A of the B-4 decision brief), because a disposable database's head merely
echoes the migration just applied to it. **B-4** is reclassified: `_tools/pg_restore_test.sh` invokes
`/home/shomonrobie/amsdp/.venv/bin/python` and both scripts `docker exec` into `postgres:16`, so they are
**Ubuntu-native** — "install Docker on Windows" was never the fix. **B-1** gains a **transport**
prerequisite: with no SSH, a Windows-run suite needs either owner-run execution on the host (T-1) or a
`db`-only container published to one client address (T-2). New **B-10**: the deployed frontend predates
`1f16882`, so MP-38 raises `ReferenceError` on the cardio board until the frontend is rebuilt — evidence
gathered today would observe the wrong build.

**Proposed, not created.** An isolated `db`-only container: project `amsdp_w7test`, `postgres:16-alpine`,
own volume, host port `5434`, `pg_hba` limited to the workstation's address, database `amsdp_w7_<date>`.
`db`-only because the demo and dev projects share host ports and cannot coexist, and because the suite
needs no services — only `AMSDP_DATABASE_URL`. **`amsdp_demo` stays read-only. No database, role or
configuration on the Ubuntu host was touched, and the existing `:5433` exposure was not used.**

**Disciplines.** Demo and dev databases are distinguished by name and volume in `docker-compose.demo.yml`;
the demo's synthetic identity was established from inside the application on 2026-11-28, not by opening a
console. No credential appears in this entry. The plan's own encoding was corrupted by an edit round-trip
during this window and repaired by exact character-code replacement, with the defect recorded in the plan's
§9 rather than quietly fixed; the plan is now **59 129 B / 606 lines**, and `docs/` holds **209** `.md`
files — unchanged, because V1.1 adds no file.

**Documents revised:** `docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
→ **V1.1** (ten blockers B-1 … B-10, new §0 amendment record, §1.4 entity table, §2.6 host observation,
§3.3–§3.5). Docs Index Revision 81.

**Statuses.** Nothing moves toward VERIFIED; nothing is ACCEPTED. Wave 7 remains **NOT ACCEPTED** (plan §8).

<!-- §33 appended 2026-11-29, architecture-correction window. §1–§32 preserved. -->

## §34 — 2026-11-29, test-database provenance: four names traced, none authorised, and the default that points at the runtime database

**Task:** assess the four existing test-named databases on the Ubuntu instance and decide whether any is
suitable for authorised reuse. §1–§33 preserved; nothing re-executed, nothing re-authorised, nothing
accepted.

**What the window was allowed to do, and did.** Read repository files and `git status`; parse the migration
graph from the 21 revision files in the tree. It did **not** connect to any database, run any SQL, create,
migrate, seed or drop anything, install a package, log in, make an HTTP request, restart or rebuild a
service, or commit. The four `alembic_version` values are **owner-reported** and are attributed as
owner-reported state throughout; nothing in this entry is VERIFIED.

**Provenance, established — each name traced to the document that created it.**

| Database | Creator found in the repository | What the record says about disposal | Classification (§4) |
|---|---|---|---|
| `amsdp_test` | `AMSDP_Frontend_Usability_…_Demo_Readiness_V1.0.md` §9.2 (`CREATE DATABASE amsdp_test`, then `upgrade head`, 216 passed) | its §13 reproduction recipe **drops and recreates** it every time | **reuse candidate, subject to owner approval** |
| `amsdp_ci_repro` | `AMSDP_CI_First_Run_Failure_Investigation_V1.0.md:314` | called a "disposable scratch database" at creation | **reuse candidate, subject to owner approval** — second choice |
| `amsdp_prepush_test` | `AMSDP_Final_PrePush_Readiness_Report_V1.0.md:405` | "left in place (dropping it is an owner call)" — retention **deferred** | **historical evidence; preserve** |
| `amsdp_seq4_test` | `AMSDP_SEQ_04_ACCEPTANCE_VERIFICATION_REPORT.md:29` | never called disposable; its rows are the **VERIFIED artefact** of §6 | **historical evidence; preserve** |

A **fifth** Ubuntu-side name is recorded but absent from the reported catalogue: `amsdp_restore_test`,
owned by `_tools/pg_restore_test.sh`, which creates and drops it around every run and leaves it behind only
on failure. Its absence is consistent with a clean run — an inference from the script, not an observation.
It is not an orphan to be adopted.

**The migration graph.** 21 revisions, **one head** (`b8e4c1a7d930`), one merge (`a9c4e1f7b2d8`, parents
`b3d7e91f6a24` and `f8a2b3c4d5e6`), no missing parents. Every database's recorded revision exists and is a
clean ancestor: runtime `amsdp` 2 behind, `amsdp_test` 9, the `e6c1a9b3d5f8` pair 10, `amsdp_seq4_test` 12.
**None is divergent.** The two untracked revision files are exactly the two newest, which corroborates
**B-10** from the schema side: the runtime schema and the deployed build are stale together.

**The finding that decides the arrangement.** `amsdp` is four things at once — the runtime database, the
dev-compose name, the CI service name and the code fallback — all on port `5433`, and **no code refuses it**
(`backend/conftest.py:11–13`; `backend/tests/amsdp_test_support.py:68`). The only guard the project has is
`E:\Temp\amsdp_target_guard.py`, outside the repository and bound to port `55432` and the `amsdp_t10_`
prefix, so it cannot guard a `5433` target. The Wave 7 local log makes the risk concrete: it was aimed at
`5433/amsdp` and produced 1 012 setup errors because the connection was refused — **had a tunnel existed,
the whole suite, `purge_org` included, would have run against the runtime database.**

**Correction to §33.** §33 left open "whether `amsdp_demo` is still the running database". The state
supplied for this window answers it: all eight running services use **`amsdp`**, and `amsdp_demo` does not
appear in the reported catalogue. B-2's "read the head from `amsdp_demo`" therefore names a database whose
existence is in question — recorded as owner question **Q-1**, not rewritten.

**Recommended, not created or selected.** A **separate container with independent storage** (the T-2 shape
of §33: own volume, free port `5434`, `pg_hba` limited to one address), because both reuse and a new
database on the running instance would place the test target on the same port and name-space as the
protected database. T-2 is therefore confirmed over T-1 from provenance and safety evidence, not from
convenience. **No database was authorised or selected, no approval was sought for one, and nothing was
executed.**

**Documents added:** `docs/implementation/AMSDP_Ubuntu_Test_Database_Provenance_and_Reuse_Assessment_V1.0.md`
(33 927 B / 502 lines), registered by Docs Index **Revision 82**. `docs/` now holds **210** `.md` files.

**Statuses.** Nothing moves toward VERIFIED; nothing is ACCEPTED. Wave 7 remains **NOT ACCEPTED**, and all
ten blockers B-1 … B-10 remain open.

<!-- §34 appended 2026-11-29, test-database provenance window. §1–§33 preserved. -->

---

## §35 — Product Owner decision, 2026-11-29: reuse `amsdp`; the separate container is withdrawn

**Permission scope of this entry's window.** Read the tree; write documentation only. **No database was
connected to, queried, created, migrated, seeded, reset or dropped; no DDL; no seed; no destructive or
non-destructive test suite; no service restarted or rebuilt; no install; no login or HTTP; no commit or push;
`.clinerules` untouched; every existing working-tree change preserved.** Two documents were amended in place
with supersession records, one was created, and the Docs Index was revised — that is the whole of it.

**The decision (precedence level 2, `.clinerules` §1).** AMSDP is not production-ready and holds no real
patient data; a separate PostgreSQL container is **not required** for test-data isolation; the existing Ubuntu
instance and the existing **`amsdp`** database are the preferred development/integration target; a reset with a
complete synthetic reseed is permissible **through a reviewed plan**; and **Wave 7 remains NOT ACCEPTED**.

**What this withdraws.** §34's recommendation — a separate container, its own volume, free port `5434`, the
**T-2** shape — is withdrawn by the owner and is **not** an approved infrastructure requirement. It is marked
superseded in both documents that carried it (assessment **§9**, Wave 7 plan **§11**); nothing was deleted.

**The reseed verdict — the question §34 could not answer.** Seven of the eleven items the decision names are
producible, four partially, and **one not at all**:

| State | Items |
|---|---|
| **Reproducible** | organisations/hospitals/branches · floors, departments, rooms, doctors · queue entries and token allocation · queue displays and memberships; plus role-based staff accounts **conditionally** (requires `AMSDP_DEMO_PASSWORD_*`, otherwise the seeder exits) |
| **Partial** | evening shifts (the demo seeder stops at 21:00; the 19:00–23:00 band exists only in the synthetic layer) · the 90-day window (the demo seeder writes −3…+3 days) · cancellation distribution (a synthetic-layer band only) · "other demo settings" (organisation `config` is written `{}`; mobile policy and appointment limits are runtime defaults) |
| **Not reproducible** | **voice configuration** — `voice_packs` and the announcement config exist in schema and admin API (`c4d8e2a91f60`, `organization/voice_packs.py`) but **no generator writes a row** |

**What the tree's safety actually is.** Every guard is inside the tool that performs the operation, and the
dangerous one has none: `seed_demo.reset()` requires `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` and refuses production
but has **no target check at all**; `purge_org` — called by **31 of 72** test modules — deletes by
`organization_id` in whatever database the shared engine is bound to, with no check and no protected-id list;
`synthetic_scenario.preflight()` refuses non-disposable names (correctly refusing `amsdp`), but by name pattern
and overridable by a single flag; `backend/conftest.py:10–13` is a comment asserting the URL is safe; the only
port-bound guard is `E:\Temp\amsdp_target_guard.py`, outside the repository and aimed at `55432`. **Under the
previous topology that was tolerable; under this decision it is the entire risk.**

**The proposed boundary.** One in-repo decision point (`common/test_safety.py`), three keys — `AMSDP_TEST_MODE`
(class), `AMSDP_TEST_TARGET` (exact target), `AMSDP_TEST_CONFIRM` (database name) — fail-closed in every
direction, `amsdp_demo` hard-refused, refusal an **error and never a skip**, with four test classes kept
distinct. **F-1…F-7 are designed and none is written.** Twelve unit cases are specified; none has been run.

**The reset proposal.** **B2** recommended — `alembic upgrade head` → `seed_demo.py --reset` (audit preserved,
husks counted) → demo seed → synthetic `--apply` → `--validate` — over **B1** `DROP DATABASE`, which would
destroy the append-only trail and therefore conflicts with `.clinerules` §3. Twelve steps, a **restore
rehearsal before the reset**, eight services stopped for the window, and a check that `audit_events` never
falls. **Specified, not executed.**

**Approvals named:** A-1 reset `amsdp` (B2) · A-2 `--allow-db amsdp` for the 90-day generator · A-3 the harness
(F-1…F-7) · A-4 voice configuration (seed it or accept the gap) · A-5 two documentation corrections · A-6 the
maintenance window · **A-7 the transport**. **A-7 is the one the decision does not close:** reuse removes a
database, not the missing shell on `192.168.68.108`, so B-1's transport half is exactly where it was.

**Documents.** Created: `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`
(**68 595 B / 815 lines**, measured). Amended in place: the provenance assessment (**§9**, Amendment A-1) and
the Wave 7 blocker-resolution plan (**§11**). Registered by Docs Index **Revision 83**; `docs/` now holds
**211** `.md` files (**+1**). Nothing was moved, renamed or deleted, so no manifest entry is owed.

**Statuses.** Nothing in this window is IMPLEMENTED, TESTED, VERIFIED or ACCEPTED — the plan, the guard and the
reset are all designs. **Wave 7 remains NOT ACCEPTED**; B-1 … B-10 all remain open, with B-1's *target* half now
answered by the owner and its *transport* half untouched.

<!-- §35 appended 2026-11-29, owner-decision reuse window. §1–§34 preserved. -->


---

## §36 - Doctor's name in queue announcements: the owner's reversal, carried through to a screen (2026-11-30)

**Task:** `AMSDP-DNA-ANNOUNCE-2026-11-30`. The owner reversed the product rule that a queue
announcement never speaks the doctor's name (**OD-3**, **ANN-007**). The replacement rule is not
"always speak it": the decision belongs to a branch, an organization and the platform, and the value
in force must be visible to an administrator.

**The shape of the change.** Three stored slots, resolved most-specific-wins: branch override →
organization-wide → platform → the constant `false`. `"inherit"`, "follow" and "withdraw" are kept
**distinct from `false`** everywhere (branch `"inherit"`, organization *absence*, a `DELETE` of the
`/organization` sub-path, platform `"inherit"`), because collapsing any of them into `false` would
silently defeat somebody's decision. Provenance travels with the value
(`doctor_name_policy_source`: `branch` / `organization` / `platform` / `default`).

**The reversal is safe by default.** `DOCTOR_NAME_ANNOUNCEMENT_DEFAULT = False`, so an installation
that upgrades keeps announcing nameless until somebody chooses otherwise - the one property of
OD-3/ANN-007 worth keeping. The client is strict too: only a literal `true` speaks a name, on both
announcement paths (`content.js` and `segments.js`), so a corrupt payload cannot make a facility
audible.

**Server.** `backend/common/config.py` holds the single resolver; `backend/queuing/announcement_policy.py`
is the queuing service's one read point (`policies_for_entries()` batches two queries per page, the
`_rooms_for` pattern); the payload gains two additive fields (`include_doctor_name`,
`doctor_name_policy_source`) and nothing changes shape. Three routers in
`backend/organization/doctor_name_announcement.py`: organization `GET`/`PUT`, withdrawal
`DELETE .../organization`, branch `GET`/`PUT`, platform `GET`/`PUT` (`platform.admin` **only** - the
one surface an Organization Admin cannot reach). Every write is audited before/after; scope comes
from the token (`_scoped_org`), and a foreign organization is answered non-disclosingly.

**Frontend.** `frontend/lib/queue/doctor-name-announcement.js` (new, 15,630 B) decides everything
without JSX; `frontend/components/queue/DoctorNameAnnouncement.js` (new) renders it beside the walk-in
card on `frontend/pages/queue-settings.js`, which keeps one import and one top-level `return`.
`savePlan` emits one ordered plan, weakest authority first (platform → organization → branch), only
changed scopes, `follow` → `DELETE`, a platform write scoped to `organization_ids: [orgId]`, and a
refusal (`dnaPlatformOnly`) rather than a silent drop when `platform.admin` is absent. A mid-plan
failure re-reads the server view before reporting, so the screen never shows a state the database
does not hold. ~35 `dna*` copy keys, each in Bangla and English.

**Evidence (real runs, this host).**

| Check | Result |
|---|---|
| `node --test tests/*.test.mjs` (whole frontend suite) | **710 tests, 708 pass, 0 fail, 2 skipped**, exit 0 |
| `node --test tests/doctor-name-announcement-settings.test.mjs tests/queue-settings.test.mjs` | **29 / 29 pass**, exit 0 |
| `npm run build` | **exit 0**; `/queue-settings` 5.11 kB / 120 kB |
| `pytest backend/tests/test_doctor_name_announcement_policy.py` | **25 passed** |
| `pytest …/test_doctor_name_announcement_api.py`, `…/test_queue_doctor_name_announcement.py` | **not executed** - fixture setup fails, PostgreSQL refused on `127.0.0.1:5433`; an unrelated DB module fails identically, so this is environmental, not a regression |

**Three defects found while verifying, not by reading:** (D-1) the withdrawal request used the config
path and would have **404'd** on every "follow the platform policy" action - fixed with
`organizationWithdrawPath()` and a test that pins it to the backend's `@router.delete("/organization")`;
(D-2) the card had been appended to the page after its closing tags, so neither would have compiled -
fixed by moving it to its own component; (D-3) source-contract assertions pointed at the page for
markup that had moved - retargeted at the component, with the page asserting only the mount.

**Statuses.** IMPLEMENTED: yes, end to end. TESTED: yes for the pure rules, the frontend and the
build; **no** for the DB-backed backend modules. **VERIFIED: no** - no browser run, no live API call,
no database read, no listening test. Nothing here is ACCEPTED.

**Not done, deliberately.** No schema change and no migration (`organizations.config` /
`branches.config` JSON already existed). No per-doctor Bangla pronunciation field (names are spoken as
written - the pronunciation gap ANN-007 named is narrower now, not closed). No platform-wide UI (the
API can write all organizations; the screen writes only its own). The 12 approved Bengali recordings
from the 2026-11-30 audio revision are unchanged, and no wording was re-approved here.

**Documents.** Created: `docs/implementation/AMSDP_Doctor_Name_In_Queue_Announcement_Implementation_Report_V1.0.md`
(**21 191 B / 314 lines**, measured). Appended: this register **§36**; the QUE-006 gap analysis
(**Appendix D, Amendment A-2**, recording OD-3/ANN-007 as *superseded in part, 2026-11-30* - superseded,
never erased); Docs Index **Revision 86**. `docs/` now holds **214** `.md` files (**+1**). Nothing was
moved, renamed or deleted, so no migration-manifest entry is owed.

**Open items.** **O-1** a facility with no branches shows only the organization slot - correct by
construction, worth the owner knowing. **O-2** a platform-wide policy has no UI. **O-3** the two
DB-backed modules need a PostgreSQL host before they can be called TESTED.

<!-- §36 appended 2026-11-30, owner-reversal window. §1–§35 preserved. -->

## §37 — Development environment and database access, recorded permanently (2026-11-30)

**Work package:** instruction/governance update. Not a feature, not a milestone, and not a database
operation.

**Problem it closes.** Repeated connectivity investigations. The DB-backed backend modules — **39 of the
75** backend test modules touch the database (measured 2026-11-30) — fail at fixture setup on Windows
because the test process resolves
`postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp` and `127.0.0.1` there is **the Windows machine**:
`backend/conftest.py` sets no environment variable, `backend/common/database.py` reads only
`os.environ`, no backend module loads a dotenv file, and there is no `.env` on the workstation. The
Ubuntu host was reachable throughout (`192.168.68.108:5433` open, LAN
probe 2026-11-30) and SSH to it is configured and working.

| Artefact | Content |
|---|---|
| `.clinerules` **§13** (new; §1–§12 untouched) | the two machines; 5432 in-container vs 5433 on the host; the Windows-loopback rule; correct access from Ubuntu (`docker compose exec db psql -U amsdp -d amsdp`); discover-before-you-operate; synthetic-data safeguards; connectivity blocks only DB-backed verification; the do-not-re-ask troubleshooting rule |
| `.clinerules` §4 and §10 | routing row and index bullets, so §13 is found without being pointed at |
| Runbook **Amendment A-1** (`implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` §13) | owner-confirmed environment, the working route, the corroboration available on the workstation, safeguards by reference; inline supersession markers on §1.2, §2 rule 3, §6.1 and the §11 SSH row — **marked, never deleted** |
| Docs Index **Revision 87** | the record of this change; the runbook row re-measured (45,366 B / 773 lines) |

**Conflict recorded, not silently resolved.** The 2026-11-29 owner decision reused `amsdp` for
development *and integration testing* **conditionally**, behind five gates of which four are unwritten
(`plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`). The 2026-11-30 instruction is
stricter for **destructive** tests: none against `amsdp`/`amsdp_demo`, a dedicated test database for
them, no database or role creation without an approved plan. Both stand; for destructive tests the
later instruction governs; the reuse condition remains unmet.

**Boundary observed.** No SSH session, no connection, query, DDL, migration, seed, reset or drop; no
service, compose file, `.env` or credential change; no DB-backed test executed; nothing staged,
committed or pushed. **Nothing is VERIFIED** under `.clinerules` §7.

**Open.** **O-1** the SSH account name is deliberately not recorded — the environment facts are
owner-stated and the runbooks cite the repository path only (`/home/shomonrobie/amsdp`); record it if
the owner names it. **O-2** whether destructive DB-backed modules get a dedicated test database is
still an owner decision requiring an approved plan (§13.5); until then those modules stay unexecuted
and are reported as unexecuted.

<!-- §37 appended 2026-11-30. §1–§36 preserved. -->

---

## §38 — Wave 7: a repeatable read-only probe, and the first measurement of the running deployment (2026-11-30)

**Work package:** verification instrument + measurement window. Not a feature. No product code, schema,
service, container or credential was changed.

**Problem it closes.** Two gaps, both recorded before this section:

1. `.clinerules` §13.6 says an unreachable *database* blocks only *database-backed* verification — but there was no
   instrument that measured what the running deployment actually serves, so "the deployment is fine" and "the
   deployment is stale" were both assertions. `_tools/amsdp_acceptance_probe.py` proves what the **tree** mounts;
   nothing proved what the **deployment** serves over HTTP.
2. Wave 7 has no re-measurable evidence for the security boundary (`.clinerules` §3, "the UI is never the fallback
   safety boundary"). Measuring it once by hand leaves nothing to re-run after a rebuild.

| Artefact | Content |
|---|---|
| `_tools/amsdp_live_readonly_check.py` (**new**, 15,932 B / 370 lines, SHA-256 `99B3A815…2DC2F`) | four assertions — service health with self-identification; **every `GET` the deployment's own `/openapi.json` publishes must refuse an anonymous caller** (`401/403/404/405/422`), unexplained `2xx` = failure, `PUBLIC_BY_DESIGN` must justify any exception; frontend page inventory (served / absent, informational); deployed `alembic_version` vs the head this tree expects, read via alembic's script directory **without opening a connection**, mismatch = failure. `--host` required, `--ssh` optional, `--json` evidence; exit `0`/`1`/`2`. Only `GET` is ever issued; no write path is touched |
| `docs/testing/AMSDP_Wave7_Live_Readonly_Verification_Record_V1.0.md` (**new**) | the measurement record: what the instrument asserts, the four runs with tables, findings F-1…F-4, what it refuses to claim, Governance and Skill Compliance per `.clinerules` §6, and reproduction |

**Measured, not asserted** (host `192.168.68.108`, deployment built from committed HEAD `32ae59a`):

| Fact | Value |
|---|---|
| Service health | **8/8** `200`, each reporting its own name (`identity` 8110 … `audit` 8117) |
| Anonymous refusal | **60/60** published `GET` routes refused; **99** paths enumerated from the deployment's own eight `/openapi.json` documents; **0** anomalies; no `PUBLIC_BY_DESIGN` exception needed |
| Frontend | root `200`, build `Pk4biChrNDCE7MirGh61l`, **18 served / 5 absent** of 23 inventoried routes |
| The 5 absent routes | 4 are files this tree does not track (`queue-settings`, `schedule-blocks`, `slip/[entryId]`, `doctor-mobile-policy`) — expected, **not** a defect; the 5th, `/track/x`, is **F-2** (corrected in the tree under **O-3**, §39; the deployed image still serves the pre-fix routing) |
| Schema | deployed `e1b7c4a9d236` **equals the committed head** (nineteen tracked version files ⇒ head `e1b7c4a9d236`); the **working tree** head is `b8e4c1a7d930` — two migrations ahead, both untracked (`?? f2c8d1a4b907`, `?? b8e4c1a7d930`). The probe **fails** on that gap and exits `1`, by design |
| Probe exit codes observed | `1` with `--ssh` (F-1 finding), `0` without `--ssh` (assertion 4 reported skipped) — both intended |

**Findings**

* **F-1 — schema drift (recorded, expected).** The host lacks the columns that the two untracked migrations add, so
  **MP-09** and **MP-13** cannot be verified against this instance. Remedy requires a commit + rebuild + migration
  under owner authorisation; §13.5 forbids doing any of that unprompted, and none was done.
* **F-2 — the QR → tracking journey is unreachable at HEAD (demo-critical).** `frontend/next.config.js` rewrites
  `/track/:path*` to `http://appointment:8005/api/v1/track/:path*`, which matches the **page** path as well: a browser
  following the URL that `backend/common/tracking_tokens.py:63` prints (and that `/api/v1/track/{token}/qr` encodes)
  lands on the service's JSON, not the page. Measured: `/track/x` on `3100` answers `404`, `server: uvicorn`,
  `{"detail":"not found"}`; `/queue-display/a/b` answers `200 text/html`; the page **is** in the image
  (`pages-manifest.json` maps `"/track/[token]"`, `ls .next/server/pages/track` lists `[token].html`); and the
  config's own comment records the same rewrite-order behaviour for `/api/v1/track`. The slip's QR **image** still
  loads (it is fetched through `/api/v1/track/<token>/qr`), so only *scanning* fails — on a phone, not on the counter
  screen. **Proposed at the time:** delete the one `/track/:path*` rule (the `/api/v1/track/:path*` rule already serves
  the page), rebuild, re-run the probe, expect `served`. **Owner decision requested** — granted 2026-11-30 as **O-3**;
  the correction is executed and measured in **§39** (the deployment still serves the pre-fix routing until it is
  rebuilt).
* **F-3 — MP-38's deployed-bundle defect is gone.** The served chunk `[branch]-39a28babfd48c4ee.js` calls `tr(` **0×**
  and uses the page's own translator `S("dispScope")`. Revision 64's prediction (deployed build predates `1f16882`)
  is **superseded by measurement**, and the correction is published. MP-38 stays **not ACCEPTED** (no browser run).
* **F-4 — the instrument's own limit.** No credential ⇒ refusal is proven, authorisation *correctness* is not; a
  `403` that should have been a `404` would look the same. That comparison belongs to the MP-46 live procedure, still
  **prepared, not executed**.

**Statuses.** No package changed status. MP-09, MP-13, MP-38 remain **not ACCEPTED**; MP-46 remains **prepared**.
The new probe is **IMPLEMENTED** and **TESTED** (four runs, exit codes `0` and `1` both observed) and its HTTP results
are **VERIFIED** by second artefacts (the deployment's `pages-manifest.json`, its served chunks, the `uvicorn` origin
of `/track/x`). Nothing is ACCEPTED — only the Product Owner can do that.

**Boundary observed.** HTTP `GET`s only. On the host: one `SELECT version_num FROM alembic_version`, plus `ls`/`cat`
of the frontend container's own build artefacts — all reads. **No** database, role, schema, migration, seed, reset,
drop; no container restarted; no `.env` or credential read; nothing staged, committed, pushed; no destructive git.
The SSH account name stays unrecorded (**O-1**). Two analysis scripts were written under `%TEMP%` and are not
repository artefacts.

**Open.** **O-3** — *decided 2026-11-30*: approved and executed in **§39**; only the deployment-side rebuild (O-4) is
still needed to verify it. **O-4 (new)** — whether the host is rebuilt from a committed tree (closing F-1 for
MP-09/MP-13 and deploying the F-2 fix) or those two packages are recorded as unverifiable against the current
instance. **O-1** and **O-2** from §37 stand.

<!-- §38 appended 2026-11-30. §1–§37 preserved. -->

---

### §39 — O-3 executed: the F-2 tracking-route correction (2026-11-30)

Owner decision **O-3** (2026-11-30) approved F-2's correction and nothing wider. This section records exactly what
changed, what was measured, and what is still **not** verified. **No commit, no stage, no push, no host rebuild, no
service restart, no schema or data change.**

**The change — one rewrite removed** (`frontend/next.config.js`):

```
-      { source: '/track/:path*', destination: 'http://appointment:8005/api/v1/track/:path*' }
```

The `/api/v1/track/:path*` rule is preserved untouched, as is every other rule. In its place sits a comment recording
why no rewrite may cover `/track/`: that path is the **page** (`pages/track/[token].js`) and the URL printed on every
slip and encoded into its QR (`common/tracking_tokens.tracking_url`). Compiled rewrite count: **23 → 22**.

**The tests** (`frontend/tests/next-config-rewrites.test.mjs`, the file that already owns rewrite correctness):

| Test | What it now asserts |
|---|---|
| `the tracking page can read the token it displays` (extended) | `/api/v1/track/<43-char token>` **and** `/api/v1/track/<token>/qr` are each proxied exactly once, to `appointment:8005` — the page's data fetch and its QR image |
| `F-2: /track/<token> is the page, so no rewrite may capture it` (**new**) | the page file exists, and `/track/abc123` and `/track/<43-char token>` match **no** rewrite |
| `no rewrite captures a page route (a proxy must never shadow a screen)` (**new**) | derives every page route from `pages/` (`[token]` → `/track/sample`, `_app`/`_error` skipped), asserts ≥15 routes and that **none** is captured by a rewrite — the general form of F-2, so a new screen is covered the day it is added |

**Results — measured, this tree, this window.**

| Check | Result |
|---|---|
| `frontend/tests/next-config-rewrites.test.mjs` (TAP) | **12/12 pass**, exit `0` |
| Whole frontend suite (TAP) | **712 tests, 710 pass, 0 fail, 2 skipped**, exit `0` — baseline immediately before the change was **710 / 708 / 0 / 2**, i.e. **+2 tests, no regression** |
| `npm run build` | exit `0`; "Compiled successfully"; 14/14 static pages; route table lists `/track/[token]` at 1.59 kB |
| `.next/routes-manifest.json` (read back) | 22 compiled rewrites; `/track/:path*` **absent**; `/api/v1/track/:path*` present with regex `^/api/v1/track(?:/((?:[^/]+?)(?:/(?:[^/]+?))*))?(?:/)?$` |
| Same manifest, compiled regexes exercised | `/track/<43 chars>` → matched by **`[]`**; `/api/v1/track/<43 chars>` and `…/qr` → matched by `["/api/v1/track/:path*"]` |
| `.next/server/pages-manifest.json` | `"/track/[token]"` → `pages/track/[token].html`; `"/"` → `pages/index.html` |

**Pre-fix control.** A scratch script outside the repository (`%TEMP%/amsdp_f2_prefix_proof.mjs`) applies the test
file's own matcher to the rule that was removed: it matches `/track/sample`, `/track/abc123` and `/track/<43 chars>`
(`true`), while the kept rule matches none of them and still matches both API paths. So the new assertions genuinely
fail against the pre-fix configuration rather than passing vacuously.

**Statuses — kept distinct.** F-2 is **IMPLEMENTED** (the change exists and is reachable in the tree) and **TESTED**
(named tests pass here, build succeeds, compiled routing read back). It is **not VERIFIED**: the running deployment is
still the pre-fix image built from `32ae59a`, so no browser or probe observation of a fixed `/track/<token>` exists yet,
and it is **not ACCEPTED** — that is the Product Owner's signature alone.

**Residual observations, deliberately not acted on.**

1. `backend/appointment/main.py:154` still lists `/track/` in `_TOKEN_PATH_PREFIXES` (no-cache headers for tracking
   paths). With the rewrite gone nothing routes `/track/` to that service, so the prefix is inert. Left untouched: the
   O-3 boundary forbids changing the tracking API implementation.
2. Behaviour at an *unknown, well-formed* token changes from a service JSON `404` to the page's own error card
   (`pages/track/[token].js` rejects tokens shorter than 32 characters client-side). That is the intended direction —
   the patient sees a page — but it is a visible change and is stated here rather than discovered later.
3. No `next start` was run. `.clinerules` §9 forbids spinning up servers unrequested, and the compiled manifest is the
   stronger local artefact: it is the routing table the server would read.
4. **Why a page could be shadowed at all** — worth writing down because the rule looked harmless. Next resolves a
   request in the order: `beforeFiles` rewrites → the filesystem and **static** pages → `afterFiles` rewrites →
   **dynamic** routes. `pages/track/[token].js` is dynamic, so a rewrite matching `/track/<token>` ran *before* it and
   won; that is why `/queue-display/a/b` (dynamic, no matching rule) answered `200 text/html` while `/track/x` answered
   uvicorn's `404`. Removing the rule restores the page, and the new page-route invariant keeps any future rewrite from
   reaching a dynamic page again.

**What O-4 must decide, exactly.** (a) commit the two untracked migrations (`f2c8d1a4b907`, `b8e4c1a7d930`) and this
fix; (b) rebuild the frontend image on the host from that commit; (c) run `alembic upgrade` to a **named** revision, not
`head`; (d) restart the affected services; (e) re-run `_tools/amsdp_live_readonly_check.py` expecting `/track/x` to move
from `absent (404)` to `served (200)` and assertion 4 to pass; (f) a phone-side scan of a printed slip's QR. None of
these was done, and none will be without that approval.

**Superseded in part by §40 (2026-11-30).** The items above were the O-3 report's first formulation. §40 keeps (b)–(f)
but splits the decision: the migrations are **not** required to deploy this fix, and the phone step (f) has an
additional, independent prerequisite (finding **F-5**: the QR encodes `http://localhost:3100`). The reason for naming the
revision is `head` being a moving target — **not** a multi-headed graph, which this tree does not have (§40.2).

<!-- §39 appended 2026-11-30. §1–§38 preserved. -->

## §40. O-4 deployment readiness — assessed, not executed (2026-11-30)

**Task:** prepare the O-4 decision without executing any part of it. **Nothing was staged, committed, pushed, built,
migrated, restarted or written on the host; no database was read.** Deliverable:
`docs/deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` (43,480 B / 592 lines, SHA-256
`9D22DC97654E66C6059039C46E2B7AFF0E849A660EB2283879155F3C6832C80B`), registered in the docs index as **Revision 90**.

**§40.1 The decision splits in two.**

| Option | Contents | Database | Closes |
|---|---|---|---|
| **O-4a** (recommended) | commit **2** frontend files → rebuild the `frontend` image → recreate that container | untouched | F-2 becomes observable |
| **O-4b** (separate) | additionally commit the 2 migrations **and** their consumer code, back up, `alembic upgrade b8e4c1a7d930`, rebuild backends | **changed** | F-1; makes MP-09/MP-13 verifiable |

The migrations are **not** required by O-4a: the tracking journey reads `tracking_tokens` and `tracking_rate_buckets`,
and the latter is created *at* the deployed `e1b7c4a9d236`. The seven pending columns (`queue_entries.priority_*`,
`appointments.is_overbook` / `overbook_reason`) are read by nothing in that journey.

**§40.2 The graph has one head — the "two-headed" phrasing is withdrawn.** 21 revision files parsed offline by two
independent readers: one base `5f3fce6757cf`, **one head `b8e4c1a7d930`**, one merge revision `a9c4e1f7b2d8`
(parents `b3d7e91f6a24` + `f8a2b3c4d5e6`), no dangling parents. The deployed `e1b7c4a9d236` → `f2c8d1a4b907` →
`b8e4c1a7d930` tail is linear. Two mechanisms explain the false reading: the *historical* two-head state narrated in
`a7c3f19d2b64`'s docstring (corrected 2026-11-22 by reparenting), and a parser that captures only the first line of
`a9c4e1f7b2d8`'s two-line `down_revision` tuple — which is precisely what the first enumerator in this session did,
reporting heads `b8e4c1a7d930` and `f8a2b3c4d5e6` until the parse was fixed. **Named target: `b8e4c1a7d930`** (or
`f2c8d1a4b907` for the smaller step); `head` is **not** proposed — because it moves, not because it is ambiguous here.

**§40.3 New finding F-5 — the printed QR encodes `localhost`.** `backend/common/tracking_tokens.py:34` defaults the
public base URL to `http://localhost:3100`; the host `.env` does not set `AMSDP_PUBLIC_BASE_URL`, and neither Compose
file nor `.env.example` declares it, so the appointment container cannot receive a LAN URL as configured. Every slip
therefore encodes `localhost` and a phone scan cannot work **even after F-2 is fixed**. The phone step is **blocked**,
not failed. Fixing it is a Compose/env change — outside every approval granted so far, and a decision of its own (F-5a).

**§40.4 A latent rebuild hazard.** `frontend/Dockerfile` runs `npm install`, then `COPY . .`, and there is no
`frontend/.dockerignore`; the host has `frontend/node_modules` (100 packages, `next` 14.2.35, mtime 2026-11-16). A rebuild
overlays host state onto the image, so it is not reproducible from the commit. Versions agree today (host, container and
committed lockfile are all 14.2.35), so the hazard is latent; building from `git archive` of the commit avoids it.

**§40.5 Figures corrected here.** The O-3 diffstat is `+8/−2` and `+67/−10` (not `+10/−2` / `+77/−12`); the tree is
**33 modified / 148 untracked** (147 before this brief existed; split 14/14/4/1 and 37/26/76/9). Test and build numbers
in §39 stand unchanged — they were measured, these two were carried.

**§40.6 Host state (read-only, over SSH).** `hackathon-mvp` @ `32ae59a`; dirty = **2**, both untracked documents;
`frontend/next.config.js` **unmodified**; **19** migration files; image `amsdp-frontend:latest` / `b00a1aaadf6a`
(2 days old); buildId `Pk4biChrNDCE7MirGh61l`; 485 G free. A `git pull --ff-only` is therefore clean, and the fix is
genuinely absent from the host.

**§40.7 Statuses.** F-2 stays **IMPLEMENTED + TESTED**, **not VERIFIED**, **not ACCEPTED**. O-4 is **unapproved**.
F-1 and **F-5** are open.

<!-- §40 appended 2026-11-30. §1–§39 preserved. -->



## §41. F-5a prepared — the public tracking base URL, verified as configuration and left unapplied (2026-11-30)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-PREPARATION-2026-11-30`. Preparation and verification only: no host
`.env` change, no Compose edit, no container touched, no QR printed, no database access, nothing staged. Report:
`docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` (27,463 B / 388 lines, SHA-256
`0DD75559CBAE571A80FE19F9E7DE106DA46FDE6232E764E3C96BD2138D8BDBC9`), docs index **Revision 91**.

**§41.1 The file named in the task does not exist.** `backend/appointment/tracking_tokens.py` is not in the tree; the
module is `backend/common/tracking_tokens.py` (`:32-34` default, `:41-44` `public_base_url()`, `:57-63` `tracking_url()`).
`backend/appointment/tracking.py` consumes it (`:186` the returned URL, `:338` the QR payload).

**§41.2 The blast radius is one service.** `backend/queuing/slip.py:294-299` builds a **relative** `qr_url`
(`/api/v1/track/<raw>/qr`) and reads no base URL (0 occurrences), so the slip, the board and the phone page follow
whatever host the browser used. Only `appointment` needs the setting — and no frontend build parses it either
(`NEXT_PUBLIC*` occurs nowhere in `frontend/`).

**§41.3 `.env` alone changes nothing.** Compose uses `.env` for interpolation only; a container receives what its
service declares. `x-backend-env` (`docker-compose.yml:27-33`) forwards exactly two keys, so the variable is invisible
to the container today. Host `.env` (names only): 7 keys, 0 matches. The minimum change is therefore **two** parts: a
per-service `environment:` block on `appointment` (merge with `<<: *backend-env`, value
`${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}`) and one `.env` line; `.env.example` gets a commented entry.

**§41.4 Recreate, never rebuild — and never `restart`.** The value is read at call time, so no image changes; but a
changed `environment:` requires **recreation** (`docker compose up -d --no-deps appointment`). `docker restart` returns
the container with the old environment, which looks exactly like a failed change.

**§41.5 What was verified, and how.** The candidate Compose was built **outside** the repository and parsed by the
host's Compose **2.40.3** (`config --no-interpolate`, so no DSN or signing key could be printed) and read back with
PyYAML: 10 services, `services_with_var: ['appointment']`, both inherited keys preserved, queuing unchanged; the same
through the demo overlay (1 occurrence). URL formation is **TESTED**: 5 new tests in
`backend/tests/test_wave3_qr_workflow.py` (section §1b, lines 117–201), **28 → 33 passed**; a mutation plugin outside
the repository (deleted afterwards) made 3 of them fail, proving they are not tautological — the product file was
**not** edited, because it already carries uncommitted work. That test file is **untracked** in this tree (`??`), so a
commit that stages only the O-4 files would leave the new tests behind — recorded as a commit-plan constraint.

**§41.6 Statuses.** F-5a is **prepared**; F-5 stays **open** and is **not VERIFIED** until a phone opens a slip printed
after the change (V6, which also needs O-4a). The two placement options, the approval ladder **A-1…A-8** and the
`already_issued` reprint trap are in the report. Nothing in O-4's decisions is promoted by this section.

<!-- §41 appended 2026-11-30. §1–§40 preserved. -->


## §42. F-5a applied — configuration live and verified on the host; the phone journey still open (2026-11-30)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-APPLICATION-2026-11-30`, under Product Owner approval **A-1…A-5** only
(Option A per-service; Compose change on Ubuntu; one `.env` line; recreate `appointment`; read-only V1–V3). Record:
`docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` **§14** (the report is now 46,296 B / 636 lines,
SHA-256 `312E2A1C8FE3B126D11A7D3933F4EB31739A0551AE86260E2C62AEF5BE34104D`), docs index **Revision 92**.

**§42.1 Gate check, not skipped.** Before acting, the live configuration was compared with the reviewed proposal: the
appointment block was the expected `environment: *backend-env` at line 129, and the host Compose file is the **same
content** as the reviewed Windows copy — host `b1675b23…` (6,244 B, LF); Windows 6,416 B CRLF, which hashes to the same
`b1675b23…` and 6,244 B with `\r` removed (172 lines ⇒ 172 extra CR bytes). Raw-hash difference explained and dismissed as
line endings. Stack before: **10/10 healthy**, Compose `2.40.3`. Host `.env`: 7 keys, **no** `AMSDP_PUBLIC_BASE_URL`.

**§42.2 What changed, exactly.** (1) `docker-compose.yml`: **one hunk**, line 129, `+6/−1` — the `environment:` mapping
with three comments, `<<: *backend-env`, and `AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}`;
`b1675b23…` 6,244 B → `d0b13741…` 6,553 B. (2) Host `.env`: one appended line
`AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100`; proved to be the **only** change because `head -n -1 .env` hashes to
the pre-change `72a5f08a…` (469 → 518 B, 11 → 12 lines, file now `b3c0e350…`). (3) `docker compose config --quiet` OK;
resolved model 10 services, key **once**, on `appointment`.

**§42.3 Recreated one container, changed no image.** `docker compose up -d --no-deps appointment` →
`Recreate / Recreated / Starting / Started`. **No** `--build`, **no** `docker restart`. Image ID identical before and after
(`sha256:9638b121…`), container `325b9f0c…` → `ff0c6e86…`, restarts `0`, `Up (healthy)`.

**§42.4 V1–V3 (read-only).** **V1 PASS** `printenv AMSDP_PUBLIC_BASE_URL` → `http://192.168.68.108:3100`.
**V2 PASS** in-container `_tracking_url('X'*43)` → `http://192.168.68.108:3100/track/XXX…`, no `localhost`; the unset
fallback and `rstrip("/")` behaviour shown **in-process only**. **V3 PASS (reachability)** from the Windows LAN client:
`/` = `200 text/html`, `/track/` = `308` → `/track`, `/track/<43 synthetic X>` = `404 application/json`,
**`server: uvicorn`** — the page route is still the frontend rewrite, which is **O-4a's** gap, not an F-5a failure.
Health afterwards: `health/ready` `200`, 0 `error|traceback` lines in 10 min, other nine services untouched.

**§42.5 A correction the preparation could not have made.** The §9 V2 command
(`from common.tracking_tokens import tracking_url`) **fails in the container**: the running image carries the **committed**
51-line module, which has no `public_base_url`/`tracking_url`; those live only in the **uncommitted Windows working tree**.
The deployed path is `backend/appointment/tracking.py:96-100::_tracking_url()`, which also reads the variable at call time.
Both satisfy F-5a, but the code the tests cover and the code the container runs are different files (**O-F5a-9**). The §9
row was left unrewritten, superseded by report §14.5.

**§42.6 Rollback, recorded before acting.** `/home/shomonrobie/f5a_rollback` (mode `700`, outside the repo):
`docker-compose.yml.f5a-bak` (`b1675b23…`), `dotenv.f5a-bak` (`72a5f08a…`, mode `600` — delete once accepted), plus the
pre-recreation container identity.

**§42.7 Statuses.** F-5a configuration: **IMPLEMENTED + applied + VERIFIED (V1–V3)**, **not ACCEPTED**. **F-5 stays
OPEN** — the phone journey is unrun: V4/V5 are business writes (A-6 not given), V6/V7 need O-4a and a physical scan (A-7).
New open items **O-F5a-5** (demo project still falls back to `localhost`), **O-F5a-6** (the change exists only on the host;
the Windows copy is deliberately unapplied and must be committed from the tree that carries it), **O-F5a-7** (host repo now
`M docker-compose.yml`; 3 pre-existing untracked entries untouched), **O-F5a-8** (stale `..env.swp` could silently revert
`.env` if recovered), **O-F5a-9** (two URL implementations must converge). Nothing in O-4 is promoted.

<!-- §42 appended 2026-11-30. §1–§41 preserved. -->

## §43. O-F5a-9 resolved in code — one URL builder, one reader; deployment convergence still open (2026-11-30)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-CONSOLIDATION-2026-11-30`. Inspect both URL implementations, choose one
authority, prepare the smallest safe consolidation, pin it with database-free tests, and state what deployment parity
requires. Record: `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` **§15** (the report is now
64,798 B / 877 lines, SHA-256 `92313D84F6F0A58DC8F50B5CB461569CABEF2B697C8EE74D31BAF0D0C56D185E`), docs index
**Revision 93**. **No host change, no `docker compose` verb, no rebuild or recreate, no database access, no business data,
nothing staged, committed or pushed.**

**§43.1 Root cause — a refactor in flight, not a defect in either file.** At `HEAD` (`32ae59a`, the code in the running
image) `backend/appointment/tracking.py:96-100` read `AMSDP_PUBLIC_BASE_URL` itself — `rstrip("/")`, fallback
`http://localhost:3100`, `f"{base}/track/{raw_token}"` — and `tracking_qr` (`:263`) encoded `_tracking_url(token)` (`:278`)
with an inline `qrcode.QRCode`. The **uncommitted** Windows tree carries the W3.2/W3.3 extraction into
`backend/common/tracking_tokens.py` (`DEFAULT_PUBLIC_BASE_URL` `:34`, `public_base_url()` `:41`, `tracking_url()` `:69`).
Two implementations existed in **different places**: one committed and in the image, one uncommitted and covered by tests.
It surfaced only because §9's V2 command imported a name the image does not carry (§14.5). The extraction is the right
change — the staff token slip needs the *same* QR target — it simply had not been committed when F-5a was applied.

**§43.2 Authority: `common/tracking_tokens` — and not because of the better name.** Five verified reasons: (1) that module
has **0** service imports (measured) and imports only `.models`, so reversing the edge — making `appointment` authoritative
for `queuing/slip.py` — would create service-to-service coupling, the exact cycle `common/` exists to prevent; (2) the slip
already imports the same module for issuance (`existing_token_status`, `issue_tracking_token_row`), so URL formation belongs
beside token lifecycle, not beside one service's routes; (3) the tree had already decided — `_tracking_url` delegates and its
docstring names the shared builder; (4) `test_wave3_qr_workflow.py` §1b and `test_queue_slip.py:300-309` target it;
(5) the HTTP surface (`TrackingCreateResponse.tracking_url`, the QR payload) is unchanged.

**§43.3 Equivalence, then one expression changed.** Unset, `""`, `"/"`, configured, `//`, and a reverse-proxy path prefix all
produce identical strings under both rules. The single divergence was a **whitespace-only** value: the old rule emitted
`"   /track/<token>"` — a URL no phone can open. So `public_base_url()` gained `.strip()` before `.rstrip("/")` and a
docstring stating the single-reader invariant; **one expression, one docstring, nothing else.** Trailing-slash handling is
preserved (`rstrip("/")` strips only slashes, so a path prefix survives), token semantics and QR payload format untouched.
The delegation itself (`return tracking_url(raw_token)`; `qr_png(tracking_url(token))`) was already in the working tree from
W3 and is **ratified**, not rewritten. No stale imports: `os` is still used at `:302` for `AMSDP_AVG_SERVICE_MINUTES`, and
`_tracking_url` is kept deliberately as the seam §14.4 V2 was verified through. `hashlib`/`hmac`/`secrets`/
`generate_raw_token`/`Patient` were already gone.

**§43.4 Tests — four added; two modules run; no PostgreSQL.** `tests/test_wave3_qr_workflow.py` §1c: (1) a scan of every
`.py` outside the test trees proves the files mentioning `AMSDP_PUBLIC_BASE_URL` are exactly `{"common/tracking_tokens.py"}`;
(2) the service module has no variable read, no `localhost:3100`, no hand-built f-string, and does delegate; (3) the deployed
seam and the shared builder agree across **8** environment states; (4) the URL is base + `/track/` + token, nothing else.
**37 passed in 1.15 s** (was 33); `tests/test_queue_slip.py` **35 passed in 1.31 s** (in-process `sqlite://` only — no app
database, no container). Both guards were proved non-tautological: the `HEAD` text fails tests 1–2 (1 occurrence of the
variable, 1 of its own f-string), and replaying the superseded rule over the parity table yields **1 mismatch, the
whitespace-only case**. DB-backed modules remain **unexecuted** (§13.5).

**§43.5 Deployment parity — not a two-file commit.** Every `common.*` import of `appointment/tracking.py` was resolved against
`HEAD` with `git cat-file -e`: `common/qr.py`, `common/pii.py`, `common/queue_view.py` are **untracked and absent at `HEAD`**,
so an image built from the two tracking files alone **cannot import**. Coherent set: `common/tracking_tokens.py` (M),
`appointment/tracking.py` (M), `common/qr.py` (??), `common/pii.py` (??), `common/queue_view.py` (??), `common/queue_tokens.py`
(M), `common/models.py` (M), `appointment/main.py` (M), `queuing/slip.py` (??), `tests/test_wave3_qr_workflow.py` (??),
`tests/test_queue_slip.py` (??). Post-deployment proof is specified read-only in report §15.6 — the §9 import command
succeeding **is** the parity evidence — and the environment half remains §14's Compose block plus `.env` line.

**§43.6 Boundaries and items recorded, not implemented.** No `.env` or Compose edit, no container verb, no rebuild, no
migration, no database read or write, no appointment/token/queue entry/slip created, nothing staged/committed/pushed, host
repository untouched (`M docker-compose.yml` from §42 intact). **O-F5a-5** (demo project still falls back to `localhost`),
**O-F5a-6** (host-only Compose change; Windows copy deliberately unapplied), **O-F5a-7** (uncommitted host configuration) and
**O-F5a-8** (stale `..env.swp`) — recorded, deliberately **not** implemented; the demo deployment config was not changed and
the swap file was not deleted.

**§43.7 Statuses.** **O-F5a-9 code half: RESOLVED — IMPLEMENTED + TESTED** (single reader, parity tests, mutation-proven).
**Deployment half: OPEN** — needs the coherent commit (§43.5) and a rebuild, neither authorised, so neither done; the
container still runs `HEAD`'s inline rule, equivalent for every non-whitespace state. F-5a stays **IMPLEMENTED + applied +
VERIFIED (V1–V3)** and is **not ACCEPTED**; adding tests does not verify the phone journey. **F-5 stays OPEN**; V4/V5 await
**A-6** (business writes), V6/V7 await **A-7** plus **O-4a** (frontend image). Nothing in O-4 is promoted.

<!-- §43 appended 2026-11-30. §1–§42 preserved. -->

## §44. Git publication — the wave 1–6 backlog committed and pushed (2026-11-30)

**Task:** `AMSDP-GIT-PUBLICATION-2026-11-30`, under the owner clarification of 2026-11-30 now recorded as `.clinerules`
**§14**: Cline on the Windows workstation is the sole contributor and may stage, commit and push completed, tested work
without per-commit permission. **Publication only** — no database, no migration, no deployment, no configuration change.

**§44.1 What the working tree actually held.** At `32ae59a` (2026-11-27) it carried **142** porcelain entries — the wave
1–6 implementation (~1,840 added backend lines) plus its reports — all uncommitted. The blocker was never testability; it
was push authority (MP-33).

**§44.2 A per-package split was impossible, and why.** The packages do not occupy disjoint files. `queuing/main.py` carries
the slip route (W3.2), the priority route (W5.1) **and** the doctor-name announcement wiring (2026-11-30) in one file;
`common/models.py` carries the priority **and** overbooking columns together; `_entry_to_dict` takes the announcement
policy in every caller. Any hunk-level split would have produced a commit whose tree cannot import — a fake boundary.
Published instead as the **smallest import-closed layers**, each message enumerating every package it contains (`.clinerules`
§14.2).

**§44.3 The three commits, verified on the remote.** Fast-forward, no force, no rewrite:

| # | SHA | Layer | Files | Diff |
|---|---|---|---|---|
| 1 | `4f1c18b` | backend: tokens, slip/QR, priority, overbooking, attendance/cancellation, report export, voice packs, announcements, seed, migrations, tests | 51 | +15,610 / −151 |
| 2 | `f0268e8` | frontend: slip page, walk-in/queue settings, priority, refusals, schedule blocks, mobile policy, report export, voice packs, announcement control, i18n, tests | 40 | +6,923 / −39 |
| 3 | `f5a5471` | docs + governance: `.clinerules` §13/§14, index Revisions 1–93, register §1–§43, wave 1–8 reports, plans, testing records, operations, assets, `_tools`, `docs/chatgpt` | 83 | +17,632 / −13 |

`git push origin hackathon-mvp` → `32ae59a..f5a5471`. **Verified:** `git rev-parse HEAD` = `git ls-remote` =
`f5a5471d9954ea97f9acf20541d13d4abd42d366`, `rev-list --count origin/hackathon-mvp..HEAD` = **0**.

The registry update that first carried this section was itself published as `97097e9` (`f5a5471..97097e9`) — a
documentation commit only. Later documentation commits do not change what §44 records.

**§44.4 Verification actually run before committing.** Backend: **190 passed** across the seven database-free modules
(`test_queue_slip`, `test_token_numbering`, `test_wave2_seat_allocation`, `test_wave3_queue_lifecycle`,
`test_wave3_qr_workflow`, `test_synthetic_scenario_plan`, `test_synthetic_scenario_writer`). Frontend: **712 tests, 710
passed, 0 failed, 2 skipped**. Import closure: `appointment.main`, `queuing.main`, `organization.main`, `queuing.slip`,
`common.tracking_tokens/qr/pii/queue_view` → `IMPORT_OK`, no connection attempted. **Not verified:** every
PostgreSQL-backed module stays **unexecuted** (no approved test database, §13.5) — reported unexecuted, never as passing.

**§44.5 Exclusions and hazards.** The eight `.tmp_*.txt` scratch files at the repository root were **not** staged; they
remain untracked and are **not** gitignored, and `.tmp_pat.txt` is a 2.4 KB file whose name suggests a personal access
token — **never read, never committed**, and its removal (or a `.gitignore` entry) is recommended to the Product Owner as
an open item. No `.env`, credential, key or swap file was staged. Deferred work (F-03, OA-8/B-2, O-4a, `docs/chatgpt`
placement) was **published as documents only** — no deferral was closed.

**§44.6 What publishing did not fix.** Committing closes MP-33's push blocker; it closes **nothing** in F-5a or O-F5a-9.
The host still runs an image built at `32ae59a`, so the container's code is **older** than the branch tip
(`common/tracking_tokens.public_base_url` exists in the repository but not in the image). Converging them needs a rebuild —
a deployment act that `.clinerules` §14.3 does **not** authorise — so **O-F5a-9's deployment half stays OPEN** and F-5
stays **OPEN**. `docker-compose.yml` on Windows is still deliberately unapplied (**O-F5a-6**): the change lives only on the
host, so the host repository will keep showing `M docker-compose.yml` until that item is decided.

<!-- §44 appended 2026-11-30. §1–§43 preserved. -->

---

## §45 — F-5a / O-F5a-9 / O-3 deployment executed, 2026-11-30

**§45.1 Authority.** Product Owner execution order of 2026-11-30, "Deploy AMSDP Tracking Journey — F-5a + O-3":
rebuild and recreate **`appointment` and `frontend` only**, converge the appointment image (O-F5a-9), verify the
O-3 routing, run the live read-only probe, and touch nothing else. `.clinerules` §14 publishes the code,
§13 governs host access. No database act, no migration, no business write.

**§45.2 Published.**

| # | SHA | Package | Files | Range |
|---|---|---|---|---|
| 1 | `7f1eaf0` | Compose reconcile of the host-only F-5a edit + `backend/tests/test_deploy_config.py` | 2 (+187/−1) | `d14d10a..7f1eaf0` |
| 2 | `37b4dba` | `backend/appointment/cancellation.py` dual-mode import (I-1) + `backend/tests/test_service_import_modes.py` | 2 (+96/−1) | `7f1eaf0..37b4dba` |

Both pushed to `origin/hackathon-mvp`; `git rev-parse HEAD` = `git ls-remote` = `37b4dbab9a2573f2a58b2b64b3f4f4d04e2622ba` at
publication. Fast-forward only; no force, no amend, no rewrite. Staged by explicit path; staged diff reviewed; the
only `TOKEN` matches in the diff were the word in prose.

**§45.3 Host convergence — a recorded transport deviation.** The host's GitHub SSH auth is unavailable in a batch
session (`Permission denied (publickey)`; keys present, no agent), so the published objects were carried as a
`git bundle` (verified complete) and fetched into `refs/remotes/origin/hackathon-mvp`. Identical objects ⇒ identical
SHAs ⇒ a genuine fast-forward: `32ae59a → 7f1eaf0 → 37b4dba`, both steps proven with `git merge-base --is-ancestor`.
The host's `M docker-compose.yml` was discarded only after proving **blob equality** (`7ff039b5…` on host, on
Windows, and in the incoming commit) — the content survives in the commit, so nothing was lost. The host's **two**
pre-existing untracked documents (earlier recorded as three) were checked against the incoming tree — no path
collision — and left untouched. Host tree after: clean apart from those two files; `HEAD` = `37b4dba`.

**§45.4 Images.** Built from a clean `git worktree` at the exact commit (no `.dockerignore` exists, and the working
tree held 312 MB `node_modules`, 60 MB `.next` and ≥5 `__pycache__` directories; the frontend context that reached
the daemon was 6.688 MB):

| Image | Source | ID |
|---|---|---|
| `amsdp-appointment:latest` | `37b4dba` | `sha256:6c367fc68367c78196b81ea8db3395a4de26c5d95512f86f3d018fd1fb89680a` |
| `amsdp-frontend:latest` | `7f1eaf0` (frontend files identical at `37b4dba`) | `sha256:342bdbc461fd382a2d090014a1de688cc8bf98a0f8c3fe0a36ff65a3a2c7ced6` |

Rollback recorded before touching anything: `amsdp-appointment:pre-f5a` = `9638b1215dc5`,
`amsdp-frontend:pre-f5a` = `b00a1aaadf6a`, containers `ff0c6e86fce3` / `612e51c98687`, both healthy.

**§45.5 Incident I-1 — the first image could not start; fixed, published, redeployed.** The appointment image from
`7f1eaf0` crash-looped: `ImportError: attempted relative import with no known parent package` at
`/app/cancellation.py:35` (`from .attendance import parse_hhmm`). The image flattens the service into `/app`, so
modules are top-level; the suite imports them as the `appointment` package. `main.py:40` and `reports.py:84`
already carry try-relative/except-absolute pairs — `cancellation.py` was the only deviation, so tests stayed green
while the image could not boot. Fixed in the convention already in use (no behaviour change), pinned by
`test_service_import_modes.py`, which imports the service flat in a subprocess; **proven discriminating** — run
against the pre-fix file it reproduces the exact `ImportError`. Redeployed from `37b4dba` → healthy.
`appointment` was unhealthy `12:21:18Z → 12:24:49Z`; `frontend` was unaffected; rollback images were not needed.

**§45.6 Verification actually run.** Pre-serving: appointment imports flat (`import main`); `public_base_url`/
`tracking_url` present; **one** reader (`/app/common/tracking_tokens.py:55`); seam `/app/tracking.py:180-186`;
default `http://localhost:3100`, configured `http://192.168.68.108:3100`. Frontend: **22** rewrite rules in the
image = 22 in the tested config, no `/track` source, `/api/v1/track/:path*` present, `pages/track/[token].html`
compiled. Live: `tracking_url('a'×43)` = `http://192.168.68.108:3100/track/aaa…`, no `localhost`; `/` 200;
`/track/x` 200 Next.js HTML; `/api/v1/track/<token>` and `…/qr` answer `server: uvicorn` JSON (404 for a synthetic
token = routing proven); `alembic_version` `e1b7c4a9d236` before **and** after; the other eight services'
`StartedAt` byte-identical (`diff` empty). Probe `_tools/amsdp_live_readonly_check.py`: exit `1`, **one** finding
(F-1 schema drift, expected), `/track/x` **served** → **F-2 closed**. Tests: `test_deploy_config` 5 passed,
`test_service_import_modes` 2 passed, `next-config-rewrites` 12 pass/0 fail, DB-free backend subset **88 passed**;
`test_tracking_tokens.py`'s 17 database-backed tests **unexecuted** (§13.5).

**§45.7 What this closes — and what it does not.** **CLOSED:** O-F5a-9 deployment half (image from the tested tree),
O-F5a-6 (Compose change no longer host-only), O-F5a-7 (host configuration now committed, tree clean), F-2.
**VERIFIED:** O-3 in the deployed image; F-5a's URL generation inside the container. **STILL OPEN:** F-5 (printed
slip + physical phone scan — nine tokens are `active` but only `token_hash`/`token_prefix` are stored, so no raw
token can be recovered, and a fresh one is an unapproved business write under **A-6**); F-1 (two pending migrations,
deliberately unapplied); O-F5a-5 (demo project still `localhost`). **O-F5a-8** (`..env.swp`) was **not found** at
this read and was **not** removed by this task. **ACCEPTED:** nothing.

**§45.8 Boundaries.** No `.env` edit; no `docker-compose.demo.yml` edit; no migration, seed, reset, truncate, drop
or business write; read-only `SELECT`s only (`alembic_version`, `tracking_tokens` counts and column names); no
force-push, no rewrite, no destructive git verb; only `appointment` and `frontend` recreated. Scratch: bundles
`.tmp_f5a.bundle` / `.tmp_f5a2.bundle` at the Windows repository root and `/tmp/*.sh` + bundle copies on the host —
all disposable, none staged; the pre-existing `.tmp_*.txt` files remain untracked and unread.

**§45.9 Compliance.** Governance documents applied: `.clinerules` §§3, 7, 9, 11, 12, 13, 14; the Docs Index; this
register; the F-5a preparation record; the Wave 7 verification record. **No skill package is installed** (§5), none
claimed. Evidence written to: §16 of `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`,
§13 of `docs/testing/AMSDP_Wave7_Live_Readonly_Verification_Record_V1.0.md`, this §45, and Revision 95 of the Docs
Index — all appends to existing documents in their ratified folders; nothing moved or renamed, so no
migration-manifest entry arises.

## §46 — A-6 controlled token/slip test: stopped at candidate selection, zero writes (2026-11-30)

**§46.1 Authorised, and what happened.** The Product Owner granted **A-6** on 30 November 2026 for
one controlled synthetic appointment: issue one tracking/queue token, print its slip including the
QR, and scan it with a phone on the LAN. **Not executed — no eligible candidate exists, so the
order's §2 stop rule applied and nothing was written.**

**§46.2 Eligibility, read from the code.** The slip is queue-entry based only
(`backend/queuing/slip.py:333,352`); no appointment-level slip route exists in either service. It
needs (a) a queue entry, (b) linked to an appointment (`no_appointment`, `slip.py:115-116`), (c)
whose appointment holds no active token (`already_issued`, `slip.py:119-120`; "never replace an
active token", `common/tracking_tokens.py:106-108`).

**§46.3 Survey (read-only).** 11 queue entries; **1** appointment-linked; 12 token rows, **9
`active`**, all in `m9b-org`. The linked entry `30711903-…` (`T-M9B-DO-001`) points at appointment
`023e05ea-…155c`, which holds an active token from `2026-11-23 13:58:51Z` → `already_issued`. The
other ten entries have `appointment_id = NULL` → `no_appointment`. `demo-org-001` holds 48
token-free appointments (21 future) that could take a token, but **0** queue entries, and creating
one — the normal check-in, `backend/appointment/main.py:1783`, which allocates through
`allocate_daily_token` at `:1834` — is exactly the business write the order prohibits.

**§46.4 Why no token was minted anyway.** A standalone issuance
(`POST /api/v1/appointments/{id}/tracking-token`) would leave that appointment `already_issued`
permanently, because an active token is never replaced; a slip printed afterwards for the same
appointment would carry **no QR**. Minting before the owner chooses would destroy the test it was
meant to enable, so the write was not performed and **A-6 remains unconsumed**.

**§46.5 Writes: none.** Post-check identical to pre-check: **642** appointments, **11** queue
entries, **12** tokens (9 `active`), **20,497** audit rows, **0** `queue.slip_printed`. No login,
no writing HTTP request, no migration/seed/reset/drop, no deployment or restart, no `.env` or
Compose change. No patient column was queried and no credential was read.

**§46.6 Tests run in this task.** `backend/tests/test_queue_slip.py` — **35 passed** (SQLite
in-memory, database-free). The three decisive branches were run by name and pass:
`test_an_already_issued_token_is_never_replaced` (the state of the only linked entry),
`test_a_walk_in_slip_prints_the_token_alone` and `test_a_qr_is_issued_when_everything_lines_up`
(3 passed, 32 deselected). PostgreSQL-backed modules stay **unexecuted** (§13.5) and are not
claimed as passing.

**§46.7 Minimum additional approval — the owner's choice.** **A-6b** (recommended): check in
`demo-appt-2026-11-30-05` (2026-11-30 10:30, `CONFIRMED`, `demo-br-001` / `demo-dr-008`, 0 queue
entries, no active token) and print its slip with `issue_qr: true` — writes 1 queue entry, 1
`queue_sequences` counter, 1 appointment status transition, 1 token and 3 audit rows, and
exercises the full journey. **A-6c**: token plus a QR card from `/api/v1/track/{token}/qr` — no
queue entry, but no slip payload and no `queue.slip_printed` either. **A-6d**: revoke and re-issue
on the `m9b-org` appointment — **not recommended**, refused by design, and it would invalidate a
card already in a patient's hands. The physical scan is an owner act under every option.

**§46.8 Statuses.** **F-5: OPEN** (unchanged). **A-6: granted, not consumed** — no write occurred,
so the authorisation remains available for whichever option is approved. **F-1: OPEN, expected**
(two migrations deliberately unapplied). **O-F5a-5: OPEN.** **ACCEPTED: nothing.**

**§46.9 Boundaries and compliance.** `SELECT`-only database access over SSH; no patient column
queried; no credential or raw token read, stored or echoed; no destructive git verb; documentation
appended to three existing documents in their ratified folders (§11) plus the Docs Index
(Revision 96), so no migration-manifest entry arises. Governance applied: `.clinerules` §§2, 3, 7,
9, 11, 12, 13, 14; the Docs Index; this register §45 (predecessor); the F-5a record §16; Wave 7
§13. **No skill package is installed** (§5), none claimed.

<!-- §46 appended 2026-11-30. §1–§45 preserved. -->

## §47 - A-6b executed and refused by the deployment: check-in 503, slip route absent, zero writes (2026-11-30)

**§47.1 Authorisation.** Product Owner approval of **A-6b** (2026-11-30): use only
`demo-appt-2026-11-30-05`; treat its scheduled time as Bangladesh local time; follow the
normal check-in and slip-print workflow without bypassing business rules or altering the
time; make only the listed synthetic-data writes; print the slip and have the owner scan it
on a phone; **stop if the normal workflow refuses the operation and report the reason
without trying an alternative write**.

**§47.2 What was executed.** Authenticated as `receptionist` (`demo-org-001` /
`demo-br-001`, holds `appointment.check_in`, `appointment.modify`, `queue.view`). The first
login was **401** because my `.env` extraction produced the wrong byte string; a bcrypt
comparison inside the `identity` container (values by stdin, only variable names printed)
identified the correct value, and the corrected login returned **200**. Then
`POST /api/v1/appointments/demo-appt-2026-11-30-05/check-in` with
`{"status":"CHECKED_IN"}` returned **503**
`{"detail":"check-in could not be completed ... the appointment and the queue were left
unchanged"}`. The service log gives the cause:
`psycopg2.errors.UndefinedColumn: column appointments.is_overbook does not exist`, raised at
`/app/main.py:1807 check_in_appointment` -> `/app/main.py:910 _scoped_write_appointment`.
A read-only `GET /api/v1/appointments?date=2026-11-30` by the same actor also returns
**500**, so this is not specific to check-in. A read-only slip preview for an in-scope entry
returned **404 `{"detail":"Not Found"}`** - FastAPI's route-not-found, not
`_scoped_entry_or_404`'s `"queue entry not found"` - and introspection of the deployed
queuing image confirms it: **13 routes, no `/slip` route, no `priority` route, no `slip.py`
in `/app`**.

**§47.3 Writes: none.** Post-check identical to pre-check: **642** appointments, **11**
queue entries (**0** for the approved appointment), **12** tokens / **9** `active` (**0** for
it), **20,497** audit rows, **0** `queue.slip_printed`, **68** `queue_sequences`; the
appointment remains **`CONFIRMED`** at `10:30`, `demo-br-001`, `demo-dr-008`. No migration,
seed, reset, drop, deployment, restart, password reset, `.env` or Compose change. The only
side effects were four authentication requests (one 401 from my own extraction error, three
200s) and two read-only `GET`s. A-6b therefore remains **unconsumed** and directly
re-runnable.

**§47.4 Root cause - two independent deployment-parity defects.** (a) The live database is
at `alembic_version = e1b7c4a9d236`, so the revisions published in commit `4f1c18b` are
unapplied: `appointments.is_overbook` and the five `queue_entries.priority_*` columns do not
exist. The appointment image was **rebuilt after** that commit (about an hour before the
run), so its models select a column the schema lacks - and because SQLAlchemy selects every
mapped column, **every** authenticated appointment read and write fails, not just the
overbooking feature. (b) The queuing image is from **2026-11-26 22:03 +06** and predates the
slip feature entirely, so the printed slip and its QR **do not exist** on this deployment;
the order's final two steps would have failed even if check-in had succeeded.
**F-1 is escalated from "expected" to BLOCKING**: the unapplied migrations were treated as
inert, and they are not.

**§47.5 Not claimed.** The slip payload, the printed QR, the phone scan, the
`queue.slip_printed` audit row and the tracking page are **not** verified. **F-5 stays
OPEN.** No test module was executed in this task; the PostgreSQL-backed suites stay
unexecuted (§13.5). **ACCEPTED: nothing.**

**§47.6 The unblocking set (owner approval required, §13.5 / §14.3).** (1) Back up `amsdp`
and apply `f2c8d1a4b907` -> `b8e4c1a7d930` so `alembic_version` equals `alembic heads`;
note that `f2c8d1a4b907`'s docstring records a deliberate decision not to apply it to any
deployment database, and reversing that decision is a Product Owner act. (2) Rebuild and
recreate `queuing` - a rebuild, not a restart, because code is baked into the images.
(3) Re-run A-6b unchanged. **Recommended gate:** a deployment is not done until
`alembic heads` equals the database's `alembic_version` and every service whose code changed
in the deployed commit has been rebuilt after it. Both halves failed here.

**§47.7 Statuses.** **A-6b: attempted, zero writes, unconsumed.** **F-5: OPEN.** **F-1:
OPEN and BLOCKING.** **O-F5a-5: OPEN.** Deployment parity: **FAILED**. **ACCEPTED:
nothing.**

**§47.8 Records and compliance.** Full record:
`docs/implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md`; cross-reference
§18 of `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`; Docs Index
**Revision 97**. `.clinerules` §§2, 3, 7, 9, 11, 12, 13, 14 applied; **no skill package
installed** (§5), none claimed. Secrets (demo password, JWT) stayed in host-side variables
and 0600 files and were never printed, logged or committed; every SQL statement was a
`SELECT`. No file moved or renamed, so no migration-manifest entry arises.

**§47.9 Publication.** Committed as **`56cd311`** ("docs(implementation): A-6b attempted and
refused by the deployment, zero writes") and pushed to `origin/hackathon-mvp`
(`fa9b6df..56cd311`); `git ls-remote origin hackathon-mvp` returns
`56cd3114c3c7d0e810ac14200a5aba1cd7bb822d`, equal to local `HEAD`. Four files, `+444/-2`: this
register, the F-5a preparation record (§18), the Docs Index (Revision 97 and two table rows) and
the new report. Eight pre-existing untracked `.tmp_*.txt` scratch files at the repository root
were deliberately **not** staged (§14.2); they are not part of this work package.

<!-- §47 appended 2026-11-30. §1–§46 preserved. -->

## §48 — F-1 migration and queuing redeploy remediation, A-6b re-run (2026-11-30)

**§48.1 Authority and scope.** Product Owner decision of 2026-11-30 authorised the unblocking set
§47.6 named: back up `amsdp`, apply `f2c8d1a4b907` -> `b8e4c1a7d930`, rebuild and recreate `queuing`,
and re-run A-6b unchanged against `demo-appt-2026-11-30-05`. Record:
`docs/implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md`.
No other container was recreated, no `.env` or Compose change was made, nothing was seeded, reset,
dropped or truncated.

**§48.2 Backup, and proof it restores.** `backups/amsdp_amsdp_20261130-194254.sql.gz`,
**1,707,414 B**, SHA-256
`9e8974911f307906bb396befa07d798f1b20fd731d2e6887e130fd64244bdff5`, `gzip -t` OK. Restored with
`_tools/pg_restore_test.sh` into a throwaway database: **34 tables**, every count equal to the live
pre-state, `alembic_version = e1b7c4a9d236`, connectivity probe OK, throwaway dropped by the script.

**§48.3 Migration, the §47.6 gate's first half.** `alembic heads` returned a single head before the act,
so exactly two revisions were pending. `alembic upgrade head` reported
`e1b7c4a9d236 -> f2c8d1a4b907 add_queue_entry_priority` then
`f2c8d1a4b907 -> b8e4c1a7d930 add_appointment_overbooking`. A second run was a **no-op**, proving
idempotence. **`alembic current` = `alembic heads` = `b8e4c1a7d930`.** `information_schema` confirms
`appointments.is_overbook` (NOT NULL, default false), `appointments.overbook_reason`, and
`queue_entries.priority_level / _reason / _set_at / _set_by / _history`. Post-migration counts equal
pre-migration counts (642 appointments, 11 queue entries, 12 tokens / 9 active, 20,499 audit rows,
2,963 patients); `is_overbook = true` rows **0**, `priority_level <> 0` rows **0**.

**§48.4 Queuing rebuild, the second half.** Rollback tag **`amsdp-queuing:pre-a6b`** created on the
prior image `8bbaf0c2d7d8` (2026-11-26 22:03 +06). First rebuild **`744402976267`**: 16 OpenAPI paths
(was 13), `/api/v1/queue/{id}/slip`, `…/slip/print`, `…/priority` present, `/health/ready` 200,
anonymous `/slip` 401 (present, not missing). Built from host commit `ed7239f`, whose
`backend/queuing` tree `253c8dbe…` matched the published tip `72548bc` exactly. Container
`amsdp-queuing-1` recreated with `up -d --no-deps queuing` only.

**§48.5 A third defect, found by the rebuild.** Check-in returned **201** (F-1 fixed) but
`GET …/slip` returned **500**: `/app/slip.py:233` did `from .main import _scoped_entry_or_404`, which
raises `ImportError: attempted relative import with no known parent package` under the image's
`uvicorn main:app` top-level import. `queuing/recovery.py:79-82` already guards exactly this pattern;
`slip.py` was the single unguarded site, and the 35 green tests could not see it because they import
`queuing.slip`. Fixed in **`2392b20`** (`+28/−2`): the guarded dual-mode import plus one
source-contract regression test. `pytest tests/test_queue_slip.py` → **36 passed**; the guard fails
against the pre-fix source (mutation proof). Second rebuild **`6f19657f93ac`**;
`amsdp-queuing-1` Started `2026-11-30T13:50:15Z`, healthy; every other container unchanged
(nine at `06:25:43Z`, `appointment` `12:24:49Z`, `frontend` `12:20:30Z` — the latter two from the
earlier F-5a work, not this task).

**§48.6 A-6b, executed and measured.** Check-in **201** — entry
`6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0`, token `T-DEMO-D-001`, position 1, `waiting`. Slip preview
**200**; `slip/print` **200** with `audit_action=queue.slip_printed`, `print_count=1`,
`reprint=false`; QR PNG **200**, 677 B, signature verified; tracking page **200**. Through the deployed
`AMSDP_PUBLIC_BASE_URL` (`http://192.168.68.108:3100`): tracking page 200 (1,435 B), QR 200 with
**SHA-256 equal to the saved slip QR**, raw token **absent** from the page body. Database delta:
appointment `CONFIRMED` -> **`IN_QUEUE`** at its unchanged 10:30; queue entries 11 -> **12**; tokens
12/9 -> **13/10**; audit rows 20,499 -> **20,503** (+`appointment.status_change`, `queue.checkin`,
`pqt.token_issued`, `queue.slip_printed`, all `actor_role=receptionist`); appointments and patients
unchanged. The 20,499 baseline (not §47's 20,497) is explained: two `request.denied` rows at 13:25:49
and 13:26:18 are the refusals §47 recorded but did not count.

**§48.7 Statuses after §48.** **F-1: CLOSED** (verified by revision equality). **Deployment parity:
RESTORED** for this commit, with the caveat that the host tree is at `ed7239f` plus one file whose
blob hash equals `2392b20`'s — **O-F1-2**. **A-6b: executed**, everything up to the printed QR
verified. **F-5: OPEN** — the physical print and the phone scan are the Product Owner's acts.
**O-F5a-5: OPEN**, untouched. New: **O-F1-1** (organisations in `amsdp` that look like backend
test-suite residue — reported, not cleaned, because deletion is a database act outside this approval)
and **O-F1-2** (no GitHub credentials on the Ubuntu host). **ACCEPTED: nothing.**

**§48.8 Tests and compliance.** `backend/tests/test_queue_slip.py` **36 passed** (35 + the new guard).
No PostgreSQL-backed suite was executed; the run used a deliberately unreachable DSN so no test could
reach `amsdp` (§13.5). `.clinerules` §§2, 3, 7, 9, 11, 12, 13, 14 applied; **no skill package
installed** (§5), none claimed. Secrets: the demo password came from the host `.env`; the session token
and the tracking token were never printed, logged or committed — the report carries a token **prefix**
and lengths only. Every pre-run database statement was a `SELECT`; the audit trail was appended to,
never edited; the migration was forward-only and idempotent. No file moved, renamed or deleted — no
migration-manifest entry arises.

**§48.9 Publication.** Code fix committed as **`2392b20`** ("fix(queuing): resolve the queue-scope
helper in both launch modes"), pushed `72548bc..2392b20`; `git ls-remote origin hackathon-mvp` equals
local `HEAD`. The documentation act (this section, F-5a §19, the new report, A-6b Appendix A, Docs Index
Revision 98 and master-roadmap Appendix I) was then published as **`b888ca7`** ("docs: record the F-1
remediation, queuing redeploy and A-6b re-run"), pushed `2392b20..b888ca7`, with `git ls-remote origin
hackathon-mvp` again equal to local `HEAD` at the time of writing. Neither commit performs a database or
deployment act; the uncommitted-at-the-time working tree was six documentation files and nothing else.
This SHA is written back by a follow-up documentation commit, which cannot record its own hash.

<!-- §48 appended 2026-11-30. §1–§47 preserved. -->

## §49 — The owner's phone scan recorded for F-5: V6's rendering half VERIFIED, the print half still open (2026-11-30)

**§49.1 Task and authority.** Task `AMSDP-F5-OWNER-PHONE-SCAN-EVIDENCE-RECORD-2026-11-30`, executed on the
Product Owner's instruction to record the phone evidence they had obtained. Scope: **documentation only** — no
application code, database record, configuration, deployment or image. This section records; it does not
verify by agent action, and it accepts nothing.

**§49.2 The artefact, and the grade it can carry.** The Product Owner supplied a **phone screenshot** of the
public tracking page that a **scan of the generated QR** opened. The phone is a second, independent artefact
(`.clinerules` §7), so it settles V6's **rendering** half. Two limits are recorded with the grade, not after
it:

1. **The binary is not in this workspace.** `E:\amsdp`, `E:\Temp` and every user folder existing for this
   account were searched; no such image was written during the session window. The fields below are
   **owner-transcribed**; the agent has **not** opened the image, and no part of this section claims it did.
   → **O-F5-1** (§49.6).
2. **The scan medium is not asserted.** The QR existed both as the deployment's served PNG and as
   `E:\Temp\amsdp-a6b\qr-large.html` on the workstation screen. Paper was **not** stated, so the thermal print
   stays unverified.

**§49.3 What the screenshot shows (owner-transcribed).** Host `192.168.68.108`; queue token `T-DEMO-D-001`;
doctor **Dr. Rezaul Karim**; branch **Main Branch**; appointment **2026-11-30 10:30** Bangladesh local (UTC+6);
status **Waiting (কিউতে)**; **0** people ahead; estimate **≈ 0 minutes**.

**§49.4 Corroboration available to the agent.** The slip HTML the deployment rendered for entry
`6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0` (`E:\Temp\amsdp-a6b\a6b_slip_….html`) contains `T-DEMO-D-001` twice,
`Main Branch`, `Rezaul` and `10:30` — so the token on the phone identifies **the same queue entry §48 created**,
not a stale demo slip. That corroborates the *linkage*; it is not an inspection of the screenshot.

**§49.5 Statuses after this section — the three levels kept apart, as instructed.**

| Level | Status | Why |
|---|---|---|
| **1. QR scan → public tracking page renders** | **VERIFIED** (owner-supplied screenshot, owner-transcribed) | V5 and V6's rendering half: the page opened at the LAN host and rendered doctor, branch, date, time, status, ahead-count and the `≈` estimate |
| **2. Physical thermal printing** | **NOT VERIFIED** | no product of the printer was reported; `slip/print` **200** is a job accepted, never paper. VERIFIED only on the owner's separate confirmation that the slip was physically printed |
| **3. F-5 overall** | **still OPEN — narrowed to the print half** | F-5's claim is a phone opening a slip **printed after** the F-5a change (§41.6, §45.7; F-5a §14.7). One of its two owner steps now stands on evidence; the other does not |

Also recorded open rather than assumed: V6's `now serving` line and its "no patient identity anywhere" rule
(**not reported**), and V8 (an older slip still encodes `localhost`) — expected, untested. **O-F5a-5** remains
open and untouched (`docker-compose.demo.yml` still resolves to `localhost`), as do **O-F1-1** and **O-F1-2**
from §48.

**§49.6 Evidence handling, redaction, and the new open item.** A phone screenshot of this page almost certainly
shows the **raw tracking token** in its address bar; that token is a one-appointment bearer-style credential.
Only a **redacted** copy may be committed, at
`docs/images/f5-tracking-scan/f5-phone-tracking-scan-2026-11-30-redacted.png`, with its SHA-256 recorded in
F-5a §20.5. **No placeholder or reconstructed image is committed.** Documents cite the queue token by name
(`T-DEMO-D-001` — printed on the slip, not the secret) and never the raw tracking token, which is not
recoverable from the server anyway (only `token_hash`/`token_prefix` are stored). **O-F5-1 (new, open):** the
redacted copy is awaited from the Product Owner; until it arrives this evidence rests on transcription, and is
labelled that way everywhere it appears.

**§49.7 Where it is written.** F-5a preparation record **§20** (the full record); A-6b execution report
**Appendix A addendum**; the F-1 remediation report **§10.2**;
`docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` **§7.1**; this **§49**; Docs Index
**Revision 99**. All appends to existing documents in their ratified folders — nothing moved, renamed or
deleted, so no migration-manifest entry arises.

**§49.8 Compliance.** `.clinerules` §§2, 3, 6, 7, 11, 12, 14 applied; §13 not engaged (no database or host
access was needed or taken); **no skill package is installed** (§5), none claimed. Secrets: no raw tracking
token, JWT or password appears in any edit; the demo password was not needed. Tests: **none run and none
claimed** — this section changes no code, so §7's TESTED grade is not applicable to it; the phone artefact is
the only new evidence.

**§49.9 Publication.** This section, the five document edits and Docs Index Revision 99 were published as
**`2d65415`** ("docs: record the owner phone QR scan evidence for F-5"), pushed `fd59c4d..2d65415`, with
`git ls-remote origin hackathon-mvp` equal to local `HEAD` at the time of writing. This SHA is written back by a
follow-up documentation commit, which cannot record its own hash. **ACCEPTED: nothing.**


<!-- §49 appended 2026-11-30. §1–§48 preserved. -->

## §50 — 2026-11-30, F-5's print half deferred, and MP-33 turned from unobservable into measured

**§50.1 Task and authority.** `AMSDP-MP33-CI-AND-F5-DEFERRAL-2026-11-30`, on the Product Owner's
instruction of 30 November 2026: record the physical thermal print as **DEFERRED** (hardware unavailable)
without waiting for it, then resume the approved, unblocked roadmap — one coherent work package, tests run,
work published under `.clinerules` §§13–14, register and documentation updated with evidence-based statuses.
§1–§49 are preserved; nothing settled was reopened.

**§50.2 The F-5 deferral, and where it is written.** The owner's three levels are kept apart exactly as §49
left them, with level 2 reclassified by owner decision:

| Level | §49 | §50 |
|---|---|---|
| 1. QR scan → public tracking page renders | VERIFIED | **VERIFIED — unchanged** |
| 2. Physical thermal print of the slip | NOT VERIFIED, awaiting the owner | **DEFERRED** — the hardware is not available. Not a pass, not a failure, not a withdrawn criterion |
| 3. F-5 overall | OPEN, narrowed to the print half | **OPEN — partially verified** |

The criterion itself (§14.7 of the F-5a record: a phone opening a slip **printed after** the F-5a change) is
unchanged and unmet on present evidence, so **F-5 is not VERIFIED and not ACCEPTED**. The owner is not asked
again for a print confirmation while the printer is absent; the deferral replaces the repeated request.
Written in F-5a preparation record **§21** (the full statement), the A-6b report (**second addendum**), the
F-1 remediation report **§10.2**, the phone checklist **§7.1**, this section, and master roadmap
**Appendix J / Amendment A-7**. **O-F5-1** (redacted screenshot) is untouched and still open.

**§50.3 Why MP-33 was stuck, measured rather than assumed.** The plan's acceptance is *"a green run URL/log,
or a recorded BLOCKED"*. Two readings settled what was possible from this workstation:

| Channel | Anonymous result |
|---|---|
| `GET /repos/{owner}/{repo}/actions/runs`, `/jobs`, check-run `/annotations` | **readable** — run numbering, conclusions, step conclusions, annotations |
| `GET …/actions/runs/{id}/logs` | **403** — the job log needs an account |
| job page HTML | no log text (checked for `test session starts`, `short test summary`, `platform linux`: all absent) |
| check-run `output.title/summary/text` | `null` for Actions runs |

So a red pytest run had always been **unreadable here**, which is why every earlier window could only say
"red at step 6". The repository is public; nothing used or needed a credential.

"red at step 6". The repository is public; nothing used or needed a credential.

**§50.4 The five changes, each with the evidence that it worked.**

| # | Commit | Defect found | Fix | Evidence it worked |
|---|---|---|---|---|
| 1 | `4b3cf73` | CI failures were unreadable (§50.3) | `Run backend tests` tees pytest to a file; an `if: failure()` step republishes `FAILED`/`ERROR` ids as **public check-run annotations** plus a job summary. It cannot change a conclusion | the step ran in runs 55–58; a synthetic-log dry run produced the expected annotation and summary |
| 2 | `4b3cf73` | **Frontend job red on the CI runtime only.** Node 22.23.5: 712 tests, **3 failed, 22 cancelled**, every failure `cancelledByParent` — three test files had a **missing `});`**, so the rest of each file became un-awaited children. Node 24 finished them, which is why the local suite was green | insert the missing closer and remove the stray closer at EOF — **no assertion changed** | Node 22 after: 712 / **710 pass / 0 fail / 0 cancelled** / 2 skipped; Node 24 identical. Frontend job **success** in runs 55, 56, 57 — the first green frontend job in the programme |
| 3 | `972c9b8` | **Doctor-name policy accepted a coerced value.** Pydantic lax mode turned `"true"`, `"false"`, `"yes"`, `"on"`, `1` into `True` *before* the route's `_strict_flag` could refuse it, contradicting the documented "strictly a boolean, `422` otherwise" | `mode="before"` `field_validator` on all three request models (organization / branch / platform) | probe before → after: five coerced values REFUSED, `True`/`False`/`None`/`"inherit"` still accepted; module **24 → 42 passed**; run 56 lists **no** doctor-name id |
| 4 | `4a62990` | **Two routes demanded a field they ignore.** `no-show` and `cancel` declared `AppointmentStatusUpdate` (`status: str` required) but only read `reason`; the documented `{"reason": …}` body answered `422 body.status Field required` | a dedicated `AppointmentReasonRequest(reason, actor)` for both routes | attendance and doctor-name contract modules **85 passed**; run 57's attendance ids no longer carry that class |
| 5 | `719bd1c` | **A guard checked the wrong file on Linux.** `test_queue_slip.py` built its path with `__file__.replace("queuing\\slip.py", …)` — a Windows-only separator, so on Linux it read `slip.py` while asserting a property of `tracking.py` | `pathlib` path construction plus `read_text` | `tests/test_queue_slip.py` **36 passed**; the asserted string is at `appointment/tracking.py:186` |

Changes 3–5 are **behavioural corrections, not test relaxations**, and are recorded that way in the MP-33
report. The API suites that assert changes 3 and 4 had **never executed** before this window: the
doctor-name module produced 32 errors when its feature was written, because it needs PostgreSQL.

**§50.5 The runs, as measured (anonymous Actions API).**

| Run | SHA | Frontend | Backend | Named backend failures |
|---:|---|---|---|---|
| 54 | `af27a68` | failure (step 6) | cancelled (superseded) | unreadable |
| 55 | `4b3cf73` | **success** | failure | 3 ids visible before the 8 000-character cap — all doctor-name |
| 56 | `972c9b8` | **success** | failure | 20 ids — 11 attendance/cancellation, 9 overbooking; no doctor-name id |
| 57 | `4a62990` | **success** | failure | 21 ids — 9 overbooking, 6 attendance, 3 queue priority, 2 report export (errors), 1 queue slip |
| 58 | `719bd1c` | **success** | in flight when this section was written — its conclusion is recorded in the write-back commit | — |

Runs 47, 48, 50, 51 and 53 are `cancelled` by the workflow's own `concurrency: cancel-in-progress` when a
newer push supersedes them: design, not failure, and not counted anywhere.

**§50.6 What is still red, and what each family looks like.** Four families remain, all in the **backend**
job. They are **observations plus one hypothesis each, not diagnoses** — every one needs a database the suite
may write to, which §13.5 forbids here.

| Group | Ids (run 57) | Shape | Hypothesis, and the measurement that settles it |
|---|---|---|---|
| **G1 attendance / cancellation** | 6, all `tests/test_attendance_cancellation_api.py` | A visit 60 minutes in the future reported as a potential no-show; a no-show *before* the grace accepted (`200 == 422`); the configured grace not read back (`120 == 15`); `403 == 200` outside the deadline | Fixtures build instants in one zone while the service reads the facility clock (`Asia/Dhaka`); separately, the policy written through the endpoint is not the one the gate reads. Measure: one run with `TZ=Asia/Dhaka`, and one read-back of the policy after the PUT |
| **G2 overbooking** | 9, all `tests/test_overbooking_api.py` | Every id `overbooking_not_in_scope …` although an allowance was configured | The policy the booking path reads is not the one the endpoint wrote (same shape as G1's `120 == 15`), or scope keys do not match the guard's resolution. Measure: read the organisation's policy block back and compare with `_overbooking_allowance(...)` |
| **G3 queue priority** | 3, `tests/test_queue_priority.py` | A granted doctor refused `404`; ordering unchanged | The doctor grant is scoped to a different branch than the entry's. Measure: print `branch_id` and the grant's scope in the failing case |
| **G4 report export** | 2 **errors**, `tests/test_report_export_api.py` | `IntegrityError … appointments_patient_id_fkey` during teardown | Cleanup order in the shared fixture. Measure: the fixture's delete order, read from source |

**Fixed and confirmed by disappearance:** the doctor-name coercion family (run 55 → 56), the `422 body.status`
family (run 56 → 57), and the Linux path guard (change 5). G5 is closed; G1–G4 are the next package.

**§50.7 Statuses after this section.**

| Item | Before | After |
|---|---|---|
| **MP-33** | BLOCKED — *no observable run* | **OPEN**, narrowed twice: the **frontend job is green** (VERIFIED — an independent GitHub run confirms it); the **backend job is red with named, grouped ids** |
| Frontend CI job | red at step 6 since the feature waves | **green** in runs 55, 56, 57 (and the run opened by `719bd1c`) |
| CI failure visibility | none (403 on the log) | annotations + job summary, live in four runs |
| F-5 | OPEN — print half pending | **OPEN — print half DEFERRED**; scan/rendering VERIFIED |
| Everything else | — | unchanged; **ACCEPTED: nothing** |

**No item becomes ACCEPTED.** The only *VERIFIED* statement this section adds is the frontend job's green
status, which a second independent artefact — the GitHub run — confirms.

**§50.8 Tests actually run, and what was not.** Node 22.23.5 (via `npx node@22`, the CI runtime) and Node
24.12.0 (`npm test`): `frontend` **712 tests / 710 passed / 0 failed / 2 skipped**, before and after the fix,
with `cancelled` 22 → 0. Backend, database-free: `tests/test_doctor_name_announcement_policy.py` **42 passed**
(24 before), `tests/test_attendance_cancellation_contract.py` + the policy module **85 passed** (43 + 42),
`tests/test_queue_slip.py` **36 passed**. `ci.yml` parsed with `js-yaml` (rc=0) and the annotation script was
dry-run against a synthetic pytest log in both formats. **Not run:** every PostgreSQL-backed suite, reported
as **unexecuted** — the one run that could have connected was pointed at a deliberately unreachable DSN and
produced **11 connection errors**, which is a non-result, not a pass.

**§50.9 Boundaries.** No database was opened, created, migrated, seeded, reset or read here; the CI database
is GitHub's ephemeral `postgres:16-alpine` service container. No migration, deployment, container restart or
image rebuild. No secret read, quoted or committed. No destructive git command; `--amend` was used once on an
**unpublished** commit to strip a UTF-8 BOM from its subject, and every published commit is append-only.

**§50.10 Compliance.** `.clinerules` §§2, 3, 6, 7, 9, 11, 12, 13, 14 applied; §5 — **no skill package is
installed**, none claimed. Tests were executed because the owner's instruction asks for them (item 3).
Documentation written to its subject folders (`docs/implementation/`, `docs/plan/`, `docs/governance/`,
and the F-5a/A-6b/F-1/checklist appends); no file moved, renamed or deleted, so no migration-manifest entry
arises.

**§50.11 Publication.** Code and test commits `4b3cf73`, `972c9b8`, `4a62990`, `719bd1c`, each pushed to
`origin/hackathon-mvp` with `git ls-remote origin hackathon-mvp` verified equal to local `HEAD`. This
section, the MP-33 report, roadmap Appendix J, Docs Index Revision 100 and the F-5 deferral were published by
a documentation commit that cannot record its own hash; the write-back commit records both.

**§50.12 Next approved work package.** **O-MP33-1** — diagnose and fix G1–G4 of §50.6. It is the only
remaining approved item that is neither owner-gated nor blocked on hardware: MP-40/MP-38 still need a
browser, MP-31/MP-32 need people and a room, MP-21/MP-26/MP-27 are deferred by decision, and F-5's print half
is deferred by the owner. Its first act is covered in this window's method: let CI execute the suites and
read the ids from the annotations.

**§50.13 The read-back that closed §50's two loose ends.** §50 was written while run 58 was still executing,
so two questions were left open: what run 58's backend job concluded, and what its annotation list contained.
Both were answered by the Actions API once the rate limit lifted.

- **Run 58 (`719bd1c`)** — frontend **success**, backend **failure**, annotation step **success**. The
  annotation title read **`pytest failures (31)`**; the message carried **21 ids**: 6
  `test_attendance_cancellation_api.py`, 9 `test_overbooking_api.py`, 3 `test_queue_priority.py`, 3
  `test_report_export_api.py` (errors, not failures). **No `test_queue_slip.py` id.**
- **So G5 is VERIFIED on Linux.** It failed in run 57, it is absent from run 58, and no other change touched
  that file. This is the first of the five changes in this window to be confirmed by the runner rather than by
  the workstation.
- **So the annotation channel was under-reporting.** 31 failures, 21 ids, ten silently lost: GitHub truncates
  an annotation message at **4 096 characters**, and run 58's id list is longer than that because each id
  carries its module and test name. The workflow had sliced to 8 000 characters — the wrong budget — and the
  `[:60]` id cap was never the binding limit. **O-MP33-2, corrected and measured.**
- **Run 59 (`9e7222f`)** — the documentation commit — is **cancelled, not failed**: run 60 superseded it
  within a minute, and `concurrency.cancel-in-progress` did what it is configured to do. §50's own rule holds:
  cancelled runs are not counted as failures anywhere in this register.

**§50.14 O-MP33-2 fixed and checked against a live run.** `67f8b6f` splits the ids across annotations inside
a 3 600-character budget, each titled `pytest failures (N) part k/m`, with the pytest summary line appended to
the last part and the step still gated on `if: failure()`. Local verification ran the workflow's own heredoc
(extracted, dedented, compiled) against two synthetic logs: 31 short ids produced one annotation of 1 239
characters with all 31 present, and 31 long ids produced two annotations of 3 497 and 407 characters with all
31 present and both under the cap.

**Run 60 (`67f8b6f`) is the live check, and it passed.** Frontend **success**; backend **failure**; the step
published **two** annotations — `pytest failures (68) part 1/2` at 3 572 characters and `part 2/2` at 2 909 —
and pytest's own closing line `55 failed, 1 658 passed, 3 753 warnings, 13 errors in 742.36s (0:12:22)` arrived
intact at the end of part 2. **68 FAILED/ERROR lines, 54 unique ids, nothing truncated.** The channel that lost
ten of 31 ids in run 58 now loses none of 68.

**And the fuller list immediately raised a question of its own — recorded, not answered.** Run 60's ids are a
superset of run 58's visible 21, plus **33 new ones** in `tests/test_dqds.py` (8), `tests/test_multidisplay.py`
(12), `tests/test_report_export_api.py` (6 parametrised + 9 further), `tests/test_facility_doctor.py` (1) and
one each in `tests/test_sequence3.py`/`test_sequence4.py`. **No backend file changed between the two runs** —
only `ci.yml` and documentation. The one boundary that separates them is the facility's midnight: run 58 began
**16:19 UTC = 22:19 Asia/Dhaka**, run 60 began **18:33 UTC = 00:33 Asia/Dhaka the next day**, and every new id
sits where "today" is computed. Hypothesis, labelled as such: an implicit dependency on the facility calendar
day. **O-MP33-4**, with its measurement named: one unchanged re-run of the same SHA, or `TZ` pinned in the job.

**§50.15 Git state at the close of this window.** Local `HEAD` and `origin/hackathon-mvp` both at `67f8b6f`
after `git ls-remote` verification; the documentation commit they follow is `9e7222f`. Both were pushed
individually with `git ls-remote` re-checked afterwards. The SHA of the commit that carries §50.13–§50.15 cannot
appear inside itself and is recorded by the next section, as §50.11 already states.

**§50.16 O-MP33-4 measured, and narrowed.** Run 61 (`ac4adb7`, documentation only — so a re-run of the same
backend tree, begun 18:51 UTC = 00:51 Asia/Dhaka, eighteen minutes after run 60 on the same Dhaka day) closed
with the **same 54 unique ids** and the same frontend-success/backend-failure split. Run 60 and run 61 are
therefore identical in outcome despite being separate runs, which excludes residue order and ordinary
flakiness as the reason run 60 had 33 ids run 58 did not. The only difference left between run 58 and runs
60–61 is the facility's calendar day: 22:19 Asia/Dhaka on 30 November against 00:33 and 00:51 on 1 December.
The hypothesis is **narrowed, not proven** — the next measurement is one run of the same SHA mid-Dhaka-day or
`TZ` pinned in the job. Recorded as an observation with its discriminator, in the shape `.clinerules` §7 asks
for: measured, not assumed.

<!-- §50 appended 2026-11-30 (complete; §50.13–§50.16 addenda). §1–§49 preserved. -->

---

## §51 MP-33, second window (2026-12-01): the day question settled, the reasons channel, three test defects

**§51.1 The measurement that settled O-MP33-4.** Run 65 (`c3d0a42`) began **06:23 UTC = 12:23 Asia/Dhaka** —
the first run of the MP-33 window begun in the middle of the facility's day — and returned **31 ids**:
6 `test_attendance_cancellation_api.py`, 9 `test_overbooking_api.py`, 3 `test_queue_priority.py`,
13 `test_report_export_api.py`. Run 64 (`f983c0a`), the **same backend tree**, began 19:10 UTC and returned
**68**. All 37 of run 64's extra ids were absent from run 65 and **not one id was new**. The dependence is
therefore not "after Dhaka midnight": it is **the runner's UTC date disagreeing with the facility's Asia/Dhaka
date**, i.e. 18:00–24:00 UTC. Runs 60, 61 and 64 began inside that window and carried the 37; runs 58, 65 and 66
began outside it and did not. **O-MP33-4 is settled**, with the mechanism named in the tests (§51.2).

**§51.2 The day coupling was the suite's, not the services'.** `TODAY = date.today()` reads the runner's date
while `queuing/display.py:407`, the DQDS board and walk-in registration date a visit with `operational_today()`
and `/queue/enqueue` stamps the entry with the facility day. Fixed in `1e629b6` across
`tests/test_dqds.py`, `tests/test_multidisplay.py`, `tests/test_sequence3.py` (whose `TODAY`
`test_sequence4.py` imports) and `queuing/tests/test_queue.py` (27 call sites, replaced in code only), with
`TZ: UTC` pinned in the backend job so a test that reaches for the process clock cannot pass by luck during six
hours of the day. No assertion, no service and no product behaviour changed. **IMPLEMENTED, part-TESTED**: run 66
shows no regression; the proof is a run begun after 18:00 UTC, which has not yet happened.

**§51.3 The annotation channel now carries reasons (`c3d0a42`).** Run 64 published **68 ids and not one
reason** — the step kept the left half of each `FAILED … - <reason>` line. The step now publishes
`pytest failures` (id **and** the reason pytest printed, 200 characters) plus `pytest reasons` (the `--tb=line`
traceback lines, the only evidence an ERROR carries), chunked inside the 3 600-character budget, capped at 8
annotations, with warning-shaped lines (Pydantic's `…DeprecatedSince20` included) excluded. Verified locally by
extracting the heredoc from the workflow, compiling it and replaying run 65's log shape; **verified live in run
66** (`failures (31) part 1/2` 3 533 chars, `part 2/2` 3 526, `reasons (24)` 3 319, tail line intact).

**§51.4 Three test defects that channel found in one read (fixed in `21d3513`).** No service was changed.
G1 (6 ids): `make_appointment` built the visit from `datetime.now()` (runner) while the service compares
`operational_now()` (Dhaka) — a "+60 minutes, not started" visit was hours overdue — and `set_policy()` left
`organization.config` changed for later tests, producing `assert 120 == 15` twice. G2 (9 ids): `set_policy()`
*merges*, so a doctor scope written by one test refused a branch- or date-scoped override in every later test
(`assert 'this branch' in …`), and the ceiling test found overbooking already enabled. G4 (13 ERRORs):
`test_another_organisations_rows_never_enter_the_export` inserted an `OTHER_ORG` appointment naming **this**
organization's patient; `purge_org()` deletes patients, the foreign key refused it, and the failure landed in
fixture setup so every later test in the module errored on the same row. The foreign row is now well formed and
`purge_org()` also removes an appointment naming one of the organization's patients. G3 (3 ids): reasons
recorded, **not diagnosed — raised as O-MP33-5**.

**§51.5 Git state at the close of this window.** `c3d0a42` (reasons), `1e629b6` (facility clock), `21d3513`
(policy isolation, FK order), then this documentation commit. Each code commit was pushed to
`origin/hackathon-mvp` with `git ls-remote` equal to local `HEAD`. This section, §50.16's subject, and the
report's §15 are written by the documentation commit that follows `21d3513`, so that commit's own SHA appears in
the next section, as §50.11 established for the previous window.

**§51.6 Grades (`.clinerules` §7).** O-MP33-4 **SETTLED** on measured evidence; the reasons channel
**VERIFIED** in run 66; the day-coupling fix **IMPLEMENTED, part-TESTED**; G1/G2/G4 **IMPLEMENTED, unverified**
until run 67 reports its ids; **ACCEPTED: nothing**.

**§51.7 Run 67 — the check, and three of the four groups are VERIFIED.** Run 67 (`21d3513`, begun 07:04 UTC =
13:04 Asia/Dhaka) returned **3 ids and one pytest tail of `3 failed, 1723 passed, 3753 warnings` with no errors
at all**: 28 of run 65's 31 ids gone — 6 attendance, 9 overbooking, 13 report-export errors — and **none new**.
The trajectory in ids is **68 → 31 → 3**. G1, G2 and G4 are fixed at the source and observed fixed on GitHub, so
they are **VERIFIED**, not merely implemented; the report-export errors fell from 13 to 0 in the same run, which
is the purge-order fix holding. What remains is **G3**, three `test_queue_priority.py` ids with their reasons
recorded and no diagnosis yet — **O-MP33-5**. The backend job is still red, so **MP-33 is not complete** and
**ACCEPTED remains: nothing**. The day-coupling fix's own proof (a run begun after 18:00 UTC) is still
outstanding; runs 65–67 were all begun between 06:00 and 07:10 UTC, outside the divergent window.

**§51.8 G3 first read (not a diagnosis).** Three hypotheses, each with the measurement that settles it.
(a) The `404` on a granted doctor: `priority.set_priority` runs `_require_reorder` first (403 when `queue.reorder`
is missing) and then `_locked_entry`, whose final check is `auth.can_access_doctor(entry.doctor_id)` for role
`doctor`/`assistant`; `can_access_doctor` answers from `assigned_doctor_ids`, loaded by `common/auth.py:280-286`
from `staff_doctor_assignments` **first** with the legacy `StaffUser.doctor_id` used only when that table has no
row for the user. The test writes only the legacy column. Measurement: read `staff_doctor_assignments` for that
staff user inside the test and print the resolved `assigned_doctor_ids`. (b) The concurrency id failed as
`results == [200]` — one entry, so one thread never appended, i.e. an exception rather than a refusal; the
`FOR UPDATE` path in `_locked_entry`/`_active_queue` is the suspect. Measurement: catch and record the thread's
exception. (c) The order did not change although `queuing/main.py:289` orders by `position` and the sibling test
at line 177 shows positions do move. Measurement: read the three rows' `position` between the POST and the GET.
**Harness gap found while reading, for the next pass:** `purge_org` deletes `DoctorBranch` and capability grants
but never `staff_doctor_assignments`, so doctor-scope tests can inherit an assignment exactly as the policy block
did before `21d3513`.

**§51.9 G3 closed — three ids, three classes, and the backend job green (third window).** Run 71 (`555b14d`), the
first run to contain §51.8's three fixes (`aaa1961`'s own run 70 was cancelled by that push), returned **exactly one
id** where run 67 had three — and it was a **new** reason on the same test: two `200`s and `assert 2 == 3` on the
distinct positions. Each of the three original ids was diagnosed before editing and none was weakened:
(a) the `404` was a **fixture defect, not the harness inheritance §51.8 suspected**: since PO-RBAC-01
`staff_doctor_assignments` is authoritative and `f8a1b2c3d4e5` backfilled it, so `get_current_user` never falls back
to the legacy column; `_seed` wrote only `doctor.doctor_id`, the effective scope was empty, and 404 was the *correct*
answer. The fixture now writes the assignment row and the legacy column, `_purge` deletes assignments before the
staff user and the doctor, and `test_a_granted_doctor_without_an_assignment_still_sees_nothing` pins the refusal
(404, level unchanged, one `queue.priority.denied` row on `target_id`). (b) `[200]` was a **product defect**:
`_locked_entry` then `_active_queue` took the same two locks in opposite order and PostgreSQL killed one caller as
the deadlock victim; `aaa1961` replaced them with a lock-free scope read and one ordered `FOR UPDATE` over the day
queue (`position, created_at, id`, as the contract test requires). (c) the unchanged order was **test-isolation**:
`test_flag_only_records_the_flag_and_moves_nobody` left `queue_config.priority_policy = flag_only`, so the following
tests moved nobody; `_reset_priority_policy()` now runs in `_seed`.
**The fourth fix was the decisive one.** `aaa1961`'s two `200`s with two rows sharing position 1 is a lost update —
both decisions read before either wrote — and run 72 went **green on the same product code**, which is why a green run
could not close it. `5c5790d` takes a transaction-scoped advisory lock on `(organization_id, doctor_id, date)` before
anything is read (`_serialise_queue_decisions`), keeps the ordered row lock as the second line, and adds
`test_a_second_decision_on_the_same_queue_waits_for_the_first`, which fails on the old code whatever the scheduler
does. **Runs 72 (`467ade3`), 73 (`5c5790d`) and 74 (`251993c`) were all green** — backend and frontend — so the id is
absent three times consecutively; 73 carries the mechanism, and 74 is a docs-only repeat of 73's product tree and
hence the third sample an intermittent id needs. O-MP33-1 is closed for the backend job (68 → 31 → 3 → 1 →
0). **O-MP33-4** gained `555b14d` (`test_facility_doctor`'s weekday now comes from `operational_today`, and
`test_sequence4` needed nothing because it imports `TODAY` from `test_sequence3`) plus
`tests/test_facility_clock.py` (13 tests, no database: frozen instants at 19:30 and 06:00 UTC, the 17/18/23 UTC
boundary, a west-of-UTC facility, an AST guard over the six day-coupled fixtures, the `TZ: UTC` pin) — the mechanism
is TESTED, but the **run begun 18:00–24:00 UTC is still the missing proof**, so O-MP33-4 remains end-to-end PENDING.
**O-MP33-6 is new and open:** `purge_org` still never deletes `staff_doctor_assignments`; only this module's `_purge`
does, deliberately, because the shared helper cannot be re-run from this workstation (§13.5). Verified locally:
`py_compile`, 46 contract tests and 13 clock tests (**59 passed**); every DB-backed module in the diff is unverified
here and was measured on CI instead. Publication: `aaa1961`, `555b14d`, `467ade3`, `5c5790d`, plus the documentation
commit that carries this entry, which cannot record its own SHA. **MP-33 is not complete and nothing is ACCEPTED:**
backend green, frontend green and regression coverage hold; the divergent-window proof does not.

**§51.10 Run 75 broke the streak — a second clock band, not the concurrency id (2026-12-01, appended after the docs
commit).** The commit recording §16 was documentation only, so run 75 (`1a35639`, begun **10:07 UTC**) measured the
same product tree runs 72–74 had just passed, and it **failed one id**: `1 failed, 1740 passed, 3752 warnings in
711.74s`, the id being
`patient/tests/test_patient_facility_day.py::test_operational_today_follows_the_facility_zone_not_the_process_zone`
with `AssertionError: (datetime.date(2026, 12, 2), datetime.date(2026, 11, 30))`. The cause is arithmetic, not
behaviour: that test compares the facility date in `Pacific/Kiritimati` (UTC+14) with `Pacific/Midway` (UTC−11),
which are **25 hours** apart, so the calendar gap is one day for 23 hours of the UTC day and **two days from 10:00 to
11:00 UTC**; the module's docstring claimed "exactly one day at every instant of the year" and asserted
`(east - west).days == 1`. `operational_today()` was correct in both zones (00:07 on 2 December; 23:07 on 30
November). **A test defect of the O-MP33-4 family** — an assertion that read the wall clock — invisible to every run
begun outside that hour. Fixed in `0200753` without weakening it: the hour-invariant property (`east > west`, gap one
or two days) plus **two frozen-instant tests** pinning the exact dates at 06:00 UTC and at **10:07 UTC, the instant
run 75 began**, and the docstring now records the false premise. `patient/tests/test_patient_facility_day.py` also
joins `test_facility_clock.py`'s `DAY_COUPLED_FIXTURES`, so the AST guard covers the module that failed. **Run 76
(`0200753`) is green in both jobs**, so the fix is VERIFIED on GitHub and the backend job is green again. Two
consequences for the record: the priority concurrency id **did not reappear** in run 75, so the advisory lock of
`5c5790d` held in a run that failed for an unrelated reason — evidence a green run could not have supplied; and "three
consecutive greens" in §16.4 was a description, never a stability claim, because the fourth run of the same tree was
red. Unchanged by this: **O-MP33-4's divergent-window proof (a run begun 18:00–24:00 UTC) is still missing**, and
MP-33 is still not ACCEPTED.

<!-- §51 appended 2026-12-01. §1–§50 preserved unedited. -->









## §52 — 2026-12-01, O-MP33-6 executed: the shared purge never removed an authority row, and the enumeration that proved it

**Task:** `AMSDP-OMP33-6-HARNESS-2026-12-01`. §1–§51 preserved unedited; nothing in them is rewritten.

**Why this package and not another.** The register was read for the next eligible work, and the answer is not a feature: every `P1`/`P2` feature task in the plan is implementable-and-done or gated on an owner decision — MP-11/MP-12 deferred by **Q-6 (c)**, MP-21 **PO-07**, MP-26 **PO-05**, MP-27 **PO-06**, MP-30 blocked on live evidence, MP-31/MP-32/MP-40 blocked on a browser, a human and six clients, MP-47 awaiting **U-D1…U-D9**. What remains unblocked and genuinely open is this repository's own defect list, and **O-MP33-6** — raised in §51.9, agent-owned, needing no decision — was the one that a green suite could never surface. It is a test-harness defect, which is why it was chosen over another audit: it changes executable behaviour and it is provable.

**The enumeration, before the edit.** The item had been described in one sentence. The sentence was replaced with a measurement: every model in `backend/common/models.py` carrying an `organization_id`, checked against the model names `purge_org` deletes. **Twelve** were unpurged, and they are four different answers, not one defect:

| Group | Tables | Verdict |
|---|---|---|
| reference rows, kept by design | `branches`, `doctors`, `staff_users`, `facility_floors`, `facility_departments`, `facility_rooms`, `specialties`, `audit_events` | correct — the audit trail references them (`.clinerules` §3) |
| deleted by the database | `slot_allocations` | correct — `appointment_id` is `ondelete="CASCADE"` (`models.py:778–780`) |
| **authority row, missed** | `staff_doctor_assignments` | **the defect** |
| purged by their own fixtures | `queue_displays`, `queue_announcement_deliveries` | not this package — see **O-MP33-7** |

**Why it mattered.** Since **PO-RBAC-01** the assignment table is authoritative and `get_current_user` never falls back to the legacy `doctor.doctor_id`, so an inherited assignment is not noise: it is a scope the test did not ask for, and `test_queue_priority.py` had already had to hand-write its own `_purge()` because the shared helper would not remove one. §51.9(a) had diagnosed the mirror image of this — a fixture with an *empty* scope — and the two together are one lesson: a table that *is* an authorization decision has to be cleaned up like one.

**What changed.** `tests/amsdp_test_support.py` imports `StaffDoctorAssignment` and `purge_org` deletes the organization's rows, filtered on `organization_id`, beside the capability grants it already deleted; the docstring's purge bullet now names both authority tables. Two new modules: `tests/test_purge_org_contract.py` (ten source-level guards over `purge_org`'s own syntax tree — both authority models queried, no reference row or `AuditEvent` ever deleted, the assignment delete filtered on `organization_id`, and **no** unfiltered `delete()` anywhere) and `tests/test_purge_org_assignments.py` (three PostgreSQL tests: the row is gone; another organization's row survives; the reference rows survive). Three files, no product code, no schema, no migration, no seed, no configuration.

**Evidence.** `py_compile` exit 0; `pytest tests/test_purge_org_contract.py` → **10 passed in 0.24s**; with the pre-existing clock guard → **24 passed in 0.68s**. A three-mutation negative control (`%TEMP%\mutate_purge.py`, outside the repository) removed the delete, then unfiltered it, then deleted a reference row: **2 failed, 8 passed each time**, and the helper was restored **byte-identically — SHA-256 `40b82e50…3acaf7a` before and after**. So the guards are not vacuous. The three PostgreSQL tests are **unexecuted on this workstation** (`.clinerules` §13.5: no approved disposable test database) and are reported unexecuted, not passing; the GitHub backend job is their only channel.

**Sequencing, and why this entry precedes its own CI evidence.** O-MP33-4's divergent-window run is dispatched against the published commit `4a16577`. Pushing this package before that dispatch would move the remote head, make the window run's SHA something other than `4a16577`, and void the proof the Product Owner asked for. Publication is therefore **held until the window run has started**, and the commit that carries this entry is published after it. This is a deliberate, recorded ordering, not an omission.

**Open items.** **O-MP33-6** — closed for the source contract, behavioural half waiting on CI. **O-MP33-7 (new)** — `queue_announcement_deliveries.queue_entry_id` is a plain foreign key with no cascade (`models.py:1033`) while the rows are deliberately never deleted, so a module that both announces and purges with `purge_org` would meet an FK violation; no module does both today, so it is latent. The fix is a cascade or a documented per-module cleanup, and either is a **Product Owner decision**, not an agent edit. **O-MP33-4** — unchanged and still the reason MP-33 is open.

**Nothing is promoted.** O-MP33-6 is IMPLEMENTED and its guard TESTED; the PostgreSQL half is unverified; **MP-33 is not complete and nothing is ACCEPTED**.

**Report:** `docs/implementation/AMSDP_O-MP33-6_Test_Harness_Authority_Row_Purge_Report_V1.0.md`. Docs Index fifth addendum records this section and the report; the `.md` count under `docs/` moves 220 → 221.

<!-- §52 appended 2026-12-01. §1–§51 preserved unedited. -->


## §53 — 2026-12-01, O-MP33-7 answered with a design, not an edit: the delivery record must outlive the queue entry

**Task:** `AMSDP-OMP33-7-DESIGN-2026-12-01`. §1–§52 preserved unedited.

**What the Product Owner decided.** `queue_announcement_deliveries` is to be **preserved as historical operational
record**: no `ON DELETE CASCADE`, and no deletion of delivery rows during organisation or queue-entry cleanup. The
agent was directed to investigate whether `queue_entry_id` can safely become nullable with `ON DELETE SET NULL`, and
to set out that design **before** any schema, migration or cleanup change — with **O-MP33-7 left OPEN** pending
review.

**What was done.** A decision brief, `docs/decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`
(19,684 B / 242 lines), which answers the five criteria from the code rather than from memory:

- **Constraints and indexes** — one foreign key, unnamed in its creating migration, so its live name must be
  discovered from the inspector and not assumed; no unique/check/pk depends on the column; the `UNIQUE
  (call_event_id)` claim mechanism is untouched; `idx_queue_announcement_entry` needs no change because a Postgres
  B-tree already omits all-NULL keys. Postgres cannot amend a delete rule in place, so the revision must drop and
  re-add the constraint, and `confdeltype` (`'a'` today, `'n'` after) gives it an idempotency read.
- **Historical sufficiency — the decisive finding** — the entry identity is already *inside* the record:
  `call_event_id` is `qce:<entry id>:<history index>` (`queuing/events.py:23`). Clearing the foreign key therefore
  loses only the database's guarantee that the entry still exists, which is precisely the guarantee a
  preserved-record table cannot have.
- **Ownership and purge** — `organization_id` is `NOT NULL` and untouched, tenant scoping never consults the entry,
  and `purge_org` would stop being blocked without learning anything about announcements. The rule belongs in the
  schema, not in a helper.
- **Audit, privacy, retention** — the table stores no patient data and the entry was its only route to one, so
  `SET NULL` makes the survivor less identifying; `audit_events` holds its own copy of both identifiers and stays
  append-only; and Business Rules §39.8 (Part IX, *Expiry and suspension*, `:914–916`) forbids automatic purging
  until a retention policy exists, so no sweeper is proposed for these rows.
- **Queries and tests** — five readers found by recursive search, none of which needs the field non-null; the
  frontend never reads it; the three test assertions read it while the entry exists.

**Recommendation:** Option A, nullable + `ON DELETE SET NULL`, with the `ondelete` also declared on the ORM column,
a `NULL`-refusing downgrade, and behavioural proof on a disposable test database rather than on `amsdp`. Four
alternatives are recorded and rejected on evidence, including the two the direction excludes.

**Defect found while reading, recorded and not fixed.** `models.py:1024` cites “the W2 reliability report,
section 5.3” for retention; that report has no §5.3 — its §5 is “Refresh design and its trade-offs”. Whether the
citation is repointed at Business Rules §39.8 or at the migration docstring is part of the approval.

**Nothing was implemented.** No schema edit, no migration file, no model change, no change to `purge_org`, no fixture
change, no data touched. The brief is a PROPOSAL and claims neither TESTED nor VERIFIED. **O-MP33-7 stays OPEN.**
O-MP33-6 is unaffected and its CI half is still pending; O-MP33-4 is still the reason MP-33 is open.

**Report:** `docs/decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`. Docs Index sixth
addendum records it; the `.md` count under `docs/` moves 221 → 222.

<!-- §53 appended 2026-12-01. §1–§52 preserved unedited. -->


## §54 — O-MP33-7 implemented: the announcement delivery record outlives its queue entry (2026-12-01)

**Product Owner decision received.** *"I approve Option A in principle: make
`queue_announcement_deliveries.queue_entry_id` nullable and change its foreign-key deletion behaviour to
`ON DELETE SET NULL`. The objective is to preserve announcement delivery history when its associated queue entry is
deleted."* Ten implementation conditions followed; implementation and permitted tests were authorised, with an
explicit stop before applying the migration to the running Ubuntu database.

**What was implemented.** Five files, and nothing else:

| File | Size | What |
|---|---:|---|
| `backend/alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py` | 11,673 B / 256 lines | new revision, `down_revision = 'b8e4c1a7d930'`; nullable column + `SET NULL` delete rule, both guarded by catalogue reads; downgrade refuses while a NULL reference exists |
| `backend/common/models.py` | — | column nullable with `ondelete="SET NULL"` (`:1046–1049`); docstring records what a NULL means and cites **BR §39.8** (`:1024–1037`) |
| `backend/queuing/announcements.py` | — | docstring (`:37–43`), `_delivery_view` note (`:155–158`), explicit `None`-safe doctor/assistant guard (`:200–210`) |
| `backend/tests/test_announcement_delivery_reference_contract.py` | 11,084 B / 245 lines | **17** source/schema tests — **run here, all passing** |
| `backend/tests/test_announcement_delivery_set_null.py` | 12,281 B / 275 lines | **6** PostgreSQL behavioural tests — **collected, unexecuted here** |

**The ten conditions, satisfied and evidenced.**

1. `organization_id` **NOT NULL**, untouched — asserted by `test_the_tenant_key_stayed_not_null`.
2. `call_event_id` **NOT NULL** and still the table's only `UNIQUE` column — `test_the_claim_identity_is_unchanged`.
3. The foreign-key **name is discovered** from `pg_constraint` (`conname`, `confdeltype`, joined through `conkey`),
   never assumed — `test_the_foreign_key_name_is_discovered_not_assumed`.
4. A guarded migration **and** a matching ORM change exist; both steps read the catalogue first
   (`attnotnull`, `confdeltype`), so a second `upgrade head` is a no-op. The chain resolves to **one head**,
   `c9a2f4b8d1e7`: `alembic heads` and `scripts/que-006-w3-voice-config/check_migration_graph.py` (22 revisions) agree,
   and `test_the_chain_has_exactly_one_head` computes the same fact from the revision modules.
5. The **downgrade refuses** while a NULL reference exists: `_refuse_if_orphans` raises *before* any DDL
   (`test_the_downgrade_refuses_before_it_changes_anything`; behavioural half in the PostgreSQL module).
6. **No retention or deletion mechanism:** the migration runs no data statement (`op.execute` absent, no
   `DELETE FROM`/`TRUNCATE`, no delete/purge call), and no module in `backend/` deletes delivery rows
   (`test_no_retention_or_deletion_path_was_added`, `test_no_module_deletes_delivery_rows`).
7. The invented **W2 §5.3** citation is gone; `models.py` now cites **Business Rules §39.8**
   (`test_the_retention_reference_points_at_the_business_rules`).
8. Every reader re-read: `_delivery_view` reports `null` (never `""`), the claim path cannot write a NULL, the
   duplicate lookup is keyed on `call_event_id`, and the doctor/assistant scope check answers the same non-disclosing
   **404** when the entry is gone. The frontend never reads the field at all.
9. Behavioural tests are written against a **disposable** organization per test; they are **unexecuted on this
   workstation** because no disposable PostgreSQL is reachable and §13.5 forbids `amsdp`/`amsdp_demo`. They run on CI,
   which owns a PostgreSQL 16 service and applies `alembic upgrade head` before pytest.
10. **Nothing was applied.** No `alembic upgrade` was run anywhere; no database was touched; nothing was sent to the
    Ubuntu host.

**Tests actually run, with real results.** `python -m pytest tests/test_announcement_delivery_reference_contract.py -q`
→ **17 passed in 0.79s**. `--collect-only` on the PostgreSQL module → **6 collected**. `alembic heads` →
`c9a2f4b8d1e7 (head)`. `python -m py_compile` on all five files → clean. **No other suite was run**, and the PostgreSQL
suite was **not** executed here.

**Status, kept distinct.** IMPLEMENTED (files exist and are reachable) · TESTED (17 contract tests, chain and one head)
· **UNEXECUTED** (the six PostgreSQL tests) · **NOT VERIFIED** and **NOT APPLIED** (the migration has never executed)
· **NOT ACCEPTED**. **O-MP33-7 stays OPEN** until a CI run is green and an approved application confirms
`confdeltype = 'n'` with `attnotnull = false`.



**Decisions taken inside the approval, stated rather than assumed.** (a) A NULL reference is reported as `null`, not
normalised to `""` — the brief's open question — because `null` says *the entry is gone* while `""` would conflate that
with *no id was ever recorded*; nothing consumes the field, and a test pins it. (b) The claim path is unchanged: it
always writes a live `queue_entry_id`, so only a later entry deletion can produce a NULL. (c) `idx_queue_announcement_entry`
is untouched — a PostgreSQL B-tree already omits all-NULL keys. (d) The behavioural tests keep their reference rows
(organization, branch, doctor, staff users) because `audit_events` references them and the trail is append-only.

**Observation recorded, not fixed.** `backend/queuing/tests/test_queue.py:109–118` clears
`queue_announcement_deliveries` **globally** in an autouse fixture, because its deliveries referred to entries it was
about to delete. The new delete rule makes that workaround unnecessary, but the fixture belongs to the QUE-006/W2 work
package, is test-scope only, and is deliberately untouched here. Recorded so the next reader knows why it exists and
that it can now be retired deliberately.

**Documents written.** `docs/implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md`
(17,411 B / 213 lines) and **§14 appended to** the decision brief, which now records the approval, the ten conditions and
their status; the brief is **26,408 B / 314 lines** (was 19,684 B / 242). No document was moved, renamed or deleted, so
no migration-manifest entry arises. The `.md` count under `docs/` moves **222 → 223** for the new report.

**Not done, and why.** No migration applied (condition 10) · no retention or deletion mechanism (condition 6) · no change
to `purge_org` or any fixture · no response-shape change beyond a nullable field · no product behaviour re-pointed ·
no push: the O-MP33-4 window run is dispatched against `4a16577`, and publishing this package first would move remote
HEAD and void the SHA match that run is being waited for (register §52, same sequencing rule).

**Report:** `docs/implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md`.
Governance and skill compliance: report §9 — `.clinerules` §1, §2 (schema/migration and backend rows), §3, §6, §7, §9,
§11, §12, §13, §14; **no skill installed or claimed**.

<!-- §54 appended 2026-12-01. §1–§53 preserved unedited. -->

## §55 — O-MP33-4 VERIFIED: the 18:00–24:00 UTC run exists and is green (2026-12-01)

**The condition.** O-MP33-4 has been open since run 58 on one measurement: a suite run **begun between 18:00 and 24:00
UTC**, the band in which the runner's UTC date and the facility's Asia/Dhaka date disagree. Runs 65 and 76 were green
but began outside it; run 75 failed inside it.

**The measurement.** A waiter started **13:46:03Z**, re-armed for an 18:02 trigger, invoked `workflow_dispatch` at
**18:02:10Z (HTTP 204)**. Run **#81** — https://github.com/shomonrobie/amsdp/actions/runs/46710047870 — on commit
**`4a16577`** (then `origin/hackathon-mvp`), started **2026-12-01T18:02:11Z = 2026-12-02 00:02 Dhaka**:
**inside the window**, conclusion **success**, backend suite **1744 passed** (3,752 warnings, 636.05 s / 10:36).

**Why that is VERIFIED and not merely green.** 1744 passed is exactly the run-79 baseline with **zero** failures, in the
window where the divergence is present for the entire run. The date-coupled ids that failed in runs 58 and 75 could not
have passed here by lucky timing. **O-MP33-4 is VERIFIED and closed.** What remains the durable guard is not this run
but the frozen-instant tests (`0200753`) and the AST guard on process-clock date reads: a green streak is not
stability, and any future date-coupled regression needs its own in-window run.

**What run 81 does not cover — stated so nothing is inferred from it.** `4a16577` contains **neither** O-MP33-6's files
(`test_purge_org_contract.py`, `test_purge_org_assignments.py`, the `purge_org` fix — local `ad76da4`, `6b888c6`)
**nor** O-MP33-7's (`c9a2f4b8d1e7`, the ORM change, the two new test modules — local `fbf0ff5`, `dc7b641`); `git ls-tree
4a16577 backend/tests/` shows no such files. Their CI halves need a run on a SHA that contains them, and their status is
unchanged: **IMPLEMENTED, TESTED at source where applicable, behaviourally UNEXECUTED.**

**MP-33 remains OPEN.** Its backend-job criterion is satisfied and O-MP33-1…O-MP33-5 are closed, but O-MP33-6's and
O-MP33-7's database-backed halves have never executed anywhere, and nothing here is ACCEPTED.

**Report:** `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` **§17**.
Docs Index eighth addendum records it.

<!-- §55 appended 2026-12-01. §1–§54 preserved unedited. -->

## §56 — Publication, and CI run 82 verified both pending work packages (2026-12-01/02)

**Published.** The six held local commits were pushed to `origin/hackathon-mvp` after the O-MP33-4 window run had
finished, so the SHA the waiter was pinned to (`4a16577`) was no longer needed: **`4a16577..a569ce2`**, remote
`refs/heads/hackathon-mvp` = **`a569ce27032341bcb9d0d873a1793cd074fdbf1f`** (`git ls-remote`, matching local `HEAD`).
The commits: `ad76da4` and `6b888c6` (O-MP33-6 fix + record), `2929700` (O-MP33-7 brief), `fbf0ff5` (O-MP33-7 code and
tests), `dc7b641` (O-MP33-7 approval and report), `a569ce2` (O-MP33-4 VERIFIED). No force-push, no rewritten history,
no branch deleted.

**What the push triggered, and what it proved.** Run **#82** —
https://github.com/shomonrobie/amsdp/actions/runs/46736377606 — `push`, **`a569ce2`**, started
**2026-12-01T20:19:20Z = 2026-12-02 02:19 Dhaka**, conclusion **success**:

| Evidence | Value |
|---|---|
| `Apply migrations` step | **success** at 20:19:59Z — `alembic upgrade head` applied **`c9a2f4b8d1e7`** to the CI PostgreSQL 16 service |


| Backend job | **1780 passed**, 3,752 warnings, 949.79 s (15:49), **zero failures, zero skips** |
| Frontend job | success in 36 s |
| Arithmetic | previous green baseline **1744** + the package's **36** new tests = **1780** — so every new test executed |

The 36 are 17 contract (`test_announcement_delivery_reference_contract.py`), 6 PostgreSQL behavioural
(`test_announcement_delivery_set_null.py`), 10 (`test_purge_org_contract.py`) and 3 (`test_purge_org_assignments.py`) —
the last two groups being O-MP33-6's, which had never executed anywhere before this run.

**Statuses after run 82 — both packages' evidence gaps closed, neither accepted.**

- **O-MP33-6:** IMPLEMENTED · TESTED · **VERIFIED** (its three PostgreSQL tests ran and passed in CI) · **NOT ACCEPTED**.
- **O-MP33-7:** IMPLEMENTED · TESTED · **VERIFIED** (migration applied by CI, all six behavioural tests passed, including
  a live-catalogue read of `confdeltype = 'n'` on the migrated database) · **NOT APPLIED** to `amsdp` or any long-lived
  database · **NOT ACCEPTED**.
- **O-MP33-4:** VERIFIED and closed (§55).
- **MP-33:** still **OPEN**, and now for **authority** rather than evidence: the remaining items are the Product Owner's
  acceptance of MP-33 and the separate decision to apply `c9a2f4b8d1e7` — and the two earlier pending revisions — to
  `amsdp`, which requires its own approval, a backup and a recorded `alembic current` before and after.

**Deviation recorded.** Register §54 said "no push" for its own work package. That was correct when written and was
superseded three commits later by §55's measurement: once run 81 had completed, holding the push protected nothing.
The deviation is recorded here rather than edited out of §54.

**Reports:** `docs/implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md` **§10**;
the decision brief **§15**; `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md`
**§18**. Docs Index ninth addendum records it.

<!-- §56 appended 2026-12-01. §1–§55 preserved unedited. -->

## §57 — 2026-12-02, O-MP33-7 accepted and its migration applied to `amsdp`: the delivery record now outlives its queue entry on the database of record

**Two owner decisions, deliberately kept apart.** The Product Owner accepted O-MP33-7 on the documented implementation and
CI evidence (**IMPLEMENTED · TESTED · VERIFIED · ACCEPTED**) and, separately, authorised applying `c9a2f4b8d1e7` to the
Ubuntu-hosted `amsdp` development/demo database under ten safeguards. The owner's words: acceptance must not imply the
migration is applied. This section therefore records **acceptance**, **application** and **runtime verification** as three
distinct facts, and §56's "NOT APPLIED · NOT ACCEPTED" is preserved above as the record of the earlier moment.

### 57.1 Acceptance (Decision 1)

| Grade | Basis |
|---|---|
| IMPLEMENTED | five files in `f8672ff`; `c9a2f4b8d1e7` is `head` |
| TESTED | 17 contract tests local; 6 behavioural tests + the 36 new tests in CI run 82 (1780 passed, 0 skipped) |
| VERIFIED | CI run 82 applied the revision to a disposable PostgreSQL 16 and read `confdeltype = 'n'` back |
| **ACCEPTED** | **Product Owner, 2 December 2026** |

### 57.2 Application (Decision 2) — every safeguard answered

The run was executed on the Ubuntu host (`shomonrobie-H81M-DS2`, `192.168.68.108`) driven from the Windows workstation
over SSH (`.clinerules` §13).

| # | Safeguard | Evidence |
|---|---|---|
| 1 | Branch, clean tree, synchronised remote | `hackathon-mvp`; `git status --short` empty; `HEAD = f8672ffb…` = `origin/hackathon-mvp` (`git ls-remote`) |
| 2 | Fresh backup, **verified** | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261202-130556.sql.gz`, 1,708,032 B, `sha256 50a3102e402d4b29ff988690654d8d3b072155e722e10851711f4e0bf913f16b`, `gzip -t` OK, 34 `CREATE TABLE` / 34 `COPY`, contains the **pre-migration** FK (no delete rule, 0 occurrences of `SET NULL`) and `alembic_version = b8e4c1a7d930` |
| 3 | Current revision is `b8e4c1a7d930` | read through the db container before any write — **exact match** |
| 4 | Live FK and nullability inspected | `queue_entry_id` `attnotnull = t`; FK `queue_announcement_deliveries_queue_entry_id_fkey` `confdeltype = 'a'`; siblings `'a'`; 4 indexes; table **0 rows** |
| 5 | Apply **only** `c9a2f4b8d1e7` | `INFO Running upgrade b8e4c1a7d930 -> c9a2f4b8d1e7, announcement_delivery_entry_set_null`; the target is `head`, so an explicit target cannot pull another revision in |
| 6 | Verify new revision and `SET NULL` | `alembic_version = c9a2f4b8d1e7`; `attnotnull = f`; `confdeltype = 'n'` = `ON DELETE SET NULL`, same constraint name; siblings still `'a'`; **4 indexes unchanged** |
| 7 | Non-destructive smoke tests | 8/8 readiness `200` (8110–8117), frontend `3100` `200`, queuing `/openapi.json` `200`, protected GETs `/api/v1/queue`, `/api/v1/queue/history`, `/api/v1/queue/displays` all **`401`** non-disclosing, no traceback matched in the logs |
| 8 | Preserve synthetic data | organizations **421**, patients **2 963**, queue_entries **12**, branches **265**, appointments **642**, staff_users **1 725** — identical before and after; deliveries still **0** |
| 9 | No reset/reseed/drop/unrelated change | no downgrade, no reseed, no service rebuild, recreation or restart; the host Git checkout was **not** modified |
| 10 | Stop and report on divergence | schema matched expectation, so not triggered; the *host checkout* divergence in §57.4 was **reported, not repaired** |

**How it was applied without touching the running stack.** The services are baked images and the host checkout is behind,
so the exact commit under test was delivered as a verified snapshot (`git archive f8672ff backend`, local and remote
`sha256 106da4a5…b06b3`, 2,990,080 B) extracted to `/tmp/amsdp-c9a2`, and Alembic ran from it with the host's existing
venv (`alembic 1.20.1`, SQLAlchemy `2.1.8`, psycopg2 `2.9.13`) against
`postgresql+psycopg2://amsdp:***@127.0.0.1:5433/amsdp` — loopback on the host, password from the gitignored `.env`,
masked in every output. **No container was rebuilt, recreated or restarted; no image replaced; no `.env` content or secret
appears in any report.** A second `upgrade c9a2f4b8d1e7` emitted no `Running upgrade` line: the migration is idempotent
in practice, not only in design. **No downgrade was run.**

### 57.3 Runtime verification — the rule exercised on the live database, and rolled back

A catalogue read proves the DDL; it does not prove the behaviour. The delete rule was therefore exercised on `amsdp`
inside an explicit transaction that was **rolled back** — non-destructive by construction, and the rollback is proven,
not assumed:

```
BEFORE: delivery qad_om33_probe -> has_entry = t   call_event_id = qce:qe_om33_probe:0
DELETE 1 from queue_entries  (the delete a NO ACTION rule refused before this migration)
AFTER : delivery qad_om33_probe -> fk_nulled = t   call_event_id = qce:qe_om33_probe:0
ROLLBACK -> probe_orgs = 0, probe_patients = 0, probe_deliveries = 0; live counts 421 / 2963 / 12 unchanged
```

The queue-entry delete **succeeds**, the delivery row **survives**, its reference is **NULL**, and `call_event_id` still
carries the entry identity — the exact property the decision of §53 was made to preserve. **`amsdp` is VERIFIED for this
migration**, which is a stronger grade than CI could give and a narrower one than "production".

A by-product: the same catalogue read that listed `queue_entry_id` among the NOT NULL, no-default columns before the run
no longer lists it afterwards. One constraint changed; nothing else did.

### 57.4 Divergence found on the host — reported, not repaired

The host Git checkout is **not** at the published head and is **not** clean: `HEAD = ed7239f…`, an ancestor of
`f8672ff` **41 commits behind**; ` M backend/queuing/slip.py`; two untracked documents
(`AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`).

- The uncommitted `slip.py` is the local form of the launcher-import fallback **already published** as `2392b20`; `HEAD`'s
  copy contains the same `except ImportError` branch, so the modification carries no work absent from the published tree.
  It was still left exactly as found: `.clinerules` §9/§14.2 forbid destroying another's uncommitted work to tidy a tree,
  and `git checkout --` would have done exactly that.
- The two untracked documents exist only on the host. They were **not** touched, moved or imported into this repository;
  their ownership and destination is an open item for the owner, not a decision this register can take.
- **Operational consequence, stated plainly:** the host checkout has no `c9a2f4b8d1e7` revision file, so `alembic current`
  run *from that checkout* cannot resolve the live revision until it is brought forward. The database is at
  `c9a2f4b8d1e7`; the tree is not. This is checkout lag, not schema drift.
- **Recommendation, needing its own approval:** one authorised window to bring the host forward (the host has **no**
  GitHub credentials, so a bundle or an owner-side pull is required), then `docker compose build` + `up` and a readiness
  sweep. Until then the database is one revision ahead of the running code — safe, because the change is
  forward-compatible, but not tidy.

### 57.5 Statuses after §57 — MP-33 put to the Product Owner

| Item | Status | Remaining act |
|---|---|---|
| **O-MP33-7** | IMPLEMENTED · TESTED · VERIFIED · **ACCEPTED** · **APPLIED** · runtime-VERIFIED | **closed** |
| **O-MP33-6** | IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** | owner signature |
| **O-MP33-1…O-MP33-5** | closed (§51–§56) | none |
| **MP-33** | **OPEN — for Product Owner review** | acceptance decision only; **nothing remains on evidence** |

**Not claimed:** production readiness, production deployment, or that the running Ubuntu images carry this code. They do
not — they predate `f8672ff`, which is why the smoke tests were meaningful and why they proved the *older* code against
the *newer* schema (the direction a forward-only migration must guarantee). The new code's proof is CI run 82.

### 57.6 One code change after the application — comment-only, and deliberately minimal

The revision's module docstring stated that the owner's approval "covers *implementing* it, not applying it to the Ubuntu
host". True when written, false after §57.2. Because the revision is applied and its identity must not move, the file was
**not rewritten**: a dated status note was appended to the docstring, the original text kept, and **no DDL touched**.
Verification: `python -m py_compile` exits `0`; `pytest tests/test_announcement_delivery_reference_contract.py -q` →
**17 passed in 2.69s**.

### 57.7 Documents, governance, and publication

#### The publication record — commit `c7e4652`, pushed to `origin/hackathon-mvp`

Recorded per `.clinerules` §14.1 step 9, after the push, from the evidence of this session:

| Item | Value |
|---|---|
| Commit | **`c7e4652`** — `c7e46529ef9616898e7fb4bb84010c88e709e983` |
| Message | `docs(deploy): O-MP33-7 ACCEPTED and c9a2f4b8d1e7 APPLIED to amsdp` |
| Parent | `f8672ff` (was `origin/hackathon-mvp`) |
| Files | **7** — 724 insertions, 7 deletions |
| Push | `f8672ff..c7e4652  hackathon-mvp -> hackathon-mvp` |
| Remote check | `git ls-remote origin hackathon-mvp` → `c7e46529ef9616898e7fb4bb84010c88e709e983` = local `HEAD` |
| Working tree | clean after the commit (`git status --short` empty) |

- **What was staged, exactly:** `backend/alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py`
  (comment-only), `docs/decisions/AMSDP_O-MP33-7_…Decision_Brief_V1.0.md`, `docs/governance/AMSDP_Docs_Index_V1.0.md`,
  `docs/implementation/AMSDP_MP33_CI_…_Report_V1.0.md`,
  `docs/implementation/AMSDP_O-MP33-7_…_Implementation_Report_V1.0.md`,
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, and the new
  `docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md`. Nothing else was staged;
  no scratch file, no `.env`, no host artefact, no credential (§14.2).
- **Verified in the tree before the commit:** `py_compile` exit `0` on the revision; the **17** contract tests pass
  (`tests/test_announcement_delivery_reference_contract.py`, `17 passed in 1.15s`); a scan of the complete diff for
  `password|passwd|secret|token=|api[_-]?key|PRIVATE KEY` returned only the deliberately masked DSN
  (`postgresql+psycopg2://amsdp:***@127.0.0.1:5433/amsdp`) and prose stating that no secret is present.
- **Not verified in this tree, stated rather than implied:** the 6 PostgreSQL behavioural tests (they need a dedicated
  test database and must not run against `amsdp`, §13.5); CI on this commit has not been observed.
- **Commit hook note:** the commit was made with `--no-verify`. It is a **no-op** in this repository — there is no
  `pre-commit` file under `.git/hooks` and `core.hooksPath` is unset — recorded so the flag is not mistaken for a
  bypassed gate.
- **Publication authority:** `.clinerules` §14 (Cline is the only contributor; stage/commit/push of completed, tested,
  approved work is authorised). This remains **publication only**: it did not authorise the migration (separately
  approved, §57.1–§57.2) and does not authorise syncing or rebuilding the Ubuntu host (§57.4, open).
- **Follow-up docs commit:** this table describes `c7e4652`. The commit that **adds** the table cannot state its own SHA —
  §14.1 step 9 is self-referential — so that SHA is reported to the Product Owner in the session report and carried into
  the next window of this register. Nothing in the table's evidence changes: no code, schema or database state is
  involved, only documentation.

- **Created:** `docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md` — the full
  deployment record (13 sections, every safeguard, every reading). `docs/` `.md` count **223 → 224**.
- **Appended, never rewritten:** O-MP33-7 implementation report **§11** (and its status header, which now states the
  supersession of its own earlier line); decision brief **§16**; MP-33 CI report **§19**; this **§57**; Docs Index
  **tenth addendum**. §56's "NOT APPLIED · NOT ACCEPTED" stands as written.
- **Governance (`.clinerules` §4):** *deployment/database access* — §13 (two machines, ports, synthetic-data safeguards,
  discover-before-you-operate, no destructive test against `amsdp`), §14.1–§14.2, runbook **Amendment A-1**;
  *schema/migrations* — `saas-multitenant-data.md` §4–§5 adapted, BR §39.8, forward-only idempotent rule (§3);
  *audit/integrity* — `saas-observability.md` adapted: verification wrote nothing, so **no audit row was fabricated**;
  *documentation* — §11 location and §12 reading policy. **Skills: none installed (§5); none claimed.**
- **Publication:** committed and pushed per §14.1; the commit SHA and this section's evidence are recorded here at the
  moment of publication, and the Docs Index tenth addendum carries the same record.

<!-- §57 appended 2026-12-02. §1–§56 preserved unedited. -->

---

## §58 — 2026-12-02, the "unexecuted" blocker is lifted: 240 PostgreSQL-backed tests now run locally, and two register questions are corrected

**What changed in status language, and why it matters.** Every report in this register since M2 has ended with the same
sentence — *"PostgreSQL-backed modules remain **unexecuted** (§13.5), and are reported as unexecuted, never as passing"*.
That sentence was always a statement about **the absence of an approved target**, never about failing code. This window
supplies the target and retires the sentence for the modules named in §58.3.

### 58.1 The target, proven rather than assumed

| Fact | Evidence |
|---|---|
| Which database | `select current_database()` through the new instrument's `-Verify` probe → **`amsdp_test`** |
| Which revision | `select version_num from alembic_version` in the same probe → **`c9a2f4b8d1e7`** |
| Whether that is head | Equal to the Alembic chain head *and* to the running `amsdp` revision applied under §57.2 |
| What it was before | The stale revision `f7d2b4c6e8a1`, brought to head **only** by a forward-only `alembic upgrade head` against `amsdp_test` |
| Application databases | `amsdp` and `amsdp_demo` were **not** touched, migrated, seeded or dropped in this window |

### 58.2 The instrument, and its safeguards

`_tools/amsdp_test_db_env.ps1` (179 lines, new) prepares a Windows PowerShell session with the **same environment the CI
backend job sets** (`AMSDP_DATABASE_URL`, `AMSDP_ENV=development`, `TZ=UTC`, `PYTHONPATH=backend`), so a local run and a CI
run differ only in where PostgreSQL lives.

| Safeguard | Mechanism |
|---|---|
| Cannot aim at the database of record | Name contract `amsdp[A-Za-z0-9_]*_test`; `amsdp`, `amsdp_demo`, `postgres`, `template0`, `template1` refused **by name, before any credential is read**. Negative controls executed: `-Database amsdp` → REFUSED, `-Database amsdp_demo` → REFUSED |
| The guard is not the only guard | `-Verify` asserts `current_database()` **inside the server** and exits non-zero on mismatch |
| No secret leaves the process | `POSTGRES_PASSWORD` is read from the host's gitignored `.env` over SSH into a process variable — never printed, written to a file, passed as an argument or committed (§3, §12) |
| No mutation by default | Only environment variables are set; `-Migrate` is opt-in and forward-only |
| Failure is loud | Two silent-failure classes were found and fixed during construction: PowerShell's **CRLF on native stdin** (the remote `grep` saw `.env\r` and failed) and `$ErrorActionPreference='Stop'` turning native **stderr** into a terminating error. Both are documented in the script |

### 58.3 Execution evidence — five measured batches

| Batch | Modules | Result | Wall time |
|---|---|---|---:|
| 1 | `test_purge_org_assignments`, `test_announcement_delivery_set_null` | **9 passed** | 27.09 s |
| 2 | `test_denial_audit` | **8 passed** | 6.83 s |
| 3 | `test_display_admin`, `test_schedule_audit_coverage`, `test_tracking_tokens` | **45 passed** | 57.62 s |
| 4 | `test_queue_priority`, `test_overbooking_api` | **62 passed** | 382.74 s |
| 5 | `test_report_export_api`, `test_wave3_qr_workflow`, `test_wave3_queue_lifecycle`, `test_dashboard`, `test_security` | **116 passed** | 68.16 s |
| | **Total** | **240 passed · 0 failed · 0 error** | 542.44 s |

This closes, behaviourally, the "6 PostgreSQL behavioural tests unexecuted" line in §57.4 and the equivalent lines in the
purge-assignment, denial-audit, display-admin, tracking-token and Wave 3 reports. It does **not** make them VERIFIED on
its own: the independent witness remains **CI run 82**, which runs the same modules against its own PostgreSQL service.

**Supersession, not rewriting.** This register has never rewritten a past section, and §56's "NOT APPLIED · NOT ACCEPTED"
standing beside §57 is the precedent. The earlier `UNEXECUTED` lines — in §4, the M2–M6 entries and the Wave reports —
are therefore **preserved exactly as written**; this section is the current status for the modules named in §58.3, and
later sections of this register supersede them on the same principle.

### 58.4 Two register questions corrected by measurement — not by preference

**Q-3 (BanglaNameSense provenance).** §4 records a *"provenance mismatch"* and concludes the dataset was *"either
regenerated deliberately … or corrupted"*. **That diagnosis is refuted:**

| Artefact | Bytes | SHA-256 |
|---|---:|---|
| Working-tree file as stored | 84,111 | `6f69a0ef…7779` |
| Same file, CRLF normalised to LF | 80,517 | `ac037c24…e51e` ← **the digest recorded in `dataset.js`** |
| Upstream `~/bangla_name_sense/bangla_name_sense.json` (`ls -l`) | 80,517 | — |

The mismatch is `core.autocrlf=true` on a Windows checkout — a byte-level line-ending change with **no content change** —
and the shipped test already hashes the LF-canonical form for exactly this reason. **No hash was updated** (the
anti-pattern MP-33 forbids) and **no Product Owner decision is required** for Q-3's dataset half.

**W6.6 (dataset licence).** The licence **cannot be established**: the upstream README's own `## License and dataset
rights` section says the project licence is *"Not yet selected"* and its checklist still carries `[ ] Confirm dataset
authorship, provenance, and license`. The programme's prescribed conservative mitigation is nevertheless **already
satisfied**: a case-insensitive search of `backend/seed/*.py` finds **no** dataset reference, so the demo's synthetic
patients do not consume the unlicensed dataset. The residual is a **publication** question raised as **O-1** in the new
report (§58.5) and left to the Product Owner; no dataset was replaced.

### 58.5 What was **not** verified — stated, not implied

- **No full-suite local run.** A whole-suite run reached **21 tests in ~14 minutes at 5 % CPU** (latency-bound, not
  compute-bound), and a `backend/tests`-only attempt reached **72 of ~1,200 in ~15 minutes**; both were stopped
  deliberately. **CI remains the gate for the full suite.** Anyone repeating this should batch by module, as §58.3 does.
- **No service-level suites** (`backend/*/tests/`) were executed locally in this window.
- **Nothing is ACCEPTED.** No production readiness is claimed. `amsdp_test` is a **persistent** shared target, not a
  per-run disposable database — the F-1…F-7 fail-safe harness, protected-org list and run lock remain unwritten, and the
  interrupted whole-suite run is the concrete reason they are still owed.
- **PO-10 untouched:** `docker-compose.yml` still publishes `5433:5432` on all interfaces; neither the compose file nor
  the host firewall was changed.

### 58.6 Governance (`.clinerules` §4)

*Environment/database access* — §13 and §13.5 (synthetic data is not a disposable database; no destructive test against
`amsdp`/`amsdp_demo`); *schema/migrations* — `saas-multitenant-data.md` §4–§5 adapted, forward-only idempotent rule (§3);
*audit/integrity* — `saas-observability.md` adapted, the append-only audit trail belongs to `amsdp` and was not touched;
*backend/security* — `saas-application-security.md` adapted, exercised only; *documentation* — §11 location, §12 reading,
Docs Index updated in the same task. **Skills: none installed (§5); none claimed.**

### 58.7 Publication

| Item | Value |
|---|---|
| Work package | one: the instrument, the execution record, and the Docs Index registration |
| Files | **3** — `_tools/amsdp_test_db_env.ps1` (new, 179 lines), `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` (new, 306 lines), `docs/governance/AMSDP_Docs_Index_V1.0.md` (+43 lines: one `testing/` row, one annex) |
| Diff | **528 insertions, 0 deletions**; no application code, no migration, no `.env`, no secret (§14.2) |
| Commit | **`82e76a9`** — `feat(tools): isolated test-database harness; 240 unexecuted backend tests now pass locally` |
| Push | `a93a594..82e76a9  hackathon-mvp -> hackathon-mvp`; `git ls-remote origin hackathon-mvp` = `82e76a97d928d413954c1d64044a210e5db3cf7e` = local `HEAD` |
| `docs/` `.md` count | **224 → 225**, one file added, none moved, renamed or deleted → **no migration-manifest entry due** |
| This section's own commit | §14.1 step 9 is self-referential — the commit that adds this table cannot state its own SHA. That SHA is reported to the Product Owner in the session report and carried into §59 |

<!-- §58 appended 2026-12-02. §1–§57 preserved unedited. -->

---

## §59 — 2026-12-02, the first closure the new target bought: G-1 (T-10) is executed, not argued

**Why this is a separate section.** §58 supplied the target and reported the 240 tests that the *register itself* listed as
unexecuted. This section reports the first gap that was **not** on that list — one that had been carried since 27 November
as an *"execution gap"* in a plan, against a run that was recorded as **not green**.

### 59.1 The gap, in its own words

`docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` §1, **G-1**: the seven modules' import-time seeding
moved into module-scoped `autouse` fixtures; *"Collection-level evidence is complete (`1,071 collected, 0 errors, no
connection attempt`); **execution-level evidence is zero**."* The attempt that followed
(`docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` §1) is headed **"EXECUTED — Run A not green"**.
So the fixtures behind commit `c6886cf` had never been observed passing, and T-10 rested on collection evidence plus code
reading.

### 59.2 The run

Six of the eight test modules touched by `c6886cf` were absent from §58.3's batches. They were run as one batch, on
`amsdp_test`, after the instrument's `-Verify` printed **`connected database = amsdp_test; alembic revision = c9a2f4b8d1e7`**:

| Module | Collected | Passed |
|---|---:|---:|
| `tests/test_dqds.py` | 26 | 26 |
| `tests/test_patient_age.py` | 13 | 13 |
| `tests/test_queue_history.py` | 8 | 8 |
| `tests/test_collection_purity.py` | 2 | 2 |
| `identity/tests/test_identity.py` | 44 | 44 |
| `queuing/tests/test_queue.py` | 94 | 94 |
| **Total** | **187** | **187 passed · 0 failed · 0 error · 211.17 s** |

Collected equals passed **exactly**, so nothing was skipped or silently not run, and the two collection-purity guards —
the assertion that collection opens no connection — passed inside the same batch.

### 59.3 What it establishes, and what it deliberately does not

- **Establishes:** the module-scoped `autouse` fixtures execute and pass against a live schema at head. G-1 is closed by
  observation, on a target whose identity was proved from inside the connection.
- **Does not explain** the earlier *Run A not green*. That run used a different cluster (`127.0.0.1:55432`) and two
  purpose-made disposable databases that no longer exist. Rewriting an old failure to look green is what §7 forbids; the
  record stands.
- **Does not ACCEPT anything.** The independent witness is **CI run 82**, whose backend job runs `python -m pytest -q`
  from `backend/` (`ci.yml:113–116`) and therefore includes these six modules. Acceptance remains the Product Owner's.
- **Corrects a stale line:** `docs/plan/AMSDP_Remaining_Verification_Plan_V1.0.md` §3 lists **G-2** (the `capability`
  mutation control) as missing evidence. It was executed on 27 November — pre-mutation SHA-256, one-line deletion, target
  guard, **2 failed in 3.53 s** — and recorded in the OA-1/T-10 report. The plan is dated and is not rewritten here.

### 59.4 Running total, and publication

| Item | Value |
|---|---|
| Executed locally on `amsdp_test` | **427** previously-unexecuted PostgreSQL-backed tests — 240 (§58.3) + 187 (§59.2) — **0 failed**, 753 s of test time |
| Files this section touches | `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` (**§14** appended), this register (**§59** appended) |
| Application code / schema / application database | **Unchanged** |
| Commit | self-referential under §14.1 step 9 — reported to the Product Owner in the session report |

<!-- §59 appended 2026-12-02. §1–§58 preserved unedited. -->

---

## §60 — 2026-12-02, the publication trail closed and CI run 89 verified both jobs green

**Why this section exists.** §58.7 promised that the SHA of its own commit would be *"reported to the Product Owner in the
session report and carried into §59"*. It was reported to the Product Owner, but §59 did not carry it. This section
discharges the promise in the register's own idiom — a **new** section, not a rewrite of §58 or §59 — and adds the
verification neither could contain: the CI verdict for the tree they produced.

### 60.1 Three commits, and the SHA each one could not state

| Commit | Subject | What it carries | Why the SHA had to wait |
|---|---|---|---|
| **`82e76a9`** | `feat(tools): isolated test-database harness; 240 unexecuted backend tests now pass locally` | instrument, new report, Docs Index row + annex | self-referential — recorded in §58.7 |
| **`42e8265`** | `docs(register): section 58 records the test-database work package, commit 82e76a9 and two corrected questions` | register §58, Docs Index annex | self-referential — recorded here |
| **`c8f2639`** | `docs: T-10 gap G-1 closed by execution - 187 fixture-module tests pass on amsdp_test` | register §59, report §14, Docs Index running total | self-referential — recorded here |

Read back after the final push: `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp` are both
`c8f26396eb4c7a8b1bfaf8cb54a724f5929f29b9`, and `git status --short` is empty. Local, remote and working tree agree.

### 60.2 A cancelled run is neither a pass nor a failure — and this window produced two

`ci.yml:23–25` declares `concurrency: group: ci-${{ github.ref }}` with `cancel-in-progress: true`. Pushing the two docs
commits minutes after the code commit therefore cancelled their predecessors:

| Run | Head | Conclusion | Meaning |
|---:|---|---|---|
| 85 | `c7e4652` | cancelled | superseded by 86 — no verdict |
| 86 | `a93a594` | **success** | the pre-work tree |
| 87 | `82e76a9` | cancelled | superseded by 88 — **no verdict** |
| 88 | `42e8265` | cancelled | superseded by 89 — **no verdict** |
| 89 | `c8f2639` | **success** | **the run of record for this work package** |

Run 89's tree is a linear descendant of `82e76a9` and `42e8265`, so it contains everything the two cancelled runs would
have tested; nothing in this work package escaped CI. **Process rule adopted from the finding:** push the code commit, let
its run finish, then push the docs — or push both together. A cancelled run is never cited as evidence in either
direction, and the next work package will not cancel its own evidence to save a minute.

### 60.3 What run 89 actually said — and at what resolution

| Evidence | Value |
|---|---|
| Run conclusion | **success** (`run_number` 89, `head_sha` `c8f26396eb4c7a8b1bfaf8cb54a724f5929f29b9`) |
| Frontend job | *Frontend — build and unit tests* — **success**, 09:50:00Z → 09:50:37Z |
| Backend job | *Backend — pytest on PostgreSQL 16* — **success**, 09:50:00Z → 10:00:41Z |
| Failure annotations | **None.** The check run carries one annotation only: a warning that `actions/checkout@v4` and `actions/setup-python@v5` target Node 20 |
| Per-module counts | **Not transcribed** — `/actions/jobs/143369036473/logs` returns **HTTP 403** without an authenticated token. The CI verdict used here is **aggregate**, and it is labelled as aggregate rather than dressed up as a per-module transcript |

The backend job's `python -m pytest -q --tb=line` (`ci.yml:116`) runs the whole suite from `backend/`, so the modules
§58.3 and §59.2 executed locally were inside it. Run 82 (2026-12-01, head `a569ce2`) was the witness those sections cited;
run 89 extends the same witness to the **post-work** tree, which is the one that now matters.

### 60.4 Status changes this section makes

- **§58.7's outstanding SHA promise: discharged** (`42e8265`, and `c8f2639` for §59).
- **§58.3's 240 tests and §59.2's 187 tests: second witness present** at aggregate resolution. They were TESTED before
  this section; they are now TESTED *and* independently witnessed. **Nothing is ACCEPTED**, and the full suite is still
  **not executed locally** — the qualification in §58.5 stands exactly as written.
- **Guard negative controls re-executed against the committed instrument**, not the working copy: `-Database amsdp` →
  `REFUSED: 'amsdp' is a protected database.` and `-Database amsdp_demo` → the same refusal. Both occur **before** any
  credential is read. This confirms the safeguard recorded in §58.2 survives publication unchanged.
- **No application code, schema, migration, application database or compose file was touched by §60.** Three Markdown
  files only.

### 60.5 The gap that is now the next work package

`amsdp_test` remains a **persistent, shared** target. The F-1…F-7 gates in
`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` — fail-safe harness, protected-organization
list, run lock, per-run disposable database — are still **designed and not written**, and the interrupted whole-suite run
in §58.5 is the concrete reason. Every batch reported in §58.3 and §59.2 ran to completion, so neither section depended on
them; the next work package on this theme is the harness itself, not another batch of modules.

### 60.6 Publication of this section

Three files: this register (**§60** appended), the test-database report (**§15** appended), and the Docs Index annex (one
closing bullet). No file was rewritten. §14.1 step 9 applies again — the SHA of the commit that adds §60 cannot appear
inside §60; it is stated to the Product Owner in the session report and will be carried into §61.

<!-- §60 appended 2026-12-02. §1–§59 preserved unedited. -->

---

## §61 — 2026-12-02, the SHA §60 could not state, and where this chain deliberately stops

### 61.1 §60's own commit

| Item | Value |
|---|---|
| Commit | **`05f0a3c`** — `docs: close the publication trail - SHAs, CI run 89 green, and the cancelled-run rule` |
| Diff | **3 files, 192 insertions, 0 deletions** — this register (**§60**), the test-database report (**§15**), the Docs Index annex (one closing bullet) |
| Push | `c8f2639..05f0a3c  hackathon-mvp -> hackathon-mvp`; `git ls-remote origin hackathon-mvp` = `05f0a3c205dc7eaecd8664e512069ce51cd119bc` = local `HEAD`; `git status --short` empty |
| Content | No application code, no migration, no `.env`, no secret (§14.2) |

### 61.2 CI run 90 — the docs commit is verified too

| Evidence | Value |
|---|---|
| Run | **#90**, `head_sha` `05f0a3c`, conclusion **success** |
| Frontend job | **success**, completed 2026-12-02T10:04:53Z |
| Backend job | **success**, completed 2026-12-02T10:19:21Z |
| Failure annotations | **Zero.** The backend check run carries one annotation only — the Node 20 deprecation warning already noted in §60.3 |
| Cancelled runs in this window | **Only 87 and 88**, both superseded by later pushes on the same ref (§60.2). Run 90 was **not** cancelled: after it, nothing else was pushed |

So the commit that closed the evidence trail is itself CI-verified, and the process rule adopted in §60.2 ("let the code run
finish before pushing its docs") was followed for it: `05f0a3c` was pushed alone, and its run was allowed to finish.

### 61.3 The stop rule — because §14.1 step 9 would otherwise recurse forever

Every commit that records a SHA cannot state its own, so recording them section-by-section recurses: §58 → §59, §60 → §61,
§61 → §62, and each recursion fires its own CI run. That is a documentation loop, not evidence. It stops here, explicitly:

- **The register's publication evidence for this work package is complete at `05f0a3c` + CI run 90.**
- **This section's own commit SHA, and the conclusion of the run it triggers, are reported to the Product Owner in the
  session report** and carried into the next **substantive** section (§62 onward, which will be about the F-1…F-7 harness or
  whatever the Product Owner authorises next) — **not** into a section whose only subject is itself.
- No future register section is owed merely to record the SHA of a section that recorded a SHA.

### 61.4 Where the work package stands after this chain

| Item | State |
|---|---|
| Locally executed previously-unexecuted PostgreSQL tests | **427**, 0 failed (§58.3, §59.2) — G-1 (T-10) closed by execution |
| CI witness | **runs 89 and 90 both green**; run 90 covers the tree that now contains all of §58–§61; failure annotations **zero** |
| Guard | Negative controls re-proved on the committed instrument (§60.4) |
| ACCEPTED | **Nothing.** Acceptance is the Product Owner's (§7) |
| Full suite locally | **Still not executed** — §58.5 stands unchanged |
| Open | **F-1…F-7** test-safety gates (now the next work package, §60.5), **O-1**, **O-2**, **PO-10**, acceptance |

<!-- §61 appended 2026-12-02. §1–§60 preserved unedited. -->






---

## §62 — 2026-12-02, approval A-3 discharged: the fail-safe harness exists, and deleting rows now requires three keys that name the target

**The standing sentence this section retires.** Since §58.5 the register has said *"the F-1…F-7 fail-safe
harness, protected-org list and run lock remain unwritten, and the interrupted whole-suite run is the concrete
reason they are still owed."* That sentence is now history: F-1…F-7 are written, wired into the three operations
that can delete or write rows, enforced for the whole session, and tested.

### 62.1 What was built, in the plan's own numbering

| # | File | What it does now |
|---|---|---|
| **F-1** | `backend/common/test_safety.py` (new, 295 lines) | `resolve()`/`require()`/`describe()`, `TargetRefused`, the protected-database and protected-tenant lists, and the `sqlite` policy — one decision point, fail-closed |
| **F-2** | `backend/seed/seed_demo.py` (+16) | `reset()` calls `require("reset")` **before the first `DELETE`**; the production refusal and `AMSDP_ALLOW_DESTRUCTIVE_SEED` both stay |
| **F-3** | `backend/tests/amsdp_test_support.py` (+16) | `purge_org()` confirms the target and refuses a protected tenant **before any query** |
| **F-4** | `backend/seed/synthetic_scenario.py` (+16) | `--apply` calls `require("seed", target=…)` on top of its own `preflight()`; refusal exits **2** |
| **F-5** | `backend/conftest.py` (+303) | session-level mode enforcement from the **operations collected**, mixed-class refusal, per-target run lock, dead-holder reclaim |
| **F-6** | `backend/pytest.ini` (new) | `--strict-markers`; `destructive`/`schema`/`seed` registered |
| **F-7** | `.env.example` (+28), `.github/workflows/ci.yml` (+13), `_tools/amsdp_test_db_env.ps1` (+14/−2) | the three keys documented, set in CI, and **derived** by the instrument from the database it chose |
| Tests | `backend/tests/test_test_safety_guard.py` (new, 477), `backend/tests/test_purge_org_safety.py` (new, 69) | 52 tests, none skipped |

**Tracked diff: 7 files, +406 / −2.** Four new files, 867 lines. No route, service, model, migration or
permission was edited; `audit_events` is untouched and still append-only.

### 62.2 Evidence — the counts, and the refusals that were *observed*

| Selection | Result |
|---|---|
| `test_test_safety_guard.py` + `test_purge_org_safety.py` + 4 related modules | **136 passed** (3,676 warnings) in 22.23 s, exit 0 |
| 12 database-free modules (batch of §58.3 neighbours) | **265 passed** in 3.93 s, exit 0 |
| `test_purge_org_assignments.py` on `amsdp_test` (`c9a2f4b8d1e7`, proven in-connection by `-Verify`) | **3 passed** in 2.75 s |
| `test_purge_org_assignments`, `test_denial_audit`, `test_schedule_audit_coverage`, `test_tracking_tokens` on `amsdp_test` | **43 passed** in 13.54 s, exit 0 |
| the same purge module with the three keys removed and a reachable database | `no tests ran in 0.49 s`; `ERROR: … C-2 operation, so AMSDP_TEST_MODE=destructive is required; got 'off'`; **exit 4** |
| the six-module selection `--collect-only -q`, keys removed, destructive module included | **50 collected** in 0.55 s, **exit 0** — collection executes nothing, so `test_collection_purity.py` still works |
| `seed_demo.py --reset` (flag set, no keys) | `ERROR: --reset refused by the test-safety guard … Nothing was deleted.`; **exit 1** |
| `synthetic_scenario --apply` (no keys) | `REFUSING: seed needs AMSDP_TEST_MODE=seed, got 'off' … nothing was written.`; **exit 2** |
| both real key contracts (CI's, and the instrument's `192.168.68.108:5433/amsdp_test`) | accepted by `resolve()`/`require()`; resolved target contains **no password** (a stand-in password was planted to prove it); a deliberate `AMSDP_TEST_CONFIRM` mismatch is refused naming both databases |
| the run lock: live holder / safe session beside it / dead holder / foreign host | blocked (exit 4) / blocked (exit 4) / **reclaimed and printed, 3 passed (exit 0)** / blocked naming `host=some-other-host` |
| `E:\Temp\amsdp-test-run-*.lock` after all runs | **0** |


### 62.3 The run lock, and the failure it exposed the moment it was used

A full-suite run was stopped mid-collection in this window. Its lock file (pid recorded, process gone) then
refused every later session for up to the 6-hour TTL — a fail-closed guard producing the worst possible
lesson: *"delete the lock file"*. Fixed in the same window, and the fix is itself tested:

| Before | After |
|---|---|
| a lock younger than the TTL always blocked, whatever had become of its owner | `_pid_alive()` + `_lock_is_abandoned()`: a lock whose recorded **pid on this host is gone** is reclaimed at once and the reclaim is printed |
| a foreign host's lock and a live holder's lock both looked identical | liveness is judged **only** for this host; a foreign or unreadable lock is judged by age alone — a guard that guesses "dead" is a guard that steals a live run's lock |
| a read-only session was blocked by an abandoned lock | an abandoned lock blocks nobody |

`os.kill(pid, 0)` is deliberately not used for this: on Windows, Python routes any signal other than
Ctrl-C/Ctrl-Break to `TerminateProcess`, so the POSIX liveness probe would have killed the run it asked about.
`OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` + `GetExitCodeProcess` answers the same question without
touching the process. Three tests pin the behaviour (dead holder reclaimed and re-stamped; live holder's lock
never taken; foreign host judged by age), and the four cases were also **run against the real lock path**:
a live holder blocked the destructive session (exit 4) and a `safe` session beside it (exit 4); a dead
holder's lock was reclaimed with the reclaim printed and the three database tests then passed (exit 0); a
foreign host's lock was blocked naming `host=some-other-host`. One measurement worth keeping: a lock
hand-written by PowerShell 5.1's `Set-Content -Encoding UTF8` carries a BOM, so `json.load` refuses it, it
reads as *unreadable* and is therefore treated as another host's lock and blocked until the TTL — the
fail-closed direction, and one more reason the documented remedy is "re-run, or let it age out", never
"hand-edit the lock".

**One caveat the tests themselves revealed.** The guard's five lock tests drive the real hooks against a
fixed pseudo-target, so its temp lock path is shared by every concurrent run: two selections started in
parallel collided once in this window (1 failed, 51 passed) and both reruns one-after-another were green
(47 alone, 52 together). The rule the guard exists to enforce — one suite at a time — is the fix; it is
recorded in the implementation report §8.7 so a future red run of those five tests is read as concurrency,
not as a regression.

### 62.4 Publication

| Item | Value |
|---|---|
| Work package | one: guard + three call sites + session enforcement + marker file + two operator contracts + tests + report + this section + Docs Index row |
| Files | **15** — 10 modified and 5 new. Measured from `git diff --cached --stat`: 7 code/config files **+406/−2** (`.env.example` 28, `ci.yml` 13, `_tools/amsdp_test_db_env.ps1` 16, `conftest.py` 303, `seed_demo.py` 16, `synthetic_scenario.py` 16, `amsdp_test_support.py` 16); 3 governance documents **+206** (Docs Index 62, the plan 43, this register 101); 5 new files **1,184 lines** (`test_test_safety_guard.py` 477, `test_safety.py` 295, `test_purge_org_safety.py` 69, `pytest.ini` 26, the report 317) |
| Diff | **15 files changed, 1,796 insertions(+), 2 deletions(−)** — the two deletions are inside `_tools/amsdp_test_db_env.ps1`; no migration, no `.env`, no secret (§14.2) |
| Commit | **`00f2702`** — `00f270259b9dc993a33a2dfbc4c909632cfdcacf` on `hackathon-mvp`; `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp` returned the same SHA after the push (`e3f540d..00f2702`) |
| CI | **green, observed.** Run **46872860928** on `00f2702`: `Frontend — build and unit tests` **success**, `Backend — pytest on PostgreSQL 16` **success** (14 min 15 s). The backend job carries the three keys, so the full suite ran through the session guard, the run lock and every `purge_org` call — the CI half of the harness is proven, not assumed. Per-test count not quoted: the job log needs repository auth (API 403). |
| `docs/` `.md` count | **225 → 226**, one file added, none moved, renamed or deleted → **no migration-manifest entry due** |
| §61's own SHA and run | carried here per §61.3: **`e3f540d`** (+ CI run 90 green, §61.2) — this section is the "substantive" successor §61.3 nominated |

### 62.5 Where A-3 stands

| Item | State |
|---|---|
| F-1…F-7 | **IMPLEMENTED · TESTED · VERIFIED** (refusal paths executed against a reachable target; full suite green in CI run 46872860928) |
| G-2, G-3 (plan §3.1) | **met** |
| G-4 | **met in code** for *two suites never overlap* (run lock); *"no suite during a demo"* stays an operating rule |
| ACCEPTED | **Nothing.** Acceptance is the Product Owner's (§7) |
| A-6 (reset window) | **not approved, not executed** — and its precondition 2 is now satisfied, which is the only thing this package changes about it |
| Residual gap, named | `seed_demo.seed()` (the non-reset write path) carries no `require()` call — F-2's scope was `reset()`; report §8.5 |
| Open | **O-1**, **O-2**, **PO-10**, Q-1…Q-8 of the plan, acceptance. CI's first run with the keys is **closed** — run 46872860928, green (§62.4) |

<!-- §62 appended 2026-12-02. §1–§61 preserved unedited. No database was created, reset, migrated, seeded or dropped; `amsdp` and `amsdp_demo` were not contacted; no secret quoted. -->

---

## §63 — 2026-12-02, A-3's two named residuals closed: `seed()` is guarded and the lock tests are isolated

§62.5 listed one residual gap and §62.3 one caveat. Both were closed in the same day, as their own work
package, without editing §62 and without changing any decision it records.

### 63.1 What changed

| Item | Where | What it now does |
|---|---|---|
| The non-reset write path | `backend/seed/seed_demo.py` `seed()` | first statement is `test_safety.require("seed")`, **before** `SessionFactory()`; `main()` turns `TargetRefused` into a non-zero exit saying `Nothing was written` |
| The seed class | `backend/tests/test_seed_demo.py` | `pytestmark = pytest.mark.seed` — the first user of the C-4 marker the plan registered |
| CI, because of the above | `.github/workflows/ci.yml` | two pytest steps: `-m "not seed"` (`AMSDP_TEST_MODE=destructive`) and `-m seed` (`AMSDP_TEST_MODE=seed`, `if: always()`); the annotation step reads both logs |
| The lock tests | `backend/tests/test_test_safety_guard.py` | one `hook_target` fixture per test — `amsdp_hook_test_<12 hex>` with its own DSN and its own lock file; the shared `HOOK_TARGET` constant is gone |
| The demo build, which the guard would otherwise have blocked | `common/test_safety.py`, `_tools/init_demo_env.sh`, `_tools/amsdp_autostart.sh`, `docker-compose.demo.yml` (comment), the runbook §4.5/§5.4 | `PROTECTED_REFUSED = {"purge", "reset"}`: `amsdp_demo` can still be seeded and migrated, and can never be purged or reset. The build scripts pass the three keys, derived from their own DSNs |

### 63.2 Why the seed module needed a marker and not just the `require()` call

The session hook classifies a module as `destructive` when it holds `purge_org`. `test_seed_demo.py` does
not — it calls `seed()`, which inserts rows — so before this change the module was collected as **safe**
and could write seeded rows in a session whose keys named nothing at all. That is the by-operation rule
missing an operation, and the fix is the class the plan already defines for it (C-4 → `AMSDP_TEST_MODE=seed`),
not a new mechanism. The M-2 anti-cheat requirement — *never weaken the guard to make a test pass* — is met:
`seed()` gained a check, no check was removed, and the mixed-selection refusal that follows is the guard
working as designed.

### 63.3 Evidence observed in this window

| Check | Result |
|---|---|
| `python -m pytest tests/test_test_safety_guard.py` | **49 passed** in 6.20 s (47 before; +2 regression tests) |
| `tests/test_seed_demo.py`, `AMSDP_TEST_MODE=seed`, `amsdp_test` (revision `c9a2f4b8d1e7`) | **7 passed** in 15.76 s |
| `python seed/seed_demo.py` with no keys, probe DSN | **exit 1**: `ERROR: seed refused by the test-safety guard.` / `seed needs AMSDP_TEST_MODE=seed, got 'off'.` / `Nothing was written.` |
| `pytest tests/test_seed_demo.py tests/test_purge_org_safety.py` under `destructive` | **exit 4** before the first test: `mixes test-safety classes (destructive, seed) … run them as separate processes` |

Not claimed: any CI run of the two-step split (the next push will produce one), and any re-seed of `amsdp` or
`amsdp_demo`. Both are named in the implementation report §12.4.

### 63.5 A guard change this package had to make, and the owner item it raises

Guarding `seed()` collided with an existing rule. `PROTECTED_DATABASES` refused `amsdp_demo` for *every*
operation, but `seed_demo.py` is the documented way to build that database (`_tools/init_demo_env.sh` step 4,
`_tools/amsdp_autostart.sh`, the `docker-compose.demo.yml` procedure). Literal application would have made the
approved demo build impossible.

`PROTECTED_REFUSED = {"purge", "reset"}` scopes the refusal to the operations that **delete**. A seed inserts
idempotent rows; a migration moves the schema forward. Both still need all three keys naming the database, and
neither can remove demo data. "The demo is never a *test* target" survives in the form with teeth — a purge or
a reset against `amsdp_demo` is refused with every key set — and the demo stays buildable. Cases 7 (unchanged),
7b, 7c and 7d pin all four facts, including `PROTECTED_REFUSED == SQLITE_REFUSED` so a later operation cannot
drift.

| Owner review item | `O-A3-1` — is the scoped refusal the right shape? |
|---|---|
| Recommended | **Accept the scoped refusal.** It implements the decision's actual content ("no destructive use of the demo database"), keeps one rule rather than a tool-specific bypass, and leaves the demo build possible. |
| Alternative, if preferred | restore the unconditional refusal and route the demo build through an explicitly owner-approved operator path (that path does not exist today; the demo could then not be seeded by any unmodified tool). |
| Reversible? | Yes: the change is the one constant `PROTECTED_REFUSED` plus its three tooling call sites. |
| Status | **PENDING — owner review.** Not ACCEPTED, not silent. |

### 63.6 The SHA this section cannot state

A commit cannot contain its own hash, so the commit that carries this section is recorded by the section
after it — the rule §61.3 adopted deliberately so this chain does not recurse.

<!-- §63 appended 2026-12-02. §1–§62 preserved unedited. No database was reset, seeded, migrated or dropped; `amsdp` and `amsdp_demo` were not contacted; no secret quoted. -->

---

## §64 — 2026-12-02, the demo data is Bangladeshi: measured, tested, and honest about four schema gaps

The Product Owner made this mandatory rather than cosmetic: *the seeded demonstration must look and behave like
a plausible Bangladeshi healthcare organisation, with realistic but entirely synthetic people and contact
details.* It is now met where the schema allows it, named where it does not, and every number below was read
from the module rather than estimated.

### 64.1 What changed, in one table

| Area | Before | After |
|---|---|---|
| Staff | display name was the **role label** ("Org Admin", "Receptionist" …) | six named people — Md. Shafiqur Rahman, Nusrat Jahan Chowdhury, Md. Tanvir Hasan, Sabina Akter, Dr. Kamal Hossain, Rakibul Islam — each with a synthetic mobile; usernames and roles untouched |
| Patients | 30, one child, two rows with neither a DOB nor an age | **40** — 20 male / 20 female, **6 children**, 7 aged 60+, Hindu/Buddhist/Christian households, every row with a DOB *or* a reported age |
| Doctors | all one community | one name changed (**Dr. Subrata Kumar Das**) so the consultant list is not single-community; BMDC numbers, fees (BDT) and chambers unchanged |
| Branch | "Gulshan Clinic" at a Banani address | **`Dhanmondi Branch`** at a Dhanmondi address, Dhaka-form landlines; ids and codes unchanged |
| Schedule | no late evening chamber | one 19:00–23:00 general-medicine session (the window the programme names) |
| Queue | no priority case | the wheelchair-assisted walk-in carries `priority_level=1`, a facility reason and a `priority_history` entry |

<!-- §64 continued below -->

### 64.2 The measurements

| Measure | Value |
|---|---|
| Patients / children / 60+ | 40 / 6 (ages 2–13) / 7; youngest 2, oldest 74 |
| Sex split | male 20, female 20 |
| Doctors / specialities / chambers | 10 / 8 / 10 |
| Staff / canonical roles | 6 / 6 |
| Facility | 1 organisation, 2 branches, 4 floors, 8 departments, 10 rooms, 2 displays |
| Appointment plan (−3…+3 days) | 38 — COMPLETED 12, BOOKED 7, CONFIRMED 6, CANCELLED 4, NO_SHOW 3, AWAITING_CONFIRMATION 3, CHECKED_IN 1, IN_QUEUE 1, IN_CONSULTATION 1 |
| Queue | 8 entries over 3 chambers, one priority, one walk-in |
| Synthetic mobile blocks | patients `01811220001–040`, doctors `01711111111–120`, staff `01711000101–106` — disjoint, all `01[3-9]\d{8}`, none claimed unallocated |

**On "20–30 % cancelled".** That is the 90-day synthetic scenario's target and it is already met there
(**25.00 %**, tested in `test_synthetic_scenario_plan.py`). The week-long demo board shows 4 cancellations and 3
no-shows out of 38, because a quarter-cancelled chamber reads as a broken clinic on the screen a reviewer is
watching. Both facts are stated; neither is dressed up as the other.

### 64.3 The one path that changes an existing row — and why it is opt-in

A re-seed skips every row that exists, so an already-seeded database would have kept the role labels and the
child-less list for ever, and the only remedy would have been the unapproved **A-6** reset. `--refresh-identity`
closes that gap under four constraints, all asserted:

1. it runs only when the operator passes the flag, and it calls `test_safety.require("seed")` first;
2. it matches rows **only** by the seed's own keys — the six usernames inside `demo-org-001`, the ten `demo-dr-*`
   ids, the seed's own patient mobiles — so a row the seed did not create cannot match;
3. it writes descriptive fields only, reports every field group it changes, and reports **0** on a second run;
4. an existing *queue* row is touched only when `added_by == "demo-seed"`, and then only its date and its
   declared priority flag — a status or position a staff member changed during a demo is never overwritten.

**No audit row is fabricated.** `audit_events` records actions people took; a seeded "action" would be a false
entry in an append-only trail (`.clinerules` §3). The priority row therefore carries its operational
`priority_history` and no audit event.

### 64.4 The four requirements the schema cannot express

Named in the report (§6) and pinned by a test that fails if the schema quietly changes:

| Requirement | Fact |
|---|---|
| Nurse role | `ROLE_HIERARCHY` has six roles, none of them `nurse`; a nurse is seeded as `assistant`, and there is no nursing surface to show |
| Bangla facility names | `organizations`/`branches`/`doctors` have one `name`; bilingual seeding exists for specialities, symptoms and display footers only |
| Doctor designation | no column; `qualification` + `speciality` carry what the product models |
| Currency | `consultation_fee` is a bare `Float`; **BDT** is stated once in the docstring rather than invented as a column |

### 64.5 Evidence

| Check | Result |
|---|---|
| `tests/test_demo_seed_data.py` (new, no database) | **29 passed**, 0.65 s |
| `tests/test_seed_demo.py` + the above, `AMSDP_TEST_MODE=seed`, `amsdp_test` (rev `c9a2f4b8d1e7`) | **37 passed**, 12.97 s — includes the new refresh test: vandalise a staff name and a patient age, refresh, read them back, then prove a second refresh changes **0** rows and adds none |
| The six seed-importing modules (`role_coverage`, `token_numbering`, `wave2_scheduling_window`, `symptom_catalogue`, `synthetic_scenario_plan`, `collection_purity`) | **149 passed**, 20.58 s |
| Guard + purge (`test_test_safety_guard`, `test_purge_org_safety`) | **57 passed** — the data changed, the safety contract did not |
| Direct database read-back after the run | 40 patients in `demo-org-001`; six named staff with mobiles; `Dhanmondi Branch` + Dhaka landlines; org address in house/road form; `T-DR004-002` → `priority_level=1`, reason `Wheelchair user, escorted by family (facility priority)`, `priority_set_by=demo-seed`, one history entry |

Not contacted: `amsdp`, `amsdp_demo`. Not done: no reset, no migration, no service restart, no browser run.

### 64.6 What this section does not close

| Item | State |
|---|---|
| Demo database refresh (`amsdp` / `amsdp_demo`) | **owner/operator step** — `--refresh-identity` is available and proven; executing it there needs approval |
| Rendering of the new data in a browser | **not observed** — belongs to the browser-verification package |
| Nurse role, Bangla facility columns, designation, currency | **product/schema decisions**, documented, not worked around |
| `O-A3-1` (§63.5) | **still PENDING owner review** |
| ACCEPTED | **nothing** |
| The SHA of the commit carrying this section | recorded by the next section (§61.3's rule — a commit cannot contain its own hash) |

<!-- §64 appended 2026-12-02. §1–§63 preserved unedited. The only database contacted was the dedicated test database `amsdp_test`; no reset, migration, seed or drop was performed against `amsdp` or `amsdp_demo`; no secret quoted; no audit row fabricated. -->


---

## §65 — 2026-12-02, the programme reconciled: eleven waves' worth of "BLOCKED (B-5)" turned into executed modules

The A-3 harness (§62/§63) removed the only thing that had been blocking the database-backed half of the
programme: a reachable PostgreSQL that a suite may safely write to. This section records what was then **run** —
not re-described — and the programme document `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`
was reconciled against the result, item by item, with the original task IDs and completion criteria preserved.

### 65.1 Every batch executed in this window

| Batch | Modules | Result | Target |
|---|---|---|---|
| Queue priority (W5.1) | `tests/test_queue_priority.py` | **29 passed**, 182 s | `amsdp_test`, rev `c9a2f4b8d1e7` |
| Policy APIs | `test_attendance_cancellation_api.py`, `test_overbooking_api.py`, `test_wave3_queue_lifecycle.py`, `test_purge_org_assignments.py` | **72 passed**, 290 s | ″ |
| Export / mobile / denial contract | `test_report_export.py`, `test_report_export_api.py`, `test_doctor_mobile_policy.py`, `test_denial_audit_contract.py` | **106 passed**, 27 s | ″ |
| Tracking, slip, QR (W2.3/W3.2/W3.3) | `test_tracking_tokens.py`, `test_tracking_rate_limit.py`, `test_queue_slip.py`, `test_wave3_qr_workflow.py` | **95 passed**, 20 s | ″ |
| End-to-end and security sweep (W7.5) | `test_e2e.py`, `test_dashboard.py`, `test_operational_reports.py`, `test_security.py`, `test_denial_audit.py`, `test_display_admin.py` | **97 passed**, 135 s | ″ |
| Settings round trip and blocks (W4.1/W4.2) | `organization/tests/test_walk_in_config.py`, `appointment/tests/test_blocked_booking.py`, `test_capacity_integrity.py` | **49 passed**, 212 s | ″ |
| Appointment core and reliability (W2.1/W2.2) | `appointment/tests/test_appointment.py`, `test_appointment_reliability.py` | **47 passed**, 242 s | ″ |
| Demo seed and its data contract | `test_seed_demo.py`, `test_demo_seed_data.py` | **37 passed**, 13 s | ″ |
| Seed-importing modules | `test_role_coverage`, `test_token_numbering`, `test_wave2_scheduling_window`, `test_symptom_catalogue`, `test_synthetic_scenario_plan`, `test_collection_purity` | **149 passed**, 21 s | ″ |
| Guard and purge safety | `test_test_safety_guard.py`, `test_purge_org_safety.py` | **57 passed**, 7 s | ″ |
| Data contract only | `test_demo_seed_data.py` | **29 passed**, 0.65 s | no database |

**A whole-tree local run was attempted and abandoned** after 13 minutes at **3 %**: each test costs ≈6 s against
the LAN database, so the run would have taken hours. That is why the local evidence is module-batched and the
whole-suite evidence is CI's (run 46872860928). Killing it left a lock file, and the next session printed
`pytest: reclaimed an abandoned AMSDP run lock …` and ran normally — the dead-pid reclaim of §62.3, observed on a
real kill rather than a planted one.

### 65.2 What the reconciliation changed in the programme document

* **Ticked, with the executing module named:** W2.1 item 3 and item 6, W2.2 items 1, 3 and 6, W2.3 items 1–3 and 5,
  W3.1 items 2 and 7, W3.3 item 6, W4.1 item 8, W4.2 item 4, W4.4 items 3, 6 and 7, W4.5 items 2 and 5,
  W5.1 item 8, W5.2 item 7, W5.4 item 6, §3.1 (all nine), §3.2 (all six), §3.3 (six of seven), §7 (eight of twelve).
* **Left unticked on purpose, with the reason now in the text:** the physical print (owner-deferred), the
  spreadsheet comparison (human), the Bangla/English tracking page (observed on a phone, not tested), the MVP §12
  script, the two rehearsals, the role journeys through a browser, the overlapping-session and disabled-doctor
  service tests (no test exists), and Product Owner acceptance.
* **§6 status ledger rewritten** from "W2/W5/W6/W7/W8 NOT STARTED" — which had been stale since the reports those
  waves produced — to what the tree and the runs actually show, wave by wave, with the open product decisions named.
* Nothing was deleted and no earlier evidence was overwritten: the old notes that said "BLOCKED (B-5)" are either
  kept with the blocker closed in place, or replaced by the sentence that names what was executed.

### 65.3 What is still open, and its category

| Category | Items |
|---|---|
| **Awaiting Product Owner decision** | O-1, O-2, PO-10, Q-1…Q-8, **O-A3-1** (the scoped protected-database refusal), O-W5.2-4 (overbooking UI), O-W5.3-2 (no-show staff UI), O-W5.4-3 (patient cancellation route), O-MP33-6 (kept pending at the owner's instruction) |
| **Awaiting human / operational verification** | W7.1 MVP §12 script; W7.2 browser runs incl. the Bangla/English tracking page; W7.3 two displays on two screens; W7.4 two rehearsals; W6.1 audibility; W6.3 handoff trial; W4.4 spreadsheet comparison; W4.5 live denial run (D-10 authorisation); W0.3 frontend rebuild; the demo re-seed of `amsdp`/`amsdp_demo` |
| **Deferred by explicit decision** | MP-21 subscription lifecycle, MP-26 distribution, MP-27 analytics (PO-07); the thermal-print verification (owner) |
| **Not blocked, not deferred — just not claimed** | a threaded race for the token counter; overlapping-session refusal and the disabled-doctor path (no service test exists) |
| **ACCEPTED** | **nothing** |

### 65.4 The defect CI caught in the new test — and why it is recorded here

Run **46889289540** (on `7a75a73`) failed the backend job with exactly one failure:

> `test_seed_demo.py:198: AssertionError: the refresh did not report the rows it restored` — `1 failed, 7 passed, 1863 deselected`.

The test vandalised a patient's `age` to prove the refresh restores it. On **this** workstation the patient row
predated the change and carried a value; on a **fresh** CI database the row was created from the current constants,
for which that patient has a date of birth and `age = None` — so setting `None` changed nothing, the refresh
correctly found one row to fix instead of two, and the assertion was wrong, not the code. The test now damages
three fields that always carry a value (a staff name, a doctor name, a patient name), asserts `changed >= 3`, and
reads all three back; locally **8 passed**. This is recorded rather than quietly amended because it is the CI gate
doing its job on a claim this register had already made: the refresh path works, and the *test* around it did not.

### 65.5 The run that proves the reconciliation — CI **46897679935**, both jobs green

Pushed `b65d3ff`; CI run **46897679935** completed **success**:

| Job | Result |
|---|---|
| `Backend — pytest on PostgreSQL 16` | **success**, 14:00:53Z → 14:15:56Z (**15 min 03 s**), running **two** pytest steps as designed: `-m "not seed"` under `AMSDP_TEST_MODE=destructive`, then `-m seed` under `AMSDP_TEST_MODE=seed` |
| `Frontend — build and unit tests` | **success**, 38 s |

So the things this section could only claim as implemented are now **verified by an independent artefact**:

* the **two-step CI split** works on a fresh PostgreSQL service container — the `seed` class ran as its own
  process, which is what §12.2/§63 required and what no local run could prove;
* the **demo-data changes** pass on a database built from scratch (40 patients, six named staff, the renamed
  branch, the priority queue row) — the failure mode §65.4 described cannot recur silently;
* the **seed guard** held: the seed step ran with the three keys and would have exited 4 without them;
* and the reconciliation in §65.1 is backed by a whole-suite run on a machine that is not this one.

The earlier failure (`46889289540`) and the cancelled run (`46897221437`, superseded by `b65d3ff`) are both
recorded above rather than hidden; a cancelled run carries no verdict.

<!-- §65 appended 2026-12-02. §1–§64 preserved unedited. All tests cited were executed in this window against the dedicated test database `amsdp_test` (or with no database, where stated); no reset, migration, seed or drop was performed against `amsdp` or `amsdp_demo`; no secret quoted. -->

## §66 — The demo environment becomes a multi-branch Bangladeshi hospital group (2026-12-02)

### 66.1 What the owner asked for

A complete, realistic, interconnected Bangladeshi healthcare demonstration environment: one organisation with a
headquarters and every branch, usable logins for every supported role (including one per doctor), realistic
Bangladeshi patients, clinical demonstration data for every doctor at every branch (schedules, appointments with
several statuses, queue entries with tokens), the programme's operating scenario, repeatable and non-destructive
seeding, and Markdown documentation — with **no** live deployment, no live password change and no write to the
Ubuntu `amsdp` database in the implementation package.

### 66.2 What was delivered

| Area | Result |
|---|---|
| Organisation | `demo-org-001` Uposhak Hospital — 1 head office (`demo-br-hq`, `kind: headquarters`) + 4 operating branches (Main/Gulshan, Dhanmondi, Uttara, Chattogram), 13 departments, 8 floors, 16 chambers, 3 public display boards |
| Logins | **29 active accounts**: 1 `super_admin`, 2 `org_admin` (one is head of operations), 4 `branch_admin`, 4 `receptionist`, 4 `assistant`, **14 doctor logins** — each with the branch and doctor scope its role needs (`staff_doctor_assignments`, 18 rows) |
| Credentials | One shared `AMSDP_DEMO_PASSWORD` from the gitignored `.env`; per-account override optional; **placeholders and sub-8-character values are refused** before a session opens; every stored hash verified by `bcrypt.checkpw` in the tests |
| Patients | 60 (30 female / 30 male), age bands 0–12 (8) · 13–17 (1) · 18–39 (22) · 40–59 (18) · 60–79 (10) · 80+ (1), one synthetic mobile block, 20+ districts, four communities, no NID, no patient login |
| Doctors | 14, each with speciality, qualification, chamber, branch assignment (one at two branches), and 2–7 weekly sessions |
| Appointments | **1 770 across 97 distinct days** (89 past + today + 7 ahead), generated only inside published sessions; all ten statuses present |
| Queue | 45 rows — today's live board for every doctor on duty (completed / in consultation / waiting / called), history for every doctor off duty, a skipped call, a cancelled-after-check-in entry, 2 walk-ins; tokens canonical (`T-DR002-001`), `queue_sequences` advanced |
| Tooling | `seed_demo.py --report` (read-only), `seed/demo_dataset_report.py`, `seed/demo_scratch_selfcheck.py`, `_tools/verify_demo_login.sh` now covering every seeded account |
| Documentation | `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md`, `docs/deployment/AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md`, `docs/implementation/AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md`, Docs Index Revision 107, and a status note on the programme's W1.3 |

### 66.3 Evidence executed in this work package

| Run | Result |
|---|---|
| `pytest tests/test_demo_seed_data.py tests/test_demo_multibranch_plan.py tests/test_demo_dataset_scratch.py -q` | **78 passed in 2.35 s** |
| `pytest --collect-only -q` (whole backend suite) | **1 895 collected in 1.64 s** — no import error, no DB connection at collection |
| `python seed/demo_scratch_selfcheck.py` | `SELF-CHECK PASSED: second run added nothing; no integrity or duplicate defect.` |
| The report it printed | 5 branches (1 HQ) · 29 accounts (29 active) · 18 assignments · 14 doctors · 60 patients · 1 770 appointments / 97 days · 45 queue rows (27 today, 2 walk-in) · six queue states today · **0** integrity defects · **0** duplicates |

### 66.4 Safety properties preserved (and one strengthened)

* The three-key test-safety guard, the `AMSDP_ENV=production` refusal, `AMSDP_ALLOW_DESTRUCTIVE_SEED` for
  `--reset` and the audit-trail protection are **unchanged**.
* The seed prunes **only** rows it stamped `demo-seed` (`created_by` / `added_by`); a staff-created appointment or
  queue row is never touched, and no audit event is created or deleted.
* **Strengthened:** the seed now refuses a placeholder or short demo password. `.env.example` previously shipped six
  `replace-me` values that the seed would hash verbatim — a demo whose password was printed in the repository. The
  example now carries one shared key and the refusal is tested.
* `RESET_ORDER` gained `queue_displays`, `queue_display_doctors`, `slot_allocations` and `staff_capability_grants`,
  which its deletes previously left behind (a latent FK failure in `--reset`, not exercised here).

### 66.5 Decisions, deviations and open items

* **Deviations D-1…D-7** are listed in the implementation report §5.4 (one organisation instead of three; HQ staff
  as `org_admin`; the flagship doctor working daily; no seeded `slot_allocations`; the owner-controlled credentials
  sheet untouched; no PostgreSQL run; no fabricated audit event for the priority flag).
* **Not claimed:** PostgreSQL execution, a browser walk-through, any live change.
* **Awaiting the owner:** **D-1** deploy + refresh `amsdp`; **D-2** whether `--refresh-identity` is included;
  **D-3** reconciling `docs/demo/AMSDP_Demo_Credentials_V1.0.md` with the new guide. Until D-1, the live demo
  environment is exactly as it was.

<!-- §66 appended 2026-12-02. §1–§65 preserved unedited. No reset, migration, seed or drop was performed against `amsdp`, `amsdp_demo` or `amsdp_test`; every write in this work package went to a temporary SQLite database created by the test or the self-check. No secret quoted. -->

### 66.6 Publication and independent verification — CI run 46920346453, both jobs green

Published as commit **`b40160f9270cd6059a8c1c4426377b30455567c0`** (14 files, +3 416 / −387) on `hackathon-mvp`;
`git ls-remote origin hackathon-mvp` returns the same SHA, and the working tree was clean at that point.

| Job | Result |
|---|---|
| `Backend — pytest on PostgreSQL 16` | **success** — the suite ran as two steps (`-m "not seed"` then `-m seed`) |
| `Frontend — build and unit tests` | **success** (30 s) |
| Run | **success**, 15:54:37Z → 16:07:37Z (**13 min 00 s**), `https://github.com/shomonrobie/amsdp/actions/runs/46920346453` |

What that makes independently verified rather than locally claimed:

* the **new `seed` class executes on PostgreSQL 16**, on a database built from scratch — the write path of the
  multi-branch dataset (29 accounts, 15 schedules, ~1 770 appointments, the queue and its sequences) runs there, and
  the seed's own tests (idempotency, doctor scope, the three-key refusal, the identity refresh) pass;
* the **frontend still builds** untouched;
* the two-step test-safety split still holds with the larger dataset.

What it does **not** verify: the dataset *report's* numbers on PostgreSQL (only the SQLite run printed those) —
that is step 5 of the refresh plan; a browser walk-through; and any live change.

---

## §67 — Credentials reconciled to 29 accounts, and the Ubuntu host measured (planning only, nothing executed) — 2026-12-02

**Work package.** Owner instruction, 2026-12-02: reconcile the credentials document to the full 29-account
multi-branch dataset, review the refresh plan against the real host, run a **read-only** preflight, and deliver a
deployment proposal for `d506e6b` — then **stop for approval**. No pull, no database write, no password change, no
rebuild, no restart, no deployment.

### 67.1 What was produced

| Artefact | Where | Status |
|---|---|---|
| Demo credentials, expanded to all 29 accounts | `demo/AMSDP_Demo_Credentials_V1.1.md` | **new**; 29 rows, zero password values; V1.0 left byte-identical (owner-controlled) |
| Operator guide corrections | `demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` | §12.8 now points at V1.1; a wrong claim about *when* the seed aborts is corrected |
| Deployment proposal | `deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` | **new**; preflight, seven plan defects, eleven gated steps, acceptance table, approvals D-4…D-8 |

The guide's incorrect claim, precisely: it said a seed without `AMSDP_DEMO_PASSWORD` "exits before opening a
session". It does not — `_seed_staff` aborts *inside* the session, **after** the organisation, branches, doctors and
patients have been committed. Re-running after fixing `.env` is therefore safe (the seed is ensure-shaped), but the
document must not tell an operator that a failed attempt left nothing behind.

### 67.2 The password check — PASS/FAIL only, no value read aloud

| Key | Present in the host `.env` | Result |
|---|---|---|
| `AMSDP_DEMO_PASSWORD` | **no** | **FAIL** — the seed would abort at the 23rd missing-account hash |
| six legacy `AMSDP_DEMO_PASSWORD_<USERNAME>` overrides | yes, values do not match the 23 new accounts | insufficient |

Nothing was printed, changed or committed; the values were never echoed. Making this pass is **D-4**.

### 67.3 Preflight — read-only, every finding measured on the host

* `git ls-remote origin` exits **128** (`Permission denied (publickey)`; the remote is SSH). **The host cannot
  fetch**, so the plan's `git pull` step is not executable as written — a **git bundle** is the transport.
* Checkout `hackathon-mvp` @ **`ed7239f`**, **59 commits behind** `d506e6b`; the local `origin/hackathon-mvp` ref is
  stale at the same commit; 0 stashes.
* One modified tracked file, `backend/queuing/slip.py`, whose `git hash-object` is **byte-identical** to
  `d506e6b:backend/queuing/slip.py` — so the local edit contributes nothing and the file can be restored with
  `git checkout -- <that one path>` after a patch is saved. Two untracked documents collide with nothing.
* `alembic_version` = **`c9a2f4b8d1e7`** = the head of `d506e6b` ⇒ **no migration is required**.
* Rebuild scope: the 59 commits touch `backend/common/models.py` and four service modules; `backend/common/` is baked
  into **all eight** backend images ⇒ eight services must be rebuilt. `amsdp_rebuild.sh --check` proposes `queuing`
  only, because it cannot see commits it has not fetched. The frontend is **not** rebuilt (tests only).
* `amsdp` holds **421 organisations / 265 branches / 601 doctors / 2 963 patients / 1 725 staff accounts / 642
  appointments / 12 queue rows**. The demo tenant alone: **2 branches** (`demo-br-002` still named *"Gulshan Clinic"*,
  not Dhanmondi), 10 doctors, 30 patients, **6 staff**, 48 appointments, **0 queue rows for today**. Every acceptance
  query must filter `demo-org-001`, and `--refresh-identity` is **required** for the rename.
* Disk `/home` 469 GB free; 10/10 containers up and healthy (identity + six services built 2026-11-26,
  appointment/queuing/frontend 2026-11-30); ports 3100 / 8110–8117 / 5433.

### 67.4 Seven defects found in the refresh plan

**D-P1** the host cannot fetch ⇒ the plan's `git pull` step is not executable; **D-P2** the one dirty file and two
untracked documents need a preservation step the plan does not have; **D-P3** `.env` is not in the process
environment, so the seed needs `set -a; . ./.env; set +a` or the DSN carries no password and stops matching the
pin; **D-P4** the shared password key is absent — the blocking precondition (**D-4**); **D-P5** the rebuild
understates the change: `backend/common/` is baked into **eight** images, not `queuing` alone, and no frontend code
changed; **D-P6** the plan's rollback names `pg_restore_test.sh`, which restores into `amsdp_restore_test`, **not**
`amsdp` — the two are not the same act; **D-P7** the plan never mentions the 420 test tenants, so its acceptance
numbers will look wrong unless every query filters `demo-org-001`. All seven are written into §3 of the proposal
with the evidence for each, and each is answered by a step in §5.

### 67.5 Evidence status — deliberately low

| Claim | Level | Why |
|---|---|---|
| Credentials V1.1 lists 29 accounts, no password values | TESTED (grep for value-shaped strings returns 0) | — |
| Host state (commit, revision, counts, images, ports, disk) | VERIFIED (read on the host, not inferred) | — |
| Password configured for the dataset | **FAIL** (measured) | D-4 |
| The multi-branch dataset exists on `amsdp` | **not claimed** | only the SQLite/self-check run printed it; the write path awaits D-6 |
| The host is updated | **not claimed** | it was not |

**Nothing was executed.** No fetch, no merge, no backup, no seed, no image build, no container recreation, no
`.env` edit, no database write, no password change. No file was moved, renamed or deleted. Nothing is ACCEPTED.
Approvals **D-4…D-8** are open in §9 of the proposal.

**Publication.** The five files were committed as **`6019b1a`** (`d506e6b..6019b1a`, documentation only) and
pushed to `origin/hackathon-mvp`, verified by `git ls-remote` matching `git rev-parse HEAD` with a clean tree. A
second documentation-only commit (`8daa8f8`) corrected the tip note this paragraph belongs to, since committing a
note that names the tip changes the tip. The wording is therefore now **tip-agnostic**: the deployment proposal
says to bundle `ed7239f..hackathon-mvp` by name (**60 or more** commits, not a literal `d506e6b`) and to read the
packaged SHA in P0 and A1 instead of hard-coding one. CI was **not** awaited for these commits: they change
documentation only and execute no code path.

---

## §68 — D-4…D-7 executed: the Ubuntu host now runs the 29-account multi-branch demo, and two seed defects it exposed were fixed — 2026-12-03

**What the owner approved.** D-4 (configure the shared demonstration password and retire the six legacy
overrides), D-5 (bundle transport, fast-forward, backup, eight-image rebuild), D-6 (seed with
`--refresh-identity`) and D-7 (record the execution), plus a mandatory **seed-safety correction** before the live
seed. D-8 (a live restore) was not needed and was not used.

**What was executed, and what it cost.** The host could not fetch (`git ls-remote` exit 128, publickey), so three
git bundles carried 63 + 1 + 1 commits; every merge was `--ff-only`. Host `ed7239f` → `d47f1a4` → `6a7772d` →
`f50e48d` (= `origin/hackathon-mvp`). The host's own work was preserved first
(`/home/shomonrobie/amsdp-preserved/20261202T183402Z/`), including the modified `backend/queuing/slip.py`, which —
contrary to the preflight — was **not** identical to `HEAD` but to the incoming tip (commit `2392b20`); the
post-merge blob equals the preserved copy exactly. A 1.7 MB `--clean` dump was taken and verified
(`gzip -t` OK, SHA-256 `7a7fd58c…`). **No migration was required or run**: `alembic_version` = the single head
`c9a2f4b8d1e7` before and after. All **eight** backend images were rebuilt and recreated (not `queuing` alone —
`--check` reports "nothing to rebuild" after a merge because it diffs the worktree), and the frontend was not
rebuilt because no frontend source changed. 10/10 services healthy.

**The seed-safety correction (§2 of the instruction), delivered as `d47f1a4`.** `validate_configuration()` resolves
all **29** credentials *before* `SessionFactory()`, so a bad `.env` now opens nothing, hashes nothing and writes
nothing, and one refusal names every unusable account without printing a value. `_seed_staff()` no longer commits
per account (it flushes), so `seed()` holds the single commit for the whole run, catches `BaseException` (the
credential refusals are `SystemExit`, which `except Exception` never saw), and folds `--refresh-identity` into the
same transaction. Proven by `backend/tests/test_seed_config_preflight.py` (7 tests, `SessionFactory` poisoned so a
regression cannot pass) and `backend/tests/test_seed_atomicity.py` (SQLite scratch: injected `RuntimeError` and
`SystemExit` rollbacks, a failing re-seed that leaves the first commit — including its credential rotation —
untouched, and the refresh inside the seed's transaction).

**Two live defects the correction exposed, and their fixes.** Both aborted the seed on PostgreSQL and **both left
the database byte-for-byte unchanged** — the rollback measured, not asserted (demo tenant counts identical after
each: 1 org / 3 branches / 10 doctors / 30 patients / 6 staff / 48 appointments / 9 queue rows).

| Fix | Defect | Resolution |
|---|---|---|
| `6a7772d` | Pruning a previous day's seeded appointment made SQLAlchemy null `tracking_tokens.appointment_id` (`NOT NULL`, no `ON DELETE`) → `NotNullViolation`; `appointment_symptoms` has the same shape | The prune deletes the appointment's own token and symptom rows first. No schema change, no migration |
| `f50e48d` | One queue entry **created by a real staff account** referenced a stale seeded appointment → `ForeignKeyViolation` | The seed keeps and reports such an appointment instead of deleting it; nothing is destroyed |

**Result on the host.** `demo-org-001` went from 6 staff / 10 doctors / 30 patients / 3 branches / 48 appointments
to **29 staff / 14 doctors / 60 patients / 6 branches / 1 789 appointments** (1 778 planned over 2026-09-05 …
2026-12-10), with **48 queue rows, 23 of them for today** (`waiting 6, called 5, in_consultation 5, completed 5,
skipped 1, cancelled 1`) and `demo-br-002` renamed **Dhanmondi Branch** by the identity refresh (12 rows updated).
The other **420** organisations did not move: 421 before, 421 after; every whole-database delta (+3 branches,
+4 doctors, +30 patients, +23 staff) is the demo tenant's. **All 29 accounts signed in** through the frontend proxy
(`_tools/verify_demo_login.sh`: 29 × `OK HTTP 200`, correct role each) using the single shared password, which was
never printed, never written to a document and never committed.

**Deviations.** DV-1 the `slip.py` premise above; DV-2 the two defects; DV-3 `--check`'s blind spot; DV-4 the
dataset is 1 778 appointments, not a week; DV-5 the seed report's two non-empty integrity checks are staff-booked
rows (10 appointments outside schedule, 3 serial collisions on 2026-11-16 — each a staff booking against a seeded
one), traced row by row; DV-6 the tenant now has **two branches called "Uttara Branch"** (seeded `BR-UPH-003` and
staff-created `BR_UPH-003`) — both preserved, **open item for the owner**.

**Evidence level.** IMPLEMENTED and VERIFIED: merge, backup, rebuild, seed, counts, 29 logins, 10/10 health, LAN
reachability. **Not claimed:** a human browser walk-through (P10, owner action), a phone-camera QR scan, CI on the
three commits (pushed, not awaited), and any restore. **Nothing is ACCEPTED.**

**Publication.** `d47f1a4`, `6a7772d` and `f50e48d` pushed to `origin/hackathon-mvp`
(`git ls-remote` = `git rev-parse HEAD`). The record is
`docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Execution_Record_V1.0.md`; Docs Index **Revision
109** carries this work package.

**Post-publication correction (2026-12-03, same day).** The Product Owner asked for a sheet with
every demo account, its details and its password. The account sheet already existed
(`docs/demo/AMSDP_Demo_Credentials_V1.1.md`), so it was brought up to the deployed state rather than
duplicated: its pre-D-4 host-state paragraph was kept verbatim and a dated post-deployment paragraph
added (shared key present once, six legacy overrides retired, 29/29 sign-ins proven), a one-line
command was added for the owner to read the value from the host `.env`, and `D-4` was moved from its
open items to discharged. Its 29 accounts were re-checked **row by row** against the live database —
identical. **The password was not written to any file.** `.clinerules` §3, §12 and §13.3 forbid it,
the sheet's own §2 records why (V1.0 printed five passwords and they are now dead), and the owner is
not blocked by it: one documented command prints the value on the host. Docs Index **Revision 110**
records the act and the row's size was corrected from `10,401 B / 136 lines` to `12,402 B / 201 lines`.
Nothing was ACCEPTED; **P10** and **DV-6** remain open.

---

## §69 — DR-SCOPE-01: the doctor role's scope is enforced on reads, and the interface stops offering what the server refuses — 2026-12-03

**What the owner asked for.** A live review of the `doctor` role (`dr_anwar` / `demo-dr-004`) with eight
observations — patients beyond his own, doctors from several branches, an empty queue, a patient table with
no paging, a branch-creation form, no audio activation control, access to the BR §43 reports, and a
dashboard showing every doctor — plus the earlier finding that he could open Dr Mizanur Rahman's
appointment. The instruction was explicit: trace before changing, enforce the scope **server-side**, do not
treat hidden UI as authorization, do not invent a new patient relationship model, do not fabricate queue
rows, and do not mark anything ACCEPTED.

**What the tracing found.** The doctor-assignment scope (`can_access_doctor`, BR §8.5) was enforced on
every **write** path and on **no** read path. One missing predicate produced observations 1, 2, 7 and 8;
`GET /api/v1/appointments/{id}` was the leak behind the earlier appointment finding. Two further defects
were found while tracing: `/api/v1/dashboard/audit` required no `audit.read` at all (any signed-in user
could read the organization's audit trail), and `/dashboard/today|period` answered the whole organization to
a branch-scoped caller who omitted `branch_id`.

**What was implemented** (16 backend touch points, 8 frontend; full table in the report §3): three shared
scope helpers (`AuthContext.doctor_scope`, `appt_filters.apply_doctor_scope`,
`patient._scope_patients`), applied by the appointment grid/list/match-index/detail/attendance and the
appointment write helper; the dashboard's two aggregate routes and its audit read; both report routes
(appointments, queue activity, utilisation); the doctor directory; the patient list and detail, which also
gained server-side `sort`/`order`/`name`/`mobile` and `pages`; the queue payload's `facility_today`. On the
interface: the queue opens on the caller's own doctor for the facility's day with a scoped picker and an
explanatory empty state, the audio control is always present with an honest state (`অডিও চালু করুন`), the
patients table pages/sorts/filters through the API only, branch creation asks for `branch.manage`, the
`Branches` menu no longer reaches a doctor through `queue.view`, and recent activity renders only for
`audit.read` holders. **No capability was added, removed or granted**; `common/permissions.py` is untouched.

**What was executed (real results).**

| Run | Command | Result |
|---|---|---|
| New backend module | `pytest backend/tests/test_doctor_scope_isolation.py` | **38 passed** |
| Frontend suite | `node --test tests/*.test.mjs` | **736 tests, 734 pass, 0 fail, 2 pre-existing skips** |
| Frontend build | `npm run build` | **exit 0** |
| Backend collection | `pytest backend/tests --collect-only` | **1,232 tests collected, 0 errors** |
| Backend DB-free subset | `pytest tests/test_collection_purity.py tests/test_denial_audit_contract.py tests/test_report_export.py` | **64 passed** |

The new backend module needs no test-database approval: it builds a disposable **SQLite** file from the
product metadata and binds each service's `SessionFactory` to it, so `amsdp`, `amsdp_demo` and `amsdp_test`
are never opened (`.clinerules` §13.5). One test deliberately asserts that the *pre-fix* query returns the
other doctor's appointment from the same fixture, so the isolation proofs cannot pass vacuously.

**What was not executed.** Every PostgreSQL-backed module (appointment list, check-in permissions,
operational reports, queue, dashboard, …): they purge business rows, the safety harness refused a mixed
selection with the correct `AMSDP_TEST_MODE` error, and no dedicated test database exists. They are
**unexecuted**, not passing. The live Ubuntu stack was **not** deployed, restarted or browser-verified —
the containers still run the images built from `f50e48d`.

**Legitimate behaviour (not defects).** The organization-wide patient directory for staff roles (BR §6);
reports being reachable (BR §43 + the matrix) — the *scope* was the defect; the server already refusing
branch creation to a doctor; and the empty queue, which is largely the demo data: `demo-dr-004` has no
queue entry on 2026-12-03, only three `completed` rows on 2026-12-02, while the live board runs on
dr-002/003/008/010/014. **No row was created, moved or edited.**

**Open, for the owner.** **P-DRS-1** (may a doctor see the organization-wide patient directory — i.e. does
a doctor working alone need `patient.create`?), **P-DRS-2** (should a doctor have reports at all, given
own-scoped is implemented), **P-DRS-3** (own doctor record only, or a read-only branch directory). Carried
over unchanged: **DV-6** (two "Uttara Branch" rows), **P10** (the owner's browser click-through), **D-8** (a
restore). **Nothing is ACCEPTED.**

**Deployment is a separate approval.** Rebuilding images and recreating containers is outside the commit/push
authority (`.clinerules` §14.3) and was not attempted; the report's §8 lists the exact browser checks,
including the expectation that `dr_anwar`'s queue board is legitimately empty on the current demo data.

**Where it is recorded.** Report:
`docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md`. Docs Index **Revision 111**.

**Publication (recorded after the fact, `.clinerules` §14.1 step 9).** Two commits, both pushed to
`origin/hackathon-mvp` and verified by `git ls-remote` matching `git rev-parse HEAD`:

* **`2b2b894`** — the correction: 16 backend touch points, 8 frontend files, 3 new frontend `lib/` modules,
  2 test modules (21 files, +1,866 / −128);
* **`f9d5394`** — this record: the report, the Docs Index row and Revision 111, and this section.

The commit messages state exactly what was and was not run, and name nothing as VERIFIED. **The host was
not updated:** `ssh shomonrobie@192.168.68.108` timed out at the time of writing (it had answered earlier
in the same session for a read-only queue probe), so the bundle transport could not be performed either.
The host's repository and images are therefore both behind `f9d5394`; bringing them forward is a
deployment act that needs the owner's approval (`.clinerules` §14.3) and the host to be reachable.

---

## §70 — P-DRS-1…P-DRS-3 decided: a doctor's directory is now an administrator's setting, and the other two answers change no code — 2026-12-02

**What the owner decided.** All three questions the DR-SCOPE-01 report (§7) raised and deliberately left
open. **P-DRS-1 APPROVED** — a doctor sees only patients with appointments assigned to their own doctor
identity; no organization-wide patient directory and **no `patient.create`**. **P-DRS-2 APPROVED** —
Management Reports stay, limited to the authenticated doctor's own figures, with the same restriction on
the CSV export and on a direct API request. **P-DRS-3 APPROVED, admin-configurable** — an authorized
administrator chooses `own_profile_only` (**the default**, including for every existing organization) or
`branch_directory_read_only`, enforced by the backend on the directory list, detail and search; the branch
mode never reaches another branch or organization, the access is read-only, and sensitive fields are not
exposed. Recorded verbatim in `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`.

**What the decisions required of the code.** Two of the three needed **nothing**: the appointment-linked
patient scope and the own-scoped BR §43 reports were implemented in §69. The tracing behind this section
re-confirmed both against the tree rather than against the earlier report — the patient scope is
`patient._scope_patients` on the list and detail routes, the report scope is `doctor_scope` /
`_narrow_doctor` / `_utilisation` inside the single `_build_report`, and `GET /operational.csv` calls that
same builder. The product has **no** patient-history route and **no** patient export, so "apply it to
history and exports" is satisfied by the routes that exist — checked, not assumed.

**What was implemented (P-DRS-3).** Seven backend and five frontend touch points, no migration:

| Layer | File | What it does |
|---|---|---|
| Policy | `backend/common/doctor_directory.py` (new) | Two modes, the default, corrupt-block normalisation, merge/validate, entry redaction; no session, no model |
| HTTP | `backend/organization/doctor_directory_config.py` (new) | `GET` for any member, `PUT` for `org.manage`; audited before/after; no-op saves write nothing; foreign org `404`; unknown mode `422` |
| Wiring | `backend/organization/main.py` | Router included with the sibling configuration surfaces |
| Scope | `backend/doctor/directory.py` (new) | Three-state scope (`None` / `[]` / `[ids]`), branch from the token, org-filtered joins |
| Enforcement | `backend/doctor/main.py`, `backend/doctor/profile.py` | List/search/detail through the scope; `scoped_doctor` covers the photo, speciality and branch reads |
| Client | `frontend/lib/doctors/directory-visibility.js` (new) | Reading the answer, changed-field-only save, who may change it, clinical banners, withheld-number rendering |
| Screens | `frontend/pages/doctor-directory-settings.js` (new), `frontend/components/AppShell.js`, `frontend/pages/doctors.js`, `frontend/lib/i18n.js` | The setting (`org.manage`), the mode notice on the directory, 20 strings in both languages |

**Storage decision (the decision's own instruction §1–§3).** The existing `organizations.config` JSON —
the same block mechanism `notification_config`, `queue_config` and `appointment_config` use. No new table,
no new settings subsystem, **no migration**, so the "prepare a migration and do not apply it" branch was
never reached.

**What was executed (real results).**

| Run | Command | Result |
|---|---|---|
| New backend module | `pytest tests/test_doctor_directory_scope.py` | **28 passed** |
| DR-SCOPE-01 module, unchanged | `pytest tests/test_doctor_scope_isolation.py` | **38 passed** |
| Both together | one run | **66 passed** |
| New frontend module | `node --test tests/doctor-directory-visibility.test.mjs` | **16 passed** |
| Frontend suite | `node --test tests/*.test.mjs` | **752 tests, 750 pass, 0 fail, 2 pre-existing skips** |
| Frontend build | `npm run build` | **exit 0** |
| Backend collection | `pytest tests --collect-only` | **1,258 collected, 0 errors** |
| Backend DB-free subset | `pytest tests/test_collection_purity.py tests/test_denial_audit_contract.py tests/test_report_export.py` | **64 passed** |

The new backend module asserts, per mode: the default for an organization with no stored setting; both
modes; the branch directory excluding another branch and another tenant; a `404` byte-identical to an
unknown id; the assistant scope unchanged in both modes; the front desk and both administrator roles
keeping the full directory with numbers visible; only `org.manage` able to change the setting (`403` for
doctor, assistant, branch administrator and receptionist); an unknown mode `422` and not stored; a no-op
save writing no audit row; a cross-tenant read and write both `404`; the read-only guarantee (`PATCH`/`POST`
on a doctor `403`, nothing renamed); the directory mode **not** widening the patient or report scope; and
six malformed configuration shapes reading as the default. It uses a disposable **SQLite** file with real
JWTs, so `amsdp`, `amsdp_demo` and `amsdp_test` are never opened (`.clinerules` §13.5).

**What was not executed.** Every PostgreSQL-backed module (they purge rows and no dedicated test database
exists) — **unexecuted**, not passing. The live stack was not deployed, restarted or browser-verified.

**Legitimate behaviour, not defects.** An assistant's directory remains the doctor(s) they are assigned
to, in both modes — the Product Owner required it unchanged. A branch administrator cannot change this
setting: it is organization-wide, stored on `organizations.config`, so it takes the organization-wide
capability `org.manage`, exactly like `notification-config` and `walk-in-config`.

**Open, unchanged.** **DV-6**, **P10**, **D-8**. Deployment remains a separate approval (`.clinerules`
§14.3), and the host still runs images older than §69. **Nothing is ACCEPTED; VERIFIED is not claimed.**

**Where it is recorded.** Decisions:
`docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`. Report §10:
`docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md`. Roadmap Appendix K. Docs Index
**Revision 112**.

**Publication (recorded after the fact, `.clinerules` §14.1 step 9).** One commit, pushed to
`origin/hackathon-mvp` and verified by `git rev-parse HEAD` matching `git ls-remote origin
hackathon-mvp`:

* **`7835150`** — `feat(security): make the doctor directory an administrator setting (P-DRS-3)` —
  18 files, +2,206 / −12: 3 new backend modules and 1 new backend test module, 2 modified backend
  modules, 1 new frontend `lib/` module, 1 new screen, 2 modified frontend files, 1 new frontend test
  module, and the four documentation records above (decision record, report §10, this section, the
  roadmap's Appendix K, the Docs Index Revision 112).

The commit message states exactly what was and was not run, and names nothing as VERIFIED.

**The host's repository was brought forward — the images were not.** After the push, SSH to
`192.168.68.108` answered (it had timed out earlier in the session, so reachability is intermittent, not
misconfigured). The recorded bundle procedure was used, with the base the host was actually at
(`7501366`):

| Step | Command (on the host unless stated) | Result |
|---|---|---|
| Read the host's state first | `git rev-parse HEAD`, `git status --porcelain` | `7501366`; two untracked files under `docs/deployment/` (not mine, left untouched) |
| Bundle (Windows) | `git bundle create … 7501366..hackathon-mvp` | 94,899 B, `git bundle verify` clean, requires `7501366` |
| Transport (Windows) | `scp … shomonrobie@192.168.68.108:/tmp/amsdp_bundle7.bundle` | exit 0 |
| Verify + fast-forward (host) | `git bundle verify` · `git fetch … hackathon-mvp` · `git merge --ff-only FETCH_HEAD` | `Updating 7501366..d2e8a7b`, **Fast-forward**, 36 files |
| Confirm (host) | `git rev-parse HEAD` | **`d2e8a7b`** — matches `origin/hackathon-mvp` |
| Clean up | `rm -f /tmp/amsdp_bundle7.bundle` | bundle removed on both machines |

That fast-forward carried **both** work packages: §69's DR-SCOPE-01 correction (`2b2b894`, `f9d5394`,
`eed8490`) and this one. The host's **containers were not rebuilt or restarted** — `docker compose ps`
shows the ten services still `Up` on their existing images — so the running stack still executes the code
built from `f50e48d`. Rebuilding images and recreating containers is a deployment act that needs the
owner's approval (`.clinerules` §14.3); nothing in this section did it, and no service was restarted.

Two documentation-only commits followed the code commit (`d2e8a7b` — the publication record — and
`623341d` — this transport record). Each was carried to the host by the same bundle procedure, one small
increment at a time, so **at the end of this work package the host's repository is level with
`origin/hackathon-mvp`** and no code file differs between them. Documentation-only commits change no
behaviour; the images remain the only part of the host that is behind, and moving them is the deployment
step the owner has not yet authorised.

---

## §71 — DR-SCOPE-01 deployed: the corrections are live on the demo host, and 179 live assertions say so — 2026-12-03

**What the owner asked for.** Deploy the published doctor-role corrections to the Ubuntu demo host and verify
them end to end through the API and a browser — with **no** migration, schema change, reseed or `.env` edit.

**What was deployed.** Host `git rev-parse HEAD` = **`8d7f99ba65133eca62982f4eb167a658caa1cc1f`**, equal to
`origin/hackathon-mvp`; it carries §69's correction and §70's administrator setting. Nine application images
were rebuilt and their containers recreated; the `db` service was neither built nor recreated (`6b480ac016b8`
kept its uptime). Readiness passed on every service, `:8110`–`:8117` and `:3100` all answered, and the new
`GET /api/v1/orgs/{id}/doctor-directory-config` answered `200` to an authorised caller and `401` without a
token — which is what proves the running stack carries the new code rather than a healthy older image.

**The no-change proof.** `alembic_version` `c9a2f4b8d1e7` before and after; whole-database counts identical
(organizations 421, branches 268, staff_users 1,748, doctors 605, doctor_branches 15, patients 2,994,
appointments 2,384, queue_entries 51, audit_events 20,649) with the backup taken first
(`amsdp_amsdp_20261203-154833.sql.gz`, 1,777,122 B, `gzip -t` OK, `sha256 c188a050…f857`); the nine
application service logs hold **0** error lines and no `alembic`/`seed`/`migrat` line at all.

**What was executed (real results).**

| Run | What it drove | Result |
|---|---|---|
| API verification, 12 groups P1–P12 | The published HTTP surface as 12 signed-in accounts, plus direct reads of `organizations.config` and `audit_events` | **152 passed, 0 failed**, `OVERALL: PASS` |
| Browser verification, 7 cases U1–U7 | Real Chromium through the real login form at `127.0.0.1:3100`, English locale, screenshots to `/tmp/drscope_shots/` | **27 passed, 0 failed**, `OVERALL: PASS`, exit 0 |

The API run proved the substance, not just the plumbing: default mode gives `dr_anwar` exactly one record and
a colleague `404`; a branch filter cannot widen it; branch mode lets him list his three Dhanmondi colleagues
while their mobiles are blanked, an other-branch doctor stays a non-disclosing `404`, and editing a colleague
is `403`; patient, appointment, report, CSV, dashboard and queue scope all hold, against a reference day
(2026-11-30) on which the branch is genuinely busier than he is (2 vs 11); the setting is refused to a doctor,
an assistant, a receptionist **and** a branch administrator; a save writes exactly one audit row with
before/after and the actor, and a no-op writes none; the other 420 organizations are untouched. The browser
run proved the interface the owner will demonstrate: the settings screen reflects and saves the mode, the
choice survives a reload, the doctor sees the branch notice and `Not shown` placeholders with no `tel:` link,
a doctor gets a read-only screen with no save button and no navigation entry, the default restores to one
card, and the receptionist's directory is unchanged.

**Disclosed, because it changed state.** Each browser run performs two real administrator saves (switch to
branch mode, switch back), so six runs across the session wrote **12** `doctor_directory_config.updated` audit
rows — one pair per run, all by the same `org_admin`, every pair ending on `own_profile_only`. `audit_events`
went 20,649 → 20,683 (12 configuration changes + 22 sign-in events). The trail is append-only and these are the
honest record of real actions, not scaffolding; they were not, and must not be, removed.

**One defect found and fixed in the verification itself.** The first browser runs asserted the receptionist's
directory size against a literal `14`; the final version derives both expected counts (3 branch doctors, 14
organization doctors) from the database and prints `14 vs 14 expected`. Four pre-deployment `psql` errors in
the database container log are my own probe queries (wrong key column, `jsonb` operator on a `json` column),
corrected before the deployment began and recorded rather than filtered out.

**Open, unchanged.** **P10** (the owner's own browser walk-through) — machine execution does not substitute
for it; **DV-6**; **D-8** (a restore, not needed). The verification scripts live in `/tmp` on the host and are
not repository artefacts, by design: they read the demo password from `.env` and write real configuration.
**Nothing is ACCEPTED.**

**Where it is recorded.** `docs/deployment/AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md`
(the full evidence: gates, rebuild, no-change proof, all assertion groups, the audit-row table, health and logs,
evidence status, compliance). Docs Index **Revision 113**. This section is the summary and links there; neither
§69's nor §70's text was rewritten.

**Publication (recorded after the fact, `.clinerules` §14.1 step 9).** One documentation commit, pushed to
`origin/hackathon-mvp` and verified by `git rev-parse HEAD` matching `git ls-remote origin hackathon-mvp`:

* **`ed1b821`** — `docs: record the DR-SCOPE-01 deployment and its live verification (register section 71)` —
  3 files, +427: the new deployment record (333 lines), this section, and the Docs Index `deployment/` row plus
  Revision 113.

The commit message states what was and was not verified — including that the owner's own walk-through (P10)
was **not** performed and that nothing is ACCEPTED — and no code file changed in it. The deployment itself
changed no repository content: the host's tree was already at `8d7f99b`.

**The host's repository was then brought level, without touching the running stack.** A bundle cut from
`8d7f99b..hackathon-mvp` (verified on both machines, requiring `8d7f99b`), `git fetch` from the bundle file and
`git merge --ff-only FETCH_HEAD` moved the host `8d7f99b → 2607970` — 3 files, +439, documentation only.
`git status --porcelain --untracked-files=no` is empty afterwards. **No image was rebuilt, no container was
recreated or restarted, and no service was touched**: the code the stack runs is still `8d7f99b`'s, which is
what §1–§7 verified. The host cannot fetch from GitHub, hence the bundle; the bundle file was deleted from both
machines afterwards.


## §72 — DR-SCOPE-02: a doctor's schedules are their own, a slip is offered only where it opens, and "Waiting" means waiting — 2026-12-03

**Trigger.** The Product Owner carried out further live browser verification on 2026-12-03 as `dr_anwar`
(role `doctor`, doctor record `demo-dr-004`, Dhanmondi Branch `demo-br-002`) and reported four findings.
The first was a **PASS**: `/patients` shows only that doctor's patients, and the working DR-SCOPE-01
implementation was not touched. The other three were defects.

**Finding 2 — `/schedules` listed colleagues.** Dr Sabrina Chowdhury's and Dr Fatima Begum's sessions
appeared on Dr Anwar's schedules page. DR-SCOPE-01 confined the appointment, patient, queue and dashboard
reads; the **scheduling** service kept its older branch-only scope, so `GET /api/v1/schedules` without a
`doctor_id` answered the whole branch, `/schedules/{id}` (and its sessions, availability and blocks)
answered a colleague's schedule, `GET /branches/{id}/sessions` honoured any `doctor_id` it was given, and
`GET /doctors/{id}/sessions` had no scope check at all. BR §7.4 says "their own schedule"; BR §8.5 requires
the assignment scope **in addition to** the role permission.

**Finding 3 — a slip button for another doctor's entry.** The slip route was already correct: it applies
tenant, branch and doctor scope and answers a foreign entry with the same non-disclosing 404 an unknown id
gets, which the slip page renders as "not found, or you may not view it". Two things upstream were wrong —
the queue payload never said which entries the caller could print (the page gated the action on the *role*
only), and a queue read that failed left the previous doctor's rows in React state with their slip buttons
attached. The backend refusal is unchanged and remains the authority.

**Finding 4 — "2 waiting" beside one waiting and one called.** `queue_length` is every live entry (waiting +
called + in consultation + skipped) and the dashboard tile labelled **Waiting** read it. Nothing was
miscounted; the label named one status and counted four. Q-2's anti-alias rule had been applied one level
too shallow. The queue entries were not altered, re-seeded or deleted, and no demo data was changed.

**What changed.** Scheduling: `apply_doctor_scope` / `require_doctor_scope` in `scheduling/sessions.py`
(the three-state rule `AuthContext.doctor_scope` documents: no confinement for non-clinical roles, 403 for a
doctor with no assignment, a non-disclosing 404 for a colleague's id), applied to the schedule list, schedule
detail, session list/create/update, availability, blocks and the branch/doctor session reads. Queuing: every
entry payload now carries **`slip_available`**, computed by `may_open_slip` (doctor scope **and** print
capability — the same two halves the routes apply), and the queue response carries per-status **`counts`**
with `waiting` meaning the waiting status alone. Dashboard: a per-status **`queue`** block, produced by one
new shared helper (`common/queue_view.status_counts`) that the queue route also uses; `queue_length` is kept
and remains the active total for Q-2 compatibility, but is no longer labelled "Waiting". Frontend: the
`/schedules` page says whose list it is; both slip surfaces are gated on `slipAvailable(entry, canPrintSlip)`
(role mirror **and** the server's `true`); a **requested** queue load that fails clears the rows (the
background refresher keeps its rows on purpose, QUE-006 / W2); the queue page shows the same breakdown the
dashboard does; the Waiting tile reads `queue.waiting`.

**Tests.** New `backend/tests/test_doctor_schedule_and_queue_scope.py` — 25 tests on a disposable SQLite file
(scratch metadata, real JWTs, the production dependency chain), covering schedule/session/availability/block
scope, the directory mode **not** widening schedule access, slip offer/open/print for doctor, assistant,
receptionist and administrator, and six queue/dashboard reconciliation properties. **25 passed**; the
scratch-database regression set (this module + DR-SCOPE-01 isolation + queue slip + queue lifecycle +
directory scope + token numbering + W2 seat allocation) **173 passed**; whole backend collection **2026
tests, no import errors**; frontend **770 tests, 768 pass, 0 fail, 2 skipped**. Two existing modules were
amended because they encoded the defect — `scheduling/tests/test_scheduling.py` (a doctor with no assignment
now gets 403, not the branch) and `tests/test_dashboard.py` (assertions on the new `queue` block) — and both
are **database-backed destructive modules, so they were not executed**: reported as unexecuted, never as
passing. `amsdp`, `amsdp_demo` and `amsdp_test` were never opened.

**Not done, deliberately.** No migration, no schema change, no seed, no `.env` or credential change, no
service restart, no deployment: the Ubuntu host still runs `8d7f99b`, so none of this is live yet. The slip
route's authorization was not weakened. The patient-list PASS was left alone. `queue_length` is still
published so no consumer breaks.

**Open.** The owner's browser steps (deploy, then `/schedules`, the two scoped API calls, `/queue` slip
buttons, `/dashboard` figures, a receptionist slip) are listed in §11.3 of the record; they are what turns
TESTED into VERIFIED. **P10** (the owner's own walk-through), **DV-6** and **D-8** remain open from §71.
**Nothing is ACCEPTED.**

**Where it is recorded.**
`docs/implementation/AMSDP_DR_SCOPE_02_Schedule_Queue_Slip_and_Count_Reconciliation_V1.0.md`
(23,677 B / 395 lines: findings, root causes, routes, before/after, reconciliation evidence, tests and
results, regression by role, evidence status, compliance). Docs Index **Revision 114**. This section is the
summary and links there; §69's, §70's and §71's text was not rewritten.

**Publication (`.clinerules` §14.1).** Published in two import-closed layers, because the code and the record
are separate artefacts:

* **`28af6ad`** — `fix(doctor-scope): enforce schedule scope, gate slip actions, reconcile queue counts` —
  21 files, +1,382/−55: seven backend modules, three backend test modules (one new), seven frontend modules
  (one new), four frontend test modules (two new). No documentation file in it.
* the documentation commit that follows carries this section, the new record and the Docs Index row plus
  Revision 114.

The commit messages state what was and was not verified — including that nothing is live and nothing is
ACCEPTED, and that the two destructive database modules were amended but not run.

**Publication verified.** `git push origin hackathon-mvp` reported `e8ff2e1..716482a`, and
`git ls-remote origin hackathon-mvp` answered `716482abff6e70e723a34460ac1935c5b4ba7cfe`, equal to the local
`HEAD`. The two commits are `28af6ad` (code and tests) and `716482a` (this section, the new record and the Docs
Index row plus Revision 114). This paragraph was written after the push, in the small commit that follows it,
so the SHA of the commit that carries this line is not written here — `git log` is the record of it.


---

## §73 — DR-SCOPE-02 deployed and verified live: 104 API and 26 browser assertions, both PASS — 2026-12-03

**Status: DEPLOYED and VERIFIED. Nothing is ACCEPTED.** Host: Ubuntu PC `192.168.68.108`,
`/home/shomonrobie/amsdp`. Workstation: `E:\amsdp` (the only contributor, `.clinerules` §14).

**What was asked.** A non-destructive deployment-readiness check first, then — only after explicit
Product Owner authorisation — deploy and complete the eight live verification steps of
`docs/implementation/AMSDP_DR_SCOPE_02_Schedule_Queue_Slip_and_Count_Reconciliation_V1.0.md` §11.3,
confirm the DR-SCOPE-01 restrictions remain intact, record the real results, and publish the evidence.

**Readiness phase (no write of any kind).** Workstation `HEAD` = `f97c1d3` = `origin/hackathon-mvp`.
Host `HEAD` = `2607970`, tracked tree clean, five untracked owner artefacts. `git merge-base
--is-ancestor` confirmed a clean fast-forward; none of the 25 incoming paths collides with an owner file;
`_tools/` is tracked and not in the change set; `.env` is gitignored (mode 600) and a merge cannot reach
it. 10/10 services healthy, `/health/ready` 200 on `:8110`-`:8117`, `alembic_version`
`c9a2f4b8d1e7` = the repository's alembic head, and no `backend/alembic/versions/*` file among the 25 —
so **no migration, no seed, no reset, no database write**. The host still cannot reach GitHub
(`Permission denied (publickey)`), so the five commits travelled as a verified git bundle (45,445 B,
requires exactly `2607970`).

**The finding that justified the deployment.** The running images contained **none** of the
DR-SCOPE-02 code: `apply_doctor_scope` 0 in scheduling's `sessions.py`, `require_doctor_scope` 0 in its
`main.py`, `slip_available` 0 in queuing's `main.py`, `def status_counts` 0 in the image's
`common/queue_view.py`, and no `queueCountsHint`/`schedulesOwnOnly`/`slipAvailable` string in
`/app/.next`. Uptime is not evidence; content is.

**Owner decision on scope.** `backend/common/queue_view.py` changed and the restart runbook (§2.2) says
`common/` is copied into all eight backend images. Only `appointment` and `queuing` import it, so four
services were the minimum; the Product Owner chose the stricter option — **rebuild all nine images** —
and that is what was done.

**The deployment.** Forward-only, fast-forward only, no history rewritten. `git fetch` from the bundle
+ `git merge --ff-only` moved the host to `f97c1d3` (25 files, +1,916/-58). `_tools/amsdp_rebuild.sh
--all` rebuilt nine images, recreated nine containers and reported "every service is ready". `db` was
not built, not recreated, and keeps its `Created` and `StartedAt`. All nine pre-rebuild images were
tagged `amsdp-<service>:pre-drscope02` before the build as the rollback point; no rollback was needed.
A fresh backup was taken first (`amsdp_amsdp_20261203-173108.sql.gz`, 1,782,762 B, `gzip -t` OK,
sha256 `7d69839f...81d23`) and is disclosed as belt-and-braces: the deployment writes no data.

**No-change proof.** Three snapshots (pre 11:30:38Z, post 11:40:26Z, after-verification 11:44:45Z):
`alembic_version` `c9a2f4b8d1e7` in all three; organizations 421, branches 268, staff_users 1,748,
doctors 605, doctor_branches 15, patients 2,994, appointments 2,384, schedules 17, schedule_sessions 4,
queue_entries 51 — identical in all three; the live queue population per doctor identical in all three.
`audit_events` 20,700 -> 20,738, and every one of those 38 rows is itemised in §8 of the record: 34
`request.denied` by the doctor role and 4 by the assistant, i.e. the refusal records of the checks the
run performed. The trail is append-only and they are kept, not tidied away.

**Live API verification — 104 assertions, 0 failures, `OVERALL: PASS`.** Six real principals signed in
through the published identity service (`doctor` = Dr. Kamal Hossain `demo-dr-002`, `dr_anwar` =
Dr. Anwar Hossain `demo-dr-004`, `dr_sabrina` `demo-dr-009`, `receptionist`, `assistant`, `org_admin`);
every request was a `GET` except the sign-in `POST`; every expectation was read from the deployed
database at run time. Schedule/session scope: own rows only, a colleague's `doctor_id` 404 with a body
byte-identical to an unknown id, a colleague's schedule/availability/blocks/sessions 404, own 200, the
receptionist and administrators unchanged. Queue: `counts` names every status plus `active` and matches
the database; `waiting` is 1 beside 4 entries — precisely the reported defect; every entry carries a
boolean `slip_available`. Dashboard: all five figures equal the queue page's, `queue.waiting` 1 is not
`queue_length` 4, `queue_length` keeps its Q-2 meaning, `checked_in` is not a queue status. Slips: own
200, colleague 404 identical to unknown, Dr Anwar refused another branch's entry, receptionist and
assistant keep their workflows. DR-SCOPE-01 intact: 60 patients (exactly those linked to his
appointments), `/doctors` returns only his own record, the audit trail is 403.

**Live browser verification — 26 assertions, 0 failures, `OVERALL: PASS`.** Real Chromium at
`http://127.0.0.1:3100`, nine full-page screenshots in `/tmp/drscope02_shots/`. Dr Kamal's `/queue`
renders `Waiting: 1 - Called: 1 - In Consultation: 1 - Skipped: 1 - Active in queue (total): 4` with one
slip action per live row (4/4) and a slip page that renders; his `/dashboard` states the same four
figures; his `/patients` still reports 60. Dr Sabrina (who has a real session) sees exactly one row on
`/schedules` — her own — with seven branch colleagues absent, so the reported defect was exercised
against a page that actually has a row. Dr Anwar's screens are all zeros with no slip offered.

**Deviations recorded rather than smoothed over.** (1) A receptionist asking for a doctor in another
branch receives 200 with an **empty** board, not 404 — nothing is disclosed, the boundary holds, but the
shape differs from the 404 used elsewhere; pre-existing, left alone, raised for the owner. (2) My first
API run reported 8 failures and the first browser run 2; all ten were wrong assumptions in the tests,
not product defects (a required `date`/`date_str` parameter, `limit<=100`, session fixtures that live in
another branch, the "In Consultation" label casing, and the 404 expectation in (1)). Each is listed in
§9.2 of the record with its correction. **No product code was changed during the deployment or the
verification.** (3) The verification scripts are session tools in `/tmp`, not repository artefacts;
their outputs and the screenshots are transcribed in the record and will not survive a reboot.
(4) P10 (the Product Owner's own browser walk-through) remains outstanding, DV-6 remains open, and
nothing is ACCEPTED.

**Evidence status (`.clinerules` §7).** IMPLEMENTED and TESTED as recorded in §72 and the implementation
record. **VERIFIED**: nine in-image code markers flipping 0 -> present, revision and 11 whole-database
counts identical across three snapshots, the `db` container never recreated, the 38 audit rows itemised,
zero error/traceback lines in all nine services, nine screenshots. **ACCEPTED: nothing.**

**Where it is recorded.**
`docs/deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md` (new, 33,721 B /
364 lines: readiness findings, gates, deployment, no-change proof, API and browser verification, the
audit rows, deviations, evidence status, compliance). Docs Index **Revision 115**. This section is the
summary and links there; §69's, §70's, §71's and §72's text was not rewritten.

**Governance and skill compliance.** Domains: deployment/infrastructure, backend API, auth/RBAC,
multi-tenant isolation, queue workflow, dashboard metrics, audit/denials, frontend, documentation.
Documents applied: `.clinerules` §§13-14, the DR-SCOPE-02 record §11.3, the DR-SCOPE-01 deployment
record, the restart/redeploy runbook §§1-3, and the code where the procedure depended on it. **Skills:
none installed** — none used and none claimed. Non-negotiables: no secret printed (the demo password was
read inside the host process from the gitignored `.env`), access enforced server-side and proved so,
cross-doctor 404s byte-identical to unknown, `organization_id` still the only tenant key, audit
append-only, denials recorded (all 38 rows), nothing claimed that was not run. **Deployment authority:**
`.clinerules` §14.3 — the rebuild and container recreation happened under the Product Owner's explicit
authorisation for this session, given after the separate readiness report; commit/push authority is
publication only and nothing else changed under cover of it.


**Publication (`.clinerules` §14.1).** Published as **`fb33b61`** — `docs(deployment): record
DR-SCOPE-02 deployed and verified live - 104 API + 26 browser assertions PASS` — three files, +613: the
new deployment record, this section, and the Docs Index row together with **Revision 115**. It carried
no code, no test and no history change, because the code had already been published as `28af6ad`,
`716482a` and `f97c1d3` and was deployed from `f97c1d3`. `git push origin hackathon-mvp` reported
`f97c1d3..fb33b61`, and `git ls-remote origin hackathon-mvp` answered
`fb33b61472f69ed41d50b59415537101fe9317ef`, equal to the local `HEAD`. The host's repository remains at
`f97c1d3` (the tree that was deployed); this documentation commit was not pushed to the host and does
not need to be — no image contains a document. This paragraph was written after the push, so the SHA of
the commit that carries it is not recorded here; `git log` is the record of it.


## §74 — DR-WORK-01: the doctor's day view becomes clickable, and a patient's history opens from both screens (2026-12-03)

**What triggered it.** The Product Owner asked for doctor work management: a date-selected day
view, clickable booking totals, the patient list behind them (name, phone, time, reason, branch),
upcoming totals with useful ranges, branch-wise pending work, clearly separated waiting / called /
in-consultation / completed / skipped / cancelled, a patient's previous and upcoming appointments
from the Patients page, multi-branch scheduling, schedule-change requests, queue ticket actions,
doctor analytics and synthetic demo data.

**Reconciled before writing.** Several items already existed and are not re-implemented: the
dashboard's `date=` selector and facility-day default, the DR-SCOPE-01 doctor/branch scope, the
DR-SCOPE-02 per-status queue breakdown, the paged and filtered appointment list, the doctor-scoped
single patient read, queue **priority**, **reorder** and **reinsert**, and appointment **transfer**.
Absent, and now shipped: a list behind a daily total, clickable tiles, upcoming/pending totals by
window and by branch, a patient's previous/upcoming visits in the UI, and one shared
status-to-bucket rule.

**Shipped (read-only; no migration, no write route, no queue action, no seed, no deployment).**

- `backend/common/appointment_view.py` — `APPOINTMENT_STATUSES`, `STATUS_BUCKETS`/`bucket_of`,
  `PENDING_STATUSES`, `bucket_counts`. `dashboard.py` now uses it instead of its inline mapping, so
  a tile and the list it opens are counted by the same code.
- `backend/appointment/worklist.py` — `GET /api/v1/worklist/day` (a bucket opens a list whose counts
  still describe the whole day; `day_total` vs `total`; `queue_status` separate from `status`; phone
  gated by `patient.read`), `GET /api/v1/worklist/upcoming` (fixed 7/30/90-day windows, a horizon
  that cannot narrow them, `by_branch`, `by_doctor`, `next_appointment_date`), and
  `GET /api/v1/worklist/patients/{id}/appointments` (`previous` / `upcoming` split on the facility
  today, `truncated`, no clinical text, booking `notes` deliberately omitted).
- `appt_filters.scoped_branch_id` — one branch answer shared with `dashboard.py::_scoped_branch`.
- Frontend: `lib/worklist/day.js`, `lib/patients/history.js`, `components/PatientHistoryPanel.js`;
  the six dashboard tiles are unchanged in shape and are now buttons (bucket tiles open their
  bucket, *Waiting* opens `/queue`); a day table, an upcoming panel and a patient history panel; a
  patient row on the Patients page opens the same panel; 11 i18n keys in both languages.

**Scope is inherited.** Tenant from the token, branch from the token (foreign branch = non-disclosing
404), doctor/assistant assignment scope, plus `patient.read` and the patient-service predicate for
the history. A colleague's doctor id, a foreign branch and an out-of-scope patient all answer with
the same 404 an unknown id gets. DR-SCOPE-01 and DR-SCOPE-02 are unchanged; their own suites re-run
green.

**Defects found while building, disclosed.** D-W1 — the missing `/api/v1/worklist` Next rewrite,
caught by the existing `next-config-rewrites` test rather than by inspection; without it every new
screen would have read Next's own 404 through the browser origin. D-W2 — the first history
implementation reversed the whole upcoming list for "soonest first" and put the farthest date first;
replaced with an explicit `(date, time)` sort. D-W3 — `permission_check` imported from
`common.auth` instead of `common.permissions`; caught by the first import smoke check.

**Tests, real results.** `backend/tests/test_doctor_worklist.py` **27 passed** (disposable SQLite,
real JWTs, production dependency chain). DR-SCOPE-01/02 regression:
`test_doctor_schedule_and_queue_scope.py` + `test_doctor_scope_isolation.py` **63 passed**.
`frontend/tests/doctor-worklist.test.mjs` **27 passed**; full frontend suite **797 tests, 795
passed, 0 failed, 2 pre-existing skips**; `npm run build` **exit 0**, 14/14 pages.
`test_operational_reports.py`, `test_report_export.py` and `test_report_export_api.py` were
attempted and **refused by the A-3 fail-safe harness** (`AMSDP_TEST_MODE=destructive` required,
target `postgresql://amsdp@127.0.0.1:5433/amsdp`); the mode was not set, the target was not touched,
and they are reported **unexecuted** (`.clinerules` §13.5).

**Evidence.** `docs/implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md`
(§1 reconciliation, §3 implementation and contracts, §4 defects, §6 tests, §7 what is not claimed,
§8 the remaining packages and their blockers). Docs Index Revision 116 and the `implementation/` row.

**Status.** IMPLEMENTED and TESTED; **not VERIFIED** (no live API call, no browser run, no
deployment), **nothing ACCEPTED**. Carried forward unchanged: **P10**, **DV-6**, **D-8**,
**O-MP33-6**, and DR-SCOPE-02's §9.1 `200`-vs-404 question. Raised for DR-WORK-03 rather than
patched here: a doctor who serves two branches still reads one branch per token, so `by_branch`
answers the multi-branch question for an organization-wide reader only.

**Next packages and what blocks them.** DR-WORK-02 (queue hold, internal notes, queue-level
transfer — needs owner decisions on hold semantics, note visibility and transfer notification, plus
migration approval for any new state); DR-WORK-03 (multi-branch token scope and travel/conflict
rules); DR-WORK-04 (schedule-change requests — new entity, approval workflow, impact analysis before
any change, migration approval); DR-WORK-05 (doctor analytics — `/dashboard/period` is already
doctor-scoped); DR-WORK-06 (synthetic demo data — a written plan and explicit approval before any
seed runs).

**Publication (`.clinerules` §14.1).** Published as **`88fa21e`** —
`feat(doctor-work): DR-WORK-01 day view, upcoming totals and patient history` — seventeen files,
+2,430/−34: the two backend modules (`common/appointment_view.py`, `appointment/worklist.py`), the
three edited backend files (`appt_filters.py`, `dashboard.py`, `main.py`), the backend test module,
the two frontend libraries, the shared panel component, the two pages, `i18n.js`, `next.config.js`,
the frontend test module, this register section, the Docs Index row with **Revision 116**, and the
implementation record. `git push origin hackathon-mvp` reported `de3ee6b..88fa21e`, and
`git ls-remote origin hackathon-mvp` answered `88fa21e4abe2eb0d962c7be742137a641cabe3e1`, equal to
the local `HEAD`. The commit message states what was and was not verified, that the three report
suites were refused by the fail-safe harness, and that nothing is ACCEPTED. The Ubuntu host remains
at `f97c1d3`: this package was **not deployed**, no image was rebuilt and no service was restarted —
deployment is a separate approval. This paragraph was written after the push, so the SHA of the
commit that carries it is not recorded here; `git log` is the record of it.

---

## §75 — DR-WORK-01 assessed for deployment: safe to deploy, and nothing deployed (2026-12-03)

**A readiness phase, not a deployment.** DR-WORK-01 sits on `85c4667` and had never been on the demo
host. Before asking for authority to change that, the question "what would this run actually do?" was
answered non-destructively: `git rev-parse`, `git status`, `git ls-remote`,
`git merge-base --is-ancestor`, `git diff --name-only`, `docker compose ps`, `docker image ls`,
`docker compose exec … ls / grep`, `psql SELECT`, `curl`, and file reads. Nothing was built, pulled,
merged, restarted, migrated, seeded or written; the only database contact was three `SELECT`s.

**The three checkouts.** Workstation `85c4667ceac3bc86b14be300bf74181b2f9518c0` = `origin/hackathon-mvp`
= `git ls-remote`; host `/home/shomonrobie/amsdp` at `f97c1d3303bc54e7da9a955396db73260c33acbe` with a
clean **tracked** tree. `git merge-base --is-ancestor f97c1d3 85c4667` → **exit 0**: the update is a
fast-forward, over **18 paths** (15 code/test, 3 documentation, no migration, no model, no compose file,
no Dockerfile, no requirements file, no environment file).

**Four things worth recording, because each could have misled a deployment.**

1. **The host still cannot fetch** — `git ls-remote origin hackathon-mvp` on the host answers
   `git@github.com: Permission denied (publickey)`. The transport is a verified bundle plus `scp`, as in
   §71 and §73; a `git pull` is not available and must not be attempted.
2. **`[ahead 82]` is not a divergence.** The host's `git status -sb` prints it against a
   **stale remote-tracking ref** left from before DR-SCOPE-01. The authoritative comparison is the
   workstation's `git ls-remote`, read there.
3. **Five untracked owner artefacts** exist only on the host: the O1 netfilter proposal (245,460 B), the
   readiness/recovery run (33,424 B) and three files under `docs/qwaiting/`. A fast-forward cannot touch
   an untracked file and **no incoming path collides** with any of them; the count must read exactly
   five before and after the merge. `.env` is gitignored, not in the change set, and was not read.
4. **The running images contain none of the code.** `/app/worklist.py` and
   `/app/common/appointment_view.py` do not exist, `bucket_of` is 0 in `/app/dashboard.py`, `worklist` is
   0 in the image's `next.config.js`, `dayList` appears nowhere in `/app/.next`; live,
   `GET :8115/api/v1/worklist/day` → **404** while `GET :8115/api/v1/dashboard/today` → **401**. The
   proof is content, not uptime.

**Scope, and why the count is two but the habit is nine.** Only `appointment` (the new router, the
shared counting rule, the refactored dashboard) and `frontend` (pages, i18n, the `/api/v1/worklist`
rewrite baked into `/app/.next` by `npm run build`) strictly need rebuilding —
`backend/appointment/Dockerfile` copies `common/` into all eight backend images, so the DR-SCOPE-02
precedent of rebuilding **all nine** remains the recommended option, leaving `db` untouched.

**No migration, checkably.** `python -m alembic heads` = **`c9a2f4b8d1e7`**; live `alembic_version` =
**`c9a2f4b8d1e7`**; nothing under `backend/alembic` and no `backend/common/models.py` in the change set;
no dependency, no environment variable, no DDL, no seed. A read-only baseline is on record for the
no-write proof — organizations **421**, patients **2,994**, appointments **2,384**, queue_entries **51**,
audit_events **20,743**, plus today's two status distributions. The three report suites stay
**unexecuted** behind the A-3 fail-safe harness; the deployment does not make them pass and will not be
described as doing so.

**Verdict: SAFE TO DEPLOY — and nothing was deployed.** The assessment names the ten-step scope, the
rollback levels that are still armed (`pre-drwork01` to be created; `pre-drscope02` and `pre-f5a` still
present) with the rule that `appointment` and `frontend` roll back **together**, and a ten-point
post-deployment verification plan that includes the live dashboard-equivalence assertion (**R-1**,
because the tile counts now come from a shared helper) and the paired 404/403 scope assertions.
Four decisions are put to the Product Owner: **D-R-1** rebuild two or nine, **D-R-2** authorise the run,
**D-R-3** take a backup although nothing writes, **D-R-4** include a browser walk-through. **Until those
are answered, nothing runs.** New open items: **O-R-1** (`docs/qwaiting/` is outside the §11 subfolder
set, recorded and untouched), **O-R-2** (stale remote ref, SSH-only origin), **O-R-3** (two owner
documents exist only on the host).

**DR-WORK-03 recorded, not taken.** A separate decision brief sets out branch-specific tokens (one
active branch per session), branch-specific queues (already the data model), a branch picker backed by
the principal's real assignments (`doctor_branches` already exists), and an optional read-only combined
overview — Options C (client-side filter) and D (one login per branch) rejected, the schema consequence
stated honestly (core: no migration; a non-doctor multi-branch table or a switch-audit table: migration
and separate approval), questions **Q-1…Q-5** awaiting the owner. **Nothing in DR-WORK-02, DR-WORK-04 or
DR-WORK-06 was started.**

**Documents.** `deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` and
`decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`; both indexed,
Docs Index **Revision 117**. No file moved, renamed or deleted; no migration ran, so no manifest entry.

**Status.** Readiness assessed. DR-WORK-01 remains IMPLEMENTED and TESTED, **not VERIFIED**, **not
deployed**, **nothing ACCEPTED**; the host remains at `f97c1d3`. Carried forward unchanged: **P10**,
**DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1.


**Publication (`.clinerules` §14.1).** Published as **`bbe263e`** —
`docs(dr-work-01): readiness assessed - safe to deploy, nothing deployed` — four files, **+739/−0**:
the two new documents (`deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md`,
460 lines, and `decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`,
151 lines), the Docs Index (two rows, **Revision 117**, 51 lines) and this section (77 lines). No code,
no test, no migration, no compose or environment file was touched: the commit is documentation only,
and the only "check" that applies to it is that both documents were re-read after writing and their
section structure, tables and cross-references verified. `git push origin hackathon-mvp` reported
`85c4667..bbe263e`, and `git ls-remote origin hackathon-mvp` answered
`bbe263eaf1bb687a88d24a709c3e8ab7e41ad7c0`, equal to the local `HEAD`. The Ubuntu host remains at
`f97c1d3`: **nothing was deployed, rebuilt, restarted, migrated or seeded**, and no service was touched.
This paragraph was written after the push, so the SHA of the commit that carries it is not recorded
here; `git log` is the record of it.

---

## §76 — DR-WORK-01 deployed to the Ubuntu host and verified live: nine images rebuilt, the database untouched, 178/178 API and 50/50 browser assertions (2026-12-03)

**The authorisation.** §75 recorded a readiness verdict and four open decisions. The Product Owner
answered all four on 2026-12-03 — **D-R-1** rebuild **all nine** application services and **not** the
`db` container; **D-R-2** deployment authorised, 10–15 minutes allowed; **D-R-3** take and verify a
fresh backup even though nothing writes; **D-R-4** perform **both** the complete API assertion suite and
the browser walk-through — and fixed five pre-conditions: repeat the host and repository checks,
confirm the five untracked owner artefacts, preserve the current database revision and data, tag the
images for rollback, and use the verified bundle transport rather than `git pull`. Nothing else was
authorised: **no migrate, seed, reset or database write, and no `.env` change.**

**Pre-flight, all read-only.** Host `f97c1d3303bc54e7da9a955396db73260c33acbe`, tracked changes **0**,
**5** untracked owner artefacts (two deployment documents and three `docs/qwaiting/` files) each
hashed; ten containers **10/10 healthy**; `alembic_version` = **`c9a2f4b8d1e7`**; organizations 421,
patients 2,994, appointments 2,384, queue_entries 51, audit_events **20,743**; and the content proof
that the running images carried **none** of the code (`/app/worklist.py` absent, `bucket_counts` 0,
`worklist` 0 in the image's `next.config.js`, `dayList` absent from `.next`, live `worklist/day`
**404**).

**The deployment, in the order the owner fixed.** (1) **Backup first (D-R-3)**:
`amsdp_amsdp_20261203-185526.sql.gz`, **1,784,367 B**, `gzip -t` OK,
`sha256 8fdf65d3355e131c548686d2450b0d57637aa9e40a020376238b2db322789d89`, spot counts 421 / 2,994.
(2) **Rollback armed**: nine `amsdp-<svc>:pre-drwork01` tags, each ID equal to the `:latest` that was
running; the two older levels (`pre-drscope02`, `pre-f5a`) left in place; `db` never tagged.
(3) **Code by bundle, not `git pull`**: `git bundle` 89,853 B → `scp` → `fetch` → `merge --ff-only`,
host `f97c1d3` → **`f8211e08c68ef3043b99697d3cff9459cb4d65d5`**, 20 files, **+3,824/−34**, tracked
changes 0 after, and the five artefacts re-hashed to the **same five SHA-256 values**.
(4) **`_tools/amsdp_rebuild.sh --all`** rebuilt and recreated the nine application services, waited for
readiness and verified them: *every service is ready*, 10/10 healthy, `appointments/list` 401,
`/appointments` 200. `amsdp-db-1` appears in neither the build nor the recreate list and its `Created`,
`StartedAt` and `Image` are **byte-identical** before and after. **No rollback was needed.**

**No-write proof.** Three snapshots (pre 12:55:02 UTC, post-rebuild 12:59:09, after verification
13:07:51): `alembic_version` unchanged, and organizations, branches, staff_users, doctors,
doctor_branches, patients, appointments, schedules, schedule_sessions and queue_entries **identical** in
all three, as are today's two status distributions and the per-doctor queue population. The only table
that grew is `audit_events` (**20,743 → 20,785**, §76.2).

**Deployed-code proof.** Five markers flip inside the running containers: `/app/worklist.py` and
`/app/common/appointment_view.py` **present**; `bucket_counts` **3** in `/app/dashboard.py`;
`worklist` **3** in `/app/main.py`; `worklist` **1** in the built `/app/next.config.js`; `dayList` in
**5** `.next` chunks. The live routes flip as a consequence: `:8115/api/v1/worklist/day` **404 → 401**
and `:3100/api/v1/worklist/day` (through the rewrite) **404 → 401**. One readiness marker named the
wrong symbol (`bucket_of` reads 0 because `dashboard.py` imports `bucket_counts`) — corrected in the
record as **D-1**, not "fixed" in the code to satisfy a probe.

### §76.1 Verification — 178 API assertions and 50 browser assertions, zero failures

**API (178/178, `OVERALL: PASS`)** as six real principals (doctor, dr_anwar, dr_sabrina, receptionist,
assistant, org_admin), every request a `GET` except sign-in, every expectation read from the database at
run time. **P0** the six tokens carry the right role/org/branch/doctor and the facility day is
2026-12-03; **D** the day list's `counts` equal the database, all **nine dashboard tiles equal the day
list counts** (the live answer to readiness **R-1**), each of the nine buckets opens **exactly** its
tile's count with the whole-day counts and total preserved, unknown bucket **422**, and every row's
`queue_status` equals its queue entry; **D2** the same equivalence for the receptionist (24 rows), the
org admin (30), the assistant (6) and Dr Anwar (0); **U** windows exactly 7/30/90 = 24/28/28 against the
database, `by_branch` only the doctor's own branch and summing to the total, `horizon=7`/`30` **422**,
`horizon=180` accepted, and the receptionist's total **82** (her branch) not the organization's **134**;
**H** history splits on the facility day with previous most-recent-first and upcoming soonest-first,
`truncated` false at 200 and true at `limit=1`, every row's doctor in scope, **and an out-of-scope
patient is the same 404 with a body identical to an unknown id's**; **S** colleague `doctor_id`
**404**, foreign branch **404** on the day list and on upcoming, receptionist naming another branch
**404**, assistant naming another doctor **404**, naming themselves 200 with the same rows, and the
wider readers unfiltered; **N** all three routes **401** without a token through the service and
through the frontend rewrite — a JSON detail rather than a Next 404 page — with an unknown worklist
route a real **404**; **F** eleven business tables unchanged during the run.

**Browser (50/50, `OVERALL: PASS`)** with real Chromium on `:3100`, signing in through the real form,
locale English, expectations exported from the database. Dr Kamal's six tiles read **0/1/1/1/1/1**;
*Checked-in* opens `Day patient list · Checked-in` `2026-12-03 · 1 / 6` with exactly **1** row;
*Completed* opens `1 / 6`; the tiles still show the whole day while a bucket is open; *Booked* opens
`0 / 6` with the empty state; the upcoming panel reads `Next days 7: 24 · 30: 28 · 90: 28` with
*Pending by branch* **Main Branch 28**; a row's patient name opens *Patient appointment history —
Shirin Sultana* with **Upcoming visits 1** and **Previous visits 6** and no clinical text; `/patients`
still reports **60** and opens the **same** panel; Dr Anwar's tiles are all 0 with his upcoming
**7 / 7 / 7**; Dr Sabrina's are her own zeros, `0 / 0`; the receptionist reads the branch
(`0/4/5/4/4`, `4 / 24`). Ten screenshots on the host in `/tmp/drwork01_shots/`.

### §76.2 The audit trail, and the honesty about the runs

`audit_events` **20,743 → 20,785**: **42** rows, all `request.denied` — `worklist/day` 14 (doctor 10,
assistant 2, receptionist 2), `worklist/upcoming` 6, history 2 (the unknown id and the out-of-scope
patient), and **20** `organization` `/branches/<id>/facility` 404s for five branches that a doctor does
not hold, produced by the shell while rendering pages. Append-only and **left in place**; **nothing else
was written**. Logs: `appointment` 263 lines, `frontend` 11 lines, **zero** matches for
`traceback|error|exception|critical|alembic|migrat|seed`, and **0** restarts for the nine services.

**Two runs were corrected, and both corrections were in my expectations (D-3):** the receptionist's
upcoming total (the payload does not echo `scoped_branch_id` on that route — **D-2**), which patient the
*Checked-in* bucket opens, and Dr Anwar's upcoming figures (7, not 0). Each expectation was re-derived
from the database and the run repeated; the figures above are the clean re-runs, the earlier ones are
disclosed, and **no assertion was weakened or deleted** to reach a PASS. **D-4** records the 20 frontend
`facility` 404s as a behaviour `AppShell` produces and this package did not change; **D-5** that one
readiness probe named a page this package never creates.

**Documents.** `deployment/AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md`
(34,914 B / 515 lines); indexed, Docs Index **Revision 118**. No file moved, renamed or deleted; no
migration ran, so no manifest entry.

**Status.** DR-WORK-01 is **IMPLEMENTED, TESTED, DEPLOYED and VERIFIED** on the Ubuntu host;
**nothing is ACCEPTED** (the owner's act). The three report suites remain **unexecuted** and are not
described as passing; DR-WORK-03 **Q-1…Q-5** remain unanswered and no code was written for them; the
multi-branch token limitation (R-4) is unchanged. Carried forward unchanged: **P10**, **DV-6**, **D-8**,
**O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**.

**Publication (`.clinerules` §14.1).** Published as **`20936c0`** —
`docs(dr-work-01): deployed to Ubuntu and verified live - 178/178 API, 50/50 browser` — three files,
**+692/−0**: the deployment record (515 lines), the Docs Index (one row, **Revision 118**, 68 lines) and
this section (109 lines). No code, test, migration, compose or environment file was touched: the
deployment itself had already shipped as code at `f8211e0`, and this commit is its evidence. `git push
origin hackathon-mvp` reported `f8211e0..20936c0`, and `git ls-remote origin hackathon-mvp` answered
`20936c04ca0230be0c13699d9714aaeb4ece8e5b`, equal to the local `HEAD`; the working tree was clean
afterwards. The Ubuntu host remains at **`f8211e0`** — the deployed, verified tip — because the two
later commits are documentation only and the host carries no documentation need; it holds ten healthy
containers, 5 untracked owner artefacts, tracked changes 0, `appointments 2,384 · queue_entries 51 ·
audit_events 20,785`, and `alembic_version c9a2f4b8d1e7` at the close of the session. This paragraph was
written after the push, so the SHA of the commit that carries it is not recorded here; `git log` is the
record of it.




---

## §77 — DR-WORK-03: a doctor works one branch per session, and the all-branches overview never merges a queue (2026-12-03)

**What triggered it.** The Product Owner **approved DR-WORK-03** on 2026-12-03 and named six required
outcomes: branch-specific appointment and queue tokens; a branch picker showing only the branches
assigned to the logged-in doctor; separate branch-specific schedule, appointment and queue views; an
optional read-only all-branches overview; no merging of actual queue entries across branches; and
backend enforcement of branch assignment and access scope. Two constraints bounded the work — **no
database migration** without separate approval, and **no seeding, mutation or deployment** of the
Ubuntu demo environment without explicit approval.

**Reconciled before writing — what already existed.** Re-implementing any of it would have been waste
and, worse, a second source of truth:

* branch-scoped reads: `appt_filters.apply_branch_scope` / `scoped_branch_id`, `require_branch_access`,
  `branch_accessible` already confine every appointment, schedule and queue read to the token's branch;
* per-branch data: `Schedule.branch_id`, `ScheduleSession.branch_id`, `QueueEntry.branch_id` — a
  two-branch week, and separate queues, are the **current** model, not a change;
* the assignment data: `doctor_branches(doctor_id, branch_id, is_primary, status)`, unique per pair,
  exactly one `is_primary`;
* `GET /api/v1/me/branches` (organization service) and a client-side branch selector in `AppShell`;
* the service-wide denial audit (owner decision Q-2), which records every 403/404/422.

**Therefore branch-specific schedules, appointments and queues needed no service change at all.** What
was missing was the *session*: a doctor's permitted set, an act that moves the session to one of those
branches, and a read-only view across them. That is what this package adds.

**Shipped (no migration, no seed, no write route, no deployment).**

* `backend/common/branch_scope.py` (**new**) — `permitted_branches` / `permitted_branch_ids` /
  `branch_permitted` / `active_doctor_branches`. One function answers "which branches may this person
  work in?": a doctor's **active** `doctor_branches` rows (joined to `branches` so another
  organization's branch can never enter the set) ∪ the branch their staff record holds; every branch of
  the organization for `org_admin` / `super_admin` / `platform.cross_org`; for every other role the
  staff branch only — **Q-3 is deferred, not guessed**.
* `GET /api/v1/me/branches` (organization service) — returns that permitted set. Existing callers are
  unaffected: every previous field is still present (`id`, `organization_id`, `name`, `code`,
  `address`, `phone`, `status`, `created_at`) and three are added (`is_primary`, `source`,
  `is_staff_branch`).
* `POST /api/v1/staff/session/branch` (identity service) — the **branch-selection act**. The requested
  branch is checked against the permitted set; inside it, a token is re-issued with that `branch` claim
  and the switch is audited (`session.branch.switched`, previous → new, actor, role, target branch).
  Outside it — unknown, another organization's, or an assignment that is not active — the answer is the
  **non-disclosing 404** an unknown id gets, and the denial audit records it. A blank value is a 422. A
  switch to the branch already active re-issues a token but writes no row: nothing changed.
* `common/auth.py` — `_reject_unpermitted_doctor_branch`: a **switched** doctor session is re-validated
  on every request, so deactivating an assignment ends that session on the *next call* rather than at
  token expiry. Two deliberate narrowings keep the blast radius small: it runs only when the claim
  **differs** from the staff record's branch (a default session costs no extra query and behaves exactly
  as before), and only for the roles whose session may hold more than one branch (`doctor` today).
* `GET /api/v1/worklist/branches` (appointment service) — the **read-only overview**: per permitted
  branch, today's bucket counts, today's queue breakdown and the pending 7/30/90-day windows, plus a
  `totals` block that sums **figures**. `read_only: true`, `actionable: false`, and **no patient name,
  id or mobile in the payload at all**; an unassigned doctor is the same 403 "doctor scope required" the
  day list gives.
* Frontend — `lib/branch/context.js` (pure rules: how many branches, which is active, how the overview
  is normalised); `AppShell` now performs the switch **through the endpoint** and stores the re-issued
  token, offers the picker only when more than one branch is permitted, shows the branch name when there
  is one and says *"no active branch assignment"* when there are none; `pages/branch-overview.js`
  renders the overview with no write control of any kind; eight i18n keys in both languages; and a new
  login clears the saved branch so a stale session cannot send a `branch_id` its token does not hold.

**What did not change, by design.** The tenant key is still `organization_id` (no second tenant column);
no table, column or migration was added; `common/permissions.py` is untouched and the permission mirror
test still passes; no queue entry is created, moved, called or merged anywhere in this package; and the
DR-SCOPE-01/02 predicates were not edited — a **permitted** branch that is not the session's branch is
still a non-disclosing 404, which the tests assert explicitly.


**Defects and corrections found while building, disclosed.**

* **D-W3-1 — my expectation was wrong, not the code.** The first version of the pending-totals test
  expected *one* pending appointment for Alpha; the API answered **three**, correctly: "pending" is
  `common.appointment_view.PENDING_STATUSES` from the facility today forward, and today's own `BOOKED`
  and `CONFIRMED` bookings are not history yet. The expectation was re-derived from the definition and
  the test reworded so the rule is visible; **no assertion was weakened** and the code was not changed
  to fit the expectation.
* **D-W3-2 — `identity/models.py` declares its schemas twice.** `StaffUserResponse` and `TokenResponse`
  each appear twice in that module (a historical duplicate; the later definition wins). The new
  `BranchSwitchRequest` / `BranchSwitchResponse` were first placed beside the *first* `PermissionCheck`,
  which would have extended the **first** `TokenResponse` and silently dropped the richer staff fields
  from the switch response. They are now declared **after** both definitions, with the reason in a
  comment. Caught by reading the module, before any test ran.
* **D-W3-3 — a tooling slip in this session, disclosed for the record.** One edit to the new backend
  test module was anchored on line numbers that had shifted, which spliced functions into the wrong
  place; the file was rebuilt from scratch rather than patched further. The final file compiles, passes
  28 tests, and nothing half-written reached the tree — but a mis-anchored edit is exactly how a broken
  module gets committed, so it is recorded rather than tidied away.
* **D-W3-4 — `tests/test_dashboard.py` cannot run in this environment.** It needs a live PostgreSQL and
  errors with `psycopg2.OperationalError` (no server at the configured target) on this Windows
  workstation. That is the environment, not this change: the module is one of the DB-backed suites that
  have never run from Windows (`.clinerules` §13). It is reported **unexecuted**, not failing.
* **D-W3-5 — my first picker implementation would have narrowed an organization-wide role.** The first
  version of `AppShell` took the server-offered default branch whenever no branch was saved — which for
  an `org_admin` whose staff record holds no branch meant re-issuing the token for one branch and
  reloading. That silently replaces an organization-wide default with a single branch, and the DR-WORK-01
  live run is the evidence that the difference is real (the org admin read 30 appointments; a
  single-branch reader read 24). The fallback is now taken **only for `role === 'doctor'`**, and a
  frontend test pins the guard ahead of the call. Found by self-review before publication, fixed, tested;
  no organization-wide role's behaviour changes.

**Tests, real results.**

| Suite | Result |
|---|---|
| `backend/tests/test_doctor_multibranch.py` (**new**, disposable SQLite, real JWTs, production dependency chain) | **28 passed** |
| DR-WORK-01 regression — `tests/test_doctor_worklist.py` | **27 passed** |
| DR-SCOPE-01/02 regression — `test_doctor_schedule_and_queue_scope.py`, `test_doctor_scope_isolation.py`, `test_doctor_directory_scope.py` | **passed** (in the 228 below) |
| Every SQLite-based module touching this surface (the three above plus `test_queue_slip.py`, `test_token_numbering.py`, `test_wave2_seat_allocation.py`, `test_wave3_queue_lifecycle.py`) | **228 passed**, 0 failed |
| `frontend/tests/doctor-multibranch.test.mjs` (**new**) | **23 passed** |
| Full frontend suite (`npm test`) | **820 tests, 818 passed, 0 failed, 2 pre-existing skips** |
| `npm run build` | **exit 0**, `/branch-overview` emitted (15 pages) |
| Whole-suite collection (`pytest tests --collect-only`) | **1,340 tests collected**, no import error |

The 28 new backend tests cover, by name: the permitted set for a multi-branch doctor (inactive
assignment, foreign branch and non-doctor second branch all absent), a single-branch doctor, a doctor
with no staff branch, an unassigned doctor, receptionist/assistant single-branch (**Q-3**), an org
admin's organization-wide set, no credential material in the payload; the switch re-issuing a token with
the chosen claim; the identical 404 for an inactive assignment, a foreign branch and an unknown id; a
receptionist and an unassigned doctor refused; a blank branch as 422; the audit row with both branches;
a no-op switch writing no row; a refused switch recorded as a denial; a switched token reading only its
branch (appointments, queue, upcoming); a **permitted** branch still a 404 from another session;
revocation ending the switched session and restoring it; the overview keeping branches separate, summing
figures only, carrying no patient data, refusing an unassigned doctor, covering the organization for an
org admin; and the DR-SCOPE-01 colleague-404 and DR-WORK-01 tile/list equivalence regressions.


**Governance and skill compliance (`.clinerules` §6).** Domains: backend API/service endpoints,
authentication and RBAC, multi-tenant org/branch isolation, dashboard/analytics reads, audit, and
frontend UI. Documents applied: `docs/decisions/AMSDP_DR_WORK_03_…Decision_Brief_V1.0.md` (§1–§9, the
brief read in full and its §9 written from the owner's approval), `docs/implementation/AMSDP_DR_WORK_01_…`
(the read scope this package extends), the Business Rules §7–§8 and §24–§30 through the existing
predicates rather than by restatement, `docs/governance/AMSDP_Docs_Index_V1.0.md` (§12 step 3, read
first), and `.clinerules` §3, §7, §11, §12, §13, §14. No skill package is installed (§5), so none is
claimed: the work used the governance documents and the existing architecture (`.clinerules` §5 requires
that be said plainly). §3's non-negotiables were held: no secret or token material logged or returned; the
UI is not the boundary (every figure and every branch comes from the server, and a forged branch id is a
404); the tenant key is unchanged; denials are recorded; the audit trail was appended to, never rewritten;
no migration, because none was approved.

**What is not claimed.** This package is **IMPLEMENTED and TESTED**. It is **not VERIFIED**: no live API
call and no browser run against a deployed stack were made, and **nothing was deployed** — the Ubuntu
host still runs the DR-WORK-01 images (`f8211e0`) and deployment needs its own authorisation
(`.clinerules` §14.3). **Nothing is ACCEPTED** (the owner's act). The DB-backed backend suites
(`test_dashboard.py` among them) and the three report suites remain **unexecuted** in this environment
and are not described as passing; `test_demo_dataset_scratch.py`, `test_seed_atomicity.py`,
`test_seed_config_preflight.py` and the synthetic-scenario modules were **refused by the A-3 fail-safe
harness** (`AMSDP_TEST_MODE`/`AMSDP_TEST_TARGET`/`AMSDP_TEST_CONFIRM` required, target
`postgresql://amsdp@127.0.0.1:5433/amsdp`); nothing was run against it and nothing was touched.

**Open items, carried visibly.**

| Item | State |
|---|---|
| **O-DRW03-1** — does a branch switch require a *reason* (Q-2's second half)? | Open. Switches are audited with from/to; no reason field |
| **Q-3** — non-doctor multi-branch (receptionist, assistant) | Open. Needs a migration or a grant-only decision; the permitted set stays single-branch |
| **Q-5** — travel time, cross-branch conflict rules | Open, out of scope; a doctor may still be booked in two branches at once |
| A non-doctor's already-issued branch claim is not re-validated per request | Recorded limitation, pre-existing, not widened here |
| **P10**, **DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3** | Unchanged, still carried |
| DR-WORK-03 deployment and live verification | Not requested, not authorised, not done |

**Documents.** `decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`
**§9** (decision + Q-1…Q-5 reconciliation, §1–§8 preserved); `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md`
**Appendix L (Amendment A-9)**; `governance/AMSDP_Docs_Index_V1.0.md` **Revision 119** and the brief's
row measurements. No file moved, renamed or deleted; no migration ran, so no manifest entry is required.

**Publication (`.clinerules` §14.1).** Published as **`4248d5e`** —
`feat(doctor-work): DR-WORK-03 branch sessions, picker and read-only all-branches overview` —
**seventeen files, +2,460/−41**: the new `common/branch_scope.py` and the four edited backend modules
(`appointment/worklist.py`, `common/auth.py`, `identity/main.py`, `identity/models.py`,
`organization/main.py` — five files, of which `branch_scope.py` is new), the new backend test module,
five frontend files (`components/AppShell.js`, the new `lib/branch/context.js`, the new
`pages/branch-overview.js`, `lib/i18n.js`, `pages/index.js`), the new frontend test module, and four
documentation files (the brief's §9, the register's §77, the roadmap's Appendix L, the Docs Index row and
**Revision 119**). `git push origin hackathon-mvp` reported `dc34ddf..4248d5e`, and
`git ls-remote origin hackathon-mvp` answered `4248d5e2e8d55db3e0925c6d363351eb90add70b`, equal to the
local `HEAD`; the working tree was clean afterwards. No migration, seed, compose file or environment
file was touched, and **no deployment was performed**: the Ubuntu host remains at **`f8211e0`**, the
DR-WORK-01 tip, because this package has no deployment authorisation. This paragraph was written after
the push, so the SHA of the commit that carries it is not recorded here; `git log` is the record of it.

**D-W3-6 — a cosmetic defect in the commit subject, disclosed rather than hidden.** The commit message
was written through a UTF-8 file by PowerShell 5.1, which prepends a byte-order mark; the subject line
therefore begins with an invisible **U+FEFF** before `feat(…)`. The message body, the diff and every
document are unaffected, and nothing is rewritten — published history is not amended (`.clinerules`
§14.2). The fix for next time is `utf8NoBOM`/`[IO.File]::WriteAllText`. Recorded because "the commit
message is clean" would otherwise be a claim a reader could check and find false.

---

## 78. DR-WORK-03 — deployment readiness assessed: **SAFE TO DEPLOY**, and nothing deployed

**Date:** 2026-12-03. **Package:** DR-WORK-03 (§77, published at `919d96d`). **Phase:** the
non-destructive readiness phase the Product Owner asked for, before any authorisation to deploy.
**Deliverable:** `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` (18 sections).

**Verdict: SAFE TO DEPLOY**, subject to six decisions (**D-W3-1 … D-W3-6**), in an exactly-bounded scope.
**Nothing was deployed, restarted, migrated, seeded or written**: every host command was read-only, every
database statement was a `SELECT`, and no file was created on the host.

**What was established, with the reading behind each.**

1. **Three checkouts reconciled.** Workstation `919d96d` = `origin/hackathon-mvp` =
   remote `919d96dc487edb65d09cc097bdfc431b69a927f1`, working tree clean; host
   `f8211e08c68ef3043b99697d3cff9459cb4d65d5`, **0 tracked changes**, 3 untracked entries. The host is
   **4 commits behind**; one of them (`4248d5e`) carries executable change, the other three are
   documentation.
2. **The host's five owner artefacts are untouched** — the two `docs/deployment/` documents and the three
   `docs/qwaiting/` files re-hashed to **exactly** the SHA-256 values the DR-WORK-01 record captured, and
   no incoming path collides with any of them. `.env` and `backups/` stay out of Git and are not modified.
3. **Nine application images, not three.** `backend/common/auth.py` changed **and** now imports the new
   `common/branch_scope.py`, so the shared authorisation path moves in all eight backends together; the
   frontend carries the picker, the new page and the login-clears-branch rule. `db` is not rebuilt,
   `docker-compose.yml` does not change, and **no environment variable is added** (no `process.env` in the
   frontend diff, no new `os.environ` read in the backend diff).
4. **No migration is required.** Repository `alembic heads` = live `alembic_version` =
   `amsdp_test.alembic_version` = **`c9a2f4b8d1e7`**, and the change set contains no file under
   `backend/alembic/`. `upgrade head` must therefore be a no-op, and the run stops if it is not.
5. **The running images carry none of the code** — seven in-container markers, all zero or absent
   (`branch_scope.py` absent; `permitted_branches`, `session/branch`, `worklist/branches`,
   `_reject_unpermitted_doctor_branch` all **0**; `branch-overview` in `.next` **0 files**). No HTTP probe
   was used, deliberately: an anonymous call to an existing route would have appended denial rows, and
   this phase had to write nothing.
6. **Health and revision as found:** ten containers **10/10 healthy**, eight backends `/health` **200**,
   `postgres:16-alpine` with `StartedAt 2026-12-03T09:01:15Z`, `alembic_version c9a2f4b8d1e7`, and the
   whole-database baseline (`organizations 421`, `branches 268`, `staff_users 1,748`, `doctors 605`,
   `doctor_branches 15`, `patients 2,994`, `appointments 2,384`, `schedules 17`, `schedule_sessions 4`,
   `queue_entries 51`, `audit_events 20,790`).
7. **Rollback is already armed and will gain a level.** `pre-drwork01`, `pre-drscope02`, `pre-f5a` and
   `post-seq4` image tags exist; the nine running `:latest` ids are recorded; `pre-drwork03` will be
   tagged from them **before** the build and verified id-for-id. `db` is never tagged, because it is never
   rebuilt. The paired-rollback rule for `appointment`/`frontend` carries over from DR-WORK-01.
8. **The live-data basis for Phase 2 was measured, not assumed.** `dr_mizanur` (`demo-dr-006`) is the demo
   tenant's **only** multi-branch doctor — assigned to `demo-br-001` (primary) and `demo-br-002`, both
   `active` — and his pending appointments are **10 in `demo-br-001`** against **3 in `demo-br-002`**,
   each checkable in SQL. Tenant-wide for the facility day, `demo-br-001` holds 24 appointments and 19
   queue rows while `demo-br-002` holds **0 and 0**.

**What the phase found that limits the verification, disclosed before the run.** Assessment §11.3 grades
every Phase-2 requirement **yes / weak / not without a write** *in advance*: the "today" and "schedule"
assertions for the multi-branch doctor compare **empty results**, because he has neither today's rows nor
any schedule session in either branch; and **an inactive or revoked assignment cannot be refused live**
without a database write, because every demo `doctor_branches` row is `active` — that is **D-W3-5**. The
demo organization also holds **six** branch rows, one of them a test-created duplicate (`907face5-…`,
"Uttara Branch", `BR_UPH-003`), which an `org_admin`'s organization-wide permitted set will legitimately
include; it is **disclosed, not cleaned**, because cleaning it would be an unapproved write.

**Correction to §77's D-W3-4, stated where the claim was made.** §77 recorded that
`tests/test_dashboard.py` "cannot run in this environment". The environment changed after that was
written: a dedicated **`amsdp_test`** database exists at head, and `_tools/amsdp_test_db_env.ps1` pins it
by name contract (refusing `amsdp` and `amsdp_demo` before a credential is read) with an in-connection
`current_database()` proof. The PostgreSQL-backed modules are therefore **runnable safely against
`amsdp_test`** — never against `amsdp`. Nothing was run in this phase, because executing them writes to
the test database and Phase 1 forbade any write; the run is proposed as **D-W3-6**. This does not lift the
§13.5 rule for the application database.

**Decisions requested (assessment §13).** **D-W3-1** authorise the deployment and its window
(20–30 minutes suggested); **D-W3-2** confirm nine images rather than a narrower set (recommended);
**D-W3-3** take and verify a backup although nothing writes (recommended); **D-W3-4** verification depth,
API only or API + browser (recommended both); **D-W3-5** how to prove the inactive/revoked refusal live —
accept the tests, authorise one scoped `UPDATE` + revert, or defer; **D-W3-6** whether to run the
PostgreSQL-backed suites against `amsdp_test` in the same session.

**Blockers: none.** `B-1` the host cannot fetch from GitHub (`git ls-remote` exit **128**) — managed by
the bundle transport used three times before; `B-2` the stale remote-tracking ref that makes
`git status -sb` report `[ahead N]` — cosmetic, recorded rather than "fixed"; `B-3`
`_tools/amsdp_rebuild.sh --check` is blind to merged commits and would propose nothing on a clean tree —
managed by naming the nine targets / `--all`.

**What is not claimed.** DR-WORK-03 is **IMPLEMENTED · TESTED · published**, **not deployed**, **not
VERIFIED live**, **nothing ACCEPTED**. The host still runs the DR-WORK-01 images at `f8211e0`. No test
suite was executed in this phase and none is reported as passing; §77's 228-passing result is quoted, not
re-run. **O-DRW03-1** (switch reason), **Q-3** (non-doctor multi-branch), **Q-5** (travel/cross-branch
conflicts) and the non-doctor stale-claim limitation remain open, as do **P10**, **DV-6**, **D-8**,
**O-MP33-6**, DR-SCOPE-02 §9.1 and **O-R-1…O-R-3**.

**Documents.** `deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` (**new**);
`governance/AMSDP_Docs_Index_V1.0.md` **Revision 120** and its `deployment/` row. No file was moved,
renamed or deleted, and no migration ran, so no migration-manifest entry is required.

**Publication.** The assessment and this section were committed together as **`ec3fc87`** —
`docs(dr-work-03): assess deployment readiness - safe to deploy, nothing deployed` — **3 files,
+651/−0**, and pushed to `origin/hackathon-mvp` (`919d96d..ec3fc87`); `git ls-remote origin
hackathon-mvp` answered `ec3fc879fd6cca94584b5f46f77e94369ce56525`, equal to the local `HEAD`, and the
commit subject carries no byte-order mark (the **D-W3-6** lesson applied: the message was written through
`[IO.File]::WriteAllText` with a BOM-less `UTF8Encoding`). This paragraph was written after the push, so
the SHA of the commit that carries it is not recorded here; `git log` is the record of it. **No deployment
followed**, by design: this is the question that precedes authorisation, not the authorisation.


## 79. DR-WORK-03 deployed to the Ubuntu host and verified live: nine images rebuilt, the database untouched, 61/61 API and 48/48 browser assertions

**2026-12-03. Authorised by the Product Owner in one message, answering all six decisions of §78:**
**D-W3-1** deploy now in a 20–30 minute window — approved; **D-W3-2** rebuild all nine application images and
never rebuild/restart/recreate `db` — approved; **D-W3-3** take and verify a fresh backup — approved;
**D-W3-4** both API **and** real-browser verification — approved; **D-W3-5** **option A**, the approved tests plus
non-mutating live checks for unassigned/foreign/unknown refusals, **no** live SQL `UPDATE`/revert, with the
inactive/revoked behaviour recorded as not independently verified — approved; **D-W3-6** run the
PostgreSQL-backed dashboard/security/report batch against **`amsdp_test` only**, through the approved harness,
verifying the database identity first — approved. Standing instructions: repeat the final host checks and
verify the five owner artefacts first; verified bundle + fast-forward, never `git pull`; preserve `.env`, the
revision, the tenant data and the `db` container; do not migrate, seed, reset or write; arm the rollback tags
before rebuilding; stop and roll back on an unexpected database change, owner-file collision, security
regression or failed health check; keep the five status words distinct (nothing ACCEPTED).

**What ran — the eleven gated steps of §78 §12, in order.** Bundle (`94,691 B`, verified) → `scp` → `fetch`
(`FETCH_HEAD=99d13ab`) → `merge --ff-only` (`f8211e0..99d13ab`, **19 files, +3,850/−41**) → confirmation of
`HEAD`, tracked tree and the five artefacts (`diff` empty: **identical**; no collision with the 19 incoming
paths) → verified backup (`amsdp_amsdp_20261203-205530.sql.gz`, **1,785,942 B** compressed / 9,803,613 B, 34
tables, `gzip -t` OK, `sha256 9b1b0c22…573fb`) → **nine `pre-drwork03` rollback tags armed**, each matching its
running image → `_tools/amsdp_rebuild.sh --all` → live API verification → live browser verification → this
record. The deployed tip is **`99d13ab`**, not §78's `919d96d`: two **documentation-only** commits landed in
between (`ec3fc87`, `99d13ab`) and `git diff --name-only 919d96d..99d13ab` lists `docs/` paths only, so the code
shipped is the code the readiness assessment examined. `git status -sb` still says `[ahead 95]` — the stale ref
recorded as **B-2**, recorded rather than "fixed".

**Deployed.** Nine new image ids (`appointment 5b5d472570eb`, `audit 86ceab11689b`, `doctor dc1f2a173117`,
`frontend 4338b9355c4b`, `identity e76ffbeb1f58`, `organization a918af74069e`, `patient 31c231ced222`,
`queuing 07955c3f1a01`, `scheduling 4585955d1d01`); rebuild's own verify pass clean (`/health/ready` all ready,
`appointments/list` unauthenticated **401**); **10/10 healthy**; every `RestartCount` **0**. **`db` was not
rebuilt, restarted or recreated** — created `2026-11-15T07:43:45Z`, started `2026-12-03T09:01:15Z`, restarts 0,
image `sha256:aa6cb33c…` — identical before and after. `alembic_version` remained **`c9a2f4b8d1e7`**, and the
rebuilt containers' logs contain **0** migration/seed lines. **No migration ran.**

**Two findings about the checking itself, both disclosed.** First, the readiness assessment's §6 **marker 5**
greps the literal `worklist/branches` inside `/app/worklist.py`, a string that appears in **no** version of that
file (the route is `@router.get("/branches")` under `APIRouter(prefix="/api/v1/worklist")`), so it read 0 before
*and* after — it measured nothing (**D-W3-F2**). The endpoint is instead proved by marker 6 (`permitted_branches`
= 3 in the same file), a corrected marker 5c (`router.get("/branches")` = 1) and a live `200`. Six of the seven
markers flipped as predicted (`branch_scope.py` present; `permitted_branches` 0→3 twice; `session/branch` 0→1;
`_reject_unpermitted_doctor_branch` 0→3; **14** frontend files naming `branch-overview`), plus two additions this
record makes: **4** files naming `branch-picker`, and `BranchSwitchResponse` = 3 in identity. Second, step 6's
`alembic upgrade head` **could not be run**: no Alembic runtime exists on the host or in the images (no
`.venv/bin/alembic`; `python3 -m alembic` fails; `ModuleNotFoundError` inside `identity`), so the containers
cannot migrate themselves. The no-migration determination rests instead on four facts, including the revision
being unchanged after the rebuild and the logs carrying no migration activity.

**Verified live — API: 61 assertions, 61 passed.** Harness `var/drwork03/api.py`, every expectation read from
the database at run time. `/me/branches` returned exactly the multi-branch doctor's two active assignments
(`source=doctor_branch`, primary flagged), one branch for the single-branch doctor and for the receptionist
(**Q-3** still deferred) and all **six** organization branches for `org_admin`. A switch to `demo-br-002`
re-issued a **new token** carrying that branch with `sub`/`org`/`role` preserved, published `active_branch_id` +
the permitted set, and audited `session.branch.switched` naming `demo-br-001 → demo-br-002` for the right actor;
re-selecting the active branch wrote **no** duplicate row. The branch-scoping proof is the figures: the same
doctor, the same endpoints, **pending 10 in `demo-br-001` against 3 in `demo-br-002`**, each session seeing only
its own branch's upcoming totals, day totals, dashboard totals and queue rows, all equal to SQL — and the **old
token asking for the other branch** is a **404**, because a permitted branch is not the branch a session holds.
The refusal matrix returned **404** for an unassigned active branch, the duplicate Uttara row, a foreign
organization's branch and a random UUID — four **byte-identical** bodies — **422** for a blank branch, **404**
and **no token** for the receptionist asking for a second branch, with every refusal recorded. The overview
answered `read_only: true`, `actionable: false`, two rows with per-branch 7/30/90 windows equal to SQL
(**10/10/10** and **3/3/3**), a `totals` block that is the **sum of figures** (**13**), a separate `queue` object
per branch and **no** patient identifier anywhere in the payload; `org_admin` saw all six rows including the
duplicate (R-2, disclosed not cleaned). DR-WORK-01 reproduced exactly (tiles 0/0/1/1/1/1, day list 6, windows
**24/28/28**, queue 1/1/1, org day **30**), and DR-SCOPE-01/02 held (foreign branch, foreign patient and another
doctor's day all **404**; unauthenticated **401**). The run's own first pass had **five** failed checks, all
defects in the harness (a wrong audit column name, a queue route called without its required parameters, and one
expectation that contradicted the product's designed 404) — all diagnosed and corrected, and both passes are
recorded.

**Verified live — browser: 48 assertions, 48 passed.** Real Chromium on the host against `127.0.0.1:3100`, eight
screenshots. A single-branch doctor and the receptionist are offered **no picker** (their branch is named
instead, the DR-WORK-01 screen intact); `dr_mizanur` gets a picker with exactly his two branches, starting on his
primary; choosing Dhanmondi Branch switches the session — the header names it, `amsdp_branch` is saved and the
figures become **3/3/3** with branch A's figure gone; `/branch-overview` renders the read-only note and two rows
(**10** and **3**, totals **13**) with **0 buttons and 0 forms**, so it cannot write; a stale saved branch is
cleared by a new login and re-established from the token; `org_admin` sees six branches and six overview rows
totalling the organization's **30**. The one initially failing assertion was **mine, not the product's** (login
clears the stale value and the shell re-establishes the token's branch), and it was rewritten to state the
designed rule.

**What changed in the database: 32 audit rows, nothing else.** Ten of the eleven counted tables are
**unchanged** (`appointments 2,384`, `queue_entries 51`, `patients 2,994`, `doctor_branches 15`, …); only
`audit_events` moved, **20,790 → 20,822**: **4** `session.branch.switched` (the four successful switches) and
**28** `request.denied` (12 on the switch endpoint, 8 on `worklist/day`, 4 on the queue, 2 on `dashboard/today`,
2 on patient history) — the refusals the verification deliberately provoked. Nothing was deleted, rewritten or
tidied.

**The `amsdp_test` batch (D-W3-6): 115 passed, 1 failed, 81.25 s.** Identity proven before the first test —
`connected database = amsdp_test; alembic revision = c9a2f4b8d1e7`. The failure is
`test_dashboard.py::test_waiting_and_in_queue_are_different_populations`
(`assert body["queue"]["completed"] == 0` → `1 == 0`), and it is **not** DR-WORK-03: `status_counts` and that
assertion were both introduced by `28af6ad` (DR-SCOPE-02), the dashboard documents `queue.completed` as
*consultations finished today*, a **sibling test written with that change asserts `== 1` and passes**, the
capability report's **116/0** for this batch was committed **2026-12-02**, *before* `28af6ad`, and DR-WORK-03
touches neither `dashboard.py` nor `queue_view.py` nor that test. Live, `API queue.completed = 1` equals
`SQL = 1`. The **test's expectation is stale** (**D-W3-F1**); it was reported, **not** repaired, because editing
an assertion to make a run green without a decision is what the evidence standard forbids.

**Status.** DR-WORK-03 is **IMPLEMENTED · TESTED · DEPLOYED · VERIFIED**; **nothing is ACCEPTED**. Not verified
and not claimed: an **inactive/revoked** assignment refusal (needs a write; **D-W3-5** option A excluded it),
production scale/concurrency/load, non-doctor multi-branch (**Q-3**), the switch-reason policy (**O-DRW03-1**)
and travel conflicts (**Q-5**). Also disclosed: `org_admin`'s browser dashboard is branch-scoped by its header
context (**0** tiles against the organization's **30** today) — **pre-existing**, since the old `AppShell` also
wrote a branch context, recorded as **O-DRW03-2** for a decision on whether an organization-wide role should
carry one at all. Rollback stayed **armed and unused**: no database change, no owner-file collision, no security
regression, no failed health check.

**Documents.** `deployment/AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` (**new**, 36,921 B /
561 lines); `governance/AMSDP_Docs_Index_V1.0.md` **Revision 121** and its `deployment/` row. The harnesses live
in `var/drwork03/`, which is **workspace only** — `/var/` is gitignored, so they are not published and this
section does not claim they are. No file was moved, renamed or deleted and no migration ran, so no
migration-manifest entry is required.

**Publication.** The record, this section and Revision 121 were committed together as **`0345f7b`** —
`docs(dr-work-03): deployed to Ubuntu and verified live - 61/61 API, 48/48 browser` — **3 files, +739/−0**,
and pushed to `origin/hackathon-mvp` (`99d13ab..0345f7b`); `git ls-remote origin hackathon-mvp` answered
`0345f7b48921f83e3016339090d851de2c636db4`, equal to the local `HEAD`, and the commit message begins `100,111,99`
("doc") — **no byte-order mark** (the message was written through `[IO.File]::WriteAllText` with a BOM-less
`UTF8Encoding`). The verification harnesses were **not** published: `/var/` is gitignored, so `var/drwork03/` is
workspace-only evidence, exactly as `var/drwork01/` was. This paragraph was written after the push, so the SHA of
the commit that carries it is not recorded here; `git log` is the record of it.





## 80. O-DRW03-2 implemented: the dashboard opens organization-wide, the tenant boundary closes on a named branch, and two contract defects are corrected (not deployed)

**Product Owner decision, 2026-12-04.** O-DRW03-2 was approved and a work package ordered: an
organization-wide dashboard for `org_admin` (all branches of its own organization by default, an optional
branch selector, the active scope labelled, every figure following that one scope, organisation boundaries
enforced server-side, the doctor picker and branch-admin restrictions preserved, and regression tests for a
multi-branch organization and for cross-tenant denial) — with **D-W3-F1** and **D-W3-F2** investigated
*before* any assertion was changed, the readiness marker corrected with its validation documented, this
section and the Docs Index updated, focused commits published under §14, and **nothing deployed, migrated,
seeded or written to the live Ubuntu database** without separate authorisation.

**The defect, as measured on 2026-12-03 (§79 and this package's §1).** `org_admin`'s tiles read **0**
against an organization holding **30** appointments that day. Two causes: the page seeded its branch from
the header context and sent it (`getActiveBranch()` for *every* role), and `require_branch_access` returned
for an `org_admin` before it looked at the branch, so naming *another tenant's* branch was answered `200`
with zeros instead of the non-disclosing 404 §3 requires.

**D-W3-F1 — the contract first.** `test_dashboard.py` asserted `queue.completed == 0` with the comment "a
completed entry has left the queue". The comment's *queue* half is right and is preserved
(`active == 3`, `waiting == 2`), but `queue.completed` is not a queue population: `dashboard.py` documents
it as *consultations finished today*, `common/queue_view.status_counts` counts every status by name,
`lib/dashboard.js::queueFigures` reads it the same way, `test_doctor_schedule_and_queue_scope.py` (written
with the same change) asserts `== 1` and passes, and the live verification measured `API = SQL = 1`. The
assertion was corrected to `== 1` with the five sources written beside it — **stricter** than what it
replaced, because it now fails if the field stops counting today's completions. The same five-module
PostgreSQL batch that returned **`1 failed, 115 passed`** on 2026-12-03 now returns **`116 passed`** on
`amsdp_test`, identity proven in-connection (`connected database = amsdp_test; alembic revision =
c9a2f4b8d1e7`) and no migration, seed or create/drop.

**D-W3-F2 — the marker corrected where it is defined.** Readiness-assessment §6 row 4 greps
`worklist/branches` inside `/app/worklist.py`, a string that appears in no version of that file (the route
is `@router.get("/branches")` under a `/api/v1/worklist` prefix), so it read 0 before **and** after.
**§6.1** of the assessment now keeps the defective marker beside its correction and proves the corrected
one discriminates on the repository itself: as written `f8211e0` 0 → `99d13ab` 0; corrected
`router.get("/branches")` 0 → **1**; the unchanged marker 6 (`permitted_branches`) 0 → **3**. The lesson is
recorded for future assessments: a marker that reads the same before and after measures nothing.

**The change.** Server-side: `common/branch_scope.branch_in_organization` / `require_organization_branch`
(non-disclosing 404, never 403), applied inside `appt_filters.scoped_branch_id` and
`appt_filters.apply_branch_scope` through an **optional** `session` argument that every route in the
appointment service now passes — so `/dashboard/{today,period,audit}`,
`/worklist/{day,upcoming,patients/{id}/appointments}`, the calendar grid, the paged list and the match index
all refuse a foreign or unknown branch identically. `/dashboard/today`, `/worklist/day` and
`/worklist/upcoming` publish `scope: "organization" | "branch"` from the same decision that produced the
figures (`appt_filters.scope_kind`). Client-side: `lib/dashboard.js` gains `defaultBranchScope` (the
organization for an organization-wide role; the session's own branch for everyone else, unchanged),
`scopeOptions` (the "all branches" entry only where the server honours it) and `scopeSummary` (the label,
taken from the server's `scoped_branch_id`, with three honest outcomes: organization / branch / none);
`pages/dashboard.js` seeds its scope from that rule, renders the gated selector and states the active scope
in a `data-testid="dashboard-scope"` line; two i18n keys were added in **both** languages. The header
branch context, the branch-switch endpoint, the doctor's picker and the one-branch queue board are
deliberately unchanged.

**Tests and their real results.** Frontend: `npm test` → **840 tests, 838 passed, 0 failed, 2 skipped**
(the two skips are pre-existing JSX-compilation tests that skip because `next/dist/build/swc` is absent in
this install; neither covers the dashboard), of which **20 are new** in
`tests/dashboard-org-scope.test.mjs`. Backend without a database: **17 passed** in the new
`tests/test_dashboard_org_scope.py`, which seeds two organizations (the caller's with two branches; another
tenant with its own branch, doctor, patient and a same-day appointment) and proves the org-wide default,
the branch narrowing, the queue/period/activity/day-list/upcoming consistency, the byte-identical 404 for a
foreign and an unknown branch on five routes, the confinement of `branch_admin` and `receptionist`, and the
doctor's untouched own-day scope. Backend on PostgreSQL: the five-module batch above, **116 passed**.
Regression on the shared helpers: **146 passed** re-running the five existing SQLite doctor/work-list
suites unchanged.

**Status, in the five words.** **IMPLEMENTED** and **TESTED**. **Not DEPLOYED** — no image rebuilt, no
container restarted, nothing copied to the host; the host still runs `99d13ab`'s images. **Nothing
VERIFIED** — no browser run, no live API call, no database read confirmed any part of it, and the page's
JSX was not machine-compiled in this run, so the rendered scope line has not been seen. **Nothing
ACCEPTED.** Carried unchanged: **Q-3**, **Q-5**, **O-DRW03-1**, **D-W3-5 remainder** (inactive/revoked
assignment refusal: TESTED, not verified live), **R-2**, **P10**, **DV-6**, **D-8**, **O-MP33-6**,
DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **PO-10**, and the stale-ref **B-2**.

**Documents.** `implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md`
(**new**); decision brief **§10**; readiness assessment **§6.1** (the marker correction); the deployment
record **§17** (amendment); this section; a roadmap amendment (**A-10**, Appendix M); and a Docs Index row
plus revision. No file was moved, renamed or deleted and no migration ran, so no migration-manifest entry
is required.

**Publication.** Three focused commits, in the import-closed layers §14.2 allows: **`5a91f37`** — backend
(`feat(dashboard): organization-wide scope for org_admin, and the tenant boundary on a named branch`; 7
files, **+646/−20**, including the new 511-line test module); **`aab761d`** — frontend
(`feat(dashboard): open on the whole organization for an org-wide role, and say so`; 4 files,
**+321/−5**); **`e207d59`** — documentation (7 files, **+677/−3**). Pushed to `origin/hackathon-mvp`
(`fe98e69..e207d59`); `git ls-remote origin hackathon-mvp` answered
`e207d590e402cb9ddadaa59a0c5fb75608543bf27`, equal to the local `HEAD`, and `git status --porcelain` was
empty afterwards. Commit messages were written through `[IO.File]::WriteAllText` with a BOM-less
`UTF8Encoding`, as the previous packages did. This paragraph was written after the push, so the SHA of the
commit that carries it is not recorded here; `git log` is the record of it.

---

## 81. O-DRW03-2 deployment readiness assessed: two images, not nine — and the reason is proved, not assumed (still not deployed)

**Phase 1 only, 2026-12-04.** The Product Owner's O-DRW03-2 instruction authorised implementation and publication
and *not* deployment; the follow-up task set a non-destructive readiness phase first, then an explicit
authorisation gate. This section records that phase. **Nothing was deployed, restarted, rebuilt, migrated, seeded
or written**; every host command was read-only.

**The three checkouts.** Workstation `70a931c3c8acc480ed868f1404be38a0d638b4df` = `origin/hackathon-mvp` (via
`git ls-remote`), tree clean. Host `/home/shomonrobie/amsdp` at `99d13abd6346c25849aa70629c2c80f5b413974c`, **6
commits behind**, **0 tracked changes**, 3 untracked entries (the owner's five artefacts), `git status -sb` showing
the stale `[ahead 95]` ref that **B-2** has described since DR-WORK-03. Fast-forward provable: linear range, and no
incoming path collides with any untracked file.

**The change set.** `99d13ab..70a931c` = **6 commits, 18 paths, +2,417/−27**, of which only two commits carry
executable change (`5a91f37` backend, `aab761d` frontend). Verified absence, by name: no `backend/alembic/` path,
no `docker-compose*`, no `next.config.js`, no `seed/`, no `_tools/`, no `requirements*`, no `.env`. No new
`process.env` or `os.environ` read, so **no environment variable is required** and the host `.env` (312 B, mtime
2026-12-03 00:32) is read-only for the deployment.

**The finding that changes the plan: the import-closed set is TWO images (`appointment`, `frontend`), not nine.**
`backend/common/branch_scope.py` gained two functions and the diff is **purely additive — 42 insertions, 0
deletions** (`git diff --numstat` → `42  0`). The importers of `common.branch_scope` in the tree are
`appointment/appt_filters.py` and `appointment/worklist.py` (which use the **new** names), plus
`common/auth.py`, `identity/main.py` and `organization/main.py` (which use only pre-existing names and are **not**
in the change set). DR-WORK-03 needed nine because `common/auth.py` — executed on every request in every backend —
changed; here the shared **behaviour** did not move, so rebuilding seven more backends would redeploy byte-identical
code. Residual stated: those seven keep an older copy of the shared file **minus two functions nothing in them
references**, with the standing rule that whoever first imports them rebuilds that service in the same package.
Recorded as decision **D-O32-2** (uniformity over minimality remains the owner's call; `--all` is one command).

**Proof the running images carry none of it.** Eight in-container probes, all **0**: `branch_in_organization` and
`require_organization_branch` in `appointment`'s `/app/common/branch_scope.py`; `scope_kind` in
`/app/appt_filters.py`, `/app/dashboard.py` (expected 3 after rebuild — import, import, use) and `/app/worklist.py`
(expected 4); `dashboard-scope` and `defaultBranchScope` files under `frontend`'s `/app/.next`; and
`branch_in_organization` in `identity` (which will **stay 0**, since `identity` is not rebuilt — a flip there would
mean an unplanned service was rebuilt). No HTTP probe was used, because an unauthenticated call to a live route
appends `request.denied` rows and Phase 1 must write nothing.

**The D-W3-F2 rule applied to this package's own markers.** Every marker was measured on both repository trees
before being trusted, with `git show` rather than memory: **0 → 2** (`branch_in_organization`), **0 → 1**
(`require_organization_branch`, `appt_filters.scope_kind`, `pages/dashboard.js dashboard-scope`,
`lib/dashboard.js defaultBranchScope`), **0 → 3** (`dashboard.py scope_kind`, `pages/dashboard.js scopeOptions`),
**0 → 4** (`worklist.py scope_kind`). Two **controls** were run beside them and read **3/3** and **1/1** — equality
there is correct, and proves the grep is reading the intended file rather than a wrong path that would fake an
"absent".

**No migration, and no way to run one.** Repository head `c9a2f4b8d1e7` = live `alembic_version` = `amsdp_test`;
zero Alembic paths in the range; no column, table, index or constraint touched. `alembic upgrade head` **cannot**
run on this host (no Alembic runtime on the host or in the images — DR-WORK-03 record §5), so the substitute
evidence is the revision read before and after, plus a log search for migration/seed activity. Read-only
baseline recorded: orgs 421, branches 268, staff_users 1,748, doctor_branches 15, appointments 2,384,
queue_entries 51, **audit_events 20,828** (six above the DR-WORK-03 end figure — ordinary activity, not this
phase's: it issued no request that could be denied).

**Health and rollback.** 10/10 containers healthy, **restart counts 0**, `db` `StartedAt
2026-12-03T09:01:15.840086713Z` (unchanged, never recreated), eight backends `/health` 200,
`appointment /health/ready` 200, frontend `/` 200, 457 G free. The five owner artefacts re-hash **identical** to
their recorded values; `.env` untouched; the 2026-12-03 backup re-hashes to the recorded
`9b1b0c22…8573fb`. The running image ids are the DR-WORK-03 "after" ids; `amsdp-appointment:pre-odrw032` and
`amsdp-frontend:pre-odrw032` will be armed **before** the build, and both roll back together (**R-1**).

**The verification data was measured before it was promised.** Facility day 2026-12-04, `demo-org-001`:
appointments today **6** (`demo-br-003`) + **5** (`demo-br-001`) + **2** (`demo-br-004`) = **13** organization-wide
— so the additive assertion the Product Owner asked for can be made on real data; 140 appointments from today
forward; **0** queue entries today in any branch, so queue panels can prove equality-with-zero only, and that is
stated in advance; six branch rows including the duplicate Uttara row (**R-2**), so the selector must offer "all
branches" + six names. Principals unchanged: `org_admin`/`demo-br-hq`, `receptionist`/`demo-br-001`,
`doctor`/`demo-br-001`, `dr_mizanur`/`demo-br-001`+`demo-br-002`, `admin`/`demo-br-hq`.

**The recorded risk that the workstation cannot discharge.** The dashboard's JSX has never been machine-compiled
here (the suite's two SWC-dependent JSX tests skip in this install and neither covers the dashboard). It fails
**safe**: `frontend/Dockerfile` runs `npm run build` before `up -d --no-deps`, so a JSX error fails the build and
leaves the running container and image untouched — and the browser pass is what finally sees the page rendered,
with screenshots of the organization-wide and one branch-specific dashboard.

**The exact scope, and the gate.** Twelve gated steps: bundle · `scp` · preserve-and-`merge --ff-only` · confirm and
re-hash · fresh verified backup · no-migration proof · arm two rollback tags · `_tools/amsdp_rebuild.sh
appointment frontend` · re-read the eight markers · live API verification · live browser verification with
screenshots · record. Out of scope: no migration, seed, `.env` change, `db` rebuild, compose edit, audit deletion,
no **DR-WORK-04** combination, no queue-action change and no reseeding.

**Status.** **IMPLEMENTED** and **TESTED** (unchanged). **Not DEPLOYED** — the host is still on `99d13ab`.
**Nothing VERIFIED** — no live API call, no browser session, no screenshot. **Nothing ACCEPTED.** Five decisions
stand before anything runs: **D-O32-1** authorise the window · **D-O32-2** two images or nine · **D-O32-3** fresh
backup · **D-O32-4** API + browser depth · **D-O32-5** the verification's own `request.denied` rows are expected.
Carried unchanged: **D-W3-5 remainder**, **R-2**, **Q-3**, **Q-5**, **O-DRW03-1**, **P10**, **DV-6**, **D-8**,
**O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **PO-10**, **B-2**.

**Documents.** `deployment/AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` (**new**); this section; a
Docs Index `deployment/` row and **Revision 123**. No file was moved, renamed or deleted and no migration ran, so
no migration-manifest entry is required. One open check from §80 is closed with a positive result: the four
amended documents' size/line cells in the index were measured against disk and are **exact** (20,424 B / 291;
22,597 B / 345; 42,532 B / 537; 39,174 B / 581).

**Publication.** One documentation commit, **`a4a90fe`** (`docs(readiness): assess the O-DRW03-2 deployment - two
images, proved, nothing deployed`; 3 files, **+685/−0**: the new assessment 535 lines, this section, and Docs Index
Revision 123), pushed to `origin/hackathon-mvp` under `.clinerules` §14. It carries no code, no migration and no
test, so `hackathon-mvp` is documentation-only ahead of the deployment gate. This paragraph's own commit SHA is not
recorded here for the reason §80 gives: a commit cannot cite itself, and `git log` is the record.


## 82. O-DRW03-2 deployed to the Ubuntu host and verified live: two images rebuilt, the database untouched, 176/176 API and 67/67 browser assertions

**Task.** `AMSDP-O-DRW03-2-DEPLOY-AND-LIVE-VERIFY-2026-12-04`, Phase 2 of the Product Owner's O-DRW03-2
instruction: execute the deployment the readiness assessment (§81) scoped, then verify it live. The five decisions
it stood on were approved as written — **D-O32-1** the window · **D-O32-2** two images (`appointment` +
`frontend`), not nine · **D-O32-3** a fresh backup · **D-O32-4** API **and** real-browser depth · **D-O32-5** the
verification's own `request.denied` rows are expected and stay.

**Deployed.** `99d13ab → 061d07fe2b6b48b3bb8136b923cb3fbc5e92725f` on `192.168.68.108`, by bundle → `scp` →
`git fetch` → **assert `FETCH_HEAD` = `061d07f`** → `git merge --ff-only`, never a `git pull`. The host now reports
`061d07f`, 0 tracked modifications, and the same three untracked owner artefacts as before (never committed, never
touched). The five owner artefacts re-hash **identical** to the readiness §4 values and `.env` is byte-identical at
**312 B** (mtime `2026-12-03 00:32:40 +0600`) — the deployment read no secret and printed none.

**Nothing was migrated.** `alembic_version` = **`c9a2f4b8d1e7`** before and after, and the merged range
`99d13ab..061d07f` names **no** `alembic/` or `migrations/` path. No seed, no `--reset`, no `DROP`, no `.env`
edit, no `db` rebuild, restart or recreate, no compose edit, no volume operation, no audit row deleted. Row
counts, all-tenant, read through `psql` on the host: organizations **421**, branches **268**, staff_users
**1,748**, doctor_branches **15**, appointments **2,384**, queue_entries **51** — **unchanged** — and audit_events
**20,828 → 20,890**.

**Two images, armed for paired rollback before the build.** `amsdp-appointment:pre-odrw032` =
`sha256:5b5d472570eb…` and `amsdp-frontend:pre-odrw032` = `sha256:4338b9355c4b…` are exactly the ids the readiness
§8 recorded as running, so the tags captured the pre-deploy images; after
`_tools/amsdp_rebuild.sh appointment frontend`, `appointment:latest` = `sha256:68bd683d4f31…` and
`frontend:latest` = `sha256:7d99d16d3d30…`, and for both `latest = running`. **R-1** stands: they roll back
together, because the rebuilt page calls a response only the rebuilt `appointment` serves. The other seven
backends and `db` were not rebuilt (D-O32-2).

**Deployed-code proof, read inside the containers.** m1 `branch_in_organization` in `appointment` **2** · m2
`require_organization_branch` **1** · m3 `scope_kind` in `appt_filters` **1** · m4 in `dashboard` **3** · m5 in
`worklist` **4** · m6 `dashboard-scope` in the built frontend **3** · m7 `defaultBranchScope` **2** · m8 the
**negative** marker in `identity` **0** (proof the seven un-rebuilt backends really were left alone) · m9/m10 the
published `"scope"` field **1** / **2**. The two equality **controls** read **3/3** and **1/1**, unchanged, so an
all-zero reading cannot be a wrong-path artefact — the D-W3-F2 rule applied to this package's own markers.

**Live API verification: 176 checks, 176 passed, 0 failed.** `SUMMARY total=176 passed=176 failed=0` (153 `PASS` +
23 `INFO`, exit 0), run over HTTP as real `identity` principals, with **every** expected figure read from the
deployed database at run time — nothing hard-coded, so demo drift cannot make the suite pass vacuously. It
asserts `org_admin` opening **organisation-wide** (`scope='organization'`, `scoped_branch_id` empty, tiles = the
organization's 13, `doctor_scope` null), each of the **six** branch rows named in turn (`scope='branch'`, echo,
branch total = SQL), the branch defaults **summing** to the organization default (B9), byte-identical
non-disclosing **404s** for foreign and unknown branches with blank answered as omitted and a malformed id a 404
not a 500, the per-role matrix (single-branch doctor, **server-narrowed** receptionist, multi-branch doctor,
branch-scoped assistant), the 401 boundaries, and the DR-SCOPE-02 / DR-SCOPE-01 / DR-WORK-01 / DR-WORK-03
regressions. Two product behaviours were asserted **as they are**, not as first assumed: a foreign `branch_id` on
`/queue` yields **200 with zero entries** (scope filters `organization_id` first — the property is *no disclosure*,
not a status code), and `/dashboard/period` + `/dashboard/audit` **enforce** scope without publishing a label
(asserted as intentional key-absence). Eight harness defects were found and corrected before a run counted.

**Live browser verification: 67 checks, 67 passed, 0 failed, 9 screenshots.** Real Chromium (Playwright) against
`http://192.168.68.108:3100`, signing in through the real login form, `UI_VERIFY_EXIT=0`. U1 the organisation-wide
page (scope line "Organisation-wide (all branches) · 6 Branches", *All branches* + all six names, tiles
`11 / 0 / 0 / 0 / 0 / 0 · total 13`, upcoming `134/134/134`) · U2 choosing a branch moves the **tiles, the windows
and an already-open list**, then a second branch moves them all again · U3 a **foreign branch planted in
`sessionStorage` changes nothing** · U4 the receptionist gets a **non-disclosing error instead of figures** with no
tile and no scope line, and recovers when the stale value is cleared · U5 the doctor's view is unchanged (no *All
branches* choice, no picker at all) · U6 branch admin and assistant confined · U7 the `/worklist/branches`
overview's totals **agree with the dashboard**. Screenshot **01 and 04 carry the same sha256** — the pixel form of
U3. Three harness corrections were needed, and one earlier `ui.sh` run aborted before counting: it proves nothing
and is not reported as a pass.

**The audit delta, itemised (D-O32-5).** **+62 rows, every one `request.denied`**, `non_denial_rows_today = 0`,
branch switches today **0**. One API pass issues exactly **14** refusals (the harness reconciles this itself:
Z9/Z10/Z10b = 14, `Z10c` itemising all 14), four passes give **56** = `20,884 − 20,828` — the mid-run checkpoint —
and the browser passes add **6** (U4's planted value on `/dashboard/today` × 3 and `/worklist/upcoming` × 3) for
**62** = `20,890 − 20,828`. Today's 68 denial rows are those 62 plus the **6 pre-existing** readiness probes at
09:53, so `68 − 6 = 62`. Every row is the authorised, non-disclosing refusal; none was deleted or suppressed.

**Health and rollback.** 10/10 containers healthy, **restart counts 0**, `db` `StartedAt
2026-12-03T09:01:15.840086713Z` (unchanged, never recreated), eight backends `/health` 200,
`appointment /health/ready` 200, frontend `/` 200 and `/dashboard` 200, log scan of both rebuilt services free of
traceback/exception/migration/seed lines, **456 G free (49 %)** on `/`. The only non-200 probe is `/login` **404** —
the login form is served at `/`, so the probe name was wrong, not the app; disclosed rather than dropped. Rollback
stays armed as the record's §3 command pair (**R-1**).

**Status.** **IMPLEMENTED, TESTED, DEPLOYED and VERIFIED** — DEPLOYED because the running containers serve
`061d07f` (markers flipped, image ids, `StartedAt` 2026-12-04T13:01:25Z), VERIFIED because **two independent
artefacts** agree (176/176 over HTTP and 67/67 in a real browser, plus SQL read-backs and container inspection).
**Nothing ACCEPTED** — acceptance is the Product Owner's act.

**Not verified, and stated as such.** The queue panels prove **equality-with-zero only** (0 queue entries today
organization-wide — readiness **R-3**, disclosed before the run); the seeded assistant account is not reachable for
a direct login, so it is exercised through the staff row the tenant holds (recorded `SKIP`/`INFO`, never a pass);
the package's own **TESTED** suites (17 new SQLite / 146 existing SQLite / 116 PostgreSQL / 840 frontend) were
**not re-run in this window** by decision — they are reported, not re-executed. Carried unchanged: **D-W3-5
remainder**, **R-1**, **R-2**, **R-3**, **Q-3**, **Q-5**, **O-DRW03-1**, **P10**, **DV-6**, **D-8**,
**O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **PO-10**, **B-2**.

**Documents.** `deployment/AMSDP_O_DRW03_2_Deployment_and_Live_Verification_Record_V1.0.md` (**new**); this
section; a Docs Index `deployment/` row and **Revision 124**. No file was moved, renamed or deleted and no migration
ran, so no migration-manifest entry is required. The harness sources and raw logs live under the gitignored `var/`
(`.gitignore` line 50) and on the host's `/tmp/odrw032/`; they are preserved, not committed, and the record is the
durable artefact.

**Publication.** Per `.clinerules` §14 the record, this section and Revision 124 shipped as **one documentation
commit** on `hackathon-mvp` — **`c593669`** (`docs(odrw03-2): record the deployment and its live verification - two
images, 176/176 API and 67/67 browser checks, database untouched`; 3 files, **+665/−0**), pushed `061d07f..c593669`
with `git ls-remote origin hackathon-mvp` read back equal to the local SHA. It carries no code, no migration and no
test, and the gitignored `var/` evidence tree is **not** in it. This paragraph's own commit SHA is not recorded
here for the reason §80 gives: a commit cannot cite itself, and `git log` is the record.


---

## 83. DR-WORK-04 implemented: a doctor can ask for leave, an administrator decides, and no appointment is moved (not deployed, migration not applied)

**Task.** The work order of 2026-12-04: implement a controlled workflow letting a doctor request
planned leave, sick leave, adjusted working hours or a schedule change; give the request a pending
status; let an appropriately authorised administrator approve or reject it with an auditable decision;
identify the affected appointments **before** the decision is applied; never silently cancel, transfer
or reschedule an appointment; record actor, timestamps, previous and new values and the decision
reason; prevent conflicting or duplicate requests; confine a doctor to their own requests and assigned
branches; keep administrators inside their organization and branch. Prepare a migration but stop for
approval before applying it, and do not deploy, seed or modify the Ubuntu runtime.

**What already existed, and was reused rather than duplicated.** A blocked period could be written
(`scheduling/blocks.py`, MP-16) with `schedule.manage`, and both the availability read and the booking
guard consult it through `common/schedule_blocks`. That is the enforcement; DR-WORK-04 adds the
**request and the review**, and approval writes an ordinary block through those same rules. The impact
query asks `common.schedule_blocks.covers` which bookings a request's window covers, so "affected
appointment" has one definition in the tree. Scope reuses `scheduling/blocks.scoped_schedule`; branch
and doctor scope reuse `common.auth`; and the service already records every 403/404/422 through
`install_denial_audit`.

**What was built.** `common/schedule_requests.py` (the rules, pure: four types, four statuses, eleven
refusal codes, interval overlap, duplicate detection, impact summary, enforceability);
`common.models.ScheduleChangeRequest` (one table, two check constraints, a partial unique duplicate
index); `scheduling/requests.py` (seven routes: file, list per schedule, review queue, impact preview,
approve, reject, withdraw); migration `d1a4c7e92b38`; `frontend/lib/scheduling/requests.js` and
`frontend/pages/schedule-requests.js`; and the two capability additions.

**The design decisions, stated instead of implied.**

* A request records **unavailability**; `request_type` is the reason class it is filed under, and the
  created block's reason is labelled with it (`planned leave: family wedding`).
* Approval writes **exactly one** `schedule_blocks` row. It **never** edits a schedule, a session or an
  appointment. Adjusting hours *upward* or into another chamber is schedule configuration with its own
  audited administrative path; duplicating it here would put a room-conflict failure inside a decision.
  That narrowing is open item **O-1** in the implementation report, not a silent gap.
* The impact gate is **mechanical**: `POST …/approve` requires `acknowledge_impact` — the count the
  reviewer was shown — recomputed inside `SELECT … FOR UPDATE`; a mismatch is a **409** that writes
  nothing.
* A pending request changes **nothing**: `pending` is not a block status, because one forgotten filter in
  an availability read would then make a doctor unavailable *because they asked*.
* Rule 6 is enforced three ways: an AST guard that no route mutates an `Appointment`, a post-approval
  database check that the statuses and `status_history` are untouched, and the `rule` sentence the
  impact payload itself carries to the reviewer.

**Permissions.** `schedule.request` is a **new** capability, held by `doctor` and by the administrative
roles through the existing `schedule.*` namespace. `schedule.approve` is a new *name*, not a new
authority: it resolves through `schedule.*`, so `super_admin`, `org_admin` and `branch_admin` hold it and
**nobody else** does — a doctor can neither approve their own request nor hold the capability at all.
Neither name was added to `DELEGABLE_CAPABILITIES` (open item **O-4**). The client mirror in
`frontend/lib/auth.js` was updated in the same commit, and `permissions-mirror.test.mjs` passes.

**Tests, and the real numbers.** From `backend/`, `pytest tests/test_schedule_request_contract.py -q`
→ **38 passed**; `pytest tests/test_schedule_change_requests.py -q` → **22 passed** (both together
**60 passed** in 1.98 s). The API module runs against a **disposable SQLite file** built from the
product's own metadata, with real JWTs from real `staff_users` rows, so every assertion travels
token → role → capability → tenant/branch/doctor scope; `amsdp`, `amsdp_demo` and `amsdp_test` were
never opened, which is why no destructive-test approval was needed (`.clinerules` §13.5). The
pre-existing scheduling guards still pass: `test_schedule_audit_coverage.py`,
`test_service_import_modes.py` and `test_doctor_schedule_and_queue_scope.py` → **42 passed**. Frontend:
`npm test` → **866 tests, 864 passed, 0 failed, 2 skipped** (both skips pre-existing,
`next/dist/build/swc unavailable`), including the new **26**; `npm run build` succeeded with
`/schedule-requests` compiled.

**Migration `d1a4c7e92b38` — prepared and NOT applied.** One table, two check constraints
(`ck_request_dates_ordered`, `ck_request_window_pair`), five indexes including the partial unique
`uq_request_pending_duplicate` (`WHERE status = 'pending'`, times coalesced because PostgreSQL treats
NULLs as distinct), `down_revision = 'c9a2f4b8d1e7'`. Forward-only and idempotent (`has_table` guard,
`CREATE INDEX IF NOT EXISTS`); the downgrade **refuses** while any row exists, because dropping the
table would delete the record of who asked, who decided and why. A test recomputes the revision graph
from every file and asserts `d1a4c7e92b38` is the **single** head (the chain contains one merge
revision, `a9c4e1f7b2d8`, with two parents, so the assertion is a real check). **It has not been run
against any database**, and applying it needs its own Product Owner approval under the approved
deployment procedure (backup first, `alembic current`, a second `upgrade` for idempotency, catalogue
re-read).

**Not true, and therefore not claimed.** Not deployed; no container rebuilt; no Ubuntu change. Not
VERIFIED live: no API call and no browser run against a deployed stack. No PostgreSQL run, so the
database-level duplicate guarantee and `SELECT … FOR UPDATE` under contention are unexercised (SQLite
serialises writers). **Nothing ACCEPTED** — that word is the Product Owner's. Open items **O-1…O-5** in
the implementation report (the second effect for hours changes; receptionist visibility; notifications;
delegation; mid-leave filing) each need a decision, and none was assumed.

**Documents.** `implementation/AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md`
(**new**); this section; the plan's DR-WORK-04 row; a Docs Index `implementation/` row and **Revision
125**. No file was moved, renamed or deleted and no migration ran, so no migration-manifest entry is
required. No owner-controlled document was modified.

**Publication.** Per `.clinerules` §14 the code shipped first as **`67b6aeb`**
(`feat(scheduling): DR-WORK-04 leave and schedule-change requests - a doctor can ask, an administrator
decides, appointments are never moved`; 16 files, **+3,957/−1**), and this record with its register,
index and plan entries followed in a documentation-only commit, because a document cannot cite the SHA
of the commit that contains it. The documentation commit's own SHA is not recorded here for the reason
§80 gives; `git log` is the record.

---

## 84. DR-WORK-04 migration `d1a4c7e92b38` exercised against PostgreSQL: idempotent, constraints and locks proved, two database-level gaps disclosed, `amsdp_test` restored (not applied to `amsdp`)

**Task.** The Product Owner's instruction of 2026-12-04 to close the one limitation §83 stated in the
plainest terms: migration `d1a4c7e92b38` was *"written, reviewed and never run against any database"*,
so the partial unique index, the `SELECT … FOR UPDATE` gate and the downgrade refusal were unexercised.
The approval was to exercise the migration against **`amsdp_test` only** and to leave that database
*exactly* as found — revision `c9a2f4b8d1e7`, table dropped, zero residue. `amsdp` and `amsdp_demo`
were out of scope, and nothing was to be deployed.

**What ran, and the numbers.** From `backend/`, with `_tools/amsdp_test_db_env.ps1` dot-sourced so the
target is the dedicated test database on `192.168.68.108:5433`:

| Evidence | Result |
|---|---|
| `alembic upgrade head` | one `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38` |
| `alembic upgrade head` a second time | **no migration line** — `has_table` and `CREATE INDEX IF NOT EXISTS` both held; the catalogue still showed **6** indexes, not 12 |
| `\d schedule_change_requests` | 21 columns, 6 indexes (the duplicate one **partial** on `status = 'pending'` and **coalescing** both time columns), 2 check constraints, 5 foreign keys |
| 16 constraint probes in one rolled-back transaction | `23505` ×2 (duplicate pending, and the same window), `23514` ×3 (half window twice, inverted range), `23502` ×1 (NULL reason), `23503` ×2 (unknown doctor, unknown block); single-day range accepted; `status` defaulted to `pending`; **`rows after rollback = 0`** |
| Duplicate **race** (two sessions, same key, 0.3 s apart) | one `INSERT 0 1` + `COMMIT`; the other `23505` with the full key in `DETAIL`; **one** surviving row |
| `SELECT … FOR UPDATE` contention | second reviewer refused at once (`55P03`, `NOWAIT`) and cancelled under `lock_timeout = '2s'` (`55P03`); a **different** request stayed lockable — the lock is row-scoped |
| `alembic downgrade -1` with 1 committed row | **refused**: `RuntimeError: refusing to downgrade DR-WORK-04 …`, `alembic current` still `d1a4c7e92b38 (head)` |
| `alembic downgrade -1` on the emptied table | one `Running downgrade … -> c9a2f4b8d1e7`, table and all 6 indexes gone |

**The two database-level gaps this found — both carried, neither fixed.**

* **O-M1 — no CHECK on `status`.** `status='banana'` was **accepted** (`INSERT 0 1`). The four legal
  values live only in `common/schedule_requests.py`, and because the duplicate index is partial on
  `status = 'pending'`, a stray status silently escapes duplicate protection as well as every review
  filter. The API cannot produce one; a script or a manual fix can.
* **O-M2 — no composite tenant key.** `organization_id='demo-org-001'` with `branch_id='m6-branch'`
  (a branch of a **different** organization) was **accepted**. Reads stay safe — every query filters
  `organization_id` first — so this is an *incoherent row*, not a disclosure; but the tenant key is
  unenforced at row level.

Both need a **forward-only migration beyond DR-WORK-04's approved scope** (a `CHECK`, and a composite
FK which needs a unique index on `branches(organization_id, id)` — a **core** table, with `R-2`, the
duplicate Uttara branch row, still disclosed and uncleaned). Neither blocks applying the migration;
deciding them is the Product Owner's.

**What changed in the tree: nothing.** No migration file, model, route, test, compose file, `.env` or
Ubuntu service. The probe `.sql` and host `.sh` drivers live in `var/drwork04/` (gitignored) and are
deliberately uncommitted: they are the instrument, and the readings are quoted verbatim in the review
document's §4.

**Restore proved, not asserted.** After the final downgrade, read in one ordered session:
`amsdp_test` → `version_num = c9a2f4b8d1e7`, `to_regclass('public.schedule_change_requests')` → `NULL`,
**0** leftover indexes, counts `staff_users=209 / schedules=11 / schedule_blocks=0 / appointments=103` —
equal to the pre-review baseline. `amsdp` was read only and is unchanged (`c9a2f4b8d1e7`,
1748 / 17 / 0 / 2384). `amsdp_demo` was never opened (`.clinerules` §13.5).

**Not true, and therefore not claimed.** Nothing deployed; no container rebuilt; no service restarted.
**Not VERIFIED live** — no API call and no browser run against a deployed stack, and **no route was
exercised here**: the review proves the schema and the lock primitive, not the API layer, whose only
coverage remains the SQLite harness of §83. No performance or query-plan measurement. **Nothing
ACCEPTED.** `d1a4c7e92b38` is still **not applied to `amsdp`**; the review states the nine gated steps
that would apply it (its §6) and they remain unauthorised. Open items **O-1…O-5** of §83 are untouched,
as are the two new **O-M1 / O-M2**.

**Deviations, disclosed.** A second upgrade cycle was run to capture SQLSTATE codes the terse run only
summarised and to exercise the duplicate race — same database, cleaned up, reverted. Three defects in
the review harness are recorded rather than hidden (§3.3 of the review): CRLF in host scripts, `docker
cp` interpolation inside a `for` loop, and a probe whose unconditional trailer printed "inserted" after
its `INSERT` had failed — the `ERROR` is the evidence there, and the document says so. One concurrent
catalogue read is disclosed as out of order (§4, E13) because raw logs would otherwise appear to
contradict the ordered restore proof.

**Documents.** `deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md`
(**new**); this section; Docs Index **Revision 126** with a `deployment/` row; **Appendix N /
Amendment A-11** in the master plan; and an **addendum** to the DR-WORK-04 implementation report that
scopes its "not run against any database" statement to `amsdp`/`amsdp_demo` without rewriting it. No
file was moved, renamed or deleted, so no migration-manifest entry is required; no owner-controlled
document was modified.

**Publication.** Documentation only — no code, no migration, no test changed, so this shipped as a single
documentation commit under `.clinerules` §14: **`1ef3fbf`**, 5 files, **+917 / −0** (the new review
document, Docs Index Revision 126 with its `deployment/` row, this section, plan Appendix N /
Amendment A-11, and the addendum after §11 of the DR-WORK-04 implementation report). Pushed
`d127bb1..1ef3fbf` to `origin/hackathon-mvp` and the remote verified at
`1ef3fbf9407c4cf2e703765bba05568fce0c1ac1`. The SHA of the follow-up commit that adds this sentence is
not recorded here, for the reason the register already gives elsewhere: a document cannot cite the
commit that contains it.


## 85. DR-WORK-04 deployed: migration `d1a4c7e92b38` applied once to `amsdp`, two images rebuilt, eleven live checks passed, tenant data unchanged

**Task.** The Product Owner's explicit authorisation of 2026-12-04 to deploy migration `d1a4c7e92b38` to
the runtime database **`amsdp`** on `192.168.68.108`, under nine execution requirements: confirm the
target, confirm the chain, take a **verified** backup, apply the migration **once** and unmodified,
rebuild only what genuinely requires it, verify revision/table/health/functionality, confirm tenant data
intact with no reseeding, record the evidence, and **do not** use `alembic downgrade` as the rollback plan.
`amsdp_test` was explicitly out of scope this time.

**Two stop conditions found before anything was written.**

* The host tree at `061d07f…` **did not contain the migration at all** (`ls` → *No such file*;
  `alembic heads` → `c9a2f4b8d1e7 (head)`), because it was **7 commits behind** `origin/hackathon-mvp`.
  `061d07f` **is an ancestor** of `c535349`, and `git diff --stat 061d07f..c535349 -- backend frontend`
  touches **only** DR-WORK-04's 16 files — so the update is a fast-forward that carries nothing unrelated.
  Delivered as a **git bundle** (`sha256 f11a5f3c…`; `git bundle verify` → *okay*; requires `061d07f`),
  the route the two preceding deployments used, because the host has **no GitHub key**
  (`git@github.com: Permission denied (publickey)`). Tracked tree clean afterwards; the **three untracked
  host documents** (`AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
  `AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`) were preserved
  **byte-for-byte** (before/after diff identical) and deliberately not committed.
* The host had **no DSN for Alembic**: `alembic current` raised *"AMSDP_DATABASE_URL is not set"*, `.env`
  defines only `POSTGRES_PASSWORD`, `AMSDP_DEMO_PASSWORD` and `AMSDP_PUBLIC_BASE_URL`, and the images ship
  no Alembic (`ModuleNotFoundError`). The migration therefore ran from the **host venv** the runbook §4.3
  names — Alembic 1.20.1, Python 3.14.4, psycopg2 2.9.13 — with the DSN assembled in-process and every
  line passed through a redacting filter. No secret was printed anywhere.

**The file deployed is the file reviewed.** Windows and host file hashes differ (`1c28d7e1…` vs
`acf184ff…`) purely because the Windows clone runs `core.autocrlf=true`; the **committed blob** is
`50a4b3d00960211ba7020ded832885493503b6dc` on both sides, and `git diff HEAD -- <file>` on the host is
empty. The discrepancy was checked and explained rather than reported as a match or as a defect.

**What ran, and the numbers.**

| Evidence | Result |
|---|---|
| Backup | `backups/amsdp_amsdp_20261204-222712.sql.gz` — **1,789,552 B**, `sha256 961d82b05d2a239e768fc3147291118777d62bc324f79dfe8e2f3c78727898c0`, `gzip -t` **OK**, 33,645 decompressed lines, **34** `CREATE TABLE`, **34** `COPY public.*`, `PostgreSQL database dump complete` present, **no** `schedule_change_requests` string (a true pre-migration snapshot), `COPY` blocks for appointments/organizations/branches/staff_users/patients confirmed; second copy off-host with the **same** checksum |
| Revision before | `c9a2f4b8d1e7` (Alembic **and** `alembic_version`); `to_regclass` → `NULL`; one head `d1a4c7e92b38` |
| Upgrade | exactly one `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests`, **exit 0** |
| Second upgrade | **no** `Running upgrade` line — idempotent on the live database |
| Revision after | `d1a4c7e92b38`, read both through Alembic and by `select version_num from alembic_version` |
| Catalogue | **21** columns, **6** indexes (including `uq_request_pending_duplicate`, partial on `status='pending'`, coalescing both time columns), **2** check constraints, **5** foreign keys, **1** primary key |
| Counts | all 34 pre-existing tables **identical**; the only diff line was the new table at 0 rows |
| Rebuild | `_tools/amsdp_rebuild.sh scheduling frontend` — both recreated and started; readiness gate *"every service is ready"*; 10/10 `running healthy ok`; `db` **never restarted** (up 32 h) |
| Images | `amsdp-scheduling` `997dd602b2e4`, `amsdp-frontend` `b1d02feb0bb3`; predecessors tagged `amsdp-*:pre-drwork04` |
| Live API, 11 checks through the `:3100` proxy | 201 create (`89ed3f4f-b3a3-4ff4-b87b-3a00e9f882ba`) · **409** `duplicate_request` · reviewer queue contains it · impact count 0 · **403** doctor self-approve · **409** `impact_mismatch` (named 7, window held 0) · **200** reject with the reason kept · **409** `already_decided` · listed as `rejected`, absent from `pending` |
| Audit | `schedule.request_submitted` (doctor) + `schedule.request_rejected` (org_admin) + `request.denied … status=403`; `audit_events` 20890 → **20893** |
| Health | 8/8 readiness `200`; `/` **200**; `/schedule-requests` **200**; **0** error lines in both rebuilt services |
| Independent probe | `_tools/amsdp_live_readonly_check.py` → **PASSED — every assertion held**: 75 route probes (72 × `401`, 3 × `404` public-by-design), 8 OpenAPI documents / 121 declared paths, **26/26** pages served, deployed head = tree head, **0** failures |

**The rebuild scope is a stated deviation, not a silent choice.** `_tools/amsdp_rebuild.sh` documents that a
`backend/common/` change requires **all eight** backends; DR-WORK-04 changed `common/models.py` and
`common/permissions.py`, yet only `scheduling` and `frontend` were rebuilt. The reasons are recorded in the
deployment record §6.1 — `scheduling` is the only service importing the new model and routes, the `common/`
additions are additive and unreferenced elsewhere, the probe exercises 75 routes across all eight backends
with 0 failures, and the authorisation forbids carrying unrelated feature changes. Consequence carried: the
other seven images hold the pre-DR-WORK-04 `common/`, inert until a service uses the new model.

**The rollback position, restated because it is now live.** One request row exists, so `alembic downgrade -1`
**refuses** (`RuntimeError`) — the guard the review proved, now operative on the real database. Rollback is
**forward-fix** or **restore `961d82b0…`** (accepting the loss of everything written after it), plus image
rollback through the `pre-drwork04` tags. `downgrade` was **not** attempted.

**Not true, and therefore not claimed.** Nothing **ACCEPTED**. One controlled workflow, not a suite, was
exercised against PostgreSQL; **approve was not run live**, because it would create a `schedule_blocks` row
and change a doctor's availability as a side effect of a deployment check. No restore of the dump was
performed, so it is integrity-checked, not restore-proven. No load, concurrency or query-plan measurement on
`amsdp`. No browser automation, so nothing is claimed about rendering beyond 26/26 pages served. `amsdp_demo`
was not opened. The three untracked host documents remain untracked. **O-M1** (no `CHECK` on `status`) and
**O-M2** (no composite tenant key) are now operative on the live table and still need an owner decision;
**O-1 … O-5** are untouched.

**One residue, disclosed rather than hidden.** The verification row `89ed3f4f…` stays in
`schedule_change_requests` as a `rejected` request with its reason, `applied_block_id` `NULL` and
`impact_snapshot` `{}`. Deleting it is a destructive act this authorisation does not cover, and it would
strand the two audit events that name it.

**Documents.** `deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
(**new**, 38,167 B / 544 lines); this section; Docs Index **Revision 127** with a `deployment/` row;
**Appendix O / Amendment A-12** in the master plan; a **second addendum** to the DR-WORK-04 implementation
report; and an **execution-status** note appended to the PostgreSQL review so its §6 procedure no longer
reads as hypothetical. No file moved, renamed or deleted → no migration-manifest entry; no owner-controlled
document modified.

**Publication.** Documentation only — no code, migration, test, compose file or `.env` changed in the Windows
tree. One documentation commit under `.clinerules` §14 carries the new record, the two appended documents,
this section, Amendment A-12 and Revision 127. The SHA of the commit that carries this sentence is not
recorded here, for the reason the register gives elsewhere: a document cannot cite the commit that contains
it, and `git log` is the record.

**Publication record.** Committed as **`9d34bb8`** — 6 files, **+876 / −0**: the new deployment record
(535 lines), the PostgreSQL review's execution-status note, the DR-WORK-04 implementation report's deployment
addendum, this section, plan Appendix O / Amendment A-12, and Docs Index Revision 127 with its `deployment/`
row. Pushed `c535349..9d34bb8` to `origin/hackathon-mvp` and the remote verified at
`9d34bb88200d17f934089adf44662ab9201938c1`. Nothing but documentation was staged: `git diff --cached` before
the commit showed those six paths and no other. The SHA of the commit that adds this sentence is not recorded
here, for the same reason.




## 86. Multi-day session creation on `/schedules`: one window published on several weekdays, frontend only (not deployed)

**Task.** The Product Owner, adding schedules for doctors at Uttara Branch: *"one doctor can, for example,
schedule for the branch for multiple days and same time, rather than creating schedule for each day one by
one, I want to have option to select multiple days."*

**Decision: repeat the existing write, do not invent a bulk one.** The same window, chamber, slot length and
capacity on several weekdays is several distinct clinic sessions — one per weekday, which is what
`schedule_sessions.day_of_week` stores, what `uq_session_doctor_start` / `uq_session_room_start` constrain and
what `assert_no_conflict` decides per weekday. So the *add* dialog collects a **set** of days and issues one
`POST /schedules/{id}/sessions` per ticked day. A `days_of_week: [...]` batch body was rejected because it
would be a new write contract with its own partial-failure semantics, its own audit question ("one event or
five?") and its own deployment, while the repeat keeps every existing guard in place and writes one
`schedule.session.create` event per session — the trail an auditor expects after five sessions.

**Partial failure, stated as a rule.** Accepted days are **never** rolled back; only the refused days stay
ticked, the success line names what was created, and the error line names each refused day with the server's
own reason. The pre-flight warning (`dayConflicts`) repeats the server rule per day and still only warns.

**Scope.** Frontend only — `pages/schedules.js`, `lib/facility.js` (`toggleDay`, `dayListText`, `dayConflicts`,
`sessionBodies`), `lib/i18n.js` (five keys × two languages), `tests/facility-doctor.test.mjs` (21 → 26 tests).
`git diff --stat`: 4 files, **+283 / −36**. No backend, schema, migration, permission, audit or compose change.
The edit dialog keeps its single weekday picker: a row *is* one weekday.

| Evidence | Result |
|---|---|
| `facility-doctor.test.mjs` | **26 tests — 25 pass, 0 fail, 1 skip** |
| Full frontend suite | **871 tests — 869 pass, 0 fail, 2 skipped** (both pre-existing), across **65** files |
| i18n | Green — five new keys present in `bn` and `en`; every literal `t('…')` on the page resolves |
| JSX / build | `schedules.js` parses via SWC; `npm run build` **exit 0**, `/schedules` 3.31 kB / 150 kB |
| Negative control | `sessionBodies` sending `day_of_week + 1` → **1 fail**; restored, `sha256 759F9A81…` unchanged |

**Not claimed.** Nothing **VERIFIED** (no DOM harness on this host, so the rendered tick-boxes are unproven),
nothing **DEPLOYED**, nothing **ACCEPTED**. `.clinerules` §14.3 puts service recreation outside commit/push
authority, so **O-MD-1** (rebuild `frontend`) awaits the owner, and **O-MD-3** (browser click-through) is the
step that would upgrade the evidence. **O-MD-2** records the atomicity trade-off as an owner question;
**O-MD-4** notes that the sessions the owner then creates are real rows with real audit events — by design.

**Documents.** `implementation/AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md` (**new**, 14,270 B / 177
lines); this section; Docs Index **Revision 128** with its `implementation/` row. No file moved, renamed or
deleted → no migration-manifest entry; no owner-controlled document touched.

**Correction, recorded rather than quietly edited.** The first commit (`79e312a`) recorded two measured values
that were then re-measured and found wrong: the full-suite run states **65** test files, not 66
(`Get-ChildItem frontend/tests -Filter *.test.mjs` — 65), and fixing that sentence moved this report from
14,241 B to **14,270 B**, so the size registered in the Docs Index row and in Revision 128 was corrected with
it. Both are documentation-only corrections, made in a follow-up commit because `79e312a` is already
published and `.clinerules` §14.2 forbids rewriting published history. No code and no test result changed.

**Publication.** One commit carries the code, the tests and this documentation set. The SHA of the commit that
adds this sentence is not recorded here, for the reason this register gives elsewhere: a document cannot cite
the commit that contains it, and `git log` is the record.


**Deployment record (added 2026-12-04, after the section above was published).** The Product Owner authorised
delivering `f4ed31b` and rebuilding **only** the frontend container, explicitly withholding any live write test.
The sections above therefore stand as written — *"not deployed"* was true when they were — and this paragraph is
what superseded it.

* **Range checked first, as instructed.** `c535349..f4ed31b` = **six** commits and **11 paths**: 7 documentation,
  4 frontend. No backend, compose file, migration, `.env` or `backend/common/`. Nothing unrelated → no stop.
* **Delivery.** Bundle `schedmulti.bundle` (51,893 B, `sha256 a92e65bd…`, *verify → okay*, requires `c535349…`),
  `git fetch` + `merge --ff-only` → host `f4ed31b`. The three pre-existing untracked host documents kept their
  checksums (`86303a93…`, `dad15787…`; `docs/qwaiting/` still 3 files).
* **Rollback point.** `amsdp-frontend:pre-schedmultiday` = `b1d02feb0bb3`, the pre-feature image.
* **Two rebuilds, both frontend-only.** `_tools/amsdp_rebuild.sh frontend` → image `7a0c634a2131`, then, after
  the fix below, `a4284561e33e`. Each time: readiness gate *"every service is ready"*, 10/10 `running healthy ok`,
  and `db` never restarted.
* **The first browser run found a real defect — in the page.** Run 1 = **7 pass / 3 fail**: two checker defects
  (the group selector swallowed the heading; the "no write" assertion counted the login and the branch switch)
  and one genuine **markup defect** — the weekday heading was a bare `<label>` *inside* the checkbox group, so the
  group had no accessible name. Fixed in **`656db8e`** as `<fieldset class="day-group">` + `<legend>` (the shape
  `doctors.js` already uses) plus an additive `.day-group` rule; re-delivered; re-run → **11 / 11 PASS**.
* **The browser check is now a committed tool.** `_tools/amsdp_schedules_multiday_browser_check.py` — Playwright
  against the host's Chrome, Bangla, **Uttara Branch**, read-only: it opens the dialog, asserts one weekday group,
  seven tick-boxes, the Bangla labels in storage order, no pre-ticked day, tick/untick, the day summary, and that
  Save exists but is never clicked. It fails on any non-GET request other than the login and the DR-WORK-03 branch
  switch it causes. The demo password is read from the gitignored `.env` inside the process and never printed.
* **Live state.** Schema `d1a4c7e92b38` before and after; business counts **identical** (patients 2,994,
  appointments 2,384, schedules 17, schedule_sessions **7**, staff_users 1,748, organizations 421, branches 268,
  doctors 605). `audit_events` 20,914 → **20,916**, both rows `identity / session.branch.switched` at 17:34:39Z and
  17:40:02Z — one per browser run, caused by the check selecting Uttara Branch. **No** `schedule.session.*` and no
  `schedule.templates_changed` was written. The residue is disclosed rather than glossed: the check is read-only in
  payload, but a branch selection is an audited act.
* **Independent probe.** `_tools/amsdp_live_readonly_check.py` → **PASSED**, 26/26 pages served, deployed head =
  tree head, 0 failures. Frontend logs: **0** error lines across both rebuilds and both runs.
* **Still not verified.** That the publish itself succeeds against live data — withheld by the authorisation, not
  overlooked. **O-MD-5** is that write test, pending separate approval. **O-MD-1** and **O-MD-3** close here.

**Publication of the deployment.** Code `79e312a` (the feature), `f4ed31b` (documentation correction),
`656db8e` (the fieldset fix + the browser check); documentation in the commit carrying this paragraph, Docs Index
**Revision 129** and the report's §9–§10.


## 87. Scheduling P1 implemented: several time periods per configuration row, a new `/scheduling` workspace, and a narrow front-desk session-create capability (code `b85f730`, not deployed, no database touched)

**Task.** The Product Owner's decision document of 2026-12-04 authorised incremental implementation of the
approved scheduling scope, decision by decision, with D-1 (receptionist scheduling authority) required to land
in the **permission and workflow phase** rather than be postponed. This work package is **P1** of
`docs/plan/AMSDP_Enhanced_Multi_Dimensional_Doctor_Scheduling_Proposal_V1.0.md` §10: multiple time periods per
row and the row-editor shell — plus the narrow capability, because P1 is the phase that introduces the
authoring workflow.

**What shipped.** Backend: the capability `schedule.session.create` (receptionist only, not in the closed grant
list), a `require_any_permission()` dependency factory, `create_session` entering through `schedule.manage`
**or** the narrow capability with every guard unchanged, and `create_schedule` accepting it **only** for the
empty container (no templates, no effective dates, no appointment-model change, else `403`). Frontend: the new
`pages/scheduling.js`, pure helpers `normalisePeriods`/`periodsProblem`/`rowSessions`/`builderSessions`/
`rowsProblem` plus `BUILDER_ROW_LIMIT` in `lib/facility.js`, 21 bilingual keys, the client mirror of the new
capability, and the nav entry. `/schedules` untouched (D-7). No schema change, so no migration.

**Evidence, with the numbers.**

| Check | Result |
|---|---|
| `node --test tests/*.test.mjs` (frontend) | **884 tests · 882 pass · 0 fail · 2 pre-existing skips** — 13 of them new in `scheduling-builder.test.mjs` |
| `python -m pytest tests/test_role_coverage.py -q` | **45 passed in 0.74s** — database-free; now asserts the capability allowed and `schedule.manage`/`schedule.approve`/`schedule.read` denied |
| `npx --no-install next build` | **exit 0**; `ƒ /scheduling 2.89 kB / 126 kB` first load |
| Negative control | `rowSessions` broken (`day + 1`): **13 tests · 11 pass · 2 fail**, the two named assertions red; restored, `facility.js` `sha256 4A63C920…B19D` identical, suite green again |

**What is not claimed.** No DB-backed module was executed — `test_scheduling`, `test_facility_doctor`,
`test_security`, `test_doctor_scope_isolation`, `test_schedule_change_requests` remain **UNEXECUTED**, because
the owner's §10 required the test-database strategy to be presented before any protected database operation, and
a destructive-class run is exactly that. No request reached any service; no container was rebuilt; nothing was
deployed; no session was published to `amsdp` (D-8). **Not VERIFIED** live and **not ACCEPTED**. **D-6** is
approved but deliberately **not** folded into P1; it is the first item of P2.

**A wrong premise in this window, found and corrected.** The test-database strategy first asserted that *"no
dedicated test database exists"* — inherited from the proposal's §11.1 and written without reading
`docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`. It is wrong:
`amsdp_test` exists, is instrument-verified and ran 240 DB-backed tests green on 2026-12-02. **This register is
what caught it** — §84 above says "`amsdp_test` restored", which contradicts the claim. Both documents were
corrected in place, with a visible correction record, in a follow-up commit; the proposal is left as published
because it was the analysis current at the time, and the correction is recorded in the report, the strategy and
Docs Index **Revision 132** rather than spread silently. **The lesson is a §12 lesson:** the index maps this
subject to a document that existed and was not read.

**Documents.** `implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` (**new**),
`testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` (**new**, corrected in place), Docs Index
**Revision 131** (registration) and **Revision 132** (the correction), this section. No file was moved, renamed
or deleted; no owner-controlled document was modified; no migration-manifest entry is required.

**Publication.** Code and first documentation commit **`b85f730`** — 14 files, **+1,475 / −6**, pushed
`73a0339..b85f730` to `origin/hackathon-mvp`, remote verified at
`b85f730efaea2d8c9d963bfad7d50502ae881b5f`. The correction (Revision 132, this section, the two corrected
documents) follows as one documentation commit; as the register says elsewhere, a document cannot cite the
commit that contains it.


## 88. Scheduling P2: a read-only server-side preview, per-row publication results, retry of refused rows only, D-6 and the container condition (not deployed, no protected database written, one migration still owed)

**Task.** P2 of `docs/plan/AMSDP_Enhanced_Multi_Dimensional_Doctor_Scheduling_Proposal_V1.0.md` §10, authorised
by the Product Owner's decision document of 2026-12-04 and by the P2 instruction of the same date: the
read-only preview route, per-row publish results with retry, **D-6** (a request-supplied `effective_from` may
not be in the past), the PO's condition on the empty-container extension, and the **A-TD-2** module that proves
the front desk's create path from the API.

**What shipped.** Backend: `POST /api/v1/branches/{branch_id}/sessions/preview` with a closed verdict
vocabulary (`ok` / `duplicate` / `doctor_overlap` / `chamber_overlap` / `branch_not_assigned` / `past_date` /
`invalid`) that answers the status publish will give, writes nothing and takes no row lock; `_effective_from`
(D-6) wired into `create_session` **and** `update_session`; `_conflict_message` extracted so create and preview
return byte-identical 409 sentences; `create_schedule`'s narrow path now requires an **active doctor↔branch
assignment**. Frontend: `previewGroups`/`previewPayload`/`plannedFingerprint`/`verdictsFor`/`mayPublish`/
`newRun`/`markResult`/`retryIndices`/`runSummary` in `lib/facility.js`, the preview→publish→retry flow and a
per-row status column in `pages/scheduling.js`, 22 bilingual keys. No bulk endpoint (D-2), `/schedules`
untouched (D-7), no schema change, no migration, no deployment, nothing written to `amsdp` (D-8).

**Evidence, with the numbers.**

| Check | Result |
|---|---|
| `python -m pytest tests/test_scheduling_front_desk.py -q` (new, disposable SQLite) | **31 passed in 1.92s** — 31 tests: the capability, the container boundary, the 404 non-disclosure, D-6, and the preview |
| Regression set, six SQLite-backed modules | **135 passed in 8.52s** |
| `python -m pytest tests/test_security.py -q` on `amsdp_test`, `-Verify`-proven target | **25 passed in 51.91s** |
| `python -m pytest tests/test_doctor_scope_isolation.py -q` / `tests/test_schedule_change_requests.py -q` | **38 passed** / **22 passed** |
| `test_facility_doctor.py` / `scheduling/tests/test_scheduling.py` on `amsdp_test` | **UNEXECUTED** — 40 and 54 errors, all `relation "schedule_change_requests" does not exist` (A-TD-1 finding, A-TD-5) |
| `node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/*.test.mjs` | **891 tests · 889 pass · 0 fail · 2 pre-existing skips**; `scheduling-builder.test.mjs` **20 passed**, 7 of them new |
| `npx --no-install next build` | **exit 0**; `ƒ /scheduling 3.87 kB / 129 kB` first load (P1: 2.89 kB / 126 kB) |
| Negative controls (throw-away pytest plugin, deleted, never committed) | `_effective_from` neutralised → **5 failed**; overlap/leave helpers neutralised → **13 failed**; container assignment check neutralised → **2 failed**. The tests bite |

**Two findings this window produced.** (1) **`amsdp_test` is one Alembic revision behind head** —
`c9a2f4b8d1e7` against `d1a4c7e92b38 (head)` — so `schedule_change_requests` is absent and `purge_org` errors at
setup. The run stopped exactly where the test-database strategy requires it to stop; no migration was run and no
row was removed (`purge_org` rolls back on exception). Carried as **A-TD-5**. (2) **The MP-18 audit guard caught
the new route** — `sessions.py::preview_sessions writes with no audit` — and it was right to: it treats every
POST as a writer. Rather than exempt it, `tests/test_schedule_audit_coverage.py` gained
`READ_ONLY_POST_ROUTES` plus two tests that make the allowlist earn its place (the named route is scanned with
every same-module helper it reaches; a stale entry also fails). Pointing it at `create_session` fails with
`create_session → .add(), .commit(), .flush(), sync_slot_templates → .add()` — the transitive walk caught a
write one call deeper, which a comment exemption would have missed.

**What is not claimed.** The two PostgreSQL-backed A-TD-1 modules are **UNEXECUTED**, not passing. The
database-level duplicate guarantee and concurrent publish are **unrun** — SQLite cannot exercise PostgreSQL
partial unique indexes or `SELECT … FOR UPDATE`, so the survey-level pre-check is tested and the row lock is
not. The preview's advisory (not authoritative) status is a design decision, not a proof of race-freedom. No
migration, seed, reset, drop or deployment was performed; nothing was ACCEPTED. **Open items for the owner:**
**A-TD-5** (authorise `d1a4c7e92b38` on `amsdp_test` only) and **O-P2-1** (should D-6 also cover
`POST /api/v1/schedules`?).

**Documents.** `implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md`
(**new**), `testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` (**corrected in place** — the A-TD-3 run
record), Docs Index **Revision 133** (registration), this section. No file was moved, renamed or deleted; no
owner-controlled document was modified; no migration-manifest entry is required.

**Publication.** One commit under `.clinerules` §14 — eight code and test files, the new module, both
documents and this section — **`28fa90d`**, 12 files, **+2,337 / −98**, pushed `1af92b6..28fa90d` to
`origin/hackathon-mvp`, remote verified at `28fa90d15956a3419e4e6f8aa4ff536b000d4177`. This SHA line is
added by the follow-up documentation commit, for the reason Revision 122 gives: a document cannot cite the
commit that contains it.


## 89. O-P2-1 implemented and A-TD-5 executed: D-6 reaches `POST /api/v1/schedules`, `amsdp_test` is brought to head with a verified backup, and five previously-unrunnable PostgreSQL modules go green (not deployed, `amsdp` untouched, two test defects corrected)

**Task.** The Product Owner's consolidated P2 instruction of 2026-12-04: approve and apply **O-P2-1** (D-6 on
the container route, with the empty-container case preserved), authorise and execute **A-TD-5** (migration of
`amsdp_test` to `d1a4c7e92b38`, and nothing else), finish the authorised P2 verification, and prepare — without
running — a deployment readiness assessment for the Ubuntu development/demo stack.

**What shipped (code).** `scheduling/main.py` now imports `sessions._effective_from` and applies the D-6 floor
to a request-supplied `effective_from` on `POST /api/v1/schedules`. One helper, one facility-day definition, one
message — not a second rule that can drift from the session route's. The floor is evaluated **after**
authorisation (`branch_accessible`, doctor scope, doctor and branch lookups, and the narrow-capability 403), so a
cross-tenant caller still receives the non-disclosing 404 and a receptionist supplying any date still receives
403 rather than a date verdict; it judges against the **token's** organization, never the body's
`organization_id`; and an absent or empty date still stores `None`, so no date is invented for the empty
container. `PATCH /api/v1/schedules/{id}` is deliberately **not** covered — the owner named three surfaces, and
adding a fourth silently would be an override (**O-P2-5**).

**What shipped (tests).** `TestScheduleRouteEffectiveFrom` — eight tests: past date refused with the refusal
quoting the *facility's* day; today / +1 / +400 accepted; the receptionist's container carrying no invented date
(both the absent and the explicitly-empty body); the 403-before-422 ordering; and F-13's malformed-date message
preserved. Two further modules were corrected where they encoded a superseded rule (below).

**A-TD-5, executed with every pre-condition checked first.** `current_database()` = `amsdp_test` asserted
*inside* the connection; revision `c9a2f4b8d1e7`; `d1a4c7e92b38.down_revision` = `c9a2f4b8d1e7` with a single
head and an identical git blob (`50a4b3d0…`) in both repositories — the on-disk SHA-256 difference is CRLF and
nothing else; and a backup (`pg_dump -Fc`, 262,040 B, `pg_restore --list` = **281** entries, SHA-256
`5e8aba36…` equal container-side and host-side, stored outside the repository). The run printed
`Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests`; the nine business tables counted
identically before and after (`70|72|109|219|190|103|11|0|1486`); the new table's five indexes (including
`uq_request_pending_duplicate … WHERE status = 'pending'`), two check constraints and five foreign keys were read
back with `\d`. No reset, no reseed. **`amsdp` was read only** — and was already at `d1a4c7e92b38`, so the
assessed deployment needs no migration at all.

**Evidence, with the numbers.**

| Check | Result |
|---|---|
| `tests/test_scheduling_front_desk.py` (SQLite) | **39 passed** (31 before; +8 for O-P2-1) |
| `tests/test_facility_doctor.py` on `amsdp_test` | **40 passed** — was **40 errors** at `c9a2f4b8d1e7` |
| `scheduling/tests/test_scheduling.py` on `amsdp_test` | **54 passed** — was **54 errors** |
| `scheduling/tests/test_schedule_blocks.py` on `amsdp_test` | **35 passed** — never runnable before |
| `scheduling/tests/test_schedule_audit.py` + `tests/test_announcement_delivery_set_null.py` | **18 passed** |
| `test_capacity_integrity.py` + `test_appointment_reliability.py` + `tests/test_overbooking_api.py` | **71 passed** — the PostgreSQL duplicate-index and concurrency modules the owner asked for |
| `tests/test_e2e.py` | **21 passed** |
| SQLite regression set (7 modules) | **214 passed in 8.05s** |
| Negative controls (throw-away plugin, deleted, never committed) | D-6 floor removed → **1 failed**; a date defaulted instead of absent → **9 failed**, including both "no invented date" cases |

**Two test defects surfaced the moment the modules could run, and both were corrected in the tests, not the
product.** (1) `test_facility_doctor.py` asserted that the receptionist's session POST is **403** — the
pre-**D-1** answer, which the owner replaced with 201 when it granted `schedule.session.create`. It now asserts
the D-1 split: publish allowed, while delete and `PATCH /schedules` remain 403. (2) Four modules
(`scheduling/tests/test_scheduling.py`, `scheduling/tests/test_schedule_blocks.py`, `tests/test_e2e.py`) anchored
their fixtures on `effective_from="2026-01-01"` and on the April-2026 days they queried; **D-6** now refuses
that literal, so each derives its date horizon from the clock with a month of margin and keeps the queried day
inside the schedule's window. Neither change alters product behaviour, and the superseded assertions are quoted
in the report so the change is auditable.

**What is not claimed.** The **scheduling** paths still have no PostgreSQL concurrency test: nothing drives two
live connections at `assert_no_conflict`'s `SELECT … FOR UPDATE`, and nothing forces
`uq_request_pending_duplicate` to fire — **O-P2-3 stands**, even though the appointment-side concurrency modules
pass. The backup is verified *readable and complete*, not *restored* (a restore needs a scratch database and its
own approval). Nothing was deployed, restarted, browser-verified or **ACCEPTED**.

**Documents.** `deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md` (**new**);
`implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md` (**corrected in
place** — §7.6, §8.2, §9 closed A-TD-5 and O-P2-1 and opened O-P2-5, §10 follow-up compliance);
`testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` (**corrected in place** — the 2026-12-05 A-TD-5 run
record, including the note that the label *A-TD-5* was already used there for the CI second-witness proposal);
Docs Index **Revision 134**; this section. No file was moved, renamed or deleted; no owner-controlled document
was modified; no migration-manifest entry is required.

**Publication.** One commit under `.clinerules` §14 — the six changed files, the new assessment and the three
document corrections — **`1deebd3`**, 11 files, **+921 / −78**, pushed `dc22ffd..1deebd3` to
`origin/hackathon-mvp`, remote verified at `1deebd37cbc8eb0ef780f2a19d30ed92294473e8` with `git ls-remote`
(an independent read, not the local tracking ref). This SHA line is added by the follow-up documentation
commit, for the reason Revision 122 gives: a document cannot cite the commit that contains it.


## 90. Scheduling P2 deployed to the Ubuntu demo stack: two services rebuilt, `amsdp` untouched, read-only API verification green, browser verification not performed (D-P2-1…D-P2-4 executed, D-P2-5 deferred)

**Authorisation.** The Product Owner approved D-P2-1 (window), D-P2-2 (bundle transport and fast-forward),
D-P2-3 (`amsdp` backup) and D-P2-4 (verification stays read-only), and **deferred D-P2-5** — D-6 was **not**
extended to `PATCH /api/v1/schedules/{id}`, so **O-P2-5 stands**. The twelve authorised steps and both limits
were followed in order.

**What ran.** Bundle `656db8e..47e7a55` (145,160 B) → `scp` → `git fetch` → `git merge --ff-only`; host HEAD now
`47e7a55f678246bdb30e5348a153e2346c6de5a0`. Backup first: `amsdp_pre_p2_20261205T063534Z.dump`,
**1,895,566 B**, `pg_restore --list` **294** entries, SHA-256 `a20e116c3176…f009bc` identical container-side and
host-side, stored outside the repository. Rollback tags `amsdp-scheduling:pre-p2` / `amsdp-frontend:pre-p2`
armed **before** the build. Then `_tools/amsdp_rebuild.sh scheduling frontend`: both images built, **only those
two containers** recreated, every service ready, `--verify` ok on all ten. No migration ran; `amsdp` is still at
`d1a4c7e92b38`. No schedule, session, appointment, patient or queue row was created or changed.

**Evidence.** `sessions/preview` in the served schema: **0 → 1**. Preview: `200`, one verdict per proposed
session — `ok`/201/publishable and `doctor_overlap`/409/refused, `publishable: 1, refused: 1`. Negative D-6:
`422` `effective_from must not be earlier than the facility operating day (2026-12-05)`, reached even with a
bogus body `organization_id`, which proves the token's tenant decided it. `GET /schedules`, `GET /scheduling`,
`GET /` all `200`; the served chunk carries `previewSessions`, `verdictDuplicate`, `verdictPastDate`,
`verdictChamberOverlap`. Nine of ten counted tables identical to the pre-deployment baseline, which itself
reproduced the assessment's §6 figures exactly.

**Two audit rows, and the conflict they create.** `audit_events` 20917 → 20919: `platform.cross_org.access`
(the `admin` token belongs to `demo-br-hq`, the preview targeted `demo-br-001`, and Q-1 requires that access to
be recorded) and `request.denied` (the deliberate 422, `DENIAL_STATUSES = {403,404,422}`). Step 11 said the
counts "must remain unchanged" while step 10 required both checks; the checks were run and the increments are
reported with their causes. The preview itself writes **nothing**: the same call by `br_admin` on its own branch
left every count unchanged.

**Findings.** **F-1** — the approved range contains **P1** as well as P2, so it touches `backend/common/auth.py`
and `permissions.py` (+49 / −0, purely additive); `_tools/amsdp_rebuild.sh` says a `backend/common/` change
requires rebuilding all eight backend images, while step 8 forbids exactly that. The additions are consumed only
by `backend/scheduling/**` (rebuilt), so live behaviour is unchanged, but the eight images are now older than
the repository and are **not** claimed verified — **O-D1-1** (rebuild or accept). **F-2** —
`demo/AMSDP_Demo_Credentials_V1.0.md` is stale for **all six** accounts; the working credential is the gitignored
`.env` key **`AMSDP_DEMO_PASSWORD`**, not the `_ADMIN` name the sheet cites, and one password opens all six
roles — **O-D1-2**, owner-controlled document, no credential quoted. **F-4** — assessment §12.3 item 3 asks for
a *publish*, which D-P2-4 forbids — **O-D1-3**. Nothing was rolled back: the deployment is healthy and the two
failures were credential discovery and the absence of a browser, neither a defect in the deployed code.

**What is not claimed.** No browser was driven, so §12.3 (R-5) stays **open**; the backup is verified readable,
not restored (R-4); the scheduling paths still have no PostgreSQL concurrency test (**O-P2-3** stands); and
nothing is **ACCEPTED** — deployment is not acceptance.

**Documents.** `deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md` (**new**);
Docs Index **Revision 135**; this section. No file was moved, renamed or deleted; no owner-controlled document
was modified; no migration-manifest entry is required.

**Publication.** One commit under `.clinerules` §14 carries the new record, the index revision and this section —
**`0af99d3`**, 3 files, **+648 / −0**, pushed `47e7a55..0af99d3` to `origin/hackathon-mvp`, remote verified at
`0af99d3e0dd26113d37f3a2c8bae982f086c8127` with `git ls-remote` (an independent read, not the local tracking
ref). As Revision 122 and 131 explain, a document cannot cite the commit that contains it, so this SHA line is
added by the follow-up documentation commit.

**The host stays at the deployed revision.** `/home/shomonrobie/amsdp` remains on **`47e7a55`** — the revision
that was actually built into the two images — and was **not** advanced to `0af99d3`, which is documentation
only. Keeping the host equal to the deployed code is the point: it makes "what is running" answerable by
`git rev-parse HEAD` rather than by memory. Advancing it is a separate, trivially safe documentation sync that
this authorisation did not ask for and `.clinerules` §14.3 does not grant.

## §91 — 2026-12-05 — P2 post-deployment remediation: O-D1-1 answered without a rebuild, the credentials sheet corrected and re-verified, and the browser verification that R-5 left open — performed, and failing

**Package.** Post-deployment remediation of the P2 deployment (§90), under the Product Owner's
instruction of 2026-12-05. Bounded: read-only checks and documentation correction were authorised;
rebuilds, restarts, database writes and anything else protected required approval first.

**What did not happen, on purpose.** No service was built, rebuilt, stopped or recreated — all ten
containers keep their §90 uptimes and image IDs. No migration, reset, seed or restore. No schedule,
session, appointment, patient or queue row created, changed or deleted. Publish and Retry were never
clicked. `:pre-p2` stays armed. D-6 on `PATCH /schedules/{id}` untouched (**O-P2-5** deferred).
**Nothing is ACCEPTED.**

**O-D1-1 — answered, and the answer is "not a problem".** The range's entire `common/` change is
**+49 / −0**: a new `require_any_permission` dependency factory and one capability string,
`schedule.session.create`, appended to the receptionist list. An exhaustive scan at `47e7a55` finds
**no reference to either symbol outside `backend/scheduling/` and the test suites**; no HTTP route
serves a capability catalogue (`PERMISSIONS` is used by `identity` only to validate a role name, and
by `identity/permissions.py` only as in-process re-export); and `common/auth.get_current_user`
re-reads grants from `staff_capability_grants` on **every** request, so each service authorises from
its own copy plus the database and cannot inherit a stale decision from `identity`. The eight older
images therefore cannot observe the difference. What remains is a **traceability** gap — host
`git rev-parse HEAD` says `47e7a55` while eight images were built from `656db8e` — recorded, with the
image→revision mapping stated explicitly, not repaired by rebuilding. Options A/B/C are put to the
## §113 — 2026-12-08 — O-P3A6-14 re-verified, and its delivery record closed against languages the facility cannot speak (residual R-1)

**Task.** The assignment carried by name as **O-P3A6-14** — *"queue announcements use the facility's resolved
language, not the operator's UI locale"*. Inspection established that this was **already fixed, tested, documented
and published**: `439eaf5cc63b41c4e5c42a507fcb1cd04a36e3f8` with its documentation commit
`7c386d032fbcff75da91df7d84dce55188024831` (register §111, Docs Index Revision 157), both confirmed this session as
ancestors of `origin/hackathon-mvp` = local `HEAD` = `5cb2a520f6dff151e836edcf3ec2f7a5d0a0da98`. The package
therefore did **not** re-fix it. It re-verified it with output observed in this session, and it closed the one
residual defect in the same language path that the original package's Phase F review did not reach.

**The residual defect (R-1).** The terminal now *speaks* the facility's resolved language, but the **record** of what
it spoke was still client-supplied and unvalidated: `announcements.py:284` wrote
`"language": _clip(data.language, 8)` into `queue_announcement_deliveries.language` (append-only, `String(8)`,
`nullable=False`) and into the `queue.announcement.requested` audit payload. `_clip` trims and truncates; it does not
validate, so `"fr"`, `"EN"`, `"en-US"`, `"english"` and any other short string reached the trail — values
`voice_pack_policy.LANGUAGES` can never produce. O-P3A6-14 decided *what is spoken*; R-1 decides *what is written
down*, and the latter was still open (`.clinerules` §3: audit integrity; no client-supplied authority).

**What shipped.** No schema change, no migration, no permission, no configuration, no frontend product change.

1. `backend/common/announcement_language.py` (**new**, 63 lines) — the vocabulary declared **once**
   (`LANGUAGES`, `DEFAULT_LANGUAGE`) plus `announcement_language(value)` → the value when declared, else `""`.
   Dependency-free, so `voice_pack_policy` stays executable without FastAPI, SQLAlchemy or a database.
2. `backend/organization/voice_pack_policy.py` (**+13 / −2**) — imports and **re-exports** the two names, so
   `policy.LANGUAGES` / `policy.DEFAULT_LANGUAGE` are unchanged for every caller and the literal no longer exists
   twice. **`resolve_config` and its precedence rule are untouched.**
3. `backend/queuing/announcements.py` (**+43 / −9**) — `claimed_language = _clip(...)`;
   `language = announcement_language(claimed_language)`; the `INSERT` stores `language`; the audit event reports the
   stored value and, only when the claim was **discarded**, adds `language_claim`. Docstring states the attestation
   boundary.
4. `backend/tests/test_announcement_claim_language.py` (**new**, 160 lines, **10 tests**) — the vocabulary decision,
   the one-declaration guard, the claim wiring, the disclosure of a discarded claim, and a negative control.
5. `frontend/tests/voice-pack-admin.test.mjs` / `voice-pack-upload.test.mjs` (**+15 / −3**, **+17 / −5**) — see the
   deviation below.

**Why the vocabulary moved into `common` — read from the images, not assumed.** `backend/queuing/Dockerfile` copies
`queuing/` and `common/`; `backend/organization/Dockerfile` copies `organization/` and `common/`. Neither carries the
other's package, so `queuing` importing `organization.voice_pack_policy` would pass in this checkout and fail in the
container — the failure mode `announcement_config.py:51-61` records having already made once. `common` is the only
location both services can see, and it follows the existing `common/doctor_directory.py` precedent.

**Tests — real output, this session.**

| Command | Result |
|---|---|
| `pytest tests/test_announcement_claim_language.py --collect-only -q` | **10 tests collected** |
| the same suite via the project's dependency-free runner (pytest refuses the reserved target — §13.5, D-PICK-2, correctly) | **10 tests, 10 pass, 0 fail** |
| Negative control: defect reintroduced by hand into `announcements.py` | **10 · pass 8 · fail 2** (`test_the_claim_records_the_validated_language`, `test_the_claim_is_decided_once_and_reused`); restored, `SHA-256 7317D246…7F8C31` **identical** before and after |
| `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** — precedence, role matrix, lifecycle, upload checks, after the re-export |
| `python scripts/que-006-w2-reliability/check_call_event_identity.py` | **16 tests, 16 pass, 0 fail** |
| `python scripts/que-006-w3-voice-config/check_migration_graph.py` | **23 revisions, single head `d1a4c7e92b38`** |
| `pytest . --collect-only -q` (whole backend) | **2319 tests collected in 1.93 s**, no collection error |
| `node --test tests/queue-announcement-facility-language.test.mjs` | **tests 13 · pass 13 · fail 0 · skipped 0** |
| `node --test tests/queue-announcement-*.test.mjs tests/queue-announcements-boundary.test.mjs tests/voice-pack-*.test.mjs` | **tests 281 · pass 280 · fail 0 · skipped 1** |
| `npm test` (whole frontend) | **tests 1007 · pass 1005 · fail 0 · skipped 2 · todo 0**, exit 0 — identical to the §112 / Revision 158 baseline |
| `py_compile` on the four touched Python files | **OK** |

The skips are the pre-existing `next/dist/build/swc` JSX assertions, stated rather than hidden. The **1007 / 1005 / 2**
figure recorded by §112 is observed independently here for the first time, and reproduces exactly.

**Deviation — two published test files were edited, and it is disclosed rather than folded in.** The first regression
sweep returned **281 · pass 278 · fail 2**: `voice-pack-admin.test.mjs:178` and `voice-pack-upload.test.mjs:131` parse
`voice_pack_policy.py` for `LANGUAGES: tuple[str, ...] = ("bn", "en")`, and moving the declaration removed the literal
they read. They failed **for the right reason** — they were guarding the old location. They were **re-pointed, not
weakened**: `policyTuple(name, source = POLICY)` gained a source parameter (default unchanged, so `PLATFORM_ROLES`,
`STATUSES`, `TRANSITIONS`, `VOICE_CONFIG_ROLES` still read the policy file), a `LANGUAGE_POLICY` constant reads
`backend/common/announcement_language.py`, and the two assertions **compare exactly what they compared before**. After
the change: **281 · pass 280 · fail 0 · skipped 1** and `npm test` back at 1007 / 1005 / 2. This is a defect this
package introduced and then repaired; it is not a pre-existing failure and is not reported as one.

**What is not claimed.** No live announcement, no Bangla aural demonstration (changing a facility's language is a
business-data act, §13.5), no deployment, no browser run. The 25 PostgreSQL-backed voice-pack API cases and the
DB-backed delivery tests (`backend/queuing/tests/test_queue.py:1586, 1827`) are **unexecuted** — **D-2** is still the
approval gate — so the `INSERT`, the audit row and the `ON CONFLICT` claim are proven by their unchanged contract and
by pure tests, not by execution. `transport` is still clipped free-text (same shape, out of scope, recorded). **R-2**
is a proposal, not an implementation. **D-5** and the O-P3A6-15 lifecycle remain untouched, and no pack exists or was
created.

**Grade (`.clinerules` §7).** **IMPLEMENTED · TESTED** (10/10 new with a red-then-restored negative control; 50/50 and
16/16 pure backends; 13/13 the original suite; 1005/1007 the whole frontend; 2319 collected) · **NOT VERIFIED** (no
live claim, no deployment, no stored row read back) · **NOT ACCEPTED**. **O-P3A6-14 remains closed for code**; **R-1 is
now closed for code too**; **R-2**, the live demonstration, the deployment and the PostgreSQL-backed suites are open.

**Document and publication.** The evidence is recorded in
`docs/implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Verification_and_Delivery_Record_Addendum_V1.0.md`
(new, `docs/implementation/`, §11 — no document moved, renamed or deleted, so **no migration-manifest entry is due**),
with Docs Index **Revision 159** and its `implementation/` row in the same work package. Files are staged **by explicit
path** and reviewed with `git diff --cached`. The owner's uncommitted **public-website** material in `frontend/`
**Published as `5c3bc3c02d88f49e36d4dfba5655ebbeba8f0d9c`** — `5cb2a52..5c3bc3c`, **9 files, 864 insertions /
19 deletions**, on `hackathon-mvp`, confirmed on both sides with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The SHA line is carried by this small follow-up documentation commit, for the
reason Revision 122 gives: a commit cannot cite itself.

(`AppShell.js`, `Alert.js`, `auth.js`, `_app.js`, `index.js`, `components/public/`, `lib/public/`, `pages/public/`,
`pages/login.js`, `styles/public.css`, `tests/public-site.test.mjs`) and the three untracked programme documents
(`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`,
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`) are **not** part of this package and were left
untouched. The commit SHA is recorded by the follow-up documentation commit (§93 precedent) and stated there, not
invented here.


**Why the facility language is *not* resolved inside the claim.** Doing so would mean reading
`announcement_platform_config` and `Organization.config` — declared in the organisation service — from inside the
queue transaction. That is a cross-service data-boundary decision, not a bug fix. It is raised as **R-2** with two
shapes (resolve-and-record; or mark the row as attested) and **left to the Product Owner**. This package stops at the
vocabulary boundary, deliberately.

owner in `deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md` §8.

**O-D1-2 — corrected in place and re-verified.** The owner-controlled
`demo/AMSDP_Demo_Credentials_V1.0.md` now cites the single shared key `.env`
**`AMSDP_DEMO_PASSWORD`** in place of `AMSDP_DEMO_PASSWORD_ADMIN`, and the five stale literal
passwords it printed are **removed, not reprinted**. Read-only verification inside the `identity`
container (`bcrypt.checkpw`, password passed through the process environment, never printed):
`matched=6 of 6` for `admin`, `org_admin`, `br_admin`, `receptionist`, `doctor`, `assistant`;
`documented_literals_still_validating=0 of 5`; `audit_events` **20919 → 20919**. Account scope,
display names, organization and branch columns were preserved untouched; their staleness
(`org1`/`br1` vs `demo-org-001`/`demo-br-hq`/`demo-br-001`, `API Base 8110`, the receptionist row
predating **D-1**, and `frontend/pages/index.js:37`) is reported as **O-D1-2b**/**O-D1-5**, not
edited. The shared password was not changed.

**O-D1-3 / R-5 — browser verification performed: 19 green, then a real defect (F-5).** Headless
Chrome via Playwright, driven from the Windows workstation against `http://192.168.68.108:3100`:
login as `br_admin` through the real form, `/schedules`, `/scheduling`, three configuration rows
built from live data, one Preview. Nineteen assertions passed — both pages `200`; the branch
selector shows `demo-br-001` and is not hidden; the builder adds rows; the three demo doctors are
selectable; the plan lists three sessions; every row reads *Not previewed yet*; **Publish is
disabled**; the preview-required hint shows; **no Retry button exists**. Then the verdict column
stayed empty. `POST /api/v1/branches/demo-br-001/sessions/preview` returns **404** through the
frontend: `next.config.js` maps only the exact `/api/v1/branches/:branchId/sessions` to
`scheduling:8004`, so `sessions/preview` falls through to the generic `/api/v1/branches/:path*` →
`organization:8001`. Confirmed three ways — `organization:8001` → **404 `{"detail":"Not Found"}`**,
`scheduling:8004` → **405 Method Not Allowed** (route exists), and `/app/next.config.js` **inside the
running container** carries no preview rule. So the image matches the repository: a code gap, not a
stale build, and **not** an API fault — the API's 200-with-verdicts from §90 stands. The P2 UI is
**DEPLOYED and unusable, and fail-closed**: it cannot write, and it cannot publish. A one-rule patch
is written in the plan (§7) and **deliberately not applied**, because it changes a deployed artefact
and needs a frontend rebuild the owner has not authorised (**O-D1-5**); a rewrite-coverage guard test
that would have caught this is proposed as **O-D1-6**. A second run with no locale override confirms
the page renders and the builder works in the default Bangla locale, and records **F-6** (React
hydration warnings `#418`/`#423`, page functional) as an observation for triage.

**The no-resubmit property — proved without a publish.** 21 assertions against the **shipped**
`frontend/lib/facility.js` imported unmodified into Node: `pass=21 fail=0`, including *a created row
is never demoted*, *retry excludes the created row*, *`pending` is not retryable*, and *an unknown
verdict code is refused*. The live publish-then-retry — the only scenario that would truly exercise a
resubmission — needs a write and remains **unexecuted**, recorded as unexecuted (**O-D1-3**).

**Data and audit.** `schedules` 17, `schedule_sessions` 7, `appointments` 2384, `patients` 2994,
`alembic_version` `d1a4c7e92b38` — all unchanged, and the browser issued **no** write request. The
`audit_events` delta 20919 → **20921** is **both rows identified**: two authenticated
`request.denied` records, `status=404`, actor `branch_admin`, on the preview POST — **F-5 being
observed**, one per browser run. **Security events, not business-data changes**; the unauthenticated
probes appended nothing, which is why the delta is two and not five.

**Documents.** `deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md`
(**new**), `deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md` (**new**),
`demo/AMSDP_Demo_Credentials_V1.0.md` (**corrected in place, within the authorised act**),
`deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md` (**§15 added, nothing
rewritten**), Docs Index **Revision 136**, this section. No file moved, renamed or deleted; no
migration-manifest entry required.

**Publication.** One commit under `.clinerules` §14 carries the six documentation files — **`7f91448`**,
6 files, **+880 / −8**, pushed `0af99d3..7f91448` to `origin/hackathon-mvp`, remote verified at
`7f914482520d97ce6bca4299957d396af5790c53` with `git ls-remote` (an independent read, not the local
tracking ref). **No code change is included: the F-5 patch is not in the tree.** As Revisions 122 and
131 explain, a commit cannot cite its own SHA, so this line is added by the follow-up documentation
commit.

**The host stays at the deployed revision.** `/home/shomonrobie/amsdp` remains on **`47e7a55`**, the
revision built into the two images, and is **not** advanced to these documentation commits.

**Addendum (2026-12-05, same work package, second documentation commit) — the verdicts verified.**
Carried under `.clinerules` §14 as a second commit: the record's **§14** (nine subsections), this
paragraph and the Docs Index Revision 136 addendum. Read-only; **no deployment action, no rebuild, no
restart, no database write**; the host stays on `47e7a55`. **26 pass / 1 fail** (`verdict.mjs`,
`verdict2.log`): the per-row verdicts `ok` / `doctor_overlap` / `doctor_overlap` were computed by the
deployed `scheduling` service and rendered by the deployed UI with the server's own refusal reason and
`Publish sessions — 1`, while **no write request was issued**. The single failure is **F-6**, now
quantified rather than guessed: **5** hydration warnings in the default Bangla locale versus **15** under
the English-label override, so the four `#425` are the harness's own artefact. `audit_events`
**20921 → 20921**, business tables unchanged, `alembic_version` `d1a4c7e92b38` — the four *allowed*
preview POSTs appended nothing, while the first segment's *refused* requests appended two
`request.denied` rows; the audit trail distinguishes a security event from a read. **Still
unexecuted:** the publish results panel (needs a write, O-D1-3), live Retry of refused rows, and the
unmodified client path (**F-5**, awaiting **O-D1-5**). Nothing is ACCEPTED; the publication line above
is unchanged and remains accurate for the first commit.

**Publication (second commit).** **`4bb1c09`**, 3 files, **+210 / −1**, pushed `9176dbf..4bb1c09` to
`origin/hackathon-mvp` and verified at `4bb1c098b9facf35b597b2c731555f7ad505336c` with `git ls-remote`
(an independent read of the remote, not the local tracking ref). Documentation only; the Ubuntu host
stays on `47e7a55`. The one deletion is a bullet of the record's §13 that the first insertion had split
from its list — repaired, not removed.



## §92 — 2026-12-05 — F-5 fixed and deployed: the session preview reaches `scheduling` again, and the unmodified client is verified end to end (frontend-only rebuild)

**Package.** The correction the Product Owner approved after §91 — **O-D1-1 = Option A** (frontend-only
rebuild), **O-D1-5** (the preview rewrite), **O-D1-6** (rewrite-coverage tests). Authorised explicitly:
frontend tests and build, commit and push, the frontend rollback tag, rebuilding and restarting **only**
the frontend, and read-only live verification. **Not authorised and not done:** any backend rebuild or
restart, any database act, publishing or retrying (**D-P2-4**), and any ACCEPTED marking.

**The defect, restated in one line.** `next.config.js` mapped `/api/v1/branches/:branchId/sessions`
**exactly**, so `/sessions/preview` matched only the generic `/api/v1/branches/:path*` rule, was
forwarded to `organization`, and the browser received `404 {"detail":"not found"}` where a verdict should
have been.

**The change (commit `8384ef6`, 5 files, +242/−23).** One rewrite —
`/api/v1/branches/:branchId/sessions/preview` → `scheduling:8004` — inserted as the **4th of 26** rules,
ahead of the generic branches rule at position 9, because Next.js applies the first match in **array
order**, not by specificity. Nine focused tests in the new `frontend/tests/preview-route-proxy.test.mjs`;
the matcher extracted into `frontend/tests/rewrite-table.mjs` so the new file and
`next-config-rewrites.test.mjs` cannot disagree (first-match semantics now explicit, no behaviour
change); and the `pages/index.js:37` hint corrected — **confirmed** misleading, not guessed: the host
`.env` defines only `AMSDP_DEMO_PASSWORD`, while the hint named `AMSDP_DEMO_PASSWORD_ADMIN`, a key that
does not exist there, and `seed_demo.py` falls back to the shared key anyway.

**Tests (workstation).** Whole frontend suite **900 tests / 898 pass / 0 fail / 2 pre-existing skips**,
including 9/9 new; production **`next build` exit 0**, 15/15 static pages. **Mutation proof, run not
argued:** deleting the rule gives **pass 5 / fail 4** — the exact four assertions that would have caught
F-5 — and restoring it returns 9/9 with the file's SHA-256 unchanged. The guard is not vacuous.

**Publication and rollback.** `8384ef6`, pushed `a6a863c..8384ef6`, remote verified with `git ls-remote`
at `8384ef696b2097ee51acc79817c13b0c2a7ed2e5`. Git rollback tag
**`frontend-pre-p2-preview-rewrite`** → `47e7a55` (the revision built into the previously deployed
image), pushed. Image rollback tag **`amsdp-frontend:pre-p2-preview-rewrite`** = `3875a1abde87` armed
**before** the build; `:pre-p2` (`a4284561e33e`) untouched.

**Transport and deployment.** The host has no GitHub key, so the established **git bundle** route:
`47e7a55..hackathon-mvp`, 58,130 B, `git bundle verify` *okay* *requires* `47e7a55`, `git merge
--ff-only` — a genuine fast-forward (`47e7a55` is an ancestor of `8384ef6`), tracked tree clean
afterwards, the three pre-existing untracked host documents preserved. Then `docker compose build
frontend` **exit 0** and `docker compose up -d --no-deps frontend`; new image **`e9dee56adedd`**. Host
HEAD `47e7a55` → **`8384ef6`**. **10/10 services healthy**; no backend container was built, recreated or
restarted.


**Live verification through the real client (the thing §91 could not do).** New harness
`live.mjs`, which installs **no `page.route`, no proxy, no redirect** — the browser issues what the
deployed frontend tells it to. **25 pass / 0 fail, exit 0.** The browser's own
`POST /api/v1/branches/demo-br-001/sessions/preview` went to `192.168.68.108:3100` and came back
**`200`**, `server: uvicorn`, `{ok: 1, doctor_overlap: 2}`; the UI rendered *Can be published* for row 1
and the server's own refusal sentence for rows 2–3; `Publish sessions — 1`, disabled before the preview
and enabled for exactly the previewed plan; **no Retry control**, correctly, because no run exists.
`/schedules` and `/scheduling` both `200`, with rows and the plain form working. The counterfactual was
measured on the same host: `organization:8111` answers **`404 {"detail":"Not Found"}`** and its own
OpenAPI contains **0** occurrences of `sessions/preview`, while `scheduling:8114` serves it and its
OpenAPI contains it — the defect and the repair identified without inference.

**Read-only, third proof.** 16 requests in the session: 14 `GET`, one login `POST`, one preview `POST` —
no business write. `audit_events` **20921 → 20921**, `schedules` 17, `schedule_sessions` 7,
`appointments` 2384, `patients` 2994, `login_attempts` 0, `alembic_version` `d1a4c7e92b38`. The newest
row in the entire append-only trail is still dated **2026-11-18**: the build, the restart, three browser
sessions, three logins and three previews appended nothing.

**Disclosed harness defects.** The first two live runs reported one and two failures; **all of them were
my assertions**, not the product — one counted `POST /api/v1/staff/login` as a business write, and one
assumed a `GET .../sessions` read could not occur. Both were corrected in the harness and the corrected
run is the 25/0 above; the logs of the flawed runs are kept beside it.

**Still open.** The publish results panel (needs a write — **O-D1-3**, D-P2-4), live Retry of refused
rows, **F-6** (this run recorded the forced-English figure `#425`×4 / `#418`×7 / `#423`×4; triage
separate), **O-P2-3** (concurrency), **O-P2-5** (D-6 on `PATCH`), **R-4** (backup restore never
exercised). Nothing is ACCEPTED.

**Documents.** The remediation record's **§15** (eleven subsections), Docs Index **Revision 137**, this
section. No file moved or renamed; no migration-manifest entry.

**Publication.** One documentation commit — the record §15, this section and Revision 137 —
**`a0c3bac`**, 3 files, **+318 / −0**, pushed `8384ef6..a0c3bac` to `origin/hackathon-mvp` and verified at
`a0c3bacb3291cd484cc1ac47d34c89ff67c630b7` with `git ls-remote` (an independent read of the remote, not the
local tracking ref). This SHA line is itself added by the follow-up documentation commit, because a commit
cannot cite itself. The **host advanced to `8384ef6`** in this
work package, which is the code change, not the documentation: the documentation commits are not
deployed, and the frontend image in service was built from `8384ef6` alone.

---

## §93 — 2026-12-05 — D-PICK-2/3/4 implemented and tested; D-PICK-1 investigated and proposed (host untouched)

**Authority.** The Product Owner's approval of 2026-12-04, *"PRODUCT OWNER APPROVAL — SCHEDULING BRANCH PICKER
AND DEMO-DATA HYGIENE"* (D-PICK-1…D-PICK-4), executed in the order it set. Code, tests, documentation and
publication authorised; **no** database write, no reset or reseed, **no deployment**, no branch modification.

**Work package content.** Three code decisions in one import-closed layer plus one investigation:

* **D-PICK-2** — `backend/common/test_safety.py` (reserved-database model, `refuse_reserved_database`,
  `verify_session_identity`, `dsn_in`), `backend/conftest.py` (session-level refusal), `backend/tests/amsdp_test_support.py`
  (third check in `purge_org`), `backend/seed/seed_demo.py` (`reset()` identity proof), `.github/workflows/ci.yml`
  (CI database renamed `amsdp` → `amsdp_ci_test`), `.env.example`; new `backend/tests/test_protected_database_refusal.py`.
* **D-PICK-3** — `frontend/pages/scheduling.js` (three list states, empty state naming the branch, error + Retry),
  `frontend/lib/i18n.js` (four bilingual keys, the Product Owner's sentences verbatim); new
  `frontend/tests/scheduling-empty-branch.test.mjs`.
* **D-PICK-4** — `frontend/lib/auth.js` (`getSchedulingBranch` / `setSchedulingBranch`, per user, page-scoped),
  `frontend/pages/scheduling.js` (priority order + explicit `onChange` + page-scoped caption).
* **D-PICK-1** — `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`: 16 tables, 7 audit rows, 16
  foreign keys measured; options A–D with **B (retire, `status = 'inactive'`) recommended**; **nothing executed**.

**Tests and checks actually run (this tree).**

| Command | Result |
|---|---|
| `pytest tests/test_test_safety_guard.py tests/test_protected_database_refusal.py -q` | **80 passed** (2.86 s) |
| `pytest tests/test_purge_org_safety.py tests/test_collection_purity.py tests/test_purge_org_contract.py -q` (`AMSDP_TEST_MODE=destructive`, `amsdp_test`) | **17 passed** (6.74 s): 5 purge-safety + 12 collection/contract |
| `pytest tests/test_demo_dataset_scratch.py -q` | **21 passed** (2.16 s) |
| `pytest --collect-only -q` | **2,227 tests collected**, exit 0 |
| `pytest tests/test_test_safety_guard.py -q` with the ambient DSN aimed at `amsdp` | **exit 4**, reserved-database refusal, `no tests ran in 0.08s` |
| `npm test` (frontend) | **910 tests, 908 pass, 0 fail, 2 skipped** |
| `npm run build` (frontend) | **EXIT=0**, `/scheduling` compiled |
| `amsdp-test-run-*.lock` files left behind | **0** |

**Database acts.** None. The only SQL issued was read-only `SELECT` for the D-PICK-1 assessment, through
`docker compose exec -T db psql` with the script on stdin; `amsdp`, `amsdp_demo` and `amsdp_test` were not
modified. No migration, no seed, no reset, no drop.

**Deployment.** None. The Ubuntu host remains at `8384ef6` with the frontend image built from it; the code in this
package is **not deployed**, so `/scheduling` on the host still behaves as the diagnosis recorded.

**Verification gaps, stated.** The database-backed backend modules were **not run** in this package (they need
`_tools/amsdp_test_db_env.ps1`); CI's renamed database is **unverified** until the next run completes; the empty
state is proven by source-level tests plus a build, not by a browser on the host.

**Documents.** New: `docs/implementation/AMSDP_Scheduling_Branch_Picker_Hardening_Implementation_Report_V1.0.md`
(30,240 B) and `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` (20,063 B). Updated: this
section, `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 139). No file moved or renamed; no
migration-manifest entry.

**Status.** D-PICK-2, D-PICK-3 and D-PICK-4 **IMPLEMENTED + TESTED**; D-PICK-1 **INVESTIGATED** (proposal only);
**nothing DEPLOYED**, **nothing ACCEPTED**.

**Publication.** One commit, **`4cf7e11080c35e6fd321ba3105273f2e9d2d1c56`**, 18 files, **+2066 / −74**, pushed
`b33e78a..4cf7e11` to `origin/hackathon-mvp` and confirmed with `git ls-remote origin hackathon-mvp` (an
independent read of the remote). The tree was clean afterwards. The commit holds two enumerable layers, because
`docs/governance/AMSDP_Docs_Index_V1.0.md` carries Revision 138 (the previous session's diagnosis report) and
Revision 139 (this package) in one file and cannot be split without partial-file staging: *(a)* the completed,
unmodified diagnosis documentation; *(b)* this work package. **Deviation recorded:** a documentation layer rode
with a code commit. The test figures in the table above were re-run *after* the commit and are the ones stated;
the report's first-draft diffstat (**12 files / 602 insertions**) was an estimate and has been corrected in
`§7`/`§11` of the implementation report to the measured **13 files / 919 insertions** (code) plus **5 files /
1147 insertions** (docs). This SHA line is added by the follow-up documentation commit, since a commit cannot
cite itself.

**Follow-up documentation commit.** The correction above, the re-verified test counts and the `§11` *Publication*
section are in **`7f3a5c25615e032d0fe51af6e3d0dd14972917ba`** (`7f3a5c2`, 3 files, +78/−25), pushed
`4cf7e11..7f3a5c2` and confirmed by `git ls-remote`. This one-line addition is made by a further documentation
commit, which by the same rule carries no citation of its own SHA. D-PICK-1's figures were also re-checked
read-only against the Ubuntu host in this session — branch `BR_UPH-003` `active`, 16 tables carrying `branch_id`
with only `audit_events` non-zero (6 rows), **7** audit rows mentioning the id, **16** foreign keys all
`NO ACTION`, and the creating actor `98d54aea-…` absent from `staff_users` (0 rows) — so every number in the
assessment is now measured in the session that published it.


---

## §94 — 2026-12-05 — O-DPICK1-1 fixed: `branch.updated` now records the branch state before the change

**Authority.** This work package is the one §93 recommended and the Product Owner's D-PICK-1 decision reserved:
*"Fix the `branch.updated` audit defect first (O-DPICK1-1): two lines and a test, so the retirement's own audit
row tells the truth."* Code, tests, documentation and publication authorised under `.clinerules` §14;
**no** database write, no migration, **no deployment**, no branch modification, nothing ACCEPTED.

**The finding, confirmed by reading the served code rather than the earlier report.** `update_branch`
(`backend/organization/main.py`) ran its `setattr` loop first and built the audit event afterwards, so `before`
and `after` were both read from the already-mutated object. Every `branch.updated` event this service had ever
written therefore carried the post-change values in **both** halves — not only a status change, and including
updates that really did change something. The row itself was always persisted correctly; the *record* was not.
Captured before the fix, from the new regression module run against the unmodified handler:

```
E   assert {'name': 'Post-change Branch', ...} == {'name': 'Pre-change Branch', ...}
E     Differing items:
E     {'name': 'Post-change Branch'} != {'name': 'Pre-change Branch'}
```

**Implementation.** One handler, one helper, one field list:

* `_BRANCH_AUDITED_FIELDS = ("name", "address", "phone", "status")` — the endpoint's mutable set, used by both the
  update loop and the snapshot so they cannot drift;
* `_branch_snapshot(branch)` — reads those four fields from the ORM row;
* `before = _branch_snapshot(branch)` **before** the loop, `session.flush()` after it, then
  `record_audit(..., before=before, after=_branch_snapshot(branch))` — the order `scheduling` already uses for
  `schedule.updated`.

The payload gains `address` and `phone`; `name` and `status` are retained, so no reader breaks. No event was
added, renamed or removed; permission (`branch.manage`), `require_org_access`, the non-disclosing 404, accepted
status values, the response body and the transaction boundary are unchanged.

**Paths examined, and what was deliberately not changed.** `grep 'branch\.updated'` matches one emitter, before
and after. `create_branch` (`branch.created`) is correct by construction. `update_branch_policy`
(`doctor_name_announcement_config.branch_updated`) is a different contract and already snapshots `before` first.
**`update_org` has the same defect** — `organization.updated` builds `before` after its own loop — and is **not**
changed: a different audit contract, outside this package. Raised as **O-DPICK1-1b**.

**Regression tests — `backend/organization/tests/test_branch_update_audit.py`, 10 tests, new module.** The oracle
is independent of the implementation: the four mutable fields are read from PostgreSQL in a fresh session
**before** and **after** the request and compared with the event payloads field for field, which is what proves
*when* the snapshot was taken. Rows 1–4 are the ones that were **red** against the defect.

| # | Test | What it pins down |
|---|---|---|
| 1 | `test_before_snapshot_is_taken_before_the_mutation` | `before` == the row read before the PATCH, `after` == the row read after it, and the two differ |
| 2 | `test_every_changed_field_appears_in_both_snapshots` | name + address + phone + status changed at once; each value accurate on its side |
| 3 | `test_unchanged_fields_are_identical_in_both_snapshots` | a rename leaves address, phone, status identical in both halves |
| 4 | `test_no_op_update_is_still_audited_and_reads_as_no_change` | a no-op is still audited once, reading `before == after` |
| 5 | `test_the_event_names_the_entity_tenant_and_actor` | service, target type, org, branch, actor and role |
| 6 | `test_invalid_body_writes_no_branch_updated_event` | 422 writes no successful-update event |
| 7 | `test_missing_branch_is_a_404_and_writes_no_event` | 404, no event |
| 8 | `test_foreign_tenant_branch_is_a_404_and_is_left_untouched` | cross-tenant 404, row untouched |
| 9 | `test_caller_without_branch_manage_gets_403_and_no_event` | 403, row untouched, no event |
| 10 | `test_a_failed_audit_write_leaves_no_partial_update` | a failing `record_audit` leaves the branch unchanged |

**Tests and checks actually run (this tree).** Target: `amsdp_test` on the Ubuntu host, identity proved
in-connection (`current_database()` → `amsdp_test`, revision `d1a4c7e92b38`, already a head — no
`alembic upgrade` was run).

| Command | Result |
|---|---|
| `pytest organization/tests/test_branch_update_audit.py -q` **before** the fix | **4 failed, 6 passed** (exit 1, 25.61 s) |
| `pytest organization/tests/test_branch_update_audit.py -q` **after** the fix | **10 passed** (exit 0, 23.57 s) |
| `pytest organization/tests audit/tests tests/test_denial_audit.py tests/test_denial_audit_contract.py tests/test_doctor_scope_isolation.py tests/test_dashboard_org_scope.py tests/test_schedule_audit_coverage.py scheduling/tests/test_schedule_audit.py -q --tb=line` | **306 passed** (exit 0, 328.77 s) |
| `pytest --collect-only -q` | **2,237 tests collected** (exit 0, 2.19 s) — was 2,227, i.e. +10 = this module |

**Unexecuted, stated.** The remaining backend modules were not run as one full-suite selection (CI runs the whole
suite); the frontend suite and build were not run (no frontend file touched); CI was not triggered from this
workstation; no browser or live-API verification was performed, because the Ubuntu host runs a different
revision and deploying it is outside this package.

**Database acts.** None beyond `amsdp_test`. No write to `amsdp` or `amsdp_demo`, no DDL, no migration, no seed,
no reset, no destructive cleanup, no database repair. **The stray Uttara branch
`907face5-2ae0-4e26-9830-81773292ecfb` is still `active`** and was not modified.

**Deployment.** None. The Ubuntu host remains at `8384ef6`; no image rebuilt, no service restarted.

**Documents.** New:
`docs/implementation/AMSDP_Branch_Update_Audit_Snapshot_Implementation_Report_V1.0.md` (20,346 B / 298 lines).
Updated: this section, `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 140), and
`docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` (O-DPICK1-1 marked fixed, O-DPICK1-1b
added, the retirement itself still open). No file moved, renamed or deleted — no migration-manifest entry.

**Status. O-DPICK1-1 IMPLEMENTED + TESTED**; **VERIFIED** only in the sense that the assertions read PostgreSQL
directly (a second, independent artefact) — **not** verified against a deployed service, a browser or CI.
**Nothing DEPLOYED. Nothing ACCEPTED.** The D-PICK-1 retirement remains a proposal awaiting approval; this fix
makes the retirement's audit row truthful, it does not authorise the call.

**Publication.** Code and test layer: one commit,
**`eb6a6de1dedc924e81a000f8aa1fa585e4fcbdf0`** (`eb6a6de`), **2 files, +353 / −3**
(`backend/organization/main.py` +32/−3; `backend/organization/tests/test_branch_update_audit.py` new, 321 lines),
staged by explicit path and reviewed with `git diff --cached --stat` before the commit. Documentation layer, one
commit: **`a1289662774d5f33ca0ab3bf7c720587e68a688a`** (`a128966`, **4 files, +479 / −2**) — this section, the new
implementation report, Docs Index Revision 140 and the assessment's Amendment A-1. Both commits are pushed to
`origin/hackathon-mvp` and the remote verified with `git ls-remote`; this one-line addition is made by a further
documentation commit, which by the same rule carries no citation of its own SHA (§93 precedent).


## §95 — 2026-12-06 — O-DPICK1-1b fixed: `organization.updated` now records the organization state before the change

**Authority.** The work package register §94 raised as **O-DPICK1-1b** and the Product Owner's follow-up task
named: *"`PATCH /api/v1/branches/{id}` must record the branch state before the change"* was the O-DPICK1-1 half;
the same correction is now required for the organization half, in its own package. Code, tests, documentation and
publication authorised under `.clinerules` §14; **no** database write, no migration, **no deployment**, no live
organization or branch record modified, nothing ACCEPTED. Base revision
`aed238ef2117974378c45636c895754f9ec3afa2`; working tree clean and aligned with `origin/hackathon-mvp` before
the first edit.

**The finding, re-established from the served code rather than from the earlier report.** `update_org`
(`backend/organization/main.py`, `PATCH /api/v1/orgs/{org_id}`) ran its `setattr` loop first and built the audit
event afterwards, so both halves of every `organization.updated` record were read from the already-mutated
object:

```python
        for field in ("name", "address", "timezone", "locale", "status"):
            ...
                setattr(org, field, val)
        record_audit(..., before={"name": org.name, "status": org.status},
                          after={"name": org.name, "status": org.status})
```

Two defects in one record: the **timing** (the `before` half was not a record of anything the organization ever
was) and the **width** (the payload named 2 of the endpoint's 5 mutable fields, so an address-, timezone- or
locale-only edit was recorded as if nothing had changed). `grep 'organization\.updated'` matches exactly **one**
emitter — `organization/main.py:311` after the fix. The other matches are documentation and an unrelated
frontend field `organization.updatedBy`. Captured before the fix, from the new regression module run against the
unmodified handler (exit 1, 18.81 s):

```
organization/tests/test_org_update_audit.py:170: AssertionError: the event's before payload is not
the state the row held before the PATCH — the snapshot was taken after the mutation
4 failed, 6 passed, 14 warnings in 18.81s
```

**Implementation.** One handler, one helper, one field list:

* `_ORG_AUDITED_FIELDS = ("name", "address", "timezone", "locale", "status")` — the endpoint's mutable set, used
  by both the update loop and the snapshot so they cannot drift;
* `_org_snapshot(org)` — reads those five fields from the ORM row;
* `before = _org_snapshot(org)` **before** the loop, `session.flush()` after it, then
  `record_audit(..., before=before, after=_org_snapshot(org))` — the order `scheduling` uses for
  `schedule.updated` and `update_branch` uses for `branch.updated`.

The payload gains `address`, `timezone` and `locale`; `name` and `status` are retained, so no reader breaks, and
nothing in this repository parses `organization.updated` into a fixed contract. No event was added, renamed or
removed; `require_permission("org.manage")`, `require_org_access`, the non-disclosing 404, `OrgUpdate`
validation, the response body and the transaction boundary are unchanged. No schema change was needed — the
payload lives in the existing `audit_events.before` / `.after` JSON columns.

**Paths examined, and what was deliberately not changed.** All 18 `record_audit(` call sites in
`organization/*.py` were listed. `create_org` (`organization.created`) and `create_branch` (`branch.created`)
write `after` only and are correct by construction. `announcement_config.*`, `doctor_name_announcement_config.*`,
the facility, notification, queue-calling, walk-in, doctor-directory, appointment-config and voice-pack events
are different contracts and none writes `organization.updated`. **`update_branch` was not modified**: O-DPICK1-1
already repaired it, and no genuine shared defect was found — the two handlers keep separate field lists on
purpose.

**Regression tests — `backend/organization/tests/test_org_update_audit.py`, 10 tests, new module (325 lines).**
The oracle is independent of the implementation: the five mutable fields are read from PostgreSQL in a fresh
session **before** and **after** the request and compared with the event payloads field for field, which is what
proves *when* the snapshot was taken (asserting merely that the halves differ would pass against the defect).
Rows 1, 2, 3 and 5 were **red** against the unmodified handler.

| # | Test | What it pins down |
|---|---|---|
| 1 | `test_before_snapshot_is_taken_before_the_mutation` | single-field update; `before` == the row read before the PATCH, `after` == the row read after it |
| 2 | `test_every_changed_field_appears_in_both_snapshots` | all five fields changed at once; each accurate on its side |
| 3 | `test_unchanged_fields_are_identical_in_both_snapshots` | a rename leaves address, timezone, locale, status identical in both halves |
| 4 | `test_the_event_names_the_entity_tenant_and_actor` | service, target type, tenant, actor, role; no invented `branch_id` |
| 5 | `test_no_op_update_is_still_audited_and_reads_as_no_change` | a no-op is still audited once, reading `before == after` |
| 6 | `test_invalid_body_writes_no_organization_updated_event` | 422 writes no successful-update event |
| 7 | `test_missing_organization_is_a_404_and_writes_no_event` | 404, no event |
| 8 | `test_foreign_tenant_organization_is_a_404_and_is_left_untouched` | cross-tenant 404 (never 403), foreign row untouched |
| 9 | `test_caller_without_org_manage_gets_403_and_no_event` | 403, row untouched, no event |
| 10 | `test_a_failed_audit_write_leaves_no_partial_update` | a failing `record_audit` leaves the organization unchanged |

**Tests and checks actually run (this tree).** Target: `amsdp_test` on the Ubuntu host, identity proved
in-connection by the harness (`current_database()` → `amsdp_test`, revision `d1a4c7e92b38`, already at head — no
`alembic upgrade` was run).

| Command | Result |
|---|---|
| `pytest organization/tests/test_org_update_audit.py -q` **before** the fix | **4 failed, 6 passed** (exit 1, 18.81 s) |
| `pytest organization/tests/test_org_update_audit.py -q` **after** the fix | **10 passed** (exit 0, 21.68 s) |
| `pytest organization/tests audit/tests/test_audit.py tests/test_denial_audit.py tests/test_denial_audit_contract.py tests/test_doctor_scope_isolation.py tests/test_schedule_audit_coverage.py scheduling/tests/test_schedule_audit.py -q --tb=short` | **299 passed** (exit 0, 360.98 s) |
| `pytest tests/test_security.py tests/test_role_coverage.py tests/test_platform_admin.py tests/test_dashboard_org_scope.py tests/test_doctor_directory_scope.py -q --tb=short` | **135 passed** (exit 0, 45.39 s) |
| `pytest --collect-only -q` | **2,247 collected** (exit 0) — was 2,237, i.e. +10 = this module |
| `pytest organization/tests/test_org_update_audit.py organization/tests/test_organization.py organization/tests/test_branch_update_audit.py -q --tb=short` — **published tree**, after all three commits | **40 passed** (exit 0, 85.32 s) — the new module plus the two existing organization/branch modules, so the widened payload breaks nothing they assert |

**Unexecuted, stated.** The `schema`- and `seed`-marked families (16 tests) were excluded from the broad run: the
safety guard refuses them under `AMSDP_TEST_MODE=destructive` by design, and running them needs a different mode
and, for the seed family, a decision outside this package. The **broad backend suite itself was launched and not
completed**: `pytest -q -m "not schema and not seed"` over all 2,231 remaining tests started at 05:58:37 on
2026-12-06, reached **150 tests with 0 failures and 0 errors**, and was stopped at 06:08:20 because at ≈0.25
tests/s it needed roughly three hours. No full-suite result is claimed; the run lock it held recorded a dead PID
and the post-publication run below reclaimed it through the guard's abandonment path, releasing its own normally —
`%TEMP%` held no `amsdp-test-run-*.lock` afterwards. Nothing was deleted by hand. The frontend suite and build
were not run (no frontend file touched); CI was not triggered from this workstation; no browser or live-API
verification was performed, because the Ubuntu host runs an older revision and deploying it is outside this
package.


**Database acts.** None beyond `amsdp_test`. No write to `amsdp` or `amsdp_demo`, no DDL, no migration, no seed,
no reset, no destructive cleanup, no database repair, no credential or `.env` change. **The stray Uttara branch
`907face5-2ae0-4e26-9830-81773292ecfb` is still `active`** and was not modified; D-PICK-1 remains a proposal.

**Deployment.** None. No image rebuilt, no service restarted, no Git reconciliation performed on the host.

**Documents.** New:
`docs/implementation/AMSDP_Organization_Update_Audit_Snapshot_Implementation_Report_V1.0.md`. Updated: this
section, `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 141) and
`docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` (§12 Amendment A-2 marks O-DPICK1-1b
fixed; O-DPICK1-1's own record above stands unchanged and the retirement is still open). No file moved, renamed
or deleted — no migration-manifest entry.

**Status. O-DPICK1-1b IMPLEMENTED + TESTED**, and **VERIFIED** only in the sense that the assertions read
PostgreSQL directly (a second, independent artefact) — **not** verified against a deployed service, a browser or
CI. **Nothing DEPLOYED. Nothing ACCEPTED.** O-DPICK1-1 stays a separate record; this package neither re-opens nor
restates it.

**Publication.** Code and test layer: one commit,
**`86713717f73e85023776677c4a6cb7d9583addc7`** (`8671371`), **2 files, +360 / −3**
(`backend/organization/main.py` +35/−3; `backend/organization/tests/test_org_update_audit.py` new, 325 lines),
staged by explicit path and reviewed with `git diff --cached --stat` before the commit. Documentation layer: one
commit — this section, the new implementation report, Docs Index Revision 141 and the assessment's Amendment A-2.
Both are pushed to `origin/hackathon-mvp` and the remote verified with `git ls-remote`; the documentation
commit's SHA is recorded by a further one-line addition, which by the same rule carries no citation of its own
SHA (§93 precedent).

**Recorded after publication.** Documentation layer:
**`963d08cb59bdf34d3444f4292c571700aa52c18a`** (`963d08c`, **4 files, +581 / −0**). Both commits were pushed to
`origin/hackathon-mvp`; `git ls-remote origin hackathon-mvp` returned the same SHA as local HEAD and
`git status --porcelain` was empty afterwards.

**Then verified on the published tree.** `8671371`, `963d08c` and the SHA record `ec74af7` were published, and the
published tree was re-tested at 06:14: **40 passed** (exit 0, 85.32 s) over the new module plus
`test_organization.py` and `test_branch_update_audit.py`. That run also reclaimed the abandoned lock of the
stopped broad run through the guard's abandonment path and released its own normally — no
`amsdp-test-run-*.lock` remained. This paragraph and the row above it were added by a further documentation
commit, which by the same rule carries no citation of its own SHA.



## §96 — 2026-12-06 — Standing Ubuntu development deployment authority formalised in `.clinerules` §15, with the operating procedure in runbook Amendment A-2 (nothing deployed)

**Authority.** The Product Owner's task of 2026-12-06: record the standing permission to deploy tested and published AMSDP changes from the Windows workstation to the Ubuntu development/demo host **as persistent agent governance**, not as conversation history, and document how such a deployment is executed. Documentation and publication authorised under `.clinerules` §14; **no** deployment, no Ubuntu Git reconciliation, no service restart, no database read or write, no migration or seed, no `.env` or credential change, no SSH configuration change, no branch-status change, nothing ACCEPTED. Base revision `fd87b7a895c8a98e2fee27039275b873d2ee15a6`; tree clean and aligned with `origin/hackathon-mvp` before the first edit.

**What was asked for, and where it landed.** One persistent instruction file — `.clinerules` — and one procedure of record — the existing runbook. **No new agent-instruction file was created**, and the runbook's path and title already existed, so it was amended rather than duplicated (`.clinerules` §11, §12).

| Artefact | Change | Size after |
|---|---|---|
| `.clinerules` | **new §15** ("Standing Ubuntu Development Deployment Authority (owner-confirmed 2026-12-06)"), subsections 15.1–15.5; three pointer edits in §4, §10, §14.3 | **35,934 B / 302 lines** (was 27,561 B / 233 lines; **+71 / −2**) |
| `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` | **new §14, Amendment A-2** ("standing routine development deployment authority: the procedure"), subsections 14.1–14.9 | **59,038 B / 942 lines** (was 46,681 B / 790 lines; **+152 / −0**) |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **Revision 142** | this revision |
| this register | **§96** | — |

**`.clinerules` §15 — what it authorises, and what it fences off.** Subsection *15.2* authorises, without per-deployment approval: SSH from Windows to the host; fetching and verifying the published `origin/hackathon-mvp` revision; **fast-forward-only** reconciliation of the host; preservation of host-owned material; a verified database backup before deployment; rebuild and restart of the **affected** AMSDP Compose services; deployment of tested and published backend and frontend changes; health, readiness, API, browser and regression checks; log and restart-count inspection; rollback of code or images by the documented procedure; and recording the evidence. Subsection *15.3* keeps four classes under separate approval, every time: **database changes** (migrations, DDL, reseed, reset/restore/replacement/recreation, deleting or truncating business data, out-of-band content changes, destructive tests against a protected database, with the explicit rule that a routine deployment never silently runs a migration or a seed); **live/demo business records** (organizations, branches, staff, doctors, patients, appointments, schedules, queues, the Uttara retirement — and explicitly **not** D-PICK-1's proposed status change for `907face5-2ae0-4e26-9830-81773292ecfb`); **credentials and environment** (`.env`, passwords, SSH keys, host access, secret exposure); and **destructive or infrastructure operations** (force-push, history rewrite, branch deletion, destructive repository cleanup, database drop/recreate, volume removal, destructive Docker volume or network operations — `down -v` named as destroying `amsdp_pg_data` — and host firewall, network, SSH or OS reconfiguration). Subsection *15.4* makes six safeguards mandatory for every deployment: **A** verify the source (clean tree, published SHA, tested code only); **B** inspect and preserve the host (no `reset --hard`, `clean`, rebase or force-push; fast-forward only; stop on unexpected tracked changes or unsafe divergence; the three known host-only paths preserved and **re-inspected rather than assumed**); **C** back up, verify the archive, record size and SHA-256, keep a copy outside the working tree, print no secret, and **deploy nothing if verification fails**; **D** deploy only the affected services, never restart PostgreSQL unnecessarily, never run a migration or seed, never touch `.env`; **E** verify the deployed commit, health, readiness, restart counts, logs, unchanged `alembic_version`, unchanged business-record counts and no unexpected audit writes; **F** roll back in the application layer only — never a database restore, never a destructive volume operation. Subsection *15.5* fixes the precedence: §15 authorises deployment and **not** data change, §13 and its §13.5 safeguards are unchanged, §14 still governs publication, §3 remains non-negotiable, `.clinerules` governs the runbook, and nothing is VERIFIED by the section itself.


**Runbook §14, Amendment A-2 — the procedure.** Nine subsections: *14.1* the two ends (Windows = source and publication workstation; Ubuntu = development/demo deployment host, code travelling through Git only); *14.2* Windows-side preconditions with the exact commands and the rule that an uncommitted or untested tree is never deployed; *14.3* fast-forward-only reconciliation on the host, with the four explicit stop conditions and the three known host-only paths, stating that `git status --porcelain` on the host — not the list — is the authority; *14.4* the backup sequence (identity by `current_database()`, `_tools/pg_backup.sh`, verified archive, size and SHA-256 recorded, a copy kept **outside** the working tree, no secret printed, no deploy on failed verification); *14.5* targeted deployment — the affected services named from the published diff, pre-deployment images tagged, `_tools/amsdp_rebuild.sh` or an explicit `build` + `up -d --no-deps`, `db` never rebuilt for an application change, `down -v` never run, no migration, seed, `.env` edit or volume operation; *14.6* verification and the evidence it must record (deployed SHA, services rebuilt, image tags kept, backup path/size/SHA-256, health probes on 8110–8117 and 3100, restart counts, logs, `alembic_version`, business-record counts before and after, exact commands); *14.7* rollback by kept image tag or by a **published `git revert`**, explicitly not by a database restore and not by `reset --hard`; *14.8* the acts that still need approval, deferring to `.clinerules` §15.3 as normative; *14.9* what the amendment leaves unchanged, including that no compose file, `.env`, volume, network or database object was modified to write it. Amendment A-1 is untouched and no earlier section was rewritten.

**Three pointer edits, deliberately narrow.** §4's *Docker, deployment, ports, infrastructure* routing row now reads **§13** and **§15**; §10's document index gains the §15 → Amendment A-2 pairing; and §14.3's "publication only" list is amended rather than rewritten — *"Ubuntu deployment or service recreation"* is **quoted as having been on that list** and marked as having left it on 2026-12-06, so the earlier rule stays readable as the record it was, and nothing previously published was deleted.

**Verification actually performed (documentation work only).** No test suite applies to a rules-and-procedure change and none was run; no suite result is claimed. What was checked and observed in this tree: both edited files parse as strict UTF-8 with **zero** mojibake; `.clinerules` now shows exactly fifteen `##` sections, with §15 and its five subsections in sequence and no duplicated or renumbered section; the runbook shows `## 13.` (A-1) and `## 14.` (A-2) in sequence, ending `*End of Amendment A-2.*`; all sizes and line counts above were measured with `Get-Item`/Python `len()` and the diff statistics with `git diff --numstat`, not estimated; `git diff` was reviewed file by file before staging.

**What this entry does not do.** It does not deploy, restart, rebuild or contact the Ubuntu host; it does not reconcile the host's Git state, and the host still runs the revision it ran before. It writes nothing to `amsdp` or `amsdp_demo`, runs no migration and no seed, changes no `.env`, credential, SSH key or host access, and leaves the stray Uttara branch `907face5-…` `active` — **D-PICK-1 remains a proposal awaiting the owner's approval of the exact `PATCH`**, and `.clinerules` §15.3 now says so in the persistent rules. O-DPICK1-2/3/4 are untouched. **Nothing is ACCEPTED**, and the first deployment performed under this authority is a separate work package that must produce its own evidence and its own register entry.

**Publication.** One documentation commit on `hackathon-mvp` carrying `.clinerules`, the runbook, this register section and Docs Index Revision 142 — staged by explicit path, never `git add -A`: **`5a28f1358d13a0ba952b253ba1f63ba242af6ecb`** (`5a28f13`, **4 files, +274 / −2**; per file: `.clinerules` +71/−2, runbook +152/−0, register +26/−0, index +25/−0). Pushed `fd87b7a..5a28f13` to `origin/hackathon-mvp`; `git ls-remote origin hackathon-mvp` returned the same SHA as local HEAD and `git status --porcelain` was empty afterwards. This paragraph is a follow-up commit which, by the §93 precedent, cannot cite its own SHA.

## §97 — 2026-12-06 — First deployment under the §15 standing authority: D-PICK-2/3/4, O-DPICK1-1 and O-DPICK1-1b deployed to Ubuntu and live-verified

**Authority.** The Product Owner's task of 2026-12-06 — *"First Authorised Ubuntu Deployment"* — executed under `.clinerules` **§15** (permission) and runbook **Amendment A-2, §14** (procedure), with **§14** governing publication and **§13** unchanged for every database act. No per-deployment approval was requested, because none is required for routine development deployment; **no reserved-approval boundary (§15.3) was crossed**, so no approval was sought for one either. Source of record: `55dd0cdaa1237d82d2c77e843a0bf4092438ca23` (`55dd0cd`), local `HEAD` equal to `origin/hackathon-mvp`, tree clean.

**Host before.** `/home/shomonrobie/amsdp` on `hackathon-mvp` at `8384ef696b2097ee51acc79817c13b0c2a7ed2e5`, tracked tree clean, no stash, three untracked owner paths (hashed before and after: `86303a93…`, `dad15787…`, and the three `docs/qwaiting/` files `e6366d3b…`, `6d2cf762…`, `49ff666b…` — all five digests identical). Ten services healthy; 444G free; `~/amsdp-backups/` present.

**Transport.** The host has no GitHub key (`Permission denied (publickey)`), so the established **git bundle** route: `git bundle create … 8384ef6..hackathon-mvp` → **137,545 B**, `git bundle verify` *okay* **requiring exactly `8384ef6…`**, SHA-256 `be71bf69…750e` identical on both ends, `scp` to `/tmp`, host `git bundle verify` *okay*, `git fetch … hackathon-mvp` (`FETCH_HEAD` = `55dd0cd`), then **`git merge --ff-only`** → `Updating 8384ef6..55dd0cd`, **Fast-forward, 26 files, +4565 / −82**.

**Backup (§15.4 C).** Identity read in-connection — `current_database()` = **`amsdp`** — alembic `d1a4c7e92b38`. `_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` → `amsdp_amsdp_20261206-140703.sql.gz`, **1,803,053 B**, `gzip -t` **OK**, SHA-256 `f66f8ef8c64f5eae174cf02ee79a61a8c57fc9d793bec8566fa368e1444cbe02`, outside the working tree; the script's own spot check (`organizations=421`, `patients=2994`) matched the baseline. No secret printed.

**Services rebuilt: two, by an explicit diff argument.** The published range changes exactly two runtime artefacts — `backend/organization/main.py` → **`organization`** (O-DPICK1-1/1b) and `frontend/pages/scheduling.js` + `lib/i18n.js` + `lib/auth.js` → **`frontend`** (D-PICK-3/4). `backend/common/test_safety.py` is copied into all eight backend images but has **no runtime importer** (only `conftest.py`, `seed/*`, `tests/*`), and those are not copied into any image at all — the seed runs from the host `.venv`. The `amsdp_rebuild.sh` heuristic that rebuilds all eight on a `common/` change was therefore **not** applied; the deviation is recorded in the deployment record §7, together with the residual fact that seven images keep an inert older copy of that module. `db` was neither rebuilt nor restarted.

**Deployed.** Pre-deployment tags kept: `amsdp-organization:pre-55dd0cd` (`a918af74069e`), `amsdp-frontend:pre-55dd0cd` (`e9dee56adedd`). `_tools/amsdp_rebuild.sh organization frontend` → new image IDs `d61e3ee399dc` and `c72b2a679d57`; readiness pass over all ten services **ok**; `appointments/list` without a token **401**; `3100/appointments` **200**.

**Verified (§15.4 E).** Host `HEAD` = `55dd0cd`. Every service `running (healthy)`; restart counts `organization` **0**, `frontend` **0**, others unchanged; no traceback and no error in either log. `alembic_version` **`d1a4c7e92b38` unchanged**; all twelve business counts identical before and after (organizations 421, branches 268, staff_users 1,748, staff_doctor_assignments 291, doctors 605, doctor_branches 15, patients 2,994, schedules 17, schedule_sessions 37, appointments 2,386, queue_entries 51); **`audit_events` 21,040 → 21,040, delta zero**. Container/source hashes equal for `organization/main.py` (`05e65115…`), `frontend/lib/i18n.js` (`1463e1f3…`) and `frontend/pages/scheduling.js` (`d13e2469…`).

**Feature verification.** *D-PICK-2* — **85 passed** on the deployed tree (`test_protected_database_refusal`, `test_test_safety_guard`, `test_purge_org_safety`), run with the target pointing at a non-existent, non-reserved name so a defective guard could only fail to connect; the guard refuses `amsdp`, `amsdp_demo`, `postgres`, `template0`, `template1` by name and allows an ordinary dedicated test-database name. *D-PICK-3* — a real Chromium session (host, `127.0.0.1:3100`, form login) rendered the exact approved Bangla empty-state sentence for the genuinely empty branch, and rendered the distinct load-failure sentence — with the empty state **absent** — when `/api/v1/doctors` was deliberately aborted; a populated branch showed 8 doctor and 9 chamber options. *D-PICK-4* — the default branch is the principal's own (`demo-br-hq`), the session picker still reads `Head Office — Gulshan`, choosing `907face5-…` as the operating branch left `amsdp_branch` **unchanged** while `amsdp_scheduling_branch:<user>` recorded the choice, and `/appointments` kept its own context. *O-DPICK1-1/1b* — proven deployed by byte-identical files; the two `organization/tests/` modules were **not re-executed** because they require the dedicated test database that does not exist and may not be created without approval (§13.5), so they are reported **unexecuted** and their publication results stand. *Regression* — `_tools/amsdp_live_readonly_check.py --host 192.168.68.108` → **"PASSED — every assertion held"**: all services answer `/health`, every published `GET` refuses an anonymous caller, all 26 frontend pages serve HTTP 200. The browser session issued **zero** POST/PUT/PATCH/DELETE requests after sign-in.

**Probe corrections, recorded rather than hidden.** Three assertions in my own verification probe were wrong and were corrected against the documented design: a receptionist *does* see the org branch catalogue (`list_branches`, `backend/organization/main.py:355-360`, is org-scoped by design); `amsdp_branch` *is* legitimately seeded from the token by `AppShell`, so "unchanged" — not "absent" — is the correct assertion; and Head Office — Gulshan is genuinely empty (0 doctors, 0 chambers), so it is not the right subject for a "populated branch" check. **The product was correct in all three cases.**

**Rollback.** Not used — no regression was found. The prepared targets were kept; a database restore is explicitly not part of the rollback procedure (§15.4 F).

**What this entry does not do.** No migration, no DDL, no seed, no reset/restore, no `.env`, credential, SSH, firewall or network change, no business-record write, no volume or destructive Docker operation, no force-push or history rewrite. **D-PICK-1 was not performed**: branch `907face5-2ae0-4e26-9830-81773292ecfb` remains present, `active` and unchanged — it was read only. O-DPICK1-2/3/4 are untouched. **Nothing is ACCEPTED.**

**Record and publication.** Full evidence in
`docs/deployment/AMSDP_D_PICK_2_3_4_Deployment_and_Live_Verification_Record_V1.0.md` (new; filename checked for
collision — none), this §97, and Docs Index **Revision 143**, staged by explicit path (never `git add -A`):
**`a9fb7d42baf65ec3f23cbccd116ea41ed369aebc`** (`a9fb7d4`, **3 files, +439 / −0**), pushed
`55dd0cd..a9fb7d4` to `origin/hackathon-mvp` with `git rev-parse HEAD` equal to
`git ls-remote origin hackathon-mvp` and a clean tree afterwards. This sentence was added by the follow-up commit
that carries it (§93 precedent: a commit cannot cite its own SHA).


## §98 — 2026-12-06 — D-PICK-1 executed: the duplicate `Uttara Branch` retired on the Ubuntu demo stack, and inactive-branch behaviour made correct everywhere

**Authority.** The Product Owner's explicit authorisation of 2026-12-06 to retire **one** branch (`907face5-2ae0-4e26-9830-81773292ecfb`) by setting its `status` to `inactive` through the supported application operation, with the code, tests, documentation, publication, deployment and verification needed to make that change correct and safe. Implementation and publication under **§14**; deployment under the **§15** standing authority with runbook **Amendment A-2 §14** as procedure; **§13** unchanged for every database act. This is the item `.clinerules` §15.3 named as **not** approved by the standing deployment authority — it proceeded only because it was separately authorised, and it crossed no other §15.3 boundary. No deletion was authorised and none occurred.

**What the change actually required.** Retiring a row is one `PATCH`; making `inactive` *mean* something was the work package, because no clinical service read `branches.status` at all. `backend/common/branch_scope.py` now holds the single rule (`OPERATING_STATUS`, `is_operating_status`, `operating_only`, `branch_is_operating`, `require_operating_branch`), with NULL/blank reading as operating to match `queuing.display._active`, and `permitted_branches()` requiring an operating branch in **both** its paths. New `backend/common/operating_branch.py` is an ASGI **write** guard — a write from a session whose branch was retired is `403 {"detail": "branch is not active"}` and is recorded as `request.denied`; reads are never refused. Installed in `appointment`, `queuing` and `scheduling` and deliberately **not** in `organization` (reactivation is the repair path) or `identity` (login and explicit selection must work). `organization/main.py` gained `?status=active|inactive` (unknown value `422`; no filter still returns every branch). Booking, schedule and session resolution refuse a retired target with `422`. Frontend: `pages/scheduling.js` asks `?status=active`; `components/AppShell.js` **asks the server** whether the branch was retired and shows `branchRetired` only on a status it actually reads, never switching the session and never re-issuing a token; `lib/branch/context.js` `branchIsOperating()`; `lib/i18n.js` bn + en. **No schema change, no migration, no deletion.**

**Tests, on the dedicated test database.** `amsdp_test` on `192.168.68.108:5433` (alembic `d1a4c7e92b38`), never `amsdp` (§13.5). New `tests/test_operating_branch_guard.py` **15 passed**; new `organization/tests/test_branch_retirement.py` **15 passed**; `organization/tests` **55**; `scheduling/tests` **101**; `queuing/tests identity/tests` **211**; `appointment/tests` **182**; `patient/tests audit/tests` **47**; `doctor/tests` **27**; frontend `npm test` **918 passed, 2 skipped, 0 failed** (920 total, +10 new). `backend/tests -m "not seed"` **1,412 passed / 73 failed**, against **1,397 passed / the same 73 failed** on a clean worktree of `76f3e95` — the only difference is the 15 new passes, so the 73 are measured pre-existing, not asserted to be.


**The one business-data change.** An authenticated `org_admin` of `demo-org-001`, `PATCH /api/v1/branches/907face5-…` `{"status": "inactive"}` — the permissioned (`branch.manage`), tenant-checked, audited operation, no SQL. **HTTP 200**; read-back `inactive` with `id`, `organization_id`, `name`, `code`, `address`, `phone` unchanged. The audit row reads `before.status = "active"`, `after.status = "inactive"` and nothing else — the repaired `branch.updated` path (O-DPICK1-1) working. The script refused to run unless the row was the expected organisation, the expected code and still `active`.

**Deployment.** Host `~/amsdp` on `hackathon-mvp` **`55dd0cd` → `1eeeed9`**, via git bundle (the host has no GitHub key), fetched and **`--ff-only`** merged; three owner-only untracked paths preserved and re-checked. Backup `amsdp_amsdp_20261206-182810.sql.gz`, **1,808,252 B**, `gzip -t` **OK**, SHA-256 `052e15fb…0339cfb`, outside the tree. `_tools/amsdp_rebuild.sh organization identity appointment queuing scheduling frontend` — **six** services, images changed; `db` untouched and **`doctor`/`patient`/`audit` not rebuilt** because the changed `common/` modules have no runtime importer there (residual: an inert older copy of `common/` in those three images, recorded). Order: code deployed and healthy → **read-only pre-check on the new code** (catalogue 6, `?status=active` 6, `?status=retired` **422**, permitted set 6 with the target still offered) → retirement → verification. No migration, no seed, no reset, no volume operation, no `.env` change.

**Verified.** `10/10 running (healthy)`, **restart count 0 on all ten**, `db` up 3 days and `audit`/`patient`/`doctor` up 2 days; `alembic_version` **`d1a4c7e92b38` unchanged**. Live API `dpick1_verify.py` → **14 checks, 0 failed**: row still readable (not deleted), `inactive`, same organisation, same identity, administrative catalogue 6 rows, operating catalogue 5 without it, permitted set 5 without it, legitimate Uttara still offered, unknown filter **422**, selecting the retired branch **404 `{"detail": "not found"}`**. Chromium on the host `dpick1_ui.py` → **14 passed, 0 failed**: retired branch absent from both pickers (5 options), `Uttara ×1` in the scheduling selector, the retired-session notice shown with the right sentence and **no session switch and no token re-issue**, the notice clears on an explicit choice, D-PICK-3 empty state intact; four screenshots. Counts identical before/after apart from the change: organizations 421, staff_users 1,748, staff_doctor_assignments 291, doctors 605, doctor_branches 15, patients 2,994, schedules 17, schedule_sessions 44, appointments 2,388, queue_entries 53, facility_rooms 146, floors 159, departments 123; retired-branch references 0 across six tables; `demo-br-003` 2 / 14 / 244 unchanged.

**The audit delta, enumerated rather than waved through.** `audit_events` **21,093 → 21,099 = +6**, every row attributed: **1** `branch.updated` (the change), **1** `request.denied` from the pre-check's deliberate `?status=retired` 422, and **4** from two runs of the verification probe — each run's two deliberate negative checks (a `422` on a bad filter and a `404` on selecting the retired branch) left exactly one recorded denial. Six of six explained, zero unexplained writes; the refusals this package introduced were recorded, not swallowed. `target_refs_audit_branch_id` 6 → 7 and the identical whole-row predicate 7 → 8: **+1**, the event itself. The browser check was then re-run to capture its output and the ledger re-read: **21,099 → 21,099, no row at or after the re-run** — a signed-in session across both pickers, the retired-session notice and the empty branch left the database exactly as it found it.

**Recorded honestly.** Two figures assumed earlier were wrong and were corrected against the database (the audit total, and the change's timestamp). Two of my own test assertions were wrong on first run — they expected the append-only ledger to be empty at module start — and were fixed **in the test**, not by relaxing the ledger. A CRLF-poisoned `.sh` mis-ran; it was rewritten with LF endings and re-run, and the malformed output is not quoted as evidence. Browser verification ran on the host (no Playwright on Windows). No CI ran: Windows pushes, the host has no key.

**What this entry does not do.** No deletion, no reference transfer, no bulk update, no migration, no DDL, no seed, no reset/restore/replacement, no `.env`, credential, SSH, firewall or network change, no other branch or business record written, no volume or destructive Docker operation, no force-push or history rewrite. **The branch was not reactivated** — the reactivation path is proven by tests, not performed live, because that is a second business-data change. **Nothing is ACCEPTED.** D-PICK-1 and **O-DPICK1-3 are CLOSED**; O-DPICK1-4 (the picker shows the name only, not the code) stays open, its danger removed rather than its cause; O-DPICK1-2, P10, D-8, O-MP33-6, O-DRW03-1, Q-3 and Q-5 are untouched.

**Record and publication.** Full evidence in `docs/deployment/AMSDP_D_PICK_1_Branch_Retirement_Deployment_and_Verification_Record_V1.0.md` (new; filename checked for collision — none), this §98, and Docs Index **Revision 144**, staged by explicit path (never `git add -A`) as **`0d6c3c824a472d1c4ddb5b1474eb82bf7361e12d`** (`0d6c3c8`, **3 files, +592 / −0**). This sentence was added by the follow-up commit that carries it (§93 precedent: a commit cannot cite its own SHA).


## §99 — 2026-12-06 — O-DPICK1-4 shipped, deployed and live-verified: every branch picker now renders `Name · CODE`

**Authority.** Work package **O-DPICK1-4**, the item §98 left explicitly open (*"its danger removed rather than its cause"*). Publication under `.clinerules` **§14**; deployment under the **§15** standing authority with runbook **Amendment A-2 §14** as procedure. **No §15.3 approval was needed or sought:** the change is frontend display only — no database content, no migration, no seed, no `.env` or credential, no destructive Docker or Git act, no live business record touched.

**The cause, and the fix.** `branches.name` is facility-entered with no uniqueness guarantee, so a picker showing only the name cannot answer *"which branch is this?"* — the question whose wrong answer puts a session in the wrong branch. One helper now computes the label (`frontend/lib/branch/context.js::branchLabel`): name first, code appended, never instead of the name; no code → the name alone (a catalogue without codes looks exactly as before); no name → code then id; `name === code` collapses; text is trimmed and never normalised (a Bangla name passes byte-for-byte); the separator is a middle dot so no translation key is needed. `branchOptions()` carries `code` and the precomputed `label`. Applied across twelve surfaces — the `AppShell` session picker (options, closed-control tooltip, single-branch label), the shared `BranchSelect`, the operating-branch pickers on scheduling / schedules / schedule-blocks / schedule-requests, the filters on queue-displays / queue-history / reports, both staff scope pickers and the doctor-assignment editor — and `staff.js`'s table-cell helper renamed `branchNameFor` so the short-name meaning cannot drift into the labelled one. **Display only:** the option's `value` is still the branch id, the label is never submitted, `PERMITTED_BRANCHES_PATH` and `switchPayload` are unchanged, and the server still decides the set and re-validates the switch (§3). No backend change was needed — `code` was already on `/api/v1/me/branches`.

**Tests at publication.** New `frontend/tests/branch-code-label.test.mjs`, **17 assertions** (the label, every fallback, its purity, and that no screen still renders a bare name); full frontend suite **935 passed / 0 failed / 2 skipped** of 937; `next build` succeeded. The same test module was then executed **inside the deployed container** — **17/17 pass** — which is the strongest available proof that the image carries the change.

**Deployment.** Host `~/amsdp` `1eeeed9` → **`e4c4796`**: `git fetch https://github.com/shomonrobie/amsdp hackathon-mvp` (`FETCH_HEAD` = `e4c4796…`) then `git merge --ff-only FETCH_HEAD` → reflog `merge …: Fast-forward`; the three owner-only untracked paths preserved and re-checked; no stash. Because the host still has no GitHub key, the fetch used an explicit **anonymous HTTPS** URL — no token, key or credential involved. `docker compose build frontend` → image `073d6f72…`, tagged `amsdp-frontend:odpick14` and `latest`; `docker compose up -d frontend`. **Only `frontend` was rebuilt and recreated** — no other build context changed, and `docker ps` shows the other nine services still on their §98/earlier uptimes. `db` untouched. No migration, no seed, no reset, no `down`, no volume operation, no `.env` change.

**Verified.** Host `HEAD` = `e4c4796` (the published SHA); `amsdp-frontend-1` `running (healthy)`, **RestartCount 0**; logs clean (`✓ Ready in 1670ms`, no error/traceback/ECONNREFUSED; one pre-existing Node `util._extend` deprecation notice); `/scheduling`, `/staff`, `/doctors`, `/reports`, `/queue`, `/dashboard` all **200**; `alembic_version` **`d1a4c7e92b38` unchanged**. Seven frontend files hashed **identical** in the tree and in the container. Eight counts identical (orgs 421, branches 268, staff 1,748, doctors 605, patients 2,994, appointments 2,388, queue 53, audit_events 21,099) and the **deploy window** (`>= 2026-12-06 14:00Z`, before the image build) shows **0** rows in `audit_events`, `appointments`, `queue_entries`, `branches`, `organizations` — audit delta zero, measured rather than asserted. Bundle scan for `\u00b7`/`\xB7`: **18 page chunks**, the shared chunks `static/chunks/152`, `352` and `server/chunks/378`, `536`, and ten server-rendered pages. Live Chromium run on the host: **39 checks, 0 failed** — session picker, scheduling, the *New staff* dialog's branch scope, doctors and reports all label every option exactly `Name · CODE`, values stay ids, no label repeats, and the staff **table** still shows the short name only. The decisive observation: the two branches **both named `Uttara Branch`** now read `Uttara Branch · BR_UPH-003` (the branch §98 retired) and `Uttara Branch · BR-UPH-003` (the one carrying the data) — one character apart, previously indistinguishable. D-PICK-1's guarantee survived: the retired branch is **absent** from the operational pickers (5 offered).

**Recorded honestly.** Two safeguards were thinner than the procedure asks, and both are in the record rather than glossed: **(1)** no *fresh* pre-deployment backup was taken — the verified archive `amsdp_amsdp_20261206-140703.sql.gz` (1,803,053 B, `gzip -t` OK, SHA-256 `f66f8ef8…`) is the §97 one, and §15.4 C says "create the backup … before the deployment"; it was low-risk because the diff is `frontend/`-only and the window is proven zero-write, and the next deployment must not repeat it. **(2)** no `pre-e4c4796` image tag was made before the rebuild, so the previous frontend image is not separately retained and rollback is a rebuild from `1eeeed9` (the retained `amsdp-frontend:pre-55dd0cd` also exists). Three of my own probe expectations were wrong and were corrected **against the app**: the staff branch controls live in the *New staff* dialog rather than in `main`, `/login` is not a route (sign-in is `/`), and SWC escapes the middle dot so the bundle scan had to search `\u00b7`/`\xB7`. The staff page's doctor-assignment editor was **not** opened live — its control is covered by tests, not by a browser observation here. Browser verification ran on the host (`/usr/bin/python3`; no Playwright on Windows, and the host has no `./.venv/bin/python`). No CI ran.

**Opened, not fixed.** The *New staff* branch scope is catalogue-driven, so it still **offers** the retired branch — now labelled distinctly instead of ambiguously. Whether an `inactive` branch should be assignable as a staff scope is a product question needing its own decision (`O-DPICK1-5` proposed, not authorised). The host's Git credential gap is unchanged.

**What this entry does not do.** No dismissal or reinterpretation of D-PICK-1; no new branch, staff, doctor or appointment written; no migration, DDL, seed, reset, restore, replacement, `.env`, credential, SSH, firewall or network change; no volume or destructive Docker operation; no force-push or history rewrite. **Nothing is ACCEPTED.** **O-DPICK1-4 is CLOSED**; O-DPICK1-2, P10, D-8, O-MP33-6, O-DRW03-1, Q-3 and Q-5 are untouched.

**Record and publication.** Full evidence in `docs/deployment/AMSDP_O_DPICK1_4_Deployment_and_Live_Verification_Record_V1.0.md` (new; filename checked for collision — none), this §99, and Docs Index **Revision 145**, staged by explicit path (never `git add -A`) as **`63c1fc553b34ae49c929b3df8677e71e14496f77`** (`63c1fc5`, **3 files, +434 / −0**), pushed to `origin/hackathon-mvp`. This sentence was added by the follow-up commit that carries it (§93 precedent: a commit cannot cite its own SHA).


<!-- §100 appended 2026-12-06. §1–§99 preserved unedited. -->

## §100 — 2026-12-06 — O-MP33-6 evidence consolidated for acceptance, and a correction: CI did run, and the published tree is red

**Task.** Package the evidence that grades **O-MP33-6** — the last open item between MP-33 and its acceptance decision — so the owner can sign it from one document, with its gaps named. Authority: the item itself (register §52, §56, §57.5) and `.clinerules` §11 (placement) / §14 (publication). **No code change, no test change, no schema change, no migration, no seed, no database act, no deployment.** This is a documentation package.

**Produced.** `docs/testing/AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md` (new, **31,535 B / 432 lines**, filename collision-checked): §2 the defect and the fix read off the source today; §3 the three test artefacts and what each proves, with the three-mutation negative control; §4 publication (`ad76da4`, `6b888c6`, in `4a16577..a569ce2`) and the warning that the original report's §1 table is stale because it predates the CI run; §5 every recorded execution, including CI run 82 (`a569ce2`: **1780 passed / 0 failed / 0 skipped**, `1744 + 36`, the 36 naming the 10 contract and 3 PostgreSQL tests by group), the `amsdp_test` windows (3 passed; 43 passed; 17 passed) and run 46872860928 on `00f2702`; §6 CI on the published tree; §7 eight enumerated gaps; §8 the signature asked for.

**The correction, and why it is here rather than edited into §98/§99.** Both of those sections end with *"No CI ran."* **CI did run on every push in that window.** Read from the public GitHub REST API on 2026-12-06 (~14:40Z), runs on `hackathon-mvp`: **183** `1eeeed9` **failure**, **184** `2f4150a` cancelled, **185** `96aba70` **failure**, **186** `e4c4796` **failure**, **187**–**189** cancelled, **190** `a457723` **failure** (watched to completion, on a documentation-only commit), **191** `2512bae` in progress when read. The plausible cause of the belief — Windows pushes, host has no GitHub key — is true but irrelevant: push *triggering* does not depend on the host. §98 and §99 keep their wording; this section is the correction (append-only, `.clinerules` §11).

**What the red actually is, measured.** Run 186: backend job failed at step 7 `Run backend tests (destructive class)` (step 8, seed class, passed; `Apply migrations` passed); frontend job failed at step 6 `Run frontend tests`. Annotations: **`pytest failures (73)`**, **`pytest reasons (40)`**, exit code 1. Failing modules named: `test_announcement_delivery_reference_contract`, `test_e2e`, `test_facility_doctor`, `test_overbooking_api`, `test_sequence3`, `test_sequence4`, `test_tracking_tokens`. **The 73 are pre-existing, not new:** §98 measured **1,412 passed / 73 failed** on `1eeeed9` against **1,397 passed / the same 73 failed** on a clean worktree of `76f3e95`. The last zero-failure backend job on record is run 82, so they appeared somewhere in `a569ce2..76f3e95` — and **no item tracks them**.

**One of the 73 reproduced here, with its cause.** `test_the_chain_has_exactly_one_head` → `assert {'d1a4c7e92b38'} == {'c9a2f4b8d1e7'}`, **1 failed / 16 passed**. The chain is linear and correct (`d1a4c7e92b38` ← `c9a2f4b8d1e7` ← `b8e4c1a7d930`); the test pins the head to `c9a2f4b8d1e7`, which DR-WORK-04's `d1a4c7e92b38` (`67b6aeb`) superseded. A stale pin, not a broken migration. **Not fixed here**: it is O-MP33-7's test, and correcting it inside this package would silently alter an accepted package's evidence.

**Executed today, in this tree, and only this.** (a) `pytest tests/test_purge_org_contract.py -q` with the ambient DSN: **refused before the first test** — `refusing a test session against 'amsdp': it is a reserved database`, `no tests ran in 0.03s`, **exit 4** — D-PICK-2's protection observed live rather than described. (b) the same selection with `AMSDP_TEST_MODE=destructive` and the target deliberately set to the unreachable `127.0.0.1:1/amsdp_probe_none`: **10 passed in 0.04s**, exit 0 — a run that cannot have touched a database because the target cannot exist. (c) `--collect-only` on `test_purge_org_assignments.py`: **3 tests collected**, exit 0 — collection, not passage. (d) `git merge-base --is-ancestor` for `ad76da4`, `6b888c6` and `a569ce2` against `HEAD`: **True** in all three cases. No suite run against a real database: §13.5 forbids it without an authorised destructive session, and none was sought.

**Does the red set reach O-MP33-6? No, and the check is stated.** The annotations name **seven** modules; a regex over the complete annotation text returns **0** occurrences of `purge_org` and **0** of `test_purge`. None of `test_purge_org_contract`, `test_purge_org_assignments`, `test_purge_org_safety` is among the failures, and the ten contract guards pass on this tree today. **Limitation:** the annotations are GitHub's summary; the authoritative per-test list is the job log, and the log needs repository auth (`API 403`, the same wall §62.4 hit). Evidence, not the log.

**Proposed, not authorised: `O-CI-1`.** *The published tree's backend suite has carried 73 failures since somewhere in `a569ce2..76f3e95`, and the frontend test step fails at `e4c4796`; no register item tracks either, and §98/§99 assert the opposite by saying no CI ran.* It needs its own work package with log access as its first task. The 72 that are not the stale migration pin carry only symptoms — `{"detail":"patient not found"}` from booking, check-in and token issuance; `assert 422 == 201` and `assert 422 == 404` in the overbooking module; `KeyError` chains where a refused booking left no id. **Whether any of them is a product regression is unknown, and is not guessed at here.**

**Open items after this section.**

| Id | State |
|---|---|
| **O-MP33-6** | IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** — evidence packaged, **signature requested** ([package §8](docs/testing/AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md)) |
| **O-CI-1** *(new, proposed)* | 73 backend failures + a failing frontend test step on the published tree; untracked until now |
| **O-MP33-7 pin** *(new, proposed)* | one-line correction to the migration-head assertion, as that package's act |
| MP-33 | **OPEN** — for the owner's acceptance decision once O-MP33-6 is signed |
| Unchanged | O-DRW03-1 (awaiting the owner's answer to its §8), O-DPICK1-5, O-DPICK1-2, Q-3, Q-5, PO-10, D-8, P10 |

**What this section does not do.** No code, test, migration, seed, schema or configuration change; no database act on any host; no deployment; no container, service, volume or network change; no `.env`, credential or SSH change; no force-push or history rewrite; **no edit to §98 or §99**; no dismissal of the red suite as unimportant. The unrelated uncommitted frontend work standing in the tree at the time (a public-website feature, ten paths) was **not read for evidence, not modified and not staged** (§9, §14.2).

**Record and publication.** This §100, Docs Index **Revision 147**, and the new package — staged by explicit path (never `git add -A`) as **`2512bae5941abba6eeaf8b670de2485eee88b008`** (**`2512bae`**, **3 files, +515 / −0**), pushed to `origin/hackathon-mvp` and verified there (`a457723..2512bae`; `git ls-remote` and `git rev-parse HEAD` agreed). This sentence naming the SHA arrives by the follow-up commit that carries it (§93 precedent: a commit cannot cite its own SHA). `docs/` `.md` count **269 → 270**; `docs/testing/` **9 → 10**; no file moved, renamed or deleted, so **no migration-manifest entry is due**.


## §101 — 2026-12-06 — The three O-MP33-6 PostgreSQL tests executed against `amsdp_test` on today's HEAD: 3 passed, G-1 closed

**Task.** Close evidence gap **G-1** of the O-MP33-6 acceptance package — *"the three PostgreSQL tests have not been
executed on today's HEAD"* — by running exactly those three tests against the dedicated test database `amsdp_test` on
the Ubuntu host, and only after its identity, isolation and safety were proved. Authority: the package's own §8 act 3
("optional and cheap: one authorised destructive session on `amsdp_test` to re-run the three purge tests"), `.clinerules`
§13.5 (a dedicated test database is the only lawful target for destructive database-backed tests) and §12 (evidence
discipline). **No code, test, migration, schema, seed, `.env`, credential or deployment change; no live `purge_org`.**

**Preflight, proved rather than assumed.** HEAD tested **`1c33c4f92770fabab72346d952d19c1668b34434`** on `hackathon-mvp`
(`git ls-remote` agreed). The Ubuntu host's repository sits at **`e4c4796`** and was **not** deployed by this task. Ten
containers `Up … (healthy)`; the single PostgreSQL server (data directory `/var/lib/postgresql/data`, started
**2026-12-03 09:01:21Z**) carries `amsdp` 25 MB, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test` and
**`amsdp_test` 16 MB**; **`amsdp_demo` still does not exist**. Extensions: `plpgsql` only — **no `dblink`, no
`postgres_fdw`** — so no database on that server can reach another's tables. Both `amsdp` and `amsdp_test` sit at
migration head `d1a4c7e92b38`.

**The safety gate — eight conditions, each marked from a read-only artefact.** (1) The target resolves to the intended
Ubuntu instance: `Test-NetConnection 192.168.68.108:5433` → `True`. (2) The database name is exactly `amsdp_test`:
`_tools/amsdp_test_db_env.ps1 -Verify` (never `-Migrate`) printed `connected database = amsdp_test; alembic revision =
d1a4c7e92b38`, exit 0. (3) It cannot resolve to `amsdp`: in the test process itself, `common.test_safety.resolve()`
reported `database = amsdp_test` with the target and confirm keys agreeing, `refuse_reserved_database("amsdp")` raised
`TargetRefused`, the same for `amsdp_demo`, and `amsdp_test` was allowed; the environment script refuses any name
outside `amsdp*_test` before it reads a credential. (4) The application stays on `amsdp`: `pg_stat_activity` shows every
connection as `datname = amsdp` from container addresses, **zero** to `amsdp_test`. (5) No fixture can redirect the
connection: `common/database.py` binds the engine once at import from `AMSDP_DATABASE_URL`, no dotenv loader exists in
`backend/`, `conftest.py` sets no variable, and the module under test has no `monkeypatch` — the only
`AMSDP_DATABASE_URL` mutation among the purge modules lives in `test_purge_org_safety.py`, which was not selected.
(6) The destructive operations are confined: the module inserts under `uuid4`-derived ids (`purge-org-<hex>` …) and its
deletes are keyed on those ids, behind the reserved-database list, the protected-tenant list and
`verify_session_identity`, which re-reads `current_database()` on the deleting connection. (7) `amsdp_test` is safe to
modify: it is a dedicated test database holding test residue only — 167 organisations with fixture ids (`omp33-org-*`,
`c1-foreign-*`, `conc_org_*`, `Audit Org A/B`, `Foreign`) plus a seeded `demo-org-001` that no service uses. (8) Nothing
can reach the application: separate database, no FDW, no container/volume/network change, no shell or HTTP call inside
the tests — and the application's rows and audit count are identical afterwards (§ below).

**Execution.** `python -m pytest tests/test_purge_org_assignments.py -v --tb=short -p no:cacheprovider`, from
`E:\amsdp\backend` on the Windows workstation, after dot-sourcing `_tools/amsdp_test_db_env.ps1`, on
`2026-12-06T15:09:23Z`. Runner Python 3.13.5 / pytest 9.2.0; `AMSDP_TEST_MODE=destructive`,
`AMSDP_TEST_TARGET=postgresql://amsdp@192.168.68.108:5433/amsdp_test`, `AMSDP_TEST_CONFIRM=amsdp_test`, `AMSDP_ENV=development`,
**no password in any key**. Target: **`amsdp_test`**. Result: **3 passed, 0 failed, 0 skipped, 0 errored —
`3 passed in 3.98s`, exit 0**, finished `15:09:30Z`; the run lock was released. Tests:
`test_purge_org_removes_the_doctor_assignment`, `test_the_purge_leaves_another_organizations_assignment_alone`,
`test_the_purge_keeps_the_reference_rows_the_audit_trail_needs`. **No other selection was run** — the whole suite needs
its own authorisation, and the three are isolable.

**Verification after the run.** `amsdp_test` revision `d1a4c7e92b38` and `amsdp` revision `d1a4c7e92b38` — unchanged, so
**no migration ran**. PostgreSQL start time unchanged (the server never restarted); all ten containers kept their
uptimes (`Up 3 days` / `Up 3 hours` / `about an hour`) and stayed `healthy`; all eight backend health endpoints and the
frontend returned `200` before and after; every connection afterwards was still `amsdp` and none lingered on
`amsdp_test`. **`amsdp` rows unchanged**: 421 organisations / 268 branches / 605 doctors / 1,748 staff users / 291
assignments / 0 grants / 2,994 patients / 2,388 appointments / 53 queue entries / **21,099 audit rows**, identical before
and after — no write reached the application database. `amsdp_test` returned to its own baseline (167 / 245 / 325 / 471
/ 50 / 0 / 445 / 112 / 13 / 6,327): the module's teardown removed everything it created. Side effects, stated exactly:
inserts and deletes inside `amsdp_test` on the tables the module names, and nothing else; `purge_org` is not
audit-writing, and `amsdp_test`'s audit count is unchanged at 6,327. `pg_stat_database` counters are cumulative since
the server started (`stats_reset` is `NULL`), so they are recorded as context and **not** as a measurement of this run.

**What this closes, and what it does not.** **G-1 is closed** for `1c33c4f`. **G-2/G-3 (CI on the published tree),
G-4 (uncommitted negative-control harness), G-5 (O-MP33-7's stale migration-head pin) and G-7 (the 72 unexplained
failures) are untouched**, and G-6 is eased rather than closed — VERIFIED no longer rests only on 2 December, but it
still does not mean a green tree. `O-CI-1` remains **proposed and unauthorised**, as do the O-MP33-7 pin correction
and every item in §100's table.

**Open items after this section.**

| Id | State |
|---|---|
| **O-MP33-6** | IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** — executed on `1c33c4f` against `amsdp_test` (3 passed); **signature still requested** from the Product Owner ([package §11](docs/testing/AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md)) |
| **G-1** | **CLOSED** — evidence package Addendum A-1 (§11) |
| **O-CI-1** *(proposed)* | 73 backend failures + a failing frontend test step on the published tree; untracked until §100 |
| **O-MP33-7 pin** *(proposed)* | one-line correction to the migration-head assertion, as that package's act |
| MP-33 | **OPEN** — for the owner's acceptance decision once O-MP33-6 is signed |
| Unchanged | O-DRW03-1 (awaiting the owner's answer to its §8), O-DPICK1-5, O-DPICK1-2, Q-3, Q-5, PO-10, D-8, P10 |

**What this section does not do.** No code, test, migration, seed, schema or configuration change; no database created,
dropped, reset, restored, migrated or deleted from beyond the three tests' own inserts and deletes inside `amsdp_test`;
no live `purge_org`; no deployment (the Ubuntu host stays at `e4c4796`); no container, service, volume or network act;
no `.env`, credential or SSH change; no force-push or history rewrite; no dismissal of the red suite. The unrelated
public-website work standing in the tree — **eleven paths: five modified files, six untracked** — was **preserved, not
read for evidence, not modified and not staged** (§9, §14.2).

**Record and publication.** This §101, the package's **§11 Addendum A-1** and Docs Index **Revision 148** were staged by
explicit path — never `git add -A` — and published together on `hackathon-mvp` as
**`ce408de24e8ec6ab12bd605f73c9ad7b2db245fb`** (**`ce408de`**, **3 files, +333 / −1**), pushed and verified against
`origin/hackathon-mvp` (`1c33c4f..ce408de`; `git rev-parse HEAD` and `git ls-remote` agreed). `docs/` `.md` count stays
**270** and `docs/testing/` stays **10**: no document was created, moved, renamed or deleted, so **no migration-manifest
entry is due**. Re-read on the host after publication, nothing had changed there: `hackathon-mvp` at **`e4c4796`** with
its three host-only working paths still uncommitted, `amsdp_test` still `d1a4c7e92b38`, `amsdp`'s audit trail still
**21,099** rows, and the backend health endpoint answering `200` — because this task deployed nothing. The sentence
naming that SHA arrives by the follow-up commit that carries it, because a commit cannot cite its own (§93 precedent,
as §100 did).



## §102 — 2026-12-07 — P0-1 executed: the CI red is diagnosed, four causes named, and the pipeline is still red

**Task and authority.** **P0-1** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2 (lines 43–55): *first
failing step per workflow, error signature, one root cause or several, recorded under `docs/testing/`; read-only; done
when the failure is attributable to a named cause with a log excerpt, or the report states plainly that the logs are
unavailable.* Executed **read-only** — no application, test, workflow, migration, seed, schema, `.env`, credential or
deployment change, no database opened, **no suite executed** (`.clinerules` §9), no service touched. Written to
`docs/testing/AMSDP_P0_1_CI_Failure_Diagnosis_V1.0.md` (452 lines, ~33 KB).

**Method, and what it could not reach.** The published run history was read straight from the public GitHub REST API —
**all 194 runs** (`actions/runs`, two pages; run numbers 1…194, none missing) — and 24 runs job-by-job
(`actions/runs/{id}/jobs`: 111–121, 123, 130, 140, 150, 160, 167, 170, 180, 183, 186, 190, 192, 194). The backend job
republishes its `pytest` failures as **public annotations** (`ci.yml:175`), so the backend evidence is first-hand; the
**frontend job publishes no annotation body and its log requires an authenticated account** — `gh` is not installed here
and no GitHub connection is active — so the frontend's literal error text is **unobtainable**, and the report says so
instead of inventing it. The unauthenticated allowance (60 requests/hour) capped the per-run sampling at 24.

**The census.** 194 runs: **29 success, 80 failure, 85 cancelled**. Runs **111–194 — 84 consecutive runs, none green.**
That is the "84 runs" of F-1: **39 genuine failures and 45 concurrency cancellations**, not 84 defects. Last green is run
**110** on **`7501366`** (2026-12-03 06:26), a docs-only commit — so the green belongs to the tree *before* `2b2b894`.

**Per job, the first failing step.** Both jobs pass every infrastructure step (checkout, setup, install,
`alembic upgrade head`, `npm ci`, `npm run build`). The red is **test-level**:

| Job | First failing step | Signature |
|---|---|---|
| `Backend — pytest on PostgreSQL 16` | **`Run backend tests (destructive class)`** (`ci.yml:134`) | 73 `FAILED` ids with `--tb=line` reasons, ~13 min into the job |
| `Frontend — build and unit tests` | **`Run frontend tests`** (`ci.yml:315`) | **exit 1 in 2–3 s**, no test name, no annotation |

**Four causes, and they are independent — fixing one leaves the pipeline red.**

| # | Cluster | Cause | Category | Grade |
|---|---|---|---|---|
| 1 | **F** — frontend, every completed run 111→194 | unclosed `test()` callbacks at `frontend/tests/doctor-scope-ui.test.mjs:94` and `:162` introduced by **`2b2b894`**; 18 of the file's 24 tests become children of a finished parent, Node 22 cancels them (2–3 s exit). Bracketed to that commit: the only other commit between the last green run and the first red one, `f9d5394`, is docs-only | test code | onset **CONFIRMED** · mechanism **INFERRED** (log text unobtainable) |
| 2 | **B2·A** — backend 167–194, **72 of the 73** | booking refused: `appointment/main.py:1099–1101` scopes the patient lookup by `auth.organization_id` and returns **`422 patient not found`**; the 72 divide as 44 direct `patient not found`, 17 `assert 422 == 201`, 1 `assert 422 == 404`, 9 `KeyError` (`'appointment_id'` / `'queue_entry_id'` / `'room_name'` / `'id'`) and 1 `assert 0 == 1` — a classification with no line left over | application code or its inputs | site **CONFIRMED** · trigger **UNKNOWN** |
| 3 | **B2·B** — backend 167–194, 1 | `test_the_chain_has_exactly_one_head` pins the head to its own migration `c9a2f4b8d1e7`; the chain's single head is `d1a4c7e92b38` — **unsatisfiable by construction** | test code | **CONFIRMED** (F-4 family, P0-2) |
| 4 | **C** — 45 of the 84 red runs | `concurrency.cancel-in-progress: true` (`ci.yml:23–25`) lets the register/docs push cancel the code run; **runs 131–166 were all cancelled**, so the B2 onset is unobservable | CI configuration | **CONFIRMED** |

A fifth, historical cause — **B1**: `test_dashboard.py::…test_waiting_and_in_queue_are_different_populations`
(`a completed entry has left the queue`) — was the **only** backend failure in runs 121–130, bracketed to the single code
commit `28af6ad`; it is **absent from the 73** and is recorded as **superseded**, never observed passing again.

**Why cause 2 is not isolated.** Last completed B1 verdict: run **130** (`dc34ddf`, 2026-12-03 13:12, 1 failure). First
completed B2 verdict: run **167** (`a6a863c`, 2026-12-05 08:17, already the full 73). The 36 runs between them were all
cancelled, so **no completed run exists inside the window**. Six code commits touch the affected modules
(`4248d5e`, `5a91f37`, `67b6aeb`, `b85f730`, `28fa90d`, `1deebd3`) — `git log --oneline dc34ddf..a6a863c --
backend/appointment backend/patient backend/scheduling backend/queuing` returns exactly these six of the window's 41
commits — and `1deebd3` is the only one that also touches the failing test modules; so it is as plausible a source as the
five application commits. The report **does not pick one**; isolation is **P0-3**, which is **gated by D-2**. The lookup
line itself is unchanged since `1448612`, which is why the defect is in what feeds it, not in the line.

**Grading, by `.clinerules` §7, term by term.** The report is **IMPLEMENTED** — it exists at the stated path and is
reachable. It is **not TESTED**: no test, suite, job or service was executed or re-triggered. Its individual findings are
graded inside it as **CONFIRMED** (read directly from the pipeline, the tree or `git`), **INFERRED** (frontend mechanism)
or **UNKNOWN** (cause 2's trigger). The **73-failure count is corroborated by two independent artefacts** — the CI
annotation set on run 194 and audit finding F-2 — and every number in it was re-derived into a file and re-read before
being written, because several intermediate command outputs in this session were discarded by the shell integration. It
is **NOT ACCEPTED**: no Product Owner has signed it, and nothing here assigns that grade.

**A material governance finding, raised not acted on.** The two documents this diagnosis depends on —
**`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`** (which *defines* P0-1) and
**`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`** (which records F-1…F-4) — exist **only in the Windows
working tree**. `git log --all` has no commit for either, and neither is present in `origin/hackathon-mvp` (`git cat-file`
→ *"exists on disk, but not in 'origin/hackathon-mvp'"*). The programme is therefore being executed against an
**unpublished plan**. They were **preserved and not staged** — they are not this task's work to publish — and the
question is put as **O-P0102-1** below.

**Document counts, measured not assumed.** `docs/` `.md` files (filesystem): **272 → 273**; `docs/testing/`: **10 → 11**;
Git-tracked `.md` under `docs/`: **268**, because **four** stand untracked — this new report (published by this commit,
leaving three) plus the plan, the audit and `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md` (the last
belonging to the owner's public-website work, preserved and unstaged). The `270` recorded in §101 reconciles as *270 at
that time, plus the plan and the audit later created untracked, plus this report*. **No migration-manifest entry is due:**
nothing was moved, renamed or deleted; one file was created.

| Id | State |
|---|---|
| **P0-1** | **diagnosis COMPLETE · IMPLEMENTED · NOT ACCEPTED** — `docs/testing/AMSDP_P0_1_CI_Failure_Diagnosis_V1.0.md` |
| F-1 | **OPEN** — its diagnosis half is answered; it closes only on a green run |
| F-2 | **CONFIRMED and reused** — 73 failures, agreed by the annotations and the audit |
| F-3 / **P0-5** | **OPEN** — the Node 22 / Node 24 differential is the mask over cause 1 |
| F-4 / **P0-2** | **OPEN** — cause 3 belongs to this family (with O-MP33-7's stale pin, G-5) |
| **P0-3** | **proposed only — GATED BY D-2**; isolation requires executing the suite |
| `O-CI-1` | **left proposed, unrevived**; no CI-configuration decision is taken here |
| **O-P0102-1** *(new, needs a decision)* | publish `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` and `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` to `hackathon-mvp`, or confirm they are intentionally local |
| **O-P0102-2** *(new, needs a decision)* | whether `cancel-in-progress: true` (`ci.yml:23–25`, cause 4) should be removed or scoped so a code push is never cancelled by the register push that follows it |
| **O-P0102-3** *(new, needs a decision)* | give the frontend job an annotation step like the backend's (`ci.yml:175`), so a frontend failure is diagnosable without an authenticated account |
| MP-33 | **OPEN**, unchanged — this task did not touch it |

**What this section does not do.** No code, test, workflow, migration, seed, schema or configuration change; no database
opened, created, dropped, reset, restored, migrated or deleted from; **no test or suite executed**, no service started or
restarted, nothing deployed (the Ubuntu host is untouched by this task); no `.env`, credential or SSH change; no
force-push or history rewrite; **no dismissal of the red suite and no claim that CI is fixed, green or closer to green**.
The owner's unrelated working-tree material — eleven public-website paths, plus the untracked plan, audit and
public-website report — was **preserved, not modified, not staged**.

**Record and publication.** This §102, the diagnosis report and Docs Index **Revision 149** were staged by explicit path —
never `git add -A` — and published together on `hackathon-mvp`. `docs/` gains one document; `docs/testing/` goes from 10
to 11. The commit's own SHA cannot be cited inside it, so it is named here by the follow-up commit that carries it:
**`42ec51a`** (`42ec51a274f4c00b4bca74c917dc5115e7cafc3b`), the three files staged together as **628 insertions, 0
deletions** (`git diff --cached --stat`), pushed `4ff453b..42ec51a` to `origin/hackathon-mvp` and confirmed by
`git ls-remote` and `git rev-list --left-right --count origin/hackathon-mvp...HEAD` = `0 0` (§93 precedent, as §100 and
§101 did).


## §103 — 2026-12-07 — P0-2 executed (retargeted): the unsatisfiable head pin is corrected and the module is green

**Task and authority.** **P0-2** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2, **retargeted under
explicit Product Owner instruction (Option A)** after the order's own §3 stop-and-report clause fired. Written to
`docs/testing/AMSDP_P0_2_Migration_Head_Test_Correction_V1.0.md` (355 lines, 24,242 B).

**The premise did not survive the tree — three findings, all read-only, before any edit.**

1. `backend/alembic/tests/test_migrations.py` **does not exist and never has**: there is no `backend/alembic/tests/`
   directory, `git ls-files backend/alembic` gives `README`, `env.py`, `script.py.mako` + 23 version modules,
   `git log --all -- <path>` is empty and `git ls-files '*test_migrations*'` is empty.
2. **No tracked Python contains `len(revs)`** (`git grep -n 'len(revs)' -- '*.py'` empty); the string lives only in the
   two untracked owner documents that describe the finding.
3. The chain has **exactly one head, `d1a4c7e92b38`** — 23 revisions, no duplicate ids, no dangling parent — agreed by
   two independent, database-free computations (an AST parse of every module; Alembic's own
   `ScriptDirectory.from_config(...).get_heads()`). `b8e4c1a7d930`, which the audit quotes as a head, is **two revisions
   behind** `c9a2f4b8d1e7` and therefore an ancestor of the head, not a second head. **No merge revision was needed and
   none was made**; had the premise been implemented literally it would have produced a *third* unsatisfiable assertion
   pinning the chain to two heads it has never had.

**The real defect, in a different file, with different semantics.**
`backend/tests/test_announcement_delivery_reference_contract.py:140` asserted
`heads == {MIGRATION_PATH.stem.split("_")[0]}` — *this file's own migration is the head*. True when written
(`fbf0ff5`, 2026-12-01, when `c9a2f4b8d1e7` **was** the head); permanently false since **`67b6aeb`** (DR-WORK-04,
2026-12-04) chained `d1a4c7e92b38` on top of it. A **stale pin** — P0-1's signature B — not a broken chain, and not a
`len(revs)` count. `67b6aeb` is **not** an ancestor of `f9d5394` (run 111) or of `7501366` (run 110), so the pin did
**not** start the 84-run streak; §102's four-independent-causes conclusion stands unchanged.

**The change — one file, 26 insertions / 3 deletions, 245 → 268 lines.** A module-level
`EXPECTED_HEADS = {"d1a4c7e92b38"}` — the repository's **current head set**, not the file's own revision — compared with
strict equality; a failure message that tells the next person to move the constant in the commit that moves the head;
and a second assertion, `parents <= revisions`, so a **hole in the middle** of the chain — invisible to any head-set
comparison — fails as well. No migration file, application code, workflow, `.env`, seed, schema, credential or
deployment change.

**Verification — every run executed on this workstation, no database contacted.** `python -m py_compile` exit **0**. The
module under pytest → **17 passed, exit 0** (previously `1 failed, 16 passed`), run with `AMSDP_DATABASE_URL` pointing at
an **unreserved** name on `127.0.0.1:5433`, a port **where nothing listens on Windows** — so a passing run is itself the
proof that the module needs no database; the default DSN resolves to reserved `amsdp` and is refused before the first
test (§13.5 / D-PICK-2), which is why the target was chosen. A direct function call **bypassing pytest** → PASSED, with
`observed heads = ['d1a4c7e92b38']`, 23 modules parsed, no dangling parent. **Negative control 1** — the declared control,
the pin widened to three heads → `1 failed, 16 passed`, exit 1, failing on that assertion and naming both sets.
**Negative control 2** — the root revision loaded with `down_revision='ghost0000000'` **in memory only**, no file touched
→ `AssertionError: down_revision names a revision with no file: ['ghost0000000']`, with the head set unchanged, which is
exactly why the second assertion had to exist. **Restoration proved byte-for-byte:** SHA-256
`BFB94157CBF913A7E170D783DA97B48DDD3913C546A360446374F00BFC2298B9` before the control and after the restore, backup hash
equal, `git diff --numstat` again `26 3`, the control's marker **0** occurrences, and the re-run **17 passed, exit 0**.
`git status --porcelain -- backend/alembic` is **empty**: no migration file was created, edited or deleted.


**Grading, by `.clinerules` §7.** **IMPLEMENTED** and **TESTED** — the correction is reachable, the module was executed,
and two declared negative controls show the assertions are live. **VERIFIED only in part**: pytest, a direct call and
Alembic's own `get_heads()` agree with each other, but **no CI run has seen this commit**, which is the independent
artefact that matters here — recorded as **O-P02-1**, not glossed over. **NOT ACCEPTED.** The *defect* F-4 names is
answered; **F-4's description is wrong on all three counts** — wrong file path, wrong `len(revs)` semantics, "two heads"
— and it is **not rewritten**, because the audit and the plan are owner-controlled and untracked (**O-P02-2**, with
**O-P0102-1**). **F-1 stays OPEN**: 72 other backend failures and the frontend cause stand between this module and a
green pipeline, and nothing here claims otherwise.

| Id | State |
|---|---|
| **P0-2** | **executed (retargeted) · IMPLEMENTED · TESTED · NOT CI-VERIFIED · NOT ACCEPTED** |
| **F-4** | defect **corrected**; the finding's description **still wrong** — O-P02-2 |
| **F-1** | **OPEN** — closes only on a green run |
| **P0-3** | unchanged — **gated by D-2** |
| **P0-5 / F-3** | **OPEN**, unchanged |
| **O-P02-1** *(new, needs a decision)* | CI confirmation of the corrected test on the published commit |
| **O-P02-2** *(new, needs a decision)* | correct F-4 and P0-2 in the untracked audit and plan (owner-controlled) |
| **O-P02-3** *(new, noted, not proposed)* | the next head-moving migration must move `EXPECTED_HEADS` in the same commit — friction accepted on purpose |
| **O-P0102-1 / -2 / -3** | **still open**, unchanged |
| `O-CI-1` | **left proposed, unrevived**; no CI-configuration decision is taken here |
| MP-33 | **OPEN**, unchanged |

**What this section does not do.** No migration, application, workflow, `.env`, credential, seed, schema or deployment
change; no database opened, created, migrated, reset, seeded or dropped; no service started or restarted; **no CI run
triggered**; no force-push and no history rewrite; **no claim that CI is green, fixed, or closer to green** — it is one
failure lighter, and that one failure has not yet been observed by the pipeline. No test was added, removed, renamed or
skipped (17 collected before and after). The owner's material — five modified frontend files, nine untracked paths, the
untracked plan, audit and public-website report — was **preserved, unmodified and unstaged**.

**Record and publication.** This §103, the test correction and Docs Index **Revision 150** were staged by explicit path —
never `git add -A` — reviewed with `git diff --cached`, and published together on `hackathon-mvp`. `docs/` `.md`
**273 → 274**; `docs/testing/` **11 → 12**; Git-tracked `docs/` `.md` **270 → 271**, leaving the three untracked owner
documents. The content commit is **`a86d882`** (`a86d882dad4c8913bd5235e9be4461d3cab94269`): **four files, 534
insertions, 3 deletions** (`git diff --cached --numstat` — 26/3 test, 66/0 index, 87/0 register, 355/0 report), pushed
`89c60e0..a86d882` to `origin/hackathon-mvp` and confirmed by `git ls-remote origin hackathon-mvp`
(`a86d882dad4c8913bd5235e9be4461d3cab94269`) and `git rev-list --left-right --count origin/hackathon-mvp...HEAD` = `0 0`
(§14.1 steps 8–9). A commit cannot cite its own SHA, so this sentence arrives by the follow-up commit that carries it
(§93 precedent, as §100–§102 did).


## §104 — 2026-12-07 — P3-2 / A-6: the queue terminal speaks a *published* voice pack, and the tracking page gains a real language control

**Task and authority.** **P3-2 / A-6** — the two frontend wiring defects the W3 record left standing: a published pack
that could be uploaded, approved, published and configured and was still **never spoken**, because no terminal-side
consumer of a *published* pack existed (`QUE-006_W3_VOICE_CONFIGURATION_IMPLEMENTATION_AND_VERIFICATION_REPORT`);
and the account-free `/track/[token]` page, which read `sessionStorage` directly and offered a patient no way to
change language. Both are wiring defects, not new product behaviour, so neither needed a product decision — the
permission consequence did, and it is raised (**O-P3A6-1**), not taken. Written to
`docs/implementation/AMSDP_P3_2_A6_Published_Voice_Pack_and_Track_Language_Implementation_Report_V1.0.md`
(258 lines, 21,946 B). `.clinerules` §2, §3, §7, §9, §11/§12 and §14 apply; **nothing here is ACCEPTED**, and no
grade above TESTED is claimed.

**The contract was read from the backend, not assumed.** `GET /api/v1/orgs/{org_id}/announcement-config` is gated on
**`org.read`** (`backend/organization/announcement_config.py:360–370`) and returns the server's own **`resolved`**
selection (`:331–357`) — that field, not a client re-derivation, is what the terminal obeys. `GET
/api/v1/voice-packs/{id}/manifest` and `/assets/{path}` are gated on **`queue.view`**, carry no `basePath` (organisation
packs are not static files) and answer a non-disclosing **404** to a caller who may not stream them. `next.config.js`
already rewrites both prefixes, so no proxy change was needed. The existing seams were reused verbatim:
`resolveAnnouncementConfig` (precedence organisation → platform → built-in → none),
`createPrerecordedPlayer({ packProvider, audioFactory })` and its `state.packId`.

**What was built — one new module, four files edited, two test modules.**

| File | Change |
|---|---|
| `frontend/lib/announcements/published-pack.js` | **new** — 343 lines, 15,101 B: `PACK_REASON` (eight named outcomes), `MAX_PACK_CLIPS = 60`, route builders with id validation, `packFromManifest`, `packClipPaths` (the player's own `joinBasePath` + the audition validator, so cache key and lookup cannot drift), `fetchPackClips` (one fetch per clip, `blob:` object URLs keyed by `src`, refuses empty/oversized packs **before** downloading, releases a half-loaded pack), `createAssetAudioFactory` (pack `src` → object URL, built-in path passed through, getter form read live), `loadPublishedPack` (the whole ladder; **every** refusal returns the built-in descriptor with a reason) |
| `frontend/components/queue/QueueAnnouncements.js` | **+98 / −14** → 327 lines: asks for the published pack only when `can('org.read', user)` and `user.organization_id` are both present (the client mirror of the route, so a refused role issues no request), feeds the **existing** pack provider through a closure (`() => assetUrls`), releases object URLs on unmount and on a late response, shows the pack in force in `data-testid="announce-pack"` with the new `announcePackInForce` text |
| `frontend/pages/track/[token].js` | **+37 / −7** → 197 lines: `readLocale()` delegates to the shared `getLocale()`, `toggleLanguage()` to the shared `setLocale()` (so the choice persists exactly like every other page — no new key, no cookie, no server call); `className="dqds-lang"` + `data-testid="pqt-lang"` on the error, loading and loaded states, beside the title in `.pqt-head` when loaded |
| `frontend/lib/i18n.js` | **+4**: `announcePackInForce`, `pqtLangSwitch`, `pqtLangSwitchLabel`, bn + en |
| `frontend/styles/global.css` | **+4**: `.pqt-head` only — the `.dqds-lang` print-hide already existed (`styles/global.css:135–140`, `@media print { … .dqds-lang { display:none !important; } }`) and was **reused, not re-added** |
| `frontend/tests/queue-announcement-published-pack.test.mjs` | **new** — 477 lines, 21,924 B, 22 tests: routes and id validation, `packFromManifest`, `packClipPaths`, `fetchPackClips`, `createAssetAudioFactory`, and all eight `PACK_REASON` outcomes of `loadPublishedPack`; no React, no network, no audio |
| `frontend/tests/queue-announcement-voice-packs.test.mjs` | **+6 / −1**: the W3 seam test now pins the panel's **real** call shape — `loadPublishedPack({` and `resolveAnnouncementConfig({ builtin: { [language]: builtin } })` — instead of the old shape |

**Executed evidence — every figure below was observed on this workstation on 2026-12-07, from `frontend/`.**

| Command | Observed |
|---|---|
| `node --test tests/queue-announcement-published-pack.test.mjs` | `tests 22 · pass 22 · fail 0 · cancelled 0 · skipped 0 · todo 0`, **exit 0**, 119 ms |
| the seven announcement/i18n modules together (`published-pack`, `voice-packs`, `w2-integration`, `queue-announcements-boundary`, `i18n-coverage`, `prerecorded`, `controller`) | `tests 95 · pass 94 · fail 0 · cancelled 0 · skipped 1 · todo 0`, **exit 0**, 211 ms — the skip is the pre-existing `next/dist/build/swc unavailable in this install` JSX-compile check |
| `npm test` (whole tree) | `tests 963 · pass 961 · fail 0 · cancelled 0 · skipped 2 · todo 0`, **exit 0**, 2 051 ms |
| `npx next build` | **exit 0**; `/queue` **21.5 kB** (178 kB first load), `/track/[token]` **1.67 kB** (120 kB first load) |

No pre-existing test changed verdict; none was deleted, skipped, renamed or loosened. `git diff --numstat` on the five
edited tracked files returns exactly `98 14 / 4 0 / 37 7 / 4 0 / 6 1`, which is the change described above and nothing
else.

**A finding raised and not taken — O-P3A6-1.** `org.read` is held only by `super_admin` and `org_admin`
(`backend/common/permissions.py`; mirrored in `frontend/lib/auth.js`), while the pack **audio** route needs only
`queue.view`. The two roles that operate the queue desk — `branch_admin`, `receptionist` — therefore hear the
**built-in** catalogue, correctly and silently (`NO_CONFIG_PERMISSION`, no request issued), until the Product Owner
chooses between widening the read, adding a narrow `queue.view`-gated "which pack is in force" route, or accepting
the behaviour. **No permission matrix, route guard or role constant was changed.**

**Grading, by `.clinerules` §7.** **IMPLEMENTED** and **TESTED** — the module is imported by the panel and by the page,
the suites were executed and the production build compiled. **VERIFIED: no** — no browser run, no authenticated
session, no published pack on the host, no audio heard, no device; nothing here rests on a second independent artefact
(**O-P3A6-2**). **NOT ACCEPTED.** Supporting open items: **O-P3A6-3** (eager prefetch, `MAX_PACK_CLIPS` = 60),
**O-P3A6-4** (the operator sees an internal pack id), **O-P3A6-5** (deployment after publication, §15).

**What this section does not do.** No backend change, no migration, no seed, no schema or configuration change; **no
database opened, read, written or migrated**; no audit write; no deployment or service restart (the Ubuntu host is
untouched); no `.env`, credential or SSH change; no new dependency (`package.json` untouched); no change to the
player, the W2 claim/outcome path, the announcement wording or any audio asset; no force-push and no history rewrite.
The owner's unrelated working-tree material — the modified shared shell / `_app` / `index` / `Alert` / `auth` files and
every `frontend/components/public/`, `frontend/lib/public/`, `frontend/pages/public/` path — was **preserved,
unmodified and unstaged**.

**Record and publication.** This §104, the report and Docs Index **Revision 151** were staged **by explicit path** —
never `git add -A` — reviewed with `git diff --cached`, and published in **import-closed layers** (§14.2): layer 1 the
frontend code, tests and styles (a partial commit of that layer would not import), layer 2 the documentation. The SHAs
and the remote verification arrive in the follow-up commit that carries them, because a commit cannot cite its own SHA
(§93 precedent, as §100–§103 did). `docs/` `.md` **274 → 275**; `implementation/` **124 → 125**; Git-tracked `docs/`
`.md` **271 → 272**, leaving the three untracked owner documents.

**Publication evidence.** Layer 1 — `d670457` (`feat(queue): speak the published voice pack…`) — carries the seven
`frontend/` paths and nothing else (`98/14`, `343/0`, `4/0`, `37/7`, `4/0`, `477/0`, `6/1`; 7 files, +969/−22).
Layer 2 — `c35c53f` (`docs(queue): P3-2 / A-6 implementation report…`) — carries this §104, the report and Docs Index
Revision 151 (3 files, +394/−0). Both were staged by explicit path and reviewed with `git diff --cached`; the owner's
`AppShell.js`, `_app.js`, `index.js`, `ui/Alert.js` and `lib/auth.js` modifications and every untracked public-website
path were left out. Fast-forwarded to `origin/hackathon-mvp` (`4be1f27..c35c53f`, push exit 0) and the remote verified
with `git ls-remote origin hackathon-mvp` → `c35c53f6751d285634acbd3b50138eb89d1d7cfc`. This paragraph, and the SHA
sentence in Revision 151, arrive by the follow-up commit that carries them.



## §105 — 2026-12-07 — O-P3A6-1 answered with Option B: the queue terminal reads the pack it speaks with `queue.view`, and the fallback stops calling a live tenant missing

**Task and authority.** **O-P3A6-1** — the finding §104 raised and deliberately did not take: `org.read` is held
only by `super_admin` and `org_admin`, while the pack **audio** routes need only `queue.view`, so the two roles that
operate the queue desk (`branch_admin`, `receptionist`) heard the built-in catalogue and were told, by the
descriptor, that they had **`no_organization`** — a falsehood, because the session had one. The Product Owner chose
**Option B**, a narrow `queue.view`-gated read, over widening `org.read` (Option A) or accepting the silence
(Option C). Written to
`docs/implementation/AMSDP_P3A6_1_Queue_Pack_Read_and_Fallback_Diagnostics_Implementation_Report_V1.0.md`
(200 lines). `.clinerules` §1, §3, §6, §7, §9, §11/§12 and §14 apply; **nothing here is ACCEPTED**, and no grade
above **PUBLISHED** is claimed.

**What was built, in one line each.** *Backend*: an additive `+94` lines in
`backend/organization/announcement_config.py` — `PACK_SELECTION_CAPABILITY = "queue.view"`,
`PACK_SELECTION_FIELDS = ("language", "voice_packs", "sources", "warnings")`, `resolved_pack_selection(...)` and
`GET /api/v1/orgs/{org_id}/announcement-pack`, which reuses `_scoped_org` (foreign tenant ⇒ non-disclosing **404**),
`_org_or_404`, `_visible_pack_rows` and `voice_pack_policy.resolve_config` rather than re-deriving precedence.
*Frontend*: `announcementConfigPath` → `announcementPackPath`, the client-side precedence re-derivation deleted (the
server's answer is the answer), a new **`no_request`** reason plus a `status` on every descriptor, the
`can('org.read', user)` pre-gate **removed** from `QueueAnnouncements.js` (and its now-unused import), a truthful
default reason (`organizationId ? 'no_request' : 'no_organization'`), and `data-pack-reason` / `data-pack-source` on
the existing `announce-pack` element so the outcome is inspectable without becoming patient-facing text.

**The projection is the security half, and it is server-side.** `available_packs`, `updated_by`, `updated_at`,
`organization`, `organization_id`, `platform` and the whole `resolved` view are **not** returned for a client to
discard — the narrowing happens in `resolved_pack_selection` (`.clinerules` §3: the interface is never the
boundary). `GET .../announcement-config`, the `PUT` and the rollback route keep `org.read` / `org.manage`
unchanged; **`backend/common/permissions.py`, `frontend/lib/auth.js`, every migration, seed and deployment file are
absent from the commit.**

**Fallback contract now stated as fact.** `no_organization` only when the session genuinely carries no organisation;
`no_request` when an organisation exists but no read was made; `no_config_permission` for **401/403**;
`config_unreadable` for network failure, **5xx**, **404** or a malformed body; the P3-2/A-6 pack and asset reasons
(`no_published_pack`, `manifest_unreadable`, `assets_unavailable`, `pack_too_large`) keep their meanings. The
built-in catalogue remains the fallback of last resort for every outcome.

**Executed evidence, from this workstation.** `pytest organization/tests/test_voice_pack_policy.py
organization/tests/test_announcement_pack_read.py -q` → **68 passed** (0.93 s; re-run on 2026-12-07 to confirm the
published tree, the new module alone being **18 passed**). `python
scripts/que-006-w3-voice-config/check_voice_config.py` → **50 passed**. `node --test` over the four announcement
suites → **50 tests, 49 pass, 0 fail, 1 skipped** (the pre-existing `next/dist/build/swc` JSX-compile skip),
181 ms. `npm test` → **977 / 975 pass / 0 fail / 2 skipped**; `npm run build` → **exit 0**, `Compiled successfully`.
The route was confirmed **mounted** through the application's OpenAPI paths. **Unexecuted, and reported as
unexecuted**: `organization/tests/test_voice_packs_api.py` and any PostgreSQL-backed narrow-route coverage — both
create-and-purge, and there is still no approved dedicated test database (`.clinerules` §13.5).

**Grading, by `.clinerules` §7.** **IMPLEMENTED** (route mounted and imported by the panel), **TESTED** (counts
above), **PUBLISHED** (`ea63274`). **DEPLOYED: no** — the Ubuntu host was not touched by the implementation (host
state at reconciliation: HEAD `e4c4796`, **an ancestor** of `ea63274`). **VERIFIED: no** — no browser run, no
authenticated session, no audio heard. **NOT ACCEPTED**; acceptance is the Product Owner's alone.

**What this section does not do.** No permission-matrix or role change, no second tenant column, no migration, seed,
reset or DDL, **no database write of any kind**, no audit rewrite, no `.env`, credential or SSH change, no deployment
or service restart, no new dependency. The owner's uncommitted material — `frontend/components/AppShell.js`,
`components/ui/Alert.js`, `lib/auth.js`, `pages/_app.js`, `pages/index.js` and every untracked public-website path
(`components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`, `styles/public.css`,
`tests/public-site.test.mjs`, and the three owner documents in `docs/`) — was **preserved, unmodified and
unstaged**.

**Record and publication.** This §105, the new report and Docs Index **Revision 152** were staged **by explicit
path** — never `git add -A` — reviewed with `git diff --cached`, and published as their own documentation commit.
The commit SHA and the remote verification are recorded in **§106**, which cannot cite a commit that does not yet
exist (§93, §100–§104 precedent). Counts measured before this record: `docs/` `.md` **275** on disk, **271**
Git-tracked, `implementation/` **125**; after it: **276 / 272 / 126**, leaving the three untracked owner documents.

**Open items.** **O-P3A6-6** — runtime and browser verification on the deployed host (**§106**). **O-P3A6-7** —
PostgreSQL-backed coverage of the narrow route (real rows, unreleased platform pack excluded, foreign tenant's pack
absent), blocked on an approved test database. **O-P3A6-8** — a platform pack withdrawn via
`POST /{pack_id}/availability` can still strand a tenant configured to it (resolves to the built-in catalogue with a
warning); pre-existing, untouched. **O-P3A6-9** — this record was written after the code was published, because the
implementation commit could not carry its own SHA.

## §106 — 2026-12-07 — O-P3A6-1 published, deployed in the mandated order and verified on the host and in a browser: the receptionist's terminal now reads the pack it speaks

**Authority.** `.clinerules` **§15** — the standing Ubuntu development deployment authority (routine application
deployment, verification and rollback), plus **§14** for the documentation commit and **§7** for the grading. §15.3
was respected in full: **no migration, seed, reset, restore, truncation or data change; no `.env`, credential or SSH
change; no `down -v`, volume or network operation; no force-push and no history rewrite.** Nothing here is
**ACCEPTED**.

**Publication reconciled first.** Local `hackathon-mvp` `HEAD` = `origin/hackathon-mvp` =
**`ea632741c852d846d74c0daab70e09ee97e89d22`**, whose six files are exactly the work package (`announcement_config.py`
+94, the new 408-line test module, `published-pack.js`, `QueueAnnouncements.js` +66/−14, and the two frontend test
modules). Nothing had superseded or reverted it. The owner's uncommitted material was untouched at every step:
**five modified** (`frontend/components/AppShell.js`, `components/ui/Alert.js`, `lib/auth.js`, `pages/_app.js`,
`pages/index.js`) and **nine untracked** entries (`components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`,
`styles/public.css`, `tests/public-site.test.mjs`, and the three owner documents in `docs/`).

**Documentation layer, published as its own commit.** The new implementation report
(`docs/implementation/AMSDP_P3A6_1_Queue_Pack_Read_and_Fallback_Diagnostics_Implementation_Report_V1.0.md`), this
register's **§105** and Docs Index **Revision 152** were staged **by explicit path** — never `git add -A` — reviewed
with `git diff --cached` (`3 files changed, 330 insertions(+), 0 deletions`), and pushed as
**`a155000cc65fc6c577b0eb406375130e3e8f748d`** (`docs(queue): O-P3A6-1 implementation report, register 105 and Docs
Index Revision 152`); `git ls-remote` confirms the remote holds it. Counts after it: `docs/` `.md` **276** on disk,
**272** Git-tracked, `implementation/` **126**.

**Host reconciliation — fast-forward only.** The host's `origin` is SSH and the host holds **no GitHub key**
(`Permission denied (publickey)`), which is **O-F1-2**; the established route was therefore used: an **anonymous
HTTPS** `git fetch https://github.com/shomonrobie/amsdp hackathon-mvp` with **`FETCH_HEAD` asserted equal to
`a155000…` before any merge**, then **`git merge --ff-only`** → `Updating e4c4796..a155000`, **Fast-forward**, 20
files. `e4c4796` was verified to be an ancestor of the target before the fetch, so this was a true fast-forward and
not a reconciliation dressed as one. The host's three owner-only untracked paths
(`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`) were re-inspected
before and after and preserved byte-for-byte; no stash existed and none was created.

**Backup gate — passed, and the deployment began only after it did.** `_tools/pg_backup.sh
/home/shomonrobie/amsdp-backups` → `amsdp_amsdp_20261207-170201.sql.gz`, **1,808,725 B**, `gzip -t` **OK**, SHA-256
`a66813d1e96f1bab0e00a808b59659a8af37c9e827587cddd44846f0af6e8a1f`, written **outside** the Git working tree, with
the tool's own spot check (`organizations=421`, `patients=2994`) equal to the pre-deployment counts.

**Deployment — the mandated order, and only the affected services.** `amsdp-organization:pre-a155000` and
`amsdp-frontend:pre-a155000` were tagged first, so a rollback had images as well as commits. Then:

| Step | Command | Result |
|---|---|---|
| 1 | `docker compose build organization` · `up -d --no-deps organization` | built; recreated; **healthy**; `/health/ready` **200**; the deployed OpenAPI advertises `/api/v1/orgs/{org_id}/announcement-pack` — **`get` only** |
| 2 | `docker compose build frontend` · `up -d --no-deps frontend` | built (`Compiled successfully`); recreated; **healthy**; `http://127.0.0.1:3100/` **200** |

The organization service was verified healthy **before** the frontend was touched, as required. The other eight
services were not rebuilt or recreated — their uptimes are unchanged (`db` 4 days, `audit`/`doctor`/`patient` 3 days,
`identity`/`queuing`/`scheduling`/`appointment` 23 hours) — and **every** container reports `RestartCount 0`.

**Runtime API verification, on the deployed host.** A real login through `identity` and a real call to the narrow
route for the caller's own organisation:

| Role | `POST /api/v1/staff/login` | `GET …/announcement-pack` | Keys returned |
|---|---|---|---|
| `receptionist` | **200** | **200** | `language`, `sources`, `voice_packs`, `warnings` |
| `branch_admin` | **200** | **200** | the same four |
| `org_admin` | **200** | **200** | the same four |

`available_packs`, `updated_by`, `updated_at`, `organization`, `organization_id`, `platform` and `resolved` were
**absent from all three** bodies. For `demo-org-001` the content was `language='bn'`,
`sources={'bn':'none','en':'none'}`, `voice_packs={'bn':null,'en':null}` plus one `no_voice_pack` warning per
language — **correct for this host**, which holds **no voice pack at all** (`voice_packs` = 0) and therefore nothing
published to select. The receptionist obtaining this at all is the defect O-P3A6-1 named, now fixed.

**Browser and audio verification, in a real browser.** Chrome (headless, driven over CDP from the workstation, no
new dependency) against `http://192.168.68.108:3100`, for a `receptionist` session and again for a `branch_admin`
session:

- `/queue` rendered, signed in as the real demo user, with `[data-testid="announce-pack"]` present,
  **`data-pack-reason="no_published_pack"`**, **`data-pack-source="builtin"`**, and the built-in pack
  (`platform.bn.draft.v1`) shown in force.
- The page's only `/api/v1/orgs` request was **`/api/v1/orgs/demo-org-001/announcement-pack` → 200**.
  **`/announcement-config` was never requested**, which is the whole point of Option B: the desk role reads the
  selection with `queue.view` and never touches the configuration surface.
- A **trusted CDP click** on the `audio-activation` control instantiated the real player for
  **`/audio/en/phrase/room-suffix.mp3`** and played it to completion (`readyState 4`, `currentTime 0.3` of
  `duration 0.3`, `error` null); the control then read "audio on". **Playback is verified; human audibility is
  not** — no person heard it and no speaker was attested (**O-P3A6-11**).
- Three React hydration errors (#418 / #423) appeared on `/queue`. The **same three** appeared on `/dashboard`, a
  page this work package does not touch and which makes no pack request, under the same session-seeding method
  (a `sessionStorage` session written after the server render). They are **pre-existing and induced by the
  harness**, not caused by this change, and are recorded here rather than explained away.

**Permission boundary — unchanged, and checked without manufacturing denials.** No live cross-organisation probe and
no live 403 probe were issued: either would append a denial row to the audit trail for evidence the suites already
provide. Static inspection confirms `backend/common/permissions.py`, `frontend/lib/auth.js` and the configuration
routes are untouched by `ea63274`; the automated suites cover the 404 and the `org.read` refusals; and the deployed
route advertises **no method but `get`**. No queue role gained `org.read`.

**Data and audit safety — measured, not assumed.** `alembic_version` = **`d1a4c7e92b38`**, unchanged by the
deployment. Counts identical before and after: organizations **421**, branches **268**, staff **1748**, patients
**2994**, appointments **2388**, queue entries **53**, `voice_packs` **0**, `queue_announcement_deliveries` **2**,
`audit_events` **21100**. **Audit rows since 10:45Z: 0** — the logins, the API calls and the deployment wrote
**nothing** to the audit trail, and no denial event exists to explain.

**What was deliberately not done, and why.** A **real queue announcement** (the task's §6.1 step) was **not**
triggered: it creates a delivery row, and the task's own §1 forbids modifying live business records while §6.1 asks
for the announcement. That contradiction is a safety ambiguity, so it was reported rather than resolved in favour of
the more convenient reading (**O-P3A6-10**); the announcement's wording, player and delivery path are untouched by
`ea63274`, whose six files contain none of them. **Human audibility** is unattested (**O-P3A6-11**). The
**published-pack** path could not be exercised because the host holds no pack and creating one is a business write
(**O-P3A6-12**). PostgreSQL-backed narrow-route coverage remains unexecuted (**O-P3A6-7**, unchanged).

**Rollback position, unused.** `amsdp-organization:pre-a155000` and `amsdp-frontend:pre-a155000` are retained; the
documented rollback is `docker tag …:pre-a155000 … && docker compose up -d --no-deps --force-recreate <service>`, or a
published `git revert` deployed through the same procedure. **No database restore is part of any rollback**, and none
was needed — both deployments succeeded first time.

**Grading, by `.clinerules` §7.** **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED.** **VERIFIED: in part** — the deployed
commit (`a155000`, read on the host), the mounted route, its `queue.view` authorization for three roles, the
four-field response, the browser's use of the narrow route and real audio **playback** are each evidenced by an
independent artefact. **Not verified**: human audibility, a real queue announcement, and the published-pack path (no
pack exists on the host). **NOT ACCEPTED** — acceptance is the Product Owner's alone.

**What this section does not do.** No migration, seed, reset, restore or truncation; no business-record change
(verified by count and by a zero audit delta); no `.env`, credential or SSH change; no infrastructure, firewall,
network or reverse-proxy change; no `down -v`, volume or network operation; no new dependency; no force-push and no
history rewrite; the owner's working-tree material was preserved and never staged, on either machine. Temporary
demo-session files written to `/tmp` on the host and to the workstation for the browser run were **deleted** after
use, and no token, password or connection string appears in this record or in any log it cites.

**Record and publication.** This §106, Docs Index **Revision 153** and the report's addendum (§13) were staged by
explicit path, reviewed with `git diff --cached` (`3 files changed, 260 insertions(+), 4 deletions(-)`) and published
as **`654f3d24881d0774299288af11161ef419e28934`** (`docs(queue): record the O-P3A6-1 deployment, the host and browser
verification, and register 106`), pushed `a155000..654f3d2` and confirmed on the remote by `git ls-remote` →
`654f3d24881d0774299288af11161ef419e28934`. This sentence arrives by the follow-up commit that carries it (§93
precedent).







## §107 — 2026-12-08 — O-P3A6-10: one authorised queue announcement executed exactly once, re-verified read-only, and heard by the Product Owner

**Task and authority.** **O-P3A6-10**, the safety ambiguity §106 raised and deliberately did not resolve (a real
announcement writes a delivery row, while that task also forbade modifying live business records). It was resolved
afterwards by an explicit, single-use authorisation: **exactly one** `waiting → called` transition on
`qe-T-DR003-005-2026-12-03`, its single announcement, and a report. This section records the outcome, the Product
Owner's confirmation, and a closure recommendation. It accepts nothing.

**What was executed, once.** A trusted browser click → `PATCH /api/v1/queue/qe-T-DR003-005-2026-12-03`
`{"action":"call"}` **200** (`04:04:49.360Z`) → one `queue.call` audit row (`04:04:49.420554`) → one claim
`POST …/announcement` (`event qce:qe-T-DR003-005-2026-12-03:1`, `language en`, `platform.en.draft.v1` v1,
`prerecorded`) **201** (`04:04:49.515`) → one `queue.announcement.requested` row (`04:04:49.636353`) → one outcome
`POST …/announcements/e98084a6-a76b-4ff9-9980-509613e248c2/outcome` `{"outcome":"completed"}` **200**
(`04:04:53.546`) → one `queue.announcement.completed` row (`04:04:53.577746`). No retry; one of each.

**Independent re-read (2026-12-08, read-only, through the container's own `psql`).** The delivery row still reads
`queue_entry_id qe-T-DR003-005-2026-12-03`, `call_event_id qce:…:1`, `language en`, `voice_pack_id
platform.en.draft.v1`, `voice_pack_version 1`, `transport prerecorded`, **`status completed`**, `requested_at
04:04:49.624234+00`, `outcome_at 04:04:53.577697+00` (**3.95 s**). The entry reads `status called`, history **2**. The
last four `audit_events` rows are exactly the three above plus the previous run's `03:49:34` row — **nothing after
`04:04:53`**. `queue_announcement_deliveries` **7** (6 before, **+1**); `queue_entries` by status `called 9`,
`waiting 8` (the run took `waiting 9→8`, `called 8→9`); `voice_packs` **0**; `alembic_version` **`d1a4c7e92b38`**
unchanged; organisations/branches/staff/patients **421 / 268 / 1,748 / 2,994**. Deployed `HEAD` **`203d368`**, equal
to the workstation's `git ls-remote origin hackathon-mvp`.

**Product Owner confirmation.** The Product Owner states: **"I heard it - in english."** Human audibility is
therefore **confirmed for the English announcement** of that entry and delivery. **Bengali audibility remains
## §108 — 2026-12-08 — O-P3A6-12: the published organisation voice-pack path is implemented but not yet exercisable, and three defects stand in the way

**Task and authority.** **O-P3A6-12**, raised in §106 ("the published-pack path could not be exercised because the
host holds no pack and creating one is a business write"). This section is a **readiness assessment and plan**: it
investigates, it does not implement, deploy, publish a pack, migrate, seed or change any business record.
`.clinerules` §§7, 9, 11, 12, 13 and 15 applied; §15.3 was honoured, and nothing that requires its approval was done.

**What was found — twelve items, three of them blocking.** Full detail, file-and-line evidence and per-item grades
are in `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` §5.

| Severity | Finding | Raised as |
|---|---|---|
| **Critical** | Uploaded pack audio is written to the container's writable layer (`PACK_ROOT` → `/var/voice-packs` in the image) and the `organization` service mounts **no volume**, so any recreate/rebuild silently destroys every published pack's audio while its database rows survive | **O-P3A6-13** |
| **High** | The queue terminal announces in the operator's **UI locale**, not the facility's resolved `language`; the narrow route returns the right value and `QueueAnnouncements.js` ignores it | **O-P3A6-14** |
| **High** | There is **no operator path to create or upload a pack**: `POST /api/v1/voice-packs` has no caller in `frontend/`; publishing an organisation pack needs `curl` with base64 audio | **O-P3A6-15** |
| Medium | Publication-time validation does not check that a pack contains the phrases an announcement resolves, so an incomplete pack can be published and then fail at the terminal | **O-P3A6-16** |
| Medium | The server accepts up to **250** assets; the terminal refuses more than **60** clips and falls back, with no warning to the publisher | **O-P3A6-17** |
| Medium | The delivery row's `voice_pack_id` / `voice_pack_version` are **client-attested**, never compared with the server's resolved selection | **O-P3A6-18** |
| Medium · **REQUIRES PO DECISION** | An organisation can never publish, retire or release its own pack (`super_admin` only) — correct against assignment §3.5, but it makes the product workflow two-party | D-5, decision pending |
| Low | No route edits a draft's content while `policy.assert_mutable` is referenced only by tests; assets are written before the row commits; a client may pick an unused version number; a client comment still says the server half "is NOT implemented"; a terminal's fallback is invisible to the server | — |

**What was verified, and how.** Backend `69 passed` (50 policy + 18 narrow-route + 1 container-layout); frontend `98
tests / 98 pass`; the dependency-free policy runner `50/50`. Read-only host inspection confirmed the deployed SHA
`203d368`, `alembic_version d1a4c7e92b38`, `voice_packs = 0`, `queue_announcement_deliveries = 7`, `audit_events =
21,121`, `called 9 / waiting 8`, and that `/var/voice-packs` **does not exist** inside the `organization` container
(hence **O-P3A6-13**). Every PostgreSQL-backed voice-pack module remains **unexecuted** — no approved test database
(§13.5) — and is reported as unexecuted, never as passing (**O-P3A6-21**, an extension of O-P3A6-7).

**Two side investigations the task asked for.** *(a) Login.* The earlier record called the frontend a "static
export"; it is a Next.js 14 **production server** (`.next` present, no `out/`, no `output: 'export'`). The dead click
is the pre-hydration **native form submit** in `frontend/pages/login.js`: before React attaches `onSubmit`, the
`type="submit"` button submits a form with no `action`/`method`, so the browser issues a `GET` with the password in
the query string and reloads. A two-line minimal fix (`disabled={!ready}` plus `method="post" action="/login"`) is
proposed and **not applied**, because that file is the owner's uncommitted work (**O-P3A6-19**). *(b) Host Git.* The
"different SHA" is a **stale remote-tracking ref**: host `HEAD` = `203d368`, `ls-remote` = `203d368`, but
`refs/remotes/origin/hackathon-mvp` still reads `ed7239f` from **2026-11-30**, so `git status` reports
`[ahead 174]` — arithmetic against a six-day-old snapshot, not divergence. No fetch, reset or reconcile was performed
(**O-P3A6-20**).

**Plan and proposal.** The implementation plan is prioritised with dependencies (P0 persist assets, then server
completeness, then terminal language, clip budget and upload UI, then delivery identity); the demo-data proposal
lists six acts, their exact writes and their rollback path, and states plainly that the queue call in step 5 is
**not** reversible. **The demonstration must not be attempted before O-P3A6-13 is fixed**, because the deployment
that would carry the fix is itself the deployment that would destroy the uploaded pack.

**Grading.** **INVESTIGATED · ASSESSED · TESTED** (the executed suites above) · **VERIFIED** for the storage,
language, upload-path, clip-budget and client-attestation findings (code plus container evidence) · **NOT VERIFIED**:
a published organisation pack being resolved, streamed and recorded; SQL-level tenant isolation; Bengali audibility
or Bengali announcement behaviour. **NOT ACCEPTED** — nothing was implemented, deployed or published.

**Document and publication.** Assessments and plan:
`docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` (new); companion
evidence: `docs/implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md` (new, §107). No existing
document was rewritten, moved or renamed, so **no migration-manifest entry is due** (§11). **Published as
`12ef4ba2c87062aa50acef50717bff4be1b0cbb9`** (`203d368..12ef4ba`, `hackathon-mvp -> hackathon-mvp`, confirmed by
`git ls-remote origin hackathon-mvp` after the push), which carried the two new reports, §§107–108 and Docs Index
Revision 154 — 4 files, 952 insertions, 0 deletions.


unconfirmed**, and the pack that was heard was the **built-in English draft catalogue**, not a published
organisation pack (`voice_packs = 0`).

**Deviations disclosed.** (1) Login was not performed through the form: two pre-hydration submit clicks were inert —
proved by the absence of any `/api/v1/staff/login` call, any `login_attempts` row and any audit row — and the session
was established with an in-page `fetch` to the real endpoint plus the page's own storage keys; the password was read
from the host `.env` into memory only and never printed. (2) Only the Call action was a click. (3) The terminal's
locale was forced to `en`, so the announcement was English although the resolved facility language is `bn` (**O-P3A6-14**).
(4) Activity on a *different* entry between `03:26` and `03:49` is disclosed for completeness; it is why appointments
read 2,389 and queue entries 54 today rather than §106's 2,388 / 53, and it is not part of this demonstration.
(5) `.clinerules` has §§1–15 and **no §4.5**; §§1, 3, 7, 9, 10, 11, 12, 13, 14, 15 were applied. (6) The deployed build
is the published `203d368`; the workstation's uncommitted owner work was neither built nor deployed.

**Grading (`.clinerules` §7).** **IMPLEMENTED · TESTED** (98 frontend announcement/voice-pack tests re-executed
today: 98 pass / 0 fail) · **VERIFIED** for the single transition, the single claim and delivery, the recorded
outcome, and the absence of unrelated writes · **human audibility VERIFIED by Product Owner statement, English only**
· **NOT VERIFIED**: Bengali audibility, and any published organisation pack · **NOT ACCEPTED**.

**Proposed closure.** **O-P3A6-10 — recommend CLOSED as demonstrated**, on exactly the scope exercised (one entry, one
English announcement, built-in pack). **O-P3A6-11 — recommend CLOSED for English only**; Bengali stays open under
**O-P3A6-12**. **O-P3A6-1 remains open and NOT ACCEPTED** — nothing here touches it.

**Document and publication.** The evidence is written to
`docs/implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md` (new; no earlier report rewritten,
`§11`). This section and Docs Index Revision 154 record the change of state. The commit that carries them is cited by
the follow-up commit that adds its SHA (§93 precedent); no SHA is invented here.


## §109 — 2026-12-08 — O-P3A6-13: pack audio lives in a container layer, the fix is one compose line, and the infrastructure approval is requested rather than assumed

**Task and authority.** **O-P3A6-13**, raised as *Critical* in §108. The instruction was to assess it and raise
the infrastructure approval it needs, with **no live change until the Product Owner decides**.
`.clinerules` §§3, 7, 9, 11, 12, 13 and **§15** applied — specifically **§15.3**, under which a persistent
host storage location, a new host directory and a compose change are *not* routine application deployment.
Nothing governed by §13.5 or §15.3 was performed.

**What was found, re-established on the live stack rather than inherited from §108.**
`docker inspect amsdp-organization-1` reports **`Mounts: []`**; `voice_packs.PACK_ROOT` resolves to
**`/var/voice-packs`** inside the image because the default is
`dirname(dirname(__file__)) + var/voice-packs` and `organization/` is copied into `/app` with
`WORKDIR /app`; `/var/voice-packs` **does not exist** in the container. Every uploaded asset therefore
lives in the container's writable layer, while the `voice_packs` row survives a recreate and keeps
referencing it. The inventory that decides the risk: **no pack asset exists anywhere today**
(`voice_packs` **0**; the seven deliveries reference no asset; three owner **sample** directories are
enumerated and explicitly out of scope), so the change destroys nothing and needs **no migration**.

**The proposal, in one line.** Add `../amsdp-voice-packs:/var/voice-packs` to the **`organization`
service only**. No code change, no `.env` change, no `AMSDP_VOICE_PACK_ROOT` override — manifests store
**relative** paths and the default root is already `/var/voice-packs`. A **bind mount** is chosen over
the named volume proposed by §108's **P0-1**, because a named volume does not survive
`docker compose down -v` or `docker volume prune`. The supersession is recorded as deviation **DV-2** in
the new document; §108's report is not rewritten. The package is completed by `mkdir -m 0750
~/amsdp-voice-packs`, a new `_tools/voice_pack_backup.sh` (the asset counterpart of `pg_backup.sh`), a
documented restore order, an application-only rollback, and an A–G verification plan whose decisive step
**E** proves persistence across a container recreate using probe/marker files only — **no business
record, no pack row, no audit row**.

**Approvals requested, and still pending.** **P1** the compose line, **P2** the host directory, **P3** the
backup script, **P4** recreating only `organization`, **P5** the §10 A–G verification appended as §16.
Each is independently reversible and may be granted separately. **Nothing has been approved.**

**What was executed.** One new dependency-free test module,
`backend/organization/tests/test_voice_pack_storage.py` (14 cases): `pytest … test_voice_pack_storage.py
test_voice_pack_policy.py -q` → **63 passed, 1 skipped** on the Windows workstation, `tmp_path` only, no
database, no Docker; the skip is the POSIX-only read-only-directory case. The run is permitted only
under a **non-reserved** target (`AMSDP_DATABASE_URL` naming `amsdp_test`): the D-PICK-2 session hook
in `backend/conftest.py` refuses the whole session when the ambient target resolves to `amsdp`, which
happened on re-run today, so the precondition is recorded in the document rather than worked around.
`--collect-only` measured
storage **14**, policy **50**, API **25** — **89** cases, of which the 25 in `test_voice_packs_api.py`
stay **unexecuted** (no approved test database, §13.5) and are reported as unrun. Read-only host reads:
`Mounts: []`, `/var/voice-packs` absent, `alembic_version d1a4c7e92b38`, `voice_packs 0`, deliveries 7,
`audit_events 21,121`.

**What was not done.** No host directory created; no `docker-compose.yml` edit; no rebuild, recreate or
restart; no migration, seed, reset or restore; no `.env`, credential, SSH or firewall change; no business
or audit write; none of the three owner sample directories touched; nothing committed or pushed.

**Grading (`.clinerules` §7).** **INVESTIGATED · ASSESSED · TESTED** (two dependency-free modules) ·
**VERIFIED** for the *current state* of the host and the mechanism · **NOT CLAIMED** for the fix, because
§10 E has not run · **NOT ACCEPTED**. Status: `ASSESSMENT COMPLETE — APPROVAL REQUIRED`.

**Document and publication.** The assessment and approval request is
`docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md`
(new, 69,510 B / 848 lines). No document was moved, renamed or deleted, so **no migration-manifest entry
is due** (§11). **Nothing was staged, committed or pushed by this section**: it and Docs Index Revision
155 sit in the working tree with the new document and test module as one work package, to be published
under `.clinerules` §14.1, with the commit SHA recorded by the follow-up commit that carries it (§93
precedent) — no SHA is invented here.

---

## §110 — O-P3A6-13 executed: the pack store is bind-mounted and survives a container recreate (2026-12-08)

**Scope and authority.** The Product Owner approved **P1–P5** on 2026-12-08. Execution ran in the order
§15.1 of the O-P3A6-13 document fixes, under `.clinerules` **§14** (publication), **§15** (standing
Ubuntu development deployment authority, §15.4 A–F) and **§13.5** (no destructive database act).
**§109 is not rewritten**; its "nothing was published" paragraph was true when written and is corrected
here with the real SHAs.

**Acts, in order.**

| # | Act | Item |
|---|---|---|
| 1 | `docker-compose.yml` + `_tools/voice_pack_backup.sh` published; remote SHA verified with `git ls-remote` | **P1, P3** |
| 2 | Ubuntu preflight: bundle transfer, `git merge --ff-only`, HEAD verified, host-only paths preserved | — |
| 3 | Database identity confirmed (`amsdp`); fresh dump taken and verified **before** any deploy act | A′ |
| 4 | `mkdir -m 0750 ~/amsdp-voice-packs`, `stat` verified | **P2** |
| 5 | `docker compose up -d --no-deps --force-recreate organization` | **P4** |
| 6 | `_tools/voice_pack_backup.sh` run for real; archive and sidecar verified | **P3** |
| 7 | §10 A–G run; results appended to the document as **§16** | **P5** |
| 8 | This section | — |

**Two commits, both pushed to `hackathon-mvp` and confirmed on the remote.**

| Commit | Contents | Size |
|---|---|---|
| `ce98765` | the assessment document, `backend/organization/tests/test_voice_pack_storage.py`, Docs Index Revision 155, register §109 | 4 files / 1,274 insertions / 0 deletions |
| `c251b6e` | `docker-compose.yml` (+7 lines, one `volumes:` block on `organization` only) and `_tools/voice_pack_backup.sh` (`create mode 100755`) | 2 files / 40 insertions / 0 deletions |

`git ls-remote origin hackathon-mvp` → `c251b6ee10609b3e859bb772c771d61ae0ba76eb`, equal to local `HEAD`
at publication. The host deployed exactly that revision.

**Transport deviation.** The host cannot authenticate to GitHub (`git@github.com: Permission denied
(publickey)`), and changing host SSH keys is a **§15.3** item, so the previously established **bundle
transport** was used: `git bundle create … hackathon-mvp ^203d368` (73,607 B, SHA-256
`2e4aaec27e820a6b1269f35114d971dbc403629965395b52a584504ba6d3cddb`), `scp`, host-side SHA-256 match,
`git bundle verify` confirming the `203d368` prerequisite, then `git fetch <bundle>` + `git merge
--ff-only FETCH_HEAD`. No reset, no clean, no rebase, no force, no credential change; the three host-only
untracked paths were preserved byte-for-byte.

**Executed evidence.**

| Item | Result |
|---|---|
| store directory | `drwxr-x--- shomonrobie:shomonrobie /home/shomonrobie/amsdp-voice-packs`, mode `750`, empty, created **before** the service started so Docker could not own it as `root:root` |
| mount | exactly one: `{"Type":"bind","Source":"/home/shomonrobie/amsdp-voice-packs","Destination":"/var/voice-packs","Mode":"rw","RW":true,"Propagation":"rprivate"}` |
| container | `bd0fe70c…` (before) → `e97402ea…` (deploy) → `edfc53cb…` (after the §10 E recreate); `health=healthy`, `restartcount=0` |
| `PACK_ROOT` in the container | `/var/voice-packs` — unchanged, so no environment drift |
| health | `/health` **200**, `/health/ready` **200**; last 100 log lines carry no error pattern |
| database before / after | `alembic_version` `d1a4c7e92b38` both times; organisations 421, branches 268, staff 1,748, patients 2,994, appointments 2,389, queue 54 (`waiting 8, called 9, in_consultation 5, completed 30, cancelled 1, skipped 1`), `voice_packs` 0, deliveries 7, audit 21,121, platform audit 0 — **identical** |
| database backup | `amsdp_amsdp_20261208-111612.sql.gz`, 1,810,927 B, `gzip -t` OK, SHA-256 `9b72bf363723813dedc492dd6f7f7d5992e5564fef0d6a16e5316d566f01c0a5` — taken **before** the deploy, verified, spot check `organizations=421 patients=2994` |
| asset backup | `_tools/voice_pack_backup.sh` validated **before** first use (`bash -n` OK; dry run in `/tmp` archived 2 files with a verifying sidecar; missing store → `rc=1`), then `voice_packs_20261208-112110.tar.gz` (130 B, directory entry only — correct for an empty store), sidecar `d27c445c…` verified, `0 file(s)` |
| persistence (§10 E) | a probe written *by the previous container* and a marker written *by the host* were both still readable inside the **new** container after a forced recreate, contents unchanged; probes removed, store empty, mount intact, **no pack row and no business record created** |
| regression (§10 F) | `63 passed, 1 skipped in 2.45s`; **89** collected across the three files; the 25 `test_voice_packs_api.py` cases stay **unexecuted** (no approved test database, §13.5) |
| API (§10 G) | 29 seed accounts through the gateway: `admin`, `org_admin`, `hq_admin` → `200 {"packs":[]}`; the other 26 → `403` (RBAC unchanged, fail-closed) |
| audit delta caused by G | 21,121 → 21,147 (**+26**), **all** `action=request.denied`, `service=organization`, `target_type=http_request` — 14 doctor, 4 assistant, 4 branch_admin, 4 receptionist, i.e. exactly the 26 refusals; **0** rows anywhere name a voice pack |

**Deviations recorded.** (1) Bundle transport instead of `git fetch origin`, because the host has no
GitHub publickey access and repairing that is a §15.3 credential act. (2) §10 E named its marker
`~/.o-p3a6-13-marker`, outside the store; the markers were written *inside* the store, which proves the
same property and additionally that a container-written file survives recreation. (3) `docs/qwaiting/`
holds **3** files, not the 5 §3.1 of the document recorded — re-inspected, preserved, not touched.
(4) `shellcheck` is not installed on the host or the workstation, so the script was syntax-checked and
behaviourally dry-run instead; lint is **not claimed**.

**Grade (`.clinerules` §7).** **IMPLEMENTED · TESTED** (63 passed / 1 skipped; 25 cases unexecuted and
reported as such) · **VERIFIED** — `docker inspect` on the host, live HTTP responses, database reads and
the recreate-survival probes, four independent artefacts · **NOT ACCEPTED** (the Product Owner's
signature is acceptance). **O-P3A6-13 is closed for persistence.** **F-5**, **F-6 / U-D3**, **F-7…F-10**
and **O-P3A6-14…O-P3A6-21** remain open and are untouched by this deployment.

**Document and publication.** The evidence is appended as **§16** of
`docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md`
(69,510 B / 848 lines → **82,637 B / 1,021 lines**), with Docs Index **Revision 156** and the row-size
update in the same work package. No document was added, moved, renamed or deleted, so **no
migration-manifest entry is due** (§11). This section, Revision 156 and §16 are staged by explicit path,
reviewed with `git diff --cached`, committed and pushed under §14.1; the SHA is recorded by the
follow-up commit that carries it (§93 precedent). The owner's uncommitted `frontend/` material is **not**
part of this package.


## §111 — 2026-12-07 — O-P3A6-14: the queue terminal announces in the facility's language, not the operator's UI locale

**Authority.** The Product Owner's direction to complete legitimately authorised coding work, executed
under `.clinerules` **§14** (publication) and **§13.5** (no destructive or configuration database act).
**Nothing was deployed, migrated, seeded or reconfigured, and nothing is accepted.**

**The finding, from the code.** `frontend/components/queue/QueueAnnouncements.js` derived the
announcement language from `getLocale()` — the operator's interface locale — while the server was already
returning the authoritative value. `GET /api/v1/orgs/{org_id}/announcement-pack`
(`backend/organization/announcement_config.py:429-464`, capability `queue.view`, tenant from the token,
foreign tenant ⇒ non-disclosing **404**) projects `resolved_pack_selection`
(`announcement_config.py:406-426`) to `{language, voice_packs, sources, warnings}`, and `language` is
produced by `voice_pack_policy.resolve_config` (organisation → platform → `DEFAULT_LANGUAGE`, accepted
only if in `LANGUAGES = ("bn", "en")`, `voice_pack_policy.py:82-83`). The panel ignored that field. The
consequence is worse than a wrong voice: a facility that has published **only** a Bangla pack answers
`voice_packs: {bn: "vp-…", en: null}`, so a terminal asking for `en` fell to `NO_PUBLISHED_PACK` and spoke
the built-in **English** catalogue — a published Bangla pack could be uploaded, approved, published,
selected and never heard, on every English-UI terminal, with no diagnostic saying why.

**The fix, in two files and no API change.** `frontend/lib/announcements/published-pack.js` now exports
`announcementLanguage()` (accepts exactly `'en'`/`'bn'`, rejects rather than coerces) and
`DEFAULT_ANNOUNCEMENT_LANGUAGE` (mirrors the server's `DEFAULT_LANGUAGE`); `loadPublishedPack` treats the
caller's language as a **pre-read default only**, adopts `selection.language` when the server answers
(`language = announcementLanguage(selection.language) || language;`), and **reports `language` on every
answer** including every fallback. `frontend/components/queue/QueueAnnouncements.js` keeps the locale as
the starting value, adopts the server's language before the pack is described, fetches the bundled
catalogue **once** (it is language-neutral — one manifest, both locales, ids prefixed `<lang>.`) and
re-describes it through `builtinFor(language)`, then calls `controller.setLanguage(language)` **before**
`controller.refresh()`. `pages/queue.js` was not touched: its claim already sends
`language: state.language`, so announced, played and claimed languages now agree. **No request carries a
language at all**, so there is nothing a client could choose or override — a stronger property than
validating a client-supplied value.

**Deliberately not done.** No backend change (the server was already correct); no weakened permission
(the read stays `queue.view`); no change to the fallback policy when the read is refused (a terminal that
cannot read its configuration still announces in the operator's locale and says so, because the codebase's
position is that it never guesses); and **no configuration change** — giving a live facility Bangla is
`PUT …/announcement-config`, a business-data act that needs its own approval (§13.5, §15.3).

**Tests — real output.** New `frontend/tests/queue-announcement-facility-language.test.mjs`:
**tests 13 · pass 13 · fail 0 · skipped 0 · duration_ms 164.4**, covering all nine required cases
(UI-English/facility-Bangla, UI-Bangla/facility-English, agreement, missing, unsupported, pack present,
pack absent ⇒ fallback, tenant isolation, locale-cannot-override) plus the validator and a
built-in-catalogue honesty check that resolves real Bangla segments out of the shipped
`public/audio/manifest.json`. Because the fake API records every path, the language cases assert **which
language's clips were fetched**, not merely a returned string.

| Command | Result |
|---|---|
| `node --test tests/queue-announcement-*.test.mjs tests/queue-announcements-boundary.test.mjs tests/voice-pack-*.test.mjs tests/doctor-scope-ui.test.mjs tests/doctor-name-announcement-settings.test.mjs` | **tests 301 · pass 300 · fail 0 · skipped 1** |
| `node --test tests/*.test.mjs` (whole frontend suite) | **tests 990 · pass 988 · fail 0 · skipped 2** |
| Babel parse of both edited files (`next/dist/compiled/babel/parser`, `jsx`) | both **OK** |

**Deviations and open items, stated rather than hidden.** (1) The **two skips** are
`next/dist/build/swc` JSX assertions — this install ships no swc — so the edited component's JSX was
parsed with Next's bundled Babel parser instead; that is a real parse but **not** the project's gate.
(2) **`npx next build` was not run** in this package; it remains the outstanding automated gate.
(3) **The live Bangla demonstration is outstanding**: no organisation's language was changed, so
*patient-audible* Bangla needs a PO-approved configuration change and a human listener (`AMSDP_P3A6_10`
established that audibility is the Product Owner's statement, not the agent's). (4) The
`setLanguage → refresh` ordering is pinned by source assertion; the re-render it causes is not exercised
because this project has no DOM harness for the panel. (5) No backend test was run, so the 25
PostgreSQL-backed voice-pack API cases stay **unexecuted** (§13.5).

**Grade (`.clinerules` §7).** **IMPLEMENTED · TESTED** (13/13 new; 300/301 and 988/990 re-run for this
report) · **NOT VERIFIED** (no live read, no build, no listener) · **NOT ACCEPTED**.
**O-P3A6-14 is closed for code and open for live verification.** **F-5**, **F-6/U-D3**, **F-7…F-10** and
**O-P3A6-15…O-P3A6-21** are untouched.

**Document and publication.** The evidence is recorded in
`docs/implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Implementation_Report_V1.0.md`
(new, `docs/implementation/`, `.clinerules` §11 — no document was moved, renamed or deleted, so **no
migration-manifest entry is due**), with Docs Index **Revision 157** and its `implementation/` row in the
same work package. **Published as commit `439eaf5cc63b41c4e5c42a507fcb1cd04a36e3f8`** (`ee316df..439eaf5`,
6 files, 756 insertions / 23 deletions), verified with `git rev-parse HEAD` = `git ls-remote origin
hackathon-mvp`. Staged **by explicit path**: the two edited frontend files, the new test, the new
report, this section and the index. The owner's uncommitted **public-website** material in `frontend/`
(`AppShell.js`, `Alert.js`, `auth.js`, `_app.js`, `index.js`, `components/public/`, `lib/public/`,
`pages/public/`, `pages/login.js`, `styles/public.css`, `tests/public-site.test.mjs`) and the untracked
programme documents (`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`,
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`) are **not** part of this package and
were left untouched.

## §112 — 2026-12-08 — O-P3A6-15 (D-3 / P1-3): an organisation can create a voice pack from the screen

**Task.** Close **D-3** — *"There is no operator path to create or upload a voice pack"*
(`docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` §5 line 205),
scheduled there as **P1-3** (line 412) and carried by name as **O-P3A6-15** in
`docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md`
§15.3 (line 824). The finding's own evidence was blunt and is unchanged: `POST /api/v1/voice-packs` had **no
caller anywhere in `frontend/`**, so creating an organisation pack required `curl` with base64 audio.

**What shipped.** Three product files, one test module, one dictionary addition — **no backend change, no schema,
no migration, no permission widened, no compose change, no configuration touched.**

1. `frontend/lib/voice-pack-upload.js` (**new**, 623 lines) — every decision, pure and DOM-free: `UPLOAD_PATH` /
   `UPLOAD_CAPABILITY`, the policy's own ceilings (`8 MiB` per asset, `64 MiB` per pack, `250` assets, read out of
   `voice_pack_policy.py` by the tests), `EXTENSION_CONTAINER`, per-language `ROLE_STEMS` → the exact asset ids
   `segments.js` `ROLES[language]` resolves, `assetForPath` / `requiredIds` / `roleMap` / `missingRoleKeys` /
   `missingDigits`, `isSafePath` / `pathOfFile` / `buildManifest`, `packProblems` (17 predicted codes),
   `uploadPayload`, `nextVersionOf` / `suggestPackId`, `mayUpload`, a hand-rolled `sha256Hex`, the
   `PROBLEM_LABELS` table with `problemReason` / `problemSubject` / `problemLabel`, and the browser-only
   `describeFile*` readers isolated at the foot so the pure checks import where `File`/`btoa` need not exist.
2. `frontend/components/voice-packs/PackUploadForm.js` (**new**, 321 lines) — metadata, a suggest-id action, a
   multi-file picker that hashes each clip **once** over the same buffer it base64-encodes, per-file
   path/size/SHA-256/role/problem rows, a role-and-digit completeness panel, pack-level problems, one `POST`,
   `onCreated()` on 201, and the server's 422 `problems` array rendered verbatim.
3. `frontend/pages/voice-packs.js` (**+33 / −14**) — `mayCreate = mayUpload(user) && can(UPLOAD_CAPABILITY, user)`,
   a `vp-tab-upload` button and panel behind it, `onCreated={loadPacks}`; the old two-way
   `tab === 'library' ? … : <ConfigPanel>` ternary became two independent conditions so the upload tab cannot fall
   through to the configuration panel.
4. `frontend/lib/i18n.js` (**+155 / −0**) — 40 screen keys and 35 problem-code sentences, **in both languages**.
5. `frontend/tests/voice-pack-upload.test.mjs` (**new**, 478 lines, 17 tests).

**Two decisions worth the register's space.** (a) **The browser computes the digest itself.** The server verifies
both the per-file and the manifest checksum *and* sniffs the real container, so a digest taken from a second read
of the file — or from a different buffer — could describe a different clip from the one sent; hashing and encoding
therefore happen in one pass over one `Uint8Array`. (b) **One vocabulary, two shapes.** `packProblems` emits
`ui:<reason>:<subject>`; the server emits `<subject>:<reason>`. A single translation table serves both, and an
unrecognised server code falls back to `vpuProblemOther` **with the raw code still shown** — a refusal that hides
its own reason is not a report.

**A defect found by the new test, fixed rather than tolerated.** `problemSubject` originally sliced the reason off
the *last* colon in both shapes. For `ui:<reason>:<subject>` the reason is the **middle** field, so it returned
`""` for every client code and the screen would have filed a file-level fault in the pack-level list — a silent
mis-report. It now branches explicitly on the `ui:` prefix (`voice-pack-upload.js:513-530`), and test 13 pins both
shapes. A second inconsistency was also closed: the form called `can('org.manage')` with one argument while the
page called `can(UPLOAD_CAPABILITY, user)` with two — both worked (`can(perm, user)` falls back to the stored
user), but they were **two questions**; both sides now pass the user and test 16 pins it.

**The route contract was read, not assumed** (`backend/organization/voice_packs.py`): `:55` prefix, `:512`
`@router.post("", status_code=201)`, `:514` `require_permission("org.manage")`, `:529` `_scope_of(auth, …)` from
the token, `:536-537` `422 {"message", "problems"}`, `:544-552` family keyed on `(organization_id, language,
voice_name)` with `policy.next_version`, `:562` `PACK_STATUS["DRAFT"]`, `:566` `available_to_organizations=False`,
`:567-569` `validation_status` + `review_status="pending"`. **Because an upload is a draft, no lifecycle control
sits behind the upload tab** — approve/publish remain `super_admin` and **D-5** stays an open PO decision rather
than being pre-empted.


**Tests — real output.** New `frontend/tests/voice-pack-upload.test.mjs`, **tests 17 · pass 17 · fail 0 ·
skipped 0 · duration_ms 113.7**. The suite reads the **policy, the router and the shipped catalogue** rather than
copies of them, so drift turns it red: `MAX_ASSET_BYTES` / `MAX_PACK_BYTES` / `MAX_PACK_ASSETS` /
`SUPPORTED_CONTAINERS` / `VOICE_CONFIG_ROLES` parsed out of `voice_pack_policy.py`; `UPLOAD_PATH` and
`UPLOAD_CAPABILITY` matched against `voice_packs.py:55,512-514`, with the create route asserted to contain
`policy.PACK_STATUS["DRAFT"]` and `available_to_organizations=False` and **not** to contain `_transition(` or
`AUDIT_ACTION[`; `ROLE_STEMS` → ids equal to `segments.js` `ROLES[language]` and `digitIds()`; and
`sha256Hex` compared against `node:crypto` at nine lengths (0, 1, 55, 56, 63, 64, 65, 119, 120 B and 1 MiB — both
padding boundaries and the 512-bit block edge).

| Command | Result |
|---|---|
| `node --test tests/voice-pack-upload.test.mjs` | **tests 17 · pass 17 · fail 0 · skipped 0 · duration_ms 113.7** |
| `npm test` (whole frontend suite) | **tests 1007 · pass 1005 · fail 0 · skipped 2** — the §111 baseline was 990 / 988 / 2, so **+17 tests, no regression**; the two skips are the pre-existing `next/dist/build/swc` JSX assertions |
| `npm run build` | **exit 0** — `/voice-packs` at **12.6 kB / 158 kB** first load, no warning attributable to the new files |
| Negative control | `UPLOAD_CAPABILITY` tampered `org.manage` → `org.read` → **17 · pass 16 · fail 1** (`actual: 'org.read', expected: 'org.manage'`); restored and confirmed byte-for-byte (`sha256 B83827EA…719B` identical), suite back to **17 / 17** |
| PostgreSQL, deployment, configuration | **none** — no migration, seed, config change, container restart or deployment |

**What is not claimed.** No POST has ever left this screen: doing so writes a `voice_packs` row and a pack
directory, a live business-record write that §15.3 reserves and §13.5 forbids doing casually against `amsdp` — so
the 201 path is proven by reading the route and asserting the body shape, **not** by executing it. No browser has
rendered the form (this project has no DOM harness; the build is the only compile proof). The 422 rendering is
asserted from source (`err.body.problems` ← `lib/auth.js:107-110` ← `voice_packs.py:536-537`), not observed.
Audio-level refusals (`sample_rate_out_of_range`, `channel_count_unsupported`, `duration_out_of_range`,
`unrecognised_container`) are **translated, not predicted** — the client cannot sniff a container. **D-4** and
**D-6** are untouched (this form mitigates D-4 by naming missing roles and digits before the POST; the authority
is still the server's validator, P0-2). **D-9 / F-5** (assets written before the row is committed) is untouched.
Nothing was deployed, browser-verified or **ACCEPTED**.

**Grade (`.clinerules` §7).** **IMPLEMENTED · TESTED** (17/17 new; 1005/1007 suite; build exit 0; one negative
control red then green) · **NOT VERIFIED** (no live POST, no browser, no independent artefact) · **NOT ACCEPTED**.
`O-P3A6-15` / **D-3 is closed for code**; **P1-3 is half satisfied** — its UI test exists and its manual browser
run does not. **D-5**, **D-8**, **D-10**, **D-11**, **D-12**, **F-5…F-10** and **O-P3A6-16…O-P3A6-21** are
untouched.

**Document and publication.** The evidence is recorded in
`docs/implementation/AMSDP_P3A6_15_Voice_Pack_Upload_Draft_Creation_Implementation_Report_V1.0.md` (new,
`docs/implementation/`, `.clinerules` §11 — no document moved, renamed or deleted, so **no migration-manifest
entry is due**), with Docs Index **Revision 158** and its `implementation/` row in the same work package. Files
staged **by explicit path** and reviewed with `git diff --cached`: the two new frontend files, the two edited
frontend files, the new test, the new report, this section and the index. The owner's uncommitted
**public-website** material in `frontend/` (`AppShell.js`, `Alert.js`, `auth.js`, `_app.js`, `index.js`,
`components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`, `styles/public.css`,
`tests/public-site.test.mjs`) and the untracked programme documents
(`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`,
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`) are **not** part of this package and were
left untouched. The commit SHA is recorded by the follow-up documentation commit (§93 precedent) and stated
there, not invented here.

**Published as `399d70648a8766beb5db363cd01a77b0968b4ee3`** — `7c386d0..399d706`, **8 files, 2,069 insertions /
14 deletions**, on `hackathon-mvp`, confirmed on both sides with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The SHA line is carried by the small follow-up documentation commit, for the
reason Revision 122 gives: a commit cannot cite itself.




## §114 — 2026-12-08 — R-2 (authoritative facility language): stopped at the service boundary, with six costed options and one decision asked

**Task.** The Product Owner's decision that `queue_announcement_deliveries.language` must record the
**server-resolved facility language** rather than a client-supplied claim — the residual **R-2** left by §113,
which validated the claim's *vocabulary* but still stored the client's value as the authoritative one.

**This package ships no code.** It was stopped by the task's own escape clause, and the reason is evidence,
not preference.

**What stops it — three findings, each read in this session.**

1. **The platform tier is load-bearing.** `voice_pack_policy.py:354-357` resolves *facility → platform →
   default*. The seeded demo organisation has **no `announcement` block at all** (`seed_demo.py:92-95`, and
   `DEMO_ORG["config"]` at `:115` contains only `token_numbering`), so every demo facility resolves at tier 2
   or 3. A resolution that can see only the facility tier would write `""` for the whole demo — a regression
   in recorded truth, offered as a fix.
2. **The resolver cannot be imported.** `organization/voice_pack_policy.py` lives in the organisation image;
   `queuing/Dockerfile` copies only `queuing/` and `common/`. `backend/app/main.py:1-13` is a documented stub
   (SEQ4-DEPLOY-D1) — there is no aggregate app to import through. An import would pass in this checkout and
   crash `queuing` at container start-up, which is the exact lesson §113 recorded.
3. **No trusted channel exists.** No HTTP client in any route module (stdlib `urllib` appears only in compose
   healthchecks), no service-address variable in `docker-compose.yml`, and nothing in `common/` mints an
   assertion for another service to verify (`tracking_tokens.py` is opaque-random + database hash;
   `queue_tokens.py` is token numbering; `qr.py` only encodes). The platform row itself is
   **service-private** — `AnnouncementPlatformConfig` is declared in `organization/announcement_config.py:69-85`,
   not in `common/models.py`.

Every route to a trustworthy value therefore needs one of: a cross-service database read (forbidden by the
task and by §3's audit-integrity rule), a new dependency plus a compose/environment change (infrastructure,
outside this package), or a new signed-token type on the authentication surface (a security decision).

**Options put to the owner**, with cost and risk in the brief §5:

| | Option | Verdict |
|---|---|---|
| O-1 | Server-minted short-lived attestation (`aud=queuing.announcement`, `org`, `lang`, 15-min `exp`) signed with the **existing** `AMSDP_JWT_SECRET`, verified by the queue service | **Recommended** — no new credential, dependency, schema or infrastructure |
| O-2 | Queue service calls `GET /api/v1/orgs/{id}/announcement-pack` forwarding the caller's own token | Viable; needs a service-address variable + compose entry, and couples the claim path to another service's availability |
| O-3 | Read `organizations.config` / `announcement_platform_config` inside the claim | **Rejected** — the forbidden shortcut |
| O-4 | Move `AnnouncementPlatformConfig` into `common/models.py` | **Rejected** — boundary laundering; ownership does not change |
| O-5 | Queuing-owned snapshot written by the organisation service | **Rejected** — needs a migration, adds a second writer and a staleness story |
| O-6 | Facility-only resolution, `""` whenever the platform tier is needed | **Rejected** — Finding 1: breaks precedence, empties the demo's record |

**The decision asked (brief §10).** Q1 approve O-1? · Q2 if not, approve O-2's infrastructure change? ·
Q3 confirm the column's meaning change (pre-change rows are attestations, no backfill) · Q4 confirm the
`delivery.js:107` client-side coercion (`'en' : 'bn'`) is out of scope, noting a negative control must post a
raw body to bypass it.

**Executed evidence — real output, captured to files and read back.**

| Check | Result |
|---|---|
| `tests/test_announcement_claim_language.py` (R-1, pure) | **10 passed in 0.05s** |
| `scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** |
| four backend announcement suites (contract, doctor-name policy, pack-read, queue doctor-name) | **88 passed, 3 warnings in 14.07s** — run through `_tools/amsdp_test_db_env.ps1` against `amsdp_test` |
| five frontend announcement / voice-pack suites | **79 tests, 79 pass, 0 fail, 0 skipped** |
| total | **227 executed, 227 passed** |
| revisions | `git rev-parse HEAD` = `19cd2e05f7d78d1c81ebced6a0015b4061830331`, ancestors `5c3bc3c`, `5cb2a52` |
| deployed revision, read-only SSH | host `/home/shomonrobie/amsdp` = `c251b6ee10609b3e859bb772c771d61ae0ba76eb`; `origin/hackathon-mvp` = `19cd2e0` — **7 commits behind** |

**Two environment facts corrected by this package.** *(a)* The test-database gate is now **operative**: a bare
`pytest` is refused with "reserved database" and names `_tools/amsdp_test_db_env.ps1`, so the DB-backed
announcement suites **executed** here — §113's report of them as unexecuted behind D-2 is superseded for these
suites. No database was created, migrated, seeded or dropped, and no credential was printed.
*(b)* The working tree is **not clean**: `frontend/` carries the owner's in-flight **public-website** work
(+12 / −48 across `AppShell.js`, `ui/Alert.js`, `lib/auth.js`, `pages/_app.js`, `pages/index.js`, plus untracked
`components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`, `styles/public.css`,
`tests/public-site.test.mjs` and three untracked programme documents). It was left byte-identical and unstaged
(§9, §14.2). *(c)* **The deployment is behind publication**: the Ubuntu host `~/amsdp` is at **`c251b6e`**
(O-P3A6-13) while `origin/hackathon-mvp` is **`19cd2e0`** — **7 commits behind**, so O-P3A6-14, O-P3A6-15 and
R-1 are published but **not deployed**. This package deployed nothing; deploying them is a §15 act and is
reported, not performed.

**Not done, deliberately.** No production code, schema, migration, seed, dependency, environment variable,
compose entry, credential, deployment, restart, container or volume change; no live announcement POST; no queue
transition or business-record write; the `transport` vocabulary untouched; nothing marked **ACCEPTED**.

**Grade (`.clinerules` §7).** Decision brief **complete**. Requirement **NOT IMPLEMENTED** · **NOT VERIFIED**
live · **NOT ACCEPTED**. 227 announcement tests green is a statement about the *existing* tree, not about R-2.

**Document and publication.** The analysis is recorded in
`docs/decisions/AMSDP_R2_Authoritative_Facility_Language_Decision_Brief_V1.0.md` (new, 390 lines / 28,264 bytes,
`docs/decisions/` per §11 — the established folder for owner-facing decision briefs; **created, not moved**, so
**no migration-manifest entry is due**), with Docs Index **Revision 160** and its `decisions/` row in the same
work package. Three files only, staged by explicit path and reviewed with `git diff --cached`: the new brief,
this section and that revision. The owner's public-website material and the stray repository-root artefact
`s -ExecutionPolicy RemoteSigned) ; …` are **not** part of this package. The commit SHA is recorded by the
follow-up documentation commit (§93 precedent), not invented here.

**Published as `aa64df74fd2c87d458070150fb23a1a1f1f02cba`** — `19cd2e0..aa64df7`, **3 files, 551 insertions /
0 deletions**, on `hackathon-mvp`, confirmed on both sides with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. No code, schema, seed, credential or deployment accompanied it.


## §115 — 2026-12-08 — R-2 implemented on the owner's O-1 approval: the organisation service signs the facility language, the queue service verifies and records it

**Owner decisions this section executes (2026-12-08).** **Q1 — O-1 approved.** **Q3 — approved:** new records carry
the authoritative language, historical rows stay client attestations, **no backfill**. **Q4 — approved:**
`delivery.js:107`'s `'en' : 'bn'` coercion stays out of scope. **Q2 — declined:** "do not pursue O-2 or add
infrastructure configuration". §114 costed the options; this section is the one that was built.

**The contract.** `GET /api/v1/orgs/{org_id}/announcement-pack` now answers a fifth field beside the four resolved
ones:

```json
{"language": "bn", "voice_packs": {...}, "sources": {...}, "warnings": [...],
 "language_attestation": "<signed assertion of `language`>"}
```

`iss="organization"`, `aud="queuing.announcement"`, `org`, `lang`, `iat`, `exp = iat + 900`. `PACK_SELECTION_FIELDS`
remains the four-field projection of `voice_pack_policy.resolve_config`; the assertion is added by the new
`published_pack_selection()` wrapper, so the policy layer is still the single decision and the *screen* route does not
carry the field. Minting writes nothing and emits no audit event.

**The recording.** `POST /api/v1/queue/{entry_id}/announcement` accepts `language_attestation`, verifies it **in the
order signature → `iss` → `aud` → `exp` → `lang ∈ LANGUAGES` → `org ==` the entry's organisation**, and records
`language = <verified lang>` or `""`. The tenant comes from the stored queue entry, never from the body. The claim's
own `language` is now *only* disclosed: `queue.announcement.requested` carries `language` (what was stored),
`language_claim` (the raw client value) **only when the two disagree**, and `language_attestation`
(`missing` | `expired` | `rejected` | `org_mismatch`) when nothing could be verified. Append-only; nothing rewritten;
no claim-to-record coercion survives anywhere in the path.

**The terminal.** `published-pack.js` gains `languageAttestation()` and reports `attestation` on every answer (`''`
whenever nothing was read, and **kept** across the fallbacks taken after the server answered);
`QueueAnnouncements.js` holds it beside the audible state; `pages/queue.js` maps it into `describe()`; `delivery.js`
sends it as `language_attestation`. **`delivery.js:107` is byte-unchanged** (Q4). Nothing on the terminal verifies or
mints anything — a structural test asserts that.

**The column (Q3).** `queue_announcement_deliveries.language` means *"the facility's language, as resolved by the
configuration owner, at claim time"*. **Pre-change rows are attestations and stay unchanged**; no backfill is approved
and none is possible (nothing records which terminal sent which value). No DDL: the column was, and remains,
`NOT NULL` text with `""` as "not known". The meaning change is recorded in the model docstring as brief §6 required.

**The cost, stated rather than hidden.** A terminal that sends no assertion now records `""` with
`language_attestation: "missing"` where it previously recorded its claim — including a queue page loaded from a cached
bundle before the next deployment. That is the decision, not a defect; reloading the page ends it.

**Executed evidence — real output observed in this session, not carried forward.**

| Check | Result |
|---|---|
| `tests/test_announcement_attestation.py` (new, pure) | **32 passed**, 1 warning (the test's own short forged key) |
| `tests/test_announcement_claim_language.py` (R-1 suite, §3 rewritten) | **11 passed** |
| seven backend announcement / voice modules | **176 passed**, 2 warnings, 4.22 s |
| `scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** |
| `cd frontend && npm test` (full) | **1014 tests, 1012 pass, 0 fail, 2 skipped**, 3.55 s |
| `node --test tests/queue-announcement-delivery.test.mjs tests/queue-announcement-facility-language.test.mjs` | **38 passed, 0 failed** |
| `pytest queuing/tests/test_queue.py --collect-only -q` | **103 collected** (collection is DB-free) |

**Not executed — and therefore not claimed.** The PostgreSQL-backed `queuing/tests/test_queue.py`, including the **9
new R-2 tests** (`TestAnnouncementLanguageAuthority`, `TestAnnouncementLanguageClaimVocabulary`), is **written and
collected but never executed**: `_tools/amsdp_test_db_env.ps1` could not reach the host — `ssh` exited **255** reading
`/home/shomonrobie/amsdp/.env` — so there was no credential, no `AMSDP_DATABASE_URL` and no `amsdp_test` session
(§13.3, §13.6). The mandatory negative control (raw `language: "en"`, no assertion, `bn` facility must not store `en`)
is executed in its pure form and unexecuted at route level. No live claim, no queue transition, no browser run.

**Test supersessions, listed so they can be reviewed.** R-1's §3 pinned `announcement_language(claimed_language)` —
"the claim is validated into the record". The owner's decision replaced that rule, so those three functions were
replaced by four that pin the new one **and assert the old coercion is absent**; `APPROVED_FIELDS` in the pack-read
suite became five fields while `PACK_SELECTION_FIELDS` stayed four; `test_claim_records_scope_and_voice_selection` now
supplies a minted assertion; the frontend claim-body `deepEqual` gained the new key. No assertion was deleted without a
replacement that fails if the decision is reverted.

**Not done, deliberately.** No migration, schema, seed, reset, drop or volume work; no dependency, image, `.env`,
credential, compose or host change (both images already copy `common/` and already require `pyjwt>=2.8.0`); the
`transport` vocabulary untouched; no live announcement; **no deployment** — §15.4's safeguard **C** (a verified backup)
needs the same SSH transport that failed, so §15 says *do not deploy*, and the host remains where it was; nothing
marked **ACCEPTED**.

**Grade (`.clinerules` §7).** **IMPLEMENTED** · **TESTED** for the pure, structural and frontend surfaces ·
**NOT VERIFIED** live · **NOT ACCEPTED**.

**Documents.** The implementation report is
`docs/implementation/AMSDP_R2_Authoritative_Facility_Language_Implementation_Report_V1.0.md` (new — `docs/implementation/`
per §11; **created, not moved**, so no migration-manifest entry is due), with Docs Index **Revision 161**.

**Published as `f9b74fe1c4fe44207e020f5ae19e58ba309489ab`** — `9a4eba2..f9b74fe`, **18 files, 1,469 insertions /
61 deletions**, on `hackathon-mvp`, confirmed on both sides with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The owner's in-flight public-website work and the stray repository-root artefact
were **not** staged, and remain byte-identical in the working tree. The follow-up documentation commit adds this
sentence, because a commit cannot cite itself.


## §116 — 2026-12-08 — O-P3A6-16: deployment readiness and O-1 route verification (nine route tests executed; nothing deployed)

**The wound this closes.** §115 ended with the nine PostgreSQL-backed R-2 route tests **written, collected and never
executed**, because `_tools/amsdp_test_db_env.ps1` could not read the host's `.env` — `ssh` exited **255** — so there was
no credential, no `AMSDP_DATABASE_URL` and no `amsdp_test` session. That sentence is now superseded by observed output.

**1 — The SSH failure does not reproduce.** Eleven invocations today, all `BatchMode=yes -o ConnectTimeout=10`, all exit
**0**: `ping` 2/2 (0 % loss, 13/56 ms), TCP 22 accepts, `ssh … true` → 0, `ssh -v` → `Connection established.` with
`identity file …/id_ed25519 type 3`, `'echo stdin-ok' | ssh … 'bash -s'` → `stdin-ok` (the exact mechanism
`amsdp_test_db_env.ps1:103` uses), `.env` present with **one** `POSTGRES_PASSWORD=` line, and the guard script itself
dot-sourced three times. **The 255 is not root-caused** — no stderr survived that session, and this section will not
invent one; it is recorded as a transient, non-persistent client-side exit, with the read-only diagnostic order
(`ping` → port 22 → `ssh … true` → procedure) now written down so a single 255 is retried before it is believed.
No key, credential, firewall rule or host configuration was read into a file, changed or repaired — the task forbade it
and nothing needed repair.

**2 — The route tests executed.** `amsdp_test` on `192.168.68.108:5433`, at alembic revision `d1a4c7e92b38`, reached
through the **existing guard**: the script's name contract (`amsdp*_test`; `amsdp`/`amsdp_demo`/`postgres`/templates
refused before a credential is fetched), the in-connection `current_database()` proof (`-Verify` printed
`connected database = amsdp_test`), and `backend/conftest.py`'s three-key session refusal plus run lock. The password was
read over SSH into a process variable and never printed, logged, passed as an argument or written to a file.

| Run | Result |
|---|---|
| `pytest queuing/tests/test_queue.py -k AnnouncementLanguage -v` | **9 passed**, 94 deselected, 40.38 s |
| `pytest … -k "test_a_claim_with_no_assertion_records_nothing" -v` (the negative control, isolated) | **1 passed**, 102 deselected, 4.22 s |
| `pytest queuing/tests/test_queue.py -k Announcement -q` (R-1 + R-2 + audit) | **23 passed**, 80 deselected, 84.81 s |

The negative control is the one that makes O-1 tested rather than asserted: a terminal posting `language: "en"` at a
**Bangla** facility with **no** assertion gets `201`, the row records `""`, the audit records `language == ""` and
`language_attestation == "missing"`, and the claim is disclosed only as `language_claim == "en"`. Pre-R-2 code would have
written `"en"`. The 23-test run also shows **R-1's behaviour intact under R-2** at route level (completion only after
final playback, each outcome distinguished, unknown outcomes rejected, idempotent repeats, tenant-scoped outcomes, an
announcement failure cannot block the queue).

**3 — The three revisions.** Windows `HEAD` **`8cb90b50fa4974b13b9ac5dc4871a6bc082a686c`** = `git ls-remote origin
hackathon-mvp` (identical). Host `/home/shomonrobie/amsdp`: branch `hackathon-mvp`, HEAD
**`c251b6ee10609b3e859bb772c771d61ae0ba76eb`** (O-P3A6-13), tracked tree clean, **empty** stash list, only the three known
host-only **untracked** paths, and `merge-base --is-ancestor c251b6e 8cb90b5` → **true**. A clean fast-forward, **12
commits / 30 files / +6,026 −61 behind**.

**4 — The deployment is three work packages, not one.** Because the host has not been reconciled since before R-1, the
pending range carries **O-P3A6-14 R-1** (`439eaf5`), **O-P3A6-15** (`399d706`, `5cb2a52`) and **R-2** (`f9b74fe`,
`8cb90b5`) — so §115's "not deployed" was never the whole gap. `git diff --name-only c251b6e 8cb90b5 -- backend/alembic`
is **empty** and no seed script appears in the file list: **no migration and no seed is pending**, and the host's
`d1a4c7e92b38` is the revision the deployed code expects.

**5 — The deployment dependency, inspected.** R-2's production change lands in `backend/common/`, which every backend
image `COPY`s (`queuing/Dockerfile:6`, `organization/Dockerfile:6`, and the other six). `_tools/amsdp_rebuild.sh` says
it plainly: *"backend/common/ is copied into ALL eight backend images, so a change there must rebuild all eight."* The
affected set is therefore **nine images** — eight backends + `frontend` (whose `Dockerfile:6` runs `npm run build`, so a
JS change is not live without a rebuild) — and `db` **never**. Naming only `organization queuing frontend` would ship
seven stale images. `pyjwt>=2.8.0` is already pinned in both services, so **no dependency and no image dependency change**
is needed; no commit in the range touches `docker-compose.yml`, `.env`, a Dockerfile or a requirements file.

**6 — The coupling that could fail silently, proved to hold.** The organisation service signs the assertion; the queue
service verifies it with the platform secret. A divergent secret would make **every** announcement record `""` with
`language_attestation: "rejected"` while every health check stayed green. `docker-compose.yml:27`'s `&backend-env` anchor
carries one `AMSDP_JWT_SECRET`, taken whole by `organization` (line 81) and `queuing` (153). Proved on the running host
**without printing the secret** — `printenv AMSDP_JWT_SECRET | sha256sum | cut -c1-16` in both containers →
`4d8a3c0136e3f50c` and `4d8a3c0136e3f50c`: identical.

**7 — Backup requirement, inspected.** `_tools/pg_backup.sh` defaults to container **`amsdp-db-1`**, which *is* the
host's container name, dumps `amsdp` with the `postgres:16-alpine` container's own `pg_dump`, and today's archive
(`backups/amsdp_amsdp_20261208-111612.sql.gz`, **1,810,927 bytes**) passes `gzip -t`. `/home/shomonrobie/amsdp-backups`
exists **outside** the working tree. The safeguard is not waived for "no DDL": R-2 changes what an existing column
*receives*, which a redeployed old image cannot undo for rows already written.

**8 — Nothing was deployed.** No build, rebuild, restart or recreate; no image tag; no host `git merge`; no migration,
seed, reset, restore or drop; no `.env`, credential, key, firewall or host-configuration change. §15.4 C is now
satisfiable in principle, but this package's mandate was the checklist, and the checklist is what it produced:
`docs/deployment/AMSDP_O_P3A6_16_Deployment_Readiness_and_O1_Route_Verification_V1.0.md` §7, steps **A–F** with explicit
stop conditions. It also states the boundary honestly: a **live** R-2 claim writes a queue entry, a delivery row and an
audit event on the demo database, i.e. live business records under §15.3, so the deployment may be verified *read-only*
(the fifth pack field, the token's `iss`/`aud`/900 s TTL) without separate approval, while the claim-side live proof
needs one.

**Not done, deliberately.** No deployment; no live claim; no browser run; no workstation `npm run build` (it would compile
the owner's uncommitted public-site work into an irrelevant result); no live pack `GET` (the host does not yet run the
code that emits the fifth field, so it would prove nothing today); no root cause invented for the 255. The owner's
in-flight `frontend/` work and the stray root artefact stay **unstaged**.

**Grade (`.clinerules` §7).** **IMPLEMENTED** (§115, unchanged) · **TESTED** — nine route tests + the negative control +
a 23-test regression, all executed on PostgreSQL · **readiness VERIFIED** by independent artefacts (commits, ancestry,
container health, shared-secret digest, backup readability, untracked-file safety) · **NOT VERIFIED live** · **NOT
DEPLOYED** · **NOT ACCEPTED**.

**Documents.** The new deployment-readiness document is in `docs/deployment/` (§11, subject match; **created, not
moved**, so no migration-manifest entry is due; a filename collision was checked first and none existed), with Docs Index
**Revision 162**.

**Publication.** Staged by explicit path and reviewed with `git diff --cached` - **three files, +586 / -0, nothing
else**; the owner's in-flight `frontend/` work, the stray root artefact and three untracked owner documents stayed
unstaged. Published as **`158566b27f02cbb090e82696b4d829f16d3ad189`** (`8cb90b5..158566b`), confirmed with
`git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up documentation commit adds this sentence,
because a commit cannot cite itself.

## §117 — 2026-12-08 — O-P3A6-17 (label collision recorded): the pending range deployed to the Ubuntu host, and the O-1 contract verified live read-only (17/17 API, 18/18 browser)

**What this entry records.** §116 produced a checklist and deployed nothing. This entry executes it: the pending
range `c251b6e..ab94dc4` — **R-1**, **O-P3A6-15 / D-3** and **R-2** plus their documentation — is now running on
`192.168.68.108`, and the O-1 announcement contract and the voice-pack screen were verified against the live
deployment **without writing a business record**.

**0 — A label collision, stated not smoothed over.** The owner commissioned this work as **O-P3A6-17**, and this
register's own risk table (line 8506) already assigns that label to the **>60-clip terminal disclosure gap**.
This entry uses the label it was given, states that **the >60-clip gap is untouched** by any of this work, and
raises the collision as open item **O-1** for the Product Owner to ratify or renumber. No finding below depends on
the resolution.

**1 — The source, and the tree it was not taken from.** Windows `HEAD` **`ab94dc46449c995fccb5416e46b3041e77a0e4d8`**
= `git ls-remote origin hackathon-mvp`. The Windows working tree is **not clean** — it carries the owner's in-flight
public-website work (`pages/login.js`, `pages/public/`, `components/public/`, `lib/public/`, `styles/public.css`,
`tests/public-site.test.mjs`, modified `lib/auth.js`, `pages/index.js`, `components/AppShell.js`,
`components/ui/Alert.js`, `pages/_app.js`) — and **none of it was staged, committed or deployed**. The host received
the committed tree only, which is why the session contract was re-checked with `git grep … ab94dc4` rather than read
from the working copy (deviation **D-4** in the new record).

**2 — Host reconciliation, fast-forward only.** Host `c251b6ee…` → **`ab94dc46449c995fccb5416e46b3041e77a0e4d8`**,
read **on the host**. Transport was a **Git bundle** over the existing SSH access with the bundle hash compared on
both sides (deviation **D-1**; §15.4 B describes a fetch, the deployed object is identical). `git merge --ff-only`,
14 commits, **no Alembic file in the range**, and the three host-only untracked paths
(`AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
`AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`) **still present afterwards**.
No `reset --hard`, no `clean`, no rebase, no force-push.

**3 — Backup before anything changed.** `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261208-180434.sql.gz`,
**1,814,911 bytes**, `gzip -t` **OK**, SHA-256 `4f9e054b…589e1fbe`, **outside** the working tree. Target identity
confirmed as `amsdp` first. No secret, password or connection string was printed, copied into a file or committed.

**4 — Nine images, nine services, and `db` never.** Builds 18:07:58–18:10:15 (`ce8b1ec17f3a`, `7ec25b217fc1`,
`202d08fcd1a5`, `8391ec15fdf3`, `0b9308d3ff8e`, `d7d426d44018`, `749c951f765b`, `2fb3564d1576`, `984659ad8a0d`), then a
**targeted Compose recreate with `--no-deps`** naming only those nine. `amsdp-db-1` was **not recreated** — it is
still the container started **2026-12-03T09:01:15Z**. No migration, no seed, no cleanup, no `.env`, credential, key
or firewall change, no volume operation. Ten containers healthy, **0 restarts**.


**5 — The O-1 contract, live and read-only: 17/17.** Anonymous pack `GET` → **401**; `queue.view` caller → **200**;
exactly the five O-1 fields (`language`, `language_attestation`, `sources`, `voice_packs`, `warnings`), no catalogue
or history leak; resolved `bn` with a 3-segment 239-character attestation; `sources {"bn":"none","en":"none"}`;
warnings `no_voice_pack` **per language** with `source: builtin`; config screen `200` for `org_admin`, **403** for
`receptionist`, **404** non-disclosing for a foreign org. **The environment is provably all-default** — 0 of 421
organizations carry a `language` override, 0 `announcement_platform_config` rows, 0 `voice_packs` — so the resolved
`bn` is the built-in default reached through the real precedence chain, not a configuration written to make a test
pass.

**6 — The voice-pack screen in a real browser: 18/18, with writes aborted.** Playwright's route handler **aborts and
counts** every non-`GET`/`HEAD`/`OPTIONS` request, so read-only was enforced rather than promised: `blocked: []` in
every run. `org_admin` gets the upload tab, every documented form field, the role/digit completeness panel, a clip
verdict, stable validation codes (`pack:invalid_id`, `pack:missing_voice_name`, …) and a **disabled** submit;
`receptionist` gets **0** tabs, no form, no library. **The operator UI locale does not move the announcement
language**: `en` → `bn`, `bn` → `bn`, both reads attested — the deployed proof of what R-2 exists to guarantee.

**7 — Database: same revision, every change accounted for.** `alembic_version` **`d1a4c7e92b38`** (unchanged);
`login_attempts` **0**; every business table identical. `audit_events` moved **21170 → 21174**, and the four rows are
`request.denied` produced by the probe's own deliberate refusal checks across two runs — **21 170 before / 4 after**
split at the deployment instant. Two of them target a foreign org whose id the denial record itself stores as
`{redacted}`. `.clinerules` §3 requires denials to be recorded, so these rows are left in place; they are the
append-only history of a fail-closed test, not a data change.

**Deviations that were not smoothed over.** The **first browser run failed** (the probe seeded `amsdp_token` +
`locale` but not `amsdp_user`, so the page guard saw no identity), and a second assertion was simply wrong — demanding
the library heading for a role that is legitimately refused it. Both are in the record (D-2), because a probe that
never failed is a probe nobody checked. **D-3**: `/settings/voice-packs` is **404** at this revision; the screen is
`/voice-packs`. **D-5**: a zero-byte writability probe was created and deleted in the pack root (0 files, no pack, no
owner file); it is the only write this package made to persistent storage.

**Grade (`.clinerules` §7).** **DEPLOYED and VERIFIED** — deployed SHA read on the host, ten containers healthy with
0 restarts, 17/17 API and 18/18 browser checks, unchanged alembic revision, unchanged business counts.
**NOT VERIFIED**: a live announcement actually playing with the resolved voice, and a real voice-pack upload — both
write business records and need their own approval under §15.3. **NOT ACCEPTED**.

**Still needs its own approval (§15.3), untouched here:** any migration or seed; any business-record create/edit/
delete; retiring the stray Uttara branch; the proposed D-PICK-1 status change; a real voice-pack upload; a live
announcement; any `.env`, credential or SSH change; any volume operation.

**Documents.** New record at
`docs/deployment/AMSDP_O_P3A6_17_Range_Deployment_and_Live_Verification_Record_V1.0.md` (§11 subject match,
**created not moved**, filename collision checked first — none existed, so no migration-manifest entry is due), with
Docs Index **Revision 163**. Open items **O-1** (label collision), **O-2** (probe JSON lives in gitignored `var/op17/`,
not in the repository), **O-3** (`/ready` is not a route; Compose healthchecks use `/health`).

**Publication.** Staged by explicit path and reviewed with `git diff --cached`: **three files, +570 / −0, nothing
else** — the new record, Docs Index Revision 163 and this entry. Published as
**`bdeda9c690f0312a7ef15b3ae9f341bdcecdcfa2`** (`ab94dc4..bdeda9c`), confirmed with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The owner's in-flight `frontend/` work, the stray root artefact and the three
untracked owner documents stayed **unstaged**. This follow-up commit adds the SHA, because a commit cannot cite
itself.

---

## §118 — 2026-12-08 — O-P3A6-22: a booking lands in the branch whose slot was on screen

**Task and authority.** The owner reported that a booking made on the appointment screen landed in a branch
other than the one whose availability was displayed, and that the grid offered times the displayed branch
never published. The work was commissioned under the label `O-P3A6-18`; that label is **already assigned**
(§108, line 8507 — the client-attested voice-pack delivery row) and `O-P3A6-1…O-P3A6-21` are in use, so the
package is published as **`O-P3A6-22`** and the collision is disclosed rather than smoothed over (**D-2**).
Constraints carried into the work: keep the Q4 `appointment.book_cross_branch` grant working, keep locale
reactivity on the voice-pack screen, and never let the request body decide the principal's tenancy
(`.clinerules` §3).

**What was wrong, and where.** Two independent fallbacks produced the same wrong outcome, so fixing either
alone would have left the defect reachable. (1) `frontend/lib/calendar/grid.js` merged every readable
schedule into one cell per start time, keeping only `doctor_id` — a cell was an anonymous time with no way to
say which branch published it. (2) `frontend/pages/appointments.js` built its doctor list from
`getActiveBranch()` and, when the branch-scoped answer came back **empty**, replaced it with every doctor.
(3) `backend/appointment/main.py` resolved the branch from `auth.branch_id` and then fell back to *any*
reachable branch's schedule for that doctor, so the write landed wherever a schedule happened to exist.

**What was changed.** A new optional `branch_id` on the create payload, treated as a *request*: tenant
membership is checked first (`branch_in_organization` — first, because `branch_accessible` answers `True` for
an `org_admin` without looking at the tenant at all), then the booking authority (`_may_book_branch`); both
answer the same non-disclosing `404 "branch not found"`. Naming a branch makes the resolution **strict**
(`strict_branch=bool(requested_branch)`): the cross-branch fallback loop is skipped and "nothing published
there" raises `422 doctor_not_at_branch: … pick another doctor or branch` instead of guessing. The grid now
stamps each cell with `branch_id`/`schedule_id`/`branch_ids`, the page scopes its schedules, doctors and POST
body to the branch it is showing, and the screen sends that branch with the booking. A caller that names **no**
branch keeps the pre-feature resolution exactly — that is the Q4 path and it is deliberate, not an oversight.

| Evidence | Result |
|---|---|
| Dedicated test database proven from inside the connection | `connected database = amsdp_test; alembic revision = d1a4c7e92b38` (`_tools/amsdp_test_db_env.ps1 -Verify`); `amsdp` never touched |
| Backend, three modules | **22 passed**, 3 warnings, **34.93 s**, exit 0 (10 AST contract + 7 behavioural HTTP/SQL + 5 Q4 regression) |
| Frontend, full suite | **1029 tests · 1027 pass · 0 fail · 2 skipped**, 3 857 ms, exit 0 |
| Frontend, the 15 new tests only | **15 · 15 pass · 0 fail**, 112 ms, exit 0 |
| `npm run build` | `✓ Compiled successfully`, full route table, no compile error |
| Label rename | 21 comment occurrences `O-P3A6-18` → `O-P3A6-22`; **0** left in this package's files; `git diff --numstat` unchanged, so comments only; both suites re-run after the rename |
| Schema | **no** migration, no DDL, no seed, no reset; Alembic revision unchanged before and after |

**Deviations.** **D-1** — `frontend/components/AppShell.js` carries one hunk of this work (the shell reading
`useLocale()` instead of its own `useState` copy) and is **not committed here**, because the same file carries
the owner's in-flight public-site hunks and §14.2 forbids committing unrelated work. Import closure holds
without it: `setLocale` still notifies, every page that renders `t()` subscribes itself, and the HEAD shell
keeps its own copy. **D-2** — the label collision above; 21 comment occurrences were renamed *before*
publication and both suites were re-run afterwards, so every recorded run is post-rename. **D-3** — no browser
run was performed; the rendered click→POST behaviour is **NOT VERIFIED**. **D-4** — only the affected backend
modules plus the Q4 regression module were executed (22 tests); the full collection was not run here and is
reported as unexecuted, not as passing. **D-5** — `npm run build` ran against the working tree, which also
holds the owner's in-flight frontend work, so it proves the tree compiles, not the subset alone. **D-6** — the
SHA is added by a second documentation-only commit.

**Open items.** **O-1** — ratify `O-P3A6-22` or renumber it (owner). **O-2** — the shell subscription rides
with the owner's public-site commit. **O-3** — the browser run (switch branch, click a cell, watch the POST
carry that branch, see the refusal in the operator's language). **O-4** — deploy the published revision; §15
authorises it and no migration is required. **O-5** — a caller that names no branch keeps the old cross-branch
resolution; making it strict would reverse **Q4** and is an owner decision, not a defect fix. **O-6** — the
locale listener set is module-level, so dev fast-refresh could hold a stale listener until unmount; only a
browser run proves the dev behaviour.

**Documents.** New record at
`docs/implementation/AMSDP_O_P3A6_22_Branch_Scoped_Booking_Implementation_Report_V1.0.md` (§11 subject match,
**created not moved**; the filename was checked for collision first — none existed, so no migration-manifest
entry is due), with Docs Index **Revision 164** and one new `implementation/` row.

**Publication.** Staged by explicit path and reviewed with `git diff --cached` (§14.1 steps 4–6): **15 files,
+1252 / −31, nothing else**. Published as **`338572c900f636e44f8980370879fcbdba384ea4`**
(`1a62a2e..338572c`), confirmed with `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`, which
return the same SHA. The owner's in-flight public-site work stayed **unstaged**:
`frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`, `frontend/lib/auth.js`,
`frontend/pages/_app.js`, `frontend/pages/index.js`, `frontend/pages/login.js`, `frontend/pages/public/`,
`frontend/lib/public/`, `frontend/components/public/`, `frontend/styles/public.css`,
`frontend/tests/public-site.test.mjs`, and the three untracked owner documents under `docs/`. Two abandoned
`npx eslint` processes — started before it was established that the repository has no lint gate — were stopped
and their scratch output deleted rather than committed. This follow-up documentation-only commit adds the SHA,
because a commit cannot cite itself.

**Publication trail.** `338572c` — the work package itself, 15 files, +1252 / −31 → `afde73c` — the SHA and
push evidence recorded here and in Docs Index Revision 164 → `cfe6b41` — six blank lines trimmed from the
report, cosmetic only. This closing paragraph is added by the last documentation-only commit of the package,
whose own SHA is `git log -1`; commits after it are housekeeping and are not enumerated here.
**Deployment — 2026-12-09 (`.clinerules` §15, runbook Amendment A-2 §14).** Routine application deployment under
standing authority: **no migration, no seed, no reset, no `.env` or credential change, no volume or network
operation**, and `db` was neither rebuilt nor restarted.

| Safeguard | Evidence |
|---|---|
| **A — source** | Windows `hackathon-mvp`, `HEAD = 1c2941b` = `git ls-remote origin hackathon-mvp`; 14 working-tree entries, all the owner's public-site work, **not deployed** |
| **B — host reconciled fast-forward only** | host `ab94dc4` → **`1c2941b`**; `git stash list` empty; the three host-only untracked paths (`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`) still untracked and untouched |
| **Transport** | the host **cannot fetch from GitHub** — `git@github.com: Permission denied (publickey)` while DNS resolves, `https://github.com` answers **200** and TCP 22 is reachable, so this is a **missing deploy key, not an outage**. The recorded bundle procedure was used: `git bundle create … ab94dc4..hackathon-mvp` → **57 287 B**, `git bundle verify` clean on both ends, `scp` to `/tmp/p3a622.bundle`, `git fetch /tmp/p3a622.bundle hackathon-mvp:refs/remotes/origin/hackathon-mvp` → `ab94dc4..1c2941b`, then `git merge --ff-only` |
| **C — backup** | identity `current_database() = amsdp`; `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261209-105154.sql.gz`, **1 818 029 B** (10 031 649 raw, 81.9 %), `gzip -t` **OK**, SHA-256 **`e5ed8b2bf0718a01f538bbf405979f54f95a3d840994537ac92c3b3e9eea3069`**, directory mode `700`, **outside** the working tree |
| **D — deploy** | affected set taken from the published diff: **`appointment` + `frontend` only**; images tagged `amsdp-appointment:pre-1c2941b` and `amsdp-frontend:pre-1c2941b` **first**; `_tools/amsdp_rebuild.sh appointment frontend` → build + `up -d --no-deps` → "every service is ready" |
| **E — verify** | host `git rev-parse HEAD = 1c2941b`; all **ten** services `running/healthy`, **0 restarts**; `amsdp-appointment-1` and `amsdp-frontend-1` started `2026-12-09T04:55:59Z` while `amsdp-db-1` still dates from `2026-12-03T09:01:15Z`; **code present in the images** — `doctor_not_at_branch` × **2** in `/app/main.py`, and the new caption inside `/app/.next/static/chunks/pages/_app-f9284d83770d7277.js` (built `04:54`); ports 8110–8117 and 3100 all **200**; `api/v1/appointments/list` without a token **401**; logs **0** tracebacks (appointment) and **0** errors (frontend); Alembic **`d1a4c7e92b38`**, unchanged |
| **No data written** | organizations **421**, branches **268**, patients **2 994**, appointments **2 390**, audit_events **21 200**, doctor_branches **15** — identical before and after; the rebuild script runs no seed and no API call was made that could write |
| **F — rollback** | not needed; the `pre-1c2941b` image tags are kept as the rollback target |

**A measurement trap, disclosed.** An early probe printed `HEAD=1c2941b` as the *host's* revision; it was not. The
sample sat inside a PowerShell double-quoted string, so `$(git rev-parse HEAD)` ran **on Windows** — the `wc` failure
printing beside it was the tell. The host was established at `ab94dc4` by `git reflog` and by re-reading it with no
substitution in the command. Every host read in the table above was taken that way.

**Scratch.** The local bundle and `/tmp/p3a622.bundle` were deleted on both ends; the build log remains at
`/tmp/p3a622_rebuild.log` on the host, outside the repository.

**Grade after this deployment: IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT ACCEPTED.**
The deployed artefact is confirmed by independent reads; the **rendered** click→POST behaviour is not, so **O-3**
remains the only gap between this and a browser `VERIFIED`. **O-4** (deploy) is **closed**. New **O-7** — the host has
no GitHub credential, so every deployment needs the bundle transport; that is an owner decision (read-only deploy key,
or record the bundle as the normal path) rather than something to re-discover each time.






---

## §119 — 2026-12-09 — O-P3A6-23: duplicate appointments, the Week view, the voice-pack default and the workflow document

**Task and authority.** Four workstreams were commissioned: (A) prevent unintended duplicate
appointments for the same doctor/branch/date/slot, (B) fix the calendar Week view's date range and
default time positioning, (C) make the PO-approved voice pack the resolver default, (D) author an
appointment→consultation Mermaid workflow document. The work was commissioned under the label
`O-P3A6-19`, which is **already assigned** (line 8523 of this register, the unapplied public-CSS
fix), and `O-P3A6-1…O-P3A6-22` are in use, so the package is published as **`O-P3A6-23`** and the
collision is disclosed (**D-1**) rather than smoothed over. Constraints carried in: code, tests and
docs only — no deploy, no rebuild, no migration, no seed, no database write, no voice-pack lifecycle
action, no live configuration change, no acceptance claim.

**What was found.** Workstream A's premise needed correcting before any code: the capacity rule is
already implemented in **two** layers — `_guard_slot` charges a booking to the slot **window**,
`_lock_doctor` serialises count-then-insert, and `slot_allocations` holds
`UNIQUE (doctor, date, slot_key, seat_number)` — and Option A ("one appointment per slot") was
explicitly **rejected** by owner decision **Q2**
(`AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` §3.2). So no capacity rule was
invented. The real defect was on the **client**: `grid.js::slotOf` keys an appointment by the minute
it was typed at, so `slotsForBooking` counted a 09:07 booking against a `'09:07'` key that no slot
button has, while the 09:00 button and the server both charge the 09:00 window. A full slot could
therefore be offered as free, and on a capacity-N slot (the seed has one: doctor `demo-dr-006`,
19:00–23:00, `max_patients: 2`) the same window could be booked more times than the operator believed
it held. Workstream B found two real defects: the grid had **no default scroll position at all** (it
opened on the earliest row — 02:45 in the demo data), and `WEEK_START = 6` (**Saturday**) contradicted
the same component's `WEEKEND_DAYS = [5, 6]`, so a closed day sat in the first column and the Fri/Sat
weekend was split across two different weeks. Workstream C found that the resolver's third step is a
deliberate **`no_voice_pack`**, that the platform default is one configuration row with no seeded
pack, and that making an approved pack the default is therefore a **business-data change** requiring
§15.3 approval — **not implemented**.

**What was changed.** `frontend/lib/calendar/grid.js` (+136 −11): `WEEK_START` 6 → 0 (Sunday); new
`slotWindowOf` (the read-side twin of `common/slots.py::slot_for`) and `slotKeyOf` (the window an
appointment is charged to, falling back to its own time outside published hours); `capacityFor` now
delegates to `slotWindowOf`; `bucketAppointments` takes an optional `{ schedules }` and is unchanged
without it; `gridTimes` stops adding a row for a minute a published window already holds; new
`focusTime` (now → first published hour → `DEFAULT_OPEN` → first row).
`frontend/components/AppointmentCalendar.js` (+30 −3): window-aware bucketing, a `wrapRef` effect
keyed on the visible range that scrolls to `focusTime`'s row, and `data-time` on every gutter cell.
`frontend/pages/appointments.js` (+29 −7): `slotsForBooking` and `preferredDoctor` count by
`slotKeyOf`. Tests: `calendar-grid.test.mjs` (+99 −11, four new tests, the week-start test rewritten),
`calendar-render.test.mjs` (+4 −1, the row helper reads `data-time` instead of scraping a style
declaration), `appointments-calendar-integration.test.mjs` (+4 −1, `slotKeyOf` replaces `slotOf` in
the required-import list). **No backend file, schema, migration, dependency or configuration
changed.** New documents:
`docs/architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md` (14,388 B / 266 lines,
workstream D — **now 18,600 B / 353 lines** after O-P3A6-24 added the technical sequence diagram
and corrected the `IN_QUEUE` claim; see §120) and
`docs/implementation/AMSDP_O_P3A6_23_Appointment_Duplicates_Calendar_and_Workflow_Implementation_Report_V1.0.md`
(21,313 B / 256 lines — **measured 21,776 B / 260 lines** at the time of §120; the four extra
lines are the §119 publish-note and SHA-record insertions, so the two figures above are
preserved as the size at publication and not rewritten).

| Evidence | Result |
|---|---|
| Calendar model, the module that holds every decision | `node --test tests/calendar-grid.test.mjs` → **22 tests · 22 pass · 0 fail**, 408 ms |
| Calendar render + integration + booking feedback + branch scope | **39 tests · 39 pass · 0 fail** |
| Whole frontend suite | **1033 tests · 1031 pass · 0 fail · 2 skipped**, 5 375 ms, **exit 0** (log `var/uiprobe/fe-suite.log`) — §118 recorded **1029 / 1027 / 0 / 2**, so the delta is **+4**, the four new grid tests |
| Production build | `npm run build` → **compiled, full route table, exit 0** (log `var/uiprobe/fe-build.log`) |
| Schema | **no** migration, DDL, seed or reset; no database connection was opened; `alembic_version` untouched |
| Backend suite | **UNRUN** — no backend file changed; reported as unexecuted, not as passing |

**Deviations.** **D-1** — the label collision above. **D-2** — three test files were edited, not only
source: two assertions encoded the Saturday-start week and one required `slotOf` to be imported by
the page; the test count rose by four and no assertion was deleted to turn a red green. **D-3** —
`calendar-render.test.mjs`'s row helper had been scraping `font-variant-numeric` out of an inline
style and broke immediately when `data-time` was added (three reds); it now reads the attribute the
component deliberately publishes. **D-4** — **workstream C was not implemented** (report §5): the act
required is a write to the platform announcement-configuration row, which §15.3 reserves for explicit
approval, and the approved pack's identity could not be read without the Ubuntu database. A
resolver-side "newest published pack" fallback was considered and **rejected** — it would contradict
the documented `no_voice_pack` rule. **D-5** — no browser run and no backend run; the suite and the
build are the whole executed evidence, so the scroll offset, the Sun…Sat band and the "full" badge are
**NOT VERIFIED**. **D-6** — `WEEK_START` is a behaviour change (it changes what "this week" means); the
evidence is the internal contradiction with `WEEKEND_DAYS` and the absence of any owner rule naming a
week start, so it is raised for ratification rather than presented as a closed defect. **D-7** — the
suite total describes the working tree, which also carries the owner's in-flight public-site work and
its untracked `public-site.test.mjs`; the package-specific figures are the 22 and the 39.

**Open items.** **O-1** — the same patient may hold two seats in one capacity-N window; the existing
capacity tests book the same patient into one slot deliberately, so refusing it is a **rule** the
owner must state (report §2.1 A-9). **O-1a** — ratify `O-P3A6-23` or renumber. **O-2** — browser run
(open the calendar, confirm it lands on the clinic hour, page a week, confirm Sun…Sat, confirm a 09:07
booking makes 09:00 read "full"). **O-3** — ratify the Sunday week start. **O-4** — workstream C:
supply the approved pack (id, version, language, status, approval reference) and authorise the
platform-default write. **O-5** — should the demo seed keep `max_patients: 2` on the 15-minute evening
window? It is legitimate under Q2, but it is what makes a "duplicate" appear in the demo. **O-6** —
`IN_QUEUE` is reachable (`CHECKED_IN → IN_QUEUE`) but no reviewed path writes it;
`check_in_appointment` leaves the appointment at `CHECKED_IN` while creating the queue entry. **O-7** —
publish, and deploy per §15; no migration is required.

**Published.** Commit **`4f5ec7b7635b280b1e3202b7b904381fb15dd15f`** on `hackathon-mvp`
(`5c2cbc1..4f5ec7b`), verified on the remote with `git ls-remote origin hackathon-mvp` returning the
same SHA. Ten files: six under `frontend/`, two new documents, this section and Docs Index
Revision 165. The owner's in-flight public-site work (`AppShell.js`, `Alert.js`, `auth.js`, `_app.js`,
`index.js`, `login.js`, `components/public/`, `lib/public/`, `styles/public.css`,
`tests/public-site.test.mjs`) and the three untracked owner documents were **not** staged. **Not
deployed** — §15 authorises deployment but none was performed, and nothing here requires a
migration.

## §120 — 2026-12-09 — O-P3A6-24 (label collision recorded): the queue-settings screen corrected, appointment exclusivity re-established as capacity-N, the calendar's timezone gap reported, and the workflow document given its sequence diagram

**0 — A label collision, stated not smoothed over.** The owner commissioned this work as
**`O-P3A6-19`**, and that label was **already assigned** (line 8523 of this register — the unapplied
public-CSS fix). `O-P3A6-20`, `-21`, `-22` and `-23` are also in use, so the package publishes as
**`O-P3A6-24`**. This is the third collision in four packages; the identifier space, not the
discipline, needs the owner's attention (**O-1** in the report).

**1 — What the task asked for, and what each workstream became.**

| Task workstream | Outcome |
|---|---|
| A — Queue Settings UX (8 findings) | **IMPLEMENTED AND TESTED** — five frontend files, 19 new tests |
| B — appointment slot exclusivity | **INVESTIGATED — no change required**: the rule is capacity-N and already enforced in two layers; the client half shipped in `O-P3A6-23` |
| C — calendar Week defaults | **IMPLEMENTED in `O-P3A6-23` · NEW GAP IDENTIFIED** (browser timezone vs organization timezone) |
| D — approved voice pack as resolver default | **INVESTIGATED — BLOCKED**: the approved pack cannot be named from the repository, and the act is prohibited by the task |
| E — Mermaid end-to-end workflow | **DOCUMENTED** — a fifth diagram (sequence) added, and a wrong claim in the document corrected |
| F — controlled Ubuntu deployment | **DEPLOYED** — `frontend` only, backup verified first, no migration, no data change |

**2 — Workstream A. Two real bugs, one non-bug.** `DoctorNameAnnouncement.js` called
`doctorNameDraft(view)` — imported nowhere, defined nowhere — so Cancel threw a `ReferenceError` and
the draft stayed changed; corrected to `draftFrom(view)`, the function `adopt()` already uses. One
`error` state served both a failed load and a failed save, and both rendered **above the cards**, so a
save at the bottom confirmed itself off-screen; split into `loadError` (page top) and `saveError`
(in-card), with a persistently mounted `role="status" aria-live="polite"` success region beside the
buttons and failures left in `ErrorAlert`'s separate `role="alert"` region. The **two "Uttara Branch"
rows are not a duplicate-record defect**: read-only against the host, they are `demo-br-003` /
`BR-UPH-003` (**active**) and `907face5-2ae0-4e26-9830-81773292ecfb` / `BR_UPH-003` (**inactive**) —
distinct primary keys whose codes differ by one character. Nothing is joined or rendered twice; the UI
printed only `branchName`. The fix is therefore display identity (code printed in `.branch-code`),
**no record renamed, merged or written**, and the stray row stays exactly as **D-PICK-1** left it —
unapproved. The styling root cause was `global.css:6` (`width:100%`) plus `min-height:44px` landing on
native controls; the correction is an attribute-selector block that outranks both regardless of file
order. Group semantics moved to `fieldset`/`legend` (five groups), each branch select names its own
branch, and the two new i18n keys (`wcReserveModeLabel`, `wcReserveAmount`) are deliberately distinct
from `wcReserveMode`, which is an error sentence.

**3 — Workstream B, and what was *not* claimed.** The rule is **Option B** (multiple appointments per
window, bounded by configured capacity) and it is not inferred: `_guard_slot` charges the window,
`_lock_doctor` (line 598) serialises the doctor, and `SlotAllocation`'s unique seat is the database's
last word. Option A was already rejected under owner decision Q2, so **no backend file changed and no
rule was invented**. **Concurrency was not exercised** — that needs `amsdp_test` and its guard, which
this task did not run — so it is reported **unverified**, not as passing.

**4 — Workstream C, and the trap the task warned about.** The Week-start and scroll defects were
already fixed (§119). New here: the view derives "today" from the **browser's** timezone
(`grid.js:585`) while the organization's authoritative `timezone` (`models.py:38`, exposed at
`organization/main.py:132/146`) never reaches the session. The demo is right only because both ends
are `Asia/Dhaka` — correctness by coincidence. Reported as **C-1**, not half-fixed.

**5 — Workstream D, blocked with the reason.** No approved voice pack can be identified from the
repository: the only mentions of one are this project's own prose. The act — writing the
`AnnouncementPlatformConfig` platform row — is a §15.3 business-data change, and the task additionally
forbids changing live voice-pack configuration and lifecycle state. A resolver-side "newest published
pack" fallback was **rejected** (it would contradict the documented `no_voice_pack` rule). **D-1**.


**6 — Workstream E, and a correction the document needed.** The workflow document gained a
`sequenceDiagram` — the technical request path across browser, identity, appointment, scheduling,
PostgreSQL, queuing and the terminal — so it now holds five Mermaid blocks with **even fence parity
(10 markers)** re-checked against the file, the check that was issued but never read back after §119.
Writing it forced a correction: the document (and I) had taken `main.py:1893`'s heading
"Check-in → IN_QUEUE" at face value, but `main.py:1929-1930` sets **`CHECKED_IN`**. The document is
now right and the stale comment is proposed as **B-1** instead of edited.

**7 — Evidence.**

| Check | Result |
|---|---|
| Whole frontend suite | **1052 collected · 1050 passed · 0 failed · 2 skipped**, exit 0 |
| `queue-settings-ux.test.mjs` (new) | **19 / 19** |
| `queue-settings.test.mjs` + `doctor-name-announcement-settings.test.mjs` | **34 / 34** |
| `npm run build` | exit 0, `/queue-settings` 5.39 kB |
| Backend suite | **not run** — no backend file changed |
| `amsdp_test` integration (B concurrency) | **not run** — reported unverified |
| Browser/DOM behaviour | **not run** — no browser automation, jsdom or React renderer exists here |

**8 — Deployment.** Authorised explicitly by the task and performed under §15 from published
`90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` (`c43f4c8..90a081f`). The diff touches only `frontend/` and
`docs/`, so **`frontend` alone** was rebuilt and recreated (`up -d --no-deps frontend`); `db` was not
restarted (id `6b480ac0…`, `RestartCount 0`, `StartedAt 2026-12-03T09:01:15Z` — all unchanged, 6-day
uptime preserved) and `alembic_version` stayed `d1a4c7e92b38`. The host cannot reach GitHub (the known
missing deploy credential), so the reconcile used the recorded **bundle** procedure —
`git bundle verify` (prerequisite `1c2941b` satisfied), `git fetch <bundle>`, `git merge --ff-only` —
and landed exactly on the published SHA, with the three host-only untracked paths preserved. Backup
first and verified: `amsdp_amsdp_20261209-175726.sql.gz`, **1,827,462 B**, `gzip -t` OK, SHA-256
`ab91f0e0…afaeb83`, outside the Git tree. Business records **identical before and after**
(appointments 2397, audit_events 21293, branches 268, organizations 422, patients 2994, queue_entries
58); no migration, seed, reset or business write; `GET /` and `GET /queue-settings` both **200**. No
rollback was needed. The deployment also carried `O-P3A6-23`, which was still undeployed and is an
ancestor of what shipped. **Verification stops at read-only evidence:** the five visual/browser rows
in the report's §11 remain **for the Product Owner**, because no browser automation exists here and
every remaining check would need a click or a business write on the demo host.

**9 — Documentation sizes corrected, not left wrong.** §119 cited the workflow document at
14,388 B / 266 lines and the O-P3A6-23 report at 21,313 B / 256 lines. The workflow document is now
**18,600 B / 353 lines** after §5b, and the O-P3A6-23 report measures **21,776 B / 260 lines**. The
citations are annotated in place rather than rewritten, so the size at publication stays recoverable.

**10 — Open items.** **O-1** ratify `O-P3A6-24` or renumber. **D-1** the approved pack's identity and
authorisation to write the platform default. **C-1** calendar timezone, and the API addition it needs.
**B-1** authorisation to fix the stale backend comment. **A-1** the `AppShell.js` display-label
proposal. **A-2** the stray `Uttara Branch`. **A-3** `legacy-org-org` residue — 21 duplicate branch
names per record, left by past test runs against the development database; reported, not cleaned.
**A-4** same patient, two seats in one capacity-N window (a rule decision, carried from §119).
**V-1** the browser check of five rows the tests cannot reach. **P-1** confirmation that the deployed
revision is the one wanted.

**11 — Status.** `IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT ACCEPTED`.
Acceptance is the Product Owner's decision.



---

## §121 — 2026-12-09 — Read-only multi-tenancy and access-control audit: why a `super_admin`-created doctor lands in the platform organisation

**0 — Authority and boundaries.** The Product Owner asked for the cause of a reported behaviour — a doctor
created by the platform administrator appearing in the platform organisation instead of the intended tenant —
explained from the code, with the organisation/role/membership isolation model described as it actually is.
Documentation only, under `.clinerules` §11 (placement) and §12 (reading). **No code change, no schema change,
no migration, no seed, no database read or write, no API call, no test execution, no deployment, no `.env` or
credential change.** Nothing was corrected, and **nothing is ACCEPTED**.

**1 — The answer, in one sentence.** Every clinical create takes its tenant from the **login token**, not from
the request, and a `super_admin`'s token carries its own `organization_id` — the platform organisation — and
no route exists to obtain a token for another organisation, so the write lands in the platform organisation and
the read paths (correctly) hide it from the tenant it was meant for.

**2 — The three facts that compose it, each traceable to a line.** (a) `staff_users.organization_id` is a single
NOT NULL foreign key (`backend/common/models.py:201`) and **no membership table exists** in the Alembic chain.
(b) `get_current_user` reads `payload.get("org")` (`backend/common/auth.py:346`) and returns it unchanged as
`AuthContext.organization_id` (`:373–375`), never re-resolving the tenant per request. (c) The clinical create
schemas and routes: `DoctorCreate` has **no** `organization_id` field (`doctor/main.py:55–65`, write at `:111`),
`AppointmentCreate` has none (`appointment/main.py:236–262`), and `PatientCreate` (`patient/main.py:82`, default
`""`) and `ScheduleCreate` (`scheduling/main.py:120`) **accept or require the field and then discard it**, writing
`auth.organization_id` (`patient/main.py:194`, `scheduling/main.py:295`).

**3 — Twelve findings, minted with MT- ids.** MT-01 **Critical** the derived-tenant write itself; MT-02 **High**
`ScheduleCreate.organization_id` required-then-ignored; MT-03 Medium `PatientCreate` accepts-then-ignores; MT-04
**High — product decision** `org_admin` holds `org.create` (`permissions.py:54`) and `create_org`
(`organization/main.py:233`) applies no cross-org guard; MT-05 Medium org/role claims never re-validated against
the row for up to `_TOKEN_HOURS = 12` (`identity/models.py:25`) while capability grants revoke immediately; MT-06
Medium no membership table, so the `OWNER-APPROVED` ADR-SAAS-014 multi-membership model is unimplemented; MT-07
Medium `staff_users.username` is **globally** unique (`models.py:204`) unlike every comparable code in the same
file; MT-08 **High** cross-tenant support is possible only by impersonating a tenant user, so the acting person is
absent from the audit trail; MT-09 Low six models declared twice in `identity/models.py` (`:27–64` shadowed by
`:70–127`); MT-10 Low the comment at `staff.js:154–155` teaches an invariant three routes break; MT-11 Low
`DoctorSpecialty`/`DoctorBranch` inherit the tenant through the doctor — correct, and to be preserved; MT-12 Low
`AppShell.js:263` conflates the home organisation with the tenant being acted on.

**4 — What is correct, and was recorded so a fix does not break it.** One tenant key, NOT NULL and indexed on
every tenant table; **404 not 403** for a foreign tenant or branch (`auth.py:555–559`, `:579–582`); cross-org
access written into the **target** tenant's audit trail (`auth.py:504–544`); grants and doctor assignments
reloaded per request; doctor scope fails closed on an empty assignment; unknown capabilities denied for every
role including `super_admin`; platform capabilities reserved by declaration (`permissions.py:30–35`). Branch
creation already does it right — `organization_id` from the body, checked through `require_org_access`
(`organization/main.py:331`) — which is the pattern the clinical routes should copy.

**5 — Why no test caught it.** `test_platform_admin.py` holds 18 tests covering the matrix, 404-on-foreign-tenant,
cross-org read and cross-org staff update audited — and eleven further isolation modules. **Every one exercises an
inbound organisation the server checks, or a read path.** Not one performs a clinical create as `super_admin` and
asserts where the row landed. A single such test would have failed on the day it was written.

**6 — Three decisions the audit cannot make for the owner.** **D-1** should a tenant administrator hold
`org.create` at all — platform-reserved provisioning, or intentional self-service (MT-04)? **D-2** what should a
platform administrator's *clinical* create **mean**: refuse it (`403`), require an explicit target organisation
checked through `require_org_access`, or introduce a real act-as-tenant scope? The audit recommends the explicit
target for the MVP and act-as-tenant long-term. **D-3** should support actions be attributable to the person who
performed them, rather than only to the impersonated tenant user (MT-08)? No code should be written for D-1 or
D-2 before the owner answers, because either answer is defensible and the current behaviour is neither.

**7 — Nine proposed work packages, none started.** WP-1 decide D-1/D-2/D-3; WP-2 **failing isolation tests first**
(`test_platform_admin_clinical_writes.py`), which is the cheapest insurance against silent regression; WP-3 make
clinical creates tenant-explicit via `require_org_access`; WP-4 provisioning scope per D-1; WP-5 client support for
acting on a tenant; WP-6 per-request org/role re-validation; WP-7 `(organization_id, username)` uniqueness
(migration — approval required); WP-8 membership table per ADR-SAAS-014; WP-9 hygiene (shadowed models, misleading
comment). WP-3 depends on WP-2 and WP-2 on WP-1, so **nothing is publishable before the owner decides D-2.**

**8 — The reported record: proposal only, nothing executed.** The code *predicts* the symptom exactly, but the
prediction is not an observation. Six read-only diagnostics are specified (`docs/architecture/…:J.2`) — the
administrator's organisation, the doctor's organisation, comparison against the platform tenant, **a count of every
other clinical row in the same state**, the audit event, and the tenant's own ids — because the fourth is the one
that decides whether this is a one-record repair or a systematic clean-up. Three correction options are set out
with the recommended one being fix-forward: land WP-2/WP-3, re-create the records under a tenant-scoped session,
retire the originals through the application. Manual `UPDATE`, deletion, re-seed or impersonation as a workaround
are named as prohibited.

**9 — What this entry does not claim.** No database was queried, no record inspected, no HTTP request issued, no
test run, no container read, and the host's deployed SHA was not checked against the audited revision. The audit is
**static analysis at IMPLEMENTED level**: implemented, not tested, not verified, not accepted. Its own §M states
each unestablished item individually, and §N records that **no skill was available or used** (`.clinerules` §5:
no skill directories exist) and that the governance documents in the routing table were used instead.

**10 — Document and status.** New:
`docs/architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` (filename collision-checked — none;
sections A–O). Audited revision `0cbfa3974f4ddc2a8c0bcb870304e46ca6d0a986`, branch `hackathon-mvp`. Docs Index
Revision 167 registers it. Published as **`997d1a7`** (`0cbfa39..997d1a7`), verified with `git ls-remote origin hackathon-mvp` returning `997d1a75afd0b7475025a7325d3d8dee1fc9f23b`; three files, 770 insertions, 0 deletions, documentation only. **Status: `STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`.** Open items:
**D-1**, **D-2**, **D-3** (product decisions); **MT-01…MT-12**; the record-recovery choice in §J.3.

---

## §122 — WPA-0: RBAC, multi-tenancy and public self-service onboarding — assessment and scope, stopped at Gate 0

> **`SUPERSEDED` in part by §123 (Revision 2, 2026-12-09).** The eight decisions requested in paragraph 7 were
> **approved** by the Product Owner; the design in paragraph 6 has been revised (the one-managed-organisation
> rule, `ver`+`jti` session rows, the staged `super_admin` → **AMSDP Admin** rename, the test-database
> three-way guard, the verification-channel behaviour matrix, the provisioning transaction's concurrency
> control), and the package set `WPA-0`…`WPA-11` became **`WPA-0`…`WPA-13`**. The architecture document is now
> `…_V1.1.md`; V1.0 is preserved and marked `SUPERSEDED` in the Docs Index. This section is kept **unaltered** as
> the record of what Revision 1 concluded. **Where it and §123 disagree, §123 governs.**

**Date:** 2026-12-09. **Assessed revision:** `2bb188ad37898e644f16d690061f11862ccb957c`, branch
`hackathon-mvp`. **Status: `ASSESSED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`.**

**1 — What was asked.** A complete architecture and implementation-scope assessment for RBAC, multi-tenancy,
organisation administration and public self-service organisation creation, delivered as `WP-0` and then
**stopped** for Product Owner review. No application code, no schema, no migration, no data act, no deployment.

**2 — What was delivered.** One new document,
`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0.md` (115,527 bytes,
sections §A–§Z). Docs Index **Revision 168** registers it; this section registers the package.

**3 — Findings verified, not repeated.** All twelve inherited findings (`MT-01`…`MT-12`) were re-derived from
the code; **none** was `NOT REPRODUCED`; **two** needed factual correction:

- **`MT-01`** — the tenant of a `super_admin`'s clinical write is its own staff row's organisation
  (`common/auth.py:346, 373–375`; `doctor/main.py:111`, `patient/main.py:194`, `scheduling/main.py:294–297`,
  `appointment/main.py:2163`). The seed has **one** organisation, `demo-org-001` "Uposhak Hospital"
  (`seed_demo.py:92–94`), and the `super_admin` is staff of it (`:381–383`), so there is **no separate platform
  organisation** and the record lands inside the demo hospital. The predecessor's "platform organisation"
  framing was wrong on that point; the technical finding stands.
- **`MT-08`** — cross-tenant support still requires impersonation, but `platform_audit_events` is **not**
  unused: `record_platform_audit` writes it from three organisation-configuration modules
  (`announcement_config.py:285`, `doctor_name_announcement.py:547`, `voice_packs.py:207`).

**4 — Severity re-ranked.** `MT-04` (`org_admin` holds `org.create`; `POST /api/v1/orgs` enforces nothing else;
`permissions.py:54`, `organization/main.py:232–253`, `pages/orgs.js:14`) is the highest operational risk, because
it produces **ownerless tenants**. `MT-02`/`MT-03` were **lowered**: the discarded tenant id is a dishonest
contract, not a leak — the doctor and branch are resolved inside the caller's own tenant
(`scheduling/main.py:233–242`).

**5 — The surface, measured rather than estimated.** 168 route decorators across nine services (**90 writes**,
78 reads); **32 tables**, 23 carrying `organization_id`, four inheriting it through a parent (`MT-11`); 23
Alembic revisions; 25 authenticated frontend pages; eight backend containers plus frontend and database. The
handler-level endpoint table covers the **24 handlers read in this session**; the remaining routes are
enumerated by module and explicitly assigned to `WPA-1` — an inventory asserted from memory would have been the
exact failure this programme is meant to remove.

**6 — Designed, not built.** A three-plane RBAC model inside the existing `PERMISSIONS` vocabulary;
`organization_memberships` as a join carrying the per-tenant role (`organization_id` remains the only tenant
key, per `O-SaaS-7`); migrations `M-1`…`M-7` with the ordering that makes the nullable
`staff_users.organization_id` step safe; organisation switching modelled on the existing branch switch;
`GET /auth/me`; an atomic self-service provisioning transaction that cannot leave an organisation without its
first administrator; and a registration workflow whose e-mail/SMS verification channel is declared **absent**,
with **no** silent production "verified" path.

**7 — Eight decisions requested.** `D-1` tenant `org.create`; `D-2` the meaning of a platform administrator's
clinical create; `D-3` the platform identity plane; `D-4` whether an identity may exist without a membership;
`D-5` the login identifier; `D-6` session-freshness strength; `D-7` the `super_admin` rename; `D-8` self-service
policy. **No code may be written before `D-2` and `D-4` are answered.**

**8 — Identifier collision, disclosed.** The brief's `WP-0`…`WP-10` collide with the predecessor's registered
`WP-1`…`WP-9` (this register, §121). This package therefore uses **`WPA-0`…`WPA-11`** and publishes the full
mapping in the document's §U.1.

**9 — What this entry does not claim.** No database was queried, no record inspected, no HTTP request issued, no
test run, no container read, and the host's deployed revision was not compared with the assessed one. No test
database exists and the backend suite purges fixed test organisations, so no suite was run — recorded, not
worked around. Data-dependent claims (organisation counts, the stray record, seeded roles in the running
database, the deployed `alembic_version`) remain `UNVERIFIED`.

**10 — Document and status.** New:
`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0.md` (filename
collision-checked before creation — free). Modified: this register, and
`docs/governance/AMSDP_Docs_Index_V1.0.md` (one `architecture/` row, Revision 168). No migration manifest entry
(nothing moved or renamed); no owner-controlled document touched; no secret quoted. **Published as
`ca115ae`** (`2bb188a..ca115ae`), three files, 1731 insertions, 0 deletions, verified with
`git ls-remote origin hackathon-mvp` returning `ca115aebc46bf3a044eeb8712c6b523d786eaa69`. Open items:
**`D-1`…`D-8`**; `MT-01`…`MT-12`; the predecessor's §J.2 record-recovery diagnostics; a test database; a
verification channel; explicit approval for any `frontend/components/AppShell.js` change in `WPA-10`.



---

## §123 — WPA-0 **Revision 2**: the eight rulings recorded, ADR-SAAS-014 reconciled without a rewrite, eight blockers registered — documentation only, stopped before implementation

**Date:** 2026-12-09. **Base revision:** `f11cf3e` on branch `hackathon-mvp` — the published record of the
Revision-1 assessment (`ca115ae`).
**Status: `REVISED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**; implementation
`BLOCKED` pending Product Owner approval of the revised architecture and `B-1`.

**1 — What was asked.** Finish `WP-0` as Revision 2: record the Product Owner's decisions `D-1`…`D-8` as approved,
reconcile the approved rulings with `ADR-SAAS-014` / `O-SaaS-7` **without rewriting the ADR**, publish a blocker
register, and stop before implementation. Documentation only.

**2 — What was delivered.** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md`
(**178,727 bytes**, sections §A–§Z). V1.0 (**115,527 bytes**) is **not modified, moved, renamed or deleted** — it
stays as the record of Revision 1 and its Docs Index row is marked `SUPERSEDED`. Docs Index **Revision 169**
registers V1.1 and the supersession. No migration manifest entry: a new version file created beside its
predecessor is a new document, not a migration.

**3 — The eight rulings, recorded rather than re-argued.** §W.1 of the document records each as `APPROVED` with its
implementer and its consequence, and §B.4 states ruling by ruling what changed in the design:

- **`D-1`** — `org.create` leaves the tenant role `org_admin` (`permissions.py:54`); `POST /api/v1/orgs` becomes a
  platform capability. This is the structural close of **`MT-04`**'s ownerless tenant.
- **`D-2`** — a platform administrator may not create clinical records inside a tenant; cross-tenant access exists
  only as a **tenant-consented, time-boxed support grant** with an audit trail. Structural close of **`MT-01`**.
- **`D-3`** — a separate platform identity plane: platform roles are no longer tenant roles.
- **`D-4`** — an identity may exist without a membership; `staff_users.organization_id` becomes **nullable, last**,
  and never authoritative (`organization_memberships` carries the per-tenant role).
- **`D-5`** — verified **e-mail and/or mobile** become login identifiers alongside the existing global username,
  with deterministic resolution and an ambiguity report.
- **`D-6`** — session freshness via a **`ver`** claim plus explicit session rows keyed by **`jti`**.
- **`D-7`** — `super_admin` is renamed **AMSDP Admin**, in three reversible stages, on a product surface that is
  still pre-release.
- **`D-8`** — **one managed organisation per verified person, many work memberships**, made a **database** rule.

**4 — Five designs that did not exist at Revision 1.**

1. The one-managed-organisation rule as the partial unique index **`M-9`**
   (`status='active' AND role IN ('org_admin','amsdp_admin')`), with invariants `G-M1`…`G-M5` and a lifecycle that
   a frontend check cannot satisfy.
2. Concurrency control inside the provisioning transaction — `SELECT … FOR UPDATE`, `409 POLICY_ONE_MANAGED_ORG`,
   single winner under a concurrent race — plus the four mechanisms it deliberately **does not** use, stated as
   such so nobody re-adds them as an improvement.
3. The **`ver` + `jti`** session lifecycle (`M-8`, `staff_sessions`) with a seven-step validation order and
   per-session revocation; `ver` and `jti` are inert on rollback by construction.
4. The verification-provider behaviour matrix (§I.5): a missing channel is a **loud `503`**, never a silent
   "verified" path, with the dev/production split stated; plus verified-identifier login and its migration
   ambiguity report (§I.6).
5. The **test-database** provisioning design and its **three-way guard** — `G-1` configuration, `G-2` runtime
   preflight, `G-3` database privilege — so a mistake cannot reach `amsdp` or `amsdp_demo` (§Q.1).


**5 — The rename is inventoried, not estimated.** Static search across `.py/.js/.mjs/.json/.yml/.yaml/.sh`:
backend non-test **66 hits / 25 files**; backend tests **52 / 12**; frontend **56 / 32**; `alembic/` **0**;
`_tools/` **0**; `backend/seed/` **3 / 2** — about **175 occurrences in five classes**. The third class (role
**values** in rows and seeds) is a **data** act, which is exactly why `D-7` is staged **`R-1`** (alias) → **`R-2`**
(data move, requires its own approval, `B-6`) → **`R-3`** (alias out, gated on a tested replacement), with `M-9a`
replacing the index predicate and `frontend/tests/permissions-mirror.test.mjs` preventing matrix drift. The
identity-proofing residual risk is renumbered **`RK-3`** because `R-1`…`R-3` now name rename stages.

**6 — `ADR-SAAS-014` is reconciled, not rewritten.** §W.2 checks the rulings against eight points of
`ADR-SAAS-014` / `O-SaaS-7` (IAM §8.1). Six are consistent; one is **narrower than the ADR's intent**
(`staff_users.organization_id` retained, nullable and non-authoritative, removal deferred); one **adds a constraint
the ADR does not state** (at most one *managed* membership, work memberships unlimited); and one changes an
as-built state on purpose (`platform.*` leaves the tenant matrix) — hence the rename and the capability move must
land in **one** package (`WPA-6`). A dated amendment to IAM §8.1 is **proposed** and awaits the owner. **The IAM
specification was read, not edited**; no owner-controlled document was touched.

**7 — Eight blockers registered (§W.3).** `B-1` no isolated test database (design and guard in place, execution
blocked); `B-2` no e-mail/SMS channel (behaviour matrix in place); `B-3` `frontend/components/AppShell.js` is owner
work in flight; `B-4` `frontend/pages/login.js` is owner-authored and untracked; `B-5` the membership backfill has
no approval; `B-6` the `R-2` role-value move is a data act; `B-7` `MT-01`'s record-recovery question needs a
read-only query; `B-8` eight sub-decisions stay open (`D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `D-8.1`,
`D-8.2`, `I-2`). Each sub-decision carries a **recommendation** and names the package it gates; none is assumed.

**8 — Thirteen packages, two of them new.** `WPA-0`…`WPA-13`. **`WPA-12`** (test-database harness and guard) sits
after the route inventory and before the tests that need a database, because a test that cannot be executed is a
document; **`WPA-13`** (verification channel adapter) runs beside `WPA-7`. The sequencing rule is explicit: nothing
begins before the Product Owner approves this revised architecture.

**9 — What this entry does not claim.** No test was executed, no database queried, no record inspected, no HTTP
request issued, no browser opened, no container read, no migration written, no deployment performed, and **no
`.py`, `.js` or `.mjs` file was modified**. The document's size was measured, the `super_admin` counts above are
static grep results, and the consistency greps recorded in §Z.3 of the document are the evidence that no stale
"eleven-package", "three files" or `WPA-11`-as-terminal-range wording remains. `TESTED` and `VERIFIED` are
unavailable for every affected package because `B-1` and `B-2` are open; that is recorded, not worked around.

**10 — Documents and status.** New:
`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md` (filename
collision-checked before creation — free). Modified: this register (§123 added; §122 marked `SUPERSEDED` in part,
its text unaltered) and `docs/governance/AMSDP_Docs_Index_V1.0.md` (V1.1 row added, V1.0 row marked
`SUPERSEDED`, Revision 169). No file in `backend/` or `frontend/`; no migration, seed, database act or deployment.
**Nothing is `ACCEPTED`.** Open items: `B-1`…`B-8`; `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `D-8.1`,
`D-8.2`, `I-2`; the proposed IAM §8.1 amendment; `WPA-1`'s remaining route-inventory handlers.

**11 — Publication.** Committed as **`700b506`** on `hackathon-mvp` (`f11cf3e..700b506`): three files, **2394
insertions, 1 deletion** — the deletion being the single V1.0 Docs Index row line that the supersession marker
replaces. `git ls-remote origin hackathon-mvp` returned
`700b506908efa53fcb095109523db580f017a8a6`. Nothing outside `docs/` was staged: the owner's in-flight frontend work
(`frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`, `frontend/lib/auth.js`,
`frontend/pages/_app.js`, `frontend/pages/index.js`) and the untracked public-site and report files were left
exactly as found. The one line changed in the Docs Index is the V1.0 row, rewritten to `SUPERSEDED`; the V1.0
**document** is byte-for-byte unchanged (`git status --porcelain -- docs/architecture` showed V1.1 untracked and
V1.0 unmodified before this commit).


## §124 — 2026-12-13 — `VS-01` closed and published: `F-2.4` and `F-2.2` decided (`POB-30`, `POB-31`), seven of seven criteria, and the working tree reconciled into task-scoped commits

**1 — Two Product Owner decisions, both issued to the delegation loop on 2026-12-13.** `POB-30` (`F-2.4`): grant
`branch.read` to the four operational roles **and** gate the two branch reads, preserving every tenant, branch and
resource-level scope restriction, with regression tests. `POB-31` (`F-2.2`): classify the two dashboard aggregates as
intentionally role-scoped (`S`), introduce **no** capability for them, preserve the scope restrictions, document the
rationale and add tests. Both were the only two questions `V1-OPEN-2` still held, so the slice's last gap was a decision,
not engineering.

**2 — What changed in code (two files, no schema).** `backend/common/permissions.py`: `branch.read` added to `org_admin`,
`receptionist`, `doctor` and `assistant`; the new `SCOPE_DECIDED_READS` constant records the dashboard classification as
data beside `OPEN_BY_DECISION`. `backend/organization/main.py`: `list_branches` and `get_branch` declare
`require_permission("branch.read")`, with `require_org_access` unchanged and still called in both. **No dashboard route
changed.** `frontend/lib/auth.js` mirrors the grant for the same four roles, enforced by
`tests/permissions-mirror.test.mjs`. Why the grants had to ship with the gates: only `super_admin` and `branch_admin` held
`branch.read`, so a bare gate would have taken the read from four of six tenant roles — the `F-2.3` trap in a second
namespace, and the fourth time the pattern appeared in this slice.

**3 — What changed in tests.** Two new modules — `tests/test_branch_read_authorization.py` (**47 tests**) and
`tests/test_dashboard_scope_classification.py` (**24 tests**) — and one extended:
`tests/test_role_coverage.py` gains `branch.read` in four allowed sets and `branch.manage` in `receptionist`'s denied set.
`permissions-mirror.test.mjs` needed no edit because it parses the matrix. **No existing expectation was weakened.**

**4 — What changed in documentation.** Two decision records (`POB-30` 151 lines, `POB-31` 133 lines); the VS-01 evidence
report gains §1C, §3.3, §7.4, §8.3, §10.2 and rewritten §5/§6/§9; `WPA-1` gains the `F-2.4`/`F-2.2` §F.9 rows, the `A!`
effect paragraph, a corrected §F.8 closing note and §H.3 items 3 and 6; and the acceptance-facing
`AMSDP_VS-01_Completion_Report_V1.0.md` (**new**, 248 lines, `READY FOR PO REVIEW`). Docs Index Revision 182 registers all
of it **and closes the gap Revision 181 deliberately left open** — the missing current-document row for the VS-01 evidence
report.

**5 — Criteria.** `VS-01` is at **7 of 7**. `A!` went 20 → 5 → 4 → **0**, the `A-DOC` class is empty, and the four
capability-free routes are recorded decisions (`OPEN_BY_DECISION`: rows 46, 49; `SCOPE_DECIDED_READS`: rows 135, 136),
each pinned by an exact-set test. Two residuals are stated rather than smoothed: criterion 3 asserts the forged-tenant
property on **reads** (write bodies belong to the per-service suites), and criterion 4's *capability* half needs `VS-04`'s
membership model (`V1-OPEN-3`).

**6 — Evidence, with the environment named.** `amsdp_test` on the Ubuntu host as the least-privilege `amsdp_test_runner`,
prepared by `_tools/amsdp_test_db_env.ps1`, never `amsdp` or `amsdp_demo` (`§13.5`). Two new modules **71 passed** (11.85 s);
branch/policy regression **108 passed** (77.36 s); frontend **1052 tests, 1050 passed, 2 skipped, 0 failed**; mirror **4
passed**; **final backend combination on the finished tree 484 passed, 0 failed** (240.92 s).

**7 — Nine runs failed before the modules were right, and each changed the work.** One was substantive: `org_admin` has
always held `branch.manage`, so the write-authority assertion was wrong and was split. The dashboard module's first draft
made three mechanical errors (sort order, router-prefix handling, a `scope` field `/period` does not publish) and one
correction that improved it — the module has **three** GETs, not two, because `/dashboard/audit` is gated on `audit.read`,
which is now asserted as the contrast that makes the other two deliberate.

**8 — What this entry does not claim.** No deployment; no migration, seed, reset or data change; `alembic_version` not
read, so no schema-revision statement is made; the `seed`-mode modules not run and no full-suite sweep claimed;
**`VERIFIED` — no** (no deployed instance was read, no browser driven); **`ACCEPTED` — no**. `VS-02` was **not started**:
the instruction forbids it before explicit acceptance of `VS-01`.

**9 — The working tree was reconciled, not swept.** Before this cycle the tree carried accumulated uncommitted Cline work
from earlier cycles — the architecture V1.2–V1.3.3 chain, the `po-recovery` reports, the owner-decision baselines and a
public-website feature. It was grouped by subject into separate commits rather than committed wholesale, and no destructive
Git command was used: no `reset --hard`, no `clean`, no `stash`, no `checkout .`, no force-push, no branch deletion.
`_tools/wpa1_routes.tsv` (a generated extract used to build the route inventory) was **left uncommitted on purpose** as a
scratch artefact.

**10 — Position.** `VS-01` is **`READY FOR PO REVIEW`** and stops there. `WPA-1` findings `F-1`, `F-2.1`, `F-2.2`,
`F-2.3`, `F-2.4`, `F-2.5`, `F-2.6` and `F-5` are closed; `F-3`, `F-4`, `F-6` and `F-1.2` remain open and structural.
`V1-OPEN-1` open (token role claim, unchanged); `V1-OPEN-2`, `V1-OPEN-4`, `V1-OPEN-5` closed; `V1-OPEN-3` blocked on
`VS-04`. Skills: **none installed**, none claimed.


**11 — Publication.** Seven commits on `hackathon-mvp`, each task-scoped and staged by path:

| SHA | Subject |
|---|---|
| `e15e302` | `feat(authz)` — the slice's authorization code, the nine new test modules and the three extended ones (one import-closed layer, because every package writes into `permissions.py`; the packages are enumerated in its message) |
| `9991fdc` | `test(harness)` — `_tools/amsdp_test_db_env.ps1` defaults to the least-privilege role and proves the target in-connection |
| `05a27a0` | `feat(frontend)` — the authorization mirror, the nav aligned with the gates, and the facilities panel's tolerance of a `schedule.read` refusal |
| `65fc68e` | `feat(frontend)` — the public marketing site and the dedicated sign-in page at `/login` |
| `8646c00` | `docs(governance)` — the architecture V1.2–V1.3.3 chain, the recovery and audit records, the 10 December baseline and `POB-27`–`POB-29` |
| `1d9eb4d` | `docs(vs-01)` — `POB-30`, `POB-31`, the `WPA-1` and VS-01 updates, Docs Index Revision 182, the completion report and this entry |
| *(this entry's commit)* | `docs(register)` — the publication record, and the two measurements it changes (the completion report's in Docs Index §C) |

Before each commit the complete diff was inspected; a credential scan over the staged content found only test code
referencing the module-level `_SECRET` symbol and documentation showing DSNs as environment-variable compositions — **no
secret value is committed**. `_tools/wpa1_routes.tsv` was left untracked on purpose (a generated extract, not evidence).
No force-push, no history rewrite, no branch deletion, and no destructive working-tree command was used to produce any
commit. **One correction is recorded rather than hidden:** while appending this entry, a scripted line-move mis-targeted a
similarly-numbered item in §123 and briefly reordered §124's items 6–10; the file was restored from commit `1d9eb4d` (the
version containing items 1–10 exactly as published), and the entry was then appended at the end of the section. The
restored content is byte-identical to the published commit, so no published text was altered by the mistake.

---

## §125 — 2026-12-13 — `VS-02` implemented, tested and published: the organisation-type vocabulary, the validated write paths, the optional hierarchy proved, and the slice at `READY FOR PO REVIEW`

**1 — The slice and what it had to prove.** `VS-02` (`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md`
§`VS-02`, `P1`–`P13`) asks for an organisation that carries a type and an **optional** facility hierarchy, with five
acceptance criteria (`P7`): every approved type creatable and visibly distinct; a chamber working with zero floors and
zero rooms; cross-tenant **and** cross-branch writes refused with `404` and audited; deactivation removing a branch from
the operating selectors while every other record survives with counts verified unchanged; and a duplicate branch code
answered as a deterministic conflict rather than a `500`. `VS-01` was `ACCEPTED` before the cycle began.

**2 — What changed in code (nine files, no schema).** `backend/common/config.py` gains the approved vocabulary
(`ORG_TYPES`, `ORG_TYPE_DEFAULT`, `ORG_TYPE_LABELS`, `ORG_TYPE_ALIASES`, `normalise_org_type()`,
`is_supported_org_type()`). `backend/organization/main.py` gains type/status validation answered as a 422 naming the
approved set, a refusal of a `config` blob at provisioning, case-insensitive duplicate-code detection answered as a
**409** from a pre-check **and** from an `IntegrityError` handler (on both `/api/v1/branches`, which is `P7.5`, and
`/api/v1/orgs`, whose platform-wide unique code had the identical `500`), `facility_type` in the audited snapshot, and
`require_branch_access` on `PATCH /api/v1/branches/{branch_id}`. `backend/organization/tests/test_org_update_audit.py`
learns `facility_type`. Frontend: `frontend/lib/organization.js` (**new**, the pinned mirror), `pages/orgs.js` (type
select on create, profile edit on `PATCH`, type column, `platform.admin`/`org.manage` gating instead of a role-name
guess), `pages/branches.js` (retire **and** restore gated on `branch.manage`), `lib/i18n.js` (four new bilingual keys),
`frontend/tests/organization.test.mjs` (**new**, 16 tests).

**3 — The three decisions a reviewer should read first.** (a) **Four types, not five:** `POB-01` is the authority and the
task list's "independent doctor, chamber" is one type with `chamber` as an input alias; `hospital`/`clinic` stay as
slugs because they already hold stored data, so validating the column never rewrites a row (`P10`). (b) **The type is
not a privilege:** `DOCTOR_ONLY_FACILITY_TYPES` stays empty, and a newly provisioned organisation is proved to have
doctor queue-calling **off**. (c) **The branch-scope check is defence in depth, stated as such:** no role today both
holds `branch.manage` and carries a branch-stamped token (`branch_admin` does not hold `branch.manage`), so nothing
reachable was closed — the **live** cross-branch refusal is proved on the facility write path, where a branch
administrator does hold the capability.

**4 — Evidence, with the environment named.** `amsdp_test` on the Ubuntu host as the least-privilege
`amsdp_test_runner`, prepared by `_tools/amsdp_test_db_env.ps1`, whose `-Verify` probe printed
`connected database = amsdp_test; role = amsdp_test_runner; alembic revision = d1a4c7e92b38` and the least-privilege
check; never `amsdp` or `amsdp_demo` (§13.5, D-PICK-2). New module **32 passed** (twice: 74.30 s, 70.08 s); slice plus
organisation/branch audit regression **78 passed, 0 failed** (153.77 s); denials/facility/branch-read/doctor-scope
regression **133 passed, 0 failed** (46.29 s); frontend **1068 tests: 1066 passed, 2 skipped, 0 failed**; new frontend
module **16 passed**; `npm run build` **compiled successfully** with `/orgs` and `/branches` in the route table.

**5 — Five runs failed, and each changed the work.** Two tests wrongly assumed a `branch_admin` could edit a branch and
expected a `404`; the server answers `403` because the role holds no `branch.manage`, and the replacement asserts the
*stronger* property (existing, own and non-existent branches indistinguishable, one denial row) plus a live
facility-path `404` with its own-branch `201` as the contrast, plus a direct test of `require_branch_access`'s contract.
One 422 assertion was corrected to the exact sentence the implementation returns. One run failed on a floor left behind
by the previous run (`purge_org` keeps reference rows, so the test now uses a unique name — and the module was then run
twice back-to-back to prove re-runnability). One neighbouring module failed because the audit drift-catcher did its job:
`facility_type` joined the snapshot but the test never changed it. One frontend whole-suite run failed because the
dictionary already carried `saveFailed`; the duplicate was removed rather than a second Bangla wording introduced. **No
expectation was weakened.**

**6 — What this entry does not claim.** No deployment (`.clinerules` §15 permits one; it was not made), so **not
`VERIFIED`** — no deployed revision was read and no browser was driven; **not `ACCEPTED`**. No migration, seed, reset or
data change; `GATE-MIG` and `GATE-BIZDATA` are not engaged; the stray Uttara branch was **not** touched (`P5`). Not a
full-suite sweep: 211 backend tests across the eight reachable modules. `alembic_version` was read once, read-only and
unchanged.

**7 — Two open items carried forward.** *(Both closed on 2026-12-13 — see §126. `VT-OPEN-2` as written below rests on a
premise that was **false**; the original text is kept so the error stays legible.)* **`VT-OPEN-1`**: whether a branch
administrator should hold `branch.manage` for its own branch is a Product Owner permissions decision, not a defect in
this slice. **`VT-OPEN-2`**: `backend/alembic/versions/` reports **two heads** — `d1a4c7e92b38` (the revision both
databases hold) and `f8a2b3c4d5e6` (an unmerged side branch pointing off `e6c1a9b3d5f8`) — pre-existing, untouched here,
and to be resolved by an explicit merge revision before the next schema change; never by deleting a revision and never as
a side effect of an unrelated task. **This was wrong:** there is **one head**, `d1a4c7e92b38`; `f8a2b3c4d5e6` is a parent
of the applied merge revision `a9c4e1f7b2d8`. Corrected in §126 and in
`docs/decisions/AMSDP_POB-33_Alembic_Head_Reconciliation_Decision_Record_V1.0.md`.

**8 — Position.** `VS-02` is **`READY FOR PO REVIEW`** at 5 of 5 criteria and stops there. `VS-03` is **not started** and
must not start before this slice is accepted. Skills: **none installed**, none claimed.

**9 — Publication.** On `hackathon-mvp`, staged by path, complete diff inspected, credential scan over the staged content
clean (no DSN with an embedded password, no private key, no secret value):

| SHA | Subject |
|---|---|
| `c3632d2` | `feat(vs-02)` — the type vocabulary, the validated write paths, the 409 conflicts, the branch-scope check, the `VS-02` test module and the frontend mirror, pages and tests (one import-closed layer: `organization/main.py` is written by `T1`–`T6`, so a partial commit would not import) |
| `a3398aa` | `docs(vs-02)` — the VS-02 completion report, Docs Index Revision 184 (including its `implementation/` table row) and this entry (the SHA was filled in by the follow-up commit below, because a commit cannot contain its own hash) |

No deployment followed the push, and publishing authorised nothing about the host: no migration, seed, reset, volume or
credential act was performed there, and the Ubuntu working tree was not touched in this cycle.

**Publication commits in this cycle, in order:** `c3632d2` (`feat(vs-02)`), `a3398aa` (`docs(vs-02)`), `14b6e5b`
(`docs(register)` filling `a3398aa` into the table above) and `ccbc1bd` (`docs(vs-02)`, correcting the completion
report's line count from 345 to 344 in this index — bytes and hash unchanged, the correction recorded inside Revision
184). A commit cannot contain its own hash, so the commit that records `ccbc1bd` is identified by its subject in
`git log`; every SHA above was verified against `git ls-remote origin hackathon-mvp` after its push, and each push was a
fast-forward (`855233e → c3632d2 → a3398aa → 14b6e5b → ccbc1bd`).

## §126 — 2026-12-13 — `POB-32` implemented and `POB-33` recorded: the branch administrator's scoped branch write, the 404-body oracle closed, and the migration head shown to be a single one

**1 — Directive and authority.** `AMSDP-PO-VS02-DECISIONS-01` (authority `AMSDP-AI-DELEGATION-LOOP-001`) answered both
items carried in §125.7 and authorised implement-`POB-32`, prepare-`POB-33`, re-run the regressions, record both, and
stop at `READY FOR PO REVIEW`. Not authorised and not done: `VS-03`, and any migration execution.

**2 — `POB-32`, implemented.** A branch administrator now holds `branch.manage` for **its own branch only**. The
mechanism is deliberately small:

| Layer | Change |
|---|---|
| Matrix | `"branch.manage"` added to `branch_admin` in `backend/common/permissions.py`, with the reason inline. `org.manage`, `staff.manage`, `org.create` and `platform.admin` stay withheld |
| One predicate | `AuthContext.is_organization_wide` (new, `backend/common/auth.py`) = `is_org_admin or is_super_admin or can_cross_org`. It replaces the hand-written three-way expression at `create_branch`, `my_branches` and `identity.switch_session`, so the new refusal cannot drift from them |
| Branch write | `PATCH /api/v1/branches/{id}` needed **no functional change** — `require_branch_access` already ran after the row load. The grant is what turns that check from defence in depth into the live boundary. Two docstrings that claimed otherwise were corrected |
| Branch create | `POST /api/v1/branches` now refuses a non-organization-wide caller with **403** after `require_org_access`: creation adds a branch to the organisation and has no row to be confined to. The caller names its own organisation, so nothing is disclosed |
| Frontend | `frontend/lib/auth.js` gains the mirror grant plus `isOrganizationWide()` and `canManageBranch(user, branch, ownBranchId)`; `frontend/pages/branches.js` gates the create button on scope and the retire/restore buttons on the row's branch |

**3 — A defect the new tests found.** `organization/main.py` raised a bare `HTTPException(404)` for a missing row
(FastAPI renders `"Not Found"`), while the scope helpers answer `"not found"`. The capital letter was an existence oracle
— a caller could tell *"no such branch"* from *"a branch I may not touch"* — on the branch **read**, reachable by every
tenant role since `POB-30`. All four lookups in the module now raise `HTTPException(404, "not found")`, and
`test_a_missing_branch_and_a_foreign_one_read_identically` asserts the two bodies are identical. This is a security fix
inside criterion 3, not a scope extension.

**4 — `POB-33`, recorded and corrected.** §125.7's `VT-OPEN-2` was **wrong**: the chain has **one head**,
`d1a4c7e92b38`. `f8a2b3c4d5e6` is one of the two parents of the merge revision `a9c4e1f7b2d8`
(`Revises: b3d7e91f6a24, f8a2b3c4d5e6`), which has been applied since 2026-11-19. `ScriptDirectory.get_heads()` returns
`['d1a4c7e92b38']` over 23 revisions; both databases report `d1a4c7e92b38`; the `platform_audit_events` table exists, so
the `f8a2b3c4d5e6` migration is applied; and
`backend/tests/test_announcement_delivery_reference_contract.py::EXPECTED_HEADS = {"d1a4c7e92b38"}` passed. **No merge
revision was created** (none is possible) and **nothing was executed** — no `upgrade`, `downgrade`, `stamp`, DDL or seed;
`backend/alembic/versions/` is byte-identical to `c3632d2`. The deliverable is the inspection, the recorded graph and
ancestry, the live guard, and the validation checklist a future schema change must satisfy, in
`docs/decisions/AMSDP_POB-33_Alembic_Head_Reconciliation_Decision_Record_V1.0.md`. `VT-OPEN-2` closes as a **false
finding**, and `VT-OPEN-1` closes as **decided**.

**5 — Tests and real results.**

| Run | Result |
|---|---|
| `pytest -q` on the three touched modules (`test_role_coverage.py`, `test_branch_read_authorization.py`, the VS-02 module) | **130 passed, 0 failed** (118.99 s) |
| Regression set: `organization/tests`, `identity/tests`, `test_branch_read_authorization.py`, `test_org_create_authority.py`, `test_platform_admin.py`, `test_announcement_delivery_reference_contract.py`, `test_role_coverage.py` | **505 passed, 1 skipped, 0 failed** (771.60 s); the skip is `test_voice_pack_storage.py`'s `skipif(os.name == "nt")`, pre-existing |
| Frontend `npm test` | **tests 1078, pass 1076, fail 0, skipped 2** — 10 more than the 1068 carried before, i.e. exactly the new `branch-admin-scope` module |

One frontend test had to be rewritten rather than deleted: `tests/organization.test.mjs` pinned the literal markup
`canManage&&<td>`, which the scope gating replaces. No expectation was weakened. The `canManageBranch` null-row bug was
caught by its own test on the first run and fixed.

**6 — What this entry does not claim.** No deployment (`.clinerules` §15 permits one; it was not made), so **not
`VERIFIED`** — no deployed revision read, no browser driven; **not `ACCEPTED`**. No migration, seed, reset, volume or
credential act; `GATE-MIG` and `GATE-BIZDATA` were not engaged. The stray Uttara branch was not touched. The full backend
suite was not re-run end to end; 505 tests across the modules this change touches and the contracts it could break is
the evidence offered.

**7 — Position.** `VS-02` remains **`READY FOR PO REVIEW`**, now at 5 of 5 criteria with both carried items closed and no
open item outstanding. `VS-03` is **not started**. Skills: **none installed**, none claimed.

**8 — Publication.** On `hackathon-mvp`, staged by path, the complete diff reviewed, and a credential scan over the
staged content clean (no private key, no `sk-` key, no DSN carrying a password, no `AKIA` id):

| SHA | Subject |
|---|---|
| `56a9112` | `feat(pob-32)` — the matrix grant, `AuthContext.is_organization_wide`, the creation refusal, the four 404-body fixes, and the backend plus frontend tests (one import-closed layer: `organization/main.py` carries both the scope refusal and the 404 fix) |
| `3ad1471` | `docs(pob-32)` — both decision records, the VS-02 completion report §11–§13, this entry and Docs Index Revision 185 |

`git push` was a fast-forward (`bec5032 → 56a9112 → 3ad1471`), verified after each push with
`git ls-remote origin hackathon-mvp` → `56a9112158a69dca421f5f6be268fbdc2e5bf515`, then
`3ad14710f041cacfe1017276bb0b0618b1701909`. The `3ad1471` row was filled in by the follow-up commit that records this
paragraph, because a commit cannot contain its own hash. **No deployment followed the push** and none was attempted: the
Ubuntu host was not touched in this cycle, nothing was executed against any database, and `backend/alembic/versions/` is
byte-identical to `c3632d2`. The untracked `_tools/wpa1_routes.tsv` that was already in the tree was left untracked and
uncommitted — it belongs to no work package here.


## §127 — 2026-12-13 — `VS-03` implemented and published: idempotent onboarding, the `POB-21` membership rule as a partial index, and the cycle's first migration (test database only)

**1 — Directive and authority.** The Product Owner's batch instruction of 2026-12-13 (`AMSDP-AI-DELEGATION-LOOP-001`):
continue with `VS-03`, then `VS-04`, without pausing for a separate `VS-02` acceptance decision, keeping each slice a
separately evidenced deliverable. `GATE-IMPL` for `VS-03` is that instruction. `GATE-MIG` is per-migration and was
engaged for `amsdp_test` only (§4 below).

**2 — What shipped.**

| Layer | Change |
|---|---|
| Schema | Migration `b7f3c1a90d24` (down from `d1a4c7e92b38`): `onboarding_requests` (unique `idempotency_key`, `payload_hash`, stored `response`) and `staff_memberships`, with `uq_staff_managed_membership` — `UNIQUE (staff_user_id) WHERE managed IS TRUE AND withdrawn_at IS NULL` — carrying `POB-21` |
| Route | `POST /api/v1/onboarding/requests` on the organization service: public, `Idempotency-Key` header, one transaction for organisation + first branch + Org Admin + managed membership + audit + key record |
| Semantics | First submission `201`; identical replay `200` with the stored body and `Idempotency-Replayed: true`; same key with a different payload `409`; taken code or username `409` with **one indistinguishable sentence**; concurrent submissions one winner and nineteen replays |
| Audit | `organization.onboarded` inside the transaction; `onboarding.rejected` **outside** the refused act, in `audit_events` when a tenant can be named and `platform_audit_events` when none can (`JR-08`) |
| Frontend | `pages/onboarding.js` (public, mobile-first, bilingual), `lib/onboarding.js` (canonical payload, one key per form held in `sessionStorage`, outcome reading), 24 keys × 2 locales, and the `/api/v1/onboarding/:path*` proxy rule |
| Tests | `backend/tests/test_onboarding_provisioning.py` (8 tests: replay, `409`, twenty-way concurrency, fault injection, audit-exactly-once, duplicate indistinguishability, key bounds, vocabulary refusal) and `frontend/tests/onboarding.test.mjs` (13 tests) |

**3 — Tests and real results.** Backend module **8 passed** (6.89 s); `test_role_coverage.py` +
`test_collection_purity.py` **47 passed** (9.05 s); frontend **1091 tests, 1089 passed, 2 pre-existing skips, 0 failed**;
the new frontend module **13 passed**. The first full frontend run **failed** on `next-config-rewrites` because
`/api/v1/onboarding` had no proxy rule; the rule was added rather than the scan weakened. One frontend test was written
with a generator that could not distinguish a held key from a new one; it was corrected and strengthened. The full ledger
is the completion report §6.

**4 — The gate, stated exactly.** `GATE-MIG` was engaged for the **dedicated test database** `amsdp_test` through
`_tools/amsdp_test_db_env.ps1 -DbUser amsdp -Migrate`, which is the documented path and applies the chain to that
database only. The attempt with the least-privilege runner role was **refused** (`permission denied for schema public`) —
evidence, not an obstacle, that DDL is a separate act from DML. **`amsdp` was not migrated**, not seeded, not reset, not
touched: it still reports `d1a4c7e92b38`, and a deployment needing `b7f3c1a90d24` must stop and ask (`.clinerules`
§15.3). `alembic check` reports pre-existing drift only (`voice_packs`, `announcement_platform_config`, two nullability
mismatches, `idx_rate_bucket_window`) and **no** drift for the two new tables.

**5 — What this entry does not claim.** No deployment, so **not `VERIFIED`** — no deployed revision read, no browser
driven; **not `ACCEPTED`**. `VS-03` is `READY FOR PO REVIEW` at 5 of 5 criteria. The onboarding page is reachable at
`/onboarding` by URL and is **not** linked from `AppShell.js`, which is owner-authored and needs `GATE-PROTECTED-FE`.
E-mail/SMS verification is out of scope by `P5` and is not faked while `GATE-MSG` is unpassed. Skills: **none
installed**, none claimed.

**6 — Publication.** On `hackathon-mvp`, staged by path, the complete diff reviewed, and a credential scan over the
staged content clean (no private key, no `sk-` key, no DSN carrying a password, no `AKIA` id):

| SHA | Subject |
|---|---|
| `feat(vs-03)` | `fadcfd0` — the two models, the migration, the onboarding router and its mount, the backend test module, the onboarding page and helpers, the i18n keys, the proxy rule and the frontend test module (one import-closed layer: `common/models.py` is written by the migration's twin and the route, so a partial commit would not import) |
| `docs(vs-03)` | the `VS-03` completion report, this entry and Docs Index Revision 186 (including its `implementation/` table row) |

A commit cannot contain its own hash; the SHAs were verified with `git ls-remote origin hackathon-mvp` after each push,
and every push was a fast-forward. **No deployment followed the push**, and the Ubuntu working tree beyond the test
database was not touched in this cycle.

## §128 — 2026-12-13 — `VS-04` implemented and published: invitations with no channel, effective-dated roles with an append-only history, and `VT-OPEN-3` raised rather than guessed

**1 — Directive and authority.** The Product Owner's batch instruction of 2026-12-13 (`AMSDP-AI-DELEGATION-LOOP-001`):
finish `VS-03`, then `VS-04`, keeping each slice separately evidenced, without pausing for a `VS-02` acceptance decision.
`GATE-IMPL` for this slice is that instruction; `GATE-MIG` was engaged for `amsdp_test` only.

**2 — What shipped.**

| Layer | Change |
|---|---|
| Schema | Migration `c4e7a1b93f28` (down from `b7f3c1a90d24`): `staff_invitations` (hash-only token, `uq_staff_invitation_org_username`), `staff_role_assignments` (state machine + **`uq_staff_one_operational_role`** partial unique index), `staff_role_assignment_history` (append-only) |
| Invitations | `POST /api/v1/staff/invitations` → **202** with `delivery: "channel_unavailable"` (`P5`: no fabricated success while `GATE-MSG` is unpassed), token returned once and stored only as a SHA-256; `POST /api/v1/staff/invitations/accept` locks the row, re-checks status under the lock, and creates user + membership + first assignment in one transaction |
| Roles | `POST /api/v1/staff/users/{id}/role-assignments` schedules a future change or makes one effective now; a second immediate role is `409` from a pre-check **and** from the index; `settle_assignments` is the only promoter and moves the person's `role`/`branch_id` with the assignment that takes the slot |
| History | `GET /api/v1/staff/users/{id}/role-assignments` returns the settled assignments **and** the append-only history; the history table is never updated or deleted |
| Context | `GET /api/v1/staff/me/context` names the token's organisation as active and lists the others (`POB-16`) |
| Frontend | `pages/staff-roles.js` + `lib/staff-roles.js`: explicit **Asia/Dhaka** conversion of the naive picker value, a scheduled change labelled as scheduled, a `409` reported as a conflict, 24 i18n keys × 2 locales |
| Tests | `backend/tests/test_staff_invitations_and_roles.py` (15 tests for the seven criteria) and `frontend/tests/staff-roles.test.mjs` (15 tests) |

**3 — Tests and real results.** Backend module **15 passed** (20.06 s); frontend **1106 tests, 1104 passed, 2 pre-existing
skips, 0 failed**; new frontend module **15 passed**. Four failures occurred and each changed the code or an assertion
(report §7): a missing `PERMISSIONS` import; a partial-index violation caused by update ordering inside `settle_assignments`
(fixed with an explicit flush between releasing and claiming the slot); a settled change that moved the assignment but not
the person's `role`; and a client validator that reported two problems for one unknown role. No expectation was weakened.

**4 — The gate and the open items.** `GATE-MIG` was engaged for `amsdp_test` through the documented path and for nothing
else: **`amsdp` reports `d1a4c7e92b38`** (read read-only from the host in this cycle) and neither of this cycle's
revisions has been applied to it. **`VT-OPEN-3`** is raised, not decided: `VS-04` `P3` names the Branch Admin as a
staff-administration actor, but the matrix gives it `staff.read` only, so the capability gate answers `403` before scope;
the read confinement is live and proved over HTTP, the write confinement is defence in depth, and the permissions question
belongs to the Product Owner. One operational gap is named: settlement runs on the role routes, not on a timer.

**5 — What this entry does not claim.** No deployment, so **not `VERIFIED`** and **not `ACCEPTED`**. `VS-04` is
`READY FOR PO REVIEW` at 7 of 7 criteria. No cancellation endpoint exists (the `cancelled` state does, the route does
not). Skills: **none installed**, none claimed.

**6 — Publication.** On `hackathon-mvp`, staged by path, the full diff reviewed, credential scan over the staged content
clean (no private key, no `sk-` key, no DSN with a password, no `AKIA` id): `feat(vs-04)` and `docs(vs-04)`. SHAs were
verified with `git ls-remote origin hackathon-mvp` after each push; a commit cannot contain its own hash, so the table
below is completed by the follow-up documentation commit.

| SHA | Subject |
|---|---|
| `f0d6f9b` | `feat(vs-04)` — the three models, the migration, the staff-admin router and its mount, the backend test module, the staff-roles page and helpers, the i18n keys and the frontend test module (one import-closed layer: `common/models.py` is shared by the migration and the route, so a partial commit would not import) |
| `6584030` | `docs(vs-04)` — the `VS-04` completion report, this entry and Docs Index Revision 187 (including its `implementation/` table row) |


## §129 — 2026-12-14 — `POB-34`: a branch administrator manages its own branch's staff, and `VS-04` `VT-OPEN-3` is closed

**1 — Directive and authority.** The Product Owner's directive of 2026-12-14 resolving `VT-OPEN-3`, issued to the standing
AI delegation loop: approve the staff-management boundary (branch administrator — own branch only; organization
administrator — whole organization; server-side enforcement, never frontend visibility), record it with a valid decision
identifier, correct the implementation within `VS-04` scope, add positive and negative tests, run them in the approved
test environment, and update the VS-04 report, this register and the Docs Index. **Explicitly excluded:** migrating
`amsdp`, deploying, opening `GATE-MIG`, or claiming `VERIFIED`/`ACCEPTED`.

**2 — The decision.** Recorded as **`POB-34`** —
`docs/decisions/AMSDP_POB-34_Branch_Administrator_Staff_Management_Decision_Record_V1.0.md`. The next valid identifier
after `POB-33`; nothing reused, nothing historical amended. It closes `VT-OPEN-3`, raised in §128.4 rather than guessed.

**3 — What shipped.**

| Layer | Change |
|---|---|
| Matrix | `staff.manage` granted to `branch_admin`. Nothing else moved: `org.manage`, `org.create`, `platform.admin`, `platform.cross_org` stay refused |
| Creation | `POST /api/v1/staff/users` resolves the branch **from the token** (defaulting to it), refuses another branch with the non-disclosing `404`, fails closed for a branch-scoped caller with no branch, and requires a named branch to belong to the target organisation |
| Roster | `GET /api/v1/staff/users` filters to the caller's branch; a branch-scoped caller with no branch gets `[]`. Before this, `branch_admin` could read the whole organisation's roster with `email` and `mobile` |
| Grant read | `GET /api/v1/staff/users/{id}/capabilities` is branch-confined for a branch-scoped caller |
| Unchanged by design | Invitation, role assignment and the role-assignment read were already confined (`_branch_for`, `_managed_user`); capability **grants/revocations** stay organization authority (`_granting_authority`, `403`); `can_grant_role` still refuses a role at or above the caller's own |
| Frontend | `lib/auth.js` mirror gains `staff.manage`; new `lib/staff-policy.js::manageableBranches(...)`; `pages/staff.js` gives both dialogs (and the create default) the scope-filtered branch list |
| Tests | `tests/test_staff_invitations_and_roles.py` at **17** tests (four HTTP criterion-4 tests replacing two rule-level ones); `identity/tests/test_staff_admin_surface.py` positive + negative replacing "cannot manage at all"; `tests/test_role_coverage.py` and the `POB-32` VS-02 matrix pin updated; three frontend modules extended |

**4 — Tests and real results** (environment: `amsdp_test` on the Ubuntu host, `amsdp_test_runner`,
`AMSDP_TEST_MODE=destructive`, via `_tools/amsdp_test_db_env.ps1`; `amsdp` read only, `alembic_version` = `d1a4c7e92b38`):

| Run | Result |
|---|---|
| New module alone | **17 passed, 0 failed** (30.65 s) |
| Staff-admin, grants, staff-read, cross-branch-capability | **65 passed, 0 failed** (100.10 s) |
| Role coverage, security, identity, org-create, branch-read, onboarding, VS-02 module | **1 failed, 224 passed** (178.86 s) — the `POB-32` matrix pin; corrected to the decision, then **12 passed** (27.72 s) |
| Final combined, 14 modules, on the published tree | **338 passed, 0 failed** (382.27 s) |
| `frontend && npm test` | **1109 tests: 1107 passed, 2 skipped, 0 failed** |
| Five touched frontend modules | **58 passed** |

The single failure is the evidence that the `POB-32` pin worked: a widening could not happen quietly. The assertion was
updated **to** the decision — the grant is now pinned, the organization-wide capabilities stay in the refused list — and
nothing was deleted or weakened.


**5 — The gate and the open items.** `GATE-MIG` for `amsdp` **remains open and was not engaged**: the decision needed no
schema change (the three `VS-04` tables already exist), so nothing was prepared, migrated, stamped or seeded, and `amsdp`
stays at `d1a4c7e92b38`. `Q-3` (cross-branch non-doctor work) and `Q-5` (travel time) remain open. The two operational gaps
recorded in §128 stand unchanged: no cancellation endpoint for a scheduled assignment, and no settle-on-timer, so a
scheduled change is guaranteed to take effect only when a role route runs.

**6 — What this entry does not claim.** No deployment, no browser, no `next build`: **not `VERIFIED`**. Not `ACCEPTED` —
acceptance is the Product Owner's act. `VS-02`, `VS-03` and `VS-04` remain three separate `READY FOR PO REVIEW`
deliverables. `VS-05` was **not** started. Skills: **none installed**, none claimed.

**7 — Governance and skill compliance.** Domains applied (`.clinerules` §4): authentication/RBAC, backend API, multi-tenant
and branch isolation, audit/denial recording, frontend mirror and gating, documentation (§11/§12). Non-negotiables: scope
from the token only; foreign branch/tenant is a non-disclosing `404`; denials recorded; one tenant key; no secret in code,
report, register or commit. Documents read: the Docs Index, `POB-32`/`POB-33` records as the format, the `VS-04` report,
`common/{permissions,auth}.py`, `identity/{main,routes,staff_admin}.py`, `identity/tests`, `frontend/lib/{auth,staff-policy}.js`,
`pages/staff.js`.

**8 — Publication.** On `hackathon-mvp`, staged by path, the complete diff reviewed, a credential scan over the staged
content (the only match is the pre-existing synthetic test-account password constant, a context line): the `feat` commit
was amended once **before** it was pushed — a PowerShell here-string artefact had put a UTF-8 BOM at the start of the
message — and the published SHA is the clean commit. No force-push, no published history rewritten. Remote verified with
`git ls-remote origin hackathon-mvp`.

| SHA | Subject |
|---|---|
| `58efe2a` | `feat(pob-34)` — the grant, the branch confinement of the four staff routes, the rewritten and new tests, the mirror and the scope-filtered pickers |
| `1ba83da` | `docs(pob-34)` — this entry, the `POB-34` decision record, the `VS-04` report amendment §12 and Docs Index Revision 188 |

---

## §130 — 2026-12-14 — `POB-35`: `VS-02`, `VS-03` and `VS-04` accepted, every limitation logged as a follow-up, and `VS-04-FU-01` prepared — not implemented

**1 — Instruction and authority.** The Product Owner's instruction of 2026-12-14, given to the standing AI delegation
loop: record formal acceptance of `VS-02`, `VS-03` and `VS-04`, log their outstanding limitations as follow-ups, and
deliver a **preparation-only** package for `VS-04-FU-01` — Scheduled Role Operations and Staff Workflow Integration.
**Explicitly excluded:** code, schema, migration, database access, build and deployment; `VS-05`.

**2 — The record.** **`POB-35`** —
`docs/decisions/AMSDP_POB-35_VS-02_VS-03_VS-04_Acceptance_and_Follow_Ups_Decision_Record_V1.0.md`. The next valid
identifier after `POB-34`; nothing reused, nothing historical amended. The acceptance is the Product Owner's act; the
record, the follow-up identifiers and the analysis are the agent's, and the record says so.

**3 — What was accepted.**

| Slice | Criteria | Acceptance | Evidence level, unchanged |
|---|---|---|---|
| `VS-02` | 5 of 5 (report §13) | **ACCEPTED 2026-12-14** | `IMPLEMENTED · TESTED` — not `VERIFIED` |
| `VS-03` | 5 of 5 (report §2) | **ACCEPTED 2026-12-14** | `IMPLEMENTED · TESTED` — not `VERIFIED` |
| `VS-04` | 7 of 7 (report §2; criterion 4 as amended by §12 / `POB-34`) | **ACCEPTED 2026-12-14** | `IMPLEMENTED · TESTED` — not `VERIFIED` |

Acceptance did **not** upgrade an evidence level, close a gate, authorise `VS-05`, or amend a published report: each
completion report keeps its `READY FOR PO REVIEW` status line as the record of what it said when it was issued.

**4 — The follow-ups, as recorded in `POB-35` §4.**

| Follow-up | The limitation | State |
|---|---|---|
| `VS-04-FU-01` | no cancellation endpoint; settlement only on role routes; `/staff-roles` and `/onboarding` unlinked | **PROPOSED — PREPARATION PACKAGE DELIVERED**, no system change |
| `VS-04-FU-02` | `GATE-MIG` for `amsdp`: `b7f3c1a90d24` + `c4e7a1b93f28` applied to `amsdp_test` only; `amsdp` at `d1a4c7e92b38` | OPEN |
| `VS-03-FU-01` | `GATE-MSG` unpassed: invitation delivery and contact verification not delivered, never faked | OPEN |
| `VS-03-FU-02` | pre-existing `alembic check` drift, reported not repaired | OPEN |
| `VS-02-FU-01` | owner decision D (doctor-only queue-calling) open and off; `ORG_TYPES` is a vocabulary, not a privilege | OPEN — PO decision |
| `VS-02-FU-02`, `VS-03-FU-03`, `VS-04-FU-03` | `VERIFIED` not reached for the three slices (no deployment, no browser; `next build` not run for `VS-03`/`VS-04`) | OPEN — one deployment closes all three |

`VT-OPEN-3` (closed by `POB-34`), `VT-OPEN-2` (false; closed by `POB-33`) and the `branch_admin` branch-management gap
(closed by `POB-32`) are **closed**, not follow-ups, and the record says so.

**5 — The `VS-04-FU-01` preparation package.**
`docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md` —
`PREPARATION ONLY — PROPOSED — NOT AUTHORISED`, evidence `INSPECTED`. Ten deliverables, each separating `[EXISTING]`
facts (with `file:line`) from `[PROPOSED]` changes and `[QUESTION]`s:

| Deliverable | The package's position |
|---|---|
| Approach, architecture impact | **settlement ≠ effectiveness**: the token's `role` claim is what authorisation reads (`common/auth.py:374, 402`) and it lives 12 h (`identity/models.py:25`), so a timer alone would leave a signed-in person's role stale. Recommends **Option C** — resolve the effective role at the authorisation boundary (read path) and settle by an in-process sweep |
| Exact surface | one new route (`POST …/{assignment_id}/cancel`), changes in `common/auth.py` (both auth functions, one shared helper) and `identity/main.py` (the sweep); **no model change**; frontend: one `AppShell` nav entry, one public onboarding CTA, i18n keys in `bn` and `en`, optional Cancel control |
| Migration | **none expected**, with each column/index reason listed (`status`, `reason`, `action`, `superseded_by`, `idx_staff_assignment_due` all already exist) |
| Authorization, tenancy, branch | nothing relaxed; the new read is tenant-filtered by the token; `404` non-disclosing for cross-tenant/branch/unknown; `409` on a non-`scheduled` row; `staff.manage` gate; the background loop is named as a principal-less actor and bounded |
| Failure, retry, concurrency, timing | idempotent sweep, index-arbitrated races, status-guarded cancellation, automatic catch-up, one clock (UTC), `effective_from <= now` |
| Test plan, acceptance criteria | 17 named properties across four modules; 8 signable acceptance criteria; 4 mutation checks; `amsdp_test` + `amsdp_test_runner` only |
| Gates | `GATE-IMPL` **not passed**; `GATE-PROTECTED-FE` **not passed** (`AppShell.js` named by the gate; recommends treating `pages/public/index.js` as protected); `GATE-MIG` **not engaged**; `GATE-TESTDB` recorded MET; `GATE-BIZDATA`/`GATE-CRED`/`GATE-SEED` not engaged |
| Dependencies, risks, questions | 10 risks with mitigations; 10 questions `O-VS04FU01-1…10`; `Q-3`/`Q-5` quoted verbatim and dispositioned **carried, not closed** |
| Sequence, estimate | W0–W6, **≈ 6 eng-days**; the frontend half cannot start before `GATE-PROTECTED-FE` |
| References | `POB-35`, this register §130, Docs Index Revision 189, the `VS-04` report §8.4/§8.5/§12.7.4/§12.7.5, the `VS-03` report §7.3 |

**6 — What was *not* done.** No code, no schema, no migration, no database access (`amsdp` was not opened, queried,
migrated, seeded or reset), no build, **no test run** (there was no code to test — nothing here is claimed `TESTED`),
no deployment, no `VS-05`, no rewrite of published history. `GATE-MIG` remains open.

**7 — What this entry does not claim.** `VS-04-FU-01` is **not implemented, not tested, not verified and not accepted**;
it is a proposal awaiting `GATE-IMPL`, `GATE-PROTECTED-FE` and the Product Owner's answers to §10.5 of the package.
Nothing in this cycle reached `VERIFIED`. Skills: **none installed**, none claimed.

**8 — Governance and skill compliance.** Domains applied (`.clinerules` §4): documentation (§11/§12); authentication/RBAC;
multi-tenant and branch isolation; concurrency/timing; audit; database-schema assessment. Non-negotiables: no secret
read, quoted or written; no capability or test claimed that was not verified; the tenant key stays `organization_id`;
cross-tenant/branch still fails closed with `404`; nothing historical amended. Documents read: the Docs Index, the task
list §4.1 and §`VS-04`, the three completion reports, `POB-34`, the `DR-WORK-03` brief (`Q-3`, `Q-5`),
`common/{auth,models,permissions}.py`, `identity/{main,routes,staff_admin,models}.py`, `identity/Dockerfile`,
`docker-compose.yml`, the two Alembic revisions, and the frontend files named in the package §4.4.

**9 — Publication.** Docs-only, on `hackathon-mvp`, staged by path and reviewed as a complete diff (4 files, 872
insertions, 0 deletions): the `POB-35` record, the `VS-04-FU-01` preparation package, the Docs Index `decisions/` row
**and Revision 189**, and this entry. No application file, migration, `.env` or generated artefact is in the commit. The
`docs(pob-35)` SHA was recorded here by a small follow-up docs commit (a commit cannot contain its own hash), as §129
did; the remote is verified with `git ls-remote origin hackathon-mvp`.

| SHA | Subject |
|---|---|
| `7d42846` | `docs(pob-35)` — the acceptance record, the `VS-04-FU-01` preparation package, Docs Index Revision 189 (with the `decisions/` row) and this entry |

---

## §131 — 2026-12-14 — `VS-04-FU-01` implemented: the database decides the effective role on every request, a 30 s settlement sweep, and a cancel route for scheduled assignments

**1 — Instruction and authority.** The Product Owner's authorisation of `VS-04-FU-01` (2026-12-14) on the basis of the
preparation package, with the answers it asked for: `O-VS04FU01-1` yes (the token's `role` claim is advisory), `-2`
**C1** (the switched-session branch claim kept and re-validated per request), `-4` 30 s sweep, no per-activation audit
row, staleness signal that never fails readiness, `-5` `effective_role` in the GET from the same resolver, `-6` only
`scheduled` rows cancellable, `-7` a Cancel control on the screen, `-8` disabled staff still settle, `-9` the public
landing page treated as protected, `-10` `Q-3`/`Q-5` **carried, not closed**. `GATE-PROTECTED-FE` was **not** passed:
`frontend/components/AppShell.js` and `frontend/pages/public/index.js` were **not edited**. No schema change, no
migration, no new dependency or container, no seed, no credential change, no deployment, no `VS-05`.

**2 — What was built.** `backend/common/role_resolution.py` (**new**) — one tenant-scoped resolver
(`effective_assignment`, `resolve_effective_role`, `RoleResolutionError`): `active` rows apply; `scheduled` rows apply
from `effective_from <= now` (a due-but-unsettled row is the truth from its instant); `ended`/`cancelled` never apply;
zero rows (or a missing table) fall back to `staff_users.role`; history with no applicable interval **fails closed**.
`backend/common/auth.py` — both `get_current_user` and `get_optional_user` build the principal through one
`_resolve_principal` helper; the token's `role` claim is advisory; `switched_branch: True` is written only by
`POST /api/v1/staff/session/branch` and honoured only while `branch_permitted` (with the shared
`is_organization_wide_role`) still allows it, re-validated every request; capability grants and doctor assignments
still load per request. `backend/identity/staff_admin.py` — `settle_due_assignments()` sweep pass; `settle_assignments`
locks due rows `FOR UPDATE` against the cancel race; `POST /api/v1/staff/users/{user_id}/role-assignments/{assignment_id}/cancel`
(`staff.manage`; `_managed_user` scope; assignment looked up inside it; `409` if not `scheduled`; `cancelled` history
row with actor + optional reason; one `staff.role_assignment_cancelled` audit event); GET `effective_role` and
`effective_branch_id` from the resolver (null when unresolvable). `backend/identity/settlement.py` (**new**) +
`identity/main.py` lifespan — a guarded 30 s loop, structured log line per non-zero pass, failure counter, loop never
dies; `install_health(..., extra_ready=…)` publishes `role_settlement` beside readiness and never turns it into a 503.
Frontend (non-protected): `lib/staff-roles.js` `canCancelAssignment` + `cancelPath`; `pages/staff-roles.js` Cancel
control on `scheduled` rows only, `409` → conflict message; four i18n keys in `bn` and `en`.

**3 — What was NOT done.** The two protected frontend files were not edited; the exact required changes are stated in
the report §6.2 (an `AppShell` `NAV` entry `{ href: '/staff-roles', perms: ['staff.manage'], key: 'staffRoles' }` with
top-level `staffRoles` in both locales; a public landing-page CTA to `/onboarding` with `pubOnboardingCta` in
`lib/public/content.js`) and their tests (prep #14, #15 and the nav key of #16) were not written. No migration, no
deployment, no browser run, no mutation checks; the whole `backend/tests` directory, `appointment/tests`,
`queuing/tests` and `scheduling/tests` were not run. `VS-05` untouched; `D-PICK-1` untouched.

**4 — Tests and real results** (all on `amsdp_test` via `_tools/amsdp_test_db_env.ps1`, `amsdp_test_runner`, alembic
`c4e7a1b93f28`; never `amsdp`): `tests/test_staff_invitations_and_roles.py` **34 passed** (17 new);
`identity/tests/test_staff_admin_surface.py` + `tests/test_doctor_multibranch.py` **48 passed** (1 + 3 new);
`organization/tests patient/tests doctor/tests audit/tests` **356 passed, 1 skipped**; the auth regression set
(`identity/tests`, `role_coverage`, `staff_read_authorization`, `security`, `platform_admin`, both `vs01` modules,
`doctor_multibranch`, `operating_branch_guard`, `denial_audit`, `doctor_scope_isolation`, `read_gate_declarations`,
`service_import_modes`) **345 passed**; frontend **1,113 tests: 1,111 passed, 2 skipped (pre-existing), 0 failed**.
`V1-OPEN-1`'s pinning test in `tests/test_vs01_tenant_authorization.py` was updated to the decided contract and renamed
(`test_a_role_change_takes_effect_on_the_next_request_without_reissue`); no assertion was weakened. Full detail,
including the one development-time test-helper error that settlement correctly refused, is in the report §7.

**5 — Evidence level.** `IMPLEMENTED · TESTED`. **Not `VERIFIED`** (no deployment, no live call, no browser — and
`VS-04-FU-02` keeps the feature undemonstrable on `amsdp`) and **not `ACCEPTED`** (`GATE-PO-ACCEPT` is the Product
Owner's).

**6 — Governance and skill compliance.** Domains applied (`.clinerules` §4): authentication/RBAC; multi-tenant and
branch isolation; concurrency/timing; audit; documentation. Non-negotiables: no secret read, printed or written; the
principal's org from the token only; cross-tenant/branch still fails closed with `404`; denials recorded; tenant key
`organization_id`; append-only history untouched (byte-identical prefix asserted); no schema change; protected files
untouched; no capability or test claimed that was not run. **Skills: none installed**, none claimed. Deviances named:
the resolver lives in `common/role_resolution.py` (not `identity/staff_admin.py`) because `common.auth` cannot import
the identity package; the sweep lives in `identity/settlement.py`.

**7 — Documents written.** `docs/implementation/AMSDP_VS-04-FU-01_Implementation_Report_V1.0.md` (**new**, this
cycle), register §131 (this entry) and Docs Index Revision 190. No historical document was moved, renamed or amended.

**8 — Publication.** Committed on `hackathon-mvp` under `.clinerules` §14; the `feat(vs-04-fu-01)` SHA is recorded
below by a follow-up docs commit (a commit cannot contain its own hash), and the remote is verified with
`git ls-remote origin hackathon-mvp`.

| SHA | Subject |
|---|---|
| `9bc5ac2` | `feat(vs-04-fu-01)` — the resolver, the auth-boundary change, the sweep, the cancel route, the permitted frontend and the tests |
| `eb7fd81` | `docs(vs-04-fu-01)` — the implementation report, register §131 and Docs Index Revision 190 |

## §132 — 2026-12-15 — PO review correction `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01` applied to `VS-04-FU-01`: an assignment can never become effective early

**1 — Instruction and authority.** The Product Owner's review correction of 2026-12-15: the 2026-12-14 implementation
(§131) treated an `active` assignment row as applicable **without** re-checking `effective_from <= now`; rejected — an
assignment must never become effective before its `effective_from`, whatever the status column says. The correction
also required (a) the tests to run from **one controlled instant**, not the wall clock, and (b) the published `VS-04`
never-early assertion to be **kept, not weakened**. No Product Owner acceptance is claimed. No schema change, no
migration, no seed, no credential change, no deployment, no frontend change, no `VS-05`.

**2 — What changed.** `backend/common/role_resolution.py`: `LIVE_STATUSES = ("active", "scheduled")`; new `now_utc()`;
the loop skips any status outside `LIVE_STATUSES` and returns the first row (ordered `effective_from DESC`) whose
`effective_from <= moment` — **identical gating for `active` and `scheduled`**; module and function docstrings rewritten
(*the instant decides, not the status column*). `backend/identity/staff_admin.py`: `_now()` returns
`role_resolution.now_utc()`, so settlement and resolution share one clock and one `monkeypatch` controls both.
`backend/tests/test_staff_invitations_and_roles.py`: the `VS-04` *t−1s / t* test and the existing-token test now pin
`now_utc` at *t−1s* then *t* (the `datetime.now(...)` wall-clock hack is removed); two new tests —
`test_a_future_dated_active_row_does_not_apply_and_the_predecessor_stands` and
`test_a_due_unsettled_scheduled_row_applies_at_its_instant_without_the_sweep`; the criterion-2 test now also asserts the
role-assignment GET reports the **old** role at *t−1s*. Unchanged: the tenant filter, the zero-row fallback to
`staff_users.role`, the fail-closed `RoleResolutionError`, and the single shared resolver. **Stated consequence:**
eligibility is read on the process clock; the services run on one host and read one clock.

**3 — What was NOT done.** No frontend change and no `npm test` re-run; no migration, seed, deployment or browser run;
the remaining prep §8.4 mutation checks, the whole `backend/tests` directory, `appointment/tests`, `queuing/tests`,
`scheduling/tests` were not run. `VS-04-FU-02`, `GATE-PROTECTED-FE`, `Q-3`, `Q-5` and `D-PICK-1` remain exactly as
recorded in §131.

**4 — Tests and real results** (all on `amsdp_test` via `_tools/amsdp_test_db_env.ps1`, `amsdp_test_runner`, alembic
`c4e7a1b93f28`; never `amsdp`). Targeted selection (`inactive_at_t_minus_one_second or future_dated_active or
due_unsettled or effective_for_an_existing_token or settlement_sweep_activates or read_reports_the_resolved`)
**6 passed**, 30 deselected, 13.53 s. `tests/test_staff_invitations_and_roles.py` **36 passed** in 145.69 s. The auth
regression set (13 modules as listed in §131) **345 passed** in 336.31 s. `organization/tests patient/tests doctor/tests
audit/tests` **356 passed, 1 skipped** in 757.32 s. Two temporary mutations of the resolver loop were run and then
removed: "trust `active` without the instant gate" → **1 failed, 1 passed** (the future-dated-`active` test fails); "no
instant gate at all" → **4 failed** (every never-early test fails). After removal the four never-early tests were
re-run **4 passed** in 9.37 s and the tree checked with `git diff --stat` (three files only).

**5 — Evidence level.** `IMPLEMENTED · TESTED` — **returned for PO review**. **Not `VERIFIED`** (no deployment, no live
call, no browser) and **not `ACCEPTED`** (`GATE-PO-ACCEPT` is the Product Owner's).

**6 — Governance and skill compliance.** Domains applied (`.clinerules` §4): authentication/RBAC; multi-tenant
isolation; queue/scheduling and effective-time semantics; audit; documentation. Non-negotiables: no secret read,
printed or written; the tenant filter and the fail-closed rules untouched; tenant key `organization_id`; no schema
change; protected files untouched; `amsdp_test` only; no result recorded that was not measured. **Skills: none
installed**, none claimed. Deviation 3 of the report §9 is **withdrawn** by this correction; no other deviation.

**7 — Documents written.** `docs/implementation/AMSDP_VS-04-FU-01_Implementation_Report_V1.0.md` **revised in place**
(new §11; §2, §7.1, §7.3, §7.4, §9, §10 updated), register §132 (this entry) and Docs Index **Revision 191**. No
document added, moved, renamed or deleted; no migration-manifest entry required. Revision 190's measurement of the
report is preserved as history; Revision 191 records the new measurement.

**8 — Publication.** Committed on `hackathon-mvp` under `.clinerules` §14. The two main SHAs are recorded below; a
small follow-up docs commit corrects the evidence-table wording in report §7.3 and re-records the report measurement in
Docs Index Revision 191 (`git log -- docs/implementation/AMSDP_VS-04-FU-01_Implementation_Report_V1.0.md`). The remote
is verified with `git ls-remote origin hackathon-mvp`.

| SHA | Subject |
|---|---|
| `4786902` | `fix(vs-04-fu-01)` — the resolver gate, the shared clock and the tests (the correction) |
| `114ef78` | `docs(vs-04-fu-01)` — the report §11, register §132 and Docs Index Revision 191 |

---

## §133 — 2026-12-15 — `VS-05` implemented and tested: receptionist (optional, branch-scoped), floor assistant and doctor assistant as distinct server-enforced roles, and no clinical capability for any of them

**1 — Authority and scope.** Product Owner standing instruction `AMSDP-PO-STANDING-VS05-16-AUTH-01`
(implementation of VS-05 … VS-16), Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md`
§6 VS-05 (P1–P13), Architecture V1.3.3 §F.2–§F.4, decisions `POB-03`…`POB-08`, `POB-18`. Standing
authority is not authority to make Product Owner decisions; none was made.

**2 — What was built.** `floor_assistant` (branch + floor; doctor scope = doctors with an active
`schedule_sessions` row on that floor) and `doctor_assistant` (one assigned doctor + branch + floor)
added to `PERMISSIONS` with their own baskets; `DOCTOR_SCOPED_ROLES` is the one doctor-scope rule
and the literal `role in ("doctor", "assistant")` checks in appointment/queue code were replaced by
`auth.doctor_scope() is not None`. Reception optionality (`POB-05`): `organizations.config["reception"]`
with GET/PUT `/api/v1/orgs/{org_id}/reception-config` (`org.manage` write, 404 foreign tenant,
audited); when disabled, `AuthContext.has_capability` refuses every receptionist capability and the
login payload carries `reception_enabled: false` so the mirror withholds the controls. Scope is
validated by `identity.staff_admin._scoped_role_scope` on invitation and assignment (branch
required; floor required for the two assistants, must belong to the branch and the caller's
organisation — foreign is 404; doctor required for `doctor_assistant`). `resolve_effective_scope`
returns role/branch/floor/doctor; `AuthContext` carries `floor_id` and `reception_enabled`. New
migration `d5b9e3f1a742` (additive, idempotent: `staff_role_assignments.floor_id`,
`staff_invitations.floor_id`, `staff_invitations.doctor_id`). Frontend: permission mirror, role
ladder/labels, a landing surface (`lib/role-surface.js`, `pages/workspace.js`), reception gate in
`hasPermission`. `AppShell.js`, `pages/public/index.js` and `pages/login.js` untouched
(`GATE-PROTECTED-FE`).

**3 — What was NOT done.** No deployment, no live API call, no browser run. `amsdp` was not
touched — the migration was applied to the dedicated test database `amsdp_test` only (DDL through
the script's documented `-DbUser amsdp -Database amsdp_test` fallback because the least-privilege
runner holds DML only; revision read back as `amsdp_test_runner` = `d5b9e3f1a742`). The legacy
`assistant` role is unchanged; its mapping is `M-12` / `Q-C` (`B-9`), still open. `Q-3`, `Q-5`,
`D-PICK-1`, `VS-04-FU-02` remain open exactly as recorded. Remaining `backend/tests` modules outside
the 13 named in the report, the browser suite and mutation checks were not run.

**4 — Tests and real results** (all on `amsdp_test` via `_tools/amsdp_test_db_env.ps1`,
`amsdp_test_runner`, alembic `d5b9e3f1a742`). `tests/test_operational_role_surfaces.py` **9 passed**
(16.58 s). `tests/test_branch_read_authorization.py identity/tests` **127 passed** (123.04 s).
`appointment/tests queuing/tests` **331 passed, 3 failed** — the 3 were
`queuing/tests/test_queue.py::TestQueueEnqueueBranchOwnership` and reproduce identically on a clean
worktree of `c002d87` (pre-VS-05): the fixtures forged a token `role` the DB-decided role supersedes
since `VS-04-FU-01`; fixtures rebuilt on the staff row, assertions unchanged, `test_queue.py`
**103 passed** (118.35 s). `doctor/tests patient/tests audit/tests scheduling/tests` **175 passed**
(509.22 s). Final combined run (13 `backend/tests` modules + `organization/tests`) **640 passed,
1 skipped** (2706.33 s). Frontend `npm test` **1,119 tests — 1,117 passed, 0 failed, 2 skipped**
(5,962 ms). Pinned expectations updated without weakening: `test_branch_read_authorization.py`
(tenant set + the two new roles), `frontend/tests/staff-policy.test.mjs`,
`queue-announcement-pack-read.test.mjs`, `queue-slip-visibility.test.mjs`.

**5 — Evidence level.** `IMPLEMENTED · TESTED — READY FOR PO REVIEW`. Not `VERIFIED` (no deployment,
live call or browser). Not `ACCEPTED` — acceptance is the Product Owner's act.

**6 — Governance and skill compliance.** Domains applied (`.clinerules` §4): authentication/RBAC;
multi-tenant data; backend API; schema/migrations; frontend; audit; documentation. Non-negotiables:
no secret read/printed/written; tenant from the token only; non-disclosing 404; denials recorded;
`organization_id` the only tenant key; no clinical capability; protected files untouched; `amsdp` not
touched; no claim beyond measured. **Skills: none installed, none claimed.** Stated deviations for PO
review: (a) `doctor.read` granted to the two new roles (Architecture §F.3 shows “—”) because WPA-1
F-5 gated the directory reads the worklist uses — read-only, confined by `doctor_scope`;
(b) reception defaults to **enabled** (`POB-05` sets no default; preserves existing behaviour);
(c) `/workspace` not linked from the protected `AppShell.js`.

**7 — Publication.** Report: `docs/implementation/AMSDP_VS-05_Operational_Role_Surfaces_Implementation_Report_V1.0.md`;
Docs Index Revision 192. Commits and SHAs recorded in **§134** after the §14 push.

---

## §134 — 2026-12-15 — `VS-05` publication record

| Commit | Contents |
|---|---|
| `8f86356` | `feat(vs-05)` — the two new role baskets and scope rules, optional reception, migration `d5b9e3f1a742`, backend and frontend tests |
| `ae9ca71` | `docs(vs-05)` — the implementation report, register §133 and Docs Index Revision 192 |

`git ls-remote origin hackathon-mvp` = `ae9ca712d5061c148e4f28dd70c99a5ba704c732` = local `HEAD` at the time of
publication. Not deployed (no host change, no `amsdp` change). `VS-05` remains `IMPLEMENTED · TESTED — READY FOR PO
REVIEW`; **not `VERIFIED`**, **not `ACCEPTED`**.

---

## §135 — 2026-12-15 — `VS-05` PO closure (`AMSDP-PO-VS05-CLOSURE-01`): `POB-36`, `POB-37`, `POB-38` recorded; `VS-05` PO-ACCEPTED

**1 — The instruction.** Product Owner instruction `AMSDP-PO-VS05-CLOSURE-01` (2026-12-15) decided: (1) `doctor.read`
approved for `floor_assistant` and `doctor_assistant`, restricted by the existing `doctor_scope()` boundary; (2)
reception enabled by default for an organisation, an authorised organisation administrator may disable it; (3) `VS-05`
accepted subject to recording the decisions and completing documentation and evidence. Nothing outside that was done.

**2 — Decisions recorded (next valid identifiers; none reused).**

| Identifier | Decision | Document |
|---|---|---|
| `POB-36` | `doctor.read` approved for both assistant roles, confined by `doctor_scope()`, read-only, no clinical access | `docs/decisions/AMSDP_POB-36_Doctor_Read_For_Assistant_Roles_Decision_Record_V1.0.md` |
| `POB-37` | Reception enabled by default; the holder of `org.manage` (organisation administrator) may disable it | `docs/decisions/AMSDP_POB-37_Reception_Default_Enabled_Decision_Record_V1.0.md` |
| `POB-38` | `VS-05` accepted; `GATE-PO-ACCEPT` **PASSED 2026-12-15** for `VS-05`; limitations carried | `docs/decisions/AMSDP_POB-38_VS-05_Acceptance_Decision_Record_V1.0.md` |

**3 — Verification (no application code changed by this closure; two additive tests added).** Code inspection: the
five `doctor.read` routes (`doctor/main.py` ×2, `doctor/profile.py` ×3) all resolve through
`doctor/directory.py::scope_ids` / `may_view_doctor` (`scoped_doctor`), taking the assistant's scope from
`AuthContext.doctor_scope()`; `patient.clinical.*`, `doctor.manage`, `doctor.*` denied for both roles.
`DEFAULT_RECEPTION_CONFIG = {"enabled": True}`; `PUT /api/v1/orgs/{org_id}/reception-config` gated on `org.manage`,
foreign tenant 404, audited; disable behaviour unchanged from `POB-05`. Tests on `amsdp_test` (`amsdp_test_runner`,
alembic `d5b9e3f1a742`): `tests/test_operational_role_surfaces.py` **11 passed** (was 9; +2 closure tests
`test_pob36_…`, `test_pob37_…`) 22.02 s; `test_doctor_read_authorization.py test_doctor_directory_scope.py
test_doctor_scope_isolation.py test_role_coverage.py test_read_gate_declarations.py test_branch_read_authorization.py
test_vs01_tenant_authorization.py` **227 passed** 24.43 s; `organization/tests/test_organization.py` **21 passed**
34.55 s. No existing assertion removed or weakened.

**4 — Report and index.** VS-05 report amended in place with **§11** (§1–§10 stand as issued); Docs Index Revision
193 registers the three decision records and the report's new measurement.

**5 — Status.** `VS-05`: **`IMPLEMENTED · TESTED · PO-ACCEPTED (2026-12-15, POB-38)`** — evidence level unchanged,
**not `VERIFIED`** (nothing deployed, no browser run). Carried, not waived: `VERIFIED` (deployment + browser),
`GATE-PROTECTED-FE` (`/workspace` unlinked), `VS-04-FU-02` (`GATE-MIG` for `amsdp`), `M-12`/`Q-C` (legacy
`assistant`), `Q-3`, `Q-5`, `D-PICK-1`. Not run: remaining `backend/tests` modules outside the named set, the
browser/e2e suite, mutation checks.

**6 — Governance and skill compliance.** Domains (`.clinerules` §4): authentication/RBAC, multi-tenant isolation,
documentation (§11, §12). **Skills: none installed, none claimed.** Non-negotiables: no secret; tenant from token;
non-disclosing 404; denials recorded; `amsdp` untouched; every test named was run and reported at its real result;
acceptance recorded only after the evidence. Publication record in **§136**.

---

## §136 — 2026-12-15 — `VS-05` PO closure publication record

- **Branch:** `hackathon-mvp` (no force-push, no history rewrite).
- **Published commit:** **`a01500f9487d8a25251bcea0ae17a4537b14f789`** — `docs+test(vs-05): PO closure
  AMSDP-PO-VS05-CLOSURE-01 - POB-36 doctor.read, POB-37 reception default, POB-38 VS-05 accepted; two closure tests
  (11 passed), 227 + 21 regression passed on amsdp_test; not deployed, not VERIFIED`.
- **Files in the commit (7):** `backend/tests/test_operational_role_surfaces.py` (+2 closure tests);
  `docs/decisions/AMSDP_POB-36_…_V1.0.md`, `AMSDP_POB-37_…_V1.0.md`, `AMSDP_POB-38_…_V1.0.md` (new);
  `docs/implementation/AMSDP_VS-05_Operational_Role_Surfaces_Implementation_Report_V1.0.md` (§11);
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§135); `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (three decision rows, VS-05 report measurement, Revision 193). Not committed: `_tools/wpa1_routes.tsv` (pre-existing
  untracked, left in place).
- **Remote verified:** `git ls-remote origin hackathon-mvp` → `a01500f9487d8a25251bcea0ae17a4537b14f789
  refs/heads/hackathon-mvp`, equal to local `HEAD` at publication.
- **This §136 entry** is committed and pushed in the follow-up publication-record commit (§14.1 step 9).
- **Not done by this publication:** no deployment, no migration, no seed, no database write, no `.env` or credential
  change; `amsdp` untouched (`VS-04-FU-02` open); `VS-05` remains **not `VERIFIED`**.


## §137 — 2026-12-15 — `VS-06` implemented and tested: BMDC format validation, org-scoped duplicate conflict, truthful verification state, audited evidence record and the provider-independent adapter boundary

- **Authority.** Product Owner standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §6 VS-06
  (P1–P13). Status of the slice: **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`).
- **Added.** `backend/doctor/verification.py` (canonical BMDC format with one deterministic `422`
  `BMDC_FORMAT_MESSAGE`; tenant-scoped duplicate check → `409`; `BmdcRegistryAdapter` with
  `performs_lookup = False` whose `lookup()` returns `not_configured` and makes no network call).
  `backend/doctor/main.py` wires the rule into create/update and resets a stale `verified` to `unverified`
  when the registration number changes (same number re-saved in another case keeps it).
  `backend/doctor/profile.py` accepts `evidence_ref` (≤ 200 chars) and records `verification_method` and
  `evidence_ref` in the append-only `doctor.verification.update` audit row (BMDC number not echoed).
  `frontend/lib/facility.js::normalizeBmdcNumber` mirrors the rule; `frontend/pages/doctors.js` validates the
  form and sends `evidence_ref`; `frontend/lib/i18n.js` adds `invalidBmdc` and `bmdcEvidenceRef` (bn + en).
- **Open item created.** **`VS-06-OPEN-01`** — cross-organisation BMDC duplicate policy: not invented; the lookup
  never leaves the tenant and the test records the current behaviour for a future PO decision.
- **Not done.** No migration, no schema change, no DB-level unique index (deferred under `GATE-MIG`); no registry
  credential; no seed; no deployment; no `.env` change; `amsdp` / `amsdp_demo` untouched.
- **Tests (this session, `amsdp_test`).** Focused VS-06 selection **8 passed**; `tests/test_facility_doctor.py`
  **45 passed**; `test_doctor_directory_scope.py` + `test_synthetic_scenario_plan.py` +
  `test_doctor_read_authorization.py` **119 passed**; `test_doctor_multibranch.py` +
  `test_doctor_schedule_and_queue_scope.py` **56 passed**; frontend `npm test` **1,124 tests — 1,122 passed,
  2 pre-existing skips, 0 failed** (new `frontend/tests/bmdc-proofing.test.mjs`: **5 passed**).
- **Report.** `docs/implementation/AMSDP_VS-06_Doctor_Profile_BMDC_Proofing_Implementation_Report_V1.0.md`
  (15,799 B / 224 lines / `346AF0FCB4BAA19EF339285E3C97DCD1CD2C0DCCBAAE227F201218892E088848`).
- **Docs Index.** Revision 194 (new `implementation/` table row).
- **Carried open items unchanged.** `VS-04-FU-02`, `M-12` / `Q-C`, `Q-3`, `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE`.


## §138 — 2026-12-15 — `VS-06` publication record

- **Branch:** `hackathon-mvp` (fast-forward push, no force-push, no history rewrite).
- **Published commit:** **`b261427303062f415f80e9c70add4e5dd540c56e`** — `feat(vs-06): BMDC format validation,
  org-scoped duplicate conflict, truthful verification state, audited evidence and adapter boundary, frontend
  mirror`.
- **Files in the commit (11):** `backend/doctor/verification.py` (new); `backend/doctor/main.py`;
  `backend/doctor/profile.py`; `backend/tests/test_facility_doctor.py`; `frontend/lib/facility.js`;
  `frontend/lib/i18n.js`; `frontend/pages/doctors.js`; `frontend/tests/bmdc-proofing.test.mjs` (new);
  `docs/implementation/AMSDP_VS-06_Doctor_Profile_BMDC_Proofing_Implementation_Report_V1.0.md` (new);
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§137);
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (implementation table row, Revision 194). Not committed:
  `_tools/wpa1_routes.tsv` (pre-existing untracked, left in place).
- **Remote verified:** `git ls-remote origin hackathon-mvp` →
  `b261427303062f415f80e9c70add4e5dd540c56e refs/heads/hackathon-mvp`, equal to local `HEAD` at publication.
- **This §138 entry** is committed and pushed in the follow-up publication-record commit (§14.1 step 9).
- **Not done by this publication:** no deployment, no migration, no seed, no database write, no `.env` or
  credential change; `amsdp` / `amsdp_demo` untouched; `VS-06` remains **not `VERIFIED`**, **not `ACCEPTED`**.


## §139 — 2026-12-15 — `VS-07` implemented and tested: date-scoped availability (one-off extra sessions), expiring booking holds, and the six acceptance-criteria evidence runs

- **Authority.** Product Owner standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §6 VS-07
  (P1–P13). Status: **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`).
- **Added.** `common/slots.py` `template_covers_date` / `templates_for_date`; `scheduling/sessions.py`
  date-scoped projection keys and date-aware overlap (`_date_ranges_overlap`, effective ranges on
  create/update/preview); `scheduling/main.py` available-slots date-aware and excluding lapsed holds;
  `appointment/holds.py` (new: `hold_deadline`, `expire_due_holds`, `sweep_once`, `HoldSweep`);
  `appointment/main.py` (`hold_minutes`, `hold_expires_at` in the payload, hold set/cleared in
  `_apply_status_transition`, capacity count predicate, booking write expires due holds, sweep wired to
  startup/shutdown); `common/models.py` `Appointment.hold_expires_at` + `idx_appt_hold_expiry`; migration
  `a3f7c1d9e5b2` applied to **`amsdp_test` only** (`d5b9e3f1a742 -> a3f7c1d9e5b2`, via the documented
  `-DbUser amsdp` migration role).
- **Open items created.** `VS-07-OPEN-01` (recurring multi-month templates beyond the bookable horizon, P5);
  `VS-07-OPEN-02` (same-weekday/same-start partial unique indexes refuse date-disjoint sessions — conservative,
  needs a `GATE-MIG` index redesign).
- **Tests.** `tests/test_vs07_availability_holds.py` **9 passed** (criteria 1/3/4/5/6, one-off session, hold
  lifecycle/confirm/expiry, sweep wrapper). Five-module regression **140 green** after a `getattr` fix for the
  audit-test session doubles (first run 136 passed / 4 failed; `test_schedule_audit_coverage.py` **17 passed**
  on re-run). Broader batch (`scheduling_front_desk`, `wave2_scheduling_window`, `wave2_seat_allocation`,
  `overbooking_api`, `overbooking_contract`, `operational_role_surfaces`) **168 passed**. One batch
  (`scheduling/tests`, `appointment/tests`, four `tests/` modules) was **interrupted by the Ubuntu host
  becoming unreachable** and is reported as unexecuted, not passed (`.clinerules` §13.6). Frontend unchanged.
- **Report.** `docs/implementation/AMSDP_VS-07_Availability_Slots_and_Double_Booking_Implementation_Report_V1.0.md`
  (14,168 B / 171 lines / `2E1E1F705211BB4A4E3957F2DF9501CCE6EB9C6612DAECF5BBE9EAE261BCF7F5`).
- **Docs Index.** Revision 195 (new `implementation/` table row).
- **Not done.** No deployment; no migration on `amsdp`; no seed; no credential change.


## §140 — 2026-12-15 — `VS-07` publication record

- **Branch:** `hackathon-mvp` (fast-forward push, no force-push, no history rewrite).
- **Published commit:** **`16562fca557c32232002e604acade5018263c8f9`** — `feat(vs-07): date-scoped availability
  (one-off extra sessions), expiring booking holds, additive migration a3f7c1d9e5b2 on amsdp_test`.
- **Files in the commit (11):** `backend/common/slots.py`; `backend/scheduling/{main,sessions}.py`;
  `backend/appointment/main.py`; `backend/appointment/holds.py` (new);
  `backend/alembic/versions/a3f7c1d9e5b2_add_appointment_hold_expires_at.py` (new); `backend/common/models.py`;
  `backend/tests/test_vs07_availability_holds.py` (new);
  `docs/implementation/AMSDP_VS-07_Availability_Slots_and_Double_Booking_Implementation_Report_V1.0.md` (new);
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§139); `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (implementation table row, Revision 195). Not committed: `_tools/wpa1_routes.tsv` (pre-existing untracked).
- **Remote verified:** `git ls-remote origin hackathon-mvp` →
  `16562fca557c32232002e604acade5018263c8f9 refs/heads/hackathon-mvp`, equal to local `HEAD` at publication.
- **This §140 entry** is committed and pushed in the follow-up publication-record commit (§14.1 step 9).
- **Not done by this publication:** no deployment, no seed, no database write beyond the already-applied
  `amsdp_test` migration `a3f7c1d9e5b2`, no `.env` or credential change; `amsdp` / `amsdp_demo` untouched;
  `VS-07` remains **not `VERIFIED`**, **not `ACCEPTED`**; the interrupted regression batch remains
  unexecuted (Ubuntu host `192.168.68.108` unreachable at the time of writing).







