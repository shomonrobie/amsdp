# AMSDP — Dedicated PostgreSQL test database: strategy and approval request

> **Task ID:** `AMSDP-TEST-DB-STRATEGY-2026-12-04`
> **Date:** 2026-12-04 (V1.0 corrected the same day — see *Correction record* below) · **Status:** **PROPOSAL — nothing executed** · **Written under:** `.clinerules` §11 (`docs/testing/`) and §6
> **Answers:** Product Owner decision document of 2026-12-04, **§10 "PostgreSQL test infrastructure — important prerequisite"**
> **Authoritative existing record of the target:** `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`
> (the instrument, the target proof, 240 executed tests and the licence/provenance findings — read this before proposing anything about `amsdp_test`)
> **Related:** `.clinerules` §13.5 (database safety), `_tools/amsdp_test_db_env.ps1`, `backend/conftest.py`,
> `backend/pytest.ini`, `backend/common/test_safety.py`, `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` (approval A-3, gates F-1…F-7)

> ### Correction record (V1.0, corrected 2026-12-04 in the same session it was written)
>
> The first version of this document asserted that **"no dedicated test database exists"** and proposed creating
> `amsdp_test`, a new role and a migration run. That was **wrong**, and wrong for a reason worth recording: the claim
> was inherited from §11.1 of the scheduling proposal and written **without reading
> `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`** — a document the
> Docs Index maps to exactly this subject and `.clinerules` §12 requires reading first.
>
> What that record establishes, and what this revision now takes as the starting point: `amsdp_test` **exists** on the
> Ubuntu host, was brought to Alembic head `c9a2f4b8d1e7` by a forward-only migration, is **VERIFIED** as an isolated
> target (`current_database()` read from inside the connection), is driven by an approved instrument
> (`_tools/amsdp_test_db_env.ps1`) that refuses `amsdp`, `amsdp_demo`, `postgres` and `template*` **by name before any
> credential is read**, and has already executed **240 database-backed tests with 0 failures** (2026-12-02).
>
> So the four "create" acts this document originally requested are **withdrawn as unnecessary**. What remains — and what
> §3 now asks — is a **scoped run authorisation**. The original text is preserved in the commit that published it
> (`b85f730`); it is corrected here rather than silently rewritten.


---

## 1. The gap, stated from evidence

The backend suite is a *destructive* suite. Its modules create organizations, staff users, patients,
appointments and queue entries and then **purge** them (`purge_org`, classified C-2 in
`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` §5.1). Pointed at `amsdp` it
would delete development data and append test rows to an audit trail that `.clinerules` §3 forbids rewriting.

There is exactly one PostgreSQL instance in this project (`192.168.68.108`, the Ubuntu host). It carries **three**
databases: `amsdp` (development/demo, the database of record), `amsdp_demo` (the demonstration dataset) and
**`amsdp_test`** — the dedicated test target, which already exists, is at Alembic head, and is proven by
`docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`.

What is missing is therefore **not a database**. It is (a) an authorisation to run the *P1* modules against that
target, and (b) one test module that does not exist yet — the API-level proof of the front-desk capability (D-1).
Until both exist, the DB-backed modules are **unexecuted** for this work package and are reported as unexecuted,
never as passing (`.clinerules` §7).

The consequence is concrete and it is what P1 of the scheduling work ran into: the new front-desk capability
(D-1) is proved against the **permission matrix** (which needs no database) but not **through the API** — no
`403` for a doctor, no `404` for a foreign branch, no `201` for the front desk's first session, no
`409` for a duplicate. Those are the assertions that separate IMPLEMENTED from VERIFIED.

### 1.1 What already exists and does not need building

`backend/conftest.py` (F-5/F-6, approval A-3) already implements the safety mechanisms the plan asked for, and
they are in this tree today:

* **operation classification, not file classification** — a collected module is *destructive* when it holds
  `purge_org` or carries the `destructive` marker, so a new module cannot forget to declare itself;
* **a session guard that refuses** — if the session needs a mode that `AMSDP_TEST_MODE` does not match, it
  raises `pytest.UsageError` and exits **4 before the first test runs**, naming the password-free target;
* **a run lock per target** so two suites cannot use the same database at once, with abandoned-lock reclaim;
* **`common/test_safety.py`** resolving the target from `AMSDP_DATABASE_URL` plus `AMSDP_TEST_TARGET` and
  `AMSDP_TEST_CONFIRM`;
* **`_tools/amsdp_test_db_env.ps1`** — the approved instrument: it refuses `amsdp`, `amsdp_demo`, `postgres`,
  `template0` and `template1` **by name before any credential is read**, requires the name to match
  `amsdp[A-Za-z0-9_]*_test`, reads `POSTGRES_PASSWORD` from the host's gitignored `.env` over SSH into a
  process environment variable (never printed, never a file, never an argument), mutates nothing unless
  `-Migrate` is passed, and `-Verify` asserts `current_database()` **from inside the server**.

So this strategy is not "write a harness", and it is no longer "create a database" either. It is: **use the target
and the instrument that already exist, re-confirm their guarantees, and ask for the one permission this work
package needs — a scoped run.**

---

## 2. The proposal

### 2.1 Target

The dedicated database **already exists** on the same instance:

| Name | Purpose | Written by tests? |
|---|---|---|
| `amsdp` | development / demo database of record | **never** |
| `amsdp_demo` | demo dataset used for demonstrations | **never** |
| **`amsdp_test`** | the dedicated test target — exists, at Alembic head, instrument-verified | yes — and **only** this one |

Same instance, same container, same migration chain — deliberately, because the point of a real database is
to test the **real** constraints (`uq_session_doctor_start`, `uq_session_schedule_slot`,
`uq_session_room_start`), the real locks (`SELECT … FOR UPDATE` in `assert_no_conflict`), the real Alembic
chain and the real transactional behaviour. An in-memory SQLite substitute would silently accept the very
overlaps these tests exist to refuse.

### 2.2 "Dedicated" is not "disposable"

The owner's decision says it plainly and this proposal repeats it as a rule:

* **`amsdp_test` is not assumed disposable.** It is a named environment with its own lifecycle. Nothing
  drops it, truncates it or recreates it as a side effect of running a suite.
* **Destructive is relative to the target.** A purge of a test organization is normal inside `amsdp_test`
  and forbidden inside `amsdp`. The classification does not change; the target does.
* **Evidence is retained.** A failing run leaves its rows behind for inspection until a human decides
  otherwise; only a reviewed reset removes them.
* **No suite we do not understand is run there.** "It's only the test database" is not a reason to point an
  unknown destructive module at it.

### 2.3 Credentials and least privilege — as it actually is

| Fact | State |
|---|---|
| Where the credential comes from | the Ubuntu host's **gitignored** `.env`, read by the instrument over SSH into a process environment variable |
| Is it ever exposed | no — not printed, not written to a file, not passed as an argument, not committed (`.clinerules` §3, §12) |
| Which role connects | the instance's service role, as `.env` defines it — the **same** credential the application uses |
| Is `amsdp` reachable with it | technically yes, which is exactly why the **name contract** guard exists: `amsdp`, `amsdp_demo`, `postgres` and `template*` are refused before the credential is read, and `-Verify` proves the database from inside the connection |

**Open recommendation (O-TD-1), not implemented and not part of this request:** a dedicated
`amsdp_test`-scoped login role would remove the last way a mistake could reach `amsdp` — defence in depth
behind the name contract. It needs its own approval (`CREATE ROLE`, a password, a `REVOKE`/`GRANT` review) and
must not be introduced as a side effect of a test run. Until it exists, the name contract and the in-connection
verification are the boundary, and they are the boundary the 2026-12-02 record relied on.

Credentials are supplied out of band, live in the gitignored `.env` (or an untracked `.env.test`), are
**never** echoed into a report, a log, a commit or a shell history argument, and are never quoted in this
document (`.clinerules` §3, §12).

---

## 3. What this phase actually needs authorised

Nothing below has been done. Each act needs its own approval, and approval of one is not approval of the next
(`.clinerules` §13.5).

**A-TD-1 — a scoped destructive-class run against `amsdp_test`.** The instrument sets the environment; no
database is created, migrated, seeded, reset or dropped.

```
cd E:\amsdp\backend
. ..\_tools\amsdp_test_db_env.ps1                      # env only: AMSDP_DATABASE_URL/TARGET/CONFIRM/MODE
python -m pytest -q --tb=line ^
    tests/test_facility_doctor.py tests/test_scheduling.py tests/test_security.py ^
    tests/test_doctor_scope_isolation.py tests/test_schedule_change_requests.py
```

These are the modules that would settle P1's open questions: the session write path, the API-level refusals,
DR-SCOPE-02 and DR-WORK-04. They are destructive-class because the shared helper purges the organizations it
creates — inside `amsdp_test`, which is what that database is for.

**A-TD-2 — authorise the new module that does not exist yet.** `tests/test_scheduling_front_desk.py`: the
front desk creates a session in its own branch (201), is refused `403` as a doctor, is refused `404` for a
foreign branch, and is refused `403` when it puts anything but an empty container into `POST /schedules`.
Writing the file is ordinary code work; **running** it is covered by A-TD-1's authorisation and by nothing else.

**A-TD-3 — nothing to migrate, and `-Migrate` is explicitly not requested.** `amsdp_test` was brought to the
chain head by a forward-only migration on 2026-12-02 and the current head is still `d1a4c7e92b38` (applied to
`amsdp` by §85 of the register). The first approved run begins with `-Verify`, not `-Migrate`; if the revision
read disagrees with the chain head the run stops and reports rather than migrates.

> **Run record — 2026-12-04 (A-TD-1, first approved run).** The rule above did its job, and the answer was
> not the expected one. `_tools/amsdp_test_db_env.ps1 -Verify` printed
> `connected database = amsdp_test; alembic revision = c9a2f4b8d1e7`, while `alembic heads` on this tree is
> `d1a4c7e92b38 (head)`. **`amsdp_test` is one revision behind the chain**, so `schedule_change_requests` does
> not exist in it and `amsdp_test_support.purge_org` — which names that table unconditionally — errors at
> setup. Result of the five named modules: `test_security.py` **25 passed**, `test_doctor_scope_isolation.py`
> **38 passed**, `test_schedule_change_requests.py` **22 passed** (both on disposable SQLite),
> `test_facility_doctor.py` **40 errors** and `scheduling/tests/test_scheduling.py` **54 errors**, all of them
> `psycopg2.errors.UndefinedTable: relation "schedule_change_requests" does not exist`. No migration was run, no
> row was removed (`purge_org` runs inside `db_session`, which rolls back on exception). The gap is carried as
> **A-TD-5** in `implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md`:
> approval to apply `d1a4c7e92b38` to **`amsdp_test` only**.

> **Run record — 2026-12-05 (A-TD-5 as approved by the Product Owner: the migration of `amsdp_test`).**
> **Note on the identifier first.** This document used the label *A-TD-5* earlier for a different
> proposal — "the second witness", i.e. CI as the independent artefact. The Product Owner's
> 2026-12-04 decision re-used the same label for the **migration approval**. The owner's use governs in
> everything written from 2026-12-05; the earlier proposal is referred to as **A-TD-5(CI)** from here and
> **no act was performed under it**. The collision is recorded rather than renumbered silently, because
> the register and the P2 report already cite the owner's meaning.
>
> **Pre-conditions, all checked before the migration and all satisfied:**
>
> | Condition | Reading |
> |---|---|
> | `current_database()` is exactly `amsdp_test` | `connected database = amsdp_test`, asserted *inside* the connection by `-Verify` |
> | current revision is exactly `c9a2f4b8d1e7` | `alembic revision = c9a2f4b8d1e7` |
> | the chain is exactly `c9a2f4b8d1e7` → `d1a4c7e92b38` | `down_revision` in the migration file; `alembic heads` = a single head `d1a4c7e92b38`; the file's git blob is `50a4b3d0…` in **both** repositories (the on-disk SHA-256 difference is CRLF only) |
> | a recoverable backup exists and is verified | `pg_dump -Fc` in the container → 262,040 bytes; `pg_restore --list` reads back **281** entries; SHA-256 `5e8aba36…` identical container-side and host-side; stored at `/home/shomonrobie/amsdp_backups/` (outside the repo) |
> | stop if any check fails | none failed |
>
> **The act:** `_tools/amsdp_test_db_env.ps1 -Migrate -Verify` printed
> `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests`, then
> `connected database = amsdp_test; alembic revision = d1a4c7e92b38`.
>
> **Nothing was rewritten.** The nine business tables counted identically before and after —
> `70|72|109|219|190|103|11|0|1486` (organizations, branches, doctors, staff_users, patients,
> appointments, schedules, schedule_sessions, audit_events). `schedule_change_requests` now exists with
> its five indexes (including the partial unique `uq_request_pending_duplicate … WHERE status =
> 'pending'`), its two check constraints and its five foreign keys, read back with `\d`. **No reset and no
> reseed**: A-TD-4's retention rule was honoured, not overridden.
>
> **`amsdp` was not touched.** It was read only, and it was already at `d1a4c7e92b38` — which means the
> deployment assessed in `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`
> contains **no migration step at all**.
>
> **What the migration unblocked:** `tests/test_facility_doctor.py` **40 passed** (was 40 errors) and
> `scheduling/tests/test_scheduling.py` **54 passed** (was 54 errors); `scheduling/tests/test_schedule_blocks.py`
> **35 passed**, `tests/test_e2e.py` **21 passed**, `scheduling/tests/test_schedule_audit.py` +
> `tests/test_announcement_delivery_set_null.py` **18 passed**, and the PostgreSQL duplicate-index and
> concurrency modules (`appointment/tests/test_capacity_integrity.py`,
> `appointment/tests/test_appointment_reliability.py`, `tests/test_overbooking_api.py`) **71 passed**.
> Two corrections were needed and are reported, not hidden: one test encoded the pre-**D-1** role answer, and
> four modules anchored on `effective_from="2026-01-01"`, which **D-6** now refuses.
>
> **Residual, stated rather than implied.** The backup is verified *readable and complete*, not
> *restored* — a restore test needs a scratch database, which needs its own approval (`.clinerules` §13.5).
> The scheduling paths still have **no** PostgreSQL concurrency test (`O-P2-3` stands), even though the
> appointment-side concurrency modules above pass.

**A-TD-4 — retention.** Already settled by the 2026-12-02 record (§11.3 there): `amsdp_test` is a
**persistent shared test target, not a per-run disposable database**, and residue from an interrupted run is
disclosed rather than cleaned up silently. No truncate, reset or drop is requested here. If the target drifts,
that is a separate act with its own approval.

**A-TD-5 — the second witness.** A local green run is TESTED, not VERIFIED (`.clinerules` §7). CI on
`hackathon-mvp` runs the same modules against its own PostgreSQL service and is the independent artefact; the
2026-12-02 record already uses CI that way. What this document asks for is the first witness, not both.

---

## 4. What this unlocks, module by module

The first run to schedule once **A-TD-1** and **A-TD-2** are approved — and the run that would turn P1's backend
claims from code readings into TESTED results:

| Module | What it would prove for the current work |
|---|---|
| `tests/test_role_coverage.py` | already runs (no database) — the matrix half of D-1 |
| `tests/test_facility_doctor.py`, `tests/test_scheduling.py` | session create/edit, chamber resolution, 409 conflicts, the audit event |
| `tests/test_security.py` | the API-level refusals: doctor `403`, foreign branch `404`, cross-tenant `404` |
| `tests/test_doctor_scope_isolation.py` | DR-SCOPE-02 regressions |
| `tests/test_schedule_change_requests.py` | DR-WORK-04 leave/schedule-change behaviour |
| a new `tests/test_scheduling_front_desk.py` | **D-1 through the API**: the front desk creates its own branch's session; cannot edit, retire or reach another branch; a non-empty schedule container is `403` |

That last module does not exist yet. It is P1's missing half, and it should be written with P2, when the
preview route gives it more to assert.

---

## 5. What this does not do

* It does not make `amsdp` testable, and it does not license any run against `amsdp` or `amsdp_demo`.
* It does not prove the demo stack: a green run on `amsdp_test` says nothing about the running Ubuntu
  deployment, which needs its own read-only verification.
* It does not replace the frontend suite, the build, or the read-only browser check — those already run and
  keep running.
* It does not authorise a migration on any other database. The Alembic chain is applied to `amsdp_test` only,
  and its `alembic_version` is read before and after.
* It does not change `.clinerules` §13.5. The rule "never assume `amsdp` is disposable" is the reason the
  third database is being requested, not something the request relaxes.

---

## 6. Read-only readings that would accompany the first approved run

`_tools/amsdp_test_db_env.ps1 -Verify` first — it prints `connected database = …` and the Alembic revision read
**from inside the connection**, which is the target proof the 2026-12-02 record relies on. Then, read-only:

```sql
-- on the Ubuntu host, against amsdp_test only
SELECT current_database(), inet_server_port();
SELECT version_num FROM alembic_version;
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';
SELECT count(*) FROM audit_events;   -- before / after a run, to show the delta
```

`docker compose ps` and `docker compose port db 5432` identify the container and the published port. Host
port `5433` is meaningful **on Ubuntu**; `127.0.0.1:5433` on Windows says nothing about it
(`.clinerules` §13.2).

---

## 7. Risks and how they are held

| # | Risk | Mitigation |
|---|---|---|
| R-1 | Someone points a destructive run at `amsdp` "for a moment" | the guard refuses on a mode/target mismatch; the test role has no rights on `amsdp`; this document names `amsdp` as never-testable |
| R-2 | `amsdp_test` drifts from the migration chain | `alembic_version` read before and after every schema-class run; drift is reported, never silently repaired |
| R-3 | Two suites collide | the per-target run lock already exists and refuses |
| R-4 | Credential leakage | out-of-band supply, gitignored `.env`, never in an argument, a log, a report or a commit |
| R-5 | The test database fills the host's disk | the host is shared with the demo stack; counts are read before a large run, and A-TD-5 decides retention |
| R-6 | A green run is read as "the product is verified" | §5 states what it does not prove, and the evidence grades stay separate — ACCEPTED is the owner's alone |

---

## 8. What will not be done without approval

* create, migrate, seed, reset or drop **any** database or role;
* run any DB-backed suite against `amsdp`, `amsdp_demo` or an unidentified target;
* quote a credential anywhere, including in a future revision of this document;
* treat one approval as covering the next act.

---

## 9. Governance and Skill Compliance (`.clinerules` §6)

| Requirement | Applied |
|---|---|
| §3 non-negotiables | no secret written or quoted; no database operation performed; audit trail untouched |
| §5 skills | none installed; no skill claimed |
| §7 evidence | this document is a **proposal** — nothing in it is IMPLEMENTED, TESTED or VERIFIED |
| §11 output location | written to `docs/testing/`, the existing folder for verification records and plans; no collision (checked); no document moved, renamed or deleted |
| §12 reading | `.clinerules` §13, `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`, `_tools/amsdp_test_db_env.ps1` (its guard rules), `backend/conftest.py`, `backend/pytest.ini` and `backend/common/test_safety.py` were read in this session. The local test-database record was **not** read before V1.0 was written, and that omission is what the correction record admits. The Ubuntu reuse/reset/test-safety plan is cited through the docstrings and comments of those files; it was **not** re-read in full this session, which is stated rather than implied. |
| §13.5 | the strategy exists to make §13.5 satisfiable, and it relaxes nothing in it |

**Requested decision:** approve or refuse **A-TD-1** and **A-TD-2** — the two acts this phase actually needs —
and note that **A-TD-3** (no migration) and **A-TD-4** (retention already settled) require no new approval.
Until A-TD-1 is granted, every DB-backed module stays unexecuted and is reported as unexecuted.


