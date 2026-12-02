# AMSDP — Demo Data Refresh and Deployment Plan (V1.0)

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-02 |
| **Status** | **Plan only — nothing in this document has been executed.** Every step that touches the Ubuntu host or the `amsdp` database needs the Product Owner's explicit approval |
| **Companion** | `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` (what the dataset contains) |
| **Work package** | Multi-branch Bangladeshi demo dataset; see `docs/implementation/AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md` |

The code and the dataset are complete and tested on an isolated SQLite scratch
database. Deploying them to the demonstration host is a **separate, owner-approved
act** (the implementation instruction §9 says so explicitly, and `.clinerules` §13.5
and §14.3 keep database writes outside a code work package). This document is the
plan the owner can approve, amend or refuse.

---

## 1. What is being changed, and what is not

| Item | Change | Touches the live database? |
|---|---|---|
| `backend/seed/seed_demo.py` | Dataset extended to one organisation with a head office and four operating branches, 29 logins, 14 doctors, 60 patients, a 97-day appointment window and a per-doctor queue | No (code only) |
| `backend/seed/demo_dataset_report.py` | New read-only report (`--report`) | No |
| `backend/seed/demo_scratch_selfcheck.py` | New throwaway-database self-check | No |
| `backend/tests/test_demo_*` | New/extended tests | No |
| `.env.example`, `_tools/verify_demo_login.sh` | Shared demo password documented; the verifier signs in every seeded account | No |
| Docs | This guide, this plan, the implementation report, the Docs Index, the register | No |
| **Deployment** | `git pull`, container state, `seed_demo.py` run against `amsdp` | **Yes — not yet done** |

**No schema migration is included.** The dataset uses existing tables only; the
head-office marker and the token prefixes live in existing `config` JSON columns.
`alembic_version` must therefore be unchanged by this work package (it is
`c9a2f4b8d1e7` at the revision this plan was written against — confirm with the
read-only query in step 1).

---

## 2. Preconditions

1. The Product Owner has approved a write to the demonstration database.
2. The Windows workstation's `hackathon-mvp` has been pushed and CI is green for the
   commit being deployed (see the implementation report for the SHA and run id).
3. `POSTGRES_PASSWORD` and `AMSDP_DEMO_PASSWORD` are present in the host's gitignored
   `.env`. The seed refuses to run if the password is missing, a placeholder, or
   shorter than 8 characters.
4. The host holds no uncommitted work that the pull would disturb.

---

## 3. What the host currently holds (measured, read-only)

Recorded during the pre-work verification of this package:

* `amsdp` holds the **previous** demo dataset: one organisation, **two** branches,
  10 doctors, 40 patients, six staff accounts, and appointments only for the days
  around the seed date.
* All six historical accounts authenticate; some display names and one branch name
  are from the older seed revision.
* The host repository is **behind** the current `hackathon-mvp`.

These were read with `SELECT` only; nothing was written.

---

## 4. The refresh procedure (to be executed only after approval)

Every command below is run **on the Ubuntu host**, in `/home/shomonrobie/amsdp`,
after sourcing the gitignored `.env`. No password is printed by any step.

### Step 1 — record the "before" state (read-only)

```bash
docker compose exec db psql -U amsdp -d amsdp -c \
  "select version_num from alembic_version;"
docker compose exec db psql -U amsdp -d amsdp -c \
  "select count(*) from branches; select count(*) from doctors;\
   select count(*) from patients; select count(*) from staff_users;\
   select count(*) from appointments;"
```

### Step 2 — take a backup before writing

```bash
_tools/pg_backup.sh        # writes a dump under the documented backup location
```

A backup is the only rollback that restores the *previous data*; the seed itself is
additive and never rewinds (guide §12.7).

### Step 3 — deploy the commit

```bash
git fetch origin
git log --oneline -1 origin/hackathon-mvp     # expect the SHA named in the report
git status --short                            # expect no local modifications
git pull --ff-only origin hackathon-mvp
```

Rebuild the containers only if the owner also wants the other commits in this range
running; the seed script itself runs from the host checkout and needs no rebuild.

### Step 4 — run the seed against `amsdp`

```bash
cd backend
AMSDP_TEST_MODE=seed \
AMSDP_TEST_TARGET="postgresql://amsdp@127.0.0.1:5433/amsdp" \
AMSDP_TEST_CONFIRM=amsdp \
../.venv/bin/python seed/seed_demo.py
```

* The three keys name the database twice; without them the seed exits before opening
  a session.
* The run adds: 1 head-office branch, 2 operating branches, 4 doctors, 20 patients,
  23 staff accounts, 15 schedules (including a second branch for the two-branch
  doctor), roughly 1 700 appointments and ~45 queue rows. It re-hashes all 29
  credentials from `.env`.
* **Existing rows are kept**: the two old branches keep their ids and their names and
  addresses still match, and the six historical accounts are updated in place (the
  branch of `admin`/`org_admin` moves to the head office; doctor scope is added to
  the assistant).
* `--refresh-identity` is **not** part of the base step. Run it separately if the
  owner wants the descriptive refresh for pre-existing rows:
  `../.venv/bin/python seed/seed_demo.py --refresh-identity`

### Step 5 — verify, in this order

```bash
cd backend
../.venv/bin/python seed/seed_demo.py --report          # counts, coverage, integrity
cd ..
_tools/verify_demo_login.sh                             # every account, HTTP 200 + role
```

Acceptance for the refresh:

| Check | Expected |
|---|---|
| `branches` | 5 (1 head office + 4 operating) |
| `staff_users` | 29, all `active` |
| `doctors` | 14 |
| `patients` | 60 |
| `appointments` | ~1 700 across ≥90 distinct days |
| `queue_entries` | ~45, ≥1 per doctor, all six states today |
| Report integrity block | every line `0` |
| Report duplicate block | every line `0` |
| `verify_demo_login.sh` | `All 29 demo accounts signed in through …`, exit 0 |

### Step 6 — record the outcome

Append the run's numbers, the commit SHA and the time to
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` as the next section, and
update the Docs Index revision. A refresh that is not recorded did not happen
(`.clinerules` §7).

---

## 5. Rollback

| Situation | Action |
|---|---|
| Seed fails before commit | Nothing is written (one transaction); fix and re-run |
| Seed succeeds but a count is wrong | Restore the step-2 dump with the documented restore procedure, retargeted to `amsdp` with owner approval |
| A presenter needs the old six-account board | The old accounts still exist and still authenticate; only the dataset around them is larger |

`seed_demo.py --reset` is **not** a rollback: it is refused for `amsdp_demo` by name,
requires `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` for `amsdp`, and deletes operational rows.
It is not part of this plan.

---

## 6. Risks and their mitigations

| Risk | Mitigation |
|---|---|
| The seed writes ~1 700 rows; the run takes minutes | Run outside a demonstration window; the run is one transaction |
| Rotating the demo password invalidates open browser sessions | Expected: everyone signs in again after the refresh |
| A second run the same day duplicates rows | Proven not to: the self-check and the scratch tests assert zero new rows |
| Someone runs the seed against the wrong database | Three-key guard; `amsdp_demo` protected against reset; the plan names the database twice |
| The host's checkout has local edits | Step 3 inspects `git status` before pulling; the owner decides |

---

## 7. Approval requested

| Decision | What it authorises |
|---|---|
| **D-1** | Deploy the commit to the Ubuntu host and run `seed_demo.py` against `amsdp` (steps 1–6) |
| **D-2** | Whether `--refresh-identity` is included in that run |
| **D-3** | Reconciling `docs/demo/AMSDP_Demo_Credentials_V1.0.md` with this guide (owner-controlled document; guide §12.8) |

Until D-1 is given, the live demonstration environment remains exactly as it is.
