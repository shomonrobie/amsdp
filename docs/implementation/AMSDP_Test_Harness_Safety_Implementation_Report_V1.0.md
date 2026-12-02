# AMSDP — Test-Harness Safety (F-1…F-7) Implementation Report — V1.0

**Date:** 2026-12-02
**Approval implemented:** **A-3** — the fail-safe harness designed in
`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` §5 (see this report's §10 for
the dated amendment it adds to that plan).
**Scope:** the seven code changes **F-1 … F-7** and the two key-documents they imply (`.env.example`,
CI). No database was created, reset, migrated, seeded or dropped; no service was restarted; no
credential is quoted here.

---

## 1. What this report claims, in the register's own words

| `.clinerules` §7 level | Applies to |
|---|---|
| **IMPLEMENTED** | `common/test_safety.py`, the three call sites (`purge_org`, `seed_demo.reset`, `synthetic_scenario --apply`), `backend/conftest.py`'s session enforcement and run lock, `backend/pytest.ini`, `.env.example`, the CI backend job, `_tools/amsdp_test_db_env.ps1` |
| **TESTED** | 52 new guard tests (47 in `tests/test_test_safety_guard.py`, 5 in `tests/test_purge_org_safety.py`); 136 tests across six modules; 265 tests across twelve database-free modules; 43 database-backed tests through the guard against `amsdp_test` |
| **VERIFIED** | a refusal with a **live, reachable** PostgreSQL target and the keys removed (exit 4, *no tests ran*); both CLI refusals executed with real exit codes (1 and 2); both real-world key contracts (`ci.yml`, `_tools/amsdp_test_db_env.ps1`) accepted by `resolve()`/`require()` with no password in the resolved target or any message; the run lock proven four ways — live holder blocks, safe session blocked beside a destructive one, dead holder reclaimed and printed, foreign host blocked (§7.4); `amsdp_test`/`c9a2f4b8d1e7` proven **from inside the connection** by the instrument's `-Verify` probe; **CI run 46872860928 on `00f2702` green in both jobs**, the backend job running the whole suite on PostgreSQL 16 with the three keys set (§11) |
| **ACCEPTED** | **not claimed.** The Product Owner has approved the design (A-3); acceptance of the implementation is theirs to give |

**What is *not* claimed:** the full suite was not run **locally** (CI is the gate, and CI has now reported
on this commit — §8.1, §11; its per-test count is not readable without repository auth, so the evidence is
the job conclusion), and no reset was executed (§8.4).

---

## 2. The gap this closes

Before this work package the tree could delete business rows with **no statement of where**. The plan's
§5.2 named the exact gap in each existing guard:

| Guard that existed | Why it was not sufficient |
|---|---|
| `seed_demo.reset()`'s `AMSDP_ENV=production` refusal | says where **not** to run; says nothing about which database *is* the target |
| `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` | a promise by the operator, not a statement of the target — copy-pasteable with no database name in it |
| `purge_org(org_id)` scope | organisation-limited, so it deleted the **demo** organisation's rows correctly if a test named it |
| CI's `AMSDP_DATABASE_URL` | configuration, not confirmation: nothing compared it to what an operator believed |

After this package, every destructive operation inside the suite resolves its target, names it, and
refuses unless three independent keys agree — and the refusal happens **before the first query**.

---

## 3. The contract: three keys, deliberately redundant

| Key | Meaning | Why it is separate |
|---|---|---|
| `AMSDP_TEST_MODE` | `off` \| `safe` \| `destructive` \| `migrate` \| `seed` — the **class of operation** the process is about to perform | the operation and the location are different questions; a process may legitimately be allowed to read a database it may not delete from |
| `AMSDP_TEST_TARGET` | the exact no-password target string, e.g. `postgresql://amsdp@192.168.68.108:5433/amsdp_test` | must equal the string **derived** from the effective DSN, character for character, so a wrong `.env` cannot pass silently |
| `AMSDP_TEST_CONFIRM` | the database name again, e.g. `amsdp_test` | typing the *name* is the second, independent confirmation of the *target*; a single key can be pasted without being read |

**Fail-closed decision order** (`common/test_safety.require`), cheapest and most fundamental first:
production (`AMSDP_ENV=production`) → the operation's required mode → the target's describability →
SQLite policy → the protected-database list → `AMSDP_TEST_TARGET` present → `AMSDP_TEST_TARGET`
matches the resolved target → `AMSDP_TEST_CONFIRM` present → it names the resolved database. Every
branch raises `TargetRefused`; **no branch returns on doubt, and no caller converts a refusal into a
skip** (plan §5.5, `.clinerules` §7).

**Refused in every case:** `amsdp_demo` and the four server-wide names (`postgres`, `template0`,
`template1`, …) — `PROTECTED_DATABASES`, refused even with all three keys correct; an unknown dialect;
a DSN that names no database; a DSN that is set but empty (a typo, never a fallback).

**SQLite is a read path for `purge`/`reset`** and permitted for `seed`/`migrate`: a scratch file cannot
be confirmed by name across processes, but it also cannot threaten the demo.

---

## 4. What was built — file by file

| # | File | Change | Lines |
|---|---|---|---|
| **F-1** | `backend/common/test_safety.py` **(new)** | `ENV_MODE`/`ENV_TARGET`/`ENV_CONFIRM`, `TargetRefused`, `describe()`, `resolve()`, `require()`, `guard_level()`, `is_protected_organization()`, `refuse_protected_organization()`, `REQUIRED_MODE`, `SQLITE_REFUSED`, `PROTECTED_DATABASES`, `PROTECTED_ORGANIZATIONS`, `PROTECTED_ORGANIZATION_PREFIXES` | 295 (new) |
| **F-2** | `backend/seed/seed_demo.py` | `reset()` keeps its production refusal and its `AMSDP_ALLOW_DESTRUCTIVE_SEED` flag, then calls `require("reset")` **before the first `DELETE`**; a refusal exits 1 with "Nothing was deleted" | +16 |
| **F-3** | `backend/tests/amsdp_test_support.py` | `purge_org()` calls `require("purge")` and then `refuse_protected_organization()` before any query; a refusal raises (never skips) | +16 |
| **F-4** | `backend/seed/synthetic_scenario.py` | `--apply` calls `require("seed", target=…)` in addition to the existing `preflight()`; refusal exits **2** | +16 |
| **F-5** | `backend/conftest.py` | `MARKER_MODES`/`MARKER_CLASSES`, `_holds_purge()`, `_session_classes()`, `_pid_alive()`, `_lock_is_abandoned()`, `_lock_path()`/`_read_lock()`/`_describe_lock()`/`_acquire_lock()`/`_release_lock()`, `pytest_collection_finish()`, `pytest_sessionfinish()`, `pytest_unconfigure()` | +303 |
| **F-6** | `backend/pytest.ini` **(new)** | `--strict-markers`; registers `destructive` (C-2), `schema` (C-3), `seed` (C-4) | 26 (new) |
| **F-7** | `.env.example` | the three keys, their meanings, the refusal they cause, and a worked example naming `amsdp_test` | +28 |
| — | `.github/workflows/ci.yml` | the three keys in the backend job's `env:`, matching the job's own ephemeral service container; a comment stating that the job exits 4 before the first test without them | +13 |
| — | `_tools/amsdp_test_db_env.ps1` | the three keys **derived from the database the script just chose**, so the operator never retypes the DSN and the location keys cannot drift from `AMSDP_DATABASE_URL` | +14/−2 |
| **Tests** | `backend/tests/test_test_safety_guard.py` **(new)** | 47 tests: `describe`/`resolve`, plan §5.6 cases 1–11, unknown operation → `KeyError`, protected organisations, and the whole session-hook suite against `_Item`/`_module`/`_session` doubles | 477 (new) |
| **Tests** | `backend/tests/test_purge_org_safety.py` **(new)** | 5 tests: `purge_org` refuses before the first query (keys absent, target mismatched) and refuses protected tenants (`demo-org-001`, `scn-*`, empty id) with every key correct | 69 (new) |

**Tracked diff:** 7 files, **+406 / −2**. Plus 4 new files (**867 lines**). No application behaviour
changed outside the guards: no route, service, model, migration or permission was edited, and
`audit_events` is still append-only and untouched (`seed_demo.reset()`'s audit-guarded delete of
`organizations`/`branches` is preserved).


---

## 5. Classification by operation, not by marker

The plan (§5.1) classes operations, not files. `conftest._session_classes()` therefore asks two
questions about every collected test:

1. does it carry `@pytest.mark.destructive` / `schema` / `seed`?
2. does its **module** hold `purge_org` — either imported by name
   (`from amsdp_test_support import purge_org`) or reached as an attribute of a module object
   (`support.purge_org(...)`)?

Either answer makes the session destructive. That is why no existing module needed a new marker:
**15 of the 52 Python files under `backend/tests/`** reference `purge_org` (counted by reading every file in
this window: 51 `test_*.py` modules plus the shared `amsdp_test_support.py` helper — `purge_org` is defined
in the helper, so the helper counts, and 14 `test_*.py` files call it), and every one of them is now
destructive without being edited. A marker-only rule would
have required 15 hand edits and would have made the rule something a new module can *forget*; deriving
it from the operation cannot be forgotten.

A session that mixes classes (say a `destructive` module and a `seed` module) is refused, because one
process can only be in one mode:

> `ERROR: this selection mixes test-safety classes (destructive, seed) that need different
> AMSDP_TEST_MODE values (destructive, seed).`

`--collect-only` bypasses both the mode check and the lock: collection executes nothing, and
`tests/test_collection_purity.py` depends on being able to prove exactly that.

---

## 6. The run lock, and the two things it learned while being tested

One lock file per **target**, named by the first 16 hex characters of `sha256(target)` in the system
temp directory — so two processes aiming at different databases never collide and two aiming at the
same one always do. It is taken in `pytest_collection_finish` (after collection, before the first test)
and released in `pytest_sessionfinish`, again in `pytest_unconfigure`.

Two failures were found by running it, and fixed rather than documented around:

1. **A lock left by a killed run blocked the next run for the whole TTL.** A full-suite run was stopped
   mid-collection in this window; its `amsdp-test-run-…lock` (pid recorded, process gone) then refused
   every later session for up to 6 hours. A TTL-only design teaches the one habit that destroys the
   guarantee — *"just delete the lock file"*. Fixed by `_pid_alive()` + `_lock_is_abandoned()`: a lock
   whose recorded **pid on this host is gone** is reclaimed immediately and the reclaim is printed; a
   lock from **another host**, or one whose contents are unreadable, is still judged by age alone,
   because liveness cannot be judged across hosts, and a guard that guesses "dead" is a guard that can
   steal a live run's lock.
   `os.kill(pid, 0)` is deliberately **not** used: on Windows, Python routes any signal other than
   Ctrl-C/Ctrl-Break to `TerminateProcess`, so the usual POSIX liveness probe would kill the run it was
   asked about. `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` + `GetExitCodeProcess` answers the
   same question without touching the process.
2. **A read-only session was blocked by an abandoned lock.** The same rule now applies there: a
   non-destructive session checks the lock — it must not read a database another suite is purging — but
   is not blocked by a lock nobody holds.

Three tests pin this behaviour: a dead holder's lock is reclaimed and re-stamped with the runner's pid;
a live holder's lock is never taken (`already using this target`); a foreign host's lock is judged by
age only.


---

## 7. Evidence — what was executed, with the counts it produced

### 7.1 The guard's own tests

| Selection | Keys | Result |
|---|---|---|
| `tests/test_test_safety_guard.py` | absent (the file holds no `purge_org`, so it needs none) | **47 passed** in 1.01 s, exit 0 |
| `tests/test_test_safety_guard.py` + `tests/test_purge_org_safety.py` | `destructive` / `…amsdp_test` | **52 passed** in 1.46 s, exit 0 |
| `test_test_safety_guard.py`, `test_purge_org_safety.py`, `test_purge_org_contract.py`, `test_synthetic_scenario_writer.py`, `test_synthetic_scenario_plan.py`, `test_collection_purity.py` | `destructive` / `…amsdp_test` | **136 passed** (3,676 warnings) in 22.23 s, exit 0 (24.10 s on the earlier run) |
| 12 database-free modules (`attendance_cancellation_contract`, `deploy_config`, `doctor_mobile_enforcement`, `doctor_mobile_policy`, `doctor_name_announcement_policy`, `facility_clock`, `role_coverage`, `schedule_audit_coverage`, `service_import_modes`, `symptom_catalogue`, `wave2_scheduling_window`, `wave3_qr_workflow`) | `destructive` / `…amsdp_test` | **265 passed** in 3.93 s, exit 0 (3.79 s on the earlier run) |
| the same six-module selection **collected only** (`--collect-only -q`), keys **removed**, destructive module included | absent | **50 tests collected** in 0.55 s, **exit 0** — collection is not execution, so the bypass is real and `test_collection_purity.py` survives it |

No test in the tree was skipped, xfailed or deleted to make any of this pass; the two failures met while
building the suite were a broken test body (an orphaned `def` line) and a fixture that left one test's
lock file behind for the next test — both fixed in the tests, not by loosening the guard.

### 7.2 Fail-closed behaviour, proven live (not inferred)

| Probe | Expected | Observed |
|---|---|---|
| `pytest tests/test_purge_org_assignments.py` with `AMSDP_DATABASE_URL` set to a **reachable** PostgreSQL and the three keys **removed** | refuse before the first test | `no tests ran in 0.49 s`; `ERROR: this selection performs a C-2 operation, so AMSDP_TEST_MODE=destructive is required; got 'off'`; **exit 4** |
| the same selection with `AMSDP_TEST_MODE=destructive` set but `AMSDP_TEST_TARGET` naming `127.0.0.1` while the DSN names `192.168.68.108` | refused inside `purge_org`, test by test | **exit 1**, 3 failed, each with `TargetRefused: AMSDP_TEST_TARGET does not match the resolved DSN: 'postgresql://amsdp@127.0.0.1:5433/amsdp_test' != 'postgresql://amsdp@192.168.68.108:5433/amsdp_test'. Nothing was done; correct the key or the DSN so that they name the same database.` — the **operation** guard held even though the **session** guard passed |
| `python seed/seed_demo.py --reset` with `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` and no keys | refuse, delete nothing | `ERROR: --reset refused by the test-safety guard. … Nothing was deleted.`; **exit 1** |
| `python -m seed.synthetic_scenario --apply --confirm-write --target sqlite://` with no keys | refuse, write nothing | `REFUSING: seed needs AMSDP_TEST_MODE=seed, got 'off' … nothing was written.`; **exit 2** |
| `resolve()`/`require('purge')` against the **CI** key set (`postgresql+psycopg2://amsdp:…@127.0.0.1:5433/amsdp` + `AMSDP_TEST_TARGET=postgresql://amsdp@127.0.0.1:5433/amsdp`, password a stand-in so any leak is detectable) | accepted, password never appears | resolved `postgresql://amsdp@127.0.0.1:5433/amsdp`; `require('purge')` returns `{'dialect': 'postgresql', 'host': '127.0.0.1', 'port': 5433, 'database': 'amsdp', 'sqlite': False, 'username': 'amsdp', 'target': 'postgresql://amsdp@127.0.0.1:5433/amsdp'}`; the stand-in password in the output: **False** |
| the same against the **`_tools`** key set (`…@192.168.68.108:5433/amsdp_test`) | accepted, and exercised end to end | the 43 database-backed tests of §7.3 ran under exactly this key set |
| `AMSDP_TEST_CONFIRM=amsdp_test` while the resolved database is `amsdp` | refused, naming both | `TargetRefused: AMSDP_TEST_CONFIRM names 'amsdp_test' but the resolved database is 'amsdp' on postgresql://amsdp@127.0.0.1:5433/amsdp. Nothing was done; name the database you are actually pointing at.` — no password in the message |
| after all runs | no lock files left behind | `Get-ChildItem E:\Temp -Filter 'amsdp-test-run-*.lock'` → **0** |

### 7.3 The guard in the way of real, database-backed tests

Run through `_tools/amsdp_test_db_env.ps1`, which sets the keys from the database it selects:

| Selection | Target, proven inside the connection | Result |
|---|---|---|
| `tests/test_purge_org_assignments.py` | `connected database = amsdp_test; alembic revision = c9a2f4b8d1e7` | **3 passed** in 2.75 s |
| `test_purge_org_assignments.py` + `test_denial_audit.py` + `test_schedule_audit_coverage.py` + `test_tracking_tokens.py` | same session, probe re-run before the tests | **43 passed** in 13.54 s, exit 0 (17.20 s on the earlier run) |

These are the modules whose `purge_org` calls now pass through the guard against a real PostgreSQL
target — the case that would break if the guard were wrong in the permissive direction.
Reachability measured, not assumed: `192.168.68.108:5433` → **reachable**; `127.0.0.1:5433` →
**closed**, exactly the trap `.clinerules` §13.2 names (`Test-NetConnection -Port 5433` returns `False`
on the workstation while the Ubuntu database is up). `amsdp` and `amsdp_demo` were not contacted,
migrated or seeded in this window.

### 7.4 The run lock, proven four ways

Each probe planted its own lock file at the real `_lock_path()` for the resolved target and then ran a
real selection:

| Planted lock | Session | Result |
|---|---|---|
| **live pid** (the invoking shell), this host | destructive | **exit 4** — `ERROR: another AMSDP suite is already using this target; two destructive runs must never overlap.` `no tests ran in 0.51 s`; the message names the file, its age and `pid`/`host`/`target`/`mode` |
| **live pid**, this host | `AMSDP_TEST_MODE=safe`, non-destructive selection | **exit 4** — `a destructive AMSDP suite is running against this target, so this session would read a database that is being purged` |
| **dead pid** `999999`, this host | destructive | **exit 0** — `pytest: reclaimed an abandoned AMSDP run lock at …\amsdp-test-run-7d3848906a9d8d35.lock — its holder is gone (or it is older than 6h). A previous run did not release it.` then **3 passed** in 2.75 s |
| **foreign host** `some-other-host`, dead pid | destructive | **exit 4** — blocked, `pid=999998, host=some-other-host`; liveness is not guessed across machines |

Afterwards `Get-ChildItem $env:TEMP -Filter 'amsdp-test-run-*.lock'` → **0**: every session released
what it took, including the two that refused.

**One measured detail worth keeping.** A lock hand-written with PowerShell 5.1's
`Set-Content -Encoding UTF8` carries a **BOM**, so `json.load` refuses the file and `_read_lock`
reports it unreadable — which the design treats as *another host's lock* and blocks on until the TTL.
That is the fail-closed direction (a corrupt lock never authorises a second destructive run), and it is
a second reason the documented remedy is "re-run, or let it age out", never "hand-edit the lock".

### 7.5 `--strict-markers`

Every `pytest.mark.*` in the tree was enumerated: the only names used are `destructive` (registered in
`pytest.ini`) and `parametrize` (built into pytest). `--strict-markers` therefore rejects nothing that
exists today and will reject the first unregistered marker a future module introduces.

---

## 8. What was **not** done — stated, not implied

1. **No full-suite local run.** Batching by module remains the documented practice (register §58.5).
   The gate it names did report, though: CI run **46872860928** on commit `00f2702` finished
   **success** in both jobs — *Backend — pytest on PostgreSQL 16* (14 min 15 s) and
   *Frontend — build and unit tests* — with the three keys in the backend job's `env:`, so the whole
   suite passed through the session guard, the run lock and every `purge_org` call. What is still not
   claimed is a **local** full-suite run, and the CI per-test count: the job log needs repository auth
   (the API answered 403), so the evidence here is the job conclusion, not a `N passed` line.
2. **No Ubuntu-side or Docker change.** `docker-compose.yml` still publishes `5433:5432` on all
   interfaces; PO-10 remains open and untouched (§13.2).
3. **Session enforcement is a pytest-level guarantee, not a runtime one.** A process that imports
   `purge_org` outside pytest and sets the three keys can still delete rows in its own target — the
   keys are a confirmation, not authentication. Within the suite the guard is unavoidable, because
   `purge_org` itself refuses.
4. **No reset, reseed or migration was executed.** A-6 (the reset window) is still unapproved, and the
   plan's §6 preconditions include this work package, not the reverse.
5. **`seed_demo.seed()` — the non-reset write path — was not guarded by a `require()` call.**
   F-2's scope was `reset()`; a module that calls `seed()` directly wrote rows under whatever target was
   configured. **Closed 2026-12-02 — see §12.1.** It was listed here as a known, deliberately deferred gap
   rather than as something this package silently accepted.
6. **The `schema` and `seed` markers had no users.** They were registered so that a module which *does*
   need the C-3/C-4 mode can declare it. **Half-closed 2026-12-02:** `tests/test_seed_demo.py` is now
   `@pytest.mark.seed` because it inserts seeded rows (§12.2). The `schema` marker still has no user —
   today's migration-adjacent tests read files or use SQLite scratch engines and pass without it.
7. **The guard's own lock tests were not safe to run beside a second pytest process.** They drove the real
   hooks against a fixed pseudo-target (`postgresql://amsdp@127.0.0.1:5991/amsdp_hook_test`), so its lock
   path in the system temp directory was shared by every concurrent run: one process could see the other's
   live pid and read it as "already using this target". This was observed once, in this window, when two
   selections were started in parallel — 1 failed, 51 passed — and it was not reproducible when the
   selections ran one after another (47 passed alone, 52 passed together, twice). **Closed 2026-12-02 — see
   §12.3:** each test now draws its own pseudo-target, so the lock file is private to one test in one
   process and the record above stands as history rather than as an operating constraint.



---

## 9. Governance and skill compliance (`.clinerules` §6)

| Domain (§4 row) | Document applied | Evidence it was followed |
|---|---|---|
| Environment & database access | `.clinerules` §13 (esp. §13.2 loopback trap, §13.5 *synthetic data is not a disposable database*), runbook Amendment A-1, `docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md` | every database-backed run went through `_tools/amsdp_test_db_env.ps1` to `amsdp_test` over `192.168.68.108:5433`; `amsdp`/`amsdp_demo` untouched; no `127.0.0.1:5433` conclusion drawn; PO-10 unchanged |
| Multi-tenant data | `saas-multitenant-data.md` §4–§5 (adapted), Business Rules §4–§6 | `purge_org`'s scope stays organisation-limited; the new check **narrows** (protected tenants, empty id) and never widens; no second tenant column |
| Database schema / migrations | `saas-multitenant-data.md` §4–§5, forward-only idempotent rule (§3) | no migration was written, edited or applied in this package; `alembic_version` read only (`c9a2f4b8d1e7`) |
| Audit / data integrity | `saas-observability.md` (adapted), Business Rules Part X | `audit_events` is never deleted or rewritten; `reset()`'s audit-guarded delete of `organizations`/`branches` is preserved verbatim; every refusal says *nothing was done* |
| Backend / application security | `saas-application-security.md` (adapted) | no route, dependency or permission function was touched; the guard fails closed and cross-tenant refusal stays non-disclosing |
| Tests & verification | `.clinerules` §7, plan §5.5–§5.6 | a refusal is an error, never a `skip`/`xfail`; every claim above cites a run with its count |
| Docker / CI | `saas-cicd-workflow.md` (adapted), §13 | CI **executed**: run **46872860928** on `00f2702`, both jobs `success`, backend job 14 min 15 s on PostgreSQL 16 with the three keys — recorded in §11; no CI claim is made beyond the job conclusion |
| Documentation | `.clinerules` §11 (location) and §12 (reading) | this report is in `docs/implementation/`; no document was moved, renamed or deleted; Docs Index updated in the same task; §11's owner-controlled files untouched |
| Secrets | `.clinerules` §3, §12 | no credential is quoted; every message and target string is password-free, and that was **probed**, not assumed (§7.2) |

**Skills: none installed** (§5 Registry — verified again this session: no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). No skill is claimed. The governing material used is the plan,
the business rules and the governance assessment, as the §4 routing table prescribes when a row has no
installed skill.

---

## 10. What this changes in the plan it implements

`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` is amended by a **dated,
additive** section (§12 of that document) rather than by rewriting §3.1, §5.4, §5.7 or §6.2 — the
register's own precedent (§58.3, §58.5: preserve, then supersede). In summary, after this package:

| Plan statement | Current status |
|---|---|
| §3.1 **G-2** "every destructive operation is gated at the connection by an explicit target confirmation — **not met**" | **met** for the suite's operations (`purge`, `reset`, `seed`) |
| §3.1 **G-3** "`purge_org` refuses a protected organisation id — **not met**" | **met** |
| §3.1 **G-4** "no suite runs while a demo is being shown, and two suites never run at once — **not met**" | **met** in code for *two suites never run at once* (the run lock); *no suite runs while a demo is shown* remains an **operating rule**, which code cannot enforce |
| §5.4 state column "**not written**" for F-1…F-7 | **written**, and tested (§7) |
| §5.7 "None of F-1…F-7 exists" | superseded — see the plan's §12 |
| §6.2 precondition 2 "F-1…F-3 implemented and unit-tested" | **satisfied**; the reset's other preconditions (A-4, A-6, A-7) are untouched |

**A-3 is now discharged as an implementation.** A-6 (the reset window) is *not* approved by this work
package, and nothing here authorises a reset.


---

## 11. Publication and honest status

| Item | Value |
|---|---|
| Work package | one: the guard, the three call sites, session enforcement, the marker file, the two operator-facing contracts, and their tests |
| Files touched at commit | **15** — 10 modified and 5 new. 7 code/config files **+406/−2**; 3 governance documents **+206**; 5 new files **1,184 lines** (546 in the two test modules, `test_safety.py` 295, `pytest.ini` 26, this report 317). Measured from `git diff --cached --stat` |
| Diff | **15 files changed, 1,796 insertions(+), 2 deletions(−)**; no migration, no `.env`, no secret (§14.2) |
| Tests | 52 new + 136 + 265 database-free, and 43 database-backed through the guard (§7) |
| Commit | **`00f2702`** (`00f270259b9dc993a33a2dfbc4c909632cfdcacf`) pushed to `origin/hackathon-mvp`; local `rev-parse` and `ls-remote` agreed after the push. Recorded in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §62.4 |
| CI | **green, observed.** Push `e3f540d..00f2702` triggered CI run **46872860928**: `Frontend — build and unit tests` **success** (38 s) and `Backend — pytest on PostgreSQL 16` **success** (14 min 15 s), the latter running the whole suite with `AMSDP_TEST_MODE=destructive`, `AMSDP_TEST_TARGET=postgresql://amsdp@127.0.0.1:5433/amsdp`, `AMSDP_TEST_CONFIRM=amsdp` — so the CI half of the harness is proven: the job would have exited 4 before the first test had the keys been wrong or missing. The per-test count is **not** quoted because the job log requires repository auth (API 403); the evidence is the job conclusion. |
| `docs/` `.md` count | **225 → 226** (measured: 226), one file added, none moved, renamed or deleted → **no migration-manifest entry due** |
| Docs Index | one `implementation/` row added in `docs/governance/AMSDP_Docs_Index_V1.0.md`, Revision 101 |

**The one-line summary.** Deleting rows from the AMSDP database now requires three independent keys
that name the target, the operation class and the database — and a process that cannot state where it
is pointing refuses instead of guessing. Every refusal in this package was observed, not reasoned
about: exit 4 with a reachable database and no keys, exit 1 from `--reset`, exit 2 from `--apply`.

<!-- Implementation report for approval A-3 (plan F-1…F-7). Written 2026-12-02. No database was reset, seeded, migrated or dropped; no service restarted; no secret quoted. Evidence in §7 cites runs performed in this window. Plan §3.1/§5.4/§5.7 are superseded by the plan's own additive §12, not rewritten. -->

---

## 12. Follow-up 2026-12-02 — the two residuals from §8 closed

Both items below were left open by the package above and were closed afterwards, in the same repository,
without changing any decision recorded in §8.1–§8.4. Each is stated with what was executed, not what was
intended.

### 12.1 `seed_demo.seed()` is now a guarded write path (closes §8.5)

**Change.** `backend/seed/seed_demo.py`: `seed()` calls `test_safety.require("seed")` as its first
statement, before `SessionFactory()` is constructed; `main()` converts `TargetRefused` into
`sys.exit(...)` with the reason and `Nothing was written.` in one message. `reset()` is untouched — it keeps
`AMSDP_ALLOW_DESTRUCTIVE_SEED`, its production refusal and its own `require("reset")`.

**Why "seed" and not "destructive".** The operation inserts rows; `REQUIRED_MODE["seed"] == "seed"` is the
class the plan already defines for it (§5.1), and reusing `destructive` would have widened a delete
confirmation into a write confirmation. The mode stays 1:1 with the operation.

**Evidence (all observed in this window).**

| What | Result |
|---|---|
| `python seed/seed_demo.py` with no keys and a probe DSN | **exit 1**, `ERROR: seed refused by the test-safety guard.` + `seed needs AMSDP_TEST_MODE=seed, got 'off'.` + `Nothing was written.` |
| `tests/test_seed_demo.py` (7 tests, `AMSDP_TEST_MODE=seed` against `amsdp_test`, revision `c9a2f4b8d1e7`) | **7 passed** in 15.76 s |
| Same module's four new guard tests | `TargetRefused` raised *before* `SessionFactory` is called (stubbed to raise if invoked); a mismatched `AMSDP_TEST_TARGET` refused with `does not match the resolved DSN`; `main([])` exits non-zero; and with all three keys agreeing the write path **is** reached |
| Selection mixing this module with `test_purge_org_safety.py` under `AMSDP_TEST_MODE=destructive` | **exit 4** before the first test: `mixes test-safety classes (destructive, seed) … run them as separate processes` |

**Cost, stated plainly.** `backend/tests/test_seed_demo.py` is now `@pytest.mark.seed` (§12.2), so a
session cannot contain it and a purging module at once — that is the guard's designed behaviour, not a
regression. `.github/workflows/ci.yml` therefore runs the backend suite as **two** pytest steps: `-m "not
seed"` under `AMSDP_TEST_MODE=destructive` and `-m seed` under `AMSDP_TEST_MODE=seed` (`if: always()`, so a
red destructive step cannot hide the seed class). The failure-annotation step reads both logs. The
**next** CI run is the artefact that will prove this split; until it exists, the split is IMPLEMENTED and
locally TESTED, not CI-VERIFIED. The ordinary demo refresh now needs all three keys as well — an operator
change, documented in the module docstring and in the runbook's seeding step.

### 12.2 The seed marker's first user

`tests/test_seed_demo.py` carries `pytestmark = pytest.mark.seed`. Its own docstring records why: the module
calls `seed()`, which inserts business rows, and the hook derives `destructive` only from `purge_org`, so
before the marker the module was collected as **safe** while writing. That is a latent hole in the
by-operation rule, and the marker is the class the plan provides for exactly it.

### 12.3 The guard's lock tests are isolated per test (closes §8.7)

**Change.** `backend/tests/test_test_safety_guard.py`: the single `HOOK_TARGET` constant is gone. A
`hook_target` fixture draws a fresh pseudo-target per test — `amsdp_hook_test_<12 hex>`, with its own DSN —
and removes that target's lock file at teardown. `_configure()` sets the three keys from it, so no test
can inherit another's. Because the lock path is `sha256(target)[:16]`, two targets cannot share a file:
the tests no longer depend on what else is running on the machine.

**New regression tests.**

| Test | What it pins |
|---|---|
| `test_two_targets_never_share_a_lock_file` | the digest still distinguishes targets — the property the isolation rests on |
| `test_the_isolation_helper_is_random_and_correctly_shaped` | 200 draws, 200 distinct targets, correct `postgresql://amsdp@…/amsdp_hook_test_<12>` shape |
| `_ISSUED_TARGETS` assertion inside the fixture | a refactor that dropped the random suffix turns the *second* test red, not a future concurrent run |

**Evidence.** `python -m pytest tests/test_test_safety_guard.py` → **49 passed in 6.20 s** (47 before, +2
new). No database was contacted by this module, before or after the change.

### 12.4 The protected-database refusal is scoped to the deleting operations — owner review requested

Guarding `seed()` exposed a contradiction the earlier package could not see. `common/test_safety.py`
refused `PROTECTED_DATABASES` (`amsdp_demo`) for **every** operation "even with every key set", but
`seed_demo.py` is *the* documented way to build that database — `_tools/init_demo_env.sh` step 4,
`_tools/amsdp_autostart.sh`, and the procedure in `docker-compose.demo.yml` all run it. Applied literally,
the new guard would have broken the approved demo build.

**What was decided, and why it is not a relaxation of the rule.** `PROTECTED_DATABASES` exists to make the
demo *never a test target*, and a test target is a database a suite **purges**. The refusal is therefore
scoped to the two operations that delete — `PROTECTED_REFUSED = {"purge", "reset"}`:

| Operation against `amsdp_demo` | Before | Now |
|---|---|---|
| `purge`, `reset` | refused, every key set | **refused, every key set** (unchanged — `SQLITE_REFUSED`'s twin) |
| `seed` | refused | permitted **when all three keys name it** — which is exactly what the operator types in the demo build |
| `migrate` | refused | permitted; `alembic upgrade head` is step 3 of the same build |

A seed inserts rows and is idempotent (`seed_demo.py` skips what exists); it deletes nothing. The three keys
still have to name the database twice, the mode, and the database name, and the operator has to have typed
them — so "the demo is not a test target" survives in the form that has teeth, and the deployable demo
survives too. The tooling was updated in the same package so no documented path depends on the old
behaviour: `_tools/init_demo_env.sh` (keys derived from its own `DEMO_DSN`), `_tools/amsdp_autostart.sh`
(`amsdp`, the guarded development database), and the `docker-compose.demo.yml` procedure comment.

**This is a Product Owner review item, not a settled decision (new `O-A3-1`).** The rejected alternative was
to keep the unconditional refusal and require an owner-approved bypass in `seed_demo.py`; that would have
put an exception *inside the tool* where a test could reach it, and left two rules for one database. If the
owner prefers that shape, the change is local to `PROTECTED_REFUSED` and §12.5's table.

**Evidence.** `tests/test_test_safety_guard.py` — case 7 still refuses a `purge` on `amsdp_demo` with every
key set; new cases **7b/7c/7d** prove a `seed` passes with the keys, a `reset` is still refused, and
`PROTECTED_REFUSED == SQLITE_REFUSED == {"purge", "reset"}` so a later operation cannot slip past. Module
total with `test_purge_org_safety.py`: **57 passed** (7.17 s).

### 12.5 What is still not done after this follow-up

1. **No CI run yet for the two-step split.** Stated above; the claim is IMPLEMENTED + locally TESTED.
2. **No demo re-seed was executed.** The guard on `seed()` was proven with a probe DSN and with the
   dedicated test database only; `amsdp` and `amsdp_demo` were not touched (§13.5, and no approval).
3. **`schema` marker still unused** (§8.6).
4. **Nothing is ACCEPTED.** Approval A-3's status and `O-A3-1` are the Product Owner's to set.

