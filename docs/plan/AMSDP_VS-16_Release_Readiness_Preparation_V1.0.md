# AMSDP — VS-16 Release-Readiness Preparation (V1.0)

**Document ID:** `AMSDP_VS-16_Release_Readiness_Preparation_V1.0`
**Version:** 1.0
**Date:** 2026-12-17
**Phase:** **VS-16** — release, deployment, monitoring, rollback and Product Owner acceptance (**preparation only**)
**Authorisation:** Product Owner standing instruction `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §VS-16;
`.clinerules` §14 (publication) and §15 (deployment authority and its limits)
**Author:** Cline (agent), on the Windows development workstation
**Status:** **PREPARATION ONLY — NOT DEPLOYED.** Nothing was rebuilt, migrated, seeded, restarted or changed on
the Ubuntu host. No acceptance is claimed or requested yet.

---

## §1 — What this document is

VS-16 asks for a verified deployment, monitoring, a rollback demonstration and the Product Owner's acceptance.
Two of those are **not** this work package's to take: `GATE-DEPLOY` does not cover a migration, and
`GATE-PO-ACCEPT` is per-act. This document is the preparation that makes the deployment a single reviewed
act: the release candidate, the **measured** gap between the published tree and the running host, the
checklist to execute, the evidence to capture, and the decisions the Product Owner must give first.

It reports one fact that changes the shape of VS-16: **the demo host's database is nine migrations behind the
published tree** (§3). A deployment of the published revision therefore needs a migration approval before it
can be a routine deployment.

---

## §2 — The release candidate

| Item | Value |
|---|---|
| Published revision | `8554caad01544b69acdb41fd4c42d9f473a7072e` on `hackathon-mvp` (`git ls-remote` verified; register §157) |
| VS-15 code commit | `09d185b5ec0326f9a0f3846c633f3efa8f24644f` (route-coverage suite, reconciliation suite, health/secrets suite, `log_redaction.py` fix, runbook) |
| VS-14 publication | `3eaa0f8fa3fa01c329646324abf42930a29f7873` (Bangla/English sweep, contrast, responsive CSS) |
| Schema head in the tree | `a7c4f1e93b58` (`alembic heads`, read-only) |
| Images affected by the pending changes | **all eight backend images** (`backend/common/log_redaction.py` is copied into every one) **and** `frontend` (VS-14 CSS/pages) |

---

## §3 — Current host state, read 2026-12-17 (read-only)

| Fact | Value | How it was read |
|---|---|---|
| Host HEAD | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` | `git rev-parse HEAD` on the host |
| Distance from the candidate | **67 commits behind**; `90a081fb` is an **ancestor** of HEAD | `git rev-list --count 90a081f..HEAD`; `git merge-base --is-ancestor` (exit 0) |
| Reconciliation path | **fast-forward only** — no divergence, no rewrite needed (`.clinerules` §15.4 B) | same |
| Host-only untracked material | `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`; `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`; `docs/qwaiting/` | `git status --porcelain` on the host — **preserved, to be re-inspected, not assumed** (§15.4 B) |
| Services | 10 / 10 **running** (`db`, 8 backends, `frontend`) | `docker compose -p amsdp ps` |
| Host database `amsdp` revision | **`d1a4c7e92b38`** | `select version_num from alembic_version` in the `db` container |
| Tree head | **`a7c4f1e93b58`** | `alembic heads` locally |
| **Pending migrations** | **9** — see below | `alembic history -r d1a4c7e92b38:head` (10 entries, the last being the current revision) |

The nine migrations between the host database and the published schema, oldest first:

| # | Revision | Name |
|---|---|---|
| 1 | `b7f3c1a90d24` | `add_onboarding_requests_and_staff_memberships` |
| 2 | `c4e7a1b93f28` | `add_staff_invitations_and_role_assignments` |
| 3 | `d5b9e3f1a742` | `add_operational_role_floor_scope` |
| 4 | `a3f7c1d9e5b2` | `add_appointment_hold_expires_at` |
| 5 | `c6f2a9d4e7b1` | `add_patient_accounts` |
| 6 | `e9b4c2f7a1d3` | `add_active_queue_entry_uniqueness` |
| 7 | `d7c1e9f4a2b6` | `add_platform_support_grants` |
| 8 | `f4b2d8e6a1c9` | `add_account_verification_challenges` |
| 9 | `a7c4f1e93b58` | `add_payments_and_refunds` (head) |

**What that means.** The published backend code writes to tables and columns that do not exist on the demo
host yet. Deploying images first would produce runtime errors against a stale schema; running the migrations
is a **separate, explicitly-approved act** (`.clinerules` §15.3: *"A routine deployment must never silently
run a migration or a seed"*; `GATE-MIG` is per migration). The dedicated test database `amsdp_test` is
already at head, so the chain itself is exercised; the demo database is not.

The host was **not modified** in this work package — no fetch, no fast-forward, no rebuild, no restart, no
migration. Everything above is a read.

---

## §4 — The deployment checklist to execute (`.clinerules` §15.4 A–F)

| Step | Act | Concrete check |
|---|---|---|
| **A — Verify the source** | confirm Windows repo root/branch; fetch; verify the exact SHA | `git rev-parse HEAD` = `8554caa…`; no tracked modification in `git status --porcelain`; `git ls-remote origin hackathon-mvp` |
| **B — Inspect and preserve the host** | re-read host HEAD and local changes; confirm fast-forward | `git rev-parse HEAD`; `git status --porcelain` (expect the three host-only paths); `git merge-base --is-ancestor` |
| **C — Back up** | confirm `current_database()`, run `_tools/pg_backup.sh`, verify the archive | record size and SHA-256; keep outside the working tree; **if verification fails, do not deploy** |
| **D — Deploy** | **migrations first (approval D-1)**, then rebuild the affected images | the nine migrations on `amsdp` (`alembic upgrade head`), then `_tools/amsdp_rebuild.sh --all` and the `frontend` image; **no seed, no reset, `.env` untouched** |
| **E — Verify** | SHA on host = `8554caa…`; health + readiness 10/10; restart counts stable; logs free of error-level entries; `alembic_version = a7c4f1e93b58`; business-record counts unchanged by the deployment | the ladder in `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §5, plus `docs/operations/AMSDP_Operational_Runbook_V1.0.md` §7 |
| **F — Roll back** | demonstrate **once**: `git revert` the released commit(s), rebuild affected services, verify health; **never** a database restore | transcript recorded; the failure and the recovery both written down |

---

## §5 — Evidence to capture (Task List P8)

Published SHA and `git ls-remote` output · host `rev-parse HEAD` · `/health` and `/health/ready` responses for
all eight backends · restart counts before/after · a log excerpt showing no error-level entry attributable to
the deployment · pre/post business-record counts and `alembic_version` · the backup archive's size and SHA-256
(never a credential or connection string) · the rollback transcript · the limitations statement (§7) · the
acceptance record **only if the Product Owner signs**.

---

## §6 — Monitoring and alerting: what exists, what does not

| Exists (implemented) | Does not exist (VS-16 work, not done here) |
|---|---|
| `/health` liveness (no database) and `/health/ready` readiness (`SELECT 1`, 503 when down) on all eight backends | an **alert** on a failing probe — nothing pages or notifies anyone |
| Compose healthchecks and `docker compose ps` health status | a dashboard or a metrics export beyond `docker inspect` restart counts |
| `audit_events` denial rows (`request.denied`) for 403/404/422 | alerting on denial-rate spikes |
| container restart counts readable via `docker inspect` | a defined observation window with a recorded baseline |

A monitoring *configuration* is a change to the running stack; it is proposed here, not applied.

---

## §7 — Limitations statement

The existing statement of record is `docs/demo/AMSDP_Limitations_Report_V1.0.md` (Product Owner-controlled —
**not modified**). The demo accompanies it with these items from the most recent slices, all **implemented
but not verified** or deferred:

- **No live browser evidence for VS-14** (`VS-14-OPEN-02`) — no headless-browser package is installed and the
  deployed `amsdp-frontend` image (2026-12-09) predates the VS-14 changes.
- **`GATE-PROTECTED-FE` open** (`VS-14-OPEN-01`) — two English `aria-label`s and one English demo hint remain
  in `AppShell.js` / `login.js`; the change request is unanswered.
- **The behavioural isolation sweep covers four attempts, not 215 routes** (`VS-15-OPEN-02`); the capability
  coverage measurement over all 215 routes is static and passes with 0 uncovered.
- **The operational runbook has not been followed by a second person** (`VS-15-OPEN-01`).
- **No whole-log credential scan** (`VS-15-OPEN-03`); readiness fail-closed is proven with stubs, not on the
  running stack (`VS-15-OPEN-04`).
- **The demo host is 67 commits and 9 migrations behind the published tree** (§3) — the running demo is an
  older revision than the repository.
- Pre-existing: `calendar-render` skips when run inside the whole frontend suite; the full backend suite is
  run in CI, not locally (LAN latency).

---

## §8 — Decisions required from the Product Owner (exact, numbered)

| ID | Decision | Why it is needed before anything else happens |
|---|---|---|
| **D-1** | **Approve the nine migrations** in §3 on `amsdp` (`GATE-MIG`, per migration), **or** direct that the demo host stays on `90a081fb` | `GATE-DEPLOY` is standing for *routine* deployment; a migration is excluded (§15.3). Without D-1 the published revision cannot be deployed to the demo host |
| **D-2** | Confirm the deployment window and that the §15.4 C backup and the §15.4 F rollback demonstration are to be performed | the deployment act itself is authorised by §15 once D-1 exists; the window and the rollback act are recorded, not assumed |
| **D-3** | Answer, or leave open, the `VS-14` `GATE-PROTECTED-FE` change request (`docs/decisions/AMSDP_VS-14_GATE-PROTECTED-FE_Change_Request_V1.0.md`) | two lines of frontend copy and two borders stay English/undersized until it is answered |
| **D-4** | `GATE-PO-ACCEPT` — sign, or decline to sign, the VS-16 deliverable **after** the deployment evidence exists | acceptance is per-act and cannot be prepared on the Product Owner's behalf |

---

## §9 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §13 (environment, database access), §14 (publication), §15
  (deployment authority, §15.3 reserved acts, §15.4 A–F), §3 (no secret in any transcript), §7 (evidence
  standard), §11 and §12 (document placement and registration); Task List §VS-16 (P4–P8, P12);
  `docs/operations/AMSDP_Operational_Runbook_V1.0.md`;
  `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`;
  `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`.
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **What was *not* done:** no fetch, fast-forward, rebuild, restart, migration, seed, reset, volume operation,
  credential change or deployment on the host; the host was read only.
- **Written to:** `docs/plan/` (`.clinerules` §11 — plans and preparation packages), registered in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 205) and in
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §158.

---

## §10 — Product Owner decisions recorded 2026-12-17 (`AMSDP-PO-VS16-DECISIONS-01`)

**Record:** `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`.
The four decisions raised in §8 were answered as follows:

| Decision | PO answer 2026-12-17 |
|---|---|
| **`D-1`** | Eight migrations **APPROVED individually** (`D-1.a`–`e`, `D-1.g`–`i`); **`D-1.f` `e9b4c2f7a1d3` HELD**. Linear chain ⇒ executable set is `D-1.a`–`D-1.e` only, stopping at `c6f2a9d4e7b1`; `D-1.g`–`D-1.i` approved but unreachable until `D-1.f` is answered |
| **`D-2`** | **NOT SCHEDULED** — no deployment, no fetch/fast-forward, no migration, no rebuild, no restart, no dependency-down drill; the §15.4 C backup and §15.4 F rollback demonstration are mandatory prerequisites of any later window |
| **`D-3`** | **APPROVED — exact changes only**; implemented and tested 2026-12-17 (no browser evidence; `VS-14-OPEN-02` open); `GATE-PROTECTED-FE` closed for the act |
| **`D-4`** | **DEFERRED** — no `VS-14`/`VS-15`/`VS-16` PO acceptance; needs the deployment evidence first |

**Effect on this document:** §4's deployment checklist is reconciled in its own §11; the candidate is still
"whatever `git ls-remote` answers on the day", now including the `VS-14` `D-3` frontend change. **Nothing
described here has been executed**; the host and `amsdp` are unchanged.

---

## §11 — Addendum, 2026-12-17: `D-1.f` precondition answered read-only; `D-2` still not scheduled

**Authority:** Product Owner instruction, 2026-12-17 (item 4): continue read-only VS-16 release preparation, keep
`D-2` unscheduled, and do not fetch, fast-forward, migrate, rebuild, restart or modify host data.

- **Read-only contact, one purpose.** The only host contact in this session was the read-only `D-1.f` pre-check
  ordered by the same instruction (item 1): SSH, `docker compose ps`, and `SELECT`s against `amsdp` in a
  read-only session. Recorded with identity evidence in
  `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §7.
- **The answer the §2 precondition asked for:** **zero duplicate active queue-entry rows** (49 rows in
  `queue_entries`; 28 active rows with an appointment, 28 distinct pairs; `alembic_version` = `d1a4c7e92b38`;
  `uq_queue_active_appointment` absent). **`D-1.f` remains HELD** — the answer is the precondition, not an
  approval; the decision stays with the Product Owner.
- **Nothing else was done on the host:** no fetch, no fast-forward, no rebuild, no restart, no migration, no seed,
  no reset, no credential change, no volume operation. `D-2` remains **NOT SCHEDULED**; the §15.4 C backup gate
  and §15.4 F rollback demonstration stay mandatory prerequisites of any later window.
- **What is ready if a decision comes:** this document, the deployment checklist, the rollback procedure, the
  backup-verification requirements, and now the `D-1.f` precondition answer. The executable set under the current
  answers is still `D-1.a` → `D-1.e`, stopping at `c6f2a9d4e7b1`; the pre-check must be re-run before any
  `e9b4c2f7a1d3` execution because the answer is data-dependent.
- **Status:** `VS-16` = **PREPARATION ONLY — NOT DEPLOYED**; nothing here is `VERIFIED` or `ACCEPTED`. Registered
  in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 208) and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§165).

---

## §12 — Addendum, 2026-12-17 (later): read-only readiness refresh — candidate, host distance, prerequisites, rollback tools

**Authority:** Product Owner instruction *"AMSDP — Continue VS-15 Closure and VS-16 Release Readiness"*
(2026-12-17), item 4: continue read-only VS-16 release preparation, including deployment prerequisites, evidence
requirements and rollback readiness. **Nothing was fetched, fast-forwarded, rebuilt, restarted, migrated,
seeded, reset or credential-changed.** The host contact was one read-only SSH session (`git rev-parse`,
`git status`, `git log`, `git reflog`, `docker compose ps`, `docker images`, one
`select version_num from alembic_version`) — no secret read or printed.

### 12.1 Candidate and host, re-read read-only

| Fact | Value | How it was read |
|---|---|---|
| Published candidate | `e1430166086b408a6750af98692228638527bed2` | Windows `git rev-parse HEAD` = `git ls-remote origin hackathon-mvp`; includes `D-3` frontend and `D-5` contrast changes |
| Host HEAD | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` on `hackathon-mvp` | host `git log -1`; reflog's latest entry is `90a081f HEAD@{2026-12-09 17:57:42 +0600}: merge 90a081fb…: Fast-forward` — unmoved since |
| Distance | **77 commits behind** the candidate; `90a081f` is an ancestor (exit 0) | `git rev-list --count 90a081f..e143016`; `git merge-base --is-ancestor` → fast-forward-only reconciliation still applies (§15.4 B) |
| Host working tree | only the three host-only untracked paths; no tracked modification | host `git status --porcelain` |
| Services | 10 / 10 `Up 6 hours (healthy)` | host `docker compose -p amsdp ps` |
| Host `amsdp` revision | `d1a4c7e92b38` | host `select version_num from alembic_version` — the nine migrations of §3 are still pending |
| Images | `amsdp-frontend:latest` built 2026-12-09 18:00; backend images 2026-12-08 / 2026-12-09 | host `docker images` — all pre-date the pending commits, so the eight backends and `frontend` still need a rebuild when the window comes |
| Tools present on the host | `_tools/pg_backup.sh`, `_tools/amsdp_rebuild.sh` | host `ls` |

### 12.2 Prerequisite status at this date

| Prerequisite | State |
|---|---|
| `D-1.a`–`D-1.e` | approved; the executable set under the current answers |
| `D-1.f` `e9b4c2f7a1d3` | **HELD** — the read-only precondition answer is on record (§11); the pre-check must be re-run before any execution |
| `D-1.g`–`D-1.i` | approved, unreachable until `D-1.f` is answered (linear chain) |
| `D-2` window | **NOT SCHEDULED** — no deployment, no backup-then-deploy, no dependency-down drill |
| Backup gate (`.clinerules` §15.4 C) | procedure ready (`docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md` §2 C1–C15, stop conditions §2, evidence table §3); **unexercised**; `_tools/pg_backup.sh` present on the host |
| Rollback demonstration (`.clinerules` §15.4 F) | procedure ready (`docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md` §3 R1–R12, §4); **not executed**; `_tools/amsdp_rebuild.sh` present on the host |
| `D-4` acceptance | **DEFERRED** — needs deployment evidence first |

### 12.3 Evidence requirements and rollback readiness — unchanged, re-read this date

- **Evidence list (§5)** stands. The backup evidence table and stop conditions re-read this date
  (`AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md` §2–§3, standing at its §4.5 PO state) are
  unchanged; no evidence item has been produced because no window exists.
- **Rollback readiness** is a procedure plus the tools it names: the forward-only `git revert` path and the
  published revert SHA (R1–R3), host fast-forward (R4–R5), the rebuild tool (R6–R7), the health ladder
  (R8–R10), the invariants (R11–R12: revision unchanged, record counts unchanged). Never a database restore,
  never `alembic downgrade`, never `down -v`. Both tools named by the procedure (`_tools/amsdp_rebuild.sh`,
  `_tools/pg_backup.sh`) are present on the host as read.
- **Order when a window comes** is unchanged: `D-1.a` → `D-1.e` on `amsdp` (stopping at `c6f2a9d4e7b1`), then the
  rebuild of the eight backends and `frontend`, then the §5 evidence; the backup gate is the first act and the
  first stop condition.

### 12.4 What this addendum did not do

No fetch, fast-forward, merge, revert, rebuild, restart, migration, seed, reset, restore, volume operation,
credential change or window scheduling on the host; the `D-1.f` pre-check was not re-run (no decision pending);
`D-2` stays **NOT SCHEDULED**. `VS-16` remains **PREPARATION ONLY — NOT DEPLOYED**; nothing here is `VERIFIED`
or `ACCEPTED`.

### 12.5 Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §13.3/§13.4 (read-only access; the environment read confirms rather than assumes),
  §15.2–§15.4 (deployment authority and its reserved acts; the A–F safeguards), §14.2 (no destructive git),
  §3 (no secret), §7 (evidence standard), §11/§12 (placement and registration);
  `docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md` (re-read this date);
  `docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md` (re-read this date);
  `_tools/pg_backup.sh` (read this date).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Written to:** `docs/plan/`; registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 210) and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§169).

---

## §13 — Addendum, 2026-12-17 (later): after the Product Owner's stack restart and stop/up — host state re-read read-only

**What happened and who did it.** In a host session the Product Owner ran on 2026-12-17 (recorded item by item in
`docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` §9.1) the `audit` service was restarted, then the
whole stack was stopped (`docker compose -p amsdp stop`) and resumed with `_tools/amsdp_stack.sh up`. **Both acts were
the Product Owner's own.** The agent only read the result (one read-only SSH session). This addendum adds no
authority and schedules nothing.

### 13.1 Host state afterwards — read-only, 2026-12-17

| Fact | Value | How it was read |
|---|---|---|
| Host HEAD / branch | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` / `hackathon-mvp` — unmoved (also confirmed by the Product Owner's `git rev-parse HEAD`) | host `git rev-parse` |
| Working tree | the three host-only untracked paths only | host `git status --porcelain` |
| Services | 10 / 10 `Up (healthy)`, started `2026-12-17T13:27:14Z`–`13:27:30Z` | host `docker compose -p amsdp ps`, `docker inspect` |
| Containers recreated? | **no** — `Created` unchanged: `amsdp-db-1` 2026-11-15, backends 2026-12-08, `frontend` 2026-12-09 | host `docker inspect` |
| Images | unchanged from §12.1 — `latest` tags 2026-12-08 18:07–18:08 (+06), `appointment` 2026-12-09 10:52, `frontend` 2026-12-09 18:00; **no rebuild took place** | host `docker image ls` |
| `RestartCount` | `0` on `audit`, `identity`, `db`, `frontend` — a manual `docker compose restart` does not increment it | host `docker inspect` |
| `amsdp` revision | `d1a4c7e92b38` — unchanged; the row read after the stop/up also shows the data volume survived | host `select version_num from alembic_version` |
| Readiness | `_tools/amsdp_rebuild.sh --verify` → 10 × `ok`, exit **0**; 401 / 200 probes as before | host run of the read-only tool |
| Tools | `_tools/pg_backup.sh`, `_tools/amsdp_rebuild.sh`, `_tools/amsdp_stack.sh` present; the rebuild tool is repository-relative (fails if called from another directory) | host session + host `ls` |

### 13.2 What it does and does not change for `VS-16`

- **Unchanged:** the §12.2 prerequisite table. `D-1.f` **HELD**, `D-2` **NOT SCHEDULED**, `D-4` **DEFERRED**; the
  backup gate and the rollback demonstration remain **unexercised** — a stop/up cycle is neither.
- **What it does show:** the stack stops and resumes cleanly from its existing images (no `AMSDP_BUILD=1`), all
  services return healthy, the database volume survives, and the Alembic revision is where it was. That is
  rollback-adjacent operational evidence — **not** a deployment, **not** a rollback, **not** a backup — and it does
  not advance any candidate revision: host HEAD is still `90a081fb…`, 77 commits behind `e143016…`.
- **Status:** `VS-16` remains **PREPARATION ONLY — NOT DEPLOYED**; nothing here is `VERIFIED` or `ACCEPTED`.

### 13.3 Governance and skill compliance (`.clinerules` §6)

- **Applied:** §7 (evidence standard — the session output is the owner's artefact; the author read only),
  §13.3/§13.4 (read-only SSH; names confirmed not assumed), §15.2–§15.4 (a restart of one service and a stop/up on
  unchanged images are inside routine authority — and were the Product Owner's own acts), §15.3 (no migration,
  seed, reset, restore, volume or credential act), §3 (no secret), §11/§12 (placement, registration).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done by the agent:** no restart, no stop/up, no fetch, no rebuild, no migration, no window.
- **Written to:** `docs/plan/`; registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 211) and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§171).
