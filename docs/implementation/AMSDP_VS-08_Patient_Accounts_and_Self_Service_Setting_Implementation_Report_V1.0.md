# AMSDP — `VS-08` Patient Registration, Patient Accounts and the Configurable Patient-Account Setting — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-08** — patient registration, patient accounts and the configurable patient-account setting |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-08 (P1–P13) |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |

---

## 1. What was delivered

VS-08 adds the patient principal and the organisation-level patient-account switch on top of the existing staff patient-registration foundation:

1. **Organisation setting `patient_self_service_enabled`** (default **off**) and its API:
   * `GET /api/v1/orgs/{org_id}/patient-accounts-config` (`facility.read`) and
     `PUT /api/v1/orgs/{org_id}/patient-accounts-config` (`org.manage`).
   * A foreign-tenant path is a non-disclosing **404**.
   * Enabling requires at least one branch and a configured SMS channel. Today the SMS provider
     module is absent (`common/sms.py::sms_channel_configured()` returns `False`), so the enable
     request is refused **409** and the refusal reason is audited. Disabling rewrites no
     `patient_accounts` row.
2. **Staff confirmation of a patient link**:
   * `POST /api/v1/patient-accounts/{account_id}/link` (`patient.update`) links a verified
     pending account to one patient in the caller's organisation, writes
     `patient_account.link_confirmed`, masks the identifier in the response, and refuses replay,
     unverified contact, a missing patient and a patient that already has an account.
3. **Separate patient principal** (`common/patient_auth.py`): signed JWT with
   `principal='patient'`, its own `self.*` route namespace, and an activation predicate checked on
   **every** request — status `active`, verified contact, linked patient and confirmed link, plus
   the organisation flag re-read from the database. A staff token is refused on the patient plane
   and switching the flag off refuses an existing patient token on the next request without
   rewriting any account row.
4. **Patient-plane routes** (`patient/self_service.py`):
   * `POST /api/v1/self/login` — fail-closed. With the setting off an otherwise valid account is
     refused `403 SELF_SERVICE_DISABLED` with an audited denial; unknown number and wrong password
     share the generic `401 invalid credentials`; with the setting on the credential step passes
     and the request stops at `503 CHANNEL_NOT_CONFIGURED` because POB-27 requires an SMS OTP and
     no SMS provider exists. **No token is minted by login.**
   * `GET /api/v1/self/me`, `GET /api/v1/self/patients/{patient_id}` and
     `GET /api/v1/self/appointments/{appointment_id}` — the caller's own records only; another
     patient's id or a cross-tenant id is a non-disclosing **404** and is recorded by the
     service-wide denial-audit middleware.
5. **Truthfulness about SMS.** No email, password-only fallback, console or other substitute OTP
   channel was added. `mint_patient_token` exists for the activation/login completion path, but no
   production route mints a token today because the OTP step cannot complete; tests use it only to
   exercise already-active accounts' own-record routes.
6. **Forward-only, idempotent migration `c6f2a9d4e7b1`** — see §3.

No patient-facing screen was added: the patient self-service screens are VS-09. No frontend file
changed in this work package.

## 2. Pre-existing foundation relied on (read, not rebuilt)

| Capability | Where it lives |
|---|---|
| Staff patient registration and directory (`POST/GET /api/v1/patients`) used for the on/off parity check | `patient/main.py` (pre-existing routes) |
| Tenant-scoped JWT authentication and permission dependencies | `common/auth.py`, `require_permission` |
| Service-wide denial audit for 403/404/422 answers | `common/denial_audit.py`, installed in `patient/main.py` |
| Append-only audit writer | `common/audit.py::record_audit` |
| Bangladeshi mobile normalisation | `common/phone.py::normalize_bd_mobile` |
| Organisation-scoped patient records shared across branches | `common/models.py::Patient` |
| PostgreSQL test safety, least-privilege runner and run lock | `_tools/amsdp_test_db_env.ps1`, `backend/conftest.py`, `tests/amsdp_test_support.py` |

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`backend/alembic/versions/c6f2a9d4e7b1_add_patient_accounts.py` is forward-only and idempotent:

* `organizations.patient_self_service_enabled` — boolean `NOT NULL DEFAULT false`;
* unique index `patients (organization_id, id)` for the composite reference;
* table `patient_accounts` (16 columns) with the composite FK to `patients`, organisation FK,
  unique identifier constraint, partial unique index on `(organization_id, patient_id)` where
  `patient_id IS NOT NULL`, and four CHECK constraints covering identifier kind, link-fact
  togetherness, active-account predicate and status vocabulary;
* an optional FK for `account_verification_challenges` is added only if that future table exists.

Applied to **`amsdp_test` only** (revision `c6f2a9d4e7b1`, `down_revision a3f7c1d9e5b2`), using
the documented migration role. This session verified from the server:

* `alembic_version` = `c6f2a9d4e7b1`;
* `organizations.patient_self_service_enabled` = `boolean`, default `false`, `NOT NULL`;
* `patient_accounts` has 16 columns, 8 constraints and 4 indexes, and `0` rows after the tests;
* `amsdp` remains at `d1a4c7e92b38`, has no `patient_accounts` relation, and its counts are
  unchanged (`organizations 422`, `patients 2,994`, `appointments 2,403`, `audit_events 21,310`).

**`amsdp` and `amsdp_demo` were not migrated or touched.**

## 4. Acceptance criteria — evidence

All named tests are in `backend/tests/test_vs08_patient_accounts.py` and ran against PostgreSQL
`amsdp_test` with real apps, real JWTs and real database sessions.

| # | Criterion | Test and evidence | Result |
|---|---|---|---|
| 1 | With the setting off, a patient login fails closed and does not reveal whether an account exists; the denial is audited | `test_setting_off_login_fails_closed_and_is_audited` — valid active account with flag off gets `403 SELF_SERVICE_DISABLED` and a `patient.login.denied` row with reason `self_service_disabled`; unknown mobile and wrong password both get the same `401 invalid credentials`; flag on stops at `503 CHANNEL_NOT_CONFIGURED` with `patient.login.channel_unavailable`. `test_setting_defaults_off_and_enabling_requires_branch_and_sms` proves default off, foreign-tenant 404 and enable refusals (branch required / SMS not configured) with audited reasons | **passed** |
| 2 | Activation requires verified contact — an unverified contact cannot activate an account | `test_activation_requires_verified_mobile_and_link_predicate` — unverified pending account link is `409 LINK_NOT_PENDING`; direct DB insert of an `active` row without `contact_verified_at` is rejected by `ck_patient_active_requires_link`; verified pending account links to its patient (masked identifier, audit has no raw mobile); replay is `409 LINK_NOT_PENDING`; second account for the same patient is `409 PATIENT_ALREADY_HAS_ACCOUNT` | **passed** |
| 3 | Disable then re-enable resolves to the **same** patient record: identifier and record counts unchanged | `test_disable_then_reenable_reuses_same_account_and_patient_records` — with SMS configured **only in the test via monkeypatch**, enable → disable → enable leaves the sorted `(account id, patient id, status, token_version)` and patient-id snapshot identical (1 account, 2 patients); enabled/disabled audit rows written. **Actual enable without the monkeypatch is refused 409 today because the SMS channel is absent** | **passed** |
| 4 | Patient A cannot read patient B's appointments or profile: `404`, audited | `test_patient_a_cannot_read_patient_b_profile_or_appointment` — own `/self/me` and own appointment return 200; B's profile and B's appointment return 404; cross-tenant appointment returns 404; `request.denied` row has `actor_role='patient'` and the account id; staff token on `/self/me` returns 403; flag off refuses the existing token with `SELF_SERVICE_DISABLED` and leaves the account row active; bumped `token_version` returns 401 | **passed** |
| 5 | Staff registration and booking counts are identical with the setting on and off | `test_staff_registration_counts_identical_with_setting_off_and_on` — off: registration succeeds (3 patients, 1 appointment); on: one more registration succeeds (patient count `+1`) while appointment count is unchanged; list returns `total == 3` | **passed** |
| 6 | Duplicate registration produces the approved deterministic outcome (link or conflict), never two silent identities | `test_duplicate_registration_is_deterministic_not_a_second_identity` — same canonical mobile in local and `+880` form returns the identical account id with `created=False`; a second row for the same tenant + mobile is rejected by `uq_patient_accounts_identifier` | **passed** |

Extra coverage in the same module: `test_setting_defaults_off_and_enabling_requires_branch_and_sms`
covers the setting contract, tenant isolation and refusal audit. No existing assertion was weakened.

## 5. Files changed

**Backend**

* `backend/alembic/versions/c6f2a9d4e7b1_add_patient_accounts.py` — **new** migration.
* `backend/common/models.py` — `PatientAccount` model, organisation flag, composite FK,
  constraints and indexes; `patient` relationship marked `overlaps="organization"` to remove a
  SQLAlchemy overlap warning (the composite FK shares `organization_id`).
* `backend/common/sms.py` — **new**: `sms_channel_configured()` returns `False` (no provider).
* `backend/common/patient_auth.py` — **new**: patient principal context, token minting helper and
  `require_patient` activation/flag/staff-token guards.
* `backend/patient/accounts.py` — **new**: setting endpoints, staff link confirmation, deterministic
  duplicate account lookup and identifier masking.
* `backend/patient/self_service.py` — **new**: fail-closed login and own-record routes.
* `backend/patient/main.py` — include the two new routers.
* `backend/tests/amsdp_test_support.py` — purge `PatientAccount` before `Patient` (composite FK is
  `ON DELETE RESTRICT`).

**Tests**

* `backend/tests/test_vs08_patient_accounts.py` — **new**, 7 tests covering the six criteria and the
  setting contract.
* `backend/tests/test_schedule_request_contract.py` and
  `backend/tests/test_announcement_delivery_reference_contract.py` — Alembic head pins updated from
  `a3f7c1d9e5b2` to the new single head `c6f2a9d4e7b1` (test-only; no migration chain change).

**Docs**

* this report; register §142; Docs Index Revision 197.

## 6. Tests and results (this session, 15 December 2026, `amsdp_test`)

| Run | Result |
|---|---|
| `pytest -q tests/test_vs08_patient_accounts.py --tb=short` (first run) | **7 passed**, 2 warnings in 20.95s |
| Same module re-run after fixture cleanup and relationship-overlap fix | **7 passed**, 1 warning in 20.33s (only the pre-existing Starlette/httpx deprecation warning) |
| `pytest -q scheduling/tests appointment/tests tests/test_schedule_read_authorization.py tests/test_schedule_request_contract.py tests/test_doctor_directory_scope.py tests/test_doctor_read_authorization.py tests/test_announcement_delivery_reference_contract.py --tb=short` | **451 passed**, 8 warnings in 746.94s (0:12:26), exit 0 — includes both contract modules with the updated head pin |
| Database verification before/after | `amsdp_test`: revision `c6f2a9d4e7b1`, 16 columns / 8 constraints / 4 indexes, `patient_accounts` rows `0`; `amsdp`: revision `d1a4c7e92b38`, no `patient_accounts`, counts `422 / 2,994 / 2,403 / 21,310` unchanged; `amsdp_test_runner` probe confirmed least privilege |
| Not run | the rest of `backend/tests`, browser/e2e, mutation checks; no frontend test because no frontend file changed |

The migration was applied to `amsdp_test` only and none of the test runs migrated or wrote to
`amsdp` (verified by the revision and count comparison above).

## 7. Frontend, localisation, mobile

No frontend file was added or edited in this work package. The existing staff registration surface
is the pre-existing implementation from earlier slices and was not re-verified here; the
organisation setting is exposed through the API only. Patient-facing screens, bilingual labels and
mobile-first self-service UX belong to VS-09. No dark pattern or implied mandatory account is
introduced by this slice.

## 8. Governance and Skill Compliance (`.clinerules` §6)

* **Routing (§4).** Domains: authentication/patient principal, multi-tenant data, database
  migration, audit/denials, documentation. Read and applied: `.clinerules` (including §3, §4, §11,
  §12, §13, §14); `docs/governance/AMSDP_Docs_Index_V1.0.md`; Task List §6 VS-08;
  `backend/patient/{main,accounts,self_service}.py`, `backend/common/{models,patient_auth,sms}.py`,
  `backend/alembic/versions/c6f2a9d4e7b1_add_patient_accounts.py`,
  `backend/tests/amsdp_test_support.py`, `backend/tests/test_vs08_patient_accounts.py`,
  `_tools/amsdp_test_db_env.ps1`, `backend/conftest.py`, and the VS-07 report as the report
  template.
* **Skills (§5).** No installed skill packages; none claimed. Applicable governance documents were
  used directly.
* **Non-negotiables (§3).** Organisation and branch scope derive from the authenticated principal
  (never from a request body); foreign-tenant and other-patient reads fail closed with non-disclosing
  `404`; denials are audited (domain rows and the service-wide `request.denied` middleware);
  audit rows are append-only; no secret, token or credential is logged or printed; the migration is
  forward-only and idempotent; no capability is claimed beyond the executed tests.
* **Precedence (§1) and POB-27.** Patient login requires an SMS OTP. With no SMS provider module
  (`WPA-13`, deferred to VS-12), the enable request is refused `409` and login stops at
  `503 CHANNEL_NOT_CONFIGURED`; no email, password-only, console or other substitute channel was
  silently introduced. The disable/re-enable test monkeypatches the channel flag **in the test
  process only**, and the report states that plainly.
* **Evidence level (§7).** `IMPLEMENTED`, `TESTED` for the runs in §6. **Not `VERIFIED`** — no
  deployment or browser run in this work package. **Not `ACCEPTED`**.

## 9. Gates, limits and open items

* **`GATE-MIG`** exercised on **`amsdp_test` only** (`c6f2a9d4e7b1`); `amsdp` untouched at
  `d1a4c7e92b38` (`VS-04-FU-02` carried).
* **`GATE-MSG`** remains open. The SMS provider is absent; `WPA-13` is deferred to VS-12. This is
  recorded as **`VS-08-OPEN-01`**: no production route can currently complete patient login or mint
  a patient token, because the POB-27 OTP step cannot complete; self-service enablement through the
  real API is refused `409` with the reason `sms_channel_not_configured`. The disable/re-enable
  criterion was proven with the channel flag monkeypatched in the test process only, and no
  substitute channel was added.
* **`GATE-ARC`** — the patient principal is implemented as a distinct `principal='patient'` plane
  with no staff capability inheritance, following architecture V1.3.3 §I.7.2–§I.7.6; the
  patient-facing self-service screens remain VS-09.
* **`GATE-PO-ACCEPT`** is not self-granted. `VS-08` is **`IMPLEMENTED · TESTED — READY FOR PO
  REVIEW`**, not `VERIFIED`, not `ACCEPTED`.
* **VS-06 / VS-07 closure reassessment.** This session re-ran the full VS-07 regression batch
  (**451 passed**, including all schedule/appointment service tests and the four cross-service
  modules) and verified the database state unchanged. No earlier VS-06/VS-07 evidence was
  invalidated; both remain **`IMPLEMENTED · TESTED`**, not `VERIFIED`, not `ACCEPTED`
  (`VS-06-OPEN-01`, `VS-07-OPEN-01`, `VS-07-OPEN-02` remain open).
* **Carried open items unchanged:** `VS-07-OPEN-01`, `VS-07-OPEN-02`, `VS-06-OPEN-01`,
  `VS-04-FU-02`, `M-12` / `Q-C`, `Q-3`, `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE`, `GATE-CRED`,
  `GATE-MSG`.
* No deployment was performed; no seed; no credential change; no migration on `amsdp`; no browser or
  live API `VERIFIED` evidence exists for this slice.

## 10. Where this report is written

`docs/implementation/AMSDP_VS-08_Patient_Accounts_and_Self_Service_Setting_Implementation_Report_V1.0.md`
(`.clinerules` §11; new file, no collision, no migration manifest entry needed). Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 197 and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
§142.

