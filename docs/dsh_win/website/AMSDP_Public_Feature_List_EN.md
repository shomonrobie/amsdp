# AMSDP Public Feature List (English)

**Document ID:** `AMSDP_Public_Feature_List_EN.md`  
**Market Focus:** Bangladesh  
**Audience:** Hospital directors, clinic managers, medical practice owners, doctors, reception teams, and healthcare administrators.

---

## Overview

The **Automated Medical Service Delivery Platform (AMSDP)** is a lightweight, facility-centric software platform designed for hospitals, outpatient clinics, and independent medical chambers in Bangladesh. 

AMSDP focuses on managing patient appointments, organizing daily chamber queues, and providing live waiting-time visibility. It helps front-desk teams coordinate patient flow smoothly without requiring patients to install mobile applications or register online accounts.

This public feature list is divided into three tiers:
1. **Suitable to Publish Now:** Core capabilities verified by product specifications and architectural designs.
2. **Publish Only After Confirmation:** Optional features and communications modules that depend on third-party provider accounts, hardware setup, or formal business decisions.
3. **Do Not Advertise Yet:** Proposed, high-risk, or strictly excluded capabilities (such as automated medical diagnosis, payment processing, or clinical EMR) that must not appear in marketing copy.

---

# Part I: Features Suitable to Publish Now

## 1. Appointment and Schedule Management

### Flexible Appointment Models (Time-Slot, Serial, and Hybrid)
- **What it does:** Allows healthcare facilities to configure appointment schedules using fixed time slots, sequential daily serial numbers (tokens), or hybrid time windows paired with queue numbers.
- **Intended Audience:** Hospital administrators, clinic managers, and doctors.
- **Clear Benefit:** Accommodates traditional Bangladeshi chamber practices that rely on daily serial numbers as well as modern clinics operating on scheduled time slots.
- **Evidence / Status:** Approved Core Design (V2.1 §8.2; Blueprint §7.2, §8).

### Atomic Double-Booking and Capacity Protection
- **What it does:** Automatically locks appointment slots and serial numbers at the moment of booking to prevent staff from issuing duplicate appointments during busy hours.
- **Intended Audience:** Receptionists and appointment operators.
- **Clear Benefit:** Prevents conflicting patient bookings across multiple receptionists handling phone calls and in-person requests simultaneously.
- **Evidence / Status:** Approved Core Requirement (V2.1 §8.5, §26.4).

### Traceable Rescheduling and Cancellation
- **What it does:** Allows authorized staff to move an appointment to a new date or doctor while preserving the original booking history and recording a mandatory reason for cancellations.
- **Intended Audience:** Receptionists, clinic administrators, and patients.
- **Clear Benefit:** Maintains reliable appointment records and prevents lost patient appointments when doctors change their visiting hours.
- **Evidence / Status:** Approved Core Workflow (V2.1 §8.4; Blueprint §7–8).

### Configurable Doctor Visiting Schedules
- **What it does:** Enables administrators to define regular consulting days, visiting hours, session breaks, slot durations, and total patient limits for each doctor.
- **Intended Audience:** Clinic administrators and chamber assistants.
- **Clear Benefit:** Keeps daily appointment booking aligned with each doctor's actual availability and prevents overbooked sessions.
- **Evidence / Status:** Approved Core Feature (V2.1 §9.1; Blueprint §7).

---

## 2. Queue and Chamber Flow Management

### Unified Chamber Queue
- **What it does:** Brings advance telephone bookings, front-desk appointments, walk-in patients, and rescheduled visits into a single, organized queue for each doctor's session.
- **Intended Audience:** Receptionists, chamber assistants, and doctors.
- **Clear Benefit:** Replaces scattered paper registers and fragmented lists with one live patient sequence for the day.
- **Evidence / Status:** Approved Core Feature (V2.1 §11.1; Blueprint §9.1).

### Audited Queue Reordering
- **What it does:** Enables authorized staff to move a patient up or down the active queue using drag-and-drop or step controls, recording who made the change and why without altering the patient's scheduled appointment time.
- **Intended Audience:** Chamber assistants and reception supervisors.
- **Clear Benefit:** Allows staff to adjust patient order for urgent situations while keeping a transparent record of all adjustments.
- **Evidence / Status:** Approved Core Workflow (V2.1 §11.2, §12.3; Blueprint §9.1).

### Missed-Turn Recovery
- **What it does:** Provides a staff-managed workflow to hold or place an absent patient at the end of the active queue when they miss their called token, rather than cancelling their visit immediately.
- **Intended Audience:** Chamber assistants, receptionists, and patients.
- **Clear Benefit:** Protects patients who briefly step out of the waiting area from losing their doctor consultation entirely.
- **Evidence / Status:** Approved P0 / MVP Requirement (V2.2 §25.8; V2.3 §25.9; Business Rules V1.1 §27A).

### Priority and Emergency Handling
- **What it does:** Allows designated staff to flag elderly, vulnerable, or emergency patients for expedited chamber entry, logging the authorization and operational reason.
- **Intended Audience:** Chamber assistants and reception staff.
- **Clear Benefit:** Gives staff an audited method to attend to patients requiring urgent consultation without creating confusion in the waiting hall.
- **Evidence / Status:** Approved Core Feature (V2.1 §11.4).

---

## 3. Patient Registration and Intake

### Rapid Patient Registration
- **What it does:** Captures patient intake at the front desk using only essential information: patient name and mobile contact number, with optional age recording.
- **Intended Audience:** Receptionists and front-desk operators.
- **Clear Benefit:** Minimizes patient intake time at reception, keeping check-in queues moving quickly.
- **Evidence / Status:** Approved Core / Implemented (V2.1 §7.1, §26.7).

### Shared Family Mobile Numbers
- **What it does:** Supports multiple patient records (such as children and elderly relatives) linked to a single family mobile contact number while maintaining independent appointment histories.
- **Intended Audience:** Front-desk staff, patients, and families.
- **Clear Benefit:** Accommodates Bangladeshi families who share a household telephone without causing registration errors or overwriting medical records.
- **Evidence / Status:** Approved Core Feature (V2.1 §7.3).

### Duplicate Patient Warning
- **What it does:** Alerts staff when an incoming patient matches an existing name or phone number, prompting them to select the existing profile rather than creating unnecessary duplicates.
- **Intended Audience:** Receptionists and appointment operators.
- **Clear Benefit:** Helps front-desk staff keep clinic patient lists clean and organized without relying on automated merging that could combine different patients.
- **Evidence / Status:** Approved Core Capability (V2.1 §7.4; Blueprint §6.3, §16).

### BanglaNameSense Autocomplete
- **What it does:** Provides real-time Bangla patient name suggestions as receptionists type, supporting prefix matching, multi-word names, and English-script searching.
- **Intended Audience:** Receptionists and clinic assistants.
- **Clear Benefit:** Accelerates patient name entry in Bangla and reduces keyboard typing errors during peak morning and evening registration periods.
- **Evidence / Status:** Approved P0 / MVP Inclusion (V2.3 §25.8; Feature ID `AMSDP-FEATURE-BANGLANAMESENSE-MVP-2026-11-10`).

---

## 4. Reception and Front-Desk Operations

### One-Page Daily Appointment Board
- **What it does:** Serves as the primary operational screen for receptionists, presenting appointment schedules, patient check-in status, walk-in registration, and queue controls on one responsive dashboard.
- **Intended Audience:** Front-desk receptionists and appointment operators.
- **Clear Benefit:** Lets front-desk staff manage all daily patient interactions quickly without navigating back and forth across separate screens.
- **Evidence / Status:** Approved Core Product Direction (V2.1 §12; Blueprint §12).

### Front-Desk Walk-In Registration
- **What it does:** Allows receptionists to register patients arriving without prior bookings directly into the day's queue according to facility policy.
- **Intended Audience:** Receptionists and walk-in patients.
- **Clear Benefit:** Ensures unscheduled patients are incorporated smoothly into the daily schedule without causing friction with previously booked patients.
- **Evidence / Status:** Approved Core Capability (V2.1 §10.1; Blueprint §5.1).

### Four Configurable Walk-In Queue Policies
- **What it does:** Allows clinic administrators to choose how walk-in patients join the queue: placed at the end, served in arrival order, assigned to reserved walk-in slots, or positioned manually by authorized staff.
- **Intended Audience:** Facility administrators and reception supervisors.
- **Clear Benefit:** Gives healthcare practices a clear, fair rule for handling walk-ins based on their chamber capacity.
- **Evidence / Status:** Approved Core Feature (V2.1 §10.2; Blueprint §6).

### External Advance-Payment Status Holding
- **What it does:** Enables clinics that require advance deposits for specialist appointments to place bookings in an `AWAITING_CONFIRMATION` status until staff verify external payment via cash or mobile financial services.
- **Intended Audience:** Receptionists and clinic accountants.
- **Clear Benefit:** Accommodates local clinic deposit policies without requiring complex or costly online payment gateway integrations.
- **Evidence / Status:** Approved Core Workflow (V2.1 §15).

---

## 5. Doctor and Healthcare-Team Workflows

### Focused Doctor Workspace
- **What it does:** Provides doctors with a clear, distraction-free view of their daily appointments, current patient queue, and chamber schedule on desktop or mobile.
- **Intended Audience:** Doctors and medical consultants.
- **Clear Benefit:** Allows doctors to monitor their waiting list and see which patient is next without leaving their consultation desk.
- **Evidence / Status:** Approved Role Workspace (V2.1 §5.4; Blueprint §3, lines 2594–2812).

### Dedicated Assistant Workspace
- **What it does:** Gives personal doctor assistants a dedicated panel to manage their assigned doctor's queue, call the next patient, and register walk-ins.
- **Intended Audience:** Doctor assistants and chamber attendants.
- **Clear Benefit:** Helps assistants keep chamber entry organized while preventing them from accessing unrelated administrative settings or other doctors' patient lists.
- **Evidence / Status:** Approved Role Workspace (V2.1 §5.5, §13.3; Blueprint §4, lines 2813–3036).

### Doctor Session Status Controls
- **What it does:** Allows doctors or assistants to mark when a consultation session has started, paused for a break, experienced a delay, or concluded for the day.
- **Intended Audience:** Doctors, assistants, and waiting patients.
- **Clear Benefit:** Automatically updates waiting room screens and patient tracking pages when a doctor is delayed or takes a break, keeping patients informed.
- **Evidence / Status:** Approved Core Workflow (Blueprint §11, lines 1466–1502).

---

## 6. Patient and Attendant Queue Visibility

### Digital Doctor Queue Display (DQDS) for Waiting Rooms
- **What it does:** Displays active queue token numbers, doctor names, chamber numbers, and session status on standard television screens or monitors in facility waiting areas.
- **Intended Audience:** Patients, attendants, and waiting-hall visitors.
- **Clear Benefit:** Reduces repetitive questions at the reception desk and eliminates the need for staff to shout patient names across crowded waiting halls.
- **Evidence / Status:** Approved P0 Core Scope (V2.1 §25.1; V2.3 §26.5; Blueprint §15).

### Personal Queue Tracking (PQT) via Mobile Web
- **What it does:** Allows patients and family members to view their live queue position, currently serving token, and estimated wait time on their smartphones by scanning a QR code on their appointment slip or opening a private link.
- **Intended Audience:** Patients and family attendants.
- **Clear Benefit:** Gives patients the freedom to wait comfortably outside crowded waiting halls—such as nearby tea stalls, open areas, or prayer rooms—and return when their turn approaches.
- **Evidence / Status:** Approved P0 Core Capability (V2.1 §25.1, §26.5).

### Account-Free and Privacy-First Tracking
- **What it does:** Provides mobile queue tracking through a secure, private web address that does not require patients to download an app, create an account, or enter a password.
- **Intended Audience:** Patients, attendants, and facility administrators.
- **Clear Benefit:** Makes live queue tracking immediately accessible on any basic smartphone browser while protecting patient confidentiality by displaying only token numbers and doctor names.
- **Evidence / Status:** Approved Core Privacy Architecture (V2.1 §25.1, §26.10).

---

## 7. Multi-Branch and Facility Administration

### Multi-Branch Facility Management
- **What it does:** Enables healthcare organizations with multiple clinics or diagnostic branches to manage all locations under one umbrella account while keeping daily appointment schedules organized by branch.
- **Intended Audience:** Healthcare organization owners and administrative directors.
- **Clear Benefit:** Centralizes facility administration while giving branch staff focused tools for their specific location.
- **Evidence / Status:** Approved Core Architecture (V2.1 §6.1, §26.3; Blueprint §3.3).

### Independent Practice and Single-Chamber Mode
- **What it does:** Operates seamlessly for solo doctors and single-room clinics without requiring the configuration of complex hospital floors, departments, or wards.
- **Intended Audience:** Independent doctors and private chamber owners.
- **Clear Benefit:** Allows private medical practitioners to start organizing their chamber queues in minutes without enterprise IT complexity.
- **Evidence / Status:** Approved Core Design (V2.1 §6.1).

### Doctor-to-Room Assignment and Conflict Warnings
- **What it does:** Maps consulting doctors to specific chambers or consultation rooms and alerts administrators if two doctors are inadvertently scheduled for the same room at the same time.
- **Intended Audience:** Facility managers and floor supervisors.
- **Clear Benefit:** Eliminates chamber room disputes and prevents doctors from arriving at an occupied consultation room.
- **Evidence / Status:** Approved Core Design (Blueprint §3, lines 1194–1243).

---

## 8. Administration, Access Control and Configuration

### Six Granular Role Boundaries
- **What it does:** Enforces clear operational boundaries across Platform Admin, Organization Admin, Branch Admin, Receptionist, Doctor, and Assistant accounts.
- **Intended Audience:** Organization administrators and IT managers.
- **Clear Benefit:** Ensures each team member sees only the tools and information necessary for their daily responsibilities.
- **Evidence / Status:** Approved Core Architecture (V2.1 §5, §13.1, §26.2).

### Tenant Data Isolation
- **What it does:** Guarantees that patient records, appointment schedules, and staff rosters belonging to one hospital or clinic are strictly segregated and inaccessible to any other subscriber.
- **Intended Audience:** Healthcare facility owners and legal directors.
- **Clear Benefit:** Protects clinic data confidentiality and guarantees that patient records remain the exclusive property of the subscribing facility.
- **Evidence / Status:** Approved Core Security Principle (V2.1 §17.1, §26.3).

### Comprehensive Activity Audit Trail
- **What it does:** Automatically logs key operational events—including appointment bookings, cancellations, queue adjustments, and permission changes—with staff identity and timestamps.
- **Intended Audience:** Hospital directors and clinic administrators.
- **Clear Benefit:** Provides full operational accountability and resolves internal disputes regarding missed or rescheduled appointments.
- **Evidence / Status:** Approved Core Feature (V2.1 §17.3; Blueprint §13).

---

## 9. Operational Visibility and Reports

### Daily Operational Summaries
- **What it does:** Generates administrative reports on total daily bookings, completed visits, walk-in counts, cancellations, and no-show rates by doctor and branch.
- **Intended Audience:** Clinic owners, medical directors, and practice managers.
- **Clear Benefit:** Gives healthcare managers clear visibility into daily patient attendance and clinic capacity without manual tallying.
- **Evidence / Status:** Approved Core Feature (V2.1 §16; Blueprint §9.1).

### Operational Data Export
- **What it does:** Allows authorized administrators to export operational appointment and queue records into standard CSV formats for administrative reviews or recordkeeping.
- **Intended Audience:** Healthcare administrators and operations supervisors.
- **Clear Benefit:** Enables facilities to archive patient booking histories and analyze clinic operational trends using familiar spreadsheet software.
- **Evidence / Status:** Approved Core Specification (Blueprint §9.2).

---

# Part II: Features to Publish Only After Confirmation

The following capabilities are well-specified in AMSDP's architectural blueprints and product documentation, but require prior verification of facility hardware, commercial subscriptions, or third-party service provider agreements before public advertising:

### Automated WhatsApp Appointment Confirmation and Queue Reminders
- **What it does:** Automatically delivers an appointment confirmation (N1) with queue details, followed by a pre-visit reminder (N2) sent 5 to 10 minutes before the patient's turn via WhatsApp.
- **Intended Audience:** Patients and reception staff.
- **Clear Benefit:** Keeps patients informed on their preferred messaging application without requiring front-desk staff to make manual phone calls.
- **Required Confirmation:** Requires integration with a registered Meta WhatsApp Business Solution Provider (BSP) and facility approval of message templates and per-message utility costs. AMSDP Core operates fully without WhatsApp using QR codes and manual link sharing.
- **Evidence / Status:** Approved P0 Product Scope / Implementation Provider-Dependent (V2.1 §25.6, §26.6).

### Automated SMS Booking Notifications
- **What it does:** Delivers one-way SMS booking confirmations and turn-approaching reminders directly to patients' mobile phones.
- **Intended Audience:** Patients and clinic staff.
- **Clear Benefit:** Ensures patients without smartphones or active mobile data receive essential appointment time and queue alerts.
- **Required Confirmation:** Requires a registered SMS aggregator account, an approved Sender ID from telecom authorities, and active SMS credit bundles.
- **Evidence / Status:** Approved P0 Product Scope / Implementation Provider-Dependent (V2.1 §25.2, §26.6).

### Multi-Display Waiting Hall Routing
- **What it does:** Enables multi-story hospitals or large diagnostic complexes to route doctor queues dynamically across separate floor displays and individual chamber door screens.
- **Intended Audience:** Large multi-department clinics and hospital complexes.
- **Clear Benefit:** Directs patient flow efficiently across multiple floors and consultation wings in large healthcare complexes.
- **Required Confirmation:** Requires local facility network verification, compatible display hardware at each chamber, and commercial enterprise tier approval.
- **Evidence / Status:** Approved Blueprint Specification / Deferred from Initial MVP (V2.1 §25.4; Blueprint §13).

### Optional Digital Prescriptions (Roadmap Module)
- **What it does:** An upcoming optional clinical add-on enabling doctors to create, review, finalize, print, and save standardized digital prescriptions.
- **Intended Audience:** Doctors and consulting specialists.
- **Clear Benefit:** Produces clear, legible digital prescriptions for patients and maintains an electronic prescription archive within the clinic.
- **Required Confirmation:** Requires facility subscription to the upcoming Clinical Management module and formal product release authorization.
- **Evidence / Status:** Proposed Optional Clinical Family (V2.4 Part VII §32; NOT approved as part of Core MVP).

### Optional Patient Consultation Records (Roadmap Module)
- **What it does:** An upcoming optional add-on allowing doctors to maintain structured clinical encounter notes and diagnoses linked to patient visits.
- **Intended Audience:** Doctors and healthcare facilities.
- **Clear Benefit:** Provides an organized internal medical history for returning patients within the subscribing healthcare facility.
- **Required Confirmation:** Requires facility activation of the Clinical Management module; strictly doctor-led without automated diagnosis.
- **Evidence / Status:** Proposed Optional Clinical Family (V2.4 Part VII §31; NOT approved as part of Core MVP).

---

# Part III: Capabilities Not Advertised (Excluded from Scope)

To maintain credibility and uphold healthcare safety standards in Bangladesh, AMSDP **does not provide and does not advertise** the following capabilities:

1. **Automated Medical Diagnosis or Clinical Triage:** AMSDP is an operational queue and appointment management tool, not a clinical decision support system or diagnostic medical device. It does not assess patient symptoms, suggest medications, or triage clinical urgency.
2. **Patient Self-Registration and Public Patient Portals:** AMSDP does not offer patient accounts, passwords, or open public doctor booking directories. All appointments are coordinated directly through the healthcare facility's staff.
3. **Mandatory Patient Mobile Applications:** Patients are never forced to download an app from an app store. Live queue tracking functions directly inside any modern mobile web browser.
4. **Direct Payment Gateways (bKash, Nagad, or Cards):** AMSDP does not process financial transactions, collect booking fees, or store banking information. Any consultation deposits are arranged directly between the patient and the healthcare facility.
5. **Laboratory, Radiology, Pharmacy, or Billing Systems:** AMSDP manages doctor appointments and chamber queues; it does not process laboratory test samples, store imaging scans, manage pharmacy inventory, or generate hospital billing invoices.
6. **Cross-Facility Patient Record Sharing:** AMSDP strictly isolates each healthcare facility's records. Patient information is never shared, indexed, or pooled across different healthcare organizations.
