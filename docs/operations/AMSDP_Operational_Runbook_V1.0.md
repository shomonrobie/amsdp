# AMSDP — Operational Runbook (V1.0)

**Document ID:** `AMSDP_Operational_Runbook_V1.0`
**Version:** 1.0
**Date:** 2026-12-17
**Work package:** **VS-15** — security hardening, tenant-isolation verification and operational readiness
**Authorisation:** `AMSDP-PO-STANDING-VS05-16-AUTH-01` (VS-05 … VS-16); `.clinerules` §13 and §15
**Author:** Cline (agent), on the Windows development workstation
**Evidence level:** **IMPLEMENTED** — every command below is one the existing runbooks and
`docker-compose.yml` record; the "a second person can follow it unaided" half of VS-15 criterion 6 is
**NOT VERIFIED** (see §9).
**Status:** operational entry point for the development/demo host. It is not a production runbook.

---

## 1. What this document is, and how it relates to the others

One page an operator can start from: **start, stop, restart, rollback, log location, escalation**.

It does **not** restate the detail. Where a procedure already has a document of record, this runbook
points at it and the document of record governs:

| Need | Document of record |
|---|---|
| Where the machines are, how to reach them, how to read the database | `.clinerules` §13; `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` (Amendment A-1) |
| Routine deployment, backup, verification, rollback | `.clinerules` §15; same runbook, **Amendment A-2** |
| Rebuild/recreate after a code change, the verification ladder | `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` |
| What may and may not be done without a separate approval | `.clinerules` §15.3, §13.5 |

**All commands in this runbook run on the Ubuntu host**, in `/home/shomonrobie/amsdp`, over the SSH
access described in `.clinerules` §13. The Windows workstation holds no application database and runs
none of the services.

---

## 2. The map (read this before typing a command)

| Fact | Value |
|---|---|
| Compose project | `amsdp` |
| Services | `db`, `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`, `frontend` |
| Backend ports (host → container) | 8110 identity · 8111 organization · 8112 patient · 8113 doctor · 8114 scheduling · 8115 appointment · 8116 queuing · 8117 audit |
| Frontend | `:3100` → container `:3000` |
| Database (host port) | `5433` → container `5432`; database of record **`amsdp`**; persistent volume `amsdp_pg_data` |
| Liveness | `GET /health` on each backend — process only, **never touches the database** |
| Readiness | `GET /health/ready` — runs `SELECT 1`; **503 `{"detail":"database unavailable"}`** when PostgreSQL is down |
| Code in images | Yes — `docker compose restart` does **not** deploy code (`docs/deployment/…Restart…§2`) |

---

## 3. Start

```bash
cd /home/shomonrobie/amsdp
_tools/amsdp_stack.sh up                 # start what exists
AMSDP_BUILD=1 _tools/amsdp_stack.sh up   # build images first (all ten)
docker compose -p amsdp ps               # expect ten services, (healthy)
_tools/amsdp_rebuild.sh --verify         # readiness of all eight backends
```

A migration is **not** part of starting. If `alembic_version` is behind the chain, stop and request
approval (`.clinerules` §15.3) — never run `alembic upgrade head` as a side effect of a restart.

## 4. Stop

```bash
docker compose -p amsdp stop    # stop containers, keep containers and data
docker compose -p amsdp down    # remove containers and the network; DATA IS KEPT
```

**Never `down -v`.** `-v` removes `amsdp_pg_data` — the development/demo database of record — and is
listed among the acts that need separate Product Owner approval (`.clinerules` §15.3).

## 5. Restart and redeploy

| What changed | Command |
|---|---|
| Nothing (wedged process, `.env` or compose edited) | `docker compose -p amsdp restart <service>` or `docker compose -p amsdp up -d` |
| `frontend/**` | `_tools/amsdp_rebuild.sh frontend` |
| `backend/<service>/**` | `_tools/amsdp_rebuild.sh <service>` |
| `backend/common/**` | `_tools/amsdp_rebuild.sh --all` — `common/` is copied into **all eight** backend images |

Then run the verification ladder (`docs/deployment/…Restart…§5`, rungs L0–L5).

## 6. Rollback

**Application code and images only** (`.clinerules` §15.4 F):

1. Read the SHA the host is running: `git -C /home/shomonrobie/amsdp rev-parse HEAD`.
2. Return to the last good **published** revision by `git revert` of the offending commit(s) — never
   `git reset --hard`, never `git clean -fd`, never a force-push (`.clinerules` §14.2).
3. Rebuild and recreate only the affected services (`_tools/amsdp_rebuild.sh <service>`).
4. Re-run the verification ladder and record the failure **and** the recovery.

**A database restore is never part of an automatic rollback.** Restore, reset, migration or volume
work stops the rollback and becomes a request for approval (`.clinerules` §15.3, §15.4 F).

## 7. Health, logs, restart counts

```bash
docker compose -p amsdp ps                                  # status + health
curl -s http://127.0.0.1:8115/health                        # liveness: {"status":"ok","service":"appointment"}
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8115/health/ready  # 200 ready, 503 dependency down
docker compose -p amsdp logs --tail=200 <service>           # application log location (container stdout)
docker inspect --format '{{.RestartCount}} {{.State.Health.Status}}' amsdp-<service>-1
```

Logs are the containers' stdout/stderr — there is no log file inside the image. Tracking tokens are
redacted in-process (`common/log_redaction.py`); a raw token in a log line is a defect, not an
operator error. Denials are in the **`audit_events`** table (`action = 'request.denied'`), not in the
log, except 401s which are logged only (see `common/denial_audit.py`).

## 8. Escalation

| Situation | Who | What to bring |
|---|---|---|
| A verification rung fails after a restart or redeploy | Product Owner | deployed SHA, `docker compose ps`, the failing rung, the last 200 log lines |
| Anything requiring migration, seed, reset, restore, volume or credential work | **Product Owner approval, per act** (`.clinerules` §15.3) | what act, on which database, why, the plan |
| A suspected cross-tenant or cross-branch access | Product Owner **immediately** | caller identity, path shape, response status — never a token or password |
| A secret in a log, response or commit | Product Owner immediately | the file and line; the secret itself is never copied into the report (`.clinerules` §3) |

Never include a password, connection string, JWT or `.env` value in a report, a ticket or a chat
message.

## 9. Verification status of this runbook

- **Implemented:** every command above is taken from the documents of record and `docker-compose.yml`.
- **Not verified:** *"a second person can follow it unaided"* (VS-15 criterion 6). No second operator
  has walked it. Recorded as `VS-15-OPEN-01`, not waived.
- **Not covered:** production hardening, monitoring/alerting configuration and capacity — VS-16 or later.

## 10. Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §13 (environment), §15 (deployment authority and its limits),
  §3 (secrets never travel; denials audited), `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`
  and `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`.
- **Skills:** none installed (`.clinerules` §5); no skill claimed.
- **Written to:** `docs/operations/` (`.clinerules` §11), registered in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (`.clinerules` §12).
