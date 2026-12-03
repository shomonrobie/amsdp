# AMSDP — DR-WORK-03: Multi-Branch Tokens, Branch Queues and a Branch Picker — Decision Brief V1.0

**Version:** 1.0
**Date:** 2026-12-03
**Related work package:** DR-WORK-03 (multi-branch scheduling), raised by DR-WORK-01
**Status:** **RECOMMENDATION RECORDED — NOT APPROVED, NOT IMPLEMENTED, NOT SCHEDULED.**
Nothing in this document has been built, migrated, seeded or deployed. It records a recommendation for
a Product Owner decision and stops there.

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
