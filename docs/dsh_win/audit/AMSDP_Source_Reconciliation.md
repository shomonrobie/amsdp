# AMSDP Source Reconciliation Report

**Document ID:** `AMSDP_Source_Reconciliation.md`  
**Date:** December 2026  
**Scope:** Comparative analysis and reconciliation of the six core AMSDP specification documents for public website representation.

---

## 1. Executive Summary and Scope

This document records the systematic reconciliation of the six foundational product and design documents for the **Automated Medical Service Delivery Platform (AMSDP)**. The purpose of this reconciliation is to establish an evidence-based factual baseline for AMSDP's public-facing feature inventory, website copy, and marketing communications in English and Bangla.

### 1.1 Source Documents Evaluated

All six required documents were located in the workspace under `docs/` and evaluated in full:

1. `AMSDP_Complete_ASCII_UI_UX_Blueprint.md` (Blueprint)  
   *Baseline:* Comprehensive ASCII wireframes, navigation flows, screen inventories, and detailed operational/analytics specifications (5,252 lines).
2. `AMSDP_Master_Feature_List_V2.0_Draft.md` (V2.0)  
   *Working baseline date:* 4 November 2026 (Historical draft baseline, 956 lines).
3. `AMSDP_Master_Feature_List_V2.1_Consolidated_Draft.md` (V2.1)  
   *Working baseline date:* 9 November 2026 (Consolidated draft incorporating PQV decisions, 1,393 lines).
4. `AMSDP_Master_Feature_List_V2.2_Consolidated_Draft.md` (V2.2)  
   *Working baseline date:* 9 November 2026 amendment (Consolidated draft with initial approved decisions, 1,425 lines).
5. `AMSDP_Master_Feature_List_V2.3_Consolidated_Draft.md` (V2.3)  
   *Working baseline date:* 9–10 November 2026 amendment (Consolidated draft adding BanglaNameSense and Missed-Turn Recovery approval, 1,583 lines).
6. `AMSDP_Master_Feature_List_V2.4_Modular_Healthcare_Platform_Edition.md` (V2.4)  
   *Document date:* 11 November 2026 (Modular Healthcare Platform Edition, preserving V2.3 and proposing optional clinical management and AI clinical assistant, 2,723 lines).

---

## 2. Version-by-Version Evolution and Analysis

### 2.1 V2.0 Draft (4 November 2026)
- **Positioning:** Facility-centric, lightweight appointment management SaaS for Bangladeshi hospitals, clinics, and independent doctor chambers.
- **Core Scope:** Pure appointment scheduling, walk-in handling, queue operations, receptionist/assistant workflows, and basic operational reporting.
- **Key Constraints:** Strictly excluded electronic medical records (EMR), prescriptions, billing, payment gateways, diagnostic lab testing, and patient accounts.
- **Status of Features:** Nearly all capabilities were tagged as `PROPOSED` for product owner review.
- **Late Addition:** Carried an initial addendum on 2026-11-08 reflecting early concepts for Patient Queue Visibility (PQV).

### 2.2 V2.1 Consolidated Draft (9 November 2026)
- **Methodological Advance:** Introduced a formal dual-axis evaluation framework distinguishing **Product Approval** (`APPROVED`, `PROPOSED`, `DEFERRED`, `EXCLUDED`, `PENDING DECISION`) from **Implementation State** (`COMPLETED (reported)`, `PARTIAL / HARDENING REQUIRED`, `PENDING`, `BLOCKED / DEPENDENCY`, `NOT AUTHORIZED`).
- **Incorporation of PQV Addendum (§25):** Formally incorporated Digital Doctor Queue Display (DQDS) and Personal Queue Tracking (PQT) as approved P0 scope.
- **Notification Scope (§25.6):** Defined two-stage operational notifications (N1 Booking Confirmation and N2 Pre-Visit Reminder / Queue Turn Protection) as approved P0 product scope, while noting external provider dependency and zero live provider integration.
- **Approval & Evidence Register (§26):** Established milestones M1–M7 as the reported core foundation, flagged M8 cloud deployment as planning-only (not authorized), and detailed M9 PQV implementation readiness.
- **Decision on Missed-Turn Recovery (§25.7):** Explicitly classified as `NOT APPROVED FOR MVP` on 8 November 2026.

### 2.3 V2.2 Consolidated Draft (9 November 2026 Amendment)
- **Key Delta:** Reconciled product owner decision on Missed-Turn Recovery (§25.8).
- **Missed-Turn Recovery Approved:** Formally reversed the 8 November deferral. Product owner approved the limited, staff-confirmed Missed-Turn Recovery workflow for MVP (P0), governed by Business Rules V1.1 §27A.
- **Rules:** An absent patient's turn is deferred to the end of the active queue (or staff-overridden with audit); original appointment and token history are preserved; patients are never marked `NO_SHOW` automatically simply for waiting remotely.

### 2.4 V2.3 Consolidated Draft (9–10 November 2026 Amendment)
- **Key Delta:** Added **BanglaNameSense** (§25.8; renumbered Missed-Turn Recovery to §25.9).
- **BanglaNameSense Approved (P0 - MVP):** Feature ID `AMSDP-FEATURE-BANGLANAMESENSE-MVP-2026-11-10`. A local, client-side Bangla-first patient-name suggestion and autocomplete capability using a 718-record dataset (701 distinct Bangla names).
- **Architecture & Safety Constraints:** Strictly frontend-based; no backend API queries per keystroke; no third-party AI services; no gender-based filtering; manual name entry always available and never overridden; zero disclosure of private patient records.

### 2.5 V2.4 Modular Healthcare Platform Edition (11 November 2026)
- **Architectural Expansion:** Evolved product architecture into two distinct families:
  1. *Practice Operations:* Foundational AMSDP Core (appointments, queues, walk-ins, PQV, operational notifications, reports).
  2. *Clinical Management and Intelligence:* Optional, separately activatable clinical family (Clinical Records & Consultation, Digital Prescription, Patient Medical History, AI Clinical Assistant).
- **Governance & Change Control:** Preserved the complete V2.3 baseline verbatim in Part VIII. Added an explicit governance mandate:
  - V2.4 is **NOT APPROVED AS A WHOLE**.
  - Clinical Management and AI Clinical Assistant are **PROPOSED PRODUCT EXPANSIONS** for owner review.
  - They do **not** authorize implementation, deployment, expenditure, commit, push, or merge.
  - The hackathon MVP remains strictly focused on AMSDP Core / Practice Operations.
  - AMSDP Core remains fully operational without any clinical module. Digital Prescription works without AI. AI Clinical Assistant requires active Clinical Management and explicit doctor review/approval.
- **Scope Amendment to Exclusions:** Clinical notes and prescriptions, previously excluded from the entire product in V2.0–V2.3, are now excluded only from *AMSDP Core*, but recognized as candidates for the optional *Clinical Management* add-on.

### 2.6 ASCII UI/UX Blueprint
- **Scope & Depth:** 5,252 lines of comprehensive wireframes, forms, modal dialogs, tables, and navigation architecture covering all six staff roles, public screens, and platform administration.
- **Key Contributions:**
  - Concrete layout and workflows for Organization Onboarding Wizard (10 steps).
  - Facility floor and room/chamber hierarchy, doctor-room assignment, and room conflict detection.
  - Live Doctor Session Management (Start, Break, Delay, Emergency/Priority, Close).
  - Public Daily Queue Display (DQDS) specifications: consolidated multi-chamber floor TV display and individual chamber display; token-only, room-centric, zero patient PII.
  - Assistant and Doctor dedicated workspaces.
  - AMSDP Analytics Specification V1.0 (§§1–17, lines 3539–4521): event-driven operational intelligence, formula dictionary, CSV/PDF/Excel export controls, data retention, and strict boundary rules (operational only; no clinical quality or financial assessment).

---

## 3. Reconciliation Matrix of Key Product Capabilities

| Functional Area | V2.0 Draft | V2.1 Draft | V2.2 Draft | V2.3 Draft | V2.4 Modular Ed. | ASCII Blueprint | Reconciled Public Status |
|---|---|---|---|---|---|---|---|
| **Core Appointment Engine (Slot, Serial, Hybrid)** | Proposed | Approved Core | Approved Core | Approved Core | Approved Core | Fully Specified | **Publish Now** (Core capability) |
| **Walk-In Registration & 4 Placement Policies** | Proposed | Finalized | Finalized | Finalized | Finalized | Fully Specified | **Publish Now** (Core capability) |
| **Live Queue Board & Drag-and-Drop Reordering** | Proposed | Finalized | Finalized | Finalized | Finalized | Fully Specified | **Publish Now** (Core capability) |
| **Missed-Turn Recovery Workflow** | Proposed (Addendum) | Not Approved (MVP) | **Approved P0** | **Approved P0** | **Approved P0** | Workflow Mapped | **Publish Now** (Approved core workflow) |
| **BanglaNameSense (Bangla Name Autocomplete)** | Not Present | Not Present | Not Present | **Approved P0** | **Approved P0** | Registration Form | **Publish Now** (Approved P0 feature) |
| **Personal Queue Tracking (PQT - QR/URL)** | Proposed (Addendum) | **Approved P0** | **Approved P0** | **Approved P0** | **Approved P0** | URL/Token Rules | **Publish Now** (Approved core capability) |
| **Daily Queue Display (DQDS - TV Screen)** | Proposed (Addendum) | **Approved P0** | **Approved P0** | **Approved P0** | **Approved P0** | Wireframes §15 | **Publish Now** (Approved display capability) |
| **Two-Stage Notifications (WhatsApp & SMS)** | Proposed (Addendum) | Approved P0 Scope | Approved P0 Scope | Approved P0 Scope | Approved P0 Scope | Config Wireframes | **Publish After Confirmation** (Blocked on telecom/Meta provider accounts) |
| **Advanced Multi-Display DQDS Management** | Not Present | Deferred | Deferred | Deferred | Deferred | Section 13 | **Publish After Confirmation** (Later-phase enhancement) |
| **Operational Analytics & Export** | Basic Proposed | Basic Approved | Basic Approved | Basic Approved | Analytics Spec | Full Spec §1–17 | **Publish Now** (Operational metrics only) |
| **Doctor & Assistant Dedicated Workspaces** | Proposed | Approved Roles | Approved Roles | Approved Roles | Approved Roles | Full Layouts | **Publish Now** (Role-based access) |
| **Multi-Branch & Floor/Room Management** | Proposed | Core / Optional | Core / Optional | Core / Optional | Core / Optional | Detailed Screens | **Publish Now** (Core with optional depth) |
| **Clinical Records & Consultation Documentation** | Excluded | Excluded | Excluded | Excluded | Proposed Module | Mentioned in V2.4 | **Publish After Confirmation** (Proposed optional module; not approved/built) |
| **Digital Prescription Module** | Excluded | Excluded | Excluded | Excluded | Proposed Module | Mentioned in V2.4 | **Publish After Confirmation** (Proposed optional module; not approved/built) |
| **AI Clinical Assistant (Audio/Notes/Suggestions)** | Excluded | Excluded | Excluded | Excluded | Proposed Premium | Mentioned in V2.4 | **Do Not Advertise Yet** (High-risk proposal; unapproved; no safety certification) |
| **Patient Accounts / Self-Service Portal / Mobile App** | Excluded | Excluded | Excluded | Excluded | Excluded | Excluded | **Do Not Advertise** (Permanent exclusion) |
| **Payment Gateways (bKash, Nagad, Cards)** | Excluded | Excluded | Excluded | Excluded | Excluded | Excluded | **Do Not Advertise** (Permanent exclusion; external confirmation only) |
| **Laboratory, Pharmacy & Billing Systems** | Excluded | Excluded | Excluded | Excluded | Excluded | Excluded | **Do Not Advertise** (Permanent exclusion; out of scope) |

---

## 4. Reconciliation of Conflicts and Scope Ambiguities

### 4.1 Conflict: Appointment-Only SaaS vs. Modular Healthcare Platform
- **Source Conflict:** V2.0–V2.3 explicitly declare that AMSDP is an appointment system and that clinical notes, prescriptions, and medical histories are strictly *excluded*. V2.4 amends this by introducing an optional Clinical Management product family.
- **Reconciliation Decision:** 
  1. The public website must present AMSDP's primary, ready-to-deploy identity as a **facility-centric appointment and queue management platform**.
  2. Core appointment operations must never be conflated with clinical software or hospital management systems (HMS).
  3. Clinical records and digital prescriptions may be referenced only as **future optional expansions** subject to separate activation and business confirmation.
  4. AI clinical documentation and medication suggestions must **not** be advertised as existing or available features.

### 4.2 Conflict: Missed-Turn Recovery Status
- **Source Conflict:** V2.1 §25.7 marked Missed-Turn Recovery as `NOT APPROVED FOR MVP`. V2.2 §25.8 and V2.3 §25.9 formally reversed this, marking it `APPROVED P0/MVP`.
- **Reconciliation Decision:** Follow the higher-version authoritative approval. Missed-Turn Recovery is treated as an approved core queue workflow. In public copy, explain it as a staff-managed capability that protects patients who step out of the waiting room from losing their place entirely.

### 4.3 Conflict: Live Notifications vs. Provider Dependency
- **Source Conflict:** V2.1–V2.4 approve WhatsApp and SMS two-stage notifications (N1 confirmation, N2 pre-visit reminder) as P0 product scope. However, Section 26.7 records that no provider account, sender ID, or live integration exists, and that the platform must function 100% without messaging.
- **Reconciliation Decision:** 
  1. Do not claim that live automated WhatsApp or SMS delivery is guaranteed or active out of the box.
  2. Describe automated messaging as an **optional, provider-dependent communication add-on** that facilities can configure with supported aggregators.
  3. Emphasize that appointment booking and personal queue tracking (via web link or QR code) work independently without SMS or WhatsApp.

### 4.4 Conflict: Patient Queue Tracking (PQT) vs. Patient Portal
- **Source Ambiguity:** Non-technical readers might confuse PQT (a mobile web tracking link) with a patient portal or mobile app.
- **Reconciliation Decision:** 
  1. Clearly state that PQT requires **no account, no password, and no app installation**.
  2. Explain that patients access their real-time token status via an unguessable web link or by scanning the QR code printed on their appointment slip.
  3. Emphasize data privacy: the tracking page shows only the token number, doctor name, current token serving, and estimated wait time—never the patient's personal identifying information.

---

## 5. Precedence Rules and Evidence Standards

For the creation of public website content, the following precedence rules apply:
1. **Explicit Exclusions Govern:** Any capability explicitly excluded in V2.0–V2.3 (e.g., patient accounts, payment processing, clinical triage, lab ordering) remains strictly prohibited from public claims, regardless of speculative references elsewhere.
2. **Approval Overrides Proposals:** Features tagged as `APPROVED` or `FINALIZED` in V2.3/V2.4 form the core of publishable content. Capabilities tagged as `PROPOSED` (including all of V2.4 Part VII) must be qualified or withheld.
3. **Implementation Honesty:** As mandated by V2.1–V2.4 §27, no unverified claims regarding percentage wait-time reductions, pilot successes, or quantified cost savings may be published without empirical facility data.
4. **Data Privacy and Medical Safety:** AMSDP must never be described as providing medical advice, diagnostic assistance, or clinical decision support. Public waiting-room displays (DQDS) must always be described as token-only, protecting patient confidentiality.
