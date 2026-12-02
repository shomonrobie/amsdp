# AMSDP — Multi-Branch Bangladeshi Demo Dataset: Implementation Report (V1.0)

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-02 |
| **Work package** | Complete the Bangladeshi multi-branch demo dataset and login environment |
| **Status** | Code, tests and documentation complete; dataset **verified on an isolated SQLite scratch database**; **not deployed**, PostgreSQL execution **not yet proven** |
| **Guide** | `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` |
| **Refresh plan** | `docs/deployment/AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` |
| **Register** | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §66 |

---

## 1. What was required, and what was delivered

| Requirement (instruction §) | Delivered |
|---|---|
| §1 One realistic organisation with a HQ and every branch; HQ oversight; per-branch staff and doctors | One organisation `demo-org-001` with a head-office branch (`kind: headquarters` in `branches.config`, no chambers) and four operating branches (Gulshan Main, Dhanmondi, Uttara, Chattogram) with Bangladeshi addresses, landlines, departments, floors and chambers. HQ oversight is `org_admin` (organisation-wide by the matrix) |
| §2 Logins for every supported role, correct org/branch/doctor scope, one demonstration password from `.env`, real authentication | **29 active accounts**: 1 `super_admin`, 2 `org_admin` (one is head of operations), 4 `branch_admin`, 4 `receptionist`, 4 `assistant`, **14 doctor logins** (one per doctor), each with `staff_doctor_assignments` where the role needs it. Password from `AMSDP_DEMO_PASSWORD` (per-account override optional); placeholders refused; every stored hash verified with `bcrypt.checkpw` in the test suite |
| §3 Realistic Bangladeshi people and patient data | **60 patients** (30 female / 30 male), age bands 0–12 (8), 13–17 (1), 18–39 (22), 40–59 (18), 60–79 (10), 80+ (1); Muslim, Hindu, Buddhist and Christian households; addresses across 20+ districts; one synthetic mobile block `01811220001…060`; no NID; no patient login |
| §4 Every doctor, every branch: profile, specialty, branch, schedule, appointments, queue, tokens, dates in Asia/Dhaka | 14 doctors each with speciality, qualification, chamber, branch assignment (one doctor at two branches), 2–7 weekly sessions, appointments in a 97-day window, and queue entries — live today for every doctor on duty, history for every doctor off duty. Six queue states guaranteed; all dates from the facility's operational day |
| §5 The programme's operating scenario and role journeys | Morning/afternoon/evening sessions including the exact 19:00–23:00 window; a Friday evening clinic; HQ, branch, reception, doctor, assistant, queue/token, public tracking and dashboard journeys all supported by seeded data (walk-through in guide §10) |
| §6 Seed safety and repeatability | Existing three-key guard, `AMSDP_ALLOW_DESTRUCTIVE_SEED`, production refusal and audit-trail protection untouched; the seed prunes only rows stamped `demo-seed`; a second run creates **zero** rows (proven); destructive `--reset` still gated |
| §7 Markdown documentation | `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` covering all thirteen required points, with **no credential values** |
| §8 Measurable evidence and automated tests | `--report` (read-only), `demo_scratch_selfcheck.py`, and three test modules (78 tests) asserting per-branch/per-doctor coverage, referential integrity, duplicates and repeatability |
| §9 No live deployment in this package | Ubuntu was not contacted; no container was rebuilt; no password changed; nothing written to `amsdp`. A deployment and refresh plan is provided and awaits approval |
| §10 Completion on evidence, not inspection | Every claim below is tied to a command and its real output |

---

## 2. Evidence (executed in this work package)

### 2.1 Test runs

| Command | Result |
|---|---|
| `python -m pytest tests/test_demo_seed_data.py tests/test_demo_multibranch_plan.py tests/test_demo_dataset_scratch.py -q` | **78 passed in 2.35 s** |
| `python -m pytest --collect-only -q` (whole backend suite) | **1 895 tests collected in 1.64 s**, no import error, no database connection during collection |
| `python seed/demo_scratch_selfcheck.py` | `SELF-CHECK PASSED: second run added nothing; no integrity or duplicate defect.` |
| CI run **46920346453** on commit `b40160f` (GitHub Actions) | **success** — `Backend — pytest on PostgreSQL 16` (two pytest steps: `-m "not seed"` then `-m seed`) and `Frontend — build and unit tests`; 13 min 00 s |

### 2.2 The dataset the tests read back (reference run, operational day 2026-12-02)

| Measure | Value |
|---|---|
| Organisations | 1 |
| Branches | 5 — 1 head office + 4 operating |
| Staff accounts | 29, all active (1 super_admin, 2 org_admin, 4 branch_admin, 4 receptionist, 4 assistant, 14 doctor) |
| Active doctor assignments | 18 (14 doctor accounts + 4 assistants) |
| Doctors | 14 |
| Schedules | 15 (the two-branch doctor has two) |
| Patients | 60 (30 female / 30 male) |
| Appointments | **1 770 across 97 distinct days** (2026-09-04 … 2026-12-09) |
| Appointment statuses | COMPLETED 1 264 · NO_SHOW 187 · CANCELLED 160 · CONFIRMED 61 · BOOKED 40 · AWAITING_CONFIRMATION 35 · CHECKED_IN 6 · IN_QUEUE 6 · IN_CONSULTATION 6 · RESCHEDULED 5 |
| Per branch (appointments) | Main 1 041 (8 doctors) · Dhanmondi 251 (3) · Uttara 248 (2) · Chattogram 230 (2) · Head office 0 |
| Queue rows | 45 — 27 today, 2 walk-ins |
| Queue states today | called 6 · waiting 7 · completed 6 · in_consultation 6 · skipped 1 · cancelled 1 |
| Integrity checks | appointments outside schedule **0** · wrong branch **0** · queue without appointment **0** · queue/appointment mismatch **0** |
| Duplicate checks | usernames **0** · staff mobiles **0** · patient mobiles **0** · appointment tokens **0** · appointment serials **0** · queue tokens **0** · queue positions **0** |
| Second seed run | created **0** rows in every table |

### 2.3 What these runs do **not** prove

* **PostgreSQL execution.** The dataset was written to a temporary SQLite database,
  and CI's `seed` step then executed `seed_demo.seed()` against **PostgreSQL 16** on a
  database built from scratch (run 46920346453, both jobs green — see register §66.6).
  That exercises the write path, not the whole report: the **report's numbers on
  PostgreSQL** are still unproven, because the SQLite run is what printed them. Step 5
  of the refresh plan produces them on the host.
* **A browser walk-through** of guide §10.
* **Live deployment** — deliberately out of scope (instruction §9).
* **`_tools/verify_demo_login.sh` syntax** — no Bash was available on the Windows
  workstation (`bash` is not installed), so the script's syntax was not machine-checked
  here. It derives usernames from the seed module and adds a shared-password fallback;
  it is exercised on the Linux host as step 5 of the refresh plan, and is recorded as
  **unrun** until then.

---

## 3. Files changed

| File | Lines | Change |
|---|---:|---|
| `backend/seed/seed_demo.py` | 2 156 | Dataset definition and writers rewritten: 5 branches, 29 accounts, 14 doctors, 60 patients, 16 schedule entries, 97-day deterministic plan, per-doctor queue plan, canonical tokens + `queue_sequences`, seed-owned pruning, placeholder-password guard, `--report` mode, UTF-8 console handling |
| `backend/seed/demo_dataset_report.py` | 322 | **New.** Read-only dataset report: counts, per-branch and per-doctor coverage, integrity and duplicate checks |
| `backend/seed/demo_scratch_selfcheck.py` | 143 | **New.** Seeds a throwaway SQLite database twice and gates on the report |
| `backend/tests/test_demo_seed_data.py` | 418 | Extended: head office, branch/address coherence, queue-plan and appointment-plan contracts updated to the new engine |
| `backend/tests/test_demo_multibranch_plan.py` | 306 | **New.** 25 database-free tests: structure, roles/logins, schedules without double-booking, plan invariants, password guard |
| `backend/tests/test_demo_dataset_scratch.py` | 349 | **New.** 21 tests against a written SQLite dataset, including authentication and repeatability |
| `.env.example` | 84 | One shared `AMSDP_DEMO_PASSWORD` instead of six `replace-me` per-account keys; rotation and refusal documented |
| `_tools/verify_demo_login.sh` | 89 | Account list derived from the seed module; shared-password fallback; wider output |
| `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` | new | The operator guide (§1–§13) |
| `docs/deployment/AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` | new | The deployment/refresh plan awaiting approval |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | — | Index rows + Revision 107 |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | — | §66 (this work package) |

`backend/seed/synthetic_scenario.py`, `scenario_spec.py`, `scenario_plan.py` and their
tests were **not** modified: the 90-day synthetic scenario remains the separate
workload scenario it was, and this package does not touch it.

---

## 4. Design decisions worth review

1. **One organisation, not three.** The programme's synthetic scenario uses three
   organisations to prove tenant isolation. The instruction forbids creating
   unrelated organisations merely to raise counts, so the demo is one organisation
   with a head office and four branches; tenant isolation continues to be demonstrated
   by the synthetic scenario's own tenant namespace (`scn-*`) and its tests.
2. **HQ as a branch record marked in `config`.** No schema change, no second tenant
   column, and the marker is visible to reports and to this documentation. The
   product does not enforce "exactly one head office" (guide §12.4).
3. **HQ oversight = `org_admin`.** The matrix has no HQ role; inventing one would
   change authority, which is a product decision (guide §12.1).
4. **Token numbering through existing configuration.** All 14 doctor ids share the
   prefix `DEMO-D`, so `token_for()` alone would print `T-DEMO-D-001` for every
   chamber (finding F-W1-01). The seed writes per-doctor prefixes into
   `organizations.config["token_numbering"]` — the same place `allocate_daily_token`
   reads — so seeded tokens and runtime tokens agree. If an existing organisation
   already carries a conflicting numbering block, the seed refuses rather than write
   ambiguous tokens.
5. **Queue derived from appointments.** The four ladder appointments (completed, in
   consultation, in queue, checked in) own the four live queue entries, so the two
   records cannot disagree; `cancelled` comes from an appointment cancelled after
   check-in, and `skipped` from a missed turn.
6. **97 days, not 7.** 89 past days + today + 7 ahead satisfies "at least 90 days" and
   gives dashboards real history while keeping a bookable week.
7. **The flagship doctor works every day.** The documented `doctor` login must land on
   a live board whatever weekday the demonstration is given, so that one persona keeps
   a daily chamber. Every other doctor keeps a realistic two-to-three-session week.
8. **Seeded appointments carry no `slot_allocations`.** Stated as a limitation (guide
   §12.5) rather than silently leaving a capacity hole: the demo needs to be able to
   book.

---

## 5. Governance and skill compliance (`.clinerules` §6)

### 5.1 Documents read in this work package

| Document | Use |
|---|---|
| `.clinerules` | Precedence, non-negotiables, routing, documentation placement, git authority |
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` — W0, W1.1, W1.2, W1.3 | The programme's demonstration scenario: 90 days, multi-branch, the 19:00–23:00 evening shift, the status/queue-state requirement, the per-branch-and-per-doctor account model, and "no destructive reset in the default path" |
| `docs/product/AMSDP_Business_Rules_V1.0.md` — §4, §5, §6, §7, §8, §15, §18, §24, §25, §26, §27, §28, §30, §31 | Tenant isolation, multi-branch structure, shared patient records, roles (doctor login optional), branch/doctor scope enforcement, schedules and availability, the ten appointment statuses, walk-ins as an entry source, the unified queue, manual queue management, priority without triage, token generation and daily numbering |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` — `demo/`, `deployment/`, `implementation/` rows and Revisions 104–106 | Where the new documents belong, and the revision-note format |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — §65 and the tail | The register's structure and evidence convention |
| `docs/demo/AMSDP_Demo_Credentials_V1.0.md` | The six existing accounts and their credential source (read and cited; **not modified** — owner-controlled) |
| The code, as the authoritative description of behaviour | `common/models.py`, `common/auth.py`, `common/permissions.py`, `common/queue_tokens.py`, `common/test_safety.py`, `common/timeutil.py`, `common/database.py`, `common/slots.py`, `backend/conftest.py`, `_tools/*.sh` |

### 5.2 How the instructions were applied

* **§3 non-negotiables.** No secret is printed, logged or committed; the guide cites
  the *method* of obtaining the password, never the value. Access control is
  untouched. Cross-branch access keeps returning 404 (not exercised here, but no code
  changed that enforces it). `organization_id` remains the only tenant key. Audit
  events are neither created nor deleted — the seed deliberately fabricates **no**
  audit row, and `--reset` still refuses to touch the trail. No schema change, so no
  migration was needed.
* **§13.5 database safety.** No PostgreSQL database was created, migrated, seeded or
  reset; `amsdp` and `amsdp_demo` were not contacted; `amsdp_test` was not used. All
  writes went to a temporary SQLite file created by the test/tool itself.
* **§9 execution boundaries.** No server was started and no test suite was run against
  a live service.
* **§11 documentation placement.** The guide and the refresh plan were written under
  the existing `docs/demo/` and `docs/deployment/` folders; the report under
  `docs/implementation/`; no new folder was created. No document was moved, renamed,
  overwritten or deleted.
* **§12 reading policy.** The Docs Index was consulted before the documents were
  chosen, and both it and the register carry this work package's entries.
* **§14 git authority.** The work package is published as one commit (code + tests +
  docs) after the tests pass; the SHA and CI run are recorded in register §66.

### 5.3 Skills

**No skill package is installed in this workspace** (`.clinerules` §5). None was
claimed or simulated. The work used the project's governance documents and the
codebase as its skill material, exactly as §5 instructs when no skill is available.

### 5.4 Deviations and judgement calls (recorded, not hidden)

| # | Deviation | Reason |
|---|---|---|
| D-1 | The programme's 3-organisation synthetic scenario was **not** retargeted; the demo dataset is a separate one-organisation environment | The instruction forbids unrelated organisations and requires the *demo* to be complete; the synthetic scenario keeps its tenant-isolation role. Both now exist and neither overrides the other |
| D-2 | Head-office staff are `org_admin`; there is no HQ role | The role matrix is a product decision (guide §12.1) |
| D-3 | The flagship doctor works seven short sessions a week | So the documented `doctor` login always has a live board (guide §7) |
| D-4 | Seeded appointments do not claim `slot_allocations` | Keeps the demo bookable; stated as a limitation (guide §12.5) |
| D-5 | `docs/demo/AMSDP_Demo_Credentials_V1.0.md` was not updated with the 23 new usernames | Owner-controlled document (`.clinerules` §11); needs the owner's word (approval D-3 in the refresh plan) |
| D-6 | No PostgreSQL run | No approved disposable PostgreSQL target in this work package; the SQLite scratch run is the isolated substitute, and the gap is stated |
| D-7 | The seed writes no audit event for the seeded priority flag | BR §28.4 requires audit logging of a *staff action*. A seeded "action" would be a fabricated audit record, which `.clinerules` §3 forbids; the row carries its own `priority_history` instead |

---

## 6. Open items

| # | Item | Owner decision needed |
|---|---|---|
| O-1 | Deploy to Ubuntu and refresh `amsdp` (approval **D-1**, refresh plan) | Yes |
| O-2 | Include `--refresh-identity` in that run (**D-2**) | Yes |
| O-3 | Reconcile the owner-controlled credentials sheet with guide §4 (**D-3**) | Yes |
| O-4 | PostgreSQL execution of the dataset (the refresh run itself provides it) | Follows O-1 |
| O-5 | Browser walk-through of guide §10 | Presenter/owner |
| O-6 | Decide whether seeded appointments should claim `slot_allocations` (guide §12.5) | Product decision; not needed for the demo |

---

## 7. Verdict

* **IMPLEMENTED** — the dataset, the report, the self-check and the tests exist in this
  tree and are reachable (`seed_demo.py --report`, `demo_scratch_selfcheck.py`, three
  test modules).
* **TESTED** — 78 tests pass in this tree, in 2.35 s, with no database.
* **VERIFIED** — a second artefact confirms the written rows: the self-check reads the
  SQLite database back after two seed runs and reports counts, coverage, integrity and
  duplicates, all clean. A third artefact confirms the write path on a real server:
  **CI run 46920346453** (commit `b40160f9270cd6059a8c1c4426377b30455567c0`) is green
  on PostgreSQL 16 and on the frontend build.
* **NOT VERIFIED** — the report's numbers read back from PostgreSQL (the SQLite run
  printed them; step 5 of the refresh plan prints them on the host) and a browser
  walk-through.
* **NOT ACCEPTED** — nothing has been signed off by the Product Owner, and the live
  environment has not been changed.
