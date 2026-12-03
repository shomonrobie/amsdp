# AMSDP — DR-SCOPE-02: Deployment and Live Verification Record V1.0

**Date:** 2026-12-03 (host clock, Asia/Dhaka) · **Host:** Ubuntu PC `192.168.68.108`, repository of
record `/home/shomonrobie/amsdp` · **Workstation:** Windows PC `E:\amsdp` (the only contributor,
`.clinerules` §14).

**Status: DEPLOYED and VERIFIED — 104 live API assertions and 26 live browser assertions, both
`OVERALL: PASS`, zero failures. No migration ran, no schema changed, no seed ran, no `.env` was
edited, no business row was created, changed or deleted, and the `db` container was never recreated.
38 audit rows were written by the verification's own refusals and are itemised in §8. Nothing is
ACCEPTED.**

This is the evidence record for taking the published DR-SCOPE-02 work (`28af6ad` code, `716482a` and
`f97c1d3` documentation) from the repository onto the running demo stack and proving it live through
the published API and a real Chromium browser. It supersedes nothing. The plan remains
`docs/implementation/AMSDP_DR_SCOPE_02_Schedule_Queue_Slip_and_Count_Reconciliation_V1.0.md` §11.3,
whose eight steps are answered one by one in §6 and §7.

---

## 1. What was deployed

| Item | Value |
|---|---|
| Published tip deployed | **`f97c1d3303bc54e7da9a955396db73260c33acbe`** (`docs(register): record DR-SCOPE-02 publication SHAs and the verified push`), `hackathon-mvp` |
| Host `git rev-parse HEAD` before | `260797075596c04e1ac56f728fc9d6cb2a9fcf25` — five commits behind, tracked tree clean |
| Host `git rev-parse HEAD` after | **`f97c1d3303bc54e7da9a955396db73260c33acbe`** — equal to `origin/hackathon-mvp` on the workstation |
| Transport | **git bundle** (`git bundle create` from `2607970..f97c1d3`, 45,445 B, `git bundle verify` → *okay*, requiring exactly `2607970…`), copied by `scp` to `/tmp`, then `git fetch /tmp/…bundle hackathon-mvp` + `git merge --ff-only FETCH_HEAD`. The host still cannot reach GitHub (`git@github.com: Permission denied (publickey)`), exactly as §71 recorded |
| Commits contained | `28af6ad` (the fix), `716482a` (implementation record), `f97c1d3` (publication note), plus `7cba2c2`/`e8ff2e1` (DR-SCOPE-01 documentation updates) |
| Tree delivered | **25 files, +1,916 / −58** — 7 backend modules, 3 backend test modules (1 new), 7 frontend modules (1 new), 4 frontend test modules (2 new), 4 documents |
| Images rebuilt | **all nine application images** (the Product Owner's decision, §3.2): identity, organization, patient, doctor, scheduling, appointment, queuing, audit, frontend |
| Containers recreated | the same nine. `db` was excluded from the build and **not recreated** |
| Owner files preserved | the host's 5 untracked artefacts — `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/qmatic_onboarding`, `docs/qwaiting/qwaiting-dashboard-1.png`, `docs/qwaiting/qwaiting-dashboard-2.png` — untouched before and after (`git status --porcelain --untracked-files=all`: 5, the same 5) |

### 1.1 Image identity, before → after

12 hex digits of the local image id. The *after* column is what the stack now runs.

| Service | Before (`pre-drscope02`) | After |
|---|---|---|
| identity | `cbdfc48c2de7` | **`adfc510b9c5e`** |
| organization | `dfc8513da37f` | **`37b04593ce1d`** |
| patient | `767374528c42` | **`94faa5faaec4`** |
| doctor | `b91e7bf5b168` | **`74b85c93ea37`** |
| scheduling | `ff815cdad0de` | **`79046816929e`** |
| appointment | `13d64ceb8cb3` | **`44d124f83667`** |
| queuing | `b93785480f18` | **`83a42cee1ed0`** |
| audit | `5732b6dfa1e1` | **`d7eeeab8295a`** |
| frontend | `fdd59af7a2f9` | **`1335880e319e`** |
| **db (unchanged)** | `aa6cb33cf4c1` | `aa6cb33cf4c1` — created `2026-11-15`, started `2026-12-03T09:01:15Z`, both identical before and after |

Every pre-rebuild image is retained and tagged `amsdp-<service>:pre-drscope02` (§4.3 rollback).

---

## 2. The readiness phase — what was checked before anything was touched

Performed as a separate, non-destructive phase and reported to the Product Owner, who then authorised
the run. Every command was a read: `git rev-parse`, `git status`, `git ls-remote`, `docker compose ps`,
`docker image inspect`, `docker inspect`, `psql SELECT`, `curl`, `grep` inside the images, and
`_tools/amsdp_rebuild.sh --verify`.

| # | Question asked | Answer found |
|---|---|---|
| 1 | Local and remote Git revisions | workstation `HEAD` = `f97c1d3` = `origin/hackathon-mvp` = `git ls-remote`; tree clean |
| 2 | Host repository revision and tree | `2607970`, `hackathon-mvp`, tracked tree **clean**, 5 untracked owner artefacts |
| 3 | Can the target services be updated without overwriting owner work? | Yes — `git merge-base --is-ancestor 2607970 f97c1d3` → fast-forward possible; none of the 25 incoming paths collides with an untracked owner file; `_tools/` is tracked and **not** in the change set; `.env` is gitignored (`.gitignore:19`, mode `600`, last written 00:32 that day) and a merge cannot reach it |
| 4 | Service health and database revision | 10/10 `Up (healthy)`; `/health/ready` **200** on `:8110`–`:8117`; frontend `/` **200**; `alembic_version` = `c9a2f4b8d1e7` |
| 5 | Is a migration, seed, reset or database write required? | **No** — the repository's alembic head is `c9a2f4b8d1e7` (`python -m alembic heads`), the live revision is the same, and **no** `backend/alembic/versions/*` file is among the 25; there is no DDL, no seed and no configuration value in the change |
| 6 | Deployment and rollback procedure | Taken from this record's predecessor (`deployment/AMSDP_DR_SCOPE_01_…V1.0.md` §2/§9) and the restart runbook (`deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` §2–§3): rebuild → `up -d --no-deps` → readiness wait → deployed-code probe; rollback by image tag, never by rewriting Git history |

The readiness phase also produced the finding that mattered for correctness: **the running images
contained none of the DR-SCOPE-02 code**. The proof was content, not uptime —
`apply_doctor_scope` 0 occurrences in `/app/sessions.py`, `require_doctor_scope` 0 in
`/app/main.py`, `slip_available` 0 in queuing's `main.py`, `def status_counts` 0 in the image's
`common/queue_view.py`, the appointment dashboard carrying only its six pre-existing
appointment-status lines, and no `queueCountsHint` / `schedulesOwnOnly` / `slipAvailable` string in
`/app/.next`. All nine markers flip in §5.

**One thing the readiness phase could not settle and the owner decided:** `backend/common/queue_view.py`
changed, and the restart runbook (§2.2) says `common/` is copied into **all eight** backend images.
I verified who actually imports the module — `appointment` (`dashboard.py`, `tracking.py`) and
`queuing` (`main.py`, `display.py`) only; identity, organization, patient, doctor, scheduling and audit
never import it — so the minimum correct set was four services. The Product Owner chose the stricter
option: **rebuild all nine**, so that every image corresponds exactly to the deployed tree. That is
what was done.

---

## 3. Gates observed before the first write

| Gate | How it was satisfied |
|---|---|
| A fresh, verified backup | `_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` → **`amsdp_amsdp_20261203-173108.sql.gz`**, **1,782,762 B**, `gzip -t` **OK**, `sha256 7d69839facbb9a8800c7125c4c597b19da7b8b73d521ff1ad425878b39281d23`; row-count spot check inside the tool (organizations 421, patients 2,994). Stated plainly: the deployment performs **no** database write, so this dump is belt-and-braces, not a rescue path |
| Rollback point before building | all nine images tagged `pre-drscope02` (§4.3) |
| No migration needed | §2 row 5, and re-proved after the rebuild in §5 |
| No `.env` edit | the file was read only to obtain the shared demo password **inside the host process**; no `.env` value appears in this record, in any log, or in any command echoed here |
| Read-only preflight | the `pre` snapshot: HEAD, tree, image ids and creation times, container health, `db` container identity, `alembic_version`, 11 whole-database counts, 8 in-image code markers, 9 readiness probes, and the live queue population per doctor |
| Host clock | all host timestamps are Asia/Dhaka (+06); the record states UTC where the two could be confused |

---

## 4. The deployment

### 4.1 Code, by fast-forward from a verified bundle

```
== before ==
260797075596c04e1ac56f728fc9d6cb2a9fcf25
0                                   # tracked changes
From /tmp/amsdp-drscope02.bundle
 * branch            hackathon-mvp -> FETCH_HEAD
== merge --ff-only ==
 create mode 100644 docs/implementation/AMSDP_DR_SCOPE_02_…V1.0.md
 create mode 100644 frontend/lib/queue/counts.js
 create mode 100644 frontend/tests/queue-dashboard-counts.test.mjs
 create mode 100644 frontend/tests/queue-slip-visibility.test.mjs
== after ==
f97c1d3303bc54e7da9a955396db73260c33acbe
tracked changes: 0        untracked: 5   (the same five owner artefacts)
```

### 4.2 Images and containers

`_tools/amsdp_rebuild.sh --all` — build, then `up -d --no-deps` for the nine targets, then the
readiness wait. Exactly what it printed:

```
 Container amsdp-doctor-1        Recreated     Container amsdp-appointment-1   Started
 Container amsdp-identity-1      Recreated     Container amsdp-patient-1       Started
 Container amsdp-queuing-1       Recreated     Container amsdp-identity-1      Started
 Container amsdp-appointment-1   Recreated     Container amsdp-doctor-1        Started
 Container amsdp-patient-1       Recreated     Container amsdp-organization-1  Started
 Container amsdp-organization-1  Recreated     Container amsdp-queuing-1       Started
 Container amsdp-audit-1         Recreated     Container amsdp-scheduling-1    Started
 Container amsdp-scheduling-1    Recreated     Container amsdp-audit-1         Started
 Container amsdp-frontend-1      Recreated     Container amsdp-frontend-1      Started
==> Waiting for readiness (timeout 240s)
  every service is ready
```

`amsdp-db-1` appears in neither list: it was not built and not recreated. Its `Created` and
`StartedAt` are byte-identical in the `pre`, `post` and `after-verification` snapshots.

### 4.3 Rollback, and why it was not needed

No rollback was triggered. The procedure that was armed:

```bash
# armed before the build, for each of the nine services
docker tag amsdp-<svc>:latest amsdp-<svc>:pre-drscope02

# rollback, if a rebuilt service had misbehaved
docker tag amsdp-<svc>:pre-drscope02 amsdp-<svc>:latest
docker compose up -d --no-deps <svc>
```

Nothing in the run rewrote Git history, used `reset --hard`, `clean`, `stash`, `checkout .`, or
touched the database. A failed *build* would have been harmless on its own: `up -d --no-deps` runs
only for targets that built, so the containers would have kept running the previous image.

---

## 5. The no-change proof, and the deployed-code proof

### 5.1 Nothing in the database moved

Three snapshots — `pre` (11:30:38 UTC, before anything), `post` (11:40:26 UTC, immediately after the
rebuild), `after-verification` (11:44:45 UTC, after both verifiers).

| Measure | pre | post | after verification |
|---|---|---|---|
| `alembic_version` | `c9a2f4b8d1e7` | **`c9a2f4b8d1e7`** | **`c9a2f4b8d1e7`** |
| organizations | 421 | 421 | 421 |
| branches | 268 | 268 | 268 |
| staff_users | 1,748 | 1,748 | 1,748 |
| doctors | 605 | 605 | 605 |
| doctor_branches | 15 | 15 | 15 |
| patients | 2,994 | 2,994 | 2,994 |
| appointments | 2,384 | 2,384 | 2,384 |
| schedules | 17 | 17 | 17 |
| schedule_sessions | 4 | 4 | 4 |
| queue_entries | 51 | 51 | 51 |
| audit_events | 20,700 | 20,700 | **20,738** (§8) |

No queue entry moved either: the live population per doctor is identical in all three snapshots
(`demo-dr-002` waiting 1 / called 1 / in consultation 1 / skipped 1; `demo-dr-003` 2/1/1/0;
`demo-dr-008` 2/1/0/0; `demo-dr-010` 1/1/1/0; `demo-dr-014` 1/1/1/0). The deployment moved no row.

### 5.2 The code that is now running, proved by content

The same nine markers that read 0 before the rebuild, read after it:

| Marker (inside the running container) | before | after |
|---|---|---|
| scheduling `apply_doctor_scope` in `sessions.py` | 0 | **3** |
| scheduling `require_doctor_scope` in `main.py` | 0 | **7** |
| queuing `slip_available` in `main.py` | 0 | **1** |
| queuing `def status_counts` in `common/queue_view.py` | 0 | **1** |
| appointment `from common.queue_view import … status_counts` | 0 | **1** |
| frontend chunks containing `queueCountsHint` | 0 | **5** |
| frontend chunks containing `schedulesOwnOnly` | 0 | **6** |
| frontend chunks containing `slipAvailable` | 0 | **2** |

A healthy container proves nothing about which code it runs; this table does. It is the same
technique the readiness phase used to prove the *absence* of the code.

---

## 6. Live API verification — 104 assertions, 0 failures, `OVERALL: PASS`

A session script on the host (`/tmp/amsdp_drscope02_api.py`, driven by `…_api.sh`) signed in through
the published identity service as six real principals and called the published services directly on
`127.0.0.1:8110`–`8117`. **Every request was a `GET` except the sign-in `POST`.** Expectations were
read from the deployed database at run time — never hard-coded — so the run cannot pass by
coincidence on a different dataset. The demo password was read from the gitignored `.env` inside the
host process and never printed.

Principals and why each one: `doctor` = **Dr. Kamal Hossain** (`demo-dr-002`, `demo-br-001`) — the
doctor with **live queue entries**; `dr_anwar` = **Dr. Anwar Hossain** (`demo-dr-004`, `demo-br-002`)
— the reporting doctor, whose board is empty; `dr_sabrina` = **Dr. Sabrina Chowdhury**
(`demo-dr-009`, `demo-br-001`) — the only doctor with an **active session**, so the session checks are
not vacuous; `receptionist` (`demo-br-001`), `assistant` (`demo-dr-002`), `org_admin` (`demo-br-hq`).
The facility day resolved to **2026-12-03**.

| Group | What it proves | Assertions | Result |
|---|---|---|---|
| **P0** | Six sign-ins resolve the expected role, organization, branch and doctor — **from the token**: `demo-dr-002` for the doctor, `demo-br-002`/`demo-dr-004` for Dr Anwar, `demo-br-001` for the receptionist. The dashboard reports the facility day | 12 | PASS |
| **S1** | Schedule and session scope (Finding 2): `/schedules` returns **only the caller's own** rows; a same-branch colleague's `doctor_id` is **404**; an other-branch one **404**; `/branches/{own}/sessions` lists own sessions only; naming a colleague there **404**; `/doctors/{colleague}/sessions` **404**; a colleague's schedule **404** with a body **identical** to an unknown id; a colleague's availability **404**; a colleague's blocks **404**; own equivalents **200** | 22 | PASS |
| **S2** | No regression for the other roles: the receptionist still sees **every** session in the branch (2 of 2, spanning 2 doctors) and an `org_admin` may still filter by any doctor | 3 | PASS |
| **A1** | Dr Anwar's reported listing: his branch holds **3** schedules and he owns **1**; the API returns exactly his 1, and filtering by Dr Salma (his own branch) is **404** | 9 | PASS |
| **Q1** | The queue payload (Finding 3/4): `counts` names **every** status plus `active`; each figure equals the database; top-level `waiting`/`active` are the same numbers; **`waiting` is not the board** (`waiting=1` with 4 entries — precisely the defect); `active` = the four live statuses; the entry count equals `active`; **every entry carries a boolean `slip_available`** and the doctor's own are all `true` | 14 | PASS |
| **Q2** | The dashboard publishes the **same** breakdown: `queue.waiting/called/in_consultation/skipped/active` equal the queue page's, `queue.waiting` is **not** `queue_length` (1 vs 4), `queue_length` still means the active population (Q-2 compatibility), `checked_in` lives at the top level and **not** in `queue`, and the dashboard is scoped to `['demo-dr-002']` | 12 | PASS |
| **Q3** | Dr Anwar: an empty board is zero on both screens (0 entries, `counts.waiting` 0, `queue.waiting` 0), his dashboard is scoped to himself, and a colleague's board is **404** | 6 | PASS |
| **Q4** | The assistant sees their own doctor's board with the same counts, every entry printable, and another doctor's board is **404** | 4 | PASS |
| **Q5** | The receptionist may read the doctor's board with the same counts and **every entry printable** (branch-wide slips preserved); a doctor in another branch yields an **empty** board (observed `200` with 0 rows — §9.1) | 4 | PASS |
| **Q6** | `org_admin` may read any doctor's board, with the same counts | 2 | PASS |
| **P1** | Slip boundary unchanged: own slip **200** (727 B), a colleague's **404** with a body identical to an unknown entry, Dr Anwar refused another branch's entry **404** while his own previews **200**, the receptionist prints a branch colleague's **200**, the assistant prints their doctor's **200** and is refused a colleague's **404** | 12 | PASS |
| **R1** | DR-SCOPE-01 intact: the doctor's patient list is exactly the **60** patients linked to his appointments; `/doctors` returns **exactly his own record**; the audit trail is **403** to a doctor; the dashboard's appointment total equals his own day (6) | 6 | PASS |

### 6.1 The live figures behind the counts (§11.3 step 8)

| Principal | Doctor | Branch | Date | waiting | called | in consultation | skipped | active |
|---|---|---|---|---|---|---|---|---|
| `doctor` | Dr. Kamal Hossain `demo-dr-002` | `demo-br-001` | 2026-12-03 | **1** | **1** | **1** | **1** | **4** |
| `dr_anwar` | Dr. Anwar Hossain `demo-dr-004` | `demo-br-002` | 2026-12-03 | 0 | 0 | 0 | — | 0 |

This is the Product Owner's original observation, reproduced on live data without writing anything:
the old dashboard would have printed **4** under the label *Waiting* beside one waiting row on the
queue page. The deployed stack prints `Waiting 1 · Called 1 · In Consultation 1 · Skipped 1 ·
Active in queue (total) 4`, and both screens print the same numbers because both call
`common/queue_view.status_counts`.

**A note on the live dataset, since it shaped the checks (honestly):** the demo stack is in use while
it is being verified, so the counts moved between the readiness read and the run — `demo-dr-008` went
from `waiting` 1 / `active` 2 to `waiting` 2 / `active` 3. Nothing in the run hard-codes a figure:
each expectation is a database read taken immediately before the assertion, which is why the drift
cannot make a check pass falsely.

---

## 7. Live browser verification — 26 assertions, 0 failures, `OVERALL: PASS`

Real Chromium (Playwright) drove the deployed frontend at `http://127.0.0.1:3100`, signing in through
the real login form with the shared demo password (read inside the host process, never echoed) and the
locale forced to English. Expected numbers again came from the database.

| Case | What the browser did | Result |
|---|---|---|
| **B1** | Dr Kamal opens `/schedules`: the "Showing your own schedule only." note is rendered, and **no colleague's name is anywhere on the page** (2 branch colleagues checked) | 3 PASS |
| **B1b** | **Dr Sabrina** (who has a real session) opens `/schedules`: the note is present, **exactly 1 row**, her own name present, and **7 branch colleagues absent**. This is the reported defect exercised against a page that actually has a row — the check is not vacuous | 4 PASS |
| **B2** | `/queue` as Dr Kamal: the summary line reads **`Waiting: 1 · Called: 1 · In Consultation: 1 · Skipped: 1 · Active in queue (total): 4`**; each status is named separately; `waiting` is not the active total; and there is **one slip action per live row** (4 buttons / 4 rows) — no offered slip the server would refuse | 6 PASS |
| **B3** | `/slip/<own entry>` renders the real slip (`Token slip · Main Branch · T-DR002-002 · Doctor Dr. Kamal Hossain`), no refusal message | 2 PASS |
| **B4** | `/dashboard`: the queue panel states `Waiting: 1`, `Called: 1`, `In Consultation: 1`, `Active in queue (total): 4` — the same four figures as the queue page | 4 PASS |
| **B5** | `/patients` still reports the doctor's own **60** patients (DR-SCOPE-01 intact) | 2 PASS |
| **B6** | Dr Anwar: his `/schedules` carries the own-only note and his name with no colleague present; his `/queue` renders the counts line `Waiting: 0 · Called: 0 · In Consultation: 0 · Active in queue (total): 0` and offers **no slip row**; his `/dashboard` states `Waiting: 0` | 5 PASS |

Screenshots (full page, on the host, `/tmp/drscope02_shots/`):
`01_schedules_doctor.png`, `01b_schedules_dr_sabrina.png`, `02_queue_doctor.png`, `03_slip_own.png`,
`04_dashboard_doctor.png`, `05_patients_doctor.png`, `06_schedules_anwar.png`,
`07_queue_anwar.png`, `08_dashboard_anwar.png`.

**The browser run changed no data.** It visits pages and reads them; it saves nothing, prints nothing
(the slip is a *preview*, not the audited print action) and flips no setting.

### 7.1 The plan's eight steps (§11.3), answered

| §11.3 step | Where it is answered |
|---|---|
| 1. Deploy `scheduling`, `queuing`, `appointment`, `frontend` | §4 — and with the owner's wider decision, all nine images |
| 2. Dr Anwar's `/schedules`: only his sessions, the own-only note, no Sabrina / Fatima rows | §6 A1 (API: 1 of 3 schedules, colleagues **404**) and §7 B6 (browser: note, his name, no colleague) |
| 3. `GET /schedules?doctor_id=<other>` and `GET /branches/<b>/sessions?doctor_id=<other>` → **404** | §6 S1 (both **404**, body identical to an unknown id) and A1 (Dr Salma) |
| 4. `/queue`: every row's slip button opens that row's slip; no refused slip offered | §6 Q1/P1 (per-entry `slip_available`, boundary unchanged) and §7 B2/B3 (4 buttons / 4 rows; the slip renders) |
| 5. `/dashboard`: Waiting, Called, In consultation and Active separate; Waiting = `waiting` rows on `/queue` | §6 Q2 (all five figures equal, `queue.waiting` 1 ≠ `queue_length` 4) and §7 B2/B4 (identical strings on both screens) |
| 6. `/slip/<own entry>` previews/prints; a receptionist still prints branch-wide | §6 P1 and §7 B3 |
| 7. DR-SCOPE-01 intact: `/patients`, `/dashboard`, `/audit`, `/doctors` | §6 R1 (60 patients, own doctor record only, audit **403**, scoped dashboard) and §7 B5 |
| 8. Record the observed figures as live evidence | §6.1 |

---

## 8. The 38 audit rows, itemised

`audit_events` went **20,700 → 20,738** during the verification window. They are **not** test
scaffolding that may be tidied away — the trail is append-only (`.clinerules` §3) — and they are not
business changes either:

| Action | Role | Rows |
|---|---|---|
| `request.denied` | `doctor` | **34** |
| `request.denied` | `assistant` | **4** |

Every one is the refusal record of a check this run performed: the colleague's `doctor_id` that must
answer 404, the colleague's schedule, availability, blocks, sessions and slip, the audit trail refused
to a doctor, and the assistant's colleague board. **The denials are recorded, not swallowed** — that
is the rule, and this is the rule working. Nothing else was written:

| Check | Result |
|---|---|
| `queue_entries` created/updated in the window | **0** |
| `appointments` created in the window | **0** |
| `login_attempts` rows remaining (throttle) | **0** — every successful sign-in cleared its own bucket |
| Rows created, changed or deleted in any other business table | none (the 11 counts in §5.1 are identical) |

---

## 9. Deviations, corrections, and what this record does not claim

### 9.1 One observed behaviour I did not "fix" and will not overstate

A receptionist asking for a **doctor in another branch** (`GET /queue?doctor_id=demo-dr-004&date=…`
from `demo-br-001`) receives **HTTP 200 with an empty board**, not a 404. I had written the assertion
as "404" and it failed. On reading the route I found the cause: `doctor_id` is a plain filter, and the
branch is enforced by *filtering* to the caller's branch, so a foreign doctor simply matches no rows.
**Nothing is disclosed** — the response carries zero entries and no patient, name or token — so the
multi-tenant boundary holds; but it is not the non-disclosing-404 *shape* used for foreign ids
elsewhere, and I am recording that rather than dressing it up as a pass. It is pre-existing behaviour,
not introduced by DR-SCOPE-02, and changing it would be a product decision outside this work package.
Open item for the Product Owner: leave it, or align it to 404 for consistency.

### 9.2 My own expectation errors, corrected openly

The first API run reported 8 failures and the first browser run 2. **None was a product defect**; each
was a wrong assumption in the test. They are listed so the green result is not mistaken for a first-time
pass:

| # | What I asserted | What the deployed service actually requires or does | Correction |
|---|---|---|---|
| 1 | `GET /queue?doctor_id=…` | `date` is a **required** query parameter (`Query(...)`); the screen supplies the facility day | the verifier now reads `facility_today` from the dashboard and passes `date` |
| 2 | `GET /schedules/{id}/available-slots` | requires `date_str` (`Query(...)`) | the verifier passes it |
| 3 | `GET /patients?limit=200` | `limit` is `le=100` — 200 is a **422** by design | the verifier asks for 100 |
| 4 | the session-scope checks used `demo-dr-002` | he has **no** `schedule_sessions` row; the whole organization has **4**, all in `demo-br-001` | the checks moved to `dr_sabrina`, who has one, so a colleague's session genuinely exists to be refused |
| 5 | Dr Anwar's branch holds sessions to be withheld | `demo-br-002` holds **0** active sessions | the assertion now states what is true: his session list is empty and matches the database |
| 6 | a foreign-branch doctor → 404 | see §9.1 | the assertion now checks "no rows disclosed" |
| 7 | the summary line says "In consultation" | the shipped English copy is **"In Consultation"** | the assertion matches the shipped label |

**No product code was changed during the deployment or the verification.** The only edits in this
session were to the two session scripts in `/tmp`, which are not repository artefacts.

### 9.3 Other honest notes

* `/schedules` as `demo-dr-002` renders an **empty session table** — he has one schedule and no
  sessions. The page-level proof of the fix therefore uses `dr_sabrina` (B1b), who has a real row; the
  API-level proof (S1/A1) uses both.
* The verification scripts are session tools in `/tmp`, not repository artefacts — deliberately, as in
  §71: they read the demo password and are arguments for a browser. They will not survive a reboot;
  their outputs, and the nine screenshots, are transcribed in this record.
* **P10 — the Product Owner's own browser walk-through — is still outstanding.** This record
  substitutes machine execution for it, not the owner's judgement.
* **DV-6** (two "Uttara Branch" rows) is untouched and remains open.
* **Nothing is ACCEPTED.** Acceptance is the Product Owner's, and this record does not anticipate it.
* No migration ran, so no migration-manifest entry is required (`.clinerules` §11).

---

## 10. Evidence status (`.clinerules` §7)

| Level | Items |
|---|---|
| **IMPLEMENTED** | The DR-SCOPE-02 corrections, as recorded in register §72 and `docs/implementation/AMSDP_DR_SCOPE_02_…V1.0.md` |
| **TESTED** | 104 live API assertions and 26 live browser assertions, both `OVERALL: PASS`, on this host at `f97c1d3`. The unit evidence stands as recorded: 25 backend tests in the new module plus the 173-test scratch set, and 770 frontend tests |
| **VERIFIED** | Independent artefacts beyond the verifiers' exit codes: the nine in-image code markers flipping 0 → present (§5.2); `alembic_version` unchanged across three snapshots; 11 whole-database counts identical before, after and after-verification; the live queue population per doctor identical across all three; the `db` container never recreated (same `Created` and `StartedAt`); the 38 audit rows itemised in §8; zero error/traceback lines in all nine services; nine full-page screenshots |
| **ACCEPTED** | **Nothing.** Acceptance is the Product Owner's |

---

## 11. Governance and skill compliance (`.clinerules` §6)

**Domains touched** (§4 routing): deployment/infrastructure (Docker, ports, host), backend API/service
endpoints, authentication and RBAC/permissions, multi-tenant org/branch/doctor isolation, queue and
workflow transitions, dashboard metrics, audit and denial recording, frontend UI, and documentation.

**Precedence applied (§1):** `.clinerules` non-negotiables → the Product Owner's explicit instruction
and the approved business rules (BR §7.4/§7.5/§8.5, §14–§15, §23.7, §25, §28) → AMSDP governance
records → adapted engineering rules → general defaults. Q-2 (2026-11-25) and P-DRS-3 (2026-12-02) are
read as refined, not overturned.

**Documents read this session:** `.clinerules` (§§13–14) — the task's own starting point;
`docs/implementation/AMSDP_DR_SCOPE_02_…V1.0.md` §11.3 (the checklist this record answers);
`docs/deployment/AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md` (gates, procedure,
rollback, disclosure conventions); `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`
§1–§3 (which action follows which change, and the `common/` trap);
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §71/§72; and the code itself where the
procedure depended on it (`queuing/main.py`, `queuing/slip.py`, `scheduling/main.py`,
`scheduling/sessions.py`, `appointment/dashboard.py`, `patient/main.py`, `doctor/main.py`,
`frontend/pages/*`, `frontend/lib/i18n.js`).

**Skills:** **none installed** in this workspace (`.clinerules` §5 — verified: no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). No skill was used and none is claimed; the governance documents
above were the governing material.

**Non-negotiables honoured (§3):**

* no secret was logged or exposed — the demo password was read from the gitignored `.env` **inside the
  host process** by the wrapper scripts and never printed, and no `.env` value appears in this record,
  in a log, or in any command quoted here; the JWT secret and database URL were never read;
* access is enforced server-side and was proved so: scope comes from the token (`P0`), a colleague's
  `doctor_id` is 404 regardless of what the client asks, and `slip_available` is only a presentation
  hint — the route refused the foreign slip even though the browser never offered it;
* cross-tenant/cross-doctor access fails closed with a **non-disclosing 404**, byte-identical to an
  unknown id (asserted for a schedule and for a queue entry);
* the tenant key remains `organization_id`; no second tenant column was introduced and no schema
  changed;
* the audit trail is append-only: the 38 rows written during verification are disclosed and kept, not
  removed (§8);
* **denials are recorded** — literally: all 38 rows are `request.denied`;
* every claim above is tied to a command, a count or a screenshot; nothing is claimed that was not run.

**Deployment authority (§14.3).** Commit/push authority is publication only. The rebuild, the container
recreation and the audit rows were performed under the Product Owner's **explicit authorisation for
this session**, after a separate non-destructive readiness report and a direct question naming the
available scopes; the owner chose "all 9 images (8 backends + frontend) for image/tree consistency,
read-only count check". No other configuration changed under cover of it: no `.env` edit, no database
write, no migration, no seed, no reset, no deployment of anything outside this repository.

**Test safety (§13.5).** Nothing destructive was pointed at `amsdp`. No `AMSDP_TEST_MODE=destructive`
run, no test database created, no role or credential changed, no purge executed. The verifiers are
read-only by construction: every request is a `GET` except the sign-in `POST`.

**Evidence standard (§7).** IMPLEMENTED, TESTED, VERIFIED and ACCEPTED are kept separate in §10;
nothing is called ACCEPTED and P10 remains the owner's.

---

## 12. Where this is recorded

* **This document** — `docs/deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`
  (new; the `deployment/` subject folder per `.clinerules` §11).
* **Register** — `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§73**, which summarises
  this run and links here.
* **Docs Index** — `docs/governance/AMSDP_Docs_Index_V1.0.md`, a new `deployment/` row and
  **Revision 115**.
* **Not changed:** the DR-SCOPE-02 implementation record, the DR-SCOPE-01 deployment record, the
  security report, the decision record and the roadmap. Nothing in them was falsified by this run; the
  implementation record's §11.3 steps were executed, which it already anticipated. No historical
  document was moved, renamed, rewritten or deleted (`.clinerules` §11), and no migration was
  performed, so no migration-manifest entry is required.






