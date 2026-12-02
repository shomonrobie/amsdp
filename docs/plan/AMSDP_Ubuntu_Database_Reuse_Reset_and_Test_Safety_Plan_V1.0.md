# AMSDP — Ubuntu Database Reuse, Reset and Test-Safety Plan — V1.0

**Written:** 2026-11-29 · **Authority:** Product Owner decision of 2026-11-29 (reuse the existing Ubuntu
PostgreSQL instance and the existing `amsdp` database for development and integration testing) ·
**Status:** planning and preparation only — **no database was contacted, created, reset, migrated, seeded,
dropped or read**, no service was restarted or rebuilt, nothing was installed, nothing was committed, and
**Wave 7 remains NOT ACCEPTED**.

**What this plan supersedes.** The separate-container recommendation in
`docs/implementation/AMSDP_Ubuntu_Test_Database_Provenance_and_Reuse_Assessment_V1.0.md` **§5 (Option C,
port `5434`, its own volume)** and the **T-2** transport preference in
`docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md` **§3.3** are
**withdrawn as proposals**. Neither is an approved infrastructure requirement, and neither may be
implemented on the strength of the earlier documents. Both are amended in place by a dated supersession
record (assessment **§9**, plan **§11**), because a historical recommendation is preserved, not deleted.

**The premise this decision rests on, restated so it can be checked later.** AMSDP is not production-ready
and holds no real production patient data; every patient and operational row is synthetic. That premise is
a **precondition**, not a footnote: if a real patient record ever enters any AMSDP database, this decision
must be revisited before the next reset (§3.6).

---

## 0. What this document is

It is the **safe-reuse plan** the decision asks for, in five parts:

1. an inspection of what the tree actually contains — targets, generators, reset tooling, fixtures, accounts,
   services (§2);
2. a verdict on whether `amsdp` can serve as the authoritative development/integration database, with the
   conditions attached (§3);
3. a completeness assessment of reset-and-reseed against the eleven things the decision names, including
   **what cannot currently be reproduced** (§4);
4. the design of a test harness that fails safely when its target is unexpected, and the four test classes it
   must distinguish (§5);
5. a reset proposal precise enough to approve and *not* execute (§6), then the recommendation (§8) and the
   exact approvals it needs (§9).

It is **not** an execution. Every command in this document is unrun. Where a fact comes from reading source,
the file and line are cited; where it comes from an owner-supplied runtime report, it is attributed as
owner-reported. **Nothing here is VERIFIED** in the sense of `.clinerules` §7 — no second artefact exists,
because no database was touched.

**Boundary actually observed in this window:** no connection to `192.168.68.108` or any PostgreSQL, no
`psql`/`docker`/`alembic`/`pytest` invocation against a database, no DDL, no seed, no service restart or
rebuild, no install, no commit, no push, no change to `.clinerules`. §2 was built from source reads and
`git status` only.

---

## 1. What changes when one database serves development *and* integration testing

| Property | Before (assumed) | After the decision |
|---|---|---|
| Number of databases in play | two: runtime + a disposable test target | **one**: `amsdp`, serving both |
| What protects the data | topology — the test target was a *different* database | **only the harness** — nothing else stands between a test and the data |
| Effect of a wrong `AMSDP_DATABASE_URL` | a mistake could still reach `amsdp` | the same mistake is now **the intended configuration** |
| Where destructive operations are gated | in the tool that performs them (`seed_demo --reset`) | must be gated **at the connection**, for every destructive operation, before it runs |
| Demo data visibility | demo database separate from test writes | **test rows and demo rows share one database**, so a test run is visible to a demo |

**The consequence that shapes the rest of this document.** The previous recommendation tried to make the
mistake *impossible* by making `5433/amsdp` unreachable from the suite. That option is withdrawn. The
equivalent guarantee must now be obtained **inside the code**: a destructive operation must be unable to
start unless the configuration names the exact target and the operator has confirmed it in a second,
unmistakable way. That is §5. It is not a weaker control if it is built properly — it is a *different*
control, and §5.2 shows the present tree does not have it.

**One governance consequence, stated up front.** `.clinerules` §3 requires the audit trail to be
append-only and never deleted. A reset that preserves `audit_events` complies; a `DROP DATABASE` does not.
§6 therefore separates the two reset operations and recommends the one that complies, rather than glossing
over the difference.

---

## 2. Inspection — what the tree contains today (read-only)

### 2.1 Where the database target comes from

Six places, one default, and only one of them is a check:

| # | Location | What it does | Is it a guard? |
|---|---|---|---|
| 1 | `backend/common/database.py:24–37` | composes the DSN from `AMSDP_DB_HOST` / `AMSDP_DB_PORT` / `AMSDP_DB_NAME`, defaulting to `127.0.0.1:5433/amsdp`; `AMSDP_DATABASE_URL` overrides it | **no** — it is the default that makes `amsdp` reachable |
| 2 | `docker-compose.yml:28, 49, 53` | `POSTGRES_DB: amsdp`, port `5433:5432`, every backend service inherits `AMSDP_DATABASE_URL` through the `*backend-env` anchor | **no** |
| 3 | `docker-compose.demo.yml:28, 33` | the demo overlay sets `POSTGRES_DB: amsdp_demo` and the `AMSDP_DATABASE_URL_DEMO` DSN for all eight services | **no** — but it records that a demo database *was designed* to be separate |
| 4 | `.github/workflows/ci.yml:42, 44, 54` | CI service `POSTGRES_DB: amsdp`, host `5433:5432`, `AMSDP_DATABASE_URL=…@127.0.0.1:5433/amsdp` | **no** — CI already runs the whole suite against a database named `amsdp` |
| 5 | `backend/conftest.py:10–13` | states that the URL "still comes from `AMSDP_DATABASE_URL` so the suite can be pointed at a throwaway database" | **no** — an *assumption about the operator*, not enforcement |
| 6 | `backend/seed/synthetic_scenario.py:112–152` | `preflight()` refuses production, refuses a non-loopback host, and refuses a database name that is not `scratch|test|synthetic|demo` | **yes, but only for that one tool** — and it refuses `amsdp` outright (`:144–148`) |

**Reading of the table.** CI has been running the full suite against a database called `amsdp` on
`127.0.0.1:5433` since the pipeline was written — the arrangement the decision now prefers is not novel to
this project, it is the arrangement CI already uses, differing only in *which* `amsdp` it is. What is novel
is pointing it at the instance that serves live traffic. That is the whole risk, and item 6 is the only
place in the tree that currently expresses any opinion about a target.

### 2.2 Migration state

21 revision files in `backend/alembic/versions`, **one head `b8e4c1a7d930`**, one merge `a9c4e1f7b2d8`
(parents `b3d7e91f6a24`, `f8a2b3c4d5e6`). The runtime database is owner-reported at `e1b7c4a9d236`, and the
chain from there is unambiguous:

```
e1b7c4a9d236   (runtime, owner-reported)
   └─ f2c8d1a4b907   add_queue_entry_priority
        └─ b8e4c1a7d930   add_appointment_overbooking   ← head
```

So **`amsdp` needs exactly two revisions applied** before it can be the authoritative development database,
and both are additive feature revisions already in the tree. This is the cheapest precondition in the whole
plan, and it is also why no test result taken against the current `amsdp` can be trusted: the code under
test expects columns the schema does not have.

### 2.3 The generators that exist

| File | Size | What it writes | Idempotent | Destructive path | Target guard |
|---|---|---|---|---|---|
| `backend/seed/seed_demo.py` | 54 164 B | 1 organisation (`demo-org-001`, "Uposhak Hospital"), 2 branches, floors/departments/rooms (`:68, 80, 100`), speciality catalogue (`:187`), curated symptom catalogue (`:982`), 6 staff accounts — one per canonical role (`:206`), 10 doctors with BMDC numbers and rooms (`:257`), 30 patients (`:312`), one schedule per doctor with weekday templates (`:381`), a rolling **-3…+3 day** appointment plan (`:470, 526`), today's queue for the two busiest doctors (`:578`), 2 queue displays (`:152`) | yes — every write is `ensure`-shaped | **`--reset`** (`:1040`): `DELETE` over 20 operational tables, then audit-guarded deletes on `branches`/`organizations` | **none** |
| `backend/seed/synthetic_scenario.py` | 34 391 B | writes the 90-day plan: 3 organisations, 6 branches, floors/departments/rooms, doctors, staff, sessions, patients (60/org), displays + doctor memberships, appointments across the window, queue tokens **through `common.queue_tokens.allocate_daily_token`** | yes — additive, `created=0` on re-run | **none at all** — the module has no `DELETE`/`TRUNCATE`/`DROP`, and a guard test scans it for those verbs | `preflight()` — name pattern + host + production refusal |
| `backend/seed/scenario_spec.py` | 40 422 B | declarative only: `SCENARIO_ID="amsdp-synthetic-90d"`, `DEFAULT_DAYS=90`, `PAST_DAYS=45`, `CANCELLATION_TARGET=0.25` (band `0.20–0.30`), `SHIFTS` incl. **19:00–23:00 evening**, `QUEUE_STATES_REQUIRED_TODAY` (5 states), `PATIENTS_PER_ORG=60`, `ID_PREFIX="scn-"`, `SEED_MARKER="scn-seed"` | n/a | n/a | n/a |
| `backend/seed/scenario_plan.py` | 88 956 B | the deterministic planner: fixed seed, per-(seed, org, date) RNG, `today` passed in, never read from a clock | deterministic | n/a | n/a |
| `backend/seed/symptom_catalogue.py` | 31 600 B | the curated bilingual catalogue (`review_status="curated"`, source cited, "Not clinically validated") | n/a | n/a | n/a |

**Two generators, two different questions.** `seed_demo.py` answers "does the demo board look alive right
now?" (its own docstring; `scenario_spec.py:13–24` says the same). The 90-day / multi-organisation / evening
shift / 25 % cancellation requirement is answered by `synthetic_scenario.py` and **only** by it. Any reset
plan that runs one and not the other is incomplete against the decision's §3 list — see §4.

### 2.4 The reset-and-reseed orchestration that already exists

`_tools/init_demo_env.sh` (3 029 B) already implements the full sequence the decision's §5 asks me to
document, in six numbered steps (`:36–67`):

1. stop the demo compose project;
2. start **only** its database, on a dedicated volume `amsdp_demo_pg_data`;
3. `alembic upgrade head` against `…@127.0.0.1:5433/amsdp_demo`;
4. `python seed/seed_demo.py` against the same DSN (**no `--reset`**);
5. `docker compose up -d --build` for the rest of the stack;
6. verify: frontend `:3100` responds, and the `receptionist` account logs in through `:8110`.

**It is bound to `amsdp_demo` and to a second compose project (`-p amsdp_demo`, `docker-compose.demo.yml`).**
Nothing about the *sequence* is wrong — only the target. Pointing it at `amsdp` is therefore a smaller change
than writing a new procedure from scratch, and it is the basis of §6.3. Two gaps matter: it does not run
`--reset` (so it assumes an empty database) and it never invokes the 90-day generator.

Companion tooling, all present and all relevant to recovery: `_tools/pg_backup.sh` (dumps the container's
database with `pg_dump --clean --if-exists --no-owner --no-privileges` to `backups/amsdp_<db>_<ts>.sql.gz`,
using the dumper inside the container so versions match) and `_tools/pg_restore_test.sh` (restores into a
scratch database and compares row counts). `_tools/amsdp_autostart.sh` / `install_autostart.sh` bring the
stack up on boot; they are the reason a reset has to consider what is running.

### 2.5 Test fixtures and their blast radius

`backend/tests/amsdp_test_support.py` (17 150 B) is the shared fixture module for the rewritten service
tests. Its rules, quoted from its own docstring (`:12–21`):

* **reference rows are never deleted** — organisations, branches, doctors, staff users are created once,
  idempotently, and kept, because `audit_events` references them;
* **owned business rows are purged before each test** by `purge_org()` (`:309–373`), in foreign-key order,
  **and only for the organization the caller names**;
* **authentication is real** — `headers()` mints a signed JWT from a real `staff_users` row (`:260–276`), so
  no test bypasses authorisation.

Measured in the tree: **72 test modules**, **31 of which import `purge_org`** (i.e. 31 modules delete business
rows in whatever database they are pointed at), **6 reference `sqlite`** (so some paths never touch
PostgreSQL), and there are **801 top-level `def test_` functions**; the Wave 7 plan reports **1 623 collected
items** once parametrisation expands them.

Two consequences for reuse, both load-bearing:

* `purge_org` is **scoped** — it deletes by `organization_id`, so it cannot touch `demo-org-001` unless a
  test names it. Today only `backend/tests/test_symptom_catalogue.py:101–108` names that id, and it builds
  rows **in memory** (`demo_symptom_rows(...)`) without writing them.
* `ensure_org` / `ensure_user` / `ensure_doctor` **create permanent rows** (reference rows by design). Run
  against `amsdp`, every test module leaves its own organisation, branches, doctors and staff behind
  forever. That is not damage — it is **accumulation**, and it is visible in the product (§3.4, R-1).

### 2.6 Demo accounts and synthetic-data requirements

`seed_demo.py` creates **six staff accounts, one per canonical role** (`:206`, printed by `main()` at
`:1081–1085` as `admin / org_admin / br_admin / receptionist / doctor / assistant`). Credentials are **never
in the repository**: `_demo_password()` (`:245–255`) reads `AMSDP_DEMO_PASSWORD_<USERNAME>` or a shared
`AMSDP_DEMO_PASSWORD` from the gitignored `.env`, and **exits with an explanatory error when neither is set**.
That is the right behaviour and §5 keeps it. `_tools/init_demo_env.sh` sources `.env` the same way.

Synthetic-data guarantees already encoded, and worth preserving through any reset: patients are drawn from
fixed fictional name pools, every mobile number is in the reserved `019999` block, doctors carry
`BMDC-SYN-` registration prefixes, and every row is marked `scn-seed` with a `scn-` primary key
(`scenario_spec.py:31–46`). A reseed therefore leaves a database in which synthetic rows are **identifiable
without guessing** — which is what makes the "no real data" premise auditable rather than merely asserted.

### 2.7 The eight services and their database configuration

`docker-compose.yml` defines `db` (`postgres:16-alpine`, port `5433:5432`, volume `amsdp_pg_data`) plus
**eight backend services** — `identity` (`:63`), `organization` (`:75`), `patient` (`:87`), `doctor` (`:99`),
`scheduling` (`:111`), `appointment` (`:123`), `queuing` (`:135`), `audit` (`:147`) — and `frontend`
(`:159`). All eight inherit the **same** `AMSDP_DATABASE_URL` through the `*backend-env` YAML anchor: one
DSN, one engine pool per process, no service has its own database. That is what makes `amsdp` usable as a
single development database, and it is also why a reset is a **whole-stack** event rather than a
per-service one (§6.5).

---

## 3. Can `amsdp` serve as the authoritative development and integration-test database?

### 3.1 Verdict

**Yes — conditionally.** Nothing in the schema, the auth path or the fixture design requires a second
database: one tenant key (`organization_id`), org-scoped fixtures, no schema-per-test, no `CREATE DATABASE`
in the suite, and CI has already run the full suite against a database named `amsdp`. The conditions are
five, and four of them are code changes that do not exist yet:

| # | Condition | State today | Work |
|---|---|---|---|
| **G-1** | the schema is at head (`b8e4c1a7d930`) — the two pending revisions applied | **not met** — reported at `e1b7c4a9d236` | one `alembic upgrade head` (§6.3 step 3) |
| **G-2** | every destructive operation is gated at the connection by an explicit target confirmation | **not met** — §5.2 | code change **F-1** (§5.3) |
| **G-3** | `purge_org` refuses a protected organisation id (`demo-org-001`, `scn-*`) | **not met** — no protected list exists | code change **F-2** (§5.3) |
| **G-4** | no suite runs while a demo is being shown, and two suites never run at once | **not met** — nothing prevents it | operating rule + session lock, **F-3** (§5.3) |
| **G-5** | the known reseed gaps (§4.9, §4.10) are closed or explicitly accepted | **not met** | decision **A-4** (§9) |

### 3.2 Why it is technically suitable (the positive case, with evidence)

* **One tenant key.** `organization_id` is the tenant column everywhere; tests create their own organisations
  and never need a separate cluster (`amsdp_test_support.py:76–93`).
* **Fixtures are already shared-database-safe.** `uniq()` (`:67–69`) exists precisely so "a shared dev
  database never collides" — the module was written with this arrangement in mind.
* **Auth is real, not stubbed.** Tests mint JWTs from real `staff_users` rows (`:260–276`), so pointing them
  at the real database exercises the real dependency chain.
* **No DDL in the suite.** No test issues `CREATE`/`DROP DATABASE`; the only schema operation is the Alembic
  upgrade an operator runs.
* **CI precedent.** `.github/workflows/ci.yml:42, 54` already runs against `amsdp` on `5433`.

### 3.3 What would make `amsdp` unsuitable (the trigger to revisit)

Any one of these withdraws the verdict, and the plan must be re-opened rather than worked around:

1. any real patient or staff record enters the database (breaks the premise in the front matter);
2. a test is introduced that requires a pristine schema or its own cluster;
3. parallel execution becomes necessary — two suites, or a suite plus a demo, against the same rows;
4. the demo must remain byte-stable during a test run (it cannot once they share a database).

### 3.4 Residual risks — each mitigated, none eliminated

| # | Risk | Why it is real here | Mitigation proposed | Residual after mitigation |
|---|---|---|---|---|
| **R-1** | test organisations accumulate permanently and appear in the product | reference rows are never deleted by design (`amsdp_test_support.py:12–15`); 31 modules create them | a documented, owner-approved test-org naming block, plus a **report-only** count of accumulated organisations in the validation step (§6.4) | the rows still exist; they must be **named** so a demo viewer can tell them apart |
| **R-2** | a test deletes demo business rows | `purge_org` is scoped but unbounded — a test naming `demo-org-001` would delete its appointments | **G-3**: protected-id list inside `purge_org`, refusing (not skipping) | a future edit could bypass it; the guard is unit-tested, so a bypass is a review failure, not a silent one |
| **R-3** | a reset cannot restore "pristine" | `audit_events` is append-only and `organizations`/`branches` are audit-guarded (`seed_demo.py:1029–1060`), so a reset leaves **husk organisations** | state the achievable target honestly: "operational tables empty, audit preserved, husks reported" — never "clean database" | husks remain until the audit rule is waived (§6.1, variant B1) |
| **R-4** | concurrency: sequence and token races | `QueueSequence` is per `(doctor, date)`; two writers race | **G-4** operating rule + a session lock file | an operator who ignores the rule is caught only by the lock, not by the database |
| **R-5** | test writes are visible to a live demo | shared database | **G-4**, plus the validation step listing test organisations so a demo can be spot-checked first | visibility cannot be prevented, only timed |

### 3.5 Why this is still the right call

The withdrawn recommendation bought isolation by putting the **correct** and the **dangerous** configuration
on different ports — a topology guarantee. The owner has judged a second instance not worth it for synthetic
data. The honest engineering response is not to re-argue that judgement but to **move the guarantee into the
harness** (G-2), which is also the only place it survives a copy-pasted `AMSDP_DATABASE_URL` in a terminal.
§5 is that work.

### 3.6 The condition under which this whole section expires

The verdict in §3.1 holds **only while every row is synthetic**. The moment a real record exists — a pilot
patient, an imported register, a staff member's real mobile number — the premise fails, `purge_org` and
`seed_demo --reset` become unacceptable against that database, and the separate-container question returns
as a genuine requirement rather than a preference. This is recorded as a **trigger**, not a caveat.

---

## 4. Reset and reseed completeness — the eleven items, answered

The decision says: *"Do not assume the seed scripts are complete simply because they exist."* So each item
below is traced to the code that would produce it, and marked **YES**, **PARTIAL** or **NO**. No item is
marked YES on the strength of a script's docstring alone.

### 4.1 What was and was not done

Completeness was assessed by **reading** the generators (`seed_demo.py`, `synthetic_scenario.py`,
`scenario_spec.py`) and the migrations that define the tables involved. **No database was read**, so the
verdicts describe *what the generators would produce*, not what the current `amsdp` contains — that
distinction matters, because B-1 in the Wave 7 plan has always been about the second question.

### 4.2 The table

| # | Requirement (decision §3) | Produced by | Reproducible? | Evidence, and what limits it |
|---|---|---|---|---|
| 1 | Synthetic organisations, hospitals, branches | `seed_demo.py:51–66` → 1 org (`facility_type="hospital"`), 2 branches; `scenario_spec.py:308–390` → 3 orgs, **6 branches** | **YES** | The two layers produce different org sets with different id prefixes (`demo-*`, `scn-*`); a reseed that runs only the first gives a single-organisation demo |
| 2 | Floors, departments, rooms, doctors | `seed_demo.py:68, 80, 100, 257`; spec `FLOORS/DEPARTMENTS/ROOMS/DOCTORS` (`:396, 416, 449, 510–653`) | **YES** | Both layers; the spec deliberately leaves the floor hierarchy absent where a branch is single-level (`:392–395`) — coverage, not a gap |
| 3 | Role-based staff accounts | `seed_demo.py:206` (6 accounts, one per canonical role); spec `STAFF_ROLES` × 3 orgs (`:757`) | **YES — conditionally** | Requires `AMSDP_DEMO_PASSWORD_*` in `.env`, otherwise the seeder **exits** (`seed_demo.py:245–255`); the synthetic layer resolves passwords from env too (`synthetic_scenario.py:194`) |
| 4 | Doctor shifts, **including evening shifts** | `seed_demo.py:381–462` (latest template `17:00–21:00`); spec `SHIFTS` (`:126`) includes an **evening band to 23:00** | **PARTIAL** | `seed_demo` alone produces late-afternoon chambers to 21:00 but **no 19:00–23:00 band**; the evening requirement is met only when the synthetic layer runs |
| 5 | Appointments covering the **90-day period** | `seed_demo.plan_appointments` (`:526`) → a **rolling week, −3…+3**; spec `DEFAULT_DAYS=90`, `PAST_DAYS=45` | **PARTIAL** | The demo seeder cannot produce 90 days at all; only `synthetic_scenario.py --apply` does — and it *refuses* a database named `amsdp` unless `--allow-db amsdp` is passed (§4.3) |
| 6 | Cancellation distribution | spec `CANCELLATION_TARGET=0.25`, band `0.20–0.30` (`:90–94`), `STATUS_MIX_PAST/TODAY/FUTURE` (`:176–201`) | **PARTIAL** | Realistic statuses exist in `seed_demo` (`:483`) but **no distribution target**; the band is a synthetic-layer property, and `--validate` is what proves it |
| 7 | Queue entries and token allocation | `seed_demo._seed_queue` (`:852` — today, two busiest doctors); synthetic writes tokens **through `common.queue_tokens.allocate_daily_token`** and aborts on a serial mismatch (`synthetic_scenario.py:27–31`) | **YES** | The allocator is the product's own; `--validate` re-checks every token |
| 8 | Queue displays and memberships | `seed_demo.py:152` (`DEMO_DISPLAYS`, 2 boards) + `_seed_displays` (`:947`); synthetic `_write_display_memberships` (`:246`) | **YES** | Boards from both layers; **doctor memberships** come from the synthetic layer (the demo seeder writes boards, not their membership rows) |
| 9 | **Voice configuration** | **nothing** | **NO** | The schema exists (`voice_packs`, migration `c4d8e2a91f60`; `organization/voice_packs.py`, `announcement_config.py`) and the admin API can create packs — but **no seed writes a single row**. A reset leaves voice configuration empty |
| 10 | Other required demo settings | speciality catalogue (`:187`), symptom catalogue (`:982`, 79 curated entries), facility types | **PARTIAL** | Organisation `config` is written as `{}` (`amsdp_test_support.py:82`) and `DEMO_ORG` carries no `config` key, so announcement/voice blocks and per-org configuration are **absent**; doctor mobile policy and the appointment / unscheduled-limit settings are runtime defaults, not seeded values |

**Tally: 5 YES (one conditional), 4 PARTIAL, 1 NO.** The single **NO** is voice configuration. That is the
answer to the decision's question — *"identify any data that cannot currently be reproduced"* — and it is the
one item that must be closed or explicitly accepted before a reseed can be called complete.

### 4.3 The 90-day half cannot run against `amsdp` without an explicit override — and that is correct

`synthetic_scenario.py:144–148` refuses any database whose name does not match
`scratch|test|synthetic|demo`, and `amsdp` does not match. The operator-facing message is already the right
one: *"Pass `--allow-db amsdp` if that database really is disposable."* The runbook
(`docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md:182`) currently advises pointing the tool at a
scratch database instead — advice written before this decision, and now **stale**. It is listed for
correction as **A-5** in §9, and it must not be silently ignored: an operator following the runbook today
would conclude the 90-day dataset cannot be seeded at all.

Two things follow, and they are not the same thing:

1. **The refusal is not an obstacle to remove.** It is the behaviour the decision asks for — an explicit,
   unmistakable target confirmation. Reuse requires *exercising* the override explicitly, not deleting the
   check.
2. **A CLI flag is not yet a confirmation.** `--allow-db amsdp` is a single argument that can be copy-pasted
   out of a runbook. §5.3 keeps the name check as a second layer and adds a two-key confirmation in front of
   it, rather than relying on the flag alone.

### 4.4 Seed order, and why it is not free

`seed_demo.py` writes `demo-org-001` / `demo-br-001` …; the synthetic layer writes `scn-org-101/201/301`.
They do not overlap, both are idempotent, and neither deletes. So the order is **functionally** free — but
three practical constraints remain:

* `seed_demo.py --reset` deletes **every** operational row in the target, including the synthetic dataset
  (`RESET_ORDER`, `:1016–1027`). Running it *after* the synthetic layer removes that layer's appointments and
  tokens. The safe order is **reset → seed_demo → synthetic → validate**, once, in that order.
* The synthetic layer is deterministic only for a given `(seed, anchor)`. Re-running it on a later day with a
  different anchor is a **different dataset**, and `--validate` will say so (`:156`). The anchor used must be
  recorded in the reseed transcript.
* Staff passwords must be present in the environment for both layers; otherwise the first exits and the
  second half of the reseed never happens.

### 4.5 Verdict on completeness

A full reset and reseed **would** reproduce the demo board, the multi-organisation 90-day analytics dataset,
the queue and token history, the displays and their memberships, and the role-based accounts — **except**
voice configuration, which no generator produces, and **except** the per-organisation configuration surfaces
in item 10. Until item 9 is seeded (or accepted as a documented manual post-seed step), "the reseed reproduces
all required demo functionality" is **not** a statement this window can make.

---

## 5. Test safety — making the harness fail safely

The decision requires four kinds of test to be **distinguishable** and destructive ones to need "an explicit,
unmistakable test-mode configuration and target confirmation", with no test able to "accidentally connect to a
different database or execute a destructive fixture without the required confirmation", and with no safety
check weakened to make tests pass. This section designs that, and states plainly that **none of it is
implemented in this window**.

### 5.1 The four classes

Classification is by **operation**, not by file: a module belongs to the most destructive class of call it
makes. Measured in the tree: **31 of 72 test modules call `purge_org`** (business-row deletion); the rest
write through the service APIs; **6 modules can run entirely on SQLite** and never touch PostgreSQL at all.

| Class | What it does | Examples in this tree | Required mode |
|---|---|---|---|
| **C-1 read-only** | reads, computes, serialises; no `INSERT`/`UPDATE`/`DELETE` | `synthetic_scenario --plan`, `--validate`; contract modules that only exercise serialisers | `safe` (or unset) |
| **C-2 destructive business rows** | deletes rows it owns, scoped by organisation | `purge_org` in 31 modules; `seed_demo.py --reset` (`RESET_ORDER`, 20 tables) | **`destructive`** + target confirmation |
| **C-3 schema-mutating** | changes the schema | `alembic upgrade head` / `downgrade`; nothing in the suite does this | **`migrate`** + target confirmation |
| **C-4 seeding** | inserts synthetic/demo rows, idempotently | `seed_demo.py` (without `--reset`), `synthetic_scenario.py --apply` | **`seed`** + target confirmation |

Classes **C-3 and C-4 exist separately from C-2 on purpose**: the decision names them as separate things
because they fail differently. A seed that half-ran leaves duplicated rows; a migration that half-ran leaves a
schema no code expects; a reset that half-ran leaves referential debris. A single "test mode" flag would
conflate all three.

### 5.2 The guards that exist today, and the exact gap in each

| Guard | Where | What it actually enforces | The gap |
|---|---|---|---|
| `seed_demo.reset()` | `backend/seed/seed_demo.py:1040–1050` | `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` **and** refuses `AMSDP_ENV=production` | **No target check at all.** With the flag set, it deletes 20 tables' worth of rows in *whatever* database `AMSDP_DATABASE_URL` names — including a database called `amsdp` on a production host. This is the exact hazard the earlier assessment recorded (§1.5) and it is unchanged |
| `synthetic_scenario.preflight()` | `backend/seed/synthetic_scenario.py:112–152` | production refusal (hard), loopback-only host, database name matching `scratch\|test\|synthetic\|demo`, overridable by `--allow-host` / `--allow-db` | A **name heuristic**: `amsdp_w7_test` passes and `amsdp` fails, which is the right *outcome* here but not a confirmation — the override is one copy-pasteable argument, and the check protects exactly one tool |
| `amsdp_test_support.purge_org()` | `backend/tests/amsdp_test_support.py:309–373` | correctness of FK ordering; scope to one `organization_id` | **No target check whatsoever.** It deletes rows in whatever database the shared engine is bound to, and it will happily delete `demo-org-001`'s business rows if a test ever names that id |
| `backend/conftest.py` | `:10–13` | nothing — it is a comment asserting the URL "comes from `AMSDP_DATABASE_URL`" | An **assumption**, presented in the same paragraph as the sys.path work, which makes it read like a control |
| `E:\Temp\amsdp_target_guard.py` | outside the repository | port `55432` / `amsdp_t10_`-shaped names | Out of tree, unversioned, unreviewed, not invoked by anything, and bound to an environment that no longer exists (`amsdp_test_support` and the Wave 7 plan both record this) |

**The pattern is consistent and it is the finding:** every guard this project has is *inside the tool that
performs the operation*, and the only operation that is genuinely dangerous — `purge_org`, called 31 times by
the suite — has none. Under the previous topology that was tolerable because the suite pointed at a different
database. Under this decision it is the whole risk.

### 5.3 The design — one decision point, in the repository, fail-closed

**New module: `backend/common/test_safety.py`** (proposed; **not written** in this window). One function that
every destructive path must call before it touches the database. Not a wrapper around each tool — a single
place the decision is made, so there is one thing to review and one thing to test.

**The environment contract (three keys, all required for a destructive operation):**

| Variable | Values | Meaning |
|---|---|---|
| `AMSDP_TEST_MODE` | `off` (default) · `safe` · `destructive` · `migrate` · `seed` | which class of operation is permitted in this process |
| `AMSDP_TEST_TARGET` | the **exact** target string, e.g. `postgresql://amsdp@192.168.68.108:5433/amsdp` (no password) | must equal the target resolved from `AMSDP_DATABASE_URL`, character for character |
| `AMSDP_TEST_CONFIRM` | the **database name only**, e.g. `amsdp` | second key: the operator must name the database they intend to modify |

**Why three and not one.** `AMSDP_TEST_MODE=destructive` alone is a single copy-pasteable sentence; it says
*what* may be done, not *where*. `AMSDP_TEST_TARGET` pins the location. `AMSDP_TEST_CONFIRM` is redundant with
the target **by design** — the redundancy is the point: an operator who pastes the wrong DSN has to paste the
same wrong name twice, in two different keys, before anything is deleted. That is the "unmistakable" the
decision asks for, obtained without a second database.

**The protected and guarded names, in code:**

```python
#: always refused, even with every key set — the demo must never be a test target
PROTECTED_DATABASES = frozenset({"amsdp_demo"})

#: permitted only when all three keys are present and agree (the decision's own case)
GUARDED_DATABASES = frozenset({"amsdp"})

#: the mode each operation class requires
REQUIRED_MODE = {"purge": "destructive", "reset": "destructive",
                 "migrate": "migrate", "seed": "seed"}
```

**The function, in outline** (≈30 lines, no I/O beyond reading the environment and parsing the DSN):

```python
def require(operation: str, *, target: str | None = None) -> dict:
    """Return the resolved target, or raise TargetRefused. Never returns on doubt."""
    need = REQUIRED_MODE[operation]                  # KeyError is a bug, not a pass
    mode = os.environ.get("AMSDP_TEST_MODE", "off")
    if mode != need:
        raise TargetRefused(f"{operation} needs AMSDP_TEST_MODE={need}, got {mode!r}")
    if os.environ.get("AMSDP_ENV", "").lower() == "production":
        raise TargetRefused("AMSDP_ENV=production: refused, no override exists")
    resolved = describe(make_url(target or database.DATABASE_URL))   # password never kept
    if resolved["database"] in PROTECTED_DATABASES:
        raise TargetRefused(f"{resolved['database']} is protected")
    if os.environ.get("AMSDP_TEST_TARGET") != resolved["target"]:
        raise TargetRefused("AMSDP_TEST_TARGET does not match the resolved DSN")
    if os.environ.get("AMSDP_TEST_CONFIRM") != resolved["database"]:
        raise TargetRefused("AMSDP_TEST_CONFIRM does not name the resolved database")
    return resolved
```

**Properties that matter more than the code:**

* **Fail-closed.** Unset, unparseable, unknown dialect, missing key, mismatched key → **refuse**. There is no
  branch in which an unset variable means "proceed". Contrast `AMSDP_ALLOW_DESTRUCTIVE_SEED`, which today is a
  single opt-in with no target.
* **No default target.** `common/database.py` defaults to `127.0.0.1:5433/amsdp`; `test_safety` refuses to
  *derive* a target for a destructive operation when `AMSDP_TEST_TARGET` is absent, so the convenient default
  can never be the thing that authorises a delete.
* **Refusal is an error, never a skip.** A skipped destructive test would silently reduce coverage and read as
  a green run — the exact failure mode `.clinerules` §7 forbids. The refusal prints the resolved target and the
  missing key to stderr and exits non-zero.
* **No secrets in the message.** The target is rebuilt from the parsed URL without the password — the same rule
  `preflight()` already follows (`synthetic_scenario.py:32–33`).
* **The existing checks stay.** `preflight()`'s production refusal, loopback rule and name pattern remain as a
  second layer; `require()` is called *in addition*, not instead. Nothing is relaxed to make the suite pass.

### 5.4 Where it is wired in

| # | File | Change | Class | State |
|---|---|---|---|---|
| **F-1** | `backend/common/test_safety.py` | new module: `require()`, `describe()`, `TargetRefused`, the three name sets | C-2/C-3/C-4 | **not written** |
| **F-2** | `backend/seed/seed_demo.py` | `reset()` calls `require("reset")` before the first `DELETE`; the existing env flag and production refusal stay | C-2 | **not written** |
| **F-3** | `backend/tests/amsdp_test_support.py` | `purge_org()` calls `require("purge")` first, and refuses a **protected organisation id** (`demo-org-001`, any `scn-*`) even when the target keys are correct | C-2 | **not written** |
| **F-4** | `backend/seed/synthetic_scenario.py` | `--apply` and the write path call `require("seed")` **in addition to** its own `preflight()`; `_scenario_ids`/`write_plan` keep their current behaviour | C-4 | **not written** |
| **F-5** | `backend/conftest.py` | a session hook that verifies `AMSDP_TEST_MODE` is consistent with the markers collected in this session, and **exits non-zero** on a mismatch; a run-lock file so two suites cannot start against the same target | C-2/C-3/C-4 | **not written** |
| **F-6** | `pytest.ini` (new) | register the markers `destructive`, `schema`, `seed` and turn on `--strict-markers` (the tree has **no pytest configuration file at all** today, so an unregistered marker is silently ignored) | — | **not written** |
| **F-7** | `.env.example` | document the three keys with their meanings and the refusal they cause when absent | — | **not written** |

**One behaviour change worth naming.** F-3 makes `purge_org("demo-org-001")` **fail**. That is intended: after
this decision, a test naming the demo organisation is a defect, and it should surface as a red test rather than
as missing demo data discovered during a presentation.

### 5.5 What must not change

The decision forbids weakening checks to make tests pass. Concretely, and as a review checklist for F-1…F-7:

* `audit_events` remains append-only; no new code path deletes or truncates it (`seed_demo.py:1029–1060` is
  preserved untouched).
* `purge_org`'s **scope** stays organisation-limited; the new check narrows, never widens.
* The production refusals stay **hard** in both generators; `AMSDP_ENV=production` gains no override anywhere.
* Credentials stay out of source and out of output: `_demo_password()` keeps exiting when unset, and no new
  message may print a DSN with a password.
* Test authentication keeps minting real JWTs from real rows; no fixture may bypass `get_current_user`.
* A refusal **must not** be converted into a `pytest.skip`, an `xfail`, or a caught exception.

### 5.6 How the guard itself will be tested (no database needed)

Twelve cases, all pure environment + DSN parsing, all runnable in CI without PostgreSQL:

1. `AMSDP_TEST_MODE` unset → `purge` refused; 2. `=safe` → `purge` refused; 3. `=destructive` with no
`AMSDP_TEST_TARGET` → refused; 4. target mismatched (`...:5433/amsdp` vs `...:5433/amsdp_test`) → refused;
5. `AMSDP_TEST_CONFIRM` naming a different database → refused; 6. all three correct for `amsdp` → **allowed**;
7. all three correct for `amsdp_demo` → **refused** (protected); 8. `AMSDP_ENV=production` with all three
correct → refused; 9. an unparseable DSN → refused, never defaulted; 10. a `sqlite:` DSN → permitted for
`signature`-free read paths and refused for `purge`; 11. the redirect message contains no password; 12.
`purge_org("demo-org-001")` refused even with every key correct (the F-3 case).

### 5.7 Status

**None of F-1…F-7 exists.** This section is a design, and per `.clinerules` §7 it is **not** IMPLEMENTED,
**not** TESTED and **not** VERIFIED. It is listed as approval **A-3** in §9 precisely because it cannot be
built without one.

---

## 6. The reset proposal — precise enough to approve, not executed

**Nothing in this section has been run.** No command below has been issued against any host, and the presence
of a command in this document is not authorisation to run it.

### 6.1 Two candidate operations, and the one governance rule that separates them

| | **B1 — drop and recreate** | **B2 — reset operational tables, keep the audit trail** |
|---|---|---|
| Operations | `DROP DATABASE amsdp` → `CREATE DATABASE amsdp` → `alembic upgrade head` → seed | `alembic upgrade head` → `seed_demo.py --reset` → `seed_demo.py` → synthetic → validate |
| Who performs it | an operator with `CREATEDB`, **outside** the application | the existing seeder, unchanged in behaviour |
| Effect on `audit_events` | **destroyed** | **preserved** — and `organizations`/`branches` rows referencing it are kept as husks, with the count printed |
| Compliance with `.clinerules` §3 | **in conflict** — the trail is append-only and must never be deleted | **compliant** — the reset already refuses to delete guarded rows |
| Resulting state | genuinely empty database | operational tables empty; audit + husk organisations remain |
| Needs | `CREATEDB` on the instance serving live traffic; a full dump first | the three target keys of §5.3 |
| Recoverability | restore the pre-drop dump | restore the pre-reset dump, or re-seed |

**Recommendation: B2.** It achieves everything B1 achieves that matters for development and integration
testing — an empty operational database at head, then a complete synthetic reseed — **without deleting the
append-only trail**. B1 is listed because it is the only way to also remove the husk organisations, and if the
owner wants those gone, that is a deliberate decision to waive the append-only rule for a synthetic database,
stated in those words, not an incidental side effect of "resetting a dev database".

**The honest description of B2's end state:** *operational tables empty, audit preserved, husk organisations
retained and counted*. It is **not** "a clean database", and no later report may call it one.

### 6.2 Preconditions — all of them, before step 1

1. **A-1 granted** (§9): the owner has approved resetting `amsdp` by name, via B2.
2. **F-1…F-3 implemented and unit-tested** (§5) — the reset must be *unable* to run against an unexpected
   target, not merely *unlikely* to.
3. **A verified backup exists** and has been **restored once into a scratch database** to prove it is readable
   (`_tools/pg_backup.sh` writes it; `_tools/pg_restore_test.sh` proves it). A backup that has never been
   restored is a hope, not a recovery path.
4. **The 90-day generator's override is approved** (**A-2**): `--allow-db amsdp`, or the synthetic half of the
   reseed cannot run (§4.3).
5. **The voice-configuration gap is closed or accepted** (**A-4**): otherwise the reseed produces a demo whose
   announcement configuration is empty (§4.2 item 9).
6. **`.env` carries `AMSDP_DEMO_PASSWORD_*`** for all six accounts, or both seeders exit at the first account.
7. **The demo project is stopped** (`docker compose -p amsdp_demo down`) or the owner has accepted that the
   demo will change under the audience's feet.
8. **A maintenance window is agreed** (**A-6**): the reset is a whole-stack event (§6.5).
9. **Disk headroom** on the host for the dump (the dump is a gzip of a database of order tens of MB; the
   figure must be measured at execution time, not assumed here).

### 6.3 The sequence (B2), with the confirmation keys made explicit

Host paths and compose project names are shown as they are; the DSN is **never** written out — it comes from
the host `.env` and is never echoed. Every destructive step carries the three keys of §5.3.

| Step | Action | Expected result |
|---|---|---|
| 0 | Record the **anchor date** (`--anchor`) and the resolved target; confirm it is `amsdp` on `5433`, not `amsdp_demo` | the transcript names the target once, and every later step repeats it |
| 1 | `_tools/pg_backup.sh /var/backups/amsdp` | `backups/amsdp_amsdp_<ts>.sql.gz` written; the script's own row-count spot check prints `organizations=` and `patients=` |
| 2 | `_tools/pg_restore_test.sh` into a scratch database | restore succeeds and the counts match step 1 — **the backup is proven, not assumed** |
| 3 | `docker compose stop identity organization patient doctor scheduling appointment queuing audit` (the database container stays **up**) | eight services stopped; `db` healthy |
| 4 | `AMSDP_TEST_MODE=migrate … python -m alembic current` | prints `e1b7c4a9d236` — confirming the precondition rather than trusting it |
| 5 | `AMSDP_TEST_MODE=migrate … python -m alembic upgrade head` | ends at **`b8e4c1a7d930`**; exactly two revisions applied (`f2c8d1a4b907`, then `b8e4c1a7d930`) |
| 6 | `AMSDP_TEST_MODE=destructive AMSDP_TEST_CONFIRM=amsdp … python seed/seed_demo.py --reset` | prints `Cleared <table>: N row(s)` for all 20 tables, then `Cleared organizations: N row(s); kept M with audit history` |
| 7 | `AMSDP_TEST_MODE=seed … python seed/seed_demo.py` | demo dataset written; the six account names printed (passwords never printed) |
| 8 | `python -m seed.synthetic_scenario --plan --anchor <date>` (no database connection) | the validation report prints; the anchor and counts are captured for the transcript |
| 9 | `AMSDP_TEST_MODE=seed … python -m seed.synthetic_scenario --apply --confirm-write --allow-db amsdp --anchor <date>` | `created=` counts, no `unexpected` rows; re-running prints `created=0` |
| 10 | `AMSDP_TEST_MODE=safe … python -m seed.synthetic_scenario --validate --anchor <date>` | exit code `0` |
| 11 | `docker compose start identity organization patient doctor scheduling appointment queuing audit` | eight services healthy |
| 12 | `_tools/verify_demo_login.sh` (or the step-6 checks of `init_demo_env.sh`) | frontend `:3100` responds; one staff login succeeds |

**Why the services are stopped between 3 and 11** and not merely paused: each service holds a connection pool
(`database.py:39–45`), and steps 5–9 change the schema and delete rows under those pools. `pool_pre_ping=True`
catches a dead connection, not a *changed* one, and a service reading a half-reset table is exactly the kind of
inconsistency the reset exists to remove.

### 6.4 Expected initial data, and the checks that prove it

| Check | Expected | Where it comes from |
|---|---|---|
| Schema revision | `b8e4c1a7d930` | step 5 |
| Organisations | `demo-org-001` + `scn-org-101/201/301`, **plus** any husks the audit trail pins | step 6's own "kept M with audit history" line |
| Branches | `demo-br-001/002` + `scn-br-111/112/211/212/311/312` | `seed_demo.py:55`, `scenario_spec.py:341–390` |
| Doctors | 10 demo + the synthetic set | `seed_demo.py:257`, spec `DOCTORS` |
| Staff accounts | 6 demo roles + synthetic staff per organisation; every one logs in | `seed_demo.py:206`, spec `STAFF_ROLES` |
| Appointment window | demo −3…+3 around today **and** a 90-day window with 45 past days | `plan_appointments`; `DEFAULT_DAYS=90`, `PAST_DAYS=45` |
| Cancellation rate | within `0.20–0.30` | `--validate`, from `CANCELLATION_TARGET=0.25` |
| Queue today | all five states present (`waiting, called, skipped, in_consultation, …`) | spec `QUEUE_STATES_REQUIRED_TODAY` |
| Displays | 2 demo boards + the synthetic boards, with doctor memberships | `DEMO_DISPLAYS`; `_write_display_memberships` |
| `audit_events` | **count must be ≥ the count taken before step 1** | the append-only rule; a lower count is a failed reset, not a successful one |
| Voice configuration | **empty — the known gap** | §4.2 item 9; must be reported, never glossed |

The last two rows are the ones a careless "reset succeeded" claim would miss: one proves the governance rule
held, the other states the limitation out loud.

### 6.5 Effect on the eight services, and the coordination it requires

All eight services share one DSN (`docker-compose.yml` `*backend-env`), so the reset is a **single event for
the whole backend**, not eight events:

| Service | What it experiences | Action required |
|---|---|---|
| `identity` | login attempts during the window fail (staff rows being recreated) | stop before step 5, start after step 11 |
| `organization`, `patient`, `doctor`, `scheduling` | reads of tables being emptied; FK-dependent writes fail | same window |
| `appointment`, `queuing` | the two that write most: appointment rows and queue token serials. A token allocated during a reset would consume a serial for a visit that no longer exists | same window; **never reset with these two running** |
| `audit` | writes to the append-only trail; a reset **must not** delete its rows — and does not | same window; the trail's row count is the §6.4 check |
| `frontend` (3100) | shows errors while the backend is down | no action beyond the announcement |

**Coordination:** one operator, one window, in the order of §6.3. No service is restarted *during* the reset;
they are stopped before it and started after it, because a mid-reset restart produces a service that has
proved its health check against a database that is about to change again.

### 6.6 Recovery

| If this fails | Recovery |
|---|---|
| any step before 6 | stop. Nothing was destroyed. Fix, then restart from step 1 (the dump is still valid and is overwritten only by a later run) |
| step 6 (`--reset`) partially executed | the seeder runs 20 `DELETE`s in one transaction and commits once (`seed_demo.py:1051–1061`), so a failure before the commit rolls back. Confirm by counting rows, then re-run |
| step 7 or 9 (`seed` / synthetic) partially executed | both are **idempotent and additive** — re-run the same command with the same anchor; `created=0` proves the earlier pass completed |
| step 5 (migration) partially applied | read `alembic current`. **Never `downgrade`** as a reflex: the chain has no downgrade evidence for these two revisions. Restore the dump instead |
| the result is wrong and cannot be repaired in place | restore the step-1 dump into `amsdp`: `psql --dbname=amsdp --clean --if-exists --no-owner --no-privileges` fed with the gunzipped file — the dump was written with exactly those flags for exactly this purpose (`pg_backup.sh:38–41`) |
| the whole attempt is abandoned | restore, then start the services; the pre-reset state is the fallback, and it is proven by step 2 |

**Recovery is only as good as step 2.** This plan deliberately places a *restore rehearsal* before the reset,
because the one thing this project has repeatedly been unable to do is prove a recovery path it had not
exercised.

### 6.7 Failure modes this plan does not eliminate

1. **Backup written but never verified** — mitigated by step 2; if the owner waives step 2, recovery is a hope.
2. **A wrong `AMSDP_DATABASE_URL` in `.env`** — the only defence is F-1…F-3; once those exist, a mismatch is a
   refusal, not a deletion.
3. **Disk exhaustion during the dump** — the dump is written by a shell pipeline, so a full disk truncates it
   silently unless the exit status is checked; the script uses `set -euo pipefail`, which helps, but the file
   size must still be eyeballed.
4. **An operator re-running step 6 after step 9** — that silently deletes the synthetic dataset (§4.4). Nothing
   in the tooling prevents it today; the runbook must state the order, and the transcript must show it.
5. **The demo shown before the services are healthy again** — a presentation against a half-started stack
   looks exactly like a product defect.

### 6.8 What this proposal is not

It is not an authorisation, not a schedule, and not a claim that the reset is safe today. **It cannot be
executed as written**, because F-1…F-3 do not exist (so the target confirmation of §5.3 cannot be honoured) and
because the two seeders' behaviour against `amsdp` has never been exercised. Approving it approves the
*sequence*; the guard work is a separate approval (A-3) and a separate window.

---

## 7. Evidence preservation — the four test databases, restated against this decision

The decision is explicit: do not drop or reset the other databases merely because their names sound
test-related. Nothing in this plan touches them, and the reset of §6 names **one** database.

| Database | What it holds | Disposition under this plan | Action |
|---|---|---|---|
| `amsdp_seq4_test` | the artefact its rows **are** the evidence for (Sequence 4 verification, revision `b7c1e4d90a52`) | **preserve, unconditionally** | none — never a reset target, never a cleanup candidate |
| `amsdp_prepush_test` | pre-push suite evidence; disposal was **deferred**, not granted (revision `e6c1a9b3d5f8`) | **preserve until the owner resolves the deferral** | none |
| `amsdp_ci_repro` | CI reproduction scratch; investigation requested before any decision (revision `e6c1a9b3d5f8`) | **investigate, then decide** | the investigation needs a transport that does not exist yet; **not started** |
| `amsdp_test` | a suite scratch database with a documented lifecycle — dropped and recreated on each run (frontend-usability §9.2; revision `f7d2b4c6e8a1`) | **not needed for reuse any more** — under this decision the integration target is `amsdp`, so reusing this database would recreate the two-database confusion the decision removes | disposition remains the owner's; this plan proposes **no** use of it |

**Reading.** The decision's protection list and this plan's reset target do not overlap at all: §6 names
`amsdp` and nothing else. The three preserved databases are protected by *absence of any command naming them*,
which is a stronger guarantee than a promise not to run one.

---

## 8. Recommendation — A, B or C

| | **A. Keep `amsdp`'s contents, run tests selectively** | **B. Reset and recreate `amsdp` from migrations + synthetic seeds** | **C. Reuse another existing test database** |
|---|---|---|---|
| What happens to the data today | none — the existing rows stay, including rows created by past test runs and whatever the demo has accumulated | operational tables emptied and reseeded (B2), or the database dropped (B1) | none to `amsdp`; a test database becomes the dev database |
| Schema revision | stays at `e1b7c4a9d236` — **two revisions behind the code** | `b8e4c1a7d930` (head) | `amsdp_test` is **9 revisions behind**; `amsdp_ci_repro`/`amsdp_prepush_test` 9 behind as well |
| Test results usable? | **no** — the code expects columns that do not exist; failures would be schema failures, not product failures | yes, once reseeded | no, for the same reason; and the database carries no demo data |
| Demo intact? | yes | yes, except **voice configuration** (§4.2 item 9) | no — none of these databases holds the demo dataset |
| Risk to evidence | none | none (the three preserved databases are untouched) | **high** — `amsdp_seq4_test` is evidence; using a sibling scratch database invites exactly the confusion the assessment warned about |
| Owner approvals needed | A-3 (guard) + A-6 (window) | A-1, A-2, A-3, A-4, A-6 | A-3, plus a grant to use a database whose disposal is undecided |
| Cost | lowest | one window, one backup, one reseed | low, but buys nothing |

### 8.1 Recommendation: **B, in the B2 variant** — with a strict order of work

**Recommended sequence, and the reason for the order:**

1. **F-1…F-3** (the fail-safe harness, §5) — because after this decision the harness *is* the safety boundary,
   and a reset executed before it exists would be performed with no target confirmation at all.
2. **G-1** (the two pending migrations) — cheap, reversible by restore, and it makes every later test result
   meaningful.
3. **A-4** (voice configuration: seed it or accept the gap) — so the reseed can be described honestly as
   complete or explicitly incomplete.
4. **The B2 reset** (§6) in an agreed window.

**Why not A.** A leaves the schema two revisions behind and therefore produces test results nobody can trust;
worse, it presents as "we kept the data" while the data is the one thing that makes the results untrustworthy.
It is only defensible as an interim for a **C-1 read-only** subset, and even then the schema gap applies.

**Why not C.** It re-creates the two-database confusion the decision exists to remove, targets a database whose
disposal is undecided (`amsdp_test`), and produces a development database with no demo dataset — so the demo
and the tests would diverge in content as well as in purpose.

### 8.2 What "done" looks like for the recommendation

`amsdp` at `b8e4c1a7d930`, demo dataset present, 90-day dataset present and validated, voice configuration
either present or recorded as a known gap, the harness refusing an unconfirmed target in twelve unit-tested
ways, the three preserved databases untouched, and a transcript containing steps 0–12 of §6.3 with the anchor,
the counts and the `audit_events` comparison.

---

## 9. The exact approvals required — and what each one authorises

| # | Approval | Wording the plan needs | What I will do when granted | What stays blocked until then |
|---|---|---|---|---|
| **A-1** | Reset `amsdp` by name, B2 variant | *"Reset operational tables in `amsdp` on the Ubuntu host, preserving `audit_events`, and reseed from the demo and synthetic generators."* | execute §6.3 steps 0–12 in an agreed window, with a transcript | everything in §6 |
| **A-2** | The 90-day generator's target override | *"`--allow-db amsdp` is approved for `seed/synthetic_scenario.py`, for this reseed, with the anchor recorded."* | run steps 8–10 | the 90-day half of the reseed |
| **A-3** | The in-repo harness guard | *"Build `common/test_safety.py` and wire F-1…F-7; refusals are errors, not skips."* | implement, then unit-test the twelve cases of §5.6 (no database needed), then report | the safety boundary of §5 — **and, with it, any destructive run** |
| **A-4** | The voice-configuration gap | *"Either extend `seed_demo.py` to seed `voice_packs` and the announcement config, or accept an empty voice configuration after reseed, recorded as a limitation."* | the chosen branch, or record the limitation in the reseed report | calling the reseed "complete" |
| **A-5** | Documentation corrections beyond this window | *"Correct the stale advice in `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md:182` and document `AMSDP_TEST_*` in `.env.example`."* | make the two edits, register them | an operator following the runbook today would conclude the 90-day dataset cannot be seeded |
| **A-6** | The maintenance window | *"A reset window is agreed; the eight backend services may be stopped for its duration."* | schedule and execute | step 3 of §6.3 |
| **A-7** | **The transport** | *"The reset is run on the host by the owner (or a shell transport is granted), with the transcript pasted back."* | prepare the exact command block, then verify the pasted output | **every step of §6.3** — see below |

**A-7 is not a restatement of A-1, and it is the item most likely to be missed.** The decision removes the
*second database*; it does not create a *shell on the Ubuntu host*. The Wave 7 plan records that `22` is
closed and that `5433` is the only database-facing port — so there is still no way for this workstation to run
a migration, a seed or a reset *on that host*. Under the new decision the transport reduces to the **T-1**
shape (owner-run, output pasted back), because T-2's container was the thing that made remote execution
possible. Nothing about that gap is closed by reusing `amsdp`; the plan must say so rather than discovering it
at step 4.

---

## 10. Governance and compliance

**Documents written or amended in this window**

| Action | File |
|---|---|
| **created** | `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` (this document) — `docs/plan/` per `.clinerules` §11, ratified 2026-11-24 |
| **amended** (supersession record appended, no content deleted) | `docs/implementation/AMSDP_Ubuntu_Test_Database_Provenance_and_Reuse_Assessment_V1.0.md` §9 |
| **amended** (supersession record appended, no content deleted) | `docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md` §11 |
| **registered** | `docs/governance/AMSDP_Docs_Index_V1.0.md` — Revision 83 |
| **registered** | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — §35 |

**Domain routing applied** (`.clinerules` §4): database/schema (§4 row 5), multi-tenant data and isolation
(row 4), backend services and the harness (row 2), audit and data integrity (row 9), documentation (row 12).
Governing documents read or applied: `.clinerules` §1–§12; the Product Owner decision of 2026-11-29 (precedence
level 2); `docs/product/AMSDP_Business_Rules_V1.0.md` where the audit rule and tenant key are concerned; this
plan's two amended companions.

**Skills.** No skill packages are installed in this workspace (`.clinerules` §5, verified absence of
`.clinerules/skills/`, `.claude/skills/`, `skills/`). Nothing in this window claims skill usage; the governance
documents above were used instead, as §5 requires.

**Evidence standard** (`.clinerules` §7): every claim about source code is cited by file and line and was read
in this window. **Nothing is IMPLEMENTED, TESTED or VERIFIED** — this is a plan. The reset sequence is
**designed**, not executed. The guard of §5 is **designed**, not written.

**Deviations and corrections, stated rather than hidden:**

1. The earlier assessment's closing sentence named the separate container as "the recommendation". It is
   amended by §9 of that document, **not** rewritten — the history of the recommendation is preserved.
2. The earlier assessment's §6 line counting "four documentation edits" is superseded by the Doc Index's own
   revision count, which is authoritative; this plan does not restate an edit tally it cannot verify from the
   tree.
3. The Wave 7 plan's B-1 row (V1.1) says `5433` "serves `amsdp_demo`". The decision says all eight services use
   `amsdp`. **This is an unresolved conflict between an owner statement and a prior document**, recorded here
   as **Q-1** and not resolved by preference.
4. No database was contacted, so none of the *runtime* facts inherited from earlier windows (revisions,
   database list) is re-verified here; each is attributed as owner-reported wherever it is used.

---

## 11. Limitations, and the questions that remain open

### 11.1 Limitations of this window, stated plainly

1. **Nothing was measured on the host.** Every figure about the current `amsdp` — its revision, its row counts,
   its free disk — is either owner-reported or absent. This plan contains no reading taken from a database.
2. **The generators were read, not run.** §4's verdicts describe what `--plan` would produce, inferred from
   constants and write paths. The step that would settle them — a `--plan` report — needs a Python process and
   opens no database connection; it is the first evidence step once A-2 is granted.
3. **The reset sequence has never been executed against `amsdp`.** Only `amsdp_demo` has been through the
   6-step flow (`_tools/init_demo_env.sh`), and that flow has **no `--reset` step**, so the interaction between
   `--reset` and a database that has served a demo for weeks is untested.
4. **The guard of §5 is a design.** Its twelve test cases are specified from the intended semantics, not from
   an implementation, and none has been executed.
5. **The demo's continued existence is unresolved** (Q-7): if the demo keeps running on `amsdp_demo` *and*
   development continues on `amsdp`, this plan is complete; if the demo is meant to move onto `amsdp`, §6 must
   be re-read as a demo-affecting operation and R-5 becomes a presentation risk rather than a test-run risk.

### 11.2 Open questions — each a decision, none assumed

| # | Question | Why it blocks |
|---|---|---|
| **Q-1** | Does `5433` currently serve `amsdp` (as the decision states) or `amsdp_demo` (as the Wave 7 plan V1.1 states)? | step 0 of §6.3 confirms the target by name; the two documents disagree and only a read can settle it |
| **Q-2** | Is the `amsdp_demo` project (its own compose project and volume) still in use, retired, or to be retired? | determines whether two demo datasets will exist after the reseed, and what "the demo" means afterwards |
| **Q-3** | Who runs the reset on the host — the owner (T-1 shape), or is a shell transport granted? (A-7) | without it, §6.3 cannot start at all |
| **Q-4** | Voice configuration: seed it, or accept an empty one after reseed? (A-4) | the difference between "reseed complete" and "reseed complete except …" |
| **Q-5** | Disposal of `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_test` | none is a target of this plan; their fate still belongs to the owner (unchanged from the earlier assessment Q-2/Q-3) |
| **Q-6** | Should accumulated test organisations be given a naming block so they are distinguishable in the product (R-1)? | it is the only mitigation for the shared-database side effect that deletes nothing |
| **Q-7** | Does the demo stay on its own database while development and testing move to `amsdp`? | if yes, this plan is complete; if no, §6 changes character (§11.1 item 5) |
| **Q-8** | Is the append-only audit rule ever waivable for a synthetic database (the B1 variant)? | only that answer makes `DROP DATABASE` an option; B2 does not need it |

---

**Status at close:** the Product Owner's decision is recorded and implemented **as a plan**, not as an action.
The separate-container recommendation is **withdrawn** in both documents that carried it. `amsdp` is
**conditionally suitable** as the single development/integration database, subject to five gates (§3.1), of
which four are code that does not exist yet. Reset-and-reseed reproduces **5 of the 11 named items outright,
4 partially, and 1 not at all** (voice configuration, §4.2 item 9). A fail-safe harness is **designed and not
built** (§5). A reset is **specified in twelve steps and not executed** (§6), and it cannot be executed until
A-7 is answered, because reuse removes a database but not the missing shell on the host. **Wave 7 remains NOT
ACCEPTED**, and all ten blockers B-1…B-10 in the Wave 7 blocker-resolution plan remain open — this decision
narrows B-1's *target* question and leaves B-1's *transport* question exactly where it was.

<!-- Plan only. Written 2026-11-29. No database connected, created, reset, migrated, seeded, dropped or read; no service restarted or rebuilt; nothing installed; nothing committed. Source claims cite file:line and were read in this window; runtime facts are owner-reported and attributed. Supersedes the separate-container recommendation by dated amendment, without deleting it. -->


---

## 12. Amendment — F-1…F-7 are implemented (2026-12-02, approval A-3)

**This section supersedes five status statements above; it does not edit them.** §3.1's gate table,
§5.4's state column, §5.7 ("None of F-1…F-7 exists"), §6.2's precondition 2 and §6.8 all state the
position **as at 2026-11-29**, and they are preserved exactly as written — the register's precedent
(its §58.3/§58.5) is preserve-then-supersede, never rewrite.

**What changed.** The fail-safe harness of §5.3–§5.4 now exists, is wired into the three operations,
and refuses in the direction it was designed to refuse. Implementation report:
`docs/implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` (evidence in its §7).

| Gate (§3.1) | Was | Now |
|---|---|---|
| **G-2** target confirmation before every destructive operation | not met | **met** — `purge` (`purge_org`), `reset` (`seed_demo.reset`), `seed` (`synthetic_scenario --apply`) |
| **G-3** protected organisation ids refused | not met | **met** — `demo-org-001`, `scn-*`, and an empty id |
| **G-4** two suites never run at once | not met | **met in code** (per-target run lock, dead-holder reclaim); *"no suite runs while a demo is being shown"* remains an **operating rule** — no code can know a demo is in progress |
| **G-1**, **G-5** | — | **unchanged by this amendment** (G-1 was executed separately; G-5 is a review discipline) |

**What this does *not* change.**

* **A-6 is not approved.** The reset of §6 is still not authorised, and §6.2's remaining preconditions
  (A-4 voice configuration, A-7 transport, agreed window) are untouched.
* **§7's evidence preservation stands.** `amsdp_seq4_test`, `amsdp_prepush_test`, `amsdp_ci_repro` and
  `amsdp_test` are still protected by the absence of any command naming them.
* **PO-10 is still open.** `docker-compose.yml` still publishes `5433:5432` on all interfaces.
* **The open questions Q-1…Q-8 are still open**, and none of them was answered by writing code.
* **§5.5's prohibitions still bind**: `audit_events` append-only, `purge_org`'s scope narrowed and
  never widened, production refusals still hard, refusals still errors rather than skips.

**One residual gap, named rather than buried.** `seed_demo.seed()` — the non-reset write path — carries
no `require()` call; F-2's scope was `reset()`. A module that calls `seed()` directly writes rows under
whatever target is configured. That is a decision for the owner (guard it, or accept it), and it is
recorded in the implementation report §8.5 so it is not mistaken for something this package covered.

**Status language for this section.** F-1…F-7 are **IMPLEMENTED**, **TESTED** and, for the refusal
paths, **VERIFIED** by execution against a reachable PostgreSQL target. **Not ACCEPTED**: acceptance is
the Product Owner's, and the CI half of the evidence needs a push.

<!-- Amendment appended 2026-12-02. §1–§11 preserved unedited, including the 2026-11-29 status block above. No database was connected, created, reset, migrated, seeded or dropped; no service restarted. -->

