# AMSDP — Multi-Branch Demo Deployment: Execution Record V1.0

**Date:** 2026-12-03 (host clock, Asia/Dhaka) · **Host:** Ubuntu PC `192.168.68.108`, repository of record
`/home/shomonrobie/amsdp` · **Workstation:** Windows PC `E:\amsdp` (the only contributor, `.clinerules` §14).

**Status: EXECUTED and VERIFIED, except the human browser walk-through (P10).** Approvals **D-4** (shared demo
password), **D-5** (bundle transport, fast-forward, backup, eight-image rebuild), **D-6** (seed with
`--refresh-identity`) and **D-7** (this record) were granted by the Product Owner in the instruction of
2026-12-03. **D-8** (a live restore of `amsdp`) was **not** used and **not** needed: no restore was performed.

This document is the evidence for the deployment proposed in
`docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` (whose §5 steps P0–P11 this run follows,
with the deviations in §10 below). It supersedes nothing: the proposal remains the plan, this is the record of
executing it.

---

## 1. What ran, in order

| Step | Act | Result |
|---|---|---|
| P0 | Freeze the packaged tip | `d47f1a4` (later `6a7772d`, `f50e48d` — see §8.2), bundling `ed7239f..hackathon-mvp` by name |
| P1 | Create, verify, transfer a git bundle | 3 bundles, SHA-256 compared on both machines (§3.1) |
| P2 | Preserve the host's dirty and untracked files | `/home/shomonrobie/amsdp-preserved/20261202T183402Z/` (§3.2) |
| P3 | Fetch, prove the target, fast-forward only | `ed7239f` → `d47f1a4` → `6a7772d` → `f50e48d`, every step fast-forward (§3.3) |
| P4 | Back up the database and verify the backup | 1.7 MB dump, `gzip -t` OK, SHA-256 recorded (§4) |
| P5 | Prove a migration is or is not needed | **Not needed**: `alembic_version` = the single head before and after (§5) |
| P6 | Configure the shared demo password (D-4) | One `AMSDP_DEMO_PASSWORD`, six legacy overrides retired (§7) |
| P7 | Rebuild the eight backend images (D-5) | 8 rebuilt + recreated, 10/10 healthy (§6) |
| P8 | Seed with `--refresh-identity` (D-6) | Two attempts failed and rolled back; the third succeeded (§8) |
| P9 | Read-only acceptance | Counts, report, **29/29 logins** (§9) |
| P10 | Owner browser smoke | **Outstanding — owner action**, guide in §12 |
| P11 | Record (D-7) | This document + register §68 + Docs Index Revision 109 |

---

## 2. Starting state (measured, before any change)

| Item | Value |
|---|---|
| Host `git rev-parse HEAD` | `ed7239f3ddb4ec63fb01fb81d7c52f85c41ee714` — **63 commits** behind the packaged tip |
| Host worktree | 1 modified file (`backend/queuing/slip.py`), 2 untracked documents, 0 stashes |
| `alembic_version` | `c9a2f4b8d1e7` |

---

## 3. Transport, preservation and the fast-forward

### 3.1 The three bundles

The host cannot fetch from GitHub (public-key refused, exit 128), so the commits travelled as git bundles over
`scp`. Each was `git bundle verify`-ed **on the workstation and again on the host** before use, and each was cut
with the previous host tip as its prerequisite, so no commit was transferred twice.

| Bundle | Range | Size | Verified on host |
|---|---|---|---|
| `amsdp_bundle_ed7239f_d47f1a4.bundle` | `ed7239f..hackathon-mvp` (**63** commits) | 516 743 B (SHA-256 `9D3413DA…75A217E`) | contains `d47f1a4`, requires `ed7239f` |
| `amsdp_bundle_d47f1a4_6a7772d.bundle` | `d47f1a4..hackathon-mvp` (1 commit) | 3 082 B | okay, requires `d47f1a4` |
| `amsdp_bundle_6a7772d_f50e48d.bundle` | `6a7772d..hackathon-mvp` (1 commit) | 2 425 B | okay, requires `6a7772d` |

**Parent history checked before every merge.** Fetch read `FETCH_HEAD` = `d47f1a4804a0974dfa4c92c74ab38a80a3e16003`
with parent `f3b0fd2` (the documented previous tip) before the worktree was touched, and every merge used
`git merge --ff-only`. **No history was rewritten, no branch deleted, nothing force-pushed.**

### 3.2 Preservation of the host's own files (P2)

`/home/shomonrobie/amsdp-preserved/20261202T183402Z/`

| File | SHA-256 |
|---|---|
| `slip.py.worktree` (byte copy of the modified file) | `01d3a9b4531416d87429e12d267b84288ba45a9073f7082569fa2c4c822941f2` |
| `slip.py.patch` (`git diff` of that file) | `d2839b531464a37451c155c4bb7cb7a9788a72b4e0a8743520b9d7f2a97265c1` |
| `AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` |
| `AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` |
| `git-status-before.txt` / `head-before.txt` | `0b5bbef5…` / `695ae14f…` |
| `env.bak.20261203T003240` (pre-D-4 `.env`, mode 600) | moved **out of the repository** so it cannot be committed |

Both untracked documents remain untracked and intact in the repository after the merge; the copies are the
belt-and-braces record.

**Correction to the preflight's premise (§10, DV-1).** `backend/queuing/slip.py` was *not* identical to `HEAD`
(`git hash-object` = `e1c194c…`, `HEAD:` = `b6eccdb…`; a real 4-insertion/2-deletion diff). It was identical to the
**incoming tip's** blob: the change is commit `2392b20` ("resolve the queue-scope helper in both launch modes"),
which the host had applied by hand instead of committing it. Patch and byte copy were taken first, then
`git checkout --` restored `HEAD`, then the fast-forward delivered the identical content — after the merge

---

## 4. Database backup (P4) — verified before anything was written

`_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` (the dump runs **inside** the `postgres:16` container, so the
dumper version matches the server).

| Item | Value |
|---|---|
| File | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-003417.sql.gz` |
| Size | 1.7 MB compressed / 8 869 006 B uncompressed |
| SHA-256 | `7a7fd58cb8882c94157c275cc0b64e28514fbb338c38e9df1d6c0fd6d7549696` |
| Integrity | `gzip -t` → **OK** |
| Spot check (the script's own) | `organizations=421`, `patients=2963` — matches §2 |
| Disk | 469 GB free on `/home` |

The dump is `--clean --if-exists` plain SQL: restorable into an **empty or replaced** database, and a restore
**drops and recreates objects**. That is why a restore is a separate approval (**D-8**) and was not run.

---

## 5. Migration decision (P5) — none was required, none was run

| Check | Value |
|---|---|
| `alembic_version` **before** | `c9a2f4b8d1e7` |
| Head of the packaged commit (`alembic heads`, single head) | `c9a2f4b8d1e7` |
| `alembic_version` **after** rebuild and seed | `c9a2f4b8d1e7` |

The 63 commits add one revision file (`c9a2f4b8d1e7_announcement_delivery_entry_set_null.py`) and the database was
**already at that revision**, so head equalled current and **`alembic upgrade` was not executed**. The head was read
from the same commit on the workstation (`alembic heads` → `c9a2f4b8d1e7 (head)`, single head); the Alembic CLI is
installed neither in the runtime images nor in the host venv, so it is not a fallback for this check.

---

## 6. Rebuild (P7) — eight backend images, not the one the script named

`backend/common/` is `COPY`-ed into **all eight** backend images, so a change there invalidates every one. The
running images had been built from `ed7239f`; after the merge all eight were rebuilt **and recreated**.

`_tools/amsdp_rebuild.sh --check` reported *"no service source changed — nothing to rebuild"* **after** the merge: it
diffs the worktree against `HEAD`, and `HEAD` was already the new code. That is the preflight's D-P5 observed
exactly, so the eight services were named explicitly:

```
_tools/amsdp_rebuild.sh identity organization patient doctor scheduling appointment queuing audit
```

| Result | Evidence |
|---|---|
| 8 services built and **recreated** | log `/home/shomonrobie/amsdp-rebuild-20261202T183449Z.log` |
| Readiness | "every service is ready" inside the 240 s timeout |
| Health, 10/10 | `db`, `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`, `frontend` — all `running healthy`, probe `ok` |
| Deployed-code probes | `appointments/list` without a token → **401**; `http://127.0.0.1:3100/appointments` → **200** |


---

## 8. D-6 — the seed and the identity refresh

### 8.1 Command (exactly as the plan specifies)

```
cd /home/shomonrobie/amsdp
set -a; . ./.env; set +a
export AMSDP_DATABASE_URL="postgresql+psycopg2://amsdp:${POSTGRES_PASSWORD}@127.0.0.1:5433/amsdp"
export AMSDP_TEST_MODE=seed
export AMSDP_TEST_TARGET="postgresql://amsdp@127.0.0.1:5433/amsdp"
export AMSDP_TEST_CONFIRM=amsdp
cd backend && ../.venv/bin/python seed/seed_demo.py --refresh-identity
```

The guard was proved **before** the run refused nothing else: `common.test_safety.resolve()` printed
`resolved target : postgresql://amsdp@127.0.0.1:5433/amsdp`, `database: amsdp`, `mode: seed`,
`pinned target matches: True`, `confirmed database matches: True`. The seed then printed
`Seed target confirmed: postgresql://amsdp@127.0.0.1:5433/amsdp` and
`Credentials validated: all 29 demo account(s) usable (checked before any write)`.

### 8.2 Two attempts failed on PostgreSQL, rolled back **completely**, and were fixed

Both were found by running the seed for real, and each fix was committed, tested and delivered by bundle. This is
the whole reason the owner required the seed-safety correction first.

| # | Failure (on the new code) | Root cause | Fix |
|---|---|---|---|
| 1 | `psycopg2 NotNullViolation`: `null value in column "appointment_id" of relation "tracking_tokens"` | Pruning the previous day's seeded appointments made SQLAlchemy null `tracking_tokens.appointment_id`, which is `NOT NULL` with no `ON DELETE` (`appointment_symptoms` has the same shape) | **`6a7772d`** — `_delete_appointment_children()` deletes the appointment-owned tokens and symptom records before the parent. No schema change, no migration |
| 2 | `psycopg2 ForeignKeyViolation`: `queue_entries_appointment_id_fkey` | One queue entry **added by a real staff account** (a demonstration check-in) referenced a stale seeded appointment, so the delete was refused | **`f50e48d`** — the seed now **keeps and reports** any stale seeded appointment that a queue entry it did not create still references. It destroys nothing |

**Both failures left the database exactly as it was** — the safety correction measured, not asserted:

| After each failed run | organisations | branches | doctors | patients | staff | appointments | queue rows |
|---|---|---|---|---|---|---|---|
| `demo-org-001` | 1 | 3 | 10 | 30 | 6 | 48 | 9 |

Those are the §2 pre-seed figures, unchanged, twice. The third attempt then succeeded:

| Line from the seed's own log (`/home/shomonrobie/amsdp-seed-20261202T184308Z.log`) | Meaning |
|---|---|
| `Credentials validated: all 29 demo account(s) usable` | D-4 gate passed before any write |
| `Appointments: 1 stale demo row(s) kept` | the staff check-in's appointment, protected (§8.2 #2) |

---

## 9. Acceptance (P9) — read-only

### 9.1 Counts, demo tenant only (`organization_id = 'demo-org-001'`)

| Entity | Before | After | Note |
|---|---|---|---|
| Organisations | 1 | 1 | — |
| Branches | 3 | 6 | +`demo-br-003` (Uttara), +`demo-br-004` (Chattogram), +`demo-br-hq` (Head Office); `demo-br-002` renamed **Dhanmondi Branch** |
| Doctors | 10 | 14 | +`demo-dr-011…014` |
| Patients | 30 | 60 | the Bangladeshi dataset |
| Staff users | 6 | **29** | the six originals kept, 23 created |
| Appointments | 48 | **1 789** | 1 778 from the plan + 1 protected + 10 staff-booked |
| Queue rows | 9 | 48 | **23 for today** (2026-12-03) |
| Tracking tokens on seeded appointments | 1 | 1 | the protected appointment's token |

### 9.2 Whole-database totals — the "nothing else moved" check

| Entity | Before | After | Δ | Explained by |
|---|---|---|---|---|
| Organisations | 421 | **421** | 0 | no other tenant touched |
| Branches | 265 | 268 | +3 | the demo tenant only |
| Doctors | 601 | 605 | +4 | the demo tenant only |
| Patients | 2 963 | 2 993 | +30 | the demo tenant only |
| Staff users | 1 725 | 1 748 | +23 | the demo tenant only |
| Appointments | — | 2 383 | — | 1 789 demo + 594 in the other 420 tenants |
| Queue rows | — | 51 | — | 48 demo + 3 elsewhere |

### 9.3 The seed's own dataset report (`seed_demo.py --report`)

Per-branch and per-doctor coverage is complete: every one of the 14 doctors has patients, queue rows and
appointments (e.g. *Dr. Kamal Hossain* 339 appointments, 6 today, 30 ahead; *Dr. Nurul Absar* 102, 6 today, 7
ahead). Queue rows for today: 23 — `waiting 6, called 5, in_consultation 5, completed 5, skipped 1, cancelled 1`
(2 walk-ins).

Eight of the report's ten checks are **empty**. The two that are not are **pre-existing data the seed deliberately
preserves**, and both were traced row by row:

| Check | Count | What they are |
|---|---|---|
| `appointments_outside_schedule` | 10 | **all ten** were booked by real staff accounts (`created_by` = staff UUIDs `0bc1ae3e…`, `dc7e1fc2…`, `d886da86…`) on 2026-11-16/18, i.e. outside the seeded schedule. The seed cannot and must not delete them |
| `appointment_serials` | 3 | each duplicate group is **one staff booking colliding with one seeded appointment** on 2026-11-16 (`demo-dr-001` serials 1 and 2, `demo-dr-002` serial 2) — the manual booking flow reused a serial the seed had assigned |
| `appointments_wrong_branch`, `queue_without_appointment`, `queue_mismatched_appointment` | 0 | — |
| `staff_usernames`, `staff_mobiles`, `patient_mobiles`, `appointment_tokens`, `queue_tokens`, `queue_positions` | 0 | — |

### 9.4 Login verification — 29 of 29

`_tools/verify_demo_login.sh` asks the **same endpoint the browser uses**
(`http://localhost:3100/api/v1/staff/login`) for every account in the seed's own `DEMO_STAFF` list. Output line by

---

## 10. Deviations, and what was learned

| # | Deviation | Action taken |
|---|---|---|
| DV-1 | The proposal said the host's `slip.py` was hash-identical to `HEAD`, which would have made `git checkout --` a no-op. It was identical to the **incoming tip** instead (§3.2) | Preserved the byte copy and patch **before** anything, then proved the post-merge blob equals the preserved copy. The step order was right; the premise was wrong, and this record says so |
| DV-2 | **Two seed defects** surfaced only on PostgreSQL, on paths the SQLite self-check cannot reach (`NOT NULL` FK children of a pruned appointment; a staff check-in referencing one) | Fixed as `6a7772d` and `f50e48d`, each with a regression test that fails without the fix, and re-run live. **No** schema change, **no** migration, **no** data deleted |
| DV-3 | `amsdp_rebuild.sh --check` reported "nothing to rebuild" **after** the merge | Expected — it diffs the worktree, not the running images. The eight services were named explicitly. This is D-P5 confirmed, not bypassed |
| DV-4 | The proposal's acceptance expectations were written against the old 48-appointment week | The new dataset is **1 778 appointments over 97 days** by design (three months of history for the dashboards). §9 quotes the actual figures |
| DV-5 | The seed's report shows two non-empty integrity checks | Both traced row by row to **staff-booked** data (§9.3); no seed row is implicated |
| DV-6 | The demo tenant now holds **two branches named "Uttara Branch"**: the seeded `demo-br-003` (`BR-UPH-003`) and a staff-created `907face5…` (`BR_UPH-003`) | Both preserved — deleting either is not the seed's decision. **Open item for the owner**: deactivate or rename one so the branch picker is unambiguous |

**Stop conditions encountered:** none fired as a blocker. Failures 1 and 2 were *code* defects on the new path, not
database conflicts, and both rolled back completely, so the run continued after each fix (§8.2). No destructive
operation was needed, no migration was required, and no live data changed outside `demo-org-001`.

---

## 11. Rollback (documented, **not** executed)


## 12. Demonstration login guide (P10 — for the owner)

**URLs.** From any machine on the LAN: `http://192.168.68.108:3100` · on the host itself: `http://localhost:3100`.
The public base URL that printed slips and QR links encode is `http://192.168.68.108:3100`.

**Password.** All 29 accounts share **one demonstration password**, held only in the host's gitignored `.env` as
`AMSDP_DEMO_PASSWORD`. It is deliberately **not** written in this record, in the credentials sheet, in the guide or
in Git. To rotate it: set the new value in `.env`, re-run the seed (its re-seed path refreshes every hash from the
environment), then `_tools/verify_demo_login.sh`.

**The main-branch cast** (each of the four branches has its own `*_admin` / `*_reception` / `*_assistant` trio):

| Username | Role | Branch | What it demonstrates |
|---|---|---|---|
| `admin` | `super_admin` | platform | The only account that is not tenant-scoped |
| `org_admin` | `org_admin` | all branches | Cross-branch dashboard, staff administration |
| `br_admin` | `branch_admin` | `demo-br-001` | Branch-scoped reporting; **404** (never 403) on a foreign branch |
| `receptionist` | `receptionist` | `demo-br-001` | Booking, check-in, queue, slip printing |
| `doctor` | `doctor` | `demo-br-001` | Own queue only; cannot reach another doctor's patients |
| `assistant` | `assistant` | `demo-br-001` | Assigned-doctor scope, the same fail-closed rule |

Also: `hq_admin` (Head Office, `demo-br-hq`); `dhanmondi_admin` / `dhanmondi_reception` / `dhanmondi_assistant`
(`demo-br-002`); the same trio for `uttara` (`demo-br-003`) and `chattogram` (`demo-br-004`); and fourteen doctor
logins — `doctor`, `dr_fatima`, `dr_shahnaz`, `dr_anwar`, `dr_salma`, `dr_mizanur`, `dr_nasrin`, `dr_subrata`,
`dr_sabrina`, `dr_tanvir`, `dr_farhana`, `dr_rezaul`, `dr_ayesha`, `dr_absar`. Names, roles and scopes only — the
full table is `docs/demo/AMSDP_Demo_Credentials_V1.1.md`.

**A five-minute walk-through**

1. Sign in as `receptionist` → the board shows **today's 23 queue rows** in the app's own statuses
   (`waiting 6 / called 5 / in_consultation 5 / completed 5 / skipped 1 / cancelled 1`).
2. Book a patient against any doctor → note the token, print the slip, scan its QR: it resolves to
   `http://192.168.68.108:3100/…` (the public base URL), not `localhost`.
3. Sign in as `doctor` → only that doctor's queue; check a patient in and watch the status move.
4. Sign in as `br_admin` for a *different* branch and open the first branch's queue URL: the answer is **404**,
   non-disclosing. That is the isolation rule working, not a bug.
5. Sign in as `org_admin` → cross-branch dashboard, three months of appointment history
   (2026-09-05 … 2026-12-10) and 60 patients.

---

## 13. What this record does **not** claim

* **A human browser walk-through.** §9.5 proves HTTP 200 and §9.4 proves 29 authenticated logins through the
  frontend proxy; nobody has yet clicked the five steps of §12 in a browser. That is **P10**, owner action.
* **A phone-camera QR scan.** The base URL is configured and slips carry it; no camera test was performed.
* **CI on the three code commits.** They are pushed; CI was not awaited. Their evidence is local and live: 15
  seed-safety tests, 25 plan tests, the SQLite self-check, and two defects reproduced and fixed against the live
  database.
* **Any restore.** None was performed; **D-8** is unused.
* **Anything inside the other 420 tenants.** §9.2 shows their counts did not move; nothing was read inside them.

---

## 14. Where the evidence lives

| Artefact | Path (host unless stated) |
|---|---|
| Rebuild log | `/home/shomonrobie/amsdp-rebuild-20261202T183449Z.log` |
| Successful seed log (`Seed complete`, line 220) | `/home/shomonrobie/amsdp-seed-20261202T184308Z.log` |
| Failed run 1 — `NotNullViolation` (rolled back) | `/home/shomonrobie/amsdp-seed-20261202T183720Z.log` |
| Failed run 2 — `ForeignKeyViolation` (rolled back) | `/home/shomonrobie/amsdp-seed-20261202T184018Z.log` |
| Preserved owner files + pre-D-4 `.env` | `/home/shomonrobie/amsdp-preserved/20261202T183402Z/` |
| Database dump | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-003417.sql.gz` |
| Bundles | workstation `E:\Temp\amsdp_bundle_*.bundle`; transferred copies in host `/tmp/` |
| New tests | `backend/tests/test_seed_config_preflight.py` (7), `backend/tests/test_seed_atomicity.py` (8) |
| Commits (pushed) | `d47f1a4`, `6a7772d`, `f50e48d` → `origin/hackathon-mvp` |
| This record's companions | `docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` (§5 steps), `docs/demo/AMSDP_Demo_Credentials_V1.1.md` (§12 table), `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` (operator guide) |

**Nothing is ACCEPTED.** Acceptance is the Product Owner's act (evidence standard, `.clinerules` §7). The open
items are: **P10** (browser walk-through), **DV-6** (two branches called "Uttara Branch") and **D-8** (a live
restore, if one is ever wanted).

| Level | How | Status |
|---|---|---|
| Code | `git revert` the three commits on the host, or fast-forward back if the tree is clean | not needed |
| Images | Re-run `_tools/amsdp_rebuild.sh identity organization patient doctor scheduling appointment queuing audit` after the revert | not needed |
| Data | The §4 dump is `--clean --if-exists`: restoring it **drops and recreates objects** and returns `amsdp` to 2026-12-03 00:34. A **separate approval (D-8)**; **not** performed | not needed |
| `.env` | `env.bak.20261203T003240` in the preservation directory restores the six old overrides and removes the shared key | not needed |

---

line: `admin`, `org_admin`, `hq_admin`, `br_admin`, `receptionist`, `assistant`, `dhanmondi_admin`,
`dhanmondi_reception`, `dhanmondi_assistant`, `uttara_admin`, `uttara_reception`, `uttara_assistant`,
`chattogram_admin`, `chattogram_reception`, `chattogram_assistant`, and the fourteen `doctor`/`dr_*` accounts —
**all `OK HTTP 200`** with the role each should have, and the final line
`All 29 demo accounts signed in through http://localhost:3100.` No password or token was printed.

### 9.5 Reachability

| Check | Result |
|---|---|
| Frontend on the host | `http://127.0.0.1:3100` → **200** |
| Frontend from this workstation (LAN) | `http://192.168.68.108:3100/` → **HTTP 200** |
| `AMSDP_PUBLIC_BASE_URL` | `http://192.168.68.108:3100` (what QR links encode) |
| Database revision | `c9a2f4b8d1e7` — unchanged, so §5 still holds after every write |

| `Appointments: 37 stale demo row(s) removed` | the old 48-row week pruned to the new plan |
| `Appointments: 1778 created, 1778 in the plan` | the new dataset: **1 778 appointments from 2026-09-05 to 2026-12-10** |
| `Identity refresh complete: 12 row(s) updated, none added or removed` | `--refresh-identity`, incl. `demo-br-002` → "Dhanmondi Branch" |
| `Seed complete.` | one commit for the whole run (seed + refresh in a single transaction) |

23 staff accounts were created (the six pre-existing ones were kept and their hashes refreshed from the new shared
password), plus 4 doctors, 3 branches, 30 patients and today's queue.

### 8.3 What the seed did **not** touch

* other organisations: **none** (421 before, 421 after; §9.1);
* rows the seed did not create: the 10 staff-booked appointments, their queue entry, and the staff-created branch
  `907face5-2ae0-4e26-9830-81773292ecfb` (`BR_UPH-003`) all survive;
* the audit trail: no row was deleted, truncated or rewritten; the seed writes none;
* the `--reset` path: **not used**.

**The frontend was not rebuilt**, and correctly so: no frontend application source changed in the 63 commits (only
`frontend/tests/*.mjs`). The seed fixes that followed (§8.2) change `backend/seed/seed_demo.py`, which no service
imports — they were deployed by fast-forward alone, with no image rebuild, verified by the blob hash in §3.3.

---

## 7. D-4 — the common demonstration password

Configured on the host, without the value ever reaching a terminal, a report, a log, an image or Git:

| Item | Result |
|---|---|
| `AMSDP_DEMO_PASSWORD` | **present exactly once**; length 9 (`awk` printed the length only) |
| Six `AMSDP_DEMO_PASSWORD_<USER>` overrides | **removed** — 0 remain, 6 retired |
| Unrelated keys | preserved: `POSTGRES_PASSWORD`, `AMSDP_PUBLIC_BASE_URL` (set comparison before/after: equal) |
| `.env` | 12 lines → **7**; mode **600** preserved; rewritten atomically (temp file + `os.replace`) |
| Backup | `.env.bak.20261203T003240` (mode 600), moved to the preservation directory (§3.2) |
| Transport of the value | read from **stdin** by the helper script — never in `argv`, never in the environment, never echoed; the helper was deleted from `/tmp` afterwards |

The one proof that matters is behavioural, and it is in §9.4: **all 29 accounts sign in** through the frontend proxy
with that single password.

`git hash-object backend/queuing/slip.py` = `e1c194ccdbcbcd26733173f632bd02e4282ecd15`, **byte-identical to the
preserved copy**. Nothing was lost.

### 3.3 The fast-forwards

| Merge | Result |
|---|---|
| `ed7239f..d47f1a4` | Fast-forward, **75 files changed, 16 326 insertions**, 13 new files (incl. `backend/common/test_safety.py`, `backend/conftest.py`, the demo guide, credentials V1.1, the proposal) |
| `d47f1a4..6a7772d` | Fast-forward (seed-safety fix, §8.2) |
| `6a7772d..f50e48d` | Fast-forward (prune protection, §8.2) |

Final host `HEAD` = `f50e48df2a2803df1722841ce7168ac767bfea24` = `origin/hackathon-mvp` (verified from the
workstation with `git ls-remote`), and `backend/seed/seed_demo.py` on the host is blob
`25dda93a038e41aedde0212bb92a72a87fee84d0` — the packaged blob.

**Code tip versus documentation commits.** The **deployed images were built from the code at `f50e48d`**, and that
is the commit the seed ran from. Every commit after it in this repository changes documentation only (this record,
the register, the index); they are fast-forwarded to the host for completeness and change no image, no service and
no row. Any later tip therefore describes the same running system.

| Containers | 10/10 up and healthy; ports 3100, 8110–8117, 5433 |
| Database, whole | 421 organisations · 265 branches · 601 doctors · 2 963 patients · 1 725 staff users |
| Database, `demo-org-001` | 1 org · 3 branches · 10 doctors · 30 patients · **6 staff** · 48 appointments · 9 queue rows |
| Demo branch names | `demo-br-002` was still **"Gulshan Clinic"** — hence `--refresh-identity` is required |
| `AMSDP_DEMO_PASSWORD` | **ABSENT** from `.env`; six `AMSDP_DEMO_PASSWORD_<USER>` overrides present |
| Host → GitHub | `git ls-remote origin` exits **128** (`Permission denied (publickey)`) — bundle transport only |

The host holds a development/demo database polluted by **420 unrelated test organisations**. Every acceptance
query in §9 filters `organization_id = 'demo-org-001'`; whole-database totals are quoted separately and only as a
"nothing else moved" check.
