# AMSDP — VS-15 Security Hardening, Tenant-Isolation Verification and Operational Readiness — Implementation Report (V1.0)

**Document ID:** `AMSDP_VS-15_Security_Hardening_and_Operational_Readiness_Implementation_Report_V1.0`
**Version:** 1.0
**Date:** 2026-12-17
**Phase:** **VS-15** — security hardening, tenant-isolation verification and operational readiness
**Authorisation:** Product Owner standing instruction `AMSDP-PO-STANDING-VS05-16-AUTH-01` (VS-05 … VS-16);
Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §VS-15
**Author:** Cline (agent), on the Windows development workstation (`E:\amsdp`, branch `hackathon-mvp`)
**Database used:** the dedicated test database `amsdp_test` on `192.168.68.108:5433`, least-privilege role
`amsdp_test_runner` (`GATE-TESTDB` **PASSED** 2026-12-11; instrument `_tools/amsdp_test_db_env.ps1`).
`amsdp` and `amsdp_demo` were not touched.

**Status:** **IMPLEMENTED · TESTED — PARTIAL.** Criteria 2, 3 and the fail-closed half of 5 are tested on this
tree. Criterion 1 covers the tenant and branch gates over four attempts and a negative control, not the full
215-route behavioural sweep; criterion 4 is proved for tracking tokens and the production-secret refusal, not by
a whole-log scan; criterion 6's *"a second person can follow it unaided"* is **not verified**; criterion 5's
*"with dependencies up"* is stubbed rather than observed on a live stack. **NOT VERIFIED, NOT ACCEPTED.**

---

## §1 — What VS-15 asked for, and what this work package delivers

| VS-15 acceptance criterion (Task List P7) | State | Evidence |
|---|---|---|
| 1 · Isolation suite: zero cross-tenant or cross-branch access over the complete route inventory | **PARTIAL** | 4 foreign attempts + 2 positive controls in `test_vs15_cross_tenant_reconciliation.py` (executed, 5 passed). The **complete** 215-route behavioural sweep is **not** built — §6 `VS-15-OPEN-02` |
| 2 · Every attempted foreign access produced a denial row — attempted = recorded | **TESTED** | Same module: 4 attempts → +4 `request.denied` rows for the caller's tenant, +0 for the probed tenant; allowed reads write none |
| 3 · Every in-scope route covered by the matrix; uncovered count 0 | **TESTED** | `test_vs15_authorisation_matrix_coverage.py`: **215 routes, 0 unclassified, 0 capabilities the matrix cannot grant** (10 passed, no database) |
| 4 · Secret and credential scans return no findings | **PARTIAL** | Tracking-token redaction fixed and tested; production refuses to start without `AMSDP_JWT_SECRET` (subprocess test). No whole-repository credential scan — `VS-15-OPEN-03` |
| 5 · Health and readiness correct with dependencies up, fail closed with dependencies down | **PARTIAL** | Fail-closed **TESTED** (stub engine raises → 503, no driver detail leaked); liveness 200 without touching the database; ready 200 on a stub. Not observed on the live stack — `VS-15-OPEN-04` |
| 6 · Runbook covers start, stop, restart, rollback, log location, escalation; a second person can follow it unaided | **IMPLEMENTED / NOT VERIFIED** | `docs/operations/AMSDP_Operational_Runbook_V1.0.md`. No second operator has walked it — `VS-15-OPEN-01` |

---

## §2 — What was built

| File | Kind | What it does |
|---|---|---|
| `backend/tests/test_vs15_authorisation_matrix_coverage.py` | new test, 10 tests, **no database** | AST-scans every production route in `backend/`, reads the gate **from the handler's own signature**, resolves module constants and capability collections, and asserts set equality against reviewed allow-lists |
| `backend/tests/test_vs15_cross_tenant_reconciliation.py` | new test, 5 tests, **database-backed** | Foreign-identity attempts → 404 + one denial row each; probed tenant's trail untouched; positive controls; no existence oracle |
| `backend/tests/test_vs15_health_and_secrets.py` | new test, 6 tests, **no database** | `/health` and `/health/ready` in both dependency states; token redaction; `safe_path`; production secret refusal (subprocess) |
| `backend/common/log_redaction.py` | **fix** | The filter now also redacts the **rendered** message — see §5 F-1 |
| `docs/operations/AMSDP_Operational_Runbook_V1.0.md` | new document | Start / stop / restart / rollback / logs / escalation, pointing at the documents of record |

### The coverage scanner, and why it reads the AST

The measurement must hold when a new route is added without an authorisation decision, so it reads source
rather than the `WPA-1` document. For each route decorator on `app` / `router` / `branch_router` /
`platform_router` it resolves the mounted path (router prefix + decorator argument, `api_route` methods
expanded) and classifies the gate:

| Kind | Meaning | Count |
|---|---|---:|
| `CAPABILITY` | `require_permission("…")` on the signature | 162 |
| `SELF_OR` | `require_self_or_permission("…")` — own record, else capability | 1 |
| `ANY` | `require_any_permission(…)` | 3 |
| `HELPER` | capability asked inside a module-local `Depends()` helper (`platform_console`) | 5 |
| `IN_BODY` | `check_granted` in the handler or in a helper it calls | 8 |
| `PATIENT` | patient principal (`common.patient_auth.require_patient`, directly or via `_throttled`) | 9 |
| `AUTH_ONLY` | authenticated, no capability — reviewed allow-list of 9 | 9 |
| `TOKEN_SELF` | validates its own bearer token (`/api/v1/staff/validate`) | 1 |
| `PUBLIC` | no authentication — reviewed allow-list of 17 (incl. the 4-verb read-only display guard) | 17 |
| **Total** | | **215** |

The two allow-lists are **set equality**: a new ungated or public route fails the suite, and so does an
allow-list entry that no longer matches a route. A negative control builds a two-handler module in a
temporary directory and proves a gate on one handler cannot satisfy its sibling — the scanner reads each
handler, not the file.

---

## §3 — Evidence actually produced

All commands run from `E:\amsdp`. `$env:PYTHONPATH='backend'` for the no-database runs; the database-backed
run is preceded by `. ..\_tools\amsdp_test_db_env.ps1` (target `amsdp_test`, role `amsdp_test_runner`).

| # | Command | Result |
|---|---|---|
| 1 | `pytest -q tests\test_vs15_authorisation_matrix_coverage.py` | **10 passed** (3.53 s) |
| 2 | `pytest -q tests\test_vs15_health_and_secrets.py tests\test_vs15_authorisation_matrix_coverage.py` | **16 passed** (2.82 s) |
| 3 | `amsdp_test_db_env.ps1` then `pytest -q tests\test_vs15_cross_tenant_reconciliation.py` | **5 passed** (5.12 s) |
| 4 | same env, `pytest -q tests\test_vs15_cross_tenant_reconciliation.py tests\test_denial_audit.py` | **13 passed** (11.65 s) |
| 5 | same env, `pytest -q tests\test_tracking_tokens.py -k redaction` (after the F-1 fix) | **1 passed** (1.87 s) |

Target proof (read-only, inside the connection): `connected database = amsdp_test; role = amsdp_test_runner;
alembic revision = a7c4f1e93b58`; the role holds no `superuser` / `createdb` / `createrole`.

**The full backend suite was not run.** It is latency-bound over the LAN (measured in the 2026-12-02
capability report: ~6 % of the suite in ~15 minutes) and CI remains the gate for it. The frontend suite was
not re-run: no frontend file changed in this work package.

---

## §4 — What the reconciliation actually proved

`test_vs15_cross_tenant_reconciliation.py` seeds two tenants and three branches, then makes **four**
foreign-identity attempts with **verified** tokens:

| Attempt | Caller | Result |
|---|---|---|
| `GET /api/v1/orgs/{foreign}` | org_admin of the other tenant | 404 |
| `GET /api/v1/orgs/{foreign}/branches` | org_admin of the other tenant | 404 |
| `GET /api/v1/branches/{foreign_branch}` | org_admin of the other tenant | 404 |
| `PATCH /api/v1/orgs/{foreign}` | org_admin of the other tenant | 404 |

- **Attempted = recorded:** `+4` rows with `action='request.denied'` in the caller's tenant, `+0` in the probed
  tenant. The probed tenant never receives the caller's denial row.
- **Positive controls:** `GET /api/v1/orgs/{own}` and `GET /api/v1/branches/{own_branch}` answer 200 and write
  **no** denial row — a route that 404'd everything could not pass this module.
- **No existence oracle:** a receptionist (who holds no `org.read`) receives the *same* 403 and the same body
  for an existing foreign organisation and for an id that does not exist, and each refusal leaves one row.
- **Organisation scope is the boundary, not branch scope:** a branch-scoped receptionist reading a *sibling
  branch of its own tenant* gets 200. That is the documented contract of `GET /api/v1/branches/{id}`
  (WPA-1 `F-2.4`, Product Owner decision `POB-30`: *"one branch, inside the caller's own organization"*).
  The module pins it so the deliberate behaviour is not later read as a leak.

---

## §5 — Findings

### F-1 — Log redaction missed the format-string/argument split — **Medium** — **FIXED**

`common/log_redaction.py` redacted `record.msg` and each element of `record.args` **separately**. A log line
whose prefix is in the template and whose token is the argument —
`logger.info("GET /api/v1/track/%s 200", raw)` — matched neither part, and the raw tracking token reached the
output. Reproduced at both the record level and through a real `StreamHandler`; captured in
`test_a_tracking_token_is_redacted_from_a_log_record`.

**Fix:** the filter now also inspects `record.getMessage()` and, when a token survives there, replaces the
record with its redacted text (`msg` = redacted rendering, `args = ()`). A malformed record is left alone
(`try/except → return True`) so the filter can never drop a log line. The existing
`test_tracking_tokens.py::test_tracking_log_redaction` still passes.

**Status note.** That existing test *asserts this exact split-argument pattern* and has been recorded as
passing — yet the filter did not redact it. Why it passed (whether `caplog` record rendering differs, or the
assertion had not been observed running in that window) is **not established here**; what is established is
that the filter leaked before the fix and does not leak after it. Recorded as `VS-15-OPEN-03`.

### F-2 — A capability refusal is 403, not 404 — **by design, recorded**

`.clinerules` §3 requires a *non-disclosing 404* for cross-tenant access. A caller who does **not hold the
capability at all** is refused before any row is read, and the answer is 403 with an identical body for
*any* id. That is a capability denial, not a disclosure, and the module asserts the identical-answer property
so it cannot become an existence oracle.

### F-3 — No defect found in capability coverage — **measurement**

All 215 routes are classified; **0** declare a capability the matrix cannot grant; the only routes with no
capability are the 9 reviewed `AUTH_ONLY` entries (self-service / operational-policy reads), the 1
token-self-check and the 17 public entries (login, OTP challenge, tracking token, display board, health,
onboarding intake, invitation acceptance, service root).

---

## §6 — Open items

| ID | Item | Owner | State |
|---|---|---|---|
| `VS-15-OPEN-01` | Criterion 6 — no second operator has followed the runbook unaided | Product Owner / operator | **OPEN** |
| `VS-15-OPEN-02` | Criterion 1 — the behavioural isolation sweep covers 4 tenant/branch attempts, not all 215 routes; a full data-driven sweep needs per-route fixtures | VS-16 or a follow-up | **OPEN** |
| `VS-15-OPEN-03` | Criterion 4 — no whole-repository/whole-log credential scan; the F-1 redaction gap's earlier "passing" record is unexplained | follow-up | **OPEN** |
| `VS-15-OPEN-04` | Criterion 5 — readiness proven with stubbed dependencies, not observed on the running stack (a dependency-down drill needs the live stack) | VS-16 deployment checks | **OPEN** |
| — | `backend/common/log_redaction.py` changed: it is copied into **all eight** backend images, so deploying the fix needs eight rebuilds (`_tools/amsdp_rebuild.sh --all`). **Not deployed** — VS-16 | VS-16 | **OPEN** |

---

## §7 — Scope, deviations and what was not done

- **No schema change, no migration, no seed, no reset, no volume operation.** No `.env` or credential change.
- **No deployment.** The running host was not modified; its `amsdp-frontend` image remains the 2026-12-09
  build recorded in VS-14 (`VS-14-OPEN-04`, still open and not this work package's to close).
- **The database-backed module ran only against `amsdp_test`**, through the approved instrument; the suite's
  own `conftest.py` refuses any other target by name before the first test.
- **No weakening of any existing test or gate.** No permission was broadened; the coverage allow-lists are
  enumerations of what already exists.
- **Not built, and named as such:** the complete 215-route behavioural sweep, a whole-log credential scan, a
  live dependency-down drill, and monitoring/alerting configuration (VS-16).

---

## §8 — Governance and skill compliance (`.clinerules` §6)

- **Governance documents applied:** `.clinerules` §3 (non-negotiables), §7 (evidence standard), §9
  (execution boundaries), §11 (document placement), §12 (document index), §13 (environment and test-database
  rules), §14 (git workflow); Task List §VS-15 (P4 scope, P5 exclusions, P7 criteria);
  `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md` (route
  inventory, `F-2.4`/`POB-30`, `F-2.5`/`F-2.6`, `F-5`);
  `docs/decisions/AMSDP_POB-29_Platform_Level_Organization_Creation_Decision_Record_V1.0.md` (`GATE-TESTDB`
  passed 2026-12-11); `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`;
  `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`.
- **Skills:** none installed (`.clinerules` §5) — **no skill was used or claimed**; the routing table's
  "no installed skill → governance docs" path applied to every domain in this work package.
- **Tests and verification performed:** §3 (real results). Nothing is claimed beyond them.
- **Deviations:** none from governance. One **hardening fix** (`common/log_redaction.py`, F-1) is inside the
  VS-15 scope (secret redaction, task-list P4) and is recorded above.
- **Skills unavailable or not applicable:** all (no installed skill packages).

---

## §9 — Publication record

Publication follows `.clinerules` §14.1. The commit SHA and its verification are recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §156, because a commit cannot contain its own SHA.
