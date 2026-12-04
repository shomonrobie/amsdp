# AMSDP — Dedicated PostgreSQL test database: strategy and approval request

> **Task ID:** `AMSDP-TEST-DB-STRATEGY-2026-12-04`
> **Date:** 2026-12-04 · **Status:** **PROPOSAL — nothing executed** · **Written under:** `.clinerules` §11 (`docs/testing/`) and §6
> **Answers:** Product Owner decision document of 2026-12-04, **§10 "PostgreSQL test infrastructure — important prerequisite"**
> **Related:** `.clinerules` §13.5 (database safety), `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`
> (approval A-3, gates F-1…F-7), `backend/conftest.py` and `backend/pytest.ini` (the session guard that already exists)

---

## 1. The gap, stated from evidence

The backend suite is a *destructive* suite. Its modules create organizations, staff users, patients,
appointments and queue entries and then **purge** them (`purge_org`, classified C-2 in
`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` §5.1). Pointed at `amsdp` it
would delete development data and append test rows to an audit trail that `.clinerules` §3 forbids rewriting.

There is therefore exactly one PostgreSQL instance in this project (`192.168.68.108`, the Ubuntu host) and
exactly one development/demo database on it (`amsdp`). **No dedicated test database exists**, so every
DB-backed module in `backend/tests/` and the service test folders is currently **unexecuted** — and is
reported as unexecuted, never as passing (`.clinerules` §7).

The consequence is concrete and it is what P1 of the scheduling work ran into: the new front-desk capability
(D-1) is proved against the **permission matrix** (which needs no database) but not **through the API** — no
`403` for a doctor, no `404` for a foreign branch, no `201` for the front desk's first session, no
`409` for a duplicate. Those are the assertions that separate IMPLEMENTED from VERIFIED.

### 1.1 What already exists and does not need building

`backend/conftest.py` (F-5/F-6, approval A-3) already implements the two safety mechanisms the plan asked
for, and they are in this tree today:

* **operation classification, not file classification** — a collected module is *destructive* when it holds
  `purge_org` or carries the `destructive` marker, so a new module cannot forget to declare itself;
* **a session guard that refuses** — if the session needs a mode that `AMSDP_TEST_MODE` does not match, it
  raises `pytest.UsageError` and exits **4 before the first test runs**, naming the password-free target;
* **a run lock per target** so two suites cannot use the same database at once, with abandoned-lock reclaim;
* **`common/test_safety.py`** resolving the target from `AMSDP_DATABASE_URL` plus `AMSDP_TEST_TARGET` and
  `AMSDP_TEST_CONFIRM`.

So this strategy is not "write a harness". It is: **give the existing guard a target that is allowed to be
written to**, and request permission for the four acts that creating it requires.

---

## 2. The proposal

### 2.1 Target

A **third** database on the same PostgreSQL instance:

| Name | Purpose | Written by tests? |
|---|---|---|
| `amsdp` | development / demo database of record | **never** |
| `amsdp_demo` | demo dataset used for demonstrations | **never** |
| **`amsdp_test`** (proposed) | the dedicated test target | yes — and only this one |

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

### 2.3 Least privilege

Two roles, not one:

| Role | Holds | Used by |
|---|---|---|
| `amsdp` (existing application role) | full rights on `amsdp` | the running services — **never** used by tests |
| **`amsdp_test`** (proposed) | owner of `amsdp_test` only; **no** rights on `amsdp` or `amsdp_demo` | the test suite |

The test role must be able to run migrations on `amsdp_test` (Alembic creates and alters), so it is the
owner of that one database. That is the least privilege that still permits the schema-class tests. It must
not be a superuser and must not be the application's owner role — the existing rule.

Credentials are supplied out of band, live in the gitignored `.env` (or an untracked `.env.test`), are
**never** echoed into a report, a log, a commit or a shell history argument, and are never quoted in this
document (`.clinerules` §3, §12).

---

## 3. The acts being requested (each one separately)

Nothing below has been done. Each act needs its own approval, and approval of one is not approval of the
next (`.clinerules` §13.5).

**A-TD-1 — create the database.** On the Ubuntu host, through the container's own client:

```
docker compose exec db psql -U amsdp -d amsdp -c "CREATE DATABASE amsdp_test;"
```

**A-TD-2 — create the role and grant it only what it needs.**

```
CREATE ROLE amsdp_test LOGIN;                 -- password set interactively, never in an argument
ALTER DATABASE amsdp_test OWNER TO amsdp_test;
```

**A-TD-3 — put the schema on it, once, from the repository's own chain.**

```
AMSDP_DATABASE_URL=<amsdp_test DSN> python -m alembic upgrade head
```

Read before and after: `select version_num from alembic_version;` — the same single-head discipline the
production path uses, so a mismatch is visible rather than inferred.

**A-TD-4 — run the DB-backed suites against it**, with the existing guard satisfied explicitly:

```
AMSDP_DATABASE_URL=<amsdp_test DSN>
AMSDP_TEST_TARGET=amsdp_test
AMSDP_TEST_CONFIRM=amsdp_test
AMSDP_TEST_MODE=destructive            (or seed / migrate, per selection)
python -m pytest tests/<module> -q
```

**A-TD-5 — the reset policy (a decision, not a task).** Choose one: *(a)* retain rows between runs and rely
on each module's own purging; *(b)* reset from a reviewed dump between runs; *(c)* drop and recreate on
demand. The recommendation is **(a) first**, because it preserves evidence, with (c) available only as an
explicit, approved act when the database has drifted.

---

## 4. What this unlocks, module by module

The first run to schedule once A-TD-1…A-TD-4 are approved — and the run that would turn P1's backend claims
from code readings into TESTED results:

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
| §12 reading | `.clinerules` §13, `backend/conftest.py`, `backend/pytest.ini` and `backend/common/test_safety.py` were read in this session (the last names `AMSDP_TEST_MODE`/`AMSDP_TEST_TARGET`/`AMSDP_TEST_CONFIRM` and refuses `amsdp_demo` as a purge/reset target). The Ubuntu reuse/reset/test-safety plan is cited here through the docstrings and comments of those two files; it was **not** re-read in full this session, which is stated rather than implied. |
| §13.5 | the strategy exists to make §13.5 satisfiable, and it relaxes nothing in it |

**Requested decision:** approve or refuse **A-TD-1…A-TD-4** individually, and choose **A-TD-5**'s retention
policy. Until then every DB-backed module stays unexecuted and is reported as unexecuted.


