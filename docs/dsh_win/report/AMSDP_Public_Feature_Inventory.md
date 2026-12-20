# AMSDP Public Feature Inventory

**Document ID:** `AMSDP_Public_Feature_Inventory.md`  
**Date:** December 2026  
**Scope:** Comprehensive internal inventory and traceability register of candidate features extracted from all six core AMSDP specification documents.

---

## 1. Inventory Overview and Evaluation Method

This inventory establishes full traceability between AMSDP's engineering and architectural specifications and its public website representations. Every candidate feature has been evaluated on:

1. **Feature Name and Functional Description:** What the feature concretely does.
2. **Intended User or Role:** Super Admin, Organization Admin, Branch Admin, Receptionist, Doctor, Assistant, Patient, or Attendant.
3. **Operational Problem Addressed:** The real-world healthcare facility or patient friction it resolves in Bangladesh.
4. **Product Area / Module:** The system subsystem responsible for the feature.
5. **Source Document & Section:** Traceable reference across the six analyzed documents:
   - `AMSDP_Complete_ASCII_UI_UX_Blueprint.md` [Blueprint]
   - `AMSDP_Master_Feature_List_V2.0_Draft.md` [V2.0]
   - `AMSDP_Master_Feature_List_V2.1_Consolidated_Draft.md` [V2.1]
   - `AMSDP_Master_Feature_List_V2.2_Consolidated_Draft.md` [V2.2]
   - `AMSDP_Master_Feature_List_V2.3_Consolidated_Draft.md` [V2.3]
   - `AMSDP_Master_Feature_List_V2.4_Modular_Healthcare_Platform_Edition.md` [V2.4]
6. **Specification / Approval Status:** `Implemented (reported)`, `Approved Design`, `Proposed / Unapproved`, `Optional / Add-on`, `Deferred`, or `Excluded`.
7. **Dependencies and Limitations:** Infrastructure, hardware, third-party services, or policy requirements.
8. **Public Website Suitability:** 
   - **Suitable to publish now** (Core ready capability)
   - **Publish only after confirmation** (Plausible, requires business/integration confirmation)
   - **Do not advertise yet / Excluded** (Unapproved, high-risk, or strictly out of scope)

---

## 2. Feature Inventory by Functional Module

### Module 1: Facility Onboarding & Tenant Administration

#### 1.1 Multi-Tenant Organization Workspace
- **Description:** Dedicated, isolated workspace for each healthcare facility (hospital, clinic, or private doctor chamber) ensuring complete separation of staff accounts, doctor schedules, and patient records.
- **Intended Role:** Super Admin, Organization Admin.
- **Operational Problem:** Cross-contamination of facility records; privacy violations between competing healthcare practices.
- **Product Area:** Tenant Management / Platform Security.
- **Source Reference:** V2.0 §5.1–5.2; V2.1 §5.1–5.2, §26.3; V2.3 §5.1–5.2, §26.3; Blueprint §1, §3.1–3.2.
- **Status:** Approved Core Design / Reported Implemented (M1–M2).
- **Dependencies/Limitations:** Strict database isolation required; no cross-organization data access permitted.
- **Public Suitability:** **Suitable to publish now.**

#### 1.2 Subscription Lifecycle & Read-Only Expiry
- **Description:** Subscription tier management with configurable limits (doctors, branches, staff). Upon expiry, accounts enter a graceful read-only state, preserving historical records without immediate data loss.
- **Intended Role:** Super Admin, Organization Admin.
- **Operational Problem:** Abrupt data lockouts or catastrophic data loss when a subscription expires.
- **Product Area:** Subscription Management.
- **Source Reference:** V2.0 §19; V2.1 §19; V2.3 §19; Blueprint §12, §20.
- **Status:** Approved Platform Capability; plan details configurable.
- **Dependencies/Limitations:** Policy decision required on exact grace period durations.
- **Public Suitability:** **Suitable to publish now** (focus on secure data retention and continuous access).

#### 1.3 Comprehensive Activity & Audit Logging
- **Description:** Automated, tamper-resistant logging of all significant staff actions, including appointment creation, rescheduling, cancellations, queue overrides, and permission changes.
- **Intended Role:** Organization Admin, Branch Admin.
- **Operational Problem:** Inability to investigate operational discrepancies, unauthorized cancellations, or staff disputes.
- **Product Area:** Audit & Security.
- **Source Reference:** V2.0 §17.3; V2.1 §17.3; V2.3 §17.3; Blueprint §13, §23.
- **Status:** Approved Core Design / Reported Implemented.
- **Dependencies/Limitations:** Storage retention policies apply.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 2: Multi-Branch & Facility Structure Management

#### 2.1 Multi-Branch Management
- **Description:** Centralized management of multiple physical branches under a single organization account, allowing shared patient files across locations while maintaining location-specific appointments.
- **Intended Role:** Organization Admin, Branch Admin.
- **Operational Problem:** Fragmented patient histories when clinics operate multiple branches across a city or district.
- **Product Area:** Branch Management.
- **Source Reference:** V2.0 §6.1; V2.1 §6.1, §26.3; V2.3 §6.1, §26.3; Blueprint §3.3–3.4, §14.
- **Status:** Approved Core Architecture.
- **Dependencies/Limitations:** Branches are locations within one tenant, not separate organizations.
- **Public Suitability:** **Suitable to publish now.**

#### 2.2 Flexible Chamber, Floor & Room Hierarchy
- **Description:** Optional structural hierarchy mapping floors, consultation rooms, and doctor chambers. Single-chamber clinics can bypass room hierarchy entirely without friction.
- **Intended Role:** Facility Administrator, Operations Manager.
- **Operational Problem:** Complex software forcing solo doctor practices to configure enterprise hospital floor plans.
- **Product Area:** Facility Configuration.
- **Source Reference:** V2.1 §6.1; V2.3 §6.1; Blueprint §5 (lines 855–892), §1–2 (lines 1084–1193).
- **Status:** Approved Core with Optional Depth.
- **Dependencies/Limitations:** Hierarchy is strictly optional for single-chamber setups.
- **Public Suitability:** **Suitable to publish now.**

#### 2.3 Doctor-to-Room Assignment & Conflict Detection
- **Description:** Staff can assign doctors to specific chambers or consultation rooms for specific sessions. The system flags chamber scheduling conflicts automatically.
- **Intended Role:** Branch Admin, Receptionist, Assistant.
- **Operational Problem:** Two doctors arriving at the clinic assigned to the same physical chamber simultaneously.
- **Product Area:** Facility Operations / Chamber Scheduling.
- **Source Reference:** Blueprint §3 (lines 1194–1243), §4 (lines 1244–1260).
- **Status:** Approved UI/UX Design.
- **Dependencies/Limitations:** Requires facility room setup.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 3: Staff Roles & Access Control

#### 3.1 Six Canonical Role-Based Workspaces
- **Description:** Dedicated interfaces tailored to six specific operational roles: Platform Super Admin, Organization Admin, Branch Admin, Receptionist, Doctor, and Assistant.
- **Intended Role:** All facility staff.
- **Operational Problem:** Cluttered interfaces exposing administrative configuration to assistants or medical queue data to receptionists.
- **Product Area:** Identity & Access Management (RBAC).
- **Source Reference:** V2.0 §5, §13; V2.1 §5, §13, §26.2; V2.3 §5, §13, §26.2; Blueprint §1.1, §17, §1–4 (lines 2066–3056).
- **Status:** Approved Core Architecture / Reported Implemented.
- **Dependencies/Limitations:** Role boundaries enforced at server level.
- **Public Suitability:** **Suitable to publish now.**

#### 3.2 Assistant-to-Doctor Scoping
- **Description:** Reception staff or personal assistants can be assigned to one or more specific doctors, restricting their view and queue management actions solely to those assigned doctors.
- **Intended Role:** Organization Admin, Assistant.
- **Operational Problem:** Personal assistants viewing or interfering with other doctors' sensitive patient lists.
- **Product Area:** Staff Management.
- **Source Reference:** V2.0 §13.3; V2.1 §13.3; V2.3 §13.3; Blueprint §4 (lines 2813–3036).
- **Status:** Approved Role Feature.
- **Dependencies/Limitations:** Scoped within an organization.
- **Public Suitability:** **Suitable to publish now.**

#### 3.3 Optional Doctor Login
- **Description:** Doctors can log in on mobile or desktop to view their real-time queue and schedule, but a doctor login is not required for the facility to operate their appointment queue.
- **Intended Role:** Doctor.
- **Operational Problem:** Doctors refusing to use complex software, blocking facility-wide adoption.
- **Product Area:** Doctor Workspace.
- **Source Reference:** V2.0 §5.4; V2.1 §5.4; V2.3 §5.4; Blueprint §3 (lines 2594–2812).
- **Status:** Approved Optional Workflow.
- **Dependencies/Limitations:** Read-only queue view or consultation status toggle.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 4: Patient Registration & Identity Intake

#### 4.1 Quick Patient Registration (Name + Mobile)
- **Description:** Rapid front-desk intake requiring only the patient's name and mobile number. Patient age may be recorded; date of birth is optional.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Long intake forms creating front-desk queues and delayed appointment booking.
- **Product Area:** Patient Intake.
- **Source Reference:** V2.0 §7.1; V2.1 §7.1, §26.7; V2.3 §7.1, §26.7; Blueprint §6.2.
- **Status:** Approved Core / Implemented (Migration `3c8e5d0a9b2f_add_patient_age.py`).
- **Dependencies/Limitations:** Name and mobile are mandatory; DOB is never fabricated if only age is provided.
- **Public Suitability:** **Suitable to publish now.**

#### 4.2 Shared Mobile Numbers for Families
- **Description:** Support for multiple family members (e.g., children, elderly parents) sharing a single contact mobile number under distinct patient records.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Bangladeshi families sharing one mobile phone, causing software that mandates unique mobile numbers per patient to reject bookings or overwrite records.
- **Product Area:** Patient Management.
- **Source Reference:** V2.0 §7.3; V2.1 §7.3; V2.3 §7.3; Blueprint §6.1.
- **Status:** Approved Core Requirement.
- **Dependencies/Limitations:** Staff confirms identity before booking.
- **Public Suitability:** **Suitable to publish now.**

#### 4.3 Duplicate Patient Detection & Warning
- **Description:** Real-time warning alert when a newly entered patient matches an existing name or mobile number, allowing staff to select the existing record while prohibiting automatic merging.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Duplicate patient profiles bloating records without staff awareness, or automated algorithms incorrectly merging different individuals.
- **Product Area:** Patient Management.
- **Source Reference:** V2.0 §7.4; V2.1 §7.4; V2.3 §7.4; Blueprint §6.3, §16 (lines 1659–1693).
- **Status:** Approved Core Capability.
- **Dependencies/Limitations:** Staff retains manual override; automated merging prohibited.
- **Public Suitability:** **Suitable to publish now.**

#### 4.4 BanglaNameSense (Bangla Name Autocomplete)
- **Description:** Intelligent, client-side autocomplete assistant providing real-time Bangla patient name suggestions as staff type, supporting Bangla prefix matching, multi-word matching, and English alias search.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Slow, error-prone Bangla name typing on physical or virtual keyboards during high-volume registration.
- **Product Area:** Patient Intake / Localization.
- **Source Reference:** V2.3 §25.8; V2.4 §25.8; Feature ID `AMSDP-FEATURE-BANGLANAMESENSE-MVP-2026-11-10`.
- **Status:** Approved P0 / MVP Inclusion.
- **Dependencies/Limitations:** Embedded 718-record dataset; runs locally in browser; manual entry always supported; no external AI calls.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 5: Appointment Scheduling & Capacity Engine

#### 5.1 Three Flexible Appointment Models (Slot, Serial, Hybrid)
- **Description:** Configurable scheduling models supporting:
  1. *Time-Slot Model:* Fixed time intervals (e.g., 10:00 AM, 10:15 AM).
  2. *Serial/Token Model:* Sequential daily queue numbers (Serial 01, Serial 02).
  3. *Hybrid Model:* Time windows paired with internal sequential tokens (e.g., 5:00 PM – 6:00 PM batch).
- **Intended Role:** Organization Admin, Receptionist, Doctor.
- **Operational Problem:** Rigid software forcing fixed time slots onto Bangladeshi clinics that operate strictly on daily serials.
- **Product Area:** Appointment Scheduling Engine.
- **Source Reference:** V2.0 §8.2; V2.1 §8.2; V2.3 §8.2; Blueprint §7.2, §8.
- **Status:** Approved Core Engine.
- **Dependencies/Limitations:** Configured per doctor or facility.
- **Public Suitability:** **Suitable to publish now.**

#### 5.2 Atomic Double-Booking & Capacity Protection
- **Description:** Concurrency-safe capacity validation that prevents staff from accidentally overbooking slots or serials during simultaneous phone calls or walk-ins.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Two receptionists booking the same serial number simultaneously, causing patient arguments.
- **Product Area:** Appointment Engine / Data Concurrency.
- **Source Reference:** V2.0 §8.5; V2.1 §8.5, §26.4; V2.3 §8.5, §26.4; Blueprint §17 (lines 1694–1715).
- **Status:** Approved Core Safety Rule.
- **Dependencies/Limitations:** Overbooking is configurable but disabled by default.
- **Public Suitability:** **Suitable to publish now.**

#### 5.3 Canonical 10-State Appointment Lifecycle
- **Description:** Transparent lifecycle tracking through ten standardized states: `BOOKED`, `AWAITING_CONFIRMATION`, `CONFIRMED`, `CHECKED_IN`, `IN_QUEUE`, `IN_CONSULTATION`, `COMPLETED`, `CANCELLED`, `NO_SHOW`, and `RESCHEDULED`.
- **Intended Role:** Receptionist, Assistant, Doctor.
- **Operational Problem:** Ambiguity over whether a patient has arrived, is waiting in the lobby, or is currently with the doctor.
- **Product Area:** Appointment Lifecycle.
- **Source Reference:** V2.0 §8.3; V2.1 §8.3; V2.3 §8.3; Blueprint §10 (lines 490–528).
- **Status:** Approved Core State Machine.
- **Dependencies/Limitations:** State transitions enforce role permissions (e.g., receptionists cannot mark consultation complete).
- **Public Suitability:** **Suitable to publish now.**

#### 5.4 Traceable Rescheduling & Cancellation
- **Description:** Moving an appointment preserves the original record and creates a linked replacement. Cancellations mandate an operational reason.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Staff silently overwriting appointment dates, destroying historical audit trails and patient dispute records.
- **Product Area:** Appointment Operations.
- **Source Reference:** V2.0 §8.4; V2.1 §8.4; V2.3 §8.4; Blueprint §7.1–7.2, §8 (lines 1358–1415).
- **Status:** Approved Core Requirement.
- **Dependencies/Limitations:** Cross-organization rescheduling prohibited.
- **Public Suitability:** **Suitable to publish now.**

#### 5.5 External Advance-Payment Status Holding
- **Description:** Allows clinics requiring advance booking deposits (via bKash/Nagad/cash outside the platform) to place appointments in `AWAITING_CONFIRMATION` until staff manually verify the payment.
- **Intended Role:** Receptionist.
- **Operational Problem:** Facilities turning away advance bookings because their software requires integrated payment gateways they do not have.
- **Product Area:** Appointment Workflow.
- **Source Reference:** V2.0 §15; V2.1 §15; V2.3 §15.
- **Status:** Approved Core Workflow.
- **Dependencies/Limitations:** AMSDP does not process money, store transaction IDs, or integrate payment APIs.
- **Public Suitability:** **Suitable to publish now** (clearly framed as an operational status flag, not payment processing).

---

### Module 6: Walk-In Management & Flow Policies

#### 6.1 Fast Front-Desk Walk-In Intake
- **Description:** Simplified one-screen registration for patients arriving without prior bookings, immediately assigning them a queue token and printing or displaying their details.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Complex software requiring full booking workflows for emergency or walk-in patients arriving at the desk.
- **Product Area:** Walk-In Management.
- **Source Reference:** V2.0 §10.1; V2.1 §10.1; V2.3 §10.1; Blueprint §5.1–5.3 (lines 1261–1330).
- **Status:** Approved Core Capability.
- **Dependencies/Limitations:** Requires active doctor session.
- **Public Suitability:** **Suitable to publish now.**

#### 6.2 Four Configurable Walk-In Queue Placement Policies
- **Description:** Facilities can configure how walk-ins blend into the daily queue:
  1. *End of Queue:* Added after all booked appointments.
  2. *First-Come, First-Served (FCFS):* Placed based on arrival timestamp.
  3. *Reserved Capacity:* Allocated to predefined slots reserved for walk-ins.
  4. *Staff-Controlled Placement:* Receptionist manually chooses queue position.
- **Intended Role:** Facility Administrator, Receptionist.
- **Operational Problem:** Walk-in patients unfairly displacing booked patients or causing chaotic waiting room disputes.
- **Product Area:** Queue Configuration.
- **Source Reference:** V2.0 §10.2; V2.1 §10.2; V2.3 §10.2; Blueprint §6 (lines 1331–1357).
- **Status:** Approved Core Policy Engine.
- **Dependencies/Limitations:** Reserved capacity defaults to zero.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 7: Live Queue & Chamber Flow Management

#### 7.1 Unified Chamber Queue
- **Description:** Consolidates advance bookings, phone appointments, walk-ins, and rescheduled patients into a single live queue per doctor session.
- **Intended Role:** Assistant, Receptionist, Doctor.
- **Operational Problem:** Staff tracking appointments across multiple disparate paper registers or spreadsheets.
- **Product Area:** Queue Engine.
- **Source Reference:** V2.0 §11.1; V2.1 §11.1; V2.3 §11.1; Blueprint §9.1.
- **Status:** Approved Core.
- **Dependencies/Limitations:** Operates per active doctor session.
- **Public Suitability:** **Suitable to publish now.**

#### 7.2 One-Page Daily Appointment Board
- **Description:** A high-speed, single-screen dashboard enabling front-desk staff to search patients, check in arrivals, reorder queues, and view doctor status without changing pages.
- **Intended Role:** Receptionist, Assistant.
- **Operational Problem:** Constant page reloads and multi-tab navigation slowing down front-desk operations during peak hours.
- **Product Area:** Staff Front-Desk Interface.
- **Source Reference:** V2.0 §12; V2.1 §12; V2.3 §12; Blueprint §12.1–12.4.
- **Status:** Approved Core Product Direction.
- **Dependencies/Limitations:** Responsive for touch tablets and desktop mouse.
- **Public Suitability:** **Suitable to publish now.**

#### 7.3 Audited Queue Reordering (Drag-and-Drop / Step Controls)
- **Description:** Authorized staff can move patients up or down the queue via touch drag-and-drop or step buttons. Every position change is audited and **never alters the original scheduled appointment time**.
- **Intended Role:** Assistant, Receptionist.
- **Operational Problem:** Accommodating urgent patients or late arrivals without losing track of original appointment slots or who made the change.
- **Product Area:** Queue Management.
- **Source Reference:** V2.0 §11.2, §12.3; V2.1 §11.2, §12.3; V2.3 §11.2, §12.3; Blueprint §9.1.
- **Status:** Approved Core Workflow.
- **Dependencies/Limitations:** Moving queue position alters turn order, not scheduled booking time.
- **Public Suitability:** **Suitable to publish now.**

#### 7.4 Missed-Turn Recovery Workflow
- **Description:** When an absent patient misses their called token, staff can mark them temporarily deferred, placing them at the end of the active queue (or staff-assigned position) rather than cancelling them.
- **Intended Role:** Assistant, Receptionist.
- **Operational Problem:** Patients stepping out for prayer or refreshments losing their appointment entirely and demanding manual re-registration.
- **Product Area:** Queue Recovery.
- **Source Reference:** V2.2 §25.8; V2.3 §25.9; V2.4 §25.9; Business Rules V1.1 §27A.
- **Status:** Approved P0 / MVP Requirement.
- **Dependencies/Limitations:** Staff-confirmed; never automated; preserves original history.
- **Public Suitability:** **Suitable to publish now.**

#### 7.5 Staff Emergency & Priority Overrides
- **Description:** Authorized staff can flag emergency or vulnerable patients for immediate chamber access. The action requires a reason and is fully logged.
- **Intended Role:** Assistant, Branch Admin, Doctor.
- **Operational Problem:** Critical patients needing immediate doctor attention while staff lack a safe way to adjust queue order.
- **Product Area:** Queue Management.
- **Source Reference:** V2.0 §11.4; V2.1 §11.4; V2.3 §11.4.
- **Status:** Approved Core Feature.
- **Dependencies/Limitations:** Operational override only; AMSDP does not perform clinical triage.
- **Public Suitability:** **Suitable to publish now.**

---

### Module 8: Patient Queue Visibility (PQV) — Public & Remote

#### 8.1 Digital Doctor Queue Display (DQDS) — Waiting Room TV
- **Description:** Read-only public waiting-room screen for smart TVs or monitors showing current tokens being served, chamber numbers, doctor names, and session status (active, on break, delayed).
- **Intended Role:** Patients and Attendants in waiting area; facility staff.
- **Operational Problem:** Waiting room congestion, repetitive inquiries at the reception desk, and noise from shouting patient names.
- **Product Area:** Patient Queue Visibility (PQV).
- **Source Reference:** V2.1 §25.1; V2.3 §26.5; Blueprint §15 (lines 674–695), §1–3 (lines 753–831).
- **Status:** Approved P0 Core Scope.
- **Dependencies/Limitations:** Read-only; strictly token-based; **zero patient personal information (no names or phone numbers)** displayed.
- **Public Suitability:** **Suitable to publish now** (framing TV/monitor hardware as facility-provided).

#### 8.2 Personal Queue Tracking (PQT) — Mobile Web Tracking
- **Description:** Private mobile tracking page accessed by scanning a QR code on the appointment slip or tapping an SMS/WhatsApp link. Patients see their live token number, doctor, currently serving token, patients ahead, and estimated wait.
- **Intended Role:** Patients, Attendants.
- **Operational Problem:** Patients trapped in crowded waiting rooms for hours, unable to leave for fresh air, food, or prayer.
- **Product Area:** Patient Queue Visibility (PQV).
- **Source Reference:** V2.1 §25.1, §26.5; V2.3 §26.5; Blueprint §14.
- **Status:** Approved P0 Core Capability / Reported Development Implementation.
- **Dependencies/Limitations:** **No patient account, no password, no app installation required.** Uses cryptographically unguessable URLs; tokens revoke upon consultation start.
- **Public Suitability:** **Suitable to publish now.**

#### 8.3 Advanced Multi-Display Floor Management
- **Description:** Enterprise display routing enabling large hospitals to configure multiple consolidated floor displays and individual chamber door tablets.
- **Intended Role:** Organization Admin, IT Staff.
- **Operational Problem:** Large multi-story hospitals with dozens of chambers needing synchronized, floor-specific display feeds.
- **Product Area:** DQDS Architecture.
- **Source Reference:** V2.1 §25.4; V2.3 §25.4; Blueprint §13 (lines 1531–1582).
- **Status:** Deferred to Later Phase / Architectural Plan.
- **Dependencies/Limitations:** Requires local display hardware and network configuration.
- **Public Suitability:** **Publish only after confirmation** (frame as an optional enterprise capability).

---

### Module 9: Operational Notifications & Messaging

#### 9.1 Two-Stage Operational Notifications (N1 & N2)
- **Description:** Automated one-way messaging:
  - *Notification 1 (N1):* Immediate booking confirmation with appointment time, doctor, token, and tracking link.
  - *Notification 2 (N2):* Pre-visit reminder ("Queue Turn Protection") sent 5–10 minutes before the patient's expected turn, alerting them to return.
- **Intended Role:** Patients, Attendants.
- **Operational Problem:** Patients stepping out and missing their turn, or forgetting appointment details.
- **Product Area:** Patient Communication.
- **Source Reference:** V2.1 §25.6, §26.6; V2.3 §26.6; V2.4 §26.6.
- **Status:** Approved P0 Product Scope; **Implementation Blocked on External Telecom / Meta Provider Registration**.
- **Dependencies/Limitations:** Requires facility or platform integration with approved SMS gateway or WhatsApp Business API. System works 100% without messaging (link sharing / QR fallback).
- **Public Suitability:** **Publish only after confirmation** (must be qualified as an optional, provider-dependent add-on; do not claim live integration out of the box).

---

### Module 10: Operational Reports & Performance Visibility

#### 10.1 Daily Operational Reports
- **Description:** Standard operational reports detailing daily appointment volumes, cancellations, no-shows, walk-in ratios, and doctor chamber utilization.
- **Intended Role:** Facility Administrator, Medical Director.
- **Operational Problem:** Facility owners lacking visibility into daily patient flow, no-show rates, and chamber idle time.
- **Product Area:** Reporting.
- **Source Reference:** V2.0 §16; V2.1 §16; V2.3 §16; Blueprint §9.1 (lines 4255–4274).
- **Status:** Approved Core Reporting.
- **Dependencies/Limitations:** Operational data only; strictly excludes financial revenue and clinical performance metrics.
- **Public Suitability:** **Suitable to publish now.**

#### 10.2 AMSDP Analytics Engine & Data Export
- **Description:** Advanced operational analytics module providing granular metrics on queue wait times, room utilization, and branch comparisons, with CSV, PDF, and Excel export controls.
- **Intended Role:** Organization Admin, Branch Admin.
- **Operational Problem:** Exporting operational statistics for administrative review or capacity planning.
- **Product Area:** Operational Intelligence.
- **Source Reference:** Blueprint §1–17 (lines 3539–4521).
- **Status:** Fully Designed Specification / Phased Implementation (P0–P2).
- **Dependencies/Limitations:** Metric calculation governed by role boundaries.
- **Public Suitability:** **Suitable to publish now** (describe as administrative reporting and operational visibility).

---

### Module 11: Proposed Clinical Management (V2.4 Expansion)

#### 11.1 Clinical Records & Consultation Notes
- **Description:** Doctor-authored clinical encounter notes, diagnoses, and examination findings linked to patient consultations.
- **Intended Role:** Doctor.
- **Operational Problem:** Fragmented paper prescription pads and lost historical diagnosis records.
- **Product Area:** Clinical Management.
- **Source Reference:** V2.4 Part VII §31 (lines 233–322).
- **Status:** **Proposed Optional Product Family; NOT Approved as a Whole; NOT Part of Current MVP.**
- **Dependencies/Limitations:** Requires Clinical Management module entitlement; doctor-led; no automated clinical decisions.
- **Public Suitability:** **Publish only after confirmation** (must be framed as a roadmap or upcoming optional expansion).

#### 11.2 Digital Prescription Management
- **Description:** Doctor-authored, finalized, printable, and downloadable digital prescriptions linked to patient consultations.
- **Intended Role:** Doctor, Patient.
- **Operational Problem:** Illegible handwritten prescriptions causing dispensing errors.
- **Product Area:** Clinical Management.
- **Source Reference:** V2.4 Part VII §32 (lines 323–408).
- **Status:** **Proposed Optional Clinical Capability; Works without AI.**
- **Dependencies/Limitations:** Requires Clinical Management subscription; clinician accountability mandatory.
- **Public Suitability:** **Publish only after confirmation** (clearly qualified as an optional clinical add-on).

#### 11.3 Patient Longitudinal Medical History
- **Description:** Organization-scoped timeline of previous doctor visits, diagnoses, and prescriptions within the same facility.
- **Intended Role:** Doctor.
- **Operational Problem:** Doctors unable to see previous treatment plans within the clinic.
- **Product Area:** Clinical Management.
- **Source Reference:** V2.4 Part VII §33 (lines 409–464).
- **Status:** **Proposed Optional Clinical Capability.**
- **Dependencies/Limitations:** Dependent on Clinical Management module.
- **Public Suitability:** **Publish only after confirmation.**

---

### Module 12: Proposed Clinical Intelligence (V2.4 AI Assistant)

#### 12.1 AI Consultation Scribe & Speech-to-Text
- **Description:** Ambient audio capture of doctor-patient dialogue with explicit patient consent, generating draft consultation transcripts and structured clinical notes.
- **Intended Role:** Doctor.
- **Operational Problem:** Doctors spending more time typing notes than examining patients.
- **Product Area:** Clinical Intelligence.
- **Source Reference:** V2.4 Part VII §34 (lines 465–605), §37 (lines 743–816).
- **Status:** **Proposed Premium Add-On; Unapproved; High Regulatory & Safety Risk.**
- **Dependencies/Limitations:** Requires informed patient consent; strict privacy safeguards; third-party AI provider selection pending.
- **Public Suitability:** **Do not advertise yet** (unapproved research concept; premature for public marketing).

#### 12.2 AI Medication & Clinical Suggestions
- **Description:** Algorithmic suggestions for potential medications, lab tests, or follow-up intervals for doctor review.
- **Intended Role:** Doctor.
- **Operational Problem:** Clinical reference burden.
- **Product Area:** Clinical Decision Support.
- **Source Reference:** V2.4 Part VII §35 (lines 606–690), §36 (lines 691–742).
- **Status:** **Proposed; Unapproved; High Clinical Risk.**
- **Dependencies/Limitations:** Prohibited from autonomous operation; requires clinical safety validation.
- **Public Suitability:** **Do not advertise yet** (strict regulatory and ethical hazard to advertise prior to formal clinical validation).

---

### Module 13: Explicit Exclusions Register (What AMSDP Does NOT Do)

| Excluded Capability | Source Reference | Reason for Exclusion | Public Copy Mandate |
|---|---|---|---|
| **Patient Accounts / Logins / Passwords** | V2.0–V2.4 §21.1–21.2 | Privacy, simplicity, and barrier-free access. Patients track via capability link/QR. | Emphasize that patients do not need accounts, passwords, or app downloads. |
| **Mandatory Patient Mobile App** | V2.0–V2.4 §21.1, §25.5 | Barriers to adoption; low-spec phone compatibility. | Highlight lightweight browser-based tracking on any smartphone. |
| **Direct Payment Gateways (bKash/Nagad)** | V2.0–V2.4 §21.5–21.7, §15 | Financial liability, payment reconciliation complexity. | State clearly that payments are handled directly between patient and clinic. |
| **Laboratory / Radiology / Sample Management** | V2.0–V2.4 §21.12 | AMSDP is an appointment platform, not an LIS or RIS. | Never describe AMSDP as a diagnostic or laboratory management software. |
| **Hospital Billing, Invoicing & Payroll** | V2.0–V2.4 §21.7 | Out of scope; handled by facility ERP or accounting. | Keep product positioning strictly focused on appointments and queues. |
| **Autonomous AI Medical Diagnosis / Triage** | V2.1 §26.10; V2.4 §29.2 | Clinical safety hazard; illegal and unethical. | Reiterate that AMSDP never provides medical advice, diagnosis, or triage. |
| **Cross-Organization Patient Data Sharing** | V2.0–V2.4 §21.13 | Strict medical confidentiality and commercial isolation. | Emphasize that each clinic's patient records are 100% private and isolated. |
