# AMSDP — Wave 1: Synthetic 90-Day Dataset — Implementation Report V1.0

**Date:** 28 November 2026
**Programme:** `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`
**Work package:** WP-01 — Wave 0 baseline evidence + **W1.1** (scenario definition) and
**W1.2** (repeatable generator)
**Status:** W1.1 **IMPLEMENTED / TESTED** (one sub-item open), W1.2 **IMPLEMENTED /
TESTED** (PostgreSQL apply not executed), W1.3 **NOT STARTED**
**Written to:** `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`
**Runbook:** `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` (first document
in that folder; the folder is one of the sanctioned subjects in `.clinerules` §11)

---

## 1. Why this package, and what it deliberately is not

The owner's instruction was explicit: execute the programme, do not produce another
audit. This package therefore stops reading and starts building — with the caveat
that the host it ran on has **no PostgreSQL server and no Docker**, so the write half
was proven against an isolated SQLite scratch database rather than the demo database.

Three things this package does **not** do, by design:

1. It does not modify `backend/seed/seed_demo.py`. That script keeps the live demo
   board alive for one organization around *today*; the 90-day multi-tenant dataset
   is a different deliverable with a different entry point and different ids. Merging
   them would either break the deployed demo or turn one script into two programs
   behind a flag.
2. It does not touch the Ubuntu demo database, run migrations, restart a service,
   commit or push. None of those is authorised, and none was attempted.
3. It does not create staff logins or queue displays — that is W1.3 and the
   display-scope item of W1.1, recorded below as open.

---

## 2. Baseline (Wave 0 evidence gathered before any code was written)

| Item | Value | How it was established |
|---|---|---|
| Branch | `hackathon-mvp` | `git branch --show-current` |
| HEAD | `32ae59a` — *docs: OA-1 manifest, T-10 and OA-8/B-2 plans…* | `git log --oneline -3` |
| Working tree | 3 modified, 11 untracked | `git status --porcelain` |
| Modified files | `.clinerules` (**owner edits — left untouched, not staged**), `docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | same |
| Python | 3.13.5 (`.venv`) | `.venv\Scripts\python.exe -c "import sys;print(sys.version)"` |
| SQLAlchemy / pytest | 2.1.9 / 9.2.0 | one-liner import probe |
| PostgreSQL on 127.0.0.1:5433 | **not reachable** (`TcpTestSucceeded = False`) | `Test-NetConnection` |
| PostgreSQL on 127.0.0.1:55432 | **TCP accepted, handshake timed out** — a forwarder with no live backend. `psycopg2` raised `OperationalError: connection to server at "127.0.0.1", port 55432 failed: timeout expired` even with `connect_timeout=4` | `TcpClient` connect probe + a `create_engine(...).connect()` attempt against `amsdp` |
| Docker CLI | **not installed** (`'docker' is not recognized`) | `docker ps` |
| Suite collectable without a DB | **yes** — `tests/test_collection_purity.py` passes | 2 passed in 5.79 s |
| SQLite can host the schema | **yes** — 31 tables created; canonical allocator returns `(1, 'T-DOC-1-001')`, `(2, 'T-DOC-1-002')` | probe script |

**Consequence, stated up front:** there is no database, service, browser or Docker on
this host. Anything that needs one is recorded as *not executed here*, never as
"verified".

---

## 3. What was built

| File | Role |
|---|---|
| `backend/seed/scenario_spec.py` (732 lines) | The scenario **specification**: 3 organizations, 6 branches, 8 floors, 13 departments, 15 rooms, 14 doctors, 25 weekly session patterns, the shift catalogue (morning 08:00–12:00, afternoon 14:00–18:00, **evening 19:00–23:00**), the per-phase status mixes, the 25 % cancellation target and band, the queue mixes, and the synthetic-identity rules. Pure constants — no imports from the app. |
| `backend/seed/scenario_plan.py` (1 419 lines) | The deterministic **planner**: `build_plan(anchor, seed, days)` → JSON-serialisable dataset; `summarise(plan)` → the W1.2 report; `validate_plan(plan, minimum_days)` → every invariant as readable failures. No database, no clock, no network. |
| `backend/seed/synthetic_scenario.py` (520 lines) | The **CLI + writer**: `--plan` (dry run), `--apply --confirm-write` (additive, idempotent, scratch-only), `--validate` (read-only). Preflight refuses production, unknown hosts and non-disposable database names; every token comes from `allocate_daily_token`. |
| `backend/tests/test_synthetic_scenario_plan.py` (342 lines) | 33 tests, **no database**: determinism, 90-day continuity, multi-tenancy, shifts, cancellation band *and per-day quota*, tenant isolation, synthetic identities, canonical token form, anchor-day queue states (8 seeds), vocabulary mirrors against the services, plus **five negative controls** that break a plan and require the validator to notice. |
| `backend/tests/test_synthetic_scenario_writer.py` (245 lines) | 15 tests against an **isolated SQLite scratch database** built from the product metadata: exact dataset, idempotent re-run (no new rows, no burned serial), tokens from the allocator, sequence high-water marks, `scn-` scoping, preflight refusals, `--apply` without `--confirm-write` refused, `--plan` opens no database, and no destructive SQL anywhere in the tool. |
| `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` | The operator runbook: safe commands, refusal rules, post-run checks, troubleshooting, recorded limitations. |

### 3.1 The design decision that made the testing possible

The generator is split into a **pure planner** and a **thin writer**. The planner
answers "what does 90 days across three tenants look like?" in milliseconds with no
I/O; the writer answers "how do these rows reach a database, idempotently, without
inventing a token?". That is why the 90-day shape — the part the owner actually cares
about — is covered by fast, deterministic tests that run on a laptop with no
PostgreSQL, while the write path is covered separately.

---

## 4. W1.1 acceptance mapping

Status vocabulary follows programme §0.4 and `.clinerules` §7: **IMPLEMENTED** = the
code exists and is reachable; **TESTED** = named tests actually ran and passed here;
**VERIFIED** = a second, independent artefact confirms it (a browser, a live API, a
database read-back in an authorised environment). Nothing in this package is
VERIFIED, and nothing is ACCEPTED.

| W1.1 requirement | Status | Evidence / note |
|---|---|---|
| Review current demo seed, models, Business Rules, credentials doc, tenant/branch/doctor relationships | **Done** | Read `seed_demo.py` (structure, `_seed_appointments`, `_seed_queue`, password-from-env rule), `common/models.py` (all 31 tables, partial unique indexes), `common/queue_tokens.py`, `appointment/main.py` (`VALID_TRANSITIONS`), `queuing/main.py` (`_TRANSITIONS`), `common/timeutil.py`, `common/phone.py`. |
| Repeatable scenario covering at least 90 calendar days | **TESTED** | `test_the_window_covers_ninety_continuous_days` — 90 days, every date populated, anchor inside. |
| Multiple synthetic organisations | **TESTED** | 3; `test_more_than_one_tenant_with_branches_rooms_and_doctors`. |
| Multiple branches per organisation | **TESTED** | 6 branches, ≥2 per organization; same test. |
| Multiple departments, rooms and doctors across branches | **TESTED** | 13 departments, 15 rooms, 14 doctors; one doctor works at two branches. |
| Distinct schedules and shifts, including evening 19:00–23:00 | **TESTED** | 25 session patterns → 48 weekday sessions; `spec.SHIFTS["evening"] == 19:00–23:00`; `test_every_evening_appointment_starts_between_19_and_23`. |
| Realistic distribution of appointment statuses and queue states | **TESTED** | 10 appointment statuses across the window; all six required queue states on the anchor day. |
| 20–30 % cancellation, deterministic, with a reported actual percentage | **TESTED** | Realised **25.00 %**; `test_the_cancellation_rate_lands_inside_the_band` (3 seeds) and `test_the_cancellation_quota_is_applied_per_organisation_day` (>100 organisation-days checked). |
| Synthetic patient identities that cannot be mistaken for real people | **TESTED** | Reserved mobile block `019999…`, `(synthetic demo record)` address marker, no NID, no DOB, `BMDC-SYN-` registrations; `test_patients_are_synthetic_and_unique`. |
| Each organisation has isolated users, patients, appointments and queue data | **Partly** | Patients/appointments/queue are isolated and tested (`test_no_row_crosses_a_tenant_boundary`). **Users are not created** — staff logins belong to W1.3. |
| Enough same-day appointments and queue entries for waiting / called / serving / completed / cancelled | **TESTED** | Anchor day: ~75 appointments, ~42 queue entries, all six states, forced deterministically — `test_the_anchor_day_can_demonstrate_every_queue_state` (3 seeds). |
| More than one display scope/language where supported | **Not done** | Organizations carry `locale` `bn`/`bn`/`en`, but **no `QueueDisplay` rows** are created, so the display-scope item is open. Recorded rather than claimed. |
| Document assumptions; no actual patient information | **Done** | Assumptions in the `scenario_spec.py` docstring, runbook §3.1/§7 and §8 of this report. |

---

## 5. W1.2 acceptance mapping

| W1.2 requirement | Status | Evidence / note |
|---|---|---|
| Deterministic generator, fixed seed, documented parameters | **TESTED** | `test_the_same_seed_and_anchor_produce_an_identical_plan` (SHA-256 equality); parameters documented in runbook §2.1 and §4. |
| Idempotent: repeated runs create no uncontrolled duplicates | **TESTED** | `test_the_write_is_idempotent` — second run `created=0`, identical tokens, unchanged `queue_sequences`. |
| Explicit modes for creating a fresh dataset and validating an existing one | **TESTED** | `--apply --confirm-write` and `--validate`; `test_plan_mode_touches_no_database`, `test_the_writer_creates_exactly_the_planned_dataset`. |
| Preflight checks that identify the target and refuse unknown / production-like targets | **TESTED** | Five refusal tests: production env, remote host, non-disposable name, unsupported dialect, plus the exact-match overrides. |
| Explicit confirmation flag for any database write | **TESTED** | `test_apply_without_confirm_write_is_refused` (exit 2, target printed, no session opened). |
| No destructive reset/truncate in the default path | **TESTED** | There is no destructive path at all; `test_the_tool_has_no_destructive_sql` scans the module for `DELETE FROM` / `DROP TABLE` / `TRUNCATE TABLE` / `.delete(`. |
| Generate entities in dependency order | **TESTED** | `INSERT_ORDER`: organizations → branches → floors → departments → rooms → doctors → doctor_branches → schedules → sessions → patients → appointments → queue entries; `test_the_writer_creates_exactly_the_planned_dataset`. |
| Appointments across the full 90 days with the 20–30 % target applied deterministically | **TESTED** | §4 above. |
| Varied times: morning, afternoon, evening and 7–11 PM | **TESTED** | Reference run distribution — morning 906, afternoon 599, evening 4 295. |
| No appointment outside the doctor's branch/schedule | **TESTED** | `test_no_appointment_sits_outside_its_doctors_session` (weekday, window, slot grid, branch, chamber), the validator, and a negative control. |
| Queue tokens created only through the canonical allocator | **TESTED** | `write_plan` calls `allocate_daily_token`; `test_every_token_comes_from_the_canonical_allocator`, `test_the_daily_sequence_holds_the_highest_serial`; a serial mismatch aborts the run. |
| All generated records obey tenant scoping and foreign keys | **TESTED (SQLite)** | `validate_dataset` is clean; `test_no_row_crosses_a_tenant_boundary`. PostgreSQL FK/partial-index enforcement is **not** proven here (§7, L-1). |
| Generator unit/integration tests against isolated scratch databases | **TESTED (SQLite scratch)** | 15 writer tests, each against a fresh in-memory database built from `Base.metadata`. A PostgreSQL scratch run remains outstanding. |
| Validation command/report: counts by org, branch, doctor, date, shift, status, cancellation % | **TESTED** | `dataset_report()` (read back from rows) and `summarise()` (from the plan); `test_the_database_report_matches_the_plan`. |
| README/runbook with safe commands and warnings | **Done** | `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md`. |

**W1.3 (demo accounts and role coverage): NOT STARTED.** Nothing here creates a staff
user, a password or a patient login, and no role journey was tested.

---

## 6. Evidence — the exact commands and their results

All commands were run from `e:\amsdp\backend` with the project virtual environment.

| # | Command | Result |
|---|---|---|
| 1 | `python -m pytest tests/test_collection_purity.py -q -p no:cacheprovider` | **2 passed in 5.79 s** — the suite collects with an unreachable database sentinel, so no module writes at import time. |
| 2 | `python -m pytest tests/test_synthetic_scenario_plan.py -q` | **33 passed in 2.38 s** (one failure found and fixed during the run: the first version asserted equal appointment counts across seeds, which is false — a seed changes occupancy; and one latent flakiness in the queue-state guarantee pass was found by widening that test to eight seeds and fixed). |
| 3 | `python -m pytest tests/test_synthetic_scenario_writer.py -q` | **15 passed in 10.58 s** (one failure found and fixed: SQLite emits `postgresql_where` indexes as plain UNIQUE, which rejected the two-branch doctor; the fixture now degrades those indexes during DDL only). |
| 4 | `python -m pytest tests/test_synthetic_scenario_plan.py tests/test_synthetic_scenario_writer.py tests/test_collection_purity.py -q` | **50 passed in 19.61 s**. |
| 5 | `python -m seed.synthetic_scenario --plan --anchor 2026-11-28` | Report printed, exit 0. Window 2026-10-14 → 2027-01-11 (90 days); **5 800 appointments**, **1 450 cancelled = 25.0 %**; **306 queue entries**; 3 organizations, 6 branches, 8 floors, 13 departments, 15 rooms, 14 doctors, 15 schedules, 48 sessions, 180 patients; by organisation 2 475 / 1 697 / 1 628; by shift morning 906, afternoon 599, evening 4 295; anchor day 75 appointments and 42 queue entries with states *called, cancelled, completed, in_consultation, skipped, waiting*. |
| 6 | SQLite schema probe (`create_all` + allocator) | 31 tables; `allocate_daily_token` → `(1, 'T-DOC-1-001')`, `(2, 'T-DOC-1-002')`. |

Not run, and not claimed: any command against PostgreSQL, the Ubuntu demo host, a
running service or a browser.

---

## 7. Findings raised while building the dataset

| ID | Finding | Severity | Status |
|---|---|---|---|
| **F-W1-01** | **The canonical token prefix is derived from `doctor_id[:6]`.** `token_for()` returns `T-<doctor_id[:6].upper()>-<serial:03d>`, so any two doctors whose ids share their first six characters issue *identical* token strings on the same day. Every synthetic doctor id starts with `scn-dr`, so the dataset legitimately contains `T-SCN-DR-001` for several doctors at once. Uniqueness is guaranteed per (doctor, day) — the product's actual guarantee, held by `queue_sequences` — and the DQD is rendered per doctor, so nothing is ambiguous in the queue itself. The risk is at a **shared** display or a printed slip read out of context, and it is exactly what MP-11 / W3.4 (configurable token numbering) exists to settle. | Medium (demo-visible, not a data defect) | **Open — recorded, not worked around.** The generator refuses to invent a different format; it uses the allocator and reports the consequence. |
| **F-W1-02** | **`seed_demo.py` formats tokens itself**, as `T-{doctor_id[-3:]}-{serial:03d}`, instead of calling `allocate_daily_token` — the module whose docstring says every enqueue must go through it ("never through `count(*)` of its own table"). Its hard-coded `DEMO_QUEUE_PLAN` tokens (`T-DR002-001`) are the visible symptom. | Medium | **Not changed in this package.** Rewriting the demo seeder's tokens changes the deployed demo dataset and any screenshot that shows it; that is a separate, owner-visible decision. Suggested follow-up: a W1-class task that switches `seed_demo.py` to the allocator and updates the hard-coded queue plan. |
| **F-W1-03** | **`queue_entries.token` has no UNIQUE constraint** (BR §24–§31 depend on the token identifying one patient for one doctor on one day). The guarantee lives only in `queue_sequences` plus application discipline. The synthetic dataset adds its own check — no duplicate `(doctor, date, token)` — in `validate_dataset`, and the plan validator rejects a duplicate serial before a write. | Low (defence in depth) | **Open, mitigated.** A database-level partial unique index would need a migration; out of scope for a data–generation package. |
| **F-W1-04** | **SQLite cannot express the product's partial unique indexes**, so an in-memory SQLite scratch database would refuse a doctor with two branches (`uq_doctor_one_primary` becomes a plain UNIQUE on `doctor_id`). | Test-harness only | **Worked around, and stated.** The test fixture degrades those indexes during DDL only and restores them immediately; the module docstring and §7 L-1 record that PostgreSQL enforcement is therefore not proven by this module. |

---

## 8. Limitations and assumptions (explicit, not implied)

**L-1 — No PostgreSQL apply has been executed.** This host has no usable PostgreSQL
and no Docker. Port 5433 is closed outright; port **55432 accepts a TCP connection but
never completes the PostgreSQL handshake** (`psycopg2` times out after 4 s), which is
what a stale port-forward with no live backend looks like — so the register's earlier
"port 55432 answers" is true at the socket level and false at the protocol level *in
this window*. All write evidence is therefore SQLite. The PostgreSQL-specific
guarantees (`uq_doctor_one_primary`, `uq_session_room_start`,
`uq_session_doctor_start`, FK enforcement, `INSERT … ON CONFLICT … RETURNING` under
real concurrency) are asserted by the *plan* validator and by the product's existing
tests, not by an apply here.

**L-2 — No staff accounts, no queue displays.** W1.3 and the display-scope item of
W1.1 are open. The dataset contains no `staff_users` row, no password, no
`queue_displays` row and no `tracking_tokens` row.

**L-3 — No `slot_allocations` rows.** The seat-allocation table is written by the
booking API when a seat is claimed; a seeded *history* has no seats to hold. Capacity
counting in the product uses appointment statuses, so booking a new patient into a
synthetic slot behaves correctly.

**L-4 — The anchor day's status spread is deliberately not clock-consistent.** At
19:00 the earlier evening slots may already be `COMPLETED` while a 21:00 slot is
`CONFIRMED`; the point of the anchor day is to contain every lifecycle state.
Making it clock-aware would make the dataset depend on the run time and lose
determinism — a worse trade for a reproducible demo. Recorded as an assumption.

**L-5 — The window is anchored on the facility's operational day** (Asia/Dhaka per
`common/timeutil.operational_today`), never the server's UTC date, matching BR §8 and
the GAP-03/GAP-25 fix already in place for the demo seeder.

**Assumption A-1 —** the reserved mobile block `019999…` is treated as never belonging
to a real subscriber. If an operator ever discovers a real number in that block, the
prefix in `scenario_spec.SYNTHETIC_MOBILE_PREFIX` must be changed and the dataset
regenerated; the plan validator enforces the prefix, so the change is one constant.

**Assumption A-2 —** 25 % (the midpoint of 20–30 %) is the right cancellation target
for a demo. It is a single constant (`CANCELLATION_TARGET`) and the per-day quota
derives from it, so changing it re-derives every day consistently.

---

## 9. Governance and Skill Compliance

Required by `.clinerules` §6. Every claim below is an instruction that was actually
applied in this package.

### 9.1 Governance documents consulted (per `.clinerules` §4 routing)

| Domain row | Documents opened and applied | How they shaped the work |
|---|---|---|
| Documentation: reading before planning (§12) | `docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` (§0.3, §0.4, W1.1–W1.3, §3.1, §6), `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | Determined the deliverable, the evidence standard and the report location. |
| Queue / scheduling / workflow transitions (Parts V–VII) | `docs/product/AMSDP_Business_Rules_V1.0.md` as applied through `backend/common/queue_tokens.py`, `backend/queuing/main.py` (`ACTIVE_STATUSES`, `_TRANSITIONS`), `backend/appointment/main.py` (`VALID_TRANSITIONS`, `CLOSING_STATUSES`) | Tokens go through `allocate_daily_token` only; every generated status is one the product can display and move; history chains use only legal edges. |
| Multi-tenant data, org/branch isolation | `backend/common/models.py` (tenant key `organization_id` on every table, partial unique indexes), `.clinerules` §3 | Every generated row carries `organization_id`, and the validator rejects any appointment, session or queue entry that crosses a tenant boundary. |
| Database schema / migrations | `backend/common/models.py`, `backend/alembic.ini` | **No schema change was made**, so **no migration was needed or created** — the correct outcome for a data-generation package, and the reason there is nothing to review for forward-only behaviour. |
| Audit / observability | `.clinerules` §3 (append-only audit, denials recorded) | The tool writes no audit row and deletes nothing; a refusal is printed and returned as exit code 2 rather than swallowed. |

### 9.2 Skills

**No skill package is installed in this workspace** (`.clinerules` §5 — verified: no
`.clinerules/skills/`, no `.claude/skills/`, no repo `skills/`). The domain rows that
apply to this package name no installed skill, so the governance documents above were
used instead. **No skill was used or claimed.**

### 9.3 Non-negotiables (§3) — checked one by one

| Non-negotiable | How it was honoured |
|---|---|
| Never log or expose secrets, tokens, JWT material or credentials | The tool prints the resolved host/port/database and **never** the password (`test_preflight_accepts_a_local_scratch_target` asserts the DSN password does not appear in the printed target). No credential exists in any new file. |
| Enforce access server-side; never trust the request body | Out of scope for a seed tool — it authenticates nothing and grants nothing; it creates no staff user and no token-bearing public surface. |
| Cross-tenant access fails closed with 404 | Untouched; no endpoint changed. The dataset exists to make tenant-isolation behaviour demonstrable (three tenants). |
| Tenant key is `organization_id` | Every generated row carries it, and the validator fails the plan if a patient, doctor, branch or room disagrees with the appointment's organization. |
| Audit trail append-only | The tool cannot delete anything (enforced by a source-scanning test) and writes no audit row, so nothing in the trail is rewritten. |
| Every schema change ships as a migration | **No schema change was made.** Models were read, never modified. |
| Never claim an unverified capability | §§4–5 use IMPLEMENTED/TESTED only; §7 lists what was **not** executed; nothing is called VERIFIED or ACCEPTED. |
| Do not use a tool/library merely because it was discovered | SQLite was introduced **only** as a scratch test harness because the host has no PostgreSQL — and its limitations are recorded (F-W1-04, L-1). |

### 9.4 Execution boundaries (§9) and programme §0.3

No migration, seed, truncate, delete or reset against any database; no service
restart, no deployment, no `docker` invocation; **no `git commit` or `git push`**; no
edit to the owner-modified `.clinerules`; no paid or live SMS/WhatsApp; no external
integration. The only writes were new files in the repository and rows in in-memory
SQLite databases that are discarded when the test process exits.

### 9.5 Output location (§11) and index (§12)

This report is at `docs/implementation/`. The runbook is at `docs/operations/` — one of
the subfolders §11 names, created by this package because it did not exist yet; that
placement rule is recorded here and in the Docs Index update so the choice is
auditable. No document was moved, renamed or overwritten, and every pre-existing
filename was checked for a collision before writing (no collision, no manifest entry).

### 9.6 Tests and verification actually performed

**50 passed in 19.61 s** across the two new test modules plus the collection-purity
guard, plus the CLI dry run recorded in §6. No test was skipped, no test was weakened,
and no product behaviour was changed to make a test pass. Five of the plan tests are
negative controls that deliberately corrupt a plan and require the validator to
object — so the validator is proven to fire, not merely to return an empty list. One
real defect was caught this way: the anchor-day queue-state guarantee could steal a
state it had already guaranteed, which the eight-seed test surfaced and the fix closes.

---

## 10. Next actions, in order

1. **Authorised PostgreSQL apply** (blocked on environment, not on code): create a
   scratch database, apply Alembic migrations to it, then
   `python -m seed.synthetic_scenario --apply --confirm-write` and record the
   `VALIDATION PASSED` output. That is what would move W1.2's write-side claims from
   TESTED (SQLite) to VERIFIED.
2. **Close the display-scope item of W1.1**: seed `QueueDisplay` rows (one per
   organization, Bangla and English) so the multi-display demonstration has scopes.
3. **W1.3 — demo accounts and role coverage**: staff users per role from environment
   passwords (never in source), patient access only through the tracking-token flow,
   and allowed/denied role tests.
4. **W3.2 — staff-side token slip** (reusing `.pqt-print-block` and the QR component
   already used on `frontend/pages/track/[token].js`), then **W3.4 / MP-11** to settle
   F-W1-01 by making the token prefix configurable.
5. **Follow-up on F-W1-02**: bring `seed_demo.py` onto the canonical allocator, with
   the demo board's tokens updated in the same change.

---

*Report written to `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`
on 28 November 2026. No file was renamed or migrated, so no manifest entry is due; the
Docs Index records this document under Revision 66.*
