# AMSDP Public Interactive Demo Sandbox — Corrected Technical Implementation Plan (V1.0)

**Document ID:** `AMSDP-IMPL-PUBLIC-DEMO-SANDBOX-V1.0`  
**Supersedes / Refines:** `AMSDP_Public_Interactive_Demo_Sandbox_Architecture_Proposal_V1.0.md` (`AMSDP-ARCH-PUBLIC-DEMO-SANDBOX-V1.0`)  
**Status:** **APPROVED FOR IMPLEMENTATION — POST-PO GATE BASELINE** *(Incorporates Product Owner Decisions `D-DEMO-1` through `D-DEMO-4` and Mandatory Corrections `MC-01` through `MC-08`)*  
**Date:** 2026-12-18 (`Asia/Dhaka`)  
**Author:** Principal Systems Architect, AMSDP  
**Target Repository Checkout:** `E:\amsdp` (Alembic Head: `c9a4e7b1d6f3`)  

---

## 1. Executive Summary & Product Owner Approval Incorporation

### 1.1 Architectural Mandate & Purpose
The Product Owner has reviewed and approved the architectural direction of `AMSDP_Public_Interactive_Demo_Sandbox_Architecture_Proposal_V1.0.md`—namely, deploying a **physically, network-, and cryptographically isolated Public Interactive Demo Sandbox (`amsdp_public_demo`)** using **Option A: Per-Session Isolated Ephemeral Tenant (`organizations.id = "demo-sess-<12hex>"`)** with tab-local `sessionStorage` co-play across roles, DQDS TV displays, and PQT mobile queue trackers.

Before a single line of application code is written, the Product Owner issued **four binding governance decisions (`D-DEMO-1` to `D-DEMO-4`)** and **eight mandatory engineering corrections (`MC-01` to `MC-08`)**. This document serves as the authoritative, code-verified, and mathematically reconciled engineering blueprint governing Work Packages `DEMO-WP1` through `DEMO-WP5`.

### 1.2 Binding Product Owner Decisions Ledger

| Decision ID | Topic | Approved Ruling | Architectural & Code Enforcement Mechanism |
|---|---|---|---|
| **`D-DEMO-1`** | **Expired Demo Audit Retention** | **APPROVED Option 1A:** Purge `audit_events` older than **7 days** belonging to expired demo sessions in the disposable demo database (`amsdp_public_demo`) only. Production audit retention remains **100% unaffected**. | Two-Phase Garbage Collection in `DemoCleanupSweep` (`backend/identity/demo_cleanup.py`): **Phase 1 (at `now >= expires_at`)** scrubs all **38** operational/PII/credential tenant tables immediately while keeping the deactivated `organizations` row, `branches` rows, `demo_sessions` row, and `audit_events` rows intact (preserving FK integrity on `audit_events.organization_id` and `audit_events.branch_id`). **Phase 2 (at `now >= expires_at + 7 days`)** purges `audit_events`, `demo_sessions`, `branches`, and `organizations` in reverse FK order, guarded by an in-connection `SELECT current_database() == 'amsdp_public_demo'` assertion. |
| **`D-DEMO-2`** | **Doctor Session States Scope** | **APPROVED Option 2A (Strict Scope):** Use existing verified `ScheduleBlock`, `ScheduleChangeRequest`, and `QueueEntry` workflows. **Do NOT** add `doctor_daily_sessions` to production schema. **Do NOT** advertise or demonstrate unimplemented *Start*, *Break*, *Travel Delay*, or *Close* live session toggles as working features. | Zero schema additions to `backend/common/models.py` or `backend/alembic/versions/`. Guided UI copy, persona cards, and `/public/demo` copy strictly present implemented workflows only: recurring `ScheduleSession` chambers, `ScheduleBlock` unavailable windows, `ScheduleChangeRequest` leave/hour requests with impact previews, and `QueueEntry` consultation/recovery actions. |
| **`D-DEMO-3`** | **Assistant Role & Chamber Assistant Persona** | **APPROVED `floor_assistant`** for hospital/polyclinic floor demonstration **AND** specify a separate **`doctor_assistant`** (*Chamber Assistant*) persona using its exact existing permission catalog in `backend/common/permissions.py`. **Zero** capability expansion for either role. | Public demo exposes **5 selectable staff personas**: `receptionist`, `doctor`, `floor_assistant` (*Floor Assistant — Multi-Chamber*), `doctor_assistant` (*Chamber Assistant — Single Doctor*), and `org_admin` (*Clinic Admin*). Both assisting roles are seeded with authoritative `StaffRoleAssignment` rows (`scope_type='floor'` vs `scope_type='doctor'`) so `common/auth.py::_resolve_principal` resolves their exact scopes without modifying `PERMISSIONS`. |
| **`D-DEMO-4`** | **Operational Session & Rate Limits** | **APPROVED Initial Operational Limits:** `45-min` normal TTL, `90-min` hard ceiling, `5` new sessions/hour/IP, `250` max concurrent active sandboxes *(explicitly framed as an initial operational cap subject to load testing, NOT an unverified capacity claim)*, `60` new sessions/minute globally, `3` resets/10 minutes per session. | Enforced atomically in PostgreSQL via `common/rate_limit.py::hit()` (`INSERT INTO tracking_rate_buckets ... ON CONFLICT DO UPDATE`) using `demo:*` bucket keys plus `SELECT count(*) FROM demo_sessions WHERE status = 'active'` under advisory transaction lock. `reset` refreshes `expires_at = min(now + 45m, hard_expires_at)`, never extending `hard_expires_at`. |

### 1.3 Mandatory Corrections Traceability Matrix (`MC-01` – `MC-08`)

| ID | Mandatory Correction Requirement | Root Defect Found in Proposal V1.0 / Codebase | Verified Resolution in This Plan |
|---|---|---|---|
| **`MC-01`** | **Database Inventory Reconciliation** | Proposal V1.0 §1.4 stated *"31 tables (30 app + `alembic_version`)"* and *"22 Direct `organization_id` tables"* while listing **36** table names inline, and §2.6 cited a *"28-table cleanup"*—stale counts left over from Nov 2026 revision `b2e5c7d91a04` prior to Vertical Slices `VS-03`–`VS-13`. | Line-by-line audit of `backend/common/models.py`, `organization/voice_packs.py`, `organization/announcement_config.py`, all **34** Alembic revisions, and all **8** legacy `.sql` files establishes the exact count: **46 existing tables** (**45** application + `alembic_version`), plus **1** demo-only control table (`demo_sessions` via isolated `DemoBase`) = **47 tables** in `amsdp_public_demo` (**42** tenant-scoped: **38** scrubbed in Phase 1 + **4** purged after 7 days in Phase 2). Full DAG proof in **§2**. |
| **`MC-02`** | **Fictional Doctor Identities & Non-BMDC Identifiers** | Proposal V1.0 §2.5 claimed *"4 Doctors with verified BMDC numbers"*, and `seed_demo.py` used `BMDC-A-41235` with `bmdc_verification_status="verified"`. | All 4 demo doctors use explicitly synthetic identifiers `BMDC-SYNTH-DEMO-01`..`04` (18 chars; passes `BMDC_PATTERN`), `bmdc_verification_status = "unverified"`, `bmdc_verified_at = NULL`, fictional `[DEMO-ONLY / Fictional Profile]` qualification watermarks, and `POST /api/v1/doctors/{id}/verification` is blocked (`403 DEMO_RESTRICTED`). Full spec in **§3.1**. |
| **`MC-03`** | **Clearly Non-Dialable Synthetic Phone Numbers (`010XXXXXXXX`)** | Proposal V1.0 §2.5 used `0170000XXXX` (Grameenphone's allocated `017` prefix). Moreover, `backend/common/phone.py:36` and `frontend/lib/phone.js:18` enforce `^01[3-9]\d{8}$` and currently reject `010XXXXXXXX`. | Standardized 100% of synthetic patient, doctor, staff, and branch numbers to BTRC-unallocated `0100000XXXX` (`010-0000-0101`..`0116`, `010-0000-0201`..`0204`, `010-0000-0301`..`0305`). Scoped `AMSDP_DEMO_MODE=1` validator update in `phone.py` and `phone.js` requires `^010\d{8}$` in the public demo (preventing visitors from entering real `013`–`019` subscriber numbers) while leaving `^01[3-9]\d{8}$` 100% unchanged in dev/staging/prod. Full spec in **§3.2**. |
| **`MC-04`** | **Network Isolation & Experimental Verification** | Required concrete Docker bridge topology, kernel packet-drop proof, and startup fail-stop guards. | Standalone `docker-compose.public-demo.yml` places `demo-db` and all 8 backend microservices exclusively on `demo_backend_internal` (`driver: bridge`, `internal: true`, zero published host ports); only `demo-frontend` bridges `demo_edge_net` (`127.0.0.1:3200:3000`) and `demo_backend_internal`. Startup fail-stop `assert_demo_safe_startup()` + active egress probe in **§5 (WP4)** & **§6 (AC-06)**. |
| **`MC-05`** | **Tenant Isolation Proof** | Required formal proof across session creation, role switching, branch switching, reset, and expiry that cross-tenant access is impossible and non-disclosing (`404`). | Formal invariant proof across all 5 lifecycle transitions + `DenialAuditMiddleware` attribution proof in **§5.2 / §6 (AC-02)**: foreign `session_id`, `org_id`, `branch_id`, `patient_id`, `appointment_id`, and `entry_id` all return byte-identical `404 {"detail": "not found"}` and log `request.denied` solely to the caller's own ephemeral `organization_id`. |
| **`MC-06`** | **Complete Demo-Owned Record Cleanup** | Earlier 28-table cleanup missed 11 `VS-03`–`VS-13` tables and did not reconcile `queue_announcement_deliveries` (`ON DELETE SET NULL`), `tracking_tokens`, `queue_sequences`, and 7-day `audit_events` retention. | Verified **42-table** tenant cleanup (`38` operational tables scrubbed at reset/expiry + `4` audit/husk tables purged at `expires_at + 7 days`), explicitly deleting `queue_announcement_deliveries` before `queue_entries`, `tracking_tokens` and `appointment_symptoms` before `appointments`, and `queue_sequences` before `doctors`. Zero residue verified by SQL row-count assertions (**AC-09**). |
| **`MC-07`** | **Cross-Environment JWT Incompatibility Proof** | Required cryptographic and claim-level proof that demo JWTs fail in dev/staging/prod and vice versa, including re-issued branch-switch tokens. | Dual-layer defense: **(1) Cryptographic:** `AMSDP_JWT_SECRET` (min 32 random bytes, distinct from dev/staging/prod; startup refuses weak/default keys) yields HMAC-SHA256 `InvalidSignatureError` (`401`). **(2) Claim-Domain Gate:** `common/auth.py` enforces `(AMSDP_DEMO_MODE == "1") <==> (payload.get("is_demo") is True and bool(payload.get("demo_session_id")))`, and `identity/main.py::switch_session_branch` preserves `is_demo`, `demo_session_id`, and capped `exp` (**§5.1 / AC-07**). |
| **`MC-08`** | **Abuse Prevention & Hard Server-Side Guardrails** | Proposal V1.0 §1.7 allowed local cash payment rows (`payments` / `payment_refunds`) and needed complete coverage of staff/patient account, onboarding, upload, BMDC verification, and messaging surfaces. | `DemoSandboxGuardMiddleware` (`backend/common/demo_guard.py`) installed on all 8 services blocks `/api/v1/platform/*` (`404`), `POST /api/v1/orgs` (`404`), `POST /api/v1/onboarding/requests` (`403`), `POST/PATCH /api/v1/staff/users*` (`403`), `POST /api/v1/staff/login` (`403`), `POST /api/v1/staff/invitations*` (`403`), `/api/v1/self/*` & `/api/v1/patient-accounts*` (`403`), `POST /api/v1/voice-packs*` (`403`), `POST/DELETE /api/v1/doctors/{id}/photo` (`403`), `POST /api/v1/doctors/{id}/verification` (`403`), `PUT /api/v1/orgs/{id}/notification-config` (`403`), and **all payment/refund writes** `POST /api/v1/appointments/{id}/payments` & `POST /api/v1/payments/{id}/refunds` (`403 DEMO_RESTRICTED`), plus per-session entity quotas (**§5.1 / AC-07 / AC-08**). |

---

## 2. Comprehensive, Reconciled PostgreSQL Schema & Foreign-Key Inventory (`MC-01`)

### 2.1 Forensic Explanation of Earlier Count Discrepancies
An exact line-by-line audit of the repository explains why three conflicting numbers (`31`, `22` vs `36`, and `28`) appeared in Proposal V1.0:

1. **Why "31 tables" and "22 direct `organization_id` tables" appeared:** At Alembic revision `b2e5c7d91a04` (*2026-11-24*, `add_schedule_blocks`), the database contained exactly **30 application tables + 1 `alembic_version` = 31 tables** (22 direct `organization_id` tables + 4 transitive child tables + 4 global tables). Between 2026-11-25 and 2026-12-17, **15 additional application tables** were added across revisions `d3f5a7b91c24` (`queue_displays`, `queue_display_doctors`), `e1b7c4a9d236` (`tracking_rate_buckets`), `d1a4c7e92b38` (`schedule_change_requests`), `b7f3c1a90d24` (`onboarding_requests`, `staff_memberships`), `c4e7a1b93f28` (`staff_invitations`, `staff_role_assignments`, `staff_role_assignment_history`), `c6f2a9d4e7b1` (`patient_accounts`), `d7c1e9f4a2b6` (`platform_support_grants`), `f4b2d8e6a1c9` (`account_verification_challenges`), and `a7c4f1e93b58` (`payments`, `payment_refunds`, `payment_reconciliation_refs`). Proposal V1.0 updated the inline backticked list to all **36** direct `organization_id` tables (`30 + 15 = 45` application tables) without updating the prose headings (`31`, `22`, `28`).
2. **Why ORM model discovery spans three files, not one:** `backend/common/models.py` declares **43** SQLAlchemy models, while `backend/organization/voice_packs.py:73` declares `voice_packs` (**#44**) and `backend/organization/announcement_config.py:84` declares `announcement_platform_config` (**#45**), both migrated by `c4d8e2a91f60`.
3. **Why the 8 `backend/*/migrations/001_create_*.sql` files add zero extra tables:** Inspection of all 8 legacy Sprint 1–2 SQL files (`001_create_organizations.sql`, `001_create_staff_users.sql`, `001_create_doctors.sql`, `001_create_patients.sql`, `001_create_schedules.sql`, `001_create_appointments.sql`, `001_create_queue_entries.sql`, `001_create_audit_events.sql`) confirms they define only 9 early prototype tables (`organizations`, `branches`, `staff_users`, `doctors`, `patients`, `schedules`, `appointments`, `queue_entries`, `audit_events`) using SQLite `TEXT` types and are superseded completely by the **34** Alembic migrations (`5f3fce6757cf` -> single head `c9a4e7b1d6f3`).
4. **Why `demo_sessions` is isolated from production `Base.metadata`:** Per `D-DEMO-2`'s rule against polluting the production schema with demo-only tables, `demo_sessions` is declared on a dedicated `DemoBase` (`backend/common/demo_models.py`) and created only inside `amsdp_public_demo`.

### 2.2 Reconciled Table Count Summary

| Schema Scope | Category | Exact Count | Cleanup Disposition in `amsdp_public_demo` |
|---|---|---:|---|
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. A:** Tenant Root (`organizations`) | **1** | Deactivated in Phase 1 (`expires_at`); deleted in **Phase 2 (`expires_at + 7d`)** |
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. B:** Direct `organization_id NOT NULL` Tables | **32** | **30** deleted in **Phase 1 (`expires_at`)**; **2** (`branches`, `audit_events`) deleted in **Phase 2 (`expires_at + 7d`)** |
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. C:** Direct `organization_id NULLABLE` Tables | **3** | **3** deleted in **Phase 1 (`expires_at`)** (tenant-owned rows only; `voice_packs WHERE organization_id IS NULL` preserved) |
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. D:** Transitive Tenant Child Tables (no `organization_id`) | **5** | **5** deleted in **Phase 1 (`expires_at`)** via parent-ID predicates |
| *Subtotal — Standard Tenant-Bearing Tables* | *Categories A + B + C + D* | ***41*** | *38 Phase 1 + 3 Phase 2 = 41 (100% covered)* |
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. E:** Global / Platform Application Tables | **4** | Rate-limit windows pruned >2h (`login_attempts`, `tracking_rate_buckets`); `platform_audit_events` & `announcement_platform_config` untouched |
| *Subtotal — Standard Application Tables* | *Categories A – E* | ***45*** | *Matches 43 (`common/models.py`) + 2 (`organization/*.py`)* |
| **Standard Schema (`c9a4e7b1d6f3`)** | **Cat. F:** Alembic State (`alembic_version`) | **1** | Untouched (pinned at `c9a4e7b1d6f3`) |
| **TOTAL PRODUCTION / STANDARD TABLES** | **Categories A – F** | **46** | **Production schema untouched (0 tables added)** |
| **Demo Control Plane (`DemoBase`)** | **Cat. G:** Demo Session Registry (`demo_sessions`) | **1** | Marked `expired` in Phase 1; deleted in **Phase 2 (`expires_at + 7d`)** |
| **TOTAL `amsdp_public_demo` TABLES** | **Categories A – G** | **47** | **42 tenant-scoped tables (38 Phase 1 + 4 Phase 2) -> 0 orphaned rows** |

### 2.3 Complete 47-Table Schema & Foreign-Key Inventory

Every Foreign Key defaults to PostgreSQL `ON DELETE NO ACTION` unless explicitly noted in bold (`CASCADE`, `SET NULL`, or `RESTRICT`).

| # | Table Name | Source File & Alembic Rev | Primary Key | `organization_id` | Category | All Outgoing Foreign Keys (`Column -> Target [ON DELETE]`) | Global / Scoped Unique Constraints | Cleanup Phase & Step |
|---:|---|---|---|---|---|---|---|---|
| 1 | `organizations` | `common/models.py:33` (`5f3fce6757cf`, `c6f2a9d4e7b1`, `c9a4e7b1d6f3`) | `id` | **Self PK (`id`)** | **A — Tenant Root** | *(None — DAG Root)* | **GLOBAL:** `UNIQUE(code)` | **Phase 2 — Step 42** |
| 2 | `branches` | `common/models.py:76` (`5f3fce6757cf`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | `uq_branch_org_code(organization_id, code)` | **Phase 2 — Step 41** |
| 3 | `facility_floors` | `common/models.py:162` (`f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` | `uq_floor_branch_code(branch_id, code)` | **Phase 1 — Step 38** |
| 4 | `facility_departments` | `common/models.py:186` (`f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` | `uq_department_branch_code(branch_id, code)` | **Phase 1 — Step 37** |
| 5 | `facility_rooms` | `common/models.py:208` (`f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `floor_id -> facility_floors.id` (null); `department_id -> facility_departments.id` (null) | `uq_room_branch_code(branch_id, code)` | **Phase 1 — Step 34** |
| 6 | `specialties` | `common/models.py:247` (`f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | `uq_specialty_org_code(organization_id, code)` | **Phase 1 — Step 33** |
| 7 | `staff_users` | `common/models.py:270` (`5f3fce6757cf`, `9d8a1f2b3c4d`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `doctor_id -> doctors.id` (null) | **GLOBAL:** `UNIQUE(username)` | **Phase 1 — Step 29** |
| 8 | `staff_doctor_assignments` | `common/models.py:314` (`f8a1b2c3d4e5`) | `id` | `NOT NULL` | **B — Direct Tenant** | `staff_user_id -> staff_users.id`; `doctor_id -> doctors.id`; `organization_id -> organizations.id` | `uq_staff_doctor_assignment(staff_user_id, doctor_id)` | **Phase 1 — Step 28** |
| 9 | `staff_capability_grants` | `common/models.py:362` (`a9c4e1f7b2d8`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `staff_user_id -> staff_users.id`; `branch_id -> branches.id` (null) | `uq_staff_capability_grant`, `uq_staff_capability_grant_orgwide` | **Phase 1 — Step 27** |
| 10 | `staff_memberships` | `common/models.py:416` (`b7f3c1a90d24`) | `id` | `NOT NULL` | **B — Direct Tenant** | `staff_user_id -> staff_users.id`; `organization_id -> organizations.id`; `branch_id -> branches.id` (null) | `uq_staff_membership_person_org`; partial `uq_staff_managed_membership(staff_user_id)` | **Phase 1 — Step 26** |
| 11 | `staff_invitations` | `common/models.py:469` (`c4e7a1b93f28`, `d5b9e3f1a742`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `floor_id -> facility_floors.id` (null); `doctor_id -> doctors.id` (null); `accepted_staff_user_id -> staff_users.id` (null) | **GLOBAL:** `UNIQUE(token_hash)`; `uq_staff_invitation_org_username` | **Phase 1 — Step 25** |
| 12 | `staff_role_assignments` | `common/models.py:540` (`c4e7a1b93f28`, `d5b9e3f1a742`) | `id` | `NOT NULL` | **B — Direct Tenant** | `staff_user_id -> staff_users.id`; `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `doctor_id -> doctors.id` (null); `floor_id -> facility_floors.id` (null) | Partial `uq_staff_one_operational_role(staff_user_id, organization_id)` | **Phase 1 — Step 24** |
| 13 | `staff_role_assignment_history` | `common/models.py:597` (`c4e7a1b93f28`) | `id` | `NOT NULL` | **B — Direct Tenant** | `assignment_id -> staff_role_assignments.id`; `staff_user_id -> staff_users.id`; `organization_id -> organizations.id`; `branch_id -> branches.id` (null) | *(None)* | **Phase 1 — Step 9** |
| 14 | `doctors` | `common/models.py:666` (`5f3fce6757cf`, `f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | *(App-enforced org mobile & BMDC uniqueness)* | **Phase 1 — Step 32** |
| 15 | `patients` | `common/models.py:766` (`5f3fce6757cf`, `3c8e5d0a9b2f`, `c6f2a9d4e7b1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | `uq_patients_org_id(organization_id, id)` | **Phase 1 — Step 18** |
| 16 | `patient_accounts` | `common/models.py:810` (`c6f2a9d4e7b1`, `b8e1f4a2c7d9`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `(organization_id, patient_id) -> patients(organization_id, id)` **`[ON DELETE RESTRICT]`** (null) | `uq_patient_accounts_identifier`; partial `uq_patient_accounts_patient` | **Phase 1 — Step 17** |
| 17 | `schedules` | `common/models.py:878` (`5f3fce6757cf`) | `id` | `NOT NULL` | **B — Direct Tenant** | `doctor_id -> doctors.id`; `organization_id -> organizations.id`; `branch_id -> branches.id` | *(None)* | **Phase 1 — Step 21** |
| 18 | `schedule_sessions` | `common/models.py:922` (`f7d2b4c6e8a1`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `schedule_id -> schedules.id`; `doctor_id -> doctors.id`; `floor_id -> facility_floors.id` (null); `department_id -> facility_departments.id` (null); `room_id -> facility_rooms.id` (null) | `uq_session_schedule_slot`; partial `uq_session_room_start`, `uq_session_doctor_start` | **Phase 1 — Step 20** |
| 19 | `schedule_blocks` | `common/models.py:1000` (`b2e5c7d91a04`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `schedule_id -> schedules.id`; `doctor_id -> doctors.id` | *(None)* | **Phase 1 — Step 16** |
| 20 | `schedule_change_requests` | `common/models.py:1084` (`d1a4c7e92b38`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `schedule_id -> schedules.id`; `doctor_id -> doctors.id`; `applied_block_id -> schedule_blocks.id` (null) | Partial `uq_request_pending_duplicate` | **Phase 1 — Step 14** |
| 21 | `appointments` | `common/models.py:1146` (`5f3fce6757cf`, `f7d2b4c6e8a1`, `b3d7e91f6a24`, `a9c4e1f7b2d8`, `b8e4c1a7d930`, `a3f7c1d9e5b2`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `patient_id -> patients.id`; `doctor_id -> doctors.id`; `session_id -> schedule_sessions.id` (null); `schedule_id -> schedules.id` (null); `floor_id -> facility_floors.id` (null); `department_id -> facility_departments.id` (null); `room_id -> facility_rooms.id` (null) | *(Seat uniqueness via `slot_allocations`)* | **Phase 1 — Step 15** |
| 22 | `slot_allocations` | `common/models.py:1265` (`a9c4e1f7b2d8`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `doctor_id -> doctors.id`; `appointment_id -> appointments.id` **`[ON DELETE CASCADE]`** | `uq_slot_allocation_seat(doctor_id, appointment_date, slot_key, seat_number)`; `uq_slot_allocation_appointment(appointment_id)` | **Phase 1 — Step 6** |
| 23 | `symptom_catalog` | `common/models.py:1322` (`b3d7e91f6a24`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | `uq_symptom_org_code(organization_id, code)` | **Phase 1 — Step 19** |
| 24 | `appointment_symptoms` | `common/models.py:1384` (`b3d7e91f6a24`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `appointment_id -> appointments.id`; `symptom_id -> symptom_catalog.id` (null) | Partial `uq_appt_symptom_catalogue`, `uq_appt_symptom_text` | **Phase 1 — Step 5** |
| 25 | `queue_entries` | `common/models.py:1426` (`5f3fce6757cf`, `f2c8d1a4b907`, `e9b4c2f7a1d3`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `doctor_id -> doctors.id`; `patient_id -> patients.id`; `appointment_id -> appointments.id` (null) | Partial `uq_queue_active_appointment(organization_id, appointment_id)` | **Phase 1 — Step 12** |
| 26 | `queue_announcement_deliveries` | `common/models.py:1566` (`a7c3f19d2b64`, `c9a2f4b8d1e7`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `queue_entry_id -> queue_entries.id` **`[ON DELETE SET NULL]`** (null) | **GLOBAL:** `UNIQUE(call_event_id)` | **Phase 1 — Step 3** |
| 27 | `queue_displays` | `common/models.py:1639` (`d3f5a7b91c24`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id`; `department_id -> facility_departments.id` (null); `room_id -> facility_rooms.id` (null); `created_by -> staff_users.id` (null) | `uq_display_branch_code(branch_id, code)` | **Phase 1 — Step 22** |
| 28 | `audit_events` | `common/models.py:1767` (`5f3fce6757cf`, `c7d3601e2486`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null) | *(None)* | **Phase 2 — Step 39** (`>7d` expired) |
| 29 | `platform_support_grants` | `common/models.py:1843` (`d7c1e9f4a2b6`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id` | *(None)* | **Phase 1 — Step 35** |
| 30 | `payments` | `common/models.py:1974` (`a7c4f1e93b58`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `appointment_id -> appointments.id`; `patient_id -> patients.id` (null) | **GLOBAL:** `UNIQUE(receipt_number)`; `uq_payment_org_idempotency` | **Phase 1 — Step 11** |
| 31 | `payment_refunds` | `common/models.py:2016` (`a7c4f1e93b58`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `payment_id -> payments.id` | `uq_refund_org_idempotency` | **Phase 1 — Step 2** |
| 32 | `payment_reconciliation_refs` | `common/models.py:2054` (`a7c4f1e93b58`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `payment_id -> payments.id` | **GLOBAL:** `uq_reconciliation_provider_reference(provider, provider_reference)` | **Phase 1 — Step 1** |
| 33 | `notifications` | `common/models.py:2100` (`b7c1e4d90a52`) | `id` | `NOT NULL` | **B — Direct Tenant** | `organization_id -> organizations.id`; `branch_id -> branches.id` (null); `appointment_id -> appointments.id` (null); `patient_id -> patients.id` (null) | **GLOBAL:** `uq_notification_dedup_key(dedup_key)` | **Phase 1 — Step 7** |
| 34 | `onboarding_requests` | `common/models.py:113` (`b7f3c1a90d24`) | `id` | `NULLABLE` | **C — Nullable Org** | `organization_id -> organizations.id` (null); `first_branch_id -> branches.id` (null); `admin_staff_user_id -> staff_users.id` (null) | **GLOBAL:** `uq_onboarding_idempotency_key(idempotency_key)` | **Phase 1 — Step 23** |
| 35 | `account_verification_challenges` | `common/models.py:1907` (`f4b2d8e6a1c9`) | `id` | `NULLABLE` | **C — Nullable Org** | `staff_user_id -> staff_users.id` (null); `patient_account_id -> patient_accounts.id` (null); `organization_id -> organizations.id` (null) | Partial `uq_challenge_live_owner` | **Phase 1 — Step 10** |
| 36 | `voice_packs` | `organization/voice_packs.py:73` (`c4d8e2a91f60`) | `id` | `NULLABLE` | **C — Dual Scope** | `organization_id -> organizations.id` (null = platform; non-null = tenant) | `voice_packs_scope_language_voice_version_key` | **Phase 1 — Step 36** (`org_id = :org` only) |
| 37 | `doctor_specialties` | `common/models.py:709` (`f7d2b4c6e8a1`) | `id` | *(None)* | **D — Transitive** | `doctor_id -> doctors.id`; `specialty_id -> specialties.id` | `uq_doctor_specialty(doctor_id, specialty_id)` | **Phase 1 — Step 31** |
| 38 | `doctor_branches` | `common/models.py:734` (`5f3fce6757cf`, `f7d2b4c6e8a1`) | `id` | *(None)* | **D — Transitive** | `doctor_id -> doctors.id`; `branch_id -> branches.id`; `room_id -> facility_rooms.id` (null) | `uq_doctor_branch(doctor_id, branch_id)`; partial `uq_doctor_one_primary(doctor_id)` | **Phase 1 — Step 30** |
| 39 | `queue_sequences` | `common/models.py:1496` (`ccf34da72c1b`) | `(doctor_id, date)` | *(None)* | **D — Transitive** | `doctor_id -> doctors.id` | Composite PK `(doctor_id, date)` | **Phase 1 — Step 13** |
| 40 | `queue_display_doctors` | `common/models.py:1688` (`d3f5a7b91c24`) | `(display_id, doctor_id)` | *(None)* | **D — Transitive** | `display_id -> queue_displays.id`; `doctor_id -> doctors.id` | Composite PK `(display_id, doctor_id)` | **Phase 1 — Step 8** |
| 41 | `tracking_tokens` | `common/models.py:1714` (`a1f2b3c4d5e6`, `e6c1a9b3d5f8`) | `id` | *(None)* | **D — Transitive** | `appointment_id -> appointments.id` | **GLOBAL:** `UNIQUE(appointment_id)`, `tracking_tokens_token_hash_key(token_hash)` | **Phase 1 — Step 4** |
| 42 | `login_attempts` | `common/models.py:644` (`d4b2c8e1f7a3`) | `id` | *(None)* | **E — Global Platform** | *(None)* | *(None)* | Operational prune (`>2h`) |
| 43 | `tracking_rate_buckets` | `common/models.py:1758` (`e1b7c4a9d236`) | `bucket` | *(None)* | **E — Global Platform** | *(None)* | PK `bucket` | Operational prune (`>2h`) |
| 44 | `platform_audit_events` | `common/models.py:1807` (`f8a2b3c4d5e6`) | `id` | *(None)* | **E — Global Platform** | *(None)* | *(None)* | Preserved (empty in demo) |
| 45 | `announcement_platform_config` | `organization/announcement_config.py:84` (`c4d8e2a91f60`) | `id` | *(None)* | **E — Global Platform** | *(None)* | Singleton PK `id = 'platform'` | Preserved |
| 46 | `alembic_version` | Alembic runtime | `version_num` | *(None)* | **F — Migration Meta** | *(None)* | PK `version_num` (`c9a4e7b1d6f3`) | Preserved |
| 47 | `demo_sessions` | `common/demo_models.py` (**NEW — `DemoBase`**) | `id` | `NOT NULL` | **G — Demo Control** | `organization_id -> organizations.id` | **GLOBAL:** `UNIQUE(organization_id)` | **Phase 2 — Step 40** (`>7d` expired) |

### 2.4 Foreign-Key DAG Proof & Exact Topologically Sorted Deletion Sequence
Across all **42** tenant-bearing tables in `amsdp_public_demo` (`#1–#41` + `#47`), there are **80** foreign-key edges `(Child -> Parent)`. Inspection confirms the graph is a **strict Directed Acyclic Graph (DAG)** with zero cycles (`staff_users.doctor_id -> doctors.id` is one-way; `queue_displays.created_by -> staff_users.id` is one-way; `schedule_change_requests.applied_block_id -> schedule_blocks.id` is one-way; `patient_accounts -> patients` is one-way).

Every step `s` in the deletion sequence below satisfies the strict topological invariant:
$$\forall (u \to v) \in E_{\text{FK}}:\quad \text{Step}(u) < \text{Step}(v)$$

```
[Tier 1: Steps 1–10]  payment_reconciliation_refs(1), payment_refunds(2),
                      queue_announcement_deliveries(3), tracking_tokens(4),
                      appointment_symptoms(5), slot_allocations(6), notifications(7),
                      queue_display_doctors(8), staff_role_assignment_history(9),
                      account_verification_challenges(10)
                              │
                              ▼
[Tier 2: Steps 11–14] payments(11), queue_entries(12), queue_sequences(13),
                      schedule_change_requests(14)
                              │
                              ▼
[Tier 3: Steps 15–17] appointments(15), schedule_blocks(16), patient_accounts(17)
                              │
                              ▼
[Tier 4: Steps 18–20] patients(18), symptom_catalog(19), schedule_sessions(20)
                              │
                              ▼
[Tier 5: Steps 21–28] schedules(21), queue_displays(22), onboarding_requests(23),
                      staff_role_assignments(24), staff_invitations(25),
                      staff_memberships(26), staff_capability_grants(27),
                      staff_doctor_assignments(28)
                              │
                              ▼
[Tier 6: Steps 29–31] staff_users(29), doctor_branches(30), doctor_specialties(31)
                              │
                              ▼
[Tier 7: Steps 32–36] doctors(32), specialties(33), facility_rooms(34),
                      platform_support_grants(35), voice_packs[org_id=:org](36)
                              │
                              ▼
[Tier 8: Steps 37–38] facility_departments(37), facility_floors(38)
══════════════ PHASE 1 BOUNDARY (Immediate on Reset / Session Expiry) ══════════════
  * Retained for 7 days post-expiry per D-DEMO-1: audit_events, demo_sessions,
    branches (status='inactive'), organizations (status='inactive').
══════════════ PHASE 2 BOUNDARY (Purged at expires_at + 7 Days) ════════════════════
[Tier 9: Steps 39–40] audit_events(39), demo_sessions(40)
                              │
                              ▼
[Tier 10: Step 41]    branches(41)
                              │
                              ▼
[Tier 11: Step 42]    organizations(42)  ──► ZERO RESIDUE ACROSS ALL 42 TABLES
```

**Critical FK Nuances Solved by This Exact Ordering:**
1. **`queue_announcement_deliveries` (Step 3) before `queue_entries` (Step 12):** Because migration `c9a2f4b8d1e7` changed `queue_entry_id` to `ON DELETE SET NULL`, deleting `queue_entries` first would silently leave orphaned `queue_announcement_deliveries` rows holding `organization_id = :org_id` (which would later crash `organizations` deletion in Phase 2!). Explicitly deleting `queue_announcement_deliveries` at Step 3 prevents any surviving row.
2. **`tracking_tokens` (Step 4) & `appointment_symptoms` (Step 5) before `appointments` (Step 15):** Neither table carries `ON DELETE CASCADE`; deleting `appointments` first raises `ForeignKeyViolation`.
3. **`account_verification_challenges` (Step 10) before `patient_accounts` (Step 17) AND `staff_users` (Step 29):** Because `organization_id` is nullable on `account_verification_challenges`, Step 10 filters by `organization_id = :org_id OR staff_user_id IN :staff_ids OR patient_account_id IN :patient_account_ids`.
4. **`patient_accounts` (Step 17) before `patients` (Step 18):** Satisfies `fk_patient_accounts_org_patient ON DELETE RESTRICT`.
5. **`queue_displays` (Step 22) & `onboarding_requests` (Step 23) before `staff_users` (Step 29):** Satisfies `queue_displays.created_by -> staff_users.id` and `onboarding_requests.admin_staff_user_id -> staff_users.id`.
6. **`staff_users` (Step 29) before `doctors` (Step 32):** Satisfies `fk_staff_users_doctor` (`staff_users.doctor_id -> doctors.id`).
7. **`audit_events` (Step 39) & `demo_sessions` (Step 40) before `branches` (Step 41) & `organizations` (Step 42):** Preserves full FK referential integrity (`audit_events.organization_id`, `audit_events.branch_id`, `demo_sessions.organization_id`) throughout the 7-day `D-DEMO-1` retention window and cleanly removes the tenant husk once `now >= expires_at + INTERVAL '7 days'`.

---

## 3. Fictional Demo Identities & Non-Dialable Number Standards (`MC-02`, `MC-03`)

### 3.1 Fictional Clinic & Synthetic Doctor Identity Standard (`MC-02`)
To guarantee zero confusion with real healthcare facilities or registered Bangladeshi physicians:

1. **Synthetic Organization & Branches:**
   - **Organization Name:** `Shapla Demo Clinic & Chamber Center [SYNTHETIC SANDBOX]` (`code = "DEMO-<SID8>"`, `id = "demo-sess-<12hex>"`, `timezone = "Asia/Dhaka"`, `locale = "bn"`, `patient_self_service_enabled = False`, `staff_auth_policy = "password"`, `patient_auth_policy = "password"`).
   - **Branch 1 (Primary):** `Gulshan Demo Main Branch` (`code = "GULSHAN"`, `phone = "01000000001"`), with 2 floors (`Ground Floor — General OPD`, `1st Floor — Specialist Chambers`), 2 departments (`Internal Medicine`, `Cardiology & Pediatrics`), and 4 consultation rooms (`Chamber 101`, `Chamber 102`, `Chamber 201`, `Chamber 202`).
   - **Branch 2 (Secondary Evening Chamber):** `Dhanmondi Demo Evening Branch` (`code = "DHANMONDI"`, `phone = "01000000002"`), with 1 floor (`2nd Floor — Evening Suites`), 1 department (`Evening Consultation`), and 2 rooms (`Chamber D-201`, `Chamber D-202`).
2. **Fictional Doctor Profiles & Non-BMDC Identifiers:**
   - **Format Verification against `backend/doctor/verification.py:45`:** `BMDC_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9-]*[A-Z0-9]$")` (`3 <= len <= 30`, at least one digit, no `--`). Each synthetic identifier `BMDC-SYNTH-DEMO-01`..`04` is exactly **18 characters**, uppercase alphanumeric + single hyphens, and passes `normalize_bmdc_number()` with zero code relaxation.
   - **Unverified Status Enforcement:** Every synthetic doctor is seeded with `bmdc_verification_status = "unverified"` and `bmdc_verified_at = None`. Organization `registration_policy` is seeded as `{"bmdc_required": True, "bmdc_verification_required": False}`, allowing active scheduling while **never** claiming `"verified"` BMDC status (`doctor/profile.py:313-321`). `POST /api/v1/doctors/{id}/verification` is blocked by `DemoSandboxGuardMiddleware` (`403 DEMO_RESTRICTED`).

| Slot | Fictional Doctor Name | Registration Identifier | `bmdc_verification_status` | Fictional Qualification Watermark | Assigned Branches & Chambers | Synthetic Mobile |
|---|---|---|---|---|---|---|
| `D1` | `Dr. Kamal Hossain (Demo)` | `BMDC-SYNTH-DEMO-01` | `unverified` | `MBBS, FCPS (Medicine) — [DEMO-ONLY / Fictional Profile]` | **Primary:** Gulshan `Chamber 201` (Floor 1)<br>**Secondary:** Dhanmondi `Chamber D-201` (Evening) | `01000000201` |
| `D2` | `Dr. Nusrat Jahan (Demo)` | `BMDC-SYNTH-DEMO-02` | `unverified` | `MBBS, MD (Cardiology) — [DEMO-ONLY / Fictional Profile]` | **Primary:** Gulshan `Chamber 202` (Floor 1) | `01000000202` |
| `D3` | `Dr. Farhana Rahman (Demo)` | `BMDC-SYNTH-DEMO-03` | `unverified` | `MBBS, DCH (Pediatrics) — [DEMO-ONLY / Fictional Profile]` | **Primary:** Gulshan `Chamber 101` (Ground Floor) | `01000000203` |
| `D4` | `Dr. Tariqul Alam (Demo)` | `BMDC-SYNTH-DEMO-04` | `unverified` | `MBBS, MS (Orthopedics) — [DEMO-ONLY / Fictional Profile]` | **Primary:** Gulshan `Chamber 102` (Ground Floor)<br>**Secondary:** Dhanmondi `Chamber D-202` (Evening) | `01000000204` |

### 3.2 Non-Dialable Synthetic Phone Number Standard (`010XXXXXXXX`) (`MC-03`)
In Bangladesh, BTRC allocates `013`, `014`, `015`, `016`, `017`, `018`, and `019` to mobile network operators; the `010` 11-digit range (`010XXXXXXXX`) is **unallocated and non-routable on PSTN/PLMN mobile gateways**.

1. **Reserved Synthetic Number Blocks (per Ephemeral Tenant):**
   - **Branches:** `01000000001` – `01000000002` (`010-0000-0001`..`0002`)
   - **Synthetic Patients (16 seeded):** `01000000101` – `01000000116` (`010-0000-0101`..`0116`, spanning adult male/female, pediatric, and senior Bangladeshi fictional names)
   - **Visitor Interactive Patient Creation Range:** `01000000117` – `01000009999` (Receptionist registration UI provides a 1-click **"Fill Demo Phone (`010000001xx`)"** helper chip)
   - **Synthetic Doctors (4 seeded):** `01000000201` – `01000000204` (`010-0000-0201`..`0204`)
   - **Synthetic Staff Personas (5 seeded):** `01000000301` – `01000000305` (`010-0000-0301`..`0305`)
2. **Code-Verified Validator Synchronization (`backend/common/phone.py` & `frontend/lib/phone.js`):**
   - Currently, `backend/common/phone.py:36` (`_BD_MOBILE = re.compile(r"^01[3-9]\d{8}$")`) and `frontend/lib/phone.js:18` (`const BD_MOBILE = /^01[3-9]\d{8}$/`) reject `010XXXXXXXX`.
   - **Strict Dual-Mode Rule:**
     - When `AMSDP_DEMO_MODE != "1"` (dev, test, staging, production): `_BD_MOBILE = ^01[3-9]\d{8}$` remains **100% unchanged** (`010XXXXXXXX` is rejected).
     - When `AMSDP_DEMO_MODE == "1"` (`amsdp_public_demo` only): `normalize_bd_mobile()` and `frontend/lib/phone.js` enforce **`_DEMO_SYNTHETIC_MOBILE = ^010\d{8}$` ONLY**—meaning **(a)** all `010-0000-XXXX` / `+880100000XXXX` synthetic numbers normalize cleanly to `0100000XXXX`, **and (b)** if an anonymous internet visitor attempts to type a real person's `013`–`019` subscriber mobile number into the public sandbox, both the browser form and the server (`patient/main.py` + `doctor/profile.py`) reject it with `422`: *"Public Demo accepts non-dialable synthetic 010XXXXXXXX numbers only (e.g. 01000000150) so real mobile numbers are never stored."*

---

## 4. Role Personas Specification (`D-DEMO-3` Assessment & 5-Persona Design)

### 4.1 Architectural Assessment: `floor_assistant` vs. `doctor_assistant` (*Chamber Assistant*)
In the Bangladeshi healthcare market, AMSDP serves two structurally distinct outpatient segments:
1. **Multi-Chamber Polyclinics, Diagnostic Centers & Hospitals** — where one corridor/floor attendant (*Floor Assistant*, `floor_assistant`) coordinates patient flow across multiple adjacent consultation rooms on a floor.
2. **Independent Specialist Chambers & Doctor-Led Practices** — where a physician employs a dedicated *Chamber Assistant* (`doctor_assistant`) who sits outside a single doctor's room checking in arriving patients and recovering missed turns, **without** authority to reorder the queue, enqueue unbooked walk-ins, or view neighbouring doctors' patients.

**Code-Verified Findings from `backend/common/permissions.py:288-308` & `backend/common/auth.py:154-265`:**
- **Finding 1 — Mandatory `StaffRoleAssignment` Seeding:** `common/role_resolution.py:167` returns `floor_id = None` and `doctor_id = None` whenever a `StaffUser` relies on the `staff_record` fallback (`no staff_role_assignments rows`). In `common/auth.py:250-254`, `floor_assistant` calls `_floor_doctor_ids(session, organization_id, branch_id, floor_id)`, which **returns `[]` (fails closed!) when `floor_id is None`**. Therefore, `demo_cloner.py` **must** seed active `StaffRoleAssignment` (`occupies_slot = True`, `status = 'active'`), `StaffMembership`, and `StaffRoleAssignmentHistory` rows for **both** `floor_assistant` (`scope_type = 'floor'`, `floor_id = floor_1`) and `doctor_assistant` (`scope_type = 'doctor'`, `floor_id = floor_1`, `doctor_id = D1`), plus `StaffDoctorAssignment` for `D1`.
- **Finding 2 — Exact Capability Differential (Zero Matrix Changes):**
  - `floor_assistant` holds **14** exact entries: `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `branch.read`, `doctor.read`, `schedule.read`, `appointment.read`, `appointment.check_in`, `appointment.create_unscheduled`, `queue.view`, `queue.reorder`, `queue.checkin`, `queue.recover`. Note: because neither assisting role holds `appointment.create`, `POST /api/v1/appointments` and `POST /api/v1/appointments/walk-in` remain gated to `receptionist` / `doctor` / admins (`appointment/main.py:1125, 2183`); `floor_assistant`'s live operational powers over `doctor_assistant` are **(a) dynamic multi-doctor floor scope** (`D1` + `D2` on Floor 1, while Ground Floor `D3` + `D4` return `404`), **(b) queue reordering (`POST /api/v1/queue/reorder` via `queue.reorder`)**, and **(c) direct walk-in queue entry (`POST /api/v1/queue/enqueue` via `queue.checkin`)**.
  - `doctor_assistant` holds **11** exact entries: `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `branch.read`, `doctor.read`, `schedule.read`, `appointment.read`, `appointment.check_in`, `queue.view`, `queue.recover`. Confined strictly to **`Dr. Kamal Hossain (Demo)` (`D1`)**: reading `Dr. Nusrat Jahan (Demo)` (`D2`) on the **exact same 1st Floor** returns non-disclosing `404`! Checking in `D1`'s booked appointments (`POST /api/v1/appointments/{id}/check-in` & `POST /api/v1/queue/check-in`, both gated on `appointment.check_in`) and recovering `D1`'s skipped tokens to `end_of_queue` (`POST /api/v1/queue/{id}/recover`, gated on `queue.recover`) work natively, while `target_position` override (`queue.reposition`), `POST /api/v1/queue/reorder` (`queue.reorder`), and `POST /api/v1/queue/enqueue` (`queue.checkin`) are refused with `403`.

### 4.2 Complete 5-Persona Demo Specification Matrix

| Persona Key (`demo_role`) | UI Display Label (EN / BN) | Seeded Ephemeral `StaffUser` | Authoritative Scope (`common/auth.py`) | Landing Route | Verified Working Workflows in Demo | Verified Server-Side Denials (`403` / `404`) |
|---|---|---|---|---|---|---|
| **`receptionist`** | **Front-Desk Receptionist**<br>*(ফ্রন্ট-ডেস্ক রিসেপশনিস্ট)* | `Rina Akter (Demo)`<br>`rec.<sid>` · `01000000301` | `role='receptionist'`, `branch_id=Gulshan`, `doctor_scope=None` | `/appointments` | Register patient (`BanglaNameSense` + `010` helper), symptom picker, book slot, walk-in intake, check-in, print QR slip, call/reorder/priority/skip/recover/reposition queue, create `ScheduleSession`. | Dhanmondi branch writes (`404`), `org.manage` (`403`), `schedule.manage` blocks (`403`), `audit.read` (`403`), payments (`403 DEMO_RESTRICTED`). |
| **`doctor`** | **Consultant Doctor**<br>*(কনসালট্যান্ট ডাক্তার)* | `Dr. Kamal Hossain (Demo)`<br>`doc.<sid>` · `01000000302` | `role='doctor'`, `branch_id=Gulshan` (switchable to `Dhanmondi`), `assigned_doctor_ids=[D1]` | `/queue` | View own worklist & linked patients, start consultation (revokes PQT live!), complete consultation, recover & reposition own skipped patients, switch session branch (`Gulshan <-> Dhanmondi`), file `ScheduleChangeRequest` (`schedule.request`). *(No unimplemented session Start/Break/Delay/Close UI per `D-DEMO-2`.)* | Reading `D2`/`D3`/`D4` patients, appointments, or queues (`404`); cancelling/rescheduling appointments (`403`); approving own leave request (`403`). |
| **`floor_assistant`** | **Floor Assistant (Polyclinic)**<br>*(ফ্লোর অ্যাসিস্ট্যান্ট)* | `Tanvir Hasan (Demo)`<br>`flr.<sid>` · `01000000303` | `role='floor_assistant'`, `branch_id=Gulshan`, `floor_id=Floor 1`, `assigned_doctor_ids=[D1, D2]` | `/queue` | View schedules, appointments & live queues across **both Floor 1 chambers (`D1` & `D2`)**, check in booked patients, enqueue floor walk-ins (`queue.checkin`), reorder waiting queue (`queue.reorder`), recover skipped tokens to `end_of_queue` (`queue.recover`). | Ground Floor doctors `D3`/`D4` (`404`), Dhanmondi (`404`), `patient.create` (`403`), `appointment.create`/`modify` (`403`), `queue.consult` (`403`), `queue.reposition` override (`403`). |
| **`doctor_assistant`** | **Chamber Assistant (Single Doctor)**<br>*(চেম্বার অ্যাসিস্ট্যান্ট)* | `Sadia Islam (Demo)`<br>`cha.<sid>` · `01000000304` | `role='doctor_assistant'`, `branch_id=Gulshan`, `floor_id=Floor 1`, `assigned_doctor_ids=[D1]` | `/queue` | Dedicated chamber workflow for **`Dr. Kamal Hossain (Demo)` (`D1`) only**: view `D1`'s schedule, linked patients, and appointments; check in arriving `D1` patients (`appointment.check_in`); monitor `D1`'s live queue; recover `D1`'s missed-turn (`skipped`) patient to `end_of_queue` (`queue.recover`). | Same-floor neighbour `D2` (`404`), `queue.reorder` (`403`), standalone `queue/enqueue` (`403`), `target_position` recovery (`403`), `queue.consult` (`403`), `patient.create` (`403`). |
| **`org_admin`** | **Clinic Administrator**<br>*(ক্লিনিক অ্যাডমিনিস্ট্রেটর)* | `Mahmudul Karim (Demo)`<br>`adm.<sid>` · `01000000305` | `role='org_admin'`, `branch_id=None` (`is_organization_wide=True`), `doctor_scope=None` | `/dashboard` | Multi-branch analytics & reports (`Gulshan` + `Dhanmondi`), publish `Schedule` & `ScheduleSession`, create/cancel `ScheduleBlock` breaks (`D-DEMO-2`), approve/reject `ScheduleChangeRequest` with impact preview, configure `QueueDisplay` boards & walk-in policy, inspect tenant `AuditEvent` trail. | `/api/v1/platform/*` (`404`), `POST /api/v1/orgs` (`404`), staff/invitation creation (`403 DEMO_RESTRICTED`), voice-pack/photo uploads (`403 DEMO_RESTRICTED`), payments (`403 DEMO_RESTRICTED`). |

**Companion Unauthenticated Read-Only Surfaces (Pre-Linked per Session):**
- **Waiting-Room TV Display (`DQDS`):** `/queue-display/DEMO-<SID8>/GULSHAN?display=floor1-main` (English) and `?display=cardio-bn` (Bangla) — zero PII, 10-second `ETag` poll.
- **Patient Mobile Queue Tracker (`PQT`):** `/track/<raw_43char_token>` — pre-issued for a `waiting` appointment in `D1`'s queue so visitors can watch live position updates and instant `404` revocation the moment `Dr. Kamal` clicks **Start Consultation**.

---

## 5. Work Packages Breakdown (`DEMO-WP1` through `DEMO-WP5`)

> **Container-Layout Invariant (Mandatory across all WPs):** Every backend `Dockerfile` copies only `<service>/` into `/app` and `common/` into `/app/common/` (`backend/identity/Dockerfile:5-6`). Therefore:
> 1. Shared demo modules (`demo_models.py`, `demo_guard.py`) **must** live in `backend/common/` and never import from `seed/` or sibling service directories.
> 2. Service-local modules in `backend/identity/` (`demo_cloner.py`, `demo_controller.py`, `demo_cleanup.py`) **must** use dual relative/top-level imports (`try: from .demo_cloner import ... except ImportError: from demo_cloner import ...`) so both `pytest` (`identity.main`) and container runtime (`uvicorn main:app`) succeed identically.

---

### `DEMO-WP1`: Demo Control Schema, Startup Safety, JWT Domain Isolation, Phone Standard & Guardrail Middleware

#### Exact Files Touched / Created
1. **`backend/common/demo_models.py` *(CREATE)*** — Isolated `DemoBase = declarative_base()` defining `DemoSession` (`__tablename__ = "demo_sessions"`):
   - Columns: `id` (`String(32)`, PK, `"dsess-" + 12 hex`), `organization_id` (`String`, `NOT NULL`, `UNIQUE`, `ForeignKey("organizations.id")` validated at DB level), `status` (`String(20)`, `NOT NULL`, `'active' | 'expired'`), `ip_hash` (`String(64)`, `NOT NULL` — HMAC-SHA256 of client IP + `AMSDP_DEMO_IP_PEPPER`, never raw IP), `persona_users` (`JSON`, `NOT NULL` — map `{role: staff_user_id}` for the 5 personas), `primary_branch_id` (`String`, `NOT NULL`), `secondary_branch_id` (`String`, `NOT NULL`), `primary_doctor_id` (`String`, `NOT NULL`), `sample_dqds_path` (`String(200)`, `NOT NULL`), `sample_pqt_path` (`String(200)`, `NOT NULL`), `reset_count` (`Integer`, `NOT NULL`, default `0`), `created_at` (`DateTime(timezone=True)`, `NOT NULL`), `expires_at` (`DateTime(timezone=True)`, `NOT NULL` — `created_at + 45m`), `hard_expires_at` (`DateTime(timezone=True)`, `NOT NULL` — `created_at + 90m`), `expired_at` (`DateTime(timezone=True)`, nullable), `operational_purged_at` (`DateTime(timezone=True)`, nullable).
   - Indexes: `idx_demo_sessions_status_expires(status, expires_at)`, `idx_demo_sessions_expired_purge(status, expires_at)` for Phase 1 & Phase 2 sweeps.
   - `ensure_demo_schema(engine)`: Executes raw DDL `CREATE TABLE IF NOT EXISTS demo_sessions (...)` + `CREATE INDEX IF NOT EXISTS ...` **only** after `assert_demo_safe_startup(engine)` succeeds. Because `DemoBase` is separate from `common.database.Base`, `alembic/env.py` and production schemas remain **100% untouched**.
2. **`backend/common/demo_guard.py` *(CREATE)*** — Three defense-in-depth primitives:
   - **`assert_demo_safe_startup(engine)`:** Runs at ASGI startup across all 8 services whenever `AMSDP_DEMO_MODE == "1"`. Fails fast (`RuntimeError`, halting container boot) if:
     1. `AMSDP_ENV == "production"` or `AMSDP_DATABASE_URL` points to any `RESERVED_DATABASES` (`amsdp`, `amsdp_demo`, `postgres`, `template0`, `template1`);
     2. In-connection `SELECT current_database()` does **not** equal `"amsdp_public_demo"`;
     3. `AMSDP_JWT_SECRET` is unset, `< 32` chars, or equals `"dev-synthetic-key-replace-in-prod"`;
     4. `AMSDP_TRACKING_PEPPER` or `AMSDP_DEMO_IP_PEPPER` is unset or `< 32` chars;
     5. `AMSDP_NOTIFICATION_PROVIDERS != "mock"` or `AMSDP_VERIFICATION_CHANNEL != "disabled"`.
   - **`DemoSandboxGuardMiddleware`:** Pure ASGI middleware installed via `install_demo_guard(app, service_name)` on all 8 services (no-op when `AMSDP_DEMO_MODE != "1"`). Enforces **MC-08**:
     - Returns `404 {"detail": "not found"}` on: `/api/v1/platform/*` (any verb), `POST /api/v1/orgs`.
     - Returns `403 {"detail": "DEMO_RESTRICTED: ..."}` on:
       - `POST /api/v1/onboarding/requests`
       - `POST /api/v1/staff/login`, `POST /api/v1/staff/users`, `PATCH /api/v1/staff/users/*`, `POST /api/v1/staff/invitations`, `POST /api/v1/staff/invitations/accept`, `POST /api/v1/staff/users/*/role-assignments`, `POST /api/v1/staff/users/*/capabilities`, `DELETE /api/v1/staff/users/*/capabilities/*`
       - `/api/v1/self/*` (all verbs), `PUT /api/v1/orgs/*/patient-accounts-config`, `POST /api/v1/patient-accounts/*`
       - `POST /api/v1/voice-packs*` (all `POST` paths under `/api/v1/voice-packs`)
       - `POST /api/v1/doctors/*/photo`, `DELETE /api/v1/doctors/*/photo`, `POST /api/v1/doctors/*/verification`, `PATCH /api/v1/orgs/*/registration-policy`, `PATCH /api/v1/orgs/*/doctor-mobile-policy`
       - `PUT /api/v1/orgs/*/notification-config`
       - **Payment Execution Block (`MC-08`):** `POST /api/v1/appointments/*/payments` and `POST /api/v1/payments/*/refunds` (`403 DEMO_RESTRICTED: Payment transactions are disabled in the public demo sandbox.`).
   - **Per-Session Entity Row Quotas (`enforce_demo_quota(session, org_id, model, limit)`):** Enforces max `60` `Patient` rows, max `80` `Appointment` rows, max `50` `QueueEntry` rows, max `8` `Doctor` rows, max `4` `Branch` rows, and max `20` `ScheduleSession` / `ScheduleBlock` rows per demo `organization_id` (`429 {"detail": "DEMO_QUOTA_EXCEEDED: ..."}`).
3. **`backend/common/database.py` *(MODIFY — lines 39–45)***:
   - Parameterize `pool_size=int(os.environ.get("AMSDP_DB_POOL_SIZE", "5"))` and `max_overflow=int(os.environ.get("AMSDP_DB_MAX_OVERFLOW", "10"))` (backwards-compatible defaults `5` and `10`).
4. **`backend/common/phone.py` *(MODIFY — lines 35–90, `MC-03`)***:
   - Add `_DEMO_MOBILE = re.compile(r"^010\d{8}$")`. When `os.environ.get("AMSDP_DEMO_MODE") == "1"`, `normalize_bd_mobile()` matches `_DEMO_MOBILE` exclusively and raises `InvalidMobileNumber("public demo accepts synthetic non-dialable 010XXXXXXXX numbers only (for example 01000000150)")` on any non-`010` prefix. When `AMSDP_DEMO_MODE != "1"`, behavior is 100% unchanged (`_BD_MOBILE = ^01[3-9]\d{8}$`).
   - Update `backend/patient/main.py` (`register_patient` line 203, `update_patient` line 344) to normalize/validate `mobile` via `normalize_bd_mobile(data.mobile)` when `AMSDP_DEMO_MODE == "1"` so raw `POST /api/v1/patients` cannot bypass `010XXXXXXXX` enforcement either.
5. **`backend/common/auth.py` *(MODIFY — `decode_token` & `get_current_user` lines 308–316, 519–560, `MC-07`)***:
   - Enforce strict environment-claim bidirectional gate (`MC-07`):
     - If `os.environ.get("AMSDP_DEMO_MODE") == "1"`: require `payload.get("is_demo") is True` and non-empty `payload.get("demo_session_id")`; otherwise raise `HTTPException(401, "invalid token")`. Also verify inside `get_current_user` (using the already-open `session`!) that the `demo_sessions` row for `payload["demo_session_id"]` has `status == "active"`, `organization_id == org`, and `expires_at > now_utc()`, else raise `HTTPException(401, "demo session expired")`. *(Immediate server-side expiry enforcement without waiting for JWT clock skew!)*
     - If `os.environ.get("AMSDP_DEMO_MODE") != "1"`: if `payload.get("is_demo")` or `payload.get("demo_session_id")` is present, immediately raise `HTTPException(401, "invalid token")`.
6. **`backend/identity/main.py` *(MODIFY — `switch_session_branch` lines 491–505)***:
   - When `auth.token_payload.get("is_demo") is True`: copy `"is_demo": True`, `"demo_session_id": auth.token_payload["demo_session_id"]`, `"demo_role": auth.token_payload.get("demo_role", auth.role)`, and `"exp": int(auth.token_payload["exp"])` (capped to `demo_session.expires_at`) instead of `+ timedelta(hours=_TOKEN_HOURS)`.
7. **All 8 microservice `main.py` entrypoints** (`identity/main.py`, `organization/main.py`, `patient/main.py`, `doctor/main.py`, `scheduling/main.py`, `appointment/main.py`, `queuing/main.py`, `audit/main.py`):
   - Add 2 lines after `install_denial_audit(...)`: `from common.demo_guard import install_demo_guard; install_demo_guard(app, "<service>")` (and call `enforce_demo_quota` on create endpoints when `AMSDP_DEMO_MODE == "1"`).

#### Rollback Plan (`DEMO-WP1`)
- With `AMSDP_DEMO_MODE` unset/`"0"` (default everywhere outside `amsdp_public_demo`), `install_demo_guard`, `phone.py`, `auth.py` demo-session lookup, and `database.py` pool defaults are complete no-ops. Reverting `DEMO-WP1` is a clean `git revert` with zero database migrations to roll back.

---

### `DEMO-WP2`: Fast Deterministic Workspace Cloner, 5-Persona Demo Controller API & Two-Phase Garbage Collector

#### Exact Files Touched / Created
1. **`backend/identity/demo_cloner.py` *(CREATE)*** — Deterministic `< 50 ms` single-transaction tenant provisioner `provision_demo_workspace(session, *, session_id: str, now: datetime, reuse_org_and_branches: bool = False) -> DemoWorkspaceManifest`:
   - Anchors all dates to `operational_today()` in `Asia/Dhaka` (`common/timeutil.py`).
   - Uses locked invalid bcrypt sentinel `DEMO_LOCKED_HASH = "!demo-sandbox-password-login-disabled"` (`bcrypt.checkpw` rejects `"!"` hashes, and `POST /api/v1/staff/login` is additionally blocked at middleware) — **0 ms CPU spent on bcrypt hashing**!
   - Inserts ~126 deterministic rows per sandbox:
     - `1` `Organization` (`id = f"demo-sess-{sid}"`, `code = f"DEMO-{sid[:8].upper()}"`, config enabling queue calling, walk-ins, unscheduled cap = 5, `registration_policy = {"bmdc_required": True, "bmdc_verification_required": False}`).
     - `2` `Branch` rows (`Gulshan Demo Main Branch` `GULSHAN`, `Dhanmondi Demo Evening Branch` `DHANMONDI`) with `01000000001`–`0002` phones. *(On workspace `reset`, `reuse_org_and_branches=True` updates these 3 rows in place so `audit_events` FKs are never disturbed!)*
     - `3` `FacilityFloor` rows, `3` `FacilityDepartment` rows, `6` `FacilityRoom` rows, `4` `Specialty` rows (`Medicine`, `Cardiology`, `Pediatrics`, `Orthopedics`).
     - `4` `Doctor` rows (`BMDC-SYNTH-DEMO-01`..`04`, `bmdc_verification_status="unverified"`, `[DEMO-ONLY / Fictional Profile]`, phones `01000000201`..`0204`), `4` `DoctorSpecialty` rows, `6` `DoctorBranch` rows (`D1` & `D4` multi-branch across Gulshan + Dhanmondi).
     - `5` `StaffUser` persona rows (`rec.<sid>`, `doc.<sid>`, `flr.<sid>`, `cha.<sid>`, `adm.<sid>`, phones `01000000301`..`0305`), `5` `StaffMembership` rows (`managed=True` for `adm.<sid>`, `False` for others), `5` `StaffRoleAssignment` rows (`status='active'`, `occupies_slot=True`, `effective_from=now - 5m`, with `floor_id=floor_1` on `flr.<sid>` and `floor_id=floor_1, doctor_id=D1` on `cha.<sid>`), `5` `StaffRoleAssignmentHistory` rows (`action='activated'`), and `2` `StaffDoctorAssignment` rows (`doc.<sid> -> D1`, `cha.<sid> -> D1`).
     - `6` `Schedule` rows + `14` `ScheduleSession` rows covering all 7 weekdays (`00:00–23:59` window on operational today for `D1` & `D2` on Floor 1 Gulshan, `D3` & `D4` on Ground Floor Gulshan, plus `17:00–22:00` Dhanmondi evening sessions) so walk-ins, check-ins, and `_floor_doctor_ids` work regardless of the hour a visitor launches the demo!
     - `1` active `ScheduleBlock` (e.g. `13:30–14:15` prayer/lunch break window on `D2`) + `1` pending `ScheduleChangeRequest` filed by `D1` for tomorrow (ready for `org_admin` impact-preview & approval demonstration per `D-DEMO-2`!).
     - `12` bilingual `SymptomCatalog` items (embedded constant in `demo_cloner.py` — zero `seed/` import!).
     - `16` fictional Bangladeshi `Patient` rows (`01000000101`..`01000000116`, realistic Bangla/English names, mix of DOB and reported `age`).
     - `24` `Appointment` rows (past completed/no-show/cancelled history for reports + today's `IN_CONSULTATION`, `IN_QUEUE`, `BOOKED`, `CONFIRMED`, `AWAITING_CONFIRMATION` + tomorrow's bookings) + matching `SlotAllocation` rows for active seats + `8` `AppointmentSymptom` rows.
     - `9` `QueueEntry` rows for today (`D1` Chamber 201: 1 `in_consultation`, 1 `called`, 1 `skipped` ready for **Missed-Turn Recovery**, 4 `waiting` including 1 `priority_level=1` elderly mobility flag; `D2` Chamber 202: 2 `waiting` so `floor_assistant` sees both Floor 1 queues while `doctor_assistant` sees only `D1`!) + `2` `QueueSequence` counters.
     - `1` active `TrackingToken` issued via `common.tracking_tokens.issue_tracking_token_row` for `D1`'s next `waiting` appointment, returning the raw 43-char token to populate `sample_pqt_path = f"/track/{raw_token}"`.
     - `2` `QueueDisplay` boards (`floor1-main` in `en` and `cardio-bn` in `bn`) + `1` `QueueDisplayDoctor` row.
2. **`backend/identity/demo_cleanup.py` *(CREATE)*** — Implements the exact **42-table topological DAG deletion** from **§2.4**:
   - `scrub_demo_operational_rows(session, org_id: str, *, keep_org_and_branches: bool = True)`: Executes **Steps 1–38** in exact order (`payment_reconciliation_refs` -> ... -> `facility_floors`). Used by both `reset` and Phase 1 expiry.
   - `purge_expired_demo_husk(session, session_id: str, org_id: str)`: Verifies `SELECT current_database() == 'amsdp_public_demo'`, verifies `demo_sessions.status == 'expired'` and `demo_sessions.expires_at <= now - timedelta(days=7)` (`D-DEMO-1`), then executes **Steps 39–42** (`audit_events` -> `demo_sessions` -> `branches` -> `organizations`).
   - `DemoCleanupSweep`: Async background task (60-second cadence, modeled on `identity/settlement.py::SettlementSweep`), registered in `identity/main.py` lifespan **only** when `AMSDP_DEMO_MODE == "1"`, and exposed in `/health/ready` (`demo_cleanup: cleanup_sweep.status()`). Each cycle:
     1. Marks due active sessions (`expires_at <= now` or `hard_expires_at <= now`) as `status = 'expired'`, sets `organizations.status = 'inactive'` & `branches.status = 'inactive'`, runs **Phase 1 (Steps 1–38)** in bounded batches of 25 sessions, and stamps `operational_purged_at = now`.
     2. Finds expired sessions with `expires_at <= now - INTERVAL '7 days'` and runs **Phase 2 (Steps 39–42)** (`D-DEMO-1`).
     3. Prunes `tracking_rate_buckets` (`window_started_at < now - 2h`) and `login_attempts` (`attempted_at < now - 2h`).
3. **`backend/identity/demo_controller.py` *(CREATE)*** — `router = APIRouter(prefix="/api/v1/demo", tags=["demo-sandbox"])`. To keep static AST route coverage deterministic across all environments (`test_vs15_authorisation_matrix_coverage.py`), `router` is included on `identity/main.py` and every handler invokes `_require_demo_mode()` as its first guard, returning non-disclosing `404 {"detail": "not found"}` whenever `AMSDP_DEMO_MODE != "1"`:
   - `GET /api/v1/demo/status` (`PUBLIC`): Returns `{enabled, session_ttl_minutes: 45, hard_cap_minutes: 90, max_active_sessions: 250, active_sessions_available: bool, personas: [5 persona descriptors]}`.
   - `POST /api/v1/demo/sessions` (`PUBLIC`, status `201`): Validates requested `role in ("receptionist", "doctor", "floor_assistant", "doctor_assistant", "org_admin")`. Acquires `pg_advisory_xact_lock(hashtext('demo_session_create'))`, checks global burst rate (`demo:global:min`, `limit=60, window=60s`), per-IP rate (`demo:ip:<ip_hash>`, `limit=5, window=3600s`), and active sandbox cap (`SELECT count(*) FROM demo_sessions WHERE status = 'active'` < `250`, returning `503 DEMO_CAPACITY_REACHED` with `Retry-After: 120` when full — `D-DEMO-4`). Runs `provision_demo_workspace`, inserts `DemoSession`, writes `demo.session.created` to `audit_events`, and returns `{session_id, organization_id, organization_code, role, token, user, expires_at, hard_expires_at, landing_path, companion_links: {dqds_en, dqds_bn, pqt}, personas}`.
   - `GET /api/v1/demo/sessions/{session_id}` (`AUTH_ONLY` via `Depends(get_current_user)`): Compares `session_id == auth.token_payload.get("demo_session_id")` and `row.organization_id == auth.organization_id`; any mismatch returns **non-disclosing `404 {"detail": "not found"}`** (`MC-05`). Returns live session timers, reset budget remaining, and current `sample_pqt_path` / `sample_dqds_path`.
   - `POST /api/v1/demo/sessions/{session_id}/switch-role` (`AUTH_ONLY` via `Depends(get_current_user)`): Enforces `session_id == auth.token_payload.get("demo_session_id")` (`404` on mismatch — `MC-05`). Validates target `role` in the 5 personas, loads that persona's `StaffUser` from `row.persona_users[role]`, mints a persona JWT carrying the **exact existing `row.expires_at`** (never extending TTL!), writes `demo.session.role_switched` to `audit_events`, and returns `{token, user, role, landing_path, expires_at}`.
   - `POST /api/v1/demo/sessions/{session_id}/reset` (`AUTH_ONLY` via `Depends(get_current_user)`): Enforces `session_id == auth.token_payload.get("demo_session_id")` (`404` on mismatch — `MC-05`). Enforces durable rate limit `demo:reset:<session_id>` (`limit=3, window=600s` -> `429` on 4th reset in 10m — `D-DEMO-4`). Locks `Organization` row `FOR UPDATE`, runs `scrub_demo_operational_rows(..., keep_org_and_branches=True)` (Steps 1–38), re-runs `provision_demo_workspace(..., reuse_org_and_branches=True)` with the **same deterministic persona `StaffUser.id`s** (so open companion browser tabs stay valid!), updates `expires_at = min(now + 45m, row.hard_expires_at)` (**never** moving `hard_expires_at`), increments `reset_count`, writes `demo.session.reset` to `audit_events`, and returns fresh `token`, `user`, `expires_at`, and fresh `companion_links.pqt`.
4. **`backend/tests/test_vs15_authorisation_matrix_coverage.py` *(MODIFY — lines 390–482)***:
   - Add the 2 `PUBLIC` routes (`GET /api/v1/demo/status`, `POST /api/v1/demo/sessions`) to `PUBLIC_ALLOWED` with rate-limit/mode-gate documentation, add the 3 `AUTH_ONLY` self-session routes (`GET /api/v1/demo/sessions/{session_id}`, `POST .../switch-role`, `POST .../reset`) to `AUTH_ONLY_ALLOWED`, and update `REVIEWED_ROUTE_COUNT = 224` (`219 + 5`).

#### Rollback Plan (`DEMO-WP2`)
- Unmounting `demo_controller.router` and `DemoCleanupSweep` in `identity/main.py` (or setting `AMSDP_DEMO_MODE=0`) disables all endpoints and background sweeps immediately.

---

### `DEMO-WP3`: Frontend Demo Launcher, 5-Persona Co-Play Banner, `010` Phone Guard & Proxy Rewrites

#### Exact Files Touched / Created
1. **`frontend/Dockerfile` *(MODIFY — lines 5–7)***:
   - Add `ARG NEXT_PUBLIC_AMSDP_DEMO_MODE=0` and `ENV NEXT_PUBLIC_AMSDP_DEMO_MODE=${NEXT_PUBLIC_AMSDP_DEMO_MODE}` before `RUN npm run build` (defaults to `0` so dev/staging/prod builds are 100% unchanged).
2. **`frontend/next.config.js` *(MODIFY — `rewrites()`)***:
   - Add `{ source: '/api/v1/demo/:path*', destination: 'http://identity:8000/api/v1/demo/:path*' }` and `{ source: '/api/v1/payments/:path*', destination: 'http://appointment:8005/api/v1/payments/:path*' }` (satisfying `frontend/tests/next-config-rewrites.test.mjs`!).
3. **`frontend/lib/public/config.js` & `frontend/lib/public/content.js` *(MODIFY)***:
   - In `config.js`: `demoBackendReady: process.env.NEXT_PUBLIC_AMSDP_DEMO_MODE === '1'` (evaluates to `false` in standard `npm test`, preserving `frontend/tests/public-site.test.mjs`!).
   - In `content.js`: Add symmetric `bn` and `en` keys (`pubDemoLaunchTitle`, `pubDemoPersonaRec`, `pubDemoPersonaDoc`, `pubDemoPersonaFloorAst`, `pubDemoPersonaDocAst`, `pubDemoPersonaAdmin`, `pubDemoSyntheticNotice`, `pubDemoPhoneNotice`, `pubDemoCapacityFull`, etc.), strictly avoiding any unimplemented session Start/Break/Delay/Close claims (`D-DEMO-2`) or unverified wait-time percentages.
4. **`frontend/lib/i18n.js` *(MODIFY)***:
   - Add symmetric `bn` and `en` keys in `DICT.bn` and `DICT.en` for `DemoSandboxBanner`, synthetic doctor badge (`demoFictionalDoctorBadge`), `010` phone helper (`demoFillPhone`, `invalidDemoMobile`), and session expiry modal. **Zero component-local dictionaries** (enforced by `frontend/tests/i18n-coverage.test.mjs`!).
5. **`frontend/lib/phone.js` *(MODIFY — `MC-03`)***:
   - Mirror `backend/common/phone.py`: when `process.env.NEXT_PUBLIC_AMSDP_DEMO_MODE === '1'`, validate against `DEMO_BD_MOBILE = /^010\d{8}$/` and return the `invalidDemoMobile` message on non-`010` numbers; when `!== '1'`, keep `BD_MOBILE = /^01[3-9]\d{8}$/` 100% unchanged.
6. **`frontend/lib/demo-session.js` *(CREATE)***:
   - Tab-local `sessionStorage` helpers (`getDemoSession()`, `setDemoSession()`, `clearDemoSession()`, `launchDemoRole(role)`, `switchDemoRoleInTab(role)`, `openCompanionRoleTab(role)`, `resetDemoSession()`). **Zero-URL-Token Multi-Tab Co-Play:** Bearer tokens and session credentials are never placed in URLs or query strings; instead, `openCompanionRoleTab(role)` calls `POST /api/v1/demo/sessions/{id}/switch-role` to obtain a fresh persona `{token, user, landing_path}`, opens a same-origin child window `const w = window.open('about:blank', '_blank')`, seeds `amsdp_token`, `amsdp_user`, and `amsdp_demo_session` directly into `w.sessionStorage`, and navigates via `w.location.replace(landing_path)`—leaving zero secrets in URLs, browser history, or HTTP access logs.
7. **`frontend/components/DemoSandboxBanner.js` *(CREATE)*** & **`frontend/components/AppShell.js` *(MODIFY)***:
   - Rendered at the top of `AppShell` whenever `getDemoSession()` is active:
     - Displays `SYNTHETIC DEMO SANDBOX — Fictional Data Only (010-XXXX numbers / Non-BMDC IDs)` badge, live countdown (`expires_at`), **Switch Role** selector (all 5 personas: `Receptionist`, `Doctor`, `Floor Assistant`, `Chamber Assistant`, `Clinic Admin`), **Open Companion Tab** menu (`+ Doctor Tab`, `+ Chamber Assistant Tab`, `+ Floor Assistant Tab`, `+ Waiting-Room TV (DQDS)`, `+ Patient Mobile Tracker (PQT)`), **Reset Clinic** button (with confirmation & remaining reset counter), and **Exit Demo** button.
   - Update `signOut()` in `frontend/lib/auth.js` so signing out of a demo session redirects to `/public/demo` instead of the disabled `/login` screen, and add a link banner on `frontend/pages/login.js` when `NEXT_PUBLIC_AMSDP_DEMO_MODE === '1'`.
8. **`frontend/pages/public/demo.js` *(MODIFY)***:
   - When `!SITE.demoBackendReady` (and `/api/v1/demo/status` is unavailable), renders the existing honest `pubDemoUnavailable` notice (keeping `public-site.test.mjs` green).
   - When `SITE.demoBackendReady` is active, renders the **5-Persona Interactive Sandbox Launcher** highlighting both **Chamber Assistant (`doctor_assistant`)** for solo/specialist doctors and **Floor Assistant (`floor_assistant`)** for polyclinics/hospitals, synthetic data disclaimers, and 1-click instant launch.
9. **`frontend/pages/patients.js` & `frontend/pages/doctors.js` *(MODIFY — minor demo UX helpers)***:
   - When `NEXT_PUBLIC_AMSDP_DEMO_MODE === '1'`, display a 1-click **"Generate Synthetic `010` Number"** chip beside mobile inputs and a visible `SYNTHETIC DEMO PROFILE` badge beside `BMDC-SYNTH-DEMO-*` identifiers.

#### Rollback Plan (`DEMO-WP3`)
- Building `frontend` with default `NEXT_PUBLIC_AMSDP_DEMO_MODE=0` restores the exact pre-implementation `/public/demo` placeholder and standard `01[3-9]` phone validation without reverting files.

---

### `DEMO-WP4`: Isolated Docker Compose Network Airgap (`MC-04`), Nginx/Caddy Edge Config & Init Tooling

#### Exact Files Touched / Created (`docker-compose.yml` & `docker-compose.demo.yml` Remain 100% Untouched!)
1. **`docker-compose.public-demo.yml` *(CREATE — Standalone Compose Project `amsdp_public_demo`)***:
   - **Why standalone (not `-f docker-compose.yml -f ...`):** Docker Compose overlays *append* `ports:` lists rather than removing them. A standalone file guarantees **zero host ports** on `db` and all 8 backend containers, allowing `amsdp` (dev/prod) and `amsdp_public_demo` to run concurrently on the same host with zero port conflicts (`test_deploy_config.py` stays 100% untouched).
   - **Two-Zone Network Architecture (`MC-04`):**
     ```yaml
     networks:
       demo_backend_internal:
         driver: bridge
         internal: true          # Linux kernel drops ALL non-bridge routing / default gateway omitted
       demo_edge_net:
         driver: bridge          # Connects ONLY demo-frontend to host loopback 127.0.0.1:3200
     ```
   - **Container Attachment & Resource Ceilings:**
     - `db` (`postgres:16-alpine`, `command: postgres -c max_connections=150 -c shared_buffers=256MB`, volume `amsdp_public_demo_pg_data:/var/lib/postgresql/data`, network: `[demo_backend_internal]` ONLY, **no `ports:`**; `mem_limit: 768m`, `cpus: 1.0`).
     - `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`:
       - Network: `[demo_backend_internal]` ONLY (**no `ports:`**, **no default route to internet**).
       - Shared env: `AMSDP_ENV=demo`, `AMSDP_DEMO_MODE=1`, `AMSDP_DB_POOL_SIZE=4`, `AMSDP_DB_MAX_OVERFLOW=6`, `AMSDP_DATABASE_URL=postgresql+psycopg2://amsdp:${DEMO_POSTGRES_PASSWORD}@db:5432/amsdp_public_demo`, `AMSDP_JWT_SECRET=${DEMO_JWT_SECRET}`, `AMSDP_TRACKING_PEPPER=${DEMO_TRACKING_PEPPER}`, `AMSDP_DEMO_IP_PEPPER=${DEMO_IP_PEPPER}`, `AMSDP_NOTIFICATION_PROVIDERS=mock`, `AMSDP_VERIFICATION_CHANNEL=disabled`.
       - `organization` mounts `../amsdp-voice-packs:/var/voice-packs:ro` (**read-only `:ro`**) and `read_only: true` with `tmpfs: [/tmp]`.
       - `appointment` sets `AMSDP_PUBLIC_BASE_URL=${DEMO_PUBLIC_BASE_URL:-http://localhost:3200}`.
       - Per-service limits: `mem_limit: 256m`, `cpus: 0.50`, `pids_limit: 128`, `security_opt: ["no-new-privileges:true"]`.
     - `frontend` (`build: { context: ./frontend, args: { NEXT_PUBLIC_AMSDP_DEMO_MODE: "1" } }`):
       - Networks: `[demo_edge_net, demo_backend_internal]`.
       - Ports: `["127.0.0.1:3200:3000"]` (loopback-only; TLS reverse proxy fronts `:443`).
       - Limits: `mem_limit: 512m`, `cpus: 1.0`, `pids_limit: 256`, `security_opt: ["no-new-privileges:true"]`.
2. **`.env.public-demo.example` *(CREATE)*** — Template with `openssl rand -hex 32` instructions for `DEMO_POSTGRES_PASSWORD`, `DEMO_JWT_SECRET`, `DEMO_TRACKING_PEPPER`, `DEMO_IP_PEPPER`, and `DEMO_PUBLIC_BASE_URL`.
3. **`_tools/init_public_demo_env.sh` & `_tools/kill_public_demo.sh` *(CREATE)***:
   - `init_public_demo_env.sh`: Verifies `.env.public-demo` secrets differ from `.env`, boots `db`, runs `alembic upgrade head` inside a one-shot backend container on `demo_backend_internal` (since `db` has zero host ports!), runs `python -c "from common.database import engine; from common.demo_models import ensure_demo_schema; ensure_demo_schema(engine)"`, boots all services, and runs readiness + kernel egress airgap self-checks.
   - `kill_public_demo.sh`: Single-command `< 5 second` emergency kill switch (`docker compose -p amsdp_public_demo -f docker-compose.public-demo.yml down --timeout 3`).

#### Rollback Plan (`DEMO-WP4`)
- Run `_tools/kill_public_demo.sh` (and optionally `docker volume rm amsdp_public_demo_pg_data`). Primary stack `amsdp` experiences zero interruption.

---

### `DEMO-WP5`: Automated Security, Isolation, Topological Cleanup & Load Verification Suite

#### Exact Files Touched / Created
1. **`backend/tests/test_public_demo_schema_topology.py` *(CREATE — Database-Free AST & DAG Proof)***:
   - Parses `common/models.py`, `organization/voice_packs.py`, `organization/announcement_config.py`, and `common/demo_models.py`; asserts exact **45 + 1 (`demo_sessions`)** ORM table inventory; asserts every tenant table is present in `demo_cleanup.py`; mathematically verifies `Step(child) < Step(parent)` across all **80** foreign keys!
2. **`backend/tests/test_public_demo_sandbox.py` *(CREATE — Full Integration Suite on `amsdp_test` / Demo Harness)***:
   - Covers `AC-01` through `AC-10` (5-persona launch, cross-tenant `404` non-disclosure, `floor_assistant` vs `doctor_assistant` scope boundary, `010XXXXXXXX` phone enforcement, `BMDC-SYNTH-DEMO-*` unverified invariant, cross-environment JWT rejection, payment & upload `403 DEMO_RESTRICTED` blocks, rate limits & quotas, `< 70 ms` reset with `hard_expires_at` preservation, and Phase 1 + Phase 2 `>7d` audit purge leaving 0 rows across all 42 tenant tables).
3. **`frontend/tests/demo-sandbox.test.mjs` *(CREATE — Node Test Runner)***:
   - Verifies `010XXXXXXXX` validation in `lib/phone.js` under demo mode vs `01[3-9]` in standard mode, verifies 5-persona switcher state & URL-token-free `window.open` co-play, and verifies `i18n` / `public/content` key parity.
4. **`_tools/verify_public_demo_isolation.sh` *(CREATE — Live Host Security & Egress Probe)***:
   - Executes live container-level network airgap, read-only volume, cross-stack JWT replay, and concurrency probes against running `amsdp_public_demo`.

---

## 6. Automated Security, Isolation & Acceptance Test Suite (`AC-01` through `AC-10`)

Every acceptance criterion below is mandatory and blocks production exposure until passing with automated evidence:

### `AC-01` — Anonymous Passwordless Launch & 5-Persona Co-Play (`D-DEMO-3`, `D-DEMO-4`)
- **Test:** `POST /api/v1/demo/sessions` for each of the 5 personas (`receptionist`, `doctor`, `floor_assistant`, `doctor_assistant`, `org_admin`), followed by `POST /api/v1/demo/sessions/{id}/switch-role` across all 5 personas within one sandbox.
- **Pass Criteria:** `201 Created` in `< 200 ms` p95 (`< 50 ms` DB clone time); all 5 `StaffUser` rows carry `password_hash = "!demo-sandbox-password-login-disabled"`; JWT `exp == created_at + 2700s` (45m); `switch-role` preserves exact `expires_at` without extending TTL; companion `dqds_en`, `dqds_bn`, and `pqt` links return `200 OK` with zero PII.

### `AC-02` — Formal End-to-End Tenant Isolation Proof (`MC-05`)
- **Test:** Provision two concurrent demo sessions `Session_A` (`org_A`) and `Session_B` (`org_B`). Using every persona token of `Session_A` (including `org_admin`), attempt:
  1. `GET /api/v1/demo/sessions/{session_B_id}`
  2. `POST /api/v1/demo/sessions/{session_B_id}/switch-role` (`{"role": "org_admin"}`)
  3. `POST /api/v1/demo/sessions/{session_B_id}/reset`
  4. `POST /api/v1/staff/session/branch` (`{"branch_id": branch_B_id}`)
  5. `GET / PATCH` against `org_B`'s `orgs/{id}`, `branches/{id}`, `patients/{id}`, `doctors/{id}`, `schedules/{id}`, `appointments/{id}`, `queue/{entry_id}`, and `audit?organization_id={org_B}`.
- **Pass Criteria:** **100% of cross-session probes return `404 {"detail": "not found"}`** (byte-identical to a random non-existent UUID — zero `403` existence oracles); `DenialAuditMiddleware` records `N` `request.denied` rows in `org_A`'s `audit_events` and **0** rows in `org_B`'s `audit_events`. After `Session_A` expires, its token immediately returns `401` even if clock skew remains.

### `AC-03` — `floor_assistant` vs. `doctor_assistant` RBAC & Scope Proof (`D-DEMO-3`, `D-DEMO-2`)
- **Test:** Within one demo session:
  1. Authenticate as `floor_assistant` (Floor 1 Gulshan): read queues/appointments for `D1` (Floor 1) and `D2` (Floor 1), call `POST /api/v1/queue/reorder` and `POST /api/v1/queue/enqueue`, then probe `D3` (Ground Floor), `POST /api/v1/patients`, `POST /api/v1/appointments`, and `POST /api/v1/queue/{id}/recover` with `target_position=1`.
  2. Authenticate as `doctor_assistant` (assigned exclusively to `D1` on Floor 1): read `D1`'s schedule/appointments/queue, check in a booked `D1` appointment (`POST /api/v1/appointments/{id}/check-in`), recover `D1`'s `skipped` entry with default `end_of_queue`, then probe **same-floor colleague `D2`**, `POST /api/v1/queue/reorder`, `POST /api/v1/queue/enqueue`, and `target_position=1`.
- **Pass Criteria:** `floor_assistant` accesses both `D1` & `D2` (`200`) and executes `reorder`/`enqueue` (`200`/`201`), gets `404` on `D3`, and gets `403` on `patients`/`appointments`/`target_position`. `doctor_assistant` accesses `D1` (`200`) and executes `check-in` & `end_of_queue` recovery (`200`), gets **non-disclosing `404` on `D2`**, and gets `403` on `reorder`, `enqueue`, and `target_position`. UI scan confirms zero unimplemented doctor session Start/Break/Delay/Close buttons (`D-DEMO-2`).

### `AC-04` — Fictional Identities (`BMDC-SYNTH-DEMO-*`) & Non-Dialable `010XXXXXXXX` Enforcement (`MC-02`, `MC-03`)
- **Test:**
  1. Query all seeded `doctors`, `patients`, `staff_users`, and `branches` in a fresh sandbox.
  2. Attempt `POST /api/v1/patients` and `POST /api/v1/doctors` in `AMSDP_DEMO_MODE=1` with real operator prefixes (`01711111111`, `+8801812345678`, `01300000000`) vs synthetic `010-0000-0199`.
  3. Attempt `POST /api/v1/patients` in standard mode (`AMSDP_DEMO_MODE=0`) with `01000000199`.
  4. Attempt `POST /api/v1/doctors/{D1}/verification` (`{"status": "verified"}`) as `org_admin` in `AMSDP_DEMO_MODE=1`.
- **Pass Criteria:**
  1. 100% of seeded doctors match `^BMDC-SYNTH-DEMO-0[1-4]$`, `bmdc_verification_status == "unverified"`, `bmdc_verified_at IS NULL`, and `[DEMO-ONLY / Fictional Profile]` in `qualification`.
  2. 100% of seeded mobile/phone numbers match `^01000000[0-3]\d{2}$`.
  3. In `AMSDP_DEMO_MODE=1`, `013`–`019` numbers are rejected with `422` while `010-0000-0199` normalizes to `01000000199` (`201`).
  4. In `AMSDP_DEMO_MODE=0`, `01000000199` is rejected with `422` (`InvalidMobileNumber`).
  5. `POST /api/v1/doctors/{D1}/verification` is rejected with `403 DEMO_RESTRICTED`.

### `AC-05` — Live Multi-Surface Queue Lifecycle, Missed-Turn Recovery & Atomic Seat Concurrency
- **Test:** Fire 10 concurrent threads booking the same `capacity=1` slot on `D1`; verify `PQT` (`GET /api/v1/track/{token}`) before and after `D1` starts consultation (`PATCH /api/v1/queue/{entry_id}` `status="in_consultation"`); run `missed-turn` -> `recover`.
- **Pass Criteria:** Exactly **1** thread receives `201` and **9** receive `409` (`slot_allocations` `uq_slot_allocation_seat` holds with zero double-bookings); `PQT` transitions atomically from `200 OK` to `404 Not Found` the instant consultation begins; missed-turn recovery preserves original token and records `position_history`.

### `AC-06` — Kernel Network Airgap & Read-Only Filesystem Experimental Verification (`MC-04`)
- **Test (`_tools/verify_public_demo_isolation.sh`):**
  1. Inspect `docker inspect amsdp_public_demo_demo_backend_internal`: assert `"Internal": true`.
  2. Inspect all 9 backend/DB containers: assert `"Ports": {}` (zero host port bindings).
  3. Execute inside `identity`, `patient`, and `appointment` containers:
     - `python -c "import socket; s=socket.create_connection(('1.1.1.1', 53), timeout=2)"` (raw TCP egress to public IP)
     - `python -c "import socket; s=socket.create_connection(('8.8.8.8', 443), timeout=2)"` (HTTPS egress)
     - `python -c "import smtplib; smtplib.SMTP('1.1.1.1', 25, timeout=2)"` (SMTP egress)
  4. Execute inside `organization` container: attempt `open('/var/voice-packs/probe.txt', 'w')`.
  5. Boot `identity` in a one-off container with `AMSDP_DATABASE_URL=.../amsdp` + `AMSDP_DEMO_MODE=1`.
- **Pass Criteria:** Steps 3a–3c fail immediately at kernel layer (`OSError: [Errno 101] Network is unreachable`); Step 4 fails with `OSError: [Errno 30] Read-only file system`; Step 5 aborts boot with non-zero exit (`RuntimeError` in `assert_demo_safe_startup`).

### `AC-07` — Cross-Environment JWT Incompatibility Proof (`MC-07`)
- **Test:**
  1. Mint a valid `amsdp_public_demo` `org_admin` JWT (and a re-issued `switch_session_branch` JWT) and replay both against the dev/staging/prod stack (`AMSDP_DEMO_MODE=0`).
  2. Mint a valid dev/staging/prod `super_admin` and `org_admin` JWT and replay against `amsdp_public_demo` (`AMSDP_DEMO_MODE=1`).
  3. Test even under a hypothetical shared-secret misconfiguration in unit tests: pass a token missing `is_demo: True` to `AMSDP_DEMO_MODE=1`, and pass a token carrying `is_demo: True` to `AMSDP_DEMO_MODE=0`.
- **Pass Criteria:** **100% rejected with `401 Unauthorized`** at both Layer 1 (HMAC-SHA256 key separation) and Layer 2 (bidirectional `is_demo` claim-domain gate).

### `AC-08` — Abuse Prevention, Payment Block, Blocked Routes & Quotas (`MC-08`, `D-DEMO-4`)
- **Test:**
  1. Probe all restricted routes in `AMSDP_DEMO_MODE=1`: `/api/v1/platform/organizations` (`404`), `POST /api/v1/orgs` (`404`), `POST /api/v1/onboarding/requests` (`403`), `POST /api/v1/staff/login` (`403`), `POST /api/v1/staff/users` (`403`), `POST /api/v1/staff/invitations` (`403`), `POST /api/v1/self/login` (`403`), `PUT /api/v1/orgs/{id}/patient-accounts-config` (`403`), `POST /api/v1/voice-packs` (`403`), `POST /api/v1/doctors/{id}/photo` (`403`), `PUT /api/v1/orgs/{id}/notification-config` (`403`), **`POST /api/v1/appointments/{id}/payments` (`403`)**, and **`POST /api/v1/payments/{id}/refunds` (`403`)**.
  2. Send 6 `POST /api/v1/demo/sessions` requests from one IP within 1 hour; send 4 `POST .../reset` requests within 10 minutes; seed active session count to `250` and send request `#251`; insert patients up to quota `60` and send `#61`.
- **Pass Criteria:** Every restricted route returns exact `404`/`403 DEMO_RESTRICTED` with `0` rows written to `payments`, `payment_refunds`, `onboarding_requests`, `staff_invitations`, `patient_accounts`, or `voice_packs`; 6th session/hr returns `429`; 4th reset/10m returns `429`; 251st active session returns `503 DEMO_CAPACITY_REACHED`; 61st patient returns `429 DEMO_QUOTA_EXCEEDED`.

### `AC-09` — Workspace Reset & Two-Phase Complete 42-Table Cleanup Verification (`MC-01`, `MC-06`, `D-DEMO-1`)
- **Test:**
  1. Create a demo session, mutate every domain (add patients, appointments, symptoms, tracking tokens, queue entries, queue announcement deliveries, schedule blocks, schedule change requests, capability/role history, audit events), and invoke `POST /api/v1/demo/sessions/{id}/reset`.
  2. Advance simulated clock to `expires_at + 1s` and run `DemoCleanupSweep.run_once(now=t1)` (**Phase 1**).
  3. Advance simulated clock to `expires_at + 6 days` and run `DemoCleanupSweep.run_once(now=t2)` (**Retention Boundary Check**).
  4. Advance simulated clock to `expires_at + 7 days + 1s` and run `DemoCleanupSweep.run_once(now=t3)` (**Phase 2**).
- **Pass Criteria:**
  - Step 1 (`reset`): Completes in `< 150 ms`; `hard_expires_at` is unchanged; baseline row counts restored; open persona JWTs remain valid.
  - Step 2 (`t1 = expires_at + 1s`): **All 38 operational tenant tables** (including `tracking_tokens`, `queue_announcement_deliveries`, `queue_entries`, `queue_sequences`, `appointments`, `patients`, `staff_users`, `doctors`) hold **0 rows** for `org_id`; `organizations.status == 'inactive'`; `audit_events` rows remain intact (`> 0`).
  - Step 3 (`t2 = expires_at + 6d`): `audit_events` rows **still remain intact** (proving no premature purge before 7 days).
  - Step 4 (`t3 = expires_at + 7d + 1s`): **`audit_events`, `demo_sessions`, `branches`, and `organizations` all hold 0 rows** for `org_id` — **0 rows across all 42 tenant-scoped tables** (`ForeignKeyViolation` count = `0`).

### `AC-10` — Primary Stack Non-Interference & `< 5s` Emergency Kill Switch
- **Test:** Run `amsdp` (`:3100`, `:5433`) and `amsdp_public_demo` (`127.0.0.1:3200`) concurrently; execute `_tools/kill_public_demo.sh`.
- **Pass Criteria:** `amsdp_public_demo` stops in `< 5 seconds`; `amsdp` row counts, `alembic current` (`c9a4e7b1d6f3`), and health probes across `:8110–:8117` remain 100% unchanged; full existing `pytest` and `frontend` (`npm test`) suites pass with zero regressions.

---

## 7. Verification & Deployment Runbook

### 7.1 Pre-Deployment Secret Generation & Environment Setup
```bash
# 1. Generate cryptographically independent secrets (NEVER reuse .env values!)
cat > .env.public-demo <<EOF
DEMO_POSTGRES_PASSWORD=$(openssl rand -hex 32)
DEMO_JWT_SECRET=$(openssl rand -hex 32)
DEMO_TRACKING_PEPPER=$(openssl rand -hex 32)
DEMO_IP_PEPPER=$(openssl rand -hex 32)
DEMO_PUBLIC_BASE_URL=https://amsdp.example.com
EOF
chmod 600 .env.public-demo
```

### 7.2 Automated Stack Bootstrap & Migration Verification
```bash
# 2. Initialize isolated volume, apply standard Alembic head (c9a4e7b1d6f3),
#    bootstrap demo_sessions table, build containers, and run health + airgap checks:
./_tools/init_public_demo_env.sh

# 3. Run full automated isolation, RBAC, 010-phone, BMDC, JWT & 42-table cleanup verification:
./_tools/verify_public_demo_isolation.sh
```

### 7.3 Edge Reverse Proxy Routing (Nginx / Caddy)
Route public HTTPS traffic on the marketing domain to `127.0.0.1:3200` (with edge rate-limit defense-in-depth at `60 req/min/IP` burst `30`, `client_max_body_size 256k`, and `X-Real-IP` forwarded from trusted proxy only so `ip_hash` cannot be spoofed via client `X-Forwarded-For`). Backend ports (`:8000–:8007`, `:5432`) are never reachable from the host or reverse proxy.

### 7.4 Load-Testing Gate Before Raising Initial `250` Sandbox Cap (`D-DEMO-4`)
The `250` concurrent active sandbox cap (`~31,500` live rows across active tenants, `8 × 10 = 80` max DB connections out of `150`) is an **initial operational guardrail**, not a marketing capacity claim:
1. Before raising `AMSDP_DEMO_MAX_ACTIVE_SESSIONS` above `250`, run a staged Locust/k6 load test on staging hardware simulating `250` concurrent multi-tab sessions (`POST /demo/sessions`, `GET /queue`, `GET /queue/display/*`, `GET /track/*`, `POST .../reset`).
2. Record p50/p95/p99 latency, PostgreSQL connection-pool saturation, `DemoCleanupSweep` cycle duration (`must stay < 5s`), and container RSS memory before approving any higher cap.

### 7.5 Operational Monitoring & Emergency Kill Switch
- **Readiness & Sweep Health:** Poll `identity` `/health/ready` internally via Docker healthcheck (`demo_cleanup.last_ok_at < 180s`, `active_demo_sessions`, `expired_awaiting_7d_purge`).
- **5-Second Emergency Kill Switch:** If anomalous traffic or a security incident occurs, run:
  ```bash
  ./_tools/kill_public_demo.sh
  ```
  This tears down `amsdp_public_demo` in `< 5 seconds`. Because `frontend/pages/public/demo.js` fails closed when the demo backend is unreachable (or if the reverse proxy routes back to static public mode), visitors cleanly see the `pubDemoUnavailable` notice while production clinics remain **100% unaffected**.
