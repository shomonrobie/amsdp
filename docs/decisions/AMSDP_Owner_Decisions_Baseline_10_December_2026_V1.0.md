# AMSDP — Owner Decisions: Final Product Owner Decision Baseline (10 December 2026) — Recorded Decision Record

**Document ID:** AMSDP-OD-BASELINE-2026-12-10  
**Version:** 1.0  
**Date recorded:** 10 December 2026  
**Recorded by:** Cline (agent) — recording act only, on Product Owner instruction  
**Authority for Part B:** Product Owner  
**Status of Part B:** APPROVED — PO DECISION BASELINE (unchanged; reproduced verbatim)  
**Status of this record:** RECORDED · VERIFIED — see Part C  
**Implementation:** NOT AUTHORIZED  
**Architecture V1.1:** REVISED — AWAITING SEPARATE PO APPROVAL  
**Authority created by this document:** NONE

## Part A — Recording notice (the only text this act adds)

### A.1 What this document is

A durable record, inside the AMSDP document tree, of the Product Owner decision baseline of 10 December 2026. It has
three parts: **Part A** (this notice), **Part B** (the baseline itself), **Part C** (the recording and verification
record).

Part A and Part C describe *the act of recording*. They state no product decision, no architecture ruling and no
permission. Part B is the decision content of record.

### A.2 Source of record

The baseline text in Part B was taken, byte for byte, from the file the Product Owner supplied at
`docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` (the filename on disk uses **hyphens**; the document's own ID is
`AMSDP-PO-BASELINE-2026-12-10`). That source file was **not** modified, moved, renamed or deleted by this act and
remains where it is. Its measured identity at the time of recording is in **Part C**.

### A.3 What Part B is

Part B is a **complete and unaltered reproduction** of that source file: the same text, the same order, the same
heading and item numbering (§1–§10, `POB-01`…`POB-26`), the same tables, the same status vocabulary, and the same
statements of what is and is not authorised. Nothing was summarised, reworded, renumbered, merged, reordered or
omitted, and no decision, condition, actor or capability was added.

Part B was inserted by a file-level copy of the source bytes, not by retyping; **Part C** records the hash equality
that demonstrates it. Part B's own metadata block and its own §1–§10 numbering govern the baseline — this wrapper
adds no second numbering scheme to it.

### A.4 What this act does not do

This recording creates no authority of any kind. Consistently with Part B §1 and §8, this document does **not**:

- approve Architecture V1.1, or any future V1.2;
- authorise WPA-1, or any implementation work package;
- authorise code changes, tests, database queries or writes, migrations, seeds or backfills;
- authorise protected frontend changes;
- authorise deployment, restart, publication, commit, push or merge;
- accept MP-04, or any other implementation deliverable;
- supersede, narrow or extend any historical decision record.

The baseline states the same limits itself (Part B §8). Whether this record is later published is governed by
`.clinerules` §14 and is neither claimed nor implied here.

### A.5 Precedence inside this document

If Part A or Part C appears to conflict with Part B, **Part B governs**. If Part A or Part C appears to state a
decision that Part B does not state, that is an error in the wrapper to be corrected — it is not a decision.

### A.6 Where to read next

- **Part B §4** — the 26 consolidated decisions `POB-01`…`POB-26`.
- **Part B §5** — the eight architecture sub-decisions now resolved, and the explicit statement that they do not
  approve Architecture V1.1.
- **Part B §7** — the ten reconciliations a revised architecture must perform before approval.
- **Part B §8** — the governance and approval boundaries.
- **Part B §9** — the authorisation to prepare a numbered vertical-slice Task List, *after* this recording and its
  verification succeed.

---

## Part B — The Product Owner decision baseline (verbatim reproduction)

> The text between the two markers below is the source file reproduced in full. It is not edited in this document.
> Any future correction is made by appending a new record, never by editing inside the markers.

<!-- BEGIN VERBATIM BLOCK — source: docs/governance/AMSDP-PO-BASELINE-2026-12-10.md — SHA-256 recorded in Part C.7 -->
# AMSDP — Final Product Owner Decision Baseline

**Document ID:** AMSDP-PO-BASELINE-2026-12-10  
**Version:** 1.0  
**Date:** 10 December 2026  
**Authority:** Product Owner  
**Status:** APPROVED — PO DECISION BASELINE  
**Implementation:** NOT AUTHORIZED  
**Architecture V1.1:** REVISED — AWAITING SEPARATE PO APPROVAL

## 1. Purpose and authority

This document consolidates AMSDP PO decisions established through 10 December 2026, including prior explicit directions and the PO's explicit agreement with the recommendations in the decision-reconciliation addendum.

It is the current consolidated PO decision baseline. It does not replace, rewrite, or erase historical decision records. Historical decisions and narrow supersessions remain intact.

This baseline authorizes Cline to record this decision baseline and, after successful recording and verification, prepare a numbered phased vertical-slice Task List. It does **not** approve Architecture V1.1, authorize WPA-1, authorize implementation, database changes, migrations, deployment, or acceptance of implementation deliverables.

Status vocabulary:
- **APPROVED:** explicit PO decision or explicit PO approval of a recommendation.
- **CARRIED FORWARD:** earlier explicit PO decision consolidated without reopening.
- **SUPERSEDED:** replaced only within the stated scope; historical record remains intact.
- **DEFERRED:** intentionally postponed.
- **NOT AUTHORIZED / PLANNING ONLY:** no execution permission.

## 2. Historical PO namespace reconciliation

The PO declared these historical `PO-nn` identifiers **never allocated**: PO-14, PO-15, PO-16, PO-17, PO-21, PO-23 and PO-25. Do not invent their historical wording or reuse them to backfill gaps. The recovered historical namespace ends at PO-13.

This baseline uses `POB-01` onward to avoid collisions with historical `PO-nn`, architecture `D-n`, scheduling `D-n`, and MP-04 defect identifiers.

## 3. Historical decisions and supersession

### 3.1 PO-05 / MP-04 / MP-26

The 25 November 2026 PO-05 Option C originally deferred MP-04 and MP-26. The 26 November 2026 decision explicitly superseded PO-05 **for MP-04 only**:
- MP-04: reopened; complete approved administration UI scope selected (Option B).
- MP-26: remains deferred.
- The 25 November record remains unchanged.
- MP-47 is a separate browser-based voice-pack upload work package, not part of MP-04. Its specification and implementation require their own gates.

MP-04 implementation has been reported, with frontend-only tests reported; the Python API suite was not executed, verification is not claimed, and PO acceptance is not recorded. Do not represent implementation reporting as PO acceptance.

### 3.2 Architecture rulings D-1…D-8

Architecture V1.1 records D-1…D-8 as approved rulings, but the verification found no separate corresponding decision record in `docs/decisions/`. Approval of individual rulings is distinct from approval of Architecture V1.1. Preserve the evidence trail and identifier-collision warnings; do not infer architecture approval.

## 4. Consolidated approved product and operating decisions

**POB-01 — Organisation types.** Supported types: Hospital, Clinic, Diagnostic Center, and Independent Doctor / Chamber.

**POB-02 — Organisation hierarchy.** Use Organisation → Branch / Facility → Floor → Room. Floors and rooms are optional where they do not fit the operating model. Independent chambers must not be forced to create artificial floors or rooms.

**POB-03 — Organisation Admin.** Organisation-wide administrative authority within that tenant; no implicit AMSDP platform-wide access or unrestricted clinical-record access.

**POB-04 — Branch / Facility Admin.** Administrative authority limited to assigned branch/facility.

**POB-05 — Receptionist is optional and branch-scoped.** A receptionist is not automatically created or mandatory. An authorised tenant Admin may create one or more receptionist users and assign each to a branch. If none are created, the organisation has no receptionist accounts. Access is branch-limited. Admins may deactivate or reassign users; assignment history is retained.

**POB-06 — Floor Assistant.** Assigned to a branch and floor; may manage permitted operational queues and appointment workflows for doctors operating on that floor.

**POB-07 — Doctor Assistant.** Assigned to a specific doctor, branch and floor; may provide permitted operational support for that doctor.

**POB-08 — Distinct assistant roles and clinical boundary.** Floor Assistant and Doctor Assistant are distinct operational roles. Operational access does not automatically grant clinical-record access; clinical permissions require separate authorization.

**POB-09 — One active operational role per person per organisation.** A person may have only one active operational role within a particular organisation at a time. Different organisations may assign that person different roles concurrently. Membership and permissions remain tenant-scoped.

**POB-10 — Effective-dated changes.** An authorised Admin may schedule role/assignment changes with an effective date and time. At that instant the old assignment ends and the new one begins. Preserve history; future assignments must not become active early.

**POB-11 — Multiple staff per role.** Multiple staff may share the same role and scope, subject to assignment and permission rules.

**POB-12 — Assignment history.** Represent role and scope through explicit assignment records. Retain historical assignments and audit changes; do not overwrite history.

**POB-13 — Configurable patient accounts.** Each organisation has an Admin Dashboard setting to enable or disable patient accounts/patient self-service. When enabled, authenticated patients can access the appointment calendar, view doctors and permitted profiles, see relevant organisation/branch/location/floor/room information where configured, view available slots, and book appointments. When disabled, patient login and self-service are unavailable for that organisation, while authorised staff-assisted patient registration and appointment management continue.

Disabling patient accounts must not delete patient records, appointment history, payment records or other retained business records. It disables self-service access; it is not a data-erasure instruction. Re-enabling must not create duplicate patient records or silently create a new identity for an existing patient. The setting is organisation-specific, subject to platform policy.

Patient identity/self-service must be modelled as a distinct principal/account capability, separate from staff operational memberships. The IAM statement that patients are not principals must be reconciled in the architecture, not used to cancel this approved direction.

**POB-14 — Patient account privacy boundary.** Patient accounts provide the appointment discovery and booking capabilities above. They do not imply access to clinical records, diagnoses, prescriptions or other sensitive clinical information. Those capabilities require separate PO approval and access-control design.

**POB-15 — Contact verification.** Use a provider-independent adapter design. Mobile OTP is a preferred Bangladesh-facing channel; email verification is an MVP alternative. Do not bind to a specific SMS provider before due diligence. Verified contact is required before activating patient self-service accounts. Walk-in registration and staff-assisted workflows must not be blocked solely because a patient lacks verified contact. Doctor credential verification is separate; BMDC verification may be used for doctors, with no general additional proofing requirement for all staff in MVP. Actual SMS provider selection remains open pending coverage, reliability, pricing, sender-ID and support review.

**POB-16 — Cross-organisation work.** A person may work for multiple organisations concurrently. Each organisation has separate membership and assignments; one active operational role per person per organisation; different roles may apply in different organisations. Selected organisation determines tenant context. Switching organisations must not carry permissions from the previous tenant. All reads and writes remain tenant-scoped.

**POB-17 — Provisioning idempotency.** Same idempotency key + same payload returns the original operation result without repeating creation or side effects. Same key + different payload returns `409 Conflict`. A new key is a new request. A retry after uncertain network response returns the original result. Creation, membership provisioning and audit recording must be safely coordinated and occur once; retries must not duplicate organisations, memberships or side effects. Technical design must preserve audit consistency.

**POB-18 — Scoped roles.** Branch Admin, Receptionist, Floor Assistant and Doctor Assistant access is limited to assigned scope. Role name alone grants neither organisation-wide nor platform-wide authority.

**POB-19 — Platform/tenant separation.** AMSDP platform administration is separate from tenant administration. Platform privileges are not implicitly granted to tenant users and tenant roles do not grant platform-wide access.

**POB-20 — Platform identity naming.** Use constant `ROLE_AMSDP_ADMIN`, stored role value `amsdp_admin`, display label `AMSDP Admin`. Keep platform and tenant username namespaces separate.

**POB-21 — Managed organisation classification.** `branch_admin` is not a managed-organisation role for the one-managed-organisation uniqueness rule. The rule applies to `org_admin` and `amsdp_admin`, subject to final architecture consistency review.

**POB-22 — Username uniqueness.** Tenant `staff_users.username` remains globally unique within the tenant identity namespace for this programme.

**POB-23 — Mobile requirement.** Mobile is optional for staff onboarding in MVP while email verification is available. Do not require mobile before a provider and operational policy are selected.

**POB-24 — Refresh-token posture.** Require re-login after session expiry in MVP rather than rotating refresh tokens, while preserving session freshness, individual session revocation and approved invalidation controls.

**POB-25 — Legacy alias removal.** Remove aliases only after at least one full maximum token lifetime has elapsed and evidence shows old tokens/clients no longer depend on them.

**POB-26 — Doctor proofing.** BMDC number verification is the proposed additional proofing path for doctors. No general additional proofing requirement applies to all staff in MVP.

## 5. Architecture sub-decisions resolved

| Architecture ID | PO ruling | Baseline |
|---|---|---|
| D-8.1 | `branch_admin` is not a managed-organisation role | POB-21 |
| D-8.2 | BMDC verification for doctors; no general additional MVP proofing | POB-26 |
| D-5.1 | Global tenant username uniqueness | POB-22 |
| D-5.2 | Mobile optional; email is MVP alternative | POB-23, POB-15 |
| D-6.1 | Re-login on session expiry in MVP | POB-24 |
| D-7.1 | `ROLE_AMSDP_ADMIN` / `amsdp_admin` / `AMSDP Admin` | POB-20 |
| D-7.2 | After one full maximum token lifetime, with evidence | POB-25 |
| I-2 | Separate platform and tenant username namespaces | POB-20 |

These rulings do not approve Architecture V1.1. The architecture must be revised to incorporate them and resolve remaining contradictions.

## 6. Other scope decisions carried forward

- MP-04: complete approved administration UI scope reopened and selected on 26 November 2026; implementation reported but not PO accepted.
- MP-26: deferred.
- MP-47: separate browser-based voice-pack upload package; detailed specification and separate implementation authorization required.
- Previously deferred AI and other capabilities remain deferred unless separately approved.
- Product direction is foundation-first and phased. Each implementation phase must be a complete vertical slice with scope, dependencies, acceptance criteria and evidence.

## 7. Required architecture reconciliation

Architecture V1.1 is **not approved**. A revised architecture must:
1. Incorporate approved organisation types and optional hierarchy.
2. Model Receptionist, Floor Assistant and Doctor Assistant distinctly with assignment scopes.
3. Represent effective-dated assignments and history.
4. Reconcile configurable patient self-service with a distinct patient identity/principal model.
5. Reconcile one active role per organisation with multiple concurrent organisation memberships.
6. Correct role/platform naming inconsistencies.
7. Resolve migration/package ordering and `staff_users.organization_id` compatibility contradictions.
8. Specify provisioning idempotency, replay and audit consistency.
9. Correct stale route inventory counts and record their measurement basis.
10. Resolve remaining architecture contradictions and record decision provenance.

## 8. Governance and approval boundaries

This baseline approves the PO decisions above. It does **not**:
- approve Architecture V1.1 or a future V1.2;
- authorize WPA-1 or any implementation work package;
- authorize code changes, tests, DB queries/writes, migrations, seeds or backfills;
- authorize protected frontend changes;
- authorize deployment, restart, publication, commit, push or merge;
- accept MP-04 or any implementation deliverable.

Any standing repository authority remains subject to its exact scope and task-specific gates. Cline must not infer broader authority from this baseline.

## 9. Next documentation deliverable: numbered vertical-slice Task List

After this baseline has been recorded and verified, Cline is authorized to create a separate AMSDP Task List. It must:
- be divided into sequentially numbered phases;
- make each phase a coherent end-to-end vertical slice;
- state objective, user-visible outcome, actors, scope, exclusions, dependencies, acceptance criteria and required evidence;
- distinguish planning, implementation, testing, verification and PO acceptance;
- incorporate this baseline, deferred work and open technical dependencies;
- identify architecture approval and WPA-1 as gates, not authorized work;
- be explicitly marked **PREPARATION / PLANNING ONLY — NOT AUTHORIZED FOR EXECUTION**.

Do not generate the Task List from Architecture V1.1 as though it were approved. Identify required architecture revision and PO approval gates before implementation.

## 10. Approval record

**PO decision:** Approved by the Product Owner on 10 December 2026 by explicit agreement with the decision-reconciliation addendum and its recommendations.

**Authorized:** Record this baseline; after successful recording and verification, create the numbered phased vertical-slice Task List described in §9.

**Not authorized:** Architecture V1.1 approval, WPA-1 execution, implementation, database changes, migrations, deployment, or acceptance of implementation deliverables.
<!-- END VERBATIM BLOCK -->

---

## Part C — Recording and verification record

Part C records **how** Part B was recorded and **what was checked**. It states no decision and grants no permission.

### C.1 Method

1. The source file was read in full and its identity measured (SHA-256, bytes, lines, line endings, BOM) **before**
   anything was written.
2. Part A of this document and the two verbatim markers were written first, as an empty block.
3. The source file's text was then copied into this document **mechanically**, between the markers, by a file-level
   read/write of the source content — **not by retyping**, so no character could be silently normalised, dropped or
   added by hand.
4. The copied region was extracted back out of this document and its SHA-256 and byte count were computed and
   compared with the source file's. Equality of both is the proof of faithful reproduction.
5. The structural completeness of Part B was checked **independently of the hash**, by counting the headings, the
   `POB` items and the list members that the baseline is required to contain (C.6).
6. Only after steps 4 and 5 passed was Part B treated as recorded, and Part C.7 written.

The source file itself was opened read-only for this purpose and was not modified: its SHA-256 after the recording
act is the same as before it (C.7).

### C.2 Why the copy is trustworthy

- The reproduced region is **byte-identical** to the source: same SHA-256, same byte count (C.7).
- The reproduction contains the baseline's own metadata block, its own status vocabulary and its own §1–§10, so it
  is **self-describing**: a reader needs no other file to know what was approved and what was not.
- The wrapper is **delimited and excluded** from the reproduced region by two markers, so the boundary between
  "the Product Owner's words" and "the agent's notice" is visible, greppable and auditable.
- Part B is **never edited in place**. A future correction is a new record appended to `docs/decisions/`; editing
  inside the markers would break the hash evidence above.

### C.3 What was deliberately not done

- No sentence of the baseline was summarised, paraphrased, shortened, reordered or "cleaned up".
- No item was renumbered, merged or split; `POB-01`…`POB-26` and §1–§10 keep their original identifiers.
- No historical decision, supersession or namespace ruling was reopened, extended or reinterpreted (Part B §2, §3).
- No statement in Part A or Part C asserts a product decision, an architecture approval or an authorisation.
- No code, test, database query, migration, seed, deployment, restart, commit or push was performed in this act.
- No other AMSDP document was rewritten. The Docs Index gained a registration row and a revision entry in the same
  task (`.clinerules` §12); nothing else was edited.

### C.4 Evidence level

**RECORDED · VERIFIED (integrity + structural read-back).** The verification proves that the decision content in
Part B is identical to the content the Product Owner supplied, and that it is complete against its own structure.

It does **not**:

- convert the recording into a Product Owner acceptance of anything beyond Part B §10's own approval record;
- create any execution authority (Part A §4, Part B §8);
- approve Architecture V1.1, WPA-1, implementation, database change, deployment or publication;
- accept MP-04 or any implementation deliverable.

### C.5 Residual notes and open items

- **N-1 — filename convention.** The source filename uses **hyphens** (`AMSDP-PO-BASELINE-2026-12-10.md`), not the
  `AMSDP_<Topic>_<Version>.md` underscore convention of `.clinerules` §11. It is the Product Owner's supplied
  artefact and was **not renamed** by this act; it is cited exactly as found. Any rename is a Product Owner decision
  and would require a migration-manifest entry (§11).
- **N-2 — two locations now hold the same baseline.** The supplied file stays at
  `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md`; the decision record is this file at `docs/decisions/`. Both are
  registered. Whether the source file should eventually be retired in favour of this record is **not** decided here,
  and retiring it is not an agent act.
- **N-3 — duplication is deliberate, drift is controlled.** Keeping a second copy is what makes the decision record
  self-contained and hash-verifiable. The control is C.2's last bullet plus C.1 step 4: any future correction
  appends a new record instead of editing this one, and any future verification re-runs the region hash.
- **N-4 — reserved identifiers.** Part B §2 declares `PO-14`, `PO-15`, `PO-16`, `PO-17`, `PO-21`, `PO-23` and
  `PO-25` never allocated. Nothing in this record allocates, reuses or backfills them, and the `POB-nn` namespace
  used by the baseline does not collide with the historical `PO-nn` namespace.

### C.6 Structural checks performed on Part B

| Check | Expected | How it was checked |
|---|---|---|
| Top-level sections §1–§10 | 10, numbered 1…10 | counted `^## <n>.` headings |
| Consolidated decisions `POB-01`…`POB-26` | 26, unique, contiguous 01→26 | counted and de-duplicated `^\*\*POB-nn` items |
| §5 architecture sub-decision table | 8 rulings (`D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2`) | counted table rows |
| §3.1 supersession statements | 4 (MP-04 reopened · MP-26 deferred · 25 Nov record unchanged · MP-47 separate) | counted list members |
| §6 carried-forward scope decisions | 5 | counted list members |
| §7 required architecture reconciliations | 10, numbered 1…10 | counted numbered list members |
| §8 non-authorisation boundaries | 6 prohibitions | counted list members |
| §9 Task List requirements | 7 | counted list members |
| §1 status vocabulary | 5 terms | counted definition items |
| Region hash vs source hash | identical | SHA-256 of both, C.7 |

All ten checks passed (C.7).

### C.7 Measured evidence

| Measurement | Value |
|---|---|
| Source file | `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` |
| Source SHA-256 | `B1322C94A59FC0C7AFAFBC1DDC704B039F1A0FB2657388650CDC29864B07B496` |
| Source size / lines | 14,942 bytes / 174 lines |
| Source encoding | UTF-8, **no BOM**, **LF-only** (0 CRLF) |
| Reproduced region SHA-256 — extracted from this document between the two markers | `B1322C94A59FC0C7AFAFBC1DDC704B039F1A0FB2657388650CDC29864B07B496` — **identical to the source** |
| Reproduced region size | **14,942 bytes** — identical to the source |
| Structural checks (C.6) | **10 / 10 passed** — 10 sections · 26 unique `POB` items `01`→`26` · 8 table rulings · 4 · 5 · 10 · 6 · 7 · 5 list members |
| Line endings / BOM of this record | LF-only, no BOM (uniform across the whole file) |
| Source file unchanged by this act | source SHA-256 re-measured after the recording: `B1322C94A59FC0C7AFAFBC1DDC704B039F1A0FB2657388650CDC29864B07B496` |
| This record's own final SHA-256, byte count and line count | recorded in `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 170** — a file cannot contain its own final hash, so the independent artefact carries it (`.clinerules` §7) |

**Status of this record:** `RECORDED · VERIFIED · NOT ACCEPTED`. It records an already-approved Product Owner
baseline; it does not itself accept, authorise or approve anything (Part A §4, Part B §8).



