# AMSDP — DR-WORK-03: Organization-Wide Dashboard and Test-Contract Corrections — Record V1.0

**Work package:** `DR-WORK-03-OPS-2` — O-DRW03-2 (organization-wide dashboard for `org_admin`) together
with the two corrections the Product Owner instructed before implementation: **D-W3-F1**
(`test_dashboard.py`'s stale `queue.completed` assertion) and **D-W3-F2** (the readiness assessment's
defective marker 5).

**Approval:** Product Owner decision **O-DRW03-2**, 2026-12-04 — recorded in
`docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` **§10**.
Scope, boundaries and prohibitions come from that instruction: **no deployment, no migration, no seed and
no write to the live Ubuntu database** without separate authorisation.

**Status, in the five words `.clinerules` §7 requires (kept distinct):**

| Term | Applies to | Evidence |
|---|---|---|
| **IMPLEMENTED** | the organization-wide scope rule (frontend + backend), the tenant boundary for a named branch, the server-published scope label, the D-W3-F1 assertion, the D-W3-F2 marker correction | §5, §6 |
| **TESTED** | 17 backend tests (new, SQLite scratch), 20 frontend tests (new), 146 existing SQLite tests re-run, 116 PostgreSQL-backed tests on `amsdp_test`, 840 frontend tests | §7 |
| **DEPLOYED** | **no** — nothing was deployed, and nothing may be without separate authorisation | §8 |
| **VERIFIED** | **nothing.** No live API call, no browser run, no database read confirmed any part of this package | §8, §9 |
| **ACCEPTED** | **nothing** — acceptance is the Product Owner's act | §9 |

---

## 1. The defect this package fixes, as it was measured

The DR-WORK-03 deployment record §9.2 recorded it, and the Product Owner decided it:

> `org_admin`'s browser dashboard reads **0** for every tile while the organization holds **30**
> appointments today. The cause is measured, not guessed: the header keeps a branch context
> (`demo-br-hq`, which holds 0 appointments today) and the dashboard page sends that `branch_id`; the
> organization-wide 30 is what the API returns without a branch filter and what the overview's totals row
> shows.

Two distinct facts hid inside that sentence, and the fix needed both:

1. **The client chose the narrow scope.** `pages/dashboard.js` seeded its `branchId` state from
   `getActiveBranch()` — the branch the session carries — for *every* role, including the one role whose
   reach is the whole organization. The server was never wrong; it honestly answered the branch it was
   asked about.
2. **The server could not refuse a foreign branch.** `require_branch_access` returns for an `org_admin`
   before it looks at the branch, so an `org_admin` naming *another tenant's* branch was answered `200`
   with zeros. `200`-and-nothing is not a disclosure, but it is not `.clinerules` §3's non-disclosing 404
   either, and it left the tenant boundary resting on the `WHERE organization_id = …` clause alone.

---

## 2. What was investigated before anything was changed (the Product Owner's precondition)

Neither correction was made by editing a number until the suite went green. Each was traced to its
contract first; §2.1 and §2.2 record the traces, and §2.3 states the rule that came out of them.

### 2.1 D-W3-F1 — `queue.completed` means *consultations finished today*

The failing assertion (`backend/tests/test_dashboard.py`, `TestDashboardToday::
test_waiting_and_in_queue_are_different_populations`) read:

```python
assert body["queue"]["completed"] == 0, ("a completed entry has left the queue")
```

Five independent sources say the field is not "the queue" but "today's finished consultations":

| # | Source | What it says |
|---|---|---|
| 1 | `backend/appointment/dashboard.py` (module docstring, the DR-SCOPE-02 block) | `queue.completed` = "consultations finished today" |
| 2 | `backend/common/queue_view.py::status_counts` | counts **every** status by name, `completed` included; `active` is the separate sum of the four live statuses |
| 3 | `frontend/lib/dashboard.js::queueFigures` | "`completed` — consultations finished today (never part of `active`)" |
| 4 | `backend/tests/test_doctor_schedule_and_queue_scope.py` (written with the same change, and passing) | asserts `dash["queue"]["completed"] == 1` **and** `active + completed == 3` |
| 5 | the DR-WORK-03 live verification (2026-12-03) | `API queue.completed = 1` equals `SQL completed = 1` for the same doctor and day |

The *intent* behind the old assertion was right and is preserved: a completed entry has left the **queue**.
That is a claim about `queue.active`/`queue.waiting`, which the two assertions around it already pin
(`active == 3`, `waiting == 2`). Applying it to `queue.completed` was the error — the field exists exactly
to count what left.

**The corrected contract:** with one completed entry on the facility day, `queue.completed == 1`,
`queue.active == 3`. The fix is one assertion, and it is **stronger** than what it replaced: it now
contradicts the payload if the field ever stops counting today's completions. `git log` attributes both
`status_counts` and the stale assertion to `28af6ad` (DR-SCOPE-02) — the test simply was not re-run after
that change, because `test_dashboard.py` is one of the PostgreSQL-only modules that a SQLite run skips
silently.

### 2.2 D-W3-F2 — a marker that could not have flipped

The readiness assessment §6 row 4 greps `worklist/branches` inside `/app/worklist.py`. The route is
`@router.get("/branches")` under `APIRouter(prefix="/api/v1/worklist")`: the URL never appears in the
source, so the marker read `0` before **and** after the rebuild. Six of seven markers flipped; this one
could not have, however correct the deployment.

The correction, its validation against both trees and the lesson for future assessments are in the
assessment itself, **§6.1**, so the marker and its correction sit together where the marker is defined.
Measured on the repository (`git show f8211e0:…` vs `git show 99d13ab:…`):

```
marker as written (literal worklist/branches):   pre 0   post 0     <- measures nothing
corrected marker (router.get("/branches")):      pre 0   post 1     <- discriminates
permitted_branches in the same file (marker 6):  pre 0   post 3     <- unchanged marker, also flips
```

### 2.3 The rule these two produced

A check must be able to **fail**. A marker or an assertion whose value is the same whether or not the
change is present measures nothing; a test whose expectation contradicts the documented contract of the
code it exercises is a defect in the test, not a discovery about the product. Both corrections were made
against the written contract, and both are now able to fail.

---

## 3. The organization-wide default — what the backend does now

### 3.1 The scope rule (unchanged where it was already right)

`appt_filters.scoped_branch_id` already answered an organization-wide principal naming no branch with
`""` (no branch narrowing), and a branch-scoped principal naming none with **its own branch**. That is the
behaviour O-DRW03-2 wants, so it was not touched. What was missing was (a) the client ever asking for it,
and (b) the tenant boundary on a *named* branch.

### 3.2 The tenant boundary for a named branch (new)

`backend/common/branch_scope.py` gains two functions beside `branch_permitted`:

* `branch_in_organization(session, branch_id, organization_id)` — is this branch one of *ours*?
* `require_organization_branch(session, organization_id, branch_id)` — refuse with the non-disclosing
  **404**, never 403 (§3), a named branch that is not.

They are applied where the scope is *decided*, so no route can forget them:

| Call site | What it now refuses |
|---|---|
| `appt_filters.scoped_branch_id(auth, branch_id, session=…)` | a foreign/unknown branch on `/dashboard/today`, `/dashboard/period`, `/dashboard/audit`, `/worklist/day`, `/worklist/upcoming`, `/worklist/patients/{id}/appointments` |
| `appt_filters.apply_branch_scope(query, auth, branch_id, session=…)` | the same, for the calendar/week grid, the paged list, the match index and the work-list queries |
| `appt_filters.match_index(…)` | the date index that answers "where else do matches fall" |

Both helpers take `session` as an **optional** argument: with it, the boundary is enforced; without it
(the pure-query use in code that has no connection) the older behaviour stands, so nothing outside the
appointment service changed. Every route in that service passes one.

**Behaviour deltas, stated:**

* `org_admin` (or a platform administrator) naming **another tenant's** branch: `200` with zeros → **404**.
* `org_admin` naming a branch id that **does not exist**: `200` with zeros → **404**.
* Any branch that belongs to the caller's organization: unchanged (`200`).
* Branch-scoped roles (receptionist, branch_admin, doctor, assistant): unchanged — they were already
  refused, and the refusal body is now provably identical to the unknown-branch one.

### 3.3 The scope is published, so a screen can label it

`/dashboard/today`, `/worklist/day` and `/worklist/upcoming` now carry `scope: "organization" | "branch"`,
derived from the same decision that produced the figures (`appt_filters.scope_kind`). The frontend labels
the active scope from this value rather than from the branch it last sent, so a label can never describe a
response the server did not compute.

## 4. The organization-wide default — what the frontend does now

| File | Change |
|---|---|
| `frontend/lib/dashboard.js` | `defaultBranchScope(user, activeBranch)` — `''` (whole organization) for a role the server answers organization-wide for; the branch the session holds for every other role, exactly as before. `scopeOptions(branches, user)` — the "all branches" entry exists only where it will be honoured. `scopeSummary({user, branchId, branches, payload})` — the label, from the **server's** `scoped_branch_id`, with three honest outcomes: organization, branch (named from the roster), none. |
| `frontend/pages/dashboard.js` | the `branchId` state is seeded from `defaultBranchScope`, not from `getActiveBranch()`; the selector renders `scopeOptions`; a new `data-testid="dashboard-scope"` line states the active scope before any figure. |
| `frontend/lib/i18n.js` | `scopeLabel` and `scopeOrganization`, in **both** languages. |

**What is deliberately unchanged.** The header branch context (`AppShell`), the branch-switch endpoint and
the doctor's picker (DR-WORK-03) — the dashboard's scope is a *read* filter and never switches a session.
The queue page remains a one-branch board: there is no merged queue in this product and none was invented.
Branch-admin and receptionist confinement is untouched: their selector offers only their own branch, and
the server narrows them even if no branch is sent.

---

## 5. Tests and results — the commands, and what they returned

### 5.1 Frontend (Node's own runner; no dependency added)

```
cd frontend && npm test
→ tests 840  pass 838  fail 0  cancelled 0  skipped 2  duration_ms 2784
```

20 of the 840 are new (`tests/dashboard-org-scope.test.mjs`), and all 20 ran and passed. The **2 skips**
are pre-existing and identified rather than waved away: `doctors, schedules and facilities compile as JSX`
and `the queue page and the announcement panel compile as JSX` skip themselves because
`next/dist/build/swc` is unavailable in this install. Neither covers the dashboard — see §6.2.

The new module asserts the rules, not the markup: the organization-wide default per role; that a
branch-scoped role keeps the branch it had; that the "all branches" option exists only where the server
honours it; that the label follows the **server's** `scoped_branch_id` even when the client holds a stale
branch; and that every key the scope line uses exists in Bangla and English.

### 5.2 Backend, no database required (disposable SQLite, `.clinerules` §13.5)

```
cd backend; python -m pytest tests/test_dashboard_org_scope.py -q
→ 17 passed in 1.81 s
```

`tests/test_dashboard_org_scope.py` (new) seeds two organizations — the caller's, with **two** branches,
and another tenant with one branch, its own doctor, patient and a same-day appointment — and drives the
real chain (JWT → `get_current_user` → role → branch/doctor scope → route). It proves, in order:

* an `org_admin` whose staff record **and** token carry Head Office is answered for the **whole
  organization** when it names no branch (`total == 5`, `scope: "organization"`, `scoped_branch_id: ""`);
* that organization-wide read excludes the other tenant's row and its branch;
* naming one branch narrows every figure (`total == 3`) and says so (`scope: "branch"`);
* the queue summary, the period figures, the activity panel, the day list and the upcoming totals all
  follow the same scope;
* another organization's branch is **404** on `/dashboard/today`, `/dashboard/period`, `/dashboard/audit`,
  `/worklist/day` and `/worklist/upcoming`, and its body is **byte-identical** to the unknown-branch 404;
* `branch_admin` and `receptionist` are confined to their own branch when they name none, and refused when
  they name another branch of their own organization;
* a doctor's day is still their own (`doctor_scope == [DOC_UTTARA]`) and another branch is still 404.

The pre-existing SQLite suites that exercise the same helpers were re-run unchanged:

```
python -m pytest tests/test_doctor_multibranch.py tests/test_doctor_worklist.py \
    tests/test_doctor_scope_isolation.py tests/test_doctor_schedule_and_queue_scope.py \
    tests/test_doctor_directory_scope.py -q
→ 146 passed in 9.66 s
```

### 5.3 Backend, PostgreSQL-backed (the approved instrument, `amsdp_test` only)

```
cd backend; . ..\_tools\amsdp_test_db_env.ps1 -Verify
→ connected database = amsdp_test; alembic revision = c9a2f4b8d1e7

python -m pytest tests/test_dashboard.py tests/test_security.py tests/test_report_export_api.py \
    tests/test_wave3_qr_workflow.py tests/test_wave3_queue_lifecycle.py -q
→ 116 passed in 61.42 s
```

**This is the batch that returned `1 failed, 115 passed` on 2026-12-03 (D-W3-F1).** With the assertion
corrected against the documented contract it returns **116 passed, 0 failed** — the same five modules, the
same database, the same safety keys, identity proven in-connection before the first test. No migration was
run (`-Migrate` was not passed), no seed, no create/drop; `amsdp` and `amsdp_demo` are unreachable from
that script by construction (`amsdp*_test` name contract), and the live Ubuntu database was not touched.

---

## 6. Status, and what is not verified

### 6.1 The five words

* **IMPLEMENTED** — §3, §4; every changed file is listed in §8.
* **TESTED** — §5: 17 new backend tests, 20 new frontend tests, 146 existing SQLite tests, 116
  PostgreSQL-backed tests, 840 frontend tests. Every named test passes in this tree.
* **DEPLOYED** — **no.** No image was rebuilt, no container restarted, no file copied to the host. The
  Ubuntu host still runs the `99d13ab` images.
* **VERIFIED** — **nothing.** The evidence standard (`.clinerules` §7) asks for a second, independent
  artefact: a browser run, a live API call or a database read. None was performed, because deployment was
  excluded by the approval.
* **ACCEPTED** — **nothing.**

### 6.2 Not verified, and therefore not claimed

* **The rendered scope line was never seen in a browser.** The page contract is asserted against the page
  source (the repository ships no DOM renderer), and the JSX of `pages/dashboard.js` was **not
  machine-compiled** in this run: the two JSX-compilation tests in the suite skip themselves because
  `next/dist/build/swc` is unavailable in this install, and neither of them covers the dashboard anyway. A
  deployment must therefore include a browser check of the scope line and of the selector — that is the
  first thing the next authorised deployment should do.
* **The live figures were not re-measured.** The 0-vs-30 evidence comes from the DR-WORK-03 deployment
  verification (2026-12-03); this record does not assert that `org_admin`'s dashboard now reads 30 on the
  host, because nothing was deployed to observe it.
* **Nothing about production scale, concurrency or load** — one host, and every test scenario is small.
* **Non-doctor multi-branch (Q-3)** remains deferred: the receptionist's selector still offers one branch.
* **D-W3-5 remainder** — the inactive/revoked assignment refusal remains TESTED (SQLite), not verified
  live.
* **R-2** — the duplicate Uttara branch row is still in the demo tenant, disclosed and not cleaned.
* **No migration** was needed or written; there is no schema change of any kind in this package.

---

## 7. Governance and skill compliance (`.clinerules` §6)

**Domains routed (§4):** frontend UI/components; backend API endpoints; authentication, authorisation and
RBAC; multi-tenant data and branch isolation; dashboard/analytics; documentation reading, placement and
publication.

**Documents read and applied:** `.clinerules` (§2 routing, §3 non-negotiables, §4 table, §6 reporting, §7
evidence standard, §9 execution boundaries, §11 placement, §12 reading, §13 environment and database
safety, §14 git authority); `docs/governance/AMSDP_Docs_Index_V1.0.md` (§12 step 3, read first); the
DR-WORK-03 decision brief (§9 and the new §10); the DR-WORK-03 readiness assessment (§6, corrected); the
DR-WORK-03 deployment and live-verification record (§9.2, §10.1, §13.1, §15 — the findings this package
closes); `docs/product/AMSDP_Business_Rules_V1.0.md` §7.4/§7.5/§8.5 (doctor assignment scope); and the
code the change touches (`backend/common/branch_scope.py`, `backend/common/auth.py`,
`backend/common/queue_view.py`, `backend/appointment/{appt_filters,dashboard,worklist,main}.py`,
`frontend/lib/{dashboard,auth,i18n}.js`, `frontend/pages/dashboard.js`).

**Skills:** the §5 registry records **no installed skill packages**; re-checked — there is no
`.clinerules/skills/`, no `.claude/skills/` and no repository `skills/`. **No skill was used and none is
claimed.**

| Non-negotiable (§3) | How this package obeyed it |
|---|---|
| No secret exposed | No credential, token or key was printed, written or quoted. The `amsdp_test` instrument reads the password from the host's gitignored `.env` and never echoes it |
| The UI is never the boundary | The scope is decided server-side; the selector can only offer what `/orgs/{id}/branches` returned; a foreign branch is a 404 whatever the page sends |
| Cross-tenant/cross-branch fails with **404** | New: a *named* branch outside the organization is a non-disclosing 404 on every dashboard and work-list read, proven byte-identical to the unknown-branch answer |
| Tenant key stays `organization_id` | No schema change, no second tenant column, no new query shape |
| Audit append-only; denials recorded | This package writes no audit row of its own; the scratch SQLite files are disposable and the `amsdp_test` run appends only what those suites always append |
| Forward-only, idempotent migrations | None written, none run (`-Migrate` not passed) |
| Never claim an unverified capability | §6.1 keeps DEPLOYED and VERIFIED at no/nothing; §6.2 lists what is not verified |
| Database safety (§13.5) | `amsdp` and `amsdp_demo` were never opened; the only PostgreSQL used was `amsdp_test`, target proven in-connection before the first test |
| No destructive Git (§9, §14.2) | No reset, clean, stash or checkout; publication uses focused commits on `hackathon-mvp` |
| A test is never weakened to obtain a green run | D-W3-F1 was corrected against five stated sources, and the replacement assertion is stricter than the one it replaced (§2.1) |

**Deviations:** none in the deliverable. Two facts are stated rather than hidden — the JSX of the changed
page was not machine-compiled in this run (§6.2: the suite's own SWC-dependent tests skip in this install),
and the live behaviour was not observed because deployment was excluded.

---

## 8. Where this is recorded, and what changed

| Artefact | Location |
|---|---|
| This record | `docs/implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` |
| The decision | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` **§10** |
| The corrected marker and its validation | `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` **§6.1** |
| The deployment record, amended | `docs/deployment/AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` **§17** |
| The ledger | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§80** |
| The roadmap | `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` — Amendment **A-10** (Appendix M) |
| Documentation index | `docs/governance/AMSDP_Docs_Index_V1.0.md` — an `implementation/` row for this record and the revision that registers it |

**Code changed** (no file moved, renamed or deleted; no migration, so no migration-manifest entry):

| File | Nature |
|---|---|
| `backend/common/branch_scope.py` | + `branch_in_organization`, `require_organization_branch` |
| `backend/appointment/appt_filters.py` | optional `session` on `apply_branch_scope`/`scoped_branch_id`, new `scope_kind`, the boundary applied |
| `backend/appointment/dashboard.py` | session passed to the scope decision; `scope` published on `/today` |
| `backend/appointment/worklist.py` | session passed on `/day`, `/upcoming`, patient history; `scope` published |
| `backend/appointment/main.py` | session passed at the two calendar/list scope call sites |
| `backend/tests/test_dashboard.py` | the D-W3-F1 assertion, with the contract written beside it |
| `backend/tests/test_dashboard_org_scope.py` | **new** — 17 tests |
| `frontend/lib/dashboard.js` | `defaultBranchScope`, `scopeOptions`, `scopeSummary` |
| `frontend/pages/dashboard.js` | organization-wide default, gated selector, scope line |
| `frontend/lib/i18n.js` | `scopeLabel`, `scopeOrganization` (bn + en) |
| `frontend/tests/dashboard-org-scope.test.mjs` | **new** — 20 tests |






