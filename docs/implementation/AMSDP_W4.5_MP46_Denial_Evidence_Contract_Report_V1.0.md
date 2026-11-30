# AMSDP — W4.5 / MP-46 Denial Evidence: Contract Implementation Report v1.0

**Status:** **IMPLEMENTED + TESTED (contract, database-free)**. **NOT VERIFIED** — no request was made to any
deployed instance, and no `queue.display.denied` row was written or read in this window. Live evidence remains
**PENDING** on the Product Owner's **D-10** authorisation and on the persistence half that **B-5** keeps unrun.

**Date:** 2026-11-28 · **Wave:** 4 · **Work package:** **W4.5** · **Package:** **MP-46** (read-only enforcement
plus denial accounting) · **Decision closed:** the **D-10** gap recorded in
`docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` §7.2, where `queue.display.denied` rows were
measured at **0** because the deployed backend predates `ffc3346`.

**Predecessor:** `docs/implementation/AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md`. **Companion
procedure:** `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` (prepared, not executed).

---

## 1. What the package asked for

The Master Implementation Programme's W4.5 block sets six items: re-read MP-46 and the D-10 procedure; verify that
both the `403` and the non-disclosing `404` denial paths record the required capability and target identifier;
verify that denial records carry no secrets, forged patient identity or unnecessary PII; add or retain automated
tests for **denial event count, fields, and no duplicate generic audit event**; prepare a controlled demo-host
procedure without executing it against the Ubuntu demo database; and record live verification as pending.

The fourth item is the one that had no guard. MP-46's assertions existed only in
`backend/tests/test_denial_audit.py`, and **every one of those tests needs PostgreSQL** for the trail. On this host
PostgreSQL is down (`psycopg2 … port 5433 failed: Connection refused`), so the contract was written down and
unexecuted — a green suite that contained no denial test at all.

## 2. Why the contract can be tested without a database

Two pieces decide everything MP-46 asserts, and neither touches a session:

| Piece | Where | What it decides |
|---|---|---|
| `denial_record(service, scope, status)` | `backend/common/denial_audit.py:128` | **Fields.** Reads the verified claims (`decode_token`, so signature and expiry are checked), the method, `safe_path(scope["path"])` and — only — `x-request-id`; returns `None` when the request cannot be attributed to a tenant. Query string, body, cookies and every other header are never read. |
| `DenialAuditMiddleware` | `backend/common/denial_audit.py:191` | **Count.** One call to `record_denial` per response whose status is in `DENIAL_STATUSES` (`{403, 404, 422}`, line 59), **unless** the response carries `DOMAIN_DENIAL_HEADER` (`x-amsdp-denial-audit`, line 76), which a domain route sets only after writing its own row — and which the middleware strips before the response leaves (line 223). |

The payload is fixed: `service`, `org_id`, `branch_id`, `action = DENIAL_ACTION` (`"request.denied"`, line 66),
`target_type = "http_request"`, `target_id = "METHOD /redacted/path"` (path truncated to `_MAX_PATH = 200`),
`actor_id`, `actor_role`, `after = {"status": …}` plus an optional `request_id` truncated to 64 characters, and
`reason = "denied status=<n>"`. `safe_path` replaces any segment matching `_OPAQUE_SEGMENT`
(`^[A-Za-z0-9_.~%+-]{20,}$`, line 79) with `{redacted}`.

Because those are pure functions of the ASGI scope, the contract can be asserted on a host where the database is
missing. That is the whole contribution: **not** a new mechanism, but a guard on the mechanism that already exists.

## 3. What was built

### 3.1 `backend/tests/test_denial_audit_contract.py` — new, 18 database-free tests

`10 353 B / 265 lines`. Its docstring states the boundary in its first paragraph: it deliberately does **not**
claim that a row reaches PostgreSQL, and the persistence half stays in `test_denial_audit.py` while B-5 is open.

| Half | Tests | What it pins |
|---|---|---|
| Payload (8) | `test_a_verified_token_attributes_the_denial_to_its_own_tenant`, `test_the_payload_has_exactly_the_contract_keys`, `test_nothing_is_written_without_a_token`, `test_a_forged_signature_writes_nothing`, `test_an_expired_token_writes_nothing`, `test_the_credential_and_the_query_string_are_never_recorded`, `test_a_token_in_the_path_is_redacted_before_it_is_stored`, `test_the_request_id_is_optional_and_bounded` | tenant/actor/role attribution from the **verified** token; the exact key set (`CONTRACT_KEYS`, so a field added later must be a deliberate edit); **no row at all** without a token, for a non-JWT, for a **forged signature** or for an expired token; no credential, cookie value, query parameter or opaque path segment in the payload; `x-request-id` optional and bounded at 64 |
| Middleware (10) | `test_a_refusal_records_exactly_one_row`, `test_a_domain_denial_suppresses_the_generic_row`, `test_the_domain_marker_never_reaches_the_client`, `test_a_cross_tenant_miss_records_one_row_and_adds_no_header`, `test_validation_is_recorded`, `test_an_allowed_request_records_nothing`, `test_a_server_error_is_not_a_denial`, `test_an_anonymous_denial_is_logged_not_stored`, `test_two_denials_are_two_rows_not_one`, `test_the_logged_denial_keeps_the_path_shape_only` | exactly one row per refusal; a domain-marked denial records **zero** generic rows; the marker header never reaches the client; `404` and `422` recorded, `200` and `500` not; `401` logged rather than stored (`audit_events.organization_id` is NOT NULL, so an unattributed denial has nowhere to go); two refusals two rows; the log line carries the path shape and not the token |

The middleware tests run a real `TestClient(DenialAuditMiddleware(app, service="contract"), raise_server_exceptions=False)`
with `record_denial` and `log_denial` monkeypatched, so the "500 is not a denial" classification is observed rather
than assumed.

### 3.2 `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` — new, prepared only

`16 609 B / 224 lines`. Six preconditions (**P5 is the authorisation gate**: written D-10 approval for exactly two
`PATCH` attempts), then Action A, Action B, an optional cross-tenant comparison (B2), the audit read-back, an
expected-results table with finding codes **F1–F10**, abort/rollback rules that forbid deleting the rows it
creates, and an evidence-record template. Treated in §5 below.

### 3.3 What was **not** changed

No production code, no schema, no migration, no frontend, no configuration. `backend/common/denial_audit.py` was
mutated twice to prove the new tests bite, then restored byte-identically (§4.2). The only non-document artefact
of this package is the test module.

## 4. Tests and evidence — what actually ran

### 4.1 The contract, green

```
pytest backend/tests/test_denial_audit_contract.py -q -p no:cacheprovider
..................                                                       [100%]
18 passed, 2 warnings in 2.83s      # first run in this window
18 passed, 2 warnings in 1.30s      # re-run after the restore, same 18
```

Log: `var/w45_denial_contract.txt` (the last run). **The count is the claim, not the clock** — as with the W4.4
figures, the wall-clock time is stated where measured and is not part of any assertion. The two warnings are
environmental and pre-existing, not from this module: a `StarletteDeprecationWarning` from `fastapi.testclient`
and, inside `test_a_forged_signature_writes_nothing`, an `InsecureKeyLengthWarning` — the test deliberately signs a
forged token with a short throwaway key, which is the point of the test.

### 4.2 Negative controls — the tests are load-bearing

Each control weakened **one** invariant and was expected to turn **one named test** red:

| Control | Change | Result | The test that failed |
|---|---|---|---|
| 1 | `and not domain_recorded["flag"]` removed from the middleware's status check (`denial_audit.py:223`) — i.e. the duplicate-row guard disabled | `1 failed, 17 passed` in 1.77 s | `test_a_domain_denial_suppresses_the_generic_row` — exactly the invariant the mutation removed (`var/w45_mutation1.txt`) |
| 2 | path redaction disabled in `safe_path` — the token-like segment is stored verbatim | `1 failed, 17 passed` in 1.24 s | `test_a_token_in_the_path_is_redacted_before_it_is_stored` (`var/w45_mutation2.txt`) |

Both failures are the *specific* test that guards the weakened invariant, not a general collapse of the module —
which is what distinguishes a control from a broken edit. That both mutations **applied** is also evidenced by the
failure names: a `.Replace()` that silently matched nothing would have left 18 passing tests.

### 4.3 The restore is proven, not asserted

```
var/denial_audit.orig.py    SHA-256 8F7C68470662D6FC2E9776EC19986CC0AAAB7B71195FE713D3B5D360DE9DA770
backend/common/denial_audit.py
                            SHA-256 8F7C68470662D6FC2E9776EC19986CC0AAAB7B71195FE713D3B5D360DE9DA770
git status --porcelain backend/common/denial_audit.py   → (no output)
```

The pre-mutation backup is byte-identical to the working file, and the file carries no diff at all. The `18 passed`
in §4.1 was re-run **after** the restore and is the number quoted everywhere.

### 4.4 What this half does **not** prove

- That a denial row reaches PostgreSQL. Nothing here opens a session; `record_denial`'s commit path is not executed.
- That the deployed backend behaves this way. `ffc3346` is present in this tree
  (`git log --oneline -- backend/queuing/displays.py` → `ffc3346 feat(queuing): record capability and target id on
  both display denial paths`), and the demo host's build was recorded as **older** — which is exactly why D-10
  needs a procedure rather than a test.
- Anything about `audit_events` retention, immutability triggers or row counts in a real trail (B-5).

## 5. The live procedure, and why each step is shaped the way it is

The procedure is the deliverable that turns "the code should do this" into "someone can prove it on the host". Note
first what the W4.5 item about the domain row rests on: the assertions that `after.capability` and the target id are
written on both refusal classes live in `tests/test_display_admin.py`, which cannot run here (B-5), so **that item
is satisfied by source read, not by execution** — and the contract module in §3.1 covers the generic recorder, not
`_denied`. The decisions worth recording:

- **Action A is refusal-by-capability, not by guessed id.** The display id is resolved first by an account that may
  list displays (`org_admin`), then the write is attempted by `receptionist`. `_require_manage`
  (`backend/queuing/displays.py:161`) runs at line 425 of `update_display` — **before** the tenant-scoped lookup at
  426–428 — so the refusal is about the capability and the id cannot be used as an oracle.
- **Action B must use `org_admin`, and that is stated.** A receptionist would be stopped at `403` before the
  lookup, so a missing-id probe from that account would prove nothing about non-disclosure. The `404` is raised on
  `not display or not branch_accessible(auth, display.branch_id)`, and `_denied` writes the row **before** raising.
- **The list route's real shape is honoured.** `GET /api/v1/queue/displays` requires `queue.display.manage` and
  answers `{branch_id, can_manage, displays: [...]}`; an organisation-level administrator must name the branch
  (`422 "branch_id is required"` otherwise). The procedure therefore calls `?branch_id=demo-br-001` and stops if it
  does not find exactly one `cardio` display, instead of dereferencing `null`.
- **The read-back uses the organization route.** `GET /api/v1/audit/organization/{org_id}`
  (`backend/audit/main.py:85`, `audit.read`) — **not** `/api/v1/audit/{target_id}`, which matches on `target_id`
  and would return nothing for an organisation code. `_apply_branch_scope` returns the query unfiltered for
  `is_org_admin`/`is_super_admin` and narrows only branch-bound readers, which is why the read-back names the
  account: Action A's row lands on the *receptionist's* branch, and a scoped read could legitimately show fewer
  than two rows while both exist.
- **The rows are append-only.** Abort/rollback forbids deleting the two rows to restore a clean count
  (`.clinerules` §3); the evidence records the new count instead. A denial that was erased is worse than a denial
  that was logged.
- **P5 is a hard gate.** The document states in its own text that it is **not** authorisation: two `PATCH`
  attempts need the Product Owner's written D-10 approval, and a third (B2, cross-tenant) needs its own.

## 6. Figures from the previous wave, re-checked rather than inherited

Revision 73 of the Docs Index described the W4.4 numbers as re-measured; this window re-opened the logs and the
code behind each one, and Revision 74 narrows the earlier claim to what the logs actually show. Nothing was
corrected silently — the superseded wording stands in Revision 73.

| W4.4 figure | Re-read in this window | Source |
|---|---|---|
| `test_report_export.py` **44 passed** | `44 passed in 0.08s`; the post-mutation re-run logged `44 passed in 0.07s` | `var/w44_be_tests.txt`, `var/w44_mutation_restored.txt` |
| Route probe: `200`, download headers, BOM | `csv status: 200`, `text/csv; charset=utf-8`, `attachment; filename="amsdp-operational-report_2026-03-10.csv"`, `no-store`, `nosniff`, `starts with BOM : True` | `var/w44_route_probe.txt` (3 126 B) |
| **51 CSV lines / 50 data rows / 0 bare LF** | `CRLF rows : 51`, `bare LF : 0`, `total lines : 51  data rows: 50` | same |
| Formula escaping, Bangla intact, empty average | `["booking_source,count,'=1+1,2"]`, `["booking_source,count,'+SUM(A1),1"]`, `booking_source,count,অনলাইন,0`, `queue,avg_wait_minutes,,` | same |
| `test_report_export_api.py` blocked, not passing | `21 errors in 18.92 s` at fixture setup, `port 5433 … Connection refused` | `var/w44_api_tests.txt` |
| `test_operational_reports.py` blocked | `16 errors in 16.19 s`, same fixture failure | `var/w44_reports_db_blocked.txt` |
| `var/` is git-ignored | `.gitignore` line 50 is `/var/` | `.gitignore` |

## 7. What this report refuses to claim

- **No VERIFIED claim.** Under the evidence standard (`.clinerules` §7) a VERIFIED state needs a second,
  independent artefact — for MP-46 that is an audit read-back from a deployed instance, which does not exist.
- **No persistence claim.** The contract tests never open a session; `tests/test_denial_audit.py`,
  `tests/test_display_admin.py`, `tests/test_report_export_api.py` and `tests/test_operational_reports.py` remain
  **BLOCKED (B-5)**, not passing.
- **No live procedure.** Nothing was executed on the demo host; `P5` authorisation was not requested in this
  window, and no audit row was created or read.
- **No Requirement 8 claim.** Opening the exported CSV beside the screen was not done and is not implied here.
- **No new capability.** The report describes a guard on existing code plus a prepared procedure; it does not
  claim a new endpoint, a new table, a new migration or a new UI control.

## 8. Governance and Skill Compliance

**Applicable governance documents (§4 routing).** Read in this window:

| Domain (§4 row) | Document | Instructions applied |
|---|---|---|
| Audit / data integrity / reporting | `ai_factory/docs/agent-rules/saas-observability.md` (as adapted) | §3 *never log JWTs, tokens or credentials* — asserted by `test_the_credential_and_the_query_string_are_never_recorded` and the 401 log test; §5 *a denial is a first-class signal: count it, do not swallow it* — the whole package; §6 anti-pattern **The Silent Denial** — the reason MP-46 exists; §7 self-check answered in §4 and §7 here |
| Authentication / RBAC | `saas-auth-and-authorisation.md` (as adapted) | §7.1 server-side authorisation (`_require_manage` before the lookup); §7.2 tenant from the principal (verified claims only); §7.3 **cross-tenant 404, not 403** (Action B, B2); §7.4 denials recorded; §10 "are the ALLOW and DENY cases both tested?" — `test_an_allowed_request_records_nothing` is the ALLOW half |
| Backend API / service endpoints | `saas-application-security.md` (as adapted) | §2 control order (server-side authorisation, tenant from the principal); §3.1, §3.2, §3.10 *evidence over assertion — ALLOW and DENY tests*; anti-patterns **The Helpful 403** and **The Body-Tenant** guarded by the payload tests |
| Multi-tenant data | `saas-multitenant-data.md` (as adapted) | §2 the tenant key is `organization_id` (no second column introduced); §3 cross-tenant DENY; §9 self-check — org-scoped queries, cross-tenant DENY test |
| Documentation | `.clinerules` §11–§12, `docs/governance/AMSDP_Docs_Index_V1.0.md` | new documents written under `docs/testing/` and `docs/implementation/`; collision checked before writing; index updated in the same task (Revision 74) |

**Skills.** *No skill was used, because none is installed.* Verified in this window: `.clinerules/skills`,
`.claude/skills`, `skills/` and `.cline/skills` do not exist. The §4 table's "skill slot" for every applicable row
is empty, so the governance documents above are the instruction set, as `.clinerules` §5 requires. No skill was
simulated or claimed.

**Verification performed (real results).** `18 passed` twice (2.83 s, then 1.30 s on the re-run after the restore);
two mutation controls each failing exactly the guarded test (`var/w45_mutation1.txt`, `var/w45_mutation2.txt`);
byte-identity of the restored file proven against its pre-mutation backup by SHA-256 and by `git status`; every
W4.4 figure in §6 re-read from its log.

**Deviations and exceptions.** (1) `test_denial_audit.py`, `test_display_admin.py`, `test_report_export_api.py`
and `test_operational_reports.py` cannot run on this host (B-5) — reported, not worked around with a database
stub. (2) The live procedure was deliberately **not** executed; D-10 needs written authorisation first.
(3) `.clinerules` §9 asks for tests to be run when required for honest evidence; this package's whole purpose is
verifiable evidence, so the contract suite and both controls were executed, and their logs kept in `var/`.

**Unresolved.** B-5 (no PostgreSQL) and D-10 (no authorised host) are both external and remain open.

## 9. Files touched

| File | Change |
|---|---|
| `backend/tests/test_denial_audit_contract.py` | **new** — 18 database-free contract tests (`10 353 B / 265 lines`) |
| `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` | **new** — the controlled procedure, prepared and not executed (`16 609 B / 224 lines`) |
| `docs/implementation/AMSDP_W4.5_MP46_Denial_Evidence_Contract_Report_V1.0.md` | **new** — this report |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | modified — **Revision 74** registers both new documents and the new test module, and records what ran |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | modified — the **WP-10 / W4.5** summary row in the package table, and **§25** (the eighth-window narrative) |
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` | modified — the W4.5 checklist items ticked with per-item justification, plus a dated status block |

**Working tree.** `backend/common/denial_audit.py` carries **no diff** (`git status --porcelain` empty for the file;
SHA-256 equal to the pre-mutation backup). No other production file was touched by this package. `var/` holds the
logs (`w45_denial_contract.txt`, `w45_mutation1.txt`, `w45_mutation2.txt`, `denial_audit.orig.py`) and is
git-ignored.

## 10. What is left, and what the next session should do first

1. **MP-46 live evidence (D-10)** — needs the Product Owner's written authorisation for exactly two `PATCH`
   attempts and an authorised demo host. Then run
   `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` in order, stop at the first deviation, and
   write `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Record_V1.0.md` with a verdict line that is `VERIFIED`
   only if every row of the procedure's §5 is satisfied. Do not delete the two rows it creates.
2. **B-5** — bring PostgreSQL up and run the persistence halves: `tests/test_denial_audit.py`,
   `tests/test_display_admin.py`, `tests/test_report_export_api.py`, `tests/test_operational_reports.py`. Until
   then MP-46's persistence half stays **BLOCKED**, not passing.
3. **Next unblocked package — W5.1 / MP-09 (priority management).** Named by the Master Programme as the next
   package in sequence; nothing in this one blocks it.
4. **Carried from W4.4 and still open:** Requirement 8 (open the exported file beside the screen) is **not done**
   and is not claimed anywhere in this report.
