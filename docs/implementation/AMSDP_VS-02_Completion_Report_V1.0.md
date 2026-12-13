# AMSDP — VS-02 Completion Report V1.0
## Organisation Profile, Organisation Types and the Facility Hierarchy

| | |
|---|---|
| **Slice** | `VS-02` — *Organisation profile, organisation types, branches/facilities, optional floors and rooms* (`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §`VS-02`, P1–P13) |
| **Predecessor** | `VS-01` — `ACCEPTED` by the Product Owner before this slice began |
| **Authority to work** | the standing AI Delegation Loop (`AMSDP-AI-DELEGATION-LOOP-001`); `.clinerules` §2–§9 for implementation, §14 for publication |
| **Date** | 2026-12-13 |
| **Status** | **`READY FOR PO REVIEW`** — this report accepts nothing and authorises nothing |
| **Levels reached** | `IMPLEMENTED` · `TESTED` — **not `VERIFIED`** (nothing deployed, no browser driven) · **not `ACCEPTED`** |
| **Where written** | `docs/implementation/` per `.clinerules` §11; registered in the Docs Index and the Work Package Execution Register. **No migration** was written or applied, so no migration-manifest entry is owed (§11, §13) |

---

## 1 — What this report is, and what it is not

This is the acceptance-facing account of `VS-02`: what changed, what proves it, what failed while it was being
written, and what is deliberately not claimed. It is written so the Product Owner can accept or reject the slice
without re-deriving any of it and without trusting a summary.

It is **not** a design document (the design is the task list's `VS-02` and the owner decisions `POB-01`/`POB-02`),
**not** a deployment record (nothing was deployed), and **not** a claim of verification. Every figure below was
observed in this session and is stated with the environment it came from (`.clinerules` §7).

---

## 2 — The slice in one page

The objective (`P1`) is an organisation that carries a type and an **optional** facility hierarchy an administrator can
manage without being forced to populate levels the organisation does not use. The user-visible outcome (`P2`) is an Org
Admin who picks the type, adds branches, and optionally floors and rooms — while an independent doctor's chamber works
fully with none of them.

The work was planned as seven units before any code was written, and each landed against a paragraph of the slice:

| Unit | The slice's requirement | What actually shipped |
|---|---|---|
| `T1` | P4 — type *stored as data and validated against the approved set* | `common/config.py` gains `ORG_TYPES`, `ORG_TYPE_DEFAULT`, `ORG_TYPE_LABELS`, `ORG_TYPE_ALIASES`, `normalise_org_type()`, `is_supported_org_type()`; `organization/main.py` validates every create and every update and refuses anything else with a 422 that **names the approved four** |
| `T2` | P7.5 — a duplicate branch code is a *deterministic, client-visible conflict, not a `500`* | 409 from a case-insensitive pre-check **and** from an `IntegrityError` handler, on both `/api/v1/branches` and `/api/v1/orgs` (whose `code` had the same defect) |
| `T3` | P7.2 / P4 — a chamber works with *zero floors and zero rooms*; floors and rooms optional at every level | proven, not changed: the hierarchy was already optional. The slice adds the tests that make the property enforceable (`TestChamberWithoutFloors`, three tests) |
| `T4` | P4 / P7.4 — *deactivate, never delete*; counts verified unchanged | status vocabulary restricted to `active`/`inactive`; deactivation tested with before/after row counts, the branch row and every staff and facility row intact |
| `T5` | P7.3 — cross-tenant **and cross-branch** writes are `404` **and are audited** | branch writes now run `require_branch_access` after the row load; the live cross-branch path (facility writes, which a branch admin *does* hold) is proven end to end with its denial row |
| `T6` | P4 — settings *stored here, activated later, never silently switched on* | a `config` blob at provisioning is refused (422); a newly provisioned organisation has doctor queue-calling **off**, because `DOCTOR_ONLY_FACILITY_TYPES` is still empty |
| `T7` | P11 — admin forms mobile-first and keyboard-usable, Bangla and English on every label | `frontend/lib/organization.js` (the pinned mirror), the type select and profile edit on `/orgs`, retire/restore on `/branches`, five new bilingual keys, and `tests/organization.test.mjs` |

**No schema change was required.** `5f3fce6757cf` already creates `organizations`/`branches` with
`facility_type` and `status`; `f7d2b4c6e8a1` already creates the facility hierarchy. `GATE-MIG` is therefore **not
engaged** by this slice — nothing was migrated, and `alembic_version` was read once, read-only, and was not modified.

**No live or demo business data was changed.** `GATE-BIZDATA` is not engaged: nothing was created, edited, deactivated or
retired in `amsdp` or `amsdp_demo`, and `P5`'s explicit exclusion was honoured — **the stray Uttara branch was not
touched** by this slice.

---

## 3 — The five acceptance criteria, each against the artefact and the run

| Criterion (`P7`) | What satisfies it | Evidence |
|---|---|---|
| **1.** Every approved organisation type is creatable and **visibly distinct** in the UI | `TestOrganisationTypes` (10 tests): all four slugs are creatable, the stored value equals the slug, the read returns it, the three input aliases are normalised onto slugs, an unapproved type is refused **and nothing is left behind**, the refusal names all four, the default is the column default, a type **change** is audit-snapshotted on both sides, and a receptionist cannot change it. `frontend/lib/organization.js` renders the type column and both dialogs; `tests/organization.test.mjs` pins the mirror against the Python constants and asserts the page shows the stored type | backend module: **32 passed** (twice, on the finished tree); frontend: **16 passed**; full frontend suite **1066 passed / 0 failed** |
| **2.** A chamber is created and used with **zero floors and zero rooms** | `TestChamberWithoutFloors` (3 tests): an `independent_doctor` organisation is provisioned, a branch is added, the facility tree answers `floors: []`, `departments: []`, `rooms: []` — an empty structure is **not an error** and nothing is auto-created; every read that needs a branch still answers 200; a room may exist with no floor and no department (`floor_id`/`department_id` null on the way in and in the read) | same module run |
| **3.** Cross-tenant **and cross-branch** writes return `404` **and are audited** | `TestStructuralWriteScope` (6 tests). Cross-tenant: a foreign branch `PATCH` and a foreign facility `POST` both answer `{"detail": "not found"}` — indistinguishable from a missing id — the row is untouched, and exactly **one** `request.denied` row is written, attributed to the caller's own tenant with `reason = "denied status=404"`. Cross-branch, live: a branch administrator (who **does** hold `facility.manage`) is refused a room in the other branch with the same 404 and its own denial row, and the same call on **its own** branch returns 201 — so the 404 is scope, not capability. The branch-scope helper's contract is pinned directly, including the `403 "branch scope required"` case that must **not** become a 404 because it discloses nothing about another tenant | same module run |
| **4.** Deactivating a branch removes it from selectors while appointments, staff and history stay intact — **counts verified unchanged** | `TestDeactivationPreservesRecords` (3 tests): before/after counts of branches, staff, floors, departments and rooms are **identical**; the branch row keeps its identity, name and code, so every historical reference still resolves; `?status=active` excludes the retired branch from the operating list while the unfiltered catalogue still shows it (it must, or it cannot be restored) and `/me/branches` stops offering it; an unknown status is refused with a 422 that names the two accepted values instead of being stored | same module run |
| **5.** A duplicate branch code is a deterministic, client-visible conflict, not a `500` | `TestBranchCodeConflict` (4 tests): the second create answers **409** with a message naming the code, the conflict is **case-insensitive** (`MAIN` vs `main`), and the same code is still allowed in **another** organisation (the constraint is per-organisation) | same module run |

Two further properties belong to `P4` and are pinned in the same module rather than left as prose:
`TestSettingsAreNotSilentlyOn` (a `config` blob is refused at creation; a fresh organisation has doctor queue-calling
**off**) and the status/type vocabulary assertions in `TestDeactivationPreservesRecords` and `TestOrganisationTypes`.

---

## 4 — What changed in code

### 4.1 `backend/common/config.py` (+101 lines)

`ORG_TYPES` (four slugs, in interface order), `ORG_TYPE_DEFAULT` (`hospital` — the column's own default, so
provisioning without a type behaves exactly as before), `ORG_TYPE_LABELS` (both languages, so a report or a future
server-rendered surface never re-invents the vocabulary), `ORG_TYPE_ALIASES` (input spellings only), and two functions:
`normalise_org_type()` — which **never guesses** and returns `""` for anything unrecognised, so a caller must refuse
rather than silently store — and `is_supported_org_type()`.

Three decisions are recorded in the module itself, because each is a place where a plausible alternative was worse:

1. **`hospital` and `clinic` are kept as slugs, not renamed.** Existing rows already hold them; validating a column by
   rewriting its values is exactly what `P10` forbids ("existing branch rows preserved, never rewritten").
2. **Aliases are input-only.** `"Chamber"`, `"Diagnostic Centre"` and `"Independent Doctor / Chamber"` are accepted on
   the way in and normalised onto the canonical slug, so the column cannot accumulate a second vocabulary.
3. **The vocabulary is not a privilege.** `DOCTOR_ONLY_FACILITY_TYPES` stays empty: storing
   `independent_doctor` does not switch doctor-only queue calling on. That remains the Product Owner's separate decision
   (owner decision D), and `T6` proves the default is still off.

*Vocabulary authority:* `POB-01` names four types. The task list's `P2` phrase "independent doctor, chamber" reads as a
fifth item; the owner decision is the authority, so it is **one** type with `chamber` as an accepted input alias. The
report states this rather than silently choosing, because it changes what the interface offers.

### 4.2 `backend/organization/main.py` (+200 / −14 lines)

* **Type and status vocabulary at the write path** — `_clean_org_type()` turns `normalise_org_type()`'s "not approved"
  answer into a 422 naming the approved four; `_clean_status()` restricts a status to `("active", "inactive")`. A typo
  (`"Active"`, `"suspend"`) used to be **stored verbatim** and was then invisible to every `status == "active"` filter —
  a record that exists and cannot be found is worse than a rejection.
* **`_refuse_settings_at_creation()`** — a non-empty `config` on `POST /api/v1/orgs` is refused. Every setting this
  platform has is written through its own audited endpoint; accepting a blob at provisioning would be a second,
  **unaudited** write path that could enable a policy with no `*.updated` event naming an actor. An empty object is
  allowed because it asks for nothing.
* **`_code_taken()`** — a case-insensitive duplicate check. Both constraints compare exactly, so `main` and `MAIN` were
  both accepted while reading as the same code to a person, and a branch code is part of the public queue-display URL.
  Stored values are **not** rewritten; existing rows keep the casing they were created with.
* **409 instead of 500** — the pre-check gives the deterministic conflict; an `IntegrityError` handler closes the
  two-concurrent-creates race with the same message. Applied to `/api/v1/branches` (P7.5) and to `/api/v1/orgs`, whose
  platform-wide unique `code` had the identical defect.
* **`facility_type` joins `_ORG_AUDITED_FIELDS`** — the field moved out of the "the endpoint cannot change it" list
  because it now can, so a type change appears in the trail as `before.facility_type → after.facility_type` instead of
  being an untracked edit. The comment that used to justify its absence was rewritten rather than deleted quietly.
* **`require_branch_access` on `PATCH /api/v1/branches/{branch_id}`** — after the row is loaded, the same order
  `organization/facility.py::_scoped_branch` uses. **Stated precisely:** no role today both holds `branch.manage` and
  carries a branch-stamped token (`branch_admin`, the only branch-scoped administrator, does not hold `branch.manage`),
  so the gap was not reachable — it was **one future grant away** from being reachable, and the route is where the check
  belongs. The helper's contract is pinned by a test so it is neither unreachable *and* untested code nor a claim of a
  fix to a live hole.

### 4.3 `backend/organization/tests/test_org_update_audit.py` (+10 / −4 lines)

The module keeps a **literal** copy of the audited field set on purpose ("if the service's set drifts from the
endpoint's, this module says so"). `facility_type` was added to the literal, `BASE_STATE` now names the seeded type
explicitly, and the six-field test changes it. The drift-catcher caught its own gap here — see §6.3.

### 4.4 Frontend

`frontend/lib/organization.js` (**new**, 67 lines) — the mirror of the server vocabulary with `isOrgType()`,
`orgTypeLabel()` and `orgTypeOptions()`. An unknown stored value is **echoed**, never guessed: a legacy row keeps
showing what the database holds.

`frontend/pages/orgs.js` — a type select in the create dialog **and** in a new edit dialog that `PATCH`es
`/api/v1/orgs/{org_id}` (name, type, status, address); a type column in the table; the create button now asks for
`platform.admin` (what `POST /api/v1/orgs` actually checks, `POB-29`) and the edit action for `org.manage`, instead of
the old `role === 'super_admin'` guess. The create body carries the profile only — no `config`.

`frontend/pages/branches.js` — a retire/restore action per row (`PATCH` with `{status}`), both directions offered,
gated on `can('branch.manage')`. A retired branch stays visible on this screen because the unfiltered catalogue is what
makes it restorable; nothing in the page deletes.

`frontend/lib/i18n.js` — five keys in **both** languages: `orgTy`, `orgE`, `brnRetire`, `brnRestore` and a reuse of the
existing `saveFailed` (adding a second copy of it was caught by the dictionary's own duplicate-key guard — §6.4).

`frontend/tests/organization.test.mjs` (**new**, 16 tests) — parses `backend/common/config.py` and fails on any
divergence in either direction, exactly as `permissions-mirror.test.mjs` does for the role matrix; then pins the helpers'
contract and the two screens' behaviour as source-level assertions.

---

## 5 — Evidence ledger (`.clinerules` §7)

**Environment, stated once.** Every backend run used the dedicated test database `amsdp_test` on the Ubuntu host
(`192.168.68.108:5433`, PostgreSQL in compose service `db`) as the least-privilege role `amsdp_test_runner`
(`NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`), prepared by `_tools/amsdp_test_db_env.ps1`. The script's `-Verify`
probe proved the target **from inside the connection**: `connected database = amsdp_test; role = amsdp_test_runner;
alembic revision = d1a4c7e92b38; least-privilege check: role amsdp_test_runner holds no superuser/createdb/createrole`.
**No run touched `amsdp` or `amsdp_demo`** (`.clinerules` §13.5, D-PICK-2); the suite's own session hook would have
refused it. No credential was printed, written to a file or passed as an argument.

| Run | Command (abbreviated) | Result |
|---|---|---|
| The slice's own module, first complete execution | `pytest organization/tests/test_vs02_… -q` | **27 passed, 3 failed** — see §6.1 |
| Same, after the two corrected assumptions | same | **31 passed, 1 failed** — see §6.2 |
| Same, after the fixture fix | same | **32 passed** (74.30 s) |
| Same again, to prove the module is re-runnable | same | **32 passed** (70.08 s) |
| Slice module + organisation/branch audit regression | `pytest test_vs02_… test_org_update_audit test_branch_retirement test_organization -q` | **78 passed, 0 failed** (153.77 s) |
| Denials, facility, branch-read and doctor-scope regression | `pytest tests/test_denial_audit tests/test_facility_doctor tests/test_branch_read_authorization tests/test_doctor_scope_isolation -q` | **133 passed, 0 failed** (46.29 s) |
| **Backend total on the finished tree** | the two commands above | **211 passed, 0 failed** |
| Frontend, whole suite | `cd frontend && npm test` | **1068 tests: 1066 passed, 2 skipped, 0 failed**, exit 0 (the two skips are pre-existing) |
| Frontend, the slice's new module | `node --test tests/organization.test.mjs` | **16 passed** |
| Frontend build (page syntax and prerender) | `npm run build` | **Compiled successfully**; `/orgs` and `/branches` in the route table |

**Why 211 rather than a full-suite sweep.** The eight modules above are the ones this slice's code can reach: the two
organisation services, the branch lifecycle, the organisation update audit, the denial hook, the facility write paths,
the branch-read authorization from `VS-01` and the doctor-scope isolation. A full sweep of the ~500-test backend suite
was **not** run and is **not** claimed; modules in `seed`/`migrate` mode were not run at all.

**What `VERIFIED` would need.** A deployed instance reading the published commit, a health/readiness response from it,
and a browser driving `/orgs` and `/branches` with both roles. None of that happened: the frontend was built locally and
nothing was deployed (`.clinerules` §15 permits a routine deployment; it was not made, so nothing here is `VERIFIED`).

---

## 6 — Every failure this work produced, and what each one changed

Five runs failed before the slice was green. They are listed because a report that shows only passes cannot be checked.

### 6.1 Three failures in the first execution

* **Two tests asserted that a `branch_admin` could not edit a branch outside its own branch — expecting a 404. The
  server answered 403.** The tests were wrong, not the server: `branch_admin` has never held `branch.manage`
  (`common/permissions.py`), so the capability gate answers before a branch is loaded, and it answers the same way for
  an existing branch, its own branch and a branch that does not exist — which is *stronger* than the 404 the test wanted,
  because it discloses nothing at all. The two tests were replaced by: (a) a capability-refusal test that asserts the
  indistinguishability explicitly and the single denial row it writes, (b) the positive control that an `org_admin` may
  edit the branch, (c) a **live** cross-branch write refusal on the facility path — where a branch admin *does* hold the
  capability, so the 404 really is the scope check — with its own-branch 201 as the contrast, and (d) a direct test of
  `require_branch_access`'s contract, because the check on `update_branch` is currently unreachable through HTTP and
  unreachable code that is also untested is how a guard rots.
* **One assertion expected the words "active or inactive" in a 422.** The implementation says
  `status must be one of active, inactive`. The test was corrected to the exact sentence, because the message is the
  contract a client reads.

### 6.2 One failure in the second execution

A floor created by the same test in the **previous run** made the next run answer 409 — `purge_org` deliberately keeps
**reference** rows (branches, floors, rooms) because the audit trail references them. The fixture's own comment said so
for branch status but not for the facility structure; the test now uses a unique name (and the fixture comment records
why). The module was then run twice back-to-back, and passes both times — re-runnability is a property, so it is
demonstrated rather than assumed.

### 6.3 One failure in the neighbouring module

`organization/tests/test_org_update_audit.py` failed with *"facility_type changed in the database but the event shows the
same value on both sides"*. This is the drift-catcher working exactly as designed: adding `facility_type` to the
service's audited set without teaching the test to *change* it left a field whose before and after were identical. The
seeded state now names the type explicitly (`BASE_STATE`), and the six-field test changes it. The module went from
**9 passed / 1 failed** to **10 passed**.

### 6.4 One failure in the frontend suite

The whole-suite run failed on `i18n-coverage.test.mjs`: *"duplicate keys in the bn block: `saveFailed`"*. The dictionary
already carried `saveFailed` in both languages; adding my own copy was both a duplicate and a second, differently worded
Bangla sentence for one idea. The duplicate was removed and the existing key reused. **No expectation was weakened** —
the guard found a real defect in my edit.

### 6.5 One failure in the new frontend test

`ORG_TYPES` parsed as sixteen entries because the helper looked for the first `\n}` after the declaration, and a tuple
ends with `)`. The helper now takes its closing delimiter as a parameter. Worth recording because a loose parser would
have made the mirror test pass while comparing the wrong things — a green test that proves nothing.

**A tooling note, because it cost real time.** The first execution was launched without the test-database environment and
produced no visible output; two orphaned `pytest` processes were found and terminated, and every run after that was
redirected to a log file and read back. The lesson is in the procedure, not in the code: a suite is run **through**
`_tools/amsdp_test_db_env.ps1` and its output is captured, so "no output" can never be mistaken for "still running" or
for "passed".

---

## 7 — What this report does not claim

1. **Not `VERIFIED`.** Nothing was deployed, no health or readiness endpoint was read, no browser was driven. The
   frontend was compiled locally (`npm run build`) and that is all.
2. **Not `ACCEPTED`.** Acceptance is the Product Owner's act.
3. **No migration.** No table or column was added; `GATE-MIG` is not engaged. Two migrations that already existed
   (`5f3fce6757cf`, `f7d2b4c6e8a1`) carry every field this slice uses.
4. **No business data changed.** No organisation, branch, staff, patient or facility row was created, edited or retired
   in `amsdp` or `amsdp_demo`. The Uttara branch was not touched (`P5`).
5. **Not a full-suite regression claim.** 211 backend tests across the eight reachable modules, not the whole suite.
6. **`branch_admin` today cannot edit a branch at all** — not because of this slice, but because it does not hold
   `branch.manage`. `P3` describes a Branch Admin acting "own branch only"; for branches that is satisfied by refusing
   the act entirely, and for **facility** writes it is satisfied by the scope check that this slice proves. If the
   Product Owner wants a branch administrator to be able to **edit its own branch**, that is a permissions decision
   (`POB`), not a defect in this slice, and it would then exercise `require_branch_access` on that route.
7. **`ORG_TYPES` is a validation vocabulary, not a privilege.** Nothing in the interface or the API derives a behaviour
   from the type. The doctor-only queue-calling policy remains the Product Owner's open decision (owner decision D) and
   is still off for every organisation.
8. **The `config` refusal is a narrowing, not a removal.** A client that used to provision a settings blob will now get a
   422 and must use the settings endpoints. No frontend page sends one (checked: `frontend/pages/orgs.js` sends the
   profile only, and the test asserts it).

---

## 8 — An observation the next migration-owning slice should read

While confirming that the test database's schema covered this slice, `backend/alembic/versions/` was read offline (no
`alembic` command was run, no revision was applied). It reports **two heads**:

* `d1a4c7e92b38` (`add_schedule_change_requests`) — the revision `amsdp` and `amsdp_test` both hold, and the head the
  services run against;
* `f8a2b3c4d5e6` (`add_platform_audit_events`, parent `f8a1b2c3d4e5`, parent `e6c1a9b3d5f8`) — an **unmerged side
  branch**, so nothing points at it and `alembic upgrade head` would have two candidates.

This is **pre-existing and untouched by `VS-02`** (no migration was written, applied or reverted). It is reported
because the next slice that owns a schema change will meet it, and because a "two heads" state must be resolved by an
explicit merge revision — never by deleting a revision, and never as a side effect of an unrelated task.

---

## 9 — Governance and skill compliance (`.clinerules` §6)

### 9.1 Documents applied, by the §4 routing table

| Domain the task touched | Governance read and applied |
|---|---|
| Organisation/branch **API endpoints** | `saas-application-security.md` (adaptation in the assessment §3), Business Rules Parts II–X, the slice's `P1`–`P13` |
| **Authentication / RBAC** on the branch write | `saas-auth-and-authorisation.md` (adapted), `common/permissions.py`, `common/auth.py` (`require_org_access`, `require_branch_access`, `is_org_admin`), `VS-01`'s authorization evidence report |
| **Multi-tenant isolation** | `saas-multitenant-data.md` (adapted), the fail-closed 404 rule (`.clinerules` §3), `VS-01`'s forged-tenant evidence |
| **Audit and denials** | `saas-observability.md` (adapted), `common/audit.py`, `common/denial_audit.py`, Business Rules Part X |
| **Schema/migrations** | `saas-multitenant-data.md` §4–5, the Alembic chain — read only; **nothing changed**, `GATE-MIG` not engaged |
| **Frontend UI / i18n** | `saas-frontend-ux.md` (adapted), the UI/UX assessment, `frontend/lib/i18n.js` and the existing page conventions |
| **Database access while testing** | `.clinerules` §13 and `_tools/amsdp_test_db_env.ps1`; the runbook's Amendment A-1 was followed, not re-derived |
| **Publication** | `.clinerules` §14 |

### 9.2 Skills

**No skill package is installed in this workspace** (`.clinerules` §5 — verified: no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). No skill was used and none is claimed. The governance documents above plus the
existing code style served that role, and the compliance statement says so rather than implying a skill was invoked.

### 9.3 Evidence that the instructions were followed

* **Server-side authority only.** Every scope decision in the new tests is made by the server from the token; no test
  proves anything by hiding a button. The one place the frontend gates (`can('branch.manage')`, `can('org.manage')`,
  `can('platform.admin')`) mirrors the route's own capability, and the test asserts the mirror matches the server.
* **Cross-tenant and cross-branch refusals are 404 and are recorded.** Asserted with the row count of `request.denied`
  before and after, the actor and tenant attribution, and the exact `reason` string.
* **Nothing deleted, nothing truncated.** `purge_org` deletes only this slice's throwaway tenants in `amsdp_test`;
  reference rows were deliberately left in place and the tests were written to be re-runnable rather than to clean up
  after themselves by rewriting history.
* **No secret travelled.** The credential was read from the host over SSH inside `_tools/amsdp_test_db_env.ps1`, never
  printed, never written to a file, never passed as an argument; the probe printed a database name, a role name and a
  revision — nothing else.
* **No destructive Git, no history rewrite, no force-push.** Files were staged by path; the diff was inspected before
  each commit.

### 9.4 Deviations and unresolved items

* **One deliberate narrowing of an existing endpoint** (a `config` blob at provisioning is now a 422). It is required by
  `P4` and is stated in §7.8 rather than slipped in.
* **One added defence-in-depth check** on a route no current role can reach with a mismatched branch. Recorded in §4.2
  and §7.6 instead of being described as a fixed vulnerability.
* **`VT-OPEN-1` (new):** whether a branch administrator should hold `branch.manage` for its own branch is a Product
  Owner permissions decision, not a code defect — carried forward, not decided here.
* **`VT-OPEN-2` (new):** the two Alembic heads described in §8 need a merge revision before the next schema change. Not
  resolved here because doing so would be a migration, which `.clinerules` §15.3 keeps under separate approval.

---

## 10 — Git publication record

*(Completed after publication; see the Docs Index revision and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
for the same SHAs.)*

| SHA | Subject |
|---|---|
| `c3632d2` | `feat(vs-02)` — the type vocabulary, the validated write paths, the 409 conflicts, the branch-scope check, the `VS-02` test module and the frontend mirror/pages/tests (one import-closed layer: `organization/main.py` is written by `T1`–`T6` and a partial commit would not import) |
| *(this document's commit)* | `docs(vs-02)` — this report, Docs Index Revision 184, the register entry `§125` and the audit drift-catcher's own fix |

**Status: `READY FOR PO REVIEW`.** `VS-03` is **not started** and must not start before this slice is accepted.
