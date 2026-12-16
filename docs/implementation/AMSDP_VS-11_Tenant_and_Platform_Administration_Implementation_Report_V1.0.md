# AMSDP — `VS-11` Tenant Administration, Platform Administration and Operational Reporting — Implementation Report V1.0

**Date written:** 16 December 2026
**Branch:** `hackathon-mvp`
**Authority:** Product Owner standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §6 VS-11 (P1–P13)
**Status:** `VS-11` **`IMPLEMENTED · TESTED — READY FOR PO REVIEW`**; **not `VERIFIED`**, **not `ACCEPTED`**
**Scope note:** the backend of the slice is delivered and tested. The admin **screens** P11 asks for are **not built** — recorded as `VS-11-OPEN-01` (§8).

---

## 1. What was delivered

### 1.1 The platform console — `backend/organization/platform_console.py` (new)

One new router, registered in `backend/organization/main.py` (lines 141–144), exposing eight
endpoints on two planes. Capabilities, not role strings, are checked (`auth.has_capability`).

**Platform plane — `platform.admin`**

| Endpoint | What it returns |
|---|---|
| `GET /api/v1/platform/organizations` | organisation metadata and status only — id, name, code, `facility_type`, status, timezone, locale, branch count, created_at — **no tenant business rows** |
| `GET /api/v1/platform/health` | database reachability (`SELECT 1`), organisation count, count of active unexpired grants, `checked_at`; a database failure returns `degraded` / `unavailable` rather than a 500 |
| `POST /api/v1/platform/support-grants` | requests a grant: `module` must be `tenant_summary`, `purpose` required ≤ 200 chars, `minutes` 1–60, else `422`; created `pending_consent` |
| `GET /api/v1/platform/support-grants` | grant metadata, newest first, optional `organization_id` filter; sweeps expiry before answering |

**Support-entry plane — `platform.cross_org` + an active, tenant-consented grant**

`GET /api/v1/platform/organizations/{org_id}/business-summary` — aggregated tenant counts
(branches, staff, doctors, patients, appointments, queue entries) and nothing patient-level. It is
reachable **only** when the caller presents `X-AMSDP-Support-Access: <grant id>` for a grant that
belongs to *that* organisation, is for module `tenant_summary`, and is `active` and unexpired.

**Tenant plane — `org.manage` (grants) and `facility.read` (settings summary)**

| Endpoint | What it does |
|---|---|
| `GET /api/v1/orgs/{org_id}/support-grants` | lists this tenant's grants; sweeps expiry first |
| `POST /api/v1/orgs/{org_id}/support-grants/{grant_id}/consent` | accepts a `pending_consent` grant, setting `expires_at = now + proposed_minutes` clamped to 1–60; any other status → `409 GRANT_NOT_PENDING` |
| `POST /api/v1/orgs/{org_id}/support-grants/{grant_id}/revoke` | ends a `pending_consent`/`active` grant (`revoked`); any other status → `409 GRANT_NOT_ACTIVE` |
| `GET /api/v1/orgs/{org_id}/settings-summary` | the four listed toggles with their effective values and plain-language effects |

`_tenant_org` keeps the tenant routes tenant-only: the caller's `organization_id` must equal the
path `org_id` and the caller must not be a platform super admin, else `404`.

### 1.2 Grant lifecycle as implemented

`pending_consent` → (tenant consents) → `active` with `expires_at` → `expired` **or** `revoked`.
Consent and revoke take the grant row `FOR UPDATE`. A platform request cannot consent on the
tenant's behalf (`_tenant_org`). An expired grant cannot be renewed silently: consent on anything
but `pending_consent` answers `409 GRANT_NOT_PENDING`, so continuing support needs a **new request
with a new identity**.

Expiry is a fact about time, not an act, so it is resolved on read: `_expire_if_due` runs on every
grant read path (`_expire_due_grants` on both list endpoints, and directly in the
business-summary endpoint before the grant is honoured). The exit event is attributed to
`_SystemActor` (`user_id = "system:support-grant-expiry"`, `role = "system"`) — not to whoever
happened to make the next read.

Every grant event (`platform.support.requested`, `.granted`, `.used`, `.revoked`, `.expired`, and
the denial `platform.support.denied`) is written to **both** trails by `_audit_grant` /
`_deny_grant_access`: the target tenant's `audit_events` **and** `platform_audit_events`.

### 1.3 Non-disclosing gates

`_platform_operator` and `_platform_support_operator` answer `404 "not found"` — never `403` — when
the capability is absent, so the platform plane's shape is not probeable from a tenant session.
`_deny_grant_access` records the refusal in the platform trail (and in the tenant trail when the
organisation exists — an unknown `org_id` has no trail to append to, so only the platform trail is
written), commits, and raises `404` carrying the domain-denial header.

### 1.4 The tenant settings summary

`_settings_toggles(org)` returns four entries, each read through **the same reader the enforcement
code uses**, so the summary cannot disagree with real behaviour:

| Key | Introduced by | Reader | Setting endpoint |
|---|---|---|---|
| `patient_accounts` | VS-08 | `organizations.patient_self_service_enabled` | `/api/v1/orgs/{org_id}/patient-accounts-config` |
| `doctor_directory_visibility` | VS-06 | `common.doctor_directory.get_doctor_directory_config` | `/api/v1/orgs/{org_id}/doctor-directory-config` |
| `doctor_queue_calling` | VS-02 | `common.config.get_queue_calling_config(config, facility_type)` | `/api/v1/orgs/{org_id}/queue-calling-config` |
| `reception` | VS-05 | `common.config.get_reception_config` | `/api/v1/orgs/{org_id}/reception-config` |

Each carries `key`, `introduced_by`, `enabled`, the raw `value`, a bilingual `label` and `effect`
(`en` + `bn`), and the endpoint that changes it.

### 1.5 Schema and test support

- `backend/common/models.py`: new `PlatformSupportGrant` (`platform_support_grants`), +54 lines.
  `PlatformAuditEvent` already existed and is reused.
- `backend/alembic/versions/d7c1e9f4a2b6_add_platform_support_grants.py` (new): forward-only,
  idempotent; table plus `idx_support_grant_org_status` and `idx_support_grant_expiry`.
- `backend/tests/amsdp_test_support.py`: `purge_org` now deletes the organisation-scoped
  `PlatformSupportGrant` rows; the append-only audit trails are **preserved**.
- `backend/tests/test_vs11_platform_console.py` (new): 11 tests.
- Alembic-head contract pins moved to `d7c1e9f4a2b6` in
  `test_announcement_delivery_reference_contract.py` and `test_schedule_request_contract.py`.
- `backend/tests/test_queue_room_snapshot.py`: one fixture adapted to three distinct appointments,
  because the VS-10 partial unique index forbids three active entries for one appointment. The
  assertions are unchanged (still **one** appointments SELECT for the whole page). See §8.

---

## 2. Acceptance criteria — evidence

All eleven tests live in `backend/tests/test_vs11_platform_console.py` and run against PostgreSQL
`amsdp_test` with the real organization, doctor, patient, queuing and appointment apps and real
JWTs; the platform fixture signs in a `super_admin`, whose capabilities are what grant
`platform.admin`.

| # | Criterion (Task List §6 VS-11 §P7) | Test(s) | Result |
|---|---|---|---|
| 1 | Every listed toggle changes observable server behaviour | `test_settings_summary_lists_the_toggles_with_plain_language_effects`; `test_patient_accounts_toggle_changes_self_service_login_behaviour`; `test_doctor_directory_toggle_changes_doctor_read_behaviour`; `test_doctor_queue_calling_toggle_changes_who_may_call_forward`; `test_reception_toggle_changes_receptionist_access` | passed |
| 2 | A tenant role cannot reach any platform route: `404`, audited | `test_tenant_role_gets_404_on_every_platform_console_route_and_is_audited`; `test_settings_summary_is_tenant_plane_only` | passed |
| 3 | An `AMSDP Admin` without a grant cannot read tenant business records: `404`, audited | `test_platform_admin_without_a_grant_cannot_read_tenant_business_records` | passed |
| 4 | A support grant expires and cannot be renewed silently; entry and exit are both audited | `test_support_grant_is_consented_bounded_audited_and_reads_recorded_counts`; `test_grant_expires_cannot_be_renewed_silently_and_exit_is_audited` | passed |
| 5 | Report figures equal independently counted database rows for the same scope | `test_report_figures_equal_counted_rows_and_branch_admin_is_scoped`; `test_support_grant_is_consented_bounded_audited_and_reads_recorded_counts` | passed |
| 6 | A Branch Admin's figures cover only their branch | `test_report_figures_equal_counted_rows_and_branch_admin_is_scoped` | passed |

Two facts about the assertions, so a reader does not mistake their shape:

- `purge_org` deliberately **preserves** `audit_events` and `platform_audit_events` (append-only,
  `.clinerules` §3), so the audit assertions are presence- and role-scoped — "this actor's row for
  this action exists" — never an exact set and never `[-1]` order.
- The `doctor_directory` and `doctor_queue_calling` tests read through the *same* helpers the
  enforcement code uses, so a toggle that "works" in the summary but not in behaviour would fail.

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`backend/alembic/versions/d7c1e9f4a2b6_add_platform_support_grants.py` — forward-only, idempotent,
`down_revision = "e9b4c2f7a1d3"` (VS-10). Creates `platform_support_grants` and two indexes.

Applied to **`amsdp_test` only**, as `e9b4c2f7a1d3 -> d7c1e9f4a2b6`. Read back read-only through
SSH on 16 December 2026:

- `amsdp_test` → `d7c1e9f4a2b6`
- `amsdp` → `d1a4c7e92b38` (**unchanged** — no migration was run against the development database)

The two Alembic-head contract modules were re-pinned to `d7c1e9f4a2b6` and pass (§5).

## 4. Files changed

| File | Change |
|---|---|
| `backend/organization/platform_console.py` | **new** — the VS-11 router: five platform/support endpoints, three tenant endpoints, the grant lifecycle, expiry and dual-trail audit, the settings summary |
| `backend/organization/main.py` | router imported and registered (lines 141–144), after `reception_config_router` |
| `backend/common/models.py` | `PlatformSupportGrant` (`platform_support_grants`), +54 lines |
| `backend/alembic/versions/d7c1e9f4a2b6_add_platform_support_grants.py` | **new** — forward-only, idempotent migration |
| `backend/tests/test_vs11_platform_console.py` | **new** — 11 tests, one per criterion or per toggle |
| `backend/tests/amsdp_test_support.py` | `purge_org` removes the organisation's `PlatformSupportGrant` rows; `audit_events` / `platform_audit_events` are left intact by design |
| `backend/tests/test_announcement_delivery_reference_contract.py` | Alembic-head pin → `d7c1e9f4a2b6` |
| `backend/tests/test_schedule_request_contract.py` | Alembic-head pin → `d7c1e9f4a2b6` |
| `backend/tests/test_queue_room_snapshot.py` | fixture adapted to VS-10's one-active-entry rule (assertions unchanged) |
| `docs/implementation/AMSDP_VS-11_Tenant_and_Platform_Administration_Implementation_Report_V1.0.md` | **new** — this report |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §148 (this slice); §149 (publication record) is added in the follow-up publication commit, as `VS-10` §147 was |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | `implementation/` row + Revision 200 |

No frontend file changed. No owner-controlled document (§11) was touched. `amsdp` / `amsdp_demo`
untouched.

## 5. Tests and results (this session, 16 December 2026, `amsdp_test`, `amsdp_test_runner`)

**VS-11 itself**

- `tests/test_vs11_platform_console.py` — **11 passed**; together with the two Alembic-head contract
  modules **66 passed** in 39.70 s.
- `tests/test_announcement_delivery_reference_contract.py tests/test_schedule_request_contract.py`
  — **55 passed** (re-run after the head pin moved to `d7c1e9f4a2b6`).
- `py_compile` on the six touched Python files — exit 0.
- OpenAPI (`organization.main.app.openapi()`) — 10 matching paths: `platform/organizations`,
  `platform/organizations/{org_id}/business-summary`, `platform/health`, `platform/support-grants`
  (GET, POST), `orgs/{org_id}/support-grants`, `.../consent`, `.../revoke`,
  `orgs/{org_id}/settings-summary` (plus the pre-existing announcement platform config paths).

**Safety classes (separate processes, as `backend/conftest.py` requires)**

| Selection | Result |
|---|---|
| `-m destructive` | **0 selected** (1,914 deselected) — nothing to run |
| `-m seed` (`AMSDP_TEST_MODE=seed`, `amsdp_test`) | **16 passed** in 30.89 s |
| `-m "not seed"` (full non-destructive selection) | **95 failed, 1,803 passed, 16 deselected** in 877.91 s — every one of the 95 also fails at the pre-VS-11 commit; see below |

**Regression modules re-run around the change**

| Batch | Result |
|---|---|
| `test_vs07_availability_holds.py test_vs09_patient_self_service.py test_vs10_queue_and_appointment_operations.py` | **21 passed** in 53.99 s |
| `test_operational_role_surfaces.py test_scheduling_front_desk.py test_queue_room_snapshot.py test_vs01_criterion3_forged_tenant_inputs.py test_facility_doctor.py` | **142 passed / 2 failed**; one of the two was the VS-10 carry-over repaired in §8 → `test_queue_room_snapshot.py` alone then **15 passed**; the other is `VS-11-OPEN-02` |
| `test_e2e.py test_sequence3.py test_sequence4.py test_overbooking_api.py test_tracking_tokens.py` | **113 passed** in 174.40 s |

**The full non-destructive selection (95 failed), and the proof that they pre-date this slice**

`pytest -q tests -m "not seed"` on `amsdp_test` as `amsdp_test_runner` in this tree returned
**95 failed, 1,803 passed, 16 deselected** in 877.91 s (`var/vs11_backend_nondestructive_final.txt`).
To establish whether those failures belong to this slice, the identical selection was run in a
detached worktree at the **pre-VS-11 commit `30086c98edbfc99d8aed027675c42496dbdbf585`**
(`E:\amsdp_head_wt`, which contains no VS-11 file at all): **96 failed, 1,791 passed, 16 deselected**
in 779.47 s (`var/vs11_head_full.txt`). Comparing the two `FAILED` sets node by node:

- the VS-11 tree's set is the pre-VS-11 set **minus exactly one** test —
  `tests/test_queue_room_snapshot.py::test_a_page_of_entries_costs_one_appointments_query`, the
  `VS-10-CARRY-01` fixture repair recorded in §8. No failure appears that was not already failing at
  `30086c98`, and the passing count rises by **exactly 12** (the 11 new VS-11 tests plus the repaired
  one);
- the per-module counts are otherwise identical in both runs: `test_overbooking_api` 24,
  `test_tracking_tokens` 12, `test_sequence3` 11, `test_sequence4` 10, `test_e2e` 9,
  `test_vs07_availability_holds` 9, `test_facility_doctor` 6,
  `test_vs10_queue_and_appointment_operations` 6, `test_vs09_patient_self_service` 4,
  `test_operational_role_surfaces` 2, `test_scheduling_front_desk` 1,
  `test_vs01_criterion3_forged_tenant_inputs` 1;
- they are **selection-order dependent**: those same modules pass when run on their own (row 3 of the
  batch table above — the five legacy modules **113 passed**). In the whole-suite selection the first
  symptom is a cascade: from roughly a third of the collected order onward, appointment creation
  answers `422 {"detail":"patient not found"}` (`tests/test_e2e.py:242`,
  `tests/test_vs07_availability_holds.py:163`), and the later steps of the same module then fail on
  the appointment id that was never issued (`KeyError: 'appointment_id'`).

They are therefore recorded as **`VS-11-OPEN-03`** (§8) and not repaired in this slice.

**One transient environment fact, recorded rather than hidden.** The first combined batch of this
session failed with `psycopg2.OperationalError: connection to server at "192.168.68.108", port 5433
failed: Network is unreachable` — the link to the Ubuntu host dropped mid-run. The same modules
passed unchanged once connectivity returned (§13.2: a Windows-local transport failure says nothing
about the database). The captured first run, `var/vs11_backend_nondestructive.txt`, is **not**
evidence of a regression and is superseded by the re-runs above.

## 6. Frontend, localisation, mobile

**Not built — `VS-11-OPEN-01`.** P11 asks for mobile-first admin screens on both planes, Bangla and
English, and support grants shown with their expiry in plain language. No frontend file was changed
in this slice, for two stated reasons:

1. **The shared shell and navigation are owner-authored.** `frontend/components/AppShell.js` is the
   one place the two-plane navigation would be separated, and it needs `GATE-PROTECTED-FE`, which is
   unpassed (Task List §10 Q-7; `VS-09-OPEN-03` is the same block for `/patient`). A route that
   existed but could not be linked without touching a protected file would be a half-delivery
   claimed as a whole one.
2. **Each toggle already has its own screen.** The controls live on the per-feature pages
   (`queue-settings.js`, `doctor-directory-settings.js`, `queue.js` reception, the patient-account
   toggle in `workspace.js`), and those pages are unchanged by this slice. The new
   `settings-summary` endpoint is the read model over them — it returns every listed toggle with its
   effective value and its bilingual `label`/`effect`, ready for a screen that can be added as soon
   as the shell is available.

No i18n key, no `next.config.js` rewrite, no frontend test changed. `npm test` was not run: no
frontend file is in the diff.

## 7. Governance and Skill Compliance (`.clinerules` §6)

- **Documents read this session (§12).** `.clinerules`; `docs/governance/AMSDP_Docs_Index_V1.0.md`;
  `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-11 (P1–P13) and §9 (POB
  coverage); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§146–§147 and the tail);
  `docs/implementation/AMSDP_VS-10_..._Implementation_Report_V1.0.md` (format convention);
  `backend/organization/platform_console.py`, `backend/organization/main.py`,
  `backend/common/models.py`, `backend/tests/amsdp_test_support.py`,
  `backend/tests/test_vs11_platform_console.py`, `backend/conftest.py`.
- **Skills: none installed** (`.clinerules` §5); none claimed. Governance documents were used in the
  skill slot, as §4 requires.
- **Non-negotiables (§3) — how each was met.** No secret, token or DSN password was logged or
  quoted; cross-tenant and cross-plane access fails closed with **`404`**, never `403`; the tenant
  key stays `organization_id` (no second tenant column was introduced); audit rows are append-only
  and `purge_org` was explicitly changed to **preserve** them; every denial is written to
  `platform_audit_events` and, where the organisation exists, to its `audit_events`; the schema
  change is a forward-only, idempotent Alembic migration applied to `amsdp_test` only.
- **Evidence standard (§7).** `IMPLEMENTED` — the code is in the tree and reachable through the
  router registered in `organization/main.py` and listed in OpenAPI. `TESTED` — named tests pass in
  this tree with the results in §5. **Not `VERIFIED`** — no browser run, no live API call against
  the running host stack, no DB read of business rows other than what the tests themselves assert.
  **Not `ACCEPTED`** — the Product Owner has not signed it.

## 8. Gates, limits and open items

| Gate (Task List §6 VS-11 §P12) | State in this slice |
|---|---|
| `GATE-ARC` | engaged and honoured — plane separation is by capability (`platform.admin`, `platform.cross_org`, `org.manage`, `facility.read`), not by role string; no tenant data is copied into a platform table |
| `GATE-IMPL` | **passed** — code in the tree, router registered, paths in OpenAPI |
| `GATE-MIG` | engaged and executed **on `amsdp_test` only** (`d7c1e9f4a2b6`); `amsdp` remains at `d1a4c7e92b38` |
| `GATE-BIZDATA` | **not engaged** — no live tenant configuration, organisation or branch record was changed |
| `GATE-TESTDB` | met for `amsdp_test` (dedicated test database, least-privilege runner, fail-closed mode guard) |
| `GATE-PO-ACCEPT` | **not passed** — this slice awaits review |

**Open items raised here**

- **`VS-11-OPEN-01` — the admin screens are not built.** Two-plane navigation needs
  `frontend/components/AppShell.js` (owner-authored, `GATE-PROTECTED-FE` unpassed). The Product
  Owner is asked to decide whether the tenant settings-summary screen and the platform console
  screen are added once the shell is handed over, or taken as a separate slice.
- **`VS-11-OPEN-02` — a pre-existing, unrelated failing test.**
  `tests/test_scheduling_front_desk.py::TestPreview::test_a_window_that_never_opens_is_publishable_with_a_warning`
  expects `outside_effective_range` and receives `chamber_overlap` when the module runs as a whole;
  it **passes standalone** (`1 passed`). It does not touch any file this slice changed and is
  deterministic in-module, so it is **not** repaired here; the scheduling preview's verdict
  precedence or that test's room fixture needs its own look.
- **`VS-11-OPEN-03` — 95 pre-existing, selection-order-dependent failures in the full non-destructive
  run.** They are **not** caused by this slice: the identical selection run in a clean worktree at the
  pre-VS-11 commit `30086c98edbfc99d8aed027675c42496dbdbf585` fails **96** tests, the same set plus
  the `VS-10-CARRY-01` test this slice repaired (§5). Every affected module passes when run on its own
  (the five legacy modules **113 passed**), so the failure needs the whole-suite selection: from about
  a third of the collected order onward, appointment creation answers
  `422 {"detail":"patient not found"}` and the rest of each module fails on the appointment id that
  was never issued. Root cause is not identified here — the working suspicion is state left behind by
  an earlier collected module — and the module-by-module bisect that would find it was not run: a full
  selection costs ≈13–15 minutes per run on this host. Needs its own investigation before the suite
  can be called green.

**Carry-over closed here**

- **`VS-10-CARRY-01` — closed (test-only).** `tests/test_queue_room_snapshot.py::test_a_page_of_entries_costs_one_appointments_query`
  created **three active queue entries for one appointment**, which the VS-10 partial unique index
  `uq_queue_active_appointment` forbids; it failed with `UniqueViolation` as soon as the module was
  re-run. The fixture now gives each of the three entries its own appointment. The assertions are
  unchanged — three entries on the page and **one** `appointments` SELECT — and the module passes
  (**15 passed**). The VS-10 implementation report's "not run: remainder of `backend/tests`" is why
  this surfaced only now.

**Carried opens, unchanged.** `VS-09-OPEN-01`..`03`, `VS-07-OPEN-01`/02, `VS-06-OPEN-01`,
`VS-04-FU-02`, `M-12`/`Q-C`, `Q-3`, `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE`, `GATE-CRED`,
`GATE-MSG`.

**Not done.** No deployment; no migration on `amsdp` or `amsdp_demo`; no seed; no credential
change; no browser or live-API verification.

## 9. Where this report is written

`docs/implementation/AMSDP_VS-11_Tenant_and_Platform_Administration_Implementation_Report_V1.0.md`,
under the single authoritative `docs/` tree (`.clinerules` §11), registered in the
`implementation/` table of `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 200) and in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§148 implementation record in this commit;
§149 publication record added in the follow-up publication commit, as `VS-10` §147 was). It is a
**new** file: no collision check found an existing report, and no document was moved, renamed or
overwritten, so no migration-manifest entry is required.






