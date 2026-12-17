# AMSDP — Live Readiness Verification Procedure (V1.0)

| | |
|---|---|
| **Document** | `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-15** criterion 5 (`VS-15-OPEN-04`) — the live half that could not be observed while the stack was not to be disturbed |
| **Authorisation** | `AMSDP-PO-STANDING-VS05-16-AUTH-01`; `.clinerules` §15.4 E; the dependency-down drill needs the **`D-2` window** |
| **Author** | Cline (agent), on the Windows development workstation |
| **Status** | **PREPARED — NOT EXECUTED.** Fail-closed readiness is **TESTED with a stub engine** (`test_vs15_health_and_secrets.py`); it has **not** been observed on the running stack. `VS-15-OPEN-04` stays **OPEN** until §3 and §4 have been run and recorded |

---

## §1 — What this verifies

VS-15 criterion 5: *"Health and readiness endpoints respond correctly with dependencies up, and fail closed with
dependencies down."*

| Half | State today | What closes it |
|---|---|---|
| **Dependencies up** — `/health` 200 and `/health/ready` 200 on every backend | stubbed / ladder L1 only | §3 on the live stack |
| **Dependencies down** — `/health/ready` answers **503** and discloses nothing; `/health` still 200 | **TESTED with a stub engine** that raises; not observed live | §4, in a window the Product Owner has approved |

---

## §2 — Preconditions

| # | Condition |
|---|---|
| 1 | A Product Owner-approved window (`D-2`), because §4 stops the `db` container for a few minutes |
| 2 | The stack is otherwise quiescent — nobody is using the demo while §4 runs |
| 3 | The deployed revision is recorded: `git -C /home/shomonrobie/amsdp rev-parse HEAD` |
| 4 | `docker compose -p amsdp ps` → 10 services healthy before starting |

Commands run on the Ubuntu host in `/home/shomonrobie/amsdp`. The backend ports are: `identity` 8110,
`organization` 8111, `patient` 8112, `doctor` 8113, `scheduling` 8114, `appointment` 8115, `queuing` 8116,
`audit` 8117.

---

## §3 — Up-state verification (safe at any time; no window needed)

| # | Command | Expected |
|---|---|---|
| U1 | `docker compose -p amsdp ps` | 10 services, `(healthy)` |
| U2 | for `p` in 8110 8111 8112 8113 8114 8115 8116 8117: `curl -s http://127.0.0.1:$p/health` | `{"status":"ok","service":"<name>"}` — liveness only, never touches the database |
| U3 | for `p` in 8110 … 8117: `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:$p/health/ready` | `200` on all eight |
| U4 | `curl -s http://127.0.0.1:8115/health/ready` | the ready body — confirm it carries **no** DSN, password, driver text or version string |
| U5 | `_tools/amsdp_rebuild.sh --verify` | 10 × `ok`, exit 0 |
| U6 | `docker inspect --format '{{.RestartCount}} {{.State.Health.Status}}' amsdp-identity-1` (one or more services) | a number and `healthy` |

A single non-200 in U3 is a **failure**, not a retry-until-green: record the body and the service and report it.

---

## §4 — Dependency-down drill (needs the `D-2` window and the Product Owner's approval)

The drill stops **only** the `db` container, observes readiness, and starts it again. No volume, no data and no
`.env` value is touched; nothing is created or deleted. It **must not** be run outside an agreed window.

| # | Command | Expected |
|---|---|---|
| K1 | `docker compose -p amsdp stop db` | the `db` container stops; the eight backends keep running |
| K2 | for `p` in 8110 … 8117: `curl -s -o /tmp/ready_$p.json -w '%{http_code}\n' http://127.0.0.1:$p/health/ready` | **`503`** on all eight with `{"detail":"database unavailable"}` |
| K3 | `cat /tmp/ready_8115.json` | only `{"detail":"database unavailable"}` — **no** driver name, no host, no port, no DSN, no stack trace |
| K4 | `curl -s http://127.0.0.1:8115/health` | `{"status":"ok","service":"appointment"}` — liveness is still 200: it does not touch the database by design |
| K5 | `docker compose -p amsdp start db`; wait for `(healthy)` in `docker compose -p amsdp ps` | the database comes back; the application containers were never restarted |
| K6 | repeat U3 | `200` on all eight again |
| K7 | `_tools/amsdp_rebuild.sh --verify` | 10 × `ok`, exit 0 |
| K8 | `docker compose -p amsdp exec -T db psql -U amsdp -d amsdp -t -A -c "select version_num from alembic_version" < /dev/null` | unchanged |
| K9 | the deployment checklist §2 count query | **identical** to the pre-drill baseline |

**If `db` does not come back healthy in K5:** stop the drill and escalate (`.clinerules` §15.3 — no reset, no
restore, no volume operation; that needs its own approval). Record the last lines of `docker compose -p amsdp logs
db`. Do not run `down -v`.

---

## §5 — Evidence to record

| Item | What must be recorded | What must never be recorded |
|---|---|---|
| U1–U6 | the service list, the eight `/health` bodies, the eight ready status codes, the `--verify` result | — |
| K2–K3 | the eight `503` status codes and the full ready body of one backend (it is short and contains no secret) | any DSN, password or driver string if one appears — if one appears, that is a **finding**, quoted only as "a driver error string was disclosed" |
| K4 | the liveness body while the database was down | — |
| K5–K9 | database health restored, the eight `200`s, restart counts, `alembic_version`, the count query | — |
| Window | the `D-2` approval reference, start and end time | — |

---

## §6 — What this procedure does not verify

- **Alerting on a failing probe.** Nothing pages or notifies anyone when `/health/ready` answers 503 — that is
  VS-16 monitoring work and is recorded as **not built** in
  `docs/plan/AMSDP_VS-16_Release_Readiness_Preparation_V1.0.md` §6.
- **A long observation window** — the drill proves the answer, not stability over hours; the deployment checklist
  §7 E6 carries the observation window.
- **Production behaviour.** This is the development/demo host.

---

## §7 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §3 (no secret in the record), §7 (evidence standard), §13 (environment
  and database rules), §15.4 E (verification) and §15.3 (a database-affecting act outside routine deployment
  needs its own approval → `D-2`); Task List §VS-15 P4/P7 criterion 5/P8;
  `docs/operations/AMSDP_Operational_Runbook_V1.0.md` §7;
  `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §5.
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no probe was run against the live stack for this document; no container was stopped.
  `VS-15-OPEN-04` remains **OPEN**.
- **Written to:** `docs/operations/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and
  in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§159).
