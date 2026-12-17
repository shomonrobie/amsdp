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

---

## §8 — Addendum, 2026-12-17: arrangement and facilitation record (`VS-15-OPEN-01`)

**Authority:** Product Owner instruction *"AMSDP — Continue VS-15 Closure and VS-16 Release Readiness"*
(2026-12-17), item 1: *arrange and facilitate the human second-operator W1–W8 security walkthrough; do not sign
on behalf of the second operator.* **No production code, schema, migration or test changed by this addendum;
nothing was walked and nothing was signed.**

### 8.1 What is arranged, as at this date

| Item | State |
|---|---|
| Instrument | this worksheet — §2 preconditions, §3 the walk W1–W9, §5 findings table, §6 sign-off block |
| Rules the walker needs | in §2 (never `down -v`; no migration/seed/restore/reset; never edit `.env` or paste a secret; `restart` deploys no code) |
| Read-only environment read, 2026-12-17 | SSH Windows → host works; host `git rev-parse HEAD` = `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d`, branch `hackathon-mvp`; `git status --porcelain` shows only the three host-only untracked paths (`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`); ten services `Up … (healthy)`; `_tools/amsdp_rebuild.sh` and `_tools/pg_backup.sh` present; `amsdp` Alembic revision `d1a4c7e92b38` |
| What the read proves | the walk can start without preparation — **not** that the revision or service state will be the same on the day of the walk: the walker re-reads and records them (§2, §6) |

### 8.2 The hand-off — what the walker is given

1. `docs/operations/AMSDP_Operational_Runbook_V1.0.md` (the runbook under test).
2. this worksheet.
3. the note below — nothing else. No coaching during the walk: a question asked of the author is a finding
   (§1, §5), recorded rather than answered in the moment.

> **Walker brief (hand to the second operator).** You are the second operator for `VS-15` criterion 6: the first
> person other than the author to follow the AMSDP operational runbook unaided. Open the runbook and the
> worksheet `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md`. Check the four preconditions in
> §2, then walk W1–W8 exactly as written, recording what you saw in §3 and anything unclear, wrong or missing in
> §5. W9 (stop/start) is **not** part of the walk unless the Product Owner has given a window for it; leave it
> recorded as "not performed — no window". Never run a migration, seed, restore, reset or
> `docker compose -p amsdp down -v`, never edit `.env`, and never paste a password, DSN, JWT or token into the
> sheet or a message. When W1–W8 are done, fill in §6 — name, date and time, host revision, steps completed,
> whether any question was asked of the author, your verdict and your signature/confirmation — and return the
> signed sheet to the Product Owner.

### 8.3 What the author will do when the signed sheet returns

- Record the walk in the `VS-15` closure evidence record as a new addendum, quoting the §6 sign-off data (name
  and role as given; never a credential), the revision walked, and any §5 finding.
- If §6 is signed with **W1–W8 complete and no blocking finding**, record `VS-15-OPEN-01` as **closed** with
  this sheet as the evidence, and update the docs index and register in the same change.
- If findings are recorded, open the runbook correction as a **separate** edit that cites each finding (never an
  edit that silently fixes the sheet), and state whether `VS-15-OPEN-01` closes or stays open.
- The author does **not** re-walk the steps, does not countersign as a second operator, and does not close
  `VS-15-OPEN-01` on the strength of a re-reading.

### 8.4 What cannot be arranged from here

- **The person.** The walk must be performed by a person other than Cline — the Product Owner or a technician the
  Product Owner designates. An agent cannot summon or stand in for that person, and does not claim to.
- **The signature.** §6 is signed by the walker. Until then `VS-15-OPEN-01` stays **OPEN**.
- **W9.** A stop/start needs a Product Owner window; `D-2` is **NOT SCHEDULED**, so W9 stays "not performed".

### 8.5 Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §7 (evidence standard — the signed sheet is the independent artefact), §13.1/§13.3
  (the environment read was a read-only SSH session; no secret read or printed), §15.3 (nothing on the host was
  changed), §11/§12 (placement, registration); `docs/operations/AMSDP_Operational_Runbook_V1.0.md`.
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no walk, no signature; no fetch, rebuild, restart, migration or restart window on the host.
- **Written to:** `docs/operations/`; registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 210)
  and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§169).

---

## §9 — Addendum, 2026-12-17 (later): the Product Owner's host session — what it evidences against W1–W9, and what `VS-15-OPEN-01` still needs

**Source.** A terminal session pasted by the Product Owner from `shomonrobie@shomonrobie-H81M-DS2`
(`~/amsdp`; one command was run from `~/projects/carbontally-crewai`) on 2026-12-17, plus a read-only SSH
confirmation by the author immediately afterwards (HEAD, `docker compose -p amsdp ps`, `docker inspect`
Created / StartedAt / RestartCount, `select version_num from alembic_version`, `_tools/amsdp_rebuild.sh --verify`,
`docker image ls`). The session was the Product Owner's own; **nothing in this addendum was performed by the
agent**, which only read.

### 9.1 What the session did, as pasted

| # | Command as run | Observed result |
|---|---|---|
| 1 | `docker compose -p amsdp ps` (from `~/projects/carbontally-crewai`) | 10 services, all `Up 7 hours (healthy)` — the `-p amsdp` project flag works from any directory |
| 2 | `curl -s http://127.0.0.1:8110/health` | `{"status":"ok","service":"identity"}` |
| 3 | `_tools/amsdp_rebuild.sh --verify` (first attempt, from `~/projects/carbontally-crewai`) | `bash: _tools/amsdp_rebuild.sh: No such file or directory` — the tool is repository-relative; it runs from `~/amsdp` |
| 4 | `_tools/amsdp_rebuild.sh --verify` (from `~/amsdp`) | 10 × `ok`; `appointments/list` without a token → HTTP 401; `http://127.0.0.1:3100/appointments` → HTTP 200 |
| 5 | `docker inspect --format '{{.RestartCount}} {{.State.Health.Status}}' amsdp-identity-1` | `0 healthy` |
| 6 | `docker compose -p amsdp restart audi` | `no such service: audi` — typographical, no effect |
| 7 | `docker compose -p amsdp restart audit` | `amsdp-audit-1 Started` (4.0 s) |
| 8 | `docker compose -p amsdp stop` | 10/10 stopped (includes `amsdp-db-1`) |
| 9 | `_tools/amsdp_stack.sh up` | 10/10 started; `db` Healthy; "all services ready after 2 probe(s)"; status table 10 × healthy |
| 10 | `git rev-parse HEAD` (from `~/amsdp`) | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` |

### 9.2 What it evidences, item by item

| Step | Evidenced by the session | Still missing for the sheet |
|---|---|---|
| W1 | yes — 10 services `(healthy)` | §6 signature |
| W2 | **part only** — `identity` (8110) only | the `/health` bodies of the other seven backends (8111–8117) |
| W3 | yes — 10 × `ok`, from `~/amsdp` | the operator did not print the exit code; the author's read-only re-run returned **0** |
| W4 | yes — `logs --tail=50 identity` printed log lines on stdout | the walker's recorded "first line" |
| W5 | part — `identity` = `0 healthy` (one service, not two) | a second service's number |
| W6 | `restart audit` succeeded; no `--verify` was run between it and the stop | the W3 re-run *straight after* the restart |
| W7 | — | the two paper answers, in the walker's own words |
| W8 | — | the two paper answers |
| W9 | **performed** — `stop` then `_tools/amsdp_stack.sh up`; 10 × healthy after; the author's read-only `_tools/amsdp_rebuild.sh --verify` afterwards → exit 0 | the walker's recorded observation |

### 9.3 Host state after the session — author's read-only confirmation, 2026-12-17

| Fact | Value |
|---|---|
| Host HEAD / branch | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` on `hackathon-mvp` — unmoved |
| Working tree | the three host-only untracked paths only |
| Services | 10 / 10 `Up (healthy)`, started `2026-12-17T13:27:14Z`–`13:27:30Z` (≈19:27 +06) |
| Containers recreated? | **no** — `Created` unchanged (`amsdp-db-1` 2026-11-15; backends 2026-12-08; `frontend` 2026-12-09) |
| Images | unchanged — `latest` tags 2026-12-08 18:07–18:08, `appointment` 2026-12-09 10:52, `frontend` 2026-12-09 18:00 (+06) |
| `RestartCount` | `0` on `audit`, `identity`, `db`, `frontend` — a manual `docker compose restart` does not increment it; only a restart-policy restart does |
| `amsdp` revision | `d1a4c7e92b38` — unchanged; no migration ran |
| Readiness | `_tools/amsdp_rebuild.sh --verify` → 10 × `ok`, exit **0** |

### 9.4 Status

`VS-15-OPEN-01` remains **OPEN**: the sheet is unsigned (§6), W2 is one backend of eight, W5 is one service, the
W6 → W3 re-run and the W7/W8 answers are absent. Two observations for the runbook, for a separate edit if the
Product Owner adopts them: the rebuild tool is repository-relative (§9.1 item 3), and `RestartCount` does not move on
a manual restart (§9.3) — a walker reading W5/W6 may expect it to.

### 9.5 Governance and skill compliance (`.clinerules` §6)

- **Applied:** §7 (evidence standard — the session output is the owner's artefact; the author read only),
  §13.3/§13.4 (read-only SSH; names read, not assumed), §15.3 (the `restart audit` and the `stop`/`up` were the
  Product Owner's own acts; the agent changed nothing on the host), §3 (no secret), §11/§12 (placement,
  registration).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no walk authored or signed by the agent; no host mutation by the agent.
- **Written to:** `docs/operations/`; registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 211) and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§171).

