# AMSDP — W1.1 Close-out and W1.3 Role Coverage: Implementation Report V1.0

> **Task ID:** `AMSDP-W1.1-CLOSEOUT-W1.3-2026-11-28`
> **Date:** 28 November 2026 · **Branch:** `hackathon-mvp` · **Baseline HEAD:** `32ae59a`
> **Programme:** `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` — **W1.1** (close-out) and
> **W1.3** (demo accounts and role coverage).
> **Report location:** `docs/implementation/` (`.clinerules` §11). **No existing document was moved, renamed or
> rewritten**, and the Wave 1 report
> (`AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`) is preserved byte-for-byte — every
> number in it was correct for the window it recorded.
> **Status:** **IMPLEMENTED + TESTED** (database-free and SQLite-scratch). **PostgreSQL: BLOCKED** (see §7).
> Nothing in this report is VERIFIED or ACCEPTED, and the difference is stated wherever it matters.

---

## 1. Scope delivered

W1.1 left two checklist items open — *"each organisation has isolated users"* and *"data for more than one
display scope/language"*. W1.3 was untouched. This window closes both and delivers W1.3 in full:

| Item | Deliverable | State |
|---|---|---|
| W1.1 — isolated users per organisation | 35 synthetic staff accounts, tenant- and branch-scoped, derived from the spec | IMPLEMENTED + TESTED |
| W1.1 — more than one display scope/language | 12 `QueueDisplay` rows: **all four scopes** × **both languages**, per organisation | IMPLEMENTED + TESTED |
| W1.3 — role-based journeys | `org_admin`, `branch_admin`, `receptionist`, `assistant`, `doctor` accounts; patient access via the tracking-token flow only | IMPLEMENTED + TESTED |
| W1.3 — allowed **and** denied role actions | `backend/tests/test_role_coverage.py` — 45 tests | TESTED |
| W1.3 — credential-safe operator guide | `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md` | WRITTEN |
| W1.3 — existing demo credentials preserved | `seed_demo.py` untouched; `DEMO_STAFF` unchanged; a test asserts no username collision | TESTED |

The **deployed demo** is untouched: no file under `backend/seed/seed_demo.py`, `_tools/` or `docker-compose.yml`
was edited, no service was restarted, nothing was deployed, committed or pushed.

---

## 2. What changed — file by file

| File | Lines | Bytes | Change |
|---|---:|---:|---|
| `backend/seed/scenario_spec.py` | 788 | 40 422 | **+57 lines.** `STAFF_ROLES`, `SYNTHETIC_EMAIL_DOMAIN`, `STAFF_ROLE_LOCALE`, `DISPLAY_SCOPES`, `DISPLAY_LANGUAGES`, `DISPLAY_FOOTERS`. Declarative only — no credential, no logic. |
| `backend/seed/scenario_plan.py` | 1 845 | 88 956 | **+425 lines.** `_staff_accounts()`, `_queue_displays()`, the four new plan collections, `_validate_staff_and_displays()`, `_scan_for_credentials()`, `FORBIDDEN_PLAN_KEYS`, summary figures. Still pure: no database, no clock, no network, no randomness beyond the fixed seed. |
| `backend/seed/synthetic_scenario.py` | 713 | 34 391 | **+193 lines.** `INSERT_ORDER` extended, `_ensure_staff()`, `_hash_password()`, `password_resolver_from_env()`, `_write_display_memberships()`, `write_plan(..., password_resolver=, skip_staff=)`, bcrypt-prefix and membership checks in `validate_dataset`, staff/display figures in `dataset_report`, `--skip-staff`, and a passphrase pre-check that refuses **before** the first row. |
| `backend/tests/test_synthetic_scenario_plan.py` | 536 | 24 795 | **+203 lines.** 16 new database-free tests (role coverage, tenant scoping of accounts, no-credential guarantee, board scopes/languages/membership, summary figures, 5 negative validator cases). **33 → 49**. |
| `backend/tests/test_synthetic_scenario_writer.py` | 383 | 16 478 | **+90 lines.** 8 new SQLite-scratch tests. **15 → 23**. |
| `backend/tests/test_role_coverage.py` | 325 | 14 904 | **New.** 45 tests: the permission matrix per seeded role, tenant isolation for every seeded account, branch scope, doctor scope, capability grants, role hierarchy, patient-access model. |
| `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md` | 160 | 9 268 | **New.** Credential-safe operator guide (no secret in it, by design). |

No migration was added: this window changes **no schema**. `staff_users`, `staff_doctor_assignments`,
`queue_displays` and `queue_display_doctors` already exist (alembic head `b2e5c7d91a04`), and the generator writes
them through the product's own models.

---

## 3. Design decisions, and the reason for each

### 3.1 The accounts are part of the plan, not a second script

The dataset is one deterministic object. If the accounts were created by a separate script, `--plan` would report
a dataset that does not match what `--apply` writes, and `--validate` could not tell whether the accounts exist.
They are therefore derived in `scenario_plan._staff_accounts()` from the same reference tree that produces
branches and doctors: one `org_admin` per organisation, one `branch_admin` / `receptionist` / `assistant` per
branch, one account per doctor. Nothing is hand-listed, so adding a branch to the spec adds its accounts.

### 3.2 No credential is ever in the plan — it is a checked property

A plan is printed by `--plan`, dumped by `--json` and inspected in review. If it carried a passphrase, the tool
would be a credential leak with a report attached. So:

* plan rows carry **no** `password`/`password_hash` field at all;
* `_scan_for_credentials()` walks the entire plan on every build and reports any credential-shaped key;
* `test_the_plan_carries_no_credential_at_all` asserts the exact key set of a staff row;
* the writer resolves the passphrase at write time from `AMSDP_SCENARIO_PASSWORD_<ROLE>` (falling back to
  `AMSDP_SCENARIO_PASSWORD`), hashes it with bcrypt and stores only the hash;
* `validate_dataset` reports any stored hash that is not a bcrypt hash (`unsafe_password_hashes`), so a plaintext
  row cannot pass unnoticed.

The CLI resolves **every** role's passphrase *before* writing the first row, so a missing variable refuses the run
instead of half-seeding it. `--skip-staff` exists for the operator who has no passphrase configured and wants the
appointments and queue only.

### 3.3 Every doctor account also gets an assignment row

`common.auth._load_assigned_doctor_ids` refuses the legacy `staff_users.doctor_id` fallback once
`staff_doctor_assignments` exists, so a doctor account without an assignment "sees no queue at all" — it fails
closed. An account that cannot demonstrate its own journey is worse than no account, so the plan creates the
assignment and the validator refuses a doctor account without one.

### 3.4 Four boards per organisation, because that is what "more than one scope" means

`QueueDisplay.scope_type` has four supported values, and MD-12/MD-17 make scope, language and published fields
per-display settings. A dataset with a single board cannot show any of that. Each organisation therefore publishes
`branch` (bn), `department` (en), `doctors` (bn, with real membership) and `room` (en). The `department` and
`room` boards take their target from the facility tree and are validated to sit **in their own branch** — the
constraint the product's `CHECK`s enforce, checked here first so a failure is a named error instead of a
foreign-key surprise at row 4 000.

### 3.5 Authorization is tested where it lives, not through a database it does not need

`common.permissions` (the matrix), `common.auth.AuthContext` (doctor/branch scope) and the `require_*_access`
dependency factories are pure Python: they take a principal and answer a question. That means W1.3's
allowed/denied matrix can be asserted **exactly**, in-process, with no PostgreSQL — and the principals are built
from the seeded plan rows, so the scope under test is the scope the dataset actually creates. What this does
**not** prove is that every route calls these helpers; that remains the job of the service tests that need a
database (§7).

---

## 4. Test evidence (exact)

Command (backend root, from the repository's own virtual environment):

```
..\.venv\Scripts\python.exe -m pytest tests/test_synthetic_scenario_plan.py \
    tests/test_synthetic_scenario_writer.py tests/test_role_coverage.py \
    tests/test_collection_purity.py -q -p no:cacheprovider -W ignore::DeprecationWarning
```

Result:

```
119 passed in 35.01s
```

| Module | Tests | What it proves | Needs a database? |
|---|---:|---|---|
| `test_synthetic_scenario_plan.py` | **49** | 90-day shape, three tenants, 25 % cancellation quota, canonical tokens, **role coverage, tenant-scoped accounts, no credential in the plan, four display scopes × two languages, membership within the branch**, and 10 negative validator cases | no |
| `test_synthetic_scenario_writer.py` | **23** | the write, idempotency, canonical serials, **bcrypt-only hashes, per-organisation role coverage in the database, doctor assignments, board scope/language coverage, `--skip-staff`, refusal without a passphrase, plaintext detection**, preflight refusals, no destructive SQL | SQLite scratch |
| `test_role_coverage.py` | **45** | the permission matrix per seeded role (allowed **and** denied), org isolation for all 35 accounts, branch scope, doctor scope, capability grants, role hierarchy, no patient login | no |
| `test_collection_purity.py` | **2** | importing the suite touches no database (T-10 guard) — the new module imports cleanly against an unreachable DSN | no |

`--plan --anchor 2026-11-28` (no database, no credential needed): 90 days (2026-10-14 → 2027-01-11), 5 800
appointments, 1 450 cancelled = **25.00 %**, 306 queue entries, and now also **staff users 35** (org_admin 3,
branch_admin 6, receptionist 6, assistant 6, doctor 14), **20** doctor assignments, **12** boards (branch 3,
department 3, doctors 3, room 3; bn 6, en 6) and **6** doctors-scope memberships. Plan violations: **0**.

### 4.1 Two defects found by the new tests, and fixed

1. **`_validate_staff_and_displays` used `_add_once` on a `set`.** `_add_once` records into a mapping; a `set`
   raised `TypeError: 'set' object does not support item assignment` the first time the validator ran. Caught by
   running `--plan`, fixed to `{}`, re-verified.
2. **A role-coverage negative test was too weak.** Removing *one* receptionist still left the organisation covered
   (each branch has one), so the test would have passed for the wrong reason. The test now removes *every*
   receptionist of an organisation, which is the case that actually breaks coverage.

### 4.2 A performance decision, recorded

Hashing 35 accounts at bcrypt cost 12 costs ≈ 9 s per write, which made the writer module take 128 s. The cost
factor is a deployment property, not a correctness property: `BCRYPT_ROUNDS` is now a module constant, the writer
tests lower it to 4 for their own module and restore it in a fixture, and the *format* assertion (a bcrypt prefix,
never plaintext) is unchanged. Writer module: **128.36 s → 15.11 s** for the same 15 original tests.

---

## 5. Coverage against the programme's checklist

### W1.1 — the two items that were open

- [x] *"Ensure each organisation has isolated users, patients, appointments and queue data."* — **35 accounts,
      every one scoped to its own organisation**; a branch-scoped account carries a branch of that organisation, a
      doctor account carries a doctor of that organisation. Asserted at plan level
      (`test_no_account_crosses_a_tenant_boundary`) and at database level
      (`test_every_role_exists_in_every_organisation_in_the_database`).
- [x] *"Include data for more than one display scope/language where supported."* — **12 boards, all four scopes,
      both languages, per organisation**, with real `queue_display_doctors` membership; asserted at plan level and
      read back from the scratch database.

### W1.3

- [x] *Inspect existing demo account documentation and authentication/role implementation* — `seed_demo.py`
      (`DEMO_STAFF`, `DEMO_STAFF_DOCTOR_ASSIGNMENTS`, `_demo_password`), `common/permissions.py` (the matrix,
      `DELEGABLE_CAPABILITIES`, `ROLE_HIERARCHY`), `common/auth.py` (`AuthContext`, `require_org_access`,
      `require_branch_access`, `branch_accessible`, `can_access_doctor`), `identity/routes.py` (the staff admin
      surface). Read; **not modified**.
- [x] *Preserve existing documented demo accounts where still valid; never print passwords or tokens* — the
      deployed demo seed and its six accounts are untouched; no report, test, log or code change here contains a
      password or a token.
- [x] *Role-based journeys for organisation admin, branch admin, receptionist/assistant, doctor and patient* —
      35 accounts across five staff roles; **patient** access is the tracking-token flow only, with no account at
      all (asserted by `test_the_dataset_creates_no_patient_login`).
- [x] *Synthetic patient login/access only through the approved flow; no shared patient credentials* — no patient
      row exists in `staff_users`; the patient path is `/track/<token>` backed by `TrackingToken`.
- [x] *Each role sees only permitted organisation/branch/patient/appointment information* — 45 tests, including
      one that loops over **all 35 accounts** asserting own-org access and a non-disclosing `404` for a foreign
      organisation.
- [x] *Tests for both allowed and denied role actions* — `ROLE_EXPECTATIONS` gives each role an explicit allowed
      list and an explicit denied list; both are asserted, and the denied lists name capabilities the product
      *does* grant to somebody else, so a denial is a boundary rather than a typo.
- [x] *Credential-safe demo operator guide* — `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md`.

---

## 6. Governance and skill compliance (`.clinerules` §6)

**Applicable governance documents** (per §4 routing — this task spans *database seeding*, *multi-tenant data*,
*authentication/RBAC* and *documentation*):

| Document | How it was applied |
|---|---|
| `.clinerules` §3 non-negotiables | No secret in the plan, the code, the tests or this report. Access decisions fail closed. Cross-tenant access is a **404**, asserted for all 35 accounts. The tenant key stays `organization_id`. The audit trail is untouched (no row rewritten or deleted). No schema change, therefore no migration. |
| `.clinerules` §7 evidence standard | IMPLEMENTED / TESTED / VERIFIED / ACCEPTED are used exactly; SQLite-scratch and database-free results are labelled as such and nothing is upgraded. |
| `.clinerules` §11 (writing) / §12 (reading) | Read `docs/governance/AMSDP_Docs_Index_V1.0.md` first, then the programme task list, the register and the Wave 1 report. Both new documents were written into existing sanctioned subfolders (`docs/implementation/`, `docs/operations/`); no folder was invented, no document moved or renamed, and the index was updated in the same task. |
| Business Rules (§7–§9, §54, PO-RBAC-01/02/03, Q1/Q3/Q4/Q-1) | The role matrix is used as-is: no capability added, removed or widened. `patient.update` stays admin-only, `appointment.modify` stays off the doctor role, `DELEGABLE_CAPABILITIES` stays the closed three-item list, and `super_admin` is not seeded at all. |
| `saas-multitenant-data.md` (adapted) | Every seeded row carries `organization_id` derived from its branch/doctor; the validator refuses a cross-tenant row before it is written. |
| `saas-auth-and-authorisation.md` (adapted) | Authorization is asserted through the product's own `AuthContext` / `require_*_access`, never re-implemented in the test. |

**Skills:** none installed in this workspace (`.clinerules` §5 — re-verified: no `.clinerules/skills/`, no
`.claude/skills/`, no repo `skills/`). Governance documents were used instead, as §4 requires when the skill slot
is empty. **No skill was claimed or simulated.**

**Deviations:** none from the approved business rules. One *recording* deviation: the operator guide was placed in
`docs/operations/` rather than `docs/demo/`, because `docs/demo/` holds the owner-controlled deployed-demo
credentials while this guide is an operating procedure; the choice follows §11's "reuse an existing sanctioned
subfolder, prefer the closest subject" and is stated here for review.

---

## 7. PostgreSQL scratch execution — **BLOCKED** (recorded, not worked around)

The programme's W1.2 write path, and everything this window adds to it, would be **VERIFIED** by one safe
operation: `--apply --confirm-write` against a disposable scratch database. **That could not be done in this
window, and it was not faked.**

| Probe (28 Nov 2026, this host) | Result |
|---|---|
| `127.0.0.1:5432` | closed |
| `127.0.0.1:5433` | closed |
| `127.0.0.1:5434` | closed |
| `127.0.0.1:55432` | TCP **accepts**, PostgreSQL handshake **never completes** — `psycopg2` raises `connection to server at "127.0.0.1", port 55432 failed: timeout expired` (with `connect_timeout=4`) |
| Docker CLI | not installed on this host |

**BLOCKED (B-5).** The endpoint is unavailable, so:

* the write path is **TESTED against an in-memory SQLite scratch database only**;
* **PostgreSQL-specific enforcement is UNVERIFIED** — the partial unique indexes (`uq_doctor_one_primary`,
  `uq_staff_capability_grant_orgwide`, `uq_session_*`) and the `CHECK` constraints (`ck_display_*`,
  `ck_block_dates_ordered`) are emitted as plain indexes, or not enforced at all, by SQLite, so a
  PostgreSQL-only violation cannot fail here and must not be reported as passing;
* **the Ubuntu demo database was not used as a substitute** and was not contacted, read or written. Using it would
  have mutated a deployed demo to obtain a green tick, which is exactly what the owner instruction forbids.

Unblocking requires a reachable PostgreSQL instance on this host, or an authorised scratch-database window on a
host that has one. The command is ready and documented in the runbook; nothing about it needs to change.

---

## 8. Findings and limitations carried forward

| ID | Finding | State |
|---|---|---|
| **L-1** | No PostgreSQL apply — see §7. | **open, blocked** |
| **L-2** | No `slot_allocations` rows are generated (unchanged from the Wave 1 window). | open |
| **L-3** | Anchor-day appointment statuses are deliberately not clock-consistent with the anchor day's real time (unchanged). | recorded |
| **L-4** | **F-W1-01** (`token_for()` derives its prefix from `doctor_id[:6]`, so doctors sharing a six-character prefix emit identical tokens on the same day) and **F-W1-03** (`queue_entries.token` has no UNIQUE constraint) are **not** addressed here. They belong to **W3.4 / MP-11**, which is the next package; the canonical atomic allocator is preserved untouched, as instructed. | deferred by design |
| **L-5** | The deployed demo seed's token format (F-W1-02) is untouched, as instructed. | unchanged |
| **L-6** | The synthetic accounts have **not** been exercised through the HTTP API on this host (no database). The authorization *decisions* are tested; the routes' use of them is covered by the database-backed service tests, which cannot run here. | open, blocked by §7 |

---

## 9. What this window did not do

- Did not touch the deployed demo seed, `_tools/`, `docker-compose.yml`, any migration, or any frontend file.
- Did not restart a service, deploy, commit or push.
- Did not contact the Ubuntu demo database.
- Did not modify `.clinerules`, any owner-controlled document, or any historical report.
- Did not begin W3.4/MP-11 (token-numbering configuration, F-W1-01/F-W1-03). That is the next package, and keeping
  the canonical allocator is what makes it a design change rather than a patch.

---

## 10. Where the evidence lives

| Artefact | Path |
|---|---|
| This report | `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md` |
| Operator guide (credential-safe) | `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md` |
| Scenario runbook (W1.2, unchanged) | `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` |
| Wave 1 report (preserved, unedited) | `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md` |
| Programme task list (updated) | `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` |
| Work-package register (updated) | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` |
| Documentation index (updated) | `docs/governance/AMSDP_Docs_Index_V1.0.md` |




