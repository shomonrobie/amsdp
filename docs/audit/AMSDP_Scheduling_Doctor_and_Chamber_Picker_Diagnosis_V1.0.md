# AMSDP — Scheduling workspace: empty doctor and chamber pickers (root-cause diagnosis)

> **Task ID:** `AMSDP-SCHEDULING-PICKER-DIAGNOSIS-2026-12-05`
> **Date:** 2026-12-05 · **Version:** V1.0 · **Phase:** **1 of 2 — read-only investigation**
> **Scope:** why `/scheduling` shows an empty doctor selector and a chamber selector reading
> `চেম্বার নির্ধারিত নয়` on the owner's Ubuntu host (`192.168.68.108`).
> **Status:** **root cause identified and evidenced. No code, data, service or deployment change was
> made. Nothing is ACCEPTED. No fix has been applied and none is applied by this document.**
> **Owner decision required before Phase 2.**

---

## 1. Verdict in one paragraph

The page is working. Nothing failed: every request the page makes returns **HTTP 200**. The
`/scheduling` workspace builds both of its lists from **one branch** — the branch the browser session
currently holds — and that branch is a **stray, completely empty branch created by the backend test
suite** (`907face5-2ae0-4e26-9830-81773292ecfb`, named *Uttara Branch*, created 2026-11-15 with **0**
rooms, **0** floors, **0** doctor assignments, **0** schedules and **0** staff). The session was moved
there by an audited `session.branch.switched` event on **2026-12-04 17:34 and 17:40 UTC**, and the
choice persists in `sessionStorage`. With that branch selected, the facility read legitimately returns
`rooms: []` and the doctor read returns 14 doctors of which **0** are assigned to it, so both pickers
render empty. A *fresh* login reproduces the same screen for a different reason — the two demo
administrator accounts are staffed at **`demo-br-hq`**, which the demo data deliberately gives no
chambers and no schedules. Choosing **Main Branch (`demo-br-001`)** in the page's own branch selector
immediately yields **8 chambers and 8 doctors** (verified live in this investigation).

**Cause classification:** **frontend branch-context selection + demo-data hygiene.** Not the proxy, not
backend permissions, not branch-assignment enforcement, not missing clinic data, not a stale build.

---

## 2. Deliverable 1 — the exact requests, and what they returned

All calls below were made **through the frontend origin `http://127.0.0.1:3100`**, i.e. through the
Next.js rewrite table the browser uses, with a real demo login and a real bearer token, on the running
container. Reads only; `GET`/`POST /api/v1/staff/login` are the only verbs used.

| # | Request | Result |
|---|---|---|
| 1 | `POST /api/v1/staff/login` (demo accounts) | **200**, `{token, user}`; `user.branch_id` = `demo-br-hq` for both `org_admin` and `super_admin` |
| 2 | `GET /api/v1/orgs/demo-org-001/branches` | **200**, **6** rows (see §4 — one is a stray) |
| 3 | `GET /api/v1/doctors` (page sends **no** `branch_id`; it filters client-side) | **200** `{"items":[…14…],"total":14}`; every item carries `branches[]` |
| 4 | `GET /api/v1/branches/demo-br-001/facility` | **200**, `rooms: 8` |
| 5 | `GET /api/v1/branches/demo-br-hq/facility` | **200**, `rooms: 0`, `floors: 0` |
| 6 | `GET /api/v1/branches/907face5-…/facility` | **200**, `{"branch":"907face5-…","floors":0,"departments":0,"rooms":0}` |
| 7 | `GET /api/v1/doctors`, client-side filter on `907face5-…` | **200**, `total 14`, **`assigned_to_this_branch: 0`** |

**No request returned 403, 404, 422 or 500 for a branch that holds data.** The empty pickers are the
correct rendering of a branch that holds nothing.

### 2.1 Role matrix (same calls, six roles, branch `demo-br-001`)

`doctors = code / total / items-with-branches / actively-assigned-to-demo-br-001`,
`facility = code / rooms`

| Role | doctors | facility |
|---|---|---|
| `branch_admin` | 200 / 14 / 14 / **8** | 200 / **8** |
| `org_admin` | 200 / 14 / 14 / **8** | 200 / **8** |
| `super_admin` | 200 / 14 / 14 / **8** | 200 / **8** |
| `doctor` | 200 / 1 (own record, DR-SCOPE-01) | 200 / 8 |
| `assistant` | 200 / 1 (assigned doctor) | 200 / 8 |
| `receptionist` (own branch) | 200 / 14 / 14 / 8 | 200 / **8** |

One earlier probe of mine returned `404 not found` on `/branches/demo-br-001/facility` as a
receptionist. That was **my** error, not a defect: the account selected was staffed at another branch,
and the endpoint failed closed with the non-disclosing `404` required by `.clinerules` §3. Re-run with
the receptionist **of** `demo-br-001`, the answer is `200` with `rooms: 8`. **Branch isolation is

---

## 3. Deliverable 2 — root cause, step by step

### 3.1 How the page chooses the branch

`frontend/pages/scheduling.js:116-131`:

1. `GET /api/v1/orgs/{orgId}/branches` — the branch `<select>` options (6 rows here).
2. `const saved = getActiveBranch();` — `frontend/lib/auth.js:115-121`: `sessionStorage['amsdp_branch']`
   if present, otherwise **the signed-in staff record's own `branch_id`**.
3. `const first = list.find((b) => b.id === saved) || list[0]; if (first) setBranchId(first.id);`

Everything else on the page is then built from that one `branchId`:
`GET /api/v1/branches/{branchId}/facility` (chambers) and a **client-side** filter of the 14 doctors on
`d.branches[].branch_id === branchId && status === 'active'` (doctors). There is no second branch
source, and no fallback when the chosen branch happens to be empty.

### 3.2 The branch the session was holding is a test-suite artefact

`demo-org-001` holds **6** branches of which only **5** are seeded:

| id | name | created | rooms | doctors assigned | staff | schedules |
|---|---|---|---:|---:|---:|---:|
| `demo-br-001` | Main Branch | seeded | 8 | 8 | 5 | 8 |
| `demo-br-002` | Dhanmondi Branch | seeded | 3 | 3 | 4 | 3 |
| `demo-br-003` | Uttara Branch | seeded 2026-12-02 | 3 | 2 | 4 | 2 |
| `demo-br-004` | Chattogram Branch | seeded | 2 | 2 | 4 | 2 |
| `demo-br-hq` | Head Office — Gulshan | seeded | **0** | **0** | 3 | **0** |
| **`907face5-2ae0-4e26-9830-81773292ecfb`** | **Uttara Branch** | **2026-11-15** | **0** | **0** | **0** | **0** |

The last row is a UUID-keyed branch with **nothing at all** attached: `facility_rooms` 0,
`facility_floors` 0, `facility_departments` 0, `doctor_branches` 0, `schedules` 0,
`schedule_sessions` 0, `appointments` 0, `staff_users` 0. It is `status = active`, it appears in the
organization's branch list **and** in `/api/v1/me/branches`, and it is therefore a legal switch target.

Two aggravating facts:

* **The name is duplicated.** There are two branches called *Uttara Branch*, and the empty one sorts
  **second** in the page's picker (order: `demo-br-001`, **stray**, `demo-br-hq`, `demo-br-003`,
  `demo-br-004`, `demo-br-002`) — i.e. above the real clinic branch. Choosing "Uttara Branch" lands on
  the empty one by default.
* **It was created by tests, not by the seed.** Its creation date (2026-11-15) and UUID shape match the
  backend suite, which creates branches in whatever database it is pointed at. `amsdp` is the
  development/demo database of record, not a disposable target — the exact hazard `.clinerules` §13.5
  records, and the reason the dedicated test database and the F-1…F-7 fail-safe harness remain open
  items.

### 3.3 The session was actually moved there (append-only audit)

`audit_events` (read-only) holds the proof:

| action | actor role | branch | time (UTC) |
|---|---|---|---|
| `session.branch.switched` | `org_admin` | `907face5-2ae0-4e26-9830-81773292ecfb` | 2026-12-04 17:40 |
| `session.branch.switched` | `org_admin` | `907face5-2ae0-4e26-9830-81773292ecfb` | 2026-12-04 17:34 |
| `session.branch.switched` | `doctor` | `demo-br-002` | 2026-12-03 15:20 (×4 earlier) |

The two `org_admin` switches target the empty branch. `AppShell.switchToBranch()` persists the chosen
branch with `setActiveBranch()` into `sessionStorage['amsdp_branch']`
(`components/AppShell.js:106-125`), so `/scheduling` keeps selecting it for the life of that tab,
however many times the page is reloaded. That is why the page "loads fine" but the pickers are empty:
the form renders, the branch is simply not one that has chambers or doctors.

### 3.4 The same screen also appears on a fresh login — for a second, independent reason

`sessionStorage` is cleared when the browser session ends, so a fresh login resolves
`getActiveBranch()` to the staff record's `branch_id`. Both demo administrator accounts are staffed at
**`demo-br-hq`** (`staff_users`: `demo-br-hq` holds 2 × `org_admin` and 1 × `super_admin`). The Head
Office is deliberately a room-less administration address — the demo's own suite asserts *the head
office has no chambers and no schedule* — and `AppShell` intentionally does **not** auto-switch
organization-wide roles (`components/AppShell.js:149-155`: only a `doctor` takes the offered default).
Measured live for both accounts: `facility` → `rooms: 0`, `doctors` → 0 assigned. Same two empty
pickers, no stray branch involved.

So **both** paths — the stale `sessionStorage` holding the stray branch, and a clean login defaulting to
Head Office — produce exactly the reported screen. A branch administrator of a clinic branch (for
example `demo-br-001`) never sees it: for them the page loads 8 chambers and 8 doctors.

### 3.5 Why nothing surfaced the problem

The only feedback the page gives for this state is the muted hint beside the doctor select, which
renders `t('assignBranches')` — the label *Assign branches* (`pages/scheduling.js:467-469`). It reads as
"assign doctors to branches", not as "this branch has no chambers and no assigned doctors". The chamber
select renders a single placeholder option, `t('noChamber')` → **চেম্বার নির্ধারিত নয়**, which is
indistinguishable from "no chamber chosen yet". Neither message names the branch, and neither suggests
choosing another one.

---

## 4. Deliverable 3 — files and functions involved

| File | Location | Role in the defect |
|---|---|---|
| `frontend/pages/scheduling.js` | `116-131` | picks `branchId` from `getActiveBranch()`; no fallback or message when that branch is empty |
| `frontend/pages/scheduling.js` | `133-142` | `GET /api/v1/branches/{branchId}/facility` → `rooms`; a `catch` silently sets `[]` |
| `frontend/pages/scheduling.js` | `149-151` | `assignedDoctors` client-side filter on `d.branches[].branch_id`; `chamberChoices = roomOptions(rooms)` |
| `frontend/pages/scheduling.js` | `426-430` | the branch `<select>` (the fix the operator already has) |
| `frontend/pages/scheduling.js` | `459-469`, `521-528` | the two pickers and their empty-state hint |
| `frontend/lib/auth.js` | `115-127` | `getActiveBranch()` / `setActiveBranch()` — `sessionStorage['amsdp_branch']`, else the staff record's branch |
| `frontend/components/AppShell.js` | `106-125`, `127-159` | persists the switched branch; deliberately does not auto-switch org-wide roles |
| `frontend/lib/facility.js` | `activeOnly` / `roomOptions` | keep only `status === 'active'`; correct, and not the cause (8 active rooms exist at `demo-br-001`) |
| `frontend/next.config.js` | rule 9 / rule 33 | `/api/v1/doctors` → `doctor:8003`, `/api/v1/branches/:path*` → `organization:8001`; both correct |
| `backend/doctor/main.py` | `142-210` | `search_doctors` — tenant filter + DR-SCOPE-01/P-DRS-3 confinement; correct |
| `backend/doctor/profile.py` | `134-197` | `doctor_dict` — emits `branches[]`, `branch_ids[]`; correct |
| `backend/organization/facility.py` | `848-874` | `get_facility_tree` — `require_permission('facility.read')` + branch scoping; correct |
| `frontend/lib/branch/context.js` | `71-78` | `activeBranchId()` (used by the shell, not by `/scheduling`) — honours saved → staff branch → `''` |

## 5. Deliverable 4 — data findings (read-only `SELECT`s on `amsdp`)

`current_database()` = **`amsdp`**, `alembic_version` = **`d1a4c7e92b38`** (the Ubuntu host's database;
reached with the §13.3 container path). **SELECT only — no INSERT, UPDATE, DELETE, migration, reset or
re-seed.**

* **Doctors:** 14 active in `demo-org-001`; 8 actively assigned to `demo-br-001`, 3 to `demo-br-002`,
  2 to `demo-br-003`, 2 to `demo-br-004`, **0** to `demo-br-hq`, **0** to the stray branch.
* **Doctor→chamber:** the link is `doctor_branches.room_id`; all 8 `demo-br-001` assignments carry a
  room (`demo-rm-br1-101/102/201/202/203/204`). The relationship exists — the page simply does not use
  it, chambers come from the branch facility tree.
* **Chambers:** `facility_rooms` — `demo-br-001` 8, `demo-br-002` 3, `demo-br-003` 3, `demo-br-004` 2,
  `demo-br-hq` **0**, stray **0**; all active where they exist.
* **Schedules:** 8 active at `demo-br-001`, 3 at `demo-br-002`, 2 at `demo-br-003`, 2 at `demo-br-004`,
  0 at HQ and 0 at the stray branch. Sessions: 2 active + 2 inactive at `demo-br-001`, 3 at
  `demo-br-003`.
* **The clinic data the Product Owner wants is present and healthy.** Nothing is missing except at the
  two branches that are supposed to be empty — plus the stray branch that should not exist at all.

---

## 6. Deliverable 5 — what is *not* the cause (each checked, not assumed)

| Hypothesis | Verdict | Evidence |
|---|---|---|
| Frontend parsing vs backend schema | **Not the cause** | `{"items":[…]}`; the page accepts `Array` or `.items`; each item carries `branches[]` |
| Doctor build/assignment absent | **Not the cause** | 14 active; 8 assigned to `demo-br-001`, each with a room |
| Branch scoping wrong / org-wide leak | **Not the cause** | per-role counts differ exactly as DR-SCOPE-01 requires (doctor 1, assistant 1, others 14); another branch's facility read from a receptionist is a non-disclosing `404` |
| Role lacks read permission | **Not the cause** | every role reads `facility` 200 for its own branch; the client mirror matches the server matrix |
| Proxy/rewrite mis-route (the F-5 class) | **Not the cause** | `/api/v1/doctors` → `doctor:8003` (14 items through `:3100`); `/api/v1/branches/:path*` → `organization:8001` (facility served). No generic rule precedes a specific one for these paths |
| Stale frontend image | **Not the cause** | image `e9dee56adedd` built 2026-12-05 14:50 +06, `.next/BUILD_ID` = `5LW0mY7bT2kvWgtvFnPcm` written 14:49 +06 — the running build is the current source |
| Missing chamber records | **Not the cause** | 16 active rooms across the four clinic branches |
| **Active branch is empty (stray or HQ)** | **CAUSE** | §3.2–§3.4 |

## 7. Deliverable 6 — the minimal correction

**A. Right now, no change of any kind (recommended first step).**
On `/scheduling`, use the branch `<select>` in the toolbar and choose **Main Branch (`demo-br-001`)**.
The page then loads **8 chambers and 8 doctors**. Verified live in this investigation: `facility` 200 /
8 rooms, 8 doctors actively assigned. If the picker offers *Uttara Branch*, check which of the two you
are taking — the second one in the list is the empty artefact.

**B. Demo-data hygiene (a database write — owner approval required, not done in Phase 1).**
Retire or remove the stray branch `907face5-2ae0-4e26-9830-81773292ecfb` and its duplicate name, so an
empty look-alike cannot be selected again; and keep the backend suite off `amsdp` (dedicated test
database, or the F-1…F-7 fail-safe harness) so no further test rows land in the demo database.

**C. Optional UI hardening (frontend-only, a product decision — not done, not proposed as a defect fix).**
When the selected branch yields no chambers **and** no assigned doctors, replace the two silent selects
and the "*Assign branches*" hint with a sentence that names the branch and says to choose another one;
optionally de-duplicate or annotate same-named branches in the picker. This is **comfort, not
correctness**: the current behaviour is the truthful rendering of an empty branch.

**Not recommended and not required:** changing permissions, weakening any scope check, changing the
rewrite table, altering the seed's Head Office (it is deliberately administration-only), or rebuilding
any backend service.

## 8. Deliverable 7 — what a fix would require

| Option | Rebuild |
|---|---|
| A — choose Main Branch in the picker | **none** (no deploy, no restart, no code) |
| B — retire the stray branch / fix test isolation | **none** for the app; a controlled, approved database write (and test-infrastructure work) |
| C — explanatory empty-state in the page | **frontend rebuild only** (`build frontend` + `up -d --no-deps frontend`), exactly as the F-5 deploy did; **no backend rebuild** |

---

## 9. Deliverable 8 — Git and deployment state actually measured

### 9.1 Windows workstation (this repository, `E:\amsdp`)

| Fact | Value |
|---|---|
| Branch | `hackathon-mvp` |
| `HEAD` | **`b33e78a`** |
| `origin/hackathon-mvp` (tracking) | **`b33e78a`** |
| `git ls-remote origin refs/heads/hackathon-mvp` | **`b33e78aefdc8a45e12232ad5e11f56ee3dec8db3`** |
| Ahead / behind | **0 / 0** (ahead-only or divergent: **neither**) |
| `git status --porcelain` | **empty — working tree clean** |
| Untracked | **none** |

**The Git state in the brief does not match this machine.** There is no **133-commit** divergence
(`git rev-list --count` = 0 in both directions), and no **five uncommitted files**. Whatever produced
that report was reading a different tree or an older state; it has no bearing on this diagnosis, and
nothing here was cleaned, reset, rebased or discarded.

### 9.2 Ubuntu host of record (`192.168.68.108:/home/shomonrobie/amsdp`)

| Fact | Value |
|---|---|
| `HEAD` | **`8384ef6`** — `fix(frontend): route the session preview to scheduling (F-5, O-D1-5)`, 2026-12-05 08:43 UTC |
| vs origin | **2 commits behind**, `a0c3bac` + `b33e78a`, both **documentation-only**: 3 files, **+340 / −0**, no code |
| Tracked modifications | **0** |
| Untracked | the **three** paths in the brief: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` — **preserved, untouched** |

**Deployment consistency:** the host runs the **same application source** this workstation has at
`b33e78a`; the two missing commits change documentation only. So the diagnosis is not affected by the
host being two commits behind — and no service needed a rebuild, which is consistent with
`_tools/amsdp_rebuild.sh` reporting no service-source changes.

### 9.3 Running services (all under Docker Compose)

**10 / 10 healthy.** `db` `postgres:16-alpine` (up 2 days), `identity`, `organization`, `patient`,
`doctor`, `scheduling`, `queuing`, `audit` (created 2026-12-03 20:59), `appointment` (2026-12-04 19:01),
`scheduling` recreated 2026-12-05 12:41, `frontend` 2026-12-05 14:52. Frontend image
**`e9dee56adedd`**, built 14:50 +06 — the post-F-5 build, current source, no rollback needed or taken.

## 10. Protected boundaries — what Phase 1 did **not** do

* **No code modified. No file in `frontend/` or `backend/` was touched.**
* **No commit, no push, no branch operation, no history rewrite, no tag.**
* **No deployment, no `build`, no `up`, no container restart or recreation.**
* **No migration, no reseed, no database write of any kind** — every SQL statement was a `SELECT`,
  `information_schema` read or `\echo`; verified `current_database()` = `amsdp` first.
* **No permission weakened** and no scope check altered to make a dropdown fill.
* **No speculative fix applied.** Options A/B/C in §7 are recommendations awaiting a decision.
* **Nothing marked ACCEPTED.**
* The only artefact created is **this report** (`.clinerules` §11 obliges reports to live under
  `docs/`); the documentation index gains a revision entry in the same task (`.clinerules` §12).

---

## 11. Evidence grading (`.clinerules` §7)

| Claim | Grade | Independent artefact |
|---|---|---|
| Every request the page makes returns 200 for a populated branch | **VERIFIED** | live `curl` against the running frontend origin, six roles |
| 14 doctors / 8 at `demo-br-001`, 8 rooms, 8 schedules | **VERIFIED** | live API **and** independent `psql` `SELECT`s agreeing |
| The empty pickers are caused by the selected branch being empty | **VERIFIED** | API answers for the stray branch and for `demo-br-hq` (`rooms: 0`, 0 assigned) reproduce the screen |
| The session was moved to the stray branch | **VERIFIED** | two `session.branch.switched` rows in the append-only `audit_events` |
| The stray branch is a test artefact with nothing attached | **VERIFIED** | 8 zero-count `SELECT`s across 8 tables; `created_at` 2026-11-15, id is a UUID — unlike every seeded `demo-*` id |
| A clinic branch renders the two pickers correctly | **VERIFIED** | `demo-br-001`: 8 rooms, 8 doctors |
| No permission/proxy/stale-build defect | **VERIFIED** | role matrix, rewrite table read, image + `BUILD_ID` timestamps |
| Head Office defaults produce the same screen on a fresh login | **INFERRED from measured parts** | `staff_users` branch, `/me/branches`, `rooms: 0`, 0 assigned, and `AppShell` code — the *browser's* stored state at the moment of the report cannot be read from here |

## 12. Governance and skill compliance

* **Domains routed** (`.clinerules` §4): frontend UI/data-loading, backend API, multi-tenant branch
  isolation, database read-only inspection, Docker/deployment, LLM/agent routing (n/a).
* **Documents followed:** `.clinerules` §3 (non-negotiables — non-disclosing 404, no permission
  weakening, no secret exposure), §7 (evidence standard), §9 (small reads, no destructive Git), §11/§12
  (report placement + index), §13.3–§13.5 (database access rules, `amsdp` is not a scratch database),
  `docs/product/AMSDP_Business_Rules_V1.0.md` (tenant/branch scoping), the P2 post-deployment record and
  the work-package register (the F-5 analysis that established "first match wins" for the rewrite table).
* **Skills:** **none installed** in this workspace (`.clinerules` §5) — governance documents were used
  instead, as that section requires. No skill is claimed.
* **Secrets:** `.env` was sourced **inside** the host shell only to authenticate demo accounts; the
  password and every token were never printed, logged, written to a file or included here. Only token
  **claims** (`role`) and HTTP status bodies were read.
* **Tests run:** **none needed and none run** — Phase 1 changed no code, so there was nothing to test.
  This report makes no claim that a suite passed.

## 13. Open items arising (all owned by the Product Owner)

| id | Item | Needs |
|---|---|---|
| **D-PICK-1** | Stray test branch `907face5-…` in the demo org, duplicating a real branch's name | approval for a data-hygiene act (retire/remove) |
| **D-PICK-2** | Backend test suite can create branches in `amsdp` | the dedicated test database / F-1…F-7 harness already designed |
| **D-PICK-3** | `/scheduling` gives no explanation when the selected branch has no chambers/doctors | a product decision; frontend-only change |
| **D-PICK-4** | Org-wide administrators default to Head Office, which cannot author sessions | a product decision (default branch for org-wide roles) |
| — | Carried unchanged: **F-6** hydration warnings, **O-D1-3** publish panel, live Retry, **O-P2-3**, **O-P2-5**, **R-4**, **O-D1-2b**, **O-D1-7** | as recorded elsewhere |

**Nothing in this document is ACCEPTED.** Phase 2 begins only on owner instruction, and only for the
option chosen in §7.
