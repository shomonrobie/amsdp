# AMSDP — Wave 7: blocker resolution and verification readiness plan

**Version:** **1.1** · **Date:** 2026-11-29 · **Scope:** environment readiness for resuming Wave 7
verification. **Author:** implementation agent.
**V1.0** — first issue, same day. **V1.1** — the architecture correction of §0: the application runs on
the owner's **Ubuntu host**, not on this Windows workstation. Eight blocker rows revised or added, one
blocker closed as a question, and a remote read-only observation of the Ubuntu host recorded.

**Status of this document: a plan, and only a plan.** Nothing in it was executed. No database was
connected to, created, migrated or seeded; no browser tooling, package or dependency was installed;
no login, no HTTP request and no browser run was made against the Ubuntu demo instance; no service
was rebuilt, restarted or deployed; nothing was committed. **Wave 7 remains NOT ACCEPTED** (§8).

**It does not restate the Wave 7 or Wave 8 reports.** Those are the evidence; this document is the
route out of the blockers they recorded:

* `docs/implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` — the evidence (§4
  results, §5 the 24 §11 gates, §6 W7.2–W7.5, §8 open items O-W7.x).
* `docs/implementation/AMSDP_Wave8_Documentation_Handover_and_Readiness_Report_V1.0.md` — the
  handover and completion matrix (§6, ACCEPTED column empty).

---

## 0. Amendment record — V1.1, 2026-11-29 (architecture correction)

**What was wrong in V1.0.** V1.0 treated "PostgreSQL" as a property of this Windows workstation. It
read `127.0.0.1:55432` as *the* database and proposed resolving the blocker by pointing the suite at
it. That is the wrong architecture. The AMSDP application runs on the owner's **Ubuntu PC at
`192.168.68.108`**; this Windows machine is the **development workstation**, where source changes,
local tests and `git` happen. The Windows `127.0.0.1:55432` instance was a **local verification
server used by earlier windows** — historical proof that a disposable-database run is possible, and
nothing more. It is not the AMSDP database, and no evidence about the runtime can come from it.

**What V1.1 changes.** Nothing was deleted to achieve this. Superseded text is marked where it stands.

| Where | V1.0 said | V1.1 says |
|---|---|---|
| §1.2 (1) | the blocker is authorisation to use **`127.0.0.1:55432`** | the same class of blocker, but the target is the **Ubuntu host**; 55432 is reclassified as historical — new §1.2 (1a) |
| §1.3 | "the Ubuntu host was not contacted" | contacted by **TCP `connect()` only**, eight ports, no credential and no protocol data (§1.3, §2.6) |
| new §1.4 | — | the five entities that must not be confused: workstation · runtime host · demo database · proposed test database · historical 55432 |
| new §2.6 | — | what remote read-only observation did and did **not** establish about Ubuntu PostgreSQL |
| §3 **B-1** | disposable DB on Windows 55432 | disposable DB on a host I am authorised to reach, with the **transport** problem stated — there is no SSH listener |
| §3 **B-2** | read the head from the disposable DB | read the head from the **demo** database; a disposable DB's head proves nothing about the deployment |
| §3 **B-4** | needs Docker **on Windows** | the tooling is **Ubuntu-native** (`pg_restore_test.sh` calls `/home/shomonrobie/amsdp/.venv/bin/python`) and must run where the database is |
| §3 **B-5** | needs a browser *and* a stack | needs a **Windows browser pointed at `http://192.168.68.108:3100`**, on a deployment built from ≥ `1f16882` — which, per 2026-11-28, it is not (new **B-10**) |
| §3 **B-7** | needs a stack | the stack exists; what blocks it is people, devices and a slot — **and** audibility needs a *write* to demo configuration that is currently switched off |
| §3 **B-9** | which host the run targets | **closed as a question**; what remains is the access *method*, folded into B-1 |
| new **B-10** | — | the deployed build predates the fix the display-board checks are meant to observe |

---

## 1. Executive status

### 1.1 Where Wave 7 actually stands

The acceptance harness proved everything that needs no database, and the reports say so without
softening it: 105 paths / 145 operations, 11 of 11 MVP §12 steps with every endpoint present,
145 unauthenticated probes (**141 × `401`, 1 × public `422`, 3 × public reads failing on the
connection, 0 × unauthenticated `2xx`**), 50 persona capability assertions with 0 failures,
`686 frontend tests / 684 pass / 0 fail`, `npm run build` compiled, one Alembic head
(`b8e4c1a7d930`) read offline. Wave 7 exit criteria are **not met**, for three separable reasons:
the database-dependent half of the suite cannot start, no browser was available, and no human
rehearsal was performed.

### 1.2 The five findings of this readiness window

**(1) B-5 as previously written is imprecise, and that matters.** The blocker was recorded as
"PostgreSQL unreachable". Measured in this window, without touching any database:

| Target | Result (3 TCP probes, 2026-11-29) |
|---|---|
| `127.0.0.1:5433` — the port the **suite and compose use by default** | **closed / filtered** |
| `127.0.0.1:55432` — the port **earlier windows used successfully** | **OPEN**, 3 of 3 attempts |

Earlier windows (Register §15.1, and `AMSDP_D3_Fixture_and_MP-46_OPC3_Target_Id_Implementation_Report_V1.0.md`)
ran a **whole-suite green pass and `alembic upgrade head` against a PostgreSQL 16.4 server on
`127.0.0.1:55432`**, using disposable databases (`amsdp_verify_1127`, `amsdp_verify_1129`, …).
The W7 window, following `common/database.py`'s default, pointed at 5433 and got `Connection
refused` 4 106 times. **So B-5 is not "this host has no database"; it is "the suite is pointed at a
closed port, and no window has been authorised to point it at the live one with a disposable
database."** That is a cheaper blocker than the reports imply — and a more dangerous one, because
the wrong resolution (running against the live `amsdp` database) would corrupt developer data.

What this window **did not** establish, because establishing it needs a connection that is outside
this window's authority: whether the 55432 listener is PostgreSQL, which version it is, what roles
exist, and which databases are on it. Its owning process could not be attributed
(`Get-Process -Id 28424` returns an empty name; `tasklist /FI "PID eq 28424"` reports no match), so
the listener is running under a session this shell cannot see. **Unverified, and treated as such.**

**(1a) V1.1 correction — that table measures the wrong machine.** Both targets above are addresses on
**this Windows workstation**. Neither is the AMSDP database. The application runs on the owner's
Ubuntu PC at `192.168.68.108`, where `docker-compose.yml` publishes PostgreSQL as `5433:5432`, the
eight services as `8110`–`8117` and the frontend as `3100`. So:

* `127.0.0.1:55432` is **historical evidence only** — a local PostgreSQL 16.4 that earlier windows
  used for disposable-database migrations and suite runs. Useful as proof that the suite *can* pass;
  useless as evidence about the deployment.
* `127.0.0.1:5433` being closed is **not** evidence that the deployment has no database. It is
  evidence that nothing is published on *this workstation* on that port. The coincidence of numbers
  is the root of the mis-framing: `common/database.py` defaults to `127.0.0.1:5433`, which on Windows
  means "nothing here", while on Ubuntu the same port number is the demo database.
* The reading of `127.0.0.1:55432` as "the live one" is **withdrawn**. §2.6 replaces it with a
  five-port observation of the host that actually serves AMSDP.

**(2) No browser automation exists anywhere in this repository.** Measured, not assumed:
`frontend/package.json` devDependencies are `autoprefixer`, `postcss`, `tailwindcss` — no
Playwright, Puppeteer, Cypress or jsdom. The frontend suite is `node --test tests/*.test.mjs`
(**55 modules**), i.e. pure-module assertions plus static contracts such as
`a11y-page-contract.test.mjs`, `display-board.test.mjs` and `i18n-coverage.test.mjs`. These are
valuable and they are **not** rendered-DOM verification. W7.2 cannot be closed by an agent on this
host without an owner-authorised dependency addition, or by a human with a browser.

**(3) There is no dependency scanner, and CI has no scan gate at all.** `.github/workflows/ci.yml`
runs, for the backend: install deps → `alembic upgrade head` → `pytest -q`; for the frontend:
`npm ci` → `npm run build` → `npm test`. No `pip-audit`, `safety`, `bandit`, `trivy`,
`npm audit`, no Dependabot config, and no lint/type gate either. Nothing in `backend/requirements-dev.txt`
(`alembic`, `pytest`, `httpx`) or the eight service `requirements.txt` files installs a scanner.
The absence of a scanner is **not** a security pass and **not** a reported vulnerability — it is
an unmeasured dimension (O-W7.5-1).

**(4) Backup/restore verification has its own separate prerequisite.** MVP §11 requires
"Backup and restore procedure is documented **and tested**". `_tools/pg_backup.sh` and
`_tools/pg_restore_test.sh` both run `pg_dump`/`psql` **inside the `postgres:16` container**
(`AMSDP_DB_CONTAINER`, default `amsdp-db-1`), specifically so client and server versions match.
Docker is **not installed** on this host, and no host `psql`/`pg_dump` is on `PATH`. So this item
cannot be closed by pointing the suite at 55432 — it needs Docker, or host PostgreSQL client
binaries, and a disposable restore target.

**(5) The runtime architecture, corrected (V1.1).** The application does not run on this machine. It
runs on the owner's Ubuntu PC at `192.168.68.108`, and every "this host" above must be read as
*workstation*, not *runtime*. Probed this window by TCP `connect()` only: `5433` **open** (the
published PostgreSQL), `3100` **open** (frontend), `8110` **open** (service tier), `22` **closed**
(*no SSH*), and `5432`, `5434`, `55432` **closed** (*no second database instance*). The deployment is
up and reachable; there is still no authorised way to run anything on it, and no database of the
suite's own. §1.4 separates the five entities, §2.6 records the measurement, §3.3 proposes the
isolated test database.

### 1.3 What this window deliberately did not do

No DB connect (including to 55432), no `psql`, no `alembic` run against a live URL, no database
creation, no migration, no seed, no reset, no package install, no `npm install`, no Ubuntu host
contact (`192.168.68.108` was **not** probed in V1.0's window), no service start, no rebuild, no
commit, no push, no `.clinerules` or owner-controlled document edit. Every action was a file read, a
`git` read, a TCP `connect()` (which sends no application data and no credentials) or a
process/service listing.

**V1.1 amendment.** The parenthetical above is V1.0's and is left standing because it was true of that
window. V1.1 **did** probe `192.168.68.108` — eight ports, `connect()` only: no credential, no
protocol handshake, no SQL, no HTTP request, no login, no session. §2.6 records it.

### 1.4 The five entities this plan must not confuse

| # | Entity | Where it is | What it is for | State in this window |
|---|---|---|---|---|
| **1** | **Windows development workstation** | this machine | source edits, local tests, `git` | measured: no Docker, no `psql`/`pg_dump`/`pg_restore`, `ssh` client **present**, `psycopg2` **2.9.13** in `.venv`; `127.0.0.1:5433` closed, `127.0.0.1:55432` open |
| **2** | **Ubuntu runtime / demo host** | `192.168.68.108` | runs the compose stack; the only place AMSDP actually serves | TCP only: `22` closed, `5432` closed, **`5433` open**, `5434` closed, `55432` closed, `3100` open, `8110` open (§2.6) |
| **3** | **Ubuntu demo database** | `amsdp_demo`, volume `amsdp_demo_pg_data`, inside the demo project's `db` container | the synthetic demo dataset that the demo and any rehearsal runs on. **Read-only by standing rule; never a test target** | identity established 2026-11-28 *from inside the application* (single tenant `demo-org-001`, the seed's own `demo-*` identifiers); **not** consulted in this window |
| **4** | **Proposed isolated Ubuntu test database** | a separate `db`-only container: own compose project, own volume, own host port | a disposable target for the 1 025 blocked suite tests, created empty and dropped afterwards | **proposed, not created** (§3.3) |
| **5** | **Historical Windows `127.0.0.1:55432`** | this workstation | earlier windows' disposable-database runs (PostgreSQL 16.4; `amsdp_verify_1127`, `amsdp_verify_1129`, …) | open now, contents unverified; **no part of the runtime** |

**The rule that follows from the table.** Evidence about the *runtime* can only come from rows 2–3.
Evidence that the *suite* is green can come from row 4 (preferred: same engine as the demo) or row 5
(historical, cheap, but it says nothing about the deployment). Evidence about the *repository* comes
from row 1. Any sentence that mixes two rows is the error V1.1 exists to correct — and the first place
it appeared was §1.2 (1), now annotated as (1a).

---

## 2. Confirmed current repository and evidence baseline

Measured in this window, not carried over from the Wave 8 report.

### 2.1 Repository

| Fact | Value |
|---|---|
| Branch | `hackathon-mvp`, tracking `origin/hackathon-mvp` |
| HEAD | **`32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f`** — *"docs: OA-1 manifest, T-10 and OA-8/B-2 plans, reconciliation and deviation"* |
| Preceding | `c6886cf` (T-10), `1f16882` (the MP-38 translator fix — **present**, so W7.2's source prerequisite holds) |
| Working tree | **107 entries: 24 modified, 83 untracked** — Wave 8 recorded 106 (24 + 82); the difference is the Wave 8 report itself, written after that count was taken. **Measured immediately before this document was written; with this document the tree is 108 (24 + 84).** No commit, push or tag since `32ae59a` |
| `var/` | gitignored (`.gitignore:50: /var/`), so every evidence file below is untracked scratch by design |

### 2.2 Wave 7 evidence files — all present

| File | Size | Written |
|---|---:|---|
| `var/w7_backend_full.txt` | 13 287 974 B | 2026-11-29 08:41 |
| `var/w7_probe/` (8 service inventories) | directory | 08:52 |
| `var/w7_acceptance_report.json` | 9 253 B | 08:53 |
| `var/w7_alembic_heads.txt` | 24 B | 08:53 |
| `var/w7_check.txt` | 1 974 B | 08:53 |
| `var/w7_frontend_tests.txt` | 53 600 B | 08:54 |
| `var/w7_frontend_build.txt` | 2 847 B | 08:55 |

### 2.3 The blocked-suite arithmetic, re-derived from the captured log

| Quantity | Value | How derived |
|---|---:|---|
| Result line | **`13 failed, 598 passed, 3693 warnings, 1012 errors in 1876.05s`** | tail of `var/w7_backend_full.txt` |
| Tests that could not run | **1 025** = 1 012 errors + 13 failures | arithmetic |
| Test modules in the suite | **72** | `backend/**/test_*.py`, `__pycache__` excluded |
| Modules appearing in the ERROR/FAILED summary | **49** | module names extracted from the summary block |
| Modules that never emitted a setup error | **23** | the complement — they ran and passed with **no reachable database**, so they are demonstrably database-independent |
| The 13 failures | `test_queue_room_snapshot.py` **7**, `test_tracking_rate_limit.py` **5**, `test_seed_demo.py` **1** | `FAILED` lines grouped by module |
| Assertion failures in the log | **0** | no assertion-failure line exists |

The largest erroring modules (of the 1 012 error entries, 984 are attributable to a summary line):
`queuing/tests/test_queue.py` 94, `scheduling/tests/test_scheduling.py` 54,
`identity/tests/test_identity.py` 44, `tests/test_facility_doctor.py` 40,
`scheduling/tests/test_schedule_blocks.py` 35, `tests/test_multidisplay.py` **34**,
`tests/test_overbooking_api.py` 33, `appointment/tests/test_appointment_calendar_filters.py` 32,
`tests/test_sequence3.py` 29, `appointment/tests/test_appointment_reliability.py` 28,
`tests/test_queue_priority.py` 27, `tests/test_dqds.py` 26,
`appointment/tests/test_appointment_list.py` 26. These 13 modules carry 461 of the errors; every
one of them fails at **setup** on `psycopg2.OperationalError … 127.0.0.1, port 5433`.

**There is no way to select database-free tests by marker.** `backend/` has no `pytest.ini`, no
`pyproject.toml` and no `setup.cfg`; grep for `pytest.mark.db|database|postgres` across the test
tree returns **0**. Selection today is by explicit module path only — which is why the Wave 7
window had to name its modules one by one.

### 2.4 The 23 database-independent modules

`organization/tests/test_container_layout_import.py`, `test_voice_pack_policy.py`,
`patient/tests/test_patient_facility_day.py`, `queuing/tests/test_queue_events.py`,
`tests/test_attendance_cancellation_contract.py`, `test_collection_purity.py`,
`test_denial_audit_contract.py`, `test_doctor_mobile_enforcement.py`, `test_doctor_mobile_policy.py`,
`test_overbooking_contract.py`, `test_queue_priority_contract.py`, `test_queue_slip.py`,
`test_report_export.py`, `test_role_coverage.py`, `test_schedule_audit_coverage.py`,
`test_symptom_catalogue.py`, `test_synthetic_scenario_plan.py`, `test_synthetic_scenario_writer.py`,
`test_token_numbering.py`, `test_wave2_scheduling_window.py`, `test_wave2_seat_allocation.py`,
`test_wave3_qr_workflow.py`, `test_wave3_queue_lifecycle.py`.

### 2.5 Correction to the Wave 7 report

Wave 7 §6.1 records `test_multidisplay.py` as **"26 errors"**. The captured log contains **34**
`ERROR tests/test_multidisplay.py::…` lines. The number in §6.1 is wrong; §6.1 has been annotated
with the measured figure rather than left standing. No other figure in either report was found to
disagree with the captured evidence during this pass (the 47-route and 24-gate corrections had
already been made in-window).

**V1.1 addition.** The figure was in fact published **twice** — in §6.1 and in the §4/§5 surface table
(row MP-35 / MP-40). The second copy still read "26" after the first correction, which made the report
contradict itself in two places. It now carries the same in-place annotation, so the claim above
("no other figure disagrees") is true again rather than merely stated.

### 2.6 What remote read-only observation established about the Ubuntu host *(V1.1)*

Measured 2026-11-29 by TCP `connect()` only — **no credential, no protocol handshake, no SQL, no
HTTP request, no login**. A `connect()` proves a socket accepts; it does not prove what is behind it.

| Port | Result | Reading |
|---:|---|---|
| `22` | **closed / filtered** | **no SSH listener.** There is no shell on the Ubuntu host I may use, and none was attempted |
| `5432` | closed | the database is not published on its native port |
| **`5433`** | **OPEN** | the published PostgreSQL port — `docker-compose.yml` maps `5433:5432`, and 2026-11-24 and 2026-11-28 both recorded it answering. **PostgreSQL on Ubuntu is running and LAN-reachable** |
| `5434` | closed | no second database on the next port |
| `55432` | closed | **no second PostgreSQL instance exists on the Ubuntu host** — the isolated instance of §3.3 would be the first |
| `3100` | OPEN | the frontend entry point answers |
| `8110` | OPEN | the service tier answers (`8111`–`8117` belong to the same compose project; not re-probed) |

**Established.** PostgreSQL is running on the Ubuntu host, published on `5433`, reachable from this
workstation. The application tier is up. There is **no** separate test instance, and **no** way to
administer the host over SSH.

**Not established, and not establishable read-only from here.** The PostgreSQL **version**; the
**role** list and whether any role may `CREATE DATABASE`; the **database** list; whether `amsdp_demo`
is still the running database; the **runtime Alembic head**. Each needs either an authenticated
connection or a command run *on* the host by someone entitled to run it. A TCP accept cannot answer
any of them — and inferring them from `docker-compose.yml` would be inference dressed as measurement.
The official `postgres` image makes `POSTGRES_USER` (`amsdp`) a superuser, so a superuser role
*should* be able to create a database; that is stated here as **inference from configuration** and
stays **UNKNOWN** until §3.3's access method runs.

**Safety consequence — the danger moved closer, not further.** Because `5433` is a live,
demo-serving PostgreSQL that this workstation can reach in a single line of Python (`psycopg2` 2.9.13
is installed here), the *wrong* fix is now one environment variable away: a DSN pointing at
`192.168.68.108:5433/amsdp_demo` would run 1 025 tests — many of which create, mutate and delete
rows — **against the demo dataset**. Nothing in this plan does that, and §3's B-1 row forbids it by
name.

---

## 3. Blocker register

**Ten blockers** *(V1.1: nine in V1.0, plus B-10)*, each revised where the architecture required it.
Every row names the acceptance criterion it holds, the **exact** missing prerequisite, the proposed
resolution, who must authorise it, and the artefact that closes it. Nothing here is a request for a
broad audit; every row ends in a check someone can run. Where V1.1 overturns a V1.0 premise, the row
says so in place instead of quietly reading as though it had always been right. §3.3 proposes the
isolated test database, §3.4 records the browser arrangement, §3.5 lists what stays prohibited on the
Ubuntu host.

| ID | Blocks | Exact missing prerequisite | Proposed resolution | Authority required | Evidence that closes it |
|---|---|---|---|---|---|
| **B-1**<br>test-database target | All 10 workflow gates; 4 of 8 security gates; all 11 MVP §12 journeys; 1 025 of 1 623 tests | An **authorised disposable** PostgreSQL database the suite may write to, on a host I am entitled to reach. *V1.1: V1.0 said "port 55432 is open (§1.2)" and treated that as the target — withdrawn (§1.2 (1a)); 55432 is a workstation instance and no runtime evidence can come from it.* The real options: **(a)** the **Ubuntu host**, where `5433` is open but serves **`amsdp_demo`**, `5434`/`55432` are closed so **no test instance exists yet**, and there is **no SSH listener** — the transport itself is a missing prerequisite; **(b)** this workstation's historical `127.0.0.1:55432`, open and usable, but it answers only "can the suite pass", never "is the deployment sound" (§1.4) | §3.3: an isolated **`db`-only** container on the Ubuntu host — own compose project `amsdp_w7test`, own volume, host port **`5434`**, `pg_hba` limited to this workstation's address, database `amsdp_w7_<date>`; **never** `amsdp_demo`, **never** `amsdp`. Transport per §3.3 **T-1** (owner-run on the host) or **T-2** (that container reachable from this workstation). `seed/synthetic_scenario.py` already refuses non-disposable names | **Owner**: (a) the home of the test database — Ubuntu or workstation; (b) the transport, T-1 or T-2; (c) one named disposable database; (d) if T-2, the port and the single permitted client address. No credential is written to the repository or to any report | (i) a version transcript naming the server; (ii) the creation transcript for the disposable name; (iii) `alembic upgrade head` ending at `b8e4c1a7d930`; (iv) the suite's result line |
| **B-2**<br>applied schema state | §11 "migrations can create and update the schema reproducibly"; W8 §2.2's "applied state UNKNOWN" | *V1.1: V1.0 said "a database to read `alembic_version` from — B-1", which was wrong. A disposable database's head is whatever was just migrated into it; it proves nothing about the deployment.* What is missing is a **read of the deployed database itself** (`amsdp_demo` on `192.168.68.108:5433`) | The **four read-only statements** already specified in `docs/deployment/AMSDP_B4_Database_Access_Decision_Brief_V1.0.md` §3 — `select version_num from alembic_version;`, the three `to_regclass()` calls, and `docker compose ps` — run by the owner in their own terminal. That is that brief's **Option A**: no new listener, no new role, no tunnel, no credential leaving the host | **Owner**: run four commands on the Ubuntu host and paste the output. **Independent of B-1** — it needs no test database, so it can close before the suite ever runs | A quoted `version_num`, the three `to_regclass()` results, and `docker compose ps` naming the container and database. If the head is **behind**, advancing it is a separate maintenance-window authorisation (PO-10), not part of this read |
| **B-3**<br>isolation / concurrency / rate-limit | §11 "tenant-isolation tests pass", "branch scope enforced", "critical booking/capacity operations transactionally safe" | B-1 | Run the named suites: `tests/test_security.py`, `tests/test_denial_audit.py`, `test_cross_branch_capability.py`, `test_queue_priority.py`, `appointment/tests/test_capacity_integrity.py`, `tests/test_tracking_rate_limit.py`. Concurrency needs more than one connection — state the worker model or declare it single-process | Owner (B-1) | Suite logs with **0** failures and **0** connection errors, plus an explicit note on whether concurrency ran in one process or several |
| **B-4**<br>backup / restore | §11 "backup and restore procedure is documented **and tested**" | *V1.1: V1.0 framed this as "Docker (absent) or host client binaries" — as if the scripts should run on this workstation. They are **Ubuntu-native and container-bound**: `_tools/pg_restore_test.sh:67` invokes `/home/shomonrobie/amsdp/.venv/bin/python`, and both scripts `docker exec` into `postgres:16` (default container `amsdp-db-1`). They cannot run here at all, and installing Docker here would still not touch the database that needs the backup.* What is missing is authorisation to run them **where the database is** | On the **Ubuntu host**: `AMSDP_DB_CONTAINER=amsdp_demo-db-1 AMSDP_DB_NAME=amsdp_demo _tools/pg_backup.sh` then `_tools/pg_restore_test.sh <dump>`, which restores into its own throwaway `amsdp_restore_test` and drops it. Preferred: point `AMSDP_DB_CONTAINER` at the §3.3 isolated instance, so not even a temporary database is created on the demo instance | **Owner**: authorise (a) a `pg_dump` **of the demo database** — a read of demo *data*, wider than reading its revision — and (b) the restore into a throwaway database, rejecting or accepting the demo instance as that target | `_tools/pg_restore_test.sh` printing **VERIFIED**, with the dump filename, the target database, the six row counts (`organizations`, `branches`, `staff_users`, `patients`, `appointments`, `audit_events`) and the restored `version_num` |
| **B-5**<br>browser verification | W7.2 (MP-38 / MP-39 / MP-40 / MP-42 / MP-43 / MP-45) — 9 checkboxes; §11 "works on mobile and desktop browsers"; MP-38 VERIFIED | *V1.1: V1.0 asked for "a rendered browser and, for repeatable evidence, automation" without saying **what the browser points at**, and listed "a running stack" as missing. The stack is running.* What is missing: a **browser on this workstation aimed at the Ubuntu frontend** `http://192.168.68.108:3100` (§3.4), plus, for repeatable evidence, automation — no Playwright / Puppeteer / Cypress / jsdom in `frontend/package.json`, and the 55 `node:test` modules prove pure logic and static contracts, not DOM | **(a)** Owner-authorised `npm i -D playwright` plus one spec; **or (b)** a human performs the 9 checks in a Windows browser and records screenshots. **Both depend on B-10** — without the rebuild the run observes a build that predates the very fix under test | **Owner**: choose (a) or (b); for (a) approve the dev dependency; and authorise B-10's rebuild | Either a Playwright log with assertions and traces, **or** 9 dated screenshots naming `192.168.68.108:3100`, the display scope and the observed label language — from a deployment built from ≥ `1f16882` |
| **B-6**<br>multi-display demo + pollers | W7.3 — 6 checkboxes; O-W7.3-1 (six pollers unmeasured) | *V1.1: V1.0 listed "a running stack" as the missing prerequisite. It exists — the Ubuntu deployment answers on `3100`, `8110` and `5433` (§2.6).* What is missing: **B-10** (a build containing the display changes), **B-5** (an observer), and **authorisation to write two synthetic displays and one queue entry into `amsdp_demo`** — the demonstration cannot be staged without demo writes | With the stack running: create two synthetic displays at different scopes, call one queue entry, assert presence and absence, disable one display, then run 6 concurrent pollers from one IP and record status codes and latencies | **Owner**: B-10; and a decision on the demo writes — MP-40 either writes to `amsdp_demo` (fast, and the demo data is synthetic and re-seedable) or runs against the §3.3 isolated stack **with the application pointed at it**, which is a deployment change. Nothing in this plan authorises either today | Display JSON payloads before/after the call (proving absence is **server-side**), a 6-poller log with timings and any `429`s, and the public-read rate ceiling observed |
| **B-7**<br>rehearsals | W7.4 — 7 checkboxes; the Wave 7 exit criterion; audibility (O-W6.1-1) | *V1.1: "a running stack" was never the gap — the Ubuntu stack is up and reachable from this workstation.* What is missing: two people (operator + observer), a room, a printer, a phone camera, a speaker, a 7–11 PM slot — **and**, for audibility, a demo configuration able to produce sound. On 2026-11-28 `queue-calling-config` for `demo-org-001` read `doctor_queue_calling_enabled: false` and the voice-pack library was `{"packs":[]}`, so a call is **silent**: the equipment can be in the room and the audibility check still cannot pass | Run §5 of the W7 programme twice, timed, from this workstation against `192.168.68.108:3100`. Audibility needs one of: **(i)** authorise the demo-config write plus one voice pack; **(ii)** demonstrate audibility on the §3.3 isolated stack instead; **(iii)** record audibility as **UNMET** and leave O-W6.1-1 open | **Owner**: schedule, participants, devices, venue; **and** (i), (ii) or (iii) for audibility | Two dated rehearsal records with start/end times, per-step durations, hesitations, recovery steps, a printed-slip photo, a QR-scan result, and a **named human's** audibility statement — or an explicit UNMET line |
| **B-8**<br>dependency scanning | W7.5 "run dependency/security checks available in the repository"; O-W7.5-1; the §11 quality band | A scanner. None installed; CI has no scan step; no Dependabot config | **(a)** Owner approves adding `pip-audit` (dev-only) and an `npm audit --omit=dev` CI step — a dependency **and** workflow change; **or (b)** an explicit owner waiver for the hackathon scope | Owner: (a) or (b). A waiver is a decision, not a pass | Either a scanner report with findings listed (never "no findings" unless it ran) **or** a signed waiver naming what stays unmeasured |
| **B-9**<br>demo host reachability | **CLOSED as a question, 2026-11-29 (V1.1)** — V1.0 asked "which host does verification target" | Nothing. Measured by TCP `connect()` (§2.6): `192.168.68.108` answers on `3100`, `8110` and `5433`; `22` closed; `5432`/`5434`/`55432` closed. *V1.0's line "local `3100`/`8110` are closed, so nothing runs on this host" was true and, in V1.1, beside the point: the application was never supposed to run here* | Closed by observation, not by a decision. What it converts into is B-1's **transport** problem: the host is reachable, but the only open services are HTTP and a database that serves the demo — no shell, no second database | — | §2.6's probe table: port, result, date. Reachability only — it does not identify what answers behind each port |
| **B-10**<br>deployed build currency *(new in V1.1)* | W7.2 — MP-38 above all — and any rehearsal that shows a display board | A frontend **rebuilt and redeployed** from a revision ≥ `1f16882`. On 2026-11-28 the served chunk `/_next/static/chunks/pages/queue-display/[org]/[branch]-f186bf1abd357345.js` called `tr(` **4 times while defining `tr` 0 times**, and threw `ReferenceError` on the `?display=cardio` board — so the running build predates `1f16882`. This window did **not** re-check it: `3100` was probed by TCP only, and no bundle was fetched | On the Ubuntu host: `docker compose -p amsdp_demo -f docker-compose.yml -f docker-compose.demo.yml up -d --build` from a checkout at ≥ `1f16882` (or the `frontend` service alone). A **deployment** act in a window — not a code change, and not a step this plan takes | **Owner**: authorise the rebuild, and say whether it is the whole stack or the frontend only | A served `buildId` different from `1VuqrP7MqU8FEQndqEp2P`, plus the `queue-display` chunk no longer containing a dangling `tr(` |

### 3.1 The two blockers no engineering effort can close

B-5 and B-7 need a human in front of a screen and a room with people in it. B-6 needs one of them
too. A harness cannot substitute for any of them, which is why the Wave 7 exit criterion ("two
rehearsals are recorded") is not an automation task and why the Wave 7 report records them as
**BLOCKED / PENDING** rather than "in progress".

### 3.2 What is *not* a blocker, though it looks like one

* **The MP-38 fix.** `1f16882` is in the history and the frontend builds 14/14 pages from it. The
  source prerequisite is satisfied; only the observation is missing.
* **The API surface.** 105 paths / 145 operations are mounted and measured. Nothing about W7.2 needs
  new endpoints.
* **The synthetic data.** `backend/seed/seed_demo.py` and `synthetic_scenario.py` exist, are
  idempotent, and refuse production and non-disposable targets. Seed data is not the gap.
* **The demo credentials.** They exist in the owner's file (cited by path in W8 §4.3, never
  reproduced). Having credentials is not the same as having a browser.

### 3.3 Proposed isolated Ubuntu test database — design, transport, approval *(V1.1)*

**Not created, not connected to, not authorised.** This is the shape a later window would need
approved.

**Why a `db`-only container, not a second stack.** `docker-compose.demo.yml` states that the demo and
development projects use **identical host ports**, so they cannot run concurrently; a second full
stack would fight the running demo for `3100` and `8110`–`8117`. And the suite needs no services:
`backend/conftest.py` drives the application in-process through `TestClient` and reads only
`AMSDP_DATABASE_URL`. One database container is therefore sufficient — and it disturbs nothing that is
currently serving.

| Property | Proposed value | Reason |
|---|---|---|
| Compose project | `amsdp_w7test` (its own `-p`) | separate network and container names; no collision with the `amsdp_demo` project |
| Image | `postgres:16-alpine` | the same major as the demo container **and** as `.github/workflows/ci.yml`, so a green suite means something for the deployment |
| Volume | `amsdp_w7test_pg_data`, created and removed with the project | never `amsdp_demo_pg_data`, never `amsdp_pg_data` |
| Host port | **`5434`** — both `5434` and `55432` are closed on the host today (§2.6) | a number distinct from the demo's `5433`, so a stray `5433` DSN cannot reach it by accident |
| Client restriction | `pg_hba.conf` accepts **one** address: `192.168.68.<workstation>/32` | the difference between a test database and another exposure. The container answers this workstation and nothing else |
| Database name | `amsdp_w7_<YYYYMMDD>` | disposable by name. `seed/synthetic_scenario.py`'s refusal logic and `test_synthetic_scenario_writer.py` are built on exactly this rule |
| Lifecycle | `up` -> `alembic upgrade head` -> suite -> `down -v` | nothing persists; nothing is left for a later window to clean up |

**The transport problem, stated plainly.** With `:22` closed there is no tunnel, and with no SSH there
is no way for this workstation to run a command on the Ubuntu host. Three coherent answers, and only
these:

| # | Method | What it needs | Exposure created | What it closes |
|---|---|---|---|---|
| **T-1** | **Owner-run on the host, agent reads the pasted output** — the owner creates the database, migrates it and runs the suite there | an owner terminal; a few minutes per run | **none** — no new listener, no new role, no credential leaving the host | B-1 and B-3 fully; B-2 separately (its own row) |
| **T-2** | **The §3.3 `db`-only container, reachable from this workstation** and from nowhere else | the container, one host port, and its `.env` password | a PostgreSQL on one LAN port, accepting **one** client address | B-1 and B-3 with fast iteration; also gives B-4 a restore target that is not the demo instance |
| **T-3** | **SSH tunnel**, per PO-10 Option A+ step 1 of `docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md` | the key-only SSH listener that plan describes — approved as an approach, explicitly **not executed** | the smallest of the three, once SSH exists | everything eventually, including B-4 and the B-2 read |

**Recommendation.** **T-2** for the suite: it needs no host-level change, no SSH decision and no
credential in the repository, and it keeps the demo database untouched by construction. **T-1** if the
owner prefers zero new listeners and will paste output. **T-3** when the owner schedules PO-10's window
anyway. Choosing T-2 does **not** authorise using the existing `:5433` exposure — that remains the open
risk PO-10 exists to remove.

**What the owner must approve, as one list.** (1) the home of the test database — Ubuntu or this
workstation (§3 B-1); (2) the transport, T-1 or T-2; (3) one named disposable database; (4) if T-2,
the container port and the single permitted client address; (5) explicitly, that `amsdp_demo` stays
**read-only** for the whole exercise. The credential stays in the host `.env` or in the owner's own
shell: it is never written into the repository, into a report, or into a commit message.

### 3.4 Browser verification arrangement — recorded, not performed *(V1.1)*

| Element | Arrangement |
|---|---|
| Browser | a **Windows** browser on this workstation; the exact one is named in the verification record |
| Application | the **Ubuntu-hosted** AMSDP frontend, `http://192.168.68.108:3100` — the compose stack's only public entry point, which proxies every `/api/v1/*` prefix to `8110`-`8117` |
| Accounts | **synthetic demo accounts only**, per the owner-controlled `docs/demo/AMSDP_Demo_Credentials_V1.0.md`, cited by path and never reproduced here. Five were verified to authenticate on 2026-11-28; `admin` was not tested and must not be guessed |
| Board URLs | `http://192.168.68.108:3100/queue-display/UPH-001/BR-UPH-001`, plus `?display=cardio` and `?display=main-hall`. The 2026-11-28 report established that the `/queue-display/BR-UPH-001/cardio` form is malformed: `BR-UPH-001` is the **branch** code and `UPH-001` the **organisation** code |
| Precondition | **B-10** — the deployed build must be from a revision >= `1f16882`, or the cardio board's error page will be recorded as the product's behaviour |
| Boundary held in this window | **no login, no session, no HTTP request, no screenshot.** `3100` was probed by TCP `connect()` only (§2.6) |

### 3.5 Standing prohibition on the Ubuntu host — unchanged by this revision

Nothing in this document authorises, and nothing earlier may be read as authorising: running the suite
against `amsdp_demo`; creating, dropping or altering a database; creating or altering a role; running
`alembic upgrade`, `downgrade` or `current` against the demo database; seeding, resetting or deleting
rows; backing up or restoring against the demo instance; editing `docker-compose.yml`,
`docker-compose.demo.yml`, `.env` or `pg_hba.conf` on the host; restarting PostgreSQL or any
application service; enabling queue calling; uploading a voice pack; rebuilding or redeploying the
frontend. Each is a separate, explicit grant, and §4's first step is where they are asked for.

---

## 4. Dependency-ordered execution sequence

Ten steps, re-pointed at the Ubuntu host by V1.1. The order is forced: nothing that needs a schema can
precede B-1, and nothing that observes the deployment can precede B-10. Steps 7 and 8 can run in parallel with 2–6 once the owner has
decided B-5 and B-8.

| # | Step | Needs | Produces | Can start |
|---|---|---|---|---|
| **1** | Owner decision pack: **B-1 (home + transport T-1/T-2 + disposable name)**, **B-2 (four reads on the host)**, B-5 (a or b), B-8 (a or b), **B-10 (rebuild)**. B-9 is closed | nothing | five recorded decisions | **now** |
| **2** | Establish the target: version, roles, database list — **on the Ubuntu host** (T-1) or against the §3.3 container (T-2) | B-1 | transcript proving the version and that no disposable database exists yet | after 1 |
| **3** | Create the disposable database; `alembic upgrade head` to `b8e4c1a7d930` | 2 | migration transcript for the **test** database | after 2 |
| **4** | Full backend suite against the disposable DB; publish the result verbatim | 3 | the figure that replaces "13 failed / 598 passed / 1 012 errors" | after 3 |
| **5** | **Read `version_num` from the demo database** (owner-run, Option A); B-2 closed | 1 — a read, not a database | head confirmed from the deployment, not from a disposable target or from scripts | after 1, **independent of 2–4** |
| **6** | Security sweep: isolation, branch scope, capacity, rate limit, denial audit, log inspection | 4 | B-3 closed, or the exact failures | after 4 |
| **7** | Browser verification of the 9 W7.2 checks **in a Windows browser against `192.168.68.108:3100`** (automation or human) | 1 (choice) + **B-10** rebuild | B-5 closed | after 1 and B-10, in parallel |
| **8** | Multi-display demonstration: two scopes, one call, disabled display, 6 pollers | a running stack + authorisation for two synthetic display writes | B-6 closed; O-W7.3-1 answered | after 7 |
| **9** | Two timed rehearsals incl. 7–11 PM, cancellation draw, printed slip, QR scan, audibility | B-7's people and devices **+ one audibility route (i)/(ii)/(iii)** | B-7 closed | after 7 and B-10 |
| **10** | Re-issue the Wave 7 exit assessment against §7; list anything still unmet | 4–9 | a new evidence document, not an edit of the Wave 7 report | last |

**Nothing in steps 2–10 is authorised yet.** Step 1 is the gate, and it is the owner's, not the
agent's.

**V1.1 addition.** No step above authorises anything on the Ubuntu host. Step 5 is the only one that
can proceed without a database of the suite's own, and it is a *read* — four statements the owner runs
in their own terminal. Steps 2–4 and 8 touch a database; steps 7 and 9 need B-10 first; step 6 needs
step 4. The sequence is dependency-ordered, not schedule-ordered: it says what must precede what, not
how long any of it takes.

---

## 5. Tasks that can proceed now, independently of every blocker

These need no database, no browser, no people and no installation. Each is bounded and useful even
if the owner declines B-1 later.

| Task | Why it is safe now | Output |
|---|---|---|
| Re-run the 23 database-independent modules as one named command and publish the total | already proven to run without a database | a single reproducible command and its count, replacing the ten separate invocations in W7 §4.6 |
| Draft the Wave 7 exit evidence pack **template** — one row per §11 item and per §12 step, each with the artefact name that will answer it | writing a template asserts nothing | a checklist the operator fills in, so the verification run produces the right artefacts first time |
| Write the rehearsal script: ordered steps, personas, devices, what to time, what to photograph, pass/fail per step | §5 of the W7 programme is already the specification; a script is not a rehearsal | a runnable script for B-7, with a blank results table |
| Write the 9 W7.2 checks as a Playwright spec **file kept outside the build** (not installed, not wired into CI) | a file on disk installs nothing and runs nowhere | a ready spec the owner can approve into `devDependencies` — no execution claimed |
| Pre-write the exact commands for B-1/B-2/B-3, each with its expected output shape and its refusal conditions | commands that are not run change nothing | a runbook where every command already names the database it touches |
| Verify document-set consistency: 208 `.md` files, Revision 79 present once, Register §30/§31 present, no duplicate headings | read-only | a one-page consistency note, or the defects found |
| Add a `db` pytest marker **as a proposal only** | it is a code change | a patch proposal, so future windows can select database-free tests instead of naming 23 modules |

The first four are the ones that shorten the eventual verification run most: they convert
"we have to figure out what evidence we need" into "we have to fill in a form".

---

## 6. What must wait for the owner, or for something external

| Waiting on | Blocker | The specific decision or resource | If declined |
|---|---|---|---|
| **Owner** | **B-1** | The **home** of the disposable test database (Ubuntu host, or this workstation), the **transport** (T-1 owner-run, or T-2 the §3.3 container), one named disposable database and — if T-2 — its port and the single permitted client address. A credential stays in the host `.env`, never in the repository | Wave 7's database half stays blocked. The 23 database-independent modules and the API-level acceptance evidence remain the whole of it, and the exit criterion stays unmet |
| **Owner** | **B-2** | Four read-only commands run **on the Ubuntu host** and pasted back — `version_num`, three `to_regclass()`, `docker compose ps` — the Option A of `docs/deployment/AMSDP_B4_Database_Access_Decision_Brief_V1.0.md` §4 | The deployed schema state stays UNKNOWN, and no statement about the runtime's migrations can be made |
| **Owner** | **B-5** | Automation (a dev dependency) **or** a human browser check — in a **Windows browser against `192.168.68.108:3100`**. A *choice*, not a purchase | No MP-38/39/40/42/43/45 display check can be completed; MP-38 stays source-verified |
| **Owner** | **B-8** | A scanner (dependency + CI change) **or** an explicit waiver | The dimension stays unmeasured; a waiver must say so in writing, and is not a pass |
| **Owner** | **B-9** | *Closed 2026-11-29* — the host answers on `3100`, `8110` and `5433` (§2.6). No decision needed; the **transport** question moved into B-1 | — |
| **Owner** | **B-4** | Authorisation to run `_tools/pg_backup.sh` and `_tools/pg_restore_test.sh` **on the Ubuntu host**, where Docker and the database already are; whether a `pg_dump` of demo **data** may be taken; and whether the restore target is the demo instance or the §3.3 one | §11's backup/restore gate cannot be closed. The external dependency V1.0 named — Docker on Windows — does not exist: the scripts are Ubuntu-native |
| **Owner + External** | **B-7** | Two people, a room, a printer, a phone with a camera, a speaker, a 7–11 PM slot — **and** an audibility route: (i) demo-config write + a voice pack, (ii) the isolated stack, or (iii) record it UNMET | Wave 7 exit cannot be met, by construction |
| **Owner** | **B-6** | Authorisation to create two synthetic displays and one queue entry **in `amsdp_demo`**, or a decision to point the application at the §3.3 stack instead | W7.3 stays unperformed, including O-W7.3-1 |
| **Owner + External** | **B-10** | A frontend rebuild and redeploy on the Ubuntu host from a revision ≥ `1f16882` | The display checks and the rehearsal would observe a build older than the fix they test — evidence of the wrong thing |

No owner decision taken earlier is reopened here. Where a prior decision closes a question — the W8 §6
rows marked **DEFERRED**: **PO-07** (MP-21, subscription lifecycle), **MP-26** (distribution
authorisation) and **MP-27** (analytics scope) — this plan does not revisit it. Those items are excluded
from the exit definition in §7.3, which now names them instead of abbreviating them.

---

## 7. What "Wave 7 exit criteria met" will require — precisely

The programme defines the exit in one sentence: *"the MVP script has evidence per step, two
rehearsals are recorded, critical security tests pass, and all unmet criteria are explicitly
listed."* That decomposes into four artefact groups. **All four are required; three of four is not
"nearly there".**

### 7.1 Evidence per MVP §12 step (11 steps)

For each of the 11 steps: a dated transcript of the actual call sequence (HTTP status + response
body from the running stack, with the token's org/branch scope visible) **or** a screenshot from the
rehearsal. Endpoint presence — which W7 already proved for all 11 — does not count as execution
evidence for any of them.

### 7.2 The 24 MVP §11 gates

| Band | Gate | Closing artefact |
|---|---|---|
| Workflow (10) | org configured → branch/roles/doctor/room/schedule → patient register/search → booking → walk-in → one daily queue → status changes/reorder → token numbering → cancel/reschedule history → audit history | the §12 transcripts of 7.1, mapped one to one. Token numbering already has unit evidence (20 tests); that is necessary, not sufficient |
| Security (8) | auth+authz enforced; tenant isolation read **and write**; branch scope; capacity transactional safety; Bangla/Unicode stored and displayed; no secrets committed; migrations reproducible; backup+restore **tested** | isolation logs (B-3); capacity logs (B-3); a Unicode round-trip through the live API; the secret sweep already done (VERIFIED); migration transcript (B-2); `restore_test` transcript (B-4) |
| Quality (6) | automated tests for critical flows; works on mobile **and** desktop browsers; errors understandable and non-leaking; fresh developer can follow setup; deployment configuration documented; limitations recorded | full suite green (B-1); browser check on both device classes (B-5); a denial-response review showing no internals leak; a fresh-clone run of the runbook — **nobody has done this yet, including in W7**; docs exist (W8 §1); docs exist |

One gate deserves naming separately because it has never been attempted: **"a fresh developer can
follow the setup documentation"** was marked PENDING in W7 §5 and will stay PENDING until someone
who is not the author follows the runbook on a clean checkout and records where it broke.

### 7.3 Explicitly out of scope for this exit

Deferred by owner decision, exactly as the Wave 8 completion matrix records them: **PO-07
(MP-21 subscription lifecycle)**, **MP-26 (distribution authorisation)** and **MP-27 (analytics
scope)** — W8 §6, rows marked DEFERRED. Their exclusion is a decision already taken, not a gap this
plan re-opens; but the exit statement must list them as excluded, so that "criteria met" is never
read as "features complete". Any *other* item that is not in §7.1 or §7.2 is not covered by this
definition and must be named explicitly before a Wave 7 exit is declared.

### 7.4 The four arithmetic facts a reader should check

* Backend suite: **0 failures, 0 errors** in an authorised environment (today: 13 failed,
  1 012 errors, all connection).
* Frontend: 684 pass / 0 fail (already true) **plus** the browser checks of 7.2.
* `alembic current` = `b8e4c1a7d930` **read from the deployed (demo) database** — not from the revision
  graph, and not from a disposable target, whose head would merely echo the migration just run (V1.1).
* Two rehearsal records, dated and timed, with a named human's audibility statement.

---

## 8. Wave 7 remains NOT ACCEPTED

**Stated plainly, because the plan's existence could be mistaken for progress on the exit.**

* No item becomes **VERIFIED** by this document. The only things here that were *observed* are
  environment readings: a closed port, an open port, an absent Docker, an absent scanner, an absent
  browser toolchain, a clean `git` history, and the presence of seven evidence files.
* No rehearsal occurred. No audible check was performed. No timing exists.
* No browser rendered any AMSDP page in this window.
* No database was contacted, so nothing here upgrades B-5 to closed, and B-2's "applied state
  UNKNOWN" is **still unknown**.
* **Nothing is ACCEPTED.** Acceptance is the Product Owner's signature alone (MP-34), and the Wave 8
  completion matrix's ACCEPTED column stays empty.
* **V1.1 adds one more thing that is not verification:** eight ports were probed on the Ubuntu host. A
  TCP accept is an observation about a socket, not about AMSDP. B-5, B-6 and B-7 stay exactly as
  blocked as V1.0 recorded them — with one clarification worth having: they are blocked on *people and
  authorisations*, not on missing infrastructure.

The next window that closes any of this must produce the artefact named in §3's last column — not a
narrative saying the artefact would exist if circumstances allowed.

---

## 9. Governance and skill compliance

* **Documents read before planning** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (Revision 79); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §30 and §31, and §15.1
  for the 55432 history; `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`
  (W7.1–W7.5 and Wave 8 blocks plus their annotations); `docs/product/AMSDP_MVP_SCOPE_V1.0.md`
  §11–§12; both Wave 7 and Wave 8 reports; `backend/common/database.py`, `backend/alembic/env.py`,
  `backend/conftest.py`, `.github/workflows/ci.yml`, `docker-compose.yml`,
  `docker-compose.demo.yml`, `frontend/package.json`, `_tools/pg_backup.sh`,
  `_tools/pg_restore_test.sh`, `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md`.
* **Domains routed** (`.clinerules` §4): database/migrations → `saas-multitenant-data` §4–5 and
  `saas-cicd-workflow` §3 (adapted); frontend verification → `saas-frontend-ux` (adapted);
  security → `saas-application-security` and `saas-auth-and-authorisation` (adapted);
  documentation → §11/§12 plus the Docs Index.
* **Skills: none installed** (§5). None was used, claimed or simulated; the governance documents and
  the existing reports were the substitute, as §5 instructs.
* **Execution boundaries honoured** (§9): no server started, no test suite run, no database touched,
  no package installed, no deployment, no destructive git command, no commit or push, no
  `.clinerules` or owner-controlled edit.
* **Non-negotiables honoured** (§3): no credential, token or DSN password is quoted here — the DSN
  appears as a **variable name** and a **port**, never as a secret; the demo credentials file is
  cited by path only; no schema change, no ad-hoc database change, no audit-trail interaction.
* **Evidence standard** (§7): every "OPEN" port, "closed" port and "absent" tool in §1.2 was measured
  in this window and the command is named; everything unmeasured is called **unverified** — notably
  the identity and version of the 55432 listener, which needs a connection this window did not have.
  Nothing is VERIFIED; nothing is ACCEPTED.
* **Owner documents untouched:** `.clinerules`, `AMSDP_Limitations_Report_V1.0.md`,
  `AMSDP_Demo_Credentials_V1.0.md`, the MVP scope, the Business Rules and the system architecture
  were read where relevant and not modified.
* **Documents read for V1.1** (`.clinerules` §12): `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md`
  — the host/port/build identification, the MP-38 bundle defect, the malformed board URLs, the empty
  voice-pack library; `docs/deployment/AMSDP_B4_Database_Access_Decision_Brief_V1.0.md` — the four
  read-only statements and Options A/B/C; `docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md`
  — PO-10 Option A+, the absent SSH listener and the `5433` exposure; `docker-compose.yml`,
  `docker-compose.demo.yml`, `.env.example`, `_tools/pg_backup.sh`, `_tools/pg_restore_test.sh`,
  `backend/common/database.py` — the Ubuntu-native script path and the port defaults.
* **V1.1 verification actually performed:** eight TCP `connect()` probes of `192.168.68.108` (§2.6) and
  a local tool inventory (`psql`, `pg_dump`, `pg_restore`, `docker` absent; `ssh` client present;
  `psycopg2` 2.9.13 present). **A tooling defect is recorded rather than hidden:** an encoding-unsafe
  edit round-trip mangled this document's non-ASCII characters during V1.1; they were repaired by exact
  character-code replacement and re-verified (only `§ — → – · … ≥ ×` remain), so the figures in §10 come
  from a file whose encoding was checked, not assumed.

---

## 10. Files and placement

**Created:** `docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
(this document), per `.clinerules` §11 — an implementation-domain plan belongs in
`docs/implementation/`, and no near-duplicate folder was created.

**Modified:** `docs/implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` §6.1 — one
figure corrected from 26 to **34** error entries, with the correction visible in place rather than
silently overwritten (§2.5).

**Updated for governance (V1.1):** `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 81** — this
document re-registered at V1.1 with its revised size; the docs set stays **209** because no new file
was created — and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§33**.

**Revised in place for V1.1:** this document — new §0, §1.2 finding (1a) and (5), the §1.3 amendment,
§1.4, §2.6, §3 rows B-1/B-2/B-4/B-5/B-6/B-7/B-9, new **B-10**, §3.3–§3.5, §4 steps 1–3 and 5–9, §6, §8,
§9 and this section. Every superseded statement is marked where it stood; **nothing was deleted**, so a
reader can see what V1.0 believed and why it changed.

**Not modified:** any product code, any test, any migration, any permission matrix, any
owner-controlled document, any dependency file, any CI workflow.

**Nothing was moved, renamed or deleted**, so no migration-manifest entry is owed.

---

## 11. Amendment record — 2026-11-29: the separate-container proposal (§3.3, T-2) is withdrawn

**Authority.** A Product Owner decision dated 2026-11-29 (precedence level 2 in `.clinerules` §1): AMSDP holds
no real production patient data; a separate PostgreSQL container is **not required** for test-data isolation;
the existing Ubuntu instance and the existing **`amsdp`** database are to be reused for development and
integration testing; a reset and complete synthetic reseed may follow a reviewed plan.

**What that withdraws in this plan — marked here, not deleted:**

| Where | V1.1 said | Standing now |
|---|---|---|
| §3 **B-1**, "close by" column | an isolated **`db`-only** container on the Ubuntu host — own compose project `amsdp_w7test`, own volume, host port **`5434`**, `pg_hba` limited to one address | **withdrawn.** The target question in B-1 is answered by the owner: **`amsdp`** on the existing instance. No second container, no `5434`, no `amsdp_w7_<date>` |
| §3.3 (whole section) | T-1 vs T-2 comparison, **T-2 recommended** | **withdrawn as a proposal.** T-2 existed to make remote execution possible; with no second container, the transport reduces to the **T-1** shape (owner-run, output pasted back) |
| §3.3 table, "Host port" row | `5434` — chosen because it is closed | **not applicable.** The observation (`5434` closed) remains true and is no longer a requirement |
| §2.6 / §1.3 port table | `5433` open, `5434`/`55432` closed | **unchanged facts**; only their significance changed |
| §3 **B-1**, target prose | `5433` "serves **`amsdp_demo`**" | **conflicts** with the decision's statement that all eight services use **`amsdp`**. Recorded as an open item (**Q-1** in the new plan), not resolved here by preference |

**What does not change — and this is the substance of the amendment:**

* **B-1 is not closed.** Its *target* half is answered by the decision; its **transport** half is not. There is
  still no shell on `192.168.68.108`, so a migration, a seed or a reset cannot be run from this workstation.
  The new plan records this as approval **A-7**, the item most likely to be mistaken for already settled.
* B-2…B-10 remain open and unchanged, including **B-10** (the deployed build predates the fix the display
  checks must observe).
* The 23 database-independent modules remain the whole of the available evidence.
* **Wave 7 remains NOT ACCEPTED**, and §7's exit criteria are untouched.

**Replacement document:** `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` — §3 (the
reuse verdict and five gates), §4 (reseed completeness, including the one item that cannot be reproduced),
§5 (the fail-safe harness, designed and not built), §6 (the reset proposal, specified and not executed),
§8 (recommendation B2) and §9 (the seven approvals, A-1…A-7).

<!-- End of plan (V1.1), with the §11 amendment of 2026-11-29. It closes no blocker: B-9 was answered by
     observation, which closes no acceptance criterion. The separate-container proposal is withdrawn; the
     transport gap it would have solved is not. Wave 7 is NOT ACCEPTED. -->

