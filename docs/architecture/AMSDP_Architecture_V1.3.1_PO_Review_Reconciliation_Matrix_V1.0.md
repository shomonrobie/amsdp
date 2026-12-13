# AMSDP — Architecture V1.3.1: PO Review Reconciliation Matrix

**Document ID:** `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md` (Revision 5)
**Companion change log:** `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md`
**Predecessor matrix:** `docs/architecture/AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` — **not superseded, not superseding**
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This matrix **reconciles**; it approves nothing and decides nothing.

---

## 1. Purpose, scope and method

### 1.1 What this matrix is for

The V1.3 matrix reconciled Architecture V1.3 against the approved baseline **decision by decision**. This matrix does
a narrower and different job: it reconciles Architecture V1.3.1 against the **three consistency defects the Product
Owner identified in review of V1.3**, element by element, so that a reviewer can check each required correction line
by line rather than re-reading the document.

It asks, for every element the review required: **is it now true in the document, is it true only under a registered
open matter, and what exactly in the document makes it true?** It does not re-audit sections the three corrections do
not touch.

### 1.2 What was reconciled, and against what

| Reconciled | Against | Where |
|---|---|---|
| The nine required elements of correction **A** (patient-account lifecycle) | the review's "required design direction", items 1–9 | §3 |
| The four required elements of correction **B** (challenge ownership uniqueness) | the review's "document" list | §4 |
| The seven required elements of correction **C** (idempotency body nullability) | the review's "preserve the critical guarantee" list | §5 |
| The `POB` decisions the three defects actually put at risk | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` | §6 |
| The 14 open matters, `Q-A`…`Q-N` | V1.3.1 §W.6 | §7 |

### 1.3 Verdict vocabulary

| Verdict | Meaning |
|---|---|
| `RESOLVED` | The required element is satisfied in V1.3.1 without qualification |
| `RESOLVED — CONSERVATIVE` | Satisfied by adopting the **more restrictive** of two readings the baseline allows; the looser reading is registered as an open matter rather than assumed |
| `RESOLVED — OPEN ITEM` | Satisfied as a design, but a defined part of it depends on a registered `Q-*` decision |
| `PARTIAL` | Satisfied in part; the missing part is named |
| `NOT RESOLVED` | Not satisfied — a defect in V1.3.1, and a finding more important than this matrix's verdict |

### 1.4 Precedence and evidence level

The baseline governs; this matrix is a reading of V1.3.1 against it and has **no authority of its own**. Every location
cited was opened in V1.3.1 in this session.

**Nothing was run**: no code, no migration, no query, no service, no test, no container, no deployment. Every `CHECK`,
index and constraint described in V1.3.1 is a **design statement** until an approved migration creates it, and no
statement here converts a documented rule into a verified one (`.clinerules` §7). This matrix is
**`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**.

---

## 2. Verdict summary

| Group | Elements | `RESOLVED` | `RESOLVED — CONSERVATIVE` | `RESOLVED — OPEN ITEM` | `PARTIAL` | `NOT RESOLVED` |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| **A** — patient-account lifecycle | 9 | 8 | 1 | 0 | **0** | **0** |
| **B** — challenge ownership uniqueness | 4 | 4 | 0 | 0 | **0** | **0** |
| **C** — idempotency body nullability | 7 | 7 | 0 | 0 | **0** | **0** |
| **Total** | **20** | **19** | **1** | **0** | **0** | **0** |

**Reading the summary.** The single `CONSERVATIVE` verdict is `A/5` — the *no-match* branch of linkage, where the
document adopts "staff create the patient record" and registers `Q-N` instead of deciding it. No element depends on an
open matter for its **design**; the open matters that remain (`Q-A`, `Q-K`, `Q-L`, `Q-M`, `Q-N`) limit what can be
**exercised or verified**, and each is named where it bites rather than being folded into a verdict.

**Why so few `OPEN ITEM` verdicts, stated plainly.** V1.3's matrix used that verdict because the *baseline itself*
left sub-questions open. Here the three defects were internal inconsistencies, not missing decisions: once a reading
is chosen that satisfies `POB-13`/`POB-14`/`POB-15`/`POB-17`, the element is resolved, and the only residual is the one
genuine open question (`Q-N`), which is narrower than an `OPEN ITEM` verdict would suggest — it affects one onboarding
branch, not the state model.

**No element is `PARTIAL` or `NOT RESOLVED`.** If a reviewer finds one, that is a defect in V1.3.1 and the finding is
more important than this matrix's verdict.

---

## 3. Correction A — the patient-account lifecycle

The review's defect: `patient_id` declared `NOT NULL` while an account may exist before linkage; ambiguous matches
"remaining pending" while the state rules do not distinguish contact verification from patient-record linkage.

| # | The element the review required | Where V1.3.1 satisfies it | Verdict | What changed, in one line |
|---|---|---|---|---|
| `A/1` | Determine whether `patient_id` must be nullable before linkage, and document the nullability, the foreign-key rules and the uniqueness implications | §I.7.2 schema block and its four numbered reasons; §N.2 `M-13`; §N.2 note on the two extra objects | `RESOLVED` | `patient_id` is **`NULL` until linkage is resolved**; a **composite FK** `(organization_id, patient_id) → patients (organization_id, id) ON DELETE RESTRICT` makes the same-organisation rule a database fact; the "one account per patient record" rule is a **partial** unique index over linked rows, so unlinked accounts are deliberately unconstrained by it |
| `A/2` | Define distinct states or explicit facts for: contact unverified; contact verified but linkage unresolved; linked and eligible for activation; disabled or locked | §I.7.6 five-state table; §I.7.2 `ck_patient_status`; §I.7.3 state row | `RESOLVED` | Five states — `pending_verification`, `pending_patient_link`, `active`, `disabled`, `locked` — with meaning, `patient_id` state, `contact_verified_at` state, whether each authenticates, and how each is entered and left. The `CHECK` makes any other value impossible |
| `A/3` | Do not treat contact verification as proof that a particular patient record belongs to the person | §I.7.1, §I.7.2 rule 3, §I.7.5 step 5, §I.7.6 | `RESOLVED` | Two separate columns (`contact_verified_at`, `patient_link_confirmed_at`); linkage matches on the **verified** identifier only, never the one supplied at registration; §I.7.5 step 5 states that verification proves possession of the destination, not ownership of a record |
| `A/4` | Do not permit login or appointment booking until all required activation conditions are satisfied | §I.7.6 activation predicate; §I.7.3; §I.7.5 step 3 | `RESOLVED` | One predicate, written once: `status='active'` **and** verified contact **and** `patient_id` **and** confirmed link **and** the organisation flag. `require_patient` applies all of it; both pending states return the ordinary generic login refusal, so login is not an oracle; booking derives `organization_id` and `patient_id` from the account |
| `A/5` | Define how an unambiguous match, no match, and multiple matches are handled | §I.7.2 linkage rule; §I.7.6 three-outcome table | `RESOLVED — CONSERVATIVE` | One match → link and activate. Several matches → `pending_patient_link`, never a tie-break, audited as `patient_account.link_ambiguous`. No match → `pending_patient_link`, resolved by staff; the looser alternative (self-service creates the record) is **registered as `Q-N`**, not assumed |
| `A/6` | Define the staff confirmation operation and its authorisation and audit requirements | §I.7.6 staff-confirmation table; §I.7.3 staff-confirmation row | `RESOLVED` | `POST /api/v1/patient-accounts/{account_id}/link`, `patient.update` capability, same organisation only (`404` otherwise), preconditions on state and verified contact, one `UPDATE`, `409` on a record that already owns an account or on `LINK_NOT_PENDING`, audit `patient_account.link_confirmed` with actor/account/patient/resolution kind and **no contact value** |
| `A/7` | Ensure the account cannot become active without a valid patient-record link | §I.7.2 `ck_patient_active_requires_link`; §I.7.6 activation predicate; §V `WPA-15` | `RESOLVED` | A database `CHECK` refuses `status='active'` unless `contact_verified_at`, `patient_id` **and** `patient_link_confirmed_at` are all set; `ck_patient_link_facts_together` refuses a half-written link; the acceptance criterion tests the `CHECK` directly |
| `A/8` | Define safe re-enable behaviour and duplicate prevention | §I.7.2 re-enable paragraph; §I.7.3 rows; §I.7.6 | `RESOLVED` | The organisation switch rewrites **no account row** (it is an enforcement point), and per-account `disabled` is a separate administrative act; re-enable returns the account to `active` while its linkage facts are intact; the existing account is found by `(organization_id, patient_id)` or by the verified identifier, so no second account and no second patient record is created |
| `A/9` | Update all affected acceptance criteria and migration descriptions | §V `WPA-15`; §Q.2 `WPA-15`; §N.2 `M-13`; §N.5; §X.2; §U.2 `WPA-15` | `RESOLVED` | Acceptance now names the five states, the three `CHECK`s and the staff-confirmation behaviour; thirteen lifecycle tests are named; `M-13` is described as creating the nullable column, composite FK, partial index and three `CHECK`s, plus the two objects outside the table; `M-13`'s rollback row states what the drop removes |

**What is still open inside A:** `Q-N` (may self-service create the patient record when no match exists?) — it blocks
one onboarding branch; `Q-H` (cross-organisation patient identity) remains deferred and is untouched; `Q-K` (whether a
self-service-disabled organisation still offers staff-assisted *verification*) is unchanged.

---

## 4. Correction B — the verification-challenge ownership namespace

The review's defect: the live-challenge uniqueness expression used `COALESCE(staff_user_id, patient_account_id)`, so a
staff identity and a patient account could collide merely because their identifiers happened to have the same value.

| # | The element the review required | Where V1.3.1 satisfies it | Verdict | What changed, in one line |
|---|---|---|---|---|
| `B/1` | The exact corrected uniqueness key | §I.3 `uq_challenge_live_owner`; §N.2 `M-3b` | `RESOLVED` | `CREATE UNIQUE INDEX uq_challenge_live_owner ON account_verification_challenges (owner_kind, COALESCE(staff_user_id, patient_account_id), purpose) WHERE consumed_at IS NULL AND superseded_at IS NULL` |
| `B/2` | The requirement that exactly one owner reference is populated | §I.3 `ck_challenge_one_owner`; the three-fact table | `RESOLVED` | The `CHECK` requires `staff_user_id` for `owner_kind='staff'` and `patient_account_id` for `owner_kind='patient'`, and forbids the other being set — which is what makes the `COALESCE` unambiguous rather than luck |
| `B/3` | The relationship between owner type, owner identifier and challenge purpose | §I.3 explanation and three-fact table | `RESOLVED` | The uniqueness scope is *namespace, owner, purpose*: `owner_kind` selects the namespace, the owner column identifies the principal within it, and `purpose` separates `registration` from `contact_change` so two legitimate intents can be live at once |
| `B/4` | The effect on staff and patient verification flows | §I.3 effect paragraph; §I.4; §V `WPA-7`; §Q.2 `WPA-7` | `RESOLVED` | Staff and patient live challenges are independent; resend supersedes **within** one owner's own namespace and purpose only; neither flow can block, throttle or supersede the other; three named tests cover the collision case, the same-namespace supersession, and the owner-kind/column correspondence |

**What was deliberately not changed.** The provider-independent adapter, the TTL, the attempt counter, the
constant-time comparison, the single-use rule and the consumption transaction are untouched; **no SMS or email provider
is selected**, and `Q-A` remains open exactly as before.

---

## 5. Correction C — idempotency response-body nullability

The review's defect: `provisioning_idempotency.response_body` declared `NOT NULL`, while the retention section permits
setting it to `NULL` after an approved retention window.

| # | The element the review required | Where V1.3.1 satisfies it | Verdict | What changed, in one line |
|---|---|---|---|---|
| `C/1` | Update the schema definition so its nullability agrees with the documented future pruning rule | §J.3 store table; §J.3.3 rules; §N.2 `M-14` | `RESOLVED` | `response_body jsonb NULL`, plus `CHECK (response_body IS NOT NULL OR body_pruned_at IS NOT NULL)` and `CHECK (body_pruned_at IS NULL OR body_pruned_at >= created_at)` — the constraint now says exactly what the retention rule says |
| `C/2` | The idempotency row is never deleted by a retention process | §J.3.3; §X.2 `M-14`; §Q.2 `WPA-8` | `RESOLVED` (carried, unchanged) | No `expires_at`, no timer, no housekeeping job, no delete path; the only permitted retention action is `response_body = NULL` with `body_pruned_at` set; the named test `test_successful_idempotency_row_is_never_deleted` remains the acceptance check |
| `C/3` | The unique key scope remains `(staff_user_id, operation, idempotency_key)` | §J.3 store table; §J.3.2; §N.2 `M-14` | `RESOLVED` (carried, unchanged) | The triple and its unique index are unchanged by this revision |
| `C/4` | Same key and same canonical payload replays the original result; same key and different payload returns `409` | §J.3 case table; §J.3.1 canonicalisation | `RESOLVED` (carried, unchanged) | Replay reconstructs the stored status from `organization_id` when the body was pruned and marks `body_pruned: true`; a different `payload_hash` is `409 IDEMPOTENCY_KEY_REUSED` with the denial audited |
| `C/5` | Pruning a response body must never permit a second organisation to be created | §J.3.3; §J.2 step 1.5 | `RESOLVED` | The lookup happens on the triple **before** any creation step, and the row survives pruning; a pruned replay creates nothing, and `organization_id` is what answers "did my earlier request create a tenant, and which one?" |
| `C/6` | `status_code`, `organization_id` and `payload_hash` remain available to enforce replay safety | §J.3 store table | `RESOLVED` | All three are outside the retention rule and are never pruned; only `response_body` is affected, and only after `body_pruned_at` is recorded |
| `C/7` | The default is to retain the body indefinitely until a period is approved; do not choose a period or implement pruning | §J.3.3 rules; §W.6 `Q-L` | `RESOLVED` | `Q-L` remains open and unanswered; no job, timer, endpoint or procedure prunes a body; the nullability is explicitly described as a **future allowance**, not a behaviour of this revision |

---

## 6. The `POB` decisions the three defects actually put at risk

The V1.3 matrix's 26 verdicts stand and are **not restated here**. This section records the four decisions the three
defects touched, and states plainly what was and was not re-audited for the rest.

| Decision | The requirement | What the defect had put at risk | Where V1.3.1 satisfies it | Verdict |
|---|---|---|---|---|
| `POB-13` | Configurable patient accounts and self-service; **disable is not erase**; re-enabling must not duplicate | The `NOT NULL` patient link plus a verification-only-activation rule made an ordinary account lifecycle unrepresentable, and the design had the organisation switch rewriting every account's state | §I.7.1–§I.7.3, **§I.7.6**; the flag is the enforcement point and rewrites no account row; the existing account is reused by `patient_id` or verified identifier | `RESOLVED` |
| `POB-14` | Patient privacy boundary — no clinical access | An unlinked-but-`active` account would have had `patient_id` semantics no route could rely on; the link is now a precondition of `active`, so every patient route has a guaranteed non-null tenant and patient | §F.3.1, §I.7.6 activation predicate, §V | `RESOLVED` |
| `POB-15` | Provider-independent verification; verified contact **before activation**; staff-assisted flows unblocked | V1.3 conflated "verified" with "linked", so "verified contact required" was doing work it could not do; the two facts are now separate columns with separate writers | §I.3, §I.7.5, §I.7.6; correction **B** also removes a collision that could refuse a legitimate patient challenge | `RESOLVED` |
| `POB-17` | Provisioning idempotency, replay, `409` on payload change, exactly-once effects | The declared `NOT NULL` body contradicted the documented pruning rule — the store could not both keep its promise and be pruned as described | §J.3, §J.3.3, `M-14`; the row and its integrity fields are never pruned, and only the body may become `NULL` after recorded pruning | `RESOLVED` |

**The other 22 decisions.** They are **not re-audited line by line** in this revision, and this matrix does not claim
that they were. What it does claim, and what a reviewer can check:

1. No edit made by this revision changes a statement those 22 decisions rest on — the full list of edited sections is
   §3.1–§3.4 of the change log, and it is short enough to read.
2. The edits that touch shared material are limited to the patient-account row (§G.9), the patient bullet in §I.2, the
   challenge index in §I.3, the abuse-table row in §I.4, and the patient/idempotency rows of §V, §Q.2, §N.2, §X.2 and
   §U.2 — each of which names the decision it serves (`POB-13`, `POB-15`, `POB-17`).
3. The V1.3 matrix's verdicts for those 22 decisions therefore stand **as readings of V1.3**, and V1.3.1 left them
   alone. The `D` rulings that mention the touched objects (`D-3` platform plane, `D-4` nullable organisation, `D-5`
   identifiers, `D-8` managed organisation) are unchanged: correction **B** changes a uniqueness key, not who may hold
   a challenge or what an identifier means.

**One further honesty point.** `POB-13` is satisfied under an **interim reading** on one branch: when a verified contact
matches no patient record, a staff member creates it (`Q-N`). That is the conservative reading of a decision that does
not say who may create a patient record; it is labelled interim in §I.7.6 and §W.6, and the Product Owner can change it
without touching the state model.

---

## 7. The 14 open matters, and what the corrections changed about them

V1.3 registered thirteen. V1.3.1 registers **fourteen**: `Q-N` is new, and it is new *because* the patient-account
correction could not be completed honestly without it. The other thirteen are unchanged in substance.

| ID | The question, in one line | Effect of these corrections | Status | What it blocks |
|---|---|---|---|---|
| `Q-A` | Which email/SMS provider, with which credentials and coverage? | none — the adapter design is untouched | `OPEN` | only the `VERIFIED` state of `WPA-7`/`WPA-15` |
| `Q-B` | Is `docs/chatgpt/` a ratified home for planning documents? | none | `OPEN` — documentation governance | nothing here |
| `Q-C` | Which existing `assistant` row becomes which assisting role? | none | `OPEN` | `WPA-14`'s completion, `M-12` |
| `Q-D` | Does `amsdp_admin` outrank `org_admin`? | none | `OPEN` | `WPA-6`'s acceptance |
| `Q-E` | What does `organizations.facility_type` actually store? | none | `OPEN` | `WPA-14`'s per-type policy |
| `Q-F` | Exclusion constraint, or explicit decline? | none | `OPEN` | the strength of `G-I1` |
| `Q-G` | Is BMDC a gate on doctor activation or a record? | none | `OPEN` | the shape of doctor onboarding |
| `Q-H` | Is a cross-organisation patient identity wanted? | **reinforced**: the per-organisation link model of §I.7.6 makes a global identity a deliberate future design, not an accident | `OPEN` — deferred | a future patient-identity decision |
| `Q-I` | Is a dedicated test database authorised? | none | `OPEN` | **all** database-backed test execution, including the new `CHECK`s |
| `Q-J` | Are the data acts authorised, and in what order? | none — `M-13` remains schema-only, so no patient data act is added | `OPEN` | `WPA-4`, `WPA-6`, `WPA-14` completion |
| `Q-K` | Does a self-service-disabled organisation still offer staff-assisted verification? | none — §I.7.3 keeps staff flows unblocked | `OPEN` | the shape of staff-assisted registration |
| `Q-L` | How long is the provisioning response body retained? | **narrowed to body fidelity only**: nullability now agrees with the rule, and nothing else about the store is affected | `OPEN` | nothing: the exactly-once guarantee holds for any value |
| `Q-M` | Does the MVP console surface suspend/lift? | none | `OPEN` | the admin UI shape and one endpoint |
| `Q-N` | **May a verified contact with no matching patient record create it through self-service?** | **NEW in V1.3.1**, created by correction **A** | `OPEN` | one `WPA-15` onboarding branch (the *no-match* path) |

**None of the fourteen blocks the review of this architecture.** Each row states what it blocks, so the Product Owner
can approve V1.3.1 while knowing exactly which package each question gates. `Q-N` exists because inventing an answer
would have been the failure, not registering the question.

---

## 8. Product Owner acceptance

A reviewer can accept the architecture by initialling the statements they agree with. This block is **blank on
purpose** — an agent must not fill a signature line.

| # | Statement to be accepted | Initials / date |
|---|---|---|
| 1 | The three corrections `A`–`C` are the **complete** set of changes V1.3.1 was asked to make | ______ |
| 2 | Correction `A` resolves the patient-account lifecycle: `patient_id` nullable until linkage, five distinct states, one activation predicate, staff confirmation authorised and audited (§I.7.2, §I.7.6) | ______ |
| 3 | Contact verification is **not** treated as proof that a patient record belongs to the person; ambiguous matches never auto-link (§I.7.2, §I.7.5, §I.7.6) | ______ |
| 4 | No patient login or booking is possible until every activation condition holds, and `active` without a link is refused by a database `CHECK` (§I.7.2, §I.7.6, §V) | ______ |
| 5 | Correction `B` resolves the challenge-namespace defect: the key is `(owner_kind, owner, purpose)`, exactly one owner column is populated, and staff and patient flows cannot collide (§I.3, `M-3b`) | ______ |
| 6 | Correction `C` resolves the idempotency defect: `response_body` is nullable **only** with `body_pruned_at` recorded, the row is never deleted, and no pruning or retention period is implemented (§J.3, §J.3.3, `M-14`) | ______ |
| 7 | The four decisions the defects touched (`POB-13`, `POB-14`, `POB-15`, `POB-17`) are satisfied, and no decision was changed, added or re-interpreted (§6) | ______ |
| 8 | All 20 required elements are resolved — 19 `RESOLVED`, 1 `RESOLVED — CONSERVATIVE`, none `PARTIAL`, none unresolved (§2–§5) | ______ |
| 9 | `Q-N` is correctly registered rather than silently decided, and the conservative reading it adopts is acceptable until a ruling is given (§7) | ______ |
| 10 | V1.3 and its three companion documents remain unmodified, and V1.2/V1.1/V1.0 remain unmodified (§Z.3 of the architecture; §6 of the change log) | ______ |
| 11 | The Docs Index omission is understood: V1.3.1 and its three companion documents are **not yet indexed**, and an index task is required after this review (§Z.4 of the architecture) | ______ |
| 12 | No implementation is authorised by this approval: `WPA-1` and every package need their own authorisation, and every migration and data act needs its own approval | ______ |

**Decision:**  ☐ `APPROVED`   ☐ `APPROVED WITH AMENDMENTS` (listed below)   ☐ `REJECTED` (reasons below)

**Amendments, conditions or reasons:**

```
(Product Owner to complete)



________________________________________          ____________________
Product Owner signature                          Date
```

---

## 9. Stop

This matrix is evidence of a **documentation act and of a reading**. It confers no approval, authorises no
implementation, migration, data act, deployment or publication, and closes no open matter.

Until the Product Owner completes §8, V1.3.1 stays **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**, `WPA-1` stays
unauthorised, `Q-N` stays open, and the Docs Index keeps recording an earlier revision as current for this
architecture.

**End of document.**
