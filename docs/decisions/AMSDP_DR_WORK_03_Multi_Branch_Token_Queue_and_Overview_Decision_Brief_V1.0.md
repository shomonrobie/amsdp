# AMSDP — DR-WORK-03: Multi-Branch Tokens, Branch Queues and a Branch Picker — Decision Brief V1.0

**Version:** 1.0
**Date:** 2026-12-03
**Related work package:** DR-WORK-03 (multi-branch scheduling), raised by DR-WORK-01
**Status:** **RECOMMENDATION RECORDED — NOT APPROVED, NOT IMPLEMENTED, NOT SCHEDULED.**
Nothing in this document has been built, migrated, seeded or deployed. It records a recommendation for
a Product Owner decision and stops there.

> **Superseded 2026-12-03 — the direction was approved and implemented.** See **§9**. The status line
> and the paragraph above are preserved exactly as issued, because this project's document discipline
> records what a document said when it said it; §9 is the decision and its evidence.

---

## 1. Why this brief exists

DR-WORK-01 shipped a doctor's day view whose `upcoming` route reports pending totals by window
(7/30/90 days) and `by_branch`. While building it, one limitation surfaced that the package could not
honestly fix and did not paper over:

> **A doctor who serves two branches still reads one branch per token.**

`by_branch` therefore answers the multi-branch question for an **organization-wide** reader (an owner,
an administrator), while a **doctor-scoped** token is confined to the single branch its claim carries.
The limitation is recorded in the DR-WORK-01 implementation record §7 and in the deployment readiness
assessment §8 (as **R-4**). It is **not a defect introduced by DR-WORK-01**; it is how authentication
has worked since the identity service was written.

The Product Owner asked for the DR-WORK-03 direction to be **recorded** rather than implemented.

---

## 2. The recommendation, in four parts

| # | Recommendation | One-line meaning |
|---|---|---|
| **R-1** | **Branch-specific tokens** | A session's active branch is explicit, chosen by the user, and carried by the token — one active branch per session, so a doctor who serves several branches can choose which one each session works in |
| **R-2** | **Branch-specific queues** | Each branch keeps its **own** queue. Working in Branch A must never number, order or reorder Branch B's queue, and today's board is the board of the active branch only |
| **R-3** | **A branch picker** | The UI offers the branches the principal is **actually assigned to**, read from the server; choosing one establishes the session's active branch. No free text, no client-supplied branch id |
| **R-4** | **An optional combined doctor overview** | A separate, clearly labelled read-only view that *aggregates* the principal's branches — never a fifth queue, never a merged board that actions are performed against |

The four are separable: R-1+R-2+R-3 form the core; R-4 is optional and can be declined without
affecting the rest.

---

## 3. What exists today — the facts this recommendation rests on

| Fact | Where | Consequence |
|---|---|---|
| A staff user holds **one** branch | `backend/common/models.py:202` — `StaffUser.branch_id` is a single nullable column | there is no persisted "which branches may this person work in" list for non-doctors |
| The token carries **one** branch | `backend/identity/main.py:289` — the login response carries `"branch": user.branch_id` | every scope decision downstream sees exactly one branch |
| The runtime context mirrors it | `backend/common/auth.py:147–158` — `AuthContext.branch_id` | `apply_branch_scope` / `scoped_branch_id` narrow every read to it |
| Capability grants **can** already be per branch | `backend/common/auth.py:84` — `staff_capability_grants(capability, branch_id)`, where `branch_id IS NULL` means "every branch of the org" | the authorisation model is already branch-aware; the *session* is not |
| A doctor **can** already be assigned to several branches | `backend/common/models.py:425–456` — `doctor_branches(doctor_id, branch_id, room_id, consultation_fee_override, is_primary, status)`, unique per pair, exactly one `is_primary` | the assignment data R-3 needs **already exists** |
| Schedules and sessions are already per branch | `backend/common/models.py:503, 546` — `Schedule.branch_id`, `ScheduleSession.branch_id` | a doctor's two-branch week is already modelled |
| Queues are already per branch | `backend/common/models.py:931` — `QueueEntry.branch_id`, plus `date` and `doctor_id` | R-2's "queues stay separate" is the **current** data model, not a change |
| Foreign-branch access fails closed | `appointment/appt_filters.py`, the DR-SCOPE-01/02 scope helpers | the security behaviour to preserve, unchanged |

**The gap is narrow and specific:** the *data* for multi-branch work exists; the *session* carries one
branch and the *UI* has no way to say which one is active.


## 4. What R-1…R-4 would change, and what they would not

### 4.1 Would change

* **`/api/v1/me`** — returns the principal's **permitted branches**, computed server-side (for a
  doctor: `doctor_branches` where `status='active'`, unioned with `staff_users.branch_id` when set;
  for other staff: the branch they hold, or the organisation's branches where their grants are
  org-wide). Read-only, no secrets.
* **A branch-selection act** — either a re-issued token whose `branch` claim is the chosen branch, or a
  session record that carries it. Either way the value is **validated against the permitted set** and
  the switch is **audited** (who switched, from which branch, to which, when).
* **The UI** — a branch picker visible only when the principal has more than one permitted branch; a
  single-branch principal sees no change at all. Every screen that shows a queue, a day view or a
  dashboard reads the **active** branch and says which one it is.
* **DR-WORK-01's `by_branch`** — unchanged in shape; for a multi-branch doctor it becomes meaningful
  across the branches the principal may work in, rather than one.

### 4.2 Would **not** change

* **The tenant key stays `organization_id`.** No second tenant column is introduced (`.clinerules` §3).
* **No new queue entity.** R-2 keeps queues per branch as they already are.
* **No client-supplied branch is ever trusted.** The active branch is validated against the permitted
  set on the server for every request; a request naming another branch still fails closed with a
  **non-disclosing 404**, exactly as DR-SCOPE-01/02 established.
* **Existing single-branch users see no behaviour change** — one permitted branch, no picker, the same
  token shape in effect.

### 4.3 Schema consequence — stated honestly

* **Q:** does this need a migration?
* **A:** the core (R-1…R-3) **can** be implemented with **no schema change** — permitted branches are
  derived from `doctor_branches` ∪ `staff_users.branch_id`, and the active branch lives in the token or
  the session, not in a new table.
* **However:** a durable "last active branch" preference, a `staff_user_branches` table for
  **non-doctor** multi-branch staff (a receptionist working two branches), or an audit table for
  branch switches **would** be a schema change and therefore a **forward-only, idempotent Alembic
  migration** with its own approval. That is a Product Owner decision, not an implementation detail.

---

## 5. Options considered

| Option | Description | Verdict |
|---|---|---|
| **A — Branch-specific sessions (recommended)** | Token/session carries the active branch; picker backed by the permitted set; switch audited | Recommended: smallest change that solves the real problem, keeps one branch per request, needs no new tenant concept |
| **B — Multi-branch claim** | Token carries the *set* of branches; each request names one and the server checks membership | Workable, but every existing scope check must learn about a set; wider blast radius across eight services for no user-visible gain over A |
| **C — Client-side branch filter** | The browser filters a combined board | **Rejected.** It makes the UI the safety boundary (`.clinerules` §3 forbids exactly that) and would let a token read branches it has no business reading |
| **D — One login per branch** | A multi-branch doctor gets two accounts | **Rejected.** Two identities for one person breaks audit attribution, capability grants and the "who did this" answer |

---


## 6. Risks and open questions for the Product Owner

| # | Question | Why it matters |
|---|---|---|
| **Q-1** | Should a multi-branch doctor's token carry **all** their branches (Option B) or **one active** branch at a time (Option A)? | The core design decision; A is recommended |
| **Q-2** | Does a branch switch need its own audit event (`session.branch.switched`), and is a *reason* required? | `.clinerules` §3: denials are audited; switches are not denials, so this is a product choice |
| **Q-3** | May a **non-doctor** staff member (receptionist, assistant) work across branches, and if so is that a new table (migration) or a grant-only arrangement? | Determines whether a migration is needed at all |
| **Q-4** | Is the combined overview (R-4) wanted, and may it be **actionable**? | Recommended: read-only and labelled. An actionable combined board would reintroduce the ambiguity R-2 removes |
| **Q-5** | Cross-branch conflict rules (a doctor cannot be in two branches at once) — is travel time modelled? | No model exists today; out of scope unless the owner says otherwise |

---

## 7. Status and what this document does not authorise

* **Not implemented.** No code, no route, no component, no test, no migration.
* **Not approved.** This is a recommendation awaiting a Product Owner decision on **Q-1…Q-5**.
* **Not scheduled.** DR-WORK-03 begins only after that decision and only as a work package of its own;
  DR-WORK-02, DR-WORK-04 and DR-WORK-06 are likewise not to be started until their own semantics,
  approvals and permissions are settled.
* **No deployment consequence today.** DR-WORK-01 is safe to deploy without any part of this
  recommendation: its routes confine a doctor token to the branch the token carries, which is the
  current, documented behaviour.

---

## 8. Document control

* **Location:** `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`
  (`.clinerules` §11: a decision brief belongs in `decisions/`, matching the existing
  `AMSDP_MP-23_Operational_Reports_Decision_Brief_V1.0.md` and
  `AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`).
* **No migration**, no rename, no deletion; no existing document overwritten.
* **Indexed:** `docs/governance/AMSDP_Docs_Index_V1.0.md` — a `decisions/` row and **Revision 117**.
* **Companion:** `docs/deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` (§8 R-4,
  §14).
* **Governance compliance:** none of `.clinerules` §3's non-negotiables is relaxed by this proposal;
  R-3 and R-4 are designed so that the **server** decides, never the request body or the browser.

---

---

## 9. Product Owner decision — 2026-12-03 (appended; §1–§8 above stand as issued)

**This section's status:** **APPROVED — IMPLEMENTED — TESTED. Not deployed, not VERIFIED live, nothing
ACCEPTED** (acceptance is the owner's act). §1–§8 were not edited.

### 9.1 The decision

The Product Owner **approved DR-WORK-03** and named six required outcomes:

1. branch-specific appointment and queue tokens;
2. a branch picker showing only the branches assigned to the logged-in doctor;
3. separate branch-specific schedule, appointment and queue views;
4. an optional read-only all-branches overview;
5. no merging of actual queue entries across branches;
6. backend enforcement of branch assignment and access scope.

With two constraints that bound the work: **no database migration** without separate approval, and
**no seeding, mutation or deployment** of the Ubuntu demo environment without explicit approval. Both
were honoured: no migration, no seed, no deployment, and no schema change was needed — the assignment
data the brief identified in §3 was sufficient.

### 9.2 Q-1…Q-5 reconciled, with the source of each answer

| # | Answer | What it rests on | Consequence in the code |
|---|---|---|---|
| **Q-1** | **Option A** — one *active* branch per session, carried by the token | items 1 and 3, which speak of branch-specific tokens and branch-specific views | the chosen branch is re-issued as a token claim; no set-valued claim, so no existing scope check had to learn about a set |
| **Q-2** | **Refusals are recorded; switches are audited.** A refused branch is a denial, and the service-wide denial audit writes one `request.denied` row. A successful switch writes `session.branch.switched` with the previous and new branch | `.clinerules` §3 ("denials are recorded, never silently swallowed") plus item 6 | one audit action added; **a mandatory *reason* is not** — that half of Q-2 is still the owner's, recorded as **O-DRW03-1** |
| **Q-3** | **Deferred.** A non-doctor working across branches needs a new assignment table (a migration) or a grant-only arrangement, and no migration was approved | the approval's migration constraint | only the `doctor` role gains a second branch. A receptionist or assistant keeps the single branch their staff record holds — tested, not assumed |
| **Q-4** | **Yes — read-only, not actionable** | items 4 and 5 together | payload carries `read_only: true` and `actionable: false`, counts only (no patient rows), and each branch's queue is counted separately |
| **Q-5** | **Out of scope, unchanged.** No travel-time or cross-branch conflict model exists | item 5 says nothing about conflicts; §5's Q-5 verdict stands | a doctor can still be booked in two branches at the same minute. Nothing in this package pretends otherwise |

Nothing in §5's "Options considered" is reopened: **C** (client-side filtering) and **D** (one login
per branch) remain rejected, and the implementation is **A**, as recommended.

### 9.3 What was implemented

* `backend/common/branch_scope.py` (new) — **one** answer to "which branches may this person work
  in?", computed from `doctor_branches` (active rows, same organization) ∪ `staff_users.branch_id`;
  organization-wide for `org_admin` / `super_admin` / `platform.cross_org`.
* `GET /api/v1/me/branches` (organization service) — now returns that permitted set, so a doctor is
  offered their assignments. Additive fields only (`is_primary`, `source`, `is_staff_branch`).
* `POST /api/v1/staff/session/branch` (identity service) — validates the chosen branch against the
  permitted set and re-issues the token; a branch outside the set is the non-disclosing **404**. The
  successful switch is audited.
* `common/auth.py` — a **switched** doctor session is re-validated on every request, so revoking an
  assignment ends that session on the next call rather than at token expiry. A default session (the
  staff record's branch) costs no extra query and behaves exactly as before.
* `GET /api/v1/worklist/branches` (appointment service) — the read-only overview: per-branch today,
  per-status queue and 7/30/90-day pending windows, plus sums of figures. No patient data.
* Frontend — `lib/branch/context.js` (pure rules), the header picker (now a *server* act, offered only
  when more than one branch is permitted), `pages/branch-overview.js`, `POST`-free, and eight i18n
  keys in both languages. A new login clears the saved branch, so a stale session cannot send a
  `branch_id` its token does not hold.

Branch-specific **schedules, appointments and queues needed no service change at all**: those reads
already take their branch from the token (`apply_branch_scope`, `branch_accessible`,
`require_branch_access`), so an explicit active branch is what made them branch-specific.

### 9.4 Open items this decision does not close

* **O-DRW03-1** — whether a branch switch must carry a *reason* (Q-2's second half). The switch is
  audited with from/to; no reason field exists yet.
* **Q-3** — non-doctor multi-branch work, still needing a migration or a grant-only decision.
* **Q-5** — travel time and cross-branch conflict rules.
* A non-doctor session's branch claim is not re-validated per request: reassigning a receptionist's
  `staff_users.branch_id` leaves an already-issued token valid until it expires. That is the
  pre-existing behaviour, was not widened by this package, and is recorded rather than fixed silently.

### 9.5 Evidence

Implementation, test results, deviations and the publication record are in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§77**; the plan records the amendment in
`plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` **Appendix L (Amendment A-9)**. No file was
moved, renamed or deleted, so no migration-manifest entry is required.

---

## 10. Product Owner decision — 2026-12-04 (O-DRW03-2 approved; §1–§9 above stand as issued)

### 10.1 The decision

The Product Owner **approved O-DRW03-2**, and asked for it as its own work package:

> Implement organisation-wide dashboard behaviour for `org_admin`:
>
> * default to an organisation-wide overview across all branches belonging to the authenticated
>   organisation;
> * provide an optional branch selector for branch-specific operational views;
> * clearly label the active scope;
> * ensure dashboard tiles, appointment lists, upcoming totals and queue summaries consistently follow
>   the selected scope;
> * enforce organisation boundaries server-side;
> * preserve existing doctor branch-picker behaviour and branch-admin restrictions;
> * add backend and frontend regression tests, including organisations with multiple branches and
>   cross-tenant denial.

The same instruction asked for **D-W3-F1** (`test_dashboard.py`, the `queue.completed` assertion) and
**D-W3-F2** (the readiness assessment's defective marker 5) to be investigated before any assertion was
changed, with the correct test contract established first and no test weakened to obtain a green run;
for the marker to be corrected and its validation documented; for this brief, the roadmap, the execution
register and the Docs Index to be updated; for commits to be published under `.clinerules` §14; and for
**nothing to be deployed, migrated, seeded or written to the live Ubuntu database** without separate
authorisation.

### 10.2 What that changes in the product

* `org_admin`'s dashboard now **opens organization-wide** — every branch of its own organization — where
  it used to open on whichever branch the header context carried (§9.4 of the deployment record records
  the live measurement: **0** tiles against an organization with **30** appointments that day).
* The branch selector narrows the same figures on demand, and the screen states the scope it is showing,
  taken from the server's own answer.
* A **named branch that is not this organization's** is now the non-disclosing **404** on the dashboard
  and work-list reads, instead of `200` with zeros. That is the tenant boundary `.clinerules` §3 requires,
  and it closes the last place where an `org_admin` could ask about another tenant's branch and not be
  refused.
* **Unchanged, deliberately:** the doctor's branch picker and the branch-switch endpoint (DR-WORK-03),
  the branch-admin and receptionist confinement, the queue page's one-branch board, and the header's
  branch context (which remains the branch a *session* works in).

### 10.3 Open items this decision does not close

* **Q-3** (non-doctor multi-branch), **Q-5** (travel/conflict), **O-DRW03-1** (switch reason) — unchanged.
* **D-W3-5 remainder** — the inactive/revoked assignment refusal remains TESTED (SQLite), not verified
  live; proving it live needs a write that no approval covers.
* **R-2** — the duplicate Uttara branch row is still in the demo tenant, disclosed and not cleaned.

### 10.4 Evidence

`implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` (this work
package: the investigation, the change, the test results and the statuses kept distinct);
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§80**; the docs index revision that registers both.


