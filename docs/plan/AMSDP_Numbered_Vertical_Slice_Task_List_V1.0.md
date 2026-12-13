# AMSDP — Numbered Vertical-Slice Task List V1.0

> ## PREPARATION / PLANNING ONLY — NOT AUTHORIZED FOR EXECUTION
>
> **Every phase in this document is `PLANNED`. None is authorised, scheduled, resourced, allocated or started.**
> This document confers **no** execution authority on any agent or person, and it is not a work-package register.
> Listing a phase, a task or a capability here is **not** an authorisation, a commitment, a sprint plan or a promise.
> The gates in **§4** must each be passed, separately, before the work they gate may begin.

| Field | Value |
|---|---|
| Document ID | `AMSDP-TASKLIST-VERTICAL-SLICE-2026-12-10` |
| Version | 1.0 |
| Date | 10 December 2026 |
| Prepared by | Cline (agent) — documentation and planning only |
| Authority to prepare it | Part B §9 of `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, which authorises a Task List **after** that baseline is recorded and verified (record §C.7) |
| Decision source of record | the same record, **Part B** (`POB-01`…`POB-26`, §5 rulings, §7 reconciliations, §8 boundaries) |
| Status of this document | **PREPARATION / PLANNING ONLY — NOT AUTHORIZED FOR EXECUTION** |
| Architecture V1.1 | **REVISED — AWAITING SEPARATE PO APPROVAL** (not approved; see §2.3) |
| Implementation | **NOT AUTHORIZED** |
| Product Owner | approvals required at every gate in §4; this document approves nothing itself |

---

## §1 Purpose, and the authority this document does and does not have

**1.1 Purpose.** This is the numbered, phased, vertical-slice Task List required by the baseline's §9. It converts the
approved decision baseline into an ordered set of complete end-to-end slices — each one a coherent unit a user could
see, use and accept — so that work *could* be scheduled once, and only once, the gates in §4 are passed.

**1.2 What it is.** A planning artefact: sequence, scope boundaries, dependencies, acceptance criteria, required
evidence, gate dependencies and status. It is written so that a later execution decision has something concrete to
approve, reject or amend.

**1.3 What it is not.** It is **not**:

- an authorisation to implement, test, migrate, seed, deploy, restart or publish anything;
- a claim that any phase, task or capability is approved, in MVP, funded, assigned or started;
- a work package, a sprint plan, an estimate of effort or a delivery commitment;
- a substitute for **Architecture V1.1 approval**, which does not exist (baseline §7, §8);
- an acceptance of MP-04 or of any other implementation deliverable (baseline §3.1, §6);
- a reinterpretation of any `POB-nn` item, or of any historical `PO-nn` decision.

**1.4 The two gates that stand in front of every phase.** Architecture V1.1 is **not approved**, and `WPA-1` is **not
authorised**. Neither may be treated as though it were. §4.2 and §4.3 state exactly what each one is and is not.

**1.5 Where implementation authority would come from.** It would come from a separate, explicit Product Owner
instruction naming a package and its scope, given after the architecture gate. Nothing in this document pre-empts,
accelerates or presumes that instruction.

---

## §2 Sources and precedence

**2.1 Read in this order.** (1) `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` Part B — the
approved decision baseline, whose 26 decisions are the requirements source for every phase below; (2) `.clinerules`
§1–§15 — the standing governance, environment, publication and deployment rules, including the fail-closed access
rules of §3 and the database safeguards of §13.5; (3) `docs/governance/AMSDP_Docs_Index_V1.0.md` — the document map;
(4) this Task List; (5) the milestone and work-package implementation reports, as evidence of what exists today.

**2.2 Precedence.** If this Task List conflicts with the baseline, the baseline governs and this document is the
defect to correct. If it conflicts with `.clinerules`, `.clinerules` governs. This document never overrides an approved
business rule, an owner decision or a governance gate.

**2.3 Architecture V1.1 — precisely what its status is.** The architecture document
(`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md`, Revision 2) records
the eight rulings `D-1`…`D-8` and is marked **REVISED — AWAITING SEPARATE PO APPROVAL**. The Product Owner's approval
of eight *individual rulings* (baseline §5) is **not** approval of that architecture, and the baseline requires a
**further revision** incorporating them plus ten named reconciliations (baseline §7 items 1–10) before approval is
even possible. This Task List was therefore **not** generated from Architecture V1.1 as though it were approved: every
phase names explicitly the architectural question it depends on, and no phase treats an architecture design as a
settled contract.

**2.4 `WPA-1` — read-only, and not authorised.** `WPA-1` is the read-only API route inventory: for each route, the
capability it requires and the server-derived source of the tenant context. It changes no behaviour. It **cannot
begin** until the Product Owner approves the reconciled architecture **and** separately authorises `WPA-1`. It appears
in this Task List only as a **gate** (§4.3), never as work in progress.

---

## §3 How to read this Task List

**3.1 Numbering.** Phases are numbered **`VS-01` … `VS-16`** ("vertical slice"). Numbers are sequential, unique and
stable: a new phase takes the next free number, and a withdrawn phase's number is retired, never reused. Tasks inside a
phase are numbered `VS-nn.T1`, `VS-nn.T2`, … for reference only — they are not work packages and carry no authority.

**3.2 One phase = one vertical slice.** Each phase is sized so that a user-visible outcome exists at its end without
depending on a later phase to become meaningful. A phase that could only be demonstrated after a later one is not a
slice and would be re-cut.

**3.3 The 13-point phase format.** Every phase states the same thirteen points, in this order, so that no phase can
silently omit its security, data, frontend, evidence or gate obligations:

| Point | Name | What it must state |
|---|---|---|
| **P1** | Objective | the single capability the slice delivers, in one sentence |
| **P2** | User-visible outcome | what an actor can actually do at the end that they could not do before |
| **P3** | Actors | every role/principal in scope, named per baseline `POB-05` |
| **P4** | Scope (in) | the behaviour included, itemised |
| **P5** | Exclusions (out) | what is deliberately *not* in this phase, and where it lives instead |
| **P6** | Dependencies | prior phases, gates (§4) and open technical questions |
| **P7** | Acceptance criteria | measurable, pass/fail-checkable statements — never "works well" |
| **P8** | Required evidence | the artefacts that would prove the criteria (per `.clinerules` §7) |
| **P9** | Security, tenancy and audit | fail-closed rules, `404` semantics, server-derived tenant, denial auditing |
| **P10** | Data and schema implications | model changes and the migration gate that would be required |
| **P11** | Frontend, localisation and mobile | surfaces, Bangla/English, mobile-first, accessibility |
| **P12** | Approval gates | every gate from §4 that must be passed for this phase, by ID |
| **P13** | Status | always `PLANNED — NOT AUTHORIZED` until a separate PO instruction says otherwise |

**3.4 Status vocabulary.** `PLANNED` (no authorisation), `GATED` (waiting on a §4 gate), `AUTHORISED` (a separate PO
instruction exists — none does at the time of writing), `IMPLEMENTED`, `TESTED`, `VERIFIED`, `ACCEPTED`. The last four
mean exactly what `.clinerules` §7 says; a green suite is not verification and a report is not acceptance.

**3.5 Evidence levels in this document.** Every phase below is at `PLANNED` only. This document contains **no**
`IMPLEMENTED`, `TESTED`, `VERIFIED` or `ACCEPTED` claim for any phase. Where it mentions something that already exists
in the tree (an existing queue, an existing audit helper), that is a *starting point*, not evidence that the phase is
satisfied.

**3.6 What "vertical" costs.** Slicing vertically means some phases need a small amount of shared infrastructure that a
horizontal plan would have built once at the start. §5.2 records, honestly, the four pieces that will be touched by
more than one phase — identity/tenant context, audit, the contact/notification adapter and the authorisation matrix —
and states that duplication between phases must not become two implementations of the same rule.

---

## §4 Authorisation gates

Every phase names the gates it needs. A gate passes **only** on a separate, explicit Product Owner act for **that**
act; approval for one act is never approval for the next (`.clinerules` §13.5, §15.3).

### §4.1 The gate register

| ID | Gate | Passes only when | Standing or per-act |
|---|---|---|---|
| **GATE-ARC** | Architecture approval | the Product Owner approves a **further-revised** architecture that incorporates the eight §5 rulings and performs the ten §7 reconciliations of the baseline | per-act |
| **GATE-WPA1** | `WPA-1` authorisation | the PO separately authorises the read-only route inventory, after GATE-ARC | per-act |
| **GATE-IMPL** | Implementation authorisation | the PO authorises a named phase/package and its scope | per-act, per phase |
| **GATE-TESTDB** | Isolated test database | a dedicated, least-privilege test database exists and is approved, so destructive DB-backed tests never run against `amsdp` | per-act (`B-1`) |
| **GATE-MIG** | Migration approval | a named, forward-only, idempotent Alembic migration is approved before it is applied | per-act, per migration |
| **GATE-SEED** | Seed / backfill approval | the named seed or backfill is approved, with its target rows and its reversal position stated | per-act (`B-5`) |
| **GATE-BIZDATA** | Business-record change | any change to live/demo organisation, branch, staff, doctor, patient, appointment or queue records outside ordinary application behaviour | per-act |
| **GATE-PROTECTED-FE** | Protected frontend files | the owner authorises the change to owner-authored work in flight (`AppShell.js`, `pages/login.js`, and any other file the owner declares) | per-act (`B-3`, `B-4`) |
| **GATE-CRED** | Credentials and configuration | a `.env`, credential, key or provider-secret change is approved — secrets never quoted, never committed | per-act |
| **GATE-MSG** | Messaging channel | an e-mail and/or SMS channel and its provider are selected and configured | per-act (`B-2`) |
| **GATE-PAY** | Payment channel | a payment provider, its regulatory position and its credentials are approved | per-act |
| **GATE-PUB** | Publication | work is complete, tested and reviewed; `.clinerules` §14 authorises stage/commit/push with the §14.2 safeguards | **standing** (§14) |
| **GATE-DEPLOY** | Routine deployment | tested **and published** work is deployed per `.clinerules` §15.4 safeguards A–F | **standing** (§15) |
| **GATE-PO-ACCEPT** | Acceptance | the Product Owner signs the phase deliverable | per-act, per phase |

### §4.2 What every phase inherits without exception

Fail-closed authorisation with the tenant derived from the token only; non-disclosing `404` for cross-tenant and
cross-branch access; append-only audit with denials recorded; the tenant key `organization_id` and no second tenant
column; no schema change without GATE-MIG; no destructive test against `amsdp` without GATE-TESTDB; no secret in a
report, log, commit or reply.

### §4.3 The gates nobody may skip

`GATE-ARC` precedes everything. `GATE-WPA1` precedes any handler change, because an unscoped route cannot be authorised
by a route that has not been inventoried. `GATE-TESTDB` precedes any claim of `TESTED` or `VERIFIED` for
database-backed behaviour. Without them a phase may be *described* — as it is here — but not *started*.

---

## §5 Phase index and sequencing

### §5.1 Index

The "MVP inclusion" column is a **planning view only**. It is not a scope decision: MVP scope is governed by
`docs/product/AMSDP_MVP_SCOPE_V1.0.md` and by Product Owner decisions, not by this document. `CORE` means the slice is
plainly needed for *any* usable multi-tenant product; `OPEN` means inclusion is genuinely undecided and needs a
Product Owner ruling before the phase could be authorised.

| Phase | Slice (one line) | Gates | MVP inclusion |
|---|---|---|---|
| **VS-01** | Identity, tenant context, authorisation matrix and denial audit foundation | ARC, WPA1, TESTDB, MIG | CORE |
| **VS-02** | Organisation profile, organisation types, branches/facilities, optional floors and rooms | ARC, MIG, BIZDATA | CORE |
| **VS-03** | Self-service organisation onboarding with idempotent, replay-safe provisioning | ARC, MIG, BIZDATA | CORE |
| **VS-04** | Staff creation, invitations, memberships, scoped and effective-dated roles with history | ARC, MIG, MSG (for invites) | CORE |
| **VS-05** | Operational role surfaces: receptionist (branch-scoped), floor assistant, doctor assistant | ARC, MIG | CORE |
| **VS-06** | Doctor profile, BMDC proofing and doctor-to-facility/branch/floor/room association | ARC, MIG, MSG, CRED | CORE |
| **VS-07** | Doctor availability, schedules, slots and double-booking prevention | ARC, MIG | CORE |
| **VS-08** | Patient registration and the configurable patient-account setting | ARC, MIG | CORE |
| **VS-09** | Patient self-service discovery and booking (setting on, contact verified) | ARC, MIG, MSG, CRED | OPEN |
| **VS-10** | Reception and assistant appointment operations: check-in, serial/queue, cancel, reschedule, no-show | ARC, MIG | CORE |
| **VS-11** | Tenant administration, platform administration and operational reporting | ARC, MIG, BIZDATA | CORE |
| **VS-12** | Provider-independent contact verification and notification adapter | ARC, MSG, CRED | OPEN |
| **VS-13** | Payments and Bangladesh payment methods | ARC, MIG, PAY, CRED | OPEN |
| **VS-14** | Bangla/English localisation, mobile-first behaviour and accessibility across the slices | ARC, PROTECTED-FE | CORE |
| **VS-15** | Security hardening, tenant-isolation verification and operational readiness | ARC, WPA1, TESTDB | CORE |
| **VS-16** | Release, deployment, monitoring, rollback and Product Owner acceptance | PUB, DEPLOY, PO-ACCEPT | CORE |

### §5.2 The four pieces more than one phase touches

Vertical slicing does not remove shared foundations; it only decides *when* each one is first needed. These four are
first built in the phase shown and then **extended, never re-implemented**:

1. **Identity, tenant context and the authorisation matrix** — built in VS-01, extended in VS-05, VS-11, VS-15.
2. **Audit and denial recording** — existing helper (`backend/common/audit.py`) reused from VS-01 onward; every later
   phase must record its denials rather than add a second audit path.
3. **Contact verification / notification adapter** — its interface is declared in VS-04 (needed by invitations),
   implemented in VS-12, and reused by VS-06, VS-08 and VS-09. Until GATE-MSG passes, invitations must fail loudly and
   visibly, never silently succeed.
4. **Role/principal resolution for the patient principal** — introduced in VS-08 and reused by VS-09. It depends on the
   architectural reconciliation required by baseline §7 (patients are presently *not* principals in the IAM design),
   so VS-08 cannot be authorised on the current architecture.

### §5.3 Sequence and dependency map

```
VS-01 ──┬─► VS-02 ──► VS-03 ──┬─► VS-04 ──┬─► VS-05 ──► VS-10 ──┐
        │                     │           └─► VS-06 ──► VS-07 ──┤
        │                     └───────────────────────────────► │
        ├─► VS-08 ──► VS-09 ──────────────────────────────────► │
        ├─► VS-12 (adapter, callable from VS-04/06/08/09) ─────► │
        └─► VS-11 ───────────────────────────────────────────► ┴─► VS-14 ──► VS-15 ──► VS-16
                                                                     VS-13 (parallel, gated)
```

Reading it plainly: nothing starts before VS-01; VS-02 and VS-03 are strictly ordered; VS-04 is the hinge for every
role-based slice; VS-07 depends on VS-06 because a slot belongs to a doctor at a branch; VS-10 depends on VS-05 and
VS-07; VS-14 sweeps the slices that exist before the hardening and release phases.

### §5.4 Assumptions that could change this order

1. **Architecture approval changes the model.** If the reconciled architecture (GATE-ARC) alters the principal model,
   role scoping or the branch/floor/room hierarchy, VS-01, VS-04 and VS-08 are re-cut before any authorisation.
2. **An approved isolated test database changes what can be proved.** Without GATE-TESTDB, database-backed phases can
   be implemented but not claimed `TESTED`/`VERIFIED`.
3. **A messaging or payment provider changes VS-12 and VS-13 from "adapter only" to "delivered".** Until then both
   phases stop at the adapter boundary and must leave the capability visibly disabled.
4. **Owner work in flight on the shell and login page** changes VS-01 and VS-14 sequencing: those files cannot be
   edited without GATE-PROTECTED-FE.

---

## §6 The phases

> **Every phase below is `PLANNED — NOT AUTHORIZED`.** The thirteen points are the format defined in §3.3. Nothing here
> is a work package, and no phase may be started while the gates it names are unmet.

### VS-01 — Identity, tenant context, authorisation matrix and denial-audit foundation

**P1 Objective.** Every authenticated request is resolved to exactly one tenant context, authorised against an explicit
capability, and audited — with the platform identity plane kept strictly separate from the tenant plane.

**P2 User-visible outcome.** A staff member signs in, sees only their own organisation's data, switches organisation
without carrying permissions across (`POB-16`), and is returned to sign-in when the session expires (`POB-24`) — instead
of being shown an empty, foreign or half-authorised screen.

**P3 Actors.** Staff users of every operational role; `AMSDP Admin` on the platform plane (`ROLE_AMSDP_ADMIN`, `POB-07`);
a read-only audit reader.

**P4 Scope (in).**
- Tenant context derived from the authenticated token only — never from body, query or header.
- A capability→route matrix in which every in-scope handler declares one capability and one tenant source (inventory
  supplied by GATE-WPA1, not guessed).
- Fail-closed denial with a non-disclosing `404`, and every denial **recorded** rather than swallowed.
- Session expiry forcing re-login (`POB-24`); individual session revocation where the revised architecture specifies it.
- Organisation switching that re-derives context and discards the previous organisation's capabilities (`POB-16`).
- Platform/tenant plane separation enforced at the token boundary, not in the UI.
- Global tenant-username uniqueness (`POB-22`) **verified by constraint and a concurrency test**, not by a UI check.
- `AMSDP Admin` naming (`POB-07`) introduced as an **additive alias** only.

**P5 Exclusions (out).** Onboarding (VS-03); role-assignment semantics (VS-04); the patient principal (VS-08); the
`R-2` role-value move and `R-3` legacy-alias removal, which are **business-data acts** under GATE-BIZDATA; refresh-token
rotation, which is not introduced by this phase.

**P6 Dependencies.** GATE-ARC, GATE-WPA1, GATE-TESTDB, GATE-MIG. Starting points that already exist in the tree: the
permission helper (`backend/common/permissions.py`), the audit helper (`backend/common/audit.py`) and the existing JWT
path. Their existence is a start, not evidence.

**P7 Acceptance criteria (measurable).**
1. For every in-scope route the matrix names exactly one capability and one server-derived tenant source; the count of
   routes lacking either is **0**.
2. A request for another organisation's or branch's object returns **`404`**, and a matching denial audit row exists.
3. A forged `organization_id`/`branch_id` in body, query or header never widens the principal's scope — one negative
   test per route class.
4. No capability from organisation A survives a switch to organisation B.
5. An expired session forces re-login; a revoked session's token is rejected on the next request.
6. A platform-plane grant confers no tenant capability implicitly, and vice versa.
7. Two organisations cannot hold the same tenant username, proved against the constraint including a concurrent insert.

**P8 Required evidence.** The route inventory table; matrix test output; denial-audit rows read back from the database;
the negative-test list with results; an expiry/revocation transcript; the constraint concurrency test output. Until
GATE-TESTDB passes, DB-backed items stay `UNEXECUTED`, never "passing".

**P9 Security, tenancy and audit.** Fail-closed; `404` not `403`; denials audited; no token or secret in any log;
`organization_id` is the single tenant key and no second tenant column is introduced.

**P10 Data and schema.** Session/revocation storage and the tenant-username uniqueness index, if absent. Each change is
a forward-only, idempotent migration under GATE-MIG.

**P11 Frontend, localisation, mobile.** Expiry→re-login recovery; an organisation context indicator; navigation that
*mirrors* server capabilities while never being the authority; Bangla and English strings; mobile-first. Any edit to
`AppShell.js` or `pages/login.js` needs GATE-PROTECTED-FE.

**P12 Approval gates.** `GATE-ARC`, `GATE-WPA1`, `GATE-IMPL`, `GATE-TESTDB`, `GATE-MIG`, `GATE-PROTECTED-FE`
(conditional), `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-02 — Organisation profile, organisation types and the facility hierarchy

**P1 Objective.** An organisation carries a type and an optional facility hierarchy that an administrator can manage
without being forced to populate levels the organisation does not use.

**P2 User-visible outcome.** An Org Admin creates or edits the organisation, picks its type (`POB-01`: hospital, clinic,
diagnostic centre, independent doctor, chamber), adds branches/facilities, and optionally floors and rooms — and an
independent doctor's chamber works fully with none of them (`POB-02`).

**P3 Actors.** Org Admin; Branch Admin (own branch only); `AMSDP Admin` for platform-level read and support only.

**P4 Scope (in).** Organisation type stored as data and validated against the approved set; branch/facility create, edit
and **deactivate — never delete**; floors and rooms optional at every level, and validation must permit their absence;
per-organisation settings storage reused for toggles that *later* phases activate — stored here, activated later, never
silently switched on; branch code unique within an organisation.

**P5 Exclusions (out).** Room-level scheduling semantics (VS-07); the patient-account toggle's behaviour (VS-08);
organisation deletion, which does not exist — retirement is deactivation under GATE-BIZDATA; the stray Uttara branch is
**not** retired by this phase.

**P6 Dependencies.** VS-01; GATE-MIG for any new table or column; GATE-BIZDATA for live/demo structural changes.

**P7 Acceptance criteria.** 1. Every approved organisation type is creatable and visibly distinct in the UI. 2. A
chamber/independent-doctor organisation is created and used with **zero floors and zero rooms**. 3. Cross-tenant and
cross-branch writes return `404` and are audited. 4. Deactivating a branch removes it from new-work selectors while
existing appointments, staff and history stay intact — record counts verified unchanged. 5. A duplicate branch code
within an organisation is a deterministic, client-visible conflict, not a `500`.

**P8 Required evidence.** Type-matrix results; the zero-floor walkthrough; before/after counts around deactivation;
conflict-test output; the audit rows for structural changes.

**P9 Security, tenancy and audit.** Server-derived scope; Branch Admin confined to the branch claim; every structural
change audited; no soft-delete that hides data from its own history.

**P10 Data and schema.** Organisation type; hierarchy nodes; optional floors and rooms; forward-only, idempotent
migration; existing branch rows preserved, never rewritten.

**P11 Frontend, localisation, mobile.** Admin forms mobile-first and keyboard-usable; Bangla and English on every label;
location fields clearly optional.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-BIZDATA`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-03 — Self-service organisation onboarding with idempotent, replay-safe provisioning

**P1 Objective.** A prospective organisation requests an account and receives a provisioned organisation with its first
Org Admin **exactly once**, even when the requester retries over an unreliable connection.

**P2 User-visible outcome.** A requester submits the onboarding form, retries after a timeout, and gets **one**
organisation — not two — with themselves as Org Admin and able to sign in (`POB-17`).

**P3 Actors.** Unauthenticated requester; the first Org Admin; `AMSDP Admin` for platform oversight.

**P4 Scope (in).** Request→provision of organisation, type, first Org Admin membership and an initial branch when one is
given; idempotency-key semantics — same key with the same payload returns the original result, same key with a
different payload returns `409` (`POB-17`); creation, membership and audit committed as one outcome or not at all; the
one-managed-organisation rule for org admins (`POB-21`) enforced by constraint, not by a UI check; replay after an
uncertain network outcome is safe; concurrency-safe duplicate detection.

**P5 Exclusions (out).** The platform admin console (VS-11); subscription and billing (VS-13); e-mail/SMS verification
of the requester, which is **not faked** while GATE-MSG is unpassed (`B-2`); staff invitations (VS-04).

**P6 Dependencies.** VS-01, VS-02; GATE-MIG; GATE-TESTDB for the concurrency proof; GATE-ARC for the principal model.

**P7 Acceptance criteria.** 1. Replaying the same request returns the original result and creates nothing new
(organisation count unchanged). 2. The same key with a different payload returns `409` and creates nothing. 3. Twenty
concurrent identical submissions produce exactly one organisation and one membership. 4. A failure mid-provision leaves
**no ownerless tenant** — proved by fault injection. 5. Every provisioning outcome, including a rejected duplicate, is
audited exactly once.

**P8 Required evidence.** Counts before and after replay; the `409` transcript; concurrency test output; fault-injection
result; the audit rows.

**P9 Security, tenancy and audit.** The requester cannot attach the request to an existing organisation; the new Org
Admin's scope derives from the new organisation only; differing responses must not reveal whether a username or
organisation already exists.

**P10 Data and schema.** An idempotency record (key, payload hash, outcome reference); organisation + membership +
first-branch creation; a partial unique index for the managed-organisation rule. All under GATE-MIG.

**P11 Frontend, localisation, mobile.** Mobile-first onboarding form; Bangla and English; explicit retry-safe progress
feedback; no "success" screen before the server confirms.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-TESTDB`, `GATE-BIZDATA`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-04 — Staff, invitations, memberships and effective-dated scoped roles with history

**P1 Objective.** Staff can be added to an organisation, given exactly one active operational role inside a defined
scope, and have that role change on a stated effective date — with every prior assignment retained and readable.

**P2 User-visible outcome.** An Org Admin invites a receptionist for branch X, schedules her to become a floor assistant
from a stated instant, and can afterwards show exactly who held which role, where, from when and until when
(`POB-09`–`POB-12`, `POB-18`, `POB-21`, `POB-23`).

**P3 Actors.** Org Admin; Branch Admin (own branch); the invited staff member; `AMSDP Admin` for platform oversight only.

**P4 Scope (in).** Staff creation and invitation; the user↔organisation membership; **one active operational role per
person per organisation**, enforced by constraint (`POB-09`); effective-dated changes that activate at their stated
instant and **never early** (`POB-10`), where "scheduled" is visibly different from "active"; several staff may hold the
same role (`POB-11`); assignment records with retained history (`POB-12`), history being append-only and corrections
written as new rows; scoped roles — organisation-wide, branch, and doctor+floor — resolved server-side (`POB-18`);
mobile optional for staff while contact verification is available (`POB-23`); the managed-organisation classification
visible to the platform plane and not editable from the tenant plane (`POB-21`); an explicit organisation-context
message when a person belongs to more than one organisation (`POB-16`).

**P5 Exclusions (out).** Invitation *delivery* (the channel is VS-12; until GATE-MSG passes, invitation sending must
surface an explicit "channel unavailable" failure, never a fabricated success); the operational permission semantics of
receptionist, floor assistant and doctor assistant (VS-05); BMDC proofing (VS-06); patient accounts (VS-08).

**P6 Dependencies.** VS-01, VS-03; GATE-MIG; GATE-MSG for delivery; GATE-TESTDB for constraint and history proofs;
GATE-ARC for the principal and scoping model.

**P7 Acceptance criteria.** 1. A second active operational role for the same person in the same organisation is rejected
deterministically, proved at constraint level **including a concurrent attempt**. 2. A scheduled assignment is inactive
at *t−1s* and active at *t*. 3. After a change, the previous assignment rows are readable **and unmodified** — row count
and per-row values compared before and after. 4. A branch-scoped role cannot read or write another branch: `404` plus a
denial audit row. 5. A staff member without a mobile number can be created and can operate whenever verification is
available. 6. Two staff hold the same role simultaneously without a false uniqueness error. 7. A person in two
organisations is shown the active organisation explicitly, and cannot act in the other by accident.

**P8 Required evidence.** Constraint and concurrency test output; the *t−1s* / instant test; history comparison
before/after; branch negative-test results; the audit rows; the "channel unavailable" transcript.

**P9 Security, tenancy and audit.** Scope always server-derived; a tenant cannot flip its own managed classification;
denials audited; invitation tokens single-use, expiring, and never written to any log.

**P10 Data and schema.** Membership; assignment with effective window and status; history retention; a partial unique
index for the one-active-operational-role rule. Forward-only, idempotent migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Staff screens mobile-first; Bangla and English role labels; an effective-date
picker that states the timezone it means (`Asia/Dhaka`); keyboard and screen-reader usable.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-MSG`, `GATE-TESTDB`, `GATE-PROTECTED-FE`
(conditional), `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-05 — Operational role surfaces: receptionist (optional, branch-scoped), floor assistant, doctor assistant

**P1 Objective.** The three supporting operational roles exist with distinct, server-enforced boundaries, and none of
them acquires clinical access by accident.

**P2 User-visible outcome.** An organisation enables or disables reception and limits a receptionist to one branch; a
floor assistant works with the doctors on their own floor; a doctor assistant works only for their own doctor at their
own branch — and each sees only their own work (`POB-03`, `POB-04`, `POB-08`, `POB-18`).

**P3 Actors.** Receptionist (optional, branch-scoped); Floor Assistant (branch + floor); Doctor Assistant (doctor +
branch + floor); the Org Admin or Branch Admin who assigns them; the Doctor who is the subject of an assignment.

**P4 Scope (in).** Reception as an **optional** role per organisation (`POB-08`), limited to its assigned branch or
branches; floor assistant bound to branch + floor, working with the doctors on that floor; doctor assistant bound to a
doctor + branch + floor and acting only for that doctor; each role's permitted actions enumerated as **capabilities**,
not as hidden buttons; **no clinical-record capability for any of the three** (`POB-08` boundary); reassignment and
deactivation carried by the VS-04 assignment model with history retained.

**P5 Exclusions (out).** The appointment and queue transitions themselves — check-in, serial, queue progression — which
are VS-10; roster and shift planning, which is not approved and is out of scope; clinical notes and prescriptions, which
are out of scope pending separate approval; patient accounts (VS-08).

**P6 Dependencies.** VS-04 (assignments and scoping), VS-01 (capability matrix); GATE-MIG if permission rows change;
GATE-ARC for the scoping model.

**P7 Acceptance criteria.** 1. With reception disabled for an organisation, the receptionist capability is refused
server-side for that organisation and the UI does not offer it. 2. A branch-scoped receptionist cannot act on another
branch: `404` plus a denial audit row. 3. A floor assistant's result sets contain only doctors on their floor — checked
as a *set*, not as a UI condition. 4. A doctor assistant cannot act for any other doctor: one negative test per action.
5. None of the three can insert or read a clinical record; the attempt is denied **and audited**. 6. Reassigning any of
them leaves the prior assignment readable in history.

**P8 Required evidence.** The capability matrix per role; result-set scoping output; negative-test results with their
audit rows; the disabled-role transcript.

**P9 Security, tenancy and audit.** Boundaries enforced on the server; a hidden element is never treated as a control;
scope from the token only; every denial recorded.

**P10 Data and schema.** Capability/permission rows for the three roles if absent; no second tenant column; migration
under GATE-MIG.

**P11 Frontend, localisation, mobile.** One landing surface per role, mobile-first because these users are phone-first;
Bangla and English; large unambiguous targets; readable serials and tokens.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG` (conditional), `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-06 — Doctor profile, BMDC proofing and doctor-to-facility/branch/floor/room association

**P1 Objective.** A doctor exists as a verifiable professional with a recorded BMDC number, explicitly associated with
the facilities, branches, floors and rooms where they practise.

**P2 User-visible outcome.** An Org Admin adds a doctor, records the BMDC number, submits it for verification, and
associates the doctor with branches, floors and rooms; a doctor practising at two branches appears scoped to each
(`POB-15`, `POB-18`, `POB-02`).

**P3 Actors.** Doctor; Org Admin; Branch Admin; the verification operator; the patient only indirectly and later.

**P4 Scope (in).** Doctor profile; BMDC number capture with format validation; verification through the
provider-independent adapter with explicit states (unverified, pending, verified, rejected); **proofing required for
doctors only**, never imposed on other staff (`POB-15`); associations to facility/branch and, where used, floor and room;
multi-branch doctors with per-branch scoping of schedule, queue and token; doctor-directory visibility restricted by the
approved setting, defaulting to the narrowest option; profile fields limited to what the Product Owner approved.

**P5 Exclusions (out).** Schedules and slots (VS-07); fees and payments (VS-13); clinical records and prescriptions,
which are out of scope pending separate approval; automated registry integration, which is **not promised** — only the
adapter boundary is built, and any live registry call needs GATE-CRED and a provider decision.

**P6 Dependencies.** VS-04 (the doctor's role and scope), VS-12 (verification adapter), GATE-CRED for any registry
credential, GATE-ARC.

**P7 Acceptance criteria.** 1. A doctor whose BMDC is not verified is never presented as verified; the state shown is
truthful. 2. A malformed BMDC number produces a deterministic validation error; a duplicate within an organisation
produces a conflict, and the **cross-organisation** duplicate policy is carried as a named open item, not invented here.
3. A doctor associated with two branches has per-branch schedule and queue data that never leaks across branches.
4. Removing an association leaves historical appointments and records intact. 5. Directory visibility is enforced
server-side: a principal without the permission gets `404`, not a filtered list that still implies existence.

**P8 Required evidence.** The verification-state transition transcript; format and duplicate test output; the
two-branch scoping output; the directory negative test with its audit row.

**P9 Security, tenancy and audit.** The BMDC number is personal professional data: shown only where approved and
**never** written to logs; every verification decision audited with actor and timestamp.

**P10 Data and schema.** Doctor profile; a verification record holding status, timestamp and evidence reference;
association rows. Forward-only migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Doctor onboarding usable on a phone; Bangla and English; verification status
visible with a plain-language explanation; no decorative "verified" badge that outruns the data.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-MSG` / `GATE-CRED` (registry channel), `GATE-TESTDB`,
`GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-07 — Doctor availability, schedules, appointment slots and double-booking prevention

**P1 Objective.** A doctor's real availability at a specific branch, floor and room becomes bookable slots that can never
be sold twice.

**P2 User-visible outcome.** An Org Admin or the doctor publishes weekly sessions with capacities for branch X; those
slots appear as available *only* at that branch; a slot booked by one patient disappears for everyone else immediately.

**P3 Actors.** Doctor; Org Admin; Branch Admin; receptionist (consuming, in VS-10); patient (consuming, in VS-09).

**P4 Scope (in).** Weekly session definitions per doctor + branch, with optional floor and room; session start, end and
capacity or serial limit; date-specific exceptions — leave, holiday, one-off extra session — that remove or add
availability **without** deleting already-booked appointments; slot generation for a bookable horizon; a booking hold
that expires; concurrency-safe confirmation; storage in `Asia/Dhaka` with timezone-aware values.

**P5 Exclusions (out).** The booking *screens* (VS-09 patient, VS-10 staff); fees and payments (VS-13); roster and shift
planning for staff; recurring multi-month templates beyond the bookable horizon, which is a named open item.

**P6 Dependencies.** VS-06 (the doctor must exist and be associated with the branch); VS-01; GATE-MIG; GATE-TESTDB for
the concurrency proof; GATE-ARC.

**P7 Acceptance criteria.** 1. **N concurrent bookings of one slot produce exactly one appointment**; the other attempts
receive a deterministic conflict, and the appointment count is 1. 2. Overlapping sessions for the same doctor and branch
are rejected at write time. 3. A branch-A slot never appears in branch-B availability (set comparison, not UI). 4. A
booking beyond the session capacity is rejected, never silently queued. 5. A leave exception removes availability for
its window while leaving existing appointments intact (counts verified). 6. A booking made at 23:59 local time is stored
and displayed on the correct date.

**P8 Required evidence.** The concurrency test output and resulting row count; overlap-rejection output; branch scoping
comparison; capacity test; exception before/after counts; the date-boundary test.

**P9 Security, tenancy and audit.** Availability is always scoped by the doctor's association, never by a client-supplied
branch; every schedule change and conflict denial audited; no patient-identifying data in availability responses.

**P10 Data and schema.** Session/template, exception and slot/hold models, with a uniqueness rule that makes double
booking impossible rather than merely unlikely. Forward-only migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Schedule editor usable on a phone; Bangla and English weekday and time labels;
12/24-hour and Bengali-numeral display decided once and applied consistently; keyboard accessible.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-08 — Patient registration and the configurable patient-account setting

**P1 Objective.** Staff can register a patient, and each organisation can decide whether its patients get self-service
accounts — without any data being lost or duplicated in either direction.

**P2 User-visible outcome.** Reception registers a walk-in patient who needs no account; another organisation switches
patient accounts on, and later off, and nothing is destroyed; patients are never silently given logins
(`POB-13`, `POB-14`, `POB-15`).

**P3 Actors.** Receptionist, Floor Assistant and Doctor Assistant (registering on the patient's behalf); Org Admin (the
setting); Patient (the distinct principal, when enabled).

**P4 Scope (in).** Patient record creation by staff, always available; the organisation-level setting that enables or
disables patient accounts; a **patient principal distinct from every staff principal** (`POB-13`); activation only with
verified contact (`POB-15`, via VS-12); disabling refuses patient login and self-service while **all staff workflows
continue**; re-enabling maps back to the **same** patient record; the privacy boundary — staff see operational data, a
patient sees only their own.

**P5 Exclusions (out).** The patient self-service screens and booking (VS-09); payments (VS-13); clinical history,
prescriptions and documents, which are out of scope pending separate approval; patient-to-patient features.

**P6 Dependencies.** VS-01, VS-02, VS-12; **GATE-ARC** — the patient principal does not exist in the current IAM design,
so this phase cannot be authorised on the unrevised architecture (baseline §7); GATE-MIG.

**P7 Acceptance criteria.** 1. With the setting off, a patient login attempt fails closed and does not reveal whether an
account exists; the denial is audited. 2. Activation requires verified contact — an unverified contact cannot activate an
account. 3. Disable then re-enable resolves to the **same** patient record: identifier and record counts unchanged.
4. Patient A cannot read patient B's appointments or profile: `404`, audited. 5. Staff registration and booking counts
are identical with the setting on and off. 6. Duplicate registration produces the approved deterministic outcome (link or
conflict), never two silent identities.

**P8 Required evidence.** The off-state refusal transcript with its audit row; unverified-contact test; disable/re-enable
counts and identifiers; cross-patient negative test; the on/off parity comparison; duplicate-handling output.

**P9 Security, tenancy and audit.** The patient principal never inherits a staff capability and is never conflated with
one; account-state changes audited; no patient data exposed to another patient or another organisation.

**P10 Data and schema.** Patient↔principal mapping; the organisation setting value; forward-only migrations under
GATE-MIG; existing patient rows preserved untouched.

**P11 Frontend, localisation, mobile.** Bilingual registration form, mobile-first, accessible; consent and privacy text in
both languages; no dark pattern that implies an account is mandatory.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-MSG`, `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-09 — Patient self-service discovery and booking

**P1 Objective.** A verified patient, in an organisation that has enabled patient accounts, finds a doctor's real
availability and books it without telephoning.

**P2 User-visible outcome.** A patient signs in, sees the doctors published for their organisation with their branches,
floors and rooms, sees only genuinely free slots, books one, and later sees their own booking — and can cancel it under
the approved rule.

**P3 Actors.** Patient only; the doctor's published profile is the object; no staff principal takes part in this flow.

**P4 Scope (in).** Doctor discovery limited to the approved directory visibility and the patient's own organisation;
branch/floor/room shown only where configured; availability read from VS-07's authoritative slots; booking with the same
concurrency guarantees; the patient's own appointment list; cancellation within the approved rule; contact verification
enforced at activation, not only at signup.

**P5 Exclusions (out).** Payments (VS-13); patient-initiated rescheduling beyond cancellation, which is an open policy
item; any clinical information; staff-side operations (VS-10); booking without an account.

**P6 Dependencies.** VS-07 (slots), VS-08 (principal and setting), VS-12 (verified contact); GATE-ARC; GATE-TESTDB.

**P7 Acceptance criteria.** 1. When the setting is off, no patient discovery or booking route responds for that
organisation — fail-closed, not merely hidden. 2. A patient never sees another organisation's doctors or slots, nor
another patient's appointments. 3. A patient booking and a receptionist booking for the same slot are mutually exclusive:
**one wins, the other is refused deterministically**. 4. An unverified patient cannot reach the booking action. 5. A
cancelled booking frees the slot exactly once. 6. No response, including an error message, contains another patient's
identifying data.

**P8 Required evidence.** Off-state route transcript; cross-organisation and cross-patient negative tests; the race test
between a patient booking and a receptionist booking; unverified-patient refusal; slot-release proof.

**P9 Security, tenancy and audit.** Patient scope derived from the token; `404` for anything not theirs; every booking,
cancellation and denial audited; rate limiting applied to discovery and booking endpoints.

**P10 Data and schema.** Appointment rows reached through the patient's principal mapping; no new tenant column;
migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Patient-first mobile UI; Bangla and English with a language choice that persists;
a visible, plain-language cancellation policy; accessible controls and error text.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-MSG`, `GATE-CRED`, `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-10 — Reception and assistant appointment operations

**P1 Objective.** The front desk can check a patient in, assign a serial, advance the queue, reschedule, cancel and mark a
no-show — with every transition authorised, ordered and audited.

**P2 User-visible outcome.** A receptionist checks in the next patient, the doctor's queue shows the correct order, a
no-show is recorded, and a cancelled appointment frees its slot — and the floor assistant sees the same truth for their
floor.

**P3 Actors.** Receptionist (branch-scoped); Floor Assistant (branch + floor); Doctor Assistant (doctor-scoped); the
Doctor reading the queue.

**P4 Scope (in).** Check-in; serial assignment with a deterministic ordering rule; queue state transitions (waiting,
called/in-progress, served, no-show, cancelled) with an explicit permitted-transition table; reschedule that preserves
history; cancellation that releases the slot; the receptionist/assistant boundaries from VS-05 applied to every
transition; the doctor's own queue view; audit of every transition with actor, instant and prior state.

**P5 Exclusions (out).** Patient self-service (VS-09); clinical consultation recording, which is out of scope; billing at
the desk (VS-13); public queue display hardware.

**P6 Dependencies.** VS-05 (role boundaries), VS-07 (slots), VS-08 (patients); GATE-MIG; GATE-TESTDB for concurrency;
GATE-ARC.

**P7 Acceptance criteria.** 1. An illegal transition — for example serving a patient who was never checked in — is
rejected server-side **and audited**. 2. Queue order is deterministic for the same input under repeated and concurrent
execution. 3. Two staff checking in the same patient concurrently produce **one** queue entry, not two. 4. A
branch-scoped receptionist cannot check in at another branch: `404` plus a denial. 5. A doctor assistant cannot advance
another doctor's queue. 6. Cancellation releases the slot exactly once, and re-running the cancellation is idempotent.

**P8 Required evidence.** The transition-table test matrix with results; concurrent check-in output and row count; branch
and doctor negative tests with audit rows; cancellation idempotency proof.

**P9 Security, tenancy and audit.** Transition authority checked against the actor's scope; every state change audited
with prior and new state; no transition path bypasses the audit; denials recorded.

**P10 Data and schema.** Queue and appointment state columns, transition history; uniqueness that prevents a duplicate
active queue entry per appointment. Forward-only migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** One-tap check-in on a phone; Bangla and English status labels; large serial
numbers; the queue screen readable at arm's length and usable with one hand.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-TESTDB`, `GATE-BIZDATA`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-11 — Tenant administration, platform administration and operational reporting

**P1 Objective.** An organisation administers its own settings, while the platform plane administers organisations
without reading their business data — and each sees operational figures scoped to its own authority.

**P2 User-visible outcome.** An Org Admin changes organisation settings, enables or disables the patient-account toggle and
the doctor-directory visibility, and reads its own appointments, queue and staff figures; an `AMSDP Admin` sees the
organisation list and platform health, and can enter a tenant **only** through a consenting, time-boxed, audited support
grant.

**P3 Actors.** Org Admin; Branch Admin (own branch); `AMSDP Admin` on the platform plane; the audit reader.

**P4 Scope (in).** Tenant settings surface for the toggles introduced in VS-02, VS-06 and VS-08, with each toggle's effect
stated in plain language; tenant-scoped operational reporting over appointments, queue, staff and doctors; the platform
console over organisations and their status; support grants requiring tenant consent, bounded in time, audited at entry
and at exit; strictly separated navigation and capabilities for the two planes.

**P5 Exclusions (out).** Financial reporting (VS-13); any clinical or patient-level reporting; the MP-04 voice-pack
administration surface, which is a **carried programme item** (§8) and is not silently folded into this phase;
platform-wide tenant data export, which would need its own approval.

**P6 Dependencies.** VS-01 (planes), VS-02, VS-05, VS-06, VS-08, VS-10; GATE-MIG for any reporting index; GATE-BIZDATA for
live configuration changes; GATE-ARC.

**P7 Acceptance criteria.** 1. Every listed toggle changes observable server behaviour, proved by one test per toggle.
2. A tenant role cannot reach any platform route: `404`, audited. 3. An `AMSDP Admin` without a grant cannot read tenant
business records: `404`, audited. 4. A support grant expires and cannot be renewed silently; entry and exit are both
audited. 5. Report figures equal independently counted database rows for the same scope. 6. A Branch Admin's figures
cover only their branch.

**P8 Required evidence.** Per-toggle behaviour tests; plane-separation negative tests with audit rows; grant-expiry
transcript; report-versus-count reconciliation; branch scoping comparison.

**P9 Security, tenancy and audit.** Platform access is never implicit; the cross-plane grant is explicit, time-boxed and
audited; no aggregate reveals another organisation's data by subtraction.

**P10 Data and schema.** Reporting indexes or read models if needed; no tenant data copied into a platform table;
migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Admin screens mobile-first; Bangla and English; the two planes visually
unmistakable; support grants shown with their expiry in plain language.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-BIZDATA`, `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-12 — Provider-independent contact verification and notification adapter

**P1 Objective.** Contact verification and notification pass through one interface, so a provider can be chosen later
without rewriting the staff, doctor or patient flows — and so an absent provider fails visibly instead of pretending.

**P2 User-visible outcome.** An invited staff member or an activating patient receives a verification message and completes
verification; if no channel is configured, the screen says so plainly instead of claiming a message was sent.

**P3 Actors.** Invited staff; doctor (BMDC channel, from VS-06); patient (account activation, from VS-08); Org Admin;
platform operator.

**P4 Scope (in).** One adapter interface for sending a verification message and checking a verification result; e-mail as
the first concrete channel where one is configured; SMS as an interface with the **provider selection left open**
(`POB-15`); a verification state model (unverified, pending, verified, rejected, expired) shared by every consumer;
single-use, expiring verification artefacts; an explicit failure when no channel is configured; rate limiting and abuse
protection; audit of every verification event without logging the code or the full address.

**P5 Exclusions (out).** Choosing an SMS or e-mail provider, which is a Product Owner act under GATE-MSG and GATE-CRED;
marketing or bulk notification; the BMDC registry itself (VS-06 owns its consumption); delivery receipts beyond the
verification result.

**P6 Dependencies.** VS-01; VS-04 consumes it for invitations; GATE-MSG, GATE-CRED; GATE-ARC. Until those gates pass, only
the interface and the "unconfigured" path are deliverable.

**P7 Acceptance criteria.** 1. With no channel configured the flow returns an explicit non-success result and **no**
verification record becomes `verified`. 2. A verification artefact is single-use and expires; a replay is refused and
audited. 3. An expired artefact cannot be exchanged for a verified state. 4. Every adapter implementation is exercised
through the same contract test-suite, so a later provider cannot change consumer behaviour. 5. No verification code, full
phone number or full e-mail address appears in any log line.

**P8 Required evidence.** The unconfigured-channel transcript; replay and expiry refusals with their audit rows; the
contract test-suite results per configured implementation; a log sample showing redaction.

**P9 Security, tenancy and audit.** Codes stored hashed, never in clear; constant-time comparison; throttling per principal
and per contact; no enumeration of registered contacts; every verification event audited.

**P10 Data and schema.** Verification artefact and state tables with expiry; no provider-specific column in any consumer
table; migrations under GATE-MIG.

**P11 Frontend, localisation, mobile.** Verification screens in Bangla and English, mobile-first, with a visible resend and
an honest expiry message; error text that never discloses whether an account exists.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-MSG`, `GATE-CRED`, `GATE-TESTDB`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-13 — Payments and Bangladesh payment methods

**P1 Objective.** Money taken for an appointment is recorded truthfully and reconciled, through an adapter boundary that
does not commit the product to a provider nobody has selected.

**P2 User-visible outcome.** A receptionist records a cash payment against an appointment and gives a receipt; when a
mobile financial service is later configured, the same record shape holds the provider reference; with no provider
configured the online option is visibly absent rather than broken.

**P3 Actors.** Receptionist (taking payment); Org Admin (viewing and reconciling); patient (paying online, only when a
provider is configured); finance reader.

**P4 Scope (in).** A payment record tied to an appointment and an organisation; manual/cash recording with receipt;
refund and reversal that **append** rather than overwrite; a provider adapter boundary with an explicit disabled state;
idempotency on capture so a retry cannot double-charge or double-record; reconciliation of recorded versus settled amounts
where a provider exists.

**P5 Exclusions (out).** Card storage of any kind — never; choosing a provider, its contract, credentials and regulatory
position, all of which need GATE-PAY and GATE-CRED; subscription billing for organisations, a separate proposal;
accounting-package integration.

**P6 Dependencies.** VS-07 and VS-10 (there must be an appointment to pay for), VS-08; GATE-PAY, GATE-CRED, GATE-MIG;
GATE-ARC.

**P7 Acceptance criteria.** 1. With no provider configured the online payment route is **absent and disabled server-side**,
not merely hidden. 2. A duplicated capture request with the same idempotency key records exactly one payment. 3. A refund
appends a new record; the original payment row is unchanged, verified by comparison. 4. No card number, CVV or mobile
financial-service PIN is ever accepted or stored by any endpoint. 5. Payment records survive the patient-account setting
being switched off (VS-08 parity). 6. Recorded totals equal the sum of their constituent records.

**P8 Required evidence.** Disabled-route transcript; duplicate-capture test; refund before/after row comparison; a
schema-and-payload review showing no card fields; the setting-off parity check; totals reconciliation.

**P9 Security, tenancy and audit.** Amounts and currency are integers, never floats; payment events audited; provider
secrets only from configuration, never in code or logs; tenant scope on every read.

**P10 Data and schema.** Payment, refund and reconciliation-reference tables; an append-only money trail; migrations under
GATE-MIG.

**P11 Frontend, localisation, mobile.** Amount entry usable on a phone; Bangla and English receipts; Bengali numerals where
the PO chooses; unambiguous confirmation before capture.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-MIG`, `GATE-PAY`, `GATE-CRED`, `GATE-TESTDB`, `GATE-BIZDATA`,
`GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-14 — Bangla/English localisation, mobile-first behaviour and accessibility

**P1 Objective.** Every surface the earlier phases produce is usable in Bangla and English, on a phone, by a person who
cannot see the screen well.

**P2 User-visible outcome.** A receptionist switches to Bangla and every label, status, error and receipt follows; the same
screens work one-handed at 360 px; a keyboard-only or screen-reader user can complete check-in and booking.

**P3 Actors.** All roles and both planes; the translator or reviewer who approves wording.

**P4 Scope (in).** Complete Bangla and English coverage of every string added by VS-01…VS-13 through the existing i18n
mechanism (`frontend/lib/i18n.js`), with no hard-coded user-facing English left behind; locale-aware dates, times, numbers
and currency; a persistent language choice; mobile-first layouts for every operational screen; accessible names, labels,
focus order, contrast and target size; consistent error, empty and loading states; and a per-phase definition of done that
applies **retroactively** to any phase already accepted without it.

**P5 Exclusions (out).** A third language; right-to-left support; formal external accessibility certification, which is not
claimed; content translation of seeded demo data beyond the approved set.

**P6 Dependencies.** VS-01…VS-13 for coverage; `frontend/lib/i18n.js`; GATE-PROTECTED-FE for owner-authored shell and login
files; GATE-ARC.

**P7 Acceptance criteria.** 1. A string sweep finds **zero** user-facing English literals in the surfaces in scope. 2. Every
new key exists in both locales; a missing key fails a test rather than rendering the key. 3. Every operational screen
renders without horizontal scrolling at 360 px. 4. Keyboard-only completion of check-in and of booking is demonstrated
end to end. 5. Automated contrast checks pass on all foreground/background pairs introduced. 6. Bangla numerals and dates
render correctly in every list and receipt.

**P8 Required evidence.** The string-sweep report; locale-parity test output; 360 px screenshots per screen; a
keyboard-only walkthrough transcript; contrast-check output; a Bangla receipt sample.

**P9 Security, tenancy and audit.** No localisation path bypasses authorisation; error text stays non-disclosing in both
languages (a translated `404` still reveals nothing).

**P10 Data and schema.** None expected; if a locale preference is persisted it is a column on an existing principal record
under GATE-MIG.

**P11 Frontend, localisation, mobile.** This phase *is* P11 for the whole programme.

**P12 Approval gates.** `GATE-ARC`, `GATE-IMPL`, `GATE-PROTECTED-FE`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-15 — Security hardening, tenant-isolation verification and operational readiness

**P1 Objective.** Prove, from outside the application, that no organisation can reach another's data, that every denial is
recorded, and that the system can be operated — not merely built.

**P2 User-visible outcome.** Nothing new is added to the interface; what changes is that an independent, repeatable
verification run exists which shows isolation, authorisation, audit completeness and basic operability actually hold.

**P3 Actors.** The verifier (agent or engineer running the suite); the `AMSDP Admin` reviewing the result; the Product Owner
accepting it.

**P4 Scope (in).** A cross-tenant and cross-branch isolation suite that attempts every in-scope read and write with a
foreign identity and requires `404` plus a denial row; authorisation-matrix coverage measurement over the inventory from
GATE-WPA1; audit-completeness checks proving denials are not swallowed; secret-redaction scans over logs and responses;
dependency and configuration review; health/readiness/liveness endpoints and their monitoring; structured logs with no
patient identifiers beyond what the approved policy allows; backup and restore **procedure** documented and exercised only
under its own approval; a written operational runbook for the slices delivered.

**P5 Exclusions (out).** Changing the architecture, the principal model or the role matrix; performance and load testing,
which is a separate proposal; penetration testing by a third party, which is never claimed; any database creation,
restore, reset or migration act, each of which needs separate approval (§13.5, §15.3).

**P6 Dependencies.** Every implemented slice; GATE-WPA1 for the route inventory; GATE-TESTDB; GATE-ARC; GATE-IMPL.

**P7 Acceptance criteria.** 1. Isolation suite: **zero** cross-tenant or cross-branch access succeeds, over the complete
in-route inventory. 2. Every attempted foreign access produced a denial audit row — count attempted equals count recorded.
3. Every in-scope route is covered by the matrix; the uncovered count is **0**. 4. Secret and credential scans return no
findings, and no response body or log line contains a JWT, password, key or full contact address. 5. Health and readiness
endpoints respond correctly with dependencies up, and fail closed with dependencies down. 6. The runbook covers start,
stop, restart, rollback, log location and the escalation path, and a second person can follow it unaided.

**P8 Required evidence.** The isolation suite output with its counts; denial-versus-attempt reconciliation; coverage
report; redaction scan output; health/readiness transcripts in both dependency states; the runbook itself.

**P9 Security, tenancy and audit.** This phase is the standing proof of §3's non-negotiables: fail-closed access, `404`
non-disclosure, server-derived scope, append-only audit. Any finding is reported, not waived.

**P10 Data and schema.** None expected. If hardening needs an index or constraint, it ships as a forward-only migration
under GATE-MIG — never as an ad-hoc change.

**P11 Frontend, localisation, mobile.** No new screens; any fix this phase requires is re-checked in both languages and at
360 px before the phase is accepted.

**P12 Approval gates.** `GATE-ARC`, `GATE-WPA1`, `GATE-IMPL`, `GATE-TESTDB`, `GATE-MIG`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

### VS-16 — Release, deployment, monitoring, rollback and Product Owner acceptance

**P1 Objective.** Publish a verified release to the development/demo host by the documented procedure, prove it is running
the expected revision, and put it in front of the Product Owner for acceptance — or roll it back.

**P2 User-visible outcome.** The demo the Product Owner opens is the revision that was tested, its health is observable, and
if it misbehaves it returns to the last good revision without touching data.

**P3 Actors.** Cline on the Windows workstation (publication and deployment under §14 and §15); the Product Owner (acceptance
only).

**P4 Scope (in).** Publication by the §14 workflow with the diff reviewed and the SHA recorded; deployment by §15.4 A–F
with the source verified, the host inspected and preserved, the database identity confirmed, the backup created and
verified, only the affected services rebuilt, the deployed SHA read back on the host, health and readiness confirmed,
restart counts and logs inspected, business-record counts confirmed unchanged, and rollback demonstrated; monitoring and
alerting of health, readiness and restart counts; a short, honest limitations statement accompanying the demo.

**P5 Exclusions (out).** Any migration, seed, reset, restore or volume operation — each needs its own approval and stops
this phase (§15.3); changing `.env`, credentials or SSH access; changing host firewall or network settings; production
hardening beyond the development/demo host; claiming acceptance on the Product Owner's behalf.

**P6 Dependencies.** VS-01…VS-15 as delivered; GATE-PUB, GATE-DEPLOY, GATE-PO-ACCEPT; a passing §15.4 C backup.

**P7 Acceptance criteria.** 1. The SHA read on the host equals the published SHA. 2. Health and readiness both report
healthy; container restart counts are stable across a defined observation window. 3. Logs show no error-level entries
attributable to the deployment. 4. Business-record counts and the Alembic revision match their pre-deployment values,
proving no unintended data or schema act. 5. A rollback to the previous revision is executed once and health is restored,
with the failure and the recovery both recorded. 6. The limitations statement names every capability that is implemented
but not verified, and every deferral.

**P8 Required evidence.** Published SHA and `git ls-remote` output; host-side `rev-parse HEAD`; health/readiness responses;
restart counts; log excerpt; pre/post record counts and `alembic_version`; the backup archive's size and SHA-256; the
rollback transcript; the limitations statement; the acceptance record, if the Product Owner signs.

**P9 Security, tenancy and audit.** No secret is printed into any transcript; `.env` and credentials stay untouched; the
audit trail is not rewritten; the deployment evidence is written to the register, not invented.

**P10 Data and schema.** None. This phase must prove it changed nothing, and that proof is a criterion, not a courtesy.

**P11 Frontend, localisation, mobile.** The deployed frontend is smoke-checked in Bangla and English on a mobile viewport
before acceptance is requested.

**P12 Approval gates.** `GATE-PUB`, `GATE-DEPLOY`, `GATE-PO-ACCEPT`.

**P13 Status.** `PLANNED — NOT AUTHORIZED`.

---

## §7 What this document does not change

It adds no requirement, removes none, and interprets no `POB-nn`. Where a phase and the baseline appear to disagree,
the baseline governs and this document is corrected. It also changes no gate: §4's gates are the standing governance
gates restated for planning use, not new ones created here.

## §8 Carried programme items and how they are handled

Three items are carried **outside** the vertical-slice numbering above. They are recorded here so that nothing is
silently dropped, and so that no reader mistakes their absence from §6 for a decision that they are cancelled.

**8.1 MP-04 — voice pack / TTS briefing.** **Reopened** by the baseline; its frontend-only tests do **not** constitute
acceptance, and it is **not accepted**. It is not folded into VS-11 or any other phase: an acceptance decision on the
existing deliverable is a separate act, and only after it exists on the current architecture does a phase-level home for
it make sense. Status: `CARRIED — UNRESOLVED — NOT ACCEPTED`.

**8.2 MP-26 — deferred.** Deferred by the baseline. It has no phase and no gate until the Product Owner removes the
deferral. Status: `CARRIED — DEFERRED`.

**8.3 MP-47 — separate package.** The baseline directs that MP-47 is handled as its own package, not inside a vertical
slice. Status: `CARRIED — SEPARATE PACKAGE — NOT AUTHORIZED`.

None of these three is authorised by this document. Naming them here is recognition, not scheduling.

---

## §9 Coverage check: all 26 baseline decisions, none invented

**9.1 The check.** Every `POB-nn` in the baseline's Part B §4 was read and mapped to the phase(s) that must satisfy
it. The table below has **exactly 26 rows, `POB-01` to `POB-26`, one each, in order**. No item was renumbered,
merged, split or omitted, and **no row was invented**: the left column is the baseline's own item list, not a
reconstruction. A phase appearing here is a *dependency on* the decision, not an authorisation to implement it.

| Item | Decision (short form, from the baseline) | Phase(s) that must satisfy it |
|---|---|---|
| `POB-01` | Organisation types: Hospital, Clinic, Diagnostic Center, Independent Doctor / Chamber | VS-02 |
| `POB-02` | Organisation → Branch/Facility → Floor → Room; floors and rooms optional | VS-02, VS-06 |
| `POB-03` | Organisation Admin: tenant-wide administrative authority, no implicit platform or clinical access | VS-01, VS-04, VS-11 |
| `POB-04` | Branch/Facility Admin: authority limited to assigned branch/facility | VS-04, VS-05, VS-11 |
| `POB-05` | Receptionist optional and branch-scoped; not auto-created; history retained | VS-04, VS-05 |
| `POB-06` | Floor Assistant assigned to a branch and floor; permitted queues and appointment workflows | VS-04, VS-05, VS-10 |
| `POB-07` | Doctor Assistant assigned to a specific doctor, branch and floor | VS-04, VS-05, VS-10 |
| `POB-08` | Assistants are distinct roles; operational access never implies clinical-record access | VS-01, VS-05 |
| `POB-09` | One active operational role per person per organisation; per-organisation memberships | VS-04 |
| `POB-10` | Effective-dated role/assignment changes; no early activation; history preserved | VS-04 |
| `POB-11` | Multiple staff may share the same role and scope | VS-04 |
| `POB-12` | Explicit assignment records; retain history and audit; never overwrite | VS-04, VS-15 |
| `POB-13` | Configurable patient accounts per organisation; disable is not erasure; re-enable is not a new identity; distinct patient principal | VS-08, VS-09, VS-11 |
| `POB-14` | Patient accounts carry discovery/booking only — no clinical access without separate approval | VS-08, VS-09 |
| `POB-15` | Provider-independent contact verification; mobile OTP preferred, e-mail an MVP alternative; verified contact before patient activation; SMS provider selection open; BMDC separate | VS-12, VS-06, VS-08, VS-09 |
| `POB-16` | Cross-organisation work: separate memberships per organisation; switching carries no permission across | VS-01, VS-04 |
| `POB-17` | Provisioning idempotency: same key + same payload returns the original result; same key + different payload → `409` | VS-03 |
| `POB-18` | Scoped roles: role name alone grants neither organisation-wide nor platform-wide authority | VS-05, VS-10, VS-11 |
| `POB-19` | Platform administration separate from tenant administration; no implicit cross-grant | VS-01, VS-11 |
| `POB-20` | `ROLE_AMSDP_ADMIN` / `amsdp_admin` / `AMSDP Admin`; separate platform and tenant username namespaces | VS-01, VS-11 |
| `POB-21` | `branch_admin` is not a managed-organisation role for the one-managed-organisation rule (subject to final architecture consistency review — see §10 Q-2) | VS-04, VS-11 |
| `POB-22` | Tenant `staff_users.username` globally unique within the tenant identity namespace | VS-01 |
| `POB-23` | Mobile optional for staff onboarding in MVP while e-mail verification is available | VS-04, VS-14 |
| `POB-24` | Re-login after session expiry rather than rotating refresh tokens; keep revocation controls | VS-01 |
| `POB-25` | Remove legacy aliases only after one full maximum token lifetime plus evidence of no dependence | VS-01, VS-15 |
| `POB-26` | BMDC number verification for doctors; no general additional proofing for all staff in MVP | VS-06 |

**9.2 Result of the check.** 26 items, 26 rows, no gaps, no duplicates, no invented item. Every phase named in §5.1
traces to at least one `POB-nn` item or to an explicit gate; conversely, no phase exists in §5.1 that the baseline does
not imply. Two consequences are recorded plainly:

- **Coverage is a mapping, not a claim of adequacy.** Whether the mapped phases are *sufficient* to satisfy a decision
  is a Product Owner judgement, and this document claims only that nothing was dropped and nothing was added.
- **Two mappings depend on the unapproved architecture.** `POB-13`/`POB-14` cannot be satisfied while the IAM design
  states patients are not principals, and `POB-21`'s uniqueness rule needs the consistency review the baseline itself
  defers. Both are open questions in §10, not silent assumptions.

---

## §10 Open questions this document does not answer

Each question below is genuinely open. None is resolved by this document, and none may be resolved by an agent's
assumption; a phase touching one of them stays `PLANNED — NOT AUTHORIZED` until the Product Owner rules.

**Q-1 — The patient principal.** `POB-13` directs that patient self-service be modelled as a distinct principal. The
current IAM design states patients are not principals. Which is amended, and by whom, before VS-08 can be authorised?

**Q-2 — The one-managed-organisation rule.** `POB-21` excludes `branch_admin` from the rule but attaches a "final
architecture consistency review". What exactly is being reviewed, and does the rule apply per tenant or per identity?

**Q-3 — MVP inclusion of `OPEN` slices.** VS-09, VS-12 and VS-13 are marked `OPEN` in §5.1. Are any of them in MVP
scope, or do they stay outside it? `docs/product/AMSDP_MVP_SCOPE_V1.0.md` has not been amended to say.

**Q-4 — The test database.** GATE-TESTDB is unmet, so no database-backed phase can be claimed `TESTED`. Does the
Product Owner intend to approve an isolated test database before the first database-backed phase, or accept
implementation-without-verification for a period? Both answers are legitimate; only the Product Owner can give either.

**Q-5 — Provider selection.** GATE-MSG and GATE-PAY are both unmet, so VS-12 and VS-13 stop at their adapter boundaries
and must leave the capability visibly disabled. Is that acceptable for the demo, or is a provider decision expected
before VS-09/VS-13 would be shown?

**Q-6 — MP-04's disposition.** It was reopened and its implementation reported with frontend-only tests, and it is not
accepted. Which act settles it: re-verification on the current architecture, re-implementation, or withdrawal?

**Q-7 — Owner work in flight.** `frontend/components/AppShell.js` and `frontend/pages/login.js` are owner-authored and
owner work in flight, which is why GATE-PROTECTED-FE exists. When does the owner hand them over, so VS-01 and VS-14 can
edit them?

None of these seven is answered here. Listing them is the honest alternative to inventing an answer.

---

## §11 Document control, evidence and status

**11.1 Status vocabulary used in this document.** `PLANNED` (written, not authorised) · `NOT AUTHORIZED` (no execution
authority exists) · `BLOCKED` (a gate is unmet) · `CARRIED` (acknowledged and held outside this numbering). No phase in
this document carries any other status, and no status here confers authority by implication.

**11.2 Gate vocabulary used in this document.** `GATE-ARC` (Architecture V1.1 approval — not approved) · `GATE-WPA1`
(the authorisation-matrix assessment — not authorised) · `GATE-IMPL` (a separate, explicit Product Owner implementation
instruction) · `GATE-TESTDB` (an approved isolated test database — absent) · `GATE-MIG` (approval for each migration) ·
`GATE-SEED` / `GATE-BIZDATA` (approval for seeding or live business-data change) · `GATE-PROTECTED-FE` (owner handover
of owner-authored frontend work in flight) · `GATE-CRED` (credential or secret provisioning) · `GATE-MSG` / `GATE-PAY`
(messaging or payment provider selection) · `GATE-PUB` (publication under `.clinerules` §14) · `GATE-DEPLOY`
(deployment under `.clinerules` §15) · `GATE-PO-ACCEPT` (Product Owner acceptance). §4 defines each one; nothing here
satisfies any of them.

**11.3 Evidence level of this document.** `PLANNED — NOT TESTED — NOT VERIFIED — NOT ACCEPTED`. It is a planning
artefact: it contains no code, runs no test, queries no database, and asserts no runtime behaviour. Consequently the
Evidence Standard (`.clinerules` §7) is satisfied only at the `IMPLEMENTED` level in the narrow sense that the document
exists; nothing in it is `TESTED`, `VERIFIED` or `ACCEPTED`.

**11.4 What was actually done to produce it.** Written by an agent from two sources read in this session: Part B of
`docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (measured 26,602 bytes / 365 lines, SHA-256
`80CADC76…B35FCE`) and the standing governance in `.clinerules`. No file outside `docs/` was modified, no code was
written, no test was run, no database was contacted, no container was touched, and nothing was staged, committed,
pushed or deployed.

**11.5 What it does not claim.** It does not claim the baseline is complete, that the phases are the only possible
slicing, that the order is optimal, that any estimate is realistic, or that the mapped coverage satisfies any decision.
It does not claim that MP-04, MP-26 or MP-47 are resolved. It does not claim architecture approval, `WPA-1`
authorisation, or the existence of an isolated test database.

**11.6 The single instruction that would change its status.** This document becomes actionable only when the Product
Owner separately approves Architecture V1.1 (or its successor), authorises `WPA-1`, and issues an explicit
implementation instruction naming a phase. Until then, reading it is the whole of its permitted use.

---

| Field | Value |
|---|---|
| Document | `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` |
| Phases | 16 (`VS-01`…`VS-16`), each in the 13-point format of §3.3 |
| Baseline items covered | 26 (`POB-01`…`POB-26`), mapped in §9 |
| Carried items | 3 (`MP-04` unresolved, `MP-26` deferred, `MP-47` separate) — §8 |
| Open questions | 7 (`Q-1`…`Q-7`) — §10 |
| Status | **PREPARATION / PLANNING ONLY — NOT AUTHORIZED FOR EXECUTION** |
| Authority | none; every gate in §4 is unmet |
| Written | 10 December 2026 |
