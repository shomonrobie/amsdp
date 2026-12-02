# AMSDP Multi-Branch Demo — Preflight and Deployment Proposal — V1.0

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-02 |
| **Target commit** | `d506e6b` (published; `git ls-remote origin hackathon-mvp` = `d506e6b6d05244bc1eab1fcedd8f630ae1edbbce`) |
| **Host** | Ubuntu `192.168.68.108`, repository of record `/home/shomonrobie/amsdp` |
| **Status** | **Proposal only. Nothing on the host was pulled, rebuilt, restarted, migrated, seeded or reconfigured.** Every host command run in this session was read-only (`git status`, `git log`, `git hash-object`, `docker ps`, `docker image inspect`, `SELECT`, `df`, `ls`) |
| **Commissioned by** | The Product Owner's five-step instruction of 2026-12-02 |
| **Approval needed before execution** | **D-4, D-5, D-6, D-7** (§9) |

---

## 1. What this session did and refused to do

| Step | Delivered | Executed on the host? |
|---|---|---|
| 1. Reconcile the credentials documentation | `docs/demo/AMSDP_Demo_Credentials_V1.1.md` — all 29 accounts, no password; guide §12.8 updated; V1.0 left byte-identical | n/a (repository work) |
| 2. Review the refresh plan | §3 below — six steps checked, **seven defects** found, of which three would have made step 3 fail outright | n/a |
| 3. Ubuntu preflight | §2 below | **read-only inspection only** |
| 4. Deployment proposal | §5–§8 below | **not executed** |
| 5. Approval | — | **waiting** |

> **Publication note.** This proposal and `AMSDP_Demo_Credentials_V1.1.md` were committed on top of
> `d506e6b` as **documentation-only** commits — `6019b1a` first, and the note you are reading is
> itself one more. So the branch tip is **not** a fixed SHA: cut the bundle from `hackathon-mvp`
> by name, record the packaged SHA in P0, and never hard-code one. The paragraph below the P1
> command says the same thing for the transfer range and for A1.

**Password check, reported as PASS/FAIL only:** the host `.env` does **not** contain the
specified shared demonstration password (**FAIL**), and it carries six per-account override
keys whose values are **not** that password, which the seed gives precedence over the shared
value. No password, hash or key value was printed, copied into this document, or changed.

---

## 2. Preflight — what the host actually is (verified 2026-12-02)

### 2.1 Git — branch, commit, divergence

| Fact | Value |
|---|---|
| Branch | `hackathon-mvp` |
| HEAD | `ed7239f` — *docs: record the F-5a / O-F5a-9 / O-3 deployment…*, 2026-11-30 12:28 UTC |
| Behind target | **59 commits behind `d506e6b`** (`git log --oneline ed7239f..d506e6b` = 59) |
| Local remote-tracking ref | `origin/hackathon-mvp` = `ed7239f` — **stale**, 0 ahead / 0 behind by that ref. It agrees with the checkout, not with GitHub |
| Stash entries | 0 |
| **Can the host reach GitHub?** | **No.** `git ls-remote origin` exits **128**: `git@github.com: Permission denied (publickey)`. The remote is `git@github.com:shomonrobie/amsdp.git` and the host holds no key GitHub accepts. **`git fetch` / `git pull` on the host cannot work** |

### 2.2 Working tree — one modified file, two untracked documents

| Path | State | Analysis |
|---|---|---|
| `backend/queuing/slip.py` | modified | `git hash-object` = `e1c194ccdbcbcd26733173f632bd02e4282ecd15` — **byte-identical to the blob `d506e6b` carries** (`git rev-parse d506e6b:backend/queuing/slip.py` = same hash). It is an uncommitted copy of an upstream fix and can be restored without losing anything |
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | untracked | **not present** in `d506e6b` → no collision with the merge |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | untracked | **not present** in `d506e6b` → no collision |

Only `slip.py` blocks a fast-forward merge; the untracked documents are safe where they are.

### 2.3 Containers and images — ten services, all healthy

All ten containers report `Up 10 hours (healthy)` (they came up with the host).
Published ports: `3100` frontend, `8110` identity, `8111` organization, `8112` patient,
`8113` doctor, `8114` scheduling, `8115` appointment, `8116` queuing, `8117` audit, `5433` db.

| Image | Built (`docker image inspect .Created`, host local time) | Age |
|---|---|---|
| `amsdp-identity` | 2026-11-26 22:03 | 6 days |
| `amsdp-organization`, `amsdp-patient`, `amsdp-doctor`, `amsdp-scheduling`, `amsdp-audit` | 2026-11-26 | 6 days |
| `amsdp-appointment` | 2026-11-30 | 2 days |
| `amsdp-queuing` | 2026-11-30 19:50 | 2 days |
| `amsdp-frontend` | 2026-11-30 18:18 | 2 days |
| `postgres` | `postgres:16-alpine`, 2 weeks | — |

`_tools/amsdp_rebuild.sh --check` (read-only) reports only the tree's own uncommitted change
and therefore proposes `queuing` alone — it cannot see the 59 incoming commits.

### 2.4 Database — revision, and a much larger population than the plan assumed

| Fact | Value |
|---|---|
| `alembic_version.version_num` | **`c9a2f4b8d1e7`** — identical to the head of `d506e6b` (`python -m alembic heads` on Windows) → **no migration is outstanding** |
| Database | `amsdp` (23 MB), PostgreSQL 16 in `amsdp-db-1` |
| Organisations / branches | **421 / 265** |
| Doctors / patients / staff | **601 / 2 963 / 1 725** |
| Appointments / queue entries | **642 / 12** |
| Account roles | `assistant` 274 · `branch_admin` 112 · `doctor` 228 · `org_admin` 383 · `receptionist` 689 · `super_admin` 39 |

**The database is not a clean demo database.** It holds hundreds of leftover *test* tenants
(`last_org_*`, `r1-br-2-*`, `sq3-*`, `xb-br*`, …) written by suites that ran against `amsdp`.
Nothing in this proposal deletes them (`.clinerules` §13.5 forbids unapproved destruction),
but it explains the gap between the totals above and the demo tenant below, and it is a reason
to scope every acceptance query to `demo-org-001`.

The demo tenant itself:

| Measure (`demo-org-001`, code `UPH-001`, "Uposhak Hospital") | Value |
|---|---|
| Branches | **2** — `demo-br-001` *Main Branch*, `demo-br-002` **"Gulshan Clinic"** |
| Doctors | 10 (`demo-dr-001` … `demo-dr-010`) |
| Patients | 30 |
| Staff accounts | **6** (one per role: `admin`, `org_admin`, `br_admin`, `receptionist`, `doctor`, `assistant`) |
| Schedules / staff-doctor assignments | 10 / 2 |
| Appointments in the tenant | 48, of which **38 carry `created_by='demo-seed'`** |
| Queue rows (`added_by='demo-seed'`) | 8 (12 exist in the whole database) |
| Queue coverage | latest queued date **2026-12-03**, **0 rows for today** → the board is empty for a demo held today |
| Orphan appointments (no doctor row) | 0 |

**`--refresh-identity` evidence.** The tenant's second branch is *Gulshan Clinic* while
`seed_demo.py` names it **Dhanmondi Branch**; `_seed_branch` leaves an existing branch
untouched, so only `--refresh-identity` renames it. That is the concrete reason the flag is
**required** here, not merely available.

### 2.5 Disk, backup destination, public URL

| Fact | Value |
|---|---|
| `/home` | 938 GB total, **469 GB available** |
| Backup destination | `/home/shomonrobie/amsdp/backups/` — gitignored (`/backups/`, `.gitignore:51`), so a pull never conflicts with it |
| Existing dumps | 4, latest `amsdp_2026-11-30_194232.sql.gz` (**1.7 MB**, taken before the `c9a2f4b8d1e7` migration) |
| Backup tool | `_tools/pg_backup.sh` — `pg_dump` **inside** the container, gzip |
| Public base URL | `AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100` in the host `.env` |
| Host Python for the seed | `/home/shomonrobie/amsdp/.venv/bin/python` — **3.14.4**, `psycopg2 2.9.13`, `sqlalchemy 2.1.8`, `bcrypt` importable |

### 2.6 Host `.env` — key names only, never values
`POSTGRES_PASSWORD`, `AMSDP_PUBLIC_BASE_URL`, and **six per-account** demo-password keys (the
historical accounts). **`AMSDP_DEMO_PASSWORD` is absent (FAIL)**; `AMSDP_ENV`,
`AMSDP_DATABASE_URL`, `AMSDP_DB_HOST/PORT/NAME` are unset. The application processes do not
read `.env`, so the seed's target comes from `common/database.py`'s defaults composed with
`POSTGRES_PASSWORD`; with `.env` sourced, the resolved target will be
`postgresql://amsdp@127.0.0.1:5433/amsdp`. `common/test_safety.py` does not exist in the host
checkout yet — it arrives with the pull — so that string is **derived from source here and
re-asserted in P2** before anything is written.

---

## 3. Review of `AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` — six steps, seven defects

| Plan step | Plan assumes | Verified reality | Verdict |
|---|---|---|---|
| 1. Read-only baseline | one branch, 10 doctors, **40** patients, 6 staff | 2 branches, 10 doctors, **30** patients, 6 staff, 48 appointments (38 seeded), 8 seeded queue rows, **0 for today** | **partly wrong** — §3 of the plan was never measured on this database |
| 2. Backup | `_tools/pg_backup.sh`, record `sha256sum` | tool present, destination gitignored, 469 GB free, last dump 2026-11-30 | **sound** |
| 3. Deploy | `git fetch --all`, `git pull --ff-only`, "expect no local modifications" | **`git fetch` cannot authenticate** (publickey denied, exit 128); there **is** one local modification (`slip.py`) and two untracked documents | **fails as written** — D-P1, D-P2 |
| 4. Seed with the three keys | keys `MODE/TARGET/CONFIRM`, password already configured | keys fine, **but `.env` must be sourced for `POSTGRES_PASSWORD`**, and the shared password key is **absent** | **fails as written** — D-P3, D-P4 |
| 5. `--report` + `verify_demo_login.sh` | both exist and pass | the host's `verify_demo_login.sh` is the **old single-branch** copy (Nov 15); the pull replaces it | **sound, but only after step 3** |
| 6. Record | register + index revision | nothing recorded from this session yet | **sound** |

### Defects, in the order they would bite

* **D-P1 — the host cannot fetch.** The remote is SSH and the host's key is not registered with
  GitHub, so the plan's transport step cannot succeed. Fix: transfer the commits as a **git
  bundle** (§5 P1–P3). No host key is added, no remote is rewritten, no history rewritten.
* **D-P2 — the local `slip.py` edit blocks a fast-forward.** It is provably identical to the
  incoming blob, so it is preserved as a patch and the file is restored — a reviewed
  `git checkout -- backend/queuing/slip.py` of **one named file**. `reset --hard`, `clean -fd`,
  `stash` and `checkout .` remain forbidden (`.clinerules` §9) and none is used.
* **D-P3 — `.env` is not in the process environment.** The plan's command block sets only the
  three test-safety keys; without `POSTGRES_PASSWORD`, the composed DSN carries no password and
  the target string no longer matches the pin. Fix: `set -a; . ./.env; set +a` first.
* **D-P4 — the shared password key is missing (FAIL).** With `AMSDP_DEMO_PASSWORD` absent the
  run aborts *inside* `_seed_staff`, after the session opened and after each pre-existing
  account was committed; and with six per-account overrides present, those six would be
  re-hashed to *their* values, not the specified one. **This is the blocking precondition** →
  approval **D-4**.
* **D-P5 — the plan understates the rebuild.** The 59 commits change
  `backend/common/models.py`, `backend/appointment/main.py`,
  `backend/queuing/{announcements,priority,slip}.py` and
  `backend/organization/doctor_name_announcement.py`. `backend/common/` is copied into **all
  eight** backend images, so eight services must be rebuilt — not `queuing` alone, which is what
  `amsdp_rebuild.sh --check` suggests because it only sees uncommitted work. No frontend code
  changed (only its tests), so the frontend image is not rebuilt. `docker-compose.yml` is
  unchanged; only `docker-compose.demo.yml` and `.env.example` moved.
* **D-P6 — the plan's rollback names a tool that restores into a *test* database.**
  `_tools/pg_restore_test.sh` deliberately restores into `amsdp_restore_test` and never touches
  `amsdp`. Rolling `amsdp` itself back is a different, more invasive act needing its own
  approval. §7 states both paths, and which one is honest to call a rollback.
* **D-P7 — the plan does not mention the hundreds of test tenants** already in `amsdp`. Every
  acceptance query must filter to `demo-org-001`, or the numbers will look wrong and be blamed
  on the seed.

---

## 4. The eight questions, answered

1. **Checkout divergence.** `hackathon-mvp` @ `ed7239f`, **59 commits behind** `d506e6b`; the
   local `origin/hackathon-mvp` ref is stale at the same commit, so even a working `git pull`
   would need a `fetch` first — and the host cannot fetch at all (D-P1).
2. **Uncommitted / untracked host files.** One modified tracked file (`backend/queuing/slip.py`,
   hash-identical to the incoming blob) and two untracked documents, neither present in the
   incoming tree. Preservation plan: §5 P2.
3. **Database revision compatibility.** `alembic_version` = `c9a2f4b8d1e7` = the head of
   `d506e6b`. **No migration is required**, and `alembic upgrade head` must be a no-op — a
   non-no-op means stop and report, not continue.
4. **Existing synthetic demo records.** The tenant holds 2 branches, 10 doctors, 30 patients,
   6 staff, 48 appointments and 8 seeded queue rows from the *old* seed. Nothing is deleted;
   the refresh adds to them (guide §12.7).
5. **`--refresh-identity` effects.** Required. It rewrites only *identity* fields on rows the
   seed already owns — organisation name/code, branch names/addresses/phones, staff display
   names/locales/mobiles, doctor columns, patient demographics — **adds nothing, deletes
   nothing**, and commits once at the end. Evidence it is needed: `demo-br-002` is still
   "Gulshan Clinic", not "Dhanmondi Branch".
6. **Seed repeatability.** Ensure-shaped: branches, doctors, staff, patients, schedules,
   appointments and queue rows are looked up before insert, so a second run prints "already
   exists, skipping" and adds nothing. Roles are never rewritten (that is an administrator's
   decision, not a re-seed's); branch and doctor scope are re-applied only while the row is
   still one of the seed's own; each pre-existing account's hash is refreshed from the
   environment, which is what makes a rotation take effect.
7. **Protection safeguards.** `test_safety.require("seed")` refuses unless
   `AMSDP_TEST_MODE=seed`, `AMSDP_TEST_TARGET` equals the resolved DSN (`describe()` strips
   driver and password, so the pin is `postgresql://amsdp@127.0.0.1:5433/amsdp`), and
   `AMSDP_TEST_CONFIRM` equals the database name — three keys, the database named twice. It
   refuses `AMSDP_ENV=production` outright; the deleting path (`--reset`) additionally refuses
   protected database names and needs `AMSDP_ALLOW_DESTRUCTIVE_SEED`. A refusal is an error with
   a non-zero exit, never a skip.
8. **What no step may do.** No `--reset`, no `DROP`, no `compose down -v`, no password change,
   no edit to an owner-controlled document. None appears below.

---

## 5. Deployment proposal — eleven steps, in order, gated

> **Nothing here has been run.** Each block is a proposal. P1–P5 and P7 need **D-5**; P6 (the
> host `.env`) needs **D-4**; P8 (the seed) needs **D-6**; P11 needs **D-7**. P0, P9 and P10 are
> read-only apart from the log file P8 writes.

### P0 — freeze and record the "before" state (read-only, repeatable)

```bash
cd /home/shomonrobie/amsdp
date -Is; git rev-parse HEAD; git status --porcelain
docker compose -p amsdp -f docker-compose.yml ps --format '{{.Name}} {{.Image}} {{.Status}}'
docker exec amsdp-db-1 psql -U amsdp -d amsdp -t -A -c \
  "select version_num from alembic_version"
```

### P1 — transfer the 59 commits without GitHub (the host cannot fetch)

On the **Windows** workstation:

```powershell
cd E:\amsdp
git bundle create E:\Temp\amsdp-ed7239f-d506e6b.bundle ed7239f..hackathon-mvp
git bundle verify E:\Temp\amsdp-ed7239f-d506e6b.bundle
scp E:\Temp\amsdp-ed7239f-d506e6b.bundle shomonrobie@192.168.68.108:/tmp/
```

The bundle carries exactly the range `ed7239f..hackathon-mvp` and declares `ed7239f` as its
prerequisite — a commit the host already has. Nothing is pushed anywhere.

> **Tip note (added after this proposal was published).** The proposal was written against
> `d506e6b`, and its own documents were then committed on top of it — `6019b1a` and later. Those
> are **documentation-only** commits with no executable change. So use `ed7239f..hackathon-mvp`
> rather than a literal `d506e6b`, and expect **60 or more** commits. Every conclusion above holds
> unchanged: the same `backend/` files are touched by the code commits, `frontend/` still changes
> only in tests, `alembic_version` is still head, and A1's expected SHA is whichever tip the bundle
> carried — record it in P0, before the merge, rather than hard-coding a value from this page.

### P2 — preserve the host's local files (before touching the tree)

```bash
mkdir -p /home/shomonrobie/amsdp_preserve
cd /home/shomonrobie/amsdp
git diff -- backend/queuing/slip.py > /home/shomonrobie/amsdp_preserve/slip.py.2026-12-02.patch
cp -p backend/queuing/slip.py /home/shomonrobie/amsdp_preserve/slip.py.2026-12-02
cp -p docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md \
      docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md \
      /home/shomonrobie/amsdp_preserve/ 2>/dev/null
# prove the local edit adds nothing the target lacks (both must print the same hash)
git hash-object backend/queuing/slip.py
git rev-parse ed7239f:backend/queuing/slip.py   # after the fetch, also d506e6b:backend/queuing/slip.py
```

### P3 — fast-forward to `d506e6b`

```bash
cd /home/shomonrobie/amsdp
git fetch /tmp/amsdp-ed7239f-d506e6b.bundle hackathon-mvp
git rev-parse FETCH_HEAD                      # must be d506e6b6d05…
git checkout -- backend/queuing/slip.py       # ONLY after P2's hashes match; one named file
git merge --ff-only FETCH_HEAD
git rev-parse HEAD                            # d506e6b6d05244bc1eab1fcedd8f630ae1edbbce
git status --porcelain                        # only the two untracked docs remain
```

If `git merge --ff-only` refuses for any reason other than `slip.py`, **stop** — do not
`rebase`, `reset` or `stash`. Report it.

### P4 — backup before any write (approval D-5)

```bash
cd /home/shomonrobie/amsdp
_tools/pg_backup.sh                    # writes backups/amsdp_<ts>.sql.gz, inside the container
ls -lht backups | head -3
sha256sum backups/amsdp_<ts>.sql.gz    # record the hash in the register
gzip -t backups/amsdp_<ts>.sql.gz && echo "dump is readable"
```

The dump must be taken **after** P3 and **before** P8. A dump taken before the pull would
restore code-incompatible data if the schema had moved — it has not, but the ordering is free.

### P5 — prove no migration is needed (read-only)

```bash
cd /home/shomonrobie/amsdp/backend
../.venv/bin/python -m alembic -c alembic.ini current   # c9a2f4b8d1e7 (head)
../.venv/bin/python -m alembic -c alembic.ini upgrade head   # must print nothing
```

`alembic.ini` on the host previously failed with *No `script_location` key found* when invoked
from the repository root — run it from `backend/`, as above, or pass
`-c backend/alembic.ini` with the right working directory. **No schema change is executed by
this proposal**; `upgrade head` is included only to prove it is a no-op.

### P6 — correct the demo password configuration (approval D-4, `.env` only, gitignored)

```bash
cd /home/shomonrobie/amsdp
cp -p .env /home/shomonrobie/amsdp_preserve/env.2026-12-02.bak
# edit .env, in place, on the host:
#   AMSDP_DEMO_PASSWORD=<the Product Owner's specified demonstration password>
#   delete or comment the six AMSDP_DEMO_PASSWORD_<USERNAME> overrides
# then, without printing any value:
grep -c '^AMSDP_DEMO_PASSWORD=' .env                       # expect 1
grep -c '^AMSDP_DEMO_PASSWORD_' .env                       # expect 0
```

This is a **configuration** change, not a rotation: nothing authenticates against these values
until P8 re-hashes the accounts. Reverting is `cp` of the backup — which is why it is taken
first. No value is echoed, logged or committed.

### P7 — rebuild the eight backend images and recreate them (approval D-5)

```bash
cd /home/shomonrobie/amsdp
_tools/amsdp_rebuild.sh --check          # after the merge: expect eight backends, not queuing alone
_tools/amsdp_rebuild.sh identity organization patient doctor scheduling appointment queuing audit
```

Expected: `backend/common/` changed ⇒ all eight backends rebuild; each waits for
`/health/ready` before the next. `frontend` is not rebuilt (its code did not change) and
`db` is untouched. The script never runs `down`, never removes a volume, never re-seeds and
never prints a secret.

### P8 — run the seed with identity refresh (approval D-6 — writes to `amsdp`)

```bash
cd /home/shomonrobie/amsdp
set -a; . ./.env; set +a                       # POSTGRES_PASSWORD and AMSDP_DEMO_PASSWORD
cd backend
export AMSDP_TEST_MODE=seed
export AMSDP_TEST_TARGET=postgresql://amsdp@127.0.0.1:5433/amsdp
export AMSDP_TEST_CONFIRM=amsdp
../.venv/bin/python -c "import sys; sys.path.insert(0,'.'); from common import test_safety; print(test_safety.resolve()['target'])"
../.venv/bin/python seed/seed_demo.py --refresh-identity 2>&1 | tee /home/shomonrobie/amsdp_seed_2026-12-02.log
```

The `resolve()` line must print exactly `postgresql://amsdp@127.0.0.1:5433/amsdp` before the
seed is allowed to run; if it prints anything else, **stop** — the three keys would be pinning a
different database. The seed prints the confirmed target, then one line per created account,
then `Seed complete.` and `Identity refresh complete: N row(s) updated, none added or removed.`

### P9 — acceptance reads (read-only, on the host)

```bash
cd /home/shomonrobie/amsdp
set -a; . ./.env; set +a
./.venv/bin/python backend/seed/seed_demo.py --report     # counts, coverage, integrity: writes nothing
_tools/verify_demo_login.sh                               # 29 × OK, never prints a secret
```

`--report` needs no test-safety keys; `verify_demo_login.sh` signs in every account through the
same endpoint the browser uses and reports `OK`/`FAIL` with role and HTTP status.


### P10 — browser smoke (the only step that proves behaviour, not code)

The Product Owner, in a browser: sign in as `admin`, `br_admin`, `receptionist`, `doctor`,
`dr_rezaul`; open the queue board for today; open the branch switcher; check `/orgs` lists five
branches for `org_admin`. Record what was seen, or that it was not seen.

### P11 — record

Register §68 and Docs Index Revision 109 record the commit, the dump's `sha256`, the migration
no-op, the seed log, the report output and the login results — or record that a step was not run.
Nothing is called VERIFIED that a second artefact did not confirm.

---

## 6. What the seed will add or update, and what it will not touch

| Object | Effect | Evidence |
|---|---|---|
| Organisation `demo-org-001` | **unchanged** by default; name/code refreshed only under `--refresh-identity` | `_seed_org` is ensure-shaped; `refresh_identity` sets only differing identity fields |
| Branches | adds `demo-br-hq`, `demo-br-003`, `demo-br-004`; `demo-br-001` left as is; `demo-br-002` **renamed** to Dhanmondi Branch only with `--refresh-identity` | only `demo-br-001`, `demo-br-002` exist today |
| Floors, departments, rooms, displays, specialties, symptoms, token numbering | added where missing; existing rows kept | ensure-shaped lookups |
| Doctors | **+4** (`demo-dr-011` … `demo-dr-014`); the existing 10 kept; cross-branch link added for `demo-dr-006` | tenant has 10 of 14 today |
| Staff accounts | **+23**; the six historical ones get their hash refreshed from `.env`, plus branch/doctor scope re-applied | tenant has 6 of 29 today |
| `staff_doctor_assignments` | one active row per doctor/assistant account, added where missing | 2 today, 18 in the dataset |
| Patients | **+30** (30 → 60), matched by mobile number so no duplicates | the existing 30 are the seed's own |
| Schedules | extended to the full 14-doctor, 97-day plan | 10 schedules today |
| Appointments | added for the new window; existing rows pruned only when they are the seed's own and outside the plan | guide §12.7; the seed never deletes a row it did not create |
| Queue rows | rebuilt for the demo week, **including today** | 0 rows for today right now |
| `audit_events` | append-only; the seed never deletes or rewrites one | `.clinerules` §3 |
| The other **420 organisations**, 263 branches, 591 doctors, 2 933 patients, 1 719 staff accounts and 594 appointments | **untouched** | every write path is scoped by `DEMO_ORG["id"]` or a demo row id |

## 7. Backup and rollback — stated honestly

**Backup (mandatory, P4).** `_tools/pg_backup.sh` → `backups/amsdp_<ts>.sql.gz`, plus
`sha256sum` and `gzip -t`. 469 GB free; such a dump is a couple of megabytes.

**Rollback, code (cheap, reversible, always available).**

```bash
cd /home/shomonrobie/amsdp
git checkout ed7239f            # detached HEAD at the previous commit; no history rewrite
_tools/amsdp_rebuild.sh --all   # rebuild from that tree
git checkout hackathon-mvp      # back to the branch when satisfied
```

**Rollback, data (expensive, and not what the plan implies).**

| Option | What it does | Honest label |
|---|---|---|
| `_tools/pg_restore_test.sh backups/amsdp_<ts>.sql.gz` | restores into `amsdp_restore_test`, verifies, drops it | **a rehearsal, not a rollback** — `amsdp` is untouched |
| restore `amsdp` from the dump | recreate `amsdp` in the container and replay the dump | a real rollback, **destructive, needs its own approval (D-8, `.clinerules` §13.5)**, and a snapshot: every write since P4 is lost |
| selective undo | delete exactly the rows this run created | surgical, but it appends deletions for patients that never left — **not recommended** |

Because the seed only *adds* and never removes, the honest first line of defence is:
**the refresh is additive, so "rollback" is usually "stop using the new logins"**, not a
restore. A restore is needed only if a write is wrong, and then only with D-8.

## 8. Post-deployment acceptance checks

| # | Check | Passes when |
|---|---|---|
| A1 | `git rev-parse HEAD` | the SHA the bundle carried — `d506e6b…` as measured, or `6019b1a…` if the bundle was cut after this proposal's own documents were published (§5 P1 note). Read it in P0, do not hard-code |
| A2 | `git status --porcelain` | only the two preserved untracked documents |
| A3 | `alembic current` / `upgrade head` | `c9a2f4b8d1e7`, and `upgrade` prints nothing |
| A4 | `docker compose ps` | 10/10 `healthy`, eight backend images rebuilt after P7 |
| A5 | `seed_demo.py --report` on the host | 1 organisation · 5 branches · 29 staff · 18 assignments · 14 doctors · 60 patients · 97-day window · every integrity and duplicate check 0 |
| A6 | `verify_demo_login.sh` | **29 × OK**, 0 FAIL |
| A7 | Scoped SQL counts for `demo-org-001` | 1 organisation, 5 branches, 29 staff, 14 doctors, 60 patients, ≥ 27 queue rows today |
| A8 | A second seed run | adds nothing — repeatability proved, not assumed |
| A9 | `/health/ready` on eight backends, frontend `200` | after recreation |
| A10 | Browser (owner) | five logins across roles, today's board populated, `/orgs` shows five branches |

## 9. Approvals still required

| ID | Approval | Why it cannot be assumed | If refused |
|---|---|---|---|
| **D-4** | Write the specified shared password into the host `.env` and retire the six per-account overrides | It changes what the live demo accounts accept at P8, and the owner said "do not change any password yet" | The deployment cannot proceed: the 23 new accounts abort the seed |
| **D-5** | Transfer and fast-forward the checkout, restore `slip.py`, take the backup, rebuild and recreate the eight backends | It changes the running system and its images | Nothing on the host changes |
| **D-6** | Run `seed_demo.py --refresh-identity` against `amsdp` | **It writes to the live demo database** | Code updated, dataset unchanged (no HQ, 2 branches, 6 logins, empty board today) |
| **D-7** | Record the execution in register §68 and Docs Index Revision 109 | Publication of the result | Evidence stays unrecorded |
| **D-8** | Only if something must be undone at data level: restore `amsdp` from a dump | Destructive; `.clinerules` §13.5 | Use the additive reality instead (§7) |

## 10. What this document does not claim

* It does not claim the host was updated: **it was not**.
* It does not claim the new dataset exists on PostgreSQL: the numbers in §2 are the *old*
  dataset, measured; the multi-branch dataset has never been written to `amsdp`.
* It does not claim `verify_demo_login.sh` passes 29 accounts today: the host's copy is the old
  single-branch script and the 23 new accounts do not exist yet.
* It does not call any acceptance check VERIFIED in advance. A1–A10 are checks, not results.
* It does not restate the demonstration password, and no value from `.env` appears in this file.






