# AMSDP — VS-15 — Closure Evidence Record (V1.0)

| | |
|---|---|
| **Document** | `docs/testing/AMSDP_VS-15_Closure_Evidence_Record_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-15** — the evidence that narrows or closes the four open items without a deployment |
| **Authorisation** | `AMSDP-PO-STANDING-VS05-16-AUTH-01` (VS-05 … VS-16); Task List §VS-15 P7/P8; `.clinerules` §13, §15 |
| **Author** | Cline (agent), on the Windows development workstation |
| **Database used** | `amsdp_test` only, least-privilege role `amsdp_test_runner`, via `_tools/amsdp_test_db_env.ps1` (`GATE-TESTDB` passed 2026-12-11). **`amsdp` and `amsdp_demo` untouched.** |
| **Status** | **EVIDENCE — WORK DONE, NOT DEPLOYED.** VS-15 remains **`IMPLEMENTED · TESTED — PARTIAL`**; **not `VERIFIED`**, **not `ACCEPTED`**. Two open items close, one narrows, one is unchanged |

---

## §1 — The four open items, and where this work package leaves them

| ID | Was | Now | Evidence in this record |
|---|---|---|---|
| `VS-15-OPEN-01` | no second operator has followed the runbook unaided | **OPEN — instrument prepared** | `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` (§2). A person other than the author must walk and sign it; the author cannot |
| `VS-15-OPEN-02` | behavioural isolation sweep covers 4 attempts | **OPEN — widened to 17 attempts across eight services** (21 attempts in total with the earlier four) — still not a per-route sweep of all 215 | §3 below |
| `VS-15-OPEN-03` | no whole-log/repository credential scan; the F-1 "earlier pass" unexplained | **CLOSED for the two gaps it names** — the scans ran and found no real credential; the F-1 pass is **explained and the test repaired** | §4 and §5 below. *Criterion 4 itself is not claimed VERIFIED: nothing here scans response bodies for a full contact address* |
| `VS-15-OPEN-04` | readiness proven with stubs, not on the running stack | **OPEN — procedure prepared** | `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` (§6). Needs the `D-2` window for the dependency-down drill |
| the F-1 fix (`backend/common/log_redaction.py`) | needs eight backend image rebuilds | **STILL NOT DEPLOYED** | VS-16; see the deployment checklist |

---

## §2 — Second-operator runbook walkthrough (`VS-15-OPEN-01`)

Prepared: `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` — nine numbered steps (W1–W9) that
mirror the runbook's own sections, with the command, the expected output, a findings table and a sign-off block.
W1–W6 plus the two read-only questions W7–W8 are the walk; W9 (stop/start) requires a Product Owner window.
**Nothing was executed.** The walk must be performed by a person other than the author; until the sheet is signed,
`VS-15-OPEN-01` is open.

---

## §3 — The expanded behavioural isolation sweep (`VS-15-OPEN-02`)

New module: `backend/tests/test_vs15_behavioural_isolation_sweep.py` (5 tests, database-backed). It seeds a full
resource graph in two tenants — organisation, branch, doctor, patient, schedule, session, appointment, queue entry
— and makes **17 verified-token foreign attempts** with an `org_admin` of the other tenant, across **eight**
services:

| Service | Attempts |
|---|---|
| `organization` | organisation read; organisation branches; branch read; branch **write** (`PATCH`) |
| `identity` | staff-user read |
| `patient` | patient read; patient **write** (`PATCH`) |
| `doctor` | doctor read; doctor branch assignments |
| `scheduling` | schedule read; schedule sessions |
| `appointment` | appointment read; appointment attendance; appointment **status write** (`PATCH`) |
| `queuing` | queue-entry transition (`PATCH` `call`); queue slip read |
| `audit` | organisation audit-trail read |

**What it asserts**

| Property | Result |
|---|---|
| Every attempt answered **404** — the non-disclosing status `.clinerules` §3 requires, never 403, never 2xx | 17 / 17 |
| Denial rows recorded in the **caller's** tenant | 17 = attempted 17 |
| Denial rows in the **probed** tenant | **0** |
| Every row names `{method} {safe_path}` and `denied status=404`; no raw identifier of the probed tenant in the trail (`safe_path` redacts the staff-user uuid) | asserted |
| Positive controls — the owning tenant reading the same records, one per service | **7 / 7 answered 200, 0 denial rows** |
| No existence oracle: an existing foreign id and an unknown id give the identical 404 body (patient, appointment) | asserted |
| Documented non-404: `GET /api/v1/audit/{target_id}` answers **200 with an empty list** for a foreign target, never foreign rows | asserted |

**Runs (real results)**

| Run | Command | Result |
|---|---|---|
| The new module alone | `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` | **5 passed** (8.01 s) |
| With the reconciliation module and the denial-audit module | `pytest -q tests\test_vs15_behavioural_isolation_sweep.py tests\test_vs15_cross_tenant_reconciliation.py tests\test_denial_audit.py` | **18 passed** (55.13 s) |
| The no-database VS-15 suites + collection purity | `pytest -q tests\test_vs15_authorisation_matrix_coverage.py tests\test_vs15_health_and_secrets.py tests\test_collection_purity.py` | **18 passed** (17.23 s) |

The **static** inventory remains the proof for all 215 routes (0 unclassified, 0 capabilities the matrix cannot
grant); the behavioural sweep is now 21 attempts (17 + the 4 of the reconciliation module) over eight services and
eight resource kinds, and **not** one attempt per route — the count is stated, not rounded up.

---

## §4 — The whole-log and whole-repository credential scan (`VS-15-OPEN-03`, first half)

**Safe by construction:** only counts and file:line references with the matched text masked were produced; no
matched value, token, DSN or key was printed into any output, file or this record (`.clinerules` §3, §12).

### 4.1 The running stack's container logs (Ubuntu host, read-only)

`docker logs` for all ten containers of project `amsdp`, one single-pass `awk` scan per container, counts only.
Captured in `var/vs15_whole_log_scan_host.txt` on the workstation.

| Container | lines | bytes | jwt | bearer | dsn | track_token | private_key | secret_assign | aws_key | password_assign |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| appointment | 33,877 | 2,184,319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| audit | 39,297 | 2,514,899 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| db | 10,768 | 1,556,684 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| doctor | 39,532 | 2,532,453 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| frontend | 56 | 1,055 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| identity | 39,347 | 2,519,084 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| organization | 40,172 | 2,587,701 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| patient | 39,404 | 2,524,304 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| queuing | 39,502 | 2,536,415 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scheduling | 39,485 | 2,531,269 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **321,440** | **21,488,183** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **0** |

**No finding across ~20.5 MiB of running-stack logs.** Caveat stated plainly: this is the log the running
containers have kept; the containers are the pre-VS-15 build, so this is evidence about the logs that exist, not a
proof about what future code logs — that is what the F-1 fix and its repaired test address (§5).

### 4.2 The workstation's `var/` artefacts (gitignored) and the tracked repository

Same eight patterns; each value classified as `empty`, `shell-reference`, `placeholder`, `fixture` or
`literal-looking` **without printing it** (`var/vs15_local_scan_classify.py`, `var/vs15_repo_scan.py`,
`var/vs15_credhit_locate.py`).

| Corpus | files | bytes | jwt | bearer | track_token | private_key | aws_key | dsn_password | secret_assign | password_assign | literal-looking |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|
| `var/` (local) | 344 | 23,891,157 | 0 | 0 | 0 | 0 | 0 | shell-reference 2 | empty 7, placeholder 6, shell-reference 2 | placeholder 4,217 | **0** |
| tracked files (`git ls-files`) | 1,157 | 24,456,122 | 1 | 1 | 0 | 1 | 0 | placeholder 34, shell-reference 24 | empty 3, placeholder 48, shell-reference 11 | — | **0** |

The three tracked-file hits are **test fixtures**, located and masked:

| Pattern | File:line | What the masked line is |
|---|---|---|
| bearer | `ai_factory/tests/unit/test_logging_redaction.py:27` | `out = redact("Authorization: [MATCH]")` — an input to a redaction unit test |
| private_key | `ai_factory/tests/unit/test_logging_redaction.py:41` | a synthetic `-----BEGIN PRIVATE KEY-----` fixture with the placeholder body `SUPERSECRETBASE64` |
| jwt | `backend/tests/test_announcement_attestation.py:203` | a `eyJ…` string fragment used as an input-validation case |

**No real credential, key, DSN password or token in the tracked repository or in `var/`.**

---

## §5 — The F-1 investigation: why the earlier test "passed" (`VS-15-OPEN-03`, second half)

**Finding F-1 explained — the earlier pass was vacuous, not a false negative of a working filter.**

`test_tracking_tokens.py::test_tracking_log_redaction` adds `TokenRedactionFilter` to a logger named
`test_redaction`, calls `logger.info(...)` three times, and asserts inside a loop over `caplog.records`. Two facts
combine:

1. pytest's `caplog` attaches its handler to the root logger and leaves the root level at **WARNING**; a child
   logger with level `NOTSET` inherits it, so `logger.info(...)` never builds a record — the loop ran **zero times**
   and the assertions never executed.
2. With the logger level at INFO, the pre-fix filter redacts `record.msg` and each `record.args` element
   *separately*; in the split shape `("GET /api/v1/track/%s 200", raw)` neither part matches, and the raw token
   reaches the output.

**Evidence (all in `var/`, reproducible):**

| Probe | Result |
|---|---|
| `var/vs15_f1_probe.txt` — case A, parent WARNING (pytest default), pre-fix filter | `records=0 raw_present=False assertions_executed=NO` |
| case B — child level INFO, pre-fix filter | `records=1 raw_present=True` → **the assertion would fail** |
| case C — child level INFO, the fixed filter | `records=1 raw_present=False redacted=True` |
| `var/vs15_caplog_probe.txt` — inside a real pytest run | `WITHOUT set_level: root=30 effective=30 captured=0` · `WITH set_level: root=30 effective=20 captured=1` |
| `var/vs15_f1_strengthened_probe.txt` — the strengthened assertion against the pre-fix filter | **1 failed** — `Raw token leaked through filter: GET /api/v1/track/SSS…` |

**The repair** (`backend/tests/test_tracking_tokens.py`, `test_tracking_log_redaction`): the test now calls
`caplog.set_level(logging.INFO, logger="test_redaction")` and asserts `seen == 3`, so it can only pass when the
filter actually ran. Re-run after the repair: `pytest -q tests\test_tracking_tokens.py -k redaction` → **1 passed**
(16 deselected). No production code changed in this work package; `common/log_redaction.py` already carries the
VS-15 fix.

---

## §6 — Live readiness verification (`VS-15-OPEN-04`)

Prepared: `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` — §3 the up-state checks (safe
at any time), §4 the dependency-down drill (stops only `db`, needs the **`D-2` window**), §5 the evidence it must
produce. **Not executed** — the fail-closed half is proven with a stub engine only. `VS-15-OPEN-04` stays open.

---

## §7 — Every run in this work package (real results)

| # | Command | Result |
|---|---|---|
| 1 | `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` (on `amsdp_test`) | **5 passed** (8.01 s) |
| 2 | `pytest -q tests\test_vs15_behavioural_isolation_sweep.py tests\test_vs15_cross_tenant_reconciliation.py tests\test_denial_audit.py` (on `amsdp_test`) | **18 passed** (55.13 s) |
| 3 | `pytest -q tests\test_vs15_authorisation_matrix_coverage.py tests\test_vs15_health_and_secrets.py tests\test_collection_purity.py` (no database) | **18 passed** (17.23 s) |
| 4 | `pytest -q tests\test_tracking_tokens.py -k redaction` (on `amsdp_test`, after the test repair) | **1 passed**, 16 deselected (2.70 s) |
| 5 | `python var\vs15_f1_probe.py` | cases A/B/C as §5 |
| 6 | `python -m pytest var\test_caplog_probe.py -q -s` | `captured=0` / `captured=1` as §5 |
| 7 | `python -m pytest var\test_f1_strengthened_catches_prefix_leak.py -q` | **1 failed** — proves the repaired assertion rejects the pre-fix filter |
| 8 | host whole-log scan (`docker logs` ×10, `awk`) | 0 hits, table in §4.1 |
| 9 | `python var\vs15_local_log_scan.py`; `python var\vs15_local_scan_classify.py` | 0 literal-looking values |
| 10 | `python var\vs15_repo_scan.py`; `python var\vs15_credhit_locate.py` | 3 synthetic test fixtures, 0 real credentials |
| 11 | `_tools/amsdp_test_db_env.ps1 -Verify` | `connected database = amsdp_test; role = amsdp_test_runner; alembic revision = a7c4f1e93b58`; role is not superuser/createdb/createrole |

**Not run, and why.** The full backend suite (latency-bound over the LAN; CI is its gate) and the frontend suite
(no frontend file changed). The host stack was **read only**.

---

## §8 — Open items after this work package

| ID | State | Note |
|---|---|---|
| `VS-15-OPEN-01` | **OPEN** | walkthrough prepared; no second operator has walked it |
| `VS-15-OPEN-02` | **OPEN (narrowed)** | 21 behavioural attempts over eight services; the 215-route *static* inventory stays the complete-coverage proof |
| `VS-15-OPEN-03` | **CLOSED** for its two named gaps | whole-log/repository scans ran (no finding); F-1 explained and its test repaired. Criterion 4 is still **not** claimed VERIFIED — no scan here covers a full contact address in a response body |
| `VS-15-OPEN-04` | **OPEN** | procedure prepared; live observation needs the `D-2` window |
| F-1 fix not deployed | **OPEN** | `backend/common/log_redaction.py` needs eight backend image rebuilds — VS-16 |

**Status preserved: `VS-15` = `IMPLEMENTED · TESTED — PARTIAL`; not `VERIFIED`; not `ACCEPTED`.**

---

## §9 — Files changed in this work package

| File | Change |
|---|---|
| `backend/tests/test_vs15_behavioural_isolation_sweep.py` | **new** — 5 tests, database-backed, 17 foreign attempts across 8 services |
| `backend/tests/test_tracking_tokens.py` | `test_tracking_log_redaction` repaired: `caplog.set_level(logging.INFO, …)` + `seen == 3` assertion (was vacuous; §5) |
| `docs/testing/AMSDP_VS-15_Closure_Evidence_Record_V1.0.md` | **new** — this record |
| `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` | **new** — the `VS-15-OPEN-01` instrument |
| `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` | **new** — the `VS-15-OPEN-04` procedure |

No production code changed; no schema, no migration, no seed, no reset, no credential change, no deployment.
`var/` probes are gitignored and not committed; their results are quoted above.

---

## §10 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §3 (secrets never travel; denials audited), §7 (evidence standard),
  §11/§12 (placement and registration), §13 (test-database rules — `amsdp_test` only, least-privilege role),
  §15 (nothing deployed); Task List §VS-15 P4/P7/P8;
  `docs/implementation/AMSDP_VS-15_Security_Hardening_and_Operational_Readiness_Implementation_Report_V1.0.md`
  (the items this closes or narrows); `backend/common/denial_audit.py` (`safe_path`, the denial middleware);
  `backend/tests/test_vs15_cross_tenant_reconciliation.py` (the module this expands).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Deviations:** none. One existing **test** was strengthened (it was vacuous); no existing test was weakened and
  no permission was broadened.
- **Written to:** `docs/testing/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and in
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§159).

---

## §11 — Addendum, 2026-12-17: the behavioural sweep widened again (17 → 24 attempts)

**Authority:** Product Owner instruction `AMSDP-PO-VS16-DECISIONS-01`, item 5 (continue `VS-15` evidence work where
possible without a deployment). **No production code, schema or migration changed**; the only code change is
the test module `backend/tests/test_vs15_behavioural_isolation_sweep.py`, on `amsdp_test` only (`amsdp_test_runner`).

**What was added.** Seven verified-token foreign attempts on the newer surfaces the earlier set did not name,
using the same seeded rules and the same `org_admin` caller, each with an own-tenant positive control:

| Service | New attempt | Own-tenant control |
|---|---|---|
| `identity` | `GET /api/v1/staff/users/{user}/role-assignments` | 200 |
| `identity` | `GET /api/v1/staff/users/{user}/capabilities` | 200 |
| `organization` | `GET /api/v1/branches/{branch}/floors` | 200 |
| `organization` | `GET /api/v1/branches/{branch}/facility` | 200 |
| `organization` | `GET /api/v1/orgs/{org}/settings-summary` | 200 |
| `patient` | `GET /api/v1/orgs/{org}/patient-accounts-config` | 200 |
| `appointment` | `GET /api/v1/appointments/{appointment}/payments` | 200 |

**Result (real run, 2026-12-17, `amsdp_test`):** `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` —
**5 passed** (13.39 s). Every attempt (24 / 24) answered **404**; denial rows recorded in the caller's tenant
**24 = 24**; rows in the probed tenant **0**; own-tenant controls **14 / 14 answered 200** with no denial row.

| Combined run | Result |
|---|---|
| sweep + reconciliation + denial audit | **18 passed** (22.67 s) |
| no-database VS-15 selection + collection purity | **18 passed** (10.77 s) |

**`VS-15-OPEN-02` remains OPEN — narrower.** The behavioural sweep is now **28 attempts in total** (24 + the 4 of
`test_vs15_cross_tenant_reconciliation.py`) across all eight backend services — still **not** one attempt per
route over the 215-route inventory; the static inventory remains the complete-coverage proof.

**Status preserved: `VS-15` = `IMPLEMENTED · TESTED — PARTIAL`, not `VERIFIED`, not `ACCEPTED`.**
`VS-15-OPEN-01` (second operator), `-OPEN-02` (as above) and `-OPEN-04` (needs the `D-2` window, which the
2026-12-17 instruction did **not** schedule) stay open; `-OPEN-03` stays closed for its two named gaps.
The counts in §3, §7 and §8 above describe the 17-attempt state of the earlier work package; this section is
the current count.

---

## §12 — Addendum, 2026-12-17: authorisation coverage widened (24 → 36 attempts), walkthrough arranged, live-readiness preparation

**Authority:** Product Owner instruction, 2026-12-17 (item 3): arrange the second-operator walkthrough, expand
authorisation coverage where feasible, and prepare live readiness verification. **No production code, schema or
migration changed**; the only code change is the test module `backend/tests/test_vs15_behavioural_isolation_sweep.py`,
run on `amsdp_test` only (`amsdp_test_runner`).

### 12.1 The sweep widened 24 → 36 attempts (+12 own-tenant controls)

| Service | New foreign attempt | Method | Own-tenant control |
|---|---|---|---|
| `organization` | `/api/v1/branches/{branch}/departments` | GET | 200 |
| `organization` | `/api/v1/branches/{branch}/rooms` | GET | 200 |
| `organization` | `/api/v1/orgs/{org}/specialties` | GET | 200 |
| `organization` | `/api/v1/orgs/{org}/announcement-config` | GET | 200 |
| `organization` | `/api/v1/orgs/{org}/queue-calling-config` | GET | 200 |
| `doctor` | `/api/v1/doctors/{doctor}/specialties` | GET | 200 |
| `doctor` | `/api/v1/orgs/{org}/registration-policy` | GET | 200 |
| `doctor` | `/api/v1/orgs/{org}/doctor-mobile-policy` | GET | 200 |
| `scheduling` | `/api/v1/schedules/{schedule}/blocks` | GET | 200 |
| `scheduling` | `/api/v1/schedules/{schedule}/requests` | GET | 200 |
| `scheduling` | `/api/v1/doctors/{doctor}/sessions` | GET | 200 |
| `appointment` | `/api/v1/appointments/{appointment}/cancel` (write) | POST | — (write; no GET control) |

Every caller is `org_admin` of the *other* tenant, which holds every capability the route gates on, so a 403
would be a finding and not an answer. `GET /api/v1/orgs/{org}/announcement-pack` was deliberately **not** probed:
it is gated on a pack-selection capability rather than a tenant capability, so a foreign `org_admin` would be
refused on capability before any tenant decision.

### 12.2 One probed route answers a scoped list, not 404

`GET /api/v1/branches/{branch}/sessions` probed with another tenant's branch returned **200 `[]`**, not 404, on
the first run. Cause read from the code: `require_branch_access` admits an `org_admin` to any branch id (branch
scope is a within-tenant control), and `list_branch_sessions` then filters rows by
`ScheduleSession.organization_id == auth.organization_id`. **No row crosses tenants**, and the endpoint is not an
oracle: an unknown branch id answers the identical `200 []`. The behaviour is pinned in the new
`test_the_branch_session_read_is_scoped_rather_than_refused` — the same treatment the audit target read already
gets. It is not counted among the 36 attempts. Whether the Product Owner wants this read changed to the 404
convention is a separate question; **no production code was changed**.

### 12.3 Real results (2026-12-17, `amsdp_test`, `amsdp_test_runner`)

| Run | Result |
|---|---|
| `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` | **6 passed** (15.64 s) |
| sweep + reconciliation + denial audit | **19 passed** (31.19 s) |
| no-database VS-15 selection (coverage, health/secrets, denial-audit contract) | **34 passed** (4.65 s) |

Every attempt (36 / 36) answered **404**; denial rows recorded in the caller's tenant **36 = 36**; rows in the
probed tenant **0**; own-tenant controls **26 / 26 answered 200** with no denial row; the scoped-read pin
answered `200 []` for both the foreign and the unknown id.

**`VS-15-OPEN-02` remains OPEN — narrower.** Behavioural attempts are now **40 in total** across both modules
(36 here + 4 in `test_vs15_cross_tenant_reconciliation.py`) over all eight services — still **not** one attempt
per route over the 215-route inventory; the static inventory remains the complete-coverage proof.

### 12.4 Second-operator walkthrough (`VS-15-OPEN-01`) — arranged, waiting for the person

- **Instrument:** `docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` (W1–W9, findings table,
  sign-off block).
- **Arrangement state:** the worksheet preconditions that can be checked from here were **read-verified today**
  during the read-only `D-1.f` pre-check session (pending-migrations register §7): precondition 1 — SSH
  Windows → host works; precondition 3 — ten services `Up … (healthy)`; host HEAD read as
  `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` (the walker records it in the worksheet §6 at the time of the walk —
  it may move).
- **What is still needed, and cannot be supplied by the author:** a **person other than Cline** — the Product
  Owner or a technician the Product Owner designates — to walk W1–W8 and sign §6. W9 (stop/start) still needs a
  Product Owner window. Until §6 is signed, `VS-15-OPEN-01` stays **OPEN**; an agent cannot arrange a second
  human and does not claim to have done so.

### 12.5 Live readiness verification (`VS-15-OPEN-04`) — preparation status

- **Procedure:** `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` — §3 up-state checks
  (safe at any time) and §4 dependency-down drill (needs the `D-2` window).
- **Prepared / re-read now:** the read-only up-state facts were read today for the `D-1.f` pre-check — ten
  services healthy, `amsdp` at `d1a4c7e92b38`, `queue_entries` 49 rows. The `D-1.f` precondition answer (**zero
  duplicate rows**, pending-migrations register §7.2) is now on record, so the one check in the VS-16 review whose
  answer can stop a migration is answered on the data as at 2026-12-17 11:40 UTC.
- **Not performed:** the §4 drill, any restart/rebuild/fetch; `D-2` remains **NOT SCHEDULED** and nothing was
  redeployed. `VS-15-OPEN-04` stays **OPEN** until the live verification is actually observed in a `D-2` window.

### 12.6 Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §3 (fail-closed access rules unchanged), §7 (evidence standard), §11/§12 (placement
  and registration), §13.5 (the sweep ran on the dedicated test database only; `amsdp` was read-only),
  §14 (publication), §15.3 (nothing deployed).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Written to:** `docs/testing/` (this record); registered in `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (Revision 208) and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§165).
- **Status preserved: `VS-15` = `IMPLEMENTED · TESTED — PARTIAL`, not `VERIFIED`, not `ACCEPTED`.** This section
  supersedes the counts in §11: sweep **24 → 36** attempts, controls **14 → 26**, combined total **28 → 40**.

---

## §13 — Addendum, 2026-12-17: `D-6` recorded — the foreign branch-session read is an approved, intentional exception

**Authority:** Product Owner instruction `AMSDP-PO-DECISIONS-D5-D6-01` (2026-12-17), §2 `D-6`, recorded in
`docs/decisions/AMSDP_POB-40_D-5_VS-14_Contrast_Follow-Up_and_D-6_Branch_Session_Response_Decision_Record_V1.0.md`
§3. **No production code, schema, migration or test was changed by this addendum.**

### 13.1 The decision

The Product Owner decided **RETAIN CURRENT BEHAVIOR** for `GET /api/v1/branches/{branch}/sessions`: a foreign
organization-admin request returns **`200 []`** when the branch belongs to another organization and no
caller-visible sessions exist. The behaviour is **not** changed to 404; access is **not** broadened and no
foreign session data is exposed; the organization-scoped filtering in `list_branch_sessions`
(`ScheduleSession.organization_id == auth.organization_id`) is preserved.

It is an **intentional, approved exception** to the otherwise common foreign-resource 404 behaviour: the route
is admitted by `require_branch_access` as a within-tenant branch-scope control and answers a caller-filtered
list; the response discloses nothing, because no row crosses tenants and a foreign branch id answers exactly
what an unknown id answers.

### 13.2 Distinct from the audit-target read

`D-6` decides the **branch-session list only**. It is recorded separately from the audit-target read finding of
§12.2, which remains its own documented non-404 with its own pin. Neither decision generalises to other scoped
reads.

### 13.3 Finding and test evidence preserved

- **Finding:** §12.2 above (unchanged).
- **Retained regression test:** `test_the_branch_session_read_is_scoped_rather_than_refused` in
  `backend/tests/test_vs15_behavioural_isolation_sweep.py` — retained unchanged, as `D-6` requires.
- **Re-run 2026-12-17** on the dedicated test database (`amsdp_test`, role `amsdp_test_runner`, identity and
  least-privilege verified by `_tools/amsdp_test_db_env.ps1 -Verify`; test-database Alembic revision
  `a7c4f1e93b58`): `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` → **6 passed in 21.01 s**,
  including the retained pin (foreign branch id → `200 []`; unknown branch id → `200 []`).
- **`amsdp` was not touched**; nothing was deployed.

### 13.4 Open-item state after `D-6`

The open question recorded in §12.2 ("whether the Product Owner wants this read changed to the 404 convention")
is **answered and closed by `D-6` — retain**. `VS-15-OPEN-01`, `VS-15-OPEN-02`, `VS-15-OPEN-03` (remaining) and
`VS-15-OPEN-04` are unchanged: **`VS-15` = `IMPLEMENTED · TESTED — PARTIAL`, not `VERIFIED`, not `ACCEPTED`**.

---

## §14 — Addendum, 2026-12-17 (later): the behavioural sweep widened 36 → 61 attempts, plus the role-boundary parity probe

**Authority:** Product Owner instruction *"AMSDP — Continue VS-15 Closure and VS-16 Release Readiness"*
(2026-12-17), items 2–3: keep widening behavioural authorisation coverage, prioritising high-risk writes,
tenant boundaries, role boundaries and sensitive reads; preserve the approved `D-6` exception. **No production
code, schema, migration or existing test was weakened or changed**; the only code change is the test module
`backend/tests/test_vs15_behavioural_isolation_sweep.py`, run on `amsdp_test` only (`amsdp_test_runner`).

### 14.1 What was added — the write families and the remaining sensitive reads (25 attempts)

Every caller is still the **foreign** `org_admin` (`for_adm`), which holds every capability these routes gate on
(`appointment.*`, `schedule.*`, `queue.*`, `org.manage`, `staff.manage`, `facility.manage`, `doctor.*`), so a 403
would be a finding, not an answer. Every attempt names the **own** tenant's record, so the expected answer is the
non-disclosing **404** and nothing is written.

| Service | New foreign attempts | Methods |
|---|---|---|
| `organization` | organisation write; reception-config read + write; doctor-directory-config read + write; appointment-config read; notification-config read; notification-status read; walk-in-config read; queue-calling-config write; support-grants read | `PATCH`, `GET`, `PUT` |
| `identity` | staff-user write; capability grant; capability revoke; role-assignment create | `PATCH`, `POST`, `DELETE` |
| `patient` | patient-accounts-config write | `PUT` |
| `doctor` | registration-policy write | `PATCH` |
| `scheduling` | schedule write; session write; session retire | `PATCH`, `DELETE` |
| `appointment` | check-in; no-show; reschedule; transfer; tracking-token issuance | `POST` |

**Own-tenant controls 26 → 33** (+7: `reception-config`, `doctor-directory-config`, `appointment-config`,
`notification-config`, `notification-status`, `walk-in-config`, `support-grants` — each answered 200 for the
owning tenant with no denial row).

**Bodies.** Each write carries a schema-valid body (a probe string, no real state change): the tenant gate is
reached inside the handler and refuses before any write. The known edge — a handler that answers 422 on the
body before it reaches the tenant gate — was excluded by reading each handler first; no attempt in this batch
produced anything but 404.

### 14.2 Role-boundary parity probe (new test)

`test_a_foreign_caller_without_the_capability_cannot_tell_a_foreign_id_from_an_unknown_one`. A new seeded
caller, the foreign tenant's `assistant` (`vs15b_for_ast`), holds none of `staff.read`, `appointment.modify`,
`patient.update`, `branch.manage` or `org.manage`. Six routes are probed twice each — once with the **own**
tenant's real id, once with an id that does not exist:

| Service | Method | Route |
|---|---|---|
| `identity` | `GET` | `/api/v1/staff/users/{user}` |
| `identity` | `GET` | `/api/v1/staff/users/{user}/role-assignments` |
| `appointment` | `PATCH` | `/api/v1/appointments/{appointment}/status` |
| `patient` | `PATCH` | `/api/v1/patients/{patient}` |
| `organization` | `PATCH` | `/api/v1/branches/{branch}` |
| `organization` | `GET` | `/api/v1/orgs/{org}/support-grants` |

**Asserted:** every one of the twelve requests answers **403** (the capability gate precedes any tenant
decision), the foreign id and the unknown id give **byte-identical** bodies, **12** denial rows
(`denied status=403`) are recorded in the caller's own tenant, and **0** in the probed tenant.

### 14.3 Real results (2026-12-17, `amsdp_test`, `amsdp_test_runner`)

`_tools/amsdp_test_db_env.ps1 -Verify`: connected database = `amsdp_test`; role = `amsdp_test_runner`; Alembic
revision = `a7c4f1e93b58`; the role holds no superuser/createdb/createrole.

| Run | Result |
|---|---|
| `pytest -q tests\test_vs15_behavioural_isolation_sweep.py` | **7 passed** (41.55 s) — 61 / 61 attempts answered 404, 61 denial rows in the caller's tenant, 0 in the probed tenant, 33 / 33 own-tenant controls 200, 12 / 12 role-boundary refusals identical and recorded |
| sweep + reconciliation + denial audit | **20 passed** (30.31 s) |
| no-database VS-15 selection (`authorisation_matrix_coverage`, `health_and_secrets`, `collection_purity`) | **18 passed** (11.67 s) |

**`VS-15-OPEN-02` remains OPEN — narrower.** Behavioural attempts are now **65 in total** across the two
database-backed modules (61 here + the 4 of `test_vs15_cross_tenant_reconciliation.py`) over all eight services
and every tenant-scoped resource family — still **not** one attempt per route over the 215-route inventory; the
static inventory stays the complete-coverage proof. The `D-6` exception is preserved unchanged: the branch
session read is pinned by its retained test and is not counted among the 61 attempts.

### 14.4 Second-operator walkthrough (`VS-15-OPEN-01`) — still arranged, still unsigned

`docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` **§8** now records the arrangement: the
read-only environment read (host HEAD `90a081fb…`, ten services healthy, `_tools/amsdp_rebuild.sh` and
`_tools/pg_backup.sh` present, `amsdp` revision `d1a4c7e92b38`), the walker brief to hand over, what the author
does when the signed sheet returns, and what cannot be arranged from here. **No walk was performed and §6 is
unsigned; `VS-15-OPEN-01` stays OPEN.** An agent cannot supply the second person or sign for them.

### 14.5 Live readiness (`VS-15-OPEN-04`) — unchanged

`D-2` remains **NOT SCHEDULED**; the §4 dependency-down drill was not performed and no `D-1.f` decision was
taken. Nothing was fetched, rebuilt, restarted, migrated or seeded on the host.

### 14.6 Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §3 (fail-closed access; denials audited — the 403 refusals are recorded too),
  §7 (evidence standard), §11/§12 (placement and registration), §13.5 (the sweep ran on the dedicated test
  database only; `amsdp` untouched), §15.3 (nothing deployed); `backend/common/denial_audit.py`
  (`DENIAL_STATUSES = {403, 404, 422}`); `common/permissions.py` (the `org_admin` / `assistant` matrices the
  attempts rely on).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Written to:** `docs/testing/` (this record); registered in `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (Revision 210) and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§169).
- **Status preserved: `VS-15` = `IMPLEMENTED · TESTED — PARTIAL`, not `VERIFIED`, not `ACCEPTED`.** This section
  supersedes the counts in §12: attempts **36 → 61**, controls **26 → 33**, combined total **40 → 65**.

