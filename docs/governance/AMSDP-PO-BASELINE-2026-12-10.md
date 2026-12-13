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
