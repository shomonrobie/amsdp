# AMSDP — VS-01 Authorization Evidence and Status Report — V1.0

> **This is not a completion report.** VS-01 is **partially** satisfied. Two of its seven acceptance criteria are **unmet** (§5), and this document says which and why rather than presenting a green slice.

| Field | Value |
|---|---|
| **Document ID** | `AMSDP-VS-01-AUTHORIZATION-EVIDENCE-2026-12-11` |
| **Version** | 1.0 |
| **Date** | 11 December 2026 |
| **Author** | Cline (agent), Windows development workstation, `E:\amsdp` |
| **Slice** | `VS-01` — identity, tenant context, authorisation matrix and denial-audit foundation (`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6) |
| **Authority** | `AMSDP-AI-DELEGATION-LOOP-001` as exercised by directive `AMSDP-PO-EXECUTION-RESUME-01` §4–§5 |
| **Status** | `PARTIALLY IMPLEMENTED · TESTED (6 criteria met, 1 unmet) · NOT VERIFIED live · NOT ACCEPTED` — **amended 2026-12-13** (§1A, §1B) |
| **Supersedes** | Nothing. `AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` recorded `BLOCKED` and remains the record of that moment; its Amendment A-1 records the gate changes |

---

## 1. What this cycle did

1. **Verified the gate ledger** — four of the six gates VS-01 names are now passed (§2).
2. **Inspected the existing implementation before changing it**: `common/auth.py` (the whole request-context path), `common/permissions.py` (`check`, `check_granted`, `DELEGABLE_CAPABILITIES`), `common/models.py` (`StaffUser`, capability grants, doctor assignments), `identity/routes.py`, `tests/amsdp_test_support.py`, and the existing suites that already cover parts of the slice.
3. **Wrote one new test module** — `backend/tests/test_vs01_tenant_authorization.py` (7 tests) — because **three of the seven criteria had no test at all**: token expiry, account deactivation as a revocation lever, and the username uniqueness constraint under concurrency.
4. **Changed no application behaviour.** This cycle added evidence, not features. One behaviour gap found while reading is recorded as `V1-OPEN-1` instead of being silently "fixed" (§6).

## 1A. Amendment of 13 December 2026 — `F-2.3` remediated, criterion 4 proved

The cycles after 11 December continued `VS-01` under directive `AMSDP-PO-EXECUTION-RESUME-01` §2–§4. Three
authorisation findings were closed, one acceptance criterion moved from *unmet* to *met*, and the intermittent
denial-audit failure was investigated and hardened. **This is still not completion**: one criterion is partially met and
the two remediations that need a Product Owner decision were deliberately not taken (§6, `V1-OPEN-2`).

1. **`WPA-1` `F-2.3` — the ten open scheduling reads — REMEDIATED, in one piece as `WPA-1` required.** `schedule.read`
   was granted to `receptionist` (`backend/common/permissions.py`) **and** all ten reads were gated on it in the same
   change (`scheduling/main.py`, `sessions.py`, `blocks.py`, `requests.py`). Neither half ships alone: the gate without
   the grant stops the front desk taking bookings, the grant without the gate changes nothing. `assistant` was
   deliberately **not** granted — it holds no `appointment.create` and authors no session — and the exclusion is now
   pinned by a test rather than left implicit.
2. **`F-2.5` and `F-2.6` — the five zero-regression declarations — REMEDIATED.** The three organisation-configuration
   reads declare `facility.read` and the two queue reads declare `queue.view`. All six tenant roles already held both, so
   no role's reach changed; the boundary is simply explicit, and a future role without those capabilities is excluded.
3. **Criterion 4 — proved as a safety property.** The only token-reissue route
   (`POST /api/v1/staff/session/branch`) refuses a branch from another organisation with the non-disclosing `404` and
   re-derives the token's `org` claim from the **account row**; the published request body has no organisation field at
   all. A positive *switch organisation* control cannot exist yet (POB-16 needs per-organisation membership, which is
   VS-04's schema), so the dependency is named instead of invented — `V1-OPEN-3` is reclassified from "feature work in
   VS-01" to "**blocked on VS-04**".
4. **`V1-OPEN-5` — diagnosed and fixed, and the first two hypotheses were wrong.** The failure **reproduced once**
   during this cycle, and this time its output was captured: `assert denials[-1].get("status") == 403` → **`assert 404 ==
   403`**. The row *count* assertion passed; the **status** assertion read a row from a different route. The cause is a
   test defect, not timing and not the product: `_denials()` read
   `…filter(action="request.denied", organization_id=ORG).all()` with **no `ORDER BY`**, and that organisation's denial
   set holds several routes and several statuses for the same route — a read-only query of `amsdp_test` counts
   `POST /api/v1/schedules` **403 × 54 and 422 × 23** alongside `queue/enqueue`, `appointments` and
   `staff/session/branch` rows. PostgreSQL may return those rows in any order, so `rows[-1]` was sometimes an older 404
   from another test in the same module. The fix is an explicit `ORDER BY timestamp, id` plus a filter to the route the
   test is about; the bounded wait and the swallowed-write assertion are kept, because a post-response write is real and
   a swallowed write must be visible. **0 failures in 10 consecutive module runs and 0 in 6 runs of the exact five-module
   combination that previously produced 1 in 8.** The duplicate-row hypothesis raised earlier in this cycle was wrong and
   is retracted, not quietly dropped.
5. **Frontend kept honest rather than merely working.** The mirror (`frontend/lib/auth.js`) gained the same
   `schedule.read` grant, and three navigation entries (`AppShell.js`) stopped offering a page the API now refuses:
   `/schedules` and `/schedule-blocks` no longer admit `queue.view`, and `/schedule-requests` follows the two acts it
   performs (`schedule.*` to decide, `schedule.request` to file) instead of the bare read. `facilities.js` degrades its
   occupancy panel when the sessions read is refused, instead of failing the page a role legitimately opens.
6. **Behaviour changed in this cycle, and only here:** ten scheduling reads gained a capability gate, five reads gained
   an explicit capability declaration, and one role gained one read capability. Every other statement in §1–§7 of the
   11 December body stands.

## 1B. Amendment — `F-2.1`, `F-5` and criterion 3 closed (same cycle as §1A)

The delegation loop continued within `VS-01` after §1A. Three more findings were closed, two of them the ones
`V1-OPEN-2` had assigned to the **loop** rather than to the Product Owner, and criterion 3 moved from *partially met* to
**met**. **This is still not completion**: criterion 1 cannot reach 0 while `F-2.4` and `F-2.2` are unanswered, and those
two are Product Owner decisions that were not guessed (§6, `V1-OPEN-2`).

1. **`WPA-1` `F-2.1` — the staff record read — REMEDIATED.** `GET /api/v1/staff/users/{user_id}` depended on
   authentication only, so every role, `assistant` included, could read any colleague's e-mail and mobile number inside
   its own branch. The finding warned that a bare `staff.read` gate is **not** the fix — `doctor`, `assistant` and
   `receptionist` hold no `staff.*` capability, so it would cut off a person's own record the moment a profile screen
   exists. The frontend question the finding left open was answered **before** the gate was changed: no page calls this
   route (only `frontend/pages/staff.js` calls the staff API, and only its list, capability and write routes), so the
   change is closed *and* zero-regression. The shape implemented is *self, or* `staff.read`, as one shared dependency —
   `common.auth.require_self_or_permission` — decided from the **path parameter** against the token's `sub`, and decided
   **before** the handler looks the row up, so the route cannot become an existence oracle for the roles it excludes.
   A new module, `tests/test_staff_read_authorization.py`, proves 28 properties: all six roles read their own record, the
   three non-administrative roles are refused a colleague with a `403` that is byte-identical whether or not the id
   exists, the denial is recorded and carries no identifier, the administrators still use the directory, and the branch
   confinement and cross-tenant `404` are unchanged.

2. **`WPA-1` `F-5` — the seven `A-DOC` routes — DECIDED, and the decision is now in the matrix, not a docstring.**
   `F-5` split them in two and both halves were done:
   - **Five doctor directory reads** (list, one record, photograph, specialities, branch assignments) now declare
     **`doctor.read`**, a capability the matrix did not previously grant to the roles that need it. `F-5` claimed the
     grant was "satisfied automatically by the three wildcard-holding roles"; that is true of `super_admin`,
     `org_admin` and `branch_admin` and **false of the other three**. `doctor` holds no `doctor.*` (a doctor does not
     manage doctors) and `receptionist`/`assistant` hold none either — while being exactly the roles that open the
     booking and worklist screens. So the gates and the three grants shipped together, for the third time in this slice
     to avoid the `F-2.3` trap. `tests/test_doctor_read_authorization.py` (42 tests) pins the matrix, the five
     declarations, the front desk's five reads, the assistant's worklist read, the receptionist's continued inability to
     *create* a doctor, and the two writes that keep deciding on `doctor.*`.
   - **Two announcement-configuration reads** (`WPA-1` rows 46 and 49) are recorded as **deliberately open** in
     `common.permissions.OPEN_BY_DECISION`, with the reason beside them, and the test asserts that these are the only two
     capability-free GETs in that module and that they still answer. `F-5`'s complaint was that "documented intent" lived
     in prose; this is the same decision as data, pinned by a test.

3. **Criterion 3 — now MET, at class granularity.** `tests/test_vs01_criterion3_forged_tenant_inputs.py` (34 tests) proves
   the two shapes of the property in **eight route classes** — one per backend service that serves tenant-owned records:
   identity, organization, scheduling, appointment, doctor, patient, audit, queuing. A **foreign identifier in the path**
   must answer `404` with a body byte-identical to an id that does not exist; the **same request with the tenant forged in
   the query string and in three headers** must change nothing; and each class carries a **control** (the caller's own row
   answers `200`) so a route that refused everything cannot pass. One assertion is deliberately *not* equality and the
   module says why: a forged **branch** filter legitimately returns **less**, so the property asserted is that it never
   returns a row the unforged request did not — equal-or-smaller, never wider. No write is issued by this module; the
   write-path assertions are the per-service suites and `tests/test_denial_audit.py`.

4. **Frontend parity, again not merely "working".** `frontend/lib/auth.js` mirrors the `doctor.read` grant for the three
   roles, because `tests/permissions-mirror.test.mjs` parses the Python matrix and fails when the two disagree; the full
   frontend suite was re-run (**1052 tests, 1050 passed, 0 failed, 2 skipped**).

5. **Behaviour changed in this cycle, and only here:** one staff read gained a *self-or-capability* dependency, five
   doctor reads gained `doctor.read`, three roles gained that capability, and two `A-DOC` routes were recorded as
   open-by-decision instead of left unclassified. The `doctor.read` gate has one deliberate consequence worth stating:
   **a platform-only role no longer reads the doctor directory**, which is what `VS-01` criterion 6 asks for and what
   every other clinical route already does — it is asserted, not assumed.

## 1C. Amendment — `F-2.4` and `F-2.2` decided; criterion 1 met, `A!` at zero

The Product Owner answered the two questions this report said were the only remaining gap (`POB-30`, `POB-31`, both
2026-12-13). This amendment records the code, the evidence and the effect on the criteria. **It is the last implementation
amendment to `VS-01`;** the consolidated, acceptance-facing account is
`docs/implementation/AMSDP_VS-01_Completion_Report_V1.0.md`.

1. **`F-2.4` (Medium) — the branch directory, remediated as one change (`POB-30`).** Rows 27
   (`GET /api/v1/orgs/{org_id}/branches`) and 28 (`GET /api/v1/branches/{branch_id}`) now declare **`branch.read`**, and
   the capability was granted to `org_admin`, `receptionist`, `doctor` and `assistant` in the same edit — because the
   matrix showed only `super_admin` and `branch_admin` held it, so a gate alone would have taken branch reads from four of
   the six tenant roles, the organization administrator included. `require_org_access` stays in both handlers and a test
   asserts it stays: the capability decides *who may ask*, the scope check decides *which tenant's rows come back*.
   `GET /api/v1/me/branches` is deliberately **not** one of the two rows and still declares no capability.
2. **`F-2.2` (Low) — the dashboard aggregates, classified `S` (`POB-31`), with no new capability.** The Product Owner
   confirmed the design: every role sees its own **scoped** dashboard, and the boundary is what the response may contain,
   which the token-derived scope decides. No production route changed. The classification is now data —
   `common.permissions.SCOPE_DECIDED_READS`, beside the existing `OPEN_BY_DECISION` — so it is reviewable in the matrix
   rather than reconstructed from a docstring. The tests assert the mechanism, not the prose: both handlers still apply
   `_scoped_branch` and `_doctor_ids`, a foreign branch is `404` on both, a branch-scoped principal is narrowed even when
   it names no branch, an unassigned doctor/assistant fails closed on the **scope** message, and no `dashboard.*`
   capability exists for any role. The module's third GET, `/dashboard/audit`, stays gated on `audit.read` and is asserted
   as the contrast that makes the other two deliberate.
3. **Effect on criterion 1: `A!` 4 → 0.** Twenty rows were open when `WPA-1` delivered the inventory. Ten closed with
   `F-2.3`, three with `F-2.5`, two with `F-2.6`, one with `F-2.1`, two with `F-2.4`; the last two are **not** gated but
   **recorded as `S`** by owner decision, which is what criterion 1 asks for — a named capability *or* a recorded
   decision, with nothing left unclassified.
4. **Frontend parity.** `frontend/lib/auth.js` mirrors `branch.read` for the four roles; `permissions-mirror.test.mjs`
   parses the Python matrix and refuses drift in either direction.
5. **Behaviour changed in this cycle, and only here:** four roles gained `branch.read`, two branch reads gained the gate,
   and two dashboard reads gained a recorded classification. **No route lost access**, and the branch gate's only
   refusal is for a principal that holds no tenant capability at all (`platform_support`), which is asserted along with
   its `request.denied` row.
6. **Two errors were caught by the tests and corrected rather than accommodated:** the first write-authority assertion
   assumed none of the four recipients held `branch.manage` (the organization administrator always has), and the
   dashboard module's first draft asserted a `scope` field that `/period` does not publish. Both are described in the
   decision records and neither weakened an existing expectation.

## 2. Gate ledger for VS-01

| Gate | Status | Evidence |
|---|---|---|
| `GATE-ARC` | **PASSED** | `POB-28` (2026-12-11) — Product Owner approval of Architecture V1.3.3 |
| `GATE-WPA1` | **PASSED / CLOSED** | `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` |
| `GATE-IMPL` | **RECEIVED** | `AMSDP-AI-DELEGATION-LOOP-001`; directive §4–§5 delegates routine work in the approved list |
| `GATE-TESTDB` | **PASSED (2026-12-11)** | Least-privilege role `amsdp_test_runner` on `amsdp_test`, proven in-connection; `_tools/amsdp_test_db_env.ps1` defaults to it (POB-29 record §11.1) |
| `GATE-MIG` | **NOT PASSED** | No migration approved. VS-01 needs none for the criteria satisfied here; criterion 7's constraint **already exists**, so no migration was required |
| `GATE-PROTECTED-FE` | **PASSED for this slice** | Directive §4–§5; the protected frontend files are Cline's own public-website work |

## 3. Tests executed

Environment: Windows workstation, `.venv`, `AMSDP_DATABASE_URL` + the three safety keys set by `_tools/amsdp_test_db_env.ps1`, target `amsdp_test` as role `amsdp_test_runner` (`NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`). **`amsdp` was never a target.**

| Run | Command | Result |
|---|---|---|
| New VS-01 module | `python -m pytest tests/test_vs01_tenant_authorization.py -q` | **7 passed, 0 failed** (5.88 s) |
| POB-29 modules | `tests/test_role_coverage.py tests/test_org_create_authority.py organization/tests/test_organization.py` | **84 passed, 0 failed** (44.98 s) |
| Authorization + safety set | `tests/test_denial_audit.py tests/test_role_coverage.py tests/test_test_safety_guard.py tests/test_purge_org_safety.py` | **126 passed, 0 failed** (6.41 s) |
| Frontend mirror | `node --test tests/permissions-mirror.test.mjs` | **4 passed, 0 failed** |

The full-suite regression figure for this cycle is recorded in §7.

### 3.1 Amendment runs (13 December 2026)

Environment identical to §3 above: `.venv` on the Windows workstation, `amsdp_test` as `amsdp_test_runner`, safety keys
from `_tools/amsdp_test_db_env.ps1`. **`amsdp` and `amsdp_demo` were never a target.**

| Run | Command (abbreviated) | Result |
|---|---|---|
| New `F-2.3` module, first execution | `pytest tests/test_schedule_read_authorization.py -q` | **36 passed, 0 failed** (7.07 s) |
| New `F-2.5`/`F-2.6` module | `pytest tests/test_read_gate_declarations.py -q` | **13 passed, 0 failed** (2.95 s) |
| Matrix + denial + platform set | `pytest tests/test_role_coverage.py tests/test_denial_audit.py tests/test_org_create_authority.py -q` | **71 passed, 0 failed** (4.92 s) |
| Scheduling plane | `pytest tests/test_doctor_schedule_and_queue_scope.py tests/test_scheduling_front_desk.py tests/test_schedule_change_requests.py tests/test_facility_doctor.py tests/test_schedule_audit_coverage.py tests/test_schedule_request_contract.py tests/test_wave2_scheduling_window.py -q` | **205 passed, 0 failed** (37.58 s) |
| `scheduling/tests` + security + VS-01 | `pytest scheduling/tests tests/test_security.py tests/test_vs01_tenant_authorization.py -q` | **133 passed, 0 failed** (245.61 s) |
| **Booking regression** | `pytest appointment/tests -q` | **189 passed, 0 failed** (494.45 s) |
| Configuration + queue + security | `pytest organization/tests/test_queue_calling_config.py organization/tests/test_walk_in_config.py tests/test_doctor_directory_scope.py tests/test_security.py queuing/tests -q` | **233 passed, 0 failed** (170.10 s) |
| Guard + new module | `pytest tests/test_operating_branch_guard.py tests/test_schedule_read_authorization.py -q` | **51 passed, 0 failed** (19.42 s) |
| **Curated 14-module combination, run 1** | §7.1 list + the two new modules | **337 passed, 0 failed** (179.69 s) |
| **Curated 14-module combination, run 2** | identical command | **337 passed, 0 failed** (186.02 s) |
| **Curated 16-module combination** | §7.1 list + both new modules | **350 passed, 0 failed** (183.64 s) |
| Frontend suite | `cd frontend && npm test` | **1050 passed, 0 failed, 2 skipped** |
| `V1-OPEN-5` reproduction attempt (isolated) | the guard test alone, 10 consecutive runs | **0 failures in 10** |
| `V1-OPEN-5` reproduction attempt (combination) | the two new modules + `test_role_coverage` + the guard + VS-01, 8 attempts | **1 failure (the first), then 7 passes** — output **lost to truncation** |
| `V1-OPEN-5` failure captured | the same combination, once more, without truncation | **`assert 404 == 403` at `test_operating_branch_guard.py:168`** — root cause: an unordered read |
| `V1-OPEN-5` after the fix (module) | `pytest tests/test_operating_branch_guard.py`, 10 consecutive runs, then 8 more with the summary line captured | **0 failures; 8/8 confirmed real passes** |
| `V1-OPEN-5` after the fix (combination) | the same five-module combination, 6 runs | **118 passed × 6** |
| **Curated 16-module combination, final run on the finished tree** | identical command, `_tools/amsdp_test_db_env.ps1` sourced | **350 passed, 0 failed** (198.63 s) |

### 3.2 Amendment runs — `F-2.1`, `F-5`, criterion 3 (same cycle)

Environment identical to §3.1. Every figure below is from a command whose output was **teed to a file and read from that
file**, and every one of them began with the environment banner, so a guard refusal cannot be mistaken for a pass (§3.1's
closing note).

| Run | Command (abbreviated) | Result |
|---|---|---|
| New `F-2.1` module, first **passing** execution (3rd attempt) | `pytest tests/test_staff_read_authorization.py -q` | **28 passed, 0 failed** (19.92 s) |
| `F-2.1` + read-gate + schedule-read + VS-01 + denial + security + platform + `identity/tests` | 8 targets | **214 passed, 0 failed** (288.76 s) |
| New `F-5` module, first **passing** execution (4th attempt) | `pytest tests/test_doctor_read_authorization.py -q` | **42 passed, 0 failed** (8.54 s) |
| `F-5` regression | `pytest doctor/tests tests/test_doctor_directory_scope.py tests/test_doctor_schedule_and_queue_scope.py tests/test_doctor_scope_isolation.py tests/test_facility_doctor.py tests/test_role_coverage.py tests/test_read_gate_declarations.py tests/test_staff_read_authorization.py -q` | **244 passed, 0 failed** (240.48 s) |
| New criterion-3 module, first **passing** execution (2nd attempt) | `pytest tests/test_vs01_criterion3_forged_tenant_inputs.py -q` | **34 passed, 0 failed** (17.10 s) |
| Frontend mirror | `node --test tests/permissions-mirror.test.mjs` | **4 passed, 0 failed** |
| Frontend suite | `cd frontend && node --test tests/*.test.mjs` | **1052 tests: 1050 passed, 0 failed, 2 skipped** (5.88 s) |
| **Final backend combination** | criterion-3 + `F-2.1` + `F-5` + VS-01 + read-gate + schedule-read + denial + guard + role-coverage + security + platform + org-create + `identity/tests` + `doctor/tests` | **395 passed, 0 failed** (260.52 s) |

**Six runs failed before these modules were right, and every failure was used rather than worked around.** The `F-2.1`
module failed twice: first on collection (`SELF_ONLY_ROLES` holds *role* names while the fixture is keyed by short
labels), then on three declaration assertions that compared against hand-written double quotes while `ast.unparse`
normalises to single quotes — fixed by matching the pattern, not by pinning the spelling. The `F-5` module failed three
times, and two of those failures were **substantive**: `doctor` holds **no** `doctor.*` capability, so it needed the grant
too (`F-5`'s "satisfied automatically by the wildcard holders" was wrong for three of six roles), and the writes declare
the literal `"doctor.*"` rather than `doctor.manage`. The criterion-3 module failed once, and the fix was a **restatement**:
a forged **branch** legitimately narrows a collection to nothing, so demanding equality would have encoded the wrong
property — the assertion is now equal-or-smaller, with the reason written beside it.

**One run was refused, and that is the guard working.** An attempt at the final combination in a shell without
`AMSDP_DATABASE_URL` was refused before the first test — *"this session would write to a database no test may use … it is
a reserved database"* — and was re-executed with `_tools/amsdp_test_db_env.ps1` sourced. It is recorded because a refusal
that looks like a quiet success is exactly the failure mode this report is supposed to make impossible: the refusal is
only distinguishable from a pass if the output is read, which is why the final figures below come from a captured file and
not from a truncated tail.

**The `V1-OPEN-5` failure reproduced once in this cycle** — on the first run of a five-module combination — and was then
captured with its output on a later run: **`assert 404 == 403`**, because the test read the denial table without an
`ORDER BY` and asserted on `rows[-1]`. That is a defect in the test, not in the middleware and not in tenancy; the fix
(`ORDER BY timestamp, id` plus a filter to the route under test) is described in §1A item 4, and after it the guard module
ran **8/8 with the summary line captured** (ten earlier runs also passed) and the reproducing combination **6/6** without a
failure — figures in §3.1. The earlier duplicate-recording hypothesis was wrong and is retracted.


### 3.3 Amendment runs — `F-2.4` and `F-2.2` (13 December 2026)

Environment identical to §3.1–§3.2: `amsdp_test` on the Ubuntu host, least-privilege role `amsdp_test_runner` (proven
in-connection to hold no `SUPERUSER`/`CREATEDB`/`CREATEROLE`), `AMSDP_TEST_MODE=destructive`, never `amsdp`
(`.clinerules` §13.5). Every run began with the environment banner.

| Run | Command (abbreviated) | Result |
|---|---|---|
| New `F-2.4` module | `pytest tests/test_branch_read_authorization.py -q` | **47 passed, 0 failed** |
| New `F-2.2` module | `pytest tests/test_dashboard_scope_classification.py -q` | **24 passed, 0 failed** |
| Both new modules together | the two paths | **71 passed, 0 failed** (11.85 s) |
| Branch/policy regression | `test_role_coverage` + `organization/tests/test_organization` + `test_branch_retirement` + `test_branch_update_audit` + `test_dashboard_org_scope` | **108 passed, 0 failed** (77.36 s) |
| Frontend mirror | `node --test tests/permissions-mirror.test.mjs` | **4 passed, 0 failed** |
| Frontend suite | `cd frontend && npm test` | **1052 tests: 1050 passed, 0 failed, 2 skipped** (5.43 s) |
| **Final backend combination** | the §3.2 combination **plus** `F-2.4`, `F-2.2` and `test_denial_audit_contract.py` | **484 passed, 0 failed** (240.92 s) |

**Two failures were substantive and changed the work.** `test_the_grant_is_a_read_and_brings_no_write[org_admin]` failed
because the organization administrator has always held `branch.manage` — the assertion, not the matrix, was wrong, and it
was split into "the three operational recipients gain no write" plus "the two administrators keep what they had". Seven
dashboard assertions failed on first execution: two compared `sorted()` against a list in the wrong order, three looked
for full paths while the router's prefix is applied at mount (`/today`, not `/api/v1/dashboard/today`), one asserted a
`scope` field `/period` does not publish, and one assumed the module had two GETs when it has three (`/audit`). Every one
was corrected at the assertion or the helper, none by weakening an expectation, and two of the corrections made the module
stronger (the `/audit` contrast, and proving `/period`'s narrowing by refusal rather than by an absent field).

**The `F-2.4` "trap" recurred a fourth time, and was caught before shipping.** The finding's own premise — that
`branch.read` was "held by the wrong role" — understated it: only `super_admin` and `branch_admin` held it, so the gate
would have removed four roles' branch reads. The grants were written first and the gates second, in one edit, and the
test suite asserts the holder set exactly (six tenant roles) rather than a list of names.

## 4. What the new module proves, test by test


`backend/tests/test_vs01_tenant_authorization.py` — 9 tests (7 at 11 December, +2 on 13 December), all executed, all passing.

| Test | Criterion | What it would catch |
|---|---|---|
| `test_an_expired_token_is_refused_where_a_live_token_is_accepted` | C5 | An expired token being accepted (e.g. if `exp` verification were ever disabled or the decode path changed). The control request proves the 401 is *expiry*, not a missing grant |
| `test_deactivating_the_account_refuses_the_next_request_and_is_reversible` | C5 | A deactivated account continuing to act until token expiry; and a "revocation" that is really just a cache flush (reactivation revives the same token, so the lever is provably the account row) |
| `test_a_role_change_takes_effect_only_when_the_token_is_reissued` | C5 / `V1-OPEN-1` | A future change to the role-claim contract going unnoticed in either direction |
| `test_a_foreign_organisation_is_a_non_disclosing_404_whatever_the_caller_sends` | C3 | A `403` (existence disclosure), or any request-supplied `organization_id` / `X-Org` / `X-Organization-Id` affecting the answer |
| `test_username_uniqueness_is_a_server_side_constraint` | C7 | The constraint being dropped by a future migration — a UI-only uniqueness check would pass every functional test and still admit duplicates |
| `test_two_organisations_cannot_hold_the_same_username` | C7 | Per-organisation uniqueness (two orgs, one username) instead of the global rule `POB-22` requires |
| `test_a_concurrent_insert_of_the_same_username_commits_exactly_once` | C7 | A constraint that holds only in sequence — the exact failure a "we checked first, then inserted" implementation produces under concurrency |
| `test_the_session_cannot_be_reissued_into_another_organisation` **(13 Dec)** | C4 | A session re-issue that honoured a client-named organisation, or that disclosed a foreign branch by answering anything other than the non-disclosing `404`; the accepted half decodes the returned token and requires `org` to be the account's |
| `test_the_reissue_contract_has_no_organisation_field_at_all` **(13 Dec)** | C4 | A future request-schema change that made a tenant switch *expressible* — the published OpenAPI body is inspected, so adding `organization_id` would break this test before it could ship |

### 4.1 The two modules added on 13 December

| Module | Tests | What it pins |
|---|---|---|
| `backend/tests/test_schedule_read_authorization.py` | **36** | `WPA-1` `F-2.3`: the matrix grant (`receptionist` and `doctor` hold `schedule.read`, `assistant` does not, no write capability came with it); all **ten** reads answer a receptionist (**200**, or **404** for the impact preview of a request that does not exist) and an organisation administrator; all **ten** refuse an assistant with **403**; the refusal is recorded as exactly one `request.denied` row; an unknown schedule id is **403** for a caller who may not read and **404** for one who may (the gate cannot become an existence oracle); the reads still require authentication (**401** without a token) |
| `backend/tests/test_read_gate_declarations.py` | **13** | `WPA-1` `F-2.5`/`F-2.6`: all six tenant roles already hold `facility.read` and `queue.view` (so the declaration is zero-regression); each of the five GET handlers declares the capability — read from the handler's **own signature** by `ast`, so a declaration on a sibling route cannot satisfy it; the writes keep `org.manage` / `queue.checkin` / `queue.reorder` / `queue.manage`; and the least-privileged holder still reads all five over HTTP |

**Both modules are destructive-class** (they purge their own tenants), so they ran only against `amsdp_test` under
`AMSDP_TEST_MODE`/`_TARGET`/`_CONFIRM`.


The module is **destructive-class** by derivation (it purges its own two tenants on teardown), so the session hook required `AMSDP_TEST_MODE=destructive` and the run lock. It created and removed only `vs01-*` rows.

## 5. The seven acceptance criteria, assessed honestly

| # | Criterion | Status | Evidence / reason |
|---|---|---|---|
| 1 | Every in-scope route names one capability and one server-derived tenant source; count lacking either = **0** | **MET (13 Dec, `§1C`)** | `WPA-1` supplied the inventory and this report closed it row by row: **all twenty `A!` rows are now either capability-gated or recorded as a Product Owner decision** — ten by `F-2.3`, three by `F-2.5`, two by `F-2.6`, one by `F-2.1`, two by `F-2.4` (`POB-30`: `branch.read` declared and granted to the four roles, scopes preserved) and two by `F-2.2` (`POB-31`: class `S`, scope-decided, no capability introduced). The separate `A-DOC` class is empty (`F-5`: five declarations, two recorded in `OPEN_BY_DECISION`). **The honest form of the claim:** zero routes are **unclassified**; the unclassified-free state rests on two recorded constants, `OPEN_BY_DECISION` (2 routes) and `SCOPE_DECIDED_READS` (2 routes), each pinned by a test that asserts the set is exactly those entries. `A!`: 20 → 5 → 4 → **0** |
| 2 | Foreign object → `404`, with a matching denial audit row | **MET** | `tests/test_denial_audit.py::test_404_from_tenant_gate_is_recorded`, re-executed in the 395-passed set. Not re-written |
| 3 | A forged `organization_id`/`branch_id` in body, query or header never widens scope | **MET (amended)** | `tests/test_vs01_criterion3_forged_tenant_inputs.py` (34 tests) — one class per backend service that serves tenant-owned records: identity, organization, scheduling, appointment, doctor, patient, audit, queuing. Each class carries a control (`200` on the caller's own row), a non-disclosing-`404`-identical-to-absent assertion for a foreign id, the same request with the tenant forged in the query **and three headers**, and — for collections — a forged **branch** that may narrow but may never widen. **Write-path bodies are not exercised here**; they are the per-service suites and `tests/test_denial_audit.py` |
| 4 | No capability from organisation A survives a switch to organisation B | **MET as a safety property (13 Dec)** | The only token-reissue route re-derives `org` from the **account row** and refuses a foreign branch with the non-disclosing `404`; its published request body has no organisation field. Proved by two tests (§4). **A positive switch control does not exist and is not implementable before VS-04's membership model** — `V1-OPEN-3` |
| 5 | Expired session forces re-login; a revoked session's token is rejected next request | **MET (new)** | Two tests, §4. Revocation is by account status, re-read every request |
| 6 | A platform-plane grant confers no tenant capability implicitly, and vice versa | **MET, and narrowed further** | `tests/test_role_coverage.py` (no tenant role holds `platform.admin`, `platform.cross_org` or `org.create`); `tests/test_org_create_authority.py` (a full `DELEGABLE_CAPABILITIES` grant cannot reach the platform gate); `identity/routes.py:447` refuses to record a non-delegable capability; and **new**: `tests/test_doctor_read_authorization.py` asserts that no platform role holds `doctor.read` and that a platform-only role is refused all five directory reads — a platform grant now buys no tenant directory either |
| 7 | Two organisations cannot hold the same username, proved against the constraint incl. a concurrent insert | **MET (new)** | Three tests, §4. No migration was needed: the constraint already exists (`staff_users.username UNIQUE`), which the index-definition assertion proves rather than assumes |

**Score at 11 December: 4 met, 1 partially met, 2 unmet.**
**Score at 13 December (§1A): 5 met (C2, C4, C5, C6, C7), 1 partially met (C3), 1 unmet (C1 — narrowed from 20 open rows to 5).**
**Score at 13 December (§1B): 6 met (C2–C7), 1 unmet (C1 — narrowed from 5 open rows to 4, all Product-Owner-blocked).**
**Score at 13 December (§1C): 7 of 7 met — C1 closed by `POB-30` and `POB-31`, `A!` 4 → 0.**

**What "7 of 7" does and does not mean.** It means every criterion in the slice's own list has a named artefact that
satisfies it and a run that executed. It does **not** mean `VERIFIED`: no criterion was exercised against a deployed
instance or a browser, and `GATE-PROTECTED-FE`'s browser evidence remains unavailable. Two criteria carry a stated
residual, both recorded rather than folded away: **C3** asserts the property on reads and leaves write bodies to the
per-service suites, and **C4**'s organisation *switching* has no model to switch with until `VS-04` (`V1-OPEN-3`).
**`READY FOR PO REVIEW`** is the status this report supports; `ACCEPTED` is the Product Owner's, not the agent's.

## 6. Open items

| Item | Description | Owner |
|---|---|---|
| `V1-OPEN-1` | The principal's **role** is read from the token claim, so a role change does not take effect until the token expires; only account status is re-read per request. Pinned by test, not changed (`common/auth.py::get_current_user`). If immediate demotion is required, it is a change to the token-claims contract and needs an architecture ruling | Product Owner / architecture |
| `V1-OPEN-2` | Criterion 1 — **CLOSED 2026-12-13 (§1C)**. Both remaining findings were decided by the Product Owner: `F-2.4` (rows 27–28) as *grant `branch.read` to the four roles and gate* (`POB-30`) and `F-2.2` (rows 135–136) as *class `S`, scope-decided, no new capability* (`POB-31`). `A!` is now **0**, `A-DOC` is empty, and the two capability-free classes are recorded in `OPEN_BY_DECISION` and `SCOPE_DECIDED_READS`, each exact-set-pinned by a test | Closed — no implementation work or decision remains |
| `V1-OPEN-3` | Criterion 4: organisation **switching** is unreachable by design today — one `organization_id` on `StaffUser`, no membership table, so POB-16's "selected organisation determines tenant context" has no model to select from. The *safety* half is now proved (§4); the **capability** belongs to `VS-04` (staff, invitations, memberships), which is where `POB-16` is implemented | **Blocked on VS-04** — not a VS-01 code gap |
| `V1-OPEN-4` | Criterion 3: exhaustive per-route-class negative tests | **CLOSED 2026-12-13 (§1B)** — `tests/test_vs01_criterion3_forged_tenant_inputs.py`, 34 tests across eight route classes with a control per class. **Residual, stated rather than hidden:** the classes are the eight services that serve tenant-owned records, and the property is asserted on **reads**; a forged value in a *write body* is covered by the per-service suites, not by this module |
| `V1-OPEN-5` | `tests/test_operating_branch_guard.py::TestTheWriteGuard::test_the_refusal_is_recorded_as_a_denial` was **intermittent** and is now **DIAGNOSED AND FIXED (2026-12-13)**. Captured failure: `assert 404 == 403` — `_denials()` read the audit table with **no `ORDER BY`** and the assertion took `rows[-1]`, which for that organisation could be any route's row (measured: `POST /schedules` 403 × 54 and 422 × 23, plus `queue/enqueue`, `appointments`, `staff/session/branch`). Fixed with an explicit `ORDER BY timestamp, id` plus a filter to the route under test; the bounded wait and the swallowed-write assertion stay. **0/10 module runs and 6/6 combination runs after the fix.** The duplicate-recording hypothesis recorded earlier in the cycle was wrong and is retracted. Residual: a *recurrence* would now be a genuine finding, since the ordering no longer explains it | Closed as a test defect (`.clinerules` §7 evidence, not a tenancy claim) |

## 7. Regression and safety evidence

- **`amsdp` was never a test target.** The session hook refuses reserved names, and every run used `amsdp_test` as `amsdp_test_runner`. `alembic_version` of `amsdp_test` remained `d1a4c7e92b38` — no migration, no schema change, no seed was performed.
- **No application behaviour was changed by the VS-01 part of this cycle.** Its contribution is one test module plus documentation. The only application-path edit in the whole cycle was the Product Owner-authorised `frontend/lib/auth.js` mirror correction (POB-29).
- **Denial audit, matrix and tenant-gate suites were re-executed** — 126 passed, 0 failed.

### 7.1 Regression selection actually executed (14 modules, VS-01-relevant)

`tests/test_denial_audit.py`, `tests/test_role_coverage.py`, `tests/test_org_create_authority.py`, `tests/test_vs01_tenant_authorization.py`, `tests/test_platform_admin.py`, `tests/test_security.py`, `tests/test_doctor_scope_isolation.py`, `tests/test_appointment_branch_scope_contract.py`, `tests/test_dashboard_org_scope.py`, `tests/test_operating_branch_guard.py`, `identity/tests/test_identity.py`, `identity/tests/test_capability_grants.py`, `identity/tests/test_staff_admin_surface.py`, `organization/tests/test_organization.py`.

| Run | Result |
|---|---|
| Combination, first execution | **1 failed, 298 passed** (193.50 s) — `test_operating_branch_guard.py::TestTheWriteGuard::test_the_refusal_is_recorded_as_a_denial` |
| Combination, identical re-execution | **299 passed, 0 failed** (183.26 s) |
| `test_operating_branch_guard.py` alone | **15 passed** |
| guard + this cycle's VS-01 module | **22 passed** |
| guard + `test_security.py` | **40 passed** |
| guard + `identity/tests/test_identity.py` | **59 passed** |

**Conclusion, stated as evidence rather than as reassurance:** the failure is **intermittent and pre-existing**, not caused by this cycle's changes. It does not reproduce in isolation or in any pair tested, and the identical 14-module command passed 299/299 on the repeat. The failing assertion demands *exactly one* new `request.denied` audit row immediately after the 403; a row written slightly late (or a second middleware pass) would trip it. It is registered as **`V1-OPEN-5`** for its own work package — a denial-audit test that is timing-sensitive is a finding about the test, not about tenancy.

**A full-suite sweep was started and deliberately stopped.** The non-seed selection (the guard forbids mixing `destructive` and `seed` modes in one process) had run for more than 30 minutes of wall time without completing, so it was terminated rather than reported as though it had a result. **No full-suite figure is claimed.** The `seed`-mode modules were not run either. Both are open work for the next cycle.


### 7.2 Amendment regression evidence (13 December 2026)

- **The figure.** The §7.1 selection plus the two new modules ran **twice with an identical command: 337 passed** (179.69 s)
  and **337 passed** (186.02 s); with the `F-2.5`/`F-2.6` module added it is **350 passed** (183.64 s). No failure in any
  of the three.
- **The behaviour that could have broken, and did not.** Booking is the consumer of the gated reads, so
  `appointment/tests` was executed in full: **189 passed, 0 failed** (494.45 s). The scheduling plane's own suites:
  **205 passed** plus **133 passed** across `scheduling/tests`, `test_security.py` and the VS-01 module.
- **The mirror still agrees with the server.** `npm test` — **1050 passed, 0 failed, 2 skipped** — includes
  `permissions-mirror.test.mjs`, which parses `backend/common/permissions.py` and fails on divergence in either
  direction, so the `receptionist` grant could not have been left in one place only.
- **Two test expectations were changed, deliberately and visibly**, because they encoded the *old* matrix:
  `tests/test_role_coverage.py` (the receptionist's denied column moved `schedule.read` to allowed, and the assistant's
  denied column now pins the exclusion) and `frontend/tests/scheduling-builder.test.mjs` plus
  `frontend/tests/schedule-blocks.test.mjs` (the mirror expectation and the `blocks` read's declared capability). Neither
  change weakens a refusal: `schedule.manage`, `schedule.approve` and `audit.read` remain in the receptionist's denied
  column.
- **Not claimed.** No `alembic_version` was read this cycle, so no statement is made about the schema revision; no
  migration, seed, reset or data change was performed. The only direct database act outside pytest was **one read-only
  aggregate query** on `amsdp_test` (`current_database()` confirmed) counting `request.denied` rows for the guard's
  organisation to test the duplicate-recording hypothesis — no row was written, changed or deleted. `amsdp` and
  `amsdp_demo` were never a target. Nothing was committed, pushed or deployed.

### 7.3 Regression evidence for §1B (same cycle)

- **The figure.** The final backend combination ran **395 passed, 0 failed** (260.52 s) on the finished tree, from a teed
  file whose first lines are the environment banner (§3.2). It contains every module this cycle touched or could have
  broken: the three new modules, the VS-01 criterion-4 module, the two modules from §1A, `test_role_coverage.py`, the
  denial-audit suite, `test_security.py`, `test_platform_admin.py`, `test_org_create_authority.py`,
  `test_operating_branch_guard.py`, `identity/tests` and `doctor/tests`.
- **The behaviour that could have broken.** Two changes had a live consumer each, so each was tested where the consumer
  is rather than only at the boundary:
  - **Booking** — the front desk's five doctor reads and the directory list are what `frontend/pages/appointments.js`
    loads before it writes; `doctor/tests` and the four `test_doctor_*` suites ran in full in the 244-passed set, and the
    new module asserts the front desk reads all five (`200`, or the honest `404` for a doctor with no photograph).
  - **The profile path** — `F-2.1` exists partly because a profile screen *might* call the single-user read, so the
    module proves all six roles read **their own** record and that the self-allowance comes from the path parameter, not
    from a body, a query string or a header (a forged `?user_id=` plus two forged headers change nothing).
- **The mirror still agrees with the server.** `tests/permissions-mirror.test.mjs` parses `backend/common/permissions.py`
  and fails on divergence in either direction, so the `doctor.read` grant could not have been left on one side only. The
  full frontend suite: **1052 tests, 1050 passed, 0 failed, 2 skipped**.
- **No test expectation was weakened this cycle.** No existing assertion was changed: every module in the 395-set either
  passed unmodified or is new. That is a deliberate difference from §1A, where two tests really did encode the old matrix.
- **Not claimed.** No `alembic_version` was read this cycle, so no statement is made about the schema revision; no
  migration, seed, reset or data change was performed. The only database writes anywhere were the new modules' own
  fixtures on `amsdp_test` (`current_database()` confirmed by the harness banner and probe), purged by `purge_org`.
  `amsdp` and `amsdp_demo` were never a target. Nothing was committed, pushed or deployed.

### 7.4 Regression evidence for §1C (`F-2.4`, `F-2.2`)

- **The figure.** The final backend combination ran **484 passed, 0 failed** (240.92 s) on the finished tree — the §3.2
  set plus the two new modules and `test_denial_audit_contract.py`.
- **The behaviour that could have broken.** `branch.read` has live consumers: the branch switcher, the booking form's
  branch picker and the worklist all read the catalogue, so the change was tested where those consumers' routes live —
  `organization/tests/test_organization.py`, `test_branch_retirement.py` (which exercises the `D-PICK-1` `status`
  filter, the `422`, and `/me/branches`) and `test_branch_update_audit.py` ran unmodified and passed, and the new module
  asserts all six tenant roles still read both routes.
- **The dashboard's scope behaviour was already covered** by `tests/test_dashboard_org_scope.py` (organization-wide
  default, tenant boundary, branch-scoped roles). It was re-run rather than duplicated, and passed in the 108-set. The new
  module adds only what was previously unasserted: the classification as data, the absence of a `dashboard.*` capability,
  the two-handler structure, and the `/period` refusals.
- **No test expectation was weakened this cycle.** No existing assertion was changed. The two existing suites that
  enumerate role capability lists (`test_role_coverage.py`, `permissions-mirror.test.mjs`) were **extended** with the new
  grant — the only edits to them — and both pass in both directions.
- **Not claimed.** No `alembic_version` was read this cycle either, so no statement is made about the schema revision; no
  migration, seed, reset or data change was performed. The only database writes were the new modules' own fixtures on
  `amsdp_test`, purged by `purge_org`; `amsdp` and `amsdp_demo` were never a target.

## 8. Files changed in this cycle

## 8. Files changed in this cycle

| Path | Change |
|---|---|
| `backend/tests/test_vs01_tenant_authorization.py` | **New** — 7 tests |
| `_tools/amsdp_test_db_env.ps1` | Least-privilege role default, host-side credential, in-connection least-privilege assertion |
| `frontend/lib/auth.js` | `org.create` removed from the `org_admin` mirror (POB-29) |
| `docs/audit/AMSDP_Working_Tree_Change_Inventory_11_December_2026_V1.0.md` | **New** — §2 accounting |
| `docs/decisions/AMSDP_POB-29_…Record_V1.0.md` | Amendment A-1; gates and open items updated |
| `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | Attribution correction + Amendment A-1 (gate ledger) |
| `docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md` | **New** — this document |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 179 |

### 8.1 Files changed on 13 December 2026

| Path | Change |
|---|---|
| `backend/common/permissions.py` | `schedule.read` granted to `receptionist`, with the decision and the `assistant` exclusion recorded beside it |
| `backend/scheduling/main.py` | `GET /schedules`, `GET /schedules/{id}`, `GET …/available-slots` gated on `schedule.read`; unused `get_current_user` import removed |
| `backend/scheduling/sessions.py` | `GET …/sessions`, `GET /branches/{id}/sessions`, `GET /doctors/{id}/sessions` gated on `schedule.read` |
| `backend/scheduling/blocks.py` | `GET …/blocks` gated on `schedule.read` |
| `backend/scheduling/requests.py` | the three change-request reads gated on `schedule.read`; the review-queue docstring now states the entrance and the scope separately |
| `backend/organization/doctor_directory_config.py`, `queue_calling_config.py`, `walk_in_config.py` | the three configuration reads declare `facility.read` (`F-2.5`); writes unchanged |
| `backend/queuing/main.py` | `GET /queue` and `GET /queue/history` declare `queue.view` (`F-2.6`) |
| `backend/tests/test_schedule_read_authorization.py` | **New** — 36 tests (`F-2.3`) |
| `backend/tests/test_read_gate_declarations.py` | **New** — 13 tests (`F-2.5`/`F-2.6`) |
| `backend/tests/test_vs01_tenant_authorization.py` | 2 criterion-4 tests added; docstring and imports updated |
| `backend/tests/test_role_coverage.py` | receptionist allowed/denied columns and the assistant's denied column updated to the decided matrix |
| `backend/tests/test_operating_branch_guard.py` | bounded wait + swallowed-write assertion (`V1-OPEN-5` investigation) |
| `frontend/lib/auth.js` | mirror: `schedule.read` added to `receptionist` |
| `frontend/components/AppShell.js` | `/schedules` and `/schedule-blocks` no longer admit `queue.view`; `/schedule-requests` follows `schedule.request`/`schedule.*` |
| `frontend/pages/facilities.js` | the occupancy read degrades instead of failing the page when it is refused |
| `frontend/tests/scheduling-builder.test.mjs`, `frontend/tests/schedule-blocks.test.mjs` | the two expectations that encoded the old matrix |
| `docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md` | **this amendment** |
| `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` | §F.9 status update for `F-2.3`, `F-2.5`, `F-2.6` |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 180 |

**No commit, no push, no deployment** — directive §7.

### 8.2 Files changed by `F-2.1`, `F-5` and criterion 3 (same cycle)

| Path | Change |
|---|---|
| `backend/common/auth.py` | **New dependency** `require_self_or_permission(resource, param="user_id")` — self from the path parameter against the token's `sub`, decided before the handler's lookup; `Request` imported |
| `backend/identity/routes.py` | `GET /api/v1/staff/users/{user_id}` now declares `require_self_or_permission("staff.read")` (`F-2.1`); docstring records the finding, the frontend answer and the unchanged scope rules |
| `backend/common/permissions.py` | `doctor.read` granted to `receptionist`, `assistant` and `doctor` (`F-5`), each with the decision beside it; `OPEN_BY_DECISION` added for `WPA-1` rows 46 and 49 with the reason they stay capability-free |
| `backend/doctor/main.py` | `GET /doctors` and `GET /doctors/{id}` declare `doctor.read`; unused `get_current_user` import removed |
| `backend/doctor/profile.py` | `GET …/photo`, `…/specialties`, `…/branches` declare `doctor.read`; unused `get_current_user` import removed |
| `backend/tests/test_staff_read_authorization.py` | **New** — 28 tests (`F-2.1`) |
| `backend/tests/test_doctor_read_authorization.py` | **New** — 42 tests (`F-5`) |
| `backend/tests/test_vs01_criterion3_forged_tenant_inputs.py` | **New** — 34 tests (criterion 3, `V1-OPEN-4`) |
| `frontend/lib/auth.js` | mirror: `doctor.read` added to `receptionist`, `doctor` and `assistant`, or `permissions-mirror.test.mjs` fails |
| `docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md` | **this amendment** (§1B, §3.2, §5, §6, §7.3, §8.2, §9) |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 181 |

**No commit, no push, no deployment** — directive §6 of this cycle's instruction, and `.clinerules` §14/§15 were not
exercised. `.clinerules` §13.5 was honoured: `amsdp` and `amsdp_demo` were never a target, no migration, seed, reset or
data change was performed, and the only rows written anywhere were this suite's own fixtures on `amsdp_test`, purged by
`purge_org`.

### 8.3 Files changed by `F-2.4` and `F-2.2` (§1C)

| Path | Change |
|---|---|
| `backend/common/permissions.py` | `branch.read` granted to `org_admin`, `receptionist`, `doctor` and `assistant` (`F-2.4` / `POB-30`), each with the decision beside it; **new** `SCOPE_DECIDED_READS` recording the two dashboard reads as class `S` (`F-2.2` / `POB-31`) |
| `backend/organization/main.py` | `list_branches` and `get_branch` declare `require_permission("branch.read")`; docstrings record the finding, the decision and the fact that `require_org_access` is unchanged and still called |
| `backend/tests/test_branch_read_authorization.py` | **New** — 47 tests (`F-2.4`) |
| `backend/tests/test_dashboard_scope_classification.py` | **New** — 24 tests (`F-2.2`) |
| `backend/tests/test_role_coverage.py` | extended: `branch.read` added to the allowed set of `org_admin`, `receptionist`, `doctor`, `assistant`, and `branch.manage` added to `receptionist`'s denied set. No expectation weakened |
| `frontend/lib/auth.js` | mirror: `branch.read` added to the same four roles |
| `docs/decisions/AMSDP_POB-30_Branch_Read_Capability_Decision_Record_V1.0.md` | **New** — the decision record |
| `docs/decisions/AMSDP_POB-31_Dashboard_Scope_Decided_Reads_Decision_Record_V1.0.md` | **New** — the decision record |
| `docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md` | **this amendment** (§1C, §3.3, §5, §6, §7.4, §8.3, §9, §10.2) |
| `docs/implementation/AMSDP_VS-01_Completion_Report_V1.0.md` | **New** — the acceptance-facing completion report for the slice |
| `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` | §F.2.2 and §F.2.4 headings, §F.9 rows, the `A!` effect paragraph, §F.8's closing note, §H.3 items 3 and 6, §H.4 |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 182 |

**Published this cycle, unlike §1B.** The Product Owner authorised development-branch commits and pushes (§4 of the
instruction of 2026-12-13), so this work is committed in task-scoped commits and pushed to `origin/hackathon-mvp`; the
SHAs and the remote verification are in the completion report §8. **No deployment was made** — `.clinerules` §15 permits
one, but nothing in this cycle needed a running host and no runtime check was claimed.

## 9. Next

**`VS-01` is at 7 of 7 criteria and goes to `GATE-PO-ACCEPT`, not to `VS-02`.**

1. **Both escalations were answered** (`POB-30`, `POB-31`, 2026-12-13). `F-2.4` is remediated with four grants and two
   gates; `F-2.2` is classified `S` with a recorded decision and no new capability. Nothing in `VS-01` is blocked on an
   unanswered question.
2. **The slice's acceptance-facing account is `AMSDP_VS-01_Completion_Report_V1.0.md`** — criterion by criterion, artefact
   by artefact, with the residuals stated (C3 reads-only, C4 switching blocked on `VS-04`).
3. **`VS-02` (organisation profile, organisation types, facility hierarchy) is deliberately not started.** The
   instruction of 2026-12-13 is explicit: *"Do not start VS-02 until VS-01 has been presented for and received explicit PO
   acceptance."* Planning it is likewise not done.
4. **Not claimed:** no `VERIFIED` (no deployed instance was read and no browser was driven), no `ACCEPTED`. The
   completion report carries the same two refusals in its own words.

## 10. Governance and skill compliance

**Documents read this cycle (13 December 2026)** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md`;
`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §5.2–§5.4 and §6 (`VS-01`, `VS-02`);
`docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` §E.2, §E.4, §F.1–§F.8, §H.3–§H.4; `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (`POB-16`); and the code itself —
`common/permissions.py`, `common/auth.py` (`require_permission`, `require_any_permission`), `common/denial_audit.py`,
`scheduling/{main,sessions,blocks,requests}.py`, `identity/main.py` (the session re-issue route),
`organization/{doctor_directory_config,queue_calling_config,walk_in_config}.py`, `queuing/main.py`,
`frontend/lib/auth.js`, `frontend/components/AppShell.js`, `frontend/pages/{appointments,facilities}.js`, and the affected
test modules.

**Skills:** none installed in this workspace (`.clinerules` §5). No skill was used or claimed; governance documents filled
the slot as §4 requires.

**Non-negotiables upheld:** no secret was read into a log, report or reply; `organization_id` remains the single tenant key
and no second tenant column was introduced; no audit row was deleted or rewritten; the `schedule.read` grant is recorded
in the matrix, the mirror and a test rather than only in a route; denials remain audited (including the assistant's
refusals, now pinned); `amsdp` and `amsdp_demo` were never a target; nothing was committed, pushed or deployed.

**Evidence levels (`.clinerules` §7):** `IMPLEMENTED` — yes, for `F-2.3`, `F-2.5`, `F-2.6` and the criterion-4 tests.
`TESTED` — yes, with the real figures in §3.1. `VERIFIED` — **no**: no live deployment call and no browser run of the three
changed navigation entries. `ACCEPTED` — **no**, and never claimed.

### 10.1 Compliance for §1B (`F-2.1`, `F-5`, criterion 3)

**Domains applied (`.clinerules` §4):** authentication/RBAC → `saas-auth-and-authorisation.md` (adapted) + Business Rules
§7–8 + `backend/common/permissions.py`; multi-tenant isolation → `saas-multitenant-data.md` (adapted) +
`backend/common/auth.py`; frontend parity → `saas-frontend-ux.md` (adapted) + `frontend/lib/i18n.js` +
`frontend/lib/auth.js`; audit → `saas-observability.md` (adapted, denial recording); documentation → §11/§12.

**Documents read this round:** `docs/governance/AMSDP_Docs_Index_V1.0.md`;
`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 (`VS-01`); `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md`
§F.2.1, §F.2.2, §F.5, §F.9, §H.3–§H.4; and the code itself — `common/{auth,permissions,denial_audit}.py`,
`identity/routes.py`, `doctor/{main,profile,directory}.py`, `organization/doctor_name_announcement.py`,
`scheduling/main.py`, `queuing/main.py`, `appointment/main.py`, `audit/main.py`, `patient/main.py`,
`frontend/lib/auth.js`, `frontend/pages/{staff,doctors,appointments}.js`, and the affected test modules.

**Skills:** none installed (`.clinerules` §5). None claimed.

**Non-negotiables upheld:** the self-allowance is derived from the **token's `sub`** and the path parameter, never from the
request body, query or header (§3); `organization_id` remains the single tenant key; no audit row was deleted or rewritten —
the two new modules only *add* denial rows and assert their shape, including that an opaque identifier is never written
into the trail; every new gate is recorded in the matrix, the frontend mirror and a test, not only in a route; denials
remained audited and are asserted to be; `amsdp` and `amsdp_demo` were never a target; nothing was committed, pushed or
deployed.

**Evidence levels for §1B:** `IMPLEMENTED` — yes, for `F-2.1`, `F-5` and criterion 3. `TESTED` — yes: 28, 42 and 34 new
tests respectively, 395 passed in the final combination, 1050 frontend tests passed. `VERIFIED` — **no**: no deployed
instance was read and no browser run was made this cycle; the frontend claim is a test-level mirror assertion, not a
rendered page. `ACCEPTED` — **no**, and not claimed.


### 10.2 Compliance for §1C (`F-2.4`, `F-2.2`)

**Documents read this cycle** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revisions
179–181 and the current-document tables); `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` §E.4, §F.2.2, §F.2.4, §F.8,
§F.9, §H.3, §H.4; `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 (`VS-01` P1–P13); `docs/decisions/`
`POB-29` (as the record format this cycle follows); and the code itself — `common/permissions.py`, `common/auth.py`
(`require_permission`, `require_org_access`), `organization/main.py`, `appointment/dashboard.py`,
`appointment/appt_filters.py`, `frontend/lib/auth.js`, `frontend/components/AppShell.js`, and the affected test modules.

**Governing rules applied** (`.clinerules` §4 routing table): *backend API / service endpoints* → Business Rules Parts
II–X and `saas-application-security.md` as adapted; *authentication, RBAC* → Business Rules §7–8,
`backend/common/permissions.py`, `saas-auth-and-authorisation.md` as adapted; *multi-tenant data* → `saas-multitenant-data.md`
and the `common/auth.py` scope checks; *dashboard / analytics* → `saas-frontend-ux.md` + `saas-observability.md` as adapted
with Business Rules §8. **Skills: none installed** — none used, none claimed (§5).

**Non-negotiables upheld:** the capability is a *declaration*, the scope remains *server-derived* from the token, and the
two are asserted to coexist rather than one replacing the other; a foreign organization and a foreign branch are
non-disclosing `404`s, asserted; denials are recorded and the record is asserted; `organization_id` remains the single
tenant key; no secret, credential or connection string appears in this report or in any committed file; no migration, seed,
reset or destructive data act; `amsdp` and `amsdp_demo` were never a target (`§13.5`), and the least-privilege
`amsdp_test_runner` role was proven in-connection before the suite ran.

**Deviations, stated rather than smoothed:** (1) `WPA-1`'s own claim that `branch.read` was "held only by `branch_admin`"
is corrected here — `super_admin` holds it too, and the correction is carried into both the decision record and the test
module's docstring; (2) `/period` publishes no scope field, so its narrowing is proved by refusal rather than by a field,
and the decision record says so; (3) `test_role_coverage.py` was **extended** with the new grant and `receptionist`'s denied
set — the only edit to an existing test module — and `permissions-mirror.test.mjs` needed no edit at all, because it parses
the Python matrix rather than restating it. No expectation was weakened in either file.

**Evidence levels for §1C:** `IMPLEMENTED` — yes, `F-2.4` in code and `F-2.2` as recorded classification. `TESTED` — yes:
47 + 24 new tests, 484 passed in the final combination, 1050 frontend tests passed, 4 mirror tests. `VERIFIED` — **no**: no
deployed instance was read and no browser was driven. `ACCEPTED` — **no**, and not claimed.

