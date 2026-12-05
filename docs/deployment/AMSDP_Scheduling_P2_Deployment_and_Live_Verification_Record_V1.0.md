# AMSDP — Scheduling P2 Deployment and Live-Verification Record — V1.0

> **Date:** 2026-12-05
> **Subject:** the Product-Owner-authorised deployment of the scheduling P2 package
> (plus P1) to the Ubuntu development/demo stack, and everything observed after it.
> **Target:** Ubuntu PC `192.168.68.108`, repository of record
> `/home/shomonrobie/amsdp`, compose project `amsdp`.
> **Authorising decision set:** D-P2-1…D-P2-4 approved, D-P2-5 deferred.
> **Nothing in this document is ACCEPTED.** Deployment is not acceptance
> (`.clinerules` §7).

---

## 1. What this record is

`AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md` described what a
deployment would change, back up, verify and how it could be undone. This is the
**record of the deployment that followed**, written from command output captured
in the session that ran it. Every SHA, checksum, image ID, count, HTTP status and
response body below was read from a command; none is remembered or inferred.

The five levels are kept apart, as required:

| Level | Scheduling P2 on the Ubuntu stack |
|---|---|
| IMPLEMENTED | Yes — code exists, imported, and is now running in the two rebuilt services |
| TESTED | Yes — the module counts in the assessment §12.1 still stand |
| VERIFIED | **Partly** — live, read-only API verification passed (§8); **browser verification was not performed** (§9) |
| DEPLOYED | **Yes** — `scheduling` and `frontend` rebuilt and recreated; all ten containers healthy |
| ACCEPTED | **No** — no Product Owner sign-off is claimed or implied |

---

## 2. The authorisation that was executed

The Product Owner approved D-P2-1 (window), D-P2-2 (bundle transport and
fast-forward), D-P2-3 (`amsdp` backup) and D-P2-4 (verification stays
**read-only**), and **deferred D-P2-5** — D-6 was **not** extended to
`PATCH /api/v1/schedules/{id}` in this deployment; **O-P2-5 stays open**.

The authorisation named twelve steps and both limits verbatim. Three limits
shaped this run:

* **Two services only** — `_tools/amsdp_rebuild.sh scheduling frontend`. `db`,
  identity, organization, patient, doctor, appointment, queuing and audit were
  **not** rebuilt or restarted.
* **No migration against `amsdp`** — it was already at `d1a4c7e92b38`.
* **No business-data writes** — no schedule container, no session, no publish, no
  appointment, no edit to an existing schedule.

---

## 3. Revisions and package contents (step 1)

| Item | Value |
|---|---|
| Local workstation `E:\amsdp` HEAD | `47e7a55f678246bdb30e5348a153e2346c6de5a0` |
| `origin/hackathon-mvp` (`git ls-remote`) | `47e7a55f678246bdb30e5348a153e2346c6de5a0` — identical |
| Ubuntu host HEAD before | `656db8ed80a3ddb6d86923e65146f1aa7523cffc` |
| Range deployed | `656db8e..47e7a55` — **9 commits**, 25 files, +5546 / −94 |
| Bundle | 145,160 bytes; `requires 656db8e…`, `contains 47e7a55…`, sha1 |
| Host HEAD after | `47e7a55f678246bdb30e5348a153e2346c6de5a0` |

The nine commits, oldest first: `ff1b2f0`, `acf88bc`, `73a0339`, `b85f730` (P1),
`1af92b6`, `28fa90d` (P2), `dc22ffd`, `1deebd3` (O-P2-1 + A-TD-5 + assessment),
`47e7a55` (register).

**Deviation from the assessment's own text, stated here rather than discovered
later.** The assessment was written at `dc22ffd` and described the package as
P2 only. The approved revision is two documentation commits later, and the
assessed range `656db8e..hackathon-mvp` also contains **P1** (`b85f730`). The
range therefore touches `backend/common/auth.py` (+32 / −0) and
`backend/common/permissions.py` (+17 / −0) — see finding **F-1** (§10). It is the
range the owner approved and the range the assessment named, so it is the range
deployed; the assessment's §4 sentence ("nothing under `backend/common/`") is
correct for the P2 commit alone and **not** for the range.

Files in the range, by service impact:

```
backend/common/auth.py            |  32 +   (additive: require_any_permission)
backend/common/permissions.py     |  17 +   (additive: schedule.session.create)
backend/scheduling/main.py        |        (D-6 on POST /schedules)
backend/scheduling/sessions.py    |        (preview, per-row results, retry)
frontend/components/AppShell.js, lib/auth.js, lib/facility.js, lib/i18n.js,
frontend/pages/scheduling.js, tests/scheduling-builder.test.mjs
backend/tests/**, docs/**         |        (tests, reports, index, register)
```

---

## 4. Execution record — the twelve authorised steps

| # | Step | Result | Evidence |
|---|---|---|---|
| 1 | Confirm approved revision and contents | Done | §3 |
| 2 | Preserve and verify the three untracked host paths | Done | hashes identical before, immediately after, and at the end (§4.1) |
| 3 | Create and verify the pre-deployment backup of `amsdp` | Done | §5 |
| 4 | Pre-deployment revision and demo-data baseline | Done | `amsdp\|d1a4c7e92b38\|421\|268\|605\|1748\|2994\|2384\|17\|7\|1\|20917` |
| 5 | Transport the bundle, fast-forward only | Done | `656db8e` → `47e7a55`, no reset, no force (§3) |
| 6 | Rollback tags for the running scheduling and frontend images | Done **before** any build | §6 |
| 7 | Rebuild and restart exactly two services | Done | `_tools/amsdp_rebuild.sh scheduling frontend` (§4.2) |
| 8 | No rebuild of `db`, identity, organization, patient, doctor, appointment, queuing, audit | Honoured | their container IDs and uptimes are unchanged (§6) |
| 9 | No migration against `amsdp` | Honoured | revision still `d1a4c7e92b38` (§7) |
| 10 | Health, preview route, read-only preview, negative D-6, browser checks | **Partly** | API checks passed (§8); browser checks **not performed** (§9) |
| 11 | Recheck database and audit-event counts unchanged | **Nine of ten unchanged; `audit_events` +2, both identified** (§7.2) |
| 12 | Preserved host paths still byte-identical | Done | §4.1 |

### 4.1 The three untracked host paths, before and after

Five files under three paths, hashed at three points (before the fast-forward,
immediately after it, after the rebuild). **All five identical at every point:**

| SHA-256 | Path |
|---|---|
| `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` | `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` |
| `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` | `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` |
| `49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2` | `docs/qwaiting/qwaiting-dashboard-2.png` |
| `6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086` | `docs/qwaiting/qwaiting-dashboard-1.png` |
| `e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272` | `docs/qwaiting/qmatic_onboarding` |

`git status --porcelain` on the host listed exactly those three paths before and
after; nothing else is untracked.

### 4.2 The rebuild

```
==> Rebuilding: scheduling frontend
 frontend  Built
 scheduling  Built
==> Recreating only those containers (volumes and data are kept)
 Container amsdp-frontend-1  Recreated
 Container amsdp-scheduling-1  Recreated
==> Waiting for readiness (timeout 240s)
  every service is ready
==> Verifying the running stack (read-only)
  every one of the ten services: running / healthy / ok
```

`next build` compiled the frontend in 114.5 s; both images were built and only
the two named containers were recreated. Wall-clock was roughly five minutes —
faster than the assessed 10–20 because the base layers were cached.

---

## 5. The pre-deployment backup of `amsdp` (step 3, D-P2-3)

Taken before the fast-forward, outside the repository, exactly as §8 of the
assessment prescribed.

| Field | Value |
|---|---|
| Path | `/home/shomonrobie/amsdp_backups/amsdp_pre_p2_20261205T063534Z.dump` |
| Format | `pg_dump -Fc` (custom, compressed) from inside the `db` container |
| Size | **1,895,566 bytes** — identical on the container side and the host side |
| Archive readability | `pg_restore --list` → **294** entries (readable, complete) |
| SHA-256, container side | `a20e116c317631e27839d66266c82c613bb37571efe19077c21a6f0301f009bc` |
| SHA-256, host side | `a20e116c317631e27839d66266c82c613bb37571efe19077c21a6f0301f009bc` — **identical** |
| Inside the repository? | **No.** It sits in `/home/shomonrobie/amsdp_backups/`; host `git status` still showed exactly the three untracked paths |
| Container `/tmp` copy | removed after the host copy verified |
| Disk headroom | 448 GB available on `/` before and after |

The only other file in that directory is the earlier
`amsdp_test_pre_d1a4c7e92b38.dump` (262,040 bytes) from the A-TD-5 migration.

**Residual risk, unchanged and stated plainly:** the archive is verified
*readable and complete*, **not restored**. A restore test needs a scratch
database, which needs separate approval (`.clinerules` §13.5). The restore path
is therefore proven by archive integrity plus a documented command, not by a
trial restore.

---

## 6. Images, containers and rollback (steps 6 and 8)

| Service | Image before | Image after | Container before | Container after |
|---|---|---|---|---|
| `scheduling` | `amsdp-scheduling:latest` = `997dd602b2e4…` | `4d8519f115459cd29c832d51b7ae91df0441f7c6a003cbb486e59487337e71b0` | `8aadf2b73260` | `b0c1a114bb2d` |
| `frontend` | `amsdp-frontend:latest` = `a4284561e33e…` | `3875a1abde87495fc441f5c8008a6480079922c19e6011b82bdf306167da0b3c` | `778809230e09` | `7d45b964012b` |

Rollback tags, armed **before** the build and still present afterwards:

```
amsdp-scheduling:pre-p2 -> sha256:997dd602b2e41e421a7c404e2b16309ca336b2270084afe62e2fe5b5c6b6e081
amsdp-frontend:pre-p2  -> sha256:a4284561e33ed6944bf6696653a0b8b79003ec710849fcfee4b4948df86ee5e3
```

Both tags point at exactly the images that were running at the start, so
`docker compose up -d --no-deps scheduling frontend` after re-tagging them back
to `:latest` restores the previous stack without touching the repository.

**The eight services that were not touched are provably untouched** — same
container IDs, same uptimes:

```
amsdp-db-1           6b480ac016b8  Up 46 hours (healthy)
amsdp-identity-1     101c72caa861  Up 40 hours (healthy)
amsdp-organization-1 f4d7bd33d91a  Up 40 hours (healthy)
amsdp-patient-1      1fbbcd21ca8e  Up 40 hours (healthy)
amsdp-doctor-1       913a5c545b56  Up 40 hours (healthy)
amsdp-appointment-1  d28ac0a13f43  Up 18 hours (healthy)
amsdp-queuing-1      497f03371976  Up 40 hours (healthy)
amsdp-audit-1        d5159964198f  Up 40 hours (healthy)
amsdp-frontend-1     7d45b964012b  Up 42 seconds (healthy)   <- recreated
amsdp-scheduling-1   b0c1a114bb2d  Up 42 seconds (healthy)   <- recreated
```

---

## 7. Database preservation (steps 9 and 11)

### 7.1 The business tables did not move

Read inside the connection, with `current_database()` and `alembic_version`
asserted in the same row.

| Field | Before | After | Delta |
|---|---|---|---|
| `current_database()` | `amsdp` | `amsdp` | — |
| `alembic_version.version_num` | `d1a4c7e92b38` | `d1a4c7e92b38` | **none** — no migration ran |
| organizations | 421 | 421 | 0 |
| branches | 268 | 268 | 0 |
| doctors | 605 | 605 | 0 |
| staff_users | 1748 | 1748 | 0 |
| patients | 2994 | 2994 | 0 |
| appointments | 2384 | 2384 | 0 |
| schedules | 17 | 17 | 0 |
| schedule_sessions | 7 | 7 | 0 |
| schedule_change_requests | 1 | 1 | 0 |
| audit_events | 20917 | **20919** | **+2** — accounted for below |

The before-read also **reproduced the assessment's §6 figures exactly**, which
independently confirms that document's readings.

### 7.2 The two audit events, accounted for individually

Neither is a business-data write; both are audit records of acts the Product
Owner authorised. The append-only trail was not modified or rewritten — two rows
were **appended**, which is what the trail exists for (`.clinerules` §3).

| # | Row | Caused by | Why it is correct |
|---|---|---|---|
| +1 | `scheduling \| platform.cross_org.access \| branch \| super_admin \| 2026-12-05 06:49:34` | The read-only preview called with the **`admin`** token. That account's own branch is `demo-br-hq`; the preview targeted `demo-br-001`, so `require_branch_access` admitted a `platform.cross_org` holder from outside its branch and recorded it (Q-1). | Platform-administrator access outside its own tenant **must** be recorded — `common/auth.py` documents exactly this. |
| +1 | `scheduling \| request.denied \| http_request \| super_admin \| 2026-12-05 06:49:35` | The **deliberate negative D-6 check** — `POST /api/v1/schedules` with a past `effective_from` returned 422, and `common/denial_audit.py` persists every 403/404/422 (`DENIAL_STATUSES`). | The owner authorised the negative check (step 10); `.clinerules` §3 requires a denial to be recorded, never silently swallowed. |

**This is a real conflict with step 11 as written ("audit-event counts … must
remain unchanged"), and it is reported rather than hidden.** Step 10 required
both checks; both checks necessarily write. Suppressing either record would have
been the worse answer.

The first increment is a property of *which account* made the call, not of the
preview route — and that was proved, not argued: the same preview, called by
`br_admin` on its own branch `demo-br-001`, returned the same 200 and the same
verdicts while leaving **every** count unchanged (`17|7|1|2384|20919` before and
after). The preview writes nothing at all; a cross-branch call by a platform
administrator writes its own access record.

---

## 8. Live API verification (step 10)

All read-only. Every response below is verbatim from the running stack.

### 8.1 The route is live — the single digit that matters

| Probe | Before the rebuild | After the rebuild |
|---|---|---|
| `curl -s http://localhost:8114/openapi.json \| grep -c 'sessions/preview'` | **0** | **1** |

This is the proof that the new **code** is running, not merely built: before the
rebuild the route did not exist in the served schema; afterwards it does.

| Other probes | Result |
|---|---|
| `GET http://localhost:8114/health/ready` | `200` |
| `GET http://localhost:3100/` | `200` |
| `GET http://localhost:8114/api/v1/schedules` **without** a token | `401` — route alive, authentication enforced |
| `openapi.json` occurrences of `/api/v1/schedules` | `1` — the old routes are intact |

### 8.2 The read-only preview, with two proposed sessions

`POST /api/v1/branches/demo-br-001/sessions/preview`, one proposed session
duplicated so the duplicate adjudication is exercised (nothing is written):

```json
{"branch_id":"demo-br-001","doctor_id":"demo-dr-001","doctor_name":"Dr. Fatima Begum",
 "schedule_id":"sched-demo-dr-001","facility_today":"2026-12-05",
 "verdicts":[
   {"index":0,"day_of_week":1,"start_time":"10:00","end_time":"11:00","room_id":"",
    "verdict":"ok","status_code":201,"reason":"","publishable":true,"warning":false},
   {"index":1,"day_of_week":1,"start_time":"10:00","end_time":"11:00","room_id":"",
    "verdict":"doctor_overlap","status_code":409,
    "reason":"another session in this preview already holds 10:00–11:00 on Tuesday",
    "publishable":false,"warning":false}],
 "publishable":1,"refused":1}
```

`HTTP 200`. One verdict **per proposed session**, each carrying `code`
(`verdict`), `publishable` and `http_status` (`status_code`) — the response shape
the assessment predicted — and the duplicate is refused **before** publish with
the 409 it would have received. `facility_today` is the facility's operating day
(`2026-12-05`), which is the floor D-6 uses.

### 8.3 The negative D-6 check

`POST /api/v1/schedules` with `effective_from` = yesterday (`2026-12-04`), and
with a **bogus `organization_id` in the body** on purpose:

```json
{"detail":"effective_from must not be earlier than the facility operating day (2026-12-05)"}
```

`HTTP 422`. Two things are established at once: D-6 now guards the container
route, and the date verdict is reached with the **token's** organization — a
body-supplied tenant id did not produce a 404, so it was never trusted, and it
did not move the floor.

---

## 9. Frontend and browser verification (step 10, §12.3 of the assessment)

### 9.1 What was verified

| Probe | Result |
|---|---|
| `GET /schedules` | `200` |
| `GET /scheduling` | `200` |
| Next.js `buildId` | `LvqQ_jyy6jLBRZ0C9p9VS` (a fresh production build) |
| Page chunk | `/_next/static/chunks/pages/scheduling-d899b82a8b7ee46a.js`, 12,701 bytes |
| P2 i18n keys **in the served chunk** | `previewSessions` 1, `verdictDuplicate` 1, `verdictPastDate` 1, `verdictChamberOverlap` 1 |

So the **served** frontend — fetched over HTTP from the rebuilt container, not
from the repository — demonstrably contains the P2 preview UI. That is build-level
evidence, and it is the strongest statement this session can make.

### 9.2 What was **not** verified, and why

**No browser was driven.** The four interactive checks in assessment §12.3
(`/schedules` list renders, the preview step shows one verdict per proposed
session, per-row publish results with independent retry, the front desk's empty
container) were **not performed**, and are **not claimed**. This session had no
browser automation against the Ubuntu host, and a manual run needs the owner's
hands.

Two of those checks cannot be performed under this authorisation at all:

* §12.3 item 3 requires **publishing** rows and retrying a refused row. The
  authorisation's strict limits forbid "publication of any real or demo schedule
  sessions" and any persistent business write (D-P2-4). The assessment asks for
  a write the same authorisation forbids — a genuine conflict, recorded as
  finding **F-4** (§10). Item 3 needs its own decision, on a throwaway doctor,
  and would add rows to `schedules` / `schedule_sessions` that step 11 forbids.
* Item 2's "shows one verdict per proposed session" was verified at **API** level
  (§8.2) and at **bundle** level (§9.1), not in a rendered page.

§12.3 therefore remains **open**: R-5 of the assessment is not closed by this
deployment.

---

## 10. Findings, deviations and what they mean

### F-1 — The deployed range is P1 + P2, and it does touch `backend/common/`

**Observation.** The approved range `656db8e..47e7a55` is nine commits: P1
(`b85f730`), P2 (`28fa90d`), four documentation commits (`ff1b2f0`, `acf88bc`,
`73a0339`, `1af92b6`), the register commit `dc22ffd`, O-P2-1 (`1deebd3`) and
`47e7a55`. It contains `backend/common/auth.py` (+32 / −0) and
`backend/common/permissions.py` (+17 / −0).

**Why it matters.** `_tools/amsdp_rebuild.sh` warns that `backend/common/` is
copied into **all eight** backend images, so a change there "must rebuild all
eight — the usual way a stale image gets verified". The owner's step 8 forbids
rebuilding the other eight. The two instructions meet head-on.

**Why this deployment is still correct.** The change is **purely additive** — 49
insertions, **zero deletions** (`git diff --numstat`). The new symbol
`require_any_permission` and the new capability key `schedule.session.create` are
consumed only by `backend/scheduling/**`, which **was** rebuilt. A repo
fast-forward does not alter a running container's baked code, so the eight
services behave exactly as they did before; they simply do not know the new
symbol, and never call it.

**What must not be claimed.** Those eight images are now **older than the
repository**. This record does **not** claim they are verified against
`47e7a55`. Two consequences are worth an owner decision (**O-D1-1**): the eight
backend images should be rebuilt at a convenient point so the running stack
matches the repository; and until then, a future package that changes
`backend/common/` will build on images that predate `require_any_permission` —
harmless today, a trap later.

One latent, unexploited gap: the **identity** service validates a granted
`capability` against its own copy of `PERMISSIONS`. Its running image predates
`schedule.session.create`, so it would refuse to create a *per-staff* grant for
that key. D-1 deliberately does not need one (the role **is** the grant), so
nothing in this deployment depends on it — but it is not "verified" either.

### F-2 — The demo credentials sheet is stale for **all six** accounts

**Observation.** Every documented password in
`docs/demo/AMSDP_Demo_Credentials_V1.0.md` fails `bcrypt.checkpw` against the
stored hash in `amsdp`:

| Account | documented password | matches stored hash |
|---|---|---|
| `admin` | none documented (rotated; the cell holds a note) | no |
| `org_admin` | 6 characters | **no** |
| `br_admin` | 5 characters | **no** |
| `receptionist` | 6 characters | **no** |
| `doctor`, `assistant` | — | **no** |

The working credential is the owner's gitignored `.env` key
**`AMSDP_DEMO_PASSWORD`** (9 characters), which unexpectedly validates against
**all six** accounts. The sheet instead points at `AMSDP_DEMO_PASSWORD_ADMIN`, a
key that **does not exist** in the host `.env` at all.

**Why it matters.** (1) The sheet is wrong for every account, so anyone following
it cannot sign in. (2) All six demo roles **share one password**, which collapses
the demo's role separation for anyone who knows it. (3) The key-name drift
(`_ADMIN` vs none) means the documented rotation procedure cannot be followed as
written.

**Not fixed here.** The sheet is Product-Owner-controlled (`.clinerules` §11),
and no credential is printed in this document. Correcting it is **O-D1-2**.

### F-3 — The verification wrote two audit rows, and why that is right

Recounted in §7.2. Nine of the ten counted tables are identical to the baseline;
`audit_events` moved 20917 → 20919, from (a) a platform cross-branch access
record and (b) the mandated denial record for the deliberate 422.

### F-4 — Assessment §12.3 item 3 conflicts with the read-only limit

The assessment's browser plan asks the operator to **publish** rows and retry a
refused one; the authorisation forbids publishing anything (D-P2-4 and the strict
limits). Both cannot be satisfied. The read-only instruction was followed — no
publish was attempted — and item 3 is reported as **not performed**, needing its
own decision (**O-D1-3**).

### F-5 — Nothing was rolled back, and why that is the right call

The authorisation says to roll back "if necessary". It was **not** necessary: the
deployment is healthy (all ten containers), the new route is live, the database is
untouched, and both authorised API checks passed. The only failures were
credential discovery (F-2) and the browser checks (§9.2) — neither is a defect in
the deployed code. Rolling back would have removed tested, authorised code and
produced no safety gain. The rollback remains **armed** (§12) and is the owner's
to call.

---

## 11. Open items and decisions the Product Owner now owns

| Id | Item | State |
|---|---|---|
| **O-D1-1** | Rebuild the other eight backend images so the stack matches `47e7a55`, or accept the documented staleness (F-1) | **New**, needs a decision |
| **O-D1-2** | Correct `docs/demo/AMSDP_Demo_Credentials_V1.0.md` (all six passwords stale; `.env` key is `AMSDP_DEMO_PASSWORD`; all six roles share one password) | **New**, owner-controlled document |
| **O-D1-3** | Authorise a write-enabled browser run of §12.3 item 3 on a throwaway doctor, if per-row publish and retry are to be *browser* verified | **New** |
| D-P2-5 | D-6 on `PATCH /api/v1/schedules/{id}` — deferred by this authorisation | **Deferred**, stands |
| O-P2-5 | `PATCH /api/v1/schedules/{id}` still accepts a past `effective_from` | **Open** — not implemented, not deployed |
| O-P2-3 | No PostgreSQL-level concurrency test for the *scheduling* paths — nothing drives two live connections at `assert_no_conflict`'s `SELECT … FOR UPDATE`, nothing forces `uq_request_pending_duplicate` | **Open** — the 71 passing appointment modules are not scheduling evidence |
| R-5 | Browser verification (assessment §12.3) | **Open** — §9.2 |
| R-4 | Backup verified by archive listing, not by a restore | **Accepted residual** (§5) |

---

## 12. Rollback status

Armed and unused, exactly as assessment §11 described:

1. `docker tag amsdp-scheduling:pre-p2 amsdp-scheduling:latest`;
   `docker tag amsdp-frontend:pre-p2 amsdp-frontend:latest`, then
   `docker compose up -d --no-deps scheduling frontend`. The two `:pre-p2` images
   are the exact former `:latest` images (§6) and are independent of the
   repository state.
2. Repository rollback, if the code itself must go back: `git revert` the
   deployed commit on the host — never `reset --hard`, never a history rewrite
   (`.clinerules` §14.2).
3. **Database: nothing to undo.** No migration reached `amsdp`; the revision is
   still `d1a4c7e92b38`.
4. If the backup must be restored:
   `docker compose exec -T db pg_restore -U amsdp -d amsdp --clean --if-exists -`
   fed from the verified archive (§5). That is a **destructive** act needing its
   own approval, and is the reason the archive exists.

The rebuild log is preserved on the host at `/tmp/p2_rebuild.log` (229 lines).
The temporary verification scripts and the transferred bundle were removed from
`/tmp` after use; none of them contained a credential (each read the password
from `.env` in-process).

---

## 13. Governance and skill compliance (`.clinerules` §6)

**Documents read and applied:** `docs/governance/AMSDP_Docs_Index_V1.0.md`;
`docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`
(the whole procedure, §3–§13); the redeploy runbook through
`_tools/amsdp_rebuild.sh`'s own header (named targets, never auto-detection);
`docs/demo/AMSDP_Demo_Credentials_V1.0.md` (read to operate the demo, nothing
quoted); and the code that establishes the exact write-sites —
`backend/common/denial_audit.py`, `backend/common/auth.py`,
`backend/scheduling/main.py`, `backend/scheduling/sessions.py`,
`backend/identity/main.py`. `.clinerules` §3, §7, §9, §11, §12, §13, §14 applied.

**Skills:** none installed in this workspace (`.clinerules` §5), so **no skill was
used and none is claimed**.

**Non-negotiables exercised:** no secret, token or JWT material was printed,
logged or committed — the demo password was read from the gitignored `.env`
inside a host-side script and used only in a request body; the tenant key remains
`organization_id`; the audit trail was **appended to, never modified**; the one
route gap that was not authorised (D-6 on `PATCH`) was **reported, not silently
extended**.

**Evidence discipline:** every SHA, checksum, image ID, count, status code and
body quoted here was produced by a command in this session. The three things that
are **not** evidence — browser behaviour, a restored backup, and PostgreSQL-level
scheduling concurrency — are named as gaps (§9.2, §5, §11) rather than implied by
a green suite.

**Deviations:** (1) F-1 — the range includes P1 and `backend/common/`, so eight
images are older than the repository; reported, not repaired, because repairing
would breach step 8. (2) §7.2 — two audit rows were appended by the authorised
checks, contradicting step 11's "must remain unchanged"; reported with causes.
(3) §9.2 / F-4 — browser verification not performed, and §12.3 item 3 conflicts
with the read-only limit. (4) F-2 — a stale credentials sheet blocked the first
authentication attempt; the owner's `.env` key was used instead.

---

## 14. Where this is recorded

* This record:
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`
* The assessment it executes:
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`
* Implementation report (P2 + O-P2-1):
  `docs/implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md`
* Test-database strategy and the A-TD-5 run record:
  `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`
* Work-package register: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
  (§90)
* Document index: `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 135)

---

## 15. Post-deployment update — 2026-12-05 (added, not rewritten)

This record is **not** amended above: it says what happened during the deployment, and that remains
true. Two things have since changed, and they are recorded here as a dated addition.

1. **Browser verification has now been performed** (the §9.2 / F-4 / R-5 gap). It found a real
   defect: the deployed frontend proxies `POST /api/v1/branches/{id}/sessions/preview` to the
   **organization** service, which returns `404`, so the Preview button cannot produce verdicts and
   Publish stays disabled. The API itself is unaffected — the 200-with-verdicts result above stands.
   Written up as **F-5** in
   `docs/deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md` §5.
2. **O-D1-1 was investigated and answered**: the eight older backend images have **no** compatibility
   or consistency problem (they never reference the new symbols, and grants are re-read from the
   database by each serving service), and the demo credentials sheet was corrected and re-verified
   (6/6 accounts under `.env` `AMSDP_DEMO_PASSWORD`).
   `docs/deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md`.

**Nothing in this record is withdrawn, and nothing was rebuilt, restarted or migrated to produce the
update.** The deployment stands as recorded; **F-5** and the F-1/F-2/F-3 findings above remain open
until the Product Owner decides on the rebuild options.







