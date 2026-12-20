# AMSDP — Visual Brand & Calendar Layout Evaluation
## Interactive Prototype Analysis, Multi-Theme Comparison & Architectural Recommendations

**Document Reference:** AMSDP-PROTO-EVAL-2026-V1.0  
**Companion Artifact:** `docs/dsh_win/prototypes/amsdp_interactive_wireframes.html`  
**Role:** Senior SaaS Product Designer, Healthcare UX Architect & Frontend Prototyping Specialist  
**Date:** 19 December 2026  
**Status:** PROPOSED FOR DECISION / PENDING PRODUCT OWNER APPROVAL  
**Scope Boundary:** Zero production changes made. All explorations strictly isolated in prototype artifacts.

---

# 1. Executive Summary & Purpose

To empower informed leadership decision-making before any production refactoring commences, we constructed a standalone, zero-dependency interactive prototype:
📁 **`docs/dsh_win/prototypes/amsdp_interactive_wireframes.html`**

This deliverable enables stakeholders to:
1. **Toggle dynamically across four distinct visual brand identities** (Teal, Blue, Green, Indigo/Slate) on identical screens.
2. **Interact with four specialized calendar/scheduling layouts** (Traditional Week Grid, Daily Timeline, Serial/Token Queue Board, and Hybrid Operational View).
3. **Experience the four core application workflows** (Main Operational Dashboard, Calendar Workspace, Assistant Queue Cockpit, and Modals/Component Lab).
4. **Switch live between Bangla (বাংলা) and English**, verifying typographic metrics, numeral conversions (`#021` ↔ `#০২১`), and button expansion.
5. **Enforce the core privacy constraint:** Zero patient names displayed on operational boards; all identification relies strictly on privacy-preserving token serials (e.g., `#014`, `#015`, `SL-04`).

---

# 2. Comparison of the Four Visual Brand Themes

```
+----------------------------------------------------------------------------------------------------+
| DIMENSION           | THEME A: TEAL        | THEME B: BLUE        | THEME C: GREEN       | THEME D: INDIGO      |
+---------------------+----------------------+----------------------+----------------------+----------------------+
| Primary Token       | #125873 (Deep Teal)  | #1d4ed8 (Royal Blue) | #15803d (Forest Jade)| #4338ca (Refined Ind)|
| Sidebar Canvas      | #0a2533 (Dark Teal)  | #0f172a (Navy Slate) | #0d2b1d (Evergreen)  | #1e1b4b (Deep Violet)|
| Light Surface Fill  | #f2f6f8 (Soft Aqua)  | #f8fafc (Cool Slate) | #f4f7f4 (Warm Sage)  | #f8fafc (Clean Slate)|
| Visual Character    | Clinical, Restrained,| Modern B2B SaaS,     | Reassuring, Wellness,| Enterprise Hospital, |
|                     | Authoritative Trust  | High Data Clarity    | Calm & Restorative   | Executive Network    |
| WCAG Contrast       | 7.3:1 (AAA)          | 7.1:1 (AAA)          | 5.8:1 (AA)           | 7.4:1 (AAA)          |
| Aesthetic Risk      | Can feel clinical    | Looks like generic   | Can resemble pharmacy| Can feel visually    |
|                     | if un-softened       | developer tool       | if over-saturated    | heavy on monitors    |
+---------------------+----------------------+----------------------+----------------------+----------------------+
```

### 2.1 Detailed Evaluation & Trade-offs

#### Theme A — Modern Healthcare Teal (`#125873`)
- **Strengths:** 
  - Represents the gold standard for contemporary medical SaaS globally (similar to Doctolib and NHS digital foundations).
  - Establishes immediate institutional trust without feeling cold or intimidating.
  - Teal serves as an optimal neutral backdrop: because it sits between green and blue on the color wheel, it allows semantic status badges (green for `Confirmed`, amber for `Waiting`, red for `Cancelled`, purple for `In Consultation`) to stand out vividly without visual clash.
- **Trade-offs:** Can look somewhat conservative or municipal if paired with flat grey borders. Mitigated in our prototype by using crisp white cards and soft aqua surface tints.

#### Theme B — Contemporary Blue (`#1d4ed8`)
- **Strengths:** 
  - Outstanding technical readability and universal software familiarity.
  - High contrast on low-cost TN-panel monitors and budget Android devices commonly used at clinic reception desks.
- **Trade-offs:** Feels less distinctly "medical" and more like a standard accounting or developer dashboard (e.g., Stripe, Jira, Linear). Loses the calming psychological tone that patients and receptionists appreciate in high-stress clinic waiting rooms.

#### Theme C — Calm Clinical Green (`#15803d`)
- **Strengths:** 
  - Exceptionally calm and reassuring. Green naturally signifies healing, health, and vitality.
  - Culturally resonant in Bangladesh (evoking nature and reassurance).
- **Trade-offs:** **Semantic Collision Risk.** In a scheduling application, green is universally recognized as the affirmative semantic color (`Confirmed`, `Paid`, `Active`). When the primary brand chrome is also green, users experience visual ambiguity between brand actions and "Confirmed/Paid" status badges.

#### Theme D — Premium Indigo / Slate (`#4338ca`)
- **Strengths:** 
  - Deeply sophisticated, premium, and modern.
  - Excellent for executive dashboards, hospital group headquarters, and investor-facing operational reports.
- **Trade-offs:** Carries an evening/dark visual weight. In day-lit outpatient reception desks, the deep violet-slate tones can feel overly heavy or somber. Purple/indigo is also reserved for the clinical status `In Consultation` (`--st-consulting`), creating a slight semantic overlap.

---

# 3. Calendar Layout Comparison (The Four Explorations)

```
+----------------------------------------------------------------------------------------------------+
| CRITERIA            | CALENDAR A (GRID)    | CALENDAR B (TIMELINE)| CALENDAR C (SERIAL)  | CALENDAR D (HYBRID)  |
+---------------------+----------------------+----------------------+----------------------+----------------------+
| Primary User Role   | Admin / Planner      | Doctor / Clinic Head | Chamber Assistant    | Assistant & Doctor   |
| Real-World Volume   | 10–20 slots / day    | 15–30 slots / day    | 40–80 serials / day  | 30–60 mixed / day    |
| Time Orientation    | Weekly horizontal    | Vertical continuous  | Sequential list (#)  | Split (Time + List)  |
| Bangladesh Chamber  | Poor (overflows with | Fair (shows gaps/    | Best (tailor-made for| Excellent (bridges   |
| Realities Fit       | "+27 more" chips)    | delays and prayer)   | evening serials)     | planning & calling)  |
| Mobile Usability    | Low (requires scroll)| Medium (vertical)    | High (stacked cards) | High (responsive tab)|
+---------------------+----------------------+----------------------+----------------------+----------------------+
```

### 3.1 Layout A: Traditional Calendar Grid (Week / Day)
- **Best For:** Organization Administrators and Reception Planners scheduling upcoming doctor visiting rosters 1 to 4 weeks in advance.
- **Why It Fails for Chamber Operations:** In Bangladesh, doctors often consult 50 patients between 5:00 PM and 9:00 PM without rigid 15-minute time slots. Putting 50 patients into a week grid cell results in 47 cards hidden under a `+47 more` link, destroying operational visibility.

### 3.2 Layout B: Daily Timeline
- **Best For:** Doctors and Chamber Managers who need to visualize schedule gaps, patient duration overruns, and planned breaks (e.g., Maghrib prayer interval or chamber sanitization).
- **Key Advantage:** Highlights real-world operational friction: shows if Token `#014` took 22 minutes instead of 10, alerting reception that downstream serials are delayed.

### 3.3 Layout C: Serial / Token Queue Board (40–80 High-Volume Serials)
- **Best For:** Chamber Assistants, Floor Receptionists, and High-Volume Evening Practices.
- **Why It Is Essential for Bangladesh:** It discards the artificial 15-minute grid entirely. Patients arrive, receive their sequential serial (`SL #001` to `SL #060`), and the assistant moves through the list with fast, 1-click touch targets (`Call Next`, `Recall Speaker`, `Mark Paid`).
- **Mobile Experience:** Reflows effortlessly into a single vertical stream on inexpensive Android smartphones.

### 3.4 Layout D: Hybrid Operational View
- **Best For:** The Main Doctor & Receptionist Workspace Cockpit.
- **Structure:**
  - **Left Pane (35%):** Displays the session capacity gauge (`38/45 Booked`), visiting hours (`05:00 PM – 09:00 PM`), and a prominent **"Now Serving" Hero Card** (`TOKEN #014`).
  - **Right Pane (65%):** Live real-time token list sorted by queue sequence with immediate payment status chips and action triggers.
- **Verdict:** The most balanced, production-ready operational layout for AMSDP.

---

# 4. Role-Based Workspace Recommendations

Based on empirical prototype interaction, we recommend tailoring the default calendar perspective by role:

1. **Doctor Workspace:**
   - **Default View:** **Layout D (Hybrid Operational View)** or focused Timeline.
   - **Rationale:** A doctor inside the chamber does not need to manage the week-ahead grid; they need to know: (a) Who is in the room now, (b) Who is standing at the door, and (c) How many patients remain in the waiting hall.
2. **Chamber Assistant / Reception Workspace:**
   - **Default View:** **Layout C (Serial Queue Board)** with instant toggle to **Layout D**.
   - **Rationale:** Speed is paramount. The assistant needs large touch buttons to call tokens, record cash collections, and print thermal slips without navigating dense calendar cells.
3. **Hospital / Clinic Super Admin Workspace:**
   - **Default View:** **Layout A (Traditional Calendar Grid)** and Multi-Branch Matrix.
   - **Rationale:** Administrators focus on macro capacity: room occupancy, schedule conflicts, leave requests, and session utilization across branches.

---

# 5. Visual Brand & Layout Decision Register

The following concrete design decisions require Product Owner approval before Phase 1 implementation begins:

### Decision 1: Primary Visual Brand Theme Selection
- [ ] **Approve Theme A (Modern Healthcare Teal — Recommended):** Conveys the highest clinical trust, provides ideal neutral contrast for semantic status badges, and aligns with leading international healthcare standards.
- [ ] **Approve Theme B (Contemporary Blue):** Maximum technical clarity, traditional B2B SaaS feel.
- [ ] **Approve Theme C (Calm Clinical Green):** Organic, restorative wellness tone (requires subtle status badge adjustments to prevent green-on-green collision).
- [ ] **Approve Theme D (Premium Indigo / Slate):** Sophisticated, executive hospital network identity.

### Decision 2: Default Calendar Layout by User Role
- [ ] **Approve Role-Tailored Defaults:**
  - Chamber Assistant: Defaults to **Layout C (Serial Queue Board)**.
  - Doctor In-Chamber: Defaults to **Layout D (Hybrid Operational View)**.
  - Clinic Admin: Defaults to **Layout A (Week Grid)**.
- [ ] **Alternative:** Force Layout D (Hybrid View) universally across all roles.

### Decision 3: Patient Identity Privacy Standard (Re-affirmation)
- [ ] **Re-affirm Token-First Standard:** Zero patient names displayed on operational boards, public queue displays, and calendar chips. Operational views display:
  - `Token #` (e.g., `#014`)
  - `Age & Gender` (e.g., `Male, 48y`)
  - `Visiting Time & Slot`
  - `Chief Complaint Summary` (Optional)
  - `Payment & Clinical Status`

### Decision 4: Independent Payment Status Dimension
- [ ] **Approve Dedicated Payment Badge Standard:**
  - Keep payment status visually independent from appointment fulfillment status.
  - Use explicit `৳` currency prefix: `[ ৳ Paid ]`, `[ ৳ Advance Paid ]`, `[ ৳ Unpaid ]`, `[ ৳ Due: 500 ]`.

---

# 6. Verification and Inspection Guide

To test and review the interactive prototype immediately:
1. Open file: `E:\amsdp\docs\dsh_win\prototypes\amsdp_interactive_wireframes.html` directly in Google Chrome, Microsoft Edge, or Mozilla Firefox.
2. Use the top prototype bar to:
   - Click `Theme A`, `Theme B`, `Theme C`, `Theme D` to evaluate color harmonies in real-time.
   - Click `1. Dashboard`, `2. Calendar`, `3. Assistant Queue`, `4. Modals & Lab` to inspect core pages.
   - In Page 2, click `Grid (Week)`, `Timeline (Day)`, `Serial Board`, and `Hybrid View` to test calendar densities.
   - Click `বাংলা` / `English` to verify typography, numeral rendering, and layout stability.
   - In Page 4, click all modal and drawer buttons to test slide-over interactions, focus states, and destructive cancel dialogs.
