# AMSDP — VS-16 — Rollback Procedure (V1.0)

| | |
|---|---|
| **Document** | `docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-16** — release, deployment, monitoring, rollback and Product Owner acceptance (**preparation only**) |
| **Authorisation** | `.clinerules` §15.2 item 10 (roll application code or images back by the documented procedure), §15.4 F, §14.2 (git safeguards); Task List §VS-16 P7 criterion 5 |
| **Author** | Cline (agent), on the Windows development workstation |
| **Status** | **PREPARED — NOT EXECUTED.** No rollback has been performed; this document is the procedure that will be followed when one is needed, or when `D-2` authorises the one-off demonstration |
| **Companion documents** | `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md` (the forward procedure), `docs/operations/AMSDP_Operational_Runbook_V1.0.md` §6, `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §5–§6 |

---

## §1 — What a rollback is here — and what it is not

**It is:** returning the *application code and images* to the last good published revision, by a forward commit
(`git revert`), rebuilding the affected services, and re-verifying health. The database is not touched.

**It is not, and never becomes part of an automatic rollback** (`.clinerules` §15.4 F, §15.3):

- **no database restore**, no `pg_restore`, no replacement of `amsdp` — a restore needs its own approval;
- **no `alembic downgrade`** — the nine pending migrations are forward-only; downgrading after new code wrote
  rows *destroys* them (see the rollback limitation in each entry of
  `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §3);
- **no `down -v`**, no volume removal, no reset, no seed, no `git reset --hard`, no `git clean -fd`, no
  force-push (`.clinerules` §14.2).

**Why an application rollback is safe after an approved migration.** All nine migrations are additive (new
tables, nullable columns, one `NOT NULL DEFAULT` column). The previous images (`90a081fb`) do not read the new
objects and keep working against the migrated schema, so reverting *images* without touching the *schema* is
consistent. The reverse order — rolling the schema back under images that need it — is never done here.

---

## §2 — When to roll back, and when to stop instead

| Situation | Action |
|---|---|
| The deployed revision fails verification (checklist §7: health, readiness, logs, counts) | **Roll back** by §3, then record both the failure and the recovery |
| A rebuild failed and the old container is still serving | Nothing is broken — the old image keeps running (restart runbook §6). Fix forward; no rollback needed |
| Business-record counts changed, or `alembic_version` is not the expected revision | **Stop.** Do not roll back to hide it — report immediately; a changed count is a data question, not a code question |
| `db` unhealthy, or a migration failed midway | **Stop** and escalate to the Product Owner. No restore, no downgrade, no volume operation. Record the exact Alembic error line (no DSN, no password) |
| A suspected cross-tenant access or a secret in a log | **Stop**, escalate immediately (operational runbook §8); do not attempt a code rollback as a remedy |

---

## §3 — The rollback procedure (application code and images)

Every step produces a line of evidence. Run the host commands on the Ubuntu host in
`/home/shomonrobie/amsdp`; the git steps are on the Windows workstation (§14 publication workflow).

| # | Where | Command | Expected / note |
|---|---|---|---|
| R1 | Windows | `git log --oneline <LAST_GOOD>..<DEPLOYED>` | the commits to take back, oldest first |
| R2 | Windows | `git revert --no-edit <commit>` (newest first, one commit per revert) | a **forward** commit; no history is rewritten, nothing is force-pushed |
| R3 | Windows | `git push origin hackathon-mvp`; then `git ls-remote origin hackathon-mvp` | the revert commit SHA read back |
| R4 | Host | `git fetch origin hackathon-mvp` | exit 0 |
| R5 | Host | `git merge --ff-only FETCH_HEAD` | fast-forward; `git rev-parse HEAD` = the revert SHA; `git status --porcelain` still shows only the three host-only untracked paths |
| R6 | Host | `_tools/amsdp_rebuild.sh --check` | read-only: which services the revert affects |
| R7 | Host | `_tools/amsdp_rebuild.sh --all` | the eight backends and `frontend` (deployment checklist §2: `backend/common/**` is in every backend image). No `db` rebuild, no volume |
| R8 | Host | `docker compose -p amsdp ps` | 10 / 10 `Up (healthy)` |
| R9 | Host | `_tools/amsdp_rebuild.sh --verify` | 10 × `ok`, exit 0 |
| R10 | Host | `curl -s http://127.0.0.1:81xx/health` ×8 and `/health/ready` ×8 | `{"status":"ok",…}` and `200` |
| R11 | Host | `git rev-parse HEAD`; `select version_num from alembic_version` | the revert SHA; the revision is **unchanged** by the rollback |
| R12 | Host | the deployment checklist §2 count query | identical to the pre-deployment baseline — a rollback must not change data either |

If R7 fails to build: the previous image keeps serving (restart runbook §6). Record it, fix forward, and re-run
R8–R12 once a build succeeds.

---

## §4 — The one-off rollback demonstration (Task List §VS-16 criterion 5; `D-2`)

`D-2` asks the Product Owner to confirm this act. When confirmed, in the deployment window, after the
deployment's own verification has passed:

| # | Step | Evidence to record |
|---|---|---|
| 1 | Run §3 R1–R12 against the newly deployed commit | the transcript above, in order, with exit codes |
| 2 | Confirm health and readiness after the rollback (R9–R10) | "health restored" is the criterion — quote the responses |
| 3 | Return to the published tree without rewriting history: `git revert --no-edit <the revert commit>`, push, host `fetch` + `merge --ff-only`, `_tools/amsdp_rebuild.sh --all`, re-verify (R8–R12) | the *recovery* half of the transcript — a revert of a revert is an ordinary forward commit |
| 4 | Write the failure/recovery record | a deployment record under `docs/deployment/`, and the register |

The demonstration is recorded as a **demonstration** — it is not evidence that a real failure occurred, and it is
not described as one.

---

## §5 — What is recorded after any rollback

| Item | Content |
|---|---|
| What failed | the failing checklist rung (E1–E11), the first line of the error, the timestamp |
| What was rolled back | the deployed SHA, the revert commit SHA(s), the rebuilt services |
| Health after | the `/health` and `/health/ready` results, `docker compose ps` |
| Data untouched | the count query before/after, `alembic_version` before/after |
| What was **not** done | no restore, no downgrade, no volume operation — stated explicitly |
| Where recorded | `docs/deployment/` deployment record + `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` |

---

## §5.5 — Product Owner state, 2026-12-17 (`AMSDP-PO-VS16-DECISIONS-01`, `POB-39`)

- **`D-2` = NOT SCHEDULED.** The one-off rollback demonstration in §4 is **not authorised** and has **not** been
  performed. It becomes a mandatory prerequisite of any later deployment window, and it must preserve the
  database (no downgrade, no destructive restore, no `down -v`).
- **`D-1.f` `e9b4c2f7a1d3` is HELD**, so if a window is later authorised the schema would stop at
  `c6f2a9d4e7b1` (the five approved revisions `D-1.a`–`D-1.e`) — the application-only rollback in §3 stays safe
  against that schema because every one of the nine migrations is additive.
- **Nothing in this procedure has been executed**; the host is unchanged.

---

## §6 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §15.4 F (rollback of code/images only; never a database restore),
  §15.3 (reserved acts), §14.2 (git safeguards), §3 (no secret in the transcript), §7 (evidence standard);
  Task List §VS-16 P4/P7 criterion 5/P8; `docs/operations/AMSDP_Operational_Runbook_V1.0.md` §6;
  `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §5–§6;
  `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §1 and §3 (the
  additive-only finding that makes an image rollback safe on a migrated schema).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no rollback, no revert, no rebuild, no restart, no migration, no restore. Nothing in this document
  has been executed.
- **Written to:** `docs/deployment/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and
  in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§160).
