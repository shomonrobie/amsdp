# AMSDP — Scheduling branch-picker hardening: test-database safety, bilingual empty state, explicit operating branch

> **Task ID:** `AMSDP-PICK-2026-12-04` (decisions **D-PICK-1…D-PICK-4**)
> **Date:** 2026-12-05 · **Status:** D-PICK-2, D-PICK-3 and D-PICK-4 **IMPLEMENTED and TESTED** in this tree;
> **not deployed**, nothing **ACCEPTED** · **Written under:** `.clinerules` §11 (`docs/implementation/`) and §6
> **Answers:** the Product Owner's approval of 2026-12-04 — *"PRODUCT OWNER APPROVAL — SCHEDULING BRANCH PICKER AND DEMO-DATA HYGIENE"*, decisions D-PICK-2, D-PICK-3 and D-PICK-4, in the execution order it set (D-PICK-2 → D-PICK-3 → D-PICK-4 → D-PICK-1)
> **Sibling document (D-PICK-1, investigation only):** `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`
> **Diagnosis this work follows:** `docs/audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md`
> **Related:** `.clinerules` §13.5 (database safety), §14 (publication), `backend/common/test_safety.py`, `backend/conftest.py`, `backend/pytest.ini`, `backend/tests/amsdp_test_support.py`, `frontend/pages/scheduling.js`, `frontend/lib/auth.js`, `frontend/lib/i18n.js`, `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`

---

## 1. Scope, authority and status

The Product Owner approved four decisions. Three are code work and are delivered here; the fourth
(D-PICK-1, the stray-branch retirement proposal) is an **investigation and a proposal only** and is
delivered as its own document — nothing about that branch was changed.

| Decision | What it asked for | What this work package delivers | Status |
|---|---|---|---|
| **D-PICK-2** | Tests must never write into `amsdp`; PostgreSQL tests use `amsdp_test`; destructive tests verify the real database identity; setup refuses `amsdp`/`amsdp_demo` before writes; fixture cleanup cannot reach the dev/demo database; add regression tests proving refusal happens **before any write** | The guard refuses the reserved names for every test session and for the deleting operations, CI's throwaway database is renamed to `amsdp_ci_test`, and the identity proof runs on the very session that deletes | **IMPLEMENTED + TESTED** |
| **D-PICK-3** | Bilingual Bangla/English empty state when the selected branch has no active doctors or chambers, and it must never appear when the API returned an error | The page keeps three states apart — settling, failed, empty — and renders the approved sentences only from the third | **IMPLEMENTED + TESTED** |
| **D-PICK-4** | Explicit operating-branch selection for organisation admins; no silent branch change; preserve Head Office identity, staff assignments and existing access controls; investigate remembering the last explicit choice; no automatic switching that rescopes other screens | A per-user, page-scoped operating branch that is remembered explicitly and never re-issues a token; the investigation's answer is in §5 | **IMPLEMENTED + TESTED** |
| **D-PICK-1** | Investigate the stray empty Uttara branch; prepare a safe retirement proposal; change nothing yet | `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` — 16 tables, 7 audit rows, 16 foreign keys measured; three options, none executed | **INVESTIGATED, proposal awaiting approval** |

**Nothing in this document is ACCEPTED.** ACCEPTED is the Product Owner's signature (`.clinerules` §7);
IMPLEMENTED means the code is in this tree and reachable, TESTED means the named tests pass in this tree,
VERIFIED means an independent artefact confirms it. The grading table is §9.

**What was deliberately not done.** No database was created, migrated, seeded, reset, dropped or written to.
No service was rebuilt, restarted or deployed. Nothing was run against the Ubuntu host except read-only
`SELECT`s (sibling document §7). No product behaviour outside the three decisions was changed. The two
documentation edits already in the working tree from the diagnosis session — the Docs Index row and the
diagnosis report itself — were preserved untouched (§8.4).

---

## 2. D-PICK-2 — the development database is no longer a test target

### 2.1 What the decision exposed

The guard introduced by approval A-3 (F-1…F-7) did three things: it classified a module by the
*operation* it performs, it required `AMSDP_TEST_MODE` to match, and it required two location keys to
agree with the resolved DSN. It had one hole, and the diagnosis found its consequence in the data:

* `common/test_safety.py` classified **`amsdp` as `guarded`, not `protected`**, and a guarded database
  *passed* a purge or a reset once the three keys agreed (`test_case_6` asserted exactly that). The keys
  said *where*; nothing said *whether this database may be a test target at all*.
* The three keys guarded only the **deleting** operations. A test that merely **inserted** fixtures —
  `ensure_org`, `ensure_branch`, `ensure_doctor`, `ensure_patient` and the rest of
  `tests/amsdp_test_support.py` — was never guarded at all. That is how a stray test-created
  `Uttara Branch` reached the development database of record on 2026-11-15 (sibling document §2).

### 2.2 What changed

| File | Change |
|---|---|
| `backend/common/test_safety.py` | `SERVER_DATABASES = {postgres, template0, template1}`; `PROTECTED_DATABASES` = the demo dataset; `GUARDED_DATABASES` = `amsdp`; `RESERVED_DATABASES` = the union of the three. New `refuse_reserved_database(name, operation)`: reserved names are refused for `purge`/`reset` **even with all three keys correct**, the server's own databases are refused for **every** operation, and `operation="session"` refuses every reserved name. New `verify_session_identity(session, resolved)`: `select current_database()` on the connection that is about to delete. `require()` calls the refusal in place of its old protected-only check. `dsn_in()` was factored out of `resolve()` so the raw DSN has one source. |
| `backend/conftest.py` | The session hook refuses a whole **session** whose target database is reserved, before the first test, for **every** selection — destructive or not — because a fixture insert is not keyed. `_target_or_none()` was replaced by `_resolved_or_none()`, which returns the described target the refusal needs. |
| `backend/tests/amsdp_test_support.py` | `purge_org` now runs **three** checks before the first delete: the target keys, the protected-tenant rule, and `verify_session_identity` on the session it is about to delete through. |
| `backend/seed/seed_demo.py` | `reset()` verifies the connection identity immediately after `require("reset")` and before the first `DELETE`; a mismatch exits with an error and deletes nothing. |
| `.github/workflows/ci.yml` | The CI service container's database is renamed **`amsdp` → `amsdp_ci_test`**, and the health check, `AMSDP_DATABASE_URL`, `AMSDP_TEST_TARGET` and `AMSDP_TEST_CONFIRM` follow it. This is what lets the reserved-name rule be unconditional: CI no longer needs an exception, because it no longer calls its database by the development database's name. The name matches the dedicated-test-database contract already enforced by `_tools/amsdp_test_db_env.ps1` (`amsdp[A-Za-z0-9_]*_test`). |
| `.env.example` | The test-safety block documents the reserved names, the session-level refusal and the identity proof. |

### 2.3 Why the refusal is scoped the way it is

The decision says tests must never write into `amsdp`, and it also says the **approved database access
conventions must be preserved**. Two approved build paths write there on purpose:

* `_tools/amsdp_autostart.sh` seeds `amsdp` (the development database of record) on every start;
* `_tools/init_demo_env.sh` seeds and migrates `amsdp_demo` to build the demonstration dataset.

Refusing the **seed** and **migrate** operations on those two names would have made both documented builds
impossible — the same trap the earlier unconditional demo refusal fell into (recorded in
`PROTECTED_REFUSED`'s own comment). So the scoping is:

| Operation | `amsdp`, `amsdp_demo` | `postgres`, `template0`, `template1` | `amsdp_test`, `amsdp_ci_test`, scratch SQLite |
|---|---|---|---|
| `purge`, `reset` (delete) | **refused** | **refused** | permitted with the three keys |
| `seed`, `migrate` | permitted with the three keys (approved build scripts) | **refused** | permitted with the keys / SQLite allowed |
| any **test session** (pytest) | **refused before the first test** | **refused** | permitted |

The third row is the one that closes the actual defect: a pytest session can no longer be pointed at
`amsdp` at all, so no fixture insert can reach it, whatever the modes and keys say.

### 2.4 Where the identity proof runs, and why not in the session hook

The decision asks that destructive tests "verify the actual database identity before execution". The
first design put that check in the pytest session hook. It was moved, deliberately, to the operation:

* the proof now runs **on the session that is about to delete**, as the first statement that session
  issues (`purge_org`, `seed_demo.reset`). A probe on a separate connection leaves the gap this check
  exists to close: a pool can hand the deletes a different connection from the one that answered;
* a hook-level check would have needed a live server for **every** destructive-class session — including
  the modules whose whole purpose is to prove that a *refusal* happens (`test_purge_org_safety.py`,
  `test_protected_database_refusal.py`). Those must stay runnable in exactly the window where no server
  is reachable; a guard test that needs the thing it guards is not a guard test.

The session hook keeps the check that needs no connection: the reserved-name refusal.

### 2.5 The regression tests (D-PICK-2's explicit requirement)

`backend/tests/test_protected_database_refusal.py` is new and exists to prove **ordering**, not just the
refusal. A `_NoSession` / `_WrongDatabaseSession` tripwire replaces `SessionFactory`, so if a future change
moved the guard behind the first query the test fails with `AssertionError` from the tripwire instead of
`TargetRefused` — the failure names the fault.

| Test | What it proves |
|---|---|
| `test_a_purge_of_a_reserved_database_is_refused_before_any_session[amsdp, amsdp_demo]` | `purge_org` refuses **and** never instantiates a session (the tripwire's call count stays 0) |
| `test_a_reset_of_a_reserved_database_is_refused[amsdp, amsdp_demo]` | `seed_demo --reset`'s operation is refused for both |
| `test_the_servers_own_databases_are_refused_for_every_operation[postgres, template0, template1]` | every mode/operation pair is refused |
| `test_a_refusal_names_the_database_and_never_the_password` | the message names the database and `amsdp_test`, and carries no password |
| `test_the_approved_development_seed_path_is_untouched` | seeding `amsdp` still works (the build scripts keep working) |
| `test_a_dedicated_test_database_still_purges` | `amsdp_test` is not refused — the guard does not break what it exists to permit |
| `test_the_connection_identity_is_confirmed_before_the_first_delete` | keys say `amsdp_test`, server answers `amsdp` → refused, **0** queries issued, session closed |
| `test_a_matching_connection_identity_lets_the_purge_proceed` | a matching identity reaches the delete path (the check is a check, not a barrier) |

`backend/tests/test_test_safety_guard.py` gained the D-PICK-2 matrix (cases 6, 6b–6g), the identity-proof
unit tests, and two session-hook cases: a plain (non-destructive, keyless) selection aimed at `amsdp` is
refused, and the same aimed at `amsdp_demo` cannot be bought back with a correct `AMSDP_TEST_MODE`.

`test_case_6` was **inverted on purpose** and its docstring says why: it used to assert that `amsdp`
passes a purge with all three keys. Leaving a test that documents the old rule would have been a lie in
the suite. `test_purge_org_safety.py`'s `keys` fixture no longer derives its DSN from the ambient
environment — with `amsdp` refused, an ambient default would have made every case there refuse for the
wrong reason and the tenant rule would have stopped being tested.

---

## 3. D-PICK-3 — the bilingual empty state, and the API-failure distinction

### 3.1 The defect the decision names

The diagnosis found the two pickers could not say *why* they were empty. Worse, the page made three
different situations render identically:

| Situation | Before | After |
|---|---|---|
| the reads are still in flight | `doctors = []`, `rooms = []` → pickers empty, no message | no message; `doctorsState.loaded` / `roomsState.loaded` keep the page from claiming anything |
| a read failed (500, 403, network) | `catch(() => setDoctors([]))` / `.catch(() => setRooms([]))` — the failure was **discarded** and the page claimed an empty branch | the server's own sentence is kept and rendered in a `role="alert"` block with a **Retry** button |
| both reads succeeded and this branch really has nothing | the pickers' only hint was `t('assignBranches')` ("Branches and chambers") and the chamber placeholder `t('noChamber')`; neither named the branch or the reason | the approved bilingual sentence, in a `role="status"` block that **names the branch** |

### 3.2 What changed

`frontend/pages/scheduling.js`:

* two terminal states replace the silent catches: `doctorsState` and `roomsState`, each
  `{ loaded, error }`; both reads set `loaded: true` on success **and** on failure, so "settled" and
  "succeeded" are different questions;
* `listsSettled` (both reads settled **and** a branch is selected), `listsFailed` (either error is set) and
  `branchIsEmpty = listsSettled && !listsFailed && (no doctors || no chambers)` — the empty state is the
  **third** state only;
* a `reloadNonce` state and a Retry button re-run both reads without remounting the page;
* the doctor picker's hint is now `t('noActiveDoctors')` — it names the condition instead of pointing at a
  screen ("Branches and chambers") that is not where the delivery happens.

`frontend/lib/i18n.js` — three keys in **both** languages, with the Product Owner's sentences verbatim:

| Key | Bangla | English |
|---|---|---|
| `schedulingEmptyBranch` | এই শাখায় কোনো সক্রিয় ডাক্তার বা চেম্বার পাওয়া যায়নি। অনুগ্রহ করে অন্য শাখা নির্বাচন করুন অথবা শাখার ডাক্তার ও চেম্বার বরাদ্দ পরীক্ষা করুন। | No active doctors or chambers are available in this branch. Select another branch or check its doctor and chamber assignments. |
| `schedulingListsFailed` | ডাক্তার ও চেম্বারের তালিকা লোড করা যায়নি — এটি খালি শাখা নয়, সার্ভার ত্রুটি। আবার চেষ্টা করুন অথবা অন্য শাখা বেছে নিন। | The doctor and chamber lists could not be loaded — this is a server error, not an empty branch. Try again or choose another branch. |
| `noActiveDoctors` | এই শাখায় কোনো সক্রিয় ডাক্তার নেই | No active doctors in this branch |

The failure sentence says *"not an empty branch"* in both languages on purpose: the whole point of the
decision is that the operator must be able to tell the two apart without reading a log.

### 3.3 The test that guards it

`frontend/tests/scheduling-empty-branch.test.mjs` (new, 152 lines) asserts: the empty state is gated on
`listsSettled && !listsFailed`; the two silent catches are gone and their replacements record the error;
the failure block is `role="alert"` with a Retry and a separate `data-testid`; the empty block is
`role="status"` and names the branch; the Bangla and English strings **are the approved sentences** and
differ from the failure strings; and the doctor hint no longer uses `assignBranches`.

---

## 4. D-PICK-4 — explicit operating-branch selection, safely remembered

### 4.1 What the decision required, and what the page already did

The page already let an organisation admin choose an operating branch (the toolbar `<select>`), and the
diagnosis confirmed it works: choosing **Main Branch** shows all eight doctors and their chambers. Two
things were missing against the decision's boundaries:

* the choice was **not remembered** — every visit re-derived it from `getActiveBranch()`, i.e. from the
  session-wide branch context, which is what points at Head Office;
* nothing told the operator that the choice is page-scoped, so "why did the branch change back?" had no
  visible answer.

### 4.2 What changed, and what was deliberately left alone

| File | Change |
|---|---|
| `frontend/lib/auth.js` | `getSchedulingBranch(userId)` / `setSchedulingBranch(userId, branchId)` — a **separate** session-storage key `amsdp_scheduling_branch:<user-id>`, wrapped in `try/catch` like the queue display's device preference, so storage-denied browsing degrades to "no remembered branch" instead of throwing during render. |
| `frontend/pages/scheduling.js` | The initial branch follows a stated priority order — the user's remembered operating branch, then the session's branch context, then the first branch the server listed. The `onChange` handler records the explicit choice and nothing else. A `t('schedulingBranchHint')` caption states that the branch applies to this page only. |
| `frontend/lib/i18n.js` | `schedulingBranchHint` in Bangla and English. |

**Not called, on purpose:** `setActiveBranch()`, and the `POST /api/v1/staff/session/branch` route
`AppShell.switchToBranch` uses. That route re-issues the token, which rescopes **every** screen — exactly
what the decision forbids ("do not introduce automatic branch switching that changes the scope of other
screens or operations"). A test asserts the page contains neither. Head Office identity, the staff record's
own `branch_id`, the permitted-branch set and every server-side check are untouched: the page still reads
only what the API authorises, and a hand-made request for another branch is still a non-disclosing 404.

### 4.3 The investigation the decision asked for: remembering the last explicit choice

| Question | Answer |
|---|---|
| Is there a server-side per-user preference today? | **No.** No `staff_preference`-style table and no column for it exists in `backend/common/models.py`; a durable, cross-device memory would need a new column or table, a migration and an API — none of which this decision authorises. |
| What is remembered now, and for how long? | The choice, **per staff user id**, in `sessionStorage`: it survives reloads and client-side navigations in that tab, and dies with the browser session. |
| Why per user id rather than per tab? | A reception desk shares one browser session across staff. Without the user id in the key, the next person to sign in during the same session would inherit their colleague's chosen branch. |
| Why `sessionStorage` rather than `localStorage`? | `localStorage` outlives logout and would hand a branch choice to whoever uses the machine next. The product already clears all session storage on sign-out (`signOut()`), so the floor for this key is the same as the token's. |
| Why not reuse `amsdp_branch`? | That key *is* the session's branch context and `AppShell` changes it by asking the server for a new token. Writing it from this page would rescope every screen — the boundary the decision draws. |

**Raised, not built:** a durable per-user scheduling preference (server-side, audited, surviving a browser
restart) is the honest follow-up if the Product Owner wants it; it needs its own approval because it is a
schema-and-API change (open item **O-DPICK4-1**).

---

## 5. What this work package does not do

* **Nothing is deployed.** The Ubuntu host still runs the frontend image built on 2026-12-05
  (`e9dee56adedd`) and is still at commit **`8384ef6`**. The empty state, the branch memory and the backend
  guard changes reach the host only through an approved deployment; until then `/scheduling` on the host
  behaves exactly as the diagnosis describes.
* **No database act of any kind.** No create, migrate, seed, reset, drop, or row-level write. `amsdp`,
  `amsdp_demo` and `amsdp_test` were not touched. The only statements issued were `SELECT`s, read-only, in
  the sibling document's investigation.
* **The backend suite was not run against `amsdp` or `amsdp_test`.** The database-backed modules need
  `_tools/amsdp_test_db_env.ps1` and a reachable server; what was run here is the database-free half
  (§6). The DB-backed modules are **unexecuted in this work package** and are reported that way.
* **CI was not observed.** `.github/workflows/ci.yml` now names its database `amsdp_ci_test`; the next push
  is what proves the job is still green. That is an **unverified** change until a run completes (§9).
* **D-PICK-1 changed nothing** — no status, no name, no delete. It is a proposal (sibling document §8).
* **Nothing is ACCEPTED.**

---

## 6. Verification performed (real results, this tree)

Environment: Windows workstation, `E:\amsdp`, Python from the workspace virtualenv, Node 24.

| # | Command | Result |
|---|---|---|
| 1 | `cd backend; python -m pytest tests/test_test_safety_guard.py tests/test_protected_database_refusal.py -q` | **80 passed** (2.86 s) |
| 2 | `python -m pytest tests/test_purge_org_safety.py tests/test_collection_purity.py tests/test_purge_org_contract.py -q` with `AMSDP_TEST_MODE=destructive`, target/confirm `amsdp_test` | **17 passed** (6.74 s) — the 5 purge-safety tests plus the 12 collection/contract tests |
| 3 | `python -m pytest tests/test_demo_dataset_scratch.py -q` (SQLite scratch; proves `seed_demo` still seeds) | **21 passed** (2.16 s) |
| 4 | `python -m pytest --collect-only -q` (whole backend suite) | **2227 tests collected**, exit 0, no database touched |
| 5 | `AMSDP_DATABASE_URL=…/amsdp python -m pytest tests/test_test_safety_guard.py -q` (**the refusal itself**) | **exit 4**, `ERROR: this session would write to a database no test may use… refusing a test session against 'amsdp': it is a reserved database (RESERVED_DATABASES) … D-PICK-2`, `no tests ran in 0.08s` |
| 6 | `Get-ChildItem $env:TEMP -Filter 'amsdp-test-run-*.lock'` after runs 1–4 | **0** lock files left behind |
| 7 | `cd frontend; npm test` | **910 tests, 908 pass, 0 fail, 2 skipped** |
| 8 | `cd frontend; npm run build` | **EXIT=0**; `/scheduling` compiled and listed in the build output — the JSX changes parse and prerender |

Row 5 is the decision's own acceptance test seen from the outside: the guard fires before the first test, so
nothing runs. Rows 1–3, 7 and 8 are the TESTED evidence for the three decisions; rows 4 and 6 are the "nothing
else broke" evidence. **All eight rows were re-run after the publication commit `4cf7e11`** and returned the
same counts; the durations are from that re-run and vary by a second or two between runs.

---

## 7. Files changed

For the code work: **11 modified + 2 new** files. Measured after the commit with
`git diff --stat HEAD~1 HEAD -- .env.example .github/workflows/ci.yml backend frontend`:
**13 files changed, 919 insertions(+), 74 deletions(−)**. The documentation layer of the same commit is measured
separately — `git diff --stat HEAD~1 HEAD -- docs` — as **5 files changed, 1147 insertions(+)**: the two new
documents, the previous session's diagnosis report, Docs Index Revisions 138–139 and register §93.

| File | Change |
|---|---|
| `backend/common/test_safety.py` | +191 lines: the reserved-name model, `refuse_reserved_database`, `verify_session_identity`, `dsn_in` |
| `backend/conftest.py` | +46 lines: the session-level reserved-name refusal, `_resolved_or_none` |
| `backend/tests/test_test_safety_guard.py` | +150 lines: cases 6, 6b–6g, identity proofs, two hook cases, case 6 inverted |
| `backend/tests/amsdp_test_support.py` | +21/−8: the third check in `purge_org` |
| `backend/tests/test_purge_org_safety.py` | +22/−10: the fixture now names a dedicated test database |
| `backend/seed/seed_demo.py` | +14/−4: `reset()` identity proof |
| `.github/workflows/ci.yml` | +21/−8: the CI database is `amsdp_ci_test` |
| `.env.example` | +12/−2: the reserved names are documented |
| `frontend/pages/scheduling.js` | +104/−26: three list states, empty state, retry, branch memory |
| `frontend/lib/auth.js` | +39: `getSchedulingBranch` / `setSchedulingBranch` |
| `frontend/lib/i18n.js` | +13: four bilingual keys |
| `backend/tests/test_protected_database_refusal.py` | **new**, 208 lines |
| `frontend/tests/scheduling-empty-branch.test.mjs` | **new**, 152 lines |

No migration, no `.env`, no credential, no generated artefact (§14.2).

---

## 8. Governance and skill compliance (`.clinerules` §6)

| Item | Application |
|---|---|
| §1 precedence | Verified runtime state first (the diagnosis's evidence), then the Product Owner's D-PICK decisions, then governance, then the adapted engineering rules. No business rule was overridden. |
| §2 routing | Domains: **backend API/service**, **database safety/migrations**, **multi-tenant data**, **frontend UI**, **audit/data integrity**. Read and applied: `docs/governance/AMSDP_Docs_Index_V1.0.md`, the diagnosis report, `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`, and the guard's own citations of `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` §5. |
| §3 non-negotiables | No secret logged or quoted; the refusal messages that carry a target are password-free by construction. Access stays server-side: D-PICK-4 adds no client-side authorisation. Audit append-only: nothing was deleted or rewritten. |
| §5 skills | **No skill package is installed** in this workspace (no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`). Governance documents were used instead; no skill was claimed. |
| §7 evidence | IMPLEMENTED / TESTED / VERIFIED / DEPLOYED / ACCEPTED are kept apart (§9). No test result is quoted that was not run in this tree. |
| §9 execution boundaries | The work exceeded the local model's triage (more than two files, cross-cutting), so it ran on the frontier profile. No destructive Git command was used. |
| §11 output location | Written to `docs/implementation/`; the sibling to `docs/audit/`. Destination names checked for collision before writing; no document moved, renamed or deleted, so no migration-manifest entry is due. |
| §12 reading | The Docs Index was read first; the documents cited above were opened in this session, not remembered. |
| §13.5 database safety | No create/migrate/seed/reset/drop; read-only SQL only, through the container path with `</dev/null`. The stricter rule for **destructive** tests is what D-PICK-2 now enforces in code. |
| §14 publication | One documented work package: tests run, diff reviewed, files staged individually, commit and push to `hackathon-mvp`, SHA recorded in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. |

---

## 9. Evidence grading

| Claim | Grade | Basis |
|---|---|---|
| A pytest session aimed at `amsdp`/`amsdp_demo`/`postgres`/`template*` is refused before the first test | **TESTED** | run 6 (exit 4) and the hook cases in run 1 |
| A purge or reset of `amsdp`/`amsdp_demo` is refused even with all three keys | **TESTED** | runs 1 and 2 |
| A refused purge opens no session and issues no query | **TESTED** | the `_NoSession` / `_WrongDatabaseSession` cases in run 1 |
| The identity proof runs on the deleting session, before the first delete | **TESTED** | `test_the_connection_identity_is_confirmed_before_the_first_delete` |
| The approved build scripts still seed `amsdp` and `amsdp_demo` | **TESTED (unit)** for the guard rule; the **scripts themselves were not re-run** | run 1 case 6b, run 4 |
| The database-backed suite still passes end to end | **UNEXECUTED** | needs `_tools/amsdp_test_db_env.ps1` and the server; not run here |
| CI's renamed database works | **UNVERIFIED** | proven by the next push's job conclusion, not by this tree |
| The scheduling page renders the bilingual empty state only for an empty branch | **TESTED** (source-level contract) + **build-verified**; not yet seen in a browser | runs 8 and 9 |
| The page never rescopes another screen | **TESTED** (source-level: no `setActiveBranch`, no session-branch POST) | run 8 |
| The remembered operating branch is per user and storage-safe | **TESTED** (source-level + Node, where storage is absent) | run 8 |
| Anything is deployed | **NOT DONE** | host untouched at `8384ef6` |
| Anything is ACCEPTED | **NOTHING** | the Product Owner has not accepted this work |

---

## 10. Open items raised by this work package

| ID | Item | Needs |
|---|---|---|
| **O-DPICK4-1** | A durable per-user scheduling preference (surviving a browser restart, visible across devices) does not exist; the current memory is per user, per browser session | Product Owner decision + a schema/API work package |
| **O-DPICK2-1** | CI's renamed database is unverified until the next push completes a run | observation of the CI job |
| **O-DPICK2-2** | The database-backed suite has still not been run in this work package; the modules affected by `purge_org`'s third check are the 31 that call it | an approved `_tools/amsdp_test_db_env.ps1` run |
| **O-DPICK3-1** | The empty state is proven by source-level tests and a build, not by a browser run on the host; it becomes visible there only after an approved frontend deployment | deployment approval |
| **O-DPICK1-1…4** | The branch-retirement findings, including an **audit-fidelity defect** in `PATCH /api/v1/branches/{id}` (`before` is built after the mutation) | see the sibling document §9 |

Carried unchanged from the diagnosis: **F-6** hydration warnings, **O-D1-3** publish panel, live Retry,
**O-P2-3**, **O-P2-5**, **R-4**, **O-D1-2b**, **O-D1-7**, and the F-1…F-7 test-database harness items that
the decision's D-PICK-2 has now partly answered.

---

## 11. Publication (`.clinerules` §14)

One commit, **`4cf7e11080c35e6fd321ba3105273f2e9d2d1c56`** (`4cf7e11`), 18 files, **+2066 / −74**, on
`hackathon-mvp`; pushed `b33e78a..4cf7e11` and verified with `git ls-remote origin hackathon-mvp`, which
returned the same SHA from the remote — an independent read, not the local tracking ref. The working tree was
clean immediately after (`git status --porcelain` empty).

**The layer boundary, stated because it is a deviation.** `docs/governance/AMSDP_Docs_Index_V1.0.md` carries
both Revision 138 (the diagnosis report, uncommitted from the previous session) and Revision 139 (this work
package) in one file; splitting them would need partial-file staging, which §14.2 forbids in spirit. The commit
therefore contains two enumerable layers: *(a)* the previous session's completed diagnosis documentation —
`docs/audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md` and its Docs Index row, unmodified
here — and *(b)* this work package. Nothing else is in it, no prohibited file is in it, and no file was
deleted, renamed or rewritten.

**The correction this section records.** Section 6's figures were re-run and re-measured *after* the commit and
are unchanged in count; section 7's `git diff --stat` figure was wrong in the first draft (**12 files / 602
insertions**, which was an estimate rather than a measurement) and now states the measured **13 files / 919
insertions** for the code layer plus **5 files / 1147 insertions** for the documentation layer. The counts in
sections 1–5 and 10 were not affected.

---

*End of report. Nothing here is ACCEPTED; acceptance is the Product Owner's act (`.clinerules` §7).*
