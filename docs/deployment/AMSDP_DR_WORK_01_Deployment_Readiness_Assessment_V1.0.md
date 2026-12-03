# AMSDP — DR-WORK-01: Deployment Readiness Assessment V1.0

**Version:** 1.0
**Date:** 2026-12-03
**Subject:** DR-WORK-01 (doctor day view, upcoming totals, patient appointment history), published
at `85c4667`
**Status:** **READINESS ASSESSED. NOTHING DEPLOYED, RESTARTED, REBUILT, MIGRATED OR SEEDED.**
Awaiting explicit Product Owner authorisation.
**Preceded by:** DR-SCOPE-02 deployment and live verification
(`docs/deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`).

---

## 1. What this document is, and what it is not

This is the **non-destructive readiness phase** the deployment cycle uses before any write: the same
shape DR-SCOPE-01 and DR-SCOPE-02 recorded, performed against the tree at `85c4667` and the host as it
stands.

Every command in this assessment was a read: `git rev-parse`, `git status`, `git ls-remote`,
`git merge-base --is-ancestor`, `git diff --name-only`, `docker compose ps`, `docker image ls`,
`docker compose exec … ls / grep`, `psql SELECT`, `curl`, and file reads. **Nothing was built,
pulled, merged, restarted, migrated, seeded or written to the database.** The one connection to the
live database was a `SELECT` of `alembic_version`, five table counts and two status distributions.

It is not a deployment record. It does not claim the package is VERIFIED or ACCEPTED (§14).

---

## 2. The three checkouts, and whether they agree

| Where | Revision | Tree | Meaning |
|---|---|---|---|
| **Workstation** (`E:\amsdp`) | **`85c4667ceac3bc86b14be300bf74181b2f9518c0`** | clean | the published tip; contains DR-WORK-01 |
| **Origin** (`git ls-remote origin hackathon-mvp`) | **`85c4667ceac3bc86b14be300bf74181b2f9518c0`** | — | remote equals workstation `HEAD`; nothing unpublished |
| **Ubuntu host** (`/home/shomonrobie/amsdp`) | **`f97c1d3303bc54e7da9a955396db73260c33acbe`** | tracked tree **clean**; 5 untracked owner artefacts (§4) | the DR-SCOPE-02 tip; does **not** contain DR-WORK-01 |

`git merge-base --is-ancestor f97c1d3 85c4667` → **exit 0**: the host's revision is an ancestor of the
published tip, so the update is a **fast-forward** and no merge commit, rebase or history rewrite is
involved.

**The change set `f97c1d3..85c4667` is 18 paths:**

| # | Path | Package |
|---|---|---|
| 1–5 | `backend/appointment/{appt_filters,dashboard,main,worklist}.py`, `backend/common/appointment_view.py` | DR-WORK-01 code |
| 6 | `backend/tests/test_doctor_worklist.py` | DR-WORK-01 tests |
| 7–11 | `frontend/{components/PatientHistoryPanel.js,lib/i18n.js,lib/patients/history.js,lib/worklist/day.js,next.config.js}` | DR-WORK-01 frontend |
| 12–14 | `frontend/{pages/dashboard.js,pages/patients.js,tests/doctor-worklist.test.mjs}` | DR-WORK-01 frontend |
| 15–18 | `docs/deployment/AMSDP_DR_SCOPE_02_…Record_V1.0.md`, `docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/implementation/AMSDP_DR_WORK_01_…V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | documentation only |

Fifteen of the eighteen are code or tests; three are documentation; **none is a migration, a model, a
compose file, a Dockerfile, a requirements file or an environment file** (§9).

---

## 3. Transport — the host still cannot reach GitHub

The host's `origin` is `git@github.com:shomonrobie/amsdp.git`, and:

```
$ git ls-remote origin hackathon-mvp      # run on the host
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.
```

This is unchanged from DR-SCOPE-01 and DR-SCOPE-02, and it means the deployment **cannot** be a
`git pull`. The procedure that worked twice, and must be used again:

1. `git bundle create` on the workstation for **`f97c1d3..85c4667`**;
2. `git bundle verify` (it must name exactly `f97c1d3303bc54e7da9a955396db73260c33acbe` as required);
3. `scp` the bundle to the host's `/tmp`;
4. `git fetch /tmp/<bundle> hackathon-mvp` then `git merge --ff-only FETCH_HEAD`;
5. `git rev-parse HEAD` must equal `85c4667`.

A related trap worth stating: the host's `git status -sb` prints
`## hackathon-mvp...origin/hackathon-mvp [ahead 82]`. That is **not** a divergence. It is a **stale
remote-tracking ref** — the host has not fetched since long before DR-SCOPE-01, so its cached
`origin/hackathon-mvp` is 82 commits behind. The authoritative comparison is the `git ls-remote` above,
read on the workstation. Do not act on "[ahead 82]" and do not attempt a `git pull`.

---

## 4. Host-side owner work, and the preservation requirements

The host's **tracked** tree is clean — no uncommitted edit to any tracked file. There is **no stash**
(`git stash list` empty). Five **untracked** artefacts belong to the Product Owner and exist only on
the host, not in the published repository:

| # | Path | Size |
|---|---|---|
| 1 | `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | 245,460 B |
| 2 | `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | 33,424 B |
| 3 | `docs/qwaiting/qmatic_onboarding` | — |
| 4 | `docs/qwaiting/qwaiting-dashboard-1.png` | — |
| 5 | `docs/qwaiting/qwaiting-dashboard-2.png` | — |

**Preservation requirements for the deployment phase:**

* The update is `merge --ff-only`. A fast-forward **cannot delete or modify an untracked file**, and
  **none of the 18 incoming paths collides** with any of the five: no incoming path is under
  `docs/qwaiting/`, and the two `docs/deployment/` files are different filenames from the one incoming
  deployment document.
* Before and after the merge, `git status --porcelain --untracked-files=all` must still report
  **exactly these five**. Any other number is a stop condition.
* `.env` is gitignored and is not in the change set: the merge cannot reach it, and **no `.env` value
  may be read, echoed or copied** during the run (§3, §12 "secrets never travel").
* `docs/qwaiting/` sits outside the subfolder set `.clinerules` §11 sanctions for AMSDP documents.
  It is **not** moved, renamed or deleted here — it is recorded as an open item (§14.1, O-R-1).
* This assessment's own file
  (`docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md`) is a new path; it does
  not collide with anything on the host.

---

## 5. What actually changes — service and component map

| Artifact | Consumed by | Deployment consequence |
|---|---|---|
| `backend/common/appointment_view.py` (new) | `appointment` service only — imported by `dashboard.py:55` and `worklist.py:48` | requires an **`appointment` image rebuild** |
| `backend/appointment/worklist.py` (new) | `appointment/main.py` (`include_router`) | same rebuild |
| `backend/appointment/{dashboard,main,appt_filters}.py` | `appointment` service | same rebuild |
| `frontend/{pages/dashboard,pages/patients,lib/i18n.js,lib/worklist/day.js,lib/patients/history.js,components/PatientHistoryPanel.js}` | Next application | requires a **`frontend` image rebuild** — `next build` compiles pages and inlines the i18n bundles |
| `frontend/next.config.js` (rewrite, §7) | Next build output | rebuild required; the rewrite table is baked into `/app/.next` by `npm run build` (`frontend/Dockerfile` line 5) |

**Who imports the new shared module.** `git grep` across `backend/` (tests excluded) finds
`appointment_view` only in `appointment/dashboard.py`, `appointment/worklist.py` and the module
itself; `appt_filters` only in `appointment/main.py`, `appointment/dashboard.py`,
`appointment/worklist.py` (and a comment in `scheduling/sessions.py`). Yet
`backend/appointment/Dockerfile` copies `common/` into **every** backend image (`COPY common/ ./
common/`, line 6), so eight images would *carry* the file while only one *uses* it.

**Therefore:**

* **Minimum correct set: two services — `appointment` and `frontend`.**
* **Consistency set: all nine images** (`identity`, `organization`, `patient`, `doctor`,
  `scheduling`, `appointment`, `queuing`, `audit`, `frontend`), which is what the Product Owner chose
  for DR-SCOPE-02 so that *every image corresponds exactly to the deployed tree*. The `db` service is
  **never** rebuilt or recreated.
* Recommendation: **follow the DR-SCOPE-02 precedent and rebuild all nine**, unless the owner prefers
  the two-service minimum to save time. This is decision **D-R-1** in §12.

No `docker-compose.yml` change, no port change, no network change, no new environment variable: the
new routes are served by the existing `appointment` service on its existing internal port `8005`
(published `8115`), and the rewrite targets `http://appointment:8005` (§7).

---

## 6. Is the host running this code? No — proved by content, not by uptime

Uptime proves nothing. The image contents were checked directly:

| Probe (inside the deployed containers) | Result | Reading |
|---|---|---|
| `ls /app/worklist.py` | **No such file or directory** | the new router is absent |
| `ls /app/common/appointment_view.py` | **No such file or directory** | the shared counting rule is absent |
| `grep -c bucket_of /app/dashboard.py` | **0** | the dashboard still carries the old inline mapping |
| `grep -rl dayList /app/.next` | **no match** | the deployed frontend has none of the new i18n keys |
| `grep -c worklist /app/next.config.js` | **0** | the deployed frontend has no `/api/v1/worklist` rewrite |

Live HTTP probes agree:

| Probe | Result | Reading |
|---|---|---|
| `GET :8115/health` | **200** | service up |
| `GET :8115/health/ready` | **200** | ready |
| `GET :8115/api/v1/worklist/day` (unauthenticated) | **404** | the route does not exist yet — the rewrite would have nothing to reach |
| `GET :8115/api/v1/dashboard/today` (unauthenticated) | **401** | the pre-existing route exists and demands auth |
| `GET :3100/` | **200** | frontend up |
| `GET :3100/dashboard` | **200** | page serves |

The 404-vs-401 pair is the cleanest single proof: an existing route answers **401** without a token; a
route that is not deployed answers **404**.

---

## 7. The rewrite and the three routes

**The rewrite exists and is correct.** `frontend/next.config.js:45`:

```js
{ source: '/api/v1/worklist/:path*', destination: 'http://appointment:8005/api/v1/worklist/:path*' }
```

* It targets the compose service name `appointment` and the container port **`8005`** — matching
  `docker-compose.yml` (`"8115:8005"`) and the Dockerfile's `EXPOSE 8005`.
* The source prefix is unique: no other rule claims `/api/v1/worklist` (its neighbours are
  `appointments`, `symptoms`, `dashboard`, `reports`, `queue`, …), so it can neither be shadowed nor
  shadow another rule.
* It is guarded by the existing `frontend/tests/next-config-rewrites.test.mjs` — the test that caught
  defect **D-W1** while the package was being built.

**The three routes exist in the service and are read-only by construction.** From
`backend/appointment/worklist.py`:

| Route | Verb | Writes |
|---|---|---|
| `/api/v1/worklist/day` | `GET` | none — `@router.get` at line 206, `session.close()` at 276 |
| `/api/v1/worklist/upcoming` | `GET` | none — line 283, `session.close()` at 358 |
| `/api/v1/worklist/patients/{patient_id}/appointments` | `GET` | none — line 391, `session.close()` at 482 |

`grep` over the module finds **no** `.commit(`, `.add(` or `.delete(` — three GETs, three session
closes. Its imports are the standard library, FastAPI, SQLAlchemy and `common.*`; it reads **no**
environment variable and adds **no** dependency, so every `requirements.txt` is unchanged and no image
grows a package.

They are mounted: `appointment/main.py` imports the router with the same
`try: from .worklist … except ImportError` pattern every sibling router uses, and calls
`app.include_router(worklist_router)`. Importing the service's app locally yields exactly the three
paths above, each with method `get`.

---

## 8. Compatibility with the deployed DR-SCOPE-01 and DR-SCOPE-02

| Guarantee | How DR-WORK-01 preserves it | Evidence |
|---|---|---|
| Tenant key is `organization_id`; no second tenant column | no model, no query, no route introduces another | the change set has no `models.py` and no migration (§9) |
| Scope comes from the token, never the request | every route calls `apply_branch_scope` then `apply_doctor_scope` before anything the caller sent | `worklist.py` route bodies; `tests/test_doctor_worklist.py` |
| Cross-tenant / cross-branch / colleague id → non-disclosing **404** | the patient read adds the `patient.read` capability and the patient-service predicate; a colleague's `doctor_id`, a foreign branch and an out-of-scope patient all answer the same 404 an unknown id gets | 27 backend tests, incl. assertions that the bodies are identical |
| An unassigned doctor still gets **403** | `apply_doctor_scope` unchanged | DR-SCOPE-01/02's own suites, re-run |
| "Waiting" means `waiting`, and the queue page and the dashboard agree | DR-SCOPE-02's `queue_view` status vocabulary untouched; the tile still reads `queue.waiting` | the queue/tile frontend tests pass unchanged |
| A tile and the list it opens cannot disagree | one counting rule: the dashboard now calls `common.appointment_view.bucket_counts`, exactly the helper the day list counts with | 63 DR-SCOPE regression tests + 27 new tests |
| Denials are audited | `install_denial_audit(app, "appointment")` unchanged; the new routes' 403/404/422 answers flow through it | `appointment/main.py`; deployment-phase assertion (§13) |

**One behavioural risk to assert live, not assume** (**R-1**): the dashboard's per-bucket counts now
come from a shared helper instead of the inline mapping it replaced. The helper is documented as
identical (same nine keys, same zero-filling) and the DR-SCOPE-02 regression suite passes unchanged —
but "the tiles still read what they read before" is a **live** claim, and §13 makes it an explicit
before/after assertion on `GET /api/v1/dashboard/today`.

**A limitation, not a regression** (**R-4**): a doctor who serves two branches still reads **one
branch per token** (`staff_users.branch_id` → the JWT's single `branch` claim). `by_branch` therefore
answers the multi-branch question for an organization-wide reader; for a doctor it reports the branch
the token carries. Unchanged by this package, and recorded as the **DR-WORK-03** brief.

---
## 9. Migration, seed and database write — the determination

**No migration is required, and no migration exists in the change set.**

| Check | Command / evidence | Result |
|---|---|---|
| Repository schema head | `python -m alembic heads` in `backend/` | **`c9a2f4b8d1e7`** |
| Live database revision | `select version_num from alembic_version` | **`c9a2f4b8d1e7`** — identical |
| Migration files in the change set | `git diff --stat f97c1d3..85c4667 -- backend/alembic` | empty |
| Model changes in the change set | `git diff --stat … -- backend/common/models.py` | empty |
| New dependency | `worklist.py` imports; `git diff` over the `requirements.txt` files | none |

**No seed, no reset, no data migration.** The package introduces no DDL, no new table, no new column,
no new index and no new configuration value.

**What the database will see, stated precisely.** The routes are pure reads, so the deployment itself
writes nothing. The **post-deployment verification** will write audit rows, by design: every refused
request the run makes (a colleague's id, a foreign branch, an out-of-scope patient) is recorded as
`request.denied` — that is `.clinerules` §3 working, not noise, and the DR-SCOPE-02 record accounted
for its own 38 rows the same way.

**Pre-deployment baseline, read-only, captured now** — the "nothing moved" reference for the
deployment phase:

| Measure | Value |
|---|---|
| `alembic_version` | `c9a2f4b8d1e7` |
| `organizations` / `patients` / `appointments` | **421** / **2,994** / **2,384** |
| `queue_entries` / `audit_events` | **51** / **20,743** |
| Today's appointments by status | `CANCELLED 5 · CHECKED_IN 5 · COMPLETED 6 · IN_CONSULTATION 4 · IN_QUEUE 5 · NO_SHOW 5` |
| Today's queue entries by status | `waiting 6 · called 5 · in_consultation 4 · completed 6 · skipped 1 · cancelled 1` |

---

## 10. Health checks, backup and rollback

### 10.1 Health checks (already defined; this package invents none)

| Service | Compose healthcheck | Currently |
|---|---|---|
| `appointment` | `python -c "urllib.request.urlopen('http://127.0.0.1:8005/health/ready', timeout=3)"` | healthy; `/health/ready` **200** |
| `frontend` | `node -e "fetch('http://127.0.0.1:3000/')…"` | healthy; `/` **200** |
| `db` | compose default | healthy, `Up 4 hours` |

All ten containers report `Up (healthy)` now, and the deployment phase must end with the same **10/10**.

### 10.2 Backup

`_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` exists on the host and produced DR-SCOPE-02's
verified 1.78 MB dump today at 17:31 (+06). Because this deployment performs **no database write**, a
fresh dump is belt-and-braces rather than a rescue path — the honest description DR-SCOPE-02 used.
Recommendation: **take one anyway** before the rebuild and verify it with `gzip -t` and its `sha256`.
This is decision **D-R-3** in §12.

### 10.3 Rollback

Rollback is by **image tag**, never by rewriting Git history (`.clinerules` §14.2):

```bash
# arm, before rebuilding anything
docker tag amsdp-<svc>:latest amsdp-<svc>:pre-drwork01

# rollback, if a rebuilt service misbehaves
docker tag amsdp-<svc>:pre-drwork01 amsdp-<svc>:latest
docker compose up -d --no-deps <svc>
```

Two further rollback levels already exist and were **not** deleted: `amsdp-<svc>:pre-drscope02` (built
2026-12-03 15:48–15:50, the state before DR-SCOPE-02) and `amsdp-<svc>:pre-f5a`.

**Pair the rollback.** The new screens call the new routes, so rolling the `appointment` image back
while leaving the new frontend running shows "could not load" (rewrite → 404), and rolling the frontend
back while leaving the new service running is harmless but leaves dead code. **`appointment` and
`frontend` must be rolled back together.** A rollback writes no data and loses none: the schema is
unchanged, so there is nothing to reverse.

---


## 11. Risks and blockers

| # | Item | Severity | Handling |
|---|---|---|---|
| **B-1** | The host cannot fetch from GitHub (`Permission denied (publickey)`) | procedural | bundle + `scp` + `fetch` + `merge --ff-only` (§3). Proven twice already |
| **B-2** | Host `git status -sb` reads `[ahead 82]` against a stale remote-tracking ref | trap | ignore it; compare with the workstation's `git ls-remote` (§3). Do not `git pull` |
| **B-3** | Five untracked owner artefacts exist only on the host | preservation | count them before and after; no incoming path collides (§4) |
| **R-1** | Dashboard figures now come from a shared helper | medium | assert `GET /api/v1/dashboard/today` before/after and compare per bucket (§13) |
| **R-2** | `dashboard.py` newly imports `appt_filters` at module level | low | `main.py` already imports `appt_filters`, so the service's import graph at start-up is unchanged; 90 backend tests pass |
| **R-3** | The new Next rewrite must be present in the **built** image, not just the source | medium | the in-image probe `grep -c worklist /app/next.config.js` must return **1** after the rebuild (it is **0** today — §6) |
| **R-4** | A multi-branch doctor still reads one branch per token | product scope | unchanged by this package; DR-WORK-03 brief (separate document) |
| **R-5** | Three report suites remain refused by the A-3 fail-safe harness | evidence gap | they stay **unexecuted**; the deployment does not change that and must not be described as closing it |
| **R-6** | A rebuild restarts the demo stack for a short window | operational | rebuild + `up -d --no-deps` + readiness wait; rollback armed (§10.3) |

**No blocker prevents deployment.** B-1 is a procedure, not a hazard; B-2 is a misreading to avoid; B-3
is a check that must pass.

---

## 12. Verdict, exact deployment scope, and the authorisation requested

### 12.1 Verdict

**DR-WORK-01 is SAFE TO DEPLOY** against the host as it stands, subject to the owner authorising the
run and to the four decisions below. It is a read-only package: no schema change, no migration, no
seed, no database write, no configuration change, no port change, no new dependency.

### 12.2 Exact deployment scope

| Step | Action | Note |
|---|---|---|
| 1 | `git bundle create` `f97c1d3..85c4667`; `git bundle verify` (must name `f97c1d3…`) | workstation |
| 2 | `scp` the bundle to the host `/tmp`; `git fetch`; `git merge --ff-only FETCH_HEAD` | host |
| 3 | `git rev-parse HEAD` → **`85c4667`**; `git status --porcelain -uall` → still exactly **5** | stop condition if not |
| 4 | Fresh backup via `_tools/pg_backup.sh`, `gzip -t` + `sha256` recorded | decision D-R-3 |
| 5 | `docker tag amsdp-<svc>:latest amsdp-<svc>:pre-drwork01` for the chosen set | rollback arming |
| 6 | Rebuild: **`appointment` + `frontend`** (minimum) **or all nine** (consistency) — decision D-R-1 | `db` never touched |
| 7 | `docker compose up -d --no-deps <built services>`; wait for readiness | |
| 8 | Probe `/health/ready` on 8115 and `/` on 3100 → 200; `docker compose ps` → 10/10 healthy | |
| 9 | **Deployed-code proof:** `grep -c bucket_of /app/dashboard.py` → ≥1; `/app/worklist.py` present; `grep -c worklist /app/next.config.js` → 1; `grep -rl dayList /app/.next` → match | the §6 markers must flip |
| 10 | Live API + browser verification (§13), then the no-write comparison | writes only by-design denial audit |

### 12.3 Decisions requested from the Product Owner

| # | Decision | Recommendation |
|---|---|---|
| **D-R-1** | Rebuild **two** services (`appointment`, `frontend`) or **all nine**? | **All nine**, matching the DR-SCOPE-02 precedent, so every image corresponds exactly to the deployed tree. Two is defensible if time matters; the tree-to-image rule is not kept then |
| **D-R-2** | Authorise the deployment at all, and its window | authorise; roughly 10–15 minutes including verification |
| **D-R-3** | Take a fresh backup first, though nothing writes? | **yes** — cheap, and it keeps the gate habit |
| **D-R-4** | Does the verification include a browser walk-through (Playwright), or only API assertions? | include it: the tiles, the day list, the upcoming panel and the history panel are UI contracts a 200 cannot prove |

**Until the owner answers, nothing runs.** This assessment authorises nothing.

## 13. The post-deployment verification plan (not executed)

Stated now so the deployment cannot be declared done without it:

1. **Code is deployed** — the §6 in-image markers flip from absent/0 to present/≥1.
2. **Routes exist and refuse correctly without a token** — `GET /api/v1/worklist/day` → **401** (not
   404) through the service port, and through the frontend origin `:3100/api/v1/worklist/day`.
3. **The rewrite works through the browser origin** — a 401, not Next's own 404 page.
4. **Dashboard equivalence (R-1)** — `GET /api/v1/dashboard/today` per bucket, before and after, equal;
   and equal to `common.appointment_view.bucket_counts` over the baseline day (§9).
5. **Day list integrity** — a tile reading *N* opens a list of *N* for the same branch and date; the
   `counts` block still describes the whole day while `bucket` narrows `items`; an unknown `bucket`
   → **422**.
6. **Upcoming** — 7/30/90-day pending totals consistent with the appointments table for the same
   windows; `by_branch` and `by_doctor` present.
7. **History** — one patient's previous/upcoming split on the facility day, both orders correct
   (D-W2's fix, live), `truncated` when the page is short.
8. **Scope (DR-SCOPE-01 intact)** — colleague `doctor_id` → **404**, foreign branch → **404**,
   out-of-scope patient → **404**, unassigned doctor → **403**; bodies non-disclosing and identical to
   an unknown id's.
9. **No-write proof** — the §9 counts unchanged afterwards, except `audit_events`, which grows **only**
   by the run's own `request.denied` rows, itemised by action and role.
10. **Logs** — no traceback, no migration or seed activity in the `appointment` and `frontend` logs.

---

## 14. What this assessment does not claim

* **Nothing is deployed.** The host is at `f97c1d3`, and the deployed images provably lack the code (§6).
* **Nothing is VERIFIED.** There is no live artefact for DR-WORK-01 — by construction, since the code
  is not on the host.
* **Nothing is ACCEPTED.** P10 (the owner's own walk-through) remains outstanding.
* **The refused suites stay refused.** `tests/test_operational_reports.py`, `test_report_export.py` and
  `test_report_export_api.py` are **unexecuted**; the A-3 harness requires
  `AMSDP_TEST_MODE=destructive` against `postgresql://amsdp@127.0.0.1:5433/amsdp`, and that mode was
  neither set nor bypassed.
* **Carried obligations, unchanged and not obscured:** **P10**, **DV-6**, **D-8**, **O-MP33-6**, and
  DR-SCOPE-02 §9.1 (a foreign-branch queue read answering `200` with an empty board rather than a 404).

### 14.1 Open items this assessment adds

| # | Item | Status |
|---|---|---|
| **O-R-1** | `docs/qwaiting/` on the host sits outside the §11 subfolder set and is untracked | recorded, untouched; the owner decides whether it becomes a tracked document, moves, or stays host-side material |
| **O-R-2** | The host's remote-tracking ref is 82 commits stale and its `origin` is SSH-only, which cannot authenticate | recorded; every deployment uses a bundle. Repairing the credential or the remote URL is a separate, owner-approved act |
| **O-R-3** | Two owner documents exist only on the host (the O1 netfilter proposal and the readiness/recovery run) | recorded; not migrated, not indexed, not modified — they are not in the published tree |

---

## 15. Governance and skill compliance (`.clinerules` §6)

**Documents read before acting:** `.clinerules` (§1–§14), `docs/governance/AMSDP_Docs_Index_V1.0.md`,
this package's implementation record
(`docs/implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md`), the register's
§74 (`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`), the DR-SCOPE-02 deployment and live
verification record (readiness §2, procedure §4, rollback §4.3, disclosure §9), and the code itself
(`backend/appointment/{worklist,dashboard,main,appt_filters}.py`,
`backend/common/{appointment_view,models,auth}.py`, `frontend/next.config.js`,
`backend/appointment/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`).

**Skills:** none installed (verified: no `.clinerules/skills/`, `.claude/skills/`, repo `skills/`).
Governance documents were used instead, as §5 requires; no skill was claimed.

**Non-negotiables applied:** no secret read, echoed or copied (`.env` untouched and unread); no
database write (§9); no destructive Git command; nothing rebuilt, restarted or recreated; every scope
claim traced to a named test or a named line; no VERIFIED or ACCEPTED claim.

**Execution boundaries (§9, §13, §14.3):** this phase is read-only by instruction and by execution.
Publication authority (§14) is used only to publish this document; deployment authority is **not**
assumed and is explicitly requested in §12.

**Evidence standard (§7):** IMPLEMENTED — the code is published at `85c4667` and the routes are present
in the service's OpenAPI; TESTED — the named suites and their counts are in the implementation record;
**not VERIFIED** — no live artefact exists yet; **not ACCEPTED**.

---

## 16. Document control

* **Location:** `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md`
  (`.clinerules` §11: a deployment-readiness record belongs in `deployment/`, filename
  `AMSDP_<Topic>_<Version>.md`).
* **No migration**, no rename, no deletion; no existing document was overwritten, and the host's five
  untracked artefacts were read-only throughout.
* **Indexed:** `docs/governance/AMSDP_Docs_Index_V1.0.md` — a `deployment/` row and **Revision 117**.
* **Register:** `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — **§75**.
* **Companion:** `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`
  records the DR-WORK-03 recommendation (branch-specific tokens and queues, a branch picker, an
  optional combined overview) as a **proposal only** — not implemented, not approved.

---
