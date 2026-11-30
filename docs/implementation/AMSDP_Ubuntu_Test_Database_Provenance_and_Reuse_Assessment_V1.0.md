# AMSDP — Ubuntu Test Database Provenance and Reuse Assessment — V1.0

**Written:** 2026-11-29 · **Subject:** the four test-named databases on the Ubuntu runtime host
`192.168.68.108`, PostgreSQL **16.15**, container `amsdp-db-1` · **Status:** assessment only — **no
database has been authorised, selected, created, migrated, reset, seeded or dropped**, and **Wave 7
remains NOT ACCEPTED**.

**What this document did:** read the repository and the migration graph, and traced each of the four
database names back to the artefact that created it.

**What this document did not do:** connect to PostgreSQL, run a query, read a row, alter a role, create
or drop a database, run a migration, install anything, restart a service, open a browser, log in, or
write to the Ubuntu host. §3 states exactly what was skipped and why.

**Authority of the revision figures.** The four `alembic_version` values and the runtime revision
`e1b7c4a9d236` used below are **owner-supplied runtime state** — precedence level 1 in `.clinerules` §1.
They are reproduced as given, attributed as owner-reported, and **not** independently re-read in this
window (§3). Where this document reasons from them, it says so.

---

## 0. What this document is, and what it is not

It is a **provenance and reuse assessment**: for each of the four names, where the name comes from, what
created it, whether anything still uses it, whether its contents are someone's evidence, and whether any
source document calls it disposable.

It is **not** an authorisation. A positive classification in §4 means "this is the least-bad object to
put in front of the owner", not "this may be used". Nothing here is a selection, and no database name in
this document is granted as a Wave 7 target.

**One rule governs all of §4:** disposability is **never** inferred from a database name. Every
classification rests on a repository artefact that either created the database, described it, or read
from it.

---

## 1. Source provenance — every reference in the running tree

### 1.1 Four names, and four more the repository remembers

The owner's list names four databases on the Ubuntu instance. The repository knows **eight** test-shaped
names, and the difference matters:

| Name | Present on Ubuntu (as reported) | Where the repository knows it from |
|---|---|---|
| `amsdp_test` | yes · `f7d2b4c6e8a1` | `docs/implementation/AMSDP_Frontend_Usability_Shared_Design_System_and_Demo_Readiness_V1.0.md:281–284`, `:671–677` |
| `amsdp_ci_repro` | yes · `e6c1a9b3d5f8` | `docs/implementation/AMSDP_CI_First_Run_Failure_Investigation_V1.0.md:43`, `:314`, `:334`, `:351`, `:450` |
| `amsdp_prepush_test` | yes · `e6c1a9b3d5f8` | `docs/audit/AMSDP_Final_PrePush_Readiness_Report_V1.0.md:405`, `:578`, `:592` |
| `amsdp_seq4_test` | yes · `b7c1e4d90a52` | `docs/audit/AMSDP_SEQ_04_ACCEPTANCE_VERIFICATION_REPORT.md:29`, `:256`, `:267`, `:331` |
| `amsdp_restore_test` | **not observed** | `_tools/pg_restore_test.sh:19`; `docs/audit/AMSDP_M7_Hackathon_Readiness_Report.md:86–90`, `:243–247` |
| `amsdp_tests` | not observed (**was on `127.0.0.1:55432`**) | `docs/implementation/AMSDP_QUE006_Trial_Merge_Integration_Report_V1.0.md:279`, `:283` |
| `amsdp_t10_a_1127`, `amsdp_t10_b_1127` | not observed (**were to be on `55432`**) | `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` §2, §15 |
| `amsdp_verify_1127/b/1128/1129`, `amsdp_mp16_scratch`, `amsdp_verify_2829` | not observed (**Windows scratch instance**) | `AMSDP_Database_Authorisation_Deviation_27Nov2026_V1.0.md`; T-10 §2 |

Three consequences, stated rather than assumed:

1. **`amsdp_restore_test` is a fifth Ubuntu-side name that no longer exists.** The script that owns it
   (`_tools/pg_restore_test.sh:41–43`, `:78`) runs `DROP DATABASE IF EXISTS` before use and `DROP
   DATABASE` after success, and leaves it in place only on failure. Its absence from the reported
   catalogue is **consistent with a clean run having dropped it** — an inference from the script's
   control flow, not an observation. It is not an orphan and must not be "found and reused".
2. **Six of the eight are Windows-side names** (`55432` and the `verify_*` scratch instance). They are
   not candidates for anything on Ubuntu, and their absence from the Ubuntu catalogue is expected.
3. **`amsdp_demo` is not in the reported catalogue, and this document does not assume it exists.** Earlier
   windows treated `amsdp_demo` as the live demo database (`docker-compose.demo.yml:28`). The state
   supplied for this window names **`amsdp`** as the database all eight running services use. Whether
   `amsdp_demo` exists on Ubuntu is **unknown** — recorded as an open question in §8, not resolved by
   inference here.

### 1.2 Per-database findings

#### `amsdp_test` — revision `f7d2b4c6e8a1`

- **Created by:** `docker exec amsdp-db-1 psql -U amsdp -d postgres -c 'CREATE DATABASE amsdp_test'`,
  then `alembic upgrade head` against it, then the suite (216 passed) — the frontend-usability / demo
  readiness window, §9.2.
- **Intended use:** to keep test fixtures off the reseeded demo data — "Run against a **separate**
  database so the reseeded demo data was not polluted by test fixtures".
- **Documented as disposable:** **yes, operationally.** §13's reproduction recipe is
  `DROP DATABASE IF EXISTS amsdp_test` → `CREATE DATABASE amsdp_test` → `upgrade head` → `pytest`. The
  project's own written procedure destroys it every time it is used.
- **Does anything connect automatically?** No. The only references are documentation; no script, no
  workflow, no fixture and no compose file names it. `.github/workflows/ci.yml` uses its **own** service
  container and never mentions it.
- **Historical evidence?** **No report reads a claim out of it.** The recorded evidence is the pytest line
  ("216 passed"), not the rows.

#### `amsdp_ci_repro` — revision `e6c1a9b3d5f8`

- **Created by:** `docker exec amsdp-db-1 psql … 'CREATE DATABASE amsdp_ci_repro'` — the CI first-run
  failure investigation, whose stated purpose was *"A pristine database … created solely by the Alembic
  chain, so the backend job's real claim — 'migrations alone produce a schema the suite passes against' —
  was tested rather than assumed."* Result recorded as 318 passed.
- **Intended use:** a one-shot reproduction of the CI backend job.
- **Documented as disposable:** **yes, in the strongest words in the repository** — the record calls it a
  "disposable scratch database" at the point of creation (`:314`, `:450`).
- **Does anything connect automatically?** No. CI does not reach Ubuntu: its backend job runs a
  `postgres:16` service container of its own (`ci.yml:42`, `:54`) on the runner.
- **Historical evidence?** The **counts and the failure cause** are the evidence, and they live in the
  report. No claim in that report requires the database to still exist.

#### `amsdp_prepush_test` — revision `e6c1a9b3d5f8`

- **Created by:** the final pre-push readiness window, for the suite run recorded as "289 passed, 0
  failed, 145.89 s, rc=0".
- **Intended use:** a throwaway target for the whole suite immediately before a push decision.
- **Documented as disposable:** **qualified.** It is called a "throwaway DB", but disposition was
  explicitly **deferred to the owner**: *"created for the suite and left in place (dropping it is an owner
  call)"* (`:578`). A deferred disposition is **not** a permission.
- **Does anything connect automatically?** No — documentation only.
- **Historical evidence?** It is the substrate of a pre-push readiness record. The recorded evidence is
  the run output; the database is the object that record describes as **retained**.

#### `amsdp_seq4_test` — revision `b7c1e4d90a52`

- **Created by:** the SEQ-04 acceptance verification run — "the **isolated** database `amsdp_seq4_test`
  (port 5433) with the eight backend services bound to ports 8110–8117 — never the development database,
  never the compose stack".
- **Intended use:** the acceptance run for SEQ-04, including `alembic check` ("No new upgrade operations
  detected", rc=0) and a live-service workflow script.
- **Documented as disposable:** **no.** Nothing in that report calls it disposable; it is described as
  *isolated*, which is a safety property, not a disposal instruction.
- **Does anything connect automatically?** No — documentation only.
- **Historical evidence?** **Yes, and this is decisive.** §6 of that report is titled *"Independent
  database verification (VERIFIED, not just TESTED)"* and states the readings were taken *"Read straight
  from `amsdp_seq4_test` after the final live run — not from an API response."* **The database's contents
  are the verification artefact.** Destroying it destroys the only direct object behind a VERIFIED claim.

### 1.3 The name-and-port collision that makes every default dangerous

`amsdp` is **four different things at once** in this repository:

| Thing | Where | Effect |
|---|---|---|
| The Ubuntu **runtime** database (protected) | `amsdp-db-1`, `5433:5432` | `amsdp` @ `5433` |
| The **dev-compose** database name | `docker-compose.yml:53` (`POSTGRES_DB: amsdp`), `:49` port `5433` | `amsdp` @ `5433` |
| The **CI** database name | `.github/workflows/ci.yml:42`, `:54` | `amsdp` @ `5433`, runner-local |
| The **code fallback** when `AMSDP_DATABASE_URL` is unset | `backend/common/database.py:24–34`, `:37` | `amsdp` @ `127.0.0.1:5433` |

So the *default* target of the test suite, of the autostart helper (`_tools/amsdp_autostart.sh:74`) and
of the CI job is a database called `amsdp` on port `5433`. On the workstation that is an empty loopback
and fails safe. **On any arrangement that forwards `5433` to the Ubuntu host — which is exactly what a
tunnel-based plan would do — that default resolves to the protected runtime database.**

**And nothing in the code refuses it.** `backend/conftest.py:11–13` documents the mechanism — the URL
"still comes from `AMSDP_DATABASE_URL` … so the suite can be pointed at a throwaway database" — and
`backend/tests/amsdp_test_support.py:68` shows the suite is designed to run on a **shared** database
("a short unique suffix, so a shared dev database never collides") with `purge_org` deleting rows
afterwards. There is **no in-code check that the target is not `amsdp`**. The only refusal mechanism the
project has ever had is an operator script outside the repository, and it is not general:

```
E:\Temp\amsdp_target_guard.py        # present on disk, verified this window
    EXPECTED_PORT = 55432
    FORBIDDEN     = {"amsdp", "amsdp_demo"}
    if db in FORBIDDEN or not db.startswith("amsdp_t10_"): sys.exit("REFUSING ...")
```

It is bound to **port 55432** and to the **`amsdp_t10_`** prefix, and `55432` is now closed (no Docker
engine on the workstation). **As written it cannot guard a `5433` target.**

### 1.4 What the captured local log proves about the current default

`var/w7_backend_full.txt` — the Wave 7 local backend run — contains **1,026** occurrences of `5433/amsdp`
and **no** occurrence of any test database name. It records **1,012** setup errors, **5,132**
`sqlalchemy.exc.OperationalError` and **2,052** `Connection refused`.

Two readings, both important:

1. **The suite was pointed at the protected name by default.** On the workstation that was harmless — it
   refused locally, which is why 1,012 tests errored at fixture setup instead of passing.
2. **Had a tunnel to `5433` existed, that same run would have executed the whole suite — including
   `purge_org` deletions — against the runtime database.** The connection refused; the design did not.
   This is the strongest argument against every "just forward the port" arrangement, and it is why §5
   proposes none of them.

### 1.5 One further documented hazard: `seed_demo.py --reset`

`backend/seed/seed_demo.py:1044–1048` refuses with `AMSDP_ENV=production` and requires
`AMSDP_ALLOW_DESTRUCTIVE_SEED=1`, then deletes every operational row (audit events excepted). The
documented reproduction recipe points it at **`…@127.0.0.1:5433/amsdp`**. Under the corrected
architecture that is the runtime database: the "reset and reseed the demo" step in the project's own
documentation is, today, a command that would wipe the live dataset if run as written from a host that
can reach `5433`. Any Wave 7 demo-data work must name its target database explicitly and must not copy
that line.

---

## 2. Migration provenance

### 2.1 The graph as it stands in the source tree

21 revision files in `backend/alembic/versions/`, **one head**, one merge:

```
5f3fce6757cf  initial_schema
└─ ccf34da72c1b  queue_sequences
   └─ c7d3601e2486  audit_branch
      └─ 9d8a1f2b3c4d  staff_doctor_link
         └─ 3c8e5d0a9b2f  patient_age
            └─ a1f2b3c4d5e6  tracking_tokens
               └─ b7c1e4d90a52  notifications
                  └─ d4b2c8e1f7a3  login_attempts
                     └─ e6c1a9b3d5f8  drop_redundant_tracking_token_index
                        ├─ f7d2b4c6e8a1  facility_hierarchy_doctor_profile      (branch A)
                        │  └─ b3d7e91f6a24  symptom_catalogue
                        └─ f8a1b2c3d4e5  staff_doctor_assignments              (branch B)
                           └─ f8a2b3c4d5e6  platform_audit_events
                              │
                     a9c4e1f7b2d8  appointment_types_and_capacity_integrity  <- MERGE of
                     │             ('b3d7e91f6a24', 'f8a2b3c4d5e6')
                     └─ a7c3f19d2b64  queue_announcement_deliveries
                        └─ c4d8e2a91f60  voice_packs_and_platform_config
                           └─ b2e5c7d91a04  schedule_blocks
                              └─ d3f5a7b91c24  queue_displays
                                 └─ e1b7c4a9d236  tracking_rate_buckets
                                    └─ f2c8d1a4b907  queue_entry_priority
                                       └─ b8e4c1a7d930  appointment_overbooking  <- HEAD
```

**Head: `b8e4c1a7d930`, exactly one.** Verified by reading every `revision` / `down_revision` pair and
confirming that no file names `b8e4c1a7d930` as a parent. **No multiple heads, no missing parents, no
`depends_on`.** `a9c4e1f7b2d8` carries a two-element `down_revision` tuple, so branch A and branch B are
joined there; nothing is orphaned.

**The chain grew by two since the T-10 plan was written**, which measured "19 revisions" on 2026-11-27.
`git status` confirms that the only untracked revision files are exactly the two newest:
`f2c8d1a4b907` (queue_entry_priority) and `b8e4c1a7d930` (appointment_overbooking). 19 + 2 = 21.

### 2.2 Where each database sits on that graph

| Database | Recorded revision | In the source graph? | Relation to head | Migrations behind head |
|---|---|---|---|---|
| `amsdp` (runtime, protected) | `e1b7c4a9d236` | yes | ancestor | **2** |
| `amsdp_test` | `f7d2b4c6e8a1` | yes | ancestor (branch A) | **9** |
| `amsdp_prepush_test` | `e6c1a9b3d5f8` | yes | ancestor (branch point) | **10** |
| `amsdp_ci_repro` | `e6c1a9b3d5f8` | yes | ancestor (branch point) | **10** |
| `amsdp_seq4_test` | `b7c1e4d90a52` | yes | ancestor | **12** |

Three cross-checks that make these figures self-consistent rather than merely plausible:

- `e6c1a9b3d5f8` is the **ninth** revision in the chain. The CI investigation recorded "all **9**
  revisions already applied" to `amsdp_ci_repro` — the same count, reached independently.
- `e1b7c4a9d236` is exactly the revision **before** the two untracked migrations, so the runtime schema is
  precisely two behind the source head. That is the same conclusion the Wave 7 plan's **B-10** reaches
  from the code side (the deployed frontend predates `1f16882`): schema and build are stale together.
- The four test revisions are all on paths the current chain still passes through, so each could be
  brought to head by `alembic upgrade head` alone — *if* such an upgrade were authorised. It is not.

**One ordering that does not fit, stated rather than smoothed over.** `amsdp_test` sits at revision 10
while the two databases created *later* in the documented record (`amsdp_ci_repro`, `amsdp_prepush_test`)
sit at revision 9. That is not a contradiction — the later windows may have built from an older point, or
`amsdp_test` may have been recreated later — but the repository does not record which. The relative
chronology of `amsdp_test` against the `e6c1a9b3d5f8` pair is therefore **undetermined**. No
classification in §4 depends on it: every one rests on a creation record, not on ordering.

### 2.3 Behind, divergent, or inconsistent?

- **Divergent: none.** Every recorded revision exists in the source graph and is a strict ancestor of the
  single head. No database claims a revision this tree cannot place.
- **Behind: all five**, by 2 to 12 revisions.
- **Inconsistent: none detectable.** No recorded revision conflicts with another, and no two databases
  disagree in a way that implies a lost migration.
- **What this method cannot conclude:** whether each database's *schema* actually matches its recorded
  `alembic_version` (a hand-edited or downgraded version row would look identical from outside), and
  whether any of them holds data that a forward migration would reject. Both require catalogue reads and
  `alembic check`, which §3 explains were not performed.

---

## 3. Read-only database inspection — not performed, and precisely why

**No database was contacted in this window.** Not one of the four was queried, and no connection was
attempted. The reasons are concrete, not cautious:

| Requirement | State in this window |
|---|---|
| A PostgreSQL client | **absent** — no `psql`, `pg_dump` or `pg_restore` on the workstation |
| A container runtime to reach `amsdp-db-1` | **absent** — no `docker` on the workstation |
| SSH to the Ubuntu host | **not available** — port `22` closed (probed read-only in an earlier window) |
| A credential for the Ubuntu instance | **none held**, and none was sought |
| Authorisation to connect | **not granted** for any of the four databases |

The revision figures in §1.1 and §2.2 are therefore **owner-reported runtime state**, treated as
precedence level 1 and attributed as such. They are not re-verified here, and no inference in this
document is dressed up as a measurement.

**If independent confirmation is ever wanted**, the minimum read-only set is — inside the container, as a
role that already exists, no new grants:

```sql
select datname, pg_get_userbyid(datdba) as owner, pg_size_pretty(pg_database_size(datname)),
       datallowconn
from pg_database where datname like 'amsdp%' order by 1;
-- then, one database at a time:
select version_num from alembic_version;
```

That would establish ownership, size and `datallowconn`, and read the version row directly rather than
reported. It touches no business table. **It was not run**, and this document is not a request to run it.

---

## 4. Reuse assessment

| Database | Classification | Basis |
|---|---|---|
| `amsdp_test` | **Candidate for reuse, subject to explicit owner approval** | the only one whose creation record *and* reproduction recipe both treat it as recreatable scratch; its contents carry no evidentiary weight; nothing consumes it automatically. Weakest objection of the four — and still an objection: reuse disposes of a database that exists today |
| `amsdp_ci_repro` | **Candidate for reuse, subject to explicit owner approval** — second choice | explicitly called a "disposable scratch database" at creation. Ranks below `amsdp_test` only because it is the substrate of a CI-investigation record and shares a revision with a database whose disposition was deferred to the owner |
| `amsdp_prepush_test` | **Historical evidence; preserve** | retention was **explicitly deferred to the owner** ("dropping it is an owner call"). A deferred disposition cannot be read as consent, and this assessment does not read it that way |
| `amsdp_seq4_test` | **Historical evidence; preserve** | its **contents are the VERIFIED artefact** of SEQ-04 §6, read directly from it. Reuse would destroy the object behind an acceptance claim |
| `amsdp` | **Protected — never a target** | stated by the owner; the database the eight running services use |

**No database is classified "active or purpose unclear", and none is "unsuitable due to divergence".**
Every name has a documented creator (no orphan) and every revision is a clean ancestor (no divergence).
What separates them is not hygiene — it is **what else still depends on them**.

### 4.1 What "reuse" would actually require, and why it buys almost nothing

Suppose the owner approved `amsdp_test`. Reuse is **not** a matter of pointing `AMSDP_DATABASE_URL` at it,
because it sits **9 migrations behind head**. The only two paths are:

1. **Forward migrate** it — `alembic upgrade head` against `amsdp_test`. That is a write; and the
   "reused" database is then no longer the object that was inspected when it was approved.
2. **Drop and recreate** it, exactly as §13 of its own source document already instructs — which is
   disposal plus creation, i.e. two acts rather than one, ending at an empty database.

Either path ends at **a head-schema, empty test database** — the same end state as creating a new one. So
reuse's only saving is a single `CREATE DATABASE`. Its costs are a drop of an existing object, an owner
decision about that object, and the possibility that something unforeseen still depended on it.

**Reuse buys nothing Wave 7 needs.** Wave 7 needs a database at head with a writable, disposable schema.
It needs no historical rows at any particular revision. Reuse would be justified only to *reproduce* a
past run, which is not the task.

### 4.2 The conditions any reuse would carry

If the owner nonetheless selects reuse, the approval must state, in the plan's own words:

1. which single database, by name;
2. whether it is migrated forward or dropped and recreated — these are different acts, and only one may
   be granted;
3. that its current contents are forfeit, acknowledged by the owner;
4. that the other three test databases **and `amsdp`** are excluded by name;
5. a target guard that actually matches the chosen port and naming — §1.3 shows the existing guard does
   not, so a guard would have to be written and reviewed before the first connection.

---

## 5. Safest test arrangement

Three options, compared on the axes that have actually caused trouble in this project: how close a mistake
can get to `amsdp`, what has to be granted, and what is left behind if a run is abandoned half-way.

| | **A. Reuse a test database** | **B. New database on the running instance** | **C. Separate container, independent storage** |
|---|---|---|---|
| Target | `amsdp_test` (or `amsdp_ci_repro`) on `5433` | new name, e.g. `amsdp_w7_1129`, on `5433` | new container, own volume, own port (**`5434`** — closed, therefore free) |
| Proximity to `amsdp` | **same cluster, same port, same role** | **same cluster, same port, same role** | different cluster, different port, distinct role possible |
| Destructive act required | `DROP DATABASE`, or a 9-revision forward migrate | `CREATE DATABASE` on the protected instance | `docker run` only — no DDL on the runtime instance at all |
| Blast radius of a wrong `AMSDP_DATABASE_URL` | can resolve to `amsdp` (**§1.3**) | can resolve to `amsdp` (**§1.3**) | **cannot** — `5433` is not in play, and a `FORBIDDEN` guard becomes meaningful again |
| Pressure on the runtime instance | shares connections/WAL with live services | shares connections/WAL with live services | none |
| Cleanup | a drop the owner must separately authorise | a drop the owner must separately authorise | `docker rm -f` + `docker volume rm`; nothing of the runtime touched |
| Loses something? | `amsdp_test`'s present contents (no evidence depends on them) | nothing | nothing |
| Grant needed | create+connect **and** disposal of an existing object | create+connect on the instance | permission to run one container on the host |
| Precedent in this project | none approved | **T-1**, Wave 7 plan §3.3 | **T-2**, Wave 7 plan §3.3; also the `que006-trial-pg` pattern (`55432`) and T-10 §2 |

### 5.1 Recommendation — Option C, and the reasoning that decides it

**Recommended: C — a separate PostgreSQL container with independent storage, on the Ubuntu host, bound to
loopback plus one address, on a free port (`5434`), with its own volume and its own role.**

The deciding factor is not tidiness; it is §1.3 and §1.4. **The codebase's default target is `amsdp` on
`5433`, and nothing in the code refuses it.** Options A and B place the test database on exactly that port
inside exactly that name-space, so every safety property would rest on an operator remembering an
environment variable — which is precisely the mechanism that produced 1,012 setup errors in
`var/w7_backend_full.txt`, and which would have produced the *whole suite* running against the runtime
database had a tunnel existed. Option C makes that mistake impossible rather than merely unlikely: the
guard script can be re-pointed at `5434`, and its `FORBIDDEN` set becomes meaningful again because `5433`
is no longer involved.

Secondary reasons: no `CREATE DATABASE`, `DROP DATABASE`, migration or role change is ever issued against
the instance serving live traffic; an abandoned run cannot leave a half-migrated database inside the
runtime cluster; and cleanup is a container removal rather than an owner decision about a database object.

This **independently confirms T-2 over T-1** in the Wave 7 blocker-resolution plan §3.3 — reached here from
provenance and safety evidence rather than from convenience. It also revives the *shape* of the T-10 plan,
whose environment (`55432`) no longer exists.

**Operational impact, stated plainly:** Option C needs a Docker command run on the Ubuntu host (one
container, one named volume, one port mapping) and an owner decision about which host addresses may reach
that port. It needs no image pull if the existing `postgres:16` tag is reused, since `amsdp-db-1` already
runs it.

**Recovery:** if the run fails or is abandoned, `docker rm -f` plus `docker volume rm` return the host to
its present state — no backup, no restore, no migration to unwind. If the container is left in place it
consumes disk and a port, and nothing else. Neither outcome touches `amsdp`.

### 5.2 Why not A, in one line

Because it needs the most approvals, disposes of or rewrites an object that exists today, and still ends at
an empty head-schema database — the same end state a fresh creation reaches with a fraction of the ceremony.

### 5.3 Why not B, in one line

Because it is nearly as safe as C in principle, but it issues DDL against the instance that serves live
traffic and shares that instance's connection and WAL capacity with eight running services.

### 5.4 What this recommendation is not

It is not an authorisation, not an execution plan, and not a grant. **No test database has been authorised
or selected.** It does not close T-1 or T-2, it names no approved target, and Wave 7 remains **NOT
ACCEPTED** under any of the three options.

---

## 6. Governance

**Prohibitions observed while producing this document** (`.clinerules` §3, §9, §11, §12):

| Prohibition | Observed |
|---|---|
| No database write, migration, reset, seed, role or configuration change | **yes — no connection was opened at all** |
| No touching `amsdp` | **yes — not connected, not queried, not named as a target** |
| No package installation | **yes — nothing installed** |
| No service restart, deployment or rebuild | **yes — none** |
| No commit, push, stage or destructive Git operation | **yes — read-only `git status` only** |
| Preserve all existing working-tree changes | **yes — the only repository writes are the four documentation edits listed below** *(scope note, §9: that is this window's four; later windows add their own, and this line is not a running total)* |
| Owner-controlled documents unmodified | **yes — none of the §11 read-only documents was modified, moved or renamed** |
| No secret, password or credentialed DSN quoted | **yes — DSNs appear only as `…`, `REPLACE_ME`, or scheme+host+database** |

**Documents read** (§12 routing): `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation);
`docs/implementation/AMSDP_CI_First_Run_Failure_Investigation_V1.0.md`;
`docs/audit/AMSDP_Final_PrePush_Readiness_Report_V1.0.md`;
`docs/audit/AMSDP_SEQ_04_ACCEPTANCE_VERIFICATION_REPORT.md`;
`docs/implementation/AMSDP_Frontend_Usability_Shared_Design_System_and_Demo_Readiness_V1.0.md`;
`docs/audit/AMSDP_M7_Hackathon_Readiness_Report.md`;
`docs/implementation/AMSDP_QUE006_Trial_Merge_Integration_Report_V1.0.md`;
`docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md`;
`docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md` (§3.3 T-1/T-2,
B-10); `_tools/pg_restore_test.sh`, `_tools/amsdp_autostart.sh`, `backend/conftest.py`,
`backend/tests/amsdp_test_support.py`, `backend/common/database.py`, `backend/seed/seed_demo.py`,
`.github/workflows/ci.yml`, `docker-compose.yml`, `docker-compose.demo.yml`.

**Skills:** none installed in this workspace (`.clinerules` §5). None was claimed or simulated; the
governance documents listed above were used in their place, as §4 prescribes for these domains
(multi-tenant data, migrations, audit integrity, deployment).

**Verification actually performed — repository reads only, no runtime claim:**

| Check | Method | Result |
|---|---|---|
| References to the four names | regex search across 898 files | §1.1; script/CI/compose references enumerated separately |
| Migration graph shape | every `revision` / `down_revision` pair parsed from 21 files | 21 revisions, 1 head (`b8e4c1a7d930`), 1 merge (`a9c4e1f7b2d8`) |
| Merge parents | full `down_revision` tuple read | `('b3d7e91f6a24', 'f8a2b3c4d5e6')` |
| New revisions since T-10's 19 | `git status --porcelain backend/alembic/versions` | exactly two untracked: `f2c8d1a4b907`, `b8e4c1a7d930` |
| Test-suite default target | regex counting over `var/w7_backend_full.txt` | 1,026 × `5433/amsdp`; zero test-database names |
| Guard script | `Test-Path` + T-10 §3.1 source | both files present; port/prefix binding confirmed |
| **Database state** | **not verified** | owner-reported only; no connection made (§3) |

---

## 7. Evidence standard applied to this document

- **PROVENANCE ESTABLISHED** — each of the four names is traced to a repository artefact that created it,
  with file and line. That is a documentary finding, not a runtime one.
- **IMPLEMENTED / TESTED** — not applicable: this document ships no code and runs no test.
- **VERIFIED** — nothing in the reuse assessment is VERIFIED in the `.clinerules` §7 sense. The revision
  figures are **owner-reported**, and every classification in §4 rests on **documentation**, not on an
  independent artefact read from the server. Where a second artefact exists — the "all 9 revisions already
  applied" sentence in the CI report — it is cited as corroboration, not as verification.

**Limitations, stated so they cannot later be mistaken for omissions:**

1. No database was read; the catalogue the owner reported is taken as given.
2. The relative chronology of `amsdp_test` (revision 10) against the revision-9 pair is undetermined (§2.2).
3. Whether `amsdp_demo` exists on the Ubuntu host is unknown; nothing here assumes either answer.
4. Whether any test database's schema matches its `alembic_version` row is unknown (§2.3).
5. The §5 recommendation is reasoned, not executed, and has not been costed against host disk.

---

## 8. Open questions for the owner — each a decision, none assumed

| # | Question | Why it blocks |
|---|---|---|
| Q-1 | Does `amsdp_demo` exist on `192.168.68.108`? | Earlier windows assumed it did; the reported catalogue does not list it. Any plan naming it as a target is unsafe until answered |
| Q-2 | Are `amsdp_ci_repro` and `amsdp_prepush_test` released for disposal, or retained? | Their retention was deferred, not granted. §4 treats them as preserve |
| Q-3 | Is `amsdp_test` released — and if so, migrated forward or dropped and recreated? | §4.2 requires the grant to distinguish the two acts |
| Q-4 | T-2 (separate container) or T-1 (database on the running instance)? | §5 recommends T-2; only the owner can decide |
| Q-5 | If T-2: which host addresses may reach the new port? | Determines the binding, and therefore the exposure |
| Q-6 | Should a target guard live **in-repo** rather than under `E:\Temp\`? | §1.3 shows the only existing guard is outside the repository and port-bound; an in-repo guard is a code change needing its own approval |

---

**Status at close:** four databases classified, **none authorised, none selected, none touched**. The
recommendation is a separate container (T-2 shape) on a free port with independent storage. **Wave 7
remains NOT ACCEPTED**, and all ten blockers in the Wave 7 blocker-resolution plan remain open.

> **Superseded in part, 2026-11-29 — see §9.** The recommendation named in this closing paragraph is
> withdrawn by Product Owner decision. The classification itself (§1–§4) stands unchanged.

---

## 9. Amendment A-1 — Product Owner decision, 2026-11-29: the separate-container recommendation is withdrawn

**Authority.** A Product Owner decision dated 2026-11-29 (precedence level 2 in `.clinerules` §1) records that
AMSDP is not production-ready and holds no real production patient data; that a separate PostgreSQL container
is **not required** solely for test-data isolation; and that the preferred architecture is to **reuse the
existing Ubuntu PostgreSQL instance and the existing `amsdp` database** for development and integration
testing, with a reset and complete synthetic-data reseed permissible if necessary.

**What this amendment withdraws — by reference, not by deletion:**

| Passage | Withdrawn content | Replaced by |
|---|---|---|
| §5 (comparison table) and §5.1 | the recommendation of **Option C**: a separate container, its own volume, port **`5434`**, its own role | `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` §3 (reuse verdict) and §6 (reset proposal) |
| §5.2 / §5.3 | "why not A" / "why not B", which argued from the isolation premise | the same plan §8, which compares A/B/C against the new premise |
| §8 **Q-4**, **Q-5** | "T-2 (separate container) or T-1?" and "which addresses may reach the new port?" | no longer open as posed — a second container is not being created, so there is no new port |
| §8 **Q-1** (partly) | "does `amsdp_demo` exist?" — the *name* was never in doubt | `docker-compose.demo.yml:28` and `_tools/init_demo_env.sh:30` show `amsdp_demo` as a **designed** demo database on its own volume and compose project; whether it exists **today** remains a read nobody has taken |

**What stands, unchanged, and matters more now than when it was written:**

* §1 **provenance** — which artefact created each of the four databases.
* §2 **the migration graph** — one head `b8e4c1a7d930`; the arm `e1b7c4a9d236 → f2c8d1a4b907 → b8e4c1a7d930`.
* §1.3 / §1.4 **the `5433`/`amsdp` hazard** — `amsdp` is simultaneously the runtime database name, the compose
  service name and the code's fallback. That finding is not weakened by the decision; it is **promoted**: the
  collision the assessment said to avoid is now the intended configuration, so the control that avoids it must
  move into the harness. The new plan's §5 designs that control and states plainly that it does not exist yet.
* §3 **what was not measured**, §6 **governance**, §7 **the evidence standard** — all unchanged.
* §4's conditions on reuse — now the five gates **G-1…G-5** of the new plan §3.1.

**What this amendment does not do.** It authorises no reset, no migration and no seed. It does not create a
shell on the Ubuntu host, and the assessment's finding that `22` is closed still stands — reuse removes a
database, not the transport gap (new plan §9, **A-7**). And it does not change the acceptance status: **Wave 7
remains NOT ACCEPTED**, all ten blockers B-1…B-10 remain open, and this document still authorises nothing.

<!-- Assessment only. Written 2026-11-29; no database accessed, no migration run, no service contacted.
     Owner-reported revision figures are attributed as such throughout; §3 records what was not measured. -->

