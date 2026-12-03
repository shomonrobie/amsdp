# AMSDP — DR-WORK-01 Deployment and Live Verification Record V1.0

**Work package:** DR-WORK-01 — Doctor day view and patient history
**Deployed commit:** `f8211e08c68ef3043b99697d3cff9459cb4d65d5` (the DR-WORK-01 code at `85c4667`, plus two
documentation commits `bbe263e` and `f8211e0`)
**Host:** Ubuntu development/demo host `192.168.68.108`, repository of record `/home/shomonrobie/amsdp`
**Date of run:** 2026-12-03, 18:52–19:08 host time (+06)
**Authorisation:** Product Owner answers to **D-R-1…D-R-4**, given 2026-12-03 (verbatim scope in §2)
**Readiness assessment:** `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md`
**Verdict of this record:** the nine application images were rebuilt and replaced, the database was not
touched, **178/178 API assertions and 50/50 browser assertions passed**, and the deployment is
**VERIFIED** on this host. Nothing is **ACCEPTED** — that is the Product Owner's act, not the agent's.

---

## 1. What was deployed

Code, and nothing else. The change set is `f97c1d3..f8211e0`, **20 paths**:

| Kind | Paths |
|---|---|
| Backend (code) | `backend/appointment/worklist.py` (new), `backend/common/appointment_view.py` (new), `backend/appointment/{main,dashboard}.py` |
| Backend (tests) | `backend/tests/test_doctor_worklist.py` (new) |
| Frontend (code) | `frontend/lib/worklist/day.js` (new), `frontend/lib/patients/history.js` (new), `frontend/components/PatientHistoryPanel.js` (new), `frontend/pages/{dashboard,patients}.js`, `frontend/lib/i18n.js`, `frontend/next.config.js` |
| Frontend (tests) | `frontend/tests/doctor-worklist.test.mjs` (new) |
| Documentation | the readiness assessment, the implementation report, the DR-WORK-03 decision brief, the DR-SCOPE-02 record, `docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` |

**Not deployed, by design:** no migration (repository `alembic heads` = live `alembic_version` =
`c9a2f4b8d1e7`), no seed, no schema change, no dependency change, no `docker-compose.yml` change, no
`.env` change, and **no `db` container build or recreate**.

---

## 2. The authorisation under which this ran

| Decision | Question | Product Owner's answer | What this record shows |
|---|---|---|---|
| **D-R-1** | rebuild two services or all nine? | **all nine application services; not the `db` container** | nine images rebuilt (§4.2), `db` untouched (§4.4) |
| **D-R-2** | authorise the deployment, and its window | **authorised, 10–15 minutes allowed** | ran 18:52–19:08 host time |
| **D-R-3** | take a fresh backup though nothing writes? | **yes, and verify it** | §4.1 — dumped, `gzip -t`, `sha256` recorded |
| **D-R-4** | API assertions only, or also a browser walk-through? | **both** | §6 (178 API) and §7 (50 browser) |

The owner's five pre-conditions were all met: repeat the host and repository checks (§3); confirm the
five untracked owner artefacts are unchanged (§3.1); preserve the database revision and data (§3.2,
§5.1); tag the current images for rollback (§4.3); use the verified bundle transport and **not**
`git pull` (§4.2).

---

## 3. Pre-flight — the checks taken before anything was touched

All read-only. Snapshot script: `/tmp/drwork01_preflight.sh` (output `/tmp/drwork01_pre.txt`).

### 3.1 Repository and the five owner artefacts

```
head=f97c1d3303bc54e7da9a955396db73260c33acbe
tracked_dirty=0
untracked_count=5
docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md | 86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779
docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md | dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950
docs/qwaiting/qmatic_onboarding | e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272
docs/qwaiting/qwaiting-dashboard-1.png | 6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086
docs/qwaiting/qwaiting-dashboard-2.png | 49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2
```

The workstation was at `f8211e0`, `git ls-remote origin hackathon-mvp` also `f8211e0`, working tree
clean. These five artefacts were re-hashed after the fast-forward (§4.2) and again at the end (§10):
**identical in all three snapshots**, and no incoming path collides with any of them.

### 3.2 Database, revision and the container that holds it

```
alembic|c9a2f4b8d1e7
organizations 421 · branches 268 · staff_users 1,748 · doctors 605 · doctor_branches 15
patients 2,994 · appointments 2,384 · schedules 17 · schedule_sessions 4 · queue_entries 51
audit_events 20,743
db created=2026-11-15T07:43:45.525801162Z started=2026-12-03T09:01:15.840086713Z
```

Ten containers `running/healthy` (**10/10**); `alembic_version` = `c9a2f4b8d1e7`.

### 3.3 The code was provably *absent* before the rebuild

| Probe | Before |
|---|---|
| `/app/worklist.py` in the `appointment` image | **absent** |
| `/app/common/appointment_view.py` | **absent** |
| `grep -c bucket_of /app/dashboard.py` | **0** |
| `grep -c worklist /app/next.config.js` (frontend image) | **0** |
| `grep -rl dayList /app/.next` (frontend image) | **0 files** |
| `GET :8115/api/v1/worklist/day` | **404** |
| `GET :3100/api/v1/worklist/day` (through the rewrite) | **404** |

A healthy container proves nothing about which code it runs; this table and §5.2 do.


---

## 4. The deployment

### 4.1 Backup first (D-R-3)

```
==> Backup written: /home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-185526.sql.gz
-rw-rw-r-- 1 shomonrobie shomonrobie 1784367 Dec  3 18:55 …sql.gz
gzip -t: OK
8fdf65d3355e131c548686d2450b0d57637aa9e40a020376238b2db322789d89  …sql.gz
organizations=421
patients=2994
```

1,784,367 bytes compressed (9,791,788 uncompressed), integrity verified, SHA-256 recorded, and the two
spot counts match the pre-flight snapshot. The dump is the honest belt-and-braces the readiness
assessment described: this deployment performs **no database write**, so the backup was never a rescue
path. Credentials were read by the script from the host's gitignored `.env` and never printed.

### 4.2 Code, by fast-forward from a verified bundle — not `git pull`

The host cannot fetch from GitHub (`Permission denied (publickey)`, readiness §3/§11 B-1), so the
transport is bundle → `scp` → `fetch` → `merge --ff-only`:

```
== bundle ==  89,853 bytes; verify: contains f8211e0…, requires f97c1d3…
== before ==  f97c1d3303bc54e7da9a955396db73260c33acbe   tracked changes: 0   untracked: 5
From /tmp/drwork01.bundle
 * branch            hackathon-mvp -> FETCH_HEAD
== merge --ff-only ==
 20 files changed, 3824 insertions(+), 34 deletions(-)
 12 files created (worklist.py, appointment_view.py, the three libs/panel, the two tests,
    the four documents)
== after ==   f8211e08c68ef3043b99697d3cff9459cb4d65d5   tracked changes: 0   untracked: 5
```

The five untracked artefacts re-hashed to the **same five SHA-256 values** as §3.1. Nothing was
stashed, reset, checked out or pulled. The bundle file was removed from `/tmp` after the merge.

`git status -sb` now reads `[ahead 89]`: a **stale remote-tracking ref** on a host that cannot fetch
(readiness §11 B-2). It is not divergence — the workstation and `git ls-remote` both say `f8211e0`.

### 4.3 Rollback armed before anything was rebuilt

```
amsdp-appointment:pre-drwork01   44d124f83667      amsdp-patient:pre-drwork01       94faa5faaec4
amsdp-audit:pre-drwork01         d7eeeab8295a      amsdp-queuing:pre-drwork01       83a42cee1ed0
amsdp-doctor:pre-drwork01        74b85c93ea37      amsdp-scheduling:pre-drwork01    79046816929e
amsdp-frontend:pre-drwork01      1335880e319e      amsdp-identity:pre-drwork01      adfc510b9c5e
amsdp-organization:pre-drwork01  37b04593ce1d
```

Each ID equals the `:latest` ID recorded in the pre-flight snapshot, so the armed tags point at exactly
the images that were running. `amsdp-<svc>:pre-drscope02` and `amsdp-<svc>:pre-f5a` (where they existed)
were **not** deleted, so two older levels remain. **No rollback was triggered;** `db` was never tagged,
because it was never rebuilt.

### 4.4 The nine rebuilds

`_tools/amsdp_rebuild.sh --all` — build, then `up -d --no-deps` for the nine application targets, then
the readiness wait, then its own verify pass:

```
==> Rebuilding: identity organization patient doctor scheduling appointment queuing audit frontend
 Container amsdp-identity-1  Started        Container amsdp-audit-1         Started
 Container amsdp-doctor-1    Started        Container amsdp-queuing-1       Started
 Container amsdp-patient-1   Started        Container amsdp-scheduling-1    Healthy
 Container amsdp-frontend-1  Started        Container amsdp-appointment-1   Started
 Container amsdp-organization-1 Started
==> Waiting for readiness (timeout 240s)
  every service is ready
==> Verifying the running stack (read-only)
  db healthy ok · identity healthy ok · organization healthy ok · patient healthy ok
  doctor healthy ok · scheduling healthy ok · appointment healthy ok · queuing healthy ok
  audit healthy ok · frontend healthy ok
  appointments/list without a token: HTTP 401 (route deployed, auth enforced)  ok
  http://127.0.0.1:3100/appointments: HTTP 200
```

`amsdp-db-1` appears in neither list. Its `Created`, `StartedAt` and `Image` are byte-identical in the
pre-flight, post-rebuild and post-verification snapshots:

```
created=2026-11-15T07:43:45.525801162Z started=2026-12-03T09:01:15.840086713Z
```

New image IDs, all built at 18:55–18:57 host time: `appointment 53d46250e4b3`, `audit ad08ba2ca60b`,
`doctor e4074b555d9c`, `frontend 3bb90d110a6c`, `identity f9dbe979c859`,
`organization e61e2104ca47`, `patient 55978321898c`, `queuing a0f6e333a8fa`,
`scheduling c0bd04f8bb16`.


---

## 5. The no-change proof, and the deployed-code proof

### 5.1 Nothing in the database moved

Three snapshots: **pre** (2026-12-03 12:55:02 UTC), **post-rebuild** (12:59:09 UTC), **after
verification** (13:07:51 UTC).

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
| audit_events | 20,743 | 20,748 | **20,785** (§8) |

Today's appointment distribution and the per-doctor queue population are identical in all three
snapshots (`demo-br-001`: CANCELLED 4 · CHECKED_IN 4 · COMPLETED 5 · IN_CONSULTATION 3 · IN_QUEUE 4 ·
NO_SHOW 4; `demo-dr-002`: called 1 · cancelled 1 · completed 1 · in_consultation 1 · skipped 1 ·
waiting 1). The deployment moved no row and no revision.

### 5.2 The code that is now running, proved by content

| Marker (inside the running container) | before | after |
|---|---|---|
| `appointment` `/app/worklist.py` | absent | **present** |
| `appointment` `/app/common/appointment_view.py` | absent | **present** |
| `appointment` `grep -c bucket_counts /app/dashboard.py` | 0 | **3** |
| `appointment` `grep -c appointment_view /app/dashboard.py` | 0 | **3** |
| `appointment` `grep -c worklist /app/main.py` (router included) | 0 | **3** |
| `frontend` `grep -c worklist /app/next.config.js` (the rewrite) | 0 | **1** |
| `frontend` `grep -rl dayList /app/.next` | 0 files | **5 files** |
| `GET :8115/api/v1/worklist/day` (no token) | 404 | **401** |
| `GET :3100/api/v1/worklist/day` (through the rewrite) | 404 | **401** |

`bucket_of` reads **0** in `/app/dashboard.py` after the rebuild and that is correct — see deviation
**D-1** in §9: `dashboard.py` now imports `bucket_counts`, and `bucket_of` lives in
`common/appointment_view.py`. The readiness assessment's step-9 marker named the wrong symbol; the
corrected marker is the `bucket_counts` row above.


---

## 6. Live API verification — 178 assertions, 0 failures, `OVERALL: PASS`

A session script on the host (`/tmp/amsdp_drwork01_api.py`, driven by `…_api.sh`) signed in through the
published identity service as six real principals and called the published services on
`127.0.0.1:8110` and `127.0.0.1:8115`, plus the browser origin `:3100` for the rewrite. **Every request
was a `GET` except the sign-in `POST`.** Expectations were read from the deployed database at run time —
never hard-coded — so the run cannot pass by coincidence on a different dataset. The demo password was
read from the gitignored `.env` inside the host process and never printed.

Principals: `doctor` (Dr. Kamal Hossain, `demo-dr-002`, Main Branch), `dr_anwar` (Dr. Anwar Hossain,
`demo-dr-004`, Dhanmondi), `dr_sabrina` (Dr. Sabrina Chowdhury, `demo-dr-009`, Main Branch),
`receptionist` (Main Branch), `assistant` (assigned to `demo-dr-002`), `org_admin`. All six carried
exactly the role, organization, branch and doctor the database says. The facility day resolved to
**2026-12-03**.

| Group | What it proves | Result |
|---|---|---|
| **P0** | Six sign-ins; each token's role, organization, branch and doctor; the dashboard publishes the facility day | 30 PASS |
| **D** | **R-1 live**: the day list's `counts` equal the database for the doctor's own scope; `day_total` = 6 = the database; **all nine dashboard tiles equal the day list counts**; the dashboard `queue` block equals the day list's; each of the nine buckets opens **exactly** its tile's count (0,0,1,1,1,1,1,1,0) with every row in that bucket and the whole-day counts and total preserved; unknown bucket **422**; malformed date **422**; every row's `queue_status` equals its queue entry's status; the payload carries name, mobile, time, branch, status, bucket and reason, and **no** clinical or free-text note field | 68 PASS |
| **D2** | The same tile/list equivalence for the receptionist (24 rows), the org admin (30), the assistant (6) and Dr Anwar (0) | 16 PASS |
| **U** | Upcoming: the windows are exactly 7/30/90 and each equals the database (24 / 28 / 28); the total equals the 90-day pending count; `by_branch` names only the doctor's own branch and its counts sum to the total; `by_doctor` holds only the caller; `horizon=7` and `horizon=30` are **422** (never a silent cap); `horizon=180` is accepted and still publishes the three windows; the receptionist's total is **82** — her branch — not the organization's **134**; the org admin's total matches their own scope | 16 PASS |
| **H** | Patient history: 200 for a patient in the doctor's own day; the patient's own name from the database; previous visits all before the facility day, most-recent-first; upcoming on/after it, soonest-first; both counts match the rows; `truncated=false`, and `limit=1` reports `truncated=true`; previous+upcoming equal the doctor's rows for that patient in the database (6); every row's doctor is in scope; no clinical field — **and a patient outside the doctor's scope is the same 404, with a body identical to an unknown patient's** | 19 PASS |
| **S** | A doctor naming a same-branch colleague is **404** with a body identical to an unknown id's; a foreign branch is **404** on the day list and on upcoming; a receptionist naming another branch is **404**; an assistant naming another doctor is **404**; naming *themselves* is 200 with the same rows; the receptionist may filter by any doctor in her branch; the org admin's filter matches the database | 9 PASS |
| **N** | The three new routes answer **401** without a token through the service port, and the two read routes answer **401 through the frontend rewrite** — a JSON `detail`, never Next's 404 page; an unknown worklist route is a real **404**, so the 401s mean something; `dashboard/today` is still 401 | 12 PASS |
| **F** | **No-write proof**: eleven business tables identical before and after the run; the audit delta is exactly the itemised denial rows | 12 PASS |

### 6.1 The live figures behind the counts

| Principal | Booked · Checked-in · Waiting · Completed · Cancelled · No-show | Day rows | Queue (waiting/called/in consultation/skipped/active) |
|---|---|---|---|
| `doctor` (Dr. Kamal) | 0 · 1 · **1** · 1 · 1 · 1 | **6** | 1 / 1 / 1 / 1 / **4** |
| `receptionist` (Main Branch) | 0 · 4 · 5 · 5 · 4 · 4 | **24** | — |
| `org_admin` | 0 · 5 · — · 6 · 5 · 5 | **30** | — |
| `assistant` (for Dr. Kamal) | the same six as the doctor | **6** | — |
| `dr_anwar` (Dhanmondi) | 0 · 0 · 0 · 0 · 0 · 0 | **0** | — |
| `dr_sabrina` (Main Branch) | 0 · 0 · 0 · 0 · 0 · 0 | **0** | — |

The pending figures that separate the scopes: `demo-dr-002` **24 / 28 / 28** over 7/30/90 days;
Main Branch **82**; the whole organization **134** (Main Branch 82, `demo-br-003` 21, `demo-br-004` 16,
`demo-br-002` 15). A branch-scoped reader is answered for the branch, not the tenant.


---

## 7. Live browser verification — 50 assertions, 0 failures, `OVERALL: PASS`

Real Chromium (Playwright) drove the deployed frontend at `http://127.0.0.1:3100`, signing in through
the real login form with the shared demo password (read inside the host process, never echoed) and the
locale forced to English. Expected figures again came from the database, exported by the wrapper.

| Case | What the browser did | Result |
|---|---|---|
| **B1** | Dr Kamal's `/dashboard`: the six tiles read **0 / 1 / 1 / 1 / 1 / 1** — Booked, Checked-in, Waiting, Completed, Cancelled, No-show — each equal to the database; the queue panel still reads `Waiting: 1 · Called: 1 · In Consultation: 1 · Skipped: 1 · Active in queue (total): 4`; the header says `Showing: 2026-12-03` | 9 PASS |
| **B2** | **A tile opens its own list**: *Checked-in* opens `Day patient list · Checked-in` with `2026-12-03 · 1 / 6` and **exactly 1 row**; *Completed* opens `1 / 6` with 1 row; the six tiles still show the whole day while a bucket is open; *Booked* opens `0 / 6` with the empty state, not a broken table | 10 PASS |
| **B3** | The upcoming panel reads `Next days 7: 24 · Next days 30: 28 · Next days 90: 28`, and *Pending by branch* names **Main Branch 28** | 5 PASS |
| **B4** | A day-list row's patient name opens the history panel: titled *Patient appointment history — Shirin Sultana*, carrying the patient's mobile, sex and the facility day; **Upcoming visits 1** and **Previous visits 6**, both matching the database; no diagnosis or prescription text anywhere in the panel; *Close* dismisses it | 8 PASS |
| **B5** | DR-SCOPE-01 intact in the browser: the doctor's `/patients` still reports **60** patients, a patient row opens the **same** history panel, and no same-branch colleague (Dr. Sabrina Chowdhury) appears in the directory; `/queue` still prints the per-status line | 4 PASS |
| **B6** | **Dr Anwar**: every tile reads 0; *Checked-in* opens `0 / 0` with *No bookings*; his upcoming panel reads **7 / 7 / 7** and *Dhanmondi Branch 7* — his own future bookings, not the branch's | 4 PASS |
| **B7** | **Dr Sabrina** (same branch as Dr Kamal): her six tiles are her own zeros and her day list is `0 / 0` — a colleague's day is not reachable | 2 PASS |
| **B8** | **The receptionist** reads the branch: tiles **0 / 4 / 5 / 4 / 4** and her *Checked-in* list is `2026-12-03 · 4 / 24` — four rows inside the branch's 24 | 6 PASS |

Screenshots (full page, on the host, `/tmp/drwork01_shots/`): `01_dashboard_doctor.png`,
`02_daylist_checkedin.png`, `03_daylist_completed.png`, `04_upcoming.png`, `05_history_panel.png`,
`06_patients_history.png`, `07_queue_doctor.png`, `08_dashboard_anwar.png`,
`09_dashboard_sabrina.png`, `10_dashboard_receptionist.png`.

**The browser run changed no data.** It visits pages and reads them; it saves nothing, prints nothing
and flips no setting. The only rows it added are the refusal records the product writes itself (§8).

### 7.1 The readiness plan's ten points, answered

| §13 step | Where it is answered |
|---|---|
| 1. The code is deployed — the §6 markers flip | §5.2 (five markers flip; one marker corrected, §9 D-1) |
| 2. The routes exist and refuse without a token, 401 not 404 | §6 group **N** — 401 on all three routes, through the service **and** the frontend origin |
| 3. The rewrite works through the browser origin | §6 group **N** — `:3100/api/v1/worklist/day` is a JSON 401, not Next's 404 page |
| 4. **Dashboard equivalence (R-1)** | §6 group **D** — all nine tiles equal the day list counts, and both equal `bucket_counts` over the database rows |
| 5. Day list integrity — a tile reading *N* opens *N*; `counts` still describes the day; unknown bucket 422 | §6 group **D** (nine buckets) and §7 **B2** |
| 6. Upcoming — 7/30/90 consistent with the table; `by_branch` and `by_doctor` present | §6 group **U**, §7 **B3** and **B6** |
| 7. History — previous/upcoming split on the facility day, both orders, `truncated` | §6 group **H** (orders asserted directly), §7 **B4** |
| 8. Scope — DR-SCOPE-01 intact, colleague 404, foreign branch 404, out-of-scope patient 404 | §6 groups **S** and **H**, §7 **B5/B7/B8** |
| 9. No-write proof, audit delta itemised | §5.1, §6 group **F**, §8 |
| 10. Logs — no traceback, no migration or seed activity | §8.1 |


---

## 8. The 42 audit rows, itemised

`audit_events` went **20,743 → 20,785** across the whole window. They are append-only (`.clinerules`
§3), they are **not** test scaffolding that may be tidied away, and they are not business changes
either:

| Service | Route recorded | Role | Rows |
|---|---|---|---|
| `appointment` | `GET /api/v1/worklist/day` | `doctor` | 10 |
| `appointment` | `GET /api/v1/worklist/day` | `assistant` | 2 |
| `appointment` | `GET /api/v1/worklist/day` | `receptionist` | 2 |
| `appointment` | `GET /api/v1/worklist/upcoming` | `doctor` | 6 |
| `appointment` | `GET /api/v1/worklist/patients/does-not-exist/appointments` | `doctor` | 1 |
| `appointment` | `GET /api/v1/worklist/patients/{redacted}/appointments` | `doctor` | 1 |
| `organization` | `GET /api/v1/branches/{…}/facility` (5 distinct branches) | `doctor` | 20 |

Every row is `request.denied`, `target_type = http_request`. By role: **doctor 38, assistant 2,
receptionist 2**. Every one is the refusal record of a check this record reports: the colleague's
`doctor_id`, the foreign branch, the out-of-scope patient, the unknown patient id, the anonymous
probes, and the browser's own branch-context fetches (§9 D-4). **Denials are recorded, not swallowed**
— that is the rule, and this is the rule working.

Nothing else was written:

| Check | Result |
|---|---|
| `appointments` rows created/changed | **0** (2,384 → 2,384) |
| `queue_entries` created/changed | **0** (51 → 51) |
| `patients`, `doctors`, `staff_users`, `schedules`, `schedule_sessions`, `branches`, `organizations`, `doctor_branches` | unchanged (eleven counts identical, §5.1) |
| `alembic_version` | unchanged (`c9a2f4b8d1e7`) |
| any migration or seed activity outside the denial audit | **none** |

### 8.1 Logs

Over the last 40 minutes of the window: `appointment` **263 log lines**, `frontend` **11 log lines**,
and **not one match** for `traceback|error|exception|critical|alembic|migrat|seed` (case-insensitive).
Container restart counts after the rebuild: **0** for all nine (`appointment`, `audit`, `doctor`,
`frontend`, `identity`, `organization`, `patient`, `queuing`, `scheduling`) — no crash loop, no silent
recreate.


---

## 9. Deviations, corrections, and what this record does not claim

**D-1 — one readiness marker named the wrong symbol.** The readiness assessment's step 9 asked for
`grep -c bucket_of /app/dashboard.py ≥ 1`. After the rebuild it reads **0**, and that is correct:
`dashboard.py` imports `bucket_counts` (3 references), and `bucket_of` lives in
`common/appointment_view.py`. The marker was imprecise, not the deployment; the corrected marker
(`grep -c bucket_counts /app/dashboard.py` → **3**) is recorded in §5.2. No code was changed to satisfy
a probe.

**D-2 — `/api/v1/worklist/upcoming` does not echo `scoped_branch_id`, and `/day` does.** Recorded as an
observation, **not** a defect: the scope is applied (the receptionist's pending total is **82**, her
branch, not the organization's **134**; the browser shows 28 pending for a doctor whose branch holds
28). The inconsistency is in the payload's self-description only, and a future tidy could publish
`scoped_branch_id` on every work-list route. Nothing was changed to make a check pass.

**D-3 — two verification runs were corrected, and every correction was in my expectations.** The first
API run reported 175 assertions with 2 failures; the first browser run reported 48 with 2 failures. In
each case the product was right and the harness was wrong: (a) I derived the receptionist's upcoming
total without a branch filter, because the payload does not publish that field (D-2) — the API's 82 was
the correct branch figure; (b) I assumed the day's first appointment was the row the *Checked-in*
bucket opens, and it is not; (c) I assumed Dr Anwar had no upcoming bookings, and he has 7. Each
expectation was corrected to the value the database actually holds and the runs were repeated. **The
numbers reported in §6 and §7 are from the clean re-runs (178/178 and 50/50).** The earlier runs are
stated here rather than hidden, and no assertion was weakened or deleted to reach a PASS.

**D-4 — 20 of the 42 audit rows record a frontend behaviour I did not change.** The browser produced
`GET /api/v1/branches/<id>/facility` 404s for five branches, four times each, while rendering a
doctor's pages: the shell fetches branch context for branches the doctor does not hold. Those reads are
refused non-disclosingly and audited — which is correct — and `AppShell` is not in the DR-WORK-01 change
set (§1). I did not diagnose it further and claim no cause beyond what the rows show. DR-SCOPE-02's
verification run produced no `organization` rows, so this run differs from that one; I do not know why
and I do not assert that this behaviour is new.

**D-5 — one readiness probe named a page that does not exist.** `GET :3100/doctor/worklist` still
answers 404, correctly: DR-WORK-01 adds **no new page**. The day list is a panel on `/dashboard` and
history opens from a row on `/dashboard` or `/patients`. The probe that matters for readiness step 3 — a
401 through the rewrite rather than Next's 404 page — passes (§6 group **N**).

### 9.1 What this record does **not** claim

- **Nothing is ACCEPTED.** Acceptance is the Product Owner's act; this record reports evidence.
- **Three report suites remain unexecuted** (`test_operational_reports.py`, `test_report_export.py`,
  `test_report_export_api.py`) behind the A-3 fail-safe harness. The deployment does not change that,
  and this record does not present them as passing (readiness §11 R-5).
- **The multi-branch token limitation is unchanged** (readiness §11 R-4). A doctor who works at two
  branches still reads one branch per token; DR-WORK-03's Q-1…Q-5 remain unanswered and no code was
  written for them.
- **Backend test suites were not re-run by this deployment.** The code proved itself through 178 live
  API assertions and 50 browser assertions against the deployed stack; the suite state is what the
  DR-WORK-01 implementation report recorded.
- **The live dataset drifted** between the readiness read and this run, as it does whenever the demo
  stack is in use. No figure here is hard-coded: each was read from the database immediately before the
  assertion.
- **The backup was not restored.** It was taken, integrity-checked and hashed (D-R-3). A restore into a
  test database is a separate act needing its own approval (`.clinerules` §13.5).
- **No long-soak observation.** This is a point-in-time verification of a rebuilt stack, not a
  stability test.
- **Carried obligations are unchanged:** P10, DV-6, D-8, O-MP33-6 and DR-SCOPE-02 §9.1, plus O-R-1,
  O-R-2 and O-R-3.

---

## 10. Evidence status (`.clinerules` §7)

| Statement | Status | Evidence |
|---|---|---|
| DR-WORK-01 code is **IMPLEMENTED** | yes | 20 paths in `f97c1d3..f8211e0`; DR-WORK-01 implementation report |
| DR-WORK-01 is **TESTED** | yes, as recorded before this run | 90 backend tests and the frontend contract suite — per the implementation report. **No suite was re-run in this session, and none is claimed** |
| DR-WORK-01 is **VERIFIED** | **yes, on this host** | §5.2 running-image content proof; §6 178/178 live API; §7 50/50 browser; §5.1 and §8 no-write proof |
| DR-WORK-01 is **DEPLOYED** | **yes** | §4 — nine images rebuilt and recreated, `db` untouched, 10/10 healthy, rollback armed and unused |
| DR-WORK-01 is **ACCEPTED** | **no** | the Product Owner has not signed it; this record does not do so |


---

## 11. Governance and skill compliance (`.clinerules` §6)

**Applicable governance documents, per the §4 routing table.** Read and applied this session:
`.clinerules` (all sections, especially §3 non-negotiables, §7 evidence, §9 execution boundaries, §11
documentation placement, §12 reading, §13 environment, §14 publication);
`docs/governance/AMSDP_Docs_Index_V1.0.md` (read first, as §2 step 3 requires);
`docs/product/AMSDP_Business_Rules_V1.0.md` §7–§8 (doctor/assistant scope, facility day) via the code's
own citations; `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` (the plan
this run executed); `docs/deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`
(the precedent for procedure and record shape); `docs/implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md`
(what was built); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (where this package is
tracked); `_tools/amsdp_rebuild.sh` and `_tools/pg_backup.sh` (used unmodified); the DR-SCOPE-02 session
harness on the host (`/tmp/amsdp_drscope02_{api,ui}.py`) as the pattern for this session's harnesses.

**Skills.** The §5 Skills Registry records **no installed skill packages** in this workspace, verified
again this session: no `.clinerules/skills/`, no `.claude/skills/`, no repository `skills/`. **No skill
was used, and none is claimed.** The work was executed with the governance documents above plus the
project's own tooling.

**Evidence that the non-negotiables were followed:**

| Rule | How this run obeyed it |
|---|---|
| No secret exposed (§3) | The demo password reached only a child process's environment from the host's gitignored `.env`; no credential, token, JWT or DSN appears in this record, in a command line, or in a log |
| Server-side authorization; identity from the token (§3) | Every assertion exercised scopes derived from the token; no request body or query string could widen one (§6 group **S**) |
| Cross-tenant / cross-branch fails closed with **404**, never 403 (§3) | Colleague `doctor_id`, foreign branch and out-of-scope patient all answered 404 with bodies identical to unknown ids (§6 **S**, **H**) |
| The tenant key stays `organization_id` (§3) | No schema change; no second tenant column exists |
| Audit is append-only; denials recorded (§3) | 42 denial rows were produced **and left in place**; none was deleted or rewritten; §8 itemises them |
| Forward-only, idempotent migrations only (§3) | No migration was written or run; `alembic_version` is unchanged |
| Never claim an unverified capability (§3, §7) | §10 separates IMPLEMENTED / TESTED / VERIFIED / DEPLOYED / ACCEPTED; §9.1 lists what is not claimed |
| No destructive Git (§9, §14.2) | No `reset --hard`, `clean`, `stash`, `checkout .`, no force-push, no history rewrite; the code arrived by `merge --ff-only` from a verified bundle |
| Database safety (§13.5) | No create, migrate, seed, reset or drop; the `db` container was never built, recreated, restarted or tagged; destructive suites were not executed |
| Documentation placement (§11) | This record is written to `docs/deployment/`, the existing subfolder for deployment evidence; no new folder |
| Publication (§14) | This record and its index/register rows were committed and pushed in one focused work package, with the commit SHA recorded in the register |

**Tests and verification performed, with real results:** §6 (178/178) and §7 (50/50), plus the
pre-flight and post-flight snapshots in §3 and §5. Failures observed during the session are stated in
**D-3**, with the correction that resolved each.

**Deviations and unresolved items:** **D-1** … **D-5** (§9), plus the open items in §9.1. The only
unresolved product observations are D-2 (a payload field missing on one route) and D-4 (a frontend
branch-context fetch that produces audited 404s); neither was changed by this package.

---

## 12. Where this is recorded

| Artefact | Location |
|---|---|
| This record | `docs/deployment/AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md` |
| Readiness assessment it executes | `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` |
| Implementation report | `docs/implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md` |
| Documentation index | `docs/governance/AMSDP_Docs_Index_V1.0.md` (row added, revision appended) |
| Work-package register | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§76) |
| Decision brief outstanding | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` — **RECORDED ONLY**, Q-1…Q-5 unanswered |
| Raw evidence on the host (not committed) | `/tmp/drwork01_{pre,post,after}.txt`, `drwork01_merge.txt`, `drwork01_rebuild.log`, `drwork01_backup_and_tag.txt`, `drwork01_api{,2}.txt`, `drwork01_ui{,2}.txt`, `drwork01_logs.txt`, `/tmp/drwork01_shots/` (10 screenshots) |
| Backup | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-185526.sql.gz` — `sha256 8fdf65d3…9d89` |

**Final state of the host:** `HEAD = f8211e08c68ef3043b99697d3cff9459cb4d65d5`, tracked changes **0**,
untracked **5** (the owner artefacts, hashes unchanged), ten containers **10/10 healthy**, restart
counts **0**, `alembic_version = c9a2f4b8d1e7`, business counts identical to the pre-flight snapshot,
and nine `pre-drwork01` rollback tags armed.







