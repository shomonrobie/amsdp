# AMSDP — Frontend Wireframe Fidelity Audit & Discrepancy Report
## Phase 1 Screen-by-Screen Inspection Matrix

**Document Reference:** AMSDP-WIREFRAME-FIDELITY-AUDIT-2026-12-20  
**Design Authority:** `E:\amsdp\docs\dsh_win\prototypes\amsdp_interactive_wireframes.html`  
**Target:** AMSDP Production Frontend (`frontend/`)  
**Status:** AUDIT COMPLETED — REMEDIATION PLAN INITIATED  

---

# 1. Executive Summary

This audit compares the approved interactive wireframes (`amsdp_interactive_wireframes.html`) with the actual AMSDP frontend codebase (`frontend/components/`, `frontend/pages/`, `frontend/styles/`). 

While Milestone 1 established the design token foundation (6 themes and light/dark modes) and basic functionality, the real application screens exhibit material visual and structural differences from the approved wireframes:
1. **Application Shell & Header Chrome:** The real header lacked the structured `.branch-pill-select` badges, chamber indicator, user avatar badge (`.user-profile-badge`), and sidebar brand mark/icons.
2. **Operational Dashboard (`pages/dashboard.js`):** The real dashboard used legacy worklist lists rather than the wireframe's high-impact `.metric-grid`, `.two-col-grid`, active token queue table, and dedicated Reception Desk action cards.
3. **Queue Operations Cockpit (`pages/queue.js`):** The real queue screen lacked the 4-stat cockpit grid (`.queue-cockpit`), the large call-next action bar (`.queue-control-strip`), and high-contrast row cards.
4. **Scheduling Studio (`pages/scheduling.js`):** The real scheduling screen had begun adopting presets, but lacked the complete visual fidelity of the 3-step stepper, doctor card layout, and weekly chamber heatmap.
5. **Shared Stylesheet Gap:** Crucial CSS utility classes defined in the prototype HTML were not yet declared in production stylesheets (`frontend/styles/global.css` and `frontend/styles/tokens.css`).

---

# 2. Detailed Discrepancy Matrix

| Screen / Area | Approved Wireframe Standard (`amsdp_interactive_wireframes.html`) | Actual Production Frontend State | Severity | Required Remediation |
|---|---|---|---|---|
| **AppShell & Header** | - `.brand-logo-mark` ("A") + `.brand-text`<br>- Nav items have SVG icons (`.nav-icon`)<br>- `.branch-pill-select` with code badge (`BR-UPH-003`)<br>- Chamber pill indicator<br>- `.user-profile-badge` with circular `.user-avatar` ("DR") | - Raw text brand<br>- Text-only sidebar links without icons<br>- Raw `<select>` for branch<br>- No chamber indicator pill<br>- Raw user display text without avatar pill | **HIGH** | Update `AppShell.js` and `global.css` to faithfully replicate header context pills, user avatar, brand mark, and nav icons. |
| **Operational Dashboard** | - Top `.metric-grid` (4 cards with colored left borders, big tabular figures, uppercase label, subtext badge)<br>- `.two-col-grid` (2fr 1fr)<br>- Active Token Queue table with `.token-id`, status badges, payment pills, and action buttons<br>- Desk Actions station card with primary icon buttons<br>- Privacy Notice card | - Fragmented tile list relying on legacy bucket queries<br>- No 4-stat metric grid<br>- No 2-column desk action layout<br>- Missing quick action buttons with icons | **CRITICAL** | Redesign `pages/dashboard.js` to render the exact metric grid, 2-column layout, active token queue table, and desk action station while wiring real operational data. |
| **Assistant Queue Workspace** | - `.queue-cockpit` with 4 large counters (`Now Serving`, `Next in Line`, `Waiting in Hall`, `Missed Pool`)<br>- `.queue-control-strip` with `btn-lg` primary call button with loudspeaker icon, `+ Add Walk-in`, `Print Slip`, Voice status<br>- Clean token dispatch table | - Table-only view with small counters<br>- Missing prominent 4-card cockpit<br>- Missing quick control strip with large call CTA | **HIGH** | Redesign `pages/queue.js` layout to incorporate the 4-stat cockpit grid, control strip with prominent call button, and high-contrast table rows. |
| **Scheduling Studio** | - 3-step stepper (`.sched-stepper` with circles and lines)<br>- Multi-shift doctor cards with avatar, chamber dropdown, and capacity inputs<br>- 1-tap weekday pill toggle buttons (`.day-pill`)<br>- Shift presets (`+ Morning`, `+ Evening`)<br>- Pre-publish conflict report table<br>- Weekly Chamber Occupancy Heatmap | - Partial presets added, but layout still uses sprawling generic cards<br>- Heatmap table lacks high-contrast occupied/conflict block styling<br>- Stepper lacked wireframe visual circles and lines | **HIGH** | Refactor `pages/scheduling.js` to match the exact wireframe card structure, stepper circles, shift presets, and heatmap grid styling. |
| **Calendar Perspectives** | - Dedicated toolbar with date nav, range title, 4 view buttons (`Grid`, `Timeline`, `Serial`, `Hybrid`), and `+ Book Slot`<br>- Full styling for Serial cards, Daily Timeline rows, and Hybrid hero serving card | - Added view switcher, but subviews lacked dedicated card classes (`.serial-card`, `.serving-hero-card`, etc.) in production CSS | **MEDIUM** | Migrate calendar subview CSS classes into `global.css` and ensure complete visual parity across all 4 calendar perspectives. |
| **CSS Tokens & Stylesheets** | - Complete styling rules for cards, cockpits, steppers, heatmaps, pill buttons, and responsive breakpoints | - Several UI classes existed only in the prototype HTML and were missing from `frontend/styles/global.css` | **HIGH** | Migrate all wireframe CSS classes into `frontend/styles/global.css` and `frontend/styles/tokens.css` with dark mode support. |

---

# 3. Phased Remediation Plan

1. **Step 1 — CSS Foundation Migration:**
   Export all UI classes from `amsdp_interactive_wireframes.html` into `frontend/styles/global.css` and `frontend/styles/tokens.css`.
2. **Step 2 — AppShell & Header Redesign:**
   Implement header context pills, chamber badge, user avatar, brand logo mark, and nav icons in `frontend/components/AppShell.js`.
3. **Step 3 — Dashboard Redesign (`pages/dashboard.js`):**
   Reconstruct the main operational dashboard matching the wireframe metric grid, active token queue table, and desk action station, bound to real backend dashboard data.
4. **Step 4 — Queue Workspace Redesign (`pages/queue.js`):**
   Integrate the 4-stat cockpit grid, control strip with large call button, and token dispatch table, preserving real queue actions (`call`, `recall`, `walk-in`, `slip`).
5. **Step 5 — Scheduling Studio Polish (`pages/scheduling.js`):**
   Align the stepper, doctor roster cards, shift presets, conflict report, and weekly chamber heatmap to 100% wireframe fidelity.
6. **Step 6 — Calendar & Hybrid Perspectives Polish (`AppointmentCalendar.js` & `appointments.js`):**
   Ensure all 4 calendar views render with exact wireframe card geometry and styling.
7. **Step 7 — Verification & Test Execution:**
   Run `npm test`, verify in browser, deploy to Ubuntu host (`amsdp-frontend-1`), probe live endpoints, and deliver final evidence report.
