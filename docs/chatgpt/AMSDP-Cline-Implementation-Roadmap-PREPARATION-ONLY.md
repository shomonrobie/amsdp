# AMSDP — Cline Implementation Roadmap and Operating Protocol

**Document status:** PREPARATION ONLY — NOT AUTHORIZED FOR EXECUTION  
**Product direction:** Foundation-first, phased releases  
**Owner:** Product Owner (PO)  
**Date:** 10 December 2026  
**Purpose:** Establish the controlled, sequential workflow that Cline must follow after the PO has completed the required approval gates.

---

## 1. Current authorization status

This document is a planning and governance artifact. It is **not a coding prompt** and does not authorize Cline to modify the repository.

Current state:

- The PO selected `approve_after_restore` for the consolidated PO baseline.
- The historical wording for PO-04–06, PO-10–17, PO-21, PO-23 and PO-25 has not yet been recovered from an authoritative AMSDP decision record.
- The PO baseline is therefore **not finally ratified**.
- Architecture V1.1 remains a separate approval gate and must not be treated as approved by the consolidated PO direction.
- WPA-1, the read-only API Route Inventory, must not begin until Architecture V1.1 has been explicitly approved.
- No Cline coding instructions are issued by this document.

**Cline must stop at the current gate.** It may not infer missing PO decisions, start implementation, or treat this roadmap as permission to code.

## 2. Mandatory operating rules for every task

When implementation is eventually authorized, Cline must process this document sequentially:

1. Read this entire document before starting.
2. Read the specific task section from beginning to end.
3. Check the task's prerequisites and authorization status.
4. Perform only the work explicitly allowed by that task.
5. Do not start the next task automatically.
6. At the end of the task, produce a report containing:
   - task identifier and objective;
   - authorization relied upon;
   - files inspected;
   - files changed, if changes were authorized;
   - commands and tests run, with actual results;
   - unresolved issues, assumptions and risks;
   - confirmation that prohibited areas were not changed;
   - recommended next task, without starting it.
7. Re-read this document before beginning the next task.
8. Stop and request PO direction whenever evidence conflicts with this document, a prerequisite is missing, scope would expand, or a protected area may be affected.

A task is complete only when its stated acceptance criteria are evidenced. A task report is not PO acceptance. Only the PO can accept a deliverable or authorize the next gate.

## 3. Standing safety and change-control boundaries

Unless a later, explicit, task-specific PO authorization says otherwise:

- Do not access, query, mutate, migrate, seed, reset, or otherwise change any production database.
- Do not run database writes or migrations in any environment.
- Do not deploy, publish, push, merge, commit, rewrite Git history, or change hosting configuration.
- Do not modify protected frontend files or other protected paths.
- Do not change authentication, authorization, tenant boundaries, RLS, billing, payment integrations, secrets, production configuration, or patient data handling outside an explicitly approved task.
- Do not use real patient data for development or testing.
- Do not invent credentials, provider capabilities, legal requirements, business rules, or PO decisions.
- Do not represent a mock, placeholder, unverified integration, or simulated payment as a live integration.
- Preserve unrelated working-tree changes. Never overwrite or delete work that is not clearly part of the authorized task.
- Do not commit unless the PO explicitly authorizes a specific commit.
- Do not push unless the PO explicitly authorizes a specific push.
- Do not deploy unless the PO explicitly authorizes a specific deployment.

If repository instructions or existing project controls are stricter than this document, follow the stricter rule and report the conflict.

## 4. Product direction to preserve

The product is an appointment and operations SaaS for the Bangladesh doctor–patient–hospital/clinic/diagnostic-centre ecosystem. It must support mobile-first workflows and Bangladesh-localized operation.

The approved direction is foundation-first, with functionality delivered in controlled phases. The intended product scope includes:

- multiple organization types: hospital, clinic, diagnostic centre, and independent doctor/chamber;
- organization, branch/facility, floor and room/chamber hierarchy, with floors/rooms optional where not applicable;
- scoped staff administration and operational roles;
- doctor schedules and appointment booking;
- check-in, serial and queue operations;
- payment status and authorized collection workflows;
- patient intake limited to the approved scope;
- Bangla and English, BDT, Bangladesh time and Bangladesh phone-number handling;
- privacy, security, auditability and tenant isolation;
- SaaS plans and organization administration.

The direction above is not proof that any feature is implemented or that every technical detail has been approved. The authoritative PO decision register and approved architecture control the actual requirements.

## 5. Role and organizational rules already selected in the current PO direction

Preserve these selected policy directions when the relevant requirements are formally ratified and translated into approved architecture:

- Platform Admin is distinct from organization-level administration.
- Organization Admin has organization-wide scope, not platform-wide access.
- Branch/Facility Admin is limited to the assigned branch/facility.
- Receptionists are assigned to a specific branch.
- Floor Assistants are assigned to a branch and floor and manage operational queues for doctors on that floor.
- Doctor Assistants are assigned to a specific doctor at the relevant branch/floor.
- A staff member has only one active operational role at a time.
- Multiple staff members may share the same role.
- Authorized administrators may schedule role/assignment changes for a specified effective date and time.
- At the effective time, the old assignment ends and the new assignment begins; history is retained.
- Staff operational access does not automatically grant access to clinical records.
- Access must be scoped to explicit organization, branch, floor, facility and/or doctor assignments as applicable.

Do not weaken, broaden, or reinterpret these rules without a new PO decision.

## 6. Sequential task register

### TASK 0 — Restore the historical PO decision record

**Status:** BLOCKED — authoritative source required  
**Allowed activity:** Documentation retrieval and read-only comparison only  
**Implementation:** Prohibited

Objective:
- Locate the original authoritative AMSDP PO register, decision transcript, or source record containing the exact wording and disposition of PO-04–06, PO-10–17, PO-21, PO-23 and PO-25.
- Preserve exact wording, options, selected outcome, date/context and any conditions.
- Compare the recovered record against the current consolidated register.
- Identify duplicates, contradictions, superseded entries and any decisions that remain unresolved.

Acceptance evidence:
- Exact source reference for every restored decision.
- Verbatim wording and recorded outcome for each missing ID.
- A reconciliation table showing whether each item is approved, modified, rejected, superseded, unresolved or duplicated.
- No reconstructed wording presented as historical fact.
- Explicit list of any items that cannot be recovered.

Stop condition:
- If the authoritative record cannot be found, stop and ask the PO to provide it. Do not infer or invent the missing decisions.

### TASK 1 — Present the complete PO baseline for final ratification

**Status:** WAITING FOR TASK 0 AND PO REVIEW  
**Allowed activity:** Documentation preparation only  
**Implementation:** Prohibited

Objective:
- Merge the restored historical decisions with the current approved PO direction.
- Produce one canonical PO decision baseline.
- Clearly distinguish policy approval from implementation, verification and release status.
- Identify remaining unresolved or contradictory decisions.

Acceptance evidence:
- Complete PO register with every decision ID accounted for.
- Source/provenance for historical decisions.
- Explicit status and rationale for each item.
- Dependency and contradiction register.
- Deferred/out-of-scope list.
- A concise final ratification summary.

Gate:
- The PO must explicitly approve the completed baseline.
- Silence, prior partial approvals, or this roadmap do not satisfy this gate.

### TASK 2 — Architecture V1.1 approval

**Status:** WAITING FOR FINAL PO BASELINE RATIFICATION  
**Allowed activity before approval:** Review and documentation only  
**Implementation:** Prohibited

Objective:
- Present Architecture V1.1 for a separate, explicit PO approval.
- Demonstrate traceability from ratified PO decisions to architecture.
- Identify architecture assumptions, unresolved technical choices, risks and external dependencies.

Acceptance evidence:
- Architecture document version and change summary.
- PO-to-architecture traceability matrix.
- Tenant, identity, membership, role and scope model.
- Data-flow and trust-boundary descriptions.
- Security, audit, session and revocation approach.
- Integration and deployment assumptions.
- Open technical decisions and risks.

Gate:
- The PO must explicitly approve Architecture V1.1.
- Consolidated PO baseline approval does not automatically approve the architecture.

### TASK 3 — WPA-1 read-only API Route Inventory

**Status:** NOT AUTHORIZED — requires explicit Architecture V1.1 approval  
**Allowed activity:** Static, read-only inspection only  
**Implementation:** Prohibited

Objective:
- Inventory existing API routes and their current behavior without changing code or data.
- Compare the observed route surface with the approved architecture and ratified requirements.
- Identify gaps, duplicates, authorization concerns and unknowns.

Acceptance evidence:
- Route inventory with method, path, handler, authentication requirement, authorization/scope behavior and relevant dependencies where discoverable.
- Evidence references to inspected files.
- Gap and risk register.
- Explicit statement of what could not be determined.
- Confirmation that no source files, databases or runtime configuration were changed.

Gate:
- Submit the WPA-1 report to the PO.
- Do not proceed to implementation until the PO reviews the report and authorizes a specific implementation package.

### TASK 4 — Foundation implementation planning

**Status:** NOT AUTHORIZED  
**Prerequisite:** Tasks 0–3 accepted and a specific implementation package authorized by the PO

Objective:
- Break the approved foundation architecture into small, independently reviewable implementation packages.
- Define dependencies, scope, protected files, acceptance criteria, tests and rollback considerations for each package.
- Keep foundation work separate from later functional releases.

Acceptance evidence:
- Ordered package plan.
- Requirements traceability for each package.
- Explicit in-scope and out-of-scope files/areas.
- Test and verification plan.
- Risks and external dependencies.
- PO authorization recorded for the first package only.

Important:
- Planning approval is not implementation approval.
- Only one implementation package may be active at a time.

### TASK 5 — Foundation implementation packages

**Status:** NOT AUTHORIZED  
**Prerequisite:** Task 4 accepted and one specific package explicitly authorized

Foundation packages may include, only where the approved architecture and package authorization require them:

1. repository and environment baseline controls;
2. tenant and organization foundations;
3. identity, membership and session foundations;
4. scoped role and permission foundations;
5. organization/branch/facility hierarchy;
6. audit and security foundations;
7. foundational API contracts and validation;
8. automated tests and operational observability.

For each package:
- Re-read this document and the package specification.
- Confirm the PO authorization and exact scope.
- Implement only that package.
- Run only authorized tests and checks.
- Report actual results and changed files.
- Stop for PO review and acceptance before the next package.

Do not assume the order or technical design of these packages is final until it is specified in the approved package plan.

### TASK 6 — Phased functional releases

**Status:** NOT AUTHORIZED  
**Prerequisite:** Foundation accepted and each release/package separately authorized

Candidate release sequence, subject to the ratified PO register and approved architecture:

**Release A — Core appointment operations**
- doctor/facility schedules;
- availability and booking;
- double-booking protection;
- appointment lifecycle and policy controls.

**Release B — Front-desk and queue operations**
- check-in;
- serial assignment;
- queue status and authorized queue controls;
- receptionist, floor assistant and doctor assistant workflows.

**Release C — Payment operations**
- payment status;
- cash-at-facility workflows;
- receipts and reconciliation;
- online payment integrations only after provider capability, contracts and end-to-end verification are established.

**Release D — Patient intake and communications**
- minimum necessary intake;
- consent and guardian handling where approved;
- booking confirmations and reminders;
- approved Bangladesh messaging providers and privacy controls.

**Release E — SaaS administration and commercial operations**
- plans and limits;
- organization administration;
- reporting, exports and support workflows;
- suspension and retention behavior.

These are planning groupings, not a final release commitment. The PO may reorder or split releases through explicit decisions.

### TASK 7 — Verification, release readiness and deployment

**Status:** NOT AUTHORIZED  
**Prerequisite:** A specific release candidate and explicit PO authorization for the verification scope

Objective:
- Verify each release against its acceptance criteria.
- Separate static review, automated testing, manual testing, integration testing, security review, deployment and post-deployment verification.
- Record limitations and residual risks.

Acceptance evidence:
- Test plan and actual results.
- Defect register and disposition.
- Security and access-control verification appropriate to the release.
- Integration evidence from real provider environments where applicable.
- Backup/recovery and operational readiness evidence where applicable.
- Release notes and rollback plan.
- Explicit PO acceptance.

No deployment, production data access, production migration or external publication is authorized by this roadmap.

## 7. Bangladesh-specific validation requirements

Before production use involving real patient data or payments, the project must obtain and document appropriate validation for:

- applicable Bangladesh privacy, health, consumer, electronic transaction and record-retention requirements;
- payment gateway and MFS provider eligibility, API behavior, settlement and refund processes;
- SMS and WhatsApp provider requirements and message privacy;
- hosting, data location, backup and disaster recovery;
- operational workflows at representative hospitals, clinics, diagnostic centres and independent chambers.

Do not assume HIPAA is the governing Bangladesh legal framework. Do not claim legal compliance without qualified review and evidence.

## 8. MVP exclusions and deferred capabilities

Unless the final PO register explicitly changes them, keep the following outside the initial foundation/MVP scope:

- NID OCR and automated identity extraction;
- insurance verification and complex insurance claims;
- full EHR/HMS functionality;
- advanced clinical history and clinical decision support;
- vitals collection and clinical record expansion;
- patient document storage;
- AI clinical diagnosis or treatment decisions;
- advanced analytics;
- offline booking and synchronization;
- AMSDP stored-value wallet or custody of patient funds;
- PMS/EHR integrations until separately specified and approved.

A deferred feature must not be quietly introduced as a dependency or partial implementation.

## 9. Required report format after every task

Every Cline task report must use these headings:

1. **Task and status**
2. **Authorization and prerequisites**
3. **Scope performed**
4. **Files inspected**
5. **Files changed** (or “None”)
6. **Commands and checks**
7. **Test results**
8. **Acceptance criteria evidence**
9. **Risks, assumptions and unresolved items**
10. **Out-of-scope actions explicitly not performed**
11. **Recommended next task**
12. **Stop/approval request**

Use precise status labels:
- NOT STARTED
- IN PROGRESS
- BLOCKED
- COMPLETED — AWAITING PO REVIEW
- PO ACCEPTED

Never label a task “PO ACCEPTED” yourself.

## 10. Current stop instruction

**STOP HERE.**

The immediate next action is to restore the missing historical PO decision wording from an authoritative AMSDP source and then present the complete baseline for final PO ratification.

Until that occurs:
- do not start WPA-1;
- do not treat Architecture V1.1 as approved;
- do not create implementation prompts;
- do not write or modify application code;
- do not modify databases, migrations, configuration or production systems;
- do not begin any implementation package.

This document is a controlled roadmap for future work. It is not authorization to execute any task beyond read-only retrieval and reconciliation explicitly allowed under Task 0.
