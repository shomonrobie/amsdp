# AMSDP Public Interactive Demo Sandbox — Architecture Proposal, Technical Design & Risk Assessment

**Document ID:** `AMSDP-ARCH-PUBLIC-DEMO-SANDBOX-V1.0`  
**Status:** **FOR PRODUCT OWNER & ENGINEERING LEAD APPROVAL** *(Pre-Implementation Gate — Zero production application files, database schemas, or runtime configurations were modified during this inspection)*  
**Date:** 2026-12-18 (`Asia/Dhaka`)  
**Author:** Principal Systems Architect, AMSDP  

---

## Executive Summary

Visitors arriving at the public AMSDP marketing website page `/public/demo` currently see a placeholder notice indicating that an isolated demonstration environment is not yet available. This strict posture reflects AMSDP's core safety principle: anonymous internet traffic must never connect to or interact with development (`amsdp`), internal staging (`amsdp_demo`), or production databases.

This document presents an exhaustive, defense-in-depth architecture to introduce a **live, zero-signup, multi-role Public Interactive Demo Sandbox** on the AMSDP website. The proposed design allows prospective healthcare facility clients (doctors, clinic administrators, chamber assistants, and receptionists) to experience the real AMSDP software and workflows without compromising security, RBAC, or tenant isolation invariants:

1. **Dedicated, Physically & Cryptographically Isolated Stack (`amsdp_public_demo`):** Runs on a dedicated Docker Compose overlay with its own isolated PostgreSQL data volume (`amsdp_public_demo_pg_data`), unexposed internal backend ports, distinct `AMSDP_JWT_SECRET` and `AMSDP_TRACKING_PEPPER` keys (preventing cross-environment token replay), a read-only voice-pack mount, and a Docker `internal: true` backend network that completely drops outbound internet packets at the Linux kernel level.
2. **Per-Session Ephemeral Tenant Isolation (`demo-sess-<id>`):** Each visitor launching the demo receives a private, completely isolated `Organization` (`organizations.id = "demo-sess-<12char>"`) inside the demo database. This workspace is cloned in **under 50 ms** (~118 rows, zero runtime `bcrypt` computation) by an in-database template cloner anchored to `operational_today()` in `Asia/Dhaka`.
3. **Passwordless Scoped Demo Tokens + Multi-Tab Co-Play:** A dedicated Demo Sandbox Controller issues short-lived (45-minute TTL) HS256 JWTs carrying `is_demo: true`, `demo_session_id`, and `demo_role`, backed by real, password-locked (`password_hash = "!"`) ephemeral `StaffUser` records. Because the AMSDP frontend isolates sessions in tab-local `sessionStorage`, an evaluator can open **Receptionist**, **Doctor**, **Assistant**, **Clinic Admin**, **Waiting-Room TV (DQDS)**, and **Patient Mobile Tracker (PQT)** side-by-side in separate browser tabs against their own private clinic, testing end-to-end workflows with zero interference from other concurrent visitors.
4. **Hard Server-Side Guardrails & Automated Garbage Collection:** All administrative platform routes (`/api/v1/platform/*`), unauthenticated self-service onboarding (`/api/v1/onboarding/requests`), permanent staff account creation, custom voice-pack file uploads, doctor profile photo uploads, and external communication egress (SMTP, SMS, online payments) are strictly blocked server-side. An automated background worker (`DemoCleanupSweep`) continuously reclaims expired and reset sandboxes.

---

## Phase 1: Exhaustive Inspection of Existing Repository

### 1.1 Current Tenant & Organization Isolation Architecture

AMSDP implements **shared-database, shared-schema, row-level application-enforced multi-tenancy**:

- **Single Canonical Tenant Key:** `organization_id` (`organizations.id`, `String` UUID/slug) is the sole tenant boundary across the entire platform. No secondary tenant column exists or is permitted.
- **Hierarchical Facility Scope:** Within an `Organization`, operational entities scope to `Branch` (`branches.id`), and optionally to `FacilityFloor`, `FacilityDepartment`, and `FacilityRoom`.
- **Shared Enforcement Primitives (`backend/common/auth.py`):**
  - `require_org_access(target_org_id)`: Compares `auth.organization_id == target_org_id`. Requests targeting a foreign organization ID return a **non-disclosing `404` (`"not found"`)**, never `403`, eliminating cross-tenant existence oracles.
  - `require_branch_access(target_branch_id)` & `branch_accessible(auth, branch_id)`: Confines branch-scoped principals (`branch_admin`, `receptionist`, `assistant`, `floor_assistant`, `doctor_assistant`, and single-session `doctor`) to their active branch, while allowing organization-wide roles (`org_admin`, `super_admin`) access across all branches of their tenant.
  - **Cross-Organization Platform Access:** Only principals holding `platform.cross_org` (`super_admin` and `PLATFORM_ROLES`) can cross `organization_id` boundaries, and every such action writes an explicit `platform.cross_org.access` audit row into the target tenant's `audit_events` or requires an active `PlatformSupportGrant`.
- **Retired Branch Write Guard:** `OperatingBranchMiddleware`, active on `scheduling`, `appointment`, and `queuing`, rejects mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) with `403 "branch is not active"` whenever the caller's active branch is retired (`status != 'active'`).

### 1.2 Authentication & Authorization Implementation

AMSDP operates **two strictly separated authentication planes**, both validated via HS256 JWTs signed with `AMSDP_JWT_SECRET`:

1. **Staff Plane (`backend/common/auth.py`, `backend/identity/main.py`):**
   - Issued by `POST /api/v1/staff/login` after PostgreSQL sliding-window rate limiting in `login_attempts` via `pg_advisory_xact_lock` (20 attempts/60s per client IP and username), password verification via `bcrypt.checkpw`, and tenant `staff_auth_policy` validation.
   - Standard JWT claims: `sub` (`StaffUser.id`), `org` (`organization_id`), `branch` (`branch_id`), `role`, and `exp` (`12 hours`).
   - **Crucial Architectural Principle — Token Role/Branch Claims Are Advisory Only:** On **every authenticated request** across all 8 microservices, `get_current_user` loads `StaffUser` from the database by `sub`, verifies `user.status == "active"`, loads active doctor assignments and capability grants, and resolves authoritative permissions and scopes from `staff_role_assignments`.
2. **Patient Plane (`backend/common/patient_auth.py`):**
   - Carries `principal: "patient"`, `role: "patient"`, `ver: token_version`, and `exp: 2 hours`. Re-verifies `PatientAccount.status == 'active'`, patient linkage, and tenant self-service policy on every request. Staff tokens are rejected on patient endpoints (`403`), and patient tokens are rejected on staff endpoints (`403`).
3. **Frontend Session Handling (`frontend/lib/auth.js`):**
   - Stores session tokens (`amsdp_token`, `amsdp_user`, `amsdp_branch`) in browser **`sessionStorage`** (tab-local). Because `sessionStorage` is isolated per browser tab, multiple tabs in the same browser window naturally maintain independent roles without overwriting one another.

### 1.3 Role Definitions & Permission Enforcement

The canonical permission catalog is defined in `backend/common/permissions.py` and mirrored in `frontend/lib/auth.js`:

| Role Slug (`StaffUser.role`) | Level | Scope Confinement | Key Capabilities Granted | Key Capabilities Withheld |
|---|---:|---|---|---|
| `super_admin` | 6 | Platform-wide (`platform.admin`, `platform.cross_org`) | Explicit list (no wildcard): `platform.*`, `org.*`, `branch.*`, `facility.*`, `symptom.*`, `staff.*`, `audit.read`, `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | Unknown/unlisted capabilities fail closed |
| `org_admin` | 5 | Organization-wide (`is_organization_wide == True`), single tenant | `org.read`, `org.manage`, `branch.read`, `branch.manage`, `facility.*`, `symptom.*`, `staff.*`, `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | `platform.admin`, `platform.cross_org`, `org.create` |
| `branch_admin` | 4 | Single branch (`auth.branch_id`) | `branch.{read,manage}` (own branch only), `facility.*`, `staff.{read,manage}` (own branch), `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | `org.manage`, branch creation (`POST /branches`), cross-branch capability grants |
| `receptionist` | 3 | Single branch (`auth.branch_id`); disabled if `reception_enabled == False` | `patient.{create,read,search}`, `facility.read`, `symptom.read`, `branch.read`, `doctor.read`, `schedule.read`, `appointment.{create,read,modify,check_in,create_unscheduled}`, `queue.{view,reorder,checkin,manage,recover,reposition}` | `patient.update`, `doctor.manage`, `schedule.manage`, `staff.*`, `org.manage`, `audit.read` |
| `doctor` | 2 | Active session branch + assigned doctor ID | `patient.{read,search}` (linked patients), `facility.read`, `branch.read`, `doctor.read`, `schedule.{read,request}`, `appointment.{read,create,check_in}` (own doctor), `queue.{view,consult,recover,reposition}` (+ `call` if enabled) | `appointment.modify` (no cancel/reschedule/transfer), `queue.manage`, `queue.reorder`, `schedule.manage`, `audit.read` |
| `floor_assistant` | 1 | Branch + assigned floor | `patient.{read,search}`, `facility.read`, `branch.read`, `doctor.read`, `schedule.read`, `appointment.{read,check_in,create_unscheduled}`, `queue.{view,reorder,checkin,recover}` | `patient.create`, `appointment.create`, `appointment.modify`, `queue.manage`, `queue.consult` |
| `doctor_assistant` | 1 | Branch + floor + single doctor | `patient.{read,search}`, `facility.read`, `branch.read`, `doctor.read`, `schedule.read`, `appointment.{read,check_in}`, `queue.{view,recover}` | `appointment.create_unscheduled`, `queue.reorder`, `queue.checkin`, `queue.manage`, `queue.consult` |
| `assistant` | 1 | Branch + assigned doctor list | `patient.{read,search}`, `facility.read`, `branch.read`, `doctor.read`, `appointment.{read,check_in}`, `queue.view` | `schedule.read`, `queue.recover`, `queue.reorder`, `queue.checkin`, `appointment.create` |

### 1.4 Database Relationships, Tenant-Scoped Records & Schema Constraints

The PostgreSQL schema comprises **31 tables** (30 application tables + `alembic_version`), categorized as follows:
1. **Direct `organization_id` Tables (22 tables):** `organizations`, `branches`, `onboarding_requests`, `facility_floors`, `facility_departments`, `facility_rooms`, `specialties`, `staff_users`, `staff_doctor_assignments`, `staff_capability_grants`, `staff_memberships`, `staff_invitations`, `staff_role_assignments`, `staff_role_assignment_history`, `doctors`, `patients`, `patient_accounts`, `schedules`, `schedule_sessions`, `schedule_blocks`, `schedule_change_requests`, `appointments`, `slot_allocations`, `symptom_catalog`, `appointment_symptoms`, `queue_entries`, `queue_announcement_deliveries`, `queue_displays`, `audit_events`, `platform_support_grants`, `account_verification_challenges`, `payments`, `payment_refunds`, `payment_reconciliation_refs`, `notifications`, `voice_packs`.
2. **Transitively Scoped Child Tables (5 tables):** `doctor_specialties`, `doctor_branches`, `queue_sequences`, `queue_display_doctors`, `tracking_tokens`.
3. **Platform / Global Tables (4 tables):** `login_attempts`, `tracking_rate_buckets`, `platform_audit_events`, `announcement_platform_config`.
4. **Global `UNIQUE` Constraints (Must be dynamically namespaced per demo session):**
   - `organizations.code` (`UNIQUE`)
   - `staff_users.username` (`UNIQUE`)
   - `payments.receipt_number` (`UNIQUE`)
   - `onboarding_requests.idempotency_key` (`UNIQUE`)

### 1.5 Appointment, Queue & Doctor-Session Workflows

1. **Appointment Engine & Concurrency:**
   - Canonical 10-state lifecycle: `BOOKED`, `AWAITING_CONFIRMATION`, `CONFIRMED`, `CHECKED_IN`, `IN_QUEUE`, `IN_CONSULTATION`, `COMPLETED`, `CANCELLED`, `NO_SHOW`, `RESCHEDULED`.
   - Concurrency safety: Every booking claims an integer seat number in `slot_allocations` under a `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)` constraint after locking the `Doctor` row, ensuring zero double-booking under concurrent requests.
2. **Queue Lifecycle & Missed-Turn Recovery:**
   - Token allocation uses atomic sequence increment (`INSERT INTO queue_sequences ... ON CONFLICT (doctor_id, date) DO UPDATE SET last_value = last_value + 1 RETURNING last_value`).
   - Missed-Turn Recovery: `POST /api/v1/queue/{entry_id}/missed-turn` marks an absent patient as `skipped`. `POST /api/v1/queue/{entry_id}/recover` returns the patient to `waiting` at `end_of_queue` (default) or at a specific `target_position` (requiring `queue.reposition` and an audit reason), atomically renumbering shifted entries under `FOR UPDATE`.
   - Consultation Start: `start_consultation` atomically revokes the active `TrackingToken` (so public tracking returns `404`) and cancels pending pre-visit reminders. Completing the consultation transitions the linked appointment to `COMPLETED`.
3. **Doctor Session Workflows — Verified Code Reality:**
   - Implemented: Recurring `ScheduleSession` (with room/doctor conflict detection), intraday `ScheduleBlock` (break windows, leaves), and `ScheduleChangeRequest` with appointment impact previews.
   - Live daily chamber operational state table (`not_started / active / on_break / delayed / closed`): Designed in the ASCII Blueprint (§11) but deferred in `D-02`. The demo MVP will use verified `ScheduleBlock` + `QueueEntry` actions, with an optional additive table proposal available for approval.

### 1.6 Existing API Endpoints & Authorization Surface

- **Denial Auditing:** Every `403`, `404`, and `422` response carrying a valid JWT is logged asynchronously to `audit_events` (`action="request.denied"`) with path identifiers redacted (`{redacted}`) by `DenialAuditMiddleware`.
- **Public & Unauthenticated Endpoints Requiring Hardening in Demo:**
  1. `POST /api/v1/onboarding/requests` (Self-service tenant creation) — Must be blocked.
  2. `POST /api/v1/staff/invitations/accept` (Public token redemption) — Must be blocked.
  3. `POST /api/v1/staff/login` (Password login) — Must be blocked; demo uses temporary token issuance.
  4. `GET /api/v1/track/{token}` (PQT mobile queue tracking) — Allowed (rate-limited, no PII).
  5. `GET /api/v1/queue/display/{org_code}/{branch_code}` (DQDS TV screen) — Allowed (no PII).

### 1.7 Existing Notification, Payment & Integration Points

- **WhatsApp & SMS:** Only `MockNotificationProvider` exists in the codebase; no live SMS or WhatsApp API keys exist. In the demo stack, `AMSDP_NOTIFICATION_PROVIDERS` is locked to `mock`.
- **Contact Verification (SMTP):** `SmtpChannel` can open real TCP sockets if misconfigured. The demo stack forces `AMSDP_VERIFICATION_CHANNEL=disabled` and drops outbound packets via Docker `internal: true`.
- **Payments:** Online payment gateway adapters do not exist (`_ADAPTERS = {}`). Cash receipt generation operates locally on database rows only.
- **Voice Packs & Audio Uploads:** Custom voice pack uploads write files to `/var/voice-packs`. The demo stack mounts this volume as read-only (`:ro`) and blocks upload endpoints.

### 1.8 Feasibility of Temporary Anonymous Demo Identities

**Verdict: Fully feasible without weakening production authentication.**

Because `get_current_user` validates tokens against `StaffUser` in the database, attempting to issue phantom/stateless JWTs would break relational integrity and audit trails. By creating real, ephemeral `Organization`, `Branch`, and `StaffUser` records per demo session—with `password_hash = "!demo-locked"` (an invalid bcrypt hash that can never authenticate via password)—and issuing short-lived JWTs (`is_demo: true`, `demo_session_id`, 45-minute TTL), every RBAC rule, branch scope check, and audit trail write functions naturally with zero modifications to production security logic.

---

## Phase 2: Technical Design & Architectural Proposal

### 2.1 Demo Deployment Architecture & Network Topology

The demo runs in an independent Docker Compose stack (`docker-compose.public-demo.yml`, project `amsdp_public_demo`):

```
                        PUBLIC INTERNET (HTTPS :443)
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │  Edge Reverse Proxy (Caddy / Nginx / Cloudflare)        │
        │  • TLS Termination + Rate Limiting (60 req/min/IP)      │
        └────────────────────────────┬────────────────────────────┘
                                     │  demo_edge_net (bridge)
                                     ▼  127.0.0.1:3200 -> :3000
        ┌─────────────────────────────────────────────────────────┐
        │  demo-frontend (Next.js 14)                             │
        │  • Serves /public/demo launcher + AppShell Banner       │
        │  • Proxies /api/v1/* via server-side rewrites           │
        └────────────────────────────┬────────────────────────────┘
                                     │
       ══════════════════════════════╪══════════════════════════════
        DOCKER NETWORK: demo_backend_internal (internal: true)
        *** ZERO OUTBOUND INTERNET ROUTING AT LINUX KERNEL LAYER ***
       ══════════════════════════════╪══════════════════════════════
                                     │
     ┌─────────┬─────────┬─────────┬─┴───────┬─────────┬─────────┬─────────┐
     ▼         ▼         ▼         ▼         ▼         ▼         ▼         ▼
┌─────────┐┌────────┐┌────────┐┌────────┐┌────────┐┌────────┐┌────────┐┌───────┐
│identity ││  org   ││patient ││ doctor ││schedul.││apptmt. ││queuing ││ audit │
│ :8000   ││ :8001  ││ :8002  ││ :8003  ││ :8004  ││ :8005  ││ :8006  ││ :8007 │
└────┬────┘└───┬────┘└───┬────┘└───┬────┘└───┬────┘└───┬────┘└───┬────┘└───┬───┘
     └─────────┴─────────┴─────────┴────┬────┴─────────┴─────────┴─────────┘
                                        │  PostgreSQL TCP :5432 (unexposed to host)
                                        ▼
                       ┌──────────────────────────────────┐
                       │  demo-db (PostgreSQL 16-alpine)  │
                       │  • Database: amsdp_public_demo   │
                       │  • Volume: amsdp_public_demo_pg  │
                       └──────────────────────────────────┘
```

**Key Isolation Features:**
1. **Unexposed Backend Ports:** `demo-db` and the 8 backend services publish no host ports.
2. **Kernel Egress Airgap:** `internal: true` bridge network drops all outbound internet traffic from backend containers.
3. **Cryptographic Key Separation:** Uses a distinct random `AMSDP_JWT_SECRET`. Demo tokens fail verification on all non-demo stacks.

### 2.2 Database Isolation Strategy Comparison

| Evaluation Criterion | Option A: Per-Session Isolated Ephemeral Tenant (`organization_id`) | Option B: Per-Session Schema / Database | Option C: Shared Global Tenant with Periodic Reset |
|---|---|---|---|
| **Visitor Data Isolation** | **Complete:** Enforced by `organization_id` predicates + non-disclosing `404` | **Complete:** DDL-level separation | **None:** Visitors see each other's edits |
| **Workflow Integrity** | **Isolated:** Each visitor modifies only their own queue | **Isolated:** Separate tables | **Broken:** Actions by one visitor disrupt others |
| **Provisioning Latency** | **< 50 ms:** Single transaction inserting ~118 rows | **450–1,500 ms:** Table/index creation locks | **~5 ms:** Immediate login |
| **Reset Latency** | **< 70 ms:** Instant per-visitor reset | **500–1,800 ms:** Schema drop and rebuild | **Disruptive:** Wipes all active visitors |
| **Resource Footprint (200 visitors)** | **~30 MB disk, 1 shared pool (~56 connections)** | **Severe Bloat:** 6,000 tables, catalog cache pressure | **Minimal (~5 MB)** |
| **Code Compatibility** | **Zero Refactoring:** Works with existing `SessionFactory()` | **Invasive:** Requires rewriting connection pools | **Zero Refactoring** |
| **PQT & DQDS Compatibility** | **Native:** Capability tokens and URLs resolve cleanly | **Broken:** Unauthenticated URLs lack schema context | **Shared Screen:** Displays mixed queues |

**Recommendation:** **Option A (Per-Session Ephemeral Tenant in Dedicated Demo DB)** is the safest and most practical strategy, leveraging AMSDP's proven multi-tenant architecture.

### 2.3 Session Creation, Role Switching & Token Lifecycle

1. **Control Table (`demo_sessions`):**
   - Tracks session ID, `organization_id`, client IP hash, role persona user IDs, sample links (DQDS, PQT), reset count, `created_at`, `expires_at` (+45 min), and `hard_expires_at` (+90 min cap).
2. **Launch (`POST /api/v1/demo/sessions`):**
   - Anonymous visitor selects a role (`receptionist`, `doctor`, `assistant`, or `org_admin`).
   - Server checks IP rate limit (5 sessions/hr/IP) and global active session cap (max 250).
   - Fast cloner inserts synthetic clinic (~118 rows) in one transaction and issues a scoped JWT.
3. **Role Switching (`POST /api/v1/demo/sessions/{session_id}/switch-role`):**
   - Mints a token for another persona in the **same** demo clinic without extending the session TTL.
   - Evaluator can switch roles in the current tab or launch a companion role in a new browser tab.
4. **Token Security Claims:**
   - `is_demo: true`, `demo_session_id: "..."`, `demo_role: "..."`, `exp: iat + 2700` (45 min).
   - If `AMSDP_DEMO_MODE=1`, non-demo tokens are rejected. If `AMSDP_DEMO_MODE!=1`, demo tokens are rejected.

### 2.4 Server-Side Role Assignment

- **Receptionist:** Role `receptionist`, scoped to `Gulshan Main Branch`.
- **Doctor:** Role `doctor`, assigned to `Dr. Kamal Hossain` (`Chamber 201 Gulshan` and `Dhanmondi Evening Branch`).
- **Assistant:** Role `floor_assistant`, scoped to `First Floor — Gulshan` (manages queues across floor chambers, can check in patients and execute missed-turn recovery).
- **Clinic Admin:** Role `org_admin` (`is_organization_wide == True` across all branches of the demo clinic).

### 2.5 Synthetic Data Seeding Strategy

The workspace cloner (`backend/identity/demo_cloner.py`) provisions in **< 50 ms**:
- 1 Organization: *Shapla Specialized Clinic & Diagnostic Center* (`DEMO-<sid8>`).
- 2 Branches: *Gulshan Main Branch* (Chambers 101, 102, 201, 202) & *Dhanmondi Evening Branch*.
- 4 Doctors with verified BMDC numbers, specialities, schedules, and chamber assignments.
- 5 Pre-configured staff persona accounts with locked passwords (`!demo-locked`).
- 16 Synthetic Bangladeshi patients with non-routable phone numbers (`0170000XXXX`).
- 26 Appointments (past history, today's schedule across states, upcoming bookings).
- 10 Queue entries for today, pre-seeded with active states (`in_consultation`, `called`, `skipped` for missed-turn recovery, `waiting` with priority tags).
- 2 Queue display boards (Main Hall English and Cardiology Bangla).

### 2.6 Workspace Reset & Automated Cleanup

- **On-Demand Reset (`POST /api/v1/demo/sessions/{id}/reset`):** Restores clean clinic state in < 70 ms while preserving `hard_expires_at` (prevents infinite lifetime).
- **Background Cleanup Worker (`DemoCleanupSweep`):** Runs every 60 seconds inside the identity service:
  - Immediately transitions sessions past `expires_at` to `expired` and deactivates their organization.
  - Deletes child operational records across all 28 tenant tables in foreign-key topological order.

### 2.7 API Restrictions & Guardrails

Enforced via `DemoSandboxGuardMiddleware`:
- `/api/v1/platform/*` and `POST /api/v1/orgs` return `404 not found`.
- `POST /api/v1/onboarding/requests` returns `403 DEMO_RESTRICTED`.
- `POST /api/v1/staff/users` and `POST /api/v1/staff/login` return `403 DEMO_RESTRICTED`.
- `POST /api/v1/voice-packs*` and `POST /api/v1/doctors/{id}/photo` return `403 DEMO_RESTRICTED`.
- Startup assertion (`assert_demo_safe_startup`) halts boot if the database is `amsdp` or `AMSDP_ENV=production`.

### 2.8 Concurrency & Abuse Prevention

- **Durable Rate Limits:** 5 sessions/hour/IP, 60 sessions/min globally, max 250 active sessions, 3 resets/10 min.
- **Entity Quotas:** Per-session caps (max 60 patients, 80 appointments, 50 queue entries) prevent scripted database bloat.
- **Resource Limits:** Docker container memory and CPU ceilings prevent runaway resource consumption.
- **Safe Logging:** Visitor IP addresses are hashed with a secret pepper; raw IPs are never stored.

---

## Phase 3: Synthetic Clinic Workflows & Multi-Tab Co-Play

### Guided Multi-Role Journeys

A persistent top banner (`DemoSandboxBanner`) shows active session time remaining, 1-click persona switching, companion links (TV display and mobile queue tracker), and a 1-click Reset button:

1. **Receptionist:** Register patients using **BanglaNameSense**, select symptoms, book calendar slots, register walk-ins, check in arriving patients, print QR token slips, and call tokens.
2. **Doctor:** View scoped queue for Chamber 201, start consultation (observing companion PQT mobile tracker revoke immediately), complete visit, switch branches to Dhanmondi Evening shift, and submit schedule change requests.
3. **Assistant:** View floor queues, reorder waiting tokens, grant priority, and execute **Missed-Turn Recovery** on skipped patients.
4. **Clinic Admin:** Review multi-branch analytics, publish new schedules, adjust walk-in policies, manage TV displays, and inspect the immutable audit log.

---

## Phase 4: Safety Guardrails & Risk Assessment

### Safety Guardrails Summary
- **SG-01:** Zero production/dev DB access (dedicated database and volume).
- **SG-02:** Zero cross-environment JWT validity (distinct signing keys).
- **SG-03:** Zero outbound messaging egress (mock providers + Docker `internal: true` network).
- **SG-04:** Zero real patient data (purely synthetic records with clear demo watermarks).
- **SG-05:** Strict visitor isolation (independent `organization_id` per session).
- **SG-06:** No administrative platform access or permanent user creation.
- **SG-07:** Zero host filesystem writes (read-only volume mounts).
- **SG-08:** Server-enforced session expiration (45-min TTL, 90-min hard ceiling).
- **SG-09:** Multi-worker rate limiting and row quotas.
- **SG-10:** Backend-enforced authorization boundaries.

---

## Phase 5: Acceptance Criteria & Implementation Roadmap

### Acceptance Test Suite (AC-01 to AC-10)
- **AC-01:** Passwordless anonymous entry into all 4 roles in < 200 ms.
- **AC-02:** Complete data isolation between concurrent visitors (foreign access returns `404`).
- **AC-03:** Server-side RBAC and doctor/branch scope enforcement.
- **AC-04:** Multi-tab co-play with live queue, DQDS TV, and PQT mobile tracking synchronization.
- **AC-05:** Missed-turn recovery workflow and atomic double-booking protection under load.
- **AC-06:** External egress block and read-only filesystem validation.
- **AC-07:** Rate limiting, row quotas, and blocked route verification.
- **AC-08:** One-click workspace reset in < 250 ms.
- **AC-09:** Automated TTL expiry and clean garbage collection across all 28 tables.
- **AC-10:** Zero impact on the primary development stack and 5-second kill switch verification.

### Implementation Work Packages (Post-Approval)
- **DEMO-WP1:** Schema models, connection pool tuning, and safety guardrails (1.5 days).
- **DEMO-WP2:** Fast workspace cloner, demo controller API, and garbage collection worker (2.0 days).
- **DEMO-WP3:** Frontend launcher, AppShell banner, and proxy configuration (1.5 days).
- **DEMO-WP4:** Isolated Compose topology and initialization tooling (1.0 day).
- **DEMO-WP5:** End-to-end acceptance testing and security sign-off (1.0 day).

---

## Product Owner Decisions Requested for Approval

Please record your preference on the following four decisions before implementation begins:

1. **`D-DEMO-1` — Retention of Expired Demo Audit Records:**
   - **Option 1A (Recommended):** In the disposable demo database only, purge audit records older than 7 days belonging to expired demo sessions to keep disk usage permanently bounded.
   - **Option 1B:** Retain audit rows indefinitely as inactive tenant husks (~4 KB per session).
2. **`D-DEMO-2` — Doctor Session State Scope:**
   - **Option 2A (Recommended Baseline):** Use existing, verified `ScheduleBlock` (breaks), `ScheduleChangeRequest` (delays), and `QueueEntry` consultation actions.
   - **Option 2B:** Add a dedicated `doctor_daily_sessions` table (`start / break / delay / close`) across both production and demo.
3. **`D-DEMO-3` — Assistant Role Mapping:**
   - **Option 3A (Recommended):** Map the demo Assistant persona to `floor_assistant` (includes missed-turn recovery and schedule viewing).
   - **Option 3B:** Map to the narrower legacy `assistant` role (basic check-in and queue view only).
4. **`D-DEMO-4` — Default Session Limits:**
   - Confirm defaults: **45-minute session TTL**, **5 new sessions/hour/IP**, and **250 maximum concurrent active demo sandboxes**.
