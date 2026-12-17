# AMSDP — Release `8c3ed17…` Ubuntu Deployment Execution Record

**Document ID:** `AMSDP_Release_8c3ed17_Ubuntu_Deployment_Execution_Record_V1.0`
**Instruction of record:** `AMSDP-PO-DEPLOY-EXECUTE-2026-12-17-01` (Product Owner, 2026-12-17): window **OPEN**; Cline is the operator; C1–C6 answered.
**Date:** 2026-12-17
**Author:** Cline (agent), Windows development workstation `E:\amsdp`
**Procedure of record executed:** `docs/deployment/AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0.md` §G, steps G.1–G.9, under its §I.2 conditions C1–C6 as answered by the Product Owner.
**Release deployed:** `8c3ed174757c1fccbc0025d109e208b76deed099` (branch `hackathon-mvp`)
**Status:** **DEPLOYED — HALTED AT THE G.8 READINESS PROBE (F-1) — NOT ACCEPTED**
**Written to:** `docs/deployment/` (`.clinerules` §11). **No document was moved or renamed.**

---

## §0 — What this is, what happened, and what it is not

This record documents the authorised deployment window of 2026-12-17 in which the Product Owner
(instruction `AMSDP-PO-DEPLOY-EXECUTE-2026-12-17-01`) opened the deployment window and named Cline the
operator, with the six readiness conditions answered: **C1** window open now · **C2** use the verified Git
bundle, do not change GitHub credentials or the host remote · **C3** authorised to create/use/drop only the
restore-test database `amsdp_restore_test` · **C4** the rollback demonstration is **deferred** (recorded as
not demonstrated) · **C5** demo-only data accepted; keep the development JWT key and `.env` as they are; do
**not** change credentials, JWT secret, tracking pepper or `AMSDP_ENV` · **C6** the Product Owner personally
runs the 16 workflows W1–W16 afterwards; SMS, payment-provider and VS-11/12/13 screens are not delivered and
their outcomes are recorded as unavailable.

| Gate | Outcome |
|---|---|
| G.1 preconditions | **PASS** (one recorded deviation **D-1**: workstation HEAD is two docs-only commits past the release commit) |
| G.2 host inspection (safeguard B) | **PASS** — `hackathon-mvp` @ `90a081fb…`, exactly three host-only untracked paths, 10/10 healthy, `RestartCount` 0 |
| G.3 bundle delivery + fast-forward (safeguard A) | **PASS** — bundle SHA matched, `bundle verify` ok, `--ff-only` to `8c3ed17…` |
| G.4 in-window pre-migration snapshot | **PASS** — `d1a4c7e92b38`, 35 tables, counts captured |
| G.5 fresh backup + archive proof (safeguard C) | **PASS** — `amsdp_amsdp_20261217-220212.sql.gz`, 1,829,848 B, SHA-256 `e170ac9a…8fa2e565` |
| G.6 restore verification (C3) | **PASS** — `RESTORE VERIFIED — temp database dropped.` |
| G.7 nine migrations, one revision at a time | **PASS** — 35 → 37 → 40 → 40 → 40 → 41 → 41 → 42 → 43 → 46; final revision `a7c4f1e93b58` |
| G.8 rebuild nine images (safeguard D) | **IMAGES REBUILT AND NINE CONTAINERS RECREATED — script exit 1 on the frontend readiness probe (F-1)** |
| G.9 verification (safeguard E) | **12 of 14 checks PASS, 1 expectation mismatch (F-2), 1 not run (browser smoke — C6, Product Owner)** |
| G.10 rollback demonstration | **NOT DONE — deferred by C4** |
| G.11 §H workflows W1–W16 | **NOT RUN — Product Owner (C6)** |

**What this is not.** It does not mark the release PO-ACCEPTED. The Product Owner has not signed the
deployed state. The window stopped where the PO instruction said it must: on a failed command, without
retrying, skipping or improvising (see §4 F-1 and §6).

---

## §1 — G.1–G.3: preconditions, host inspection, bundle transport and fast-forward

### §1.1 G.1 — workstations preconditions (safeguard A, source side)

| Item | Measured |
|---|---|
| Repository | `E:\amsdp`, branch `hackathon-mvp` |
| Workstation HEAD | `c1a415ae7c1ccb0eee72e9c2def5b419f293c9d9` (the publication record of the readiness package, docs-only, two commits after the release commit) |
| `origin/hackathon-mvp` | `c1a415ae7c1ccb0eee72e9c2def5b419f293c9d9` |
| Working tree | clean except the two pre-existing untracked artefacts (`_tools/wpa1_routes.tsv`, a stray PowerShell-fragment file); `var/` is gitignored |
| Transport bundle | `var/amsdp_release_8c3ed17.bundle`, **2,276,570 bytes**, SHA-256 `c5055e25d0f7fe5e813a92fc63f45b6a4aa09ef09d076e4e3bd958121dca014d` |

**Deviation D-1 (recorded, not a stop).** The PO instruction names `8c3ed17…` as the release to deploy; the
workstation branch has since advanced by two documentation-only commits (`7350fca…` readiness package,
`c1a415a…` its publication record). The bundle — built and verified before this session — delivers **exactly**
`8c3ed174757c1fccbc0025d109e208b76deed099`. Deploying the bundle therefore deploys precisely the named
release and nothing else. No documentation commit from the workstation was pushed to the host.

### §1.2 G.2 — host inspection before any change (safeguard B)

Read-only over `ssh -o BatchMode=yes shomonrobie@192.168.68.108`:

| Item | Measured before the window touched anything |
|---|---|
| Repository | `/home/shomonrobie/amsdp`, branch `hackathon-mvp` |
| Host HEAD | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` |
| `git status --porcelain` | exactly three lines: `?? docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `?? docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `?? docs/qwaiting/` |
| Containers | 10 / 10 `Up … (healthy)`; `RestartCount` **0** on all ten |
| `_tools/` | `pg_backup.sh`, `pg_restore_test.sh`, `amsdp_rebuild.sh` present, executable (`-rwxrwxr-x`) |
| `backups/` | newest pre-existing dump `amsdp_amsdp_20261208-180434.sql.gz` — **not** accepted as the in-window backup (readiness report A-F2) |

### §1.3 G.3 — deliver the verified bundle, fast-forward only (C2)

| Step | Command (host unless stated) | Result |
|---|---|---|
| transfer | `scp var\amsdp_release_8c3ed17.bundle shomonrobie@192.168.68.108:/tmp/…` (from Windows) | exit 0, 2,276,570 B |
| verify hash | `sha256sum /tmp/amsdp_release_8c3ed17.bundle` | `c5055e25d0f7fe5e813a92fc63f45b6a4aa09ef09d076e4e3bd958121dca014d` — matches |
| verify bundle | `git bundle verify /tmp/amsdp_release_8c3ed17.bundle` | exit 0 — contains `8c3ed17… refs/heads/hackathon-mvp`; requires `90a081fb…`; "is okay" |
| list heads | `git bundle list-heads …` | `8c3ed174757c1fccbc0025d109e208b76deed099 refs/heads/hackathon-mvp` |
| objects | `git cat-file -t 90a081fb…` / `git cat-file -t 8c3ed17…` | `commit` / `commit` |
| import | `git fetch /tmp/amsdp_release_8c3ed17.bundle hackathon-mvp` | exit 0 → `FETCH_HEAD` only; no branch moved |
| ancestry gate | `git merge-base --is-ancestor HEAD 8c3ed17…` | exit 0 → **FAST_FORWARD_OK** |
| fast-forward | `git merge --ff-only 8c3ed174757c1fccbc0025d109e208b76deed099` | exit 0 — `Updating 90a081f..8c3ed17` / `Fast-forward` |
| post-check | `git rev-parse HEAD`; `git status --porcelain` | `8c3ed174757c1fccbc0025d109e208b76deed099`; **the same three untracked lines, unchanged** |
| tidy | `rm -f /tmp/amsdp_release_8c3ed17.bundle` | removed |

No `reset`, no `clean`, no force-push, no rebase; the host-only untracked paths are byte-preserved. The host
`origin` remote was not touched (C2).

---

## §2 — G.4–G.6: in-window snapshot, fresh backup, restore verification

### §2.1 G.4 — the in-window pre-migration snapshot (comparison baseline)

Read inside the `db` container with a read-only SQL file (`psql -X -t -A -v ON_ERROR_STOP=1 -f -`):

| Item | Measured |
|---|---|
| Identity | `amsdp` \| `amsdp` \| `NULL_UNIX_SOCKET` (container-internal socket, no host port) |
| `alembic_version` | `d1a4c7e92b38` |
| Tables in `public` | **35** |
| `organizations` | 422 |
| `branches` | 268 |
| `staff_users` | 1749 |
| `doctors` | 605 |
| `patients` | 2994 |
| `appointments` | 2407 |
| `queue_entries` | 49 |
| `audit_events` | 21310 |
| Duplicate active-queue groups (the `D-1.f` / §2 precondition) | **0** |

### §2.2 G.5 — fresh backup, archive proof, off-host copy (safeguard C)

`_tools/pg_backup.sh` (exit 0) wrote `backups/amsdp_amsdp_20261217-220212.sql.gz`:

| Proof | Result |
|---|---|
| Size | **1,829,848 B** compressed; 10,097,884 B uncompressed (81.9 %) |
| SHA-256 | `e170ac9a7d6fb38db755dabfa407da30a1fd0a9a7d9650db25003a408fa2e565` |
| Integrity | `gzip -t` → **GZIP_OK** |
| Completion marker | `-- PostgreSQL database dump complete` present in the tail |
| `COPY` blocks | **35** — matches the 35 tables |
| Five required tables present as `COPY` | `public.appointments`, `public.branches`, `public.organizations`, `public.patients`, `public.staff_users` |
| DDL statements (`CREATE TABLE` / `CREATE UNIQUE INDEX`) | 42 |
| Row-count spot check by the tool | `organizations=422`, `patients=2994` — matches §2.1 |
| Off-host copy | `scp` to `E:\amsdp\var\amsdp_amsdp_20261217-220212.sql.gz`; Windows `Get-FileHash -Algorithm SHA256` → **same hash**, 1,829,848 B; `var/` is gitignored (`.gitignore:50 /var/`), so it cannot enter a commit |

### §2.3 G.6 — restore verification into the throwaway database (C3)

`_tools/pg_restore_test.sh backups/amsdp_amsdp_20261217-220212.sql.gz` (exit 0):

| Step | Output |
|---|---|
| 1/5 | `DROP DATABASE` / `CREATE DATABASE` → empty `amsdp_restore_test` created |
| 2/5 | restore OK |
| 3/5 | Tables: **35** |
| 4/5 | organizations 422 · branches 268 · staff_users 1749 · patients 2994 · appointments 2407 · audit_events 21310; alembic head `d1a4c7e92b38` |
| 5/5 | `SQLAlchemy probe OK: staff_users=1749, alembic=d1a4c7e92b38` |
| cleanup | temp database dropped — **`RESTORE VERIFIED — temp database dropped.`** |

Follow-up read of `pg_database` confirms `amsdp_restore_test` no longer exists; remaining databases are the
pre-existing `amsdp`, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test`, `amsdp_test`, `postgres`,
`template0`, `template1`. No other database was created, altered or dropped. The gate to begin migrating was
therefore satisfied before the first `alembic upgrade`.

---

## §3 — G.7: the nine migrations, one revision at a time

### §3.1 Pre-flight, and deviation D-2 (runbook correction)

| Check | Result |
|---|---|
| `cd backend && ../.venv/bin/alembic heads` (offline) | exit 0 — single head `a7c4f1e93b58 (head)` |
| `../.venv/bin/alembic current` with only the host `.env` sourced | **exit 1** — `RuntimeError: AMSDP_DATABASE_URL is not set and alembic.ini defines no sqlalchemy.url.` (`backend/alembic/env.py` lines 47–54) |

**D-2.** Readiness report §G.7 says to run Alembic "with the host `.env` exported". The host `.env` (key names
only: `AMSDP_DEMO_PASSWORD`, `AMSDP_PUBLIC_BASE_URL`, `POSTGRES_PASSWORD`) does **not** define
`AMSDP_DATABASE_URL` — compose derives it inside the containers, the host venv does not. The refusal is by
design. Resolution, host-side and without printing the value: a small operator script sourced `.env` and
exported `AMSDP_DATABASE_URL=postgresql+psycopg2://amsdp:<POSTGRES_PASSWORD>@127.0.0.1:5433/amsdp` — the same
DSN shape `_tools/pg_restore_test.sh` line 35 already builds for the host venv — then ran
`../.venv/bin/alembic`. The password was never echoed, logged or written to any file. **The runbook (§G.7)
needs this line corrected**; no code, `.env` or credential was changed (C5).

### §3.2 The chain as executed

Every step: `../.venv/bin/alembic upgrade <rev>` from `backend/` using the host `.venv` (never `python -m
alembic`), followed by `alembic current` **and** an independent `psql` read of `alembic_version` and the
table count inside the `db` container.

| # | Revision | Migration | `upgrade` exit | `alembic current` | `psql alembic_version` | Tables before → after | Expected |
|---|---|---|---|---|---|---|---|
| 1 | `b7f3c1a90d24` | add_onboarding_requests_and_staff_memberships | 0 | `b7f3c1a90d24` | `b7f3c1a90d24` | 35 → **37** | 37 ✓ |
| 2 | `c4e7a1b93f28` | add_staff_invitations_and_role_assignments | 0 | `c4e7a1b93f28` | `c4e7a1b93f28` | 37 → **40** | 40 ✓ |
| 3 | `d5b9e3f1a742` | add_operational_role_floor_scope | 0 | `d5b9e3f1a742` | `d5b9e3f1a742` | 40 → **40** | 40 ✓ |
| 4 | `a3f7c1d9e5b2` | add_appointment_hold_expires_at | 0 | `a3f7c1d9e5b2` | `a3f7c1d9e5b2` | 40 → **40** | 40 ✓ |
| 5 | `c6f2a9d4e7b1` | add_patient_accounts | 0 | `c6f2a9d4e7b1` | `c6f2a9d4e7b1` | 40 → **41** | 41 ✓ |
| 6 | `e9b4c2f7a1d3` | add_active_queue_entry_uniqueness | 0 | `e9b4c2f7a1d3` | `e9b4c2f7a1d3` | 41 → **41** | 41 ✓ |
| 7 | `d7c1e9f4a2b6` | add_platform_support_grants | 0 | `d7c1e9f4a2b6` | `d7c1e9f4a2b6` | 41 → **42** | 42 ✓ |
| 8 | `f4b2d8e6a1c9` | add_account_verification_challenges | 0 | `f4b2d8e6a1c9` | `f4b2d8e6a1c9` | 42 → **43** | 43 ✓ |
| 9 | `a7c4f1e93b58` | add_payments_and_refunds | 0 | `a7c4f1e93b58 (head)` | `a7c4f1e93b58` | 43 → **46** | 46 ✓ |

All nine reported `Running upgrade … -> …, <name>` and `Context impl PostgresqlImpl / Will assume
transactional DDL`. No step was skipped, combined or retried; no downgrade was run.

### §3.3 The `D-1.f` precondition — re-measured immediately before `e9b4c2f7a1d3`

After step 5 and before step 6, the duplicate-active-queue query was re-run: **0 duplicate groups**
(revision `c6f2a9d4e7b1`, 41 tables, counts still 422 / 268 / 1749 / 605 / 2994 / 2407 / 49 / 21310). The
gate held; step 6 proceeded. After step 6 the partial unique index exists as designed:

`uq_queue_active_appointment` — `CREATE UNIQUE INDEX uq_queue_active_appointment ON public.queue_entries
USING btree (organization_id, appointment_id) WHERE ((appointment_id IS NOT NULL) AND ((status)::text = ANY
((ARRAY['waiting','called','in_consultation','skipped']::character varying[])::text[])))`

### §3.4 Database state after the chain

`alembic_version = a7c4f1e93b58`, **46** tables, duplicate-active-queue groups **0**, and the §2.1 counts
**identical** (organizations 422 · branches 268 · staff_users 1749 · doctors 605 · patients 2994 ·
appointments 2407 · queue_entries 49 · audit_events 21310) — the migrations added no business rows, changed
no existing row count, and appended nothing to the audit trail.

---

## §4 — G.8: rebuild and recreate the nine images — and the failure F-1

### §4.1 Pre-check and a harmless procedural slip (D-3)

`_tools/amsdp_rebuild.sh --check` (exit 0) reported `Uncommitted changes: 5 file(s)` (the host-only untracked
documents and the stray `docs/qwaiting/` files) and `no service source changed — nothing to rebuild`, with the
ten containers on pre-release images (backend created 2026-12-08/09, frontend 2026-12-09). The script diffs the
**working tree** only, so it cannot see the fast-forward; the explicit nine-service list is the correct call
(readiness report §G.8: the minimum set *is* all nine).

**D-3 (harmless).** The first detached invocation lost its target list in shell quoting; the script therefore
took its "no targets → detect → nothing changed" path and ran only its **read-only** `verify()` (10/10 healthy,
`appointments/list` 401, `/appointments` 200). **Nothing was rebuilt or recreated by that run.** It was re-issued
through an operator script file with the explicit target list.

### §4.2 The rebuild as executed

`_tools/amsdp_rebuild.sh appointment audit doctor frontend identity organization patient queuing scheduling`
(wrapper `/tmp/g8_rebuild.sh`; started 2026-12-17T22:08:46+06:00):

| Stage | Result |
|---|---|
| `docker compose build` | nine images built; compose warning "configured to build using Bake, but buildx isn't installed" (falls back to the docker driver; benign) |
| New image creation times | backends `2026-12-17T22:09:14.77` … `22:09:22.89` (+06:00); frontend `2026-12-17T22:10:27.05` (+06:00) |
| Database image | `postgres:16-alpine`, created `2026-11-05T19:09:58Z` — **not rebuilt**; `amsdp-db-1` `Up 2 hours`, **not recreated** |
| `docker compose up -d --no-deps <nine>` | nine containers `Recreated` → `Started` |
| Readiness wait | **FAILED** after 240 s: `ERROR: not ready within 240s. Not ready: frontend` — script exit code **1** |
| Container state at that moment | all ten `Up … (healthy)`; frontend log: `▲ Next.js 14.2.35 … ✓ Ready in 598ms` |

No `down`, no volume operation, no `down -v`, no migration, no seed, no cleanup, no `.env` edit, no restart of
`db` (`.clinerules` §15.4 D).

### §4.3 F-1 — why the readiness gate failed, and what it does and does not mean

- `_tools/amsdp_rebuild.sh` line 152 probes the frontend with `[ "$(http_code "$FRONTEND_URL/")" = "200" ]`, and
  `http_code` (line 139) is `curl -s -o /dev/null -m 3 -w '%{http_code}'` — **no `-L`**, so a redirect is
  reported as its 3xx code.
- This release changes `frontend/pages/index.js` (commit `65fc68e`, "public marketing site and a dedicated staff
  sign-in page"): the old tree rendered the login page at `/` with **200**; the new tree's `getServerSideProps`
  returns `redirect: { destination: '/login', permanent: false }` → **HTTP 307**.
- The container healthcheck is not affected: compose uses
  `node -e "fetch('http://127.0.0.1:3000/').then(r => process.exit(r.ok ? 0 : 1))"` and `fetch` **follows** the
  redirect to `/login` → 200 → healthy.
- Measured: `GET /` → **307**, `Location: http://127.0.0.1:3100/login`; `GET /login` → **200**;
  `GET /appointments` → **200**; `GET /api/v1/appointments/list` without a token → **401**; the eight backend
  `/health/ready` → **200** each.
- `_tools/amsdp_rebuild.sh --verify` (read-only) reproduces the single failure: every service `ok` except
  `frontend … FAILED`, exit **1**; its own deployed-code check still reports
  `http://127.0.0.1:3100/appointments: HTTP 200 (200/307 = page present, 5xx = broken build)`.

**Interpretation, stated plainly.** The services came up, are healthy by their own healthchecks, and serve
correctly; what failed is the rebuild script's **expectation** that `/` returns 200, which the release itself
made obsolete. Under the instruction of record the operator **stopped at the failed command**: the script was
**not** edited, no target was skipped or retried, no `-L` workaround was applied, and no attempt was made to
make the gate pass. Whether to accept the deployment in this state, and whether to update the probe
(`_tools/amsdp_rebuild.sh` line 152 / 139) in a separate authorised work package, is a **Product Owner
decision** (see §7).

---

## §5 — G.9: verification of the deployed state (safeguard E)

Measured after the rebuild, read-only, with the outputs reproduced from this session only.

| # | Check | Expected (report §G.9) | Measured | Outcome |
|---|---|---|---|---|
| 1 | `git rev-parse HEAD` on host | `8c3ed17…` | `8c3ed174757c1fccbc0025d109e208b76deed099` | **PASS** |
| 2 | Image build time (nine rebuilt) | today | backends `2026-12-17T22:09:14`–`22:09:22` (+06:00); frontend `22:10:27`; `db` image `postgres:16-alpine` `2026-11-05` untouched | **PASS** |
| 3 | `docker compose ps` | 10 / 10 healthy | 10 / 10 `Up … (healthy)` | **PASS** |
| 4 | `RestartCount` per container | 0 | **0** on all ten | **PASS** |
| 5 | service logs | no traceback; no `AMSDP_JWT_SECRET is not set`; no credential | `traceback` matches in last 100 lines per service: **0**; `AMSDP_JWT_SECRET is not set`: **0**; error/exception/CRITICAL lines in last 15 min: **0**; no credential appears in any captured line | **PASS** |
| 6 | `/health` (and `/ready`) on `127.0.0.1:3100` and the public base URL | HTTP 200 healthy/ready | **404** on both paths, local and via the public base URL — see **F-2** | **NOT MET (expectation wrong)** |
| 7 | `select version_num from alembic_version` | `a7c4f1e93b58` | `a7c4f1e93b58` | **PASS** |
| 8 | table count in `public` | 46 | **46** | **PASS** |
| 9 | the eight counts from §G.4 | identical | 422 / 268 / 1749 / 605 / 2994 / 2407 / 49 / 21310 — **identical** | **PASS** |
| 10 | `audit_events` | at or slightly above 21310, no mass insert/delete | **21310** — equal to the baseline (no application traffic during the window; no delete, no mass insert) | **PASS** |
| 11 | duplicate-active-queue query | 0 | **0** | **PASS** |
| 12 | browser smoke (staff sign-in, orgs, patients, doctors, schedule, queue, audit) | every page loads, no console error | **NOT RUN** — C6 assigns W1–W16 to the Product Owner | **NOT RUN** |
| 13 | host-only untracked paths (§G.2) | still present, unchanged | all three still present | **PASS** |
| 14 | `git status --porcelain` | same lines as §G.2 | exactly the same three lines | **PASS** |

**Additional probes taken in this session** (supporting evidence for #3/#6): the eight backend
`/health/ready` endpoints each answered **200**; `GET /` → **307** to `/login`; `GET /login` → **200**;
`GET /appointments` → **200**; `GET /api/v1/appointments/list` unauthenticated → **401**.

### §5.1 F-2 — the `/health` expectation in report §G.9 #6

The readiness report's check 6 assumes the frontend serves `/health` (and `/ready`). The frontend tree contains
no such route — `git ls-files frontend | grep -i 'health|ready'` is empty for both the pre-release tree and the
release tree, and the frontend serves HTML 404 on both paths. The expectation was wrong in the report, not a
regression in the release; the frontend's liveness signal is its container healthcheck (compose `fetch` on `/`,
which follows the 307 → 200) and its HTTP responses on real pages. **Report §G.9 #6 needs correcting.**

---

## §6 — What was not done, the rollback posture, and open findings

### §6.1 Not done — and to be read as not done

| Item | Why |
|---|---|
| G.10 rollback demonstration (revert-and-revert-back) | **deferred by C4** — recorded as **not demonstrated** |
| §H workflows W1–W16 (16 items) | **Product Owner personally (C6)** — not run by the operator |
| SMS, payment-provider and VS-11 / VS-12 / VS-13 screens | **not delivered in this release** (report §D.2) — their workflow outcomes must be recorded as unavailable, not as passed |
| Dependency-down drill | prohibited by the instruction (and not authorised under §15) |
| Database downgrade or restore against `amsdp` | prohibited; the backup was proven by the C3 restore test only |
| Seed, reset, data cleanup, business-record edits | prohibited (`D-PICK-1` / stray-branch retirement remain unapproved proposals) |
| `.env`, credential, JWT secret, tracking pepper, `AMSDP_ENV` change | prohibited (C5) — none was made; A-F3 remains an open posture decision |
| `PO-10` PostgreSQL exposure change, firewall/SSH/OS changes | prohibited |

### §6.2 Rollback posture (code only — not demonstrated)

The documented application rollback remains **revert the release on `hackathon-mvp` → publish (§14.1) → bundle to
the host (§G.3 sequence) → `_tools/amsdp_rebuild.sh` on the nine services**. Two honest caveats: (a) the
rollback path was **not exercised** (C4); (b) a code-only rollback would leave the database at
`a7c4f1e93b58` — the nine migrations are additive, but the pre-release code's compatibility with that schema is
**not verified**, and no downgrade is authorised. Note also that the pre-release `index.js` returned 200 on
`/`, so `_tools/amsdp_rebuild.sh --verify` would pass on the pre-release code.

### §6.3 Open findings and the decisions they need

| ID | Finding | Needs |
|---|---|---|
| **F-1** | `_tools/amsdp_rebuild.sh` readiness gate fails on this release: it demands `curl` = 200 on `/`, the release redirects `/` → `/login` (307). Image build, recreate and container health are all good; the gate is a stale expectation. | PO decision: accept the deployment as-is, and (separately, if wanted) authorise a work package to make the frontend probe accept 200/307 — the equivalent of the `--verify` deployed-code check that already accepts 307. **Not changed in this window.** |
| **F-2** | Report §G.9 #6 asks for `/health` + `/ready` on the frontend; no such route exists. | Correct the readiness report's check 6. |
| **F-3** | `_tools/amsdp_rebuild.sh` detects changes from the **working tree only**; after a clean fast-forward it reports "nothing to rebuild". A deployment delivered by checkout can therefore be silently skipped if the operator does not name the services. | Consider a future fix (e.g. compare `HEAD` against the deployed image revision); noted, not changed. |
| **D-2** | Report §G.7 ("host `.env` exported") does not give `alembic` a URL; the DSN had to be derived host-side from `POSTGRES_PASSWORD`. | Correct the runbook line. |
| **A-F3** | Host `.env` sets no `AMSDP_JWT_SECRET` / `AMSDP_ENV` / `AMSDP_TRACKING_PEPPER`; the services fall back to the development signing key. | Unchanged by this window (C5); still an open PO posture decision. |

---

## §7 — Status words (`.clinerules` §7) and what is still owed

| Item | Status | Evidence |
|---|---|---|
| Release content delivered to the host working tree | **VERIFIED** | host `git rev-parse HEAD` = `8c3ed174757c1fccbc0025d109e208b76deed099`; host-only paths unchanged |
| Pre-deployment backup | **VERIFIED** | file + SHA-256 recorded, `gzip -t` OK, marker present, off-host copy hash-equal |
| Restore of that backup | **VERIFIED** | `RESTORE VERIFIED — temp database dropped.`; counts and revision matched |
| Nine migrations | **VERIFIED** per step | `alembic current` and an independent `psql` read agreed after every step; table counts matched the expected sequence |
| Rebuilt images and recreated containers | **VERIFIED** | nine new image timestamps; nine containers recreated; `db` untouched |
| Running stack health | **VERIFIED** | 10 / 10 healthy; `RestartCount` 0 on all ten; eight `/health/ready` = 200 |
| Data integrity across the window | **VERIFIED** | every business count and `audit_events` identical to the §G.4 snapshot |
| The G.8 readiness gate of `_tools/amsdp_rebuild.sh` | **FAILED (F-1)** | script exit 1 and `--verify` exit 1 on the frontend probe only |
| Rollback demonstration | **NOT DEMONSTRATED** | deferred by C4 |
| W1–W16 acceptance workflows | **NOT RUN** | assigned to the Product Owner by C6 |
| Product Owner acceptance of the deployed release | **NOT ACCEPTED** | the Product Owner has not signed it |

---

## §8 — Handover to the Product Owner (§G.12)

1. **Commit / release deployed:** `8c3ed174757c1fccbc0025d109e208b76deed099` on `hackathon-mvp`; this record and its
   publication commit SHA are recorded in the work-package register.
2. **Alembic revision:** `d1a4c7e92b38` → **`a7c4f1e93b58`** (head); 35 → **46** tables.
3. **Backup:** `backups/amsdp_amsdp_20261217-220212.sql.gz` — 1,829,848 B — SHA-256
   `e170ac9a7d6fb38db755dabfa407da30a1fd0a9a7d9650db25003a408fa2e565`; off-host copy at
   `E:\amsdp\var\amsdp_amsdp_20261217-220212.sql.gz` (same hash, gitignored).
4. **Restore-test evidence:** `RESTORE VERIFIED — temp database dropped.` — 35 tables, org 422, branches 268,
   staff 1749, patients 2994, appointments 2407, audit 21310, alembic `d1a4c7e92b38`; SQLAlchemy probe OK;
   `amsdp_restore_test` confirmed removed afterwards.
5. **Nine migration results:** see §3.2 — all exit 0, revisions `b7f3c1a90d24`, `c4e7a1b93f28`, `d5b9e3f1a742`,
   `a3f7c1d9e5b2`, `c6f2a9d4e7b1`, `e9b4c2f7a1d3`, `d7c1e9f4a2b6`, `f4b2d8e6a1c9`, `a7c4f1e93b58`; table
   counts 35 → 37 → 40 → 40 → 40 → 41 → 41 → 42 → 43 → 46; `D-1.f` precondition 0 immediately before step 6.
6. **Rebuild + health evidence:** nine images built and nine containers recreated at
   `2026-12-17T22:09:14`–`22:10:27` (+06:00); `db` untouched; 10 / 10 healthy; `RestartCount` **0** on all ten;
   eight `/health/ready` = 200; `GET /` = 307 → `/login`; `GET /login` = 200; `GET /appointments` = 200;
   unauthenticated `appointments/list` = 401; zero traceback lines; zero `AMSDP_JWT_SECRET is not set` lines.
7. **Pre / post counts:** 422 · 268 · 1749 · 605 · 2994 · 2407 · 49 · 21310 — **identical** before and after;
   duplicate-active-queue groups 0.
8. **Failed / skipped / outstanding checks:** `_tools/amsdp_rebuild.sh` readiness gate **failed (F-1, frontend
   probe expectation)** — the script was not changed; report §G.9 #6 `/health` expectation **not met (F-2, the
   route does not exist)**; browser smoke (G.9 #12) **not run**; G.10 rollback demonstration **not done (C4)**;
   all sixteen §H workflows **not run (C6)**. The script exits 1 and `--verify` reports `frontend FAILED` until
   the probe or its expectation is changed by decision of the Product Owner.
9. **Decisions requested:** (a) accept the deployed state for W1–W16 acceptance testing; (b) authorise, if
   desired, a separate work package to correct the frontend readiness probe (F-1) and the rebuild script's
   change detection (F-3); (c) corrections to the readiness report (F-2 and D-2) are recorded here and are not
   applied by rewriting history (§11).

---

## §9 — Governance and skill compliance (`.clinerules` §6)

- **Routing (§4):** Docker/deployment/infrastructure row — §13 environment rules, §15 standing development
  deployment authority, the runbook (`docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`
  Amendment A-2), the readiness report §G, `saas-cicd-workflow.md` as adapted; database/migration row — §13.5
  safeguards, the migration decision register §8, the Alembic chain. Skills: **none installed** (`.clinerules`
  §5); none claimed.
- **Non-negotiables (§3):** no secret, token, password, JWT material or credential was printed, quoted, logged
  or committed; the DSN was derived host-side and never echoed; the tenant key was not touched; the audit trail
  was not modified (count unchanged); every DBA action was confined to `amsdp` and the approved
  `amsdp_restore_test`; nothing was downgraded; no ad-hoc schema change — every DDL change came from a
  forward-only Alembic revision.
- **§13.5:** `amsdp` is the development/demo database of record; the destructive-capable restore test was run
  only against `amsdp_restore_test` created for that purpose and dropped afterwards (C3); no other database was
  created, altered or dropped.
- **§15.4 safeguards:** A (source verified: hash, bundle verify, ancestry, `--ff-only`); B (host inspected and
  preserved: same three untracked paths before and after; no reset/clean/rebase); C (fresh backup verified and
  copied off-host; restore verified before the first migration); D (only the nine affected services rebuilt,
  `db` untouched, no migration/seed/cleanup during the rebuild, `.env` untouched); E (the §G.9 table in §5);
  F (no rollback performed — C4 deferred; no database restore or volume operation).
- **Skills unavailable or not applicable:** no installed skill package exists in this workspace; the
  governance documents listed in the routing table were used instead.
- **Where written:** `docs/deployment/AMSDP_Release_8c3ed17_Ubuntu_Deployment_Execution_Record_V1.0.md`
  (`.clinerules` §11). No document was moved, renamed or overwritten; the readiness report and the decision
  register were not rewritten — their corrections are recorded here.

**End of report.**
