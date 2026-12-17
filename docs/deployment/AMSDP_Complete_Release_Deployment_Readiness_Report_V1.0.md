# AMSDP — Complete Release Deployment Readiness Report

**Document ID:** `AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0`
**Instruction of record:** `AMSDP-PO-DEPLOY-PREP-2026-12-17-01` (Product Owner, 2026-12-17)
**Date:** 2026-12-17
**Author:** Cline (agent), Windows development workstation `E:\amsdp`
**Status:** **PREPARATION ONLY — NOTHING DEPLOYED — DEPLOYMENT WINDOW NOT OPEN**
**Readiness verdict:** **READY FOR PRODUCT OWNER DEPLOYMENT AUTHORIZATION** — subject to the six conditions in §I.2.
**Written to:** `docs/deployment/` (`.clinerules` §11). **No document was moved or renamed.**

---

## §0 — What this document is, and what was not done

This is the single consolidated deployment-readiness package for the release candidate
`8c3ed174757c1fccbc0025d109e208b76deed099` (branch `hackathon-mvp`), prepared **without touching the Ubuntu host
beyond read-only inspection**. It contains: confirmed host and candidate state (**A**), the re-verified migration
chain with the `D-1.f` hold lifted (**B**), backup and rollback evidence status (**C**), what the release contains
(**D**), test and regression evidence (**E**), outstanding blockers and risks (**F**), the ordered deployment runbook
(**G**), the Product Owner's 16-workflow post-deployment verification checklist (**H**), the readiness verdict
(**I**), and governance compliance (§J).

| Status word (`.clinerules` §7) | Meaning in this report |
|---|---|
| IMPLEMENTED | code exists and is reachable in the candidate tree |
| TESTED | named test passed in this session on the workstation (evidence in §E) |
| VERIFIED | an independent artefact confirms it — **nothing in this report is VERIFIED** |
| ACCEPTED | the Product Owner has signed it — **nothing in this report is ACCEPTED** |

**What was done in this session.** Read-only SSH inspection of `shomonrobie@192.168.68.108` (repository, Git, Docker,
PostgreSQL counts, disk, `backups/`, `_tools/`, `.env` **key names only**); local Git reads on Windows; local test
runs against the separate test database `amsdp_test` (`amsdp_test_runner`, revision `a7c4f1e93b58`); local
`npm run build`; creation and verification of a Git bundle for transport (written under `var/`, uncommitted);
documentation.

**What was NOT done — and must not be read as done.** No `git fetch` on the host; no fast-forward or checkout of the
host tree; no migration executed anywhere; no backup taken; no restore verification run; no image built or rebuilt;
no container restarted or recreated; no dependency-down drill (not authorised); no credential or `.env` change; no
business-record write; no deployment window opened. The host database `amsdp` is still at Alembic revision
`d1a4c7e92b38` with 35 tables and the released stack is still the pre-release image pair (backend 2026-12-08,
frontend 2026-12-09).

---

## §A — Confirmed current host and candidate state (measured 2026-12-17, read-only)

Every value below was **read in this session**; nothing is carried forward from memory. Secrets are not quoted
(`.clinerules` §3): only `.env` **key names** appear.

### A.1 The two endpoints

| Fact | Value | How it was read |
|---|---|---|
| Windows repository | `E:\amsdp`, branch `hackathon-mvp`, HEAD `8c3ed174757c1fccbc0025d109e208b76deed099` | `git rev-parse HEAD`; `git log -1` |
| Published remote `origin/hackathon-mvp` | `8c3ed174757c1fccbc0025d109e208b76deed099` | `git ls-remote origin hackathon-mvp` |
| Windows working tree | only the two pre-existing untracked entries (`_tools/wpa1_routes.tsv`, the stray PowerShell-fragment-named file); **no tracked modification** | `git status --porcelain` |
| Host repository | `/home/shomonrobie/amsdp`, branch `hackathon-mvp`, HEAD `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` | over SSH: `git rev-parse --abbrev-ref HEAD`, `git rev-parse HEAD` |
| Host ↔ candidate | **81 commits behind**; `90a081fb…` **is an ancestor** of the candidate (`git merge-base --is-ancestor` exit **0**) → fast-forward only, no divergence | `git rev-list --count 90a081fb..HEAD`; `git merge-base --is-ancestor` |
| Diff size | **249 files changed, 74,219 insertions(+), 542 deletions(-)** | `git diff --shortstat 90a081fb..HEAD` |
| Host working tree | **zero tracked modifications**; three untracked host-only paths: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` | `git status --porcelain` over SSH — **preserved** (`.clinerules` §15.4 B) |

### A.2 The transport gap — the host cannot fetch GitHub (new finding, measured)

| Fact | Value |
|---|---|
| Host remote | `origin` → `git@github.com:shomonrobie/amsdp.git` (fetch and push), read over SSH |
| `git cat-file -t 8c3ed17…` on the host | **not present** — `fatal: git cat-file: could not get object info` |
| Host remote-tracking ref | `refs/remotes/origin/hackathon-mvp` → `1c2941b` — **stale** (last successful fetch long ago) |
| Fetch attempt from the host in this session | `git@github.com: Permission denied (publickey)` — the host has **no authorised GitHub credential** |
| Consequence | **Checklist Step B3 (`git fetch origin hackathon-mvp`) cannot succeed on the host.** §15.4 A/B are unaffected, but the transport must change |
| Chosen workaround | **Git bundle from the Windows workstation** (no credential, no host configuration change) — §G.3. Bundle created and verified in this session: `var/amsdp_release_8c3ed17.bundle`, **2,276,570 bytes**, SHA-256 `C5055E25D0F7FE5E813A92FC63F45B6A4AA09EF09D076E4E3BD958121DCA014D`, prerequisite `90a081fb…` (present on the host), head `8c3ed174757c1fccbc0025d109e208b76deed099 refs/heads/hackathon-mvp`; `git bundle verify` → *is okay*; the import path `git fetch <bundle> hackathon-mvp` was exercised locally (`* branch hackathon-mvp -> FETCH_HEAD`, `FETCH_HEAD = 8c3ed17…`, working tree unchanged) |
| Not chosen | Adding a deploy key or changing the host remote — a **credential/access-permission change** (`.clinerules` §15.3, needs its own approval); remains decision **O-7** |

### A.3 Running stack (host, read-only)

| Fact | Value |
|---|---|
| Containers | **10 / 10 running (healthy)**: `amsdp-{appointment,audit,db,doctor,frontend,identity,organization,patient,queuing,scheduling}-1` |
| Up ages at the read | 9 × `Up 48 minutes`, `audit` `Up 31 minutes` — the stack was started again shortly before the read (the Product Owner's own stop/up recorded in register §171; the agent restarted nothing) |
| `RestartCount` (all 10) | **0** — baseline for the deployment's restart comparison (E6) |
| Image `Created` / IDs | unchanged since the previous records (backends `2026-12-08`, `frontend` `2026-12-09`) — the host runs its **pre-release** images |
| Local `amsdp` images | `:latest` for the eight backends + `frontend`, plus earlier `pre-*` tags; **no `:latest` built from the candidate yet** |
| Other containers on the host | three unrelated `carbontally_demo_lab_*` containers (storage, gateway, postgrest) — out of scope, not touched |
| Disk | `/dev/sda2` 938 G total, 475 G used, **416 G available (54 %)** |

### A.4 Database — identity, revision, counts (read inside the `db` container, read-only)

| Fact | Value |
|---|---|
| Identity | `current_database() = amsdp`, `current_user = amsdp` (unix socket inside the container; the published host port is 5433, `.clinerules` §13.2) |
| `alembic_version` | **`d1a4c7e92b38`** — the starting revision the nine-migration chain hangs off |
| Tables in `public` | **35** (before any of the nine migrations) |
| Database size | **25 MB** |
| Business-record baseline | `organizations=422`, `branches=268`, `staff_users=1749`, `doctors=605`, `patients=2994`, `appointments=2407`, `queue_entries=49`, `audit_events=21310` — **identical to checklist §2**; no drift since the readiness preparation |

These eight counts plus `alembic_version` are the **pre-deployment baseline** for checklist rows B9 and E9. A changed
count after a deployment that should only run additive DDL is a **stop condition**, not an observation.

---

`d1a4c7e92b38` and the host HEAD is still `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d`.

---


### A.5 Configuration review (key names only — no value is reproduced here)

| Fact | Value |
|---|---|
| Host `.env` **key names** | `AMSDP_DEMO_PASSWORD`, `AMSDP_PUBLIC_BASE_URL`, `POSTGRES_PASSWORD` — **three keys** |
| `AMSDP_JWT_SECRET` on the host | **not set** → every service falls back to the compose default `dev-synthetic-key-replace-in-prod` (`docker-compose.yml` line 33) |
| `AMSDP_ENV` on the host | **not set** → the production guard that refuses to start without a real JWT secret does not engage |
| `AMSDP_DATABASE_URL` | derived in compose from `POSTGRES_PASSWORD` → `…@db:5432/amsdp` (`docker-compose.yml` line 28) |
| `AMSDP_PUBLIC_BASE_URL` | set on the host (used for the QR / tracking links) |
| SMS provider configuration | **none** — no SMS key in `.env`, no compose variable, no adapter delivered (`WPA-13` not authorised, `POB-27` §D.3–D.4) |
| Payment provider configuration | **none** — the provider boundary is disabled by design (`VS-13`), no key in `.env` |
| `docker-compose.yml` | **unchanged** in `90a081fb..HEAD` (not among the 249 changed files) — the compose contract the host runs is the compose contract the candidate ships |

**Risk recorded, not fixed.** The host is a LAN-exposed development/demo host (PO-10 open) running with the
development JWT signing key and without `AMSDP_ENV=production`. Setting either value is a **credential/environment
change** (`.clinerules` §15.3) needing its own Product Owner approval; it is **not** in this deployment's scope.
Condition C5 in §I.2 asks the Product Owner to accept or decide it before the window.

### A.6 Findings that change the procedure of record

| # | Finding | Effect on the procedure |
|---|---|---|
| A-F1 | Host cannot fetch GitHub; candidate object absent; remote-tracking ref stale at `1c2941b` | Checklist **B3 is replaced** by the bundle sequence (§G.3); B4 (`merge-base --is-ancestor`) and B10 (`merge --ff-only`) work unchanged against `FETCH_HEAD` |
| A-F2 | Host `.env` has three keys; **no `AMSDP_JWT_SECRET`**, no `AMSDP_ENV` | Risk accepted or decided by the PO (C5); **no change made** |
| A-F3 | No backup exists for the current state — latest dump `amsdp_amsdp_20261208-180434.sql.gz` (1,814,911 bytes, 2026-12-08); 6 dumps, `backups/` = 9.2 MB | The backup gate (§G.4) is **mandatory and outstanding** |
| A-F4 | Baseline counts identical to checklist §2 | No reconciliation needed; §A.4 is the reference |

## §B — The migration chain re-verified with the `D-1.f` hold lifted

### B.1 The nine migrations, in chain order (re-read from the candidate tree this session)

Chain integrity re-checked programmatically over `backend/alembic/versions`: every revision's `down_revision`
equals its parent's revision id, exactly **one head** exists (`a7c4f1e93b58`), and **all nine define `downgrade()`**.
The review of each revision is `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md`
§3; the chain below is its mechanical re-verification.

| # | Decision | Revision | Parent | Slice | Effect | Existing data at risk? |
|---|---|---|---|---|---|---|
| 1 | `D-1.a` | `b7f3c1a90d24` | `d1a4c7e92b38` | VS-03 | +2 tables (`onboarding_requests`, `staff_memberships`), 3 indexes, 1 raw-SQL partial unique index (`uq_staff_managed_membership`) | **No** — new, empty tables |
| 2 | `D-1.b` | `c4e7a1b93f28` | `b7f3c1a90d24` | VS-04 | +3 tables (`staff_invitations`, `staff_role_assignments`, `staff_role_assignment_history`), 7 indexes, 1 raw-SQL partial unique index (`uq_staff_one_operational_role`) | **No** — new, empty tables; `staff_users.role` untouched |
| 3 | `D-1.c` | `d5b9e3f1a742` | `c4e7a1b93f28` | VS-05 | 3 nullable columns + 3 FKs (`staff_role_assignments.floor_id`, `staff_invitations.floor_id`, `staff_invitations.doctor_id`) on the tables created by `D-1.b` | **No** — nullable, no default, no backfill |
| 4 | `D-1.d` | `a3f7c1d9e5b2` | `d5b9e3f1a742` | VS-07 | `appointments.hold_expires_at` (nullable) + index `idx_appt_hold_expiry` | **First touch of an existing table** — metadata-only column, plain `CREATE INDEX` over 2,407 rows |
| 5 | `D-1.e` | `c6f2a9d4e7b1` | `a3f7c1d9e5b2` | VS-08 | `organizations.patient_self_service_enabled` (`NOT NULL DEFAULT false`), unique index `uq_patients_org_id`, +1 table `patient_accounts`, 4 CHECKs, 3 indexes | **Low** — metadata-only column with a constant default; the unique index is unique by construction (`id` is the PK); CHECKs on an empty table |
| 6 | `D-1.f` | `e9b4c2f7a1d3` | `c6f2a9d4e7b1` | VS-10 | **one partial unique index** `uq_queue_active_appointment` on `queue_entries (organization_id, appointment_id) WHERE appointment_id IS NOT NULL AND status IN ('waiting','called','in_consultation','skipped')` | **The only revision that can fail on existing data** — if two *active* entries exist for one appointment. **Measured 2026-12-17: zero such rows** (§B.3) |
| 7 | `D-1.g` | `d7c1e9f4a2b6` | `e9b4c2f7a1d3` | VS-11 | +1 table `platform_support_grants`, 2 indexes, 2 CHECKs | **No** |
| 8 | `D-1.h` | `f4b2d8e6a1c9` | `d7c1e9f4a2b6` | VS-12 | +1 table `account_verification_challenges`, 1 expression partial unique index (raw DDL), 1 index | **No** (FK to `patient_accounts` from `D-1.e`) |
| 9 | `D-1.i` | `a7c4f1e93b58` | `f4b2d8e6a1c9` | VS-13 | +3 tables (`payments`, `payment_refunds`, `payment_reconciliation_refs`), 8 indexes, 6 CHECKs — **no card column** | **No** — and head |

**Table arithmetic.** New tables: 2 + 3 + 1 + 1 + 1 + 3 = **11** → the host's `public` schema should go from
**35 to 46** tables after `D-1.i`. That count is the quickest independent post-migration check (§G.7).

### B.2 What lifting the `D-1.f` hold changes

- The Product Owner's instruction `AMSDP-PO-DEPLOY-PREP-2026-12-17-01` **lifts the `D-1.f` hold**. The earlier
  `HELD` decision and its history are preserved (decision register §7 and its addendum §8; decision record `POB-41`;
  deployment checklist §12 addendum).
- **The executable set is now the full chain `D-1.a … D-1.i`**: `b7f3c1a90d24` → `c4e7a1b93f28` → `d5b9e3f1a742` →
  `a3f7c1d9e5b2` → `c6f2a9d4e7b1` → `e9b4c2f7a1d3` → `d7c1e9f4a2b6` → `f4b2d8e6a1c9` → `a7c4f1e93b58`.
- **Target head is `a7c4f1e93b58`.** The earlier prohibition on crossing `e9b4c2f7a1d3` and on `alembic upgrade head`
  is withdrawn *for the authorised window only*.
- **Nothing else changes.** The upgrade is still run **one revision at a time** from the host venv with an
  `alembic current` before and after each step and an independent `psql` read of `alembic_version` (§G.7). Each
  revision is its own recorded act; a failure at any step **stops the chain there** and is reported, not retried by
  hand.
- **The hold decision itself was not rewritten.** The register's §7 text stands as the record of what was decided on
  2026-12-17 before the lift; §8 is the addendum that supersedes its disposition only.
- **D-2 is not lifted.** Lifting `D-1.f` makes the migration chain *executable*; it does **not** schedule a
  deployment window. §G begins only when the Product Owner opens one.

### B.3 Pre-apply checks — re-measured on `amsdp`, 2026-12-17 (read-only)

| Check (review §2) | Measured result | Consequence |
|---|---|---|
| `select version_num from alembic_version` | **`d1a4c7e92b38`** | The chain starts where the review says it does |
| Duplicate **active** queue entries (the only data-dependent gate) | **0 rows** (`select count(*) from (… group by organization_id, appointment_id having count(*) > 1) d` → `0`) | `e9b4c2f7a1d3` **cannot fail** on the data as it stands **today** |
| Referent tables (`to_regclass`) | `facility_floors`, `doctors`, `staff_users`, `organizations`, `branches`, `patients`, `appointments` — **all present** | Every FK target exists |
| `queue_entries` rows | 49 (all statuses) | The index build is trivial |

**The duplicate check is data-dependent and is not a one-time certificate.** `queue_entries` is written by the
running pre-release stack, so an active-entry pair can still appear between this reading and the window. **§G.7
re-runs the query immediately before `alembic upgrade e9b4c2f7a1d3`**; a non-zero result **stops the chain** and
turns the duplicates into a data question for the Product Owner — a migration may not resolve them silently.

---

## §C — Backup, restore-verification and rollback evidence

**Status of this whole section: OUTSTANDING.** Nothing below has been executed — no backup, no restore test, no
rollback demonstration. The procedures exist and were read this session; the acts wait for the window.

### C.1 What exists on the host today

| Item | Fact (read 2026-12-17) |
|---|---|
| `_tools/pg_backup.sh` | Present. Dumps `amsdp` **inside the `postgres:16` container** (`pg_dump --clean --if-exists --no-owner --no-privileges` piped through `gzip`) into `backups/amsdp_amsdp_<YYYYMMDD-HHMMSS>.sql.gz`; prints `gzip -l` and an `organizations` / `patients` row-count spot check. Credentials come from the host `.env`, never from a command line |
| `_tools/pg_restore_test.sh` | Present. Usage `_tools/pg_restore_test.sh <backup.sql.gz>`. Restores into a **throwaway database `amsdp_restore_test`** (dropped if stale, created, restored, verified, dropped) and prints `RESTORE VERIFIED`. Verification: table count, six record counts + `alembic_version` from the restored copy, and a SQLAlchemy connectivity probe. **`amsdp` is never touched** |
| `backups/` contents | 6 dumps: `20261116-084923` (441,953 B), `20261126-192113` (1,705,398 B), `20261130-194254` (1,707,414 B), `20261204-222712` (1,789,552 B), `20261208-111612` (1,810,927 B), `20261208-180434` (**1,814,911 B — the latest**), plus a voice-pack archive; directory 9.2 MB |
| Backup of the **current** state | **None.** The newest dump is from 2026-12-08, nine days and many writes before the baseline in §A.4. It is **not** an acceptable backup for this deployment |
| Restore verification of any existing dump | **Not recorded / not run** in this session |
| Disk headroom | 416 G free — a 2 MB-class dump plus a restore-test database are immaterial |

### C.2 The backup gate as it will be executed (`.clinerules` §15.4 C; backup requirements document)

| # | Requirement | How the window satisfies it | Status |
|---|---|---|---|
| 1 | Target identity confirmed before dumping | `select current_database(), current_user` inside `db` → `amsdp` / `amsdp` | **OUTSTANDING** |
| 2 | Fresh dump of `amsdp` | `_tools/pg_backup.sh` on the host (default target `./backups`) | **OUTSTANDING** |
| 3 | Archive readable | `gzip -t <file>`; `gzip -l`; decompress and confirm the `PostgreSQL database dump complete` marker | **OUTSTANDING** |
| 4 | Archive recorded | file name, byte size, **SHA-256**; kept in `backups/` (outside the Git working tree) | **OUTSTANDING** |
| 5 | Content sanity | `COPY` blocks present for `organizations`, `branches`, `staff_users`, `patients`, `appointments`; table count in the dump consistent with the 35 live tables | **OUTSTANDING** |
| 6 | Off-host copy | copy the archive to the Windows workstation (`var/`, gitignored, uncommitted) and record the same SHA-256 | **OUTSTANDING** |
| 7 | Restorability proven in a **separate** environment | `_tools/pg_restore_test.sh backups/<new file>` → `RESTORE VERIFIED` | **OUTSTANDING — needs condition C3** |
| 8 | Evidence persisted | commands + outputs into the deployment record and the register | **OUTSTANDING** |

**Gate rule.** *If any of 1–7 fails, the deployment stops there* (`.clinerules` §15.4 C). A failed verification is
reported and the deployment is abandoned — before the fast-forward and the migrations, that is simply "do nothing
further".

**Why C3 is a condition.** `pg_restore_test.sh` executes `CREATE DATABASE amsdp_restore_test` and
`DROP DATABASE amsdp_restore_test` on the **same PostgreSQL server** that hosts `amsdp`. That is database creation,
which `.clinerules` §13.5/§15.3 reserves for explicit approval. The tool is the documented procedure of record and
never touches `amsdp`, but the Product Owner must approve that act for the window. Without C3 the restore proof
cannot be produced and the deployment must not proceed.

---


| A-F5 | `amsdp` is 25 MB with 35 tables — the DDL is small | Migration duration is seconds per revision |

---

### C.3 Rollback — what it is, and the two failure classes

The procedure of record is `docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md`: **application code and images
only** — `git revert` (Windows) → fast-forward the host (bundle, §G.3) → `_tools/amsdp_rebuild.sh --all` →
`--verify` → re-read the counts. **Never** a database restore, a downgrade, a volume operation or a `reset`
(`.clinerules` §15.4 F).

| Failure class | Response | Database |
|---|---|---|
| **Code/image failure after the migrations were applied** | Revert the code; the previous images were built from `90a081fb…`, which does not read `alembic_version` — searched the candidate tree this session: the only occurrence in non-test backend code is a comment in `backend/seed/seed_demo.py` — and all nine revisions are **additive** (new tables, nullable or defaulted columns, indexes). The previous images therefore run against the migrated schema | **Untouched.** 11 new tables, 2 columns and 4 indexes stay in place; they are inert to the previous code |
| **A migration fails mid-chain** | **Stop.** Do not downgrade, do not restore, do not continue. Record the exact Alembic error and the revision reached (`select version_num`), escalate (rollback procedure §2) | Left exactly at the revision reached. A `downgrade()` exists for all nine, but a downgrade discards anything the new code wrote and is **not** authorised (§15.3) |

**Operational precedent for the image part of a rollback (not a rollback itself).** The Product Owner's own stop/up
of the stack on 2026-12-17 from its existing images returned all ten services healthy with the volume and the
Alembic revision intact (readiness preparation §13). A code rollback uses the same rebuild path
(`_tools/amsdp_rebuild.sh --all`) from a reverted tree.

### C.4 The one-off rollback demonstration — not executed, and a decision

The VS-16 criterion that asks for a *demonstrated* rollback (rollback procedure §4) entails a `git revert` commit on
the published branch, a push, a host fast-forward, a rebuild, a verification, and then a revert-of-the-revert — i.e.
permanent revert history and two extra rebuilds. It was **not** performed in this session and is **not** assumed.
Whether the window includes it is condition **C4**. Either way, a rollback actually needed during the window follows
§C.3 and is recorded in full.

---



## §D — What the release contains

`90a081fb171e0d5bf826dc6b1bf767b2506e1b1d..8c3ed174757c1fccbc0025d109e208b76deed099` — **81 commits**, 249 files,
+74,219 / −542. Every slice below is represented by its primary implementation commit (full list:
`git log --oneline 90a081fb..8c3ed17`).

| Slice | Primary commit(s) | Delivered |
|---|---|---|
| WPA-1 closure | `e15e302`, `9991fdc`, `005a27a`, `65fc68e` | authorisation gaps F-1, F-2.1…F-2.6, F-5; least-privilege test harness; frontend mirror of the gates; public marketing site and dedicated staff sign-in page |
| VS-01 | `1d9eb4d` | slice completion record; POB-30/31; WPA-1 items closed |
| VS-02 | `c3632d2` | organisation type vocabulary, validated write paths, branch retire/restore |
| VS-03 | `fadcfd0` | idempotent, replay-safe tenant onboarding |
| VS-04 | `f0d6f9b` | effective-dated roles, append-only assignment history, invitations that admit they were not sent |
| POB-32 / POB-34 | `56a9112`, `58efe2a` | branch administrator's own-branch write; the 404 existence oracle closed; branch-confined staff management |
| VS-04-FU-01 | `9bc5ac2`, `4786902` | effective-role resolution from the database, 30 s sweep, cancel a scheduled assignment; PO review correction (active/scheduled gating on `effective_from`) |
| VS-05 | `8f86356` | distinct floor and doctor assistant roles, optional reception, floor/doctor scope |
| VS-06 | `b261427` | BMDC format validation, org-scoped duplicate conflict, truthful verification state, audited evidence and adapter boundary, frontend mirror |
| VS-07 | `16562fc` | date-scoped availability (extra sessions), expiring booking holds, migration `a3f7c1d9e5b2` |
| VS-08 | `6a4ddf2` | patient accounts, per-organisation self-service flag, separate patient principal |
| VS-09 | `9d1a53b` | patient self-service discovery, booking, cancellation and the mobile patient page |
| VS-10 | `cbea607` | queue-entry uniqueness, serialised concurrent check-in, idempotent cancellation |
| VS-11 | `18cbfcd` | two-plane platform console, consented support grants, tenant settings summary (backend; **no frontend screen**) |
| VS-12 | `0783072` | provider-independent contact verification, shared challenge state machine, honest unconfigured channel (backend; **no frontend screen**) |
| VS-13 | `e654e11` | payment recording, appended refunds, reconciliation, disabled provider boundary (backend; **no frontend screen**) |
| VS-14 | `3eaa0f8`, `29701d1`, `0bfe08a` | Bangla/English sweep, locale persistence and formatting, contrast and narrow screen; the `D-3` exact accessibility changes; the `D-5` contrast follow-up |
| VS-15 | `09d185b`, `d30642a`, `17b68e2`, `9aeb8dd` | route-coverage measurement, cross-tenant reconciliation on `amsdp_test`, health/secrets suite, log-redaction fix, operational runbook; behavioural isolation sweep grown to 61 foreign attempts + role-boundary parity probe |
| VS-16 | `f1c5599`, `d30642a`, `1875d46`, `42e6d59`, `8c3ed17` | readiness preparation, the migration review, deployment checklist, rollback and backup procedures; host-session and publication records (documentation only) |

### D.1 Images the candidate affects

Read from `git diff --name-only 90a081fb..HEAD`, grouped by area:

| Area | Files changed | Image effect |
|---|---|---|
| `backend/common` | 18 | **copied into all eight backend images** → every backend image must rebuild |
| `backend/identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing` | 6 / 10 / 4 / 4 / 4 / 4 / 6 | their own service image changes |
| `backend/audit` | 0 | no own change, **but** it ships `backend/common` → rebuilds with the rest |
| `backend/alembic` | 9 | migrations travel in the images; they are applied from the host venv (§G.7) |
| `backend/tests` | 33 | not imported by any runtime image; no deployable effect |
| `frontend` | 68 | `frontend` image rebuild |
| `_tools` | 1 | operator scripts — no image |
| `docs` | 82 | no image |
| `docker-compose.yml`, Dockerfiles | 0 | **unchanged** |

Expected rebuild set: **the eight backends + `frontend`** (`_tools/amsdp_rebuild.sh --check` confirms; `db` is not
rebuilt and no volume is touched).

### D.2 What is deliberately not in the release

- **No SMS provider adapter** (`WPA-13`, not authorised; `POB-27` point 5) → patient self-service sign-in stays
  fail-closed and staff sign-in stays username + password (verified in `backend/identity/main.py` line 347:
  `staff_login` checks username, bcrypt password and `status == "active"`, then issues the token — no OTP and no
  mobile check at sign-in).
- **No payment provider adapter** — the provider boundary answers "no provider configured" (VS-13).
- **No frontend screens** for VS-11 (platform console / support grants), VS-12 (verification challenges) or VS-13
  (payments / refunds): those surfaces are **API-only** in this release. The `/patient` page exists (VS-09) but its
  sign-in is fail-closed without the SMS channel.
- **No new dependency or base-image change** — `docker-compose.yml` and the Dockerfiles are untouched in the range.

---


## §E — Test and regression evidence (this session, workstation)

All backend runs below used the **separate test database** `amsdp_test` with the least-privilege role
`amsdp_test_runner` at revision `a7c4f1e93b58` — never the host's `amsdp` (`.clinerules` §13.5). Verification of the
test environment: `_tools/amsdp_test_db_env.ps1 -Verify` → `connected database = amsdp_test; role =
amsdp_test_runner; alembic revision = a7c4f1e93b58; least-privilege check: role amsdp_test_runner holds no
superuser/createdb/createrole`.

| Suite | Scope | Result | Status word |
|---|---|---|---|
| Backend, VS-07…VS-13 modules | `tests/test_vs07…test_vs13` on `amsdp_test` | **103 passed**, 7 warnings, 367.20 s, exit 0 | TESTED |
| Backend, VS-15 modules | `authorisation_matrix_coverage`, `behavioural_isolation_sweep`, `cross_tenant_reconciliation`, `health_and_secrets` | **28 passed**, 12 warnings, 49.95 s, exit 0 | TESTED |
| Frontend unit suite | `npm test` (Jest) | **1163 tests · 1161 pass · 0 fail · 2 skipped**, 7.1 s | TESTED |
| Frontend production build | `npm run build` | **exit 0**; the route table (static + server-rendered) emitted, shared JS 137 kB | TESTED (workstation Node, not the container image) |
| Host-side tests | — | **none run** — the host is read-only until the window | — |

**What was *not* run — disclosed, not claimed:**

- **The full backend suite** was not re-run in this session (the two selections above are what was executed here).
  Slice-level full-suite runs are recorded in each slice's implementation report; the candidate's CI status was
  **not observed or verified in this session**, and this report makes no claim about it.
- **VS-14 browser / visual verification** — no headless browser is installed on the workstation; the Bangla/English
  and 360 px checks are manual (checklist row E11 and workflow W14).
- **VS-15-OPEN-01** second-operator runbook walkthrough — **OPEN**, not performed.
- **VS-15-OPEN-04** dependency-down drill — **not authorised** (`D-2` did not name it).
- **No fresh whole-log credential scan** this session; the earlier scan (`d30642a`) recorded clean.
- **No restore test, no backup, no rollback demonstration** — §C.

**Evidence files retained on the workstation** (`var/` is gitignored; nothing there is committed):

| File | Content |
|---|---|
| `var/host_state.txt` | the full read-only host read behind §A |
| `var/pytest_db.txt`, `var/pytest_vs15.txt` | the two backend runs |
| `var/fe_test.txt`, `var/next_build.txt` | frontend tests and build |
| `var/testenv2.txt` | test-database verification |
| `var/commits.txt` | the 81 commits of the release |
| `var/amsdp_release_8c3ed17.bundle` | the transport bundle (§A.2); 2,276,570 bytes; SHA-256 `C5055E25…DCA014D` |


## §F — Blockers, risks and carried gaps

### F.1 Gates that must clear before the window opens

| ID | Gate | Evidence read this session | What clears it | Owner |
|---|---|---|---|---|
| **A-F1** | The host cannot obtain the candidate from GitHub | `git cat-file -t 8c3ed17…` absent on host; `git fetch origin` → `Permission denied (publickey)`; host `origin/hackathon-mvp` stale at `1c2941b` | **C2a** accept the verified bundle (§A.2) **or C2b** repair the host GitHub credential (`O-7`). Optionally both: fix the credential so future deployments do not need a bundle | PO |
| **A-F2** | No backup of the current state; restorability unproven | `backups/` newest dump 2026-12-08; no restore test recorded | Run §G.4–G.5 **inside the window**; the restore test needs **C3** approval | PO → Cline |
| **A-F3** | The host runs with the development JWT signing key and the development environment mode | Host `.env` holds only `AMSDP_DEMO_PASSWORD`, `AMSDP_PUBLIC_BASE_URL`, `POSTGRES_PASSWORD` (names only). `backend/common/auth.py` lines 296–304: unset `AMSDP_JWT_SECRET` + unset `AMSDP_ENV` ⇒ `_SECRET = "dev-synthetic-key-replace-in-prod"`. Neither `AMSDP_TRACKING_PEPPER` nor `AMSDP_ENV` is set | **C5**: accept as-is for the demo host, **or** authorise a credential change as its own act (`.clinerules` §15.3 — never a side effect of a deployment) | PO |
| **A-F4** | No deployment window is open | This instruction is preparation only (`D-2` unchanged) | **C1**: the PO opens the window and schedules the acts in §G | PO |

### F.2 Risks and gaps carried into the deployment (not blockers)

| ID | Risk / gap | Assessment | How the runbook handles it |
|---|---|---|---|
| **R1** | The development JWT signing key is public in the source | A forged staff token is possible for anyone who can reach the host. Exposure is the owner's LAN; the host holds synthetic data only | Named in A-F3 / C5, **not** silently changed |
| **R2** | No SMS provider configured | Patient self-service sign-in (VS-09) answers "channel not configured" and fails closed; the `/patient` page is deployed but not usable end-to-end | Disclosed in §D.2; workflow W13 in §H is an API/negative check, not a happy-path check |
| **R3** | Payment provider disabled by design | VS-13 records, refunds and reconciliation are API-only; provider flows answer unconfigured | W14 in §H is an API check |
| **R4** | VS-11, VS-12, VS-13 have **no frontend screen** | Three slices are backend-only in this release | §H names the verification route (API) instead of a browser path |
| **R5** | `PO-10` — `5433:5432` is published on all host interfaces | PostgreSQL is reachable from the LAN behind `POSTGRES_PASSWORD`. The loopback-binding plan is approved but **not executed** and is out of scope here | Left untouched (`.clinerules` §13.2); the exposure decision is the PO's |
| **R6** | `uq_queue_active_appointment` fails if a duplicate active pair appears before the window | Measured 0 today (§B.3). The running stack can still create one | §G.7 re-runs the query immediately before `e9b4c2f7a1d3`; non-zero ⇒ **stop** |
| **R7** | Business-data drift between this report's baseline and the window | The counts in §A.4 were 2026-12-17; ordinary use changes them | §G.4 takes a **fresh pre-migration snapshot** in the window; the post-migration comparison is against *that*, not against §A.4 |
| **R8** | Host-only untracked files could be lost | `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` exist only on the host | §G.2 re-inspects them before and after; the reconcile is fast-forward-only and never `clean`s; they are re-verified preserved (§G.10) |
| **R9** | Single-operator limitation (`VS-15-OPEN-01`) | No second operator has walked the runbook; the acceptance gap stays **OPEN** | §H is written so a second person can execute it; the gap is not claimed closed |
| **R10** | No CI run observed on the candidate | Not verified in this session; no claim made | Recorded in §E; registration in the work-package register |

---

---


## §G — The ordered runbook for the window

Every step is **verified before the next begins**. A failure anywhere **stops the sequence** and is reported; no
step is retried by hand and no step is skipped. `<WIN>` is `E:\amsdp`; `<HOST>` is the Ubuntu host at
`/home/shomonrobie/amsdp` (the SSH account is the one established in `.clinerules` §13.1).

### G.1 Preconditions

1. **C1** — the Product Owner has opened the window (dated, with an operator and an agreed observation period).
2. **C2–C6** — every condition in §I has an answer; in particular C3 (restore-test database) and C5 (JWT / env).
3. `<WIN>`: `git status` clean; `git rev-parse HEAD` = `8c3ed174757c1fccbc0025d109e208b76deed099`; `git ls-remote
   origin hackathon-mvp` equals it; `var/amsdp_release_8c3ed17.bundle` SHA-256 = `C5055E25…DCA014D`.
4. Confirm the candidate **has not moved** since this report: `git rev-parse HEAD` must still be `8c3ed17…`. If it
   changed, **stop** — this report does not cover a different tree.

### G.2 Safeguard B — inspect and preserve the host (before anything changes)

```bash
ssh <HOST>
cd /home/shomonrobie/amsdp
git rev-parse --abbrev-ref HEAD            # expect hackathon-mvp
git rev-parse HEAD                          # expect 90a081fb171e0d5bf826dc6b1bf767b2506e1b1d
git status --porcelain                      # record EVERY line before changing anything
ls -l docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md \
      docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md \
      docs/qwaiting/                        # re-inspected, not assumed
docker compose ps
```

**Stop** if the branch is not `hackathon-mvp`, if HEAD is neither `90a081f…` nor already `8c3ed17…`, or if any
**tracked** file shows as modified. Untracked host-only paths in the list above are expected and are preserved.

### G.3 Safeguard A + transport — deliver the verified bundle and fast-forward

```bash
# <WIN>
scp var/amsdp_release_8c3ed17.bundle <account>@192.168.68.108:/tmp/amsdp_release_8c3ed17.bundle

# <HOST>
sha256sum /tmp/amsdp_release_8c3ed17.bundle      # expect C5055E25D0F7FE5E813A92FC63F45B6A4AA09EF09D076E4E3BD958121DCA014D
git bundle verify /tmp/amsdp_release_8c3ed17.bundle
git bundle list-heads /tmp/amsdp_release_8c3ed17.bundle
git cat-file -t 90a081fb171e0d5bf826dc6b1bf767b2506e1b1d     # prerequisite present → expect "commit"
git fetch /tmp/amsdp_release_8c3ed17.bundle hackathon-mvp    # lands in FETCH_HEAD, no branch moves
git cat-file -t 8c3ed174757c1fccbc0025d109e208b76deed099      # expect "commit"
git merge-base --is-ancestor HEAD 8c3ed174757c1fccbc0025d109e208b76deed099 && echo FAST_FORWARD_OK
git status --porcelain                       # unchanged from G.2
git merge --ff-only 8c3ed174757c1fccbc0025d109e208b76deed099
git rev-parse HEAD                           # expect 8c3ed174757c1fccbc0025d109e208b76deed099
git status --porcelain                       # host-only paths still untracked, nothing tracked modified
rm -f /tmp/amsdp_release_8c3ed17.bundle
```

`--ff-only` **refuses** rather than merges if anything about the ancestor test is wrong; a refusal is a stop, not a
reason to force. **No migration has run and nothing has been rebuilt at this point** — the running stack is still on
the old images.


### G.4 The in-window pre-migration snapshot (this becomes the comparison baseline)

```bash
docker compose exec db psql -U amsdp -d amsdp -c \
 "select current_database(), current_user, inet_server_port();"
docker compose exec db psql -U amsdp -d amsdp -c "select version_num from alembic_version;"
docker compose exec db psql -U amsdp -d amsdp -c \
 "select count(*) from information_schema.tables where table_schema='public';"
docker compose exec db psql -U amsdp -d amsdp -c \
 "select 'organizations', count(*) from organizations union all
  select 'branches', count(*) from branches union all
  select 'staff_users', count(*) from staff_users union all
  select 'doctors', count(*) from doctors union all
  select 'patients', count(*) from patients union all
  select 'appointments', count(*) from appointments union all
  select 'queue_entries', count(*) from queue_entries union all
  select 'audit_events', count(*) from audit_events;"
docker compose exec db psql -U amsdp -d amsdp -c \
 "select count(*) as dup_active_queue from (select organization_id, appointment_id
  from queue_entries where appointment_id is not null
  and status in ('waiting','called','in_consultation','skipped')
  group by organization_id, appointment_id having count(*)>1) d;"
```

Expect, at the time of writing: database `amsdp`, revision `d1a4c7e92b38`, 35 tables, and counts close to §A.4.
**Record these numbers verbatim** — §G.9 compares against *them*. `dup_active_queue` **must be 0**; otherwise stop
(§B.3, R6).

### G.5 Safeguard C — back up, then prove the archive

```bash
_tools/pg_backup.sh                             # writes backups/amsdp_amsdp_<YYYYMMDD-HHMMSS>.sql.gz
BK=$(ls -1t backups/amsdp_amsdp_*.sql.gz | head -1)
echo "$BK"; stat -c '%s bytes' "$BK"; sha256sum "$BK"
gzip -t "$BK" && echo GZIP_OK
gzip -l "$BK"
gzip -dc "$BK" | tail -5                        # expect the "PostgreSQL database dump complete" marker
gzip -dc "$BK" | grep -c '^COPY public\.'       # COPY blocks
gzip -dc "$BK" | grep -E '^COPY public\.(organizations|branches|staff_users|patients|appointments) ' | cut -d' ' -f2
gzip -dc "$BK" | grep -E '^(CREATE TABLE|CREATE UNIQUE INDEX) ' | wc -l
# off-host copy
scp "$BK" <win-user>@<win-host>:E:/amsdp/var/  # then sha256sum on Windows must match
```

Record: file name, byte size, SHA-256, `GZIP_OK`, the marker, the five `COPY` table names, the statement count.
**Any mismatch or missing marker stops the deployment here.**

### G.6 Safeguard C — prove the backup restores (**needs C3**)

```bash
_tools/pg_restore_test.sh "$BK"
```

This creates, restores into, verifies and drops the throwaway database `amsdp_restore_test`; the expected last line
is **`RESTORE VERIFIED`**. It reads the restored copy only — `amsdp` is not written. Record the restored table count,
the six record counts, the restored `alembic_version` (`d1a4c7e92b38`) and the SQLAlchemy probe line. **No
`RESTORE VERIFIED` ⇒ stop** — do not migrate an unproven backup.

---


### G.7 The nine migrations — one revision at a time, from the host venv

The tool form is the one the previous authorised migration used (`var/drwork04/deploy_step3.sh`): the host root
`.venv/bin/alembic` console script, run from `backend/`, with the host `.env` exported. **Never**
`python -m alembic`.

```bash
cd /home/shomonrobie/amsdp
set -a; . ./.env; set +a
cd backend
../.venv/bin/alembic current      # expect d1a4c7e92b38
../.venv/bin/alembic heads        # expect exactly one head: a7c4f1e93b58 (head)
```

Then, **for each revision in order**, one command, its own verification, and stop on any non-zero exit:

| Step | Command | Verified by | Expected change |
|---|---|---|---|
| 7.1 | `../.venv/bin/alembic upgrade b7f3c1a90d24` | `alembic current`; `psql` `alembic_version`; table count | 35 → 37 tables |
| 7.2 | `../.venv/bin/alembic upgrade c4e7a1b93f28` | same | 37 → 40 |
| 7.3 | `../.venv/bin/alembic upgrade d5b9e3f1a742` | same | 40 (3 columns on new tables) |
| 7.4 | `../.venv/bin/alembic upgrade a3f7c1d9e5b2` | same | 40 (`appointments.hold_expires_at` + index) |
| 7.5 | `../.venv/bin/alembic upgrade c6f2a9d4e7b1` | same | 40 → 41 (`organizations` column, `patients` unique index) |
| **7.6** | **re-run the `dup_active_queue` query from §G.4**; it **must still be 0** | — | — |
| **7.6b** | `../.venv/bin/alembic upgrade e9b4c2f7a1d3` | `alembic current`; `psql` `alembic_version`; `\d queue_entries` shows `uq_queue_active_appointment` | 41 (one partial unique index) |
| 7.7 | `../.venv/bin/alembic upgrade d7c1e9f4a2b6` | same | 41 → 42 |
| 7.8 | `../.venv/bin/alembic upgrade f4b2d8e6a1c9` | same | 42 → 43 |
| 7.9 | `../.venv/bin/alembic upgrade a7c4f1e93b58` | same | 43 → **46**; head |

```bash
# after each step — independent of Alembic:
docker compose exec db psql -U amsdp -d amsdp -c "select version_num from alembic_version;"
docker compose exec db psql -U amsdp -d amsdp -tAc \
 "select count(*) from information_schema.tables where table_schema='public';"
```

Rules for this step: **a non-zero exit, an unexpected `version_num`, or an unexpected table count stops the chain
at that revision** (§C.3, second row). The database is left at the last good revision; the stack still runs the old
images; the failure is reported with the exact Alembic output. **Nothing is retried, downgraded or restored.**

---


### G.8 Safeguard D — rebuild and recreate the affected images

```bash
cd /home/shomonrobie/amsdp
_tools/amsdp_rebuild.sh --check          # read-only: what changed, what would rebuild
_tools/amsdp_rebuild.sh --all            # eight backends + frontend; db is not rebuilt
_tools/amsdp_rebuild.sh --verify         # readiness + verification probes on the running stack
```

`--all` is the right call rather than "the minimum set": `backend/common` (18 files) is copied into **all eight**
backend images and `frontend` changed as well (§D.1), so the minimum set *is* all nine. The script never runs
`down`, never removes a volume, never re-seeds, never resets, and never prints `.env` values. **No migration, no
seed, no cleanup, no `.env` edit** — the deployment is application code and images only (`.clinerules` §15.4 D).

### G.9 Safeguard E — verify the deployed state

| # | Check | Expected |
|---|---|---|
| 1 | `git rev-parse HEAD` on host | `8c3ed174757c1fccbc0025d109e208b76deed099` |
| 2 | Image build time for the nine rebuilt images | today (the pre-release images were 2026-12-08 / 2026-12-09) |
| 3 | `docker compose ps` | 10 / 10 `healthy` |
| 4 | `docker inspect -f '{{.RestartCount}}'` per container | `0` on every container |
| 5 | `docker compose logs --tail=100` per service | no traceback; no `AMSDP_JWT_SECRET is not set`; no credential in any line |
| 6 | `curl -s http://127.0.0.1:3100/health` and the public base URL's `/health`, `/ready` | HTTP 200, `status` healthy/ready |
| 7 | `psql`: `select version_num from alembic_version` | **`a7c4f1e93b58`** |
| 8 | `psql`: table count in `public` | **46** |
| 9 | `psql`: the eight counts from §G.4 | **identical** to the §G.4 snapshot — the migrations add no rows |
| 10 | `psql`: `audit_events` count | *at or slightly above* the §G.4 value — the running stack appends login/view events; **no** mass insert, no delete |
| 11 | `psql`: `select count(*) from queue_entries where appointment_id is not null … group by … having count(*)>1` | still **0** |
| 12 | Browser smoke on `AMSDP_PUBLIC_BASE_URL` (staff sign-in, orgs, patients, doctors, schedule, queue, audit) | every page loads, no console error; sign-in with the demo account works (values never quoted — §12) |
| 13 | Untracked host-only paths (§G.2) | still present, unchanged |
| 14 | `git status --porcelain` | exactly the same lines as §G.2 |

Numbers 9 and 10 are the two that catch a silent data event; 8 catches a partial migration; 4 catches a crash loop.
**A failed check is reported as found, with its evidence** — it is not re-run until it "looks green".

---


### G.10 The optional rollback demonstration — only if C4 says yes

Performed **after** G.9 passes. `git revert <release commit>` on the published branch → push (§14.1 steps 4–8) →
bundle to host (same sequence as G.3) → `_tools/amsdp_rebuild.sh --all --no-cache` → `--verify` → re-read counts →
then revert-of-the-revert through the same path. If C4 says no, this step is skipped and that is recorded.

### G.11 Post-deployment acceptance — the §H workflows

Work through §H with the operator named under C1, in the agreed observation period. Each workflow records pass/fail
and its evidence; a failure is written up and (if it is a regression) triggers §C.3 rollback.

### G.12 Record and publish the outcome

1. Write the deployment record to `docs/deployment/` (`.clinerules` §11) with: the deployed SHA, the nine
   revision results, the backup file/SHA-256 and restore-test line, the rebuild output, the §G.9 table, and the §H
   results.
2. Record the bundle used and the transport gap (`A-F1`) with what the PO decided (C2).
3. Update `AMSDP_Work_Package_Execution_Register_V1.0.md`, `AMSDP_Docs_Index_V1.0.md` and the VS-16 checklist
   outcome — status words only as earned (§7: IMPLEMENTED / TESTED / VERIFIED / ACCEPTED).
4. Publish per §14.1.

### G.13 What the window does **not** do

No seed, reset, or data cleanup; no `.env` or credential change; no volume or `down -v`; no dependency-down drill;
no new product behaviour; no force-push; no `PO-10` network change; no deletion of the stray branch rows; no
migration downgrade. Any of these needs its own decision.

---


## §H — The Product Owner's verification checklist (16 workflows)

**All 16 are NOT RUN.** They are executed by the operator after §G.9, on the deployed stack, against synthetic
demo data with the demo accounts (credentials read from the owner document; **never quoted** into any record —
`.clinerules` §3). Route names are the real pages in `frontend/pages/`. Role vocabulary (behavioural):
`super_admin`, `org_admin`, `branch_admin`, `receptionist`, `doctor`, `floor_assistant`, `doctor_assistant`,
`assistant`; platform plane: `platform_admin`, `platform_ops`, `platform_support`.

| # | Workflow — role → page | Action and expected result | Negative test (must fail closed) | Status |
|---|---|---|---|---|
| **W1** | Staff sign-in — any staff role → `/login` | Username + password → sign-in succeeds, lands on `/dashboard`; the token carries the principal's org/branch | Wrong password → 401 with a generic message; repeated attempts are throttled (429) | NOT RUN |
| **W2** | Public site — unauthenticated → `/`, `/features`, `/pricing`, `/solutions`, `/faq`, `/demo`, `/contact`, `/about`, `/privacy`, `/terms` | Each page renders in the chosen language; **no** authenticated API call is made; the staff sign-in link goes to `/login` | No page reveals tenant data; `/api/v1/...` without a token → 401/403 | NOT RUN |
| **W3** | Organisation create — `super_admin` → `/orgs` | Create an organisation with a type from the vocabulary → 201, appears in the list, audit event written | Free-text/unknown type → 422; `org_admin` calling the same endpoint → denied (not 200) | NOT RUN |
| **W4** | Branch lifecycle — `org_admin` → `/branches` | Create, edit, **retire**, **restore** a branch → state changes, each step audited | `branch_admin` creating a branch → denied; another organisation's branch id → **404** | NOT RUN |
| **W5** | Branch administrator boundary — `branch_admin` → `/staff`, `/branch-overview` | Can read and write **own** branch staff only; the UI offers no other branch | Same id under a sibling branch or another org → **404** (not 403): the existence oracle is closed | NOT RUN |



| # | Workflow — role → page | Action and expected result | Negative test (must fail closed) | Status |
|---|---|---|---|---|
| **W6** | Staff onboarding — `org_admin` → `/onboarding` | Submit an onboarding request → 201; **replaying the same request returns the same request, not a second one** | Replay with a different payload on the same key → conflict, not a duplicate; `receptionist` → denied | NOT RUN |
| **W7** | Invitations and effective-dated roles — `org_admin` → `/staff-roles` | Invite a staff member; the invitation reports truthfully that **no message was sent**; assign a role with a future `effective_from`, then **cancel** the scheduled assignment → history keeps every row | Assigning a second operational role to the same staff member → 409; `branch_admin` granting a role at/above their own → denied | NOT RUN |
| **W8** | Scoped assistant roles — `floor_assistant` / `doctor_assistant` → `/scheduling`, `/queue` | Each role sees only its floor / its doctor's scope; the floor/doctor scope is enforced server-side | Same request with another floor's or doctor's id → **404**; `assistant` (legacy) reads nothing it should not | NOT RUN |
| **W9** | Doctor directory and BMDC — `org_admin` → `/doctors`, `/doctor-directory-settings` | Create a doctor with a valid BMDC → saved; verification state shown **truthfully** as unverified; evidence recorded and audited | Malformed BMDC → 422; same BMDC twice in one org → 409; the UI never shows "verified" without a verification | NOT RUN |
| **W10** | Schedules, extra sessions and blocks — `org_admin` / `branch_admin` → `/schedules`, `/schedule-blocks`, `/schedule-requests` | Add an extra session for a date; request a schedule change and see it through the request page | Overlapping block/session → rejected with a clear conflict; a `receptionist` write → denied | NOT RUN |



| # | Workflow — role → page | Action and expected result | Negative test (must fail closed) | Status |
|---|---|---|---|---|
| **W11** | Booking holds — `receptionist` → `/appointments`, `/scheduling` | Book an appointment → the hold appears with an expiry; confirm within the hold → appointment created | Using an expired hold → 409/410; someone else's hold → **404** | NOT RUN |
| **W12** | Queue check-in — `receptionist` → `/queue` | Check an appointment in → one queue entry; the public display `/queue-display/[org]/[branch]` and the slip `/slip/[entryId]` show it; the tracking link `/track/[token]` works | **Double check-in of the same appointment returns the same entry** (idempotent) — no second active row, which is exactly what `uq_queue_active_appointment` now enforces; cancel twice → one cancellation | NOT RUN |
| **W13** | Patient self-service — `/patient` (no staff token) | The mobile patient page loads and explains that sign-in needs a contact-verification channel that is **not configured** | Sign-in attempt → refused with the honest "not configured" message — **this is the expected outcome** (`POB-27` point 5, `WPA-13` deferred). No patient token is issued | NOT RUN |
| **W14** | Audit and redaction — `org_admin` → `/audit` | The audit page lists events newest-first, filterable; the new slices' events appear | A denied cross-org request **is recorded as a denial**, and **no** request body, token or password appears in the row or the service log | NOT RUN |



| # | Workflow — role → route | Action and expected result | Negative test (must fail closed) | Status |
|---|---|---|---|---|
| **W15** | **API-only slices** (no screen in this release) — curl with a staff token | **VS-11** `GET /api/v1/platform/organizations`, `GET /api/v1/platform/health`; a **platform** principal raises `POST /api/v1/platform/support-grants`, the **tenant** answers `POST /api/v1/orgs/{org_id}/support-grants/{grant_id}/consent`, then `…/revoke`; `GET …/business-summary` returns aggregates. **VS-12** `GET /api/v1/verification/channel`; `POST /api/v1/self/verification/challenges`. **VS-13** `GET /api/v1/payments/provider-status`; `POST /api/v1/appointments/{id}/payments`; `POST /api/v1/payments/{id}/refunds`; `GET /api/v1/payments/reconciliation` | A platform token **without a consented grant** reading a tenant's summary → **404**; a grant past its expiry → refused; a challenge request or a provider call → the honest "channel/provider not configured" answer; an over-refund → rejected; **no card field is accepted or stored** | NOT RUN |
| **W16** | Language, locale and narrow screen — any role → header language switcher | Switch English ↔ বাংলা: the UI, the queue announcement and the date/number format follow; reload keeps the choice (`/workspace` shows it) | A narrow 360 px viewport has no horizontal scroll on `/login`, `/patient`, `/queue`; contrast meets the `D-3`/`D-5` decisions on the audited elements | NOT RUN |

**Recording a workflow.** For each of W1–W16 the operator records: pass/fail, the account role used, the request or
click, the observed response or screenshot reference, and the audit-event id where one is expected. A failure is a
finding; a workflow that cannot be executed closes as **gap** with its reason (W13's happy path is *designed* to be
unavailable until an SMS provider exists). Evidence is written to `docs/testing/` (`.clinerules` §11).

---


## §I — Readiness verdict

### I.1 The verdict

> **READY FOR PRODUCT OWNER DEPLOYMENT AUTHORIZATION.**
> The candidate is **not deployed** and the host has **not been mutated**. The release candidate
> `8c3ed174757c1fccbc0025d109e208b76deed099` is a fast-forward from the host's `90a081fb…`; its nine-migration chain
> re-verifies with one head (`a7c4f1e93b58`) and the single data-dependent gate measures **0**; the affected test
> selections pass; the transport, backup, restore and rollback procedures are written and their tools are present.
> The deployment may begin **when the Product Owner opens the window (C1) and answers the six conditions below.**

This is a readiness statement, **not** an ACCEPTED state: per `.clinerules` §7 nothing here is VERIFIED (no
independent artefact yet confirms the deployed behaviour) and nothing is ACCEPTED (no Product Owner signature on a
deployment). The five VERIFIED items a successful window would produce are named in §G.9.

### I.2 The six conditions the verdict rests on

| ID | Condition | Why it is needed | Consequence if unanswered |
|---|---|---|---|
| **C1** | **Open the deployment window** — date, operator, observation period | `.clinerules` §15 authorises routine deployment but the window is a Product Owner act (`D-2`) | Nothing happens; the host stays at `90a081fb…`, revision `d1a4c7e92b38` |
| **C2** | **Transport** — accept the verified bundle **or** repair the host GitHub credential (`O-7`), or both | `A-F1`: the host cannot fetch from GitHub; the bundle is verified and its import exercised | No path to deliver the candidate; deployment blocked |
| **C3** | **Authorise the restore-test database** — `_tools/pg_restore_test.sh` creates and drops `amsdp_restore_test` on the `db` server | `.clinerules` §13.5/§15.3 reserves database creation for explicit approval | Backup restorability cannot be proven; **the backup gate fails and the deployment must not proceed** |
| **C4** | **Decide the rollback demonstration** — include the revert-and-revert-back demonstration (`G.10`) in the window, or record it as not demonstrated | the demonstration writes revert commits and rebuilds the stack twice | The criterion stays open; a needed rollback still follows §C.3 |
| **C5** | **Decide the host JWT / environment default** — accept the development signing key (`dev-synthetic-key-replace-in-prod`) and development mode on the LAN demo host, **or** authorise a credential change as a separate, later act | `A-F3`: the host `.env` sets no `AMSDP_JWT_SECRET`, no `AMSDP_ENV`, no `AMSDP_TRACKING_PEPPER` | Accepted risk stands unrecorded, or the deployment is blocked on a change that is out of scope for it |
| **C6** | **Name the operator for §H and acknowledge the three provider gaps** — W13 patient self-service sign-in stays unavailable (no SMS provider), VS-13 provider flows stay disabled, VS-11/12/13 have no screen | these are by design (`POB-27`, `WPA-13`, `D-2` scope) | The acceptance walks would record predictable failures as if they were defects |

---


### I.3 Status register — what is closed by this report and what is not

| Item | Status after this report | Where |
|---|---|---|
| Candidate identified, published, fast-forwardable from the host | **TESTED** (local `merge-base` exit 0, bundle verified) — not VERIFIED on the host | §A |
| Migration chain re-verified, one head, all downgrades present | **TESTED** (read of the tree) | §B |
| `D-1.f` duplicate-active-queue gate | **TESTED** — 0 today; re-measured in the window | §B.3, §G.4 |
| Backup of the current state taken and proven | **OUTSTANDING** — window, needs C3 | §C.2 |
| Restore verification | **OUTSTANDING** — window, needs C3 | §C.2, §G.6 |
| Rollback procedure | Written; **not demonstrated** — needs C4 | §C.3–C.4 |
| Backend VS-07…VS-13 and VS-15 selections | **TESTED** this session on `amsdp_test` | §E |
| Frontend suite and production build | **TESTED** this session | §E |
| Full backend suite / CI on the candidate | **Not verified this session** — no claim | §E |
| Host deployment execution (fetch, ff, migrate, rebuild, restart) | **Not done** — out of scope | §0, §15 |
| VS-14 browser checks; VS-15-OPEN-01; dependency-down drill | **OPEN / not authorised** | §E, §F.2 |
| Post-deployment acceptance workflows W1–W16 | **NOT RUN** | §H |
| `PO-10` PostgreSQL LAN exposure | **Open decision**, untouched | §F.2 / R5 |

---


## §J — Governance and skill compliance (`.clinerules` §6)

### J.1 Routing applied (`.clinerules` §4)

| Domain in this task | Governance applied | Skill slot |
|---|---|---|
| Docker, deployment, ports, infrastructure | §13 (database access, read-only), §15 (standing authority — **not exercised for mutation**), `AMSDP_VS-16_Deployment_Checklist_V1.0`, `AMSDP_VS-16_Rollback_Procedure_V1.0`, `AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0`, `AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0` (Amendments A-1, A-2), `docker-compose.yml` | **None installed** (`.clinerules` §5) → governance documents used instead |
| Database schema, migrations | `AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0`, Alembic chain, `backend/common/models.py` | None installed |
| Authentication / authorisation | `backend/common/auth.py` (JWT resolution), `backend/common/permissions.py` (role vocabulary), `backend/identity/main.py` (staff sign-in), `AMSDP_POB-27_…Decision_Record_V1.0`, Business Rules §7–8 | None installed |
| Multi-tenant data isolation | `backend/common/auth.py` scope checks; VS-15 reconciliation and sweep evidence | None installed |
| Audit / observability | `backend/common/audit.py`; baseline `audit_events` count; redaction test | None installed |
| Documentation | §11 (output location), §12 (reading), `AMSDP_Docs_Index_V1.0`, migration manifest | None installed |

**No skill was used, claimed or invented.** No formal skill package is installed in this workspace (§5).

### J.2 Non-negotiables (§3) — evidence of compliance

- **Secrets never exposed.** Only `.env` **key names** are recorded; no JWT material, password, connection string or
  private key appears in this report, in the evidence files or in a command-line argument. The bundle contains only
  Git objects of the published branch.
- **Server-side enforcement untouched.** No access-control code, permission map or scope check was modified.
- **Fail-closed / 404 rule untouched.** Read and cited, not altered.
- **Tenant key.** No schema was changed anywhere in this task; no migration was executed.
- **Audit trail.** No row was deleted, truncated or rewritten; the baseline count is recorded (§A.4), not modified.
- **Honest status.** Every claim carries a §7 word; skipped and unrun suites are listed verbatim (§E); nothing is
  called VERIFIED or ACCEPTED (§I.1).
- **No destructive Git.** Only read-only Git commands ran; nothing was reset, cleaned, stashed or checked out.

### J.3 Environment rules (§13) and deployment authority (§15)

- The Ubuntu host was reached **only** over the established SSH path and **only** for read-only inspection (§13.3–13.4).
- No database was created, dropped, migrated, seeded or written on the host; `amsdp` was read, never written; no
  business record was touched (§13.5).
- The local test database `amsdp_test` with the least-privilege role `amsdp_test_runner` was used for the backend
  test runs; the application database `amsdp` was never used as a test target (§13.5).
- **§15 was not exercised for any mutating act.** No fetch/checkout, no migration, no image build, no restart, no
  credential change, no volume operation. The standing authority remains available for the window.

### J.4 Deviations and exceptions

| # | Deviation | Reason | Status |
|---|---|---|---|
| 1 | The checklist step "fetch the candidate on the host" cannot run (`A-F1`) and is replaced by a verified Git bundle delivered over the existing SSH path | host GitHub credential absent; `O-7` open | Proposed; **needs C2** |
| 2 | The pre-existing `backups/` dumps were inspected but **not** restore-tested | a restore test creates a scratch database (C3) and the existing dumps are not the state to be protected | Declared, not hidden |
| 3 | `D-1.f` hold lifted by the Product Owner's instruction of 2026-12-17 | owner decision; the prior `HELD` record is preserved as an addendum, not rewritten | Applied in §B; recorded in the decision register and checklist addendum |

### J.5 Where this report is written, and the index

- **Location:** `docs/deployment/AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0.md` (`.clinerules` §11).
  No existing document was moved, renamed, overwritten or deleted; no manifest entry is required.
- **Index:** `docs/governance/AMSDP_Docs_Index_V1.0.md` updated in the same work package (§12).
- **Companion updates in the same work package:** `AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md`
  (addendum: `D-1.f` lift), `AMSDP_VS-16_Deployment_Checklist_V1.0.md` (B3 transport sequence),
  `AMSDP_Work_Package_Execution_Register_V1.0.md` (work package record).

**End of report.**
