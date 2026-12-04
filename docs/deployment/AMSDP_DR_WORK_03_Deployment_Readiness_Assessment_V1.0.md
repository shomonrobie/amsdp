# AMSDP — DR-WORK-03 Deployment Readiness Assessment V1.0

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-03 |
| **Work package** | DR-WORK-03 — multi-branch doctor workflow (branch-specific session token, branch picker, branch-scoped views, read-only all-branches overview, server-side enforcement) |
| **Target commit** | `919d96dc487edb65d09cc097bdfc431b69a927f1` (= `origin/hackathon-mvp` = the workstation's `HEAD`) |
| **Host** | Ubuntu development/demo host `192.168.68.108`, repository of record `/home/shomonrobie/amsdp` |
| **Host at assessment time** | `f8211e08c68ef3043b99697d3cff9459cb4d65d5` — the DR-WORK-01 deployment tip |
| **Status** | **ASSESSMENT ONLY. Nothing was deployed, restarted, migrated, seeded or written.** Every host command in this phase was read-only (`git rev-parse`, `git status`, `git ls-remote`, `docker compose ps`, `docker images`, `docker inspect`, `docker exec … grep/test`, `sha256sum`, `SELECT`) |
| **Verdict** | **SAFE TO DEPLOY**, subject to the six decisions in §13. **Nine application images** must be rebuilt (all eight backends + the frontend), not fewer; `db` must not be touched; no migration exists to run |
| **Approval needed before execution** | **D-W3-1 … D-W3-6** (§13) |

---

## 1. Purpose and status

DR-WORK-03 is **IMPLEMENTED and TESTED**, published at `919d96d`, and **not deployed**: the host still runs
the DR-WORK-01 images built from `f8211e0` (register §77). This assessment answers one question without
changing anything:

> **What exactly would deploying DR-WORK-03 do to that host, what could go wrong, and what may I not do
> without the Product Owner's word?**

It is the same non-destructive phase that preceded DR-SCOPE-02 and DR-WORK-01, and it stops where they
stopped: at the point of authorisation. **Nothing here is deployed, VERIFIED or ACCEPTED** — those are
separate acts (`.clinerules` §7).

The eight readiness questions the owner set are answered in §3–§11 and collected in §12.

---

## 2. What is being deployed

Code, and documentation. The change set `f8211e0..919d96d` is **4 commits**, of which **one** carries
executable change:

| Commit | Kind | Content |
|---|---|---|
| `20936c0` | documentation | the DR-WORK-01 deployment and live-verification record |
| `dc34ddf` | documentation | the publication note for `20936c0` |
| **`4248d5e`** | **code + tests + documentation** | **DR-WORK-03 implementation** — 17 files, +2,460/−41 (register §77) |
| `919d96d` | documentation | the publication note for `4248d5e` |

**18 paths** differ between the host's tip and the target:

| Kind | Paths |
|---|---|
| Backend (code) | `backend/common/branch_scope.py` (**new**), `backend/common/auth.py`, `backend/appointment/worklist.py`, `backend/identity/main.py`, `backend/identity/models.py`, `backend/organization/main.py` |
| Backend (tests) | `backend/tests/test_doctor_multibranch.py` (**new**) |
| Frontend (code) | `frontend/components/AppShell.js`, `frontend/lib/branch/context.js` (**new**), `frontend/pages/branch-overview.js` (**new**), `frontend/lib/i18n.js`, `frontend/pages/index.js` |
| Frontend (tests) | `frontend/tests/doctor-multibranch.test.mjs` (**new**) |
| Documentation | the DR-WORK-03 decision brief §9, the DR-WORK-01 record, the Docs Index, the roadmap Appendix L, the register §77 |

**Nothing else moves.** No Alembic revision, no `docker-compose.yml`, no `.env` key, no dependency file, no
`next.config.js`, no `_tools/` script, no seed script. Verified by name, not assumed:

* `git diff --name-only f8211e0..919d96d` contains **no** path under `backend/alembic/`, `docker-compose*`,
  `frontend/next.config.js`, `backend/seed/` or `_tools/`.
* the three routes the frontend calls are already proxied by the **deployed** `next.config.js`:
  `/api/v1/staff/:path*` → identity, `/api/v1/me/:path*` → organization, `/api/v1/worklist/:path*` →
  appointment (`frontend/next.config.js`, read in this session). The frontend image therefore needs a
  rebuild for the **pages and components**, not for the proxy — no rewrite is added by this package.
* no `process.env` reference was added anywhere in the frontend diff and no new `os.environ` read in the
  backend diff: **no environment variable is required**, so the host `.env` is read-only for this
  deployment (`AMSDP_PUBLIC_BASE_URL` already set; no demo password is needed because nothing is seeded).

---

## 3. Git — three checkouts, and the transport that is not `git pull`

| Where | Revision | Working tree | Evidence |
|---|---|---|---|
| Windows workstation `E:\amsdp` | `919d96dc487edb65d09cc097bdfc431b69a927f1` | **clean** (`git status --porcelain` empty) | read this session |
| `origin/hackathon-mvp` (the truth) | `919d96dc487edb65d09cc097bdfc431b69a927f1` | — | `git ls-remote origin hackathon-mvp` |
| Ubuntu host `/home/shomonrobie/amsdp` | `f8211e08c68ef3043b99697d3cff9459cb4d65d5` | **0 tracked changes**; 3 untracked entries (§4) | `git rev-parse HEAD`, `git status --porcelain` |

The host is **4 commits behind** (`git log --oneline f8211e0..HEAD` = `919d96d`, `4248d5e`, `dc34ddf`,
`20936c0`). The fast-forward is provable: the host's tip is an ancestor of the target (a linear branch),
and no incoming path collides with any untracked host file (§4).

**B-1 — the host still cannot fetch from GitHub.** `git ls-remote origin` on the host exits **128**
(`Permission denied (publickey)`; the remote is `git@github.com:…` and the host holds no key GitHub
accepts). This is unchanged from the DR-SCOPE-01/02 and DR-WORK-01 deployments and it is **not** a
blocker: the transport of record is a **git bundle** → `scp` → `fetch` → `merge --ff-only`, used three
times on this host and verified each time. `git pull` must not be attempted.

**B-2 — the host's remote-tracking ref is stale.** After the merge `git status -sb` will report
`[ahead N]` against a local `origin/hackathon-mvp` that cannot be refreshed. It is a stale ref, not
divergence; the workstation and `git ls-remote` are the authority.

---

## 4. Host working tree and the owner's artefacts — preserved, and provably unchanged

The host carries **one untracked directory and two untracked documents** (five files). They are the
owner's, they are not mine, and none of them is in the incoming change set:

| Path | SHA-256 (this session) | Identical to the DR-WORK-01 record? |
|---|---|---|
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` | **yes** |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` | **yes** |
| `docs/qwaiting/qmatic_onboarding` | `e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-1.png` | `6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-2.png` | `49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2` | **yes** |

All five hashes equal the values recorded in the DR-WORK-01 deployment record §3.1, so they are
unchanged since 2026-12-03 18:52 host time. **No incoming path is any of them**, so a fast-forward
cannot overwrite them; they stay where they are and are re-hashed after the merge and at the end of the
run. Two further host-side artefacts are not in Git at all and must stay that way: `.env` (gitignored,
**read-only** for this deployment — no key changes) and `backups/` (gitignored).

---

## 5. Services affected, and the import-closed set — **nine images, not three**

| Change | Image(s) that carry it | Why |
|---|---|---|
| `backend/common/auth.py` **and the new `backend/common/branch_scope.py`** | **all eight backends** — `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit` | `backend/common/` is COPYied into every backend image, and `common/auth.py` now does `from .branch_scope import MULTI_BRANCH_ROLES, branch_permitted` (verified in the diff). An image rebuilt from the new `common/` without `branch_scope.py` would fail to import; an image **not** rebuilt keeps the old `common/auth.py` — no re-validation, no permitted-set helper |
| `backend/identity/main.py`, `backend/identity/models.py` | `identity` (already in the eight) | the branch-selection act `POST /api/v1/staff/session/branch` |
| `backend/organization/main.py` | `organization` (already in the eight) | `GET /api/v1/me/branches` returns the permitted set |
| `backend/appointment/worklist.py` | `appointment` (already in the eight) | `GET /api/v1/worklist/branches`, the read-only overview |
| `frontend/components/AppShell.js`, `lib/branch/context.js`, `pages/branch-overview.js`, `lib/i18n.js`, `pages/index.js` | `frontend` | the picker that switches through the server, the new page, the login-clears-branch rule |

**Conclusion: the import-closed set is the same nine application services the previous two deployments
rebuilt** — eight backends plus the frontend, which is exactly `_tools/amsdp_rebuild.sh --all`. `db` is
**not** in the set: no schema change exists and no compose change exists, and the database image is
`postgres:16-alpine` (built 2026-11-06), which this package does not touch.

**Why not the narrower three.** `identity`, `organization` and `appointment` are the only services with
changed *service* code, so rebuilding those three would make the new endpoints live while five services
kept the old authorisation path — the exact "stale image verified as if deployed" failure the rebuild
script exists to prevent (`_tools/amsdp_rebuild.sh:16–17`). The permitted set is computed by
`common/branch_scope.py`, and the per-request re-validation lives in `common/auth.py`: those are
**shared** code, so the shared consumers move together or not at all.

**B-3 — `_tools/amsdp_rebuild.sh --check` will under-report.** It detects services from *uncommitted*
changes (`git status --porcelain`, `git diff --name-only HEAD`), so **after** a clean fast-forward it
sees nothing and proposes nothing. Five of the eight backends would be missed. The deployment therefore
names its targets explicitly or uses `--all`, and does not trust `--check` on a clean tree. Same trap as
the multi-branch deployment proposal's **D-P5**.

---

## 6. Proof that the running images carry **none** of this code

A healthy container proves nothing about which code it runs. These markers were read **inside the
running containers**, before anything was touched:

| Marker (in the running image) | Reading | Meaning |
|---|---|---|
| `organization` `/app/common/branch_scope.py` | **absent** | the new module exists in no image |
| `organization` `grep -c permitted_branches /app/main.py` | **0** | `/me/branches` does not compute a permitted set |
| `identity` `grep -c "session/branch" /app/main.py` | **0** | the switch endpoint does not exist |
| `appointment` `grep -c "worklist/branches" /app/worklist.py` | **0** | the overview endpoint does not exist |
| `appointment` `grep -c permitted_branches /app/worklist.py` | **0** | same, second marker |
| `identity` `grep -c _reject_unpermitted_doctor_branch /app/common/auth.py` | **0** | the per-request re-validation guard is absent |
| `frontend` `grep -rl branch-overview /app/.next` | **0 files** | `/branch-overview` was never built |

Every marker is expected to flip after the rebuild, and §12's step 8 re-reads the same seven probes as
the deployed-code proof. **No HTTP probe was used in this phase**: an unauthenticated call to a route
that exists would have appended `request.denied` rows to the append-only audit trail, and Phase 1 must
write nothing (`.clinerules` §3, §13.5).

### 6.1 Correction — the fourth marker measured nothing (D-W3-F2, corrected 2026-12-04)

**The marker as written is defective and is kept above, not deleted.** Row 4 greps
`worklist/branches` inside `/app/worklist.py`. That literal appears in **no** version of that file: the
route is `@router.get("/branches")` under `APIRouter(prefix="/api/v1/worklist")`, so the URL exists only
where the router is mounted and never in the source. The marker therefore read **0 before the rebuild and
0 after it** — six of the seven markers flipped, and this one could not have flipped if the deployment had
been perfect. It was replaced in practice by **marker 5c**, and the corrected form is now the recorded
probe:

| Marker | Form | Reading before (`f8211e0`) | Reading after (`99d13ab`) |
|---|---|---|---|
| ~~`grep -c "worklist/branches" /app/worklist.py`~~ | as originally written | **0** | **0** — cannot discriminate |
| `grep -c 'router.get("/branches")' /app/worklist.py` | corrected | **0** | **1** |
| `grep -c permitted_branches /app/worklist.py` | row 5, unchanged | **0** | **3** |

**Validation, on the two trees rather than on a claim.** The corrected marker was run against the
pre-deployment tip and the deployed tip from the repository itself —
`git show f8211e0:backend/appointment/worklist.py` and `git show 99d13ab:backend/appointment/worklist.py` —
with the same `grep -c` semantics:

```
marker as written (literal worklist/branches):   pre 0   post 0     <- measures nothing
corrected marker (router.get("/branches")):      pre 0   post 1     <- discriminates
permitted_branches in the same file (marker 6):  pre 0   post 3     <- unchanged marker, also flips
```

Those two readings are what the host run recorded after the rebuild (marker 5c = `1`, marker 6 = `3`, §7
of the deployment record), and a live `200` from `GET /api/v1/worklist/branches` with a real token
confirms the endpoint independently. The lesson recorded for future assessments: a marker must be written
against a string that **changes**, and a marker that reads the same before and after is a defect in the
checking, not evidence of a failed deployment.


---

## 7. No migration — the determination and the read-only baseline

| Fact | Value | How |
|---|---|---|
| Repository migration head (workstation, `backend/`) | **`c9a2f4b8d1e7`** | `python -m alembic heads` |
| Live `amsdp.alembic_version` | **`c9a2f4b8d1e7`** | `select version_num from alembic_version` in the container |
| Alembic files in the change set `f8211e0..919d96d` | **none** | `git diff --name-only` — no path under `backend/alembic/` |
| Schema objects added or altered | **none** | the package derives its permitted set from `doctor_branches` and `staff_users.branch_id`, both of which already existed (decision brief §3, §4.3) |

**`alembic upgrade head` must therefore be a no-op.** The deployment runs it (read-only in effect) to
prove that, and stops if it prints anything. No `--reset`, no `DROP`, no `downgrade`, no seed.

Whole-database baseline taken in this phase, to be re-read after the rebuild as the no-change proof:

```
alembic_version       c9a2f4b8d1e7
organizations         421        patients            2,994
branches              268        appointments        2,384
staff_users         1,748        schedules              17
doctors               605        schedule_sessions       4
doctor_branches        15        queue_entries          51
audit_events       20,790
```

`audit_events` is **20,790** — five above the 20,785 the DR-WORK-01 record ended on, which is ordinary
post-deployment activity, not this session's: Phase 1 issued no request that could be denied. It is
recorded here because audit is append-only and a later reader deserves the true starting figure.

---

## 8. Current health, revision and container identity

| Check | Reading |
|---|---|
| `docker compose ps` | **10/10 `Up … (healthy)`** — `db`, eight backends, `frontend` |
| `GET :8110…8117/health` | **200** on all eight backends |
| Frontend liveness | container **healthy**; its compose probe is `http://127.0.0.1:3000/`, i.e. the page, not `/health` (which is a 404 by design — the frontend has no `/health` route, so a 404 there is not a fault) |
| `db` container | `StartedAt 2026-12-03T09:01:15.840086713Z`, id `6b480ac016b8…`; image `postgres:16-alpine` built 2026-11-06 |
| Published ports | `5433` db · `8110–8117` backends · `3100` frontend (from `docker compose port` / `ps`) |
| Project | `amsdp` (the development stack); the isolated `amsdp_demo` stack is **not** running |

---

## 9. Rollback — what is armed today, and what will be armed before the build

Rollback on this host is **by image tag**, not by Git checkout: the source is baked into the images and
no code is bind-mounted (`_tools/amsdp_rebuild.sh:12–15`). Three levels are already armed and will be
left in place:

| Level | Tags | Image IDs (current `:latest` / the tag) |
|---|---|---|
| `pre-drwork01` | nine services | `appointment 44d124f83667`, `audit d7eeeab8295a`, `doctor 74b85c93ea37`, `frontend 1335880e319e`, `identity adfc510b9c5e`, `organization 37b04593ce1d`, `patient 94faa5faaec4`, `queuing 83a42cee1ed0`, `scheduling 79046816929e` |
| `pre-drscope02` | nine services | retained |
| `pre-f5a`, `post-seq4` | where they exist | retained |

The images **running now** — the exact rollback point for this deployment — are:

```
appointment 53d46250e4b3   audit ad08ba2ca60b     doctor e4074b555d9c
frontend    3bb90d110a6c   identity f9dbe979c859  organization e61e2104ca47
patient     55978321898c   queuing a0f6e333a8fa  scheduling c0bd04f8bb16
```

They will be tagged `amsdp-<service>:pre-drwork03` **before** the build, and each tag verified to carry
the same image id as the `:latest` that is running. `db` is never tagged, because it is never rebuilt.

**Rollback, if needed:** `docker tag amsdp-<svc>:pre-drwork03 amsdp-<svc>:latest` then
`docker compose -p amsdp up -d --no-deps <svc>`. Because the frontend's new screens call routes that
only `appointment` and `identity`/`organization` serve, **the frontend and those backends roll back
together** — the same paired-rollback rule DR-WORK-01 recorded.

**Data rollback: not applicable and not offered.** This deployment writes no row: no migration, no
table, no seed. The only rows it can add are the audit records the product itself writes when a refusal
or a branch switch happens during verification (§11), and those are append-only by rule (`.clinerules`
§3). A backup is still taken (§12 step 5) because the package's predecessor did, not because a restore
path is expected to be needed.

---

## 10. The PostgreSQL-backed tests — **D-W3-4 was true when written and is now out of date**

Register §77 recorded **D-W3-4**: `tests/test_dashboard.py` "cannot run in this environment" because it
needs a live PostgreSQL and no server answers at the configured target on this workstation. That was an
accurate statement of the *environment*, and it is no longer the whole truth:

| Fact | Reading | Source |
|---|---|---|
| A dedicated test database exists | **`amsdp_test`** on the host, at **`c9a2f4b8d1e7`** (34 tables in `public`, 70 organisation rows left by earlier suites) | `pg_database` list + `alembic_version` + table count, read this session |
| An instrument exists to use it safely | **`_tools/amsdp_test_db_env.ps1`** — a **name contract** (`amsdp[A-Za-z0-9_]*_test`) that refuses `amsdp`, `amsdp_demo`, `postgres`, `template0`, `template1` **before a credential is read**, plus an in-connection `current_database()` proof; it sets `AMSDP_TEST_MODE=destructive` and the two location keys for `amsdp_test` only | the script, read this session |
| It has been exercised | **240** previously-unexecuted PostgreSQL-backed tests executed and passed against `amsdp_test` on 2026-12-02 | `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` §5 |

**What that changes, and what it does not.** It does **not** make it safe to point any suite at `amsdp`
(§13.5 stands, and the harness refuses it). It does mean the modules register §77 lists as unexecuted can
be executed **safely, against a disposable test database, with no destructive operation against the demo
data**. Modules relevant to this package, all of which the harness can carry:

| Module | Why it matters here | Against `amsdp`? | Against `amsdp_test`? |
|---|---|---|---|
| `tests/test_dashboard.py` | the dashboard reads the same branch-scoped predicates this package relies on | **no** — creates and purges rows | **yes** |
| `tests/test_security.py` | cross-tenant/cross-branch refusal behaviour | **no** | **yes** |
| `tests/test_report_export.py`, `tests/test_report_export_api.py`, `tests/test_operational_reports.py` | the three suites DR-WORK-01 recorded as unexecuted | **no** | **yes** (the 116-test batch measured includes the export API) |
| `test_denial_audit`, `test_display_admin`, `test_purge_org_assignments`, `test_tracking_tokens`, `test_queue_priority`, `test_overbooking_api`, `test_announcement_delivery_set_null`, `test_wave3_qr_workflow`, `test_wave3_queue_lifecycle` | the 240-test set already proven runnable | **no** | **yes** |
| the SQLite modules (`test_doctor_multibranch`, `test_doctor_worklist`, the three DR-SCOPE modules, `test_queue_slip`, `test_token_numbering`, `test_wave3_seat_allocation`) | already executed — **228 passed** (register §77) | n/a (throwaway file) | n/a |
| `test_seed_*`, `test_demo_dataset_scratch`, the synthetic-scenario modules | **refused** by the A-3 fail-safe harness unless aimed at a `_test` database; they seed and delete | **no** | only with the harness, and outside this package's surface |

**Cost, stated so the decision is informed:** the 240-test set took **542 s** (9 minutes) in the recorded
run, of which `test_queue_priority` + `test_overbooking_api` alone were **383 s**. The
dashboard/security/report batch was **68 s**. Latency is not a reason to skip them; the size of the
window is the Product Owner's call (**D-W3-6**).

**Nothing was run in this phase.** Executing them writes to `amsdp_test` (organisations, staff, purges),
which is a database write, and Phase 1 was explicitly forbidden any write. The recommendation is to run
them alongside the live verification in Phase 2/3.

---

## 11. The live verification data available — what Phase 2 can actually prove

Verification has to be measured against the database rather than hard-coded, so "is there data to prove
this with?" was answered before anything was promised. All read-only.

### 11.1 The principals

| Principal | `username` | Role | Doctor | Staff branch | Active `doctor_branches` |
|---|---|---|---|---|---|
| **Multi-branch doctor** | **`dr_mizanur`** | doctor | `demo-dr-006` (Dr. Mizanur Rahman) | `demo-br-001` | **`demo-br-001` (primary) + `demo-br-002`** |
| Single-branch doctor | `doctor` | doctor | `demo-dr-002` (Dr. Kamal Hossain) | `demo-br-001` | `demo-br-001` only |
| Non-doctor, single branch | `receptionist` | receptionist | — | `demo-br-001` | — |
| Organization-wide | `org_admin` | org_admin | — | `demo-br-hq` | — |
| Platform | `admin` | super_admin | — | `demo-br-hq` | — |

**`dr_mizanur` is the only multi-branch doctor in the demo tenant.** He carries every "picker offered /
switch re-issues the token / views follow the branch" assertion, and the two rows that make him so are
`demo-br-001 active primary=true` and `demo-br-002 active primary=false`.

### 11.2 The figures that distinguish the branches (measured 2026-12-03 14:27 UTC)

| Measure for `demo-dr-006` | `demo-br-001` | `demo-br-002` |
|---|---|---|
| Pending appointments (`BOOKED`/`AWAITING_CONFIRMATION`/`CONFIRMED`, today forward) | **10** | **3** |
| The same in 7 / 30 / 90-day windows | **10 / 10 / 10** | **3 / 3 / 3** |
| Date range of those pending rows | 2026-12-05 … 2026-12-08 | 2026-12-07 (all three) |
| Appointments today | 0 | 0 |
| Queue entries today | 0 | 0 |
| Schedule sessions | 0 | 0 |
| Lifetime appointments, any status | 98 | 43 |

The **10 vs 3** split is the strongest asset this deployment's verification has: one token, one doctor,
two branches, two different server-derived answers, each checkable against SQL.

Tenant-wide for the facility day **2026-12-03**: `demo-br-001` holds **24** appointments and **19** queue
rows; `demo-br-002` holds **0** and **0**; `demo-br-004` holds **6** and **4**.

### 11.3 What this data can and cannot prove — stated before the run, not after

| Phase-2 requirement | Provable live? | How, with this data |
|---|---|---|
| A single-branch doctor sees no unnecessary picker | **yes** | `doctor` → `/api/v1/me/branches` returns exactly one branch; the shell renders no picker |
| A multi-branch doctor sees only their assigned active branches | **yes** | `dr_mizanur` → exactly `demo-br-001` + `demo-br-002`, and **not** `demo-br-003`/`demo-br-004`/`demo-br-hq` |
| Switching re-issues the token correctly | **yes** | the returned token's `branch` claim is the chosen branch, and the previous token does not read the new branch |
| The new token scopes appointments/queues to the selected branch | **yes for pending, weak for "today"** | pending **10 vs 3** is dispositive; today's lists are empty in both branches, so "today" proves *equality with an empty result*, not a difference |
| Schedule views follow the branch | **weak** | `demo-dr-006` has **no** schedule sessions in either branch; only three doctors hold sessions and all are `demo-br-001`. A live schedule assertion would compare two empty results |
| An **inactive or revoked** assignment is refused | **not without a write** | every demo `doctor_branches` row is `active`. Refusal needs an `UPDATE … status='inactive'` + revert on his second row — **a database write needing its own approval** (**D-W3-5**) |
| Unknown, foreign and unassigned branches fail closed, indistinguishably | **yes** | compare the *bodies* of the 404s in §11.4 |
| The overview aggregates counts but never merges queues | **yes** | `read_only: true`, `actionable: false`, per-branch `queue` objects, `totals` = sums, **no patient field**; GET-only and writes nothing |
| Login clears a stale saved branch | **yes** | browser: save a branch, sign out, sign in, observe no stale `branch_id` is sent |
| Org-admin and non-doctor experiences unchanged | **yes** | `org_admin` keeps six permitted branches (§14 R-2) and the DR-WORK-01 figures reproduce |
| DR-SCOPE-01/02 and DR-WORK-01 regressions hold | **yes** | the DR-WORK-01 record's assertion groups are re-run against the new images |

### 11.4 The refusal cases, enumerated in advance

| Attempted switch target | Expected | Non-disclosure check |
|---|---|---|
| `demo-br-003` (exists, `active`, **not assigned** to `demo-dr-006`) | **404** | body identical to the next three |
| `907face5-2ae0-4e26-9830-81773292ecfb` (a branch row inside the demo org, also unassigned) | **404** | identical |
| a branch id belonging to another organization | **404** | identical |
| a random UUID | **404** | identical |
| `""` (blank) | **422** | validation, not a disclosure |
| `demo-br-002` for `receptionist` (non-doctor, single branch) | **404** | Q-3 is deferred: non-doctors gain no second branch |
| `demo-br-002` for an unassigned doctor | **404** | — |

---

## 12. The exact deployment scope — eleven gated steps, none of them run

Each step names whether it changes the host, so authorisation can be given at the right granularity.

| # | Step | Changes | Authorised by |
|---|---|---|---|
| 1 | **Bundle** on Windows: `git bundle create` for `f8211e0..hackathon-mvp`, then `git bundle verify` | nothing on the host | D-W3-1 |
| 2 | `scp` the bundle to the host `/tmp` | one temporary file | D-W3-1 |
| 3 | **Preserve then merge**: re-hash the five owner artefacts, `git fetch <bundle> hackathon-mvp`, `git rev-parse FETCH_HEAD` = `919d96d`, `git merge --ff-only FETCH_HEAD` | the host **repository** (fast-forward, 18 paths, no history rewrite) | D-W3-1 |
| 4 | Confirm `HEAD` = `919d96d`, `git status --porcelain` shows only the untracked artefacts, re-hash them | read-only | — |
| 5 | **Backup**: `_tools/pg_backup.sh /home/shomonrobie/amsdp-backups`, then `gzip -t` and `sha256sum` | a new file under `backups/` only | D-W3-3 |
| 6 | **Prove no migration**: `alembic current` = `c9a2f4b8d1e7`, then `alembic upgrade head` **must print nothing** | nothing, if it is a no-op; **stop and report** if it prints a revision | D-W3-1 |
| 7 | **Arm rollback**: `docker tag amsdp-<svc>:latest amsdp-<svc>:pre-drwork03` for the nine application services, and verify each id equals the running `:latest` | image metadata only | D-W3-1 |
| 8 | **Rebuild**: `_tools/amsdp_rebuild.sh --all` (build nine, `up -d --no-deps` nine, wait for `/health/ready`, its own verify pass), then re-read the seven markers of §6 as the **deployed-code proof** | nine containers recreated; `db` untouched | D-W3-2 |
| 9 | **Live API verification** (§11) with real principals: `/me/branches` per role, switch, token claim, branch-scoped reads (**10 vs 3**), the §11.4 refusals with body comparison, the overview payload, the DR-WORK-01/DR-SCOPE regressions | appends `session.branch.switched` and `request.denied` audit rows — nothing else | D-W3-4, D-W3-5 |
| 10 | **Live browser verification**: picker absence/presence, switch, `/branch-overview` read-only, login clears the saved branch, org-admin unchanged | same audit-only writes | D-W3-4 |
| 11 | **Record**: no-change proof, audit delta itemised, logs (no traceback, no migration/seed activity), restart counts; register + Docs Index + a companion verification record | repository only | D-W3-1 |

### 12.1 Explicitly **out of scope** — these will not be done by any of the above

* No migration, no `downgrade`, no `--reset`, no `DROP`, no schema change (none exists).
* No seed, no `--refresh-identity`, no dataset change, no new account, no password change.
* No `.env` change; the file is read only if a step needs an existing value, and nothing in this
  deployment does.
* No `db` rebuild, restart, recreate or tag; no `compose down`; no volume removal.
* No `docker-compose.yml` or `docker-compose.demo.yml` edit.
* No change to the PostgreSQL exposure decision (PO-10) — the published `5433:5432` binding is left as it
  is, and this assessment did not touch it.
* No audit row deleted, rewritten or "tidied".
* No non-doctor multi-branch support (**Q-3**), no branch-switch *reason* policy (**O-DRW03-1**), no
  travel/cross-branch conflict rules (**Q-5**) — all three need separate decisions.
* No destructive suite against `amsdp`; the test-database work of §10 is `amsdp_test` only.
* Nothing **ACCEPTED**: acceptance is the Product Owner's act.

---

## 13. Decisions required before anything runs

| ID | Question | Why it cannot be assumed | If refused |
|---|---|---|---|
| **D-W3-1** | **Authorise the deployment and its window** — bundle, merge, backup, tags, nine rebuilds, verification. Suggest **20–30 minutes** (DR-WORK-01 ran 16 minutes end to end; this adds branch switching and an overview page to the browser pass) | It changes the running system | Nothing on the host changes; the package stays published and undeployed |
| **D-W3-2** | **Nine application images (all eight backends + frontend) rather than a narrower set?** Recommended: **yes** — `common/auth.py` and `common/branch_scope.py` are shared code (§5) | It is more rebuild time than the three changed services strictly need | A partial rebuild would leave five services on the old authorisation path — **not recommended**; I would rather not run it at all than describe that as deployed |
| **D-W3-3** | **Take a fresh backup although nothing writes?** Recommended: **yes**, and verify it (`gzip -t`, sha256) | It costs minutes and disk, and the package performs no database write | Proceed without one; the rollback story does not change, because rollback is by image tag |
| **D-W3-4** | **Verification depth: API only, or API + browser?** Recommended: **both** | The picker, the login-clears-branch rule and the read-only overview are *browser* behaviours; an API-only run cannot see them | API-only proves the server contract and the refusals, but not the picker's visibility logic |
| **D-W3-5** | **How to prove "an inactive or revoked assignment is refused" live?** (a) accept the shipped tests plus the unassigned/foreign/unknown 404s; (b) authorise **one scoped `UPDATE doctor_branches SET status='inactive'`** on `demo-dr-006`'s `demo-br-002` row, verify the refusal, restore it to `active`; (c) defer it | Every demo assignment is `active`, so a live inactive-assignment refusal needs a **database write** (`.clinerules` §13.5) | Pick (a) or (c): the behaviour stays TESTED (SQLite) and **not VERIFIED live**, and the record will say exactly that |
| **D-W3-6** | **May the PostgreSQL-backed suites of §10 run against `amsdp_test` during the session?** (~70 s for the dashboard/security/report batch; the whole 240-test set is ~9 min) | Executing them writes to the *test* database — never to `amsdp` | They stay **unexecuted** and are reported as unexecuted, never as passing |

---

## 14. Risks and blockers

| ID | Risk | Severity / handling |
|---|---|---|
| **B-1** | The host cannot fetch from GitHub (exit 128) | **Managed**: bundle transport, used three times before. Not a blocker |
| **B-2** | `git status -sb` will show `[ahead N]` after the merge | **Cosmetic**: a stale remote-tracking ref; recorded rather than "fixed" |
| **B-3** | `_tools/amsdp_rebuild.sh --check` is blind to merged commits and would propose nothing | **Managed**: the deployment uses `--all` (§5) |
| **R-1** | Frontend and backends must roll back **together** — the new page calls routes only the new images serve | Stated in §9; the rollback command names the paired services |
| **R-2** | The demo organization holds **six** branch rows, including `907face5-2ae0-4e26-9830-81773292ecfb` ("Uttara Branch", code `BR_UPH-003`) beside `demo-br-003` ("Uttara Branch", `BR-UPH-003`). An `org_admin`'s permitted set is **all** branches of the organization, so the overview will show six rows, one a test-created duplicate | **Disclosed, not fixed**: it is data in the demo tenant, not a DR-WORK-03 defect, and cleaning it is a database write nobody has approved. Verification expects six and names the sixth |
| **R-3** | Live data is thin for a multi-branch doctor: no appointments or queue rows **today** in either of his branches, and **no schedule sessions at all** | **Disclosed in §11.3**: pending **10 vs 3** carries the branch-scoping proof; "today" and "schedule" assertions will be equality-with-empty, and the record will say so instead of implying a rich board |
| **R-4** | Only one multi-branch doctor exists; if his `demo-br-002` assignment changes before the run, the picker has no subject | Checked again at run time — §12 step 9 reads it from the database, never from this document |
| **R-5** | Verification appends audit rows (`session.branch.switched`, `request.denied`) | **Expected and required**: denials are recorded, switches audited. The record itemises them; audit is append-only and nothing will be deleted |
| **R-6** | A branch switch re-issues a token; a harness that mishandles tokens could "prove" scoping that is not real | Mitigated by design: every figure is compared with SQL, and the **old** token is deliberately re-used in one assertion to show it no longer reads the new branch |

**No blocker prevents deployment.** The only items that genuinely need a further decision are the live
inactive-assignment refusal (**D-W3-5**) and the test-database run (**D-W3-6**).

---

## 15. Verdict

**SAFE TO DEPLOY**, against six decisions (**D-W3-1 … D-W3-6**), in the exact scope of §12: one bundle,
one fast-forward, one backup, nine rebuilt application images, `db` untouched, no migration, no seed, no
`.env` change, rollback armed by image tag before the build and expected to go unused.

**Nothing has been deployed, migrated, seeded or restarted.** The host remains at `f8211e0` with ten
healthy containers, `alembic_version c9a2f4b8d1e7`, and the owner's five artefacts byte-identical to
their DR-WORK-01 values.

---

## 16. What this assessment does not claim

* It does not claim DR-WORK-03 is **deployed** — it is not. The host runs the DR-WORK-01 images.
* It does not claim the new code is **live**. What is proven here is the opposite: the running images
  carry **none** of it (§6).
* It does not claim anything is **VERIFIED**: no live API call and no browser session was made, and none
  is implied. **Nothing is ACCEPTED** — that is the Product Owner's act.
* It does not run, and does not report the result of, any test suite. The figures in §10 are the
  *capability* recorded by `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`,
  not a run performed now; register §77's 228-passing result is quoted, not re-executed.
* It does not promise that a live run will be as clean as §11 hopes: §11.3 marks each requirement
  **yes / weak / not without a write** *before* the run, precisely so a thin result cannot later be
  dressed up as a strong one.
* It does not change, migrate, seed, restart or reconfigure anything on the host, and it wrote no row.
* It does not resolve **O-DRW03-1**, **Q-3**, **Q-5** or the non-doctor stale-claim limitation; those
  stay open and are carried forward.
* It does not address the PostgreSQL exposure decision (**PO-10**) or the test-harness gates
  (**F-1…F-7**); both remain open elsewhere.

---

## 17. Governance and skill compliance (`.clinerules` §6)

**Domains routed (`.clinerules` §4):** Docker/deployment/infrastructure; database schema and migrations
(the "no migration" determination); multi-tenant data and branch isolation; authentication and
authorisation; audit and data integrity; documentation reading and placement.

**Documents read and applied this session:** `.clinerules` (§2 routing, §3 non-negotiables, §4 table, §7
evidence, §9 execution boundaries, §11 placement, §12 reading, §13 environment, §14 publication);
`docs/governance/AMSDP_Docs_Index_V1.0.md` (§12 step 3 — read first); the **DR-WORK-03 decision brief**
in full (§1–§9, including the approval and the Q-1…Q-5 reconciliation);
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§77** (the package being readied) and **§76**
(the DR-WORK-01 precedent); `docs/deployment/AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md`
and `…DR_SCOPE_02…` (procedure and record shape); `docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md`
(transport and defect classes D-P1…D-P7); `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`
(§10); `docker-compose.yml`, `frontend/next.config.js`, `backend/appointment/worklist.py`,
`_tools/amsdp_rebuild.sh`, `_tools/amsdp_test_db_env.ps1`; and the environment rules of §13 with the
runbook's Amendment A-1.

**Skills.** The §5 registry records **no installed skill packages** in this workspace, re-checked: no
`.clinerules/skills/`, no `.claude/skills/`, no repository `skills/`. **No skill was used and none is
claimed**; the work used the governance documents and the project's own tooling.

| Non-negotiable (§3) | How this phase obeyed it |
|---|---|
| No secret exposed | No credential, token, JWT, DSN or `.env` value was printed, written to a file or quoted here. No step of this deployment needs the password |
| The UI is never the boundary; the server decides | The permitted set is computed server-side by `common/branch_scope.py`; §11.4 checks that no client-supplied branch is accepted outside it |
| Cross-tenant/cross-branch fails closed with **404** | The refusal matrix is written down in advance (§11.4), with a body-comparison requirement |
| Tenant key stays `organization_id` | No schema change; no second tenant column |
| Audit append-only; denials recorded | The only writes this deployment can cause are audit rows; §12 says they are itemised and left in place |
| Forward-only, idempotent migrations | None is written or run; `alembic upgrade head` appears only to prove it is a no-op |
| Never claim an unverified capability | §16 states what is not claimed; §11.3 pre-declares which assertions will be weak |
| Database safety (§13.5) | Phase 1 performed **no write of any kind** — no create, migrate, seed, reset, drop, and no test suite against `amsdp`. Every query was a `SELECT` |
| No destructive Git (§9, §14.2) | The planned host merge is `--ff-only`; nothing on the workstation was staged, reverted or rewritten in this phase |
| Documentation placement (§11) | Written to the existing `docs/deployment/` subfolder; no new folder, no file moved, renamed or deleted, so no migration-manifest entry is required |

**Deviations in this phase:** none in the product. One in the *record*: register §77's **D-W3-4** is
corrected in §10 — the environment changed after it was written (a dedicated test database and a safe
instrument now exist), so "cannot run in this environment" is no longer true. The correction is stated
where the claim was made rather than silently ignored.

---

## 18. Where this is recorded

| Artefact | Location |
|---|---|
| This assessment | `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` |
| The package being readied | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§77**; this assessment adds **§78** |
| The decision and its approval | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` **§9** |
| Documentation index | `docs/governance/AMSDP_Docs_Index_V1.0.md` — a `deployment/` row and **Revision 120** |
| The precedent this follows | `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` and its execution record |
| Raw evidence (this session, not committed) | the read-only `ssh` probe output quoted in §2–§11; no file was created on the host |
