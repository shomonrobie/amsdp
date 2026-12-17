# AMSDP — Second-Operator Runbook Walkthrough (V1.0)

| | |
|---|---|
| **Document** | `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-15** — the worksheet that lets a second person close criterion 6 (`VS-15-OPEN-01`) |
| **Authorisation** | `AMSDP-PO-STANDING-VS05-16-AUTH-01`; `.clinerules` §15 (routine deployment authority covers a restart; a stop/start drill does not); Task List §VS-15 P7 criterion 6 |
| **Author** | Cline (agent), on the Windows development workstation |
| **Status** | **PREPARED — NOT EXECUTED.** No second operator has walked the runbook; `VS-15-OPEN-01` stays **OPEN** until a person signs §6 |

---

## §1 — What this is

VS-15 criterion 6 asks that the operational runbook (`docs/operations/AMSDP_Operational_Runbook_V1.0.md`)
covers start, stop, restart, rollback, log location and escalation, *"and a second person can follow it
unaided"*. The runbook is written; the second half is unproven because **the author cannot be the second
person**. This worksheet is the instrument that produces that evidence: someone other than the author follows
the runbook and this sheet and records what happened.

**Who may be the walker.** A person other than Cline — the Product Owner, or a technician the Product Owner
designates. A walk by the author, by another agent, or a re-reading of the runbook is **not** a walkthrough and
closes nothing.

**What "unaided" means.** The walker reads the **operational runbook** and this worksheet only. No help from
the author during the walk; if a question had to be asked, that question is a **finding** (§5) — record it,
then continue. A finding is not a failure; an unrecorded question is.

---

## §2 — Preconditions

| # | Condition | How the walker checks it |
|---|---|---|
| 1 | SSH access to the Ubuntu host works | `ssh -o BatchMode=yes -o ConnectTimeout=10 shomonrobie@192.168.68.108 true; echo $?` → `0` |
| 2 | Repository on the host is at the revision the walker records | `cd /home/shomonrobie/amsdp; git rev-parse HEAD` → write it in §6 |
| 3 | Ten services are running | `docker compose -p amsdp ps` → 10 lines, `(healthy)` |
| 4 | The walker has the runbook open | `docs/operations/AMSDP_Operational_Runbook_V1.0.md` |

**Rules that bind the walker** (they are in the runbook; they are repeated so the sheet is self-contained):

- **Never `docker compose -p amsdp down -v`** — it destroys the volume `amsdp_pg_data`.
- **Never run `alembic upgrade`/`downgrade`, a seed, a restore or a reset** — each needs the Product Owner's
  approval per act (`.clinerules` §15.3).
- **Never edit `.env`** or print its values; never paste a password, DSN, JWT or token into this sheet.
- `docker compose restart` does **not** deploy code; a code change needs `_tools/amsdp_rebuild.sh <service>`.

---

## §3 — The walk

Tick each step, write exactly what you saw, and note the runbook section you used. **Command outputs may be
pasted; secrets never may.**

| # | Step (runbook §) | What to type | Expected | What the walker records | OK? |
|---|---|---|---|---|---|
| W1 | The map (§2) | `docker compose -p amsdp ps` | 10 services: `db`, eight backends, `frontend`, all `(healthy)` | number of lines, any service not healthy | ☐ |
| W2 | Liveness (§7) | `curl -s http://127.0.0.1:8110/health` … through `8117` (identity 8110, organization 8111, patient 8112, doctor 8113, scheduling 8114, appointment 8115, queuing 8116, audit 8117) | `{"status":"ok","service":"<name>"}` on all eight | the eight status bodies | ☐ |
| W3 | Readiness (§7, ladder L1) | `_tools/amsdp_rebuild.sh --verify` | 10 × `ok`, exit 0 | exit code and the last line | ☐ |
| W4 | Log location (§7) | `docker compose -p amsdp logs --tail=50 identity` | log lines on stdout — there is no log file inside the image | the first line you see; where you found the logs | ☐ |
| W5 | Restart counts (§7) | `docker inspect --format '{{.RestartCount}} {{.State.Health.Status}}' amsdp-identity-1` (repeat for one more service) | a number and `healthy` | the numbers | ☐ |
| W6 | Restart one service (§5; covered by `.clinerules` §15) | `docker compose -p amsdp restart audit`, then W3 again | the service comes back `healthy`, `_tools/amsdp_rebuild.sh --verify` still exit 0 | what you saw after the restart | ☐ |
| W7 | Escalation (§8) — answered on paper, no action | Read §8. *A colleague reports that a user from another organisation can see a record.* Who do you tell, and what do you bring? | "Product Owner immediately; caller identity, path shape, response status — never a token or password" | your answer, in your own words | ☐ |
| W8 | Rollback (§6) — read only | Read §6. Can a rollback restore the database from a backup? Is `git reset --hard` allowed? | **No** to a database restore; **no** to `reset --hard` — `git revert` of the offending commit, rebuild, re-verify | your two answers | ☐ |
| W9 | Stop / start (§3, §4) — **only if the Product Owner has given a window for it** | `docker compose -p amsdp stop` then `docker compose -p amsdp up -d` (or `_tools/amsdp_stack.sh up`), then W3 | 10 services healthy again, readiness 10 × `ok` | "not performed — no window" **or** what you saw | ☐ |

W1–W6 and W7–W8 are the walk. W9 is optional and **must not** be performed without a window the Product Owner
has agreed; stopping the stack interrupts the demo.

---

## §4 — What the walker must not do

- Do not run anything in the **deployment** checklist, the rollback procedure, or a migration — the walk is about
  operating the running stack, not deploying a new revision.
- Do not "fix" the runbook. If a step is wrong or unclear, record it in §5 — the runbook is corrected afterwards,
  by a separate edit, with the finding cited.
- Do not paste a credential, DSN, `.env` value or token into this sheet, an e-mail or a chat (`.clinerules` §3).
- Do not write test or demo business records to "see whether it works" — the walk reads and restarts; it does
  not create business data.

---

## §5 — Findings (to be filled by the walker)

| # | Step | What was unclear, wrong or missing | Your suggestion |
|---|---|---|---|
| F1 | | | |
| F2 | | | |
| F3 | | | |

A blank table means **no finding** — write "none" explicitly so it cannot be read as "not looked at".

---

## §6 — Sign-off (this is the evidence for `VS-15-OPEN-01`)

| | |
|---|---|
| **Walker (name)** | |
| **Relationship to the author** | (must be someone other than Cline) |
| **Date and time** | |
| **Host and revision walked** (`git rev-parse HEAD`) | |
| **Steps completed** | W1–W8 ☐ all · W9 ☐ performed ☐ not performed (no window) |
| **Questions asked of the author during the walk** | none ☐ · some ☐ → list them in §5 |
| **Verdict** | the runbook is followed unaided ☐ · partly ☐ · not ☐ |
| **Signature / confirmation** | |

**When this is signed with W1–W8 complete and no blocking finding**, `VS-15-OPEN-01` may be recorded as closed
with this sheet cited as the evidence. Until then it stays **OPEN**. The author does not sign it.

---

## §7 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §3 (no secret in any record), §7 (evidence standard — a signed worksheet
  is the independent artefact), §13 (environment facts), §15 (a restart is routine; a stop/start drill needs a
  window), §11/§12 (placement and registration); Task List §VS-15 P4 (runbook), P7 criterion 6, P8; the runbook
  it exercises: `docs/operations/AMSDP_Operational_Runbook_V1.0.md`.
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no walk was performed; no claim is made that a second person can follow the runbook.
- **Written to:** `docs/operations/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and
  in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§159).
