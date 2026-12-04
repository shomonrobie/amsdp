# AMSDP — O-DRW03-2 Deployment Readiness Assessment V1.0

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-04 |
| **Work package** | O-DRW03-2 — organization-wide dashboard for `org_admin` (org-wide default, optional branch selector, labelled active scope, server-side tenant boundary), plus the **D-W3-F1** and **D-W3-F2** corrections |
| **Target commit** | `70a931c3c8acc480ed868f1404be38a0d638b4df` (= `origin/hackathon-mvp` = the workstation's `HEAD`) |
| **Host** | Ubuntu development/demo host `192.168.68.108`, repository of record `/home/shomonrobie/amsdp` |
| **Host at assessment time** | `99d13abd6346c25849aa70629c2c80f5b413974c` — the DR-WORK-03 deployment tip |
| **Status** | **ASSESSMENT ONLY. Nothing was deployed, restarted, rebuilt, migrated, seeded or written.** Every host command in this phase was read-only (`git rev-parse`, `git status`, `git log`, `docker compose ps`, `docker images`, `docker inspect`, `docker compose exec … grep` and `psql SELECT`, `sha256sum`, `stat`, `curl -o /dev/null`) |
| **Verdict** | **SAFE TO DEPLOY**, subject to the five decisions in §12. **Two application images** need rebuilding (`appointment`, `frontend`) — not nine; §5 gives the import-closure proof for that difference from the previous two deployments. `db` must not be touched; there is no migration to run |
| **Approval needed before execution** | **D-O32-1 … D-O32-5** (§12) |

---

## 1. Purpose and status

O-DRW03-2 is **IMPLEMENTED and TESTED**, published at `70a931c`, and **not deployed**: the host still runs the
DR-WORK-03 images built from `99d13ab` (register §80). This assessment answers one question without changing
anything:

> **What exactly would deploying O-DRW03-2 do to that host, what could go wrong, and what may I not do
> without the Product Owner's word?**

It follows the same non-destructive phase that preceded DR-SCOPE-02, DR-WORK-01 and DR-WORK-03, and it stops
where they stopped: at the point of authorisation. **Nothing here is DEPLOYED, VERIFIED or ACCEPTED** — those
are separate acts (`.clinerules` §7).

The eight readiness questions the Product Owner set are answered in §3–§10 and collected in §11.

---

## 2. What is being deployed

Code, tests and documentation. The change set `99d13ab..70a931c` is **6 commits**, of which **two** carry
executable change:

| Commit | Kind | Content |
|---|---|---|
| `0345f7b` | documentation | the DR-WORK-03 deployment and live-verification record (never reached the host) |
| `fe98e69` | documentation | the publication note for `0345f7b` |
| **`5a91f37`** | **code + tests** | backend: org-wide scope, the tenant boundary on a named branch, the published `scope` key, the D-W3-F1 assertion, the new 511-line test module — 7 files, +646/−20 |
| **`aab761d`** | **code + tests** | frontend: `defaultBranchScope` / `scopeOptions` / `scopeSummary`, the organization-wide default, the gated selector, the `dashboard-scope` line, two i18n keys, the new 206-line test module — 4 files, +321/−5 |
| `e207d59` | documentation | the implementation record, the decision brief §10, the readiness §6.1, the deployment record §17, register §80, roadmap A-10, the Docs Index |
| `70a931c` | documentation | the publication note for `e207d59` |

**18 paths** differ between the host's tip and the target (`git diff --stat 99d13ab..70a931c` →
**18 files changed, 2,417 insertions(+), 27 deletions(−)**):

| Kind | Paths |
|---|---|
| Backend (code) | `backend/common/branch_scope.py`, `backend/appointment/appt_filters.py`, `backend/appointment/dashboard.py`, `backend/appointment/worklist.py`, `backend/appointment/main.py` |
| Backend (tests) | `backend/tests/test_dashboard.py`, `backend/tests/test_dashboard_org_scope.py` (**new**) |
| Frontend (code) | `frontend/pages/dashboard.js`, `frontend/lib/dashboard.js`, `frontend/lib/i18n.js` |
| Frontend (tests) | `frontend/tests/dashboard-org-scope.test.mjs` (**new**) |
| Documentation | the decision brief, the readiness assessment §6.1, the deployment record §17, the Docs Index, the new implementation record, the roadmap Appendix M (A-10), register §80 |

**Nothing else moves.** Verified by name, not assumed — `git diff --name-only 99d13ab..70a931c` filtered for
`alembic|docker-compose|next.config|seed|_tools|requirements|.env` returns **no path**:

* no Alembic revision, so no schema change and no migration to run (§7);
* no `docker-compose.yml` change, so no port, service, healthcheck or volume change;
* no `frontend/next.config.js` change — the routes the dashboard calls are **already proxied by the deployed
  image** (read in this session: `/api/v1/dashboard/:path*` → appointment `:8005`,
  `/api/v1/worklist/:path*` → appointment `:8005`, `/api/v1/me/:path*` → organization `:8001`);
* no `.env` key and no dependency change: the frontend diff adds no `process.env` reference and the backend
  diff adds no `os.environ` / `os.getenv` read, so **no environment variable is required** and the host `.env`
  is read-only for this deployment;
* no seed script, so no dataset change, no new account and no password change.

---

## 3. Git — three checkouts, and the transport that is not `git pull`

| Where | Revision | Working tree | Evidence |
|---|---|---|---|
| Windows workstation `E:\amsdp` | `70a931c3c8acc480ed868f1404be38a0d638b4df` | **clean** (`git status --porcelain` empty) | read this session |
| `origin/hackathon-mvp` (the truth) | `70a931c3c8acc480ed868f1404be38a0d638b4df` | — | `git ls-remote origin hackathon-mvp` |
| Ubuntu host `/home/shomonrobie/amsdp` | `99d13abd6346c25849aa70629c2c80f5b413974c` | **0 tracked changes**; 3 untracked entries (§4) | `git rev-parse HEAD`, `git status --porcelain` |

The host is **6 commits behind**. The fast-forward is provable: the host's tip is an ancestor of the target
(a linear branch, no merge commit in the range), and **no incoming path collides with any untracked host file**
(§4).

**B-1 — the host still cannot fetch from GitHub** (remote `git@github.com:…`, no accepted key). **Not a
blocker:** the transport of record is **git bundle → `scp` → `fetch` → `merge --ff-only`**, used four times on
this host and verified each time. `git pull` must not be attempted.

**B-2 — the host's remote-tracking ref is stale.** `git status -sb` reports `## hackathon-mvp...origin/
hackathon-mvp [ahead 95]` now; after the merge it will read `[ahead 101]`. That is a stale local ref, not
divergence: the workstation and `git ls-remote` are the authority. Recorded, not "fixed" — rewriting refs is
not authorised.

---

## 4. Host working tree and the owner's artefacts — preserved, and provably unchanged

The host carries **one untracked directory and two untracked documents** (five files). They are the owner's,
they are not mine, and none of them is in the incoming change set:

| Path | SHA-256 (this session) | Identical to the DR-WORK-01 / DR-WORK-03 record? |
|---|---|---|
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` | **yes** |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` | **yes** |
| `docs/qwaiting/qmatic_onboarding` | `e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-1.png` | `6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-2.png` | `49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2` | **yes** |

All five hashes equal the values recorded in the DR-WORK-01 record §3.1 and re-verified by DR-WORK-03 §2.1, so
they are unchanged since 2026-12-03. **No incoming path is any of them**, so a fast-forward cannot overwrite
them; they are re-hashed after the merge and again at the end of the run.

Two further host-side artefacts are not in Git and must stay that way: `.env` (gitignored, **312 bytes**, mtime
`2026-12-03 00:32:40 +0600` — untouched by this phase, **read-only** for this deployment because no key
changes) and `backups/` (gitignored, §9).

---

## 5. Services affected, and the smallest import-closed set — **two images, not nine**

This is the one place where this deployment differs in kind from DR-SCOPE-02, DR-WORK-01 and DR-WORK-03, and
the difference is **proved**, not asserted.

**What changed, and who imports it.** `backend/common/branch_scope.py` gains two functions
(`branch_in_organization`, `require_organization_branch`) and the diff is **purely additive: 42 insertions,
0 deletions** (`git diff --numstat 99d13ab..70a931c -- backend/common/branch_scope.py` → `42  0`). Nothing that
already imported this module changes behaviour, because nothing that already existed in it changed.

Every importer of `common.branch_scope` in the tree (searched, not remembered):

| Importer | What it imports | Changed by this package? |
|---|---|---|
| `backend/appointment/appt_filters.py` | `require_organization_branch` (**new**) and the pre-existing names | **yes** — the new helper is called at three sites, and `scoped_branch_id` / `apply_branch_scope` gained the optional `session` |
| `backend/appointment/worklist.py` | `scope_kind` (**new**), `scoped_branch_id` | **yes** |
| `backend/common/auth.py` | pre-existing names (`MULTI_BRANCH_ROLES`, `branch_permitted`, …) | **no** — the file is not in the change set |
| `backend/identity/main.py` | pre-existing names | **no** |
| `backend/organization/main.py` | pre-existing names | **no** |

| Change | Image(s) that carry it | Why |
|---|---|---|
| `backend/appointment/{appt_filters,dashboard,worklist,main}.py` | **`appointment`** | the service's own modules — the scope decision, the published `scope` key and the four routes that use them |
| `backend/common/branch_scope.py` (two new functions) | **`appointment`** | `appointment/Dockerfile` runs `COPY common/ ./common/`, so the new helper ships with the rebuild that calls it |
| `frontend/pages/dashboard.js`, `frontend/lib/dashboard.js`, `frontend/lib/i18n.js` | **`frontend`** | the organization-wide default, the gated selector, the scope line, two i18n keys |

**Conclusion: the smallest import-closed set is `appointment` + `frontend`.** Both images are rebuilt from the
same tree that serves them; neither needs the other's code; and no other service's behaviour can change, because
no other service imports either new helper or any altered line.

**Why DR-WORK-03 needed nine and this needs two — the distinction matters.** DR-WORK-03 changed
`backend/common/auth.py`, which **every** backend imports and executes on every request, so the shared behaviour
moved and all eight backends had to move with it. Here the shared file gained two functions that only one
service calls; the shared *behaviour* did not move at all. Applying the earlier rule mechanically would rebuild
seven images to redeploy byte-identical code.

**The residual, stated because it is real.** After this deployment the other seven backends still carry an older
copy of `common/branch_scope.py` — the same file minus two functions **that nothing in them references**. That is
harmless today and becomes a defect only if a later package imports those helpers from one of those services; the
standing rule is therefore: *whoever first imports a new shared helper from another service rebuilds that
service in the same package.* It is recorded as **D-O32-2** so the owner can choose uniformity over minimality if
preferred (`_tools/amsdp_rebuild.sh --all` remains the one-command alternative).

**B-3 — `_tools/amsdp_rebuild.sh --check` will under-report.** It detects services from *uncommitted* changes
(`git status --porcelain`, `git diff --name-only HEAD`), so **after** a clean fast-forward it sees nothing and
proposes nothing — it would report "Nothing changed" here. The deployment therefore names its targets
explicitly: `_tools/amsdp_rebuild.sh appointment frontend` (the script accepts explicit service names and runs
`build` then `up -d --no-deps` on exactly those; read in this session).

---

## 6. Proof that the running images carry **none** of this code

A healthy container proves nothing about which code it runs. These probes were read **inside the running
containers**, before anything was touched:

| # | Marker (in the running image) | Reading | Meaning |
|---|---|---|---|
| 1 | `appointment` `grep -c branch_in_organization /app/common/branch_scope.py` | **0** | the new helper exists in no image |
| 2 | `appointment` `grep -c require_organization_branch /app/common/branch_scope.py` | **0** | same, second marker |
| 3 | `appointment` `grep -c scope_kind /app/appt_filters.py` | **0** | the scope decision and its published kind are absent |
| 4 | `appointment` `grep -c scope_kind /app/dashboard.py` | **0** | `/dashboard/today` does not publish `scope` |
| 5 | `appointment` `grep -c scope_kind /app/worklist.py` | **0** | `/worklist/{day,upcoming}` do not publish `scope` |
| 6 | `frontend` files naming `dashboard-scope` under `/app/.next` | **0** | the scope line was never built |
| 7 | `frontend` files naming `defaultBranchScope` under `/app/.next` | **0** | the organization-wide default was never built |
| 8 | `identity` `grep -c branch_in_organization /app/common/branch_scope.py` | **0** | the shared copy in a *not-to-be-rebuilt* backend is the old one, exactly as §5 predicts |

**No HTTP probe was used in this phase.** An unauthenticated call to a route that exists would append
`request.denied` rows to the append-only audit trail, and Phase 1 must write nothing (`.clinerules` §3, §13.5).

### 6.1 The markers are validated against both revisions before they are trusted (the D-W3-F2 rule)

D-W3-F2 (readiness §6.1 of the DR-WORK-03 assessment) taught the rule: **a marker that reads the same before and
after measures nothing.** Every marker above was therefore measured on the two repository trees first — the
deployed tip and the candidate — with the same count semantics:

| File | Marker | `99d13ab` (deployed) | `70a931c` (candidate) | Discriminates? |
|---|---|---|---|---|
| `backend/common/branch_scope.py` | `branch_in_organization` | **0** | **2** | yes |
| `backend/common/branch_scope.py` | `require_organization_branch` | **0** | **1** | yes |
| `backend/appointment/appt_filters.py` | `scope_kind` | **0** | **1** | yes |
| `backend/appointment/dashboard.py` | `scope_kind` | **0** | **3** | yes |
| `backend/appointment/worklist.py` | `scope_kind` | **0** | **4** | yes |
| `frontend/pages/dashboard.js` | `dashboard-scope` | **0** | **1** | yes |
| `frontend/lib/dashboard.js` | `defaultBranchScope` | **0** | **1** | yes |
| `frontend/pages/dashboard.js` | `scopeOptions` | **0** | **3** | yes |
| `backend/appointment/worklist.py` | `permitted_branches` (**control**) | **3** | **3** | no — and that is correct |
| `backend/common/branch_scope.py` | `branch_permitted` (**control**) | **1** | **1** | no — and that is correct |

The last two rows are **controls, not markers**: they are DR-WORK-03's own marker 6 and the pre-existing helper,
and their equality proves the grep is reading the file I think it is reading (a marker that reads 0 because the
path is wrong would otherwise look like a successful "absent"). The in-container readings of §6 (all 0) agree
with the `99d13ab` column; after the rebuild they must agree with the `70a931c` column instead.

**Expected post-rebuild readings** (the same probes, §11 step 9): 1 → 2, 2 → 1, 3 → 1, 4 → 3, 5 → 4, 6 → ≥1
file, 7 → ≥1 file, and marker 8 → **0, unchanged**, because `identity` is deliberately **not** rebuilt (§5). If
marker 8 flips, a service I did not name was rebuilt, which is itself a finding.

---

## 7. No migration — the determination and the read-only baseline

| Fact | Value | How |
|---|---|---|
| Repository migration head (workstation, `backend/`) | **`c9a2f4b8d1e7`** | `python -m alembic heads` |
| Live `amsdp.alembic_version` | **`c9a2f4b8d1e7`** | `select version_num from alembic_version` in the container |
| Alembic files in the change set `99d13ab..70a931c` | **none** | `git diff --name-only` — no path under `backend/alembic/` |
| Schema objects added or altered | **none** | the boundary is a `SELECT` on `branches` / `doctor_branches`; no column, table, index or constraint is touched |

**`alembic upgrade head` cannot be run on this host and will not be attempted.** There is no Alembic runtime on
the host or inside these images — the DR-WORK-03 deployment record §5 established that (no `.venv/bin/alembic`;
`python3 -m alembic` fails; `import alembic` resolves to the repository's `backend/alembic/` directory; the
images contain no `alembic` module). The equivalent-or-stronger evidence used instead, exactly as then: the
revision is read **before** and **after** the rebuild, the incoming range touches **zero** Alembic paths, and the
rebuilt containers' logs are searched for migration or seed activity (§11 step 11).

Whole-database baseline taken in this phase, to be re-read after the rebuild as the no-change proof:

```
alembic_version   c9a2f4b8d1e7
organizations  421    branches  268    staff_users  1,748    doctor_branches  15
appointments 2,384    queue_entries  51    audit_events  20,828
```

`audit_events` is **20,828** — six above the 20,822 the DR-WORK-03 record ended on, which is ordinary
post-deployment activity, not mine: this phase issued no request that could be denied. It is recorded because
audit is append-only and a later reader deserves the true starting figure.

---

## 8. Current health, revision and container identity

| Check | Reading |
|---|---|
| `docker compose -p amsdp ps` | **10/10 `Up … (healthy)`** — `db`, eight backends, `frontend`; nine application containers `Up 20 hours`, `db` `Up 26 hours` |
| `GET :8110…8117/health` | **8 of 8 → 200** |
| `GET :8115/health/ready` | **200** |
| `GET :3100/` (frontend) | **200** (the frontend has no `/health` route; its compose probe is the page) |
| Restart counts | **0** on all ten containers |
| `db` container | healthy, restarts **0**, `StartedAt 2026-12-03T09:01:15.840086713Z` — identical to the DR-WORK-03 record's value, so it has not been recreated |
| Published ports | `5433` db · `8110–8117` backends · `3100` frontend |
| Running application images | `appointment 5b5d472570eb`, `audit 86ceab11689b`, `doctor dc1f2a173117`, `frontend 4338b9355c4b`, `identity e76ffbeb1f58`, `organization a918af74069e`, `patient 31c231ced222`, `queuing 07955c3f1a01`, `scheduling 4585955d1d01` — the nine ids the DR-WORK-03 record §6 recorded **after** that rebuild |
| Disk | `/` 938 G, **457 G free (49 % used)** — ample for a backend image (≈ 270–305 MB) and a frontend image (≈ 1.6 GB) |
| Project | `amsdp` (the development stack); the isolated `amsdp_demo` stack is **not** running, so `_tools/amsdp_rebuild.sh`'s port-conflict guard passes |

---

## 9. Rollback — armed today, and what will be armed before the build

Rollback on this host is **by image tag**, not by Git checkout: the source is baked into the images and no code
is bind-mounted. Three levels are already armed and stay in place: `pre-drwork01`, `pre-drscope02` and
`pre-drwork03` for all nine services, plus `pre-f5a` / `post-seq4` / `pre-a6b` where they exist (`docker images`
read in this session).

The images **running now** are the exact rollback point for this deployment, and only two of them can change:

| Service | running `:latest` (this session) | tag to arm before the build |
|---|---|---|
| appointment | `5b5d472570eb` | `amsdp-appointment:pre-odrw032` |
| frontend | `4338b9355c4b` | `amsdp-frontend:pre-odrw032` |

**Rollback, if needed:** `docker tag amsdp-<svc>:pre-odrw032 amsdp-<svc>:latest` then
`docker compose -p amsdp up -d --no-deps <svc>`, for **both** services together — the new page calls routes only
the new `appointment` image serves (**R-1**). `db` is never tagged, because it is never rebuilt.

**Data rollback: not applicable and not offered.** This deployment writes no row: no migration, no table, no
seed. The only rows it can add are the audit records the product itself writes when a refusal happens during
verification (**R-5**), and those are append-only by rule (`.clinerules` §3). A backup is still taken (§11 step 5)
because the Product Owner's instruction asks for one and because it costs minutes.

**The backup already on the host is verified and current enough to describe, not to restore from:**
`/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-205530.sql.gz`, **1,785,942 B**, `sha256`
`9b1b0c22d69b2d5733dff4e81bc211d48c067635a853ee175a50031ce98573fb` — re-hashed this session, equal to the
DR-WORK-03 record §4.1. A **fresh** backup will be taken in the window (D-O32-3) rather than deploying on a
day-old one.

---

## 10. The live verification data available — what Phase 2 can actually prove

Verification must be measured against the database rather than hard-coded, so "is there data to prove this
with?" was answered **before** anything was promised. All read-only, all taken today.

### 10.1 The principals (read from `staff_users`, 2026-12-04)

| Principal | `username` | Role | Staff branch |
|---|---|---|---|
| Organization-wide | **`org_admin`** | org_admin | `demo-br-hq` |
| Platform | `admin` | super_admin | `demo-br-hq` |
| Non-doctor, single branch | `receptionist` | receptionist | `demo-br-001` |
| Single-branch doctor | `doctor` | doctor | `demo-br-001` |
| Multi-branch doctor | `dr_mizanur` | doctor | `demo-br-001` (+ `demo-br-002` active, DR-WORK-03 §2) |

### 10.2 The branches of the demo organization (`demo-org-001`) — **six rows**

| Branch id | Code | Status |
|---|---|---|
| `demo-br-001` | BR-UPH-001 | active |
| `demo-br-002` | BR-UPH-002 | active |
| `demo-br-003` | BR-UPH-003 | active |
| `demo-br-004` | BR-UPH-004 | active |
| `demo-br-hq` | BR-UPH-HQ | active |
| `907face5-2ae0-4e26-9830-81773292ecfb` | BR_UPH-003 | active — **the duplicate Uttara row, R-2, still present** |

An `org_admin`'s selector must therefore offer **"all branches" + six names**, and the scope line must read
"Organization · 6 branches". The duplicate is **disclosed, not cleaned**: removing it is a database write nobody
has approved.

### 10.3 The figures that make the scope check discriminating — facility day **2026-12-04**

| Measure (all `demo-org-001`) | Value | How |
|---|---|---|
| Appointments **today**, `demo-br-003` | **6** | `select branch_id, count(*) … where appointment_date = current_date group by 1` |
| Appointments **today**, `demo-br-001` | **5** | same |
| Appointments **today**, `demo-br-004` | **2** | same |
| Appointments **today**, organization-wide | **13** = 6 + 5 + 2 | the same query without a branch filter — **the additive check is available** |
| Appointments **today**, `demo-br-002` / `demo-br-hq` / the duplicate | **0 / 0 / 0** | the same query — a zero that must stay zero |
| Appointments **from today forward**, organization-wide | **140** | `where appointment_date >= current_date` |
| Queue entries **today**, any branch | **0** | `select count(*) from queue_entries where date = current_date` |
| Latest appointment date in the tenant | 2026-12-10 | `select max(appointment_date)` |

**The 6 / 5 / 2 / 13 split is the strongest asset this deployment's verification has:** one principal, one day,
three non-zero branches whose parts provably sum to the organization total, each checkable against SQL. That is
exactly the assertion the Product Owner asked for ("all-branches figures match the sum of branch figures where the
metrics are additive") and it can be made on real data rather than on an empty board.

### 10.4 What this data can and cannot prove — stated before the run, not after

| Phase-2 requirement | Provable live? | How, with this data |
|---|---|---|
| `org_admin` defaults to organization-wide scope | **yes** | `GET /api/v1/dashboard/today` with no `branch_id` → `scope: "organization"`, `scoped_branch_id: ""`, totals summing to 13; the selector renders "all branches" preselected |
| Branch selection changes the figures | **yes** | `branch_id=demo-br-003` → 6, `demo-br-001` → 5, `demo-br-004` → 2, `demo-br-002` → 0, each with `scope: "branch"` |
| All-branches = sum of branches (additive metrics) | **yes** | 13 = 6 + 5 + 2, measured by SQL in the same session; non-additive figures (`waiting`, `completed`) are asserted for consistency, never summed |
| Lists and work-lists follow the chosen scope | **yes** | `/worklist/day?branch_id=…` and `/worklist/upcoming?branch_id=…` return the same branch's rows; the 140-row organization total is the widest window |
| The scope label identifies the effective server scope | **yes** | the label is read from the payload's `scoped_branch_id`; a deliberately stale client branch must not change it (asserted in the shipped frontend test, re-checked in the browser) |
| A foreign or unknown branch fails closed | **yes** | `404` whose body is **byte-identical** to the unknown-branch `404`, on `/dashboard/today`, `/dashboard/period`, `/dashboard/audit`, `/worklist/day`, `/worklist/upcoming` — 420 other organizations exist to draw a foreign id from at run time |
| Doctors keep their picker and branch queues | **yes** | `dr_mizanur` still offered exactly `demo-br-001` + `demo-br-002`; `doctor` still offered none; the DR-WORK-03 pending figures are re-measured at run time, never copied |
| Branch admins stay confined | **yes** | `receptionist` naming `demo-br-002` → `404`; naming none → narrowed to `demo-br-001` server-side |
| Receptionist / assistant workflows unchanged | **yes** | the same day returns the same branch-scoped figures for `demo-br-001` as the DR-WORK-03 run (5 today, 0 in queue) |
| DR-SCOPE-01 / DR-SCOPE-02 / DR-WORK-01 regressions hold | **yes** | the recorded assertion groups re-run against the new images |
| Queue-summary behaviour today | **weak** | there are **zero queue entries today in every branch**, so the queue panels prove equality-with-zero only; the discriminating queue proof stays DR-WORK-03's, and this package has not re-created that population |
| An inactive/revoked doctor assignment is refused | **not without a write** | every demo `doctor_branches` row is `active`; proving it live needs an `UPDATE` + revert — **D-W3-5 remainder** stays TESTED, not VERIFIED |
| Anything about scale, concurrency or load | **no** | one host, one organization, small data |

**Data drift is a real risk, not a footnote (R-4):** the figures above were measured on 2026-12-04 for the
facility day 2026-12-04. The verification window re-reads every figure from SQL immediately before asserting it
and compares API-to-SQL on the *same* read — never to a number copied from this document.

---

## 11. The exact deployment scope — twelve gated steps, none of them run

Each step names whether it changes the host, so authorisation can be given at the right granularity.

| # | Step | Changes | Authorised by |
|---|---|---|---|
| 1 | **Bundle** on Windows: `git bundle create` for `99d13ab..hackathon-mvp`, then `git bundle verify` | nothing on the host | D-O32-1 |
| 2 | `scp` the bundle to the host `/tmp` | one temporary file | D-O32-1 |
| 3 | **Preserve then merge**: re-hash the five owner artefacts, `git fetch <bundle> hackathon-mvp`, assert `FETCH_HEAD` = `70a931c`, then `git merge --ff-only FETCH_HEAD` | the host **repository** (fast-forward, 18 paths, no history rewrite) | D-O32-1 |
| 4 | Confirm `HEAD` = `70a931c…`, `git status --porcelain` shows only the untracked artefacts, re-hash them | read-only | — |
| 5 | **Backup**: `_tools/pg_backup.sh /home/shomonrobie/amsdp-backups`, then `gzip -t` and `sha256sum` | a new file under `backups/` only | D-O32-3 |
| 6 | **Prove no migration**: read `alembic_version` (must be `c9a2f4b8d1e7`) and confirm zero Alembic paths in the merged range. `alembic upgrade head` is **not** run: no Alembic runtime exists (§7) | nothing | D-O32-1 |
| 7 | **Arm rollback**: `docker tag amsdp-<svc>:latest amsdp-<svc>:pre-odrw032` for `appointment` and `frontend`, verifying each tag carries the id that is running | image metadata only | D-O32-1 |
| 8 | **Rebuild two images**: `_tools/amsdp_rebuild.sh appointment frontend` — build, `up -d --no-deps`, wait for `/health/ready`, its own verify pass. `db` untouched | two containers recreated | D-O32-2 |
| 9 | **Deployed-code proof**: re-read the eight markers of §6 — 1→2, 2→1, 3→1, 4→3, 5→4, 6→≥1, 7→≥1, 8 unchanged at 0 | read-only | — |
| 10 | **Live API verification** (§10.4) with real principals: the org-wide default and the 13/6/5/2 figures, the additive check by SQL, `/worklist` consistency, the published `scope` key, the byte-identical refusals, the doctor picker, branch-admin confinement, the DR-SCOPE / DR-WORK regressions | appends `request.denied` audit rows — nothing else | D-O32-1, D-O32-5 |
| 11 | **Live browser verification**: the organization-wide dashboard and at least one branch-specific dashboard, **screenshots of both**, the scope line, the gated selector, a foreign-branch attempt, the doctor's picker, the receptionist's confined view | same audit-only writes | D-O32-1 |
| 12 | **Record**: no-change proof, audit delta itemised, logs (no traceback, no migration/seed activity), restart counts; register §81, Docs Index, and a companion verification record | repository only | D-O32-1 |

### 11.1 Explicitly **out of scope** — none of the above does these

* No migration, no `downgrade`, no `--reset`, no `DROP`, no schema change (none exists).
* No seed, no `--refresh-identity`, no dataset change, no new account, no password change.
* No `.env` change; the file is not read by any step.
* No `db` rebuild, restart, recreate or tag; no `compose down`; no volume removal.
* No `docker-compose.yml` or `docker-compose.demo.yml` edit; no change to the PostgreSQL exposure decision
  (**PO-10**) — the published `5433:5432` binding is left exactly as it is.
* No audit row deleted, rewritten or "tidied".
* No non-doctor multi-branch support (**Q-3**), no branch-switch reason policy (**O-DRW03-1**), no
  travel/conflict rules (**Q-5**).
* No destructive suite against `amsdp`.
* Nothing combined with **DR-WORK-04**, no queue-action change and no demo reseeding — the Product Owner's
  instruction is explicit on this.
* Nothing **ACCEPTED**: acceptance is the Product Owner's act.

---

## 12. Decisions required before anything runs

| ID | Question | Why it cannot be assumed | If refused |
|---|---|---|---|
| **D-O32-1** | **Authorise the deployment and its window** — bundle, fast-forward, backup, tags, two rebuilds, API and browser verification. Suggest **15–25 minutes** (DR-WORK-03 took about that long with nine rebuilds; this rebuilds two images but adds the scope assertions and four screenshots) | It changes the running system | Nothing on the host changes; the package stays published and undeployed, exactly as it is now |
| **D-O32-2** | **Two images (`appointment` + `frontend`) rather than nine?** Recommended: **yes**, on the §5 import-closure proof — the shared module gained two functions that only `appointment` calls, and `common/auth.py` is untouched | It leaves seven backends carrying a copy of `common/branch_scope.py` without the two unused helpers | Rebuild all nine with `_tools/amsdp_rebuild.sh --all` — same code, more time, uniform image set. I would not recommend a **narrower** set than two |
| **D-O32-3** | **Take a fresh backup although nothing writes?** Recommended: **yes**, verified (`gzip -t`, sha256) — the Product Owner's Phase-2 instruction asks for one | It costs minutes and disk; the package performs no database write | Proceed without one; the rollback story does not change, because rollback is by image tag and no row is written |
| **D-O32-4** | **Verification depth: API + browser, with screenshots?** Recommended: **both** — the instruction already requires real browser sessions and screenshots of the organization-wide and one branch-specific dashboard | An API-only run cannot see the rendered scope line or the gated selector, which is precisely what §6.2 of the implementation record says has never been observed | API-only proves the server contract and the refusals; the rendered screen stays unverified and the record will say so |
| **D-O32-5** | **Confirm that the verification's own audit rows are expected** — every deliberate refusal appends a `request.denied` row, and nothing deletes it afterwards | It is a database write, and only the Product Owner can authorise one; `.clinerules` §3 requires denials to be recorded rather than suppressed | Verify only the paths that cannot be denied (no foreign-branch attempts), losing the byte-identical 404 evidence, and say so |

**One optional item, not a blocker:** re-running the five-module PostgreSQL batch (**116 passed** on `amsdp_test`
on 2026-12-04) inside the window is *possible* but adds nothing new — it ran against this exact tree, and the
deployment does not change the tree. It is offered only so the choice is visible; the default is **not to re-run
it** in the deployment window.

---

## 13. Risks and blockers

| ID | Risk | Severity / handling |
|---|---|---|
| **B-1** | The host cannot fetch from GitHub | **Managed**: bundle transport, used four times. Not a blocker |
| **B-2** | `git status -sb` will show `[ahead 101]` after the merge | **Cosmetic**: a stale remote-tracking ref; recorded rather than "fixed" |
| **B-3** | `_tools/amsdp_rebuild.sh --check` is blind to merged commits | **Managed**: explicit targets `appointment frontend` (§5) |
| **R-1** | Frontend and backend must roll back **together** — the rebuilt page calls the routes only the rebuilt `appointment` image serves | Stated in §9; the rollback command names both services |
| **R-2** | The demo organization holds **six** branch rows, one a duplicate Uttara row | **Disclosed, not fixed**: the selector will show six names and the scope line "6 branches"; verification expects six and names the duplicate |
| **R-3** | **No queue entries today in any branch**, so queue panels prove equality-with-zero only | **Disclosed in §10.4** before the run, so a thin result cannot later be dressed up as a strong one |
| **R-4** | Demo data can drift between this assessment and the window | Every figure is re-read from SQL at run time and compared API-to-SQL on the same read |
| **R-5** | Verification appends audit rows (`request.denied`) | **Expected and required**: denials are recorded. The record itemises them; nothing is deleted |
| **R-6** | The dashboard page's JSX has **never been machine-compiled on this workstation** — the frontend test suite skips its two SWC-dependent JSX tests in this install, and neither covers the dashboard | **Managed, and it fails safe**: the frontend image build (`npm run build` in `frontend/Dockerfile`) *is* the machine compilation, and it runs **before** `up -d --no-deps`, so a JSX error fails the build and leaves the running frontend container and its image untouched. The first real compile of this page therefore happens inside the build, and the browser pass is what finally sees it rendered |
| **R-7** | Seven backends keep an older `common/branch_scope.py` | Harmless (§5): nothing in them references the two new functions. The standing rule — *first importer rebuilds its service in the same package* — is recorded |

**No blocker prevents deployment.** The only item that genuinely needs a decision beyond "go" is D-O32-5, because
it is the one authorisation for a write of any kind.

---

## 14. Verdict

**SAFE TO DEPLOY**, against five decisions (**D-O32-1 … D-O32-5**), in the exact scope of §11: one bundle, one
fast-forward, one backup, two rebuilt application images, `db` untouched, no migration, no seed, no `.env`
change, rollback armed by image tag before the build and expected to go unused.

**Nothing has been deployed, migrated, seeded, restarted or rebuilt.** The host remains at `99d13ab` with ten
healthy containers, `alembic_version c9a2f4b8d1e7`, `audit_events` at 20,828, and the owner's five artefacts
byte-identical to their recorded values.

---

## 15. What this assessment does not claim

* It does not claim O-DRW03-2 is **deployed** — it is not. The host runs the DR-WORK-03 images.
* It does not claim the new code is **live**. What is proven here is the opposite: the running images carry
  **none** of it (§6).
* It does not claim anything is **VERIFIED**: no live API call and no browser session was made, and none is
  implied. **Nothing is ACCEPTED** — that is the Product Owner's act.
* It does not run, and does not report the result of, any test suite. §12 quotes the **2026-12-04** result for
  this tree (116 passed on `amsdp_test`); nothing was re-executed in this phase.
* It does not promise that the browser pass will be as clean as §10.4 hopes: that table marks each requirement
  **yes / weak / not without a write** *before* the run, precisely so a thin result cannot later be presented as
  a strong one.
* It does not change, migrate, seed, restart, rebuild or reconfigure anything on the host, and it wrote no row.
* It does not resolve **D-W3-5 remainder**, **R-2**, **Q-3**, **Q-5**, **O-DRW03-1**, **P10**, **DV-6**, **D-8**,
  **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3** or **PO-10**; all stay open and are carried forward.
* It does not address the A-3 fail-safe harness gates (**F-1…F-7**); untouched.

---

## 16. Governance and skill compliance (`.clinerules` §6)

**Domains routed (§4):** Docker/deployment/infrastructure; database schema and migrations (the "no migration"
determination); multi-tenant data and branch isolation; authentication and authorisation; dashboard/analytics;
documentation reading, placement and publication.

**Documents read and applied this session:** `.clinerules` (§2 routing, §3 non-negotiables, §4 table, §6 reporting,
§7 evidence standard, §9 execution boundaries, §11 placement, §12 reading, §13 environment and database safety,
§14 git authority); `docs/governance/AMSDP_Docs_Index_V1.0.md` (§12 step 3 — read first); the **O-DRW03-2
implementation record** in full; the **DR-WORK-03 decision brief §10** (the approval); the **DR-WORK-03 readiness
assessment** (§5 service set, §6 and §6.1 markers, §9 rollback, §12 scope) and its **deployment and
live-verification record** (§2 pre-flight, §3 transport, §4 backup and tags, §5 no-migration deviation, §6 rebuild
ids, §7 markers, §11 audit delta, §13 status, §17 amendment); **register §80**; and the code the change touches
(`backend/common/branch_scope.py`, `backend/appointment/{appt_filters,dashboard,worklist,main}.py`,
`frontend/pages/dashboard.js`, `frontend/lib/dashboard.js`, `backend/common/models.py` for the two SQL columns used
in §10), `docker-compose.yml`, `_tools/amsdp_rebuild.sh`, `frontend/Dockerfile`, `frontend/next.config.js`.

**Skills:** the §5 registry records **no installed skill packages** in this workspace; re-checked — there is no
`.clinerules/skills/`, no `.claude/skills/` and no repository `skills/`. **No skill was used and none is
claimed.**

| Non-negotiable (§3) | How this phase obeyed it |
|---|---|
| No secret exposed | No credential, token, JWT, DSN or `.env` value was printed, written or quoted. The `.env` file was `stat`-ed (size and mtime only) and never read |
| The UI is never the boundary; the server decides | §5 and §10.4 verify the boundary where the scope is decided; the selector can only offer what the API returned |
| Cross-tenant/cross-branch fails closed with **404** | The planned refusal matrix requires a **byte-identical** body to the unknown-branch 404, on five routes |
| Tenant key stays `organization_id` | No schema change; no second tenant column; no new query shape beyond a `SELECT` on `branches` |
| Audit append-only; denials recorded | Phase 1 appended nothing (no HTTP request was made). The verification's denials are expected, itemised and left in place — and are themselves D-O32-5 |
| Forward-only, idempotent migrations | None is written or run; there is no Alembic runtime to run one |
| Never claim an unverified capability | §15 states what is not claimed; §10.4 pre-declares which assertions will be weak |
| Database safety (§13.5) | Phase 1 performed **no write of any kind** — every query was a `SELECT` through the container's `psql`; `amsdp_test` was not touched either |
| No destructive Git (§9, §14.2) | Read-only Git on both machines; the planned host merge is `--ff-only`; nothing was staged, reverted or rewritten in this phase |
| Documentation placement (§11) | Written to the existing `docs/deployment/` subfolder; no new folder, no file moved, renamed or deleted, so no migration-manifest entry is required |

**Deviations in this phase — one, and it is a correction of the DR-WORK-03 *reasoning* rather than of the
product.** The previous two deployments concluded "nine images" because a shared module changed; §5 shows that the
*reason* for that conclusion — a change to shared **behaviour** — is absent here, so the set is two. The earlier
records stand as written; the distinction is stated so the two-image decision is auditable instead of looking like
a shortcut.

---

## 17. Where this is recorded

| Artefact | Location |
|---|---|
| This assessment | `docs/deployment/AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` |
| The package being readied | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§80**; this assessment adds **§81** |
| The implementation record | `docs/implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` |
| The decision and its approval | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` **§10** |
| Documentation index | `docs/governance/AMSDP_Docs_Index_V1.0.md` — a `deployment/` row and **Revision 123** |
| The precedent this follows | `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` and its execution record |
| Raw evidence (this session, not committed) | the read-only `ssh` output quoted in §2–§10; **no file was created on the host** |

### 17.1 The four size cells the previous package left open — measured, and exact

The previous package left one optional check: whether the Docs Index's size/line cells for the four amended
documents match the files on disk. They were measured in this session — **20,424 B / 291 lines** (decision brief),
**22,597 B / 345 lines** (implementation record), **42,532 B / 537 lines** (readiness assessment),
**39,174 B / 581 lines** (deployment record) — and all four are **exact**. No correction was needed; the check is
recorded so it is not silently skipped a second time.
