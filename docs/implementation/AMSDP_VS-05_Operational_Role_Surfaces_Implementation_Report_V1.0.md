# AMSDP — `VS-05` Operational Role Surfaces — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-05** — operational role surfaces: receptionist (optional, branch-scoped), floor assistant, doctor assistant |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-05 (P1–P13) |
| Decisions addressed | `POB-03`, `POB-04`, **`POB-05`**, **`POB-06`**, **`POB-07`**, **`POB-08`**, **`POB-18`**; Architecture V1.3.3 §F.2–§F.4, F-I5, F-I9 |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |

---

## 1. What was delivered

The three supporting operational roles now exist as **distinct, server-enforced** roles, and none
of them acquires a clinical capability:

* **`floor_assistant`** (`POB-06`) — bound to a **branch + floor**; its doctor scope is the set of
  doctors with an **active `schedule_sessions` row on that floor at that branch**. Basket:
  `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `branch.read`, `doctor.read`,
  `schedule.read`, `appointment.read`, `appointment.check_in`, `appointment.create_unscheduled`,
  `queue.view`, `queue.reorder`, `queue.checkin`, `queue.recover`.
* **`doctor_assistant`** (`POB-07`) — bound to **one assigned doctor + branch + floor**; its doctor
  scope is that one doctor from the effective assignment (fail-closed when empty). Basket:
  `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `branch.read`, `doctor.read`,
  `schedule.read`, `appointment.read`, `appointment.check_in`, `queue.view`, `queue.recover`.
* **`receptionist`** (`POB-05`) — unchanged basket; now **optional per organisation**: an
  administrator may disable reception for the tenant, after which every receptionist capability is
  refused server-side and the login payload tells the UI not to offer it.
* **No clinical capability** for any of the three: `patient.clinical.*` is not in any role's list and
  `check()` denies everything unlisted (`POB-08`, F-I5).
* **Reassignment** continues to ride the `VS-04` effective-dated assignment model with the
  append-only history (`POB-12`); the prior assignment stays readable.

## 2. Scope rules enforced server-side (Architecture V1.3.3 §F.4)

| Role | Branch | Floor | Doctor | Enforced by |
|---|---|---|---|---|
| `receptionist` | required | optional | — | `_scoped_role_scope` + token branch scope |
| `floor_assistant` | required | **required** (must belong to the branch and the caller's organisation) | — | `_scoped_role_scope`; doctor set derived in `common.auth._floor_doctor_ids` |
| `doctor_assistant` | required | **required** | **required** (active, same organisation) | `_scoped_role_scope`; scope taken from the effective assignment in `common.auth._resolve_principal` |

* `identity/staff_admin.py::_scoped_role_scope` validates **before anything is written** on both the
  invitation route and the role-assignment route: missing scope → `422`; a floor of another branch
  → `422`; a floor of another organisation → the non-disclosing `404`; a doctor that is not active
  in the same organisation → `422` (the convention `create_staff_user` already uses).
* A floor assistant's tenure stores branch + floor only (`scope_type = "floor"`); any `doctor_id`
  supplied is dropped rather than stored as a contradictory second scope.
* Doctor-scope confinement is now one shared rule: `common.permissions.DOCTOR_SCOPED_ROLES`
  (`doctor`, `assistant`, `floor_assistant`, `doctor_assistant`) is read by
  `AuthContext.can_access_doctor` / `doctor_scope`, `doctor/directory.py::scope_ids`, and the
  appointment, queue, recovery, priority, slip and announcement routes that previously compared
  `role in ("doctor", "assistant")` by hand. Those literals were replaced by
  `auth.doctor_scope() is not None` — the same check, now covering every doctor-scoped role.

## 3. Reception optionality (`POB-05`)

* Setting stored on the existing `organizations.config` JSON under `"reception": {"enabled": bool}`
  (`common/config.py`: `get_reception_config`, `reception_enabled`, `merge_reception_config`). No
  new table, no migration.
* New router `organization/reception_config.py` — `GET/PUT /api/v1/orgs/{org_id}/reception-config`,
  mounted in `organization/main.py`. `GET` is gated on `facility.read`; `PUT` on `org.manage`;
  a foreign `org_id` is `404`; a no-op save writes no audit row; an accepted change writes
  `reception_config.updated` with before/after values.
* **Default is enabled.** `POB-05` makes the role optional; it does not set a default, and the
  existing tenants already hold receptionists — disabling by omission would withdraw existing
  behaviour without a decision. This is stated as the engineering choice for PO review.
* Refusal is server-side: `AuthContext.has_capability` returns `False` for every capability when
  `role == "receptionist"` and the organisation has reception off; `require_permission`,
  `require_any_permission` and `require_self_or_permission` now delegate to `has_capability`, so
  every gated route inherits the rule.
* The login/session payload (`identity/main.py::_user_to_response`) carries
  `reception_enabled` for a receptionist, and the frontend mirror (`lib/auth.js::hasPermission`)
  withholds the capabilities so the UI does not offer what the server refuses. The act is
  prospective only: no staff row, assignment or history row is touched.

## 4. Files and components changed

**Backend**

| File | Change |
|---|---|
| `backend/common/permissions.py` | `floor_assistant` and `doctor_assistant` role baskets; `ROLE_HIERARCHY` entries (level 1); `DOCTOR_SCOPED_ROLES`, `FLOOR_SCOPED_ROLES`, `BRANCH_REQUIRED_ROLES` |
| `backend/common/config.py` | reception configuration helpers (`RECEPTION_CONFIG_KEY`, `get_reception_config`, `reception_enabled`, `merge_reception_config`) |
| `backend/organization/reception_config.py` | **new** router — GET/PUT reception setting, `org.manage` write, audited |
| `backend/organization/main.py` | mounts the reception router |
| `backend/common/role_resolution.py` | `resolve_effective_scope` returns `(role, branch_id, floor_id, doctor_id, source)`; `resolve_effective_role` kept as the 3-field wrapper |
| `backend/common/auth.py` | `AuthContext` gains `floor_id` + `reception_enabled`; reception gate in `has_capability`; `DOCTOR_SCOPED_ROLES` used for doctor scope; `_floor_doctor_ids`; scope resolution reads the effective assignment's floor/doctor; dependencies delegate to `has_capability` |
| `backend/common/models.py` | `StaffRoleAssignment.floor_id`; `StaffInvitation.floor_id`, `StaffInvitation.doctor_id` (nullable, FK) |
| `backend/alembic/versions/d5b9e3f1a742_add_operational_role_floor_scope.py` | **new** forward-only, idempotent migration (revises `c4e7a1b93f28`); additive only; no row rewritten |
| `backend/identity/staff_admin.py` | `OPERATIONAL_ROLES` gains the two roles; `_scoped_role_scope`; invitation + assignment schemas carry `floor_id`/`doctor_id`; scope validated and stored; `_assignment_dict` and the role-assignment read report floor/effective floor |
| `backend/identity/main.py`, `backend/identity/models.py` | login/session payload carries `reception_enabled` for a receptionist |
| `backend/doctor/directory.py` | assistant-style scope applies to both new roles (through `DOCTOR_SCOPED_ROLES`) |
| `backend/appointment/main.py`, `backend/queuing/main.py`, `backend/queuing/recovery.py`, `backend/queuing/priority.py`, `backend/queuing/announcements.py`, `backend/queuing/slip.py` | literal `role in ("doctor", "assistant")` checks replaced with the shared `auth.doctor_scope() is not None` |
| `backend/tests/test_operational_role_surfaces.py` | **new** VS-05 suite (9 tests — criteria 1–6 + scope validation) |
| `backend/tests/test_branch_read_authorization.py` | pinned tenant-role set extended by exactly the two new roles (both read-only, no branch write) |
| `backend/queuing/tests/test_queue.py` | pre-existing `TestQueueEnqueueBranchOwnership` fixtures rebuilt on the DB-decided role/branch (`VS-04-FU-01` semantics); assertions unchanged |

**Frontend**

| File | Change |
|---|---|
| `frontend/lib/auth.js` | permission mirror carries `floor_assistant` / `doctor_assistant`; `hasPermission` withholds receptionist capabilities when `reception_enabled === false` |
| `frontend/lib/role-surface.js` | **new** — one landing surface per operational role (`landingFor`, `landingPathFor`) |
| `frontend/pages/workspace.js` | **new** — role landing surface (bilingual, large targets, honest notice when reception is disabled) |
| `frontend/lib/staff-roles.js`, `frontend/lib/staff-policy.js`, `frontend/lib/i18n.js` | role list, ladder, scope list, labels, Bangla/English strings |
| `frontend/lib/dashboard.js`, `frontend/pages/schedules.js`, `frontend/pages/staff.js`, `frontend/lib/doctors/directory-visibility.js` | the new roles treated like the existing assistant where the screen already handled "an assistant" |
| `frontend/tests/operational-role-surfaces.test.mjs` | **new** VS-05 frontend suite |
| `frontend/tests/staff-policy.test.mjs`, `frontend/tests/queue-slip-visibility.test.mjs`, `frontend/tests/queue-announcement-pack-read.test.mjs` | expectations updated to the new pinned sets / the shared `doctor_scope()` rule (assertions kept, not removed) |

## 5. Database and migration

* One additive migration, `d5b9e3f1a742`, revising `c4e7a1b93f28`: three nullable columns and
  their foreign keys (`staff_role_assignments.floor_id`, `staff_invitations.floor_id`,
  `staff_invitations.doctor_id`). Forward-only; each column/constraint created only when absent;
  `downgrade()` drops exactly what `upgrade()` created.
* **Applied to the dedicated test database `amsdp_test` only.** The least-privilege test role
  `amsdp_test_runner` holds DML only, so the DDL ran through the script's documented fallback
  `-DbUser amsdp -Database amsdp_test` (still pinned to the `*_test` name contract). The revision
  was then read back **as `amsdp_test_runner`**: `connected database = amsdp_test; role =
  amsdp_test_runner; alembic revision = d5b9e3f1a742`.
* **`amsdp` was not touched.** `VS-04-FU-02` (migrations on the development database) remains open
  in its recorded status.

## 6. Frontend — and the protected files

* **`frontend/components/AppShell.js`, `frontend/pages/public/index.js` and `frontend/pages/login.js`
  were not edited** (`GATE-PROTECTED-FE` untouched). Navigation to `/workspace` is therefore not
  added to the shell; the landing surface is reachable by URL and the existing dashboard keeps its
  role-aware quick actions.
* The permission mirror is kept identical to the server matrix (the mirror test passes in both
  directions), including the two new roles.

## 7. Tests — what was run, with real results

All backend runs used `_tools/amsdp_test_db_env.ps1` against the dedicated test database
**`amsdp_test`** (least-privilege `amsdp_test_runner`; never `amsdp` / `amsdp_demo`), alembic
revision `d5b9e3f1a742`.

| Run | Command selection | Result |
|---|---|---|
| VS-05 suite | `pytest tests/test_operational_role_surfaces.py -q` | **9 passed** (16.58 s) |
| Queue ownership class after the fixture fix | `pytest queuing/tests/test_queue.py::TestQueueEnqueueBranchOwnership -q` | **7 passed** (6.58 s) |
| Queue module | `pytest queuing/tests/test_queue.py -q` | **103 passed** (118.35 s) |
| Identity + branch-read pin | `pytest tests/test_branch_read_authorization.py identity/tests -q` | **127 passed** (123.04 s) |
| Appointment + queue suites | `pytest appointment/tests queuing/tests -q` | **331 passed, 3 failed** — all 3 pre-existing (below) |
| Doctor / patient / audit / scheduling | `pytest doctor/tests patient/tests audit/tests scheduling/tests -q` | **175 passed** (509.22 s) |
| Final combined regression | 13 `backend/tests` modules (VS-05, role coverage, staff invitations, read gates, schedule/staff/doctor/branch read authorisation, platform admin, security, denial audit, org-create authority, dashboard scope) + `organization/tests` | **640 passed, 1 skipped** (2706.33 s) |
| Frontend | `cd frontend; npm test` | **1,119 tests — 1,117 passed, 0 failed, 2 skipped** (5,962 ms) |

### 7.1 A pre-existing failure found and fixed (not caused by VS-05, not hidden)

`queuing/tests/test_queue.py::TestQueueEnqueueBranchOwnership` produced **3 failed / 4 passed**.
The same 3 tests produced the identical **3 failed / 4 passed** on a clean linked worktree of the
previous published commit **`c002d87`** (pre-VS-05), so the failures pre-date this slice: the tests
forged a token whose `role` claim was `org_admin` (or had no branch) for a receptionist's user id,
and since `VS-04-FU-01` the role and branch come from the **database**, not the token. The defect
was the fixture, not the assertion; the scenarios were rebuilt on the staff row
(`_ensure_user` — a real `org_admin`; a branchless `receptionist`), every assertion kept, and the
module re-ran **103 passed**.

### 7.2 Existing pinned expectations updated (assertions kept, not weakened)

* `backend/tests/test_branch_read_authorization.py` — the tenant-role set grows by exactly the two
  new roles (both `branch.read` only, no branch write).
* `frontend/tests/staff-policy.test.mjs`, `frontend/tests/queue-announcement-pack-read.test.mjs`,
  `frontend/tests/queue-slip-visibility.test.mjs` — the pinned role lists include the two new
  roles, and the slip route's pinned source check follows the shared `doctor_scope()` rule.

## 8. Evidence level and what is not claimed

* **`IMPLEMENTED · TESTED — READY FOR PO REVIEW`.**
* **Not `VERIFIED`:** no deployment, no live API call against a running stack, no browser run. A
  green suite is not verification (`.clinerules` §7).
* **Not `ACCEPTED`** — acceptance is the Product Owner's act (`GATE-PO-ACCEPT`).
* Not run: the remaining `backend/tests` modules outside the 13 named above; the browser/e2e
  suite; any mutation check.

## 9. Governance and skill compliance (`.clinerules` §2 step 11, §6)

* **Domains applied (§4):** authentication/RBAC; multi-tenant data; backend API; database schema
  and migrations; frontend UI; audit; documentation.
* **Documents read before acting (§12):** `docs/governance/AMSDP_Docs_Index_V1.0.md`,
  `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` (VS-05 and gates),
  `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md`
  (§F.2–§F.4, F-I5, F-I9), `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`
  (`POB-03`…`POB-08`, `POB-18`), `.clinerules` §1–§15.
* **Skills:** none installed; none claimed.
* **Non-negotiables held:** no secret read, printed or written; tenant from the token only; cross-
  tenant/cross-branch answers are non-disclosing `404`; denials recorded; `organization_id` stays
  the only tenant key; no clinical capability granted; protected files untouched; `amsdp` not
  touched; `amsdp_test` used through the approved harness; no claim beyond what was measured.
* **Stated deviations / items for PO review:**
  1. `doctor.read` is granted to `floor_assistant` and `doctor_assistant` although Architecture
     V1.3.3 §F.3 shows `doctor.*` as “—” for them. Reason: WPA-1 finding F-5 gated the five doctor
     *directory reads* on `doctor.read`, and the assistant worklist resolves its in-scope doctor's
     record through them (the legacy `assistant` holds it for the same reason). It is a read,
     confined by `doctor_scope`; `doctor.manage` is withheld. Raised for PO confirmation.
  2. Reception defaults to **enabled** (`POB-05` sets no default; this preserves existing tenant
     behaviour). Raised for PO confirmation.
  3. The legacy **`assistant`** role is **unchanged**. Its mapping to one of the two new roles is
     `M-12` / `Q-C` (`B-9`), a Product Owner data decision that remains open; no existing row was
     re-mapped, renamed or removed.
  4. The landing surface (`/workspace`) is not linked from `AppShell.js` because that file is
     protected (`GATE-PROTECTED-FE`).

## 10. References

* `.clinerules` §1–§15
* `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-05
* `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` §F
* `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` Part B (`POB-03`…`POB-08`, `POB-18`)
* `docs/implementation/AMSDP_VS-04_Implementation_Report_V1.0.md`,
  `docs/implementation/AMSDP_VS-04-FU-01_Implementation_Report_V1.0.md` (§11 correction)
* `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §133

## 11. PO closure decisions and acceptance (2026-12-15, `AMSDP-PO-VS05-CLOSURE-01`)

§1–§10 above stand as issued on 2026-12-15 and are **not rewritten**. This section records what the Product
Owner decided afterwards, the evidence produced for the closure, and the resulting status.

### 11.1 The decisions recorded

| Decision | Identifier | Record |
|---|---|---|
| `doctor.read` approved for `floor_assistant` and `doctor_assistant`, restricted by the existing `doctor_scope()` boundary — settles the §9 deviation (a) | **`POB-36`** | `docs/decisions/AMSDP_POB-36_Doctor_Read_For_Assistant_Roles_Decision_Record_V1.0.md` |
| Reception enabled by default for an organisation; an authorised organisation administrator (`org.manage`) may disable it — settles the §9 deviation (b) | **`POB-37`** | `docs/decisions/AMSDP_POB-37_Reception_Default_Enabled_Decision_Record_V1.0.md` |
| `VS-05` accepted; `GATE-PO-ACCEPT` PASSED for `VS-05` | **`POB-38`** | `docs/decisions/AMSDP_POB-38_VS-05_Acceptance_Decision_Record_V1.0.md` |

Deviations (c) (legacy `assistant` unmapped; `M-12` / `Q-C`) and (d) (`/workspace` unlinked;
`GATE-PROTECTED-FE`) are **not** settled by this closure and remain open.

### 11.2 What was verified for the closure

* **`doctor.read` is confined by `doctor_scope()`, read-only.** Code inspection: `doctor.read` is in both baskets
  (`common/permissions.py`); the five routes declaring it (`doctor/main.py` list + detail, `doctor/profile.py` three
  reads) resolve through `doctor/directory.py::scope_ids` / `may_view_doctor` (`scoped_doctor`), which take the
  assistant's scope from `AuthContext.doctor_scope()` — `[]` fail-closed when unassigned, one doctor for
  `doctor_assistant`, the floor's active-session doctors for `floor_assistant`. No route declares `doctor.read` on
  clinical data; `patient.clinical.*`, `doctor.manage` and `doctor.*` remain denied.
* **Reception default and disable.** `common/config.py::DEFAULT_RECEPTION_CONFIG = {"enabled": True}` (missing or
  malformed block resolves to enabled); `organization/reception_config.py` `PUT` requires `org.manage` (organisation
  administrator; branch administrator/receptionist/assistants refused `403`), foreign organisation `404`, changes
  audited (`reception_config.updated`). Disable behaviour is unchanged from `POB-05`: server-side refusal of every
  receptionist capability, `reception_enabled: false` on the login payload, prospective only.
* **New closure tests** added to `backend/tests/test_operational_role_surfaces.py`:
  `test_pob36_doctor_read_is_granted_to_both_assistant_roles_within_doctor_scope` and
  `test_pob37_reception_defaults_enabled_and_the_org_admin_can_disable_it`.

### 11.3 Test results (2026-12-15, `amsdp_test`, `amsdp_test_runner`, alembic `d5b9e3f1a742`)

| Run | Result |
|---|---|
| `backend/tests/test_operational_role_surfaces.py` (9 → **11** tests) | **11 passed** (22.02 s) |
| `tests/test_doctor_read_authorization.py`, `test_doctor_directory_scope.py`, `test_doctor_scope_isolation.py`, `test_role_coverage.py`, `test_read_gate_declarations.py`, `test_branch_read_authorization.py`, `test_vs01_tenant_authorization.py` | **227 passed** (24.43 s) |
| `organization/tests/test_organization.py` | **21 passed** (34.55 s) |

No existing assertion was removed or weakened; the two closure tests are additive.

### 11.4 Status after closure and limitations carried

**Status: `IMPLEMENTED · TESTED · PO-ACCEPTED (2026-12-15, POB-38)`.** The evidence level stays
`IMPLEMENTED · TESTED` — **not `VERIFIED`**: nothing was deployed and no browser was driven. Carried, not waived:
`VERIFIED` (deployment + browser run), `GATE-PROTECTED-FE` (`AppShell.js`; `/workspace` unlinked),
`VS-04-FU-02` (`GATE-MIG` for `amsdp`; `d5b9e3f1a742` on `amsdp_test` only), `M-12` / `Q-C` (legacy `assistant`),
`Q-3`, `Q-5`, `D-PICK-1`. Not run for this closure: remaining `backend/tests` modules outside the named set, the
browser/e2e suite, mutation checks.

### 11.5 Governance and skill compliance

Applicable governance (`.clinerules` §4): authentication/RBAC, multi-tenant isolation, documentation (§11, §12).
**Skills: none installed; none claimed.** Non-negotiables held: no secret read or written; tenant from the token
only; non-disclosing `404`; denials recorded; no clinical capability; `amsdp` untouched; every test named was run in
this session and reported at its real result; no capability or level claimed beyond the evidence. Document folder
follows §11 (`docs/decisions/` for the three records, this report amended in place); Docs Index Revision 193.
