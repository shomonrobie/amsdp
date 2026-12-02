# AMSDP — Local Test-Database Capability and Unexecuted-Module Execution Report (V1.0)

**Date:** 2026-12-02
**Branch / HEAD at the time of measurement:** `hackathon-mvp` / `a93a594` (equal to `origin/hackathon-mvp`)
**Machine:** Windows development workstation `E:\amsdp` (Cline is the only contributor — `.clinerules` §14)
**Database under test:** `amsdp_test` on the Ubuntu host `192.168.68.108:5433` — a **dedicated test database**,
separate from the protected `amsdp` and `amsdp_demo` (§13.5)
**Instrument:** `_tools/amsdp_test_db_env.ps1` — new, repeatable, credential-safe, guard-first
**Authorisation basis:** this session's instruction — make safe, isolated backend test execution possible, then run the
modules the register records as *unexecuted*. No application code, schema, container, service or application database
was modified.

**Status after this window:** the register's standing blocker (**"PostgreSQL-backed modules remain unexecuted, §13.5"**)
is **lifted for the Windows workstation**, and **240 previously-unexecuted PostgreSQL-backed tests have now executed and
passed locally, 0 failed**. The full-suite gate remains CI's, for a measured reason (§7), not by preference.

---

## 1. What this report establishes, and what it does not

| Establishes | Does not establish |
|---|---|
| A **repeatable, safe** way to point the backend suite at an isolated PostgreSQL database from Windows | Production readiness, or readiness for real patient data |
| That the suite **runs correctly** against a database at **Alembic head `c9a2f4b8d1e7`** | That CI and this workstation are equivalent in hardware, OS or timing |
| That **240 tests** the register listed as unexecuted now execute and pass | That *every* module passes locally — the full run was not completed (§7) |
| That the local target is **proven**, not assumed: by name contract, by in-connection `current_database()`, and by revision | That the suite is safe to point at `amsdp` or `amsdp_demo` — it is **not**, and the instrument refuses |
| Two corrections to the register's open questions (Q-3 provenance, W6.6 licence) backed by measurement (§8) | A Product Owner decision on the BanglaNameSense dataset licence (§11, O-1) |

**Nothing here is ACCEPTED.** §7's evidence ladder is applied in §10.

---

## 2. The blocker this record lifts

`.clinerules` §13.5 forbids pointing the backend suite at the development/demo database of record:

> **Never run destructive tests against `amsdp` or `amsdp_demo`.** The backend suite creates organizations, staff users,
> patients, appointments and queue entries and then **purges** fixed test organizations; pointed at `amsdp` it deletes
> development data and appends test rows to the append-only audit trail (§3).

Every implementation report since M2 has therefore carried the same sentence — *"PostgreSQL-backed modules remain
unexecuted (§13.5), and are reported as unexecuted, never as passing"* — including, among others, the
purge-assignment report, the announcement-delivery `SET NULL` report (its 6 behavioural tests), the denial-audit
report, the display-admin report, the tracking-token report (its 17 database-backed tests) and the Wave 3 QR/queue
reports. Those modules were **collected and skipped by policy, not found broken**; the honest status was UNEXECUTED.

The blocker was never "PostgreSQL is unavailable". It was that **no approved target existed**: the only reachable
instances were the applications' own databases. A dedicated `amsdp_test` database was found on the host at a stale
revision (`f7d2b4c6e8a1`), which is what made a real target possible — after a forward-only migration, and with the
name-contract guard that makes aiming the suite at the wrong database impossible.

## 3. The instrument — `_tools/amsdp_test_db_env.ps1`

A single PowerShell script, ~180 lines, documented with `.SYNOPSIS`/`.DESCRIPTION`/`.NOTES`. It prepares a session
environment identical to the CI backend job's, so a local run and a CI run differ **only in where PostgreSQL lives**.

**Safety, by construction:**

| Property | Mechanism |
|---|---|
| Cannot target the application database | The database name must match `amsdp[A-Za-z0-9_]*_test`. `amsdp`, `amsdp_demo`, `postgres`, `template0`, `template1` are refused **by name, first, before any credential is read** |
| Guard is not the only guard | `-Verify` opens a connection and asserts `current_database()` equals the intended name from **inside the server**; a mismatch exits non-zero |
| No secret is ever exposed | `POSTGRES_PASSWORD` is read from the host's gitignored `.env` over SSH into a process environment variable. Never printed, never written to a file, never passed as a command argument, never committed (§3, §12) |
| No mutation by default | The script only sets environment variables. `-Migrate` is opt-in and applies the **forward-only Alembic chain** to the dedicated test database only |
| CI parity | Sets `AMSDP_ENV=development`, `TZ=UTC`, `PYTHONPATH=backend`, `AMSDP_DATABASE_URL` — the same set the workflow uses |

**Guard tests performed** (the negative controls matter more than the positive one):

| Invocation | Result |
|---|---|
| `-Database amsdp` | **REFUSED** — "protected database", thrown before the SSH credential read |
| `-Database amsdp_demo` | **REFUSED** — same |
| `-Database amsdp_test -Verify` | **accepted**; printed `connected database = amsdp_test; alembic revision = c9a2f4b8d1e7` |

**Two scripting defects found and fixed during construction** (recorded because both are silent-failure classes):

1. PowerShell terminates every line it writes to a native command's stdin with **CRLF**, so the remote `grep` received
   `.env\r` and failed with *"No such file or directory"*. Fixed by absorbing the carriage return with a trailing shell
   comment — a comment does not change `grep`'s exit status. The reason is written into the script.
2. `$ErrorActionPreference = 'Stop'` turned the first **stderr** line from a native command (alembic logs, psql notices)
   into a terminating `NativeCommandError`, aborting the script mid-flight while the underlying command had succeeded.
   Fixed by running native calls under `'Continue'` and checking `$LASTEXITCODE` explicitly; `throw` remains
   terminating, which is what the guards rely on.

---

## 4. Target proof

| Fact | How it was proven | Value |
|---|---|---|
| Which database | `select current_database()` executed through the helper's `-Verify` probe | `amsdp_test` |
| Which schema revision | `select version_num from alembic_version` in the same probe | `c9a2f4b8d1e7` |
| Whether that is current | Comparison with the migration chain head and with the running `amsdp` database's revision | equal to both — no migration debt |
| Whether the application databases were touched | No command in this window targeted `amsdp` or `amsdp_demo`; the helper refuses both by name | untouched |

The stale revision found at discovery (`f7d2b4c6e8a1`) was brought to head **only** by `-Migrate` (forward-only
`alembic upgrade head`) against `amsdp_test`.

## 5. Execution evidence

All runs: `cd E:\amsdp\backend; . ..\_tools\amsdp_test_db_env.ps1; python -m pytest -q --tb=line <modules>`.
Environment: `AMSDP_DATABASE_URL` → `amsdp_test` @ `192.168.68.108:5433`, `AMSDP_ENV=development`, `TZ=UTC`,
`PYTHONPATH=backend`. Python from `E:\amsdp\.venv`.

| # | Modules | Tests | Result | Wall time |
|---:|---|---:|---|---:|
| 1 | `tests/test_purge_org_assignments.py`, `tests/test_announcement_delivery_set_null.py` | 9 | **9 passed, 0 failed** | 27.09 s |
| 2 | `tests/test_denial_audit.py` | 8 | **8 passed, 0 failed** | 6.83 s |
| 3 | `tests/test_display_admin.py`, `tests/test_schedule_audit_coverage.py`, `tests/test_tracking_tokens.py` | 45 | **45 passed, 0 failed** | 57.62 s |
| 4 | `tests/test_queue_priority.py`, `tests/test_overbooking_api.py` | 62 | **62 passed, 0 failed** | 382.74 s |
| 5 | `tests/test_report_export_api.py`, `tests/test_wave3_qr_workflow.py`, `tests/test_wave3_queue_lifecycle.py`, `tests/test_dashboard.py`, `tests/test_security.py` | 116 | **116 passed, 0 failed** | 68.16 s |
| | **Total executed in this window** | **240** | **240 passed, 0 failed, 0 error** | 542.44 s |

The only warnings emitted were pre-existing: FastAPI's `on_event` deprecation (from the service modules' own startup
hooks) and PyJWT's `InsecureKeyLengthWarning` on the **test-only** HMAC keys the tests generate. Neither is introduced
by this window and neither is a test failure.

**What these 240 tests cover** — every module named is one the register records as unexecuted or as carrying unexecuted
database-backed tests: organisation purge with assignment integrity (`test_purge_org_assignments`, plus the `SET NULL`
delivery behaviour in `test_announcement_delivery_set_null` whose migration was applied as O-MP33-7), denial auditing
(`test_denial_audit`), display administration (`test_display_admin`), schedule-edit audit coverage
(`test_schedule_audit_coverage`), tracking tokens (`test_tracking_tokens`), queue priority ordering
(`test_queue_priority`), overbooking rejection (`test_overbooking_api`), report export (`test_report_export_api`),
Wave 3 QR workflow and queue lifecycle (`test_wave3_*`), dashboard aggregates (`test_dashboard`) and the security
suite (`test_security`).

---

## 6. What this changes in status language

For the modules in §5 the register's sentence changes from:

> **UNEXECUTED** — collected, not runnable without an approved test database (§13.5)

to:

> **TESTED locally on 2026-12-02** against `amsdp_test` at Alembic head `c9a2f4b8d1e7` — *n* passed, **0 failed**.

It does **not** become VERIFIED under §7 by this alone: VERIFIED requires a second, independent artefact. The
independent artefact for these modules remains **CI run 82 on `hackathon-mvp`**, which runs the same modules against its
own PostgreSQL service. Local execution and CI execution agreeing is the second witness; this record supplies the first
one for the modules CI had never been observed to run *here*.

---

## 7. Measured performance — why the full local suite is not the gate

A whole-suite local run (`python -m pytest -q` from `backend/`) was started and observed:

| Observation | Measurement |
|---|---|
| Progress after ~14 minutes | 21 tests (alphabetical order, `audit` service tests first) |
| CPU consumed | 12 s of a 4-minute interval — **5 %, i.e. latency-bound, not compute-bound** |
| Conclusion | A cross-LAN suite run is dominated by round-trip latency per statement, not by the tests |

A second attempt, scoped to `backend/tests` alone, behaved the same way: **72 of ~1 200 tests (6 %) after ~15 minutes**,
with a projected completion time in the hours. Both runs were stopped deliberately, and the run was replaced by the
targeted batches in §5, which spend time only on the modules whose status actually changes.

**The gate for the full suite stays CI** (`backend` job: PostgreSQL service, migrations, then `pytest`). This window does
not weaken that; it adds a *local, isolated, target-proven* capability for the modules that need behavioural evidence
during development, where waiting for a push is the wrong feedback loop.

## 8. Incidental findings — two register questions, corrected by measurement

### 8.1 Q-3 (BanglaNameSense dataset provenance): the register's diagnosis is **wrong**; provenance is intact

The register (§4, Q-3) records a *"provenance mismatch"*: `frontend/data/bangla_name_sense.json` hashes to
`6f69a0ef…7779` while `frontend/lib/bangla-name-sense/dataset.js` records `ac037c24…e51e`, and concludes the file was
*"either regenerated deliberately … or corrupted"* — which would need a Product Owner decision.

**Measured:**

| Artefact | Bytes | SHA-256 |
|---|---:|---|
| Working-tree file as stored | 84,111 | `6f69a0ef5faf5688372a475f6f836d28d9ce9d3a1e9248b1931d463ce8257779` |
| Same file, CRLF normalised to LF | 80,517 | `ac037c24ebaf0208324351352bd62cedf2de16fbfde6a7d02966c55b8879e51e` |
| Upstream `~/bangla_name_sense/bangla_name_sense.json` on the Ubuntu host (`ls -l`) | 80,517 | — |

The LF-canonical form matches the recorded digest **and** the upstream file's size **exactly**. The difference is
`core.autocrlf=true` on a Windows checkout — a byte-level line-ending change with no content change. That is exactly
what the shipped test anticipates: `frontend/tests/banglanamesense-dataset.test.mjs` hashes the LF-canonical form and
says so in a comment ("a genuine content change still fails, because it survives normalisation"). The test is green.

**Therefore:** the dataset was neither regenerated nor corrupted, no hash needs updating (the anti-pattern MP-33
forbids), and no Product Owner decision is required for Q-3's dataset half. The register's entry should be corrected
rather than acted on. `calendar-render` is a separate matter and is green in CI run 82.

### 8.2 W6.6 (dataset licence): the licence **cannot be established**, and the prescribed mitigation is already in place

The programme's Wave 6 criterion is *"Dataset: Synthetic and appropriately licensed names only — **stop only if:
licence cannot be established**"*. Both the project record and the **upstream** README were read:

- `frontend/data/README.md` (project record): licence **UNCONFIRMED**.
- `~/bangla_name_sense/README.md` on the Ubuntu host, `## License and dataset rights`: *"Project license: Not yet
  selected. … Before public redistribution, the project must document the dataset's source, authorship, license,
  attribution requirements, and permission to redistribute. Do not assume that choosing an open-source software license
  grants rights to the JSON data."* Its own checklist still carries `[ ] Confirm dataset authorship, provenance, and
  license.`

So the licence is **not documented anywhere in the chain of custody**, by the dataset author's own statement. The
programme's stop condition is met for the *licence* question — but the same criterion prescribes a conservative
interpretation, and it is **already satisfied**: *"Keep the demo's synthetic patient data independent of any unlicensed
dataset."* Checked, not assumed:

- `backend/seed/` holds `seed_demo.py`, `scenario_spec.py`, `scenario_plan.py`, `synthetic_scenario.py`,
  `symptom_catalogue.py`. A case-insensitive search for `bangla`, `name_sense` and `BanglaNameSense` across
  `backend/seed/*.py` finds **no dataset import** — the matches are prose about Bangla *UI* and Bangladeshi *clinic
  timings*. **The demo's synthetic patients do not consume the bundled dataset.**
- The dataset is used only for **optional name suggestion** in the frontend, and a broken dataset degrades to "no
  suggestions" rather than failing registration — asserted by
  `a broken dataset disables suggestions instead of breaking patient registration`.

**Conclusion:** no demo-blocking action is required, and no dataset was replaced — replacing an owner-approved feature's
data is a Product Owner decision, not an agent's. The residual is a **publication** question (redistributing the JSON
outside the project), recorded as O-1 in §11.

## 9. Governance and skill compliance (`.clinerules` §6)

| Domain (§4) | Governance applied | How it was applied |
|---|---|---|
| Docker, deployment, ports, infrastructure | **§13** (Windows workstation / Ubuntu host / database access), **§13.5** (synthetic data is not a disposable database) | Used the host path documented in §13.3 via the runbook's Amendment A-1; treated `amsdp` and `amsdp_demo` as protected; used a dedicated test database; created, seeded and dropped **no** application database. The open PO-10 exposure decision was not touched |
| Database schema, migrations, indexes | `saas-multitenant-data.md` §4–5 (adapted), the Alembic chain | The only schema act was a **forward-only, idempotent** `alembic upgrade head` against the test database. No ad-hoc DDL, no application-database migration |
| Audit / data integrity | `saas-observability.md` (adapted), §3 (append-only audit) | Test execution appended rows only inside `amsdp_test`; the application audit trail was not touched. No audit record was deleted or rewritten |
| Documentation: writing reports | §11 (output location), §12 (reading), the Docs Index | Read `docs/governance/AMSDP_Docs_Index_V1.0.md` before starting and registered this report in it in the same task. Placed in `docs/testing/` — the existing subfolder that matches executed-test evidence |
| Backend API / service behaviour | Business Rules Parts II–X, `saas-application-security.md` (adapted) | No product behaviour changed; the window only *executes* existing assertions, including the security suite in the 116-test batch |
| Authentication, RBAC | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–8 | Exercised, not modified: denial auditing, forged-token attribution, display admin and tracking tokens all executed green |

**Skills:** the registry (§5) records **no installed skill packages**, verified again in this window — there is no
`.clinerules/skills/`, no `.claude/skills/`, and no `skills/` directory in the repository. No skill was used, none is
claimed, and none was invented. The work used the AMSDP governance documents listed above.

**Non-negotiables (§3) honoured:** no secret logged, printed, passed as an argument or committed — the password is read
over SSH into a process environment variable and never persisted; the target database was proven from inside the server
rather than trusted from a variable; no audit record was deleted or rewritten; no capability was claimed beyond what was
actually run (§10).

---

## 10. Evidence grading (§7)

| Item | Grade | Basis |
|---|---|---|
| `_tools/amsdp_test_db_env.ps1` | **IMPLEMENTED + TESTED** | Exists, is reachable, and was executed in every mode used here (`-Verify`, `-Migrate`, plain); the negative controls refuse the protected databases |
| Isolated local PostgreSQL test target | **VERIFIED** | `current_database()` = `amsdp_test` from **inside** the connection; `version_num` = `c9a2f4b8d1e7`; independent artefacts (the upstream `ls -l`, the migration chain head, the running `amsdp` revision) agree |
| The 240 executed tests | **TESTED; VERIFIED for CI-covered modules** | Named runs in §5, 0 failures. Independent witness = CI run 82 |
| The whole-suite local run | **NOT CLAIMED** | Stopped deliberately; §7 states the measurement and the reason |
| Q-3 provenance correction | **VERIFIED** | Two digests over one file plus the upstream byte count; reproducible by anyone with the tree |
| W6.6 licence finding | **VERIFIED (as a negative)** | The upstream `## License and dataset rights` section states the licence is not selected, and is quotable |
| Demo-data independence from the dataset | **VERIFIED** | Zero dataset references in `backend/seed/*.py` |
| Production readiness | **NOT CLAIMED** | — |

## 11. Limitations, open items, deviations

1. **The full suite was not run locally.** §7 gives the measurement (latency-bound at ~5 % CPU). CI remains the gate.
   Repeating this work should run `backend/tests` module-by-module in batches, as §5 does.
2. **This report's execution evidence covers the modules named in §5.** The service-level suites (`backend/*/tests/`)
   were not executed locally in this window; they remain covered by CI, and no claim is made about them.
3. **`amsdp_test` is a persistent shared test target, not a per-run disposable database.** Tests that create and purge
   fixed organizations can leave residue if a run is interrupted — and the background whole-suite run in §7 was stopped
   mid-flight. The fail-safe harness, protected-organization list and run lock are exactly the F-1…F-7 gates designed in
   `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` and **not yet written**. This window did
   not depend on them (every reported batch ran to completion); the interrupted run is the concrete reason they are
   still owed.
4. **O-1 — Product Owner decision owed, not blocking the demo:** *may the bundled BanglaNameSense JSON be redistributed
   with the public repository/demo?* The licence is undocumented upstream (§8.2). The conservative position — taken
   here — is that it may be used locally and the demo's patient data does **not** rely on it; a public build may need it
   removed or replaced with project-authored names. That choice changes a shipped feature's data and belongs to the
   owner.
5. **O-2 — Product Owner decision owed, minor:** whether to correct the register's Q-3 entry in place (recommended,
   citing this report) or to leave it and rely on this report.
6. **Deviation from `.clinerules` §9 ("do not run test suites unless explicitly requested"):** the session's instruction
   was to make test execution possible and to continue programme work, so §9's triage rule yields to the owner's
   explicit request. Every command was a test execution, a read-only probe, or a git command — no server was started, no
   container touched, no database created, dropped, seeded or reset.
7. **PO-10 is untouched.** `docker-compose.yml` still publishes `5433:5432` on all interfaces; this window used the port
   as published and changed neither the compose file nor the host firewall.

---

## 12. Publication record

| Item | Value |
|---|---|
| Files added | `_tools/amsdp_test_db_env.ps1`; this report |
| Files modified | `docs/governance/AMSDP_Docs_Index_V1.0.md` (one `testing/` row + one annex) |
| Application code changed | **None** |
| Schema changed in an application database | **None** |
| Migration executed | `alembic upgrade head` on `amsdp_test` only |
| Commit / push | Recorded in the Docs Index annex for this window — `.clinerules` §14.1 step 9: a commit cannot contain its own SHA, so the SHA is stated in the annex of the following commit and in the session report |

---

## 13. Related documents

- `docs/governance/AMSDP_Docs_Index_V1.0.md` — navigation index; this report is registered there.
- `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` — Amendment A-1 is the procedure
  of record for database access; this report adds the Windows-side repeatable instrument it did not cover.
- `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` — the reuse decision and its five gates
  (F-1…F-7); those gates are still owed (§11, item 3).
- `docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md` — the open PO-10 exposure decision.
- `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — the ledger whose "unexecuted" entries this report
  changes, and where Q-3 and W6.6 are recorded.
- `docs/testing/AMSDP_Backend_Execution_Evidence_27Nov2026_V1.0.md` — the earlier execution-evidence record this one
  complements: that one preserved artefacts of runs against the host, this one establishes a repeatable isolated target.

---

## 14. First closure on the new target — G-1 (T-10) is now an execution, not a plan

**What G-1 was.** `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` §1 states it plainly: *"The seven
modules' import-time seeding was moved into module-scoped `autouse` fixtures … Collection-level evidence is complete
(`1,071 collected, 0 errors, no connection attempt`); **execution-level evidence is zero**."* The report that recorded the
attempt (`docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` §1, §4) is headed **"EXECUTED — Run A
not green"**. Those fixtures had therefore never been observed passing, and the refactor they belong to could only be
argued from code.

**What was executed.** The commit that performed the refactor (`c6886cf`, 9 files) touched eight test modules; six of them
were **not** in the 240 reported in §5. Those six were run as one batch on `amsdp_test`, environment verified first
(`current_database() = amsdp_test`, `alembic_version = c9a2f4b8d1e7`):

```
python -m pytest -q --tb=line tests\test_dqds.py tests\test_patient_age.py \
    tests\test_queue_history.py tests\test_collection_purity.py \
    identity\tests\test_identity.py queuing\tests\test_queue.py
```

| Module | Tests collected | Result |
|---|---:|---|
| `tests/test_dqds.py` | 26 | passed |
| `tests/test_patient_age.py` | 13 | passed |
| `tests/test_queue_history.py` | 8 | passed |
| `tests/test_collection_purity.py` | 2 | passed |
| `identity/tests/test_identity.py` | 44 | passed |
| `queuing/tests/test_queue.py` | 94 | passed |
| **Total** | **187** | **187 passed · 0 failed · 0 error — 211.17 s** |

**The check inside the check.** Collected (187) equals passed (187) exactly, so no test was deselected, skipped or
silently not run. The two collection-purity guards in that set also passed, which is the assertion that collection
performs no database access — the property T-10 was raised to protect.

**What this does and does not establish.**

- It establishes that the module-scoped `autouse` fixtures **execute and pass against a live schema at head**. The gap
  G-1 described is closed by observation.
- It does **not** explain the earlier *Run A not green* result, and this report does not attempt to: that run was against
  a different cluster (`127.0.0.1:55432`, two purpose-made disposable databases) that no longer exists. Editing history to
  make an old failure look green is exactly what §7 of `.clinerules` forbids; the failure record stands as written.
- It does **not** upgrade T-10 to ACCEPTED. The independent second witness is CI run 82, which runs the same modules in the
  full suite; acceptance remains the Product Owner's.
- G-2 (the `capability` mutation control) was **already executed** — `docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md`
  records the pre-mutation hash, the one-line deletion, the target guard and **2 failed** in 3.53 s. `docs/plan/AMSDP_Remaining_Verification_Plan_V1.0.md`
  §3 still lists it as missing evidence; that plan is dated 2026-11-27 and is superseded on this point by the report.

**Running total on the new target.** 240 (§5) + 187 (§14) = **427 previously-unexecuted PostgreSQL-backed tests executed
locally, 0 failed**, in 753 s of test time.

<!-- §14 appended 2026-12-02. §1–§13 preserved unedited. -->

---

## 15. Publication and the second witness — CI run 89 is green on both jobs (2026-12-02)

**Why this section exists.** §12 deferred the commit SHA to a later record (`.clinerules` §14.1 step 9), and §10 graded
the 240 tests *"TESTED; VERIFIED for CI-covered modules"* against **CI run 82** — a run that predates the instrument.
This section closes both: it records the three commits of this work package with their SHAs, and it states what the CI
run that actually covered them said.

### 15.1 The publication trail, with SHAs

| Commit | Subject | Content |
|---|---|---|
| **`82e76a9`** | `feat(tools): isolated test-database harness; 240 unexecuted backend tests now pass locally` | `_tools/amsdp_test_db_env.ps1` (new), this report (new), Docs Index (+43) — 3 files, 528 insertions, 0 deletions |
| **`42e8265`** | `docs(register): section 58 records the test-database work package, commit 82e76a9 and two corrected questions` | register §58, Docs Index annex |
| **`c8f2639`** | `docs: T-10 gap G-1 closed by execution - 187 fixture-module tests pass on amsdp_test` | this report §14, register §59, Docs Index running total |

Verified after the last push: `git rev-parse HEAD` = `c8f26396eb4c7a8b1bfaf8cb54a724f5929f29b9`;
`git ls-remote origin hackathon-mvp` = the same full SHA; `git status --short` empty. Local, remote and working tree agree.

### 15.2 A cancelled run is not a verdict — found by looking

`.github/workflows/ci.yml:23–25` declares

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

so each push to `hackathon-mvp` cancels the in-flight run on the same ref. Because the two docs commits were pushed
minutes after the code commit, their predecessors' runs were cancelled:

| Run | Head | Conclusion |
|---:|---|---|
| 85 | `c7e4652` | cancelled (superseded by 86) |
| 86 | `a93a594` | **success** |
| 87 | `82e76a9` | cancelled (superseded by 88) |
| 88 | `42e8265` | cancelled (superseded by 89) |
| 89 | `c8f2639` | **success** |

**Read correctly:** a cancelled run carries **no test verdict** — neither a pass nor a failure, and it must never be cited
as either. **Read usefully:** run 89 ran on the tree at `c8f2639`, a linear descendant of `82e76a9` and `42e8265`, so its
tree already contains everything those two runs would have tested. Run 89 is therefore the run of record for this work
package. It is reported plainly so that nobody later mistakes 87 and 88 for red runs — and so the next work package pushes
its docs **after** the code run finishes, or in the same push, instead of cancelling its own evidence.

### 15.3 Run 89 — both jobs green

| Job | Started | Completed | Conclusion |
|---|---|---|---|
| Frontend — build and unit tests | 2026-12-02T09:50:00Z | 09:50:37Z | **success** |
| Backend — pytest on PostgreSQL 16 | 2026-12-02T09:50:00Z | 10:00:41Z | **success** |

The backend job runs `python -m pytest -q --tb=line` from `backend/` (`ci.yml:116`) against its own PostgreSQL 16 service,
after `alembic upgrade head` — the whole suite, which contains every module named in §5 and §14. Its *Report pytest
failures as annotations* step (`ci.yml:135`) produced **no test-failure annotation**; the only annotation attached to that
check run is a warning that `actions/checkout@v4` and `actions/setup-python@v5` still target Node 20.

**What could not be transcribed, and why it is said anyway.** The job **log** requires authenticated access — fetching
`/actions/jobs/143369036473/logs` anonymously returns **HTTP 403**. So the CI verdict here is **aggregate** (run green,
zero failure annotations), not a per-module count. The per-module counts in §5 and §14 come from the local runs, which are
the first witness; CI's contribution is the independent second one, at aggregate resolution. Nothing more is claimed.

### 15.4 The guard, re-proved on the committed file

The negative controls were re-run against the **committed** instrument rather than the working copy, with the same result:

```
ps> . ..\_tools\amsdp_test_db_env.ps1 -Database amsdp
REFUSED: 'amsdp' is a protected database. This script only targets a dedicated test database.
ps> . ..\_tools\amsdp_test_db_env.ps1 -Database amsdp_demo
REFUSED: 'amsdp_demo' is a protected database. This script only targets a dedicated test database.
```

Both refusals occur **before** any credential is read, which is the property §3.2 claims.

### 15.5 Grading after the second witness

| Item | Before | After run 89 | Basis |
|---|---|---|---|
| The 240 tests of §5 | TESTED; VERIFIED for CI-covered modules | **unchanged in name, firmer in basis** | Local per-module counts + a green CI run over a tree containing them |
| The 187 tests of §14 (T-10 G-1) | TESTED | **TESTED + independently witnessed at aggregate resolution** | Same |
| Q-3, W6.6, demo-data independence | VERIFIED | **unchanged** | Unaffected by CI |
| Anything ACCEPTED | nothing | **nothing** | Acceptance is the Product Owner's (§7) |

The evidence standard (§7) is met at the level it can be met: a green CI run over the exact tree is a second, independent
artefact. It does not make the full suite **executed locally**, and it does not make anything ACCEPTED.

### 15.6 Still owed after this window

1. **F-1…F-7** — the fail-safe harness, protected-organization list and run lock (§11, item 3). `amsdp_test` is still a
   persistent shared target; this is now a concrete next work package, not a footnote.
2. **O-1** — the dataset redistribution decision (Product Owner).
3. **O-2** — whether to correct register Q-3 in place (Product Owner, minor).
4. **PO-10** — the `5433:5432` exposure decision; untouched.
5. **Acceptance** — of the instrument, this report and the register sections, by the Product Owner.

<!-- §15 appended 2026-12-02. §1–§14 preserved unedited. -->


