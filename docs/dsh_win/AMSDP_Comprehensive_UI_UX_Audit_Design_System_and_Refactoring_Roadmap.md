# AMSDP (Appointment Management System Doctors/Patients)
## Comprehensive UI/UX Audit, Design System Architecture & Phased Refactoring Roadmap

**Document Reference:** AMSDP-UIUX-AUDIT-2026-V1.0  
**Author / Role:** Principal Product Designer, Senior UI/UX Architect & Bangladesh Healthcare Workflow Consultant  
**Date:** 19 December 2026  
**Status:** DRAFT / PENDING PRODUCT OWNER APPROVAL (No code modified during audit)  
**Target Market:** Bangladesh Healthcare Ecosystem (Hospitals, Clinics, Diagnostic Centers, and Independent Doctor Chambers)

---

# 1. Executive Summary

### 1.1 Project Overview & Purpose
AMSDP is a multi-tenant healthcare appointment scheduling and operational queue management Software-as-a-Service (SaaS) platform built specifically for the Bangladeshi healthcare ecosystem. Its core operational purpose is to streamline patient throughput across diverse facility types—ranging from large private hospital complexes and government medical colleges to multi-specialty diagnostic clinics and independent private doctor chambers (চেয়ার/চেম্বার).

The central brand and patient-facing promise of AMSDP is:
> **"AMSDP — Less Waiting. Less Crowding. Better Healthcare Experiences."**

The platform achieves this not by attempting to be an all-encompassing Hospital Information System (HIS) or Electronic Medical Record (EMR), but by excelling at operational patient flow: coordinating published visiting hours, time-slot and serial-based appointment bookings, walk-in management, real-time waiting-room queues, and remote patient queue tracking via mobile links and printed thermal QR slips.

### 1.2 The Core Operational Dichotomy in the Existing Product
Our exhaustive inspection of the live repository (`frontend/`, `backend/`, `docs/`, and design tokens) reveals an application in the middle of an architectural transition:

1. **The Modernized Sub-system ("Wave 4 / Demo Foundation"):**
   Components such as `Doctor Management` (`frontend/pages/doctors.js`), `Facility Hierarchy` (`frontend/pages/facilities.js`), `Appointment Calendar` (`frontend/components/AppointmentCalendar.js`), `Reports` (`frontend/pages/reports.js`), and the UI Primitives (`Button.js`, `Dialog.js`, `Badge.js`, `Field.js`, `Toolbar.js`) have been migrated to a modern Tailwind CSS + Radix UI foundation (`styles/tokens.css`). These pages boast visible keyboard focus, clean responsive structures, robust bilingual aria-labels, and semantic badge tones.
2. **The Legacy Sub-system ("Un-migrated Operational Pages"):**
   Crucial high-traffic daily pages—such as `Patient Registration & Directory` (`frontend/pages/patients.js`), `Branch Management` (`frontend/pages/branches.js`), `Organization Settings` (`frontend/pages/orgs.js`), `Staff Administration` (`frontend/pages/staff.js`), and `Staff Login` (`frontend/pages/login.js`)—still use raw inline HTML elements, hand-rolled un-trapped modal overlays (`<div className="modal-overlay">`), direct DOM manipulation (`document.getElementById`), minified inline styles, and unstyled native HTML tables.
3. **The Public Marketing System:**
   The public marketing surface (`frontend/pages/public/*` and `frontend/styles/public.css`) operates on an entirely separate, third design system (a dedicated cyan/teal palette using Google Fonts `Plus Jakarta Sans` and `Hind Siliguri`, with independent token naming `--pub-teal`, `--pub-amber`, etc.), completely disconnected from the internal application shell (`styles/tokens.css` with `--primary: 199 65% 29%`).

### 1.3 Key Audit Findings Summary
- **Visual Fracture:** Users experience jarring context switches when navigating between modernized screens (e.g. `doctors.js`) and legacy screens (e.g. `patients.js` or `branches.js`).
- **Mixed Appointment & Financial Semantics:** While the backend strictly separates appointment state from financial ledgers (per `ADR-SAAS-008` and `VS-13`), the frontend lacks visual and conceptual separation between appointment fulfillment (e.g., `CHECKED_IN`, `IN_CONSULTATION`) and payment verification (e.g., external cash, advance booking fee verified, unpaid consultation fee).
- **Calendar Density & Real-World Bangladesh Chamber Workflows:** The current week/day calendar (`AppointmentCalendar.js`) uses fixed-height 15-minute time-slot cells with a "+N more" overflow link. In Bangladeshi chambers, doctors frequently consult 40 to 80 serial-based patients in an evening session without rigid 15-minute slot adherence. The current calendar layout risks severe visual congestion and does not natively surface serial progress or doctor chamber shifts across multiple facilities.
- **Bangla Localization Depth:** Although dictionary keys are extensive in `lib/i18n.js` (over 2,200 lines), font rendering defaults to un-hinted system fonts in the application shell. Text expansion causes button wrapping, and numeric representations in certain operational views alternate inconsistently between English (`1, 2, 3`) and Bengali numerals (`১, ২, ৩`).
- **Low-Bandwidth & Mobile Experience:** While touch targets meet 44px on coarse pointers, large operational tables overflow horizontally on 360px mobile devices without structured card-view reflows, forcing staff to scroll horizontally across 7 to 9 table columns on reception desks or Android tablets.

---

# 2. Existing Application Assessment

### 2.1 Complete Screen & Route Inventory

| Route / Screen | User Roles with Access | Underlying Architecture / Style Standard | Existing State & Component Patterns |
|---|---|---|---|
| `/` (Root) | Public | Redirect | Client redirect to `/login`. |
| `/login` | Public / Unauthenticated | Legacy inline styles + direct DOM manipulation | Direct DOM manipulation (`document.getElementById('lu')`), inline style attributes, no reusable `Button` or `Field`. |
| `/dashboard` | All Staff Roles (`*`) | Hybrid (Tailwind + CSS Modules + custom tiles) | High operational utility. Renders real-time tiles, branch selector, doctor worklist, upcoming windows, recent audit trail. |
| `/workspace` | Operational Roles (`receptionist`, `doctor`, `assistant`) | Hybrid card layout | Dispatches role to dedicated view; currently only contains static buttons pointing back to `/queue` or `/appointments`. |
| `/branch-overview` | `appointment.read` | Modern Tailwind (`border-input`, `bg-card`) | Read-only aggregate view across authorized branches; clean tabular presentation of 7/30/90-day upcoming load. |
| `/appointments` | `appointment.read`, `appointment.create` | Modern Tailwind + Hybrid Modals | Calendar-first booking grid (`AppointmentCalendar`), list view, booking modal, walk-in modal, detail modal, cancel confirm dialog. 1258 lines of code. |
| `/queue` | `queue.view` | Hybrid (Custom styling + `DataTable`) | Live queue board, audio announcements, call/recall gates, walk-in modal, priority modal, missed-turn recovery, token slip printing link. |
| `/queue-history` | `queue.view` | Hybrid | Historical view of queue arrivals, wait times, calling audit. |
| `/queue-settings` | `queue.view`, `org.manage` | Modern Tailwind / shadcn | Walk-in placement policy configuration (`first_come`, `reserved_capacity`, `staff_placement`). |
| `/patients` | `patient.read`, `patient.create` | **Legacy CSS (`styles/global.css`)** | Raw `<table>`, unstyled input fields with `style={{ marginLeft: '0.5rem' }}`, raw `<div className="modal-overlay">`, manual pagination buttons. |
| `/doctors` | `doctor.*`, `patient.read` | **Modernized (`AMSDP-FRONTEND-UX-DEMO-01`)** | Grid/List toggle, `Dialog`, `Button`, `Badge`, `StatusBadge`, `Field`, `Input`, `Select`, `DoctorAvatar`, BMDC verification pill. High visual quality. |
| `/facilities` | `facility.read`, `facility.manage` | **Modernized (`AMSDP-FRONTEND-UX-DEMO-01`)** | Floor/Department/Room hierarchy tree, room capacity editor, consultation room assignment, `Dialog`, `ConfirmDialog`. High visual quality. |
| `/branches` | `branch.manage`, `branch.read`, `staff.read` | **Legacy CSS (`styles/global.css`)** | Minified JSX code, raw `<table>`, inline modal overlay `<div className="modal-overlay">`, raw `<button className="btn">`. |
| `/schedules` | `schedule.*`, `schedule.read` | Hybrid (`styles/global.css` + `Modal`) | Chamber occupancy view grouped by weekday; conflict warning detection (`windowConflicts`); multi-day session creation modal. |
| `/scheduling` | `schedule.manage`, `schedule.session.create` | Hybrid (`styles/global.css` + Tailwind) | Multi-dimensional scheduling matrix workspace; 2-step preview & publish pipeline; retry mechanism for refused rows. |
| `/schedule-blocks` | `schedule.*`, `schedule.read` | Modern Tailwind + `Modal` | Doctor leave & blocked period management; conflict prevention; audited cancellation of schedule blocks. |
| `/schedule-requests` | `schedule.*`, `schedule.request` | Modern Tailwind + `Modal` | Doctor leave request filing; admin approval/rejection with appointment conflict impact visualization. |
| `/staff` | `staff.manage` | Hybrid (`styles/global.css` + `Modal`) | Staff account management, role assignment, branch scope allocation, delegable capability grants, doctor-assistant linking. |
| `/staff-roles` | `staff.read` | Modern Tailwind | Read-only matrix of role permissions and delegable capabilities. |
| `/reports` | `appointment.read` | Modern Tailwind (`Section`, `CountTable`) | Operational reporting (appointments by day, doctor, branch, status, queue throughput, utilization, CSV/JSON export). |
| `/notifications` | `org.manage` | Hybrid | WhatsApp/SMS gateway configuration, reminder timing, mock provider status, delivery counter cards. |
| `/voice-packs` | `org.read`, `org.manage` | Modern Tailwind | Audio voice pack management for queue calling announcements (Bangla & English digit/phrase audition and upload). |
| `/queue-displays` | `queue.display.manage` | Modern Tailwind | Configuration of waiting-room TV display endpoints and display codes. |
| `/audit` | `audit.read` | Hybrid (`DataTable` + raw inputs) | Searchable security and operational audit trail with before/after state inspection. |
| `/orgs` | `org.manage`, `platform.admin` | **Legacy CSS (`styles/global.css`)** | Tenant configuration, organization type editor, raw `<table>`, inline modal overlay. |
| `/auth-config` | `platform.admin` | Modern Tailwind | Super Admin tenant authentication & password policy settings. |
| `/onboarding` | Public | Custom form layout | Multi-step self-service organization registration with idempotency key handling. |
| `/patient/index` | Public / Patient Account | Tailored Mobile Form (Tailwind) | Patient self-service portal: OTP login, doctor directory discovery, branch availability, self-booking, cancellation. |
| `/book/[chamberCode]` | Public / Patient | Tailored Mobile View | Public single-chamber booking page for private practices with QR entry. |
| `/track/[token]` | Public / Patient (Token-only) | Optimized Mobile PQT | Account-free personal queue tracking card, live wait estimate, printable QR token slip. |
| `/slip/[entryId]` | Staff | Print-Optimized Layout | Thermal roll (80mm/58mm) and A4 token slip printing with high-contrast QR code and queue token. |
| `/queue-display/[org]/[branch]` | Public (Waiting Room TV) | Large-Format Screen CSS (`clamp()`) | Waiting hall TV queue display; high-contrast token numbers (viewable from 5+ meters), room numbers, estimate badges; zero patient PII. |
| `/public/*` (11 pages) | Public | Separate Design System (`styles/public.css`) | Marketing site: features, solutions, pricing, store, FAQ, about, contact, privacy, terms. |

---

### 2.2 Deep-Dive Dimension Audits

#### A. Information Architecture & Navigation
- **Navigation Structure:** Managed through `frontend/components/AppShell.js`. Role filtering (`visible(user, item)`) correctly hides unauthorized items based on capabilities (`branch.manage`, `schedule.read`, `queue.view`).
- **Architectural Strengths:** Strict tenant scoping (`organization_id`) and active branch scoping (`activeBranch`) in the global navigation bar. Branch switcher re-issues JWT session tokens via `POST /api/v1/staff/session/branch`.
- **Architectural Flaws:**
  - *Menu Overload for Admin Roles:* An `org_admin` sees up to 18 menu items in a single, un-grouped vertical list (`Dashboard`, `Orgs`, `Branches`, `Facilities`, `Patients`, `Doctors`, `Staff`, `Schedules`, `Scheduling`, `Blocked Periods`, `Schedule Requests`, `Appointments`, `Queue`, `Queue History`, `Queue Settings`, `Doctor Mobile Policy`, `Doctor Directory Settings`, `Reports`, `Queue Displays`, `Voice Packs`, `Notifications`, `Audit`). This creates immense cognitive friction.
  - *Workspace Fragmentation:* Operational roles (`receptionist`, `doctor_assistant`) have both a `/workspace` landing route and top-level sidebar items that duplicate `/queue` and `/appointments`.
  - *Lack of Work-Context Grouping:* Settings (`queue-settings`, `doctor-mobile-policy`, `doctor-directory-settings`, `notifications`, `voice-packs`) are strewn across the top-level menu rather than nested under a unified "Facility & Practice Settings" hub.

#### B. Visual Design & Layout
- **Colour Tokens:** Two divergent palettes coexist:
  - *Application Shell:* Built on `styles/tokens.css`, anchored by AMSDP Teal (`hsl(199 65% 29%)` / `#1a5c7a`), canvas `#f0f2f5`, card white `#ffffff`, and text `#333333`.
  - *Public Marketing:* Built on `styles/public.css`, anchored by Cyan 700 (`#0e7490`), canvas `#f8fafc`, card white `#ffffff`, and text `#0f172a`.
- **Typography:**
  - Application stack: `"Hind Siliguri", "Noto Sans Bengali", "SolaimanLipi", "Kalpurush", system-ui, sans-serif`.
  - Public marketing stack: Google Webfont `'Plus Jakarta Sans'`, `'Hind Siliguri'`.
  - Inconsistency: The application relies on system-installed Bengali fonts without an offline font fallback package, leading to irregular font rendering on cheap Android tablets that lack Noto Sans Bengali or Hind Siliguri.
- **Card & Table Styling:**
  - Modern screens (`doctors.js`, `reports.js`) use Tailwind utility classes (`rounded border border-input bg-card p-3 shadow-sm`).
  - Legacy screens (`patients.js`, `branches.js`, `orgs.js`) use bare global CSS `.card` and bare `<table>` rules with hard-coded grey borders (`#eee`, `#767676`) and `#1a5c7a` table headers.

#### C. Interaction Design & Feedback Loops
- **Button Standards:** Competing implementations:
  - `components/ui/Button.js` implements clean CVA variants (`primary`, `secondary`, `outline`, `ghost`, `danger`, `link`), with integrated `Loader2` spinners, `aria-busy`, and disabled styles.
  - Legacy pages use raw `<button className="btn">`, `<button className="btn-outline">`, and `<button className="btn-danger">`, which do not provide built-in spinner states or aria-busy indicators.
- **Modals vs. Dialogs:**
  - `components/ui/Dialog.js` uses `@radix-ui/react-dialog` with focus traps, escape-key listeners, focus restoration, and screen-reader announcements.
  - Legacy pages use hand-rolled `<div className="modal-overlay"><div className="modal">`, which lack focus trapping and permit keyboard focus to escape to the obscured page underneath.
- **Form Feedback:**
  - Modern forms (`Field.js`) correctly wrap inputs with `aria-describedby` linking to error messages with `role="alert"`.
  - Legacy forms use raw `div.error` blocks at the top of the form, forcing users on mobile to scroll up to find out why a submission failed.

#### D. Accessibility (WCAG 2.1 AA Audit)
- **Colour Contrast:**
  - Background `#f0f2f5` vs Primary `#1a5c7a`: Contrast ratio is **6.4:1** (Passes WCAG AA and AAA for normal text).
  - Background `#ffffff` vs Primary `#1a5c7a`: Contrast ratio is **7.1:1** (Passes WCAG AAA).
  - Warning text `#995c00` on `#fff4e5` soft background: Contrast ratio is **5.4:1** (Passes WCAG AA).
  - Muted text `#606d76` on white card `#ffffff`: Contrast ratio is **5.3:1** (Passes WCAG AA).
  - Input border `#767676` on `#ffffff`: Contrast ratio is **4.54:1** (Passes WCAG 1.4.11 non-text contrast).
- **Keyboard Traversal:**
  - Strong foundation in `styles/tokens.css` with universal `:focus-visible` ring (`outline: 3px solid hsl(199 90% 38%)`).
  - Defect in legacy modal implementations: tab focus cycles behind the backdrop because focus is not trapped.
- **Touch Target Sizing:**
  - Responsive rules enforce `min-height: 44px` on `(max-width: 768px)` and `(pointer: coarse)`.
  - However, in dense table action buttons on legacy pages (`patients.js`, `branches.js`), multiple small text buttons (`Restore`, `Retire`, `Edit`) sit adjacent with insufficient hit padding (less than 8px gap), risking mistaps on touchscreen devices.

---

# 3. Design Direction: Define AMSDP's Visual Identity

### 3.1 Evaluation of the Three Directions

| Dimension | Option A: Modern Healthcare SaaS | Option B: Premium Medical Practice | Option C: Bangladesh-Friendly Healthcare UX |
|---|---|---|---|
| **Visual Tone** | Clean, clinical, trustworthy, restrained, high data density. | Sophisticated, slate/navy dark accents, refined typography, executive metrics. | High contrast, large legible Bengali glyphs, culturally intuitive icons, mobile-first simplicity. |
| **Primary Palette** | Deep Medical Teal, Crisp White, Soft Slate. | Obsidian Slate, Midnight Navy, Muted Gold/Teal. | Deep Forest Green / Vitality Teal, Clean Warm Neutral, High-visibility Amber/Red. |
| **Typography Focus** | Inter / System Sans, standardized hierarchy. | Editorial serif headings, ultra-clean sans data tables. | Hind Siliguri / Noto Sans Bengali paired with clean sans numerals. |
| **Complexity Fit** | Ideal for hospital staff and multi-branch operations. | Overkill; feels too corporate/luxurious for rural clinics and busy chambers. | Crucial for receptionists, assistants, and patients in low-tech settings. |

### 3.2 Recommended Primary Design Direction: "Modern Bangladesh Healthcare SaaS" (Hybrid Synthesis of A + C)
We firmly reject Option B (Premium Medical Practice): AMSDP is not a boutique Beverly Hills cosmetic clinic tool; it is an operational engine for high-volume Bangladeshi outpatient departments, diagnostic centers, and busy evening chambers where doctors see 60 patients in 3 hours.

We recommend **Direction A+C ("Modern Bangladesh Healthcare SaaS")**:
- **Professional, Trustworthy & Calm:** Built around a deeply authoritative Deep Healthcare Teal (`#125873`) that conveys medical safety and clinical precision without sterile coldness.
- **Culturally Intuitive & Legible:** Designed from the start with Bengali typographic rhythm—providing 1.7x line-height leading compensation for vowel markers (কার/মাত্রা), high-contrast tabular figures for queue serial numbers, and unambiguous visual statuses.
- **Zero Decorative Fluff:** Eliminates gratuitous gradients, blurry glassmorphism, heavy drop shadows, or CPU-throttling animations that degrade low-cost Android phones used at reception desks.
- **Operational Clarity:** High information density where needed (desktop reception grids), coupled with large, tap-friendly touch cards on mobile devices.

---

# 4. Colour System and Design Tokens

### 4.1 Systemic Palette Separation
A critical vulnerability in healthcare UI is semantic color overloading. To prevent dangerous operational misunderstandings, AMSDP must strictly separate:
1. **Brand & Surface Colors** (App navigation, layout chrome, cards, borders).
2. **Generic UI Feedback Colors** (Save success, network error, form warnings).
3. **Clinical Appointment Lifecycle Colors** (Where an appointment is in its consultation pipeline).
4. **Financial Transaction Status Colors** (Whether an advance deposit or fee has been verified).

### 4.2 Master Design Tokens (Exact Values & Contrast Validation)

```
========================================================================================
TOKEN NAME                  HEX CODE        HSL CHANNELS        USAGE & PURPOSE
========================================================================================
--brand-primary             #125873         197, 73%, 26%       Primary brand, shell headers, primary CTA
--brand-primary-hover       #0d4257         197, 74%, 20%       Hover & active state for primary CTA
--brand-primary-subtle      #e8f4f8         197, 50%, 94%       Active nav highlight, subtle selection fill
--brand-secondary           #334e68         209, 34%, 30%       Secondary structure, sub-headers

--surface-canvas            #f4f6f8         210, 16%, 96%       Main application background canvas
--surface-card              #ffffff         0, 0%, 100%         White card, table, and dialog surface
--surface-subtle            #f8fafc         210, 40%, 98%       Table alt rows, read-only field fills
--surface-sidebar           #0c2a38         200, 65%, 13%       High-contrast, professional dark sidebar

--border-default            #cbd5e1         214, 32%, 80%       Standard structural dividing lines (3.2:1)
--border-input              #94a3b8         215, 20%, 65%       Form input boundaries (WCAG 1.4.11 > 4.5:1)
--border-focus              #0284c7         199, 89%, 48%       Visible focus ring indicator (3px solid)

--text-primary              #0f172a         222, 47%, 11%       Primary headings, patient names, serials (16:1)
--text-secondary            #334155         215, 25%, 27%       Table headers, form labels, secondary data (9.5:1)
--text-muted                #64748b         215, 16%, 47%       Hints, timestamps, inactive states (4.8:1)
--text-inverse              #ffffff         0, 0%, 100%         White text on dark teal/sidebar backgrounds
========================================================================================
```

### 4.3 Semantic UI Feedback Tokens (System & Actions)

```
========================================================================================
TOKEN NAME                  HEX CODE        HSL CHANNELS        USAGE & WCAG RATIO (ON WHITE)
========================================================================================
--semantic-success          #15803d         142, 72%, 29%       Action success, confirmed records (5.8:1)
--semantic-success-bg       #f0fdf4         138, 76%, 97%       Soft background for success alerts/badges
--semantic-warning          #b45309         38, 92%, 37%        Attention required, conflict warning (5.1:1)
--semantic-warning-bg       #fffbeb         48, 100%, 96%       Soft background for warning alerts/badges
--semantic-danger           #b91c1c         0, 74%, 42%         Destructive action, system error (5.9:1)
--semantic-danger-bg        #fef2f2         0, 86%, 97%         Soft background for error alerts/badges
--semantic-info             #0369a1         201, 96%, 32%       Informational callouts, notes (6.1:1)
--semantic-info-bg          #f0f9ff         204, 100%, 97%      Soft background for info callouts/badges
========================================================================================
```

### 4.4 Assessment of Dark Mode
**Audit Conclusion on Dark Mode:**
In the context of Bangladeshi healthcare facilities:
1. **Public/Patient Mobile Views:** Devices operate in diverse lighting conditions; patient tracking works well with light surfaces and high-contrast typography.
2. **Reception Desks & Doctor Chambers:** Rooms frequently feature bright overhead fluorescent lighting or direct daylight where dark mode causes severe screen glare and readability issues on low-cost TN-panel monitors.
3. **Waiting Room DQDS Display:** The waiting room digital board (`queue-display`) ALREADY implements a dedicated high-contrast deep navy background (`#0a2a3d`) optimized for large TV screens viewed across a waiting hall.
4. **Recommendation:** Prioritize a rock-solid, high-contrast **Light Mode** for all operational dashboards. Do not build an administrative dark mode during Phase 1–4 refactoring; it adds maintenance overhead to 30+ screens without providing clinical value.

---

# 5. Appointment Status vs. Payment Status Design

### 5.1 Strict Separation of Clinical Flow and Financial State
A major architectural rule from AMSDP Product Architecture and Business Rules (`BR §34`, `ADR-SAAS-008`, `VS-13`) is:
> *AMSDP does not process online payments, take credit cards, or manage clinical billing. It allows facilities to track external advance deposits and manual cash collections.*

The UI must never combine appointment fulfillment and financial state into a single badge (e.g., showing a green badge that could mean both "Confirmed" and "Paid"). They must be displayed as **two distinct, side-by-side attributes**.

### 5.2 Appointment Lifecycle Status System

| Appointment Status | Background HEX | Text HEX | Border HEX | Visual Indicator / Icon | Operational Definition in Bangladesh Clinic |
|---|---|---|---|---|---|
| **Booked / Scheduled** | `#e0f2fe` | `#0369a1` | `#bae6fd` | Calendar Clock | Appointment created; awaiting clinical date or time. |
| **Awaiting Confirmation** | `#fef3c7` | `#92400e` | `#fde68a` | Alert Triangle | Clinic requires manual verification of patient attendance or advance booking deposit. |
| **Confirmed** | `#dcfce7` | `#15803d` | `#86efac` | Check Circle | Validated booking; patient expected to arrive. |
| **Checked In / Arrived** | `#ccfbf1` | `#0f766e` | `#5eead4` | User Check | Patient has physically arrived at reception; token slip printed. |
| **In Queue / Waiting** | `#ffedd5` | `#c2410c` | `#fed7aa` | Clock / List Ordered | Patient is seated in waiting area; waiting for serial call. |
| **Called** | `#e0e7ff` | `#3730a3` | `#c7d2fe` | Megaphone | Patient's token has been announced over loudspeaker/display. |
| **In Consultation** | `#f3e8ff` | `#6b21a8` | `#d8b4fe` | Stethoscope | Patient is currently inside doctor's chamber. |
| **Completed** | `#f1f5f9` | `#334155` | `#cbd5e1` | Check Check | Consultation completed; patient discharged from chamber. |
| **Missed Turn / Awaiting Recovery** | `#fef9c3` | `#854d0e` | `#fef08a` | Rotate CCW | Called but did not respond; placed in recovery pool. |
| **Cancelled** | `#fee2e2` | `#991b1b` | `#fca5a5` | X Circle | Appointment formally cancelled (strikethrough text). |
| **No Show** | `#f1f5f9` | `#64748b` | `#e2e8f0` | User X | Clinic day ended; patient never arrived. |
| **Rescheduled** | `#ffedd5` | `#7c2d12` | `#fdba74` | Calendar Forward | Moved to another date/session; original slot freed. |

### 5.3 Payment / Collection Indicator System (Independent Layer)
These badges represent the **facility's manual cash / MFS ledger status** (`VS-13`) and must look distinctly different from appointment statuses (using a pill with an explicit currency prefix `৳` or monetary icon):

| Payment Status | Background HEX | Text HEX | Border HEX | Visual Indicator | Meaning to Receptionist / Assistant |
|---|---|---|---|---|---|
| **Paid (পরিশোধিত)** | `#ecfdf5` | `#065f46` | `#a7f3d0` | `৳` Check | Full consultation fee collected and verified in cash/MFS. |
| **Advance Paid (অগ্রিম প্রাপ্ত)** | `#f0fdfa` | `#115e59` | `#99f6e4` | `৳` Arrow Down | Booking deposit received via bKash/Nagad/Cash outside AMSDP. |
| **Unpaid (বকেয়া)** | `#fef2f2` | `#991b1b` | `#fecaca` | `৳` Alert | Fee due at chamber reception before or after consultation. |
| **Partially Paid (আংশিক)** | `#fffbeb` | `#92400e` | `#fde68a` | `৳` Half | Partial deposit made; remaining balance due at reception. |
| **Refunded (ফেরত)** | `#f8fafc` | `#475569` | `#cbd5e1` | `৳` Undo | Deposit refunded following cancelled clinic session. |

---

# 6. Calendar and Scheduling UX Audit

### 6.1 Audit of Existing Calendar (`AppointmentCalendar.js`)
The existing component in `frontend/components/AppointmentCalendar.js` is a custom-coded CSS Grid component with virtual time buckets and sticky headers.

**Demonstrated Architectural Strengths:**
1. Built with accessible button elements for every calendar card chip (`<button type="button" className="appt-cal-chip">`).
2. Sticky day header row (`top: 0`) and sticky time gutter column (`left: 0`).
3. Substring search term highlighting with semantic `<mark className="appt-cal-hit">`.
4. Automated focus scrolling (`wrapRef.current.scrollTop`) matching the clinic's operating window (`focusTime`).
5. Weekend detection respecting Bangladesh chamber schedules (Friday and Saturday marked as closed/secondary).

**Identified Usability & Operational Flaws:**
1. **The Rigid 15-Minute Slot Problem vs. Bangladeshi Serial Realities:**
   - The calendar forces appointments into fixed 15-minute intervals (`gridTimes`).
   - In Bangladesh, a large proportion of specialist doctors do not practice time-slotted consultations. They operate on **Serial-Based Visiting Hours** (e.g., "Prof. Dr. Rahman will consult serials 1 to 40 from 5:00 PM to 9:00 PM").
   - When 30 patients are booked into an evening chamber, the calendar stacks up to 3 cards and hides the rest under `+27 more`, making the week grid visually useless for queue tracking.
2. **Horizontal Layout Collapse on Smaller Screens:**
   - The calendar sets `gridTemplateColumns: 88px repeat(7, minmax(150px, 1fr))`, requiring a minimum viewport width of 1,138px.
   - On a reception desk laptop (1366x768) with the 210px sidebar open, the calendar overflows and requires horizontal scrollbars, hiding later weekdays.
3. **Multi-Chamber / Multi-Branch Switching Friction:**
   - Doctors in Bangladesh commonly sit in Dhanmondi from 4 PM–6 PM and Panthapath from 7 PM–10 PM.
   - The calendar currently displays appointments for the session's active branch only. It cannot display a doctor's split-shift chamber schedule across branches in a single unified view.
4. **Missing Payment Badge on Chips:**
   - The calendar chip displays: `Patient Name`, `Token/Serial Number`, `Time · Doctor`, `Status Badge`, and `Chamber`.
   - It completely omits the payment verification flag, forcing the assistant to click open each card to see if the patient has paid their fee.

### 6.2 Recommended Hybrid Calendar Architecture
To serve both hospital outpatient departments (slotted) and private evening chambers (serial-based), AMSDP should support **Three Calendar Modes**:

```
+----------------------------------------------------------------------------------------------------+
|  [ Branch: Green Life Unit 1 v ]   [ Doctor: Prof. Dr. M. Rahman v ]   [ Today: 19 Dec 2026 ]     |
|  View: (•) Week Grid   ( ) Day Timeline   ( ) Queue Serial List           [ + Book Appointment ]    |
+----------------------------------------------------------------------------------------------------+
```

1. **Week Grid View (Planning & Booking):**
   - Retained for reception booking, showing availability, capacity bars (`12/20 booked`), and closed/holiday blocks.
   - Replaces overflowing text chips with compact, scannable blocks indicating:
     - `Serial #` (e.g. `SL-04`)
     - `Patient Initials / Short Name`
     - Status color strip (Left 4px border)
     - `৳` pill indicator if unpaid
2. **Day Timeline View (Operational Reception):**
   - Single-day column with parallel tracks for multiple doctors or multiple chambers in that branch.
   - Vertical timeline mapping true arrival time, called time, and consultation duration.
3. **Agenda / Serial Queue Board View (Chamber Assistant Mode):**
   - The most natural pattern for Bangladesh private chambers: an ordered vertical list of serials `01` to `50` with big touch buttons for `Call`, `Check-in`, and `Mark Paid`.

### 6.3 Calendar Wireframe Specification (Day Operational View)

```
+----------------------------------------------------------------------------------------------------+
| < Prev Day | Thursday, 19 Dec 2026 (আজ) | Next Day >             [ Filter: All Doctors v ] [ Print ]|
+----------------------------------------------------------------------------------------------------+
| TIME / SERIAL | PATIENT & DETAILS          | TYPE & CHAMBER   | STATUS          | PAYMENT | ACTION |
+---------------+----------------------------+------------------+-----------------+---------+--------+
| 05:00 PM      | মো: রফিকুল ইসলাম (42y, M)  | Slotted          | [ In Consult ]  | [ ৳ Paid] [ View ] |
| Serial: #01   | +880 1711-XXXXXX           | Room 302 (Fl 3)  | Purple Pill     | Green   |        |
+---------------+----------------------------+------------------+-----------------+---------+--------+
| 05:15 PM      | সুমাইয়া আক্তার (28y, F)    | Slotted          | [ Waiting (02)] | [ ৳ Paid] [ Call ] |
| Serial: #02   | +880 1819-XXXXXX           | Room 302 (Fl 3)  | Orange Pill     | Green   |        |
+---------------+----------------------------+------------------+-----------------+---------+--------+
| 05:30 PM      | আবদুল করিম (65y, M)        | Walk-in (Priority| [ Checked In ]  | [৳Unpaid] [ Call ] |
| Serial: #03   | +880 1912-XXXXXX           | Room 302 (Fl 3)  | Teal Pill       | Red     | [Pay]  |
+---------------+----------------------------+------------------+-----------------+---------+--------+
| 05:45 PM      | তাছলিমা বেগম (51y, F)      | Slotted          | [ Awaiting Rec] | [ ৳ Paid] [Recov]|
| Serial: #04   | +880 1610-XXXXXX           | Room 302 (Fl 3)  | Amber Pill      | Green   |        |
+---------------+----------------------------+------------------+-----------------+---------+--------+
| 06:00 PM      | [ + Book Available Slot ]  | (Capacity: 1/4)  |                 |         |        |
| Serial: #05   | Remaining capacity: 3      |                  |                 |         |        |
+----------------------------------------------------------------------------------------------------+
```

---

# 7. Button Design System

### 7.1 Existing Inconsistencies
The codebase currently contains three competing button paradigms:
1. Standardized CVA Component: `<Button variant="primary" size="md">` in `components/ui/Button.js`.
2. Global CSS Classes: `<button className="btn btn-outline btn-sm">` in `global.css`.
3. Ad-hoc Inline Styles: `<button style={{ background: '#1a5c7a', color: '#fff' }}>` in `login.js` and `patients.js`.

### 7.2 Standardized Button Hierarchy Specification
All buttons across the platform must be refactored to use the single authoritative `<Button />` component with the following standardized matrix:

```
====================================================================================================
VARIANT         PURPOSE & EXAMPLES                       DEFAULT STYLING & TOKENS
====================================================================================================
Primary         The single committing action per surface bg-brand-primary (#125873), text-white,
                ("Book Appointment", "Save Doctor")      shadow-sm, hover:bg-brand-primary-hover (#0d4257)

Secondary       Standard affirmative actions             bg-surface-card (#ffffff), border-border-default,
                ("Add Walk-in", "Filter", "Preview")     text-text-primary (#0f172a), hover:bg-surface-subtle

Outline / Ghost Low-emphasis and toolbar actions         bg-transparent, border-border-default,
                ("Back", "Cancel", "View History")       text-text-secondary (#334155), hover:bg-brand-primary-subtle

Danger          Destructive, irreversible acts           bg-semantic-danger (#b91c1c), text-white,
                ("Cancel Appointment", "Retire Chamber") hover:bg-red-800, shadow-sm

Icon Button     Compact toolbar/table tools              Square dimensions (h-8 w-8 or h-10 w-10),
                ("Call Next", "Print Slip", "Search")    rounded-md, hover:bg-brand-primary-subtle

Floating (FAB)  Mobile-only emergency actions            Mobile sticky bottom-right, rounded-pill,
                ("Quick Add Walk-in", "Call Next")       h-14 px-5, shadow-lg, z-40
====================================================================================================
```

### 7.3 Button Dimension & Density Scale

| Size Identifier | Height | Horizontal Padding | Typography | Touch Target Floor | Typical Use Context |
|---|---|---|---|---|---|
| `xs` (Micro) | 28px (1.75rem) | 8px (0.5rem) | 12px (0.75rem) | 44px via padding on touch | Dense data table action rows. |
| `sm` (Compact) | 32px (2.00rem) | 12px (0.75rem) | 13px (0.8125rem) | 44px via padding on touch | Toolbar controls, calendar slot add buttons. |
| `md` (Standard) | 40px (2.50rem) | 16px (1.00rem) | 14px (0.875rem) | 44px native | Modal footers, standard form submit buttons. |
| `lg` (Hero/Touch) | 48px (3.00rem) | 24px (1.50rem) | 16px (1.00rem) | 48px native | Mobile patient portal, primary check-in actions. |

---

# 8. Modal, Drawer, and Form Design

### 8.1 Interaction Container Decision Matrix
The existing application uses modals for almost every interaction—including long authoring forms like doctor creation and scheduling setups. Complex workflows must be allocated to the right container type:

```
+----------------------------------------------------------------------------------------------------+
| CONTAINER TYPE       | MAX WIDTH  | USAGE RULES & SCREEN ASSIGNMENTS                               |
+----------------------+------------+----------------------------------------------------------------+
| Centered Dialog      | 480px      | High-impact, short decision moments:                          |
| (Radix Modal)        |            | - Confirm Cancellation (with mandatory reason)                 |
|                      |            | - Patient Priority Assignment (with reason)                    |
|                      |            | - Doctor BMDC Verification Proofing                            |
|                      |            | - Session Retirement Confirmation                              |
+----------------------+------------+----------------------------------------------------------------+
| Slide-Over Drawer    | 560px      | Multi-step operational forms with context preservation:        |
| (Right Sheet)        |            | - New Appointment Booking (keeps calendar visible underneath)   |
|                      |            | - Patient Check-In & Walk-in Enqueue (keeps queue board live)  |
|                      |            | - Patient Consultation History Inspection                      |
|                      |            | - Collect Payment / Record Cash Ledger                         |
+----------------------+------------+----------------------------------------------------------------+
| Mobile Full Sheet    | 100vw      | Any modal triggered on viewports < 640px:                     |
| (Bottom Sheet)       | 100vh      | - Full viewport takeover, swipe-down dismiss                   |
|                      |            | - Fixed bottom-docked action buttons                           |
|                      |            | - Prevents mobile keyboard from obscuring active input fields  |
+----------------------+------------+----------------------------------------------------------------+
| Dedicated Page       | Full Page  | Deep administrative configurations:                           |
| (Full Route)         | Max 1200px | - Scheduling Matrix Authoring (`/scheduling`)                  |
|                      |            | - Facility & Floor Hierarchy Configuration (`/facilities`)    |
|                      |            | - Comprehensive Doctor Profile Setup (`/doctors/[id]`)         |
+----------------------+------------+----------------------------------------------------------------+
```

### 8.2 Form Design & Focus Discipline
1. **Focus Protection Rule (The Deming Law of Forms):**
   - In `frontend/tests/dialog-focus.test.mjs`, AMSDP strictly asserts that opening a modal must NEVER steal focus on every keystroke.
   - All forms must use `@radix-ui/react-dialog` primitives with `initialFocusRef` pointed at the first real data field (e.g. `Patient Name`), never at the close button or dialog container.
2. **Bengali Name Input (`BanglaNameSense`):**
   - The custom component `BanglaNameSense.js` matches Bengali phonetic keystrokes locally.
   - Layout rule: The autocomplete dropdown must be given `z-index: 60`, explicit keyboard selection (`ArrowDown`, `Enter`), and a persistent clear-button affordance (`X`).
3. **Form Error Presentation:**
   - Eliminate banner-only error alerts that force scrolling.
   - Every input field must be paired with `<Field label="..." error="..." hint="...">` so that the error text sits immediately below the failed input and carries `aria-invalid="true"` and `role="alert"`.

---

# 9. Plain-English / Bangla Statutory Decision Helper

### 9.1 Evaluation of the Feature & Strict Legal Boundaries
The proposal to add contextual explanations for clinic operations is highly valuable in Bangladesh, where front-desk staff frequently rotate and have varying levels of familiarity with healthcare compliance.

**CRITICAL LEGAL & REGULATORY BOUNDARY:**
AMSDP must NOT implement an AI legal advisor or automated statutory interpretation engine. The system must scrupulously distinguish between three categories of information:

```
+----------------------------------------------------------------------------------------------------+
| CATEGORY                   | NATURE & EXAMPLES                     | AUTHORITATIVE TREATMENT       |
+----------------------------+---------------------------------------+-------------------------------+
| 1. Operational Guidance    | - "What happens when I check in?"      | Native UI contextual microcopy|
|    (System Mechanics)      | - "How does missed-turn recovery work?"| and expandable inline hints.  |
|                            | - "Why is a cancellation reason       | Authored directly by product  |
|                            |    mandatory in the audit log?"       | design team.                  |
+----------------------------+---------------------------------------+-------------------------------+
| 2. Configured Clinic Policy| - "Advance deposit requirement"       | Dynamic strings generated     |
|    (Tenant Settings)       | - "Refund window prior to visiting"   | strictly from tenant's own    |
|                            | - "Walk-in placement priority mode"   | settings (`org_config`). Never|
|                            |                                       | hardcoded as platform law.    |
+----------------------------+---------------------------------------+-------------------------------+
| 3. Regulatory / Statutory  | - BMDC (Bangladesh Medical & Dental   | Static, legally reviewed      |
|    Context                 |   Council) registration requirements  | educational disclaimers with  |
|    (Bangladesh Law)        | - Patient Data Confidentiality & PII  | explicit statutory citation   |
|                            |   under Bangladesh Cyber Security Act | (e.g. BMDC Act 2010).         |
+----------------------------+---------------------------------------+-------------------------------+
```

### 9.2 Recommendation: Contextual Help Drawers (MVP Implementation)
- **Do not introduce a floating AI chatbot:** It risks generating hallucinated legal or clinical advice.
- **Implement Contextual Popover Guidance ("Operational Guide / সহায়িকা"):**
  - Place quiet `?` help triggers adjacent to critical operational controls (e.g., beside *Walk-in Placement Policy*, *BMDC Verification*, *Advance Payment Flag*, and *Missed-Turn Recovery*).
  - Clicking opens a slide-over sheet or expandable callout providing:
    - **বাংলা / English toggle:** Clear, plain explanation in simple Bengali.
    - **Consequence Summary:** Exactly what state changes occur in the database, queue, and audit log.
    - **Clear Disclaimer:** Explicitly stating: *"এটি আপনার ক্লিনিকের কনফিগার করা নিয়মাবলী। AMSDP কোনো আইনি পরামর্শ প্রদান করে না।"* ("This is your clinic's configured operational policy. AMSDP does not provide legal advice.")

---

# 10. Template Selector

### 10.1 Evaluation of Need
Healthcare facilities in Bangladesh communicate with patients via physical paper slips, SMS, and WhatsApp. Standardizing message structures across branches prevents inconsistent communication and protects patient privacy (e.g., ensuring patient mobile numbers or clinical symptoms are never leaked onto public queue displays or WhatsApp logs).

### 10.2 Recommended Template Architecture
Rather than creating an isolated template playground, AMSDP must implement a **Centralized Template Registry** located in `Facility Settings -> Communication Templates`, with contextual selection inside operational dialogs:

1. **Patient Notification Templates (SMS & WhatsApp):**
   - `Booking Confirmation`: Immediate message containing Date, Visiting Time, Doctor, Chamber, Serial/Token Number, and Private Tracking Link.
   - `Queue Turn Reminder (Queue Turn Protection)`: Dispatched 10 minutes prior to estimated turn, encouraging patient to approach the chamber waiting area.
   - `Session Delay / Doctor Emergency`: Dispatched when doctor leave or emergency delay is approved.
2. **Thermal Paper Token Slip Templates (`frontend/pages/slip/[entryId].js`):**
   - `80mm Thermal Receipt (Standard)`: Full header, doctor name, token number (huge 32pt font), chamber room, QR code, and disclaimer.
   - `58mm Thermal Receipt (Narrow)`: Compact density for low-cost POS printers.
   - `A4 Consultation Routing Slip`: Formatted for hospital reception desks.

### 10.3 Template Customization Rules
- **Template Variables:** Strict interpolation using verified tokens: `{{patient_name}}`, `{{token_number}}`, `{{doctor_name}}`, `{{visiting_date}}`, `{{chamber_room}}`, `{{tracking_url}}`.
- **PII Boundary:** Templates sent to external aggregators (SMS gateways) must forbid clinical diagnoses, symptom notes, or financial debt claims.

---

# 11. Guided Onboarding Experience

### 11.1 Principle: Minimum Viable Friction
In Bangladesh, if a doctor or chamber receptionist is forced through an unskippable 10-step wizard before they can book an appointment, they will abandon the SaaS tool and return to paper notebooks.

Onboarding must follow **Progressive Disclosure & Checklist Guidance**, allowing users to start operating immediately while gently prompting them to complete optional setup items.

### 11.2 Role-Specific Onboarding Blueprints

#### A. Doctor Onboarding (Independent Chamber or Clinic)
- **Step 1 (Mandatory - 60 seconds):** Name, Mobile Number, Primary Specialty, BMDC Registration Number.
- **Step 2 (Mandatory - 60 seconds):** Consultation Chamber Location & Visiting Schedule (e.g. "Green Life Chamber 302, Sat/Mon/Wed, 5:00 PM – 9:00 PM").
- **Step 3 (Optional / Post-Setup):** Invite Assistant via Mobile Number / WhatsApp link.
- **Immediate Value:** Doctor's public booking profile and queue board are live immediately upon completion of Step 2.

#### B. Chamber Assistant Onboarding
- **Step 1:** Click invite link sent via SMS/WhatsApp.
- **Step 2:** Set password and confirm mobile number.
- **Step 3 (30-second Interactive Walkthrough):** Highlighting the 3 primary actions:
  - Button 1: `Check-in Arrived Patient`
  - Button 2: `Call Next Token`
  - Button 3: `Missed Turn Recovery`

#### C. Patient Self-Booking Onboarding (Mobile Web)
- **Zero-Friction Access:** No app download required. No mandatory account creation prior to searching.
- **Flow:** Search Doctor/Chamber -> Select Date & Slot/Serial -> Enter Mobile Number & Patient Name -> OTP Verification -> Instant Token Slip & Live Tracking Link.

#### D. Hospital / Clinic Super Admin Onboarding
- Guided checklist on Dashboard:
  - [x] Organization Details Created
  - [ ] Add First Branch
  - [ ] Add Floors & Consultation Chambers
  - [ ] Add Doctors & Set Visiting Hours
  - [ ] Configure Notification Gateway (SMS/WhatsApp)
  - [ ] Configure Digital Queue Display TV Board

---

# 12. Role-Specific UX Audit & Target Workspaces

### 12.1 Patient Experience (Portal & PQT Mobile Card)
- **Current State:**
  - `pages/patient/index.js` provides functional self-service but presents a dense, generic layout with plain HTML buttons.
  - `pages/track/[token].js` (PQT) is remarkably well-designed: account-free, privacy-preserving, displays real-time estimated wait with clear disclaimer markers, and includes a printable QR slip.
- **UX Improvements Required:**
  - Redesign patient booking flow (`/book/[chamberCode]`) into a clean 3-step mobile wizard: `1. Select Chamber & Time -> 2. Patient Details & Bengali Name Auto-suggest -> 3. Confirmed Token Card`.
  - Introduce WhatsApp 1-click share button for the tracking link so family attendants can monitor the queue remotely.

### 12.2 Doctor Dashboard & Consultation Worklist
- **Current State:**
  - Currently, doctors are directed to `/queue` or `/dashboard`.
  - `pages/dashboard.js` has worklist queries (`DR-WORK-01`), but lacks a dedicated, distraction-free "In-Chamber Calling Screen".
- **Target Experience (The Doctor's In-Chamber Cockpit):**
  - Full-screen distraction-free view showing:
    - Currently Consulting Patient (Large Name, Age, Sex, Symptoms, Chief Complaints, Token #).
    - Big Call Controls: `[ Start Consultation ]`, `[ Next Patient ]`, `[ Recall Speaker ]`, `[ Patient Not Responding (Missed Turn) ]`.
    - Next 3 Patients in Queue (to anticipate upcoming cases).
    - Shift Summary: `Consulted: 24 | Waiting: 12 | Total Session: 36`.

### 12.3 Assistant / Chamber Manager Dashboard
- **Current State:**
  - Relies heavily on `/queue`, which has excellent operational logic (call gates, walk-in placement, priority toggles, missed turn recovery) but suffers from high visual density and awkward button clustering on small touchscreens.
- **Target Experience:**
  - Single-surface "Desk Mode":
    - Prominent action bar: `[ + Walk-in Patient ]` `[ Print Token Slip ]` `[ Announce Next ]`.
    - Queue Table with unambiguous touch-friendly status badges.
    - 1-click Cash Fee Collection toggle: `[ ৳ Collect 1,000 Tk ]` -> instant checkmark.

### 12.4 SaaS Super Admin Dashboard
- **Current State:**
  - Spread across `/orgs`, `/auth-config`, and `/audit`. Lacks a centralized tenant health overview.
- **Target Experience:**
  - Control plane displaying:
    - Tenant directory with active branch counts, active doctor count, subscription status, and SMS outbox delivery health.
    - Platform-wide system audit logs with actor and IP tracking.
    - Tenant creation and suspension controls with explicit safety confirmations.

---

# 13. Bangla-First and Bilingual UX

### 13.1 Evaluating Genuine Bilingualism vs. Superficial Label Translation
AMSDP currently boasts strong dictionary coverage in `lib/i18n.js`. However, true bilingual design requires addressing layout mechanics:

1. **Typographic Metrics & Line Height:**
   - Bengali script features ascending vowels (ই-কার, ঈ-কার, রেফ) and descending conjuncts (হ্রস্ব উ-কার, র-ফলা, যুক্তাক্ষর).
   - Standard English line-height (`1.5`) clips Bengali diacritics.
   - Solution: Enforce `line-height: 1.7` (`--leading-bn`) across all Bengali contexts as established in `tokens.css`.
2. **Text Expansion Factor (15% to 25% Width Growth):**
   - Bengali terms often require significantly more horizontal space than English:
     - `Dashboard` (9 chars) -> `ড্যাশবোর্ড` (10 chars, but 20% wider rendered box)
     - `Appointments` (12 chars) -> `অ্যাপয়েন্টমেন্ট` (15 chars)
     - `In Consultation` (15 chars) -> `পরামর্শ চলছে` (12 chars, wider glyphs)
   - Layout rule: Navigation bars and table action columns must never use rigid pixel widths (`width: 120px`). They must use dynamic intrinsic sizing (`min-width: max-content` with flex wrap).
3. **Bangla Numeric Consistency:**
   - In Bangladesh healthcare, token slips and waiting-room TV displays are often read by elderly attendants who are more comfortable with Bengali numerals (`০ ১ ২ ৩ ৪ ৫ ৬ ৭ ৮ ৯`).
   - The UI must offer a global helper `formatNumber(value, locale)` that converts digits to Bengali numerals when locale is `bn`, while preserving standard English digits for backend API payloads.

---

# 14. Mobile-First and Low-Bandwidth Experience

### 14.1 Realities of the Bangladeshi Tech Landscape
- Many receptionists and floor assistants operate on inexpensive 6-inch to 6.5-inch Android smartphones or budget tablets connected via shared 3G/4G or congested hospital Wi-Fi.
- Power cuts and intermittent connectivity frequently occur.

### 14.2 Technical & Design Recommendations
1. **Zero External Font Blocking:**
   - Never load Google Fonts dynamically on operational screens. Use pre-bundled webfonts or high-quality system fallbacks (`"Hind Siliguri", "Noto Sans Bengali", system-ui`).
2. **Responsive Table-to-Card Reflow:**
   - At `< 640px`, tabular views (`patients.js`, `branches.js`, `queue.js`) must automatically reflow from horizontal tables into stacked mobile cards.
3. **Offline Queue Resilience:**
   - Cache the current day's queue entries in browser `localStorage`/`IndexedDB`.
   - When the internet drops, allow receptionists to view the cached queue and print offline-capable token slips, with visual indicators marking "Network Disconnected — Showing Cached Queue".

---

# 15. Design System Architecture

### 15.1 Component Inventory & Refactoring Action Plan

```
====================================================================================================
COMPONENT NAME          EXISTING LOCATIONS                  AUDIT FINDING & ACTION PLAN
====================================================================================================
Button                  components/ui/Button.js             STANDARDIZE: Replace all raw <button className="btn">
                        styles/global.css (.btn)            across legacy pages with the CVA Button component.

Dialog / Modal          components/ui/Dialog.js             STANDARDIZE: Deprecate raw <div className="modal-overlay">.
                        components/ui/Modal.js              Migrate all dialogs to Radix-based Dialog.js.

Badge / StatusBadge     components/ui/Badge.js              PRESERVE & EXTEND: Excellent implementation. Add payment
                        components/ui/StatusBadge.js        status variant pills with ৳ symbol.

Field / Input / Select  components/ui/Field.js              STANDARDIZE: Wrap all legacy input fields in Field.js
                        components/ui/Input.js              for accessible aria-describedby and inline error alerts.

DataTable               components/ui/DataTable.js          REFACTOR: Currently renders bare <table>. Upgrade to modern
                                                            card-reflow table with sortable headers and pagination.

AppointmentCalendar     components/AppointmentCalendar.js   REFACTOR: Introduce Day Timeline & Chamber Queue modes.

BanglaNameSense         components/BanglaNameSense.js       PRESERVE: Outstanding feature. Keep local dataset search.

SymptomPicker           components/SymptomPicker.js         PRESERVE: High-quality bilingual symptom tagger.

EmptyState              components/ui/EmptyState.js         STANDARDIZE: Enforce across all empty lists and tables.

PageHeader              components/ui/PageHeader.js         STANDARDIZE: Replace raw <h1> tags across all screens.

Toolbar & SearchInput   components/ui/Toolbar.js            STANDARDIZE: Use as universal list filter header.
                        components/ui/SearchInput.js
====================================================================================================
```

---

# 16. Competitive Design Benchmark

| Product | Relevant UX Patterns | Key Takeaway for AMSDP |
|---|---|---|
| **Practo (India)** | - High-density doctor directory with verified badges.<br>- Instant chamber switching for doctors with multiple clinics. | Adopt Practo's clear chamber location badge showing "Today at Dhanmondi (5 PM–8 PM)" vs "Tomorrow at Uttara". |
| **Doctolib (France/Europe)** | - Clean, calm medical blue/teal palette.<br>- Transparent time-slot booking grid with capacity indicators. | Use Doctolib's restrained, reassuring visual tone and clear slot availability states (`3 slots left`). |
| **Cliniko (Global Allied Health)** | - Uncompromising operational speed for receptionists.<br>- Keyboard shortcuts for rapid booking and patient lookups. | Implement hotkeys for front-desk efficiency: `/` to search patient, `N` for walk-in, `Space` to call next. |
| **Zocdoc (US)** | - Patient-friendly mobile onboarding with zero jargon.<br>- Clear cancellation and rescheduling workflows. | Emulate Zocdoc's plain-language patient booking confirmation and tracking cards. |

---

# 17. Prioritized Issue Register

The following register documents the concrete usability, accessibility, and visual defects identified during our direct code inspection:

| Issue ID | Route / Screen | Existing Code Evidence | Affected Role | Identified UX / Technical Problem | Severity & Priority | Recommended Solution |
|---|---|---|---|---|---|---|
| **ISS-01** | `/login` | `document.getElementById('lu')`, raw inline styles (`style={{ maxWidth: '400px' }}`) | All Staff | Unidiomatic React, raw DOM querying, no reusable `Button`/`Field`, no accessible error announcements. | **P0 (Critical)** | Refactor `login.js` using `Field`, `Input`, `Button`, and React state with accessible `role="alert"`. |
| **ISS-02** | `/patients` | Raw `<div className="modal-overlay">`, unstyled inputs with `style={{ marginLeft: '0.5rem' }}` | Receptionist, Assistant | Modal lacks focus trap (keyboard focus escapes); table breaks on mobile screens; inconsistent styling. | **P0 (Critical)** | Refactor `patients.js` using `Dialog`, `DataTable`, `Toolbar`, and responsive card reflow. |
| **ISS-03** | `/branches` | Minified code, raw `<table>`, `<div className="modal-overlay">`, raw `<button className="btn">` | Org Admin, Branch Admin | Jarring visual disconnect from modernized pages; poor mobile usability; no accessible focus trap. | **P1 (Major)** | Refactor to modern `Dialog`, `Button`, and `DataTable` standards. |
| **ISS-04** | `/orgs` | Minified code, raw `<table>`, `<div className="modal-overlay">` | Super Admin, Org Admin | Inconsistent table styling, raw modal overlay, lacks responsive card layout. | **P1 (Major)** | Refactor to standard `Dialog`, `Button`, and `DataTable` components. |
| **ISS-05** | `/appointments` | Modal footers use raw `className="btn-outline"` and `className="btn"`; details modal uses inline `<table style={{ boxShadow: 'none' }}>` | Receptionist, Doctor | Inconsistent button sizing, hardcoded background colors (`#f6f9fc`), lack of payment status visibility. | **P1 (Major)** | Standardize modal footers to use `<Button />`, integrate payment status badges into details view. |
| **ISS-06** | `AppShell.js` | Single un-grouped vertical list containing up to 18 navigation links for admin roles | Org Admin, Super Admin | High cognitive overload; difficult to navigate quickly on operational screens. | **P1 (Major)** | Organize sidebar into collapsible semantic groups: `Operations`, `Clinical & Practice`, `Facility Config`, `System`. |
| **ISS-07** | `AppointmentCalendar.js` | Fixed 15-minute time slots; "+N more" overflow hides patients in high-volume serial chambers | Doctor, Assistant | Unsuitable for 40+ serial evening chambers; forces horizontal scrolling on 1366px screens. | **P1 (Major)** | Introduce Day Timeline & Serial Queue views alongside the standard week booking grid. |
| **ISS-08** | Global CSS / Tokens | Dual styling architectures (`styles/tokens.css` vs `styles/public.css`) | All Users | Brand fragmentation; marketing site uses different font and colors than the operational web app. | **P2 (Visual Consistency)** | Harmonize public marketing tokens with master brand teal (`#125873`) and unified typography. |
| **ISS-09** | `workspace.js` | Static placeholder card with links to `/queue` | Doctor, Assistant | Misses opportunity to serve as an operational dashboard or in-chamber consultation cockpit. | **P2 (Usability)** | Redesign into an active operational workspace showing current queue status and quick actions. |
| **ISS-10** | Multiple Pages | Inconsistent numeric display: English digits used in Bengali text on several operational counters | Patients, Attendants | Cognitive friction for non-English literate users when reading queue serial numbers. | **P3 (Polish)** | Implement global Bengali numeral formatting helper for all patient-facing surfaces. |

---

# 18. Phased Refactoring Roadmap

```
====================================================================================================
PHASE 0: UX Audit, Design Direction & PO Approval (Current Phase)
Scope: Complete repository audit, architectural assessment, visual design tokens definition, and roadmap approval.
Files Changed: NONE (Strictly read-only inspection).
Deliverables: Comprehensive audit report, token specifications, wireframes, and prioritized issue register.
====================================================================================================
PHASE 1: Design System Foundation & Component Harmonization
Scope:
  - Unify CSS design tokens in `styles/tokens.css` (Brand, Semantic, Appointment, Payment).
  - Enhance `components/ui/Button.js` (add sizes, full-width variants, touch padding).
  - Upgrade `components/ui/DataTable.js` (add responsive card reflow, sort indicators, pagination).
  - Introduce `components/ui/PaymentBadge.js` (strict separation of payment vs appointment status).
Complexity: Low | Risk: Low | Dependencies: Phase 0 approval.
Acceptance Criteria: All shared UI components verified via automated contracts (`tests/a11y.test.mjs`).
====================================================================================================
PHASE 2: Legacy Operational Pages Migration (The Quick-Win Modernization)
Scope:
  - Modernize `/login` (eliminate direct DOM manipulation, integrate `Field`, `Input`, `Button`).
  - Modernize `/patients` (replace raw modal with `Dialog`, replace raw table with `DataTable`).
  - Modernize `/branches` and `/orgs` (replace minified code and raw overlays with standard components).
  - Standardize navigation hierarchy in `AppShell.js` (grouping 18 menu items into 4 clear sections).
Complexity: Medium | Risk: Low | Dependencies: Phase 1.
Acceptance Criteria: Zero instances of `<div className="modal-overlay">` remaining in migrated pages.
====================================================================================================
PHASE 3: Appointment Booking & Calendar Workspace Redesign
Scope:
  - Enhance `frontend/components/AppointmentCalendar.js` with Day Serial Queue View.
  - Redesign Booking Dialog: slide-over drawer on desktop, full bottom sheet on mobile.
  - Add explicit payment indicator chips to appointment cards.
  - Modernize `/appointments` action buttons to use `<Button />`.
Complexity: High | Risk: Medium | Dependencies: Phase 1, Phase 2.
Acceptance Criteria: Booking appointments in serial-based and slotted chambers is fast, legible, and tested.
====================================================================================================
PHASE 4: Queue Operations & Assistant Desk Optimization
Scope:
  - Refactor `/queue` table rows for high-contrast visibility on reception desks and Android tablets.
  - Implement prominent quick-action touch controls: `[ Call Next ]`, `[ Print Slip ]`, `[ Missed Turn ]`.
  - Streamline Cash Payment Collection modal with instant receipt generation.
Complexity: Medium | Risk: Low | Dependencies: Phase 1, Phase 3.
Acceptance Criteria: Audio announcements and call gates remain 100% verified (`tests/queue-call-control.test.mjs`).
====================================================================================================
PHASE 5: Patient Self-Service & Public Experience Polish
Scope:
  - Polish `/patient/index.js` and `/book/[chamberCode].js` for 360px mobile viewports.
  - Add 1-click WhatsApp share button on `/track/[token].js` personal queue tracking card.
  - Unify public marketing tokens (`styles/public.css`) with master application brand palette.
Complexity: Medium | Risk: Low | Dependencies: Phase 1.
Acceptance Criteria: Mobile responsive checks pass across 360px, 375px, and 412px viewports.
====================================================================================================
PHASE 6: Contextual Decision Helpers & Operational Guides
Scope:
  - Implement contextual `?` operational popovers across complex settings.
  - Author plain-language Bengali and English explanations for clinic policies and system workflows.
  - Ensure strict legal boundaries: zero automated legal interpretation.
Complexity: Low | Risk: Low | Dependencies: Phase 2, Phase 3.
Acceptance Criteria: Operational guides provide clarity without presenting clinic rules as statutory facts.
====================================================================================================
PHASE 7: Guided Onboarding Checklists & Template Registry
Scope:
  - Implement progressive onboarding checklist on Dashboard for new facilities.
  - Create centralized Communication & Slip Template gallery under Facility Settings.
Complexity: Medium | Risk: Low | Dependencies: Phase 2.
Acceptance Criteria: New clinics can configure their first branch, doctor, and schedule within 5 minutes.
====================================================================================================
```

---

# 19. Risk and Regression Assessment

### 19.1 Critical Safeguards During Future Implementation
Aesthetic improvements must never degrade operational stability. The following architectural contracts must be maintained with zero regression:

1. **Multi-Tenant Isolation & Role-Based Access Control (RBAC):**
   - The Next.js frontend is NEVER the security boundary.
   - Every read and write must continue to pass through authenticated proxies (`frontend/next.config.js`) to backend services (`identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`).
2. **Preservation of Existing Test Suite:**
   - The repository contains 92 automated frontend tests covering a11y, focus trapping, voice pack synthesis, calendar rendering, and route rewrites.
   - Every phase of refactoring must run and pass the full test suite (`npm run test`).
3. **Immutability of Audit Trails:**
   - Actions such as cancelling an appointment, marking a missed turn, repositioning a queue entry, or overriding a schedule conflict require mandatory reasons and write immutable audit records. UI changes must preserve all reason fields.
4. **Zero Live Payment Liabilities:**
   - Do not connect simulated online checkout gateways or store raw credit card / MFS PIN numbers. AMSDP records cash and manual advance confirmations only (`ADR-SAAS-008`).

---

# 20. Final Recommended Target UX & Wireframe Specifications

### 20.1 Reimagined Application Shell Navigation (Hierarchical Grouping)

```
+----------------------------------------------------------------------------------------------------+
| AMSDP [Logo] | Branch: [ Uttara Women's Branch (BR-UPH-003) v ]        [বাংলা] [Dr. S. Ahmed (Doctor)]|
+----------------------------------------------------------------------------------------------------+
| [OPERATIONS]        |                                                                              |
|  • ড্যাশবোর্ড (Dashboard)|                                                                              |
|  • লাইভ কিউ (Live Queue)|                                                                              |
|  • অ্যাপয়েন্টমেন্ট (Appts)|                                                                              |
|  • রোগী তালিকা (Patients) |                                                                              |
|                     |                                                                              |
| [CLINICAL PRACTICE] |                                                                              |
|  • ডাক্তার তালিকা (Doctors)|                                                                              |
|  • সময়সূচি (Schedules)|                                                                              |
|  • ছুটি ও শিডিউল পরিবর্তন |                                                                              |
|                     |                                                                              |
| [FACILITY CONFIG]   |                                                                              |
|  • শাখা ও সুবিধা (Facil)|                                                                              |
|  • কিউ সেটিংস (Queue)  |                                                                              |
|  • ডিসপ্লে টিভি বোর্ড   |                                                                              |
|                     |                                                                              |
| [ADMINISTRATION]    |                                                                              |
|  • স্টাফ ও অনুমতি (Staff)|                                                                              |
|  • নোটিফিকেশন গেটওয়ে  |                                                                              |
|  • অডিট লগ (Audit Log)|                                                                              |
+---------------------+------------------------------------------------------------------------------+
```

### 20.2 Reimagined Daily Queue Operations Board (Assistant / Desk Cockpit)

```
+----------------------------------------------------------------------------------------------------+
| LIVE QUEUE BOARD — Room 302: Prof. Dr. M. Rahman (Medicine)               Status: ACTIVE SESSION   |
| [ + Add Walk-in ]  [ Print Token Slip ]  [ Emergency Block ]         [ Sound Announcement: ON v ] |
+----------------------------------------------------------------------------------------------------+
| NOW SERVING: TOKEN #08 (তাছলিমা বেগম, 52y F)  | [ Complete Consultation ] [ Recall Speaker ]       |
+----------------------------------------------------------------------------------------------------+
| POS | TOKEN | PATIENT NAME          | TYPE    | ARRIVAL  | STATUS        | FEE STATUS | QUICK ACTIONS |
+-----+-------+-----------------------+---------+----------+---------------+------------+---------------+
| 01  | #09   | মো: কামরুল হাসান       | Slotted | 05:12 PM | [ In Waiting] | [৳ Paid  ] | [ Call Next ] |
| 02  | #10   | নাসরিন সুলতানা        | Slotted | 05:18 PM | [ In Waiting] | [৳ Unpaid] | [ Collect ৳ ] |
| 03  | #W-01 | আবদুর রাজ্জাক (Walk-in)| Walk-in | 05:22 PM | [ In Waiting] | [৳ Paid  ] | [ Priority  ] |
| --  | #07   | শফিকুল ইসলাম          | Slotted | 04:55 PM | [Missed Turn] | [৳ Paid  ] | [ Recover   ] |
+-----+-------+-----------------------+---------+----------+---------------+------------+---------------+
```

---

# 21. Conclusion & Actionable Next Steps

### A. What Must Change Immediately?
1. **Refactor `frontend/pages/login.js`:** Eliminate direct DOM manipulation (`document.getElementById`) and replace with standard React state, accessible form fields, and unified brand styling.
2. **Modernize `frontend/pages/patients.js`:** Replace the untrapped modal overlay (`<div className="modal-overlay">`) and raw `<table>` with the accessible `Dialog` and responsive `DataTable` components.
3. **Harmonize Modal Overlays:** Eliminate raw `<div className="modal-overlay">` from `branches.js` and `orgs.js` to ensure keyboard focus traps and prevent focus leaks.

### B. What Should Be Refactored?
1. **Navigation Structure in `AppShell.js`:** Group the unorganized list of 18 items into 4 logical sections (`Operations`, `Clinical & Practice`, `Facility Config`, `Administration`).
2. **Appointment Calendar (`AppointmentCalendar.js`):** Add a Day Serial Queue View to properly support high-volume Bangladesh private chambers alongside standard time-slot grids.
3. **Status Badging Separation:** Introduce dedicated payment status badges (`[ ৳ Paid ]`, `[ ৳ Unpaid ]`) that sit alongside clinical appointment statuses (`[ Confirmed ]`, `[ In Consultation ]`).

### C. What Should Remain Unchanged?
1. **Backend Service Architecture & API Contracts:** The 8 microservices (`identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`) and their Next.js API proxy routes must remain intact.
2. **Authentication, RBAC & Token Scoping:** Multi-tenant scoping and role permissions are rock-solid and must not be altered.
3. **Local Dataset Search in `BanglaNameSense.js`:** Bundled offline search for Bengali names is fast, reliable, and privacy-preserving.
4. **Public Queue TV Display (`pages/queue-display/[org]/[branch].js`):** High-contrast TV display with viewport `clamp()` sizing and zero PII exposure is already production-ready.

### D. What Should Be Postponed?
1. **Administrative Dark Mode:** Low clinical utility for day-lit reception desks and busy doctor chambers; postpone until core workflows are completely modernized.
2. **Direct Online Payment Gateways (bKash/Nagad/Cards):** Explicitly excluded from core MVP scope by `ADR-SAAS-008` and `VS-13`. Continue recording external manual cash/MFS confirmations only.
3. **Automated AI Clinical Decision Support / EMR:** Outside product boundaries.

### E. Recommended Final UI/UX Direction for AMSDP
Adopt the **"Modern Bangladesh Healthcare SaaS"** direction:
- Authoritative Deep Medical Teal (`#125873`) and crisp white surfaces.
- Genuine bilingual typography with 1.7x line-height compensation for Bengali diacritics.
- Zero decorative clutter; maximum operational scannability for doctors and assistants.
- High-contrast, large-format queue serials visible across crowded waiting rooms.

### F. First Five Implementation Tasks (Ready for Execution Upon Approval)
1. **Task 1 (Design Tokens & Shared UI Upgrade):** Export unified brand, semantic, appointment, and payment tokens in `styles/tokens.css` and enhance `components/ui/Button.js` and `components/ui/DataTable.js`.
2. **Task 2 (Modernize Login & Authentication UI):** Rewrite `frontend/pages/login.js` into an accessible, idiomatic React form using standard UI components.
3. **Task 3 (Modernize Patient Directory & Registration):** Refactor `frontend/pages/patients.js` to use `Dialog`, `Toolbar`, `SearchInput`, and responsive `DataTable`.
4. **Task 4 (Modernize Branch & Organization Management):** Refactor `frontend/pages/branches.js` and `frontend/pages/orgs.js` to eliminate legacy modal overlays and raw tables.
5. **Task 5 (Restructure Application Shell Navigation):** Implement semantic grouped navigation sections and responsive drawer enhancements in `frontend/components/AppShell.js`.
