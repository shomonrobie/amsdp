# AMSDP — O-DRW03-1 decision brief: must a branch switch carry a reason? (V1.0)

**Date:** 2026-12-06
**Status:** **proposal only — nothing implemented, nothing deployed, nothing ACCEPTED.** This document asks the
Product Owner one question and states the options with their real costs.
**Open item:** **O-DRW03-1** — carried unchanged through register §93 → §99.
**Raised in:** `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`
§9.2 (Q-2) and §9.4.
**Governing rules:** `.clinerules` §1 (business behaviour needs a decision, not an assumption), §3 (audit
non-negotiables), §7 (evidence standard); Business Rules Parts VII–VIII and X.

## 1. The question

> **A doctor (or any multi-branch user) switches the branch their session acts in. Today the switch is audited as
> `session.branch.switched` with the previous and the new branch. Should the person also have to state *why*?**

That is the whole of O-DRW03-1 — Q-2's second half. The first half (*is a switch audited at all?*) was answered
**yes** and implemented in DR-WORK-03. This brief does not reopen it.

## 2. What exists today, precisely

| Fact | Evidence |
|---|---|
| The switch is one endpoint: `POST /api/v1/staff/session/branch` | `backend/identity/main.py:307` |
| Its request body is **only** the branch: `class BranchSwitchRequest(BaseModel): branch_id: str` | `backend/identity/models.py:139-140` |
| The branch requested is checked against the server-computed permitted set; anything else is the **non-disclosing 404** and is recorded as a denial | `backend/identity/main.py:346-356` |
| A successful switch writes **one** `session.branch.switched` row with `before.branch_id` / `after.branch_id`, the actor, the role and the new branch | `backend/identity/main.py:366-375` |
| That row already carries a `reason` — the **constant** `"session branch switch"`, not anything the person typed | `backend/identity/main.py:373` |
| Switching to the branch already active re-issues the token and writes **no** row | `backend/identity/main.py:366`; asserted by `backend/tests/test_doctor_multibranch.py:567` |
| The audit row is verified live to name previous → new for the actor | `var/drwork03/api.py:267-275` (B6, B7) |
| The frontend sends `{ branch_id }` and nothing else | `frontend/lib/branch/context.js:155-158`; `frontend/components/AppShell.js:114` |
| The endpoint's own docstring already says the requirement is **not** met: *"A reason is deliberately not required (Q-2's second half is still the Product Owner's to answer)"* | `backend/identity/main.py:333-334` |
| The `audit_events.reason` column exists and is already used elsewhere (cancellation, overbooking, queue reorder, corrections) | `backend/common/audit.py:33` |
| **No migration is needed** for any option below — the column and the helper exist | `backend/common/audit.py:29-51` |

So the accurate statement of the gap is narrow: *the audit row has a reason field filled with a constant.* Nothing
records **why this person needed to work in that branch at that moment**.

## 3. Why the question is worth answering now

It is not hypothetical. `docs/audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md` records that a
session was moved to a **dead branch** (`907face5-…`, zero rooms, zero doctors, zero schedules) by two audited
switches on **2026-12-04 at 17:34 and 17:40 UTC** — and the trail could show *that* it happened, and by whom, but
**not why**. Diagnosing it took a scheduling diagnosis, a dependency inventory and a retirement plan. A one-line
reason would have answered it in the audit row.

The second half of the answer is that the *cause* of that incident was not a missing reason but an **ambiguous
picker**: two branches, both labelled `Uttara Branch`, one of them empty. That defect is now fixed (O-DPICK1-4,
`Name · CODE`, deployed and verified 2026-12-06). So the honest framing for this decision is:

* reason capture is **diagnostic** — it helps *after* a wrong-branch session has done something;
* correct labels are **preventive** — they stop the wrong selection in the first place;
* a mandatory reason is **friction on a routine act**, and friction that buys nothing tends to be defeated by
  typing a letter.

## 4. What the Business Rules require, and what they do not

Read from `docs/product/AMSDP_Business_Rules_V1.0.md`. Reasons are required where a **business record changes**:
approval decisions (*"Audit requester, approver, timestamp, reason and before/after"*), authorised exceptions
(*"Require an authorized user and record a reason"*; *"CANCELLED (authorized exception with reason)"*), corrections
(*"correction with reason and audit entry"*), cancellation (*"Capture a cancellation reason"*), overbooking
(*"Every overbooking action requires a reason and audit record"*), and queue position/status changes
(*"Record previous/new position and status, actor, timestamp and reason"*).

**A branch switch changes no business record.** It changes which branch the *session* acts in; the permitted set is
recomputed server-side on every switch and, for a switched doctor, on every request. The rules therefore neither
require nor forbid a reason here — which is exactly why it is an owner decision rather than an engineering one.

`.clinerules` §3 is satisfied either way: the switch is audited, and a *refused* switch is a recorded denial
(`request.denied`), one row per refusal.

## 5. The options

**A — Mandatory reason (server-enforced).** The endpoint requires a non-empty `reason`; a switch without one is
`422` and the audit row carries it.
*Value:* every switch is explainable. *Cost:* the act that today is one native `<select>` change becomes a
two-step dialog for **every** switch, including the routine "I am at my other clinic today". Two i18n keys
minimum in both languages; a new component or modal state in `AppShell`; the five frontend tests and six backend
test references that touch the switch payload must move; the live verifier and the DR-WORK-03 API probe
(`var/drwork03/api.py`, which posts `{branch_id}`) fail until updated. *Risk:* a mandatory free-text field with no
supervisory consumer degrades into `"x"` — and then the audit is *worse* than a null, because it looks like
information.

**B — Optional reason, offered but not demanded.** `BranchSwitchRequest` gains `reason: str = ""` (trimmed,
bounded, e.g. 200 chars). The picker keeps working exactly as today — one control, no dialog; an optional note
lets a person add context when there is any. The audit row records `reason` when supplied, the present constant
when not.
*Value:* zero friction on the routine act, plus the diagnostic information an incident actually needs, plus a
place for a future policy to attach to. *Cost:* the smallest of any option — one optional model field, one audit
argument, one optional input, both languages, tests updated only where they assert the constant.

**C — Status quo (no reason).** The audit keeps the constant.
*Value:* no friction, no code. *Cost:* the next unexplained switch is diagnosed the way the last one was — by
investigation. This is not "doing nothing" so much as deciding that **from/to plus actor is the required standard
of evidence for a scope act**.

**D — Categorical reason (mandatory, short list).** e.g. *scheduled clinic elsewhere* / *covering for a colleague* /
*administrative task* / *other (note)*. *Value:* cheap to answer, queryable, no free-text mining and no personal
data. *Cost:* more than B — a control inside a dialog, both languages, and a stored vocabulary that must stay
stable so old rows remain interpretable; and the categories are a product judgement that may be wrong on day one.

**Rejected without further analysis — E: a reason only for `org_admin`/`super_admin` switches.** Role does not make
the *reason* more or less necessary, and a role-dependent audit shape makes every auditor's query two queries. If A
or D is chosen, it should apply to everyone the endpoint serves.

## 6. Recommendation

**B — optional reason — unless the owner wants the switch to be an exception that must be justified (then D).**

Why B:

1. **It is the only option that improves the trail without taxing a routine, reversible, non-destructive act.** The
   doctor's clinic day is this endpoint's intended use; a mandatory justification there is ceremony.
2. **It survives the "letter x" failure mode.** An empty reason is honest; a coerced `"x"` is misleading. The
   evidence standard (§7) prefers an absence it can name to a field it cannot trust.
3. **It is additive and reversible.** No migration, no vocabulary to freeze, no old row reinterpreted. If D is later
   wanted, B's field is where the categorical value would live.
4. **The real fix for the incident that motivated this item is already shipped.** O-DPICK1-4 removed the ambiguity
   that made the wrong selection possible; a *mandatory* reason on top of correct labels would be paying twice.

**If the owner's answer is A or D**, the recommendation is to say so explicitly **and** to accept that the branch
picker stops being a one-gesture control — that is a genuine product trade, not an implementation detail.

## 7. If approved — what would change, and what would not

Would change (B): `backend/identity/models.py` (one optional field, bounded and trimmed);
`backend/identity/main.py` (pass the supplied reason to `record_audit`, keeping the constant as the fallback and a
docstring that records the decision rather than the deferral); the picker's optional note
(`frontend/components/AppShell.js`; `frontend/lib/branch/context.js::switchPayload`, which today returns
`{ branch_id }` and would return `{ branch_id, reason }` only when there is one); two i18n keys in **both**
languages; the tests that assert the switch payload and the audit row; and the register and index as usual.
**No migration** — `audit_events.reason` already exists.

Would **not** change under any option: the server-side permitted set, the non-disclosing **404**, one
`request.denied` row per refusal, no audit row for a no-op switch, and the token re-issue semantics. A reason would
never be an authorisation input — it is recorded, never consulted.

## 8. The decision requested

One answer, in the owner's words:

1. **A** — mandatory reason; 2. **B** — optional reason; 3. **C** — status quo (from/to plus actor is the standard);
4. **D** — mandatory categorical reason, with a note for *other*.

Plus, only if A or D: whether the text may be free-form (and therefore possibly personal — a retention question
follows), and whether the requirement applies to every switch or only to the first switch of a session or day.

## 9. What this brief is not

No code was written, no endpoint changed, no test altered, no database touched, no deployment made. Nothing here is
**ACCEPTED**; **O-DRW03-1 remains open** until the owner answers §8. Q-3 (non-doctor multi-branch) and Q-5
(travel/cross-branch conflict) are untouched.

## 10. References

* `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` §9.2 (Q-2), §9.4.
* `docs/audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md` — the unexplained switches that make
  the question concrete.
* `docs/deployment/AMSDP_O_DPICK1_4_Deployment_and_Live_Verification_Record_V1.0.md` — the label fix that prevents
  the *cause* rather than diagnosing its effect.
* `docs/product/AMSDP_Business_Rules_V1.0.md` — reasons required for business-record acts.
* `.clinerules` §3, §7; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §99.

*End of decision brief — awaiting the Product Owner's answer to §8.*
