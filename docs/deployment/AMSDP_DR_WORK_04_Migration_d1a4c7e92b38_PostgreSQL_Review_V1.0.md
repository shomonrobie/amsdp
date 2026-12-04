# AMSDP — DR-WORK-04 Migration `d1a4c7e92b38` PostgreSQL Review

| Field | Value |
|---|---|
| **Document ID** | `AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0` |
| **Version** | 1.0 |
| **Date** | 4 December 2026 |
| **Author** | Cline (AI agent) on the Windows development workstation `E:\amsdp` |
| **Subject** | `backend/alembic/versions/d1a4c7e92b38_add_schedule_change_requests.py` |
| **Revision under review** | `d1a4c7e92b38` (`down_revision = 'c9a2f4b8d1e7'`) |
| **Database exercised** | `amsdp_test` on the Ubuntu host `192.168.68.108`, container `amsdp-db-1` |
| **Status** | **REVIEW COMPLETE — applied to `amsdp_test` only, exercised, and reverted to `c9a2f4b8d1e7`. NOT applied to `amsdp` or `amsdp_demo`. Nothing ACCEPTED.** |
| **Verdict** | **Safe to apply to `amsdp`** under the gated procedure in §6, with two disclosed database-level gaps (**O-M1**, **O-M2**) that are not blockers and each need an owner decision |

---

## 1. Purpose, authority and boundary

### 1.1 What this review answers

The DR-WORK-04 implementation report and register **§83** closed with a specific, honest
limitation: migration `d1a4c7e92b38` was **written, reviewed and never run against any database**, so
three properties the design rests on were unexercised —

* that the **partial unique index** really refuses a duplicate *pending* request while allowing
  decided history to repeat,
* that `SELECT … FOR UPDATE` really **serialises two reviewers** on the same pending request,
* that the **downgrade refusal** really fires while rows exist.

This document closes that limitation with PostgreSQL evidence, and reports what the exercise found.

### 1.2 Authority

The Product Owner authorised the exercise on 4 December 2026 against **`amsdp_test` only**, under one
constraint stated in the approval: *leave `amsdp_test` exactly as it is now — revision
`c9a2f4b8d1e7`, `schedule_change_requests` dropped, zero residue.* That constraint is met and proved
in §7. The approval did **not** extend to `amsdp` or `amsdp_demo`, and neither database was written
to (`.clinerules` §13.5). The Ubuntu **runtime** was not touched: no container was rebuilt, no service
restarted, no code deployed.

### 1.3 What is explicitly out of scope

* Applying `d1a4c7e92b38` to the development database of record `amsdp` — that remains a separate,
  unreviewed act with its own approval (§6 states the procedure).
* Any change to `docker-compose.yml`, ports, credentials or roles.
* Deciding open items **O-1 … O-5** of the implementation report, or the two new gaps **O-M1 / O-M2**.
  This review *raises* them; it does not settle them.
* API-level verification on PostgreSQL. No route was called here; the routes are covered by the
  SQLite harness (§83). This review tests the **schema and the lock primitive**, nothing above them.

### 1.4 The migration file was not modified

`d1a4c7e92b38_add_schedule_change_requests.py` shipped in `67b6aeb` and is unchanged by this review.
Its docstring paragraph *"This revision has not been run against any database"* was true when it was
written and is **now superseded by this document** — it is left in place rather than rewritten, because
the file is a published artefact and `.clinerules` §11 forbids rewriting history to look tidier. Read
that paragraph as: *not applied to `amsdp` or `amsdp_demo`*; it has been exercised against
`amsdp_test` (§4) and reverted.

---

## 2. What was reviewed

| Item | Detail |
|---|---|
| Migration | `backend/alembic/versions/d1a4c7e92b38_add_schedule_change_requests.py`, 172 lines |
| Model | `backend/common/models.py` → `ScheduleChangeRequest` |
| Rules | `backend/common/schedule_requests.py` (the four statuses and eleven refusal codes the database does **not** enforce) |
| Routes | `backend/scheduling/requests.py` (`SELECT … FOR UPDATE` in `approve`/`reject`) |
| Properties under test | idempotency, constraint behaviour, index behaviour, lock behaviour, downgrade guard, cross-tenant coherence, restore-to-baseline |

The migration adds **one table and nothing else**: no column on `schedules`, `schedule_sessions`,
`schedule_blocks` or `appointments`, no backfill, no rewrite. `schedule_blocks` is untouched, which is
why the availability read and the booking guard cannot drift from an approval.


---

## 3. Environment, method and the traps in it

### 3.1 Target, and the two access paths

| Fact | Value |
|---|---|
| Ubuntu host | `192.168.68.108`, account owning `/home/shomonrobie/amsdp` (SSH `BatchMode=yes`, confirmed working, `.clinerules` §13.1) |
| Container | `amsdp-db-1`, publishing `0.0.0.0:5433->5432/tcp` |
| Database exercised | `amsdp_test` (the dedicated test database, `.clinerules` §13.5) |
| DSN used by Alembic | `postgresql+psycopg2://amsdp:***@192.168.68.108:5433/amsdp_test` (password redacted; read from the host `.env` by `_tools/amsdp_test_db_env.ps1`, never printed) |
| Safety flags from that helper | `AMSDP_TEST_MODE=destructive`, target and confirmation set, `AMSDP_ENV=development TZ=UTC PYTHONPATH=backend` |
| Revision before the review | `c9a2f4b8d1e7` on `amsdp_test` **and** on `amsdp` |
| Baseline counts, `amsdp_test` | `staff_users=209`, `schedules=11`, `schedule_blocks=0`, `appointments=103` |
| Control counts, `amsdp` (read only) | `staff_users=1748`, `schedules=17`, `schedule_blocks=0`, `appointments=2384` |

Both paths were used deliberately. **Alembic** runs from Windows over TCP `192.168.68.108:5433` —
the path `_tools/amsdp_test_db_env.ps1` prepares and the one a real deployment would use.
**`psql`** runs *inside* the container (`docker exec amsdp-db-1 psql -U amsdp -d amsdp_test`), which
needs neither the published port nor a password in an argument (`.clinerules` §13.3). Window-local
`127.0.0.1:5433` was never used: on this workstation it is the Windows machine, not the Ubuntu host
(`.clinerules` §13.2).

### 3.2 The zero-write probe pattern

Every probe is a `.sql` file in `var/drwork04/` (gitignored, never committed), transported
`scp → /tmp → docker cp → psql -f`, and built so that it **cannot leave a row behind**:

* **Shape and constraint probes** run inside **one transaction** with `\set ON_ERROR_ROLLBACK on`, so
  an expected failure becomes a savepoint rollback instead of aborting the transaction, and end with a
  terminal `ROLLBACK` followed by a `count(*)` assertion that must read **0**.
* **Lock, race and downgrade-refusal probes** need *committed* rows, so each is followed by an
  explicit cleanup and its own `count(*) = 0` assertion (§4, E8 and E16).

### 3.3 Three defects in the review harness itself, disclosed

Honesty about the instrument matters as much as the reading:

1. **CRLF.** Scripts written on Windows and executed with `bash /tmp/x.sh` failed with
   `bash: syntax error near unexpected token '$'do\r''`. Fixed with `sed -i 's/\r$//'` on the host
   before each run.
2. **`docker cp` interpolation.** `for f in …; do docker cp "$f" amsdp-db-1:/tmp/` failed under
   Windows OpenSSH; replaced by explicit per-file `docker cp` calls inside the host script.
3. **A probe that lied.** The first attempt at the "constraint residue" check used
   `coalesce(to_regclass('public.schedule_change_requests'), 0)`, which is invalid — `0` is not an
   `oid` — and the query errored instead of answering; it was replaced by a scalar subquery.
   Separately, `probe_race_b.sql` ends with an unconditional `SELECT 'session B inserted'`, which
   **prints even after the INSERT has failed**; the authoritative line in that probe is the `ERROR`,
   and §4 E15 says so rather than quoting the misleading trailer.

---

## 4. Evidence

All commands ran on 4 December 2026 against `amsdp_test`. Output is quoted verbatim, trimmed only
where marked `…`.

### E1–E3 — upgrade, idempotency, revision

```
=== E1: upgrade head (fresh, from c9a2f4b8d1e7) ===
INFO  [alembic.runtime.migration] Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests
=== E2: upgrade head again (idempotency; expect no Running upgrade) ===
=== E3: current ===
d1a4c7e92b38 (head)
```

**E2 is the idempotency proof**: the second `alembic upgrade head` produced **no migration line at
all**. Both guards were exercised, not just Alembic's bookkeeping: `has_table` skipped the
`create_table`, and `CREATE INDEX IF NOT EXISTS` skipped every index. E4 confirms the result — the
second run left exactly **six** indexes, not twelve.

### E4 — the table as PostgreSQL actually built it

```
                              Table "public.schedule_change_requests"
      Column      |           Type           | Nullable |           Default
------------------+--------------------------+----------+------------------------------
 id               | character varying        | not null |
 organization_id  | character varying        | not null |
 branch_id        | character varying        | not null |
 schedule_id      | character varying        | not null |
 doctor_id        | character varying        | not null |
 request_type     | character varying(30)    | not null |
 start_date       | date                     | not null |
 end_date         | date                     | not null |
 start_time       | character varying(5)     |          |
 end_time         | character varying(5)     |          |
 reason           | character varying(200)   | not null |
 status           | character varying(20)    | not null | 'pending'::character varying
 requested_by     | character varying        | not null |
 requested_at     | timestamp with time zone |          | now()
 decided_by       | character varying        |          |
 decided_at       | timestamp with time zone |          |
 decision_reason  | character varying(200)   |          |
 applied_block_id | character varying        |          |
 impact_snapshot  | json                     |          |
 created_at       | timestamp with time zone |          | now()
 updated_at       | timestamp with time zone |          | now()
Indexes:
    "schedule_change_requests_pkey" PRIMARY KEY, btree (id)
    "idx_request_branch_status" btree (branch_id, status)
    "idx_request_doctor_start" btree (doctor_id, start_date)
    "idx_request_org" btree (organization_id)
    "idx_request_schedule_status" btree (schedule_id, status)
    "uq_request_pending_duplicate" UNIQUE, btree (schedule_id, request_type, start_date, end_date,
        COALESCE(start_time, ''::character varying), COALESCE(end_time, ''::character varying))
        WHERE status::text = 'pending'::text
Check constraints:
    "ck_request_dates_ordered" CHECK (end_date >= start_date)
    "ck_request_window_pair" CHECK ((start_time IS NULL) = (end_time IS NULL))
Foreign-key constraints:
    "schedule_change_requests_applied_block_id_fkey" FOREIGN KEY (applied_block_id) REFERENCES schedule_blocks(id)
    "schedule_change_requests_branch_id_fkey" FOREIGN KEY (branch_id) REFERENCES branches(id)
    "schedule_change_requests_doctor_id_fkey" FOREIGN KEY (doctor_id) REFERENCES doctors(id)
    "schedule_change_requests_organization_id_fkey" FOREIGN KEY (organization_id) REFERENCES organizations(id)
    "schedule_change_requests_schedule_id_fkey" FOREIGN KEY (schedule_id) REFERENCES schedules(id)
```

Three things to read out of that block, none cosmetic:

* the duplicate index really is **partial** (`WHERE status::text = 'pending'::text`) and really
  **coalesces** both time columns — the property the whole duplicate rule depends on;
* `schedule_blocks` appears only as a foreign-key target: it is **not** altered, so approval-time
  enforcement stays in the one place the availability read and the booking guard already consult;
* there is **no CHECK constraint on `status`** and **no composite tenant key** — probes 14 and 15
  below show both absences are real (findings **O-M1**, **O-M2**).

### E5 — sixteen constraint and index probes, all inside one rolled-back transaction

Run as `psql -f probe_constraints.sql` with `\set ON_ERROR_ROLLBACK on`. Probes 1–13 assert what the
schema promises; probes 14–15 are the two documented **findings**, and 16 plus the post-rollback check
prove the whole suite wrote nothing.

```
=== PROBE 1: a well-formed pending request is accepted ===
INSERT 0 1
=== PROBE 2: an identical second pending request is REFUSED (23505 uq_request_pending_duplicate; NULL times coalesced) ===
psql:/tmp/pcv.sql:23: ERROR:  23505: duplicate key value violates unique constraint "uq_request_pending_duplicate"
=== PROBE 3: the SAME period as a DECIDED row is allowed (partial index) ===
INSERT 0 1
=== PROBE 4: a pending request with a DIFFERENT window is allowed ===
INSERT 0 1
=== PROBE 5: the SAME window is REFUSED (the window participates in the duplicate key) ===
psql:/tmp/pcv.sql:48: ERROR:  23505: duplicate key value violates unique constraint "uq_request_pending_duplicate"
=== PROBE 6: half a window, start only, is REFUSED (23514 ck_request_window_pair) ===
psql:/tmp/pcv.sql:56: ERROR:  23514: new row for relation "schedule_change_requests" violates check constraint "ck_request_window_pair"
=== PROBE 7: half a window, end only, is REFUSED (23514 ck_request_window_pair) ===
psql:/tmp/pcv.sql:64: ERROR:  23514: new row for relation "schedule_change_requests" violates check constraint "ck_request_window_pair"
=== PROBE 8: an inverted range is REFUSED (23514 ck_request_dates_ordered) ===
ERROR:  23514: new row for relation "schedule_change_requests" violates check constraint "ck_request_dates_ordered"
=== PROBE 9: a single-day range is ACCEPTED (start_date = end_date) ===
INSERT 0 1
=== PROBE 10: a NULL reason is REFUSED (23502 not-null) ===
psql:/tmp/pcv.sql:88: ERROR:  23502: null value in column "reason" of relation "schedule_change_requests" violates not-null constraint
=== PROBE 11: status defaults to pending when omitted ===
INSERT 0 1
          probe_11
----------------------------
 defaulted status = pending
=== PROBE 12: an unknown doctor is REFUSED (23503 FK) ===
psql:/tmp/pcv.sql:105: ERROR:  23503: insert or update on table "schedule_change_requests" violates foreign key constraint "schedule_change_requests_doctor_id_fkey"
=== PROBE 13: an unknown applied_block_id is REFUSED (23503 FK) ===
psql:/tmp/pcv.sql:113: ERROR:  23503: insert or update on table "schedule_change_requests" violates foreign key constraint "schedule_change_requests_applied_block_id_fkey"
=== PROBE 14 (documented finding): an unknown status is ACCEPTED by the database ===
INSERT 0 1
         probe_14
--------------------------
  accepted status = banana
=== PROBE 15 (documented finding): a branch of ANOTHER organization is ACCEPTED by the database ===
INSERT 0 1
                    probe_15
-----------------------------------------------
  accepted org/branch = demo-org-001 / m6-branch
=== PROBE 16: the row count inside this transaction ===
  rows in probe transaction = 7
ROLLBACK
=== AFTER ROLLBACK: rows left behind (must be 0) ===
  rows after rollback = 0
```

(The first, terse run of the same suite wrote nothing either; that run's post-rollback count was also
`0`. The `1` seen in the *verbose* re-run's post-rollback line is E9's deliberately **committed**
downgrade-refusal row, which existed only for the reason §4 E9 gives.)

**What the numbers mean.** Seven of thirteen promises are refusals (2 × `23505`, 3 × `23514`,
1 × `23502`, 2 × `23503`), and each names the constraint that produced it — so the guarantee is in the
database, not only in `common/schedule_requests.py`. Two of those refusals are the ones the SQLite
harness **cannot** prove, and that is exactly why this review exists:

* **Probe 2** — two whole-day duplicates are compared equal even though PostgreSQL treats `NULL` as
  distinct in a unique index, because the index coalesces both time columns. On SQLite the same
  statement would have to be serialised by a writer lock, so a green SQLite test is silent on this.
* **Probe 3** — a *decided* request for the identical period is accepted. History may repeat; only the
  pending slot is exclusive.

### E6–E8 — `SELECT … FOR UPDATE` under real contention

Two **committed** rows are created (E6), session A holds the row lock on `scr_lock_1` and sleeps six
seconds, and session B — the "second reviewer" — probes the same row while A holds it (E7):

```
=== E6: LOCK CONTENTION — setup ===
INSERT 0 2
 committed probe rows = 2
=== E7: session A takes the row lock for 6s; session B probes it ===
BEGIN
=== B1: a second reviewer locking the SAME pending request is refused at once (NOWAIT, 55P03) ===
psql:/tmp/probe_lock_b.sql:7: ERROR:  could not obtain lock on row in relation "schedule_change_requests"
=== B2: without NOWAIT the second reviewer waits and is cancelled by lock_timeout (55P03) ===
SET
=== B3: a DIFFERENT request is NOT blocked (the lock is row-scoped, not table-scoped) ===
psql:/tmp/probe_lock_b_verbose.sql:11: ERROR:  55P03: canceling statement due to lock timeout
             b3
----------------------------
 locked row two = scr_lock_2
=== E8: LOCK PROBE CLEANUP ===
DELETE 2
 rows left after cleanup = 0
--- session A ---
 session A pid = 164840
     id
------------
 scr_lock_1
 pg_sleep
----------
COMMIT
```

The verbose re-run (E14 below) supplied the SQLSTATE that the terse run only described:

```
=== B1: a second reviewer locking the SAME pending request is refused at once (NOWAIT, 55P03) ===
psql:/tmp/probe_lock_b_verbose.sql:7: ERROR:  55P03: could not obtain lock on row in relation "schedule_change_requests"
=== B2: without NOWAIT the second reviewer waits and is cancelled by lock_timeout (55P03) ===
psql:/tmp/probe_lock_b_verbose.sql:11: ERROR:  55P03: canceling statement due to lock timeout
```

**What this establishes.** The `approve`/`reject` impact gate recomputes the affected-appointment count
inside `SELECT … FOR UPDATE`; on PostgreSQL two reviewers therefore **cannot** both act on one pending
request: the second either fails immediately (`NOWAIT`) or is cancelled by `lock_timeout` (`55P03`), and
neither can see a stale count. B3 is the control that keeps the lock honest — a *different* request is
lockable at the same moment, so the contention is row-scoped rather than a table-level bottleneck.

### E9–E11 — the downgrade refuses while a request exists

One **committed** row (`scr_dg_1`) is inserted, and `alembic downgrade -1` is attempted from Windows:

```
=== E9: one COMMITTED row, so the downgrade has something to refuse ===
INSERT 0 1
     before_downgrade
---------------------------
 rows before downgrade = 1
=== E10: downgrade -1 WHILE a committed row exists (must refuse) ===
INFO  [alembic.runtime.migration] Running downgrade d1a4c7e92b38 -> c9a2f4b8d1e7, add_schedule_change_requests
    raise RuntimeError(
RuntimeError: refusing to downgrade DR-WORK-04: schedule_change_requests
holds 1 row(s) of filed and decided requests. Dropping the table would
delete the record of who asked, who decided and why. Resolve those rows
deliberately (a reviewed decision), then downgrade.
=== E11: current after refusal ===
d1a4c7e92b38 (head)
```

The refusal is **transactionally clean**: Alembic logged that it *began* the downgrade, the guard
raised inside it, and `alembic current` still reads `d1a4c7e92b38 (head)`. The table and its rows were
not touched — verified by `rows_still_there = 1` and then `DELETE 1` → `rows_after_delete = 0`.

### E12–E13 — the downgrade succeeds on an empty table

```
=== E12: downgrade -1 on an EMPTY table (must succeed) ===
INFO  [alembic.runtime.migration] Running downgrade d1a4c7e92b38 -> c9a2f4b8d1e7, add_schedule_change_requests
=== E13: current after downgrade ===
c9a2f4b8d1e7
```

E13 is read **sequentially** after E12. A concurrent read taken while the same commands were still
running reported the pre-downgrade state (`d1a4c7e92b38`, table present); that reading was out of
order, not a failed downgrade, and it is disclosed here because a reader of raw logs would otherwise
find a contradiction. §7 is the ordered final proof.

### E14–E17 — second pass: the duplicate race, and the final revert

A second upgrade was run to exercise the one thing worse than a duplicate: two duplicates racing.

```
=== E14: LOCK CONTENTION, verbose (SQLSTATE) ===
 committed probe rows = 2
ERROR:  55P03: could not obtain lock on row in relation "schedule_change_requests"
ERROR:  55P03: canceling statement due to lock timeout
 locked row two = scr_lock_2
 rows left after cleanup = 0
=== E15: DUPLICATE RACE — two sessions insert the same pending key at the same time ===
--- session A ---
INSERT 0 1
COMMIT
--- session B ---
psql:/tmp/probe_race_b.sql:9: ERROR:  duplicate key value violates unique constraint "uq_request_pending_duplicate"
DETAIL:  Key (schedule_id, request_type, start_date, end_date, COALESCE(start_time, ''::character varying), COALESCE(end_time, ''::character varying))=(sched-demo-dr-001, planned_leave, 2028-01-10, 2028-01-12, , ) already exists.
ROLLBACK
--- rows for the contested key ---
     id     | status
------------+---------
 scr_race_a | pending
=== E16: RACE CLEANUP ===
DELETE 1
 rows_left = 0
```

Both sessions slept 0.3 s and then inserted the **same** key. Session A committed; session B blocked on
the unique index and failed with `23505` the moment A committed. **One row survives, and it is a
`pending` row** — the request nobody can lose is the one the doctor filed.

Session B's output also printed `session B inserted` after its `ROLLBACK`. That line is the
unconditional trailer of the probe (§3.3, defect 3) and is **not** evidence of an insert: the probe has
no `ON_ERROR_ROLLBACK`, so the aborted transaction was rolled back and the trailing `SELECT` still ran.
The evidence is the `ERROR`, the `DETAIL`, and the single surviving row.

```
=== E17: final downgrade -1 (empty table) ===
INFO  [alembic.runtime.migration] Running downgrade d1a4c7e92b38 -> c9a2f4b8d1e7, add_schedule_change_requests
=== E18: current ===
c9a2f4b8d1e7
```

---

## 5. Findings

### 5.1 The two database-level gaps (new, and each needs a decision)

Neither is a defect introduced by DR-WORK-04 in the sense of broken behaviour: both are cases where the
**database is looser than the service**. They are recorded because "the API cannot do it" and "the
database forbids it" are different guarantees, and this project does not treat the first as the second
(`.clinerules` §3).

| ID | Finding | Evidence | Severity | Why it matters | Recommendation |
|---|---|---|---|---|---|
| **O-M1** | `status` has **no CHECK constraint**; the four legal values (`pending`, `approved`, `rejected`, `withdrawn`) exist only in `common/schedule_requests.py` | Probe 14: `status='banana'` → `INSERT 0 1` | Low–Medium | An unknown status is invisible to every filter written against the four names — including the **partial duplicate index** (`WHERE status = 'pending'`), so a row with a stray status escapes duplicate protection, the review queue and any dashboard count. The API cannot produce one; a script, a manual fix or a future writer can | Forward-only migration adding `CHECK (status IN (...))`. **Changes schema beyond DR-WORK-04's approved scope**, so it needs its own owner decision and its own package — not a silent addition here |
| **O-M2** | No **composite tenant key**: `organization_id` and `branch_id` are independent foreign keys, so a row may name a branch belonging to **another organization** | Probe 15: `organization_id='demo-org-001'` + `branch_id='m6-branch'` → `INSERT 0 1` (`m6-branch` belongs to a different organization) | Low (through the API), Medium (as a data-integrity guarantee) | Reads stay safe because every query filters `organization_id` first, so this creates **no cross-tenant disclosure** — it creates an *incoherent row*. But the tenant key being unenforced at row level is exactly the kind of thing that becomes a disclosure after one careless join | Composite FK `(organization_id, branch_id) → branches(organization_id, id)`, which requires a unique index on `branches(organization_id, id)`. That touches a **core** table: owner decision, separate package, and a review of every existing branch row first (`R-2`, the duplicate Uttara branch row, is still disclosed and uncleaned) |

Both are **carried**, not fixed: deciding them is the Product Owner's, and neither blocks applying the
migration.

### 5.2 The three properties that were unproven, and now are not

| Property the design rests on | Status before | Status now |
|---|---|---|
| One pending request per (schedule, type, dates, window), NULL times coalesced | asserted in code and on SQLite only | **proved on PostgreSQL** — E5 probe 2, probe 5, and the race in E15 (`23505`) |
| Decided history may repeat an identical period | asserted | **proved** — E5 probe 3 accepted while the pending slot was occupied |
| Two reviewers cannot both decide one request | asserted | **proved at the lock level** — E7/E14: `55P03` under `NOWAIT` and under `lock_timeout`; the neighbouring row stayed available |
| The downgrade refuses to destroy history | written, never executed | **proved** — E10 raises `RuntimeError` with `alembic current` unchanged; E12 drops an empty table cleanly |

### 5.3 What the review changed in the tree

**Nothing.** No migration file, no model, no route, no test, no `docker-compose.yml`, no `.env`, no
Ubuntu service. The only artefacts are this document, the register entry, the plan amendment, the Docs
Index revision and an addendum in the implementation report. The probe `.sql` and host `.sh` files live
in `var/drwork04/`, which is gitignored, and are deliberately **not** committed: they are an instrument,
and the readings are in §4.

---

## 6. How it should be applied to `amsdp`, when that is approved

This review does **not** authorise the step. It states the procedure the evidence supports, so the
approval can be given against a specific sequence instead of an intention. Nine gated steps; stop at the
first one that does not answer as stated.

| # | Step | Must answer |
|---|---|---|
| 1 | Record the host state: `git -C /home/shomonrobie/amsdp log -1 --format=%h`, tracked changes, `docker compose ps` | the deployed commit is known and matches the record |
| 2 | **Back up first**: `_tools/pg_backup.sh` | a dump whose `gzip -t` passes, with its byte size and SHA-256 recorded — the DR-WORK-01/03 precedents both did this before any schema change |
| 3 | Read the revision: `alembic current` **and** `select version_num from alembic_version` in the container | both read `c9a2f4b8d1e7` |
| 4 | `alembic upgrade head` | exactly one `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38` |
| 5 | `alembic upgrade head` **again** | **no** `Running upgrade` line — the idempotency E2 proved |
| 6 | Re-read the catalogue (`\d schedule_change_requests`) | 21 columns, 6 indexes, 2 check constraints, 5 foreign keys, as in E4 |
| 7 | Re-read the counts from step 2's baseline (`staff_users`, `schedules`, `schedule_blocks`, `appointments`) | **unchanged** — the migration adds a table and rewrites nothing |
| 8 | Smoke the feature through the API on the deployed stack | a doctor files, an administrator sees the impact count, approve requires `acknowledge_impact`, appointments untouched — this is the layer this review does **not** cover (§9) |
| 9 | Keep the dump and record the revision | rollback is *not* `downgrade` once real requests exist (§8) |

### 6.1 Why step 4 will not surprise anyone

`amsdp` sits at `c9a2f4b8d1e7`, the migration's `down_revision`, and `d1a4c7e92b38` is the **single**
head of the chain — the chain contains one merge revision (`a9c4e1f7b2d8`, two parents), so this is a
real assertion rather than "the newest file". Applying it therefore upgrades one step, with no other
revision to reconcile.

---

## 7. Restore proof — `amsdp_test` is exactly as it was

Read **sequentially after** the final downgrade (E17/E18), in one session:

```
--- amsdp ---
 version_num
--------------
 c9a2f4b8d1e7
 table_left          -- to_regclass('public.schedule_change_requests')
------------
                     -- NULL: the table does not exist
 leftover_indexes
------------------
                0
 staff_users=1748
 schedules=17
 schedule_blocks=0
 appointments=2384
--- amsdp_test ---
 version_num
--------------
 c9a2f4b8d1e7
 table_left
------------
 leftover_indexes
------------------
                0
 staff_users=209
 schedules=11
 schedule_blocks=0
 appointments=103
```

| Check | Required by the approval | Result |
|---|---|---|
| `amsdp_test` revision | `c9a2f4b8d1e7` | `c9a2f4b8d1e7` ✅ |
| `schedule_change_requests` | dropped | `to_regclass` → `NULL` ✅ |
| Residue | none | 0 indexes, no relation; the lock, race and downgrade rows were deleted with their own `0`-count assertions (E8, E16) and the constraint suite rolled itself back (E5) ✅ |
| Data | unchanged | 209 / 11 / 0 / 103 — equal to the pre-review baseline ✅ |
| `amsdp` (not in scope) | untouched | `c9a2f4b8d1e7`, no table, 1748 / 17 / 0 / 2384 ✅ |
| Runtime | untouched | no container rebuilt, no service restarted, no deploy ✅ |

`schedule_blocks=0` in both databases is not an artefact of this review: it was 0 in the baseline read
and no block was ever created. The probes insert only into `schedule_change_requests`.

---

## 8. Risks, and the one that matters after go-live

| ID | Risk | Assessment | Mitigation |
|---|---|---|---|
| **R-M1** | **The downgrade stops working the moment a real request exists** — by design | **Certain, and intended.** `alembic downgrade -1` raises `RuntimeError` (E10) while any row exists | The rollback plan for a deployed DR-WORK-04 is **not** `downgrade`. It is (a) forward-fix, or (b) restore the step-2 dump. Both are more expensive than a schema revert — which is exactly why dropping the table is guarded |
| **R-M2** | O-M1 lets a stray `status` escape duplicate protection | Low; no route produces one | Follow-up package; until then any manual write to this table must use the four names in `common/schedule_requests.py` |
| **R-M3** | O-M2 lets an incoherent org/branch row exist | Low through the API — both values are derived from the schedule, never from the request body | Follow-up package; reads remain safe because `organization_id` is filtered first |
| **R-M4** | A future status value is added to the Python constant and the CHECK (if O-M1 is implemented) is forgotten | Low | Add the CHECK and the constant together, and have the migration test `IN (...)` against the same tuple |
| **R-M5** | Backup skipped before the real upgrade | Would turn a schema change into a data-recovery exercise | **Gate** step 2 of §6, not advice |

---

## 9. What this review does not prove

Stated so that no reader upgrades it into more than it is (`.clinerules` §7):

* **No API call and no browser run against a deployed stack.** No route was exercised here; nothing
  became VERIFIED live. The API layer is covered on **SQLite** (register §83, 22 tests) and this review
  adds nothing to that.
* **The `approve` route's end-to-end concurrency was not exercised** — only the row-lock primitive it
  depends on (E7/E14). The route's `409` on an `acknowledge_impact` mismatch is a SQLite-tested code
  path, not a PostgreSQL-tested one.
* **No performance, capacity or query-plan measurement.** Six indexes on an empty table prove nothing
  about plans once thousands of requests exist.
* **Row-level security was not tested** because none exists in this project; isolation is application
  filtering plus the tenant key, exactly as **O-M2** describes.
* **Nothing about `amsdp`** beyond a read-only revision and count check: the migration has never run
  there, and §6 is a proposal, not a record.
* **Nothing is ACCEPTED.** That word belongs to the Product Owner.

---

## 10. Governance and Skill Compliance (`.clinerules` §6)

### 10.1 Applicable governance, per the §4 routing table

| Domain the task touched | Governed document read and applied | How it bound this work |
|---|---|---|
| Database schema, migrations, indexes, data integrity | `saas-multitenant-data.md` §4–5 (as adapted, Governance Assessment §3), `saas-cicd-workflow.md` §3 (adapted), the Alembic chain, `backend/common/models.py` | Forward-only, idempotent migration; no ad-hoc schema change; no destructive test against a shared database; the tenant key stays `organization_id` and is **not** duplicated (raised as O-M2, not silently added) |
| Docker, deployment, ports, infrastructure | `.clinerules` **§13** (Windows workstation / Ubuntu host, correct database access), M6 constraints | Used the container `psql` path and the TCP `5433` path from Windows; never used Windows-local `127.0.0.1:5433`; no compose, port or credential change |
| Audit / data integrity | `saas-observability.md` (adapted), Business Rules Part X, `backend/common/audit.py` | The downgrade guard exists for the reason the audit trail is append-only: the record of who asked and who decided is not deleted to make a migration easier (E10) |
| Documentation: writing this report | `.clinerules` **§11 / §12**, `docs/governance/AMSDP_Docs_Index_V1.0.md` | Written under `docs/deployment/`, index updated in the same task, no file moved or renamed, no owner-controlled document modified |

**Skills.** No skill package is installed in this workspace (`.clinerules` §5 — verified: no
`.clinerules/skills/`, `.claude/skills/` or repo `skills/`). Governance documents and the existing
milestone reports were used instead, and no skill usage is claimed.

### 10.2 `.clinerules` §3 non-negotiables, checked one by one

| Non-negotiable | How it was honoured |
|---|---|
| Never log or expose secrets | The DSN is quoted with `***`; the password came from the host `.env` via the helper and was never printed, copied or committed |
| Access enforced server-side; principal from the token | Not exercised (no route ran) — and **not claimed**. O-M2 is the database-side counterpart of this rule and is raised, not papered over |
| Cross-tenant access fails closed with **404** | Not exercised here; no route ran. The composite-FK gap (O-M2) is a data-integrity finding, not a 403-vs-404 finding |
| Tenant key is `organization_id` | Untouched; no second tenant column introduced |
| Audit events append-only | The migration adds no cascade and no delete path; the downgrade refuses while rows exist |
| Every schema change ships as a forward-only, idempotent migration | E1/E2/E4 prove it: idempotent on a second run, single head, no data rewrite |
| Never claim an unverified capability | §9 lists what is not proved; nothing is called VERIFIED live or ACCEPTED |

### 10.3 Tests and verification actually performed

* **`pytest` was not run and nothing in the application was changed**, so no test could change its
  answer. The verification in this document is SQL and Alembic output against PostgreSQL, quoted
  verbatim in §4.
* **Databases written to:** `amsdp_test` only. **Read only:** `amsdp`. **Never opened:** `amsdp_demo`
  (`.clinerules` §13.5).
* **Evidence retained:** `var/drwork04/` (gitignored) holds the eight probe `.sql` files, three host
  `.sh` drivers and the three captured output files; the readings are reproduced in §4 so the document
  stands without them.

### 10.4 Deviations and exceptions

1. **A second upgrade cycle was run** (E14–E17) beyond the single cycle first described, to capture the
   SQLSTATE codes the terse run only summarised and to exercise the duplicate race. It ran entirely
   inside the approved scope — `amsdp_test`, cleaned up, reverted — and added no risk.
2. **A concurrent read is disclosed as out of order** (§4, E13) rather than deleted, because a reader
   comparing raw logs would otherwise find a contradiction that never existed.
3. **The migration file was not edited**, so its docstring still says it has not been run against any
   database. §1.4 records that the sentence is superseded for `amsdp_test` and remains true for
   `amsdp`/`amsdp_demo`.

---

## 11. What this changes in the document set

| Artefact | Change |
|---|---|
| This document | **New** — `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md` |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§84** appended (§1–§83 intact) |
| `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | **Appendix N — Amendment A-11** appended; the A-9 state table is left as written and A-11 carries the updated DR-WORK-04 state |
| `docs/implementation/AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` | **Addendum** appended after §11: the "not run against any database" statement is now scoped to `amsdp`/`amsdp_demo`; §1–§11 are unchanged |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | A `deployment/` row for this document and **Revision 126** |
| Code, schema, tests, compose, `.env`, runtime | **Unchanged** |

No file was moved, renamed or deleted, so **no migration-manifest entry** is required. No
Product-Owner-controlled document was modified. No existing document was overwritten: each was
appended to.

### Document control

| Field | Value |
|---|---|
| Document | `AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0` |
| Version | 1.0, 4 December 2026 |
| Authority | `.clinerules` §1 level 2 — explicit Product Owner approval to exercise the migration against `amsdp_test` and restore it afterwards |
| Evidence | §4, E1–E18, captured 4 December 2026 from `amsdp_test` on `192.168.68.108` |
| Verdict | **Safe to apply to `amsdp`** under the gated procedure in §6, with **O-M1** and **O-M2** carried to the Product Owner |
| Status | Migration exercised and reverted; **not applied to `amsdp`**; not deployed; **nothing ACCEPTED** |
| Register | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§84** |
| Plan | `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` **Appendix N / A-11** |
| Index | `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 126** |

*End of document.*

---

## 12. Execution status — the §6 procedure has now been run (4 December 2026)

*Appended under `.clinerules` §11. Nothing above this line is rewritten; §6's table described a procedure
that was, at the time, unauthorised.*

The Product Owner authorised the step on 4 December 2026, and the nine gated steps of §6 were executed
against **`amsdp`** in order. The result, in this document's own terms:

| §6 step | What answered |
|---|---|
| 1 — record the host state | host at `061d07f…`, 7 commits behind, **no migration file**; tree delivered by verified git bundle, fast-forward only |
| 2 — back up first | `backups/amsdp_amsdp_20261204-222712.sql.gz`, 1,789,552 B, `sha256 961d82b0…`, `gzip -t` OK, 34 tables, no `schedule_change_requests`, copy off-host |
| 3 — read the revision twice | `c9a2f4b8d1e7` from Alembic **and** from `alembic_version` |
| 4 — `upgrade head` | exactly one `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38`, exit 0 |
| 5 — `upgrade head` again | **no** migration line |
| 6 — re-read the catalogue | 21 columns / 6 indexes / 2 checks / 5 FKs / 1 PK — the same as §4's E4, on a different database |
| 7 — re-read the counts | **all 34 pre-existing tables identical**; only the new table appeared |
| 8 — smoke the feature through the API | eleven live checks through the deployed proxy: 201 / 409 duplicate / 403 self-approve / 409 `impact_mismatch` / 200 reject / 409 `already_decided`, appointments untouched |
| 9 — keep the dump, record the revision | dump retained on the host **and** off-host with the same checksum; revision `d1a4c7e92b38` |

Two things this document predicted and the deployment confirmed:

* **§6.1** — the chain had one head and the runtime's revision was its parent, so the upgrade was one step.
* **§8** — once a request exists, `alembic downgrade` refuses. The live-verification run created such a row,
  so the runtime now has **no schema-revert path**: rollback is forward-fix or restore `961d82b0…`.

Both open items this review raised are now **operative on the live table** and still unanswered: **O-M1**
(no `CHECK` on `status`) and **O-M2** (no composite tenant key). This document's verdict is unchanged —
the migration was safe to apply under these steps, and it was applied that way.

The full record is
`docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
(register **§85**, plan **Amendment A-12**, Docs Index **Revision 127**).


