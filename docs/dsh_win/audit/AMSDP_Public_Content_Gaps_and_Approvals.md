# AMSDP Public Content Gaps, Dependencies, and Approvals Register

**Document ID:** `AMSDP_Public_Content_Gaps_and_Approvals.md`  
**Date:** December 2026  
**Scope:** Critical governance register detailing unresolved product conflicts, unverified claims, third-party dependencies, and mandatory business approvals required prior to public website publication.

---

## 1. Purpose and Governance Principle

Public website content must represent what AMSDP **actually offers and reliably delivers**. Under no circumstances should marketing copy, website headlines, or feature descriptions promise capabilities that are unverified, commercially unapproved, technically blocked, or clinically hazardous.

This register identifies:
1. **Unresolved Product Conflicts:** Differences between working drafts that require product-owner reconciliation.
2. **Prohibited & Unsupported Claims:** Specific statements and marketing exaggerations that must not appear in public copy.
3. **External Dependencies & Prerequisites:** Third-party infrastructure, telecom aggregators, or hardware requirements that affect feature availability.
4. **Mandatory Business Decisions Needed:** Specific commercial, pricing, and roadmap decisions that management must formalize before launch.

---

## 2. Unresolved Product & Architectural Conflicts

### 2.1 Conflict: Appointment-Only Focus vs. Modular Clinical Expansion
- **Source Documents:** V2.0–V2.3 (§2, §3, §21) state that AMSDP is strictly an appointment system, excluding clinical notes, diagnoses, prescriptions, and EMR. Conversely, V2.4 introduces Part VII ("Proposed Optional Clinical Management and Clinical Intelligence Requirements"), proposing digital prescriptions and clinical notes as optional add-on modules.
- **Current Assessment:** V2.4 is explicitly marked as *NOT APPROVED AS A WHOLE*. The product owner has not formally authorized clinical software implementation or medical liability assumption.
- **Publication Safeguard:** 
  - The public website must present AMSDP as an **Appointment, Queue, and Waiting-Area Management Platform**.
  - Clinical documentation and digital prescriptions must **not** be presented as core, ready-to-use software.
  - If mentioned at all, they must be strictly categorized under an "Upcoming / Optional Clinical Modules" roadmap section with clear qualifiers.

### 2.2 Conflict: Multi-Display TV Management Status
- **Source Documents:** ASCII Blueprint (§13, lines 1531–1582) provides detailed wireframes for enterprise multi-display management (multiple floors, chamber door screens). In contrast, V2.1–V2.3 (§25.4) explicitly defer advanced multi-display management to later development phases.
- **Current Assessment:** Basic single-screen waiting-room display (DQDS) is approved for MVP. Dynamic multi-floor network routing is deferred.
- **Publication Safeguard:** Public copy must advertise standard waiting-room TV display capability (DQDS) for clinics and hospital waiting halls, but avoid claiming complex enterprise multi-screen routing systems until confirmed.

---

## 3. Prohibited & Unsupported Claims Register

To protect facility trust and avoid misleading healthcare providers, the following claims are **strictly prohibited** from all public website copy:

### 3.1 Prohibited: Quantified Waiting-Time Reductions Without Pilot Data
- **Prohibited Claim:** *"AMSDP cuts patient waiting times by 50%"* or *"Reduces waiting-room crowding by 70%."*
- **Reason:** V2.1–V2.4 §27 (*Product Impact Measurement — No Unverified Claims*) explicitly forbids advertising percentage wait reductions or numerical efficiency metrics without verified pilot data from operational healthcare facilities.
- **Approved Alternative:** Describe the concrete functional mechanism: *"Enables patients to monitor their token position in real time from their phones, allowing them to step away from crowded waiting halls and return when their turn approaches."*

### 3.2 Prohibited: Live Online Payment Gateways or In-App Transactions
- **Prohibited Claim:** *"Pay doctor consultation fees through bKash, Nagad, or credit card directly in AMSDP."*
- **Reason:** V2.0–V2.4 §15 and §21 strictly exclude payment gateways, financial ledgers, and transaction processing. Advance payments are handled externally between patient and clinic; AMSDP only provides an `AWAITING_CONFIRMATION` status toggle.
- **Approved Alternative:** *"Accommodates external advance booking deposits by allowing staff to hold appointments until payment is confirmed through existing facility channels."*

### 3.3 Prohibited: Patient Self-Service Portal or Open Web Booking
- **Prohibited Claim:** *"Patients can create an account and book appointments online anytime."*
- **Reason:** Patient accounts, user logins, patient mobile apps, and public online doctor booking are explicitly excluded from the Core product (V2.0–V2.4 §21). AMSDP operates on a facility-mediated model (phone calls, in-person front-desk registration, or assistant booking).
- **Approved Alternative:** *"Patients do not need to download an app or create an account. Staff handle booking directly, and patients track their queue progress through a private web link or printed QR code."*

### 3.4 Prohibited: Laboratory, Diagnostic, Pharmacy, or Billing Integrations
- **Prohibited Claim:** *"Complete healthcare management system including lab tests, pharmacy orders, and hospital billing."*
- **Reason:** Strictly excluded under V2.0–V2.4 §21.12. AMSDP does not handle diagnostic samples, radiology results, pharmacy dispensing, or hospital ERP billing.
- **Approved Alternative:** Clearly distinguish AMSDP: *"AMSDP is a focused appointment and queue management platform designed to work alongside your clinic's existing paper records or hospital billing software."*

### 3.5 Prohibited: Autonomous AI Diagnosis or Medical Decision-Making
- **Prohibited Claim:** *"AI-powered medical diagnosis and clinical triage."*
- **Reason:** AMSDP is not a medical device. Clinical triage, medical diagnosis, and autonomous prescribing are strictly prohibited and legally hazardous (V2.1 §26.10; V2.4 §29.2).
- **Approved Alternative:** *"AMSDP manages operational patient flow and appointment queues. It does not provide medical diagnosis, clinical triage, or treatment advice."*

---

## 4. Technical and Operational Dependencies

Public messaging for certain features must acknowledge their technical prerequisites:

| Feature Area | Dependency / Prerequisite | Public Impact / Qualification Required |
|---|---|---|
| **WhatsApp Notifications (N1/N2)** | Meta WhatsApp Business API account, verified Business Solution Provider (BSP), approved message templates, and per-message utility costs. | Must be clearly labeled as an **optional, provider-dependent integration**. Core queue tracking must be shown as fully functional without WhatsApp. |
| **SMS Notifications (N1/N2)** | Registered Sender ID with Bangladesh Telecom Regulatory Commission (BTRC) and active gateway aggregator credits. | Must be described as an **optional SMS add-on**. Facilities can use printed slips and QR codes without SMS. |
| **Daily Queue Display (DQDS)** | Facility must provide a smart TV, monitor, or display connected to a standard web browser and local network. | Public copy should state: *"Runs on any standard web-enabled television or monitor—no specialized hardware required."* |
| **Token Slips & QR Codes** | Facility must connect a standard POS thermal slip printer or desktop printer at reception. | Public copy should specify that QR codes can be printed on token slips or scanned directly from front-desk screens. |
| **BanglaNameSense Autocomplete** | Client-side JavaScript execution in standard modern desktop or mobile browsers. | Local frontend feature; no external API or cloud dependency. |

---

## 5. Mandatory Business Decisions Required Before Publication

Before finalizing public subscription terms or marketing campaigns, facility management and product leadership must provide formal determinations on the following:

1. **Commercial Packaging and Subscription Tiers:**
   - What are the official tier names? (e.g., Solo Chamber vs. Multi-Doctor Clinic vs. Multi-Branch Hospital).
   - What are the limits per plan? (Number of doctor profiles, active staff accounts, monthly booking quotas).
   - Is Patient Queue Visibility (DQDS + PQT) included in base subscriptions or sold as an add-on?
2. **Telecom and Messaging Cost Recovery:**
   - Will SMS and WhatsApp messaging be billed per usage, bundled with subscription tiers, or brought by the facility via their own API keys?
3. **Product Status of V2.4 Clinical Family:**
   - Does management authorize announcing "Digital Prescriptions" and "Clinical Notes" as an upcoming product module, or should the website remain 100% focused on Practice Operations (Appointments & Queues)?
4. **Official Contact and Onboarding Channels:**
   - Specify the exact business phone number, email address, and physical office location for facility onboarding inquiries in Dhaka and across Bangladesh.
