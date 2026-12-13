# AMSDP — Architecture V1.1 → V1.2 Change Log

**Document ID:** `AMSDP_Architecture_V1.1_to_V1.2_Change_Log`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md` → `..._V1.2.md`
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This log records changes; it approves nothing.

---

## 1. Method, and how to read this log

**V1.1 was not edited.** V1.2 was created as a copy of V1.1 and then revised, so the trail shows exactly what
changed. V1.0 and V1.1 remain in the tree, byte-identical to the versions the Docs Index recorded, and V1.2 is a new
versioned file (`.clinerules` §11). No file was overwritten, moved, renamed or deleted.

**Sources for every change**, in the precedence order applied (`V1.2 §A.3`):

| Source | What it authorises |
|---|---|
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` Part B (`POB-01`…`POB-26`) | business decisions — the **top** authority for content |
| `docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` (`JR-01`…`JR-25`) | design defects to correct |
| `docs/po-recovery/AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md` (`V-01`…`V-15`, `PD-1`…`PD-9`) | which findings and corrections **actually hold** |
| Architecture V1.1 §W.1 (`D-1`…`D-8`) | technical rulings still in force |
| Source code, read-only | measured facts that corrected earlier statements |

**Rule applied throughout:** where the baseline and an earlier architecture statement disagreed, the baseline won and
the statement is listed in §4 as **superseded**. Where a review finding was withdrawn or partially correct, the
verified disposition was applied — not the finding's original wording (§5 of the reconciliation matrix).

**Types used below:** `ADDED` (new content), `REVISED` (content changed), `REPLACED` (removed and re-authored),
`CORRECTED` (a factual or reference error fixed), `SUPERSEDED` (V1.1 content deliberately overturned).

---

## 2. Scale of the revision

| Measure | V1.1 | V1.2 |
|---|---|---|
| Bytes | 178,727 | **238,012** |
| Lines | 2,218 | **2,791** |
| Top-level sections | `§A`…`§Z` (26) | `§A`…`§Z` (26), with **6 new subsections families** (§C.7, §F.3.1, §G.5.1, §G.9, §I.7.1–§I.7.4, §W.6) |
| Business decisions reflected | 8 rulings (`D-1`…`D-8`) | **26 `POB` decisions + 8 rulings + 8 answered sub-decisions** |
| Roles in the matrix | 6 tenant roles incl. one `assistant` | **7 tenant roles + 3 platform roles + a separate patient namespace** |
| Migrations described | `M-1`…`M-9a` (10) | **`M-1`…`M-14`, with `M-3` split and `M-6` placed once (15 items)** |
| Work packages | `WPA-0`…`WPA-13` (14) | **`WPA-0`…`WPA-15` (16)** |
| Findings carried | `MT-01`…`MT-12` (12) | `MT-01`…`MT-12` (12) + **`RV-01`…`RV-05` (5 new)** |
| Blockers | `B-1`…`B-8` (8, of which 8 open) | **`B-1`…`B-9` (B-8 CLOSED, B-9 new)** |
| Open matters register | none | **`Q-A`…`Q-K` (11), each with what closes it** |
| Status | `REVISED · AWAITING PO APPROVAL OF THE ARCHITECTURE` | **`REVISED — AWAITING PRODUCT OWNER APPROVAL`** |

---

## 3. The change register

### 3.1 Document identity, status and authority

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-01 | **Document ID corrected.** V1.1's metadata block still read `..._V1.0` — the identity defect the task named. V1.2 identifies itself as `..._V1.2`, Version 1.2, Revision 3 | `CORRECTED` | task §4.1 | header |
| C-02 | Revision history gains **Revision 3 — V1.2**, and V1.1's row now states plainly that V1.1 was `SUPERSEDED` **for content** and **was never approved by the Product Owner** | `ADDED` | `V-01`, `V-02` | §A.1 |
| C-03 | Status line replaced by the mandated **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**, with a separate evidence line (`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`) and `Implementation: NOT AUTHORIZED` | `REPLACED` | task §9A | header |
| C-04 | Authority table restructured: the **PO baseline is rank 2**, above the architecture rulings (rank 5); the IAM specification is rank 6 and is explicitly *reconciled, not rewritten* | `REVISED` | baseline §1, §7 | §A.3 |
| C-05 | Precedence rules made explicit for three conflict types: code vs document, baseline vs ruling, baseline vs IAM | `ADDED` | baseline §7.10 | §A.3 |
| C-06 | Method section states the documented-only checks performed **and** the four data-dependent facts that remain `UNVERIFIED` | `REVISED` | `.clinerules` §7 | §A.4, §W.7 |
| C-07 | Navigation table added so each reader can find the ruling they care about without reading 2,791 lines | `ADDED` | — | §A.6 |
| C-08 | Executive summary rewritten around the baseline's ten required reconciliations, with a map to where each is performed | `REPLACED` | baseline §7 | §B.2 |
| C-09 | "Five things the Product Owner most needs to know" re-authored: the facility hierarchy exists, the roles split, effective dating is required, provisioning has a contract, nothing is approved | `REPLACED` | `RV-01`, `POB-06`…`POB-08`, `POB-10`, `POB-17` | §B.3 |
| C-10 | Recommendation sequence rewritten to include `M-6`'s single placement and the two new packages | `REVISED` | `JR-19`, `POB-02`, `POB-13` | §B.4 |

### 3.2 Roles, scopes and the capability matrix

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-11 | **New §F.2 — the canonical role catalogue**, with stored token, display label, scope and provenance for all 11 roles. Declared canonical so no later document can quietly reintroduce a different word | `ADDED` | `POB-03`…`POB-08`, `POB-20` | §F.2 |
| C-12 | **The generic `assistant` role is removed** and replaced by `floor_assistant` (branch + floor) and `doctor_assistant` (branch + floor + assigned doctor). Three explicit rules: no `assistant`, no generic basket, role name grants nothing | `SUPERSEDED` | `POB-06`…`POB-08`, `RV-03` | §F.2, §F.3, §E.1, §L.1 |
| C-13 | **Capability matrix rebuilt** — 10 columns (3 platform + 7 tenant) plus an explicit **clinical-record row** held by nobody except the doctor, so "operational ≠ clinical" is a matrix property, not a handler convention | `REPLACED` | `POB-08`, `POB-18` | §F.3 |
| C-14 | **New §F.3.1 — the patient capability matrix**, a disjoint `self.*` namespace | `ADDED` | `POB-13`, `POB-14` | §F.3.1 |
| C-15 | **New §F.4 — scope rules per role**: organisation, branch, floor and doctor requirements, with the enforcement point and the failure code (`404`) | `ADDED` | `POB-03`…`POB-07`, `POB-18` | §F.4 |
| C-16 | Invariants expanded `F-I1`…`F-I9`, adding **operational ≠ clinical** (`F-I5`), **no permission carry-over between organisations** (`F-I7`) and **no early activation** (`F-I9`) | `REVISED` | `POB-08`, `POB-16`, `POB-10` | §F.6 |
| C-17 | §L.1 administration table gains a **patient column**, a facility row, a "schedule a role change" row and a clinical-read row | `REVISED` | `POB-02`, `POB-10`, `POB-13`, `POB-14` | §L.1 |
| C-18 | §E.4 gains **E-8** (the `facility.read`/`facility.manage` capability already covers floors, departments, rooms and specialties — no new capability invented) and **E-9** (`assistant` is rank 1 with no floor concept) | `ADDED` | `RV-01`, `RV-03` | §E.4 |
| C-19 | `TP-6` added to the tenant prohibitions: a patient principal may never reach a staff or clinical capability | `ADDED` | `POB-14` | §L.2 |

### 3.3 Organisation types and the optional hierarchy

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-20 | **New §G.1 — four organisation types** (`hospital`, `clinic`, `diagnostic_center`, `independent_doctor_chamber`) with canonical keys and typical shapes | `ADDED` | `POB-01` | §G.1 |
| C-21 | **The hierarchy is modelled with per-type optionality**: branch always; floor, department and room optional; an independent chamber must never be forced to create an artificial floor or room | `ADDED` | `POB-02` | §G.1 |
| C-22 | **Optionality is enforced by validation policy, not by `NOT NULL`** — and the type narrows what the UI *asks for*, never what the API *accepts* | `ADDED` | `POB-02` | §G.1 |
| C-23 | **§C.7 added** — the facility tree is documented as already present in code: `facility_floors`, `facility_departments`, `facility_rooms` (each with `organization_id` **and** `branch_id`; room→floor/department nullable) and 17 facility routes | `ADDED` | `RV-01` (measured) | §C.7 |
| C-24 | §C.2 gains the facility table detail and an explicit statement that `platform_users` and any patient-account table do **not** exist | `REVISED` | `RV-01`, `RV-04` | §C.2 |
| C-25 | The organisation-type **stored vocabulary is declared unknown**, not assumed, and carried as open matter `Q-E` | `ADDED` | §A.4 | §G.1, §W.6 |

### 3.4 Effective-dated assignments, memberships and receptionist scope

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-26 | **New §G.5 — effective-dated assignments**: half-open time ranges `[effective_from, effective_to)`, a status column that is **never** the authority, the scheduling transaction, immediate revocation, lazy activation with no scheduler, and three-way history preservation | `ADDED` | `POB-10`, `POB-12` | §G.5 |
| C-27 | **New §G.5.1** — overlap prevention stated in four layers with their real strength, and the honest statement that the exclusion constraint needs `btree_gist` (unverified) and is therefore a recorded hardening step, not a claimed guarantee | `ADDED` | W-9, `Q-F` | §G.5.1 |
| C-28 | Memberships gain the columns the rulings require: `floor_id`, `doctor_id`, range columns, `superseded_by_id`, `scheduled_by`/`scheduled_at`, `closed_reason` | `ADDED` | `POB-06`, `POB-07`, `POB-10`, `POB-12` | §G.2, `M-10`, `M-11` |
| C-29 | Invariants `G-I8` (receptionist must carry a branch), `G-I9` (floor/doctor scope required for the two assisting roles), `G-I10` (many staff may share a role) added | `ADDED` | `POB-05`…`POB-07`, `POB-11` | §G.4 |
| C-30 | **Receptionist optionality stated positively**: an organisation with **zero** receptionist accounts is valid, nothing creates one implicitly, and deactivation/reassignment retains history | `ADDED` | `POB-05` | §F.2, §F.3, §L.1, §V |
| C-31 | The activation **ordering rule** documented with its SQL: close what has ended *before* promoting what has begun, or the partial unique index blocks the promotion | `ADDED` | `G-M1` | §G.6 |
| C-32 | **New §G.7** — per-role assignment examples, including the two commonly confused scopes (floor assistant serves a floor, doctor assistant serves one doctor) and a three-membership person who is `amsdp_admin` in one organisation and `branch_admin` in another | `ADDED` | `POB-06`, `POB-07`, `POB-21` | §G.7 |
| C-33 | §G.6 records that **`branch_admin` is not a managed-organisation role** — `D-8.1` is no longer open | `REVISED` | `POB-21` | §G.6 |
| C-34 | §G.9 population table gains `patient_accounts` as a fourth population, with `G-P5` extended to one account per (organisation, patient) | `REVISED` | `POB-13` | §G.9 |
| C-35 | §G.10 states that `staff_capability_grants` and `staff_doctor_assignments` **must be filtered by the active organisation** — today they are not, which is harmless only while one person has one organisation | `ADDED` | `POB-16` | §G.10 |

### 3.5 Patient accounts and self-service

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-36 | **A fourth principal plane** — patient self-service — added to §F.1, with its own table, scope, capabilities and sessions | `ADDED` | `POB-13` | §F.1 |
| C-37 | **New §I.7.1** — the ruling restated: enable/disable per organisation, the discovery and booking capabilities, disable-is-not-erasure, re-enable-must-not-duplicate, the privacy boundary, verified contact before activation | `ADDED` | `POB-13`…`POB-15` | §I.7.1 |
| C-38 | **New §I.7.2** — the `patient_accounts` model, with the three reasons it is a separate table and the explicit statement that patient identity is **per organisation** (no global patient identity) | `ADDED` | `POB-13`, `RV-04` | §I.7.2 |
| C-39 | **New §I.7.2** — the account-linkage rule in order: verified-contact match; no match → pending plus an authorised creation path; **more than one match → no automatic linkage**, staff confirmation only | `ADDED` | `POB-13` | §I.7.2 |
| C-40 | **New §I.7.3** — lifecycle, the setting as a **column read per request** (not a token claim, not a `config` key), enabling preconditions, `403 SELF_SERVICE_DISABLED`, and staff workflows unaffected | `ADDED` | `POB-13`, `POB-15` | §I.7.3 |
| C-41 | **New §I.7.4** — IAM §3.1's "patients are not principals" reconciled: the staff plane is untouched, the patient plane is separate, `POB-13` governs this case, and a **proposed** IAM revision note is written but **not applied** | `ADDED` | `POB-13`, IAM §3.1 | §I.7.4, §W.3 |
| C-42 | §S no longer records the patient portal as deferred *because patients are not principals*; patient **clinical** access and **cross-org** patient identity are deferred instead, with reasons | `SUPERSEDED` | `POB-13`, `POB-14` | §S |
| C-43 | New threats: T-24 (patient-plane leak into clinical data) and T-25 (self-service enabled into a broken state) | `ADDED` | `POB-14` | §P |
| C-44 | New frontend needs: O-11 (the Admin Dashboard setting) and O-12 (the patient portal), with the patient pages as new files rather than edits to owner work | `ADDED` | `POB-13` | §O, §T |

### 3.6 Identity, uniqueness, sessions and the legacy alias

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-45 | §I.6 settles **global tenant username** uniqueness, **optional mobile**, email as the MVP channel, and **separate platform and tenant namespaces**, replacing V1.1's two "open readings" | `REVISED` | `POB-22`, `POB-23`, `POB-20` | §I.6 |
| C-46 | §H.5 settles the refresh question: **re-login on expiry**, no refresh token, freshness and per-session revocation preserved | `REVISED` | `POB-24` | §H.5 |
| C-47 | §H.6 records the exact identifiers (`ROLE_AMSDP_ADMIN` / `amsdp_admin` / `AMSDP Admin`) and the **evidence gate** on alias removal | `ADDED` | `POB-20`, `POB-25` | §H.6 |
| C-48 | §K.5's `R-2 → R-3` gate now requires **elapsed time *and* evidence**, and states that never running `R-3` is a compliant outcome | `REVISED` | `POB-25` | §K.5 |
| C-49 | **V1.1's `D-7.2` mislabelling corrected**: the baseline's `D-7.2` is alias-removal *timing*; the post-rename *capability set* was never answered and becomes open matter `Q-D`, with the interim behaviour stated | `CORRECTED` | `POB-25` | §K.5, §W.2, §W.6 |
| C-50 | §H.5's revocation table gains the case that matters for effective dating: a membership whose scheduled change takes effect needs **no token surgery** — step 6 resolves the new assignment or refuses | `ADDED` | `POB-10` | §H.5 |
| C-51 | §H.2 makes explicit that a **scheduled** or ended membership is not offered by the switcher and is `404` | `ADDED` | `POB-10` | §H.2 |

### 3.7 Database, migrations and package ordering

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-52 | **`M-3` split into `M-3a` (`token_version`, owned by `WPA-5`) and `M-3b` (challenges, owned by `WPA-7`)**, and V1.1's conflated `M-3` is stated to no longer exist | `CORRECTED` | `JR-04` (verified) | §N.2 |
| C-53 | **`M-6` given exactly one placement** — the first migration of `WPA-7`, after `WPA-5` is complete — stated identically in §N.2, §N.3, §U.2 and §W.2, replacing V1.1's four inconsistent readings | `CORRECTED` | `JR-19`, `V-08` | §N.2, §N.3, §U.2, §W.2 |
| C-54 | **The `M-9`/`M-9a` predicates stated once, with which-is-which**: `M-9` names the tokens that exist when it runs; `M-9a` migrates them; the `M-9a` form is the steady state. The index is on `staff_user_id` — **not** on a verified identifier, which V1.1's wording blurred | `CORRECTED` | `JR-09`, `V-09` | §G.6 |
| C-55 | Four new migrations: `M-11` (floor/doctor scope columns), `M-12` (legacy `assistant` data map), `M-13` (patient accounts + self-service flag), `M-14` (idempotency store); and `M-10` (effective-dating columns) added to `WPA-4` | `ADDED` | `POB-10`, `POB-13`, `POB-17`, `RV-03` | §N.2 |
| C-56 | **§N.5 added** — every data act the programme needs in one list, with the approval each requires | `ADDED` | `.clinerules` §13.5, §15.3 | §N.5 |
| C-57 | §N.3 rewritten as a single canonical order with the *reason* for each position, including why `M-8` must precede any `jti` and why `M-12` must follow `M-11` | `REVISED` | `JR-19`, `POB-10` | §N.3 |
| C-58 | §G.3 restates the nullable-last sequencing as a **security requirement** and adds that the column becomes non-authoritative, not merely nullable | `REVISED` | `D-4` | §G.3 |
| C-59 | §X.2 rollback table extended to every new migration, with the two that have **no automatic reverse** called out | `REVISED` | `POB-10`, `POB-13` | §X.2 |

### 3.8 Provisioning: idempotency, replay and audit

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-60 | **A client idempotency key is now required**, and V1.1's argument against one is explicitly **superseded** | `SUPERSEDED` | `POB-17`, `RV-05` | §J.3 |
| C-61 | **New §J.3** — the full semantics table (new key / same key same payload / same key different payload / retry after failure / concurrency / missing key), the `provisioning_idempotency` model, and a testable statement of the exactly-once guarantee | `ADDED` | `POB-17` | §J.3 |
| C-62 | **The transaction gains step 1.5 (idempotency lookup) *before* step 2 (one-managed-organisation policy)**, which is what makes the replay branch reachable — the defect `JR-03` found and could not repair | `CORRECTED` | `JR-03` (verified) | §J.2 |
| C-63 | **New §J.4 — the audit-versus-rollback conflict resolved** by separating *effect* audit (inside the transaction, exactly once) from *denial* audit (its own transaction, after rollback, before the response), with a fail-closed rule if the denial write fails | `ADDED` | `JR-08` (verified) | §J.4 |
| C-64 | §J.6 duplicate/abuse table now states each control's status (`APPROVED` / designed / existing / disclosed limitation) and adds the one-role-per-organisation row | `REVISED` | `POB-09`, `POB-13`, `POB-17` | §J.6 |
| C-65 | §J.7 keeps the four concurrency mechanisms and adds the idempotency index as the fourth, with the isolation-level argument restated | `REVISED` | `POB-17` | §J.7 |
| C-66 | §J.5's onboarding journey gains the facility steps (floors/rooms already exist) and the patient-self-service decision step | `REVISED` | `RV-01`, `POB-13` | §J.5 |

### 3.9 Counts, cross-references and consistency

| ID | Change | Type | Source | V1.2 § |
|---|---|---|---|---|
| C-67 | **Route count corrected 168 → 172** (92 write / 80 read, 36 modules), with the +4 localised to `doctor_name_announcement.py` (7 vs 3) **and the measurement method recorded** | `CORRECTED` | `V-05`, `RV-02` (re-measured) | §C.1, §M.1, §U.2, §V, §Z.3 |
| C-68 | §M.2 gains the facility routes and the 172-route basis; §M.3's per-module gap list is re-stated with the corrected count for `doctor_name_announcement.py` | `REVISED` | `RV-02` | §M.1–§M.3 |
| C-69 | **§S corrected on three stale statements**: the rename is **in scope**, not deferred (`JR-01`); voice-pack configuration is **not "untouched"** — MP-04 was re-opened for MP-04 only, MP-26 remains deferred, MP-47 is separate (`JR-02`, `JR-18`); the patient portal is deferred only for **clinical** access and **cross-org identity** (`POB-13`, `POB-14`) | `CORRECTED` | `JR-01`, `JR-02`, `JR-18` | §S |
| C-70 | §Q.2 test matrix extended with the new obligations: replay/conflict/audit tests for `WPA-8`, effective-dating tests for `WPA-4`, scope and clinical-boundary tests for `WPA-14`, and the patient-plane suite for `WPA-15` | `REVISED` | `JR-03`, `JR-08`, `JR-16`, `POB-10` | §Q.2 |
| C-71 | §V acceptance criteria extended and re-keyed to the new behaviour, including "`R-3`'s absence with no evidence is an accepted outcome" | `REVISED` | all of the above | §V |
| C-72 | §P threats T-21…T-25 added (floor scope creep, early activation, idempotency-key abuse, patient-plane leak, broken self-service) | `ADDED` | `POB-06`…`POB-08`, `POB-10`, `POB-13`, `POB-17` | §P |
| C-73 | §O frontend rows O-9…O-12 added (scheduled-change display, hierarchy administration, the self-service setting, the patient portal) | `ADDED` | `POB-02`, `POB-10`, `POB-13` | §O |
| C-74 | §U.1/U.2 add **`WPA-14`** and **`WPA-15`**, order `WPA-7` before `WPA-8`, and state `M-6`'s placement inside `WPA-7` | `REVISED` | `POB-02`…`POB-13`, `JR-19` | §U.1, §U.2 |
| C-75 | §W.4: **`B-8` CLOSED** (all eight sub-decisions answered) and **`B-9` added** (the legacy `assistant` data mapping) | `REVISED` | `POB-20`…`POB-26`, `RV-03` | §W.4 |
| C-76 | **§W.6 added — the open-matters register `Q-A`…`Q-K`**, each with the exact question, why it is open, the affected component, what it blocks, and what closes it | `ADDED` | baseline silence, §A.4 | §W.6 |
| C-77 | §W.5 risks updated: W-9 (effective dating enforced by lock + check, not yet by a constraint), W-10 (two data acts inside `WPA-6`/`WPA-14`), numbering reflowed | `REVISED` | `Q-F`, `B-6`, `B-9` | §W.5 |
| C-78 | §W.3 adds a **second** proposed IAM revision note (the patient principal) alongside the existing one, and states both are **not applied** | `ADDED` | `POB-13` | §W.3 |
| C-79 | §Z rewritten: sources actually read, skills (none), and a verification table with measured results — including what was **not** re-measured | `REVISED` | `.clinerules` §6, §7 | §Z.1–§Z.3 |
| C-80 | §Z.4 records that the **Docs Index was not modified** and that a separate index-maintenance task is required after review | `ADDED` | task §9 | §Z.4 |

---

## 4. V1.1 content intentionally retained

Retained because it is correct and re-deriving it would add risk without adding truth:

| V1.1 content | Where in V1.2 | Why retained |
|---|---|---|
| `MT-01`…`MT-12` findings, severities and citations | §D.1–§D.2 | re-verified statically; no ruling changes a code fact. Two factual corrections kept (`MT-01`, `MT-08`) and one narrowing (`MT-10`) |
| The three tenant-decision shapes (`derived`, `inbound-checked`, `inbound-discarded`) | §C.5 | the property that makes the current system safe, and the one `WPA-3` must not weaken |
| The nine-factor authorisation chain comparison | §C.4 | unchanged by any ruling |
| The branch-switch pattern as the model for organisation switching | §H.2 | already implemented and correct |
| `staff_sessions` design (`M-8`) | §H.5 | unchanged; only the refresh decision was added |
| The three migration-safety properties and `§N.4`'s six-step procedure | §N.4 | the procedure of record for a data act |
| The three-way test-database guard `G-1`/`G-2`/`G-3` | §Q.1 | unchanged; `B-1` still open |
| Delegable capabilities, self-escalation guards, `"*"` not honoured | §E.2, §F.7 | security properties that must survive |
| The platform/admin split, support-grant design, "never impersonate" | §K.1–§K.4 | unchanged by the baseline |
| `WPA-12` (test harness) and `WPA-13` (verification channel) scopes | §U.2 | unchanged |
| The `super_admin` inventory and the five occurrence classes | §K.5 | **retained but labelled as inherited and not re-measured** |
| The `G-M2` closure rule, `G-M3` no-delete rule, `G-M4` work-membership freedom | §G.6 | unchanged |
| `RK-3`'s honest limitation on the one-managed-organisation rule | §G.8, §W.5 | unchanged and still true |

## 5. V1.1 content superseded or removed, with the reason

| V1.1 content | What replaced it | Why it could not survive |
|---|---|---|
| The single `assistant` tenant role and its capability basket | `floor_assistant` + `doctor_assistant`, separately scoped | `POB-06`…`POB-08`: they are different jobs. A generic role cannot be scoped to a floor *and* a doctor without becoming both |
| **`assistant` as role name, matrix key and example label** | removed from the catalogue and every example | the canonical-term rule (§F.2); a legacy alias would recreate the ambiguity the split removes |
| A capability matrix with one assistant column and no clinical row | 10-column matrix + explicit `patient.clinical.*` row | `POB-08`: "operational ≠ clinical" must be structural, not a convention |
| "Deliberately not used: … a client-supplied idempotency key" (§J.5 of V1.1) | `POB-17`'s mandatory key, `M-14`, §J.3 | the baseline requires a caller-invocable at-most-once creation guarantee. The old reasoning protected *safety*, which the index and the lock already protect; it did not give *correctness* |
| §J.4's "same payload within 10 minutes → idempotent replay" with no store | `M-14` + step 1.5 + the replay table | `JR-03`: the promise was unimplementable (no correlation storage) and the branch unreachable (policy check first) |
| §S's "Staged rename … deferred" row | rename in scope, `WPA-6`, staged `R-1`…`R-3` | `POB-20`, `POB-25`; the deferral contradicted `D-7`'s `APPROVED` status in the same document (`JR-01`) |
| §S's "Voice-pack / announcement configuration — untouched" | corrected statement: MP-04 re-opened for MP-04 only and reported, MP-26 deferred, MP-47 separate | `JR-02`, `JR-18`: the PO had superseded `PO-05` for MP-04 six weeks earlier |
| §S's "Patient portal / patient login — patients are not principals" | patient plane designed; clinical access and cross-org identity deferred separately | `POB-13` explicitly forbids using IAM §3.1 to cancel the approved direction |
| §G.6's "Flagged as `D-8.1` for confirmation" on `branch_admin` | settled: `branch_admin` is **not** managed | `POB-21` |
| V1.1's `M-3` (one migration carrying `token_version` **and** the challenge table, owned by `WPA-7`) | `M-3a` (`WPA-5`) + `M-3b` (`WPA-7`) | `JR-04`: `WPA-5` preceded `WPA-7` yet depended on its migration |
| V1.1's four inconsistent placements of `M-6` | one placement: first migration of `WPA-7` | `JR-19`, `V-08`: the only step that relaxes a constraint cannot have four homes |
| §U.2's "`M-3` (`token_version`)" in `WPA-5` scope and "`M-6`" in `WPA-5` scope | `M-3a` in `WPA-5`; `M-6` in `WPA-7` | same two corrections |
| The unqualified claim that a second managed organisation is "denied with `409`, audited" inside a transaction that rolls back | two audit classes: effect inside, denial outside | `JR-08`: the specified transaction could not record its own refusal |
| Route totals of **168** (90 write / 78 read) | **172** (92 / 80) with the +4 localised and the method recorded | `V-05`, `RV-02`: the tree changed; the announcement module gained four routes |
| The opening-ambiguity pairs `D-5.1`/`D-5.2` presented as questions | answered rulings with provenance | `POB-22`, `POB-23` |
| `B-8` as an open blocker | `B-8` CLOSED; `B-9` opened for the legacy-role **data** question | all eight sub-decisions are answered; the data question is new and real |
| `D-7.2` used for two different questions | one meaning (alias timing); capability set moved to open matter `Q-D` | the baseline's `D-7.2` mapping is unambiguous, so the second meaning had to move |
| No register of open matters | §W.6 `Q-A`…`Q-K` | the task requires every remaining open matter to be stated with what closes it, not merely acknowledged |

**Nothing was removed to make the document shorter.** Every removal is either a correction or a supersession recorded
above, and each states its source.

---

## 6. Findings discovered during this revision (`RV-01`…`RV-05`)

These are **new** and were not available to V1.1 or to the review. They are recorded in V1.2 §D.4 and summarised here
because they change what a reader should believe about the codebase.

| ID | Finding | How it was established | Impact on V1.2 |
|---|---|---|---|
| `RV-01` | The floor/department/room hierarchy **already exists in code**, with `organization_id` and `branch_id`, and 17 facility routes | class and column inspection of `models.py`; decorator listing of `facility.py` | §C.7 and §G.1 model the existing tree instead of inventing one; `WPA-14` adds policy, not schema. **JR-10's premise about the code is corrected** — its action (model the hierarchy) stands |
| `RV-02` | The route count is **172**, not 168 | scripted regex over `backend/**/*.py` at `4e1efe1` | confirms the verification's `V-05` independently; §C.1, §M.1, §V updated |
| `RV-03` | `assistant` is one role, rank 1, with no floor scope and no doctor requirement | `PERMISSIONS` and `ROLE_HIERARCHY` inspection | the split changes authority ⇒ legacy rows need an approved data map (`M-12`, `B-9`, `Q-C`) |
| `RV-04` | `patients` has **no** account, credential or principal linkage | class inspection of `Patient` | the patient principal needs its own table (`M-13`) and plane (§I.7), not a column |
| `RV-05` | No idempotency store exists, and V1.1 argued against one | search of the 23 revisions; V1.1 §J.5 text | §J.3 replaces the rejected design; `JR-03`'s contradiction is resolved rather than annotated |

**One correction of a review finding's factual premise.** The verification re-derived JR-10's *anchors* (business
rules, roadmap) but not its *claim about the repository*, so it recorded JR-10 as CONFIRMED CORRECT. It is correct
about the documents and wrong about the code. `RV-01` records that split instead of quietly "fixing" JR-10, and
JR-10's disposition in the reconciliation matrix says exactly that.

## 7. Unresolved items, and the impact of each

Nothing below prevents the Product Owner from **reviewing** V1.2. Each is stated with what it blocks, so approval can
be given with the consequences in view. The full register — with why each is open and what would close it — is
V1.2 §W.6.

| Item | Subject | Blocks | Not blocked |
|---|---|---|---|
| `Q-A` / `B-2` | provider selection and credentials | the `VERIFIED` state of registration and patient self-service | authoring, `TESTED` with the fake adapter, V1.2 review |
| `Q-C` / `B-9` | legacy `assistant` → which new role | `WPA-14` **completion** (`M-12` is a data act) | the role design and the matrix |
| `Q-D` | whether `amsdp_admin` outranks `org_admin` | `WPA-6` **acceptance** | `WPA-6` implementation (interim behaviour stated in §K.5) |
| `Q-E` | the stored `facility_type` vocabulary | `WPA-14`'s per-type policy **if** it differs | V1.2, `WPA-1`, the hierarchy design |
| `Q-F` | exclusion constraint / role-conditional check | the **strength** of the overlap guarantee | the lock-and-check design, V1.2 |
| `Q-G` | BMDC as a gate or a record | the shape of doctor onboarding | V1.2, `WPA-1` |
| `Q-H` | cross-organisation patient identity | nothing in this programme | everything here; explicitly deferred |
| `Q-I` / `B-1` | test database authorisation | **all** database-backed test execution | authoring, V1.2 review, `WPA-1` |
| `Q-J` / `B-5`/`B-6` | the three data acts (`M-2`, `R-2`, `M-12`) | the completion of `WPA-4`, `WPA-6`, `WPA-14` | their design and their code |
| `Q-K` | staff-assisted verification when self-service is off | the shape of one flow | V1.2 |
| `Q-B` / `PD-7` | where planning documents live | nothing architectural | V1.2 |
| `B-3` / `B-4` | owner files in flight (`AppShell.js`, `pages/login.js`) | `WPA-10`, and the email-identifier login form | every other package |
| `B-7` | the `MT-01` record-recovery read | closing `MT-01` fully | V1.2, `WPA-1` |

**Two matters a reviewer should notice rather than discover later:**

1. **The two data acts inside `WPA-6` and `WPA-14` are not optional.** A rename that skips `R-2` leaves every
   existing AMSDP Admin on a role the matrix no longer recognises; a role split that skips `M-12` leaves legacy
   `assistant` rows granting nothing. Both are designed, both are gated, neither is authorised.
2. **`R-3` may never run, and that is compliant.** `POB-25` requires evidence, not just elapsed time. A reviewer
   should expect the alias to remain, and should not read that as incompleteness.

---

## 8. Verification performed on these documents

| Check | Method | Result |
|---|---|---|
| V1.2 byte size | `[IO.File]::ReadAllBytes().Length` | **238,012 bytes** |
| V1.2 line count | `Get-Content … .Count` | **2,791 lines** |
| V1.2 line endings | regex count of CRLF and of lone LF | **2,791 CRLF / 0 lone LF** (uniform) |
| V1.2 encoding | byte-prefix inspection | UTF-8, **no BOM** |
| V1.2 SHA-256 | `Get-FileHash -Algorithm SHA256` | `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` |
| V1.2 structure | `^## §` heading listing | `§A`…`§Z` present, **once each, in order** (`A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z`) |
| V1.2 placeholder residue | search for the drafting marker | **0 occurrences** |
| Canonical-term check | counts of the two role tokens | `floor_assistant` 16, `doctor_assistant` 18 — both present throughout, no bare `assistant` role outside the legacy-mapping and history context |
| Stale-count check | search for `168` | **3 occurrences**, all explanatory: the two corrections and one unrelated line range (`:168–177`) |
| Decision coverage | search for `POB-nn` references | **187 references** across the document |
| Approval-status consistency | search for the mandated status phrase | **3 occurrences** (metadata, §Z.5, and the closing statement) — no contradictory status anywhere |
| V1.1 untouched | byte size and hash re-measured | **178,727 bytes**, SHA-256 recorded in the completion report; matches the Docs Index record — V1.1 was read, never written |
| Tests run | — | **none** (this is a documentation act) |
| Database / service / container | — | **none** |
| Protected files modified | — | **none** |

**What these checks do not establish.** They establish that the document exists, is structurally coherent, is
internally consistent on the specific terms checked, and says nothing contradictory about its own status. They do
**not** establish that the architecture is *correct* — that is the Product Owner's review, and no amount of
Markdown checking substitutes for it.

---

## 9. Stop

This change log records a documentation act. It approves nothing, authorises nothing and starts nothing.

**V1.2 is `REVISED — AWAITING PRODUCT OWNER APPROVAL`.** `WPA-1` remains gated on that approval, and every data act,
provider choice, test-database decision and deployment remains gated on its own separate authorisation.

**End of change log.**