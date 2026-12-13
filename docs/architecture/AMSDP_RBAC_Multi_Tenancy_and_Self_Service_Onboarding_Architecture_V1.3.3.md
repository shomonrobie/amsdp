# AMSDP — RBAC, Multi-Tenancy and Public Self-Service Onboarding Architecture

**Document ID:** `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3`
**Version:** 1.3.3 (Revision 7)
**Programme:** AMSDP Role-Based Access Control, Multi-Tenancy, Organisation Administration and Public Self-Service Registration
**Work package:** **WPA-0 — Architecture and Implementation Scope Assessment (Gate 0)**
**Date:** 2026-12-11
**Author:** Cline (agent), on the Windows development workstation
**Assessed revision:** `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a`, branch `hackathon-mvp` — **unchanged by this revision**: V1.3.2 read no new application source, so every `path:line` claim it inherits is the one V1.2 verified at that revision
**Predecessor:** `..._Architecture_V1.3.2.md` (Revision 6, **preserved unchanged**); `..._Architecture_V1.3.1.md` (Revision 5, **preserved unchanged**); `..._Architecture_V1.3.md` (Revision 4, preserved unchanged); `..._Architecture_V1.2.md` (Revision 3, preserved unchanged); `..._Architecture_V1.1.md` (Revision 2, preserved unchanged); `..._Architecture_V1.0.md` (Revision 1, preserved unchanged)
**Decision authority for the content:** **`POB-27`** — the Product Owner's mandatory-mobile and SMS-first authentication instruction of 2026-12-11, recorded at `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md`, which **supersedes parts of `POB-15` and `POB-23`** and is applied in full by this revision (§A.2d); plus the Product Owner decision baseline recorded at `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (Part B, `POB-01`…`POB-26`), the Product Owner's four-correction instruction of 2026-12-10 (§A.2a), the Product Owner's review of V1.3 of the same date (§A.2b) and the Product Owner's contact-verification wording instruction of 2026-12-11 (§A.2c). **This revision creates no PO decision of its own:** it applies `POB-27`, which the Product Owner issued and the agent recorded — not decided — and every question it cannot answer from that decision is registered as open in §W.6.
**Status:** **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**
**Correction scope of this revision (mandatory mobile and SMS-first authentication, and nothing else):** **`E`** — the Product Owner's instruction of 2026-12-11 (`POB-27`, recorded at `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md`) makes a **mobile number mandatory for every AMSDP user account**, makes **SMS OTP the required authentication method for signup and login**, states that **email is not an alternative to the mandatory mobile number and must never be a fallback that bypasses mobile verification or SMS OTP**, defers **the SMS provider module** to a separate later implementation package, and leaves **provider selection and configuration open** (§A.2d). Revision 6's contrary statements — mobile optional, email the MVP *alternative* — are corrected in §I.2, §I.3, §I.3.1, §I.4, §I.5, §I.6, §I.7, §M.4, §N.2, §P, §Q.2, §S, §U.2, §V, §W.1, §W.2 (`D-5.2`), §W.4 (`B-2`), §W.5 (`W-3`) and §W.6; the preference/availability/provider distinction of Revision 6 is restated as **four** separate facts (§I.3.1); and the provider-independent SMS delivery boundary is designed once in **§I.3.2**. All other sections are carried forward from V1.3.2 byte-for-byte except where a cross-reference had to be reconciled (§A.2d, change log §3). **No other decision is reopened, no provider is selected, no SMS delivery is implemented, and no statement in this document claims that SMS signup or login is operational.**
**Evidence status:** `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`
**Implementation:** **`IMPLEMENTATION: NOT AUTHORIZED`** — no package in this document may start before separate Product Owner approval, and approval of V1.3.3 is not that approval

**Approval overlay — Product Owner approval, 2026-12-11:** V1.3.3 is **`APPROVED` as a design** by the Product Owner under authorisation `AMSDP-PO-APPROVAL-WPA1-01`, recorded at `docs/decisions/AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0.md` and in §9 of `docs/architecture/AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md`. `Q-P` is **resolved** by `POB-28` points 1–7 (§5.1 of the matrix); `Q-A` and `Q-S` remain open; `Q-P`(c) — which identifier resolves an *ambiguous* mobile — is **carried forward as a recorded residual**, not claimed resolved (`POB-28` §E). The `Status`, `Evidence status` and `Implementation` lines above are **preserved as the state at revision**: they record what this document said before the approval and are not its current status. Approval of the design authorises **no application change**; the only implementation the same instruction authorises is the strictly read-only route inventory **`WPA-1`** (§U.1), and `WPA-7`/`WPA-13` remain gated on `Q-A`, `Q-S` and the not-yet-passing `GATE-TESTDB`. Approval does not move the evidence level: no statement in this document becomes `TESTED`, `VERIFIED` or `ACCEPTED` because a Product Owner approved it — approval is a decision, evidence is a measurement (`.clinerules` §7).

> **This is a Gate 0 document.** It changes no application code, no schema, no data, no configuration and no
> deployment. It ends at a stop: the next act is the Product Owner's, not the agent's.

---

## Table of contents

| § | Section | § | Section |
|---|---|---|---|
| A | Document control, authority and method | N | Database model and migration plan |
| B | Executive summary | O | Frontend impact |
| C | Current architecture, as built | P | Security threat assessment |
| D | Verified findings `MT-01`…`MT-12`, and `RV-01`…`RV-05` | Q | Test strategy |
| E | Existing role and capability inventory | R | Future subscription readiness |
| F | Target RBAC model | S | Deferred and out-of-scope items |
| G | Organisation, membership and assignment model | T | Protected files and owner work |
| H | Organisation context, sessions and switching | U | Implementation work packages |
| I | Identity, registration, contact verification, patient accounts | V | Acceptance criteria |
| J | Provisioning: transaction, idempotency and audit | W | Decisions, blockers, risks and open matters |
| K | Platform administration and support | X | Rollback and recovery |
| L | Administration boundaries | Y | Implementation and deployment boundaries |
| M | API surface | Z | Governance, compliance and verification performed |

---

## §A — Document control, authority and method

### A.1 Revision history

| Revision | Date | What it is | Status |
|---|---|---|---|
| **1 — V1.0** | 2026-12-09 | The Gate 0 assessment: `MT-01`…`MT-12` re-verified, target RBAC, membership and onboarding designed, `D-1`…`D-8` **requested** | `SUPERSEDED` by Revision 2. Preserved **byte-for-byte** as `..._V1.0.md`, published as `ca115ae` |
| **2 — V1.1** | 2026-12-09 | The eight `D-1`…`D-8` rulings recorded as `APPROVED`; every section they touch revised; blockers `B-1`…`B-8` registered; ADR-SAAS-014 reconciled without rewrite | `SUPERSEDED` by Revision 3 **for architecture content**; preserved **byte-for-byte** as `..._V1.1.md`. It was never approved by the Product Owner |
| **3 — V1.2** | 2026-12-10 | The 10 December 2026 PO decision baseline (`POB-01`…`POB-26`), the ten reconciliations its §7 requires, and the verified corrections of the joint review and its verification; the resulting contradictions resolved | `SUPERSEDED` by Revision 4 **for architecture content**; preserved **byte-for-byte** as `..._V1.2.md`. It was never approved by the Product Owner |
| **4 — V1.3** | 2026-12-10 | The four implementation-critical ambiguities the Product Owner identified — the membership lifecycle, patient contact verification, provisioning idempotency and retention, and suspension/revocation/history (§A.2a) — corrected in the architecture itself, with every affected cross-reference reconciled | `SUPERSEDED` by Revision 5 **for architecture content**; preserved **byte-for-byte** as `..._V1.3.md`. It was never approved by the Product Owner |
| **5 — V1.3.1** | 2026-12-10 | The three consistency defects the Product Owner's review of V1.3 identified — the patient-account lifecycle, the verification-challenge ownership namespace, and idempotency body nullability (§A.2b) — corrected in the architecture itself, with every affected cross-reference reconciled. Nothing else was changed | `SUPERSEDED` by Revision 6 **for architecture content**; preserved **byte-for-byte** as `..._V1.3.1.md`. It was never approved by the Product Owner |
| **6 — V1.3.2** | 2026-12-11 | The contact-verification channel wording the Product Owner identified as still inconsistent with `POB-15`/`POB-23` (§A.2c) — corrected in the architecture itself, with every affected cross-reference reconciled and the preference/availability/provider distinction stated once (§I.3.1). Nothing else was changed | `SUPERSEDED` by Revision 7 **for architecture content** — its wording correction stands, its decision content (mobile optional, email the MVP alternative) does not. Preserved **byte-for-byte** as `..._V1.3.2.md`; it was never approved by the Product Owner |
| **7 — V1.3.3** | 2026-12-11 | **This document.** The Product Owner's mandatory-mobile and SMS-first authentication instruction (`POB-27`, §A.2d) — applied throughout the identity, registration, contact-verification, login, data-model, API, security, package and acceptance sections, with the provider-independent SMS delivery boundary designed once (§I.3.2) and the SMS provider implementation recorded as deferred. Nothing else was changed | **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**. Not `APPROVED`, not `ACCEPTED`, not `IMPLEMENTED` |

**No version was overwritten.** V1.0, V1.1, V1.2, V1.3, V1.3.1 and V1.3.2 remain in the tree, byte-identical to the
versions the Docs Index records or their own revisions recorded: V1.3 remains byte-identical to the file Revision 4
produced, V1.3.1 to the file Revision 5 produced, and V1.3.2 to the file Revision 6 produced. All six remain the
historical evidence of what was designed and what was reviewed. V1.3.3 is a new versioned file: it was created as a
**byte-copy of V1.3.2** and then corrected, so the audit trail shows exactly what changed; the V1.3.2-to-V1.3.3 change
log records every substantive change with its reason and its section.

### A.2 Why this revision exists

Architecture V1.1 was **reviewed and found unapproved, materially incomplete and internally contradictory** in
specific, named places. Two artefacts establish that:

1. `docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` — 25 findings, `JR-01`…`JR-25`.
2. `docs/po-recovery/AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md` — an independent verification of those
   findings (21 confirmed correct, 4 partially correct, 0 confirmed error *as a finding*) plus 15 corrections to
   the report itself, `V-01`…`V-15`.

Independently of the review, the Product Owner issued a consolidated decision baseline on 10 December 2026 that
settles most of the questions the review had referred to him, and that requires ten specific reconciliations
before any revised architecture may be approved (baseline §7).

This document performs those reconciliations and folds in the verified corrections. It does **not** approve
itself, and it does not start any work.

### A.2a Why Revision 4 exists: four implementation-critical ambiguities

Revision 3 was a complete reconciliation of the baseline and of the joint review, and it was **still not
implementable without an implementer guessing** in four places. Each area below is a *contradiction inside V1.2*
rather than a missing decision: the baseline had settled the behaviour, and V1.2 described it in two ways at once.
The correction is, in every case, to choose the reading that satisfies the baseline and make the rest of the
document agree with it — never to reopen the decision.

| Area | The contradiction as V1.2 carried it | Corrected in | The resolution, in one line |
|---|---|---|---|
| **A** | `status` was called a cached label while the time predicate was called authoritative — yet `G-I1`'s uniqueness rested on `status='active'`; activation was said to need no scheduler while a *lazy promotion* ran in the assignment-write path; and rows were called "never rewritten" while scheduling and revocation update the predecessor row | §G.4, §G.5, §G.5.1, §G.6, §H.5, `M-10`, `WPA-4`, `WPA-5` | **One lifecycle**: the access predicate over **immutable assignment facts** is the only authority; `status` is a *derived label* no authorisation path reads; **four named transitions** are the only writers of lifecycle metadata; **one named operation** reconciles the label |
| **B** | Verified contact was required before a patient account could activate, but `M-3b` created `account_verification_challenges` and verification columns for **staff**, while `patient_accounts` had only `contact_verified_at` — no owner, channel, expiry, attempt, resend or one-time-consumption rule for a patient challenge existed | §I.3 (rewritten), §I.7.2, §I.7.5, `M-3b`, `M-13`, `WPA-7`, `WPA-15` | **One polymorphic challenge table with exactly one owner** (staff identity *or* patient account), a destination and channel the server selects, and an **atomic** consumption. *(Revision 4 wrote the patient branch as `contact_verified_at` and `status='active'` together; Revision 5 corrects that pairing — see §A.2b row **A**: verification writes `contact_verified_at` and resolves patient linkage in the same transaction, and `active` requires a confirmed link.)* |
| **C** | The approved replay rule was stated, but the store carried `expires_at` and "expiry housekeeping", so a **successful** record could be deleted and the replay guarantee then silently unavailable after an uncertain response; and the key was scoped to a person with no operation | §J.2, §J.3, §J.4, `M-14`, `WPA-8` | The key is scoped **person + operation**; the validated payload is **canonicalised before hashing**; **a successful record is never deleted**; retention affects *body fidelity*, never *existence*, and the duration is carried as an **open question** (`Q-L`) rather than invented |
| **D** | Scheduled change, effective-at-instant, immediate suspension, immediate revocation, natural end and historical retention were described in overlapping prose, with no statement of which field blocks access, what the next request sees, or which changes are audited | §G.5.2, §G.5.3, §G.4 (`G-I11`…`G-I14`), §H.5 | **Six situations, one table** (§G.5.2): what acts, what blocks access, what the next request sees, whether sessions die, what is audited, and what is reversible |

**What the corrections deliberately did not do.** They did not reopen `POB-01`…`POB-26`; they did not change a role,
a capability, a scope, a work-package boundary or a migration owner; and they added **no** scheduler, worker, queue,
cache or infrastructure dependency. Where a correction could only be completed by a decision the Product Owner has
not taken, the decision is **registered as open with a recommended interim rule** (§W.6) rather than written into the
design as though it were approved. Two questions were new in Revision 4 — `Q-L` (idempotency retention) and `Q-M`
(whether an administrative *suspension surface* ships in the MVP) — and two pre-existing ones, `Q-F` and `Q-K`, are
touched by these corrections without being closed.

**How to tell a correction from a rewording.** The change log
(`docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md`) assigns every change an identifier, a section and
a reason, and marks each one either **CONTRADICTION FIXED** (two statements could not both be true), **GAP FILLED**
(the design was silent where an implementer needed a rule), or **CROSS-REFERENCE** (a statement elsewhere had to be
made to agree). Nothing else was changed.

### A.2b Why Revision 5 exists: three consistency defects

The Product Owner reviewed V1.3 and found three places where the document's own statements cannot all be true at
once, or cannot be implemented without an implementer choosing between them. None is a missing decision: each is a
**consistency defect inside V1.3**, and the correction is to choose the reading that satisfies the approved baseline
(`POB-13`, `POB-14`, `POB-15`, `POB-17`) and make every other statement agree with it. This subsection is the register
of those three defects; the change log (`AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md`) records every edit made for
them.

| Area | The defect as V1.3 carried it | Corrected in | The resolution, in one line |
|---|---|---|---|
| **A** | `patient_accounts.patient_id` was `NOT NULL`, while §I.7.2 also described an account created and held `pending_verification` **before** linkage was determined, and §I.3 set `contact_verified_at` and `status='active'` in one statement — so "contact verified but patient record unresolved" had no representable state, and an account that could exist unlinked could not be stored | §I.2, §I.3, §I.7.2, §I.7.3, §I.7.5, **§I.7.6**, `M-13`, `WPA-15`, §V, §Q.2, §W.6 (`Q-N`) | `patient_id` is **`NULL` until linkage is resolved** and a **partial** unique index covers linked rows only; **five states** separate unverified contact, verified-but-unlinked, linked-and-active, disabled and locked; a **database `CHECK`** makes `active` without a verified contact *and* a confirmed link impossible; **verification is not identity proof**, so an absent or ambiguous match never auto-links and an authorised staff confirmation is the only resolution |
| **B** | The live-challenge uniqueness index keyed on `COALESCE(staff_user_id, patient_account_id)`, so a staff identity and a patient account whose identifiers happened to share a value would collide in one namespace | §I.3 (index and its explanation), §I.4, `M-3b`, `WPA-7`, §V, §Q.2 | The key is **`(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose)`**: the owner **namespace** is part of the uniqueness, alongside the exclusive-owner `CHECK` that makes exactly one owner column populated |
| **C** | `provisioning_idempotency.response_body` was `NOT NULL`, while §J.3.3 permitted `response_body = NULL` after an approved retention window — a declared constraint the documented future pruning rule would violate | §J.3 (store table), §J.3.3, `M-14`, §V, §Q.2, §W.6 (`Q-L`) | `response_body` is **nullable**, with a `CHECK` that it may be `NULL` **only** once `body_pruned_at` records the pruning; `status_code`, `organization_id` and `payload_hash` keep their guarantees forever; **pruning itself remains out of scope** and no retention period is chosen |

**What Revision 5 deliberately did not do.** It did not reopen `POB-01`…`POB-26` or `D-1`…`D-8`; it changed no role, no
capability, no scope, no work-package boundary and no migration **owner**; it introduced no new dependency, no
scheduler, no worker and no cache. It corrected the four places inside `WPA-7`, `WPA-8` and `WPA-15` where the affected
acceptance criteria, test names and migration descriptions repeated the defective statements, so that the schema, the
lifecycle, the acceptance criteria and the tests now say the same thing.

**One question became unavoidable and is registered, not decided.** Whether a **verified contact with no matching
patient record** may create that patient record through self-service, or must wait for a staff member to create it,
is not settled by `POB-13`/`POB-15`. Revision 5 adopts the **conservative** reading — self-service does not create
patient records in this revision — because the alternative duplicates records whenever a patient record carries a
different contact value from the one verified (`POB-13` forbids creating duplicate patient records). The question is
registered as **`Q-N`** (§W.6), with what it blocks; it blocks one onboarding branch of `WPA-15` and nothing else.

### A.2c Why Revision 6 exists: one contact-verification wording inconsistency

> **Historical record — the finding stands, the decision content does not.** This subsection is preserved exactly as
> Revision 6 wrote it. Its *finding* — that V1.3.1's wording collapsed preference, availability and provider selection
> — is still correct and is why §I.3.1 exists. Its *decision content* — "the mobile number is optional", "email
> verification is the MVP alternative" — is **SUPERSEDED by `POB-27`** (Product Owner, 2026-12-11), which makes mobile
> mandatory for every AMSDP user account and SMS OTP the required authentication method for signup and login, and states
> that email is not an alternative and never a fallback. **Where this subsection conflicts with §A.2d, §A.2d controls.**
> Nothing below has been rewritten; the superseded statements are marked inline.

The Product Owner reviewed V1.3.1 and found that the preferred verification channel was still not stated
unambiguously. The direction as Revision 6 understood it is ~~settled and is **not** re-decided here: the **mobile
number is optional**, **mobile OTP is the preferred Bangladesh-facing verification channel**, **email verification is
the MVP alternative**, and **no verification provider has been selected**~~ **(all four statements SUPERSEDED by
`POB-27`: mobile is mandatory for every AMSDP user account; SMS OTP is required for signup and login; email is neither
an alternative nor a fallback; and no SMS provider has been selected or configured — §A.2d, §I.3.1, §I.3.2)**
(`POB-15`, `POB-23`). What V1.3.1 carried was wording that
*obscured* it: three places called email "the MVP channel" — which reads as a statement of preference — and two
blocker descriptions said no email or SMS **channel** exists at all, which makes email look as unselected as SMS.

| ID | Where | The wording V1.3.1 carried | Why it obscured the direction | Corrected in |
|---|---|---|---|---|
| `D/1` | §I.2, closing paragraph | "email verification is the MVP channel" | reads as *the* channel — i.e. the preferred one — and drops the word *alternative*; §I.3 of the same document says mobile OTP is preferred, so the two statements pulled against each other | §I.2, §I.3.1 |
| `D/2` | §I.6, closing paragraph | "mobile is optional and email is the MVP channel" | the same collapse, in the section that defines login identifiers and is read by implementers of `WPA-7` | §I.6, §I.3.1 |
| `D/3` | §W.2, `D-5.2` row | "**Optional**; email is the MVP channel" | the ruling-resolution table contradicted §W.1's own `POB-23` row, three head-rows earlier, which correctly says "email is the MVP **alternative**" | §W.2, §I.3.1 |
| `D/4` | §W.4, blocker `B-2` | "**No email or SMS channel.**" | states that the *channel* is absent where the fact is that no *provider* is configured — availability and provider selection are different facts and were merged | §W.4, §I.3.1 |
| `D/5` | §W.5, risk `W-3` | "**No email/SMS channel exists**" | the same conflation, in the register a reviewer reads as the short list of what is missing | §W.5, §I.3.1 |

**What Revision 6 deliberately did not do.** It did not reopen `POB-01`…`POB-26` or `D-1`…`D-8`; it selected no
provider and no vendor; it changed no channel abstraction, no environment-variable name, no challenge field, no TTL,
no attempt counter, no migration, no work-package boundary and no acceptance criterion in substance; it introduced no
new dependency. It added **one** subsection — §I.3.1 — that states preference, availability and provider selection as
three separate facts, so that no later statement can collapse them again, and it made the five statements above agree
with it. The sentence "email is the MVP alternative" was already correct wherever it appeared (§I.3, §W.1's `POB-23`
row); it is now the only form used.

> **Revision-7 addendum (2026-12-11).** The closing sentence above is exactly the position `POB-27` withdraws:
> *"email is the MVP alternative"* is no longer correct anywhere in this document, because the email is not an
> alternative to anything. The finding this subsection records — that preference, availability and provider selection
> had been collapsed into one another — remains valid and is what §I.3.1 and §I.3.2 now separate into four facts.
> Revision 7 rewrote the five statements `D/1`…`D/5` a second time, and the rewrites are enumerated in the change log
> `AMSDP_Architecture_V1.3.2_to_V1.3.3_Change_Log.md` (§A.2d, §I.3.1). **The paragraph that follows records what
> *Revision 6* deliberately left unchanged; Revision 7 has since revised the §W.1 `POB-15` and `POB-23` rows and the
> §W.6 `Q-A` entry as well** (change log §3.23 and §3.7), so it is a record of Revision 6's decision, not of the current
> state. Nothing in this subsection was deleted.

**What was checked and deliberately left unchanged.** §I.3's opening paragraph (already correct), §I.5 (provider
*names* only — no value, no selection), `Q-A` (§W.6, which correctly records provider selection as open), and the
`POB-15` row of §W.1 and the `POB-23` row of §W.1, which already said "mobile preferred, email MVP" and "email is the
MVP alternative". The `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` and the
`AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` were searched too: neither contains the
"MVP channel" form or a claim that email is primary, so **neither was edited** (§Z.4).

### A.2d Why Revision 7 exists: mandatory mobile and SMS-first authentication

On **2026-12-11** the Product Owner issued a direct instruction that changes the identity requirement itself. It is
recorded — not decided — by the agent as **`POB-27`** in
`docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md`, and it is the
controlling requirement of this revision. The eight points, verbatim in substance:

1. A **mobile phone number is mandatory for every AMSDP user**.
2. **SMS OTP is the primary and required authentication method** for signup and login.
3. **Email is not an alternative** to the mandatory mobile number.
4. **Email verification must not be used as a fallback** that bypasses required mobile verification or SMS OTP
   authentication.
5. The **SMS provider module will be developed later** as a separate implementation package.
6. **No SMS provider has yet been selected or configured.**
7. Until that module is implemented, configured and tested, **SMS-dependent signup/login must not be represented as
   operational or complete**.
8. The future module must use a **provider-independent integration boundary**, so provider selection does not require
   redesigning the identity and authentication architecture.

**What `POB-27` supersedes, and what it does not.** It supersedes the *mobile-optional* and *email-as-MVP-alternative*
content of `POB-15` and `POB-23` — nothing else in either ruling is withdrawn. `POB-15`'s requirement that contact be
verified before activation still stands, and is now *mobile* verification; its instruction that staff-assisted
workflows "must not be blocked" still stands; `POB-23`'s requirement that verified identifiers become login identifiers
still stands, and mobile is now compulsory rather than optional. The supersession is recorded row by row in §W.1 and in
`docs/decisions/AMSDP_POB-27_..._Decision_Record_V1.0.md` Part C; the earlier records are **preserved unchanged**.

**It applies to every AMSDP user account, without exception — and only to user accounts.**

| Principal | Holds an AMSDP user account? | Mobile required | SMS OTP required for signup and login | Where this document says so |
|---|---|---|---|---|
| Platform administrator (`amsdp_admin`, legacy `super_admin`) | yes — separate identity plane | **yes** | **yes** | §F.1, §G.9, §I.2, §I.3.1 |
| Organisation administrator (`org_admin`) | yes | **yes** | **yes** | §I.2, §I.3.1, §K.1 |
| Branch administrator (`branch_admin`) | yes | **yes** | **yes** | §I.2, §I.3.1 |
| Receptionist | **optional account** (`POB-05`) — but if the account exists, this rule binds | **yes** | **yes** | §I.2, §I.3.1, §K.3 |
| Floor assistant / doctor assistant | yes | **yes** | **yes** | §I.2, §I.3.1, §K.4 |
| Doctor | yes | **yes** | **yes** | §I.2, §I.3.1, §I.8 |
| Any other staff member (incl. the legacy `staff` role) | yes | **yes** | **yes** | §I.2, §I.3.1 |
| **Patient with a self-service user account** (`patient_accounts`) | yes, where self-service is enabled (`POB-13`) | **yes** | **yes** | §I.7.1, §I.7.2, §I.7.5 |
| **Patient record with no user account** (`patients` row created by staff) | **no — not a user account** | **not imposed by `POB-27`** | **not applicable** | §I.7.1 |

**A patient record is not a patient account.** A `patients` row created by staff may exist with no self-service account
at all; `POB-27` imposes no mobile requirement on such a record and this revision changes no rule about its contact
fields. The moment a patient holds an **AMSDP user account**, every requirement in the table above binds that account
exactly as it binds a doctor's or an administrator's. **No principal class is exempt**, and no role, tenant, platform
or self-service path may be implemented with an email-only or mobile-less account.

*§W.6 registers what `POB-27` could not decide; nothing here is invented.*

### A.3 Authority and precedence

| Rank | Authority | Used for |
|---|---|---|
| 1 | Verified runtime state (`.clinerules` §1, §7) | What the code does. Every such claim cites `path:line` or a stated measurement |
| 2 | The PO decision baseline of 10 December 2026 (`POB-01`…`POB-26`) | Business behaviour, roles, scopes, hierarchy, identity, provisioning semantics |
| 3 | `docs/product/AMSDP_Business_Rules_V1.0.md`, `docs/product/AMSDP_MVP_SCOPE_V1.0.md` where the baseline is silent | Product behaviour and scope |
| 4 | `.clinerules` | Non-negotiables: 404-not-403, one tenant key, append-only audit, forward-only migrations, secrets, deployment and git authority |
| 5 | Architecture rulings `D-1`…`D-8` and their eight sub-decisions — **as recorded in this document** | Technical rulings the PO issued on 2026-12-09; where the baseline now speaks, the baseline governs |
| 6 | IAM specification, `ADR-SAAS-014` / `O-SaaS-7` | The approved target identity and authorisation design, **reconciled not rewritten** (§W.3) |
| 7 | `docs/architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` | The inherited findings `MT-01`…`MT-12` |

**Where the code and a document disagree, the code is evidence of the present and the document is the statement
of intent** — and the disagreement is reported, never silently resolved. **Where the baseline and an architecture
ruling disagree, the baseline governs** and the ruling is recorded as narrowed or superseded. **Where the
baseline and the IAM specification disagree, the baseline governs for product behaviour and an IAM revision note
is proposed, never applied** (§I.7.4, §W.3).

### A.4 Method, and what it does not establish

**Static inspection only.** This revision read the documents listed in §Z.1 — including the full text of its predecessor
— read-only, and **re-inspected no application source**, because no statement about the codebase changed. It did
**not**:

- query any database (no `psql`, no SSH, no `select`), so **no row, count, seeded value or `alembic_version` was read**;
- issue any HTTP request to any service;
- run any test, linter, type-checker or build;
- read a container log, restart count or deployed image;
- deploy, restart, migrate, seed, reset or restore anything;
- change `.env`, a credential, a provider setting or any file outside `docs/`.

Consequences, stated plainly: every statement here is at `IMPLEMENTED` evidence level or below (`.clinerules`
§7). Anything that depends on **data** — how many organisations exist, which roles the seeded users actually
hold, which `facility_type` values are stored, whether a PostgreSQL extension is available — is **`UNVERIFIED`**,
and §W.7 lists those items one by one. No statement in this document is `TESTED`, `VERIFIED` or `ACCEPTED`.

**Why tests were not run, specifically.** The backend suite creates and then *purges* fixed test organisations
against whatever database `AMSDP_DATABASE_URL` names. `.clinerules` §13.5 forbids pointing that suite at `amsdp`
or `amsdp_demo`, and the dedicated test database plus its three-way guard do not exist (§Q.1). Running the suite
would have been a data-safety violation, not a verification.

### A.5 Status vocabulary

| Label | Meaning (`.clinerules` §7) |
|---|---|
| `VERIFIED (static)` | The code at the assessed revision demonstrably does this, at the cited lines, or the stated measurement reproduces |
| `IMPLEMENTED` | The code exists and is reachable |
| `AUTHORED` / `DESIGNED` | Specified here; **no code exists** |
| `APPROVED` | The **Product Owner** has ruled; the ruling is a requirement, not a proposal. Distinct from `ACCEPTED`, the owner's sign-off on a deliverable |
| `NOT REPRODUCED` | An inherited finding could not be confirmed at this revision |
| `UNVERIFIED` | Requires data, a running service or an environment capability; not established here |
| `OPEN` | Recorded as unresolved, with the decision or evidence that would close it (§W.6) |
| `BLOCKED` | Designed, but cannot be built or executed until a named dependency is satisfied (§W.4) |
| `DEFERRED` / `OUT OF SCOPE` | Deliberately not in this programme, with a stated reason (§S) |

### A.6 How to read this revision

| If you want… | Read |
|---|---|
| What the PO decided and where it landed | §W.1, plus `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` Part C and `docs/architecture/AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md` for `POB-27`; and, historical, `..._V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` for the baseline decisions, `..._V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` for the four corrections of Revision 4, `..._V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` for the three consistency corrections of Revision 5, and `..._V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md` for the contact-verification wording correction of Revision 6 |
| What changed from V1.3.2 and why | `docs/architecture/AMSDP_Architecture_V1.3.2_to_V1.3.3_Change_Log.md` |
| What changed from V1.3.1 and why (historical) | `docs/architecture/AMSDP_Architecture_V1.3.1_to_V1.3.2_Change_Log.md` |
| What changed from V1.3 and why (historical) | `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` |
| What changed from V1.2 and why (historical) | `docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` |
| What changed from V1.1 and why (historical) | `docs/architecture/AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md` |
| The canonical role catalogue and scopes | §F.2, §F.4, §G.7 |
| The organisation hierarchy and its optionality | §G.1 |
| **The membership lifecycle — states, transitions, mutability** | **§G.5.2** (one table for all six situations), §G.5.1 (overlap), `G-I11`…`G-I14` |
| Effective-dated assignments, and how history is reconstructed | §G.5, §G.5.3 |
| **What a stale `status` label can and cannot do** | **§G.5.4** |
| Patient accounts and self-service | §I.7.1–§I.7.5 |
| **Patient contact verification — creation to consumption** | **§I.3**, §I.7.5 |
| **The patient-account lifecycle — five states, linkage outcomes, activation predicate, staff confirmation** | **§I.7.6**, with the schema in §I.7.2 and the enforcement table in §I.7.3 |
| **The one-live-challenge rule and its owner namespace** | **§I.3** (`uq_challenge_live_owner`), §I.4 |
| Provisioning: replay, conflict, audit | §J.2, §J.3, §J.4 |
| **Idempotency: canonicalisation, concurrency, retention, body nullability** | **§J.3.1**, §J.3.2, §J.3.3, `Q-L` |
| Migration order and package ownership | §N.2, §N.3, §U.2 |
| What is still open and who must close it | §W.6 |

---

## §B — Executive summary

### B.1 The one-paragraph answer

AMSDP's tenancy is **sound and single-tenant in shape**. Every clinical row carries one `organization_id`; the
tenant of every write is taken from the authenticated token; a foreign organisation or branch is a
non-disclosing `404` and is recorded; branch and doctor scopes are enforced on reads as well as writes;
capability grants and doctor assignments are reloaded on **every** request. What is missing is not isolation but
the **approved multi-membership model**, the **platform identity plane**, the **four organisation types with an
optional floor/room layer**, the **distinct Floor Assistant and Doctor Assistant roles**, **effective-dated
assignments**, and **patient accounts as a principal type**. Public self-service onboarding does not exist in any
layer — but the *organisation structure* the baseline requires partly does: `facility_floors`,
`facility_departments` and `facility_rooms` already exist in the schema with `organization_id` and `branch_id`,
and 17 facility routes already administer them (§C.7, `RV-01`). The gap between the approved direction and the
code is therefore smaller than V1.1 implied in one respect and larger in five others.

### B.2 What this revision reconciles

The baseline's §7 lists ten reconciliations. All ten are performed here. The full decision-by-decision matrix is
in the reconciliation document; this table is the map.

| # | Baseline §7 requirement | Where it is performed (section numbers as revised in V1.3) |
|---|---|---|
| 1 | Incorporate approved organisation types and optional hierarchy | §G.1, §C.7, §F.4 |
| 2 | Model Receptionist, Floor Assistant and Doctor Assistant distinctly with assignment scopes | §F.2, §F.3, §G.7, §L.1 |
| 3 | Represent effective-dated assignments and history | §G.5, **§G.5.2**, **§G.5.3**, §G.4, §N.2 (`M-10`), §Q.2, §V |
| 4 | Reconcile configurable patient self-service with a distinct patient identity/principal model | §I.7, **§I.3.4**, **§I.7.5**, §F.1, §F.3, §H.1, §N.2 (`M-3b`, `M-13`), §W.3 |
| 5 | Reconcile one active role per organisation with multiple concurrent organisation memberships | §G.4, §F.6, §G.8 |
| 6 | Correct role/platform naming inconsistencies | §E.3, §F.2, §H.6, §K.5 |
| 7 | Resolve migration/package ordering and `staff_users.organization_id` compatibility contradictions | §N.2, §N.3, §U.2, §W.3 |
| 8 | Specify provisioning idempotency, replay and audit consistency | §J.2, §J.3, **§J.3.1**, **§J.3.2**, **§J.3.3**, §J.4 |
| 9 | Correct stale route inventory counts and record their measurement basis | §C.1, §M.1, §Z.3 |
| 10 | Resolve remaining architecture contradictions and record decision provenance | §W.1, §W.2, §D.4, change log |

**Revision 4 adds no eleventh requirement to this table; it makes requirements 3, 4 and 8 implementable.** The four
corrections of §A.2a sit inside rows 3, 4 and 8 and are named by section in the table above, so a reader can see
that the baseline's own list is unchanged and that nothing new was smuggled into it. **Revision 5 adds no twelfth
requirement either**: the three consistency corrections of §A.2b sit inside row 4 (the patient principal and its
self-service setting) and inside row 8 (provisioning idempotency), and they change no behaviour the baseline approved
— only the schema facts, state names and uniqueness keys that make that behaviour implementable.

**Revision 4 added five findings and removed none of the twelve inherited ones.** The five (`RV-01`…`RV-05`,
§D.4) were discovered while performing the reconciliations: three are corrections of what V1.1 (and, in one case,
the joint review) asserted about the codebase, and two are gaps the approved direction exposes. **Revision 5 adds no
finding**: it re-read the affected sections and found internal inconsistency, not new behaviour.

### B.3 The five things the Product Owner most needs to know

1. **The floor/room layer already exists, and V1.1 did not say so.** `facility_floors`, `facility_departments`
   and `facility_rooms` are real tables, each carrying `organization_id` **and** `branch_id`; a room's `floor_id`
   and `department_id` are nullable by design (`models.py`, `FacilityFloor`/`FacilityRoom`); and
   `organization/facility.py` exposes 17 routes for floors, departments, rooms, specialties and a facility
   aggregate. JR-10's premise that *"there is no floor entity, no room/chamber entity"* is wrong about the
   **code** and right about the **architecture** — V1.1 never modelled it. `RV-01`, §C.7, §G.1.
2. **The baseline splits one role into two and adds a principal.** `assistant` becomes `floor_assistant` (branch
   and floor scope, queues for doctors on that floor) and `doctor_assistant` (one assigned doctor, at a branch
   and floor) — never a generic `assistant` (`POB-06`…`POB-08`). Patients become a **distinct principal type**
   with an organisation-level on/off switch (`POB-13`, `POB-14`), reconciling IAM §3.1's *"patients are not
   principals"* rather than obeying it into silence (§I.7.4). **Revision 5 makes that principal implementable**: an
   account may exist before its patient record is determined, contact verification is **not** proof of which record
   belongs to the person, and the account becomes `active` only when a **confirmed** link exists (§I.7.6).
3. **Effective dating is now required, not optional — and Revision 4 makes its lifecycle single-valued.** A
   scheduled role change takes effect **at the effective instant**, the old assignment ends then, the new one
   begins then, history is preserved, and a future assignment must never become active early (`POB-10`, `POB-12`).
   Revision 3 stated that with a time predicate *and* a `status` column *and* a lazy promotion step that nobody
   named, which is not implementable. Revision 4 makes it one rule (§G.5): **the access predicate over the
   assignment facts is the only authority**; `status` is a derived label no authorisation path reads; three named
   transitions — schedule (`T1`), cancel (`T2`), end-or-revoke (`T3`) — plus a label-only reconciliation (`T4`) are the only writers of lifecycle metadata; suspension is not a transition but a separate reversible
   control on `membership_suspensions` keyed (person, organisation) (§G.5.2); and **no background scheduler is required or introduced**.
4. **Provisioning now has a contract; V1.1's contract was wrong, and Revision 4 closes its retention hole.** The
   baseline requires an idempotency key: same key + same payload replays the original result with **no** repeated
   creation or audit effect; same key + different payload is `409`; a new key is a new operation (`POB-17`). V1.1
   explicitly *refused* a client-supplied key as "not a safety property". That refusal is **superseded** (§J.3),
   and the replay branch JR-03 found unreachable is made reachable by ordering the idempotency lookup **before**
   the one-managed-organisation policy check (§J.2 step 1.5). Revision 3 then undermined the guarantee with
   `expires_at` housekeeping; Revision 4 states the rule the owner approved and can actually keep: **a successful
   idempotency record is never deleted**, retention governs *response-body fidelity* only, and the duration is an
   **open question** (`Q-L`, §W.6) rather than an invented number (§J.3.3). Revision 5 closes the last inconsistency
   inside that store: the response **body** is declared nullable and may become `NULL` **only** once pruning is
   recorded, so the schema no longer contradicts the retention rule it documents (§J.3, `M-14`).
5. **Nothing is approved and nothing may start.** Architecture V1.3.3 is `REVISED — AWAITING PRODUCT OWNER APPROVAL`. `WPA-1` remains gated on that approval; every data act (backfill `M-2`, role-value move `R-2`,
   the `assistant` mapping `M-12`, the patient-account table `M-13`) needs its own approval; the test database
   (`B-1`) is still absent and **no SMS provider is configured** (`B-2`), so no challenge can be delivered — and
   under `POB-27` there is **no alternative channel**: with mobile mandatory and SMS OTP required, email delivers
   nothing and authenticates nothing, so account-based signup and login are **not operational** until `WPA-13`
   exists (§I.3.1, §I.3.2, §B-2). §W.6 lists every remaining open matter with what would close it.

### B.4 Recommendation and sequencing

Proceed, **after separate PO approval of this document**, in this order:

`WPA-1` route inventory (172 routes at `4e1efe1`) → `WPA-12` test-database harness → `WPA-2` failing tests →
`WPA-3` role model and tenant-explicit clinical writes → `WPA-4` membership model, effective dating and backfill →
`WPA-5` session freshness, `ver`+`jti`, organisation switching → **`M-6`** → `WPA-6` platform plane and the
**AMSDP Admin** rename → `WPA-7` registration, identifier login and **`M-6`'s first use** → `WPA-8`
self-service provisioning with idempotency → `WPA-9` organisation/branch administration surfaces →
`WPA-14` organisation structure and operational role model → `WPA-15` patient accounts and self-service →
`WPA-10` frontend context and onboarding → `WPA-11` security and regression verification → `WPA-13` verification
channel adapter, parallel once a provider is chosen.

Two packages are **new in this revision** and are named rather than folded into an existing one, because neither
fits an owner: `WPA-14` owns the distinct operational roles and the hierarchy policy (§U.2, `POB-02`, `POB-05`…
`POB-08`, `POB-10`), and `WPA-15` owns the patient principal (§I.7, `POB-13`…`POB-15`). Folding them into
`WPA-4` would make one package change three planes and would violate `.clinerules` §14.2's
import-closed-layer rule.

**The decision gate has moved again, and in the right direction.** The questions the joint review referred to the
PO are largely answered: `PD-1` (hierarchy and per-type levels) by `POB-01`/`POB-02`, `PD-2` (two roles) by
`POB-06`/`POB-07`, `PD-3` (effective dating) by `POB-10`/`POB-12`, `PD-4` (patient principal) by `POB-13`,
`PD-6` (multi-organisation work) by `POB-16`, `PD-8` (receptionist branch) by `POB-05`, and the unregistered
ninth question (replay versus refusal) by `POB-17`. What remains open is `PD-5`'s provider half (`B-2`), `PD-7`
(document placement, outside this document's scope), and the technical items in §W.6.

---

## §C — Current architecture, as built

Measured at `4e1efe1`, branch `hackathon-mvp`. Every count below is reproduced by the stated method, and the
method is recorded in §Z.3 so it can be re-run and contested.

### C.1 Runtime topology and the size of the surface

| Component | Container port → host | Entry file | Routes |
|---|---|---:|---|
| `identity` | 8000 → 8110 | `backend/identity/main.py` + `routes.py` | 12 |
| `organization` | 8001 → 8111 | `backend/organization/main.py` + 10 modules | 78 |
| `patient` | 8002 → 8112 | `backend/patient/main.py` | 4 |
| `doctor` | 8003 → 8113 | `backend/doctor/main.py` + `profile.py` | 20 |
| `scheduling` | 8004 → 8114 | `backend/scheduling/main.py` + `sessions`/`blocks`/`requests` | 22 |
| `appointment` | 8005 → 8115 | `backend/appointment/main.py` + `worklist`/`dashboard`/`reports`/`tracking`/`symptoms` | 28 |
| `queuing` | 8006 → 8116 | `backend/queuing/main.py` + 6 modules | 15 |
| `audit` | 8007 → 8117 | `backend/audit/main.py` | 2 |
| `app` | — (shared) | `backend/app/main.py`, `common/health.py` | 3 |
| `frontend` | 3000 → 3100 | Next.js `frontend/pages/` | 25 authenticated pages + public site |
| `db` | 5432 → 5433 | PostgreSQL (`amsdp_pg_data` volume) | 23 Alembic revisions |

**Totals: 172 route decorators — 92 write routes and 80 read/health/root routes**, across **36 modules**.
Method: scripted match of `@<obj>.<get|post|put|patch|delete>(` over `backend/**/*.py`, excluding `tests/`,
`alembic/` and `__pycache__`; verb counts `get` 80, `post` 53, `patch` 17, `delete` 11, `put` 11.

**This corrects V1.1.** V1.1 recorded **168** (90 write / 78 read). That figure matched its own per-module basis
and was correct when V1.1 was written; the tree now holds **172** because
`organization/doctor_name_announcement.py` carries **7** routes where V1.1 recorded **3**. The +4 sits in the
announcement-configuration surface that MP-04 re-opened on 26 November 2026. The verification report reached the
same 172 (92/80) independently (`V-05`); this revision reproduces it rather than citing it.

Per-module route counts (the basis of §M.1): `organization/facility.py` 17, `doctor/profile.py` 16,
`appointment/main.py` 13, `organization/voice_packs.py` 13, `organization/main.py` 9, `identity/routes.py` 8,
`scheduling/requests.py` 7, `scheduling/sessions.py` 7, `organization/doctor_name_announcement.py` **7**,
`organization/announcement_config.py` 6, `queuing/main.py` 6, `scheduling/main.py` 5, `doctor/main.py` 4,
`identity/main.py` 4, `patient/main.py` 4, `appointment/tracking.py` 4, `appointment/worklist.py` 4,
`appointment/dashboard.py` 3, `queuing/displays.py` 3, `scheduling/blocks.py` 3,
`organization/notification_config.py` 3, `appointment/reports.py` 2, `appointment/symptoms.py` 2,
`audit/main.py` 2, `common/health.py` 2, `organization/appointment_config.py` 2,
`organization/doctor_directory_config.py` 2, `organization/queue_calling_config.py` 2,
`organization/walk_in_config.py` 2, `queuing/announcements.py` 2, `queuing/recovery.py` 2, `queuing/slip.py` 2,
`app/main.py` 1, `common/auth.py` 1 (docstring example), `queuing/display.py` 1, `queuing/priority.py` 1.

There is **no** `platform` service, **no** `notifications` service and **no** `announcement` service: the
`notifications` and `platform` table *services* named in `common/models.py` have no deployable counterpart.

### C.2 Data model: one tenant key, 32 tables, and a facility tree that already exists

`backend/common/models.py` declares **32 tables**; **23 carry `organization_id` directly**, and **nine do not**:

| Table without `organization_id` | Why | Tenant reachable through |
|---|---|---|
| `organizations` | it *is* the tenant | itself |
| `doctor_specialties` | child of a doctor | `doctors.organization_id` |
| `doctor_branches` | child of a doctor + branch | `doctors.organization_id` |
| `queue_sequences` | per-branch counter | `queue_entries` / branch |
| `queue_display_doctors` | association for a display | `queue_displays.organization_id` |
| `tracking_tokens` | public patient tracking reference | `appointments.organization_id` |
| `tracking_rate_buckets` | throttle bucket | none (operational) |
| `login_attempts` | login throttle bucket | none (operational) |
| `platform_audit_events` | platform-only events, deliberately tenant-free | none |

The four **tenant-inheriting children** remain exactly the `MT-11` surface: safe only while every read and write
goes through a parent that is already org-scoped.

**The facility tree is not a gap in the code** (`RV-01`):

| Table | Tenant key | Hierarchy | Optionality |
|---|---|---|---|
| `facility_floors` | `organization_id` **and** `branch_id`, both `NOT NULL` | belongs to one branch | a branch may have none |
| `facility_departments` | `organization_id` **and** `branch_id`, both `NOT NULL` | belongs to one branch | a branch may have none |
| `facility_rooms` | `organization_id` **and** `branch_id`, both `NOT NULL` | `floor_id` and `department_id`, **both nullable by design** ("a room may exist before the building is modelled") | a room may hang off neither |

Together with `branches` and `organizations`, this is precisely the Organisation → Branch/Facility → Floor → Room
hierarchy the baseline requires, with floors and rooms optional (`POB-02`). What does **not** exist is a policy
layer: nothing validates the hierarchy per organisation type, and nothing states which levels are required for
which type. That policy is designed in §G.1 and is `WPA-14`'s scope, not a schema change.

**Two platform-adjacent tables** are declared: `platform_audit_events` (written — §K.3) and `notifications`
(declared, no service, no endpoint). `platform_users` does **not** exist (§D.2.8), and there is **no** patient
account table of any kind (§I.7).

The `organizations` row carries **no ownership, no provenance and no lifecycle state** (`models.py:31–44`): `id`,
`name`, `code` (globally unique), `timezone`, `locale`, `facility_type`, `address`, `config` (JSON), `status`,
`created_at`. `config` is the only extensible slot and already holds token numbering, walk-in policy, doctor-name
announcement and duplicate-mobile allowance.

### C.3 Identity, token and session — the mechanical root of `MT-01`/`MT-05`

| Property | As built | Evidence |
|---|---|---|
| Principal table | `staff_users` — one row = one login = **one organisation** | `models.py:196–221` |
| Tenant column | `organization_id` **NOT NULL**, FK to `organizations.id` | `models.py:201` |
| Branch column | `branch_id` nullable | `models.py:202` |
| Role | `role` text on the same row | `models.py:207` |
| Username | **globally** `unique=True` | `models.py:204` |
| Contact | `email`, `mobile` — neither unique, neither verified | `models.py:208–209` |
| Status | `active` / other; re-read on every request | `models.py:211`, `auth.py:355–356` |
| Token | HS256, one symmetric secret, claims `sub`/`org`/`branch`/`role`/`exp` | `identity/main.py:289–294` |
| TTL | 12 hours, no refresh, no `jti`, no `token_version` | `identity/models.py:25` |
| Login | global username lookup, bcrypt, DB-backed throttle per (IP, username) | `identity/main.py:262–297` |
| Branch switching | `POST /api/v1/staff/session/branch` re-mints the token, server computes the permitted set, audits `session.branch.switched` | `identity/main.py:307–380` |
| Organisation switching | **does not exist** | no route; no membership to switch to |
| Patient principal | **does not exist** | `patients` has no credential or account columns |

The branch-switch endpoint is the **exact pattern to copy** for organisation switching (§H.2): the client's
choice is a *request*, the permitted set is computed server-side (`common/branch_scope.permitted_branches` at
`identity/main.py:346–354`), a non-permitted id is a non-disclosing `404` (`:355–356`), and a real change is
audited (`:366–375`).

### C.4 The authorisation chain as implemented, against the approved nine factors

IAM §9.1 specifies nine factors. The tree implements **six of them, and three of those differently**:

| # | IAM factor | Implemented? | Evidence |
|---|---|---|---|
| 1 | token valid, unexpired | **yes** | `auth.py:172–179` |
| 2 | **plane matches route** (`scope`) | **no** — no plane, no `scope` claim | `auth.py:346–349` |
| 3 | principal exists and is active | **yes** (status only) | `auth.py:352–356` |
| 4 | **token version current** (`ver`) | **no** — no `token_version` column, no `jti` | `models.py:196–221` |
| 5 | tenant/branch scope | **yes**, as `404` for a foreign tenant/branch | `auth.py:547–568`, `:571–597` |
| 6 | **lifecycle permits the method** | **no** — `organizations` has `status`, not `lifecycle_state` | `models.py:43` |
| 7 | role holds the permission | **yes**, plus delegable grants | `auth.py:433–485`, `permissions.py:232–256` |
| 8 | **module entitled** | **no** — no entitlement resolver, no module gate | — |
| 9 | resource belongs to the tenant | **yes**, by query filter in every handler read | e.g. `patient/main.py:67`, `audit/main.py:112–115` |

Two additions the IAM set does not name, both correct and load-bearing: **doctor-assignment scope**
(`auth.py:223–279`) and **capability-grant reload per request** (`auth.py:70–89, 365–366`). Both fail closed: an
empty assignment list denies reads rather than widening them (`patient/main.py:68–72`).

**The single most important asymmetry in the tree:** factors 7 and 9 are enforced *freshly* on every request,
while the **inputs** to factor 7 for a token-holder — `role` and `org` — are read from the token
(`auth.py:346–347, 373–375`) and never compared with the staff row. `staff_users.role` and
`staff_users.organization_id` are fetched but only `status`, `locale`, `username` and `doctor_id` are used.

### C.5 How a tenant is decided: three shapes, all safe, one untruthful

| Shape | Meaning | Routes (verified examples) |
|---|---|---|
| **Derived** | tenant is the caller's token; no tenant id accepted | `doctor/main.py:86–138` (`:111`), `patient/main.py:178–218` (`:194`), `appointment/main.py:1051`/`:2163`, `queuing/main.py:348`/`:486`, `audit/main.py:101–115` |
| **Inbound-and-checked** | a tenant id may be supplied; it is checked against the caller's, foreign → `404` | `organization/main.py:270–320` (`require_org_access`), `:326–352`, `audit/main.py:85–98` (`_scoped_org`) |
| **Inbound-and-discarded** | a tenant id is accepted by the schema and **never read** | `scheduling/main.py:118–125` vs `:294–297`; `patient/main.py:81–88` vs `:192–200` |

No route takes its tenant from the body **and trusts it**. That is the property that makes the current system
safe despite `MT-02`/`MT-03`; it is also the property `WPA-3` must not weaken while it makes the contracts honest.

### C.6 Frontend as built

- **25 authenticated pages** under `frontend/pages/`, plus dynamic `queue-display/[org]/[branch].js`,
  `slip/[entryId].js`, `track/[token].js`.
- An **owner-authored public site** exists as untracked work only: `pages/public/*` (10 pages), `pages/login.js`,
  `components/public/`, `lib/public/`, `styles/public.css`, `tests/public-site.test.mjs`. It is *marketing*, not
  registration: no account creation, no verification, no organisation creation.
- `frontend/lib/auth.js:30–84` is a **hand-maintained mirror** of the server capability matrix, kept honest by
  `frontend/tests/permissions-mirror.test.mjs`, which parses the Python matrix. Any change to `PERMISSIONS`
  requires the mirror in the same commit or that test fails.
- Role-shaped UI is `can('…')` + a nav table; the server remains the boundary (`frontend/components/AppShell.js:16–64`).
- **Organisation context is a raw id**: `AppShell.js:263` renders `user.organization_id` from `sessionStorage`,
  i.e. whatever the token carried at login. There is no name, no switcher, and no indication that an `amsdp_admin`
  is acting inside a tenant rather than across tenants.

### C.7 What the code already provides for the approved hierarchy (`RV-01`)

| Capability | Where | Consequence for this design |
|---|---|---|
| Floors per branch | `facility_floors`; `GET/POST /api/v1/branches/{branch_id}/floors`, `PATCH/DELETE /api/v1/floors/{floor_id}` | The floor level exists — the target design **uses** it instead of inventing one |
| Departments per branch | `facility_departments`; four matching routes | Optional grouping the baseline does not require but does not forbid |
| Rooms per branch, on an optional floor/department | `facility_rooms`; four matching routes | Room/chamber exists, and is already optional |
| Capability governing all three | `facility.read` / `facility.manage` in `PERMISSIONS` (`permissions.py:44`, comment at `:56–57`: *"floors / departments / rooms / specialities are organization configuration"*) | A separate capability already exists; no new one is invented for hierarchy administration |
| Facility aggregate read | `GET /api/v1/branches/{branch_id}/facility` | One call already returns the tree |

**What is missing is policy and scope, not storage.** Nothing ties a floor to a role, nothing requires a
receptionist to name a branch, and nothing says which levels a diagnostic centre must configure. Those are the
gaps `WPA-14` closes — with **no migration for the hierarchy itself**, only the membership columns that carry
floor and doctor scope (§N.2, `M-11`).

---

## §D — Verified findings `MT-01`…`MT-12`, and `RV-01`…`RV-05`

### D.1 Verdict table

Each finding was re-derived from the code. "Prior" is the inherited audit's severity; "assessed" is this
programme's, unchanged from V1.1 because no ruling alters a code fact.

| ID | Subject | Verdict at `4e1efe1` | Prior | Assessed |
|---|---|---|---|---|
| `MT-01` | Single-organisation staff model drives the token's tenant | **VERIFIED, with a factual correction** (§D.2.1) | Critical | **Critical** |
| `MT-02` | `ScheduleCreate.organization_id` accepted and discarded | **VERIFIED exactly** | High | **Medium** (contract, not leak) |
| `MT-03` | `PatientCreate.organization_id` accepted and ignored | **VERIFIED exactly** | Medium | **Low** |
| `MT-04` | `org_admin` holds `org.create`; endpoint unguarded | **VERIFIED, and worse than described** (§D.2.4) | High | **High** |
| `MT-05` | Stale role/organisation claims | **VERIFIED exactly** (§D.2.5) | Medium | **High** (12 h window) |
| `MT-06` | Multi-membership unimplemented | **VERIFIED** (§D.2.6) | Medium | **High** (blocks onboarding) |
| `MT-07` | Global username uniqueness; contacts are not identities | **VERIFIED** (§D.2.7) | Medium | **Medium** |
| `MT-08` | Platform support requires impersonation | **VERIFIED, with a correction** (§D.2.8) | High | **High** |
| `MT-09` | Duplicate model definitions | **VERIFIED — five classes defined twice** (§D.2.9) | Low | **Low** |
| `MT-10` | Misleading organisation-id contracts/comments | **VERIFIED, narrowed** (§D.2.10) | Low | **Low** |
| `MT-11` | Inherited tenant relationships | **VERIFIED as currently correct** (§D.2.11) | Low | **Low (preserve)** |
| `MT-12` | Frontend shows home organisation | **VERIFIED** (§D.2.12) | Low | **Medium** (UX + support confusion) |

**Nothing was `NOT REPRODUCED`.** Two findings needed correction of fact rather than of severity (`MT-01`,
`MT-08`), and one needed narrowing (`MT-10`).

### D.2 The findings that carry the design

**D.2.1 `MT-01` — the token's tenant is the staff row's single organisation.** `staff_users.organization_id` is
one `NOT NULL` FK (`models.py:201`); no membership table exists in any revision; login mints `org` from that
column (`identity/main.py:290`); every request takes `auth.organization_id` from the claim
(`auth.py:346, 373–375`); every clinical write uses it (`doctor/main.py:111`, `patient/main.py:194`,
`scheduling/main.py:294–297`, `appointment/main.py:2163`).

*Correction to the inherited framing.* The prior audit described the destination as "the platform organisation".
There is no such row in the seed: `DEMO_ORG` is a single organisation (`seed_demo.py:92–94`) and the platform
administrator account is staff of it (`seed_demo.py:381–383`). The precise statement is:

> A platform administrator's clinical write is created in **the organisation its own staff row names** — in the
> demo, the hospital the demo tenant uses — and *not* in any organisation the caller chose, because no route lets
> it choose one.

**D.2.2 `MT-02` — schedule organisation id: required, then discarded.** `ScheduleCreate.organization_id: str` is
**required** (`scheduling/main.py:118–125`, field at `:120`) and never read again. Before writing, the handler
checks branch reachability (`:226–227`), doctor scope (`:232`) and then resolves **both the doctor and the branch
inside `auth.organization_id`** (`:233–242`), refusing either with `404`; the row is written with
`auth.organization_id` (`:294–297`). Consequence: a client that omits the field gets `422`; a client that sends
*another tenant's* id is silently served as if it had sent its own. A **contract** defect, not an isolation one.

**D.2.3 `MT-03` — patient organisation id: accepted with a default and ignored.** `PatientCreate.organization_id:
str = ""` (`patient/main.py:81–88`); `register_patient` never reads it and writes
`organization_id=auth.organization_id` (`:192–200`). Duplicate detection is org-scoped (`:204–208`). Same verdict
as `MT-02`, one severity lower because the field is optional and cannot break a client.

**D.2.4 `MT-04` — `org_admin` holds `org.create`, and the endpoint enforces nothing else.** `org.create` is
granted to `org_admin` (`permissions.py:54`) and to the platform administrator (`:42`);
`POST /api/v1/orgs` depends only on `require_permission("org.create")` (`organization/main.py:232–236`) and builds
the row from the request body (`:240`). There is **no** platform-only guard, **no** ownership column, **no**
membership, **no** first-administrator creation. A tenant administrator can therefore create an organisation that
**no tenant role can administer**: the platform accumulates tenants nobody owns. This is the strongest argument
for `POB-19`'s plane separation and for `D-1`'s removal of the capability.

**D.2.5 `MT-05` — stale role and organisation claims (12-hour window).** `get_current_user` takes `uid`, `org`,
`role` from the token (`auth.py:345–349`), re-reads the row (`:352`) and rejects only a missing/inactive account
(`:353–356`). What *is* fresh: capability grants (`:366`), doctor assignments (`:358`) and a switched doctor branch
(`:370`). Nothing bumps, revokes or compares `role`/`org`; there is no `token_version` and no `jti`, and the TTL
is 12 h (`identity/models.py:25`).

| Change | Takes effect |
|---|---|
| account deactivated | **next request** (`403`) |
| capability grant revoked | next request |
| doctor assignment removed | next request |
| **role downgraded** | when the token expires (≤ 12 h) |
| **membership revoked** (after `WPA-4`) | next request (`POB-09`, `POB-16` require it) |
| password changed | never, on existing tokens (no revocation primitive) |
| logout | client-side only |

**D.2.6 `MT-06` — multi-membership is not implemented.** A scripted search over `backend/alembic/versions/*.py`
for `membership` returns **two hits, both in one docstring** about a *queue-display* association. No
`organization_memberships`, no join table, no per-membership role. The approved target (`ADR-SAAS-014`, and now
`POB-16`) is **entirely unimplemented**, and the superseded one-organisation model (`ADR-SAAS-013`, recorded
`SUPERSEDED`) is what runs.

**D.2.7 `MT-07` — username is globally unique; contact identifiers are not identities.** `username` is
`unique=True` (`models.py:204`); `email` and `mobile` are plain nullable strings (`:208–209`) with no uniqueness,
no normalisation and no verification anywhere in the identity service; login resolves **username only**
(`identity/main.py:278–280`). The baseline settles what V1.1 had to ask: the tenant username namespace stays
**globally unique** (`POB-22`), mobile is **optional** with email available (`POB-23`), and the platform namespace
stays **separate** (`POB-20`). §I.6 designs to those rulings.

**D.2.8 `MT-08` — platform support is only possible by impersonating a tenant user.** There is no `platform_users`
table, no platform login, no `scope` claim, no support-grant table. `PLATFORM_ROLES` (`permissions.py:183–201`)
declares three platform roles, but **no principal can hold them**: staff creation rejects any role not in
`PERMISSIONS`. A second, local notion exists — `organization/voice_pack_policy.py:67` defines
`PLATFORM_ROLES = ("super_admin",)` — two meanings of one name, a hazard `WPA-6` removes. *Correction to the
inherited claim:* `platform_audit_events` **is** written, by `record_platform_audit` (`common/audit.py:58–83`)
from three organisation-configuration modules. What does **not** exist is a platform-*access* trail; cross-tenant
access is recorded into the **target tenant's** `audit_events` as `platform.cross_org.access` (`auth.py:504–544`),
which is the correct tenant-facing behaviour but not a platform-plane record of the same act.

**D.2.9 `MT-09` — five API models are defined twice in one file.** `backend/identity/models.py` defines
`StaffUserCreate`, `StaffUserLogin`, `StaffUserUpdate`, `StaffUserResponse` and `TokenResponse` twice; the second
definition shadows the first for every importer. The two sets are **not identical** — the shadowed copies lack
`doctor_id`/`doctor_ids`/`branch_id`/`email`/`mobile` — so they are not merely redundant but **wrong**, and
deleting the second block by mistake would silently strip fields the API returns. `WPA-3` removes the dead block
in a dedicated, test-covered commit.

**D.2.10 `MT-10` — misleading organisation-id contracts (narrowed).** No misleading comment was found; the
misleading artefact is the **field**. Two request schemas advertise tenant control that does not exist
(`scheduling/main.py:120`, `patient/main.py:82`) — the same defect as `MT-02`/`MT-03`. The comments that describe
the behaviour are accurate. Fixed by `WPA-3`.

**D.2.11 `MT-11` — inherited tenant relationships are currently scoped correctly.** The four tables without
`organization_id` are reached only through scoped parents, and the scoping is explicit where it matters
(`profile.py:321`, `profile.py:423`, `:632`, `doctor/main.py:180`, `:203–205`). **Correct today; preserve.** The
risk is prospective: any new route touching these four tables without an org-scoped parent re-opens the finding,
so `WPA-3` adds a *test per child table*, not a code change.

**D.2.12 `MT-12` — the frontend shows a raw home-organisation id.** `AppShell.js:263` renders
`user.organization_id` with no name, no switcher and no "acting as platform administrator" affordance. `MT-12`
rises from Low to Medium for that reason. **The file is protected** (owner-modified in the working tree, §T).

### D.3 What the findings add up to

| Cluster | Findings | Root |
|---|---|---|
| **Identity shape** | `MT-01`, `MT-06`, `MT-07` | `staff_users` is both person and membership |
| **Platform plane absent** | `MT-04`, `MT-08` | no platform principal, no ownership, no support grant |
| **Claim freshness** | `MT-05` | no `ver`/`jti`, role and org taken from the token |
| **Contract honesty** | `MT-02`, `MT-03`, `MT-10` | schemas advertise tenant control that the server ignores |
| **Hygiene** | `MT-09`, `MT-12` | shadowed models; raw id in the shell |

Fixing the first cluster properly (`WPA-4`) also fixes the second half of the fourth, because once a membership
names the active tenant, an inbound `organization_id` has somewhere to be *checked* rather than discarded.

### D.4 Findings discovered during this revision (`RV-01`…`RV-05`)

These are **new**, established statically in this session, and stated as corrections of earlier documents rather
than as discoveries about the product. None of them changes a PO decision.

| ID | Finding | Evidence | Consequence |
|---|---|---|---|
| `RV-01` | **The facility hierarchy exists and V1.1 did not model it.** JR-10's premise — *"there is no floor entity, no room/chamber entity"* — is **incorrect as a statement about the code** | `models.py` declares `FacilityFloor`, `FacilityDepartment`, `FacilityRoom`, each with `organization_id` **and** `branch_id`; `facility_rooms.floor_id`/`department_id` nullable; `organization/facility.py` = 17 routes covering floors, departments, rooms, specialties and the aggregate read | §G.1 models the existing tree instead of inventing one; `WPA-14` adds policy and role scope, not schema. JR-10 remains **valid about the architecture**, which is why `PD-1` was still a fair question |
| `RV-02` | **The route count is stale in V1.1: 172, not 168** | Scripted count at `4e1efe1`: 172 (92 write / 80 read), 36 modules; `doctor_name_announcement.py` = 7 vs V1.1's 3 | Independently reproduces `V-05`; §C.1, §M.1 and `WPA-1`'s acceptance criteria now state 172 |
| `RV-03` | **`assistant` is one role with no floor scope and no doctor requirement** | `PERMISSIONS` has `"assistant"` with six operational capabilities; `ROLE_HIERARCHY` ranks it **1**; `staff_doctor_assignments` exists but nothing in the matrix requires an assignment | The split into `floor_assistant` and `doctor_assistant` changes authority, so the legacy `assistant` rows need an explicit **data mapping** (`M-12`) with its own approval — §G.7, §W.4 `B-9`, §W.6 `Q-C` |
| `RV-04` | **`patients` has no account, credential or principal linkage of any kind** | `patients`: `id`, `organization_id`, `name`, `mobile`, `date_of_birth`, `age`, `sex`, … ; no `staff_user_id`, no password, no account state | The patient principal cannot be a column addition; it needs its own table (`M-13`) and its own plane (§I.7) |
| `RV-05` | **There is no provisioning idempotency store, and V1.1 argued against one** | No `idempotency` table in the 23 revisions; V1.1 §J.5 rejected client-supplied keys as "not a safety property", yet promised a 10-minute replay in §J.4 | `POB-17` requires the key; `M-14` adds the store and §J.3 replaces the rejected design — the contradiction JR-03 found is resolved rather than papered over |

**Why this matters for the joint review's disposition.** The verification report re-derived JR-10's *anchors*
(business rules, roadmap) but not its *premise about the code*, so it recorded JR-10 as CONFIRMED CORRECT. It was
correct about the documents and wrong about the repository. `RV-01` records that split explicitly; it does not
withdraw JR-10, whose action — model the hierarchy — is exactly what this revision does.

---

## §E — Existing role and capability inventory

One declarative matrix (`backend/common/permissions.py`), one closed delegable list, one hierarchy, three
**declared but unreachable** platform roles, and — since the baseline — **one role that must be split and one
principal that does not exist yet**. The frontend mirrors the matrix (`frontend/lib/auth.js:30–84`) and a test
enforces the mirror (`frontend/tests/permissions-mirror.test.mjs`).

### E.1 Tenant roles as built

| Role | Verbatim capability shape (`permissions.py`) | Rank | Target status |
|---|---|---:|---|
| `super_admin` (`:38–52`) | `platform.admin`, `platform.cross_org`, `org.create`, `org.read`/`manage`, `branch.read`/`manage`, `facility.read`/`manage`, `symptom.read`/`manage`, `staff.read`/`manage`, `audit.read`, `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | 6 | **Renamed** `amsdp_admin`, platform capabilities removed — `POB-20`, `D-3`, `D-7` (§K.5) |
| `org_admin` (`:53–71`) | **`org.create`**, `org.read`, `org.manage`, `branch.manage`, `facility.read`/`manage`, `symptom.read`/`manage`, `staff.read`/`manage`, `patient.read`/`search`/`create`/`update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | 5 | Kept; `org.create` **removed** (`D-1`, `POB-19`) |
| `branch_admin` (`:72–81`) | `branch.read`, `facility.read`/`manage`, `staff.read`, `symptom.read`/`manage`, `patient.read`/`search`/`create`/`update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | 4 | Kept; branch-scoped (`POB-04`, `POB-18`); **not** a managed-organisation role (`POB-21`) |
| `receptionist` (`:82–120`) | `patient.create`/`read`/`search`, `facility.read`, `symptom.read`, `appointment.create`/`read`/`modify`/`check_in`/`create_unscheduled`, `queue.view`/`reorder`/`checkin`/`manage`/`recover`/`reposition`, `schedule.session.create` | 3 | Kept; **optional account**, branch-scoped, reassignable (`POB-05`) |
| `doctor` (`:121–147`) | `patient.read`/`search`, `facility.read`, `symptom.read`, `schedule.read`/`request`, `appointment.read`/`create`/`check_in`/`create_unscheduled`, `queue.view`/`consult`/`recover`/`reposition` | 2 | Kept |
| `assistant` (`:148–158`) | `patient.read`/`search`, `facility.read`, `symptom.read`, `appointment.read`/`check_in`, `queue.view` | 1 | **Replaced** by `floor_assistant` and `doctor_assistant` (`POB-06`…`POB-08`); legacy rows need `M-12` |

### E.2 Three cross-cutting mechanisms that must survive

1. **Namespace wildcards.** `check()` matches exactly or by a trailing `.*` (`:232–245`). A bare `"*"` is **not**
   honoured; an unknown resource is denied to every role including the platform administrator. This is a genuine
   security property and must survive every matrix change.
2. **Delegable grants.** `DELEGABLE_CAPABILITIES` (`:168–177`) is a closed list of exactly three —
   `appointment.book_cross_branch`, `appointment.create_unscheduled`, `appointment.check_in` — widened per staff
   member, optionally per branch, loaded fresh per request (`auth.py:70–89`), revoked without a cache
   (`:281–298`). Nothing delegable can invent authority the role lacks.
3. **Self-escalation guards.** `ROLE_HIERARCHY` (`:206–213`); `can_grant_role()` (`:221–229`) — nobody but the
   platform administrator may grant a role at or above their own level — enforced on staff creation
   (`identity/main.py:184–187`) and on update, including a self-escalation refusal for `super_admin` itself
   (`identity/routes.py:194–199`), plus a last-`org_admin` invariant (`auth.py:133–149`).

### E.3 The platform roles that no principal can hold

| Declared role (`permissions.py:183–201`) | Capabilities | Status |
|---|---|---|
| `platform_admin` | `platform.admin`, `platform.cross_org`, `audit.read` | **Unreachable** — no table; staff creation rejects it |
| `platform_ops` | `platform.cross_org`, `audit.read` | **Unreachable** |
| `platform_support` | `platform.cross_org`, `audit.read` | **Unreachable** |

They are a *design stub*, not a working plane. The target extends them rather than inventing a second vocabulary,
and `POB-20` fixes the naming of the one tenant role that must stop looking like a platform role.

### E.4 Observations that constrain the target design

| # | Observation | Consequence |
|---|---|---|
| E-1 | `org_admin` holds `org.create`; no other tenant role does | `D-1`, `POB-19`: it leaves the tenant matrix |
| E-2 | `branch_admin` holds `staff.read` but **not** `staff.manage` | A branch administrator cannot create staff; keep, state it, test it |
| E-3 | `branch_admin` holds no `branch.manage` | Cannot create branches; keep, state it, test it |
| E-4 | `audit.read` is held by `org_admin`/`branch_admin`; **branch** scope is applied in the handler (`audit/main.py:76–82`) | A membership model must keep the branch filter, not only the capability |
| E-5 | `super_admin` holds tenant clinical namespaces **and** platform capabilities in one role | The reason `D-2`/`D-3` are unavoidable: the role straddles both planes |
| E-6 | No capability expresses "manage this organisation's members" | Target adds `membership.manage` rather than overloading `staff.manage` |
| E-7 | No capability expresses "provision a tenant on the platform's behalf" | Target adds `platform.tenant.provision` — `D-3` |
| E-8 | `facility.read`/`facility.manage` already exist and already cover floors, departments, rooms and specialties (`:44`, comment `:56–57`) | Hierarchy administration needs **no new capability**; `WPA-14` scopes the existing one per role |
| E-9 | `assistant` is rank **1** with no floor concept and no doctor requirement (`RV-03`) | The split changes authority and cannot be a code-only rename — `M-12`, `B-9` |

---

## §F — Target RBAC model

### F.1 Four principal types, one vocabulary

No second permission system. The existing `PERMISSIONS` / `check()` / `check_granted()` framework is extended;
planes are separated by **principal type**, not by a flag on a tenant role (IAM §7.1).

| Plane | Principal | Table | Tenant key | Roles | Purpose |
|---|---|---|---|---|---|
| **Platform** | platform operator | `platform_users` (`M-5`) | **none** | `platform_admin`, `platform_ops`, `platform_support` | Provision and oversee tenants; authorised support |
| **Tenant (staff)** | person + membership | `staff_users` + `organization_memberships` | the membership's organisation | `amsdp_admin`, `org_admin`, `branch_admin`, `receptionist`, `floor_assistant`, `doctor_assistant`, `doctor` | Run one organisation |
| **Patient (self-service)** | patient account | `patient_accounts` (`M-13`) | the account's organisation | `patient` (one capability namespace, `self.*`) | Discover and book appointments, for the organisation that enabled it |
| **Public / anonymous** | none | — | resolved from codes or opaque tokens | — | Displays, slips, tracking (`§M.4`) |

**The patient plane is new in this revision** and is the reconciliation the baseline demands (`POB-13`, `POB-14`).
It is a *principal*, not a staff role: it has its own table, its own token scope, its own capabilities, and no
membership. §I.7 designs it; §W.3 records the IAM revision note the reconciliation implies.

### F.2 The canonical role catalogue

**These names are canonical.** Where an earlier document, table, diagram or example uses a different word for the
same thing, that document is wrong and this table governs.

| Canonical role | Stored token | Display label | Scope of authority | Source |
|---|---|---|---|---|
| **AMSDP Admin** | `amsdp_admin` | `AMSDP Admin` | the whole of one organisation; the tenant's highest administrator | `POB-20`, `D-7` |
| **Organisation Admin** | `org_admin` | `Organisation Admin` | organisation-wide administration within that tenant | `POB-03` |
| **Branch/Facility Admin** | `branch_admin` | `Branch Admin` | one assigned branch/facility only | `POB-04`, `POB-18` |
| **Receptionist** | `receptionist` | `Receptionist` | one assigned branch; front-desk operations | `POB-05`, `POB-18` |
| **Floor Assistant** | `floor_assistant` | `Floor Assistant` | one assigned branch **and one assigned floor**; operational queues and appointment workflows for the doctors operating on that floor | `POB-06`, `POB-08` |
| **Doctor Assistant** | `doctor_assistant` | `Doctor Assistant` | **one assigned doctor**, at one branch and floor; operational support for that doctor only | `POB-07`, `POB-08` |
| **Doctor** | `doctor` | `Doctor` | own clinical scope inside the tenant | carried forward |
| **Patient** | `patient` | `Patient` | own appointments and permitted discovery inside **one** organisation, when that organisation has self-service enabled | `POB-13`, `POB-14` |
| Platform administrator | `platform_admin` | `Platform Admin` | the platform plane only | existing |
| Platform operations | `platform_ops` | `Platform Operations` | the platform plane only | existing |
| Platform support | `platform_support` | `Platform Support` | the platform plane only, read-only | existing |

**Three rules that follow directly from the catalogue and are not negotiable:**

1. **`assistant` is not a role.** There is no generic assistant, no `assistant` alias in the matrix, and no
   capability set shared by the two assisting roles. A Floor Assistant and a Doctor Assistant are different jobs
   with different scopes and a different permission basket (`POB-06`…`POB-08`).
2. **The platform roles are not tenant roles and the tenant roles are not platform roles** (`POB-19`). No tenant
   role holds a `platform.*` capability; no platform principal holds a membership.
3. **Holding a role name grants nothing by itself.** Every role is bounded by its assignment scope (§F.4); a
   `branch_admin` outside its branch is a foreign principal and receives `404` (`POB-18`).

### F.3 The target capability matrix (staff plane)

`✓` = held; `—` = not held and not delegable; a qualifier narrows the capability by scope. Everything not listed is
denied by `check()`. Platform capabilities are shown in the same table because the separation is a **row property**,
not a separate system.

| Capability | plat_admin | plat_ops | plat_support | amsdp_admin | org_admin | branch_admin | receptionist | floor_asst | doctor_asst | doctor |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| `platform.tenant.read` (new) | ✓ | ✓ | ✓ | — | — | — | — | — | — | — |
| `platform.tenant.manage` (new) | ✓ | ✓ | — | — | — | — | — | — | — | — |
| `platform.tenant.provision` (new) | ✓ | — | — | — | — | — | — | — | — | — |
| `platform.audit.read` (new) | ✓ | ✓ | — | — | — | — | — | — | — | — |
| `platform.support.grant` (new) | ✓ | — | — | — | — | — | — | — | — | — |
| `platform.admin` (existing) | ✓ | — | — | — | — | — | — | — | — | — |
| `platform.cross_org` (existing) | ✓ | ✓ | ✓ | — | — | — | — | — | — | — |
| `audit.read` | ✓ | ✓ | — | ✓ | ✓ | ✓ (branch) | — | — | — | — |
| `org.create` | — | — | — | **removed** | **removed** | — | — | — | — | — |
| `org.read` / `org.manage` | metadata | metadata | read | ✓ / ✓ | ✓ / ✓ | — | — | — | — | — |
| `branch.read` / `branch.manage` | metadata | metadata | — | ✓ / ✓ | ✓ / ✓ | read / — | read | read | read | read |
| `facility.read` / `facility.manage` | — | — | — | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ | read | read (own floor) | read | read |
| `symptom.read` / `symptom.manage` | — | — | — | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ | read | read | read | read |
| `staff.read` / `staff.manage` | — | — | — | ✓ / ✓ | ✓ / ✓ | read / — | — | — | — | — |
| `membership.read` / `.manage` (new) | metadata | metadata | — | ✓ / ✓ | ✓ / ✓ | read (own branch) / — | — | — | — | — |
| `patient.read` / `patient.search` | — | — | — | ✓ | ✓ | ✓ | ✓ | ✓ (own floor) | ✓ (assigned doctor) | ✓ |
| `patient.create` / `patient.update` | — | — | — | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ | create / — | — | — | — |
| `doctor.*` | — | — | — | ✓ | ✓ | ✓ | — | — | — | own profile |
| `schedule.*` | — | — | — | ✓ | ✓ | ✓ | `session.create` | read (floor) | read (assigned) | read/request |
| `appointment.*` | — | — | — | ✓ | ✓ | ✓ | create/read/modify/check_in/unscheduled | read/check_in/unscheduled/read (floor) | read/check_in (assigned) | read/create/check_in/unscheduled |
| `queue.*` | — | — | — | ✓ | ✓ | ✓ | view/reorder/checkin/manage/recover/reposition | view/reorder/checkin/recover (floor) | view/recover (assigned) | view/consult/recover/reposition |
| **clinical record access** (`patient.clinical.*`) | — | — | — | — | — | — | — | — | — | ✓ (own patients) |

**Reading the matrix, four points that matter more than the ticks:**

1. **No assisting role holds any clinical capability.** `POB-08` is enforced structurally: the operational
   capabilities above are a different namespace from `patient.clinical.*`, so no combination of operational grants
   produces clinical access. Clinical permissions, if ever extended to an assistant, require a separate
   authorisation (`POB-08`) and a separate PO decision.
2. **`org.create` is absent from every tenant column** (`D-1`, `POB-19`). Provisioning happens on the platform
   plane or through the self-service workflow of §J.
3. **`super_admin` no longer appears** as a tenant role: the column is `amsdp_admin` (`POB-20`), its platform
   capabilities are gone (`D-3`), and the legacy token survives only as an alias until `R-3` (`POB-25`, §H.6).
4. **The receptionist column is branch-scoped and optional.** An organisation may hold zero receptionist accounts
   (`POB-05`); nothing in the design creates one implicitly, and no branch is invalid without one.

### F.3.1 The patient matrix (separate namespace)

| Capability | Held by `patient` | Denied |
|---|:--:|---|
| `self.organization.read` — public profile, branch list, permitted locations | ✓ (own organisation only, and only when self-service is enabled) | every other organisation |
| `self.doctor.read` — doctor directory and permitted profiles | ✓ | specialties, staff directory, other tenants |
| `self.slot.read` — availability and bookable slots | ✓ | schedules beyond published availability |
| `self.appointment.read` — **own** appointments and status | ✓ | any other patient's appointments |
| `self.appointment.create` / `self.appointment.cancel` — book or cancel **own** appointment | ✓ | booking on behalf of anyone else; cross-branch booking unless the organisation enables it |
| `patient.clinical.*`, prescriptions, diagnoses, clinical notes | **never** | all of it — `POB-14` |
| Anything in the staff or platform namespaces | **never** | by construction: `self.*` and the staff namespaces do not intersect |

The patient namespace exists so that "patient can book" never becomes "patient can read". A single `patient.*`
capability would make the boundary a matter of handler discipline; two disjoint namespaces make it a matter of
matrix membership.

### F.4 Scope rules — how each role is bounded

Scope is **data on the assignment**, checked on every request; it is never inferred from the role name.

| Role | Organisation | Branch | Floor | Doctor | Enforced by | Failure |
|---|:--:|:--:|:--:|:--:|---|---|
| `amsdp_admin` | required | optional default | — | — | membership row; branch filter only where set | `404` for a foreign org |
| `org_admin` | required | optional default | — | — | membership row; organisation-wide reads | `404` for a foreign org |
| `branch_admin` | required | **required** | optional | — | `branch_accessible` + membership branch | `404` |
| `receptionist` | required | **required** | optional | — | membership branch only | `404` |
| `floor_assistant` | required | **required** | **required** | — | membership branch + floor; queue filtered by the floor's doctors | `404` |
| `doctor_assistant` | required | **required** | **required** | **required** | membership branch + floor + `staff_doctor_assignments` | `404` |
| `doctor` | required | per assignment | — | own | `staff_doctor_assignments` (fail-closed on empty) | `404` |
| `patient` | required | — | — | — | `patient_accounts.organization_id` | `404` |

**Four rules that keep scope honest:**

1. **Organisation-wide and branch-scoped administration are different things, not a ranking.** `org_admin` acts on
   the organisation; `branch_admin` acts inside one branch and is refused outside it (`POB-03`, `POB-04`). A
   branch administrator is not a "lesser organisation administrator" with partial reach into other branches; it has
   *no* reach into them.
2. **A floor is a scope, not a new organisation.** `floor_assistant` reads and acts inside one floor of one branch.
   The floor comes from `facility_floors`, which already carries `organization_id` and `branch_id` (§C.7), so a
   floor id from another tenant fails the tenant check *before* any floor comparison runs.
3. **A doctor assignment is required, not optional, for `doctor_assistant`.** Today `staff_doctor_assignments`
   exists and the `assistant` role does not require one; the target makes an empty assignment deny access rather
   than widen it, matching the doctor path's existing fail-closed rule (`patient/main.py:68–72`).
4. **The server derives the tenant; the client never supplies it.** No new route may take `organization_id` from
   the body and trust it (`.clinerules` §3). Where a tenant id is accepted for a lookup, it is compared against the
   session's and a mismatch is `404`, not `403`.

### F.5 Delegation, membership and invitation

| Question | Answer |
|---|---|
| Who may create a staff member? | `org_admin` (`staff.manage` + `membership.manage`); `amsdp_admin` within its own organisation; a `branch_admin` may **read** members of its branch (E-2 preserved) and may not create them |
| Who may create a receptionist? | an authorised tenant administrator (`org_admin`/`amsdp_admin`), **optionally** — `POB-05` |
| Who may assign a role? | `org_admin`/`amsdp_admin`, bounded by `can_grant_role` — never a role at or above their own level, never a platform role |
| Who may schedule a future role change? | the same authority that may make it now, with the effective date recorded and audited (`POB-10`) |
| Who may assign a floor? | the authority that assigns the role; the floor must belong to the membership's branch |
| Who may remove or revoke a member? | `org_admin`/`amsdp_admin`, refused for the last active `org_admin` (`auth.py:133–149` extended over memberships) |
| May a member edit their own role, scope or membership? | **No.** Self-escalation is refused today (`identity/routes.py:194–199`); the membership endpoints repeat the rule (`TP-4`) |
| May a member hold two roles in one organisation? | **No.** One active operational role per person per organisation (`POB-09`); a change is a scheduled replacement, not an addition |
| May a person work for two organisations? | **Yes**, through separate memberships, with separate roles and separate permissions (`POB-16`); nothing carries across on switch |
| May a platform operator join a tenant? | **Never** without a support grant (§K.2); a platform operator holds no membership |
| Audit requirement | every membership create, role change, scope change, schedule, activation, revoke and refusal writes an `audit_events` row in **that** organisation with the real actor and before/after values |

### F.6 Invariants (each fails closed)

| # | Invariant | Enforcement | Source |
|---|---|---|---|
| F-I1 | A tenant token never carries a platform capability; a platform token never carries a tenant context | Matrix refuses it (`403`) today; `401 WRONG_PLANE` once `scope` exists | `D-3`, `POB-19` |
| F-I2 | No tenant role may grant a platform role, and no tenant path may create a platform principal | `create_staff_user` refuses unknown roles; after `WPA-6` the platform plane owns creation | `POB-19` |
| F-I3 | Platform capabilities reach metadata and provisioning, never clinical content | Support grant or nothing (§K.2) | `D-2`, `POB-03` |
| F-I4 | Branch and floor scope narrow a capability; they never widen it | `branch_accessible`; floor filter | `POB-18` |
| F-I5 | **Operational access is not clinical access** | disjoint capability namespaces (§F.3); negative test in `WPA-11` | `POB-08` |
| F-I6 | One active operational role per person per organisation at any instant | membership uniqueness + assignment range check (§G.4, §G.5) | `POB-09` |
| F-I7 | A person working in two organisations carries no permission from one into the other | per-request membership resolution; grant filtering by active organisation (§G.10) | `POB-16` |
| F-I8 | A membership never carries a platform capability; a patient account carries only `self.*` | write-time validation; matrix membership; `404` cross-tenant | `POB-14`, IAM `TP-2` |
| F-I9 | A future assignment is never active early | time predicate on every authorisation read (§G.5) | `POB-10` |

### F.7 What deliberately does **not** change

- The six-role *shape* of the tenant matrix: roles are added and one is split; no role is merged.
- The closed delegable list stays closed (three capabilities, nothing more).
- `"*"` stays unhonoured; an unknown resource stays denied to everyone.
- `can_grant_role` semantics stay; only the platform plane gains the right to create a platform principal.
- The frontend mirror must be updated in the same commit as any `PERMISSIONS` change
  (`frontend/tests/permissions-mirror.test.mjs` fails otherwise — an enforced invariant, not an obstacle).

---

## §G — Organisation, membership and assignment model

### G.1 Organisation types and the optional hierarchy (`POB-01`, `POB-02`)

**Four supported organisation types**, and only four:

| Type | Canonical key | What it is | Typical shape |
|---|---|---|---|
| Hospital | `hospital` | multi-department inpatient/outpatient facility | several branches, several floors, many rooms |
| Clinic | `clinic` | outpatient facility, usually one building | one branch, floors optional, rooms used |
| Diagnostic Center | `diagnostic_center` | investigations and imaging | one branch, floors optional, rooms used |
| Independent Doctor / Chamber | `independent_doctor_chamber` | one practitioner's practice | **one branch**, no floor required, a room/chamber optional |

**The hierarchy is Organisation → Branch/Facility → Floor → Room**, and the last two levels are **optional where
they do not fit the operating model**. An independent chamber must never be forced to create an artificial floor
or room to be valid (`POB-02`).

| Level | Table (exists today) | Required? | Per-type policy |
|---|---|---|---|
| Organisation | `organizations` | always | the tenant; carries `facility_type` |
| Branch / Facility | `branches` | **always** — an organisation has at least one operating location | all four types |
| Floor | `facility_floors` | **optional** | usual for Hospital; optional for Clinic/Diagnostic Center; normally absent for an independent chamber |
| Department | `facility_departments` | **optional** | grouping; not part of the required hierarchy but supported |
| Room / Chamber | `facility_rooms` | **optional**, and may hang off no floor and no department | used by all types; the "chamber" of an independent practice is a room |

**How optionality is enforced.** Not by `NOT NULL` — the schema already permits every combination (§C.7) — and not
by a frontend wizard that hides a step. It is enforced by **validation policy on write**:

- a branch is required to exist before staff, doctors or schedules can reference the organisation;
- a floor is **never** required, and a request that supplies a floor id must supply one belonging to the same
  branch and organisation (otherwise `404`);
- a room may reference neither floor nor department, and the API accepts that;
- the organisation type may **not** narrow what the API accepts — it narrows what the UI *asks for* and what the
  setup checklist *recommends*. A clinic that wants floors may have them; a hospital that models no floors is
  unusual but valid. Refusing a valid hierarchy because of the type would be a product rule the baseline does not
  state.

**What the type *does* control** (`WPA-14`):

| Behaviour | Rule |
|---|---|
| Onboarding checklist | per-type: Hospital asks for floors; an independent chamber does not |
| Terminology in the UI | "Chamber" for `independent_doctor_chamber`, "Room" otherwise |
| Multi-branch | `independent_doctor_chamber` is created with one branch and may not add a second without changing its type (a product guard, not a schema constraint) |
| Default settings | e.g. token numbering prefix suggested per type |

**Stored values are not asserted here.** `organizations.facility_type` exists, but the values actually stored in
any database were **not read** (no database was queried, §A.4). Mapping the stored vocabulary onto the four
canonical keys above is a migration-or-data decision recorded as open (`Q-E`, §W.6) — deliberately not invented.

### G.2 The model

```
staff_users (global identity — the person)
   id, username, password_hash, display_name, email*, mobile (MANDATORY — `POB-27`),
   locale, status, token_version*, created_at
        │ 1
        │
        │ *
organization_memberships (the person's role in one organisation)
   id, staff_user_id, organization_id, role, branch_id*, floor_id*,
   doctor_id* (doctor_assistant only), status, is_primary*,
   effective_from*, effective_to*, scheduled_by*, scheduled_at*,
   granted_by, granted_at, revoked_by, revoked_at, closed_reason, updated_at
        │ *                │ *
        │ 1                │ 1
        ▼                  ▼
 organizations (tenant)   facility_floors (branch + floor, when the role needs one)
        │ 1
        │ *
    branches ── 1 ── * facility_floors ── 1 ── * facility_rooms
                    └─ 1 ── * facility_departments

patient_accounts (patient self-service principal — NOT a staff membership)
   id, organization_id, patient_id, identifier_kind, identifier_normalised*,
   password_hash, contact_verified_at, status, token_version*, created_at
```

`*` = added or proposed by this programme. `organization_id` remains the **only** tenant key: the membership is a
*join* and adds no second tenant column to any business table (`O-SaaS-7`). `facility_floors` and `facility_rooms`
already carry `organization_id` as well as `branch_id`; a patient account carries the organisation it belongs to
and never a second one.

**`mobile` deliberately carries no asterisk.** Under `POB-27` it is a requirement of every account, not an addition this
programme is proposing: every `staff_users` row and every `patient_accounts` row must carry a mobile number, and it is
the only identifier that authenticates (§A.2d, §I.6). The column is nullable **today**, so the requirement is stated and
enforced as follows rather than overclaimed: the API refuses to create an account without a mobile number (`WPA-7`), no
activation path other than a consumed SMS challenge exists (§I.3.2), and turning the column `NOT NULL` is a `M-3b`-style
schema change that needs existing rows enrolled first — the enrolment ruling is **`Q-P`** (§W.6). No `NOT NULL` claim is
made here that a backfill has not earned.

### G.3 `staff_users.organization_id`: what changes, and in what order

Today the column is `NOT NULL` (`models.py:201`). A registered person who has not yet created an organisation has
no value for it, and inventing one (a placeholder organisation) would manufacture exactly the artefact `MT-01`
punishes.

| Option | Shape | Verdict |
|---|---|---|
| **G-A** Make it nullable; role moves to the membership | one identity table, one join | **Chosen** — IAM §8.1's model (`D-4`) |
| **G-B** Keep it `NOT NULL`; public identities live in a separate `accounts` table until promoted | two identity tables | Rejected: duplicates the identity model — the cost `MT-09` already demonstrates |
| **G-C** Placeholder "unassigned" organisation for new registrations | one identity table, fake tenant | Rejected outright: manufactures a tenant and pollutes every aggregate |

**It becomes a nullable, non-authoritative compatibility column, not an authority.** After `M-6` nothing may read
`staff_users.organization_id` to decide a tenant: the tenant comes from the active membership (§H.1). The column is
retained only so that old code paths and old tokens do not break mid-migration, and its removal is a later,
separate step — **not** part of this programme (§W.3).

**Sequencing is the security property, not a preference.** `WPA-4` lands the table and the backfill; `WPA-5`
switches the token and the read path to the membership; only then does `M-6` relax the column; `WPA-7` is the first
package that can create a person with no organisation. Doing `M-6` earlier would permit a `staff_users` row with no
organisation while `auth.py:346–375` still trusts the token's `org` — a principal whose token names an organisation
in which it holds no membership. That is the exact failure mode this programme exists to remove.

### G.4 Membership invariants

| # | Invariant | Enforcement | Source |
|---|---|---|---|
| G-I1 | **At most one membership in force per (person, organisation) at any instant** — and therefore one active operational role per organisation | **primary:** the serialised overlap check of §G.5.1 (person-row lock + range overlap test — the only mechanism that can see *future* ranges); **secondary:** a partial unique index on the **derived** label, `(staff_user_id, organization_id) WHERE status='active'`, which can fire only if reconciliation is wrong. **The index is a belt, not the guarantee**, and §G.5.4 says why | `POB-09` |
| G-I2 | A token names exactly one membership and one organisation | `mem` + `org` claims; `mem` resolved every request | `POB-16` |
| G-I3 | The effective role is the membership's role — never a union of memberships | `AuthContext.role` from the membership row | `POB-09` |
| G-I4 | A revoked, suspended or ended membership fails on the **next request** | the single access predicate of §G.5 (`resolve_membership()`), evaluated per request; refusal is `403` (about the caller's own session, not an existence oracle) | `POB-10`, `POB-16` |
| G-I5 | At least one active `org_admin` per active organisation | `count_active_org_admins` (`auth.py:133–149`) extended to memberships | carried forward |
| G-I6 | A membership never carries a platform capability | matrix forbids it; write-time validation refuses platform/unknown capabilities | `POB-19` |
| G-I7 | A person is never deleted; a membership is **closed**, never removed; its assignment **facts** are never rewritten | no `DELETE` path; append-only audit records the previous value of every lifecycle-metadata write (§G.5) | carried forward, `POB-12` |
| G-I8 | **A receptionist membership must carry a branch** | write-time validation; `branch_id NOT NULL` for `receptionist` and `branch_admin` in the membership service; index not required | `POB-05` |
| G-I9 | A `floor_assistant` membership must carry a branch **and** a floor; a `doctor_assistant` membership must additionally carry a doctor | write-time validation; the floor and doctor must belong to the same branch/organisation | `POB-06`, `POB-07` |
| G-I10 | Multiple staff may share one role and one scope | no uniqueness on `(organization_id, role, branch_id, floor_id)` — by design | `POB-11` |
| G-I11 | **`status` is a derived label and can never grant access** | no authorisation path reads it; §G.5.4 names the one place that reads it (reporting) and the detector that finds it stale | Revision 4 (correction A) |
| G-I12 | **Assignment facts are write-once; lifecycle metadata is written only by the four transitions `T1`–`T4` of §G.5** | the transitions are the only writers; any other `UPDATE` on the table is a defect `WPA-11` must detect | Revision 4 (correction A) |
| G-I13 | **Suspension is a separate control keyed on (person, organisation) — never a state of the assignment row** | `membership_suspensions` + the `NOT EXISTS` arm of the predicate; suspending writes no assignment row | Revision 4 (corrections A, D) |
| G-I14 | **A terminal row's range is frozen** | after `ended`/`revoked`, `role`, scope columns and `effective_from`/`effective_to` are refused by the write path; a wrong range is corrected by revoke + new grant, never by editing the past | `POB-12`, Revision 4 (correction D) |

**G-I1 does not mean one membership per person.** It means one *active* membership **per organisation**. A person
who works in three hospitals holds three memberships — different organisations, different roles, different
permissions, no carry-over (`POB-09`, `POB-16`).

**Why G-I8 is a validation and not a column constraint.** `branch_id` must remain nullable for organisation-wide
roles (`org_admin`, `amsdp_admin`), so "a receptionist has a branch" cannot be expressed as `NOT NULL` on the
column. It is expressed in the single membership-write path and asserted by a reconciliation query in `WPA-11` —
which is weaker than an index and is stated as such rather than dressed up. `Q-F` records the stronger option
(a role-conditional `CHECK`, or a partial index on `branch_id IS NULL AND role IN (...)`) as an open hardening
detail for `WPA-14`.

### G.5 Effective-dated assignments and history (`POB-10`, `POB-12`)

**The ruling.** An authorised administrator may **schedule** a role or assignment change for a specified effective
date and time. **At that instant the previous assignment ends and the new assignment begins.** History is
preserved: the **facts** of an assignment — who held which role, in which scope, from when to when — are never
overwritten, and a future assignment never becomes active early (`POB-10`, `POB-12`). "Never overwritten" is
narrowed to *facts* immediately below, and the reason is stated plainly: the design **does** update lifecycle
metadata on the row, so a document claiming total row immutability would be describing a system it does not have.

**The model: time ranges over write-once facts, plus one separate suspension control.** An assignment row is a
half-open interval `[effective_from, effective_to)`; `effective_to = NULL` means "no planned end". The row mixes two
kinds of data, and this revision separates them explicitly, because V1.2 called the row "never rewritten" while
also updating it:

| Kind | Columns | Rule |
|---|---|---|
| **Assignment facts** — who, what, where, from when | `staff_user_id`, `organization_id`, `role`, `branch_id`, `floor_id`, `doctor_id`, `is_primary`, `effective_from`, `created_by`, `created_at` | **write-once**: never `UPDATE`d after `INSERT`. Different facts ⇒ a different row |
| **Lifecycle metadata** — where the assignment is in its life | `effective_to`, `status`, `superseded_by_id`, `closed_reason`, `revoked_at`, `revoked_by`, `reconciled_at`, `note` | written **only** by the four transitions `T1`–`T4` of §G.5, each of which records the previous value in `audit_events` **before** writing |
| **Suspension** — whether access is currently withheld | `membership_suspensions`: `staff_user_id`, `organization_id`, `suspended_at`, `suspended_by`, `suspend_reason`, `suspended_until`, `lifted_at`, `lifted_by` | a **separate control** — not a membership column, not a status value. Suspending writes **no** assignment row |

`status` therefore carries the derived label only: `scheduled`, `active`, `ended`, `revoked`. **Suspension is
deliberately not a status value**: it is orthogonal to the range (a suspended assignment is still the assignment in
force), it is reversible without touching the range, and folding it into `status` would make label reconciliation
decide access — precisely the failure mode correction A removes.

**The authority is one predicate, written once, applied on every read.** Every authorisation path resolves the
membership through `resolve_membership(person, organisation)`; there is no second copy of this logic anywhere:

```sql
-- the ONLY access predicate (V1.3). `status` does not appear here, and must not.
SELECT m.*
  FROM organization_memberships m
 WHERE m.staff_user_id   = :person
   AND m.organization_id = :org
   AND m.revoked_at IS NULL
   AND m.effective_from <= now()
   AND (m.effective_to IS NULL OR m.effective_to > now())
   AND NOT EXISTS (
         SELECT 1 FROM membership_suspensions s
          WHERE s.staff_user_id   = m.staff_user_id
            AND s.organization_id = m.organization_id
            AND s.lifted_at IS NULL
            AND (s.suspended_until IS NULL OR s.suspended_until > now()));
```

That is what makes "the old assignment ends and the new one begins at the effective instant" true **without a
background job**: at `T` the predecessor's `effective_to = T` stops matching and the successor's
`effective_from = T` starts matching — same query, same instant, no actor, no cron, no worker. A person with no row
in force (a gap between assignments, or an organisation they have left) resolves to **no membership**, and access
fails closed with `403`.

**Transition T1 — writing a scheduled change.** One transaction, one lock, no partial state:

```
BEGIN
  0. SELECT ... FROM staff_users WHERE id = :person FOR UPDATE     -- serialises ALL assignment writes for this person
  1. authorise the caller (membership.manage + can_grant_role + scope of the target role)
  2. validate the successor: role, branch, floor, doctor, effective_from > now()
  3. re-read the person's current assignment for that organisation (the predicate above)
  4. overlap check: the successor's range must not overlap any range of
     (staff_user_id, organization_id) — including scheduled rows and in-force rows
  5. INSERT the successor with status='scheduled'
  6. UPDATE the predecessor SET effective_to = :T, superseded_by_id = :successor,
                                closed_reason='planned_successor'
     -- lifecycle metadata ONLY; the predecessor's facts and its role are untouched
  7. record_audit(membership.change.scheduled, before={predecessor's prior effective_to},
                  after={successor id, effective_from=:T}, effective_at=:T)
  8. reconcile_membership_status(:person)          -- label only; never access (§G.5.2)
COMMIT
```

**Why `effective_to` is set on the predecessor immediately.** It is a *planned end*, not an act: the predecessor
remains in force until `T` because its range still contains `now()`. Setting it at scheduling time means the change
needs no second transaction at `T` and cannot be forgotten. It also creates one obligation — the value it replaced
must stay recoverable — which is why step 7 audits it and why cancellation restores it.

**Transitions T2–T4. There are exactly four, and they are the only writers of lifecycle metadata:**

| Id | Transition | What it does (same transaction, same person lock) | Columns written | Audit event |
|---|---|---|---|---|
| `T1` | `schedule_change` | insert the successor, plan the predecessor's end (above) | successor: `effective_from`, `status='scheduled'`; predecessor: `effective_to`, `superseded_by_id`, `closed_reason` | `membership.change.scheduled` |
| `T2` | `cancel_scheduled` | withdraw a row whose `effective_from > now()` **and restore the predecessor's planned end** to the value T1's audit event recorded | successor: `revoked_at`, `revoked_by`, `closed_reason='cancelled_before_effective'`, `status='revoked'`; predecessor: `effective_to` ← prior value | `membership.change.cancelled` — before/after carries **both** rows |
| `T3` | `end_or_revoke` | end an in-force or future assignment **now**; `closed_reason` selects `revoked` / `member_left` / `role_split` / `org_closed`, and **only `revoked` sets `revoked_at`** | `effective_to = now()`, `revoked_at`, `revoked_by`, `closed_reason`, `status` = `revoked` or `ended` | `membership.revoked` or `membership.ended` |
| `T4` | `reconcile_membership_status` | label maintenance only — defined below | `status`, `reconciled_at` | **none, by design** |

**Cancelling is revoking an assignment that has not begun.** It uses the same primitive as `T3` and has the same
audit shape; it differs in exactly one respect — it must **restore the predecessor's planned end**, because `T1`
changed that value on the strength of a change now withdrawn. `superseded_by_id` is deliberately **not** cleared: the
chain should record that a successor was proposed and withdrawn.

**Suspension is not one of the four.** It is a control on `membership_suspensions` (§G.5.2, `G-I13`), keyed on
(person, organisation). It writes no assignment column, does not end or alter a range, and is therefore reversible
without rewriting anything.

**Revocation is immediate; a natural end is not an act at all.** Revoking ends the assignment **now**, not at a
future instant — `effective_to = now()`, `revoked_at`, `revoked_by`, `closed_reason='revoked'` — so the very next
request fails (`G-I4`), with `audit_events` in that organisation. A *natural* end needs no act: when the planned
`effective_to` passes, the predicate simply stops matching and **no audit event is written**, because no actor acted.

**Nothing happens at the effective instant, and that is the design.** There is no cron, no worker, no queue and no
"pending activation" job to add to the deployment; the instant is a property of the data and the query. Writing an
`activated` audit event at `T` would require a writer to exist at `T` — that is, exactly the scheduler this design
declines to depend on — so the trail records the **intent** (`T1`, carrying `effective_at`) and the data records the
**outcome** (§G.5.3). This is a limitation stated rather than hidden: an auditor reading `audit_events` alone will
find no "activation" event, and the change log records why.

**The one operation that reconciles the cached label, defined exactly.** `reconcile_membership_status(p_staff_user_id)`:

- **What it does** — exactly two `UPDATE`s in this order, then `reconciled_at = now()`:
  1. rows whose range **has ended** → `status='ended'`, only where `revoked_at IS NULL`;
  2. rows **labelled** `scheduled` whose range **has begun** → `status='active'`.
  Idempotent — a second run changes nothing — and race-safe, because it only ever runs under the person's row lock.
- **When it runs** — only inside a transaction that **already holds** `SELECT … FROM staff_users WHERE id = :person
  FOR UPDATE`. Its callers are exactly four: (a) every assignment write, as step 8 above; (b) the `M-2` backfill;
  (c) an explicit administrative repair, which must take the same lock; (d) `WPA-11`'s detector in **read-only**
  mode, which counts stale labels and writes nothing. It **never** runs on the request path and **never** on a timer.
- **What it cannot do** — grant or withhold access. It writes a label, and no authorisation path reads that label
  (§G.5.4). A row reconciled to `active` whose range has already ended still fails the predicate; a row left
  labelled `scheduled` past its start still passes it.
- **Why the order is close-then-promote** — the partial unique index permits one `active` label per (person,
  organisation), so promoting a successor before closing a stale predecessor violates it. That ordering is a
  consequence of keeping the label at all, and `WPA-14`'s acceptance criteria name it.

**History, preserved in three layers — and never by pretending the row is immutable:**

1. **Facts are write-once and rows are never deleted.** A change of role, scope or start instant is a **new row**,
   never an edit, and no code path issues `DELETE`.
2. **Every metadata write records its prior value in `audit_events` first** — actor, before, after, effective
   instant — append-only (`.clinerules` §3). This is what keeps `POB-12`'s *"do not overwrite history"* true even
   though `effective_to` genuinely moves: the previous value survives outside the row.
3. **`superseded_by_id` gives a readable chain** — *"who held this role, from when, to when, replaced by whom"*.

The preservation of **assignment history** (layers 1 and 3) is therefore *not* the same thing as the **append-only
audit trail** (layer 2), and this document no longer conflates them. Together they answer *"who was the branch
administrator on 12 March"* by one query over ranges (§G.5.3), which a status column alone cannot do — and that is
why the status column is not the authority.

#### G.5.1 How overlap is prevented, and what cannot be prevented

| Layer | Mechanism | Covers | Strength |
|---|---|---|---|
| Transaction | `SELECT … FOR UPDATE` on `staff_users` at the head of **every** assignment write | two concurrent schedulers for the same person: the second waits, then sees the first's range and fails the overlap check | **serialising** — the primary control |
| Range check | the overlap query of step 4, run inside that transaction | overlapping ranges in the same organisation, including future ones the index cannot see | **complete for a serialised writer** |
| Database | exclusion constraint `EXCLUDE USING gist (staff_user_id WITH =, organization_id WITH =, tstzrange(effective_from, effective_to, '[)') WITH &&)` | the same rule if a future code path forgets the lock | **strong, but requires the `btree_gist` extension** (`Q-F`) |
| Reconciliation | a query in `WPA-11` listing any overlapping ranges | a writer that bypassed both the lock and the constraint | **detective only** |

**What is stated honestly:** the exclusion constraint is the only one of these that survives a careless future
contributor, and it is **not** part of `M-10`'s first cut because the extension's availability was not verified
(no database was queried, §A.4). `M-10` lands the columns, the indexes on `(staff_user_id)` and
`(organization_id, role)`, and the transaction lock; the exclusion constraint is a recorded hardening step
(`Q-F`) that `WPA-14` must either add or explicitly decline with a reason. Until then enforcement is **the lock
plus the check**, and this document says so rather than claiming a constraint it has not specified into a
migration.

#### G.5.2 The five states and the six situations, in one table each

**The states are computed, never read by an authorisation path.** Four are labels carried on the row; suspension is
the independent control. One expression defines all five, and it is the *same* expression as the access predicate —
there is no second definition to drift:

| State | Definition in the data | Access? | Terminal? | How it is left |
|---|---|---|---|---|
| `scheduled` | `effective_from > now()` and `revoked_at IS NULL` | **no** | no | time (→ `active`), `T2` cancellation, `T3` revocation |
| `active` | in force: `revoked_at IS NULL` and `effective_from <= now() < effective_to` | **yes**, unless suspended | no | time (→ `ended`), `T3` revocation |
| `suspended` | a live `membership_suspensions` row (`lifted_at IS NULL`, `suspended_until` null or future) over an `active` assignment | **no** | no — reversible | lift, or `suspended_until` passing |
| `ended` | `effective_to <= now()` and `revoked_at IS NULL` | **no** | **yes — frozen** | — |
| `revoked` | `revoked_at IS NOT NULL` | **no** | **yes — frozen** | — |

**The asymmetry V1.2 left implicit:** `scheduled`, `active` and `suspended` are **time-relative** — they describe
where `now()` falls; `ended` and `revoked` are **terminal facts** — they describe what was decided. Only the terminal
states are frozen (`G-I14`), and only the time-relative ones are ever written by `T4`.

**The six situations, which V1.2 described in overlapping prose:**

| # | Situation | What acts at that moment | Field or control that decides | What the next request sees | Existing sessions | Audit event written | Reversible? |
|---|---|---|---|---|---|---|---|
| 1 | **Scheduled future change** | an authorised actor (`T1`) | predecessor's `effective_to = T`; successor's `effective_from = T`, `status='scheduled'` | unchanged — the predecessor's range still contains `now()`, so access continues exactly as before | untouched | `membership.change.scheduled` | **yes** — `T2` |
| 2 | **Assignment becomes effective by time** | **nothing** — no actor, no job | the range boundary in the predicate | the successor's role and scope; the predecessor no longer resolves, so a token naming it fails at `H.5` step 6 with `403` | **not invalidated** — the failure is per request, not per session | **none, by design** (see below) | n/a |
| 3 | **Immediate suspension** | an authorised actor, on `membership_suspensions` | `lifted_at IS NULL` + `suspended_until` | `403` on the very next request | **not invalidated** | `membership.suspended` | **yes** — lift |
| 4 | **Immediate revocation** | an authorised actor (`T3`) | `revoked_at` set, `effective_to = now()` | `403` on the very next request | **not invalidated** | `membership.revoked` | **no** |
| 5 | **Natural end** | **nothing** if the planned end passes; an authorised actor if ended early (`T3`, `closed_reason='member_left'`) | `effective_to` | `403` — no membership resolves | **not invalidated** | **none** when the planned end merely passes; `membership.ended` when ended early | **no** |
| 6 | **Historical retention and permitted correction** | an authorised actor | `closed_reason`, `note` only (`G-I14`) | nothing — the row is already terminal and resolves for nobody | untouched | `membership.metadata_corrected`, carrying before/after | the *correction* is reversible only by a second, equally audited correction |

**Suspension is keyed on the slot, so it outlives any single assignment row.** Because `membership_suspensions` (created by `M-10a`) is
keyed on `(staff_user_id, organization_id)` and not on a membership id, it survives a successor becoming effective:
the successor **passes** the range test and **fails** the suspension test. The consequence is deliberate and worth
stating plainly — **a suspension does not cancel a planned change.** The change happens as scheduled and stays
invisible in effect until the suspension is lifted; cancelling the change is `T2`, a separate decision by an actor,
and this design refuses to collapse the two.

**Restoration rebuilds nothing.** Lifting writes `lifted_at` and `lifted_by` on the suspension row
(`membership.suspension_lifted`) and changes **no** assignment column, so no historical fact is rewritten; access
resumes exactly where the range says the assignment is. If the range has ended meanwhile, lifting restores nothing,
because the predicate's range arm fails — the correct outcome, not an oversight.

**Sessions are not destroyed by suspension or revocation, and that is not a gap.** The token stays a *valid session*;
the *membership* stops resolving, so every request fails at `H.5` step 6 with `403`. Killing sessions as well is a
**separate, optional** act (`H.5`'s `jti` revocation, used for credential compromise) and is **not** required for
correctness, because no authorisation decision is taken from the session row. Two consequences are accepted
deliberately: a **suspended** person's access becomes usable the moment the suspension is lifted, **without a forced
re-login** — which is what "reversible" has to mean for the operator — and a **revoked** person keeps a live session
with no membership, which resolves to nothing and is therefore harmless. `token_version` is **not** bumped by either,
because there is no cached permission set for a bump to invalidate: the membership is re-read on every request
(`G-I11`). No permission cache is specified anywhere in this architecture; if one is ever added it must be invalidated
by the membership row and never by a TTL, and §G.5.4's rule binds it.

#### G.5.3 How a historical question is answered, and what may be corrected

Both queries below are read-only and read the same data the access predicate reads — which is the point: an auditor
and the application cannot arrive at different answers.

```sql
-- "who held which role in organisation :org at instant :t?"
SELECT staff_user_id, role, branch_id, floor_id, doctor_id, is_primary,
       effective_from, effective_to, revoked_at, closed_reason
  FROM organization_memberships
 WHERE organization_id = :org
   AND effective_from <= :t
   AND (effective_to IS NULL OR effective_to > :t)
 ORDER BY effective_from;

-- "was access withheld at :t, and why?" — the suspension control answers independently
SELECT staff_user_id, suspended_at, suspended_until, suspend_reason, lifted_at
  FROM membership_suspensions
 WHERE organization_id = :org
   AND suspended_at <= :t
   AND (lifted_at IS NULL OR lifted_at > :t)
   AND (suspended_until IS NULL OR suspended_until > :t);
```

**Revocation does not rewrite the past, and retroactive revocation is not modelled.** `T3` sets
`effective_to = now()`, so a query at an earlier instant still reports the assignment as in force there — which is
the fact. *When the decision was taken* lives in `audit_events`, and the two together answer both "who had it then"
and "when was it taken away". A design that back-dated `effective_to` would answer neither question honestly, so it
is excluded rather than left optional.

**What may be corrected once a row is terminal (`G-I14`):**

| Field | Correctable? | Route |
|---|---|---|
| `closed_reason`, `note` | **yes** | `membership.metadata_corrected`, before/after in `audit_events` |
| `role`, `branch_id`, `floor_id`, `doctor_id`, `is_primary` | **no** | `T3` revocation + a new row carrying the correct facts; the erroneous row is retained, never erased |
| `effective_from`, `effective_to` | **no** — frozen once terminal | as above; a wrong end date on a *live* row is a revocation, not an edit |
| `revoked_at`, `revoked_by` | **no** | a mistaken revocation is restored by a **new grant**; the revocation is never cleared |
| a suspension window | **no** | lift it and record a new suspension; both rows remain |

**Why the refusals are absolute.** `POB-12` requires history that is retained and not overwritten, and every refusal
above exists so that a later reader cannot be shown a past that never happened. The cost — a second row where an
edit would have sufficed — is accepted deliberately.

#### G.5.4 What a stale label, token or cache can and cannot do

| Artefact | Where it lives | Can it grant access? | Why not | What catches it |
|---|---|---|---|---|
| `status` label | `organization_memberships.status` | **no** | no authorisation path reads it; it exists for indexes, reporting and display only | `WPA-11` detector: label disagrees with computed state, or a second `active` label per (person, organisation), or a live suspension on a terminal row |
| `mem` / `org` token claims | JWT | **no** | the named membership is re-resolved through the predicate on every request; a claim is a *question*, not an answer | `H.5` step 6 returns `403` when it does not resolve |
| capability matrix (role → capabilities) | code, `common/permissions.py` | **no, on its own** | it maps a role that a *resolved* membership supplies; with no membership there is no role to map | refusal occurs before any capability is consulted |
| session row (`jti`, `expires_at`) | `user_sessions` | **no** | it answers "is this session live", never "may this person act" | `H.5` steps 3–4, then step 6 |
| frontend state, hidden or disabled controls | browser | **no** | `.clinerules` §3 — the UI is never the safety boundary | server-side refusal, audited |
| `audit_events` | append-only table | **no** | it records decisions; it never participates in one | — |

**Two rules follow, and they are the whole of this subsection:**

1. **A label that lags is a reporting defect, never an access defect.** A stale `active` on a range-ended row grants
   nothing, because the predicate fails; a stale `scheduled` on a begun row withholds nothing, because the predicate
   passes. That is exactly why `T4` is safe running only on writes — its correctness is not load-bearing.
2. **Access can be restored by exactly three things, and all three are explicit:** the range reaching a scheduled
   assignment's `effective_from` — the one restoration that needs no actor, and precisely what `POB-10` requires;
   lifting a suspension; or a new grant. **Nothing else restores it** — not a TTL elapsing, not a cache expiry, not
   a re-login, not a status reconciliation, not a reissued token, and not a redeployed frontend.

### G.6 The one-managed-organisation rule (`D-8`, narrowed by `POB-21`)

**The ruling, as the baseline carries it.** A person may **administer at most one** organisation and may **work in
many** (`D-8`). The uniqueness rule applies to **`org_admin` and `amsdp_admin`**; **`branch_admin` is not a
managed-organisation role** (`POB-21`, which answers the question V1.1 recorded as open `D-8.1`).

| Role | Managed? | Why |
|---|---|---|
| `org_admin` | **yes** | organisation-level administration |
| `amsdp_admin` (today's `super_admin`) | **yes** | the organisation's highest administrator |
| `branch_admin` | **no — settled by `POB-21`** | branch-scoped operational delegation; administering a branch is work, not owning an organisation |
| `receptionist`, `floor_assistant`, `doctor_assistant`, `doctor` | no | work roles (`POB-09`) |

**The constraint, in the two states it must exist in:**

```sql
-- M-9  (WPA-4): the predicate names the tokens that exist at that moment
CREATE UNIQUE INDEX uq_membership_one_managed_org
    ON organization_memberships (staff_user_id)
    WHERE status = 'active' AND role IN ('super_admin', 'org_admin');

-- M-9a (WPA-6): after the rename, create the new predicate THEN drop the old one
CREATE UNIQUE INDEX uq_membership_one_managed_org_v2
    ON organization_memberships (staff_user_id)
    WHERE status = 'active' AND role IN ('amsdp_admin', 'org_admin');
DROP INDEX uq_membership_one_managed_org;
```

**Which predicate is which, stated once so no reader has to infer it** — the correction JR-09 and V-09 asked for:
`M-9` creates the index with **the tokens that exist when it runs** (`super_admin`, `org_admin`); `M-9a` migrates
the predicate to `amsdp_admin`/`org_admin`; **the `M-9a` form is the steady state**, and it is what every other
section means when it says "the managed-organisation index". The index is on **`staff_user_id`** — not on a
verified e-mail or mobile; the verified-identifier uniqueness §G.7 relies on is a *different* index on a
*different* table, and V1.1's wording blurred the two.

**Why a partial unique index and not something else:**

| Option | Verdict |
|---|---|
| Frontend check or a disabled button | **Rejected** — `.clinerules` §3: the UI is never the safety boundary |
| Application-level `SELECT` before `INSERT` | **Insufficient alone** — two concurrent submissions both see "none". Kept as the *friendly* pre-check (§J.7) |
| Trigger with `SELECT COUNT(*)` | Works, but procedural code on the hot path, harder to audit than an index |
| **Partial unique index** | **Chosen** — race-free, declarative, visible in `pg_indexes`, and it holds even if a future code path forgets the rule |
| Exclusion constraint over time ranges | **Stronger**, and the right long-term form; blocked on `btree_gist`, recorded as `Q-F` |

**Lifecycle rules the index cannot express, so they are stated as invariants:**

| # | Rule |
|---|---|
| `G-M1` | **Ownership transfer** is close-then-grant in **one transaction** with **one effective instant**, so the index never sees two active administrative memberships — even for a microsecond. A *scheduled* transfer sets the incumbent's `effective_to = T` and inserts the successor as `scheduled`; the promotion at `T` flips the incumbent to `ended` **before** the successor becomes `active`, in that order, under the same row lock |
| `G-M2` | **Organisation closure or suspension** must close the owner's administrative membership; the index cannot see `organizations.status`, so the closure path enforces it and `WPA-11` checks it with a reconciliation query |
| `G-M3` | A membership is **never deleted** (`G-I7`); closing is a range end and a status, which is what keeps the predicate honest |
| `G-M4` | The *work* memberships of that same person are **unconstrained** — that is the point of `D-8` and `POB-16` |
| `G-M5` | A second managed membership is refused with **`409 POLICY_ONE_MANAGED_ORG`** and an audit event; never a silent ignore, and never a `403` that would disclose the other organisation's existence |

**The ordering rule in `G-M1` is load-bearing**, and it is the one place where the index and the time ranges meet:
a stale incumbent may still read `status='active'` after its range has ended, so the promotion of its successor
would collide with the index. The activation update therefore always runs in this order, under one lock:

```sql
-- 1. close what has ended
UPDATE organization_memberships SET status='ended'
 WHERE staff_user_id = :person AND status='active'
   AND effective_to IS NOT NULL AND effective_to <= now();
-- 2. then promote what has begun
UPDATE organization_memberships SET status='active'
 WHERE staff_user_id = :person AND status='scheduled'
   AND effective_from <= now();
```

Reverse the order and the second statement fails on the unique index. That is a deliberate, tested constraint, not
an incidental ordering (`WPA-14`'s acceptance criteria name it). **This block is not a second implementation:** it is
steps 1–2 of `reconcile_membership_status` (§G.5.2), shown here on one person's rows, so the ordering lives in one
place and `G-M1` merely names the property that ordering protects.

**What the index does not do, stated so nobody over-claims it.** It enforces the rule **per identity row**. It
cannot know that two `staff_users` rows are one human — that is §G.8, a limit on the *strength* of the rule, not on
its implementation. And it cannot express "at most one managed membership **at any future instant**"; scheduling a
second managed organisation therefore also schedules the closure of the first to the same instant, checked
in-transaction under the lock (`G-M1`), with `Q-F`'s exclusion constraint the hardening that would make it a
database fact.

**A suspension does not free the managed slot.** `G-M1` and `G-M5` govern the **assignment**, not access: a suspended
`org_admin` still holds that organisation's managed membership, so a second one is refused with
`409 POLICY_ONE_MANAGED_ORG`. The alternative — suspension freeing the slot — would let a suspension quietly become an
ownership transfer, and would make occupancy of the slot depend on a label. Transfer of ownership is `G-M1`
(close-and-grant at one instant) and nothing else.

### G.7 Representing each role's assignment, with examples

| Role | `organization_id` | `branch_id` | `floor_id` | `doctor_id` | Example |
|---|:--:|:--:|:--:|:--:|---|
| `amsdp_admin` | required | null or default | — | — | the chamber owner; one membership, one organisation |
| `org_admin` | required | null or default | — | — | a hospital's administrator |
| `branch_admin` | required | **required** | optional | — | administrator of the Uttara branch only |
| `receptionist` | required | **required** | optional | — | front desk at the Dhanmondi branch |
| `floor_assistant` | required | **required** | **required** | — | third-floor assistant managing the queues of the doctors on floor 3 |
| `doctor_assistant` | required | **required** | **required** | **required** | assistant to Dr Sadat Safi at the branch and floor where he consults |
| `doctor` | required | per assignment | — | own | a visiting specialist at two branches of one hospital |

**Two assignments that are commonly confused, kept apart on purpose:**

- A **Floor Assistant** is not assigned to a doctor. It serves every doctor operating on its floor, which is why
  its scope is *branch + floor* and its queue view is filtered by the floor's doctors — a filter, not an
  assignment.
- A **Doctor Assistant** is assigned to exactly one doctor and cannot see another doctor's queue even on the same
  floor (`POB-07`). Its scope is *branch + floor + doctor*, and all three must agree.

**One person, two organisations, different roles** — permitted, and the reason membership is the unit of authority:

| Membership | Organisation | Role | Branch | Floor | Doctor |
|---|---|---|---|---|---|
| 1 | Dr Safi's chamber | `amsdp_admin` | (the chamber) | — | — |
| 2 | Uposhak Hospital | `doctor` | Dhanmondi | — | self |
| 3 | Another hospital | `branch_admin` | Gulshan | — | — |

Membership 3 is a `branch_admin`, which is **not** a managed organisation (`POB-21`), so it does not collide with
`uq_membership_one_managed_org` — while memberships 2 and 3 carry no permission into the chamber, and the chamber's
`amsdp_admin` carries nothing into either hospital (`POB-16`).

### G.8 Identity proofing, account linking, and the honest limit of the rule

`D-8` requires the rule not be bypassable "where the system can reliably identify the same account", and forbids
treating e-mail/mobile matching as proof of a shared human. The design therefore separates **what is certain** from
**what is only a signal**.

| Control | Rule | Certainty |
|---|---|---|
| One verified identifier, one identity | partial unique index on the normalised verified e-mail and on the canonical mobile (`M-3b`) | **certain** — a second identity cannot claim the same verified identifier |
| A second identifier on the same person | **linking**: an authenticated person verifies an additional e-mail/mobile onto the **same** identity | **certain** — the sanctioned path |
| An identifier already attached elsewhere | verification cannot complete; the flow points to sign-in/recovery, never revealing the other account | **certain** |
| Identical **name** | allowed, recorded; **never** a merge signal | signal only |
| Same device, IP subnet, address, similar name | recorded as a risk signal for later review; **no automatic merge, no automatic block** | signal only |
| Automatic merge of two verified identities | **prohibited** — a shared clinic phone in a waiting room would merge two humans | — |
| Manual merge | a platform operation, two-person, fully audited; **out of MVP scope** (§S) | deferred |

**Therefore the rule's strength is stated exactly:** it is enforced against **one verified identity**, and a
determined person holding two *fully verified* identities is indistinguishable to the system until a
human-identifying artefact is required. That upgrade path is an extension point, not a build.

**Doctor proofing is settled and separate** (`POB-26`, answering `D-8.2`): the **BMDC registration number** is the
additional proofing path for doctors, and **no general additional proofing requirement applies to all staff in
MVP**. It is a distinct concern from patient contact verification (`POB-15`) and the two must not be conflated in
code, in the schema or in the UI. One question is left open because the baseline states a *path*, not a *gate*:
whether a doctor may be activated without BMDC verification recorded (`Q-G`, §W.6).

### G.9 `platform_users`, `staff_users`, `patient_accounts` — three populations, no duplicated humans

| Population | Is | Carries | Never carries |
|---|---|---|---|
| `staff_users` | **the human**, globally — the person, not the tenant | one credential, verified e-mail/mobile, `token_version`, `status` | a role, a tenant (after `M-6`), or a platform capability |
| `organization_memberships` | the person's role **in one organisation**, over a time range | `role`, `branch_id`, `floor_id`, `doctor_id`, status, range, grant/revoke attribution | a credential, an identity, a second tenant key |
| `platform_users` (`M-5`) | a **separate principal domain**: the platform operator | own credential, `role`, own `token_version`, own signing secret | `organization_id`, `branch_id`, or any membership |
| `patient_accounts` (`M-13`) | a **separate principal domain**: a patient of one organisation | own credential, verified contact, `organization_id`, **`patient_id` once linkage is resolved** (§I.7.6), own `token_version` | any staff capability, any membership, any clinical capability |

| # | Rule | Source |
|---|---|---|
| `G-P1` | A platform principal holds **no membership** and can never be granted a tenant role | `D-3`, IAM §7.6 |
| `G-P2` | A tenant principal holds **no platform capability**, by role, config or request body | IAM §8.3 `TP-2`, `POB-19` |
| `G-P3` | The planes are signed with **different secrets** and a token from one is `401 WRONG_PLANE` on another | IAM §7.2 |
| `G-P4` | The **only** link between a human and a tenant is a membership row (or, for a patient, a patient-account row); no denormalised `organization_id` on the identity after `M-6` | `D-4` |
| `G-P5` | No identity is duplicated **inside** a plane: one `staff_users` row per person, one `platform_users` row per operator, and `patient_accounts` holds **at most one account per patient record** (partial unique on `(organization_id, patient_id) WHERE patient_id IS NOT NULL`) and **exactly one account per verified identifier** per organisation — so an unlinked account is unique by its identifier and a linked one is unique by its patient record (§I.7.2) | §G.8, `M-3b`, `M-13` |

**"Without duplicate human identities" — the precise answer.** Within each plane the requirement is met: a person
who works in three hospitals has **one** `staff_users` row and **three** memberships. Across planes the design
deliberately does **not** share an identity, because merging them would recreate the `MT-01`/`MT-08` defect — an
operator who is structurally a tenant user, whose clinical writes land in their own organisation. A patient account
is likewise not a staff identity: a doctor who is also a patient of another organisation holds two accounts in two
planes, and neither grants the other anything.

### G.10 Backfill and per-request filtering

**Backfill (design only — no data touched).** For every existing `staff_users` row, insert exactly one membership
`(staff_user_id, organization_id, role, branch_id, status='active', is_primary=true,
effective_from=<row created_at or the migration instant>, effective_to=NULL)` with `granted_by='migration:WPA-4'`.
Properties: idempotent by an explicit `WHERE NOT EXISTS` guard on `(staff_user_id, organization_id, effective_from)` — **not** `ON CONFLICT`, because effective-dated rows carry no unique (person, organisation) index to conflict on; no row deleted; no role changed; no
organisation created; reconcilable by two counts (`staff_users` rows = membership rows;
`distinct (staff_user_id, organization_id)` = membership rows). Preflight, backup and reconciliation are specified
in §N.4, because `.clinerules` §13.5 requires them before any backfill executes. Every inserted row passes through
`reconcile_membership_status` (§G.5, caller **(b)**); for a row already in force it is a no-op, so the backfill is
re-runnable without changing a single label.

**Two grant tables must be filtered by the active organisation.** `staff_capability_grants`
(`models.py:281–318`) already carries `organization_id` and an optional `branch_id`, and
`staff_doctor_assignments` (`models.py:234–261`) carries `organization_id`. Today `AuthContext.has_capability`
(`auth.py:281–298`) trusts the loaded rows without that filter — harmless while one person has one organisation,
**wrong the moment memberships exist** (`POB-16`). One-line fix in `WPA-4`, plus a test proving that a grant held
in organisation A never answers in organisation B.

---

## §H — Organisation context, sessions and switching

### H.1 The token after `WPA-5`

| Claim | Today | Target | Why |
|---|---|---|---|
| `sub` | `staff_users.id` | unchanged | the person |
| `org` | from the staff row | from the **active membership** | the tenant is chosen by an authorised act, not by the row |
| `branch` | from the staff row | unchanged (membership default) | one branch per session |
| `role` | from the staff row | from the **active membership** | one role per organisation, never a union |
| `mem` | — | membership id | names *which* assignment this session acts on |
| `ver` | — | `staff_users.token_version` | one UPDATE revokes every outstanding token |
| `jti` | — | opaque session id | names the session in the audit trail |
| `scope` | — | `tenant` \| `platform` \| `patient` | the plane boundary |

Claims never grant: `get_current_user` **resolves the membership row** and compares `org`, `role` and `ver`
against it on every request, applying the §G.5 time predicate. That converts `MT-05` from a 12-hour window into
next-request enforcement, using the same shape as the doctor-branch re-check that already exists
(`auth.py:92–129`).

### H.2 Organisation switching — copy the branch switch, do not invent one

`POST /api/v1/auth/session/organization` (new, `WPA-5`), modelled line-for-line on `identity/main.py:307–380`:

1. Body: `{"membership_id": "…"}` (or `organization_id`; one, not both).
2. Load the caller's memberships where `staff_user_id = token.sub`, applying the §G.5 predicate — a **scheduled**
   or **ended** membership is not offered.
3. Not in that set → **`404`** (non-disclosing, the same answer an unknown id gets; `.clinerules` §3); the denial
   is recorded by the existing denial middleware.
4. Re-mint the token with the membership's `org`, `role`, `branch`, `mem`; audit `session.organization.switched`
   with before/after organisation, in the **target** organisation's trail, attributing the real actor.
5. Return the token **and** the permitted-membership list, so the client never guesses.

No other route may accept a tenant from the request: the tenant comes from this session.

### H.3 Capability discovery for the frontend

`GET /api/v1/auth/me` (new, `WPA-5`), per IAM §9.3: principal id, active organisation (**id and name**), role,
branch, floor where the role carries one, effective capabilities, memberships (with their effective ranges **and any
live suspension**), and
— once the platform plane exists — `support_access`. The frontend renders from this payload and still shows the
server's `403`/`404` verbatim when a cached capability is stale.

### H.4 What the UI needs, minimally

| Need | Minimum change | Protected? |
|---|---|---|
| Show the **name** of the active organisation | `auth/me` + a shell badge | `AppShell.js` — **needs approval** (§T) |
| Switch organisation | picker calling `POST /auth/session/organization` | `AppShell.js` — **needs approval** |
| Show "no organisation yet" | new onboarding route (`pages/onboarding/*`) | no |
| Show a scheduled change | membership screen showing `effective_from` and the pending role | no |
| Show platform context separately | new `pages/platform/*` | no |

The **only** unavoidable protected-file change is the organisation badge/switch in `AppShell.js`. Everything else
can be built in new files (§O, §T).

### H.5 The `ver` + `jti` session lifecycle, and the re-login ruling

Two revocations need two primitives, and the baseline settles the refresh question in the simplest direction:

| Need | Primitive | Scope of the revoke |
|---|---|---|
| "That person must be signed out **everywhere**, now" (demotion, termination, password change, suspected theft) | `ver` matched against `staff_users.token_version` | **every** token of that person |
| "Sign **this** device out" | `jti` matched against a `staff_sessions` row | **one** login session |
| "My session expired" | **a fresh login** — no refresh token in the MVP (`POB-24`) | — |

**`POB-24` settles `D-6.1`:** re-login after session expiry is the MVP posture, with session freshness,
individual session revocation and the approved invalidation controls preserved. No refresh token is introduced,
because a refresh token is a second long-lived credential with its own theft problem, and the session row already
carries `expires_at` if a later decision wants sliding sessions.

**Storage — `M-8`, `staff_sessions`:**

| Column | Type | Note |
|---|---|---|
| `id` | text PK | the `jti`: 128-bit random, base32; **not** a secret — the signature is what grants access |
| `staff_user_id` | text FK → `staff_users.id` | the person |
| `organization_id` | text null | last authorised organisation; `null` between registration and first membership |
| `membership_id` | text null | membership last used; revalidated per request (§H.2) |
| `created_at` | timestamptz | login time |
| `last_seen_at` | timestamptz | updated at most once per minute (write-amplification guard) |
| `expires_at` | timestamptz | absolute; no sliding expiry in the MVP |
| `revoked_at` | timestamptz null | set, never cleared |
| `revoked_by` | text null | `self` \| `staff:<id>` \| `platform:<id>` \| `system:migration` |
| `revocation_reason` | text null | `logout`, `admin_revoke`, `password_change`, `role_change`, `suspicious`, `membership_revoked` |
| `client_family` | text null | truncated user-agent family only — no full string, **no raw IP** (PII minimisation) |

**Validation, per request** — the existing chain with three new steps, in this order:

1. signature and `exp` → `401`
2. `scope` matches the route's plane → `401 WRONG_PLANE`
3. **`jti` present, session row exists, `revoked_at is null`, `expires_at > now()`** → `401 SESSION_REVOKED`
4. principal exists and `status='active'` → `401`
5. **`ver` equals `staff_users.token_version`** → `401 TOKEN_STALE`
6. the membership named by `mem` **re-resolves through the §G.5 predicate** — its time range, `revoked_at IS NULL`,
   and no live suspension; the `status` label is **never** consulted → `403` when it no longer resolves in force,
   `404` per §H.2 when it is not the caller's
7. the capability check (`check()`)

Steps 3–5 are **one joined read** of `staff_sessions` and `staff_users`, not three queries: the handler already
re-reads the staff row today (`auth.py:346`), so the added cost is the session join, not a new round trip.

**Revocation paths:**

| Path | Primitive | Endpoint |
|---|---|---|
| Sign this device out | `jti` | `POST /api/v1/auth/session/logout` (**new**) |
| List my sessions | `jti` | `GET /api/v1/auth/sessions` (**new**) — id prefix, created, last seen, client family |
| Sign one other device out | `jti` | `DELETE /api/v1/auth/sessions/{jti}` (**new**, own sessions only; a foreign `jti` is `404`) |
| Tenant admin signs a staff member out | `jti` | `DELETE /api/v1/staff/users/{id}/sessions` (**new**, `staff.manage`, audited) |
| Role change, deactivation, password change, offboarding | `ver` | existing `token_version` bump, extended to the membership path |
| **Membership suspended**, or **membership revoked** | membership range + suspension control | **no token surgery and no `ver` bump** — step 6 refuses on the next request (§G.5.2); killing the sessions is the optional separate act described below |
| Membership revoked or **scheduled change taking effect** | membership range | **no token surgery**: step 6 refuses, or resolves the new assignment, on the next request |
| Platform operator disabled | `ver` | the platform plane's own `token_version` |
| Patient signs out | `jti` | the patient plane's own session row (`M-13`) |

Every revocation writes an audit event (`session.revoked` with actor, reason and target session id prefix) —
append-only, never rewritten (`.clinerules` §3). No revocation path deletes a row.

**Why suspension and revocation do not bump `ver`, stated once.** `ver` exists to invalidate a
**capability-bearing** token in one write — a demotion, a deactivation, a password change. A membership suspension or
revocation changes nothing the token *claims*; it makes the membership the token names **stop resolving**, and step 6
re-reads that membership on every request, so the very next request fails without touching a single session. Bumping
`ver` instead would sign the person out of **every** organisation — including the ones they still work in, which `D-8`
and `POB-16` explicitly permit — and would turn lifting a suspension into a forced re-login, which §G.5.2 rules out as
the operator's expectation. The optional act, for an administrator who wants the device signed out as well, is the
`jti` path with `revocation_reason='membership_revoked'`, audited like any other session revocation.

**What this does and does not fix, stated plainly.** It converts `MT-05` into "the next request is refused" and
makes an individual stolen session revocable without disturbing the person's other devices. It does **not** make a
stolen token unusable before someone notices: there is no device binding and no proof-of-possession, and this
document does not claim one.

### H.6 Platform naming and legacy alias removal (`POB-20`, `POB-25`)

| Item | Settled value | Note |
|---|---|---|
| Python constant | **`ROLE_AMSDP_ADMIN`** | so no code compares a role literal again |
| Stored token (DB and JWT) | **`amsdp_admin`** | snake case, like every other role token |
| Display label | **`AMSDP Admin`** | used in the UI, in policy labels and in audit display, **never** in a token |
| Tenant username namespace | **globally unique** within the tenant identity namespace | `POB-22`; unchanged by the rename |
| Platform username namespace | **separate table, separate uniqueness** | `POB-20`; answers `I-2` |
| Legacy alias removal | only **after at least one full maximum token lifetime has elapsed** *and* there is **evidence** that old tokens and clients no longer depend on it | `POB-25`; replaces "remove after 12 h" with "remove after 12 h **and evidence**" |

**The rename keeps the three reversible stages of §K.5** (`R-1` alias in, `R-2` data move, `R-3` alias out). What
`POB-25` changes is the **gate** between `R-2` and `R-3`: elapsed time is necessary but not sufficient, so `R-3`
additionally requires recorded evidence — a zero count of rows on the legacy value, a zero count of tokens issued
with it inside the last maximum lifetime, and no client still presenting it (`WPA-6` records how the evidence is
collected). **The alias is not removed in this programme** unless that evidence exists; leaving it in place is the
safe default and is explicitly permitted.

## §I — Identity, registration, contact verification and patient accounts

### I.1 What exists today: nothing for registration, nothing for patients

| Layer | State | Evidence |
|---|---|---|
| Backend registration route | none — the unauthenticated surface is reads/tracking only | §M.4 |
| Schema | no account table without a tenant, no verification table, no patient account table | §C.2, §D.2.6 |
| Credential policy | bcrypt with `gensalt()`; **no** password policy, no reset path | `identity/main.py:211` |
| Contact verification | never; `email`/`mobile` are unverified strings | `models.py:208–209` |
| Throttle | DB-backed per (IP, username) on login only | `identity/main.py:262–297` |
| Public site | owner-authored marketing pages, **untracked** | `frontend/pages/public/*` |

### I.2 Staff registration workflow (designed, `WPA-7`)

| # | Step | Endpoint (new) | Notes |
|---|---|---|---|
| 1 | Request an account | `POST /api/v1/public/accounts` | name, **mobile (required)**, email (**optional** — never a substitute), password, terms acknowledgement; uniform `202` whatever the outcome |
| 2 | Challenge issued | internal | single-use, hashed token, **`channel='sms'`** (§I.3.2), 24 h TTL, `used_at`, `issued_at`, attempt counter |
| 3 | Verify | `POST /api/v1/public/accounts/verify` | staff: consumes the SMS challenge and sets `mobile_verified_at`. **No email verification path exists** (`POB-27`): this workflow never writes `email_verified_at`, and the column's only possible future use is whatever `Q-O` (§W.6) permits — it never authenticates. Patients use the same mechanism on their own route, set `contact_verified_at` and then **resolve patient-record linkage in the same transaction** (§I.3, §I.7.5, §I.7.6) — verification alone never activates a patient account; replay or expiry → `410` |
| 4 | Resend | `POST /api/v1/public/accounts/verify/resend` | throttled per identity and per IP; **an SMS resend, never a switch to email** (§I.3.2) |
| 5 | Sign in | `POST /api/v1/staff/login` (extended) | resolves identity by **verified** mobile, with username compatibility (§I.6); **requires a consumed SMS OTP** (§I.3.2) |
| 6 | Create organisation | `POST /api/v1/onboarding/organizations` | §J |
| 7 | Configure | existing endpoints | §J.5 |

**A mobile number is mandatory for every AMSDP user account, and SMS OTP is required for signup and login**
(`POB-27`, §A.2d). No route in this workflow may create, activate or authenticate an account that lacks a mobile
number, and **no email-only path exists**: an email may be recorded beside the mobile number and may be verified, but
it is neither an alternative to the mobile number nor a fallback when SMS cannot be delivered (§I.3.1 rule 3, §I.3.2).
**Step 5 cannot complete without a delivered-and-consumed SMS challenge**, which means that until the deferred SMS
provider module exists, is configured and is tested, **this workflow is not operational and no report may present it as
operational** (`B-2`, `W-3`, §I.3.2's fourth layer). The password step of Revision 6 remains and is **not** a substitute
for the OTP; whether it survives *beside* the OTP is registered as open `Q-P` (§W.6) rather than decided here. **A
person may hold no organisation** at step 3 and still be a valid principal — which is only possible after `M-6` (§G.3).
An administrator cannot create a staff member without a mobile number either: the number is part of the account, and
the same challenge mechanism verifies it (§I.3), while the once-per-login OTP proves possession of it at every
subsequent sign-in.

### I.3 Contact verification: provider-independent adapter (`POB-15`)

**No SMS provider is configured, implemented or selected in this repository, and none may be invented here.** `POB-27`
requires a **provider-independent adapter** and makes **SMS OTP the required channel for signup and login**; the SMS
provider *module* is deferred to a separate implementation package (§I.3.2). **Email is not a channel for activation or
authentication** (§I.3.1 rule 3): it may be recorded and verified as contact data, and it carries no authentication
capability anywhere in this document.

| Requirement | Design |
|---|---|
| Channel abstraction | one **provider-independent** SMS delivery port: `send(destination_e164, code, purpose, correlation_id) -> DeliveryResult`; the challenge state machine never knows the provider (§I.3.2) |
| Channels defined by the adapter | **`sms`** — the **only** channel signup and login may use; `console` — **development only**, a startup failure in any other environment; `disabled` — the default. **No email channel exists for activation or authentication** |
| Which channel is used | selected by configuration, never by a handler; a request may neither choose nor downgrade it, and **no code path may substitute email, password-only or any other channel when SMS is unavailable** |
| Provider selection | **not made here** — `Q-A`/`B-2`; no vendor, credential, sender ID or price appears in this document, and an implementer may not add one |
| Startup coherence check | `production` with `console`, `disabled` outside `development`, or `sms` with no provider module configured → **refuse to start**, rather than fail per request, and never fall back |
| Failure behaviour | a send failure is **not** a verification and **not** a successful login: the account stays unverified/unauthenticated, the caller gets a uniform response, the challenge stays live until expiry, and the failure is recorded once per attempt **without the code** (§I.3.2) |
| Missing channel outside development | `503 CHANNEL_NOT_CONFIGURED`; the account stays `pending_verification`; **provisioning is refused**; **signup and login do not complete**, and nothing is substituted |
| Test environment | an **in-memory fake adapter** only — never a network call; no test asserts on a real delivery |

**Non-negotiable properties**, restated because they are the ones an implementer is tempted to bend:

1. **No silent verified path.** No environment, flag, seed or fixture may mark an identity verified without a
   completed challenge. The demo seed's staff accounts are *seeded* tenants, not self-registered accounts, and are
   out of this statement's scope **only** because they are unreachable through the public flow.
2. **No console channel outside `development`** — in any other environment it is a startup failure.
3. **The code is never logged and never stored in plaintext** — hashed with a per-challenge salt, compared in
   constant time, single use, TTL-bounded. Logs carry a **masked** destination only, and since the destination is now a
   mobile number the mask is a number mask (`+8801****6789`), never the full number and never a code.
4. **Verified *mobile* contact is required before a patient self-service account is activated** (`POB-15`, now a mobile
   number per `POB-27`) — and never before a staff account can be created by an administrator. **Email verification is
   never that fact**: it may not stand in for mobile verification, may not activate, authenticate or authorise anything,
   and may not be used when SMS cannot be delivered (§I.3.1 rule 3, §I.3.2).

**The challenge record: one table, two possible owners, exclusivity enforced by the database.** `M-3b` created
`account_verification_challenges` for **staff**, while patients got only `contact_verified_at` — V1.2 left the gap
between those two facts for an implementer to close. V1.3 closes it with one polymorphic table whose owner is a
**database fact**, not a coding convention:

```sql
-- M-3b: one challenge table for both planes. `patient_account_id` is created here as NULL;
-- M-13 adds the FK when patient_accounts exists (forward-only chain — the column lands first).
account_verification_challenges
   id                  text PK               -- 128-bit random; an opaque handle, useless without the code
   owner_kind          text NOT NULL         -- 'staff' | 'patient'
   staff_user_id       text NULL  FK → staff_users.id
   patient_account_id  text NULL  FK → patient_accounts.id      -- FK added by M-13
   organization_id     text NULL             -- set for patient challenges; NULL before a staff member has a tenant
   purpose             text NOT NULL         -- 'registration' | 'contact_change'
   channel             text NOT NULL         -- 'sms' is the ONLY value signup/login may use (§I.3.2);
                                             -- 'email' stays in the column's domain for a possible non-authentication
                                             -- purpose only (contact data), grants nothing, and is open as Q-O (§W.6)
                                             -- server-selected, never request-selected
   destination_masked  text NOT NULL         -- 'a***@e***.com'; the only form that may reach a log
   destination_hash    text NOT NULL         -- sha256(normalised destination ‖ server pepper)
   code_hash           text NOT NULL
   code_salt           text NOT NULL
   attempts            integer NOT NULL DEFAULT 0
   max_attempts        integer NOT NULL DEFAULT 5
   sent_at             timestamptz NOT NULL
   expires_at          timestamptz NOT NULL
   consumed_at         timestamptz NULL      -- single use; set once, never cleared
   superseded_at       timestamptz NULL      -- a newer challenge replaced this one

   -- exactly one owner: not a convention, a CHECK
   CONSTRAINT ck_challenge_one_owner CHECK (
         (owner_kind = 'staff'   AND staff_user_id IS NOT NULL AND patient_account_id IS NULL)
      OR (owner_kind = 'patient' AND patient_account_id IS NOT NULL AND staff_user_id IS NULL))
```

```sql
-- at most one live challenge per owner, per purpose — and the owner NAMESPACE is part of the key
CREATE UNIQUE INDEX uq_challenge_live_owner
    ON account_verification_challenges (owner_kind, COALESCE(staff_user_id, patient_account_id), purpose)
 WHERE consumed_at IS NULL AND superseded_at IS NULL;
```

**Why `owner_kind` is the leading column, and not an optimisation.** V1.3 keyed the index on
`COALESCE(staff_user_id, patient_account_id)` alone. Both columns are `text`, and nothing in the schema prevents a
`staff_users.id` and a `patient_accounts.id` from carrying the **same string** — they are random identifiers drawn
from different tables, not from one shared sequence. Under the V1.3 key those two unrelated owners would collide in
a single uniqueness namespace, and the *second* verification would be refused (`409 CHALLENGE_ALREADY_CONSUMED` or a
blocked insert) because of another principal's live challenge. The corrected key puts the **owner namespace** first,
so the rule is *"one live challenge per (namespace, owner, purpose)"* and a staff identity and a patient account are
never comparable. The `purpose` column stays in the key deliberately: a `registration` challenge and a
`contact_change` challenge for the same owner are different intents and may legitimately be live together.

**The three facts the index depends on, stated once:**

| Fact | Enforced by | Consequence |
|---|---|---|
| **Exactly one owner column is populated**, and it matches `owner_kind` | `ck_challenge_one_owner` (above) — a `CHECK`, not a coding convention | `COALESCE(staff_user_id, patient_account_id)` is never ambiguous: it resolves to the one non-null owner |
| **The owner reference points at a real owner** | `FK staff_user_id → staff_users.id`; `FK patient_account_id → patient_accounts.id` (added by `M-13`) | a challenge cannot name an owner that does not exist |
| **The owner namespace, owner and purpose are the uniqueness scope** | `uq_challenge_live_owner` (above) | staff and patient live challenges are independent; resend supersedes **within** one owner's own namespace and purpose only |

**Effect on the two flows.** A staff identity may hold at most one live `registration` challenge *and* — separately —
one live `contact_change` challenge; issuing a new one supersedes the old (`superseded_at`), which is the existing
challenge lifecycle and is unchanged by this correction. A patient account is bounded identically inside its own
namespace. Neither flow can be blocked, throttled or superseded by the other, and no staff identifier is ever compared
with a patient identifier. The provider-independent design, the TTL, the attempt counter, the constant-time comparison
and the single-use rule are all untouched (`.clinerules` §1 precedence; no provider is selected here).

**Why polymorphic and not a second patient table.** A patient verification and a staff verification have the same
lifecycle — issue, expire, count attempts, consume once — and differ only in *what the completion writes*. Two tables
would duplicate the state machine, the throttle and the single-use rule, and the copy that drifts would be the one
nobody tested. One table with an exclusive owner keeps one state machine; the difference is confined to the completion
step below.

**Consumption is atomic, and it is the only writer of "verified" — for either owner.** One transaction, one row lock.
For a patient it is also the entry point of patient-record linkage, which runs inside the **same** transaction so that
"verified and resolvable" can never be observed as two different points in time (§I.7.6):

```
BEGIN
  1. SELECT ... FROM account_verification_challenges WHERE id = :challenge FOR UPDATE
  2. reject, in this order:
       consumed_at IS NOT NULL                    → 409 CHALLENGE_ALREADY_CONSUMED   (nothing disclosed)
       superseded_at IS NOT NULL                  → 410 CHALLENGE_EXPIRED
       expires_at <= now()                        → 410 CHALLENGE_EXPIRED
       attempts >= max_attempts                   → 429 CHALLENGE_ATTEMPTS_EXCEEDED
  3. the code must match code_hash/code_salt (constant-time compare). If it does not:
       attempts = attempts + 1; COMMIT; → 400 INVALID_CODE      (uniform; no detail, no oracle)
  4. before consuming, the destination must still be the one the code was sent to:
       destination_hash(:current_normalised_destination) must equal destination_hash
       otherwise → supersede the challenge and return 409 CONTACT_CHANGED
       -- a code proves possession of *that* destination and of nothing else
  5. consume and complete in the SAME transaction:
       UPDATE account_verification_challenges SET consumed_at = now() WHERE id = :challenge;
       -- exactly one branch; ck_challenge_one_owner guarantees it is unambiguous
       staff   → UPDATE staff_users
                    SET mobile_verified_at = COALESCE(mobile_verified_at, now())  -- the REQUIRED fact (§A.2d)
                  -- NO email branch exists: this workflow never writes email_verified_at, and an email is
                  -- never an alternative and never a fallback (§I.3.1 rule 3, §I.3.2, §W.6 Q-O)
                  WHERE id = :staff_user_id;
       patient → UPDATE patient_accounts
                    SET contact_verified_at = now()                        -- verification, and nothing more
                  WHERE id = :patient_account_id
                    AND organization_id = :challenge_organization_id      -- org is on the account, never the request
                    AND status = 'pending_verification';
                 resolve_patient_link(:patient_account_id);                -- SAME transaction, §I.7.6
                 -- the only writer of patient_id, patient_link_confirmed_at and any transition to 'active'
  6. record_audit(identity.contact.verified, actor_kind, challenge id, channel, destination_masked)
COMMIT
```

**Four properties this ordering buys, each of which V1.2 asserted without specifying a mechanism:**

1. **"Active but unverified" and "active but unlinked" cannot exist**, because `contact_verified_at` and the linkage
   resolution are written in one transaction and `ck_patient_active_requires_link` (§I.7.2) refuses an `active` row
   that lacks either fact. **"Verified but not yet linked" *can* exist** — it is the state §I.7.6 names
   `pending_patient_link`, it is the state V1.3 could not represent, and it authenticates nothing.
2. **`status='pending_verification'` is part of the predicate, not a follow-up check.** A `locked` or `disabled`
   account is therefore not resurrected by a stale code — the `UPDATE` simply matches nothing. `disabled` and `locked`
   are never overwritten by verification: an account in either state stays there until an authorised act moves it.
3. **A zero-row patient update still consumes the challenge, and linkage does not run.** Retrying cannot help, and
   leaving it live would let a later code flip a locked account to `active`. Because the account row is re-read
   `FOR UPDATE` inside the transaction, `resolve_patient_link` cannot act on an account the verification update did
   not touch.
4. **`contact_verified_at` has exactly one writer, and so do the linkage facts.** `M-3b` gives `contact_verified_at`
   no default, no seed writes it, and no administrative endpoint sets it; `patient_id`, `patient_link_confirmed_at`
   and `patient_link_source` are written **only** by `resolve_patient_link` and by the staff confirmation operation of
   §I.7.6 — which is the mechanism behind §I.3's "no silent verified path".

#### I.3.1 Four separate facts: the requirement, the boundary, the implementation and the readiness

Four statements are often collapsed into one. Revision 6 kept three apart; `POB-27` requires a **fourth**, because the
approved requirement is now independent of whether any channel can deliver. They are kept apart here, once, so that
every other statement in this document can be checked against this table.

| Fact | What is settled | By whom | Status |
|---|---|---|---|
| **1 — The approved product requirement** | A mobile number is **mandatory for every AMSDP user account**; **SMS OTP is required for signup and login**; **email is not an alternative and must never be a fallback** | `POB-27` (2026-12-11), superseding the *mobile-optional* and *email-as-alternative* content of `POB-15`/`POB-23` — **approved by the Product Owner** | **SETTLED — CONTROLLING** |
| **2 — The designed integration boundary** | A provider-independent SMS delivery port, its contract, and the split between OTP generation/verification and message delivery | designed in this revision, §I.3.2 — a design, and **not** an approval of any provider | **DESIGNED — STATIC ONLY** |
| **3 — The deferred provider implementation** | No provider is selected, configured, contracted or implemented. The SMS provider module is a **separate later implementation package** with its own authorisation and gates | `POB-27` points 5–6; `Q-A`; `B-2` | **DEFERRED — NOT IMPLEMENTED** |
| **4 — Release readiness and end-to-end verification** | Signup and login **cannot complete**; nothing is `TESTED` or `VERIFIED`; the release gate stays closed until fact 3 ships and is verified | §V, §Q, §Z.3; `.clinerules` §7 | **NOT READY — NOT TESTED — NOT VERIFIED** |

**What keeping them apart forbids, stated as rules an implementer can check:**

1. **The requirement does not depend on availability.** "No SMS provider is configured yet" does not change what the
   product requires: a mobile number is mandatory and an SMS OTP is required. No route, form, validation rule, seed,
   fixture, flag or workflow may treat a mobile number as optional, and no account may be created without one (§A.2d).
2. **Availability is never a licence to substitute.** When SMS cannot be delivered — no provider, provider down,
   rejection, timeout — the flow **fails closed** with a uniform response and `503 CHANNEL_NOT_CONFIGURED` where a
   channel is genuinely absent. It **never** falls back to email, to password-only authentication, to a console code
   outside `development`, or to any other channel (§I.3, §I.3.2).
3. **Email is contact data, not an authenticator.** It may be recorded, and it may be verified for a non-authentication
   purpose **if** the Product Owner keeps one (`Q-O`, §W.6); it may not activate an account, complete a sign-in,
   satisfy mobile verification, or be substituted for OTP. An account with a verified email and **no mobile number is
   not a valid account** in this revision, and one with a mobile and no email is complete.
4. **The channel is chosen by configuration, never by a request** (§I.3's table). A caller cannot ask for a channel or a
   downgrade, and the challenge records which channel was used.
5. **The design must not presume a provider.** No vendor name, credential, sender ID, price or coverage claim appears in
   this document, and an implementer may not add one. The port is provider-agnostic precisely so that selection changes
   configuration and due diligence — not the identity and authentication architecture (`POB-27` point 8).
6. **Nothing here may be reported as working.** Until fact 3 is closed **and** fact 4 has independent evidence, every
   report, index row, UI string and demo script must state that SMS signup and login are **not implemented**.

**Consequence, stated plainly and not softened.** V1.3.2's position — "email is the MVP alternative, so the MVP can
verify a contact and complete registration once a relay is configured" — is **withdrawn**. Under `POB-27` no channel can
complete signup or login until the SMS provider module exists, is configured and is tested, because the only permitted
channel is SMS. Email verification is removed as an activation path and as an authentication path. That makes the
provider module a **release dependency of the identity programme**, not an optional enhancement: `WPA-7` and `WPA-15` can
be authored, reviewed and tested against the in-memory fake adapter, and **cannot be verified, released or demonstrated**
until then (`B-2`, `W-3`, §V, §Z.5).

#### I.3.2 The SMS delivery boundary: designed here, implemented later

`POB-27` splits one subject into two artefacts that must not be confused: the **identity and authentication design**,
which is this document's business, and the **SMS provider module**, which is a separate implementation package. This
subsection draws the boundary between them and states what each side may and may not do.

**1. Where the boundary runs.** Two responsibilities, never merged:

| Responsibility | Owner | May not |
|---|---|---|
| Generate the OTP, hash it with a per-challenge salt, store it, enforce TTL, count attempts, enforce the resend cooldown, compare in constant time, consume atomically, record the outcome, and decide whether a contact is verified or a session may be minted | the **identity module** (§I.3, `WPA-7`, `M-3b`) | send a message, know a provider, retry a provider, or read a provider's response body |
| Accept a destination, a code and a correlation id, deliver the message through the selected provider, and report a **result** | the **SMS provider module** — deferred, its own package | mint, store, validate or compare codes; read or write the challenge table; decide that an account is verified, active or authenticated; write to any identity table |

Only the port crosses the boundary. The identity module depends on the port and never on a provider; the provider module
depends on the port's contract and never on the challenge state machine. **This is the provider-independent integration
boundary `POB-27` point 8 requires**: changing provider is a new implementation of one interface, not a change to
identity, registration, session or patient-account design.

**2. The designed contract — `DESIGNED`, static only, not implemented, not tested.**

```
SmsDeliveryPort.send(
    destination_e164 : str,        # canonical mobile; never a display value, never a request value
    code             : str,        # the OTP, held only for the duration of the attempt
    purpose          : str,        # 'registration' | 'login' | 'contact_change'
    correlation_id   : str,        # challenge id + attempt number — the idempotency scope of one send
    timeout_seconds  : int         # AMSDP_VERIFICATION_TIMEOUT_SECONDS, default 10 (§I.5)
) -> DeliveryResult

DeliveryResult
    outcome            : delivered | accepted | rejected | invalid_destination
                       | auth_failed | timeout | unavailable
    provider_reference : str | None   # opaque; never rendered to a caller, never its own log field
    error_class        : str | None   # closed, redacted set ('rejected_destination', 'auth', 'transport', …)
    latency_ms         : int | None
```

`accepted` means the provider took responsibility asynchronously; `delivered` means it confirmed hand-off. **Neither
means the user received the message**, and neither may be reported as verification of anything.

**3. Expected behaviour for every outcome — and the one rule that has no exception.**

| Outcome | What the identity module does | What the caller sees | What must never happen |
|---|---|---|---|
| `delivered` / `accepted` | the challenge stays live, `sent_at` refreshed, the attempt recorded | uniform `202` | any claim that the account is verified |
| `rejected` / `invalid_destination` | outcome and error class recorded; the challenge stays live until expiry or supersession | uniform `202` — no detail, no oracle | an error that discloses whether the number exists, or a switch to email |
| `auth_failed` | recorded as an operator-visible failure, **not** a user failure; the flow fails closed | uniform `202`; the operation stays unusable until configured | leaking credentials, provider text or configuration into any response |
| `timeout` (default 10 s) | recorded once; the challenge stays valid for a later resend; no second send inside the cooldown | uniform `202` | a duplicate send from a retry loop, or a silent retry that mints a second challenge |
| `unavailable`, or no provider configured | **fail closed**: `503 CHANNEL_NOT_CONFIGURED` outside `development`; nothing is marked sent or verified | `503`, documented | **falling back to email, to password-only, or to any other channel** |

**The rule with no exception:** when SMS delivery is unavailable the operation **does not complete**, and nothing is
substituted. A blocked signup or a blocked login is the designed behaviour, not a defect to be worked around (§I.3.1
rule 2; `.clinerules` §3, fails closed).

**4. Recording delivery attempts and failures without exposing the OTP.** Recorded: the challenge id, the **masked**
destination, `destination_hash`, the outcome, the redacted `error_class`, `latency_ms`, the attempt number and a
timestamp — plus an append-only audit event (`identity.sms.delivery_failed`, `identity.sms.delivery_timeout`) carrying
the same fields and no others. **Never recorded in any log, audit row, metric label, exception message or provider
payload copy:** the code, the code salt, the destination in unmasked form, provider credentials, or a provider response
body that could contain any of those. Masking is applied **at the boundary** — the identity module passes a canonical
destination in and receives a result object that contains no destination at all (§3 non-negotiables, §I.3
non-negotiable 3, §I.4).

**5. Retry, resend and invalidation — unchanged, and none of the values is re-decided here.** One live challenge per
**(owner namespace, owner, purpose)**; a resend **supersedes** the previous challenge instead of adding a second one;
consumption is atomic and single-use; a resend is throttled per identity and per IP; and a resend is always an **SMS**
resend. **Every numeric security value is an existing designed default, not a Product Owner approval:** expiry
(24 h, `AMSDP_VERIFICATION_TTL_MINUTES=1440`), `max_attempts = 5`, the resend cooldown and the rate-limit thresholds have
**no recorded PO sign-off**, so they are registered as **`Q-S`** (§W.6). No new value is invented here, and none may be
invented by an implementer without that ruling.

**6. What the SMS provider module's own package must contain when it is separately authorised** — stated so that this
document cannot be read as having done it:

- an implementation of `SmsDeliveryPort` for the **selected** provider, chosen only after the provider decision (`Q-A`);
- credentials, sender ID and endpoint sourced from the environment only (`.env`, gitignored; §I.5 — names only, never
  values);
- its own contract tests against the in-memory fake, plus provider-specific tests that are **skipped loudly** when no
  credentials are present (§Q.1's guard rules apply unchanged);
- its own authorisation: separate from this architecture's approval, separate from `WPA-1`, and separate again from any
  deployment (`.clinerules` §15.3);
- the release gate it closes — fact 4 of §I.3.1. Without it, `WPA-7` and `WPA-15` stay **`BLOCKED`** and **no
  demonstration of signup or login may be described as working**.

**7. The claims this subsection forbids.** Until the module ships and is verified, the only accurate statement is:
*"the SMS delivery boundary is designed; no provider is selected or implemented; signup and login are not operational."*
Any report, index row, demo script, release note or UI string that calls SMS signup or SMS login **working**, **complete**,
**live**, **enabled** or **ready** is false, and publishing it breaches `.clinerules` §3's evidence rule rather than
being a matter of wording.

### I.4 Abuse and enumeration controls

| Threat | Control | Where |
|---|---|---|
| Account enumeration | identical `202` for new / existing / invalid; no timing divergence | `WPA-7` |
| Registration flood | per-IP and per-identity buckets reusing the `login_attempts` shape | `WPA-7`, `WPA-15` |
| Verification spam | resend throttled; **one live challenge per (owner namespace, owner, purpose)** — staff and patient owners are separate namespaces, so two owners with an identical identifier value never collide (`uq_challenge_live_owner`, §I.3) | `WPA-7`, `WPA-15` |
| Verification replay | single-use hashed code + `consumed_at` + TTL + **atomic consumption** (§I.3) | `WPA-7` |
| **SMS pumping / toll fraud** | sends only to the canonical mobile of an account or pending registration; **one live challenge per (namespace, owner, purpose)**; per-mobile and per-IP send caps; no endpoint may send to an arbitrary number, and no channel may be chosen by the caller (`.clinerules` §3) | `WPA-7`, SMS provider module (§I.3.2) |
| **OTP brute force** | `attempts` / `max_attempts` on the challenge, constant-time compare, uniform `400 INVALID_CODE`, single use, expiry; the numeric limits are designed defaults pending **`Q-S`** (§W.6) | `WPA-7`, `M-3b` |
| **Number recycling / SIM swap** | an OTP proves possession of the number **at that moment**, never identity: a verified mobile is not a verified person, and doctor proofing remains a separate mechanism (`POB-26`, §I.8). A changed number needs a new challenge and is audited | `WPA-7`, `M-3b` |
| **Channel downgrade by an attacker or an operator** | there is no downgrade path: no email, password-only or console substitution exists, and the channel configuration is checked at startup rather than chosen per request (§I.3, §I.3.2) | `WPA-7` |
| **Enumeration through delivery outcomes** | a delivery failure is never distinguishable by the caller from a success; `503` is returned only when the channel is globally absent, never because one destination failed | `WPA-7`, §I.3.2 |
| Duplicate identity | unique index on the **normalised** identifier — the **canonical mobile** is the authenticating one (`POB-27`); a normalised email index is retained for contact uniqueness only and confers no authentication | `M-3b` |
| Weak passwords | minimum length + common-password refusal; never a silent maximum truncation | `WPA-7` |
| Credential stuffing | existing login throttle + generic `401` | present |
| CSRF | bearer token in a header, no cookie session | present |
| Mass assignment | explicit Pydantic request models; **no** `dict()` into an ORM constructor for public input | `WPA-7` |
| Unverified account doing anything | every tenant-mutating route requires an active membership; a person with none has none | `WPA-4`, `WPA-5` |

### I.5 Provider requirements — configuration names only

| Key | Values / meaning | Required when |
|---|---|---|
| `AMSDP_VERIFICATION_CHANNEL` | `sms` \| `console` (**development only**) \| `disabled` — **`sms` is the only value under which signup or login may complete**; the former `smtp` value is no longer an authentication channel (§I.3.1 rule 3) | always (default `disabled`) |
| `AMSDP_VERIFICATION_TTL_MINUTES` | challenge lifetime, default `1440` — a **designed default**, not a PO-approved value (`Q-S`) | always |
| `AMSDP_SMTP_HOST`, `_PORT`, `_USERNAME`, `_PASSWORD`, `_FROM`, `_STARTTLS` | transactional email relay — **contact data only, never an authentication or activation channel** (§I.3.1 rule 3). Retained only in case the Product Owner keeps an email purpose (`Q-O`) | only if `Q-O` retains one |
| `AMSDP_SMS_PROVIDER`, `AMSDP_SMS_API_KEY`, `AMSDP_SMS_SENDER_ID` | SMS gateway selection and credentials — **names only: no provider is selected, and no value for these keys exists in this repository** | `channel=sms`, after the provider module ships |
| `AMSDP_VERIFICATION_TIMEOUT_SECONDS` | per-attempt send timeout, default `10` | always |

All values come from the environment (`.env`, gitignored; `.clinerules` §3, §13.3). These are **names only**; no
secret, credential or value appears in this document, and no provider is selected.

Two consequences follow from `POB-27` and are part of the design, not implementation detail: **(a)** `smtp` is no longer
a value under which signup or login completes, so configuring a relay cannot make authentication work; and **(b)** with
`AMSDP_VERIFICATION_CHANNEL` unset, at `disabled`, or set to `sms` while the provider module is absent, the startup
coherence check records the channel as unavailable and **signup and login refuse** rather than degrade (§I.3, §I.3.2).
The environment of this repository is, today, in case (b).

### I.6 Identifier login, uniqueness and namespaces (`POB-20`, `POB-22`, `POB-23`, `POB-27`)

> **Supersession note.** `POB-23` (mobile optional) is **superseded by `POB-27`** for architecture content. It is named in
> this heading because the identifier/uniqueness model it justified is preserved; every mobile-optional statement it
> produced has been replaced in this revision (§A.2d).

| Concern | Design |
|---|---|
| **Request shape** | `POST /api/v1/staff/login` accepts `{identifier, password}`; the existing `{username, password}` remains accepted as an alias for the whole migration window — same route, same throttle, same `401` |
| **Resolution order** | by the **shape** of the identifier, deterministically: contains `@` → email lookup (normalised); matches the canonical mobile form → mobile lookup; otherwise → username lookup. Never "try all three and see which authenticates" |
| **Normalisation** | email `lower(trim())`; mobile through the existing canonicaliser; Unicode NFC on names, not on identifiers. The unique indexes (`M-3b`) are on the **normalised** value |
| **Unverified identifiers** | **cannot authenticate and cannot activate.** A registered-but-unverified identity can only complete the SMS challenge or request a new one, and an account whose **mobile** is unverified is not active (§I.4, §I.7.2) |
| **Mobile** | **mandatory** (`POB-27`; was optional under the superseded `POB-23`). Every account carries a mobile number, and no account may exist without one — staff, doctors, assistants and patients-with-accounts alike (§A.2d). A verified email and no mobile is **not** a valid account |
| **SMS OTP at sign-in** | **required.** No staff or patient session is minted without a **consumed SMS challenge**; the password remains a second check and is never a substitute. Whether the password survives *alongside* the OTP or is replaced by it is an unresolved PO question, registered as **`Q-P`** (§W.6) — not decided here |
| **Duplicate identity** | refused by index, and the API stays **uniform**: `202` for the attempt, and the "already registered" message goes **to the number**, never to the caller |
| **A second identifier for the same person** | the union of email and mobile on **one** `staff_users` row; **only the mobile authenticates** — the email is contact data and can never be used to log in or to activate (§I.3.1 rule 3) |
| **Tenant username uniqueness** | **globally unique** within the tenant identity namespace (`POB-22`) — which is now *correct*, not anomalous: with one global identity per person, a per-organisation username would make login ambiguous |
| **Platform username namespace** | **separate** — `platform_users` has its own table and its own uniqueness (`POB-20`, answering `I-2`) |
| **Legacy ambiguity** | a legacy `username` may *look* like an email or a mobile. At rollout, a **read-only report** lists (a) usernames containing `@`, (b) usernames matching the canonical mobile form, and (c) any such username also matching another identity's verified identifier. Those accounts keep password access by an explicit `identifier_kind='username'` for one release, then are renamed **by a data act with its own approval** |
| **Failure responses** | identical `401` and identical timing for unknown identifier, unverified identifier and wrong password. The unverified case is surfaced **after** a correct password only |
| **Audit** | `login.succeeded` / `login.failed` carry the identifier **kind** (`email` \| `mobile` \| `username`), never the value, plus the session id prefix — no PII in the trail |
| **Throttle** | per (identifier kind, normalised identifier) and per IP, reusing the existing `login_attempts` shape; a throttled login is `429`, not `401` |

**This settles `D-5.1`, and supersedes `D-5.2`.** The username stays globally unique and keeps working as an
*identifier* for existing accounts (`D-5.1` → `POB-22`), but every such account now also needs a mobile number and an
SMS OTP before it can sign in. `D-5.2`'s substantive ruling — "mobile optional; email verification is the MVP
alternative" — is **withdrawn** by `POB-27` (§A.2d): mobile is mandatory and SMS OTP is required, and there is no
alternative channel.

**The consequence for existing accounts is registered rather than hidden.** Accounts created before this revision may
have no mobile number, and a mandatory-mobile, SMS-only sign-in would leave them unable to log in until one is enrolled.
This document designs **no** backfill, bulk edit, grandfathered exception or lock-out; choosing between those is a
Product Owner ruling, registered as **`Q-P`** (§W.6). Until it is answered, the position is the strict one: such an
account is not yet compliant and the enrolment path is unspecified, not silently permissive.

### I.7 Patient accounts and self-service (`POB-13`, `POB-14`, `POB-15`)

#### I.7.1 What the ruling requires

A patient is a **distinct principal type**, not a staff role, not a membership, and not a subject of records only.
Each organisation has an **Admin Dashboard setting** that enables or disables patient accounts and self-service.
When **enabled**, an authenticated patient can:

- view the appointment calendar and available slots;
- view doctors and their permitted profiles;
- see the organisation's and branch's relevant location information, including **floor and room where configured**;
- book an appointment.

When **disabled**, patient login and self-service are unavailable **for that organisation**, while staff-assisted
patient registration and appointment management continue unchanged.

**Disabling is not erasure.** It must not delete patient records, appointment history, payment records or any other
retained business record, and **re-enabling must not create duplicate patient records or a new identity for an
existing patient** (`POB-13`).

**The privacy boundary is explicit.** A patient account grants the discovery and booking capabilities above and
**nothing else**: no clinical records, no diagnoses, no prescriptions, no other sensitive clinical information.
Those require separate PO approval and a separate access-control design (`POB-14`).

**A verified mobile is required before activation** (`POB-27`, superseding `POB-15`) — and it is not the only
requirement: activation also requires **one confirmed patient record**, so a verified mobile with no match or with
several matches leaves the account `pending_patient_link` rather than active (§I.7.6). `POB-15` spoke of a "verified
contact"; under `POB-27` the contact that must be verified is the **mobile number**, and a verified email does not
satisfy it and cannot activate or authenticate anything (§I.3.1 rule 3).

**The mandate attaches to accounts, not to patient records.** A patient registered at the desk by staff without a
patient account is a **patient master record**, not a user account, and §A.2d's scope table does not impose an OTP on
that workflow. The mobile number collected for such a record is contact data for the clinic and is **not** an
authenticating credential; the two must not be conflated, and no code path may treat the presence of `patients.mobile`
as evidence that a person can log in.

#### I.7.2 The model: one account per patient record, per organisation

```
patients (existing, per organisation)
   id, organization_id, name, mobile, date_of_birth, age, sex, …
   UNIQUE (organization_id, id)                                     -- added by M-13; makes the composite FK below possible

patient_accounts (new — M-13)
   id                          text PK
   organization_id             text NOT NULL  FK → organizations.id        -- the tenant, and the only one
   patient_id                  text NULL      FK → patients.id              -- NULL until linkage is RESOLVED (§I.7.6)
   identifier_kind             text NOT NULL  -- 'mobile' ONLY under POB-27 (§below); 'email' no longer authenticates
   identifier_normalised       text NOT NULL  -- canonical mobile; the number the SMS challenge was sent to
   password_hash               text NOT NULL
   contact_verified_at         timestamptz NULL   -- MOBILE verified: set only by a consumed SMS challenge (§I.3.2); never by an endpoint
   patient_link_confirmed_at   timestamptz NULL   -- set only when a patient record is LINKED and confirmed (§I.7.6)
   patient_link_source         text NULL          -- 'verified_contact_match' | 'staff_confirmed'
   status                      text NOT NULL      -- pending_verification | pending_patient_link | active | disabled | locked
   token_version               integer NOT NULL DEFAULT 1
   created_at, last_login_at, disabled_at, disabled_by
   last_link_attempt_at        timestamptz NULL   -- when resolve_patient_link last ran; no identifier values

   -- under POB-27 the ONLY authenticating identifier is a mobile number (a verified email authenticates nothing)
   CONSTRAINT ck_patient_identifier_kind CHECK (identifier_kind = 'mobile')

   -- the link must belong to THE SAME organisation: a composite FK, not a comment
   FOREIGN KEY (organization_id, patient_id) REFERENCES patients (organization_id, id) ON DELETE RESTRICT

   -- one account per patient record — LINKED rows only (a PARTIAL unique index, so NULLs are not in the key)
   UNIQUE (organization_id, patient_id) WHERE patient_id IS NOT NULL
   UNIQUE (organization_id, identifier_kind, identifier_normalised) -- one account per identifier, per tenant

   -- linkage facts move together, and activation is impossible without them
   CONSTRAINT ck_patient_link_facts_together CHECK (
        (patient_id IS NULL AND patient_link_confirmed_at IS NULL AND patient_link_source IS NULL)
     OR (patient_id IS NOT NULL AND patient_link_confirmed_at IS NOT NULL AND patient_link_source IS NOT NULL))
   CONSTRAINT ck_patient_active_requires_link CHECK (
        status <> 'active'
     OR (contact_verified_at IS NOT NULL AND patient_id IS NOT NULL AND patient_link_confirmed_at IS NOT NULL))
   CONSTRAINT ck_patient_status CHECK (
        status IN ('pending_verification','pending_patient_link','active','disabled','locked'))
```

**What `POB-27` changes in this table, and what it does not.** The identity columns are unchanged in *shape*, so `M-13`
keeps its design, but their **meaning** is narrowed and now enforced: `identifier_kind` is `'mobile'` only, guarded by
`ck_patient_identifier_kind`, because a patient account whose authenticating identifier was an email address would be an
account that cannot be activated under `POB-27` (no email activation, no email login — §I.3.1 rule 3). `contact_verified_at`
is set **only** by a consumed **SMS** challenge, never by an email verification, and `ck_patient_active_requires_link`
therefore means "active implies a verified **mobile**". Email remains permissible as *contact data* for a patient — but it
is **not** added to this table in this revision: whether AMSDP stores a verified contact email at all, and for what
non-authentication purpose, is the open question `Q-O` (§W.6). No column, index or constraint is invented for it here.

**Why `patient_id` is nullable, and what stops that from becoming a hole.** V1.3 declared it `NOT NULL` while also
describing an account created and held *before* linkage was determined (§I.7.2 rule 2, §I.7.5). Both statements cannot
be true: an account whose patient record is not yet known has nothing to store in a `NOT NULL` column. It is
therefore `NULL` until linkage is **resolved**, and four things keep that honest:

1. **The link is still mandatory for the only state that can log in.** `ck_patient_active_requires_link` makes an
   `active` row impossible without `patient_id`, `patient_link_confirmed_at` **and** `contact_verified_at`. There is
   no `active` unlinked account, and no path that could create one.
2. **The linkage facts are a single fact-set.** `ck_patient_link_facts_together` refuses a row that has a
   `patient_id` with no confirmation timestamp (or the reverse), so "linked" is never a plausible-looking half-state
   written by a stray `UPDATE`.
3. **Uniqueness is a partial index, not a plain `UNIQUE`.** `(organization_id, patient_id) WHERE patient_id IS NOT
   NULL` states the real rule — *one account per patient record* — and deliberately does not constrain unlinked rows,
   of which an organisation may legitimately hold several while staff resolve them. Relying on the SQL convention
   that `NULL`s are distinct would have produced the same behaviour by accident and explained nothing; the partial
   index says it on purpose and is the form `M-13` creates.
4. **The tenant cannot be crossed.** A composite FK on `(organization_id, patient_id)` — not a bare `patient_id` FK —
   makes "the patient record belongs to the same organisation" a database fact, and `ON DELETE RESTRICT` means a
   linked patient record cannot be deleted out from under its account. Neither statement existed in V1.3, which wrote
   the requirement as a comment.

**`patients` is not modified in any other way.** `M-13` adds one unique index on `(organization_id, id)` — which is
trivially true, since `id` is already the primary key — solely because a composite foreign key needs a matching unique
constraint as its target. No column on `patients` is added, changed or dropped, and no patient row is read, rewritten
or migrated (§N.5).

**Why a separate table and not columns on `patients`.** Three reasons, each decisive: a patient record exists
whether or not a login exists; a credential is a *principal* artefact and `patients` is a *clinical/administrative*
record; and a password hash on `patients` would put a credential on a row that clinical staff read routinely.
`RV-04` records that `patients` has no account linkage of any kind today.

**Patient identity is per organisation, and this document says so rather than implying a global patient identity.**
`patients.organization_id` is `NOT NULL`, so one human treated at two organisations is two patient records. Two
accounts follow, one per organisation, and **neither knows about the other**. A global patient identity would need
a cross-tenant person record, which the current model does not have and the baseline does not authorise; it is
recorded as **deferred** (`§S`, `Q-H`).

**How an account links to a patient record without creating duplicates.** Linkage is resolved **after** verification,
never at registration, and it has exactly three outcomes (§I.7.6 gives the state machine):

1. **Exactly one verified-mobile match inside the same organisation** → the account links to that record:
   `patient_id`, `patient_link_confirmed_at` and `patient_link_source='verified_contact_match'` are written in the same
   transaction as `contact_verified_at`, and the account becomes `active`. The match is run on the **verified mobile**
   only — never on a value supplied at registration — so a person cannot claim a record by typing somebody else's number,
   and possession of the number is established (the SMS challenge was delivered to it) **before** any record can be
   claimed.
2. **No match** → the account becomes `pending_patient_link`, `patient_id` stays `NULL`, and **nothing is guessed**.
   The resolution is an authorised act by a staff member: create the patient record through the existing
   `POST /api/v1/patients` and confirm the link, or link to an existing record whose contact differs from the one
   verified (§I.7.6). Self-service **does not** create patient records in this revision; whether it may is `Q-N`.
3. **More than one match** → **no automatic linkage**, ever. The account becomes `pending_patient_link` with
   `patient_link_source` still `NULL`, and an authorised staff member confirms which record is the person's
   (`patient.update` capability, audited, same organisation). Two patients sharing a family mobile is normal;
   guessing which one is not, and **a verified mobile is proof of possession of the number, never of the identity**.

**Re-enabling cannot duplicate, and disabling writes no account state.** The organisation's `patient_self_service_enabled`
flag is the switch; turning it off refuses patient authentication and self-service **at the enforcement point** (§I.7.3)
and writes nothing to any `patient_accounts` row — so no bulk `UPDATE` runs, no account loses its state, and flipping
the flag back restores exactly the accounts that existed before. An account in `disabled` is a **separate, per-account
administrative act**, not the organisation setting. Either way the existing account is found by
`(organization_id, patient_id)` (linked) or by `(organization_id, identifier_kind, identifier_normalised)` (unlinked),
so re-enabling creates no second account and no second patient record (`POB-13`).

#### I.7.3 Lifecycle, settings and enforcement

| Element | Design |
|---|---|
| **The setting** | `organizations.patient_self_service_enabled` — a real boolean column (default **`false`**), added by `M-13`, **not** a key in `organizations.config`, because it is an authorisation input that must be queryable and must not be editable by a generic config write |
| **Who may change it** | `org_admin`/`amsdp_admin` only, through the Admin Dashboard; audited as `organization.patient_self_service.enabled` / `.disabled` with before/after |
| **Default** | **off**. A new organisation never exposes a patient login surface until an administrator turns it on and has a working **SMS** channel |
| **Enabling preconditions** | the organisation must have at least one branch and a working **SMS** verification channel; otherwise the request is refused with a clear reason rather than accepted into a broken state. Under `POB-27` "working" means the SMS provider module is configured and has delivered a verified test message — which **today it has not** (§I.3.2), so enabling patient self-service is refused in every current environment, truthfully, and **never** satisfied by an email relay |
| **Enforcement point** | server-side, in the `require_patient` dependency **and** at login: the organisation flag is read on **every** patient request, never cached in the token |
| **When disabled** | patient login → `403 SELF_SERVICE_DISABLED` (about the caller's own account, no existence oracle); active patient tokens are refused on the next request; **staff routes are unaffected**; **no `patient_accounts` row is rewritten** — the flag is the enforcement point, so switching it off cannot lose, lock or alter an account's state |
| **When disabled, staff** | registration, appointment management, check-in, queue and reporting continue exactly as today — staff-assisted workflows are never blocked by this flag |
| **Records on disable** | **nothing is deleted** — appointments, patient records, patient accounts, audit rows and payment/retention records all remain; the organisation switch moves no account into `disabled` |
| **Re-enable** | flips the flag; the **same** account and the **same** patient record are reused, matched by `(organization_id, patient_id)` when linked or by the verified identifier when not — no second account and no second patient record (§I.7.2) |
| **Account states** | **five states**: `pending_verification` (**mobile** unverified) → `pending_patient_link` (mobile verified, patient record unresolved) → `active` (linked and confirmed); plus `disabled` and `locked`, which are never entered or left by verification and move only on an authorised act. **Only `active` authenticates**, and `active` is impossible without a verified **mobile** *and* a confirmed link (`ck_patient_active_requires_link`, `ck_patient_identifier_kind`). The state machine, the transitions and the activation predicate are **§I.7.6** |
| **Linkage resolution** | `resolve_patient_link(account_id)` runs inside the verification transaction (§I.3) and is the only **automatic** writer of `patient_id`: exactly one match → link and activate; none or several → `pending_patient_link`. It never guesses and never creates a patient record |
| **Staff confirmation** | `POST /api/v1/patient-accounts/{account_id}/link` — `patient.update` capability, same organisation only (`404` otherwise), requires `status='pending_patient_link'` and a verified contact, writes the link and the activation in one transaction, and audits the actor, the account id, the patient id and the resolution kind — never a contact value (§I.7.6) |
| **Sessions** | the patient plane has its own `jti` rows; disabling self-service refuses existing sessions on the next request, and an administrative lock bumps `token_version` |
| **Booking** | `POST /api/v1/self/appointments` — `organization_id` and `patient_id` come from the account, never from the body; doctor, branch and slot are resolved inside that organisation; audited with `actor_kind='patient'` |
| **Clinical access** | absent from the patient router entirely: there is no patient-facing route under any clinical namespace, and the matrix gives `patient` no capability that reaches one |

#### I.7.4 Reconciling IAM §3.1's "patients are not principals"

IAM §3.1 is `OWNER-APPROVED` and states that a patient is "explicitly **not** a principal", defining a principal as
"something that can hold authority". Architecture V1.1 deferred the patient portal on exactly that basis. The
baseline now requires the opposite direction and says how to treat the conflict: *"The IAM statement that patients
are not principals must be reconciled in the architecture, not used to cancel this approved direction"*
(`POB-13`).

**The reconciliation, stated precisely:**

| Question | Answer |
|---|---|
| Does a patient account hold authority **inside a tenant's operations**? | **No.** No membership, no staff role, no `org.*`, no `patient.*`, no clinical capability. IAM §3.1's rule is untouched for every staff-plane decision |
| Does a patient account authenticate and act **for itself**? | **Yes**, through a separate principal domain with its own table, scope, capabilities and sessions (`self.*`) |
| Which governs where the literal wording conflicts? | **`POB-13`** — later, explicit about this exact case, issued by the same owner who approved IAM §3.1. The IAM statement is **narrowed in scope**, not overturned |
| Does this grant any clinical access? | **No** — `POB-14` forbids it, and the matrix makes it impossible |

**A revision note is proposed for IAM §8.1, and this document does not apply it** (§W.3): a patient self-service
account is a principal *of its own domain* that holds no tenant operational authority; IAM §3.1's exclusion continues
to govern the staff plane unchanged. Until the Product Owner appends that note, the two documents disagree in
wording, and the disagreement is recorded here rather than left for a reader to discover.

#### I.7.5 A patient verification end to end, and the two facts that make it safe

1. `POST /api/v1/self/register` → **`202`**, identical for new, existing and invalid input (§I.4). The request must carry
   a **mobile number** — `POB-27` makes it mandatory and there is no optional or email-only variant (§A.2d). In one
   transaction it creates the `patient_accounts` row as `pending_verification` with `identifier_kind='mobile'`,
   `contact_verified_at IS NULL` **and `patient_id NULL`** — no linkage decision is taken on an unverified number — and
   issues **one** challenge with `owner_kind='patient'`, `patient_account_id` set, `organization_id` taken from the
   organisation whose self-service surface received the request, `channel='sms'` (§I.3) and `purpose='registration'`. The
   response carries the challenge's opaque `id`. **If no SMS provider is configured the call does not silently succeed
   into a dead account: outside `development` it fails closed with `503 CHANNEL_NOT_CONFIGURED` (§I.3.2) and creates
   nothing** — a `202` always means a real send was attempted or a console stand-in was used in `development`.
2. `POST /api/v1/self/verification/{challenge_id}/confirm` → the §I.3 transaction. Success sets `contact_verified_at`
   (the **mobile** is now verified by a consumed SMS challenge, and nothing else can set this column) and then calls
   `resolve_patient_link` **inside the same transaction**: exactly one match links the record and activates the account;
   no match or several matches leave it `pending_patient_link` (§I.7.6). The transaction either commits both facts or
   neither.
3. **Until the account is `active`, it authenticates nothing.** `pending_verification` and `pending_patient_link` are
   not loginable states: the login route returns its usual generic refusal, so login is not an oracle for "this number is
   registered here" or for "this account is waiting for a staff decision".
4. **The organisation is on the account, never on the request.** A challenge issued through organisation A's surface
   carries `organization_id = A`, and completion writes only the account with that `patient_account_id` — so it cannot
   activate an account in organisation B, whatever the client sends.
5. **The patient-record linkage happens at or after completion, never at registration.** §I.7.2's rule 1 matches on the
   **verified mobile**, which does not exist until step 2 completes; registration therefore cannot be used to claim
   someone else's patient record, and a family mobile shared by two patients still ends in manual confirmation. A mobile
   challenge proves **possession of the number**, not ownership of a patient record — the two facts are stored in two
   columns (`contact_verified_at`, `patient_link_confirmed_at`) precisely so that no reader can confuse them.
6. **The challenge `id` is not a bearer credential** — knowing it is useless without the code, which is stored hashed
   with a per-challenge salt and compared in constant time.
7. **Challenge rows are never deleted**, consumed or expired: they are the evidence that a verification did or did not
   happen, and §J.4's retention rule governs them.

#### I.7.6 The patient-account lifecycle: five states, three linkage outcomes, one activation predicate

V1.3 had four states and one transition, and it wrote verification and activation in the same statement — which is
correct only when the verified contact resolves to exactly one patient record, and impossible to satisfy when it does
not. This subsection is the **single place** where the lifecycle is defined; §I.3, §I.7.2, §I.7.3, §I.7.5, `M-13`, §V
and §Q.2 all point here rather than restating it.

**The five states.**

| State | Meaning | `patient_id` | `contact_verified_at` | Authenticates? | How it is entered and left |
|---|---|---|---|---|---|
| `pending_verification` | the account exists; the **mobile** is unverified | `NULL` | `NULL` | **no** | entered by `POST /api/v1/self/register`; left by a consumed **SMS** challenge (§I.3) |
| `pending_patient_link` | **mobile verified**, patient record **unresolved** — no match, or more than one | `NULL` | set | **no** | entered by `resolve_patient_link`; left by staff confirmation only |
| `active` | **mobile verified** **and** exactly one patient record linked and confirmed | set | set | **yes**, subject to the predicate below | entered by `resolve_patient_link` (single match) or by staff confirmation; left only by a lock or an administrative disable |
| `disabled` | an administrator disabled **this account** — not the organisation setting (§I.7.3) | kept | kept | **no** | entered and left only by an authorised administrative act; re-enable returns to `active` while the linkage facts are intact |
| `locked` | throttle or abuse lock | kept | kept | **no** | entered by the throttle/abuse control; left by an authorised unlock |

`disabled` and `locked` are **not** linkage states: they preserve whatever linkage facts the account had, and neither
re-enable nor unlock re-runs registration or re-issues a challenge. Only `active` can be reached from
`pending_patient_link`, and only through the two writers named below.

**The activation predicate, written once.** A patient request is authorised if and only if

```
patient_accounts.status                         = 'active'
AND patient_accounts.contact_verified_at            IS NOT NULL   -- the MOBILE is verified, by SMS only (§I.3.2)
AND patient_accounts.patient_id                     IS NOT NULL
AND patient_accounts.patient_link_confirmed_at      IS NOT NULL
AND organizations.patient_self_service_enabled    = true     -- re-read on every request, never cached in the token
```

The first four terms are exactly the facts `ck_patient_active_requires_link` makes inseparable in the database — and
under `POB-27` the second term can only have been satisfied by an SMS challenge, because no other mechanism writes
`contact_verified_at`; the fifth is the organisation setting of §I.7.3. `require_patient` applies the whole predicate;
login applies the first four, additionally requires a **consumed SMS challenge for that same mobile** (§I.6, `Q-P`), and
returns `403 SELF_SERVICE_DISABLED` once the credential step has succeeded but only the flag fails; booking derives
`organization_id` and `patient_id` **from the account**, which the predicate guarantees are non-null, so the route has
no null case to handle and no tenant to take from the request body.

**The three linkage outcomes, and who may resolve each.**

| Outcome of `resolve_patient_link` | What it writes | State after | Who can move it further |
|---|---|---|---|
| exactly **one** `patients` row in the same organisation matches the **verified mobile** | `patient_id`, `patient_link_confirmed_at=now()`, `patient_link_source='verified_contact_match'`, `status='active'` | `active` | nobody — the account is usable |
| **no** match | `last_link_attempt_at` only; the account stays unlinked | `pending_patient_link` | staff confirmation: create the patient record and link it, or link an existing record whose contact differs (`Q-N`) |
| **two or more** matches | `last_link_attempt_at` only, plus one `patient_account.link_ambiguous` audit event (no identifier values) | `pending_patient_link` | staff confirmation only; **no automatic tie-break exists** |

**Staff confirmation, specified.** `POST /api/v1/patient-accounts/{account_id}/link` with `{patient_id}`:

| Aspect | Rule |
|---|---|
| Authorisation | the `patient.update` capability, evaluated inside the caller's organisation; a foreign account or patient is **`404`**, never `403` (`.clinerules` §3) |
| Preconditions | account `status='pending_patient_link'`; `contact_verified_at IS NOT NULL`; the chosen `patients` row carries the same `organization_id` (also enforced by the composite FK) |
| Transaction | one `UPDATE` writing `patient_id`, `patient_link_confirmed_at`, `patient_link_source='staff_confirmed'` and `status='active'`; a concurrent second confirmation matches no row because the `status` predicate no longer holds |
| Refusals | `409 PATIENT_ALREADY_HAS_ACCOUNT` when the chosen record already owns an account (partial unique index); `409 LINK_NOT_PENDING` when the account is not awaiting a link; `404` for anything outside the tenant |
| Audit | `patient_account.link_confirmed` with the actor, the account id, the patient id and the resolution kind (`ambiguous_confirmed` \| `no_match_new_record` \| `no_match_existing_record`) — **never** the mobile number, masked or otherwise |
| Session | none is minted here; the person logs in normally afterwards and the ordinary patient login issues `jti`/`ver` (§H.5) |

**What this deliberately does not do.** It does not let a patient claim a record by typing a number at registration
— the match runs on the **verified mobile** only; it does not let staff confirm across organisations — the composite FK
and the `404` rule both refuse it; it does not create patient records automatically from self-service (`Q-N`); and it
adds no merge, no fuzzy or name/date-of-birth matching, no cross-organisation patient identity (`Q-H`) and no clinical
capability of any kind (`POB-14`).

### I.8 Doctor proofing: BMDC, and the one question left open

`POB-26` settles `D-8.2`: **BMDC number verification is the proofing path for doctors**, and **no general
additional proofing requirement applies to all staff in MVP**. The doctor profile already carries a BMDC field; the
verification is a recorded, checkable artefact, not a new identity system.

**What this programme does *not* decide**, because the baseline does not: whether BMDC verification is a **gate** on
doctor activation or a **record** captured at onboarding and checked later. Both readings fit "the proposed
additional proofing path". `Q-G` records the question, the component it affects (`WPA-7`'s verification scope) and
what would close it. Until then the field is validated for shape, stored and displayed, and **does not block doctor
creation** — the conservative reading, because blocking without a decision would silently change onboarding for
every existing doctor.

**Explicitly not built:** general staff proofing, document upload/OCR, government-ID checks and any third-party
identity provider. **Explicitly not conflated:** BMDC proofing is not mobile-number verification; it shares no table, no
challenge mechanism and no SMS provider, and proving a BMDC number says nothing about who controls a phone (§I.3.2).

---

## §J — Provisioning: transaction, idempotency and audit

### J.1 Two provisioning paths, one transaction, different gates

| Path | Caller | Gate | Created by |
|---|---|---|---|
| **Platform provisioning** | platform operator | `platform.tenant.provision` (+ `platform.tenant.manage`) | an operator on behalf of a customer; the first `org_admin` is appointed explicitly |
| **Self-service provisioning** | a verified person with no managed membership | **no capability** — a constrained workflow: verified identity + policy | the creator, automatically its first `org_admin` |
| *(retired)* | `org_admin` via `POST /api/v1/orgs` | `org.create` | **removed** (`D-1`, `POB-19`) — this was the orphan-tenant path |

`POST /api/v1/orgs` is **re-scoped, not deleted**: it keeps its path and becomes platform-only, so existing
platform tooling still works, while a tenant `org_admin` loses both the capability and the UI affordance.

### J.2 The atomic provisioning transaction, with idempotency ordered correctly

`POST /api/v1/onboarding/organizations`, one database transaction, one commit. **The order is the contract**, and
step **1.5** is the correction JR-03 identified:

```
BEGIN
  0. SELECT … FROM staff_users WHERE id = :principal FOR UPDATE        -- serialises this person's submissions
  1. resolve principal from token (WPA-5) and re-read status + verification flags
     (unverified or inactive → 403; nothing is created)

  1.5 IDEMPOTENCY LOOKUP  (POB-17) — scope: (staff_user_id, operation, idempotency_key)
      a. no stored row
            → continue; the key is reserved at step 5.5
      b. stored row, payload_hash equal
            → REPLAY the stored status + body; write NO audit; return the original result
            → if the body was pruned (§J.3.3) the replay is reconstructed from organization_id
      c. stored row, payload_hash different
            → 409 IDEMPOTENCY_KEY_REUSED (denial audited, §J.4); create nothing
      `operation` here is 'organization.provision' — the same client key under another
      operation is a DIFFERENT key and can never replay this one (§J.3.2)

  2. refuse if the principal already holds an IN-FORCE MANAGED membership → 409 POLICY_ONE_MANAGED_ORG
     (work memberships in other organisations do not block this, by D-8 / POB-16)
  3. validate payload (name, facility_type, timezone, address, locale)   → 422
  4. derive a unique organisation code; retry on collision                 → 409 CODE_TAKEN (never reuse)
  5. INSERT organizations (status='active', provisioning_source='self_service',
                           created_by_user_id=<principal>)
  5.5 INSERT provisioning_idempotency (staff_user_id, operation='organization.provision',
                                       idempotency_key, payload_hash, status_code,
                                       response_body, organization_id)   -- M-14
  6. INSERT organization_memberships (role='org_admin', status='active', is_primary=true,
                                      effective_from=now(), granted_by=<principal>)
  7. record_audit(organization.created, actor=<principal>, org=<new org>, after={…})
  8. record_platform_audit(tenant.provisioned, actor=<principal>, after={source:'self_service'})
COMMIT
```

**Why 1.5 must precede 2** — the defect JR-03 found: after a successful first submission the caller **is** the
managed administrator, so a policy check at step 2 would fire on every retry and the replay branch would be
unreachable. Ordering the idempotency lookup first makes the replay reachable, and makes the *first* refusal at
step 2 (for a genuinely different payload) the only `409 POLICY_ONE_MANAGED_ORG` a retry can produce.

**Concurrency and atomicity.** Step 0 is not optional: step 2 is a read, and two simultaneous submissions would both
read "no managed membership". `SELECT … FOR UPDATE` on the identity row makes the second transaction wait, then fail
at step 2 with the correct `409`. The partial unique index of §G.6 is the **second** line of defence for
memberships; the unique index on `(staff_user_id, operation, idempotency_key)` is the second line of defence for
retries — two
concurrent identical submissions cannot both insert, and the loser re-reads the winner's committed row and replays
it.

**Failure at any step rolls back the whole transaction**: no partially created organisation, no organisation without
its first administrator, no idempotency row and **no audit effect**. The denial path is deliberately outside the
transaction (§J.4), which is what lets a refusal be recorded without being rolled back.

### J.3 Idempotency semantics (`POB-17`) — and why V1.1's rejection of the key is reversed

**The ruling, in the baseline's words:** the same idempotency key with the same payload returns the original
operation result **without repeating creation or side effects**; the same key with a different payload returns
**`409 Conflict`**; a new key is a new request; a retry after an uncertain network response returns the original
result; creation, membership provisioning and audit recording must be **safely coordinated and occur once**.

| Case | Response | Side effects |
|---|---|---|
| New key, valid payload | `201` with the created organisation | organisation + membership + idempotency row + two audit events, **one transaction** |
| **Same key, same payload** | the **stored** original status and body (`201`) | **none** — no second organisation, no second membership, **no second audit event** |
| **Same key, different payload** | `409 IDEMPOTENCY_KEY_REUSED` | none; denial audited (§J.4) |
| Same key, same payload, after a **failed** attempt | the failed attempt left no idempotency row (it rolled back), so the retry proceeds as a first attempt | as a first attempt |
| Concurrent identical requests | one commits; the other blocks on the unique index, then replays the committed result | one set of side effects |
| Missing key | `400 IDEMPOTENCY_KEY_REQUIRED` — the key is **mandatory** on this endpoint | none |
| **Same key, different operation** | the key is **not** found in this operation's scope, so the request proceeds as a **new key** (§J.3.2) — it never replays another operation's result | as a first attempt for that operation |

**The store — `M-14`, `provisioning_idempotency`:**

| Column | Type | Note |
|---|---|---|
| `id` | text PK | row id |
| `staff_user_id` | text NOT NULL FK → `staff_users.id` | the key belongs to a person, not to the world |
| `operation` | text NOT NULL | **the operation the key is scoped to** — `'organization.provision'`; a key is unique per *(person, operation)*, so one client key cannot silently mean two different things (§J.3.2) |
| `idempotency_key` | text NOT NULL | client-supplied, length-bounded, opaque (no semantics inferred from its shape) |
| `payload_hash` | text NOT NULL | hash of the **validated** payload over the **canonical form** (§J.3.1) |
| `status_code` | integer NOT NULL | the stored response status |
| `response_body` | jsonb **NULL** | the stored response body, replayed verbatim while it is retained. **Nullable on purpose:** §J.3.3 permits pruning it to `NULL` after an approved retention window, so V1.3's `NOT NULL` declaration contradicted the rule it sat beside |
| `organization_id` | text NULL FK → `organizations.id` | the result, when the attempt succeeded |
| `created_at` | timestamptz NOT NULL | when the attempt committed |
| `body_retained_until`, `body_pruned_at` | timestamptz NULL | **retention affects body fidelity only** (§J.3.3). There is **no `expires_at` and no delete path**: a successful row is never removed |
| `CHECK (response_body IS NOT NULL OR body_pruned_at IS NOT NULL)` | | the body may be absent **only** once pruning is recorded, so a missing body always means "deliberately pruned" and never "lost" |
| `CHECK (body_pruned_at IS NULL OR body_pruned_at >= created_at)` | | pruning cannot predate the row it prunes |
| `UNIQUE (staff_user_id, operation, idempotency_key)` | | the concurrency control, and the reason a key cannot collide across operations |

**Why V1.1's position is superseded, stated plainly.** V1.1 said a client-supplied idempotency key "lets the caller
choose whether its own retry is idempotent, which is not a safety property", and refused to add one. That reasoning
is defensible for *safety* and wrong for *correctness*: the baseline requires an at-most-once creation guarantee
that a caller can invoke, because the failure it protects against — a client that cannot tell whether its `201` was
lost — is the caller's to observe and only the caller can retry. The key does **not** become a safety property: the
one-managed-organisation rule (§G.6) and the transaction lock (§J.2) remain the safety controls, and a malicious
caller can only make its own retries replay.

**The guarantee, stated exactly so it can be tested:** *for each
`(staff_user_id, operation, idempotency_key)`, the organisation creation, the first membership and the two audit events
occur exactly once.* It is achieved by three mechanisms and no others: (i) the key row is inserted **in the same
transaction** as the effects, so a rollback removes both; (ii) the unique index on the scope triple serialises
concurrent retries; (iii) the stored response is replayed **instead of** re-executing. Nothing claims at-most-once
across *different* keys, and nothing claims exactly-once delivery of the HTTP response itself.

#### J.3.1 Canonicalisation happens before hashing, and the canonical form is defined

A hash is only an identity if the same meaning produces the same bytes. The hash is therefore computed over a
**defined canonical form of the validated payload**, never over the raw request body:

| Rule | Value | Why |
|---|---|---|
| Source | the **validated** payload (after request-model coercion and defaulting) | the raw body carries formatting that is not meaning: `"timezone": "Asia/Dhaka"` and the same value padded with a newline must replay |
| Encoding | JSON, **keys sorted** by code point, no insignificant whitespace, UTF-8 | key order is not meaning |
| Strings | NFC-normalised, no trimming that the model did not perform | a normalisation the application applies anyway would otherwise change the identity |
| Absent vs null | a field omitted and defaulted is rendered as the **defaulted** value | the two are the same request to the application |
| Numbers | canonical decimal form (no `1.0` for `1`, no exponent form) | representation is not meaning |
| Unknown fields | **rejected** by the request model, so they cannot reach the hash | mass assignment is already refused (`I.4`) |
| Digest | `payload_hash = sha256(canonical_bytes)`, lowercase hex | — |
| Stored | the digest **only**; the canonical bytes are not retained | no second copy of customer data in an infrastructure table |

**The failure this prevents, concretely:** a client library that serialises dictionaries in arbitrary order would
otherwise turn a legitimate retry into `409 IDEMPOTENCY_KEY_REUSED`, and the client would be told its key was reused
when in fact it sent the same request twice.

#### J.3.2 The key is scoped to person **and** operation, because person-only scope fails silently

V1.2 scoped the key to the person alone. That scope has a failure mode worse than the one it solves: a client that
reuses a short key — `1`, `abc`, a counter — across endpoints would have an unrelated operation **replay another
operation's stored response**, and nothing would report it. The scope is therefore the triple
`(staff_user_id, operation, idempotency_key)`, enforced by the unique index and matched exactly by the lookup at
§J.2 step 1.5.

`operation` is a small **closed set** of tokens (`'organization.provision'` today), not the request path, so renaming a
route cannot orphan stored keys and cannot silently widen a key's reach. Adding a second idempotent operation later
means adding a token, not changing the table.

#### J.3.3 Retention affects the body, never the row — the correction to V1.2's `expires_at`

V1.2 gave the store an `expires_at` plus "expiry housekeeping", which admits exactly the failure `POB-17` forbids: a
**successful** row is deleted while a client may still retry, the retry then looks like a first attempt, and a second
organisation is created. The contradiction is removed as follows.

| Rule | Statement |
|---|---|
| **No `expires_at`** | the column does not exist; there is no timer and no housekeeping job for this table |
| **No delete path** | no code, job, migration or operator statement removes a `provisioning_idempotency` row (`M-14`'s downgrade is the only drop, and it is a schema operation, not a data operation) |
| **`body_retained_until`** | the window during which the **exact** response body is retained. Its duration is an **open question** (`Q-L`, §W.6), not an invented number; the default is *retain indefinitely*, because the body is small and the cost of guessing wrong is a lost replay |
| **If a window is later approved** | the only permitted action is `response_body = NULL` and `body_pruned_at = now()`. `status_code`, `organization_id`, `payload_hash` and the row itself remain forever |
| **Nullability agrees with that rule** | `response_body` is declared **nullable**, and `CHECK (response_body IS NOT NULL OR body_pruned_at IS NOT NULL)` permits the null **only** where pruning was recorded. V1.3 declared it `NOT NULL` while permitting the write that violates it; the constraint now says exactly what the retention rule says, and the two cannot drift again |
| **Pruning is not implemented** | no job, timer, endpoint or operator procedure prunes a body today, so every row created by `WPA-8` has a non-null `response_body`. The column's nullability is a **future** allowance that `Q-L` would authorise — not a behaviour of this revision |
| **Replay after pruning** | returns the stored `status_code` with the organisation's **current** representation, marked `"replayed": true, "body_pruned": true` — honest about what it can and cannot reproduce, and still creating nothing |
| **The load-bearing field is `organization_id`** | it answers *"did my earlier request create a tenant, and which one?"* even when the body is gone |

**The distinction `Q-L` actually asks about.** V1.2's `expires_at` accidentally raised the second question — *how long
does the replay guarantee last?* — and the answer to that one is not open: **for the life of the organisation**, because
the guarantee is what stops duplicate tenants. `Q-L` asks only the narrow question, *how long should the exact response
body be kept?* Pruning the body degrades what a replay can echo; it never degrades the guarantee.

### J.4 Audit versus rollback — the conflict JR-08 found, resolved

**The conflict.** V1.1 promised that a second managed organisation is *"denied with `409`, audited"*, while also
specifying that failure at any step rolls back the whole transaction. An audit row written inside that transaction
would be rolled back with it, so the most security-relevant denial in the flow would be the one event the
transaction could not record — against `.clinerules` §3, *"Denials are recorded (audited), never silently
swallowed."*

**The resolution — two classes of audit write, deliberately separated:**

| Class | When | Transaction | Guarantee |
|---|---|---|---|
| **Effect audit** (`organization.created`, `tenant.provisioned`, `membership.granted`) | on success only | **inside** the business transaction | occurs **exactly once**, and only if the business effect committed; a rollback leaves no orphan audit row |
| **Denial audit** (`provisioning.rejected`, `membership.rejected`, `idempotency.conflict`) | on refusal (`400`/`403`/`409`/`422`) | **its own transaction, after the business transaction has rolled back**, before the response is returned | occurs once **per refusal**, independent of whether any business effect occurred |

**Why this is not two writes for one act:** they are different acts. The effect audit describes what happened to the
tenant; the denial audit describes a request that was refused and left no trace in tenant data. Both are
append-only, both name the real actor, and neither is written on the other's path.

**Ordering, precisely:** authorise → detect the refusal → `ROLLBACK` → open a new short transaction → insert the
denial `audit_events` row (organisation = the caller's organisation for a self-service attempt;
`platform_audit_events` where there is no tenant) → commit → return the response. If the denial-audit commit itself
fails, the request fails closed with `500` and the failure is reported **rather than** returning a `409` whose
denial was never recorded — because a recorded refusal is a requirement, not a nicety.

**The consequence for the ninth question.** The joint review's unregistered question asked whether the API must
defer a `409` to the audited step, trading fail-fast for audit completeness. It is now answered from two directions
and needs no further PO ruling: the baseline fixes **which** response each case receives (`POB-17`), and this design
makes **fail-fast compatible with a complete audit trail** by writing the denial outside the aborted transaction. No
status code is deferred, and no denial is lost.

### J.5 The onboarding journey after provisioning

| Step | Endpoint used | New? |
|---|---|---|
| Confirm organisation details | `PATCH /api/v1/orgs/{org_id}` | existing (needs `org.manage`, which the creator now holds) |
| Create the first branch | `POST /api/v1/branches` | existing |
| Add floors / departments / rooms, as the type requires | `POST /api/v1/branches/{branch_id}/floors` etc. | **existing** (`facility.py`, §C.7) |
| Add doctors | `POST /api/v1/doctors` (+ specialties, branches, BMDC number) | existing |
| Add staff — receptionists **only if wanted** | `POST /api/v1/staff/users` | existing |
| Configure schedules/sessions | `POST /api/v1/schedules`, `…/sessions` | existing |
| Operational settings | org config endpoints (walk-in, notification, queue calling) | existing |
| Decide patient self-service | `PATCH /api/v1/orgs/{org_id}` with `patient_self_service_enabled` | `WPA-15` |
| Start operating | appointments, queue, check-in | existing |

No new endpoint is needed beyond provisioning, membership management and the patient plane — a deliberate outcome:
the programme adds a *front door*, not a parallel building.

### J.6 Duplicate and abuse policy

| Control | Rule | Status |
|---|---|---|
| Organisations a person may **manage** | **at most one**, enforced by the partial unique index of §G.6 and the lock of §J.2 | `APPROVED` (`D-8`, `POB-21`) |
| Organisations a person may **work in** | **unlimited**, one membership each, each with its own role and scope | `APPROVED` (`POB-16`) |
| Roles a person may hold **in one organisation** | **exactly one active** at any instant | `APPROVED` (`POB-09`) |
| A second managed organisation | `409 POLICY_ONE_MANAGED_ORG`, audited; a genuine second business needs a **different verified person** as its administrator, or platform provisioning with an appointed first `org_admin` | `APPROVED` (`D-8`, `POB-21`) |
| Retry of the same submission | replay, no second organisation (`POB-17`) | `APPROVED` (§J.3) |
| Duplicate **name** | allowed, with a warning payload (`similar_organisations` count only, no ids) | designed — names do not imply one legal entity |
| Duplicate **code** | impossible — server-derived, collision-retried; `code` is globally unique (`models.py:37`) | existing |
| Duplicate verified **identifier** | refused; one identity per **canonical mobile**, and per normalised email only where one is recorded — the mobile is the authenticating identifier, the email authenticates nothing (`M-3b`, `POB-27`) | designed (§I.6) |
| Registration/verification rate | per-IP and per-identity buckets | designed (§I.4) |
| Suspicious signup | recorded (`account.created`, `tenant.provisioned`) for later review; **no** automatic block | designed |
| Bypass via a second verified identity | **not preventable today** — residual risk `RK-3` (§G.8, §W.5) | **disclosed limitation**, not a control |

### J.7 Concurrency protection against simultaneous organisation creation

| # | Mechanism | Covers |
|---|---|---|
| 1 | `SELECT … FOR UPDATE` on the `staff_users` row at the head of the transaction | two concurrent requests from the **same** identity: the second waits, then sees the committed membership and returns `409` |
| 2 | Partial unique index `uq_membership_one_managed_org` (§G.6) | any path that skips mechanism 1 — the second `INSERT` cannot commit |
| 3 | Unique index on `organizations.code` + server-side derivation with bounded retries | two **different** people racing on the same derived code: one gets `409 CODE_TAKEN` and retries with a suffix |
| 4 | Idempotency on `(staff_user_id, operation, idempotency_key)` (§J.3) | a double-click, a retry storm or a flaky client: the same submission returns the **same** organisation |

**Isolation level.** The default `READ COMMITTED` is sufficient: mechanism 1 serialises on the row, mechanisms 2 and
4 are enforced by unique indexes regardless of isolation level. No `SERIALIZABLE` transaction is introduced, and no
retry loop is needed beyond the code-collision case.

**What is deliberately not used:** a distributed lock, Redis, or an advisory lock keyed on a name. Each adds a
dependency this application does not have, for a constraint the database already enforces.

---

## §K — Platform administration and support

### K.1 What a platform administrator may and may not do

| May | May not |
|---|---|
| List and read organisation **metadata** (name, code, type, status, counts, timestamps) | Read any clinical row (patients, appointments, queue, doctor records) |
| Provision an organisation and appoint its first `org_admin` | Create a clinical record in any tenant through an ordinary tenant route (`D-2`) |
| Suspend or reactivate a tenant (two-person rule, out of scope here) | Become a member of a tenant, or hold a tenant role |
| Read the platform audit trail | Read a tenant's audit trail except through a support grant or the audited `platform.cross_org.access` path |
| Grant, and be refused, support access | Impersonate a tenant user — **never** |

### K.2 Support access: the approved mechanism vs the MVP stopgap

IAM §7.3 specifies the complete mechanism: a `platform_support_grants` row (one organisation, one module, one
purpose, ≤ 60 minutes, auto-expiring, single-operator), tenant acceptance or a pre-approved policy, an
`X-AMSDP-Support-Access` header plus a tenant banner, and full audit at grant, use and expiry. That is
`WPA-6`/`WPA-11` scope.

The MVP stopgap — already implemented and correct as far as it goes — is the `platform.cross_org` capability plus
`record_platform_access` (`auth.py:504–544`): every cross-tenant use is written into the **target** organisation's
trail as `platform.cross_org.access`, carrying `actor_id`, `actor_role`, `actor_organization_id` and
`target_organization_id` (`:525–536`).

**That answers `MT-08`'s attribution concern for support reads**: the acting person is already recorded, by identity,
in the tenant's own trail. What is missing is (a) a reason/reference, (b) an expiry, (c) a tenant-visible notice, and
(d) any equivalent for *writes* — because there is no legitimate way for a platform administrator to write into a
tenant at all. `WPA-3`/`WPA-6` close (a) and (b) by requiring a reason on the platform path; (c) and the write case
remain `WPA-11`. No impersonation is used at any point.

### K.3 Audit attribution today — what already works

| Event class | Written to | Actor captured | Gap |
|---|---|---|---|
| Tenant business events (`organization.created`, `doctor.create`, `staff.created`, `branch.created`, schedule and queue transitions, …) | `audit_events` with `organization_id` | `actor_id`, `actor_role` | none material (append-only by policy) |
| Platform cross-org access | `audit_events` in the **target** tenant | real actor id + own org | no reason/expiry (§K.2) |
| Platform configuration policy (announcement config, doctor-name announcement, voice packs) | `platform_audit_events` via `record_platform_audit` | operator id + role | not used for tenant provisioning or support |
| Denials (`403`/`404`/`422`) | `audit_events` (`common/denial_audit.py`) | caller | — |
| Login failures | `login_attempts` (operational, pruned) + denial audit | IP + username | correct by design |

`WPA-8` adds `tenant.provisioned` / `tenant.self_provisioned` to `platform_audit_events`; `WPA-6` adds
`platform.support.granted/used/expired` to the target tenant's trail **and** the platform trail.

### K.4 The one thing that must never be built

An "act as tenant" flag on a platform token that silently widens clinical access. If act-as-tenant is ever wanted, it
must be the explicit, time-boxed, tenant-visible support grant of IAM §7.3 — not a session that looks like a tenant
user. **`D-2` settles this** in the stricter direction: the platform administrator does not create clinical records
through ordinary tenant routes, and support is a separate, explicitly authorised, auditable mechanism.

### K.5 The `super_admin` → **AMSDP Admin** rename (`POB-20`, `POB-25`)

`POB-20` fixes the identifiers: constant **`ROLE_AMSDP_ADMIN`**, stored value **`amsdp_admin`**, label
**`AMSDP Admin`**. The token name is not a display string — it is a **value in the capability matrix, in live JWT
claims and in `staff_users.role`** — so the change is staged, and every occurrence class is accounted for.

**Inventory — static counts carried from V1.1 and NOT re-measured in this revision** (`.py`, `.js`, `.mjs`, `.json`,
`.yml`, `.yaml`, `.sh`). They are stated as inherited figures, not as current measurements (`§Z.3`):

| Area | Matches | Files | Notes |
|---|---|---|---|
| `backend/` (non-test) | 66 | 25 | matrix, comparisons, policies |
| `backend/tests/` | 52 | 12 | fixtures and expectations — must move in the same commit |
| `frontend/` | 56 | 32 | display maps, mirrored matrix, guards, page logic |
| `backend/alembic/versions/` | 0 | 0 | the role is a **data** value, never a schema object |
| `_tools/` / `backend/seed/` | 0 / 3 | 0 / 2 | seeds name it; `_tools/` does not |

**The five occurrence classes, and the treatment of each:**

| Class | Example | Treatment |
|---|---|---|
| 1 — capability-matrix key | `PERMISSIONS["super_admin"]` | rename the key, add the constant |
| 2 — role comparisons in server logic | `role == "super_admin"` | compare `ROLE_AMSDP_ADMIN`, never a literal |
| 3 — claim/DB **values** | `staff_users.role='super_admin'` in rows and seeds | a **data** migration (`R-2`), not a schema migration |
| 4 — frontend labels and guards | label maps, mirrored matrix, badge text | new label + constant; the UI reads "AMSDP Admin" |
| 5 — tests | fixtures and expectations | mechanical, in the same commit as classes 1–2 |

**Three stages, each reversible:**

| Stage | Change | Reversible by |
|---|---|---|
| **R-1 — alias in** | introduce `amsdp_admin` **alongside** `super_admin`; every comparison goes through the constant; both resolve to the same capability set; the **UI label becomes "AMSDP Admin" immediately** | reverting one commit; no data touched |
| **R-2 — data move** | `UPDATE staff_users SET role='amsdp_admin' WHERE role='super_admin'` — a **data act with its own approval** (`.clinerules` §15.3) — plus the same change in `backend/seed/*`; the alias is retained so tokens already in flight still work | re-running the inverse update; both values are valid in between |
| **R-3 — alias out** | delete the alias and the legacy label; `super_admin` becomes an unknown role, so the principal is refused (`403`, audited) rather than silently degraded | a revert restores the alias; the data is already migrated |

**Gates between the stages — checkable artefacts, not feelings:**

| Gate | Check |
|---|---|
| `R-1 → R-2` | zero remaining **literal** comparisons outside the alias table; backend suite green; `frontend/tests/permissions-mirror.test.mjs` green |
| `R-2 → R-3` | `select count(*) from staff_users where role='super_admin'` = **0**, recorded as evidence; **at least one full maximum token lifetime has elapsed**; **and** evidence that no client or token still depends on the alias (`POB-25`) |
| after `R-3` | grep across `backend/`, `frontend/`, `backend/seed/` = **0** matches except the alias changelog entry and historical documents |

**`POB-25` is stricter than V1.1's gate, and the difference matters.** V1.1 removed the alias after 12 hours; the
baseline requires 12 hours **and evidence**, so `R-3` may legitimately never run in this programme. If evidence is
absent the alias stays, and that is a compliant outcome rather than a failure.

**Why the rename cannot be a find-and-replace.** Class 3 is a **data** value: a code-only replace leaves every
existing AMSDP Admin holding a role the matrix no longer recognises — locked out of their own organisation — while
`ROLE_RANK` comparisons may still pass, producing exactly the half-renamed state that survives a smoke test and
fails in production.

**Open item carried forward** (`Q-D`, §W.6): whether `amsdp_admin` **outranks** `org_admin` and may appoint/revoke
`org_admin` inside its own organisation. V1.1 asserted the power and labelled it `D-7.2`; the baseline's `D-7.2`
mapping is the **alias-removal timing** (`POB-25`), so the capability question was never answered and is not invented
here. Until it is ruled, `amsdp_admin` holds the union of organisation-administration capabilities within one tenant
(minus `org.create`, minus every `platform.*`, minus clinical write), and `can_grant_role` keeps its existing
rank-based guard.

---

## §L — Administration boundaries

### L.1 Who may do what, by plane and scope

| Operation | Platform | `amsdp_admin` | `org_admin` | `branch_admin` | Other staff | Patient |
|---|---|---|---|---|---|---|
| Create organisation | ✓ provision | ✗ | **✗ (removed)** | ✗ | ✗ | ✗ |
| Read organisation metadata | ✓ (all) | ✓ (own) | ✓ (own) | ✗ | ✗ | public profile only |
| Update organisation profile/config | metadata only | ✓ | ✓ | ✗ | ✗ | ✗ |
| Enable/disable patient self-service | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Create/retire branch | ✗ | ✓ | ✓ | ✗ (E-3) | ✗ | ✗ |
| Create/retire floor, room, department | ✗ | ✓ | ✓ | ✓ (`facility.manage`) | ✗ | ✗ |
| Invite/create member | ✗ | ✓ | ✓ | ✗ (E-2) | ✗ | ✗ |
| Assign role / scope | ✗ | ✓ (bounded) | ✓ (bounded) | ✗ | ✗ | ✗ |
| **Schedule** a role change | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Create receptionist (optional) | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Grant a delegable capability | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Create doctor | ✗ | ✓ | ✓ | ✓ | ✗ | ✗ |
| Create patient | ✗ | ✓ | ✓ | ✓ | receptionist | self, if enabled |
| Book/modify appointment | ✗ | ✓ | ✓ | ✓ | receptionist, doctor; assistants per §F.3 | **own only**, if enabled |
| Check in | ✗ | ✓ | ✓ | ✓ | receptionist, doctor, both assistants | ✗ |
| Queue operations | ✗ | ✓ | ✓ | ✓ | matrix; floor-scoped for the floor assistant | ✗ |
| Read audit trail | platform trail only; tenant trail via grant | ✓ | ✓ (org + branch filter) | ✓ (own branch) | ✗ | ✗ |
| Read another tenant's clinical data | **✗ without a support grant** | ✗ | ✗ | ✗ | ✗ | ✗ |
| Read clinical records | ✗ | ✗ (see `D-2`) | per matrix | ✗ | doctor only | **never** (`POB-14`) |

### L.2 Prohibitions the tenant plane must keep (IAM §8.3, extended)

- **TP-1** — a tenant principal may never create, read, reset or enumerate a platform operator.
- **TP-2** — no tenant role, tenant `config` value or request body may confer a `platform.*` capability.
- **TP-3** — no tenant principal may create an organisation other than through the self-service workflow, and never
  one it will not administer.
- **TP-4** — no tenant principal may change its own role, scope or membership.
- **TP-5** — no tenant principal may widen its own branch or floor scope.
- **TP-6** — a patient principal may never reach a staff or clinical capability, and no staff route may accept a
  patient token.

### L.3 Existing invariants that must survive every package

1. Non-disclosing `404` for a foreign organisation or branch (`auth.py:547–597`).
2. Denials audited, never swallowed (`.clinerules` §3) — including the denial path of §J.4.
3. Doctor scope fail-closed on an empty assignment (`auth.py:239–243`; `patient/main.py:68–72`).
4. `"*"` never honoured (`permissions.py:232–245`).
5. Capability grants loaded per request (`auth.py:365–366`) and **filtered by active organisation** (§G.10).
6. Last-`org_admin` invariant (`auth.py:133–149`), extended over memberships and their effective ranges.
7. Branch codes unique per organisation (`models.py:63–65`), not globally.
8. One tenant key: `organization_id`, everywhere.

## §M — API surface

### M.1 Method, coverage and the declared gap

**Method.** Scripted extraction of every route decorator under `backend/**/*.py`, `tests/` excluded: **172 routes —
92 writes** (`POST`/`PUT`/`PATCH`/`DELETE`) and **80 reads/health/root**, across 36 modules. Per-module counts are in
§C.1.

**Coverage, stated honestly.** This section documents tenant source, capability, scope and audit behaviour **for the
handlers opened and read in this programme**. The handler-level table for the remaining routes is **not** produced
here: asserting a capability or tenant source I did not read would violate the evidence standard (`.clinerules`
§7). It is a **`WPA-1` deliverable**, by this exact method — extract the `Depends(require_…)` line and the first
tenant-source line per route, then review the generated table by hand.

### M.2 Clinical and administrative writes — handlers read in this programme

| Route | Handler | Capability | Tenant source | Scope |
|---|---|---|---|---|
| `POST /api/v1/doctors` | `doctor/main.py:86` | `doctor.*` | token (`:111`) | assignments validated in-org (`profile.py:321`) |
| `POST /api/v1/patients` | `patient/main.py:178` | `patient.create` | token (`:194`); body id **ignored** | org-wide; **no audit row** |
| `PATCH /api/v1/patients/{id}` | `patient/main.py:311` | `patient.update` | token (query scoped) | doctor scope |
| `POST /api/v1/schedules` | `scheduling/main.py:191` | `schedule.*` \| `schedule.session.create` | token (`:294–297`); body id **required and discarded** | `branch_accessible` (`:226`) |
| `POST /api/v1/appointments` | `appointment/main.py:1051` | `appointment.create` | token (`:1134`, `:1183`) | `booking_target` + branch check |
| `POST /api/v1/appointments/walk-in` | `appointment/main.py:2094` | `appointment.create` | token (`:2163`) | branch (`:2133`) |
| appointment `…/status`, `…/cancel`, `…/check-in` etc. | `appointment/main.py:1668…2230` | `appointment.modify` / `.check_in` | token (scoped load) | branch |
| `POST /api/v1/queue/check-in`, `/enqueue` | `queuing/main.py:348`, `:486` | `appointment.check_in` / `queue.checkin` | token | branch |
| `GET /api/v1/audit/organization/{org_id}` | `audit/main.py:85` | `audit.read` | **inbound-checked** (`:61–73`) | branch filter (`:76–82`) |
| `POST /api/v1/staff/users` | `identity/main.py:172` | `staff.manage` | **body checked** against token (`:182`) | branch validated |
| `PATCH /api/v1/staff/users/{id}` | `identity/routes.py:124` | `staff.manage` | row-scoped, foreign → `404` (`:114`) | branch rule (`:116–118`) |
| `POST /api/v1/orgs` | `organization/main.py:232` | **`org.create`** | **none** — creates a new tenant | none |
| `PATCH /api/v1/orgs/{id}` | `organization/main.py:286` | `org.manage` | **inbound-checked** (`:291`) | none |
| `POST /api/v1/branches` | `organization/main.py:326` | `branch.manage` | **inbound-checked** (`:331`) | new branch |
| floors / departments / rooms (12 routes) | `organization/facility.py` | `facility.manage` | branch → org (not separately read here) | branch |
| `GET …/branches/{id}/facility` | `organization/facility.py` | `facility.read` | branch → org | branch |

**Two audit gaps worth naming.** `POST /api/v1/patients` writes **no** `audit_events` row, and a created organisation
records its tenant only in the event's `org_id`, never on the row (§C.2). Both are addressed in `WPA-3`/`WPA-8`.

### M.3 Modules with no handler read in this programme (declared gap)

`organization/voice_packs.py` (13), `doctor/profile.py` (16, partly read), `organization/announcement_config.py` (6),
`scheduling/sessions.py` (7), `scheduling/blocks.py` (3), `scheduling/requests.py` (7), `appointment/worklist.py` (4),
`appointment/dashboard.py` (3), `appointment/reports.py` (2), `appointment/tracking.py` (4),
`appointment/symptoms.py` (2), `queuing/displays.py` (3), `queuing/display.py` (1), `queuing/priority.py` (1),
`queuing/recovery.py` (2), `queuing/slip.py` (2), `queuing/announcements.py` (2),
`organization/appointment_config.py` (2), `organization/doctor_directory_config.py` (2),
`organization/doctor_name_announcement.py` (7), `organization/notification_config.py` (3),
`organization/queue_calling_config.py` (2), `organization/walk_in_config.py` (2), `identity/routes.py` capability
endpoints (4 of 8).

Their tenant behaviour is covered by the **three shapes** of §C.5 rather than assumed: each must be classified in
`WPA-1`, and any module found taking a tenant from the body without `require_org_access` is a new finding.

### M.4 The unauthenticated surface (attack surface, not tenant surface)

| Route | Module | Auth | Tenant |
|---|---|---|---|
| `GET /` | `app/main.py:20` | none | none |
| `GET /health`, `GET /health/ready` | `common/health.py:35, 39` | none | none |
| `GET …/{org_code}/{branch_code}` (public display JSON) | `queuing/display.py:386` | none, by design | resolved from **codes** |
| `GET /track/{token}`, `/track/{token}/qr` | `appointment/tracking.py:268, 321` | opaque token + rate limit | resolved from the token |
| `GET …/{entry_id}/slip` | `queuing/slip.py:359` | see module | from the queue entry |

**Four new unauthenticated writes arrive with `WPA-7`** — `POST /api/v1/public/accounts`,
`…/accounts/verify`, `…/accounts/verify/resend` and the patient-plane equivalents in `WPA-15` — all `POST`, all
throttled, all with the enrolment controls of §I.4. They are the first unauthenticated **writes** the platform will
have, which is why they carry the fullest control set in this document.

**`POB-27` widens that surface with one more shape, and it is not yet named.** Because an SMS OTP is required at **sign-in**
and not only at signup (§I.3.1 fact 1), the authenticating surface gains a **request-a-code** and a **submit-the-code**
endpoint per principal plane: unauthenticated, write, rate-limited exactly as §I.4 requires, and subject to the delivery
boundary of §I.3.2. **Their paths are deliberately not fixed in this revision** — naming them here would settle an
implementation detail that carries no decision, and V1.3.2 had no such endpoints to preserve. What is settled is their
properties: unauthenticated; `POST`; throttled per IP and per identity; uniform responses that disclose neither account
existence nor delivery outcome; fail-closed at `503 CHANNEL_NOT_CONFIGURED` when no channel is configured; and no route
that accepts an email as an authenticator. The endpoints are listed as part of `WPA-7`'s scope, not as a new package.

## §N — Database model and migration plan

### N.1 The chain as it stands

**23 revision files** in `backend/alembic/versions/`; the newest by modification time is
`d1a4c7e92b38_add_schedule_change_requests.py`. **The deployed head was not read** — `alembic_version` is database
state and no database was queried (§A.4). The chain contains **no** membership, subscription, lifecycle,
provisioning, `token_version`, `created_by`, patient-account or idempotency object: a scripted search for those words
returns only the queue-display docstring already cited (§D.2.6).

### N.2 Proposed migrations — forward-only, idempotent, no destructive step

Every migration is owned by **exactly one** package, and the owning package is the one that can execute it without
depending on a later package. That rule is what corrects V1.1's `M-3`/`M-6` contradictions (JR-04, JR-19).

| ID | Owner package | Change | Reversible? |
|---|---|---|---|
| `M-1` | `WPA-4` | `CREATE TABLE organization_memberships` + FKs + indexes on `organization_id` and `staff_user_id` + partial unique `(staff_user_id, organization_id) WHERE status='active'` | yes — drop the table |
| `M-2` | `WPA-4` | Backfill one membership per existing `staff_users` row, guarded by `WHERE NOT EXISTS` on `(staff_user_id, organization_id, effective_from)` (§G.10 — there is no unique (person, org) index to `ON CONFLICT` on) | data-only; reversing means deleting rows it created — **its own approval before it runs** |
| `M-3a` | `WPA-5` | `staff_users.token_version` (default 1) — **split out of V1.1's `M-3`** so that `WPA-5` does not depend on a later package | yes — drop the column |
| `M-3b` | `WPA-7` | `CREATE TABLE account_verification_challenges` — **polymorphic, exactly one owner** (`ck_challenge_one_owner`, `owner_kind`, `patient_account_id` created NULL with its FK deferred to `M-13`, `consumed_at`, `superseded_at`) plus **`uq_challenge_live_owner` on `(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose)`** — the owner **namespace** is part of the uniqueness, so a staff identity and a patient account with the same identifier value never collide; `email_verified_at`, `mobile_verified_at`; partial unique indexes on the canonical mobile and the normalised verified email — **`POB-27`: the mobile is the only authenticating identifier for every account, and the email index is retained for contact uniqueness only and confers no authentication** | yes — drop table/columns |
| `M-4` | `WPA-8` | `ALTER organizations ADD created_by_user_id, provisioning_source, provisioned_at` (nullable/defaulted) | yes — drop columns |
| `M-5` | `WPA-6` | `CREATE TABLE platform_users`, `CREATE TABLE platform_support_grants` | yes |
| `M-6` | **`WPA-7`, first step, after `WPA-5` is complete** | `ALTER staff_users ALTER COLUMN organization_id DROP NOT NULL` — only when every read path resolves the membership | partly — `SET NOT NULL` succeeds only if no row lacks an organisation, which is the safety property |
| `M-7` | `WPA-4` | **No schema change** to `staff_capability_grants` / `staff_doctor_assignments`; the change is the query filter in `auth.py` (§G.10) | n/a |
| `M-8` | `WPA-5` | `CREATE TABLE staff_sessions` (§H.5) + index `(staff_user_id)` + partial index `WHERE revoked_at IS NULL` | yes — drop the table |
| `M-9` | `WPA-4` | `CREATE UNIQUE INDEX uq_membership_one_managed_org … WHERE status='active' AND role IN ('super_admin','org_admin')` — **the tokens that exist at that moment** | yes — drop the index |
| `M-9a` | `WPA-6` | The **predicate migration**: create the replacement index naming `amsdp_admin`, **then** drop the old one — never the reverse, or the constraint is absent in between | yes — recreate the old index, drop the new |
| `M-10` | `WPA-4` | **Effective dating:** `effective_from` (NOT NULL, default `now()`), `effective_to`, `status`, `superseded_by_id`, `scheduled_by`, `scheduled_at`, `closed_reason`, **`revoked_at`, `revoked_by`, `reconciled_at`**, plus a comment on `status` marking it a **derived label** (§G.5.4); indexes on `(staff_user_id, effective_from)` and `(organization_id, role)` | yes — drop the columns |
| `M-10a` | `WPA-4` | **`CREATE TABLE membership_suspensions`** (§G.5.2, `G-I13`) — `id`, `staff_user_id` FK, `organization_id` FK, `suspended_at`, `suspended_by`, `suspend_reason`, `suspended_until` (NULL = indefinite), `lifted_at`, `lifted_by`, `lift_reason`; **partial unique `(staff_user_id, organization_id) WHERE lifted_at IS NULL`** (one live suspension per slot) + index `(staff_user_id, suspended_at)` for the predicate's `NOT EXISTS` arm. Separate from `M-10` because it is a **new table**, not a column on the assignment, and it must be reversible on its own | yes — drop the table |

| `M-11` | `WPA-14` | **Role scope:** `floor_id` (nullable FK → `facility_floors.id`), `doctor_id` (nullable FK → `doctors.id`) on `organization_memberships`, with a composite check that the floor belongs to the membership's branch | yes — drop the columns |
| `M-12` | `WPA-14` | **Data act, separate approval:** map legacy `assistant` rows to `floor_assistant` or `doctor_assistant` per an approved mapping table | **no automatic reverse** — the mapping is recorded and reversible only by a second approved data act |
| `M-13` | `WPA-15` | `CREATE TABLE patient_accounts` (§I.7.2) — **`patient_id` nullable until linkage is resolved**, composite `FOREIGN KEY (organization_id, patient_id) → patients (organization_id, id) ON DELETE RESTRICT`, **partial unique `(organization_id, patient_id) WHERE patient_id IS NOT NULL`**, unique `(organization_id, identifier_kind, identifier_normalised)`, `ck_patient_link_facts_together`, **`ck_patient_active_requires_link`** and `ck_patient_status` (five states); plus the unique index `patients (organization_id, id)` that the composite FK needs; plus **`FK account_verification_challenges.patient_account_id → patient_accounts.id`** (the column itself landed in `M-3b`) and `organizations.patient_self_service_enabled boolean NOT NULL DEFAULT false` | yes — drop the index, the FK, the table and the column |
| `M-14` | `WPA-8` | `CREATE TABLE provisioning_idempotency` (§J.3) — `operation`, `payload_hash`, **`response_body jsonb NULL`**, `body_retained_until`, `body_pruned_at`, **`UNIQUE (staff_user_id, operation, idempotency_key)`**, and the two checks `response_body IS NOT NULL OR body_pruned_at IS NOT NULL` and `body_pruned_at >= created_at`; **no `expires_at`, no expiry index and no delete path** (§J.3.3) | yes — drop the table (a schema downgrade; it is the only drop that exists) |

**`M-3` as V1.1 defined it no longer exists.** It bundled `token_version` (a `WPA-5` need) with the verification
challenge table (a `WPA-7` need) and was assigned to `WPA-7` while `WPA-5` claimed it — so `WPA-5` could not run
before the package it precedes. It is **split**, and the split is the whole correction: **`M-3a` belongs to `WPA-5`,
`M-3b` to `WPA-7`.**

**`M-13` creates two objects outside `patient_accounts`, stated here so the migration is not under-described.** (a)
`CREATE UNIQUE INDEX ... ON patients (organization_id, id)` — the target a composite foreign key needs, trivially unique
because `id` is already the primary key, and **not** a data act; (b) the **partial** unique index
`(organization_id, patient_id) WHERE patient_id IS NOT NULL`, which is what makes "one account per patient record" true
while leaving unlinked accounts unconstrained (§I.7.2). Both are forward-only and idempotent (`IF NOT EXISTS`), both are
dropped by `M-13`'s downgrade, and neither reads, rewrites or migrates a single `patients` row — `M-13` remains a
**schema-only** act (§N.5).

**`M-6` has one placement in this document**: it is the **first migration of `WPA-7`** and it runs **after `WPA-5`
is complete and verified**. It is not inside `WPA-5` (V1.1 §U.2 said so, §N.3 said otherwise, §W.1 said neither) and
it is not "after `WPA-5`" in the abstract — it is the first step of the next package, and it is stated identically in
§N.3, §U.2 and §W.2.

**Nothing here deletes, truncates or rewrites business data**, and nothing adds a second tenant column to a business
table. `M-6` is the only step that relaxes an existing constraint, and it is deliberately last among the identity
changes.

**Two notes that belong to `M-9`, because a constraint is only as good as its predicate.** First, `M-2` backfills at
most one membership per `staff_users` row, so `M-9` cannot fail on existing data — and if it does fail, that is a
finding about the data, not a reason to weaken the index; the migration must be allowed to **fail loudly**. Second,
the predicate is a **role list**, and `D-7` renames one of those roles, which is why `M-9a` exists and why `WPA-6`'s
acceptance criteria include "`pg_indexes` shows the index with the new predicate".

### N.3 Ordering, and why nothing may jump the queue

The canonical order, with the migrations that belong to each step:

`WPA-4` (`M-1`, `M-2`, `M-9`, `M-10`, `M-10a`) → `WPA-5` (`M-3a`, `M-8`) → **`M-6`** (first step of `WPA-7`) →
`WPA-7` (`M-3b`) → `WPA-8` (`M-4`, `M-14`) → `WPA-6` (`M-5`, `M-9a`) → `WPA-14` (`M-11`, `M-12`) →
`WPA-15` (`M-13`).

**Why `M-6` cannot come first.** Doing it earlier would permit a `staff_users` row with no organisation while
`auth.py:346–375` still trusts the token's `org` — a principal whose token names an organisation in which it holds no
membership. That is the exact failure mode this programme exists to remove, so the sequence is a **security
requirement**, not a preference.

**Why `M-8` precedes any token carrying `jti`.** A `jti` issued against a non-existent session table would have to be
accepted without a row to check — precisely the silent-verified-path failure this programme forbids (§I.3,
property 1).

**Why `M-9` follows `M-2`.** By then every person holds exactly one membership, so the index is provably satisfiable,
and it is in place *before* any code path can create a second membership.

**Why `M-9a` waits for `WPA-6`.** Its failure mode — a silently disabled constraint — is why it has its own
acceptance check and why the new index is created before the old is dropped.

**Why `M-10`/`M-11` come after `M-9` rather than with it.** `M-10` adds columns the index predicate does not read, and
`M-11` adds scope columns the predicate does not read either; landing them after the constraint exists means the
constraint is never re-created against a half-populated table. `M-12` (the role data map) must run **after** `M-11`,
because a `doctor_assistant` row without a `doctor_id` would be an assignment that grants nothing.

### N.4 Backfill safety (`.clinerules` §13.5, §15.3)

A backfill is a **data act** and needs its own written approval. The procedure of record:

1. **Preflight (read-only):** counts of `staff_users`, of `staff_users where organization_id is null`, of distinct
   `(staff_user_id, organization_id)` pairs, and of `organizations` — recorded in the package report.
2. **Backup:** `_tools/pg_backup.sh`; archive verified; size and SHA-256 recorded; never a credential.
3. **Transaction:** one forward-only migration; the backfill is a single `INSERT … SELECT`.
4. **Reconciliation:** `memberships = staff_users` and `distinct (user, org) = memberships`; both must hold exactly,
   or the package fails and rolls back.
5. **Audit check:** `audit_events` count before/after — a backfill writes **no** business audit rows; the evidence
   lives in the package report, not in the append-only trail.
6. **No deletes, no role changes, no organisation creation** at any step.

This document performs **none** of these steps. They are written down so the next gate can be executed without
re-deriving them.

### N.5 Every data act this programme needs, in one list

| Act | Migration | Approval required | Why it is a data act |
|---|---|---|---|
| Membership backfill | `M-2` | yes, before it runs | inserts business rows |
| Legacy `assistant` role mapping | `M-12` | yes, before it runs, **with the mapping table reviewed** | changes who holds which authority |
| `R-2` role-value move | (data `UPDATE`) | yes, under `.clinerules` §15.3 | rewrites a security-relevant value on live rows |
| Patient-account creation | `M-13` schema only; **no backfill** | schema approval only | no existing row is touched — not a `patients` row, not an `organizations` row beyond the new defaulted column; accounts are created by users, and the staff link confirmation of §I.7.6 is ordinary audited application behaviour, not a data act |
| Facility-type vocabulary mapping | (data, only if the stored values differ) | yes, if needed | `Q-E`; nothing is assumed about stored values |
| Legacy username rename (email/mobile-like usernames) | (data) | yes, if ever needed | `§I.6`; not proposed here |

---

## §O — Frontend impact

| # | Need | Files | New? | Protected? |
|---|---|---|---|---|
| O-1 | Login against a global identity — **mobile + SMS OTP** (`POB-27`); the username remains accepted as an identifier for existing accounts, and **email never authenticates** | `pages/login.js` (owner-authored, untracked), `lib/api.js` | modified | **owner file** — untracked, do not touch without instruction |
| O-2 | Public registration + verification screens | `pages/public/register.js`, `pages/public/verify.js` | new | no |
| O-3 | Onboarding: create organisation, then a per-type setup checklist | `pages/onboarding/index.js`, `pages/onboarding/setup.js` | new | no |
| O-4 | Active organisation badge + switcher | `components/AppShell.js`, `lib/auth.js` | modified | **approval required** |
| O-5 | `auth/me` capability payload instead of a local mirror | `lib/auth.js` | modified | **approval required** |
| O-6 | Platform console (tenant list, provision, support grants) | `pages/platform/*` | new | no |
| O-7 | Hide the "create organisation" form from tenant admins | `pages/orgs.js` | modified | no |
| O-8 | Membership management: invite, role, **scope (branch/floor/doctor)**, revoke, last-admin guard, and **suspend / lift** — the suspend control is server-side by design (§G.5.2); whether the MVP surfaces it is `Q-M` | `pages/staff.js` or a new `pages/members.js` | modified/new | no, unless `Q-M` rules otherwise |
| O-9 | **Scheduled change** display: "effective from …", pending state, history view | `pages/members.js` | new | no |
| O-10 | Organisation type + hierarchy administration (floors/rooms) | `pages/branches.js` / new `pages/facility.js` | modified/new | no |
| O-11 | **Patient self-service setting** in the Admin Dashboard | `pages/orgs.js` or a settings page | modified/new | no |
| O-12 | Patient-facing portal: discover, choose branch/floor/room, book | `pages/self/*` | new | no |

**The mirror problem.** `frontend/lib/auth.js` duplicates `PERMISSIONS` and
`frontend/tests/permissions-mirror.test.mjs` fails if the two drift. Every matrix change in `WPA-3`, `WPA-4`, `WPA-6`
and `WPA-14` must land in **both** files in the same commit. After `WPA-5`, `auth/me` becomes the source of truth for
*what this session may do*; the mirror remains only for routes the client cannot call `auth/me` for.

**What the frontend must never do.** Never decide access (`403`/`404` is displayed verbatim, never pre-empted by
hiding); never store a second tenant id; never build a switcher from a remembered list (it is rendered from the
server's permitted-membership payload); never show a patient any staff surface; never treat the organisation type as
an authorisation input.

## §P — Security threat assessment

Each row states what the tree does **today** and the control the target adds.

| # | Threat | Today | Target control | Pkg |
|---|---|---|---|---|
| T-01 | Horizontal escalation via a forged body `organization_id` | **Safe** — tenant from the token; body ids discarded | Make the contract honest | `WPA-3` |
| T-02 | Cross-tenant read via a path id | **Safe** — `404`, audited | Keep; add a test per entity | `WPA-11` |
| T-03 | Vertical escalation by granting a role | **Guarded** — `can_grant_role`, self-escalation refusal | Keep; extend to memberships and scopes | `WPA-4` |
| T-04 | `org_admin` minting organisations | **Open** (`MT-04`) | Remove `org.create`; platform/self-service only | `WPA-3`, `WPA-8` |
| T-05 | Stale role after demotion | **Open** — 12 h window (`MT-05`) | `ver` + per-request membership resolution | `WPA-5` |
| T-06 | Stale organisation after membership revocation | **N/A today**; would be open | per-request resolution → refused next request | `WPA-5` |
| T-07 | Suspended account | **Closed** — status re-read | Keep | — |
| T-08 | Disabled organisation | **Open** — `organizations.status` never consulted per request | `403 TENANT_INACTIVE` **after** the tenant check | `WPA-6` |
| T-09 | Token replay after a password change | **Open** — no revocation primitive | `ver` bump on password change | `WPA-5` |
| T-10 | Registration abuse / enumeration | **N/A** | uniform `202`, throttles, single-use challenges | `WPA-7` |
| T-11 | Verification replay / OTP brute force | **N/A** | hashed, salted, single-use SMS OTP; `used_at`; TTL; attempt counter; constant-time compare; resend supersedes rather than adds (§I.3.2) | `WPA-7` |
| T-12 | Duplicate organisations for one identity | **N/A** | `D-8` policy + idempotent replay + one-org rule | `WPA-8` |
| T-13 | Mass assignment on public input | **N/A** | explicit request models; never `dict()` | `WPA-7` |
| T-14 | Unauthorised role assignment at invite | **N/A** | `can_grant_role` at membership create | `WPA-4` |
| T-15 | Audit tampering | **Closed by design** — append-only, denial audit | Keep; provisioning also writes platform audit | all |
| T-16 | Platform support misuse | **Partial** — audited reads; no reason/expiry | support grants + reason + expiry; **no** impersonation | `WPA-6`, `WPA-11` |
| T-17 | Branch escalation by changing a branch id | **Closed** — `branch_accessible` / `404` | Keep; test per entity | `WPA-11` |
| T-18 | Secret exposure through logs/errors | **Closed by policy** | Keep; verification codes masked, never logged | all |
| T-19 | Activation of a foreign tenant's public display | resolved from **codes**, read-only | Keep | — |
| T-20 | Denial of service via registration | **N/A** | per-IP + per-identity buckets | `WPA-7` |
| **T-21** | **Floor-assistant scope creep** — acting on another floor or doctor | **N/A** — no floor concept | membership floor + floor-of-doctor filter; `404` outside; negative tests | `WPA-14` |
| **T-22** | **Early activation of a scheduled assignment** — privilege granted before its date | **N/A** — no effective dating | time predicate on every read; `status` never authoritative; a test that a future row grants nothing | `WPA-14` |
| **T-23** | **Idempotency-key abuse** — replaying another person's result, or key guessing | **N/A** | key scoped per **(person, operation)**; a result is replayed only to the same principal **and only for the same operation**; body pruned only under `Q-L`, never the row; length-bounded | `WPA-8` |
| **T-24** | **Patient-plane leak into clinical data** | **N/A** — no patient principal | disjoint `self.*` namespace; `require_patient` refuses staff tokens and vice versa; no clinical route in the patient router | `WPA-15` |
| **T-25** | **Self-service enabled into a broken state** (no branch, no channel) | **N/A** | enabling preconditions; refusal rather than a silent half-feature | `WPA-15` |

**Fail-closed rule, everywhere:** when membership, scope, assignment currency or capability cannot be established, the
answer is denial — not a default, not a fallback, and never a widening.

## §Q — Test strategy

### Q.1 The prerequisite nobody can skip: a test database (`B-1`)

The backend suite creates and purges fixed test organisations. `.clinerules` §13.5 forbids running it against
`amsdp`/`amsdp_demo`; the dedicated `amsdp_test` database and its three-way guard **do not exist**. **Consequence:**
every database-backed test in this programme is **authorable now and executable only after** the owner authorises a
test database. Package reports must state which tests were authored and which were executed — never blur the two.

**What "safe" has to mean — four properties:**

| # | Property | Why |
|---|---|---|
| 1 | **Isolated** — a database containing nothing anyone cares about | the suite creates and **deletes** organisations, staff, patients, appointments and queue entries |
| 2 | **Disposable** — can be dropped and recreated freely | a failed run must not need data repair |
| 3 | **Unreachable from the protected databases** — a mistake must be *impossible*, not merely discouraged | "we remembered to set the variable" is not a control |
| 4 | **Honest when absent** — no silent pass, no silent skip-to-green | an unexecuted test is not a passing test |

**Provisioning design (a proposal, not an action — each step needs its own approval):**

| Step | What | Approval |
|---|---|---|
| `P-1` | a **second, separate PostgreSQL instance** — a compose profile `test` (`db_test`) with its own volume and host port | deployment act (§15.3) |
| `P-2` | database `amsdp_test` owned by a dedicated role `amsdp_test` — **not** the application's owner role | database act (§13.5) |
| `P-3` | `REVOKE CONNECT ON DATABASE amsdp FROM PUBLIC`, no grant to `amsdp_test`; likewise for `amsdp_demo` — the guard is a **privilege**, not a convention | database act (§13.5) |
| `P-4` | apply the full Alembic chain to `amsdp_test` | database act (§13.5) |
| `P-5` | `AMSDP_TEST_DATABASE_URL` in the host's gitignored `.env`; **never** in the repository, a report, a log or a commit | credential act (§15.3) |
| `P-6` | a smoke run proving the chain applies and the suite connects | test execution |

**The three-way guard:**

| Guard | Where | Mechanism | Failure mode |
|---|---|---|---|
| **G-1 — configuration** | `backend/tests/conftest.py`, before any fixture | the suite reads **only** `AMSDP_TEST_DATABASE_URL`; if unset, DB tests are **skipped with a loud reason** — no fallback, no default | loud skip, non-zero count reported |
| **G-2 — runtime preflight** | same file, session-scoped, before any write | `select current_database(), inet_server_port(), current_user`; abort if the name is in a hard-coded protected set (`amsdp`, `amsdp_demo`, `postgres`, `template1`) or does not end in `_test` | session abort, nothing created |
| **G-3 — database privilege** | PostgreSQL | `amsdp_test` has **no** CONNECT on `amsdp` or `amsdp_demo` (`P-3`) | connection refused by the server |

`G-3` is the only one that survives a human editing the wrong line at 2 a.m.; `G-2` is the only one that catches a
correctly privileged credential pointed at the wrong database; `G-1` is the only one that stops the suite from
quietly defaulting. **What the guard does not do:** it does not hide the tests. A skipped DB test appears as
`SKIPPED (no isolated test database)`.

### Q.2 Test matrix per package

| Pkg | Required tests (names indicative) |
|---|---|
| `WPA-2` | `test_org_admin_cannot_create_org`, `test_org_admin_can_create_own_branch`, `test_org_admin_cannot_manage_foreign_branch`, `test_patient_create_body_org_is_rejected`, `test_schedule_create_body_org_is_rejected`, `test_platform_principal_cannot_create_clinical` — **all must fail before `WPA-3`, pass after** |
| `WPA-3` | the above + `test_child_table_*` for the four tenant-inheriting tables (`MT-11`) + `test_identity_models_have_no_duplicate_classes` + `test_generic_assistant_role_no_longer_in_matrix` |
| `WPA-4` | membership CRUD; one-active-per-org uniqueness; last-`org_admin` over memberships; grant isolation between two memberships of one person; backfill reconciliation counts; **effective dating:** `test_scheduled_change_not_active_before_effective_instant`, `test_change_takes_effect_at_instant`, `test_history_queryable_at_a_past_date`, `test_overlapping_ranges_rejected`, `test_activation_closes_predecessor_before_promoting_successor`, **suspension, revocation and history (corrections A and D):** `test_suspension_blocks_next_request_without_altering_the_range`, `test_lift_restores_access_and_rebuilds_nothing`, `test_suspension_survives_successor_becoming_effective`, `test_suspension_does_not_free_the_managed_slot`, `test_cancel_restores_predecessor_planned_end_from_audit`, `test_cancel_keeps_superseded_by_id`, `test_revoke_sets_effective_to_now_and_revoked_at`, `test_natural_end_writes_no_audit_event`, `test_stale_active_label_still_fails_the_predicate`, `test_point_in_time_reconstruction_uses_suspension_windows`, `test_retroactive_revocation_is_excluded_from_reconstruction` |
| `WPA-5` | role downgrade effective next request; membership revocation effective next request; switching mints a token naming the chosen membership; switching to a non-membership is `404`; `auth/me` matches the matrix; `test_jti_revocation_refuses_next_request`, `test_revoked_session_other_device_unaffected`, `test_token_version_bump_invalidates_all_sessions`, `test_foreign_jti_is_404`, `test_session_row_required_for_jti`, `test_expired_session_requires_login` (`POB-24`) |
| `WPA-6` | platform token cannot call a tenant route and vice versa; `org.create` refused for `org_admin`; provisioning writes both audit trails; support grant expires and is tenant-visible; `test_no_literal_super_admin_in_code`, `test_amsdp_admin_alias_resolves`, `test_index_predicate_names_new_token`, `test_unknown_legacy_role_is_403` |
| `WPA-7` | valid/invalid registration; unverified cannot provision; expiry; replay (`410`); duplicate identity; throttle; weak password; non-development without a channel → `503`; `test_m6_allows_person_without_organisation`; **challenge namespace (correction B):** `test_staff_and_patient_challenges_do_not_collide_on_equal_identifiers`, `test_second_challenge_in_same_namespace_supersedes`, `test_challenge_owner_kind_must_match_the_populated_owner_column`; **mandatory mobile and SMS-first (`POB-27`):** `test_registration_without_mobile_is_rejected`, `test_no_email_activation_path_exists`, `test_unverified_email_confers_no_authentication`, `test_sms_unavailable_fails_closed_503`, `test_delivery_failure_is_not_verification`, `test_login_requires_a_consumed_sms_challenge`, `test_resend_is_sms_only`, `test_otp_is_never_logged_or_audited` |
| `WPA-8` | creator becomes first `org_admin`; creator never AMSDP Admin; failure mid-transaction leaves no organisation; **`test_same_key_same_payload_replays_original_result`, `test_same_key_different_payload_is_409`, `test_new_key_is_new_operation`, `test_replay_writes_no_second_audit_event`, `test_replay_reachable_after_success` (JR-03), `test_denial_is_audited_after_rollback` (JR-08)**, `test_second_managed_org_is_409`, `test_many_work_memberships_allowed`, `test_concurrent_provisioning_single_winner`, **idempotency contract (correction C):** `test_payload_key_order_does_not_change_the_hash`, `test_absent_and_defaulted_field_hash_identically`, `test_key_is_scoped_per_operation`, `test_successful_idempotency_row_is_never_deleted`, `test_replay_after_body_pruned_reports_body_pruned`, `test_pruned_replay_still_creates_nothing`, `test_organization_id_present_on_every_successful_row`, `test_unpruned_row_cannot_have_null_response_body` |
| `WPA-9` | branch/facility/staff administration inside the tenant; foreign branch `404`; `branch_admin` limits (E-2/E-3) |
| `WPA-14` | `test_receptionist_requires_branch`, `test_receptionist_optional` (an org with none is valid), `test_floor_assistant_requires_floor`, `test_floor_assistant_sees_only_own_floor_queues`, `test_doctor_assistant_requires_doctor`, `test_doctor_assistant_cannot_see_other_doctors_queue`, `test_operational_role_has_no_clinical_capability` (JR-16), `test_org_type_does_not_block_hierarchy`, `test_independent_chamber_valid_without_floor_or_room`, `test_assistant_data_mapping_is_reported` |
| `WPA-15` | `test_patient_login_refused_when_disabled`, `test_disable_keeps_patient_and_appointment_records`, `test_disable_does_not_rewrite_account_state`, `test_reenable_reuses_same_account_and_patient`, `test_patient_token_refused_on_staff_route`, `test_staff_token_refused_on_patient_route`, `test_patient_cannot_read_clinical`, `test_patient_booking_uses_account_tenant`, `test_verified_contact_required_before_activation`, `test_patient_identifier_kind_is_mobile_only`, `test_email_verification_never_activates_a_patient_account`, **lifecycle (correction A):** `test_account_exists_unlinked_after_registration`, `test_verification_alone_does_not_activate_an_unlinked_account`, `test_single_verified_match_links_and_activates`, `test_account_link_ambiguous_stays_pending`, `test_no_match_stays_pending_and_authenticates_nothing`, `test_ambiguous_match_creates_no_patient_record`, `test_staff_confirm_links_and_activates_in_one_transaction`, `test_staff_confirm_is_404_across_organisations`, `test_staff_confirm_refuses_patient_with_an_existing_account`, `test_staff_confirm_writes_audit_without_contact_values`, `test_active_row_cannot_exist_without_link` (database `CHECK`), `test_link_facts_cannot_be_half_written`, `test_pending_states_cannot_login_or_book` |
| `WPA-10` | mirror test; `auth/me`-driven navigation; no client-side authorisation decisions |
| `WPA-11` | the full isolation matrix (§Q.3) + `G-M2` reconciliation + overlap reconciliation |
| `WPA-12` | `test_guard_rejects_protected_database_name`, `test_guard_absent_url_skips_loudly`, `test_guard_accepts_test_database` |
| `WPA-13` | adapter contract tests with an in-memory fake; **no** test asserts on a real delivery |

### Q.3 The isolation matrix (every entity, allowed **and** denied)

Entities: organisations, branches, floors, rooms, doctors, staff/members, **membership assignments and membership
suspensions**, patients, patient accounts, schedules, appointments, queue entries, announcements/displays, reports,
audit trails. For each: read, create, update,
deactivate — as the owning tenant (allowed), as a foreign tenant (denied, `404`), as a branch- or floor-scoped user
outside its scope (denied, `404`), as a patient (own records only), as a platform operator (metadata only; denied
without a grant).

**Adversarial inputs:** organisation id in path, body and query; branch and floor id in path, body and query; a
membership id not belonging to the caller; a token from another tenant; a token whose `mem` was revoked; a token
whose membership is **scheduled** rather than in force; a token whose membership is **suspended**; a token with a
hand-edited `role`; a patient token on a staff route; a **`pending_verification` or `pending_patient_link` patient
account used as if it were `active`**; a staff link confirmation naming a patient record from **another
organisation**; a patient registration whose identifier is **identical to a staff identity's identifier** (the
challenge-namespace collision of §I.3); a second managed membership attempted while the incumbent is suspended; a
provisioning replay whose stored response body was pruned.

### Q.4 What will **not** be claimed

No test in this document has been executed. No suite was run against any database. Package reports will state
`AUTHORED` until the guard exists, then `TESTED` with the command, the database identity and the counts.

---

## §R — Future subscription readiness

**Payment and billing are not in this programme** and no payment code, table or screen is proposed. What is proposed
is only what the approved architecture justifies, and only where a column is needed *now* for attribution:

| Extension point | Needed now? | Decision |
|---|---|---|
| `organizations.created_by_user_id` | **Yes** — self-service provisioning must attribute the creator | add in `M-4` (`WPA-8`) |
| `organizations.provisioning_source` (`platform` \| `self_service` \| `seed`) | **Yes** — distinguishes the two provisioning paths and records provenance | add in `M-4` |
| `organizations.provisioned_at` | Yes — cheap, and needed for reconciliation | add in `M-4` |
| `organizations.patient_self_service_enabled` | **Yes** — an approved product setting (`POB-13`) | add in `M-13` (`WPA-15`) |
| Organisation `lifecycle_state` | **No** — `status` already exists; a second field needs a retirement plan for the first | deferred (§S) |
| Subscription row, plan, entitlement, usage counters | **No** — speculative; no approved plan vocabulary in code | defer entirely |
| Module keys / entitlement resolver | **No** — specified in the SaaS architecture set but not implemented; the fixed keys are the extension point | defer |
| `organizations.config` | exists; remains the home for tenant-level `token_numbering`, walk-in policy, announcements | do not overload it with billing **or** with authorisation inputs |

**The one architectural rule that keeps the future open:** every entitlement decision must read from data per
request (IAM P-6), never from a token. No claim in this design carries a plan, a module list or a quota — so adding
subscriptions later is additive and cannot invalidate an outstanding token. That rule is why the patient-self-service
flag is a **column read per request** rather than a claim (`§I.7.3`).

---

## §S — Deferred and out-of-scope items

Corrected in this revision. Three entries V1.1 carried are **no longer deferred** and one carried statement about
voice-pack configuration was **stale**; both are fixed here rather than quietly dropped.

| Item | Status | Why | Where it belongs |
|---|---|---|---|
| Payment, billing, plans, renewals, paid-plan enforcement | **DEFERRED** | not in this programme | a separate subscription programme |
| Clinical documentation, prescriptions, billing/receipts | **OUT OF SCOPE** | outside MVP | product scope |
| **Patient access to clinical records, diagnoses, prescriptions** | **DEFERRED — and now explicitly separated** | `POB-14` grants booking, not clinical access; clinical access needs separate PO approval and a separate design | a future clinical-portal decision |
| **Cross-organisation patient identity** (one patient login across tenants) | **DEFERRED** | patients are per-organisation records; a global patient identity needs a cross-tenant person model that does not exist (`Q-H`) | a future identity decision |
| MFA for platform operators | **DEFERRED** | needs a TOTP/SMS dependency; a production precondition, not an MVP one | IAM §13.2 |
| **Staged rename of the legacy role** (`R-1`…`R-3`) | **IN SCOPE — no longer deferred** | V1.1 listed it as deferred in §S while recording `D-7` as `APPROVED`; `POB-20` and `POB-25` settle it. It belongs to `WPA-6`, with `R-3` gated on evidence | §K.5 |
| Two-person tenant suspension/closure | **DEFERRED** | lifecycle design not in this programme | tenant spec |
| Account self-service password reset | **DEFERRED** | needs the same channel as verification | IAM §6.3 |
| **Email verification as an authentication or activation channel** | **WITHDRAWN — not deferred** | `POB-27` removes the path rather than postponing it: email is neither an alternative to the mandatory mobile nor a fallback (`§I.3.1` rule 3). Calling it *deferred* would imply it returns; it does not. Whether an email may still be stored — and verified for a **non-authentication** purpose — remains open as `Q-O` | §I.3.1, §I.3.2, §W.6 (`Q-O`) |
| Hard deletion of people or organisations | **DEFERRED** | append-only policy; retention rules undecided | governance |
| Manual merge of two verified identities | **DEFERRED** | two-person platform operation, not MVP | §G.8 |
| Recovering the "platform organisation" repair for `MT-01` records | **DEFERRED, read-only diagnostics first** | no repair is authorised; `B-7` | §X.3 |
| **Voice-pack configuration** | **NOT "untouched" — corrected** | `PO-05` was superseded **for MP-04 only** on 26 November 2026; the administration UI is implemented and reported, **not** PO-accepted; **MP-26 remains deferred**; **MP-47** (browser-based voice-pack upload) is a separate package with its own gates. This programme changes none of them | MP-04 / MP-26 / MP-47 records |
| Uttara branch retirement, the 21 legacy organisations | **DEFERRED** | separately scoped; no count or read is claimed here | a dedicated clean-up task |
| Legacy username renames (email/mobile-shaped usernames) | **DEFERRED** | needs its own data approval; §I.6 produces the report only | a data act |

**Nothing in this table expands MVP scope**, and the entries marked corrected are corrections of *earlier
documents*, not new decisions.

---

## §T — Protected files and owner work

**Untouched in this revision, and to remain untouched without explicit approval:**

| Path | State | Note |
|---|---|---|
| `frontend/components/AppShell.js` | **modified** in the working tree | the only file the programme needs to change (§H.4) |
| `frontend/components/ui/Alert.js` | modified | no programme need |
| `frontend/lib/auth.js` | modified | needed later (`WPA-10`, O-5) |
| `frontend/pages/_app.js`, `pages/index.js` | modified | no programme need |
| `frontend/pages/login.js`, `pages/public/*`, `components/public/*`, `lib/public/*`, `styles/public.css`, `tests/public-site.test.mjs` | **untracked owner work** | registration and patient screens are new files, deliberately *beside* these, not rewrites of them |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`, `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`, `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` | untracked | preserved byte-for-byte |
| `docs/architecture/..._V1.0.md`, `..._V1.1.md`, `..._V1.2.md`, `..._V1.3.md`, `..._V1.3.1.md`, `..._V1.3.2.md` | historical versions | **never** overwritten or moved; V1.3.3 is a new file, created from V1.3.2, and V1.3.2's own three companion documents are untouched |

**Approval requests that will be needed, each in its own package:**

1. `WPA-10` — modify `frontend/components/AppShell.js` (organisation badge + switcher) and `frontend/lib/auth.js`
   (capability payload). Impact: the shell is shared by all 25 pages; the change is additive and must keep the
   existing `active`/breadcrumb contract.
2. `WPA-10` — if `pages/login.js` must accept a **mobile** identifier and the SMS-OTP step (`POB-27`), that is
   owner-authored untracked work: the change would be a **diff against the owner's uncommitted file**, which will not be
   staged or rewritten without an explicit instruction.
3. `WPA-15` — patient-facing pages are new (`pages/self/*`), so no owner file is required; **if** the owner wants the
   patient entry point inside the existing public site, that becomes a diff against untracked owner work and needs
   the same explicit instruction.

No other protected file is required by the design.

## §U — Implementation work packages

### U.1 Numbering, and a declared collision

The brief labels packages **`WP-0`…`WP-10`**; the predecessor audit already registered **`WP-1`…`WP-9`** with
different meanings. Reusing those identifiers would make the register ambiguous, so this programme uses
**`WPA-0`…`WPA-15`** (`WPA` = *Work Package, Access programme*).

| Brief label | This programme | Predecessor label with the same subject |
|---|---|---|
| `WP-0` | **`WPA-0`** (this document) | — |
| `WP-1` RBAC foundation | `WPA-3` + `WPA-4` | `WP-1`…`WP-3` |
| `WP-2` multi-membership | **`WPA-4`** | `WP-8` |
| `WP-3` session freshness | **`WPA-5`** | `WP-6` |
| `WP-4` platform provisioning | **`WPA-6`** | `WP-4` |
| `WP-5` public registration | **`WPA-7`** | — |
| `WP-6` free self-service creation | **`WPA-8`** | `WP-5` (partially) |
| `WP-7` org/branch administration | **`WPA-9`** (+ `WPA-14` for structure and roles) | — |
| `WP-8` frontend context | **`WPA-10`** | `WP-5` (client support) |
| `WP-9` platform support/audit | **`WPA-6`** + `WPA-11` | `WP-9`, `WP-4` |
| `WP-10` security verification | **`WPA-11`** | `WP-7`, `WP-9` |
| — | **`WPA-1`**, **`WPA-2`** | `WP-1`, `WP-2` |
| — | **`WPA-12`** (test harness), **`WPA-13`** (SMS provider module) | — (Revision-2 additions) |
| — | **`WPA-14`** (organisation structure and operational role model), **`WPA-15`** (patient accounts and self-service) | — (**Revision-3 additions**: `POB-02`, `POB-05`…`POB-08`, `POB-10`; `POB-13`…`POB-15`) |

`WPA-12`…`WPA-15` take the next free numbers so the register stays unambiguous. **No identifier is reused for a new
meaning.**

### U.2 Packages, scope and dependencies

**Table A — the identity, membership and session spine.**

| Pkg | Name | Gate | Scope | Depends on | Blocked by |
|---|---|---|---|---|---|
| **`WPA-0`** | Assessment, rulings and this revision | **done** (Revisions 1–5) | verify `MT-01`…`MT-12`; design; sequence; record rulings; register blockers and open matters | — | — |
| **`WPA-1`** | Route inventory | **next, only after the PO approves this revision** | the handler-level **172-route** table; every route classified into one of the three tenant shapes; **no code** | `WPA-0` | **PO approval of this architecture** |
| **`WPA-12`** | Test-database harness and three-way guard | — | `G-1`/`G-2`/`G-3` of §Q.1 in `backend/tests/conftest.py`; the guard's own tests; `P-1`…`P-6` only as far as separately approved | `WPA-1` | **owner approval of `P-1`…`P-5`** |
| **`WPA-2`** | Failing tests | — | the §Q.2 tests that must fail today; no production code | `WPA-1` | execution needs `WPA-12`; authoring does not |
| **`WPA-3`** | Role model and tenant-explicit clinical writes | — | remove `org.create` (`D-1`); refuse platform clinical creation (`D-2`); make `ScheduleCreate`/`PatientCreate` honest; `MT-09` hygiene; patient-create audit; `MT-11` tests; matrix groundwork for the split roles | `WPA-2` | — |
| **`WPA-4`** | Membership model and effective dating | — | `M-1`, `M-2`, `M-9`, `M-10`, **`M-10a`**; `organization_memberships` with ranges; **`membership_suspensions` and its reversible suspend/lift control (§G.5.2)**; grant and assignment org filtering; membership endpoints; scheduling, activation and history queries; backfill | `WPA-3` | **backfill approval** (`§N.4`, `B-5`) |
| **`WPA-5`** | Session freshness, `ver`+`jti`, switching | — | `M-3a` (`token_version`), `M-8` (`staff_sessions`); `mem`/`ver`/`jti`/`scope`; per-request membership resolution; session list and revoke; `POST /auth/session/organization`; `GET /auth/me` | `WPA-4` | — |

**Table B — onboarding, platform, structure, patient plane and verification.**

| Pkg | Name | Scope | Depends on | Blocked by |
|---|---|---|---|---|
| **`WPA-7`** | Registration, verification, identifier login — **and `M-6`** | **`M-6` first, then `M-3b`**; challenge mechanism behind the `SmsDeliveryPort` adapter; **the namespace-keyed live-challenge index `(owner_kind, owner, purpose)`**; **verified mobile as the only login identifier (`POB-27`), username compatibility for existing accounts, email retained as contact data that authenticates nothing**; mobile mandatory at registration; login-ambiguity report; throttles. It delivers the **staff** completion path; the **patient** completion path and `resolve_patient_link` belong to `WPA-15`, which is what consumes the polymorphic table `WPA-7` creates | `WPA-5` | `M-6` needs `WPA-5` complete; `VERIFIED` needs `WPA-13`; end-to-end needs `B-2` |
| **`WPA-8`** | Self-service provisioning, idempotency and the one-organisation rule | `M-4`, `M-14`; the atomic transaction of §J.2 with its lock, idempotency lookup and denial-audit path; **§J.3.1 canonicalisation before hashing**, **§J.3.2 the `(person, operation, key)` scope**, **§J.3.3 no-delete retention**; `409` mapping for `M-9`; duplicate/abuse policy; platform audit | `WPA-7` | — |
| **`WPA-6`** | Platform plane and the **AMSDP Admin** rename | `M-5`; `platform_users`; platform login and `scope`; named platform capabilities; `org.create` platform-only; disabled-tenant gate; rename `R-1`→`R-3` with **`M-9a`** | `WPA-5` | **`R-2` data-move approval** (`B-6`); `R-3` needs evidence (`POB-25`) |
| **`WPA-9`** | Organisation and branch administration surfaces | membership endpoint wiring; branch/facility/staff boundaries; `E-2`/`E-3` tests; facility administration scoping | `WPA-8` | — |
| **`WPA-14`** | Organisation structure and operational role model | `M-11`, `M-12`; `floor_assistant`/`doctor_assistant` in the matrix and `ROLE_HIERARCHY`; receptionist optionality and branch requirement; per-type hierarchy policy and setup checklists; scheduled-change UI hooks | `WPA-9`, `WPA-4` | **`M-12` data-mapping approval** (`B-9`) |
| **`WPA-15`** | Patient accounts and self-service | `M-13`; `patient_accounts` in its **five states** (§I.7.6); the **patient completion branch** of the challenge (§I.3) and **`resolve_patient_link`**; the **staff link-confirmation endpoint** with its authorisation and audit; `require_patient` applying the **full activation predicate**; booking and discovery routes; the organisation setting and its preconditions; re-enable and duplicate prevention; patient sessions | `WPA-8`, `WPA-13` | **the SMS provider module `WPA-13`** (`B-2`, §I.3.2) for the `VERIFIED` state; **`Q-N`** for the *no-match* onboarding branch only; **`Q-P`** for accounts already in existence without a mobile |
| **`WPA-10`** | Frontend context and onboarding | `O-1`…`O-12`; "AMSDP Admin" label wherever the old name appeared | `WPA-9`, `WPA-14` | **`AppShell.js` approval** (`B-3`) |
| **`WPA-11`** | Security and regression verification | full isolation matrix; adversarial suite; support-grant completion; `G-M2` and overlap reconciliation queries; browser checks | `WPA-10`, `WPA-15` | test database (`B-1`); deployment authority |
| **`WPA-13`** | **SMS provider module** (the delivery port, not a channel choice) | `SmsDeliveryPort` and its outcome enum per §I.3.2; the provider adapter(s) for whichever provider `Q-A` selects; the startup self-check; the in-memory fake used by `WPA-7`/`WPA-15` tests; masked-destination attempt/failure recording — **no OTP secret is ever stored or logged**. An SMTP adapter is **not** part of this package: email is contact data only under `POB-27` (`Q-O`) | `WPA-7`'s interface | **provider selection and credential approval** (`B-2`, `Q-A`); **the whole SMS-first identity programme cannot reach release without this package** (§I.3.1) |

**Sequencing rules.** `WPA-1` produces **no** production code, and nothing begins before the Product Owner approves
this revision. `WPA-3` is the first package that changes behaviour. `WPA-12` sits between `WPA-1` and `WPA-2`
because a test that cannot be executed is a document, and because the guard must exist **before** the first
database-backed test is pointed anywhere. `WPA-4`'s backfill is the one irreversible-in-practice step (`§N.4`);
`WPA-6`'s `R-2` and `WPA-14`'s `M-12` are the two data moves the rulings cannot avoid.

**Note on the `Blocked by` column** (the joint review's JR-05 point, retained because it is a fair one): the column
states **authorisation to implement**, not eligibility for acceptance. Where a package's acceptance depends on an
open matter (`Q-D` for `WPA-6`, `Q-C` for `WPA-14`, `Q-G` for `WPA-7`'s scope), the matter is named in §W.6 rather
than repeated in every row.

### U.3 Rollback per package (summary; detail in §X)

| Pkg | Rollback |
|---|---|
| `WPA-3` | `git revert` the commit; no schema change → no data implication |
| `WPA-4` | revert the code; the membership table and `M-10` columns stay **inert**; drop them only if no membership has served traffic; `M-2` (backfill) is **not** automatically reversed and deleting its rows is a separate approved act |
| `WPA-5` | revert code; `token_version` and `staff_sessions` stay inert. Tokens already carrying `ver`/`jti` remain valid because the reverted code ignores the extra claims — deliberate, so a rollback never forces a mass re-login during an incident |
| `WPA-7` | revert code; challenge table stays inert; `M-6`'s nullable column stays (it is a relaxation, harmless to old code); accounts created remain but cannot provision |
| `WPA-8` | revert code; `M-4` columns stay nullable and unfilled for new rows; the idempotency table stays inert; `M-9` keeps protecting the rule |
| `WPA-6` | revert code; platform tables stay inert. **Rename:** `R-3` reverts by restoring the alias; `R-2` reverses by the inverse `UPDATE` under the same approval discipline; `M-9a` reverses by recreating the old predicate. **A rename rollback and a rename forward-move must never be mixed in one commit** |
| `WPA-14` | revert code and the matrix; `M-11` columns stay nullable and unread; **`M-12` is a data act with no automatic reverse** — a second approved mapping restores the prior values |
| `WPA-15` | revert code; set the organisation flag to `false` (a business act, audited); `patient_accounts` rows and the table stay, inert, so no patient data is lost |
| `WPA-10` | revert the frontend commit; the shell returns to the raw-id badge |
| `WPA-12` / `WPA-13` | revert the commit; no data, no schema; the guard's absence is then loudly reported again |

No rollback deletes business data, and **no rollback restores a database**.

---

## §V — Acceptance criteria

Measurable, per package. "Accepted" is the Product Owner's word alone; this document only proposes the test.

| Pkg | Acceptance criteria |
|---|---|
| `WPA-1` | The **172-route** table is reviewed and complete; every route is classified into one of the three tenant shapes; no route accepts a tenant from the body without the classification saying so |
| `WPA-12` | The three guards exist and are exercised: a protected database name is refused (`G-2`), an absent `AMSDP_TEST_DATABASE_URL` produces a loud skip and no fallback (`G-1`), and the test role cannot connect to `amsdp`/`amsdp_demo` (`G-3`) |
| `WPA-2` | The named tests exist, **fail**, and the failure output is recorded; tests that cannot run without a database are reported as `SKIPPED (no isolated test database)`, never as passing |
| `WPA-3` | `org_admin` receives `403` from `POST /api/v1/orgs`; a platform principal making a clinical create is **refused** and the refusal names the support mechanism (`D-2`); `ScheduleCreate`/`PatientCreate` no longer accept a tenant they ignore; patient creation writes an audit event; all `WPA-2` tests pass; `permissions-mirror.test.mjs` passes |
| `WPA-4` | Exactly one membership per existing staff row after backfill, reconciled with **zero** discrepancies; a person with two memberships sees two different roles; a grant held in organisation A never answers in organisation B; last-`org_admin` holds over memberships; **a scheduled change grants nothing before its instant, takes effect at its instant, and remains queryable for a past date**; overlapping ranges are refused; **a suspension blocks the next request without altering the assignment range and is lifted with no range rebuilt**; **a suspension does not free the managed slot**; **cancelling a scheduled change restores the predecessor's planned end and retains `superseded_by_id`**; **a natural end writes no audit event, while a revocation does**; **a deliberately stale `status='active'` label still fails the predicate** |
| `WPA-5` | A role downgrade is effective on the next request; a revoked membership is effective on the next request; a switch to a non-membership is `404`; a switch to a **scheduled** membership is `404`; `auth/me` equals `check()` for the active membership; a revoked `jti` is refused next request while the same user's other session still works; `token_version` bump invalidates every session; an expired session requires a fresh login (`POB-24`); no route accepts a tenant from the body |
| `WPA-7` | Registration → verification → login works end to end **with the SMS provider module (`WPA-13`) implemented, configured and tested**; without it, verification is refused (`503`) and provisioning is blocked; **a registration submitted with no mobile number is refused, and no request, flag or fixture substitutes an email for it**; replay returns `410`; duplicate identity refused; enumeration yields an identical response; every identifier resolves deterministically by §I.6's shape rules; the migration-ambiguity report is produced and its count recorded; **a person with no organisation can exist (`M-6`)**; **a staff identity and a patient account sharing the same identifier value can each hold a live challenge simultaneously** — the uniqueness namespace is `(owner_kind, owner, purpose)`, and a second challenge in the *same* namespace supersedes the first |
| `WPA-8` | The creator is the first (and only) `org_admin`; the creator is never AMSDP Admin; a forced mid-transaction failure leaves **no** organisation; **a replay with the same key and payload returns the original result and writes no second audit event**; the same key with a different payload is `409`; a new key creates a new organisation; a second managed organisation is `409 POLICY_ONE_MANAGED_ORG` **and the refusal is audited**; unlimited work memberships remain possible; two concurrent submissions produce exactly one organisation; **a retry whose payload differs only in key order or defaulted-field omission replays rather than conflicts**; **the same key under a different operation is a different key**; **no code path deletes an idempotency row, and a replay of a body-pruned row returns the stored status with `body_pruned: true` and still creates nothing**; **`response_body` may be `NULL` only on a row whose `body_pruned_at` is set, and an un-pruned row with a null body is refused by the database** |
| `WPA-6` | A platform token cannot call a tenant route and a tenant token cannot call a platform route; `POST /api/v1/orgs` succeeds only with a platform capability; provisioning writes `platform_audit_events`; a disabled tenant is refused **after** the tenant check; no Python/JS file contains the literal legacy role away from the compatibility alias; `pg_indexes` shows `M-9a`'s predicate naming `amsdp_admin`; **`R-3` is executed only with the evidence `POB-25` requires, and its absence is an accepted outcome** |
| `WPA-14` | `floor_assistant` and `doctor_assistant` exist as distinct roles with distinct scopes; a floor assistant cannot act on another floor and a doctor assistant cannot see another doctor's queue (`404`); **no assisting role holds a clinical capability** (negative test); a receptionist membership without a branch is refused, and an organisation with **no** receptionist is valid; an independent chamber is valid with no floor and no room; a clinic may still configure floors; the legacy `assistant` mapping is reported with counts before the data act, and the act records its before/after |
| `WPA-15` | With the setting **off**, patient login is refused and staff workflows are unaffected; with it **on** and the SMS provider module (`WPA-13`) configured, a patient whose **mobile** is verified can discover doctors, branches, floors/rooms and slots and book **own** appointments; disabling self-service keeps every patient record, appointment, audit row and **account state**; re-enabling reuses the same account and patient record; a patient token is refused on every staff route and a staff token on every patient route; no patient route reads clinical data; a token for an organisation whose flag is off is refused on the next request; **the five states of §I.7.6 are the only states** (`ck_patient_status`); **no `patient_accounts` row can be `active` with `contact_verified_at` NULL, with `patient_id` NULL, or with `patient_link_confirmed_at` NULL** (`ck_patient_active_requires_link`); **a verified contact with no match or several matches leaves the account `pending_patient_link` and it authenticates nothing**; **an ambiguous match never auto-links and never creates a patient record**; **staff confirmation links and activates in one transaction, is audited with actor/account/patient/resolution kind and no contact value, refuses a patient record that already owns an account, and is `404` across organisations**; `pending_verification` and `pending_patient_link` accounts cannot log in or book |
| `WPA-9` | Branch/facility/staff administration works inside the tenant and is `404` outside it; `branch_admin` cannot create staff or branches (`E-2`/`E-3`) |
| `WPA-10` | The active organisation is shown **by name**; the switcher lists exactly the server's permitted memberships; every page still works for a single-membership user; all 25 existing pages render; no user-facing label reads "super admin" |
| `WPA-11` | The §Q.3 matrix passes for every entity, allowed and denied, **including the scheduled-membership and patient-token adversarial inputs**; no regression in appointments, queue, schedules or announcements; results reported with the command and the database identity |
| `WPA-13` | The **SMS provider module** implements `SmsDeliveryPort` and nothing else — it cannot mint, store, compare or consume a code, and touches no identity table (§I.3.2 part 1); it is selected by configuration and **fails startup** when a non-dev/test environment has no working channel; an unsendable verification returns a `CR-…` code, never a silent success; `accepted` is never reported as delivered and neither is reported as verified; the fake adapter refuses to load outside `test` |

---

## §W — Decisions, blockers, risks and open matters

### W.1 The approved baseline, and where each decision lands

All 26 consolidated decisions are treated as **requirements**, not proposals. The full matrix — with a
fully-reflected verdict and any residual gap for each — is in
`docs/architecture/AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`; the four
corrections of Revision 4 are reconciled decision-by-decision in
`docs/architecture/AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`; and the three
consistency corrections of Revision 5 are reconciled, element by element, in
`docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md`; and the contact-verification
wording correction of Revision 6 is reconciled, statement by statement, in
`docs/architecture/AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md`; and `POB-27`, the mandatory-mobile
and SMS-first instruction of Revision 7, is reconciled in
`docs/architecture/AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md`, alongside
`docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` Part C. The earlier
matrices also record which `POB` decisions an earlier wording had put at risk and how each was satisfied. This is the map.

| Decision | Subject | Reflected in |
|---|---|---|
| `POB-01` | Four organisation types | §G.1 |
| `POB-02` | Organisation → branch → floor → room, optional per type | §G.1, §C.7, §F.4 |
| `POB-03` | Organisation Admin: organisation-wide, no platform or clinical reach | §F.2, §F.4, §L.1 |
| `POB-04` | Branch/Facility Admin: assigned branch only | §F.2, §F.4, §G.7 |
| `POB-05` | Receptionist optional, branch-scoped, reassignable, history kept | §F.2, §F.4, `G-I8`, §G.7, §L.1 |
| `POB-06` | Floor Assistant: branch + floor, floor queues | §F.2, §F.3, §G.7, T-21 |
| `POB-07` | Doctor Assistant: assigned doctor + branch + floor | §F.2, §F.3, §G.7 |
| `POB-08` | Distinct assistant roles; operational ≠ clinical | §F.3, `F-I5`, §G.7, §V |
| `POB-09` | One active operational role per person per organisation | `G-I1`, `F-I6`, §J.6 |
| `POB-10` | Effective-dated changes; no early activation | §G.5, `F-I9`, `M-10`, T-22 |
| `POB-11` | Multiple staff per role | `G-I10` |
| `POB-12` | Assignment records and retained history | §G.5, §G.2 |
| `POB-13` | Configurable patient accounts and self-service; disable ≠ erase | §I.7.1–§I.7.3, §F.1, §R |
| `POB-14` | Patient privacy boundary — no clinical access | §F.3.1, §I.7, `TP-6`, T-24 |
| `POB-15` | Provider-independent verification; **the verified mobile is the gate** — ~~mobile preferred, email MVP~~ (that clause is **superseded by `POB-27`**, §I.3.1); staff-assisted flows unblocked | §I.3, §I.3.1, §I.3.2, §I.5, §I.7.1, §J.5 |
| `POB-16` | Cross-organisation work; per-tenant permissions; no carry-over | §G.4, §G.8, `F-I7`, §G.10 |
| `POB-17` | Provisioning idempotency, replay, `409` on payload change, exactly-once effects | §J.2, §J.3, `M-14`, T-23 |
| `POB-18` | Scoped roles: a name alone grants nothing | §F.4, §F.2 rule 3, `F-I4` |
| `POB-19` | Platform/tenant separation | §F.1, §F.6, §K.1, §L.2, `D-1`/`D-3` |
| `POB-20` | `ROLE_AMSDP_ADMIN` / `amsdp_admin` / **AMSDP Admin**; separate namespaces | §F.2, §H.6, §K.5 |
| `POB-21` | `branch_admin` is not a managed-organisation role | §G.6 |
| `POB-22` | Tenant username globally unique | §I.6, §H.6 |
| `POB-23` | ~~Mobile optional; email is the MVP alternative~~ — **SUPERSEDED by `POB-27` on 2026-12-11**: the mobile is mandatory and the email is not an authentication channel. The decision is preserved as history and implemented nowhere | §I.2, §I.3.1, §I.6 |
| **`POB-27`** | **Mandatory mobile for every account; SMS OTP for signup and at sign-in; no email fallback; provider module deferred but a release dependency** | §A.2d, §I.3.1, §I.3.2, §I.5, §I.6, §I.7, §I.8, §S, §V (`B-2`), §W.5 (`W-3`), §W.6 (`Q-A`…`Q-S`) |
| `POB-24` | Re-login on expiry in MVP; freshness and revocation kept | §H.5 |
| `POB-25` | Alias removal only after one full token lifetime **with evidence** | §H.6, §K.5 |
| `POB-26` | BMDC for doctors; no general staff proofing | §G.8, §I.8 |

**Nothing in this table is narrowed, weakened or expanded.** Where an earlier architecture statement pointed the
other way, the statement was corrected and the correction is recorded in the change log.

### W.2 The eight architecture rulings, and the eight sub-decisions now resolved

The `D-1`…`D-8` rulings the Product Owner issued on 2026-12-09 remain in force as **technical** rulings, and the
baseline's own caveat is preserved: **they are not a record of approval of Architecture V1.1** (baseline §3.2) — and
approving this V1.3.3 is a separate act again. `D-5`'s second half (which identifier authenticates) is additionally
qualified by `POB-27` and is restated in the table below; the ruling itself is not reopened.

| Ruling | Requirement | Where | Related `POB` |
|---|---|---|---|
| `D-1` | remove `org.create` from `org_admin`; `POST /api/v1/orgs` becomes platform-only | §F.3, §J.1, E-1 | `POB-19` |
| `D-2` | refuse platform clinical creation; support only through an authorised mechanism | §K.1, §K.4, `F-I3` | `POB-03` |
| `D-3` | separate platform identity plane (`platform_users`, `scope`, separate secret) | §F.1, §G.9, `M-5` | `POB-19`, `POB-20` |
| `D-4` | `staff_users.organization_id` becomes nullable, **last** | §G.3, `M-6`, §N.3 | `POB-16` |
| `D-5` | verified **mobile** becomes *the* login identifier, and the SMS OTP is required at sign-in; the username keeps working; **email confers no authentication** (`POB-27`, §I.6) | §I.6, `M-3b` | `POB-22`, `POB-23` → **`POB-27`** |
| `D-6` | `ver` + `jti` | §H.5, `M-3a`, `M-8` | `POB-24` |
| `D-7` | rename to AMSDP Admin in three reversible stages | §K.5, `M-9a` | `POB-20`, `POB-25` |
| `D-8` | one managed organisation, many work memberships, database-enforced | §G.6, `M-9` | `POB-09`, `POB-21` |

**The eight sub-decisions are now answered by the baseline, and this table is the record of that:**

| ID | Question V1.1 left open | Answer now in force | Provenance |
|---|---|---|---|
| `D-8.1` | Does `branch_admin` count as a managed-organisation role? | **No** — the rule covers `org_admin` and `amsdp_admin` only | `POB-21` |
| `D-8.2` | Which identity artefact upgrades doctor proofing? | **BMDC number for doctors**; nothing general in the MVP | `POB-26` |
| `D-5.1` | Is `staff_users.username` global or per organisation? | **Global** in this programme | `POB-22` |
| `D-5.2` | Is mobile required or optional? | **`POB-23` answered "optional, email is the MVP alternative" — that answer is WITHDRAWN.** `POB-27` (2026-12-11) makes the mobile **mandatory for every account**, the SMS OTP **required at sign-up and at sign-in**, and the email **not an authentication channel at all**. See §I.3.1 for the four separate facts this leaves, and `Q-P` (§W.6) for accounts that exist today without a number | **`POB-27`** (supersedes `POB-23`) |
| `D-6.1` | Re-login on expiry, or rotating refresh tokens? | **Re-login** in the MVP, with freshness and per-session revocation | `POB-24` |
| `D-7.1` | Exact constant, token and label | **`ROLE_AMSDP_ADMIN` / `amsdp_admin` / `AMSDP Admin`** | `POB-20` |
| `D-7.2` | When is the legacy alias removed? | **After one full maximum token lifetime, with evidence** | `POB-25` |
| `I-2` | Separate platform and tenant username namespaces? | **Yes** — separate table, separate uniqueness | `POB-20` |

**One sub-decision was mislabelled in V1.1 and is corrected here.** V1.1 used `D-7.2` for **two** different things:
the alias-removal timing (its §W.1) and a proposed post-rename capability set (its §K.5). The baseline's `D-7.2` is
the **timing** (`POB-25`), so the capability question is **not** answered by the baseline and is carried as open
`Q-D` (§W.6) rather than silently decided.

**`B-8` — "eight open sub-decisions" — is therefore closed.** The blocker register keeps the identifier for
traceability and marks it `CLOSED` (§W.4).

### W.3 ADR-SAAS-014 and the IAM specification — reconciled, not rewritten

`ADR-SAAS-014` (`OWNER-APPROVED`) replaced the one-organisation-per-identity model with **multi-membership**. This
revision does not reopen it; it reconciles the rulings with it and states where it adds something the ADR does not.

| # | What the ADR says | What this revision does | Verdict |
|---|---|---|---|
| 1 | One human identity (`staff_users`) is **global**; it no longer carries the tenant as its identity | `M-1`/`M-2` move the role to `organization_memberships` (§G.2, §G.10) | **consistent** |
| 2 | A token names exactly one active organisation and one membership; the role is the membership's, never a union | `mem` claim, per-request resolution, `check()` from the membership (§H.1–§H.3) | **consistent** |
| 3 | Switching organisation is an authorised act that mints a fresh token | `POST /auth/session/organization`; a non-membership is `404` | **consistent** |
| 4 | `organization_id` remains the **only** tenant key; a join adds no second tenant column | membership carries `organization_id`; no business table gains one (§G.2) | **consistent** |
| 5 | The physical shape and cutover of `staff_users.organization_id` are engineering's to sequence | `D-4` makes it nullable and keeps it as a **non-authoritative compatibility column** with a stated retirement step (§G.3) | **narrower than the ADR's intent** — recorded, not presented as completion |
| 6 | A person may hold **many** memberships | `D-8` adds at most **one managed** membership (`org_admin`, `amsdp_admin`), per `POB-21`; work memberships stay unlimited (§G.6) | **an added constraint the ADR does not state** — amendment proposed below |
| 7 | Removal of the legacy role name is conditional on a **tested** replacement | `D-7` / `POB-25` stage it with gates and require evidence before `R-3` (§K.5) | **consistent** — the condition is honoured |
| 8 | As-built, the platform capabilities are held by the tenant role `super_admin` | `D-3` moves `platform.*` out of the tenant matrix; `amsdp_admin` keeps **no** platform capability, and both changes land in the same package (`WPA-6`) or the renamed role keeps its platform powers | **a deliberate change to an approved document's as-built state** |

**Two revision notes are proposed for the IAM specification, and this document applies neither.** They are written so
the Product Owner can accept, reject or reword them; no agent should edit an `OWNER-APPROVED` document.

> **Revision note A (proposed), for IAM §8.1.** `staff_users.organization_id` is retained as a **nullable,
> non-authoritative** compatibility column during transition (§G.3); its removal is a later step, not part of the
> membership migration. A person may hold at most **one managed membership** (`org_admin`, `amsdp_admin`) across all
> organisations at any instant, enforced by the partial unique index `uq_membership_one_managed_org` (§G.6); **work
> memberships are unlimited** and a clinician may still belong to many institutions.

> **Revision note B (proposed), for IAM §3.1 and §8.1.** A **patient self-service account** is a principal of its
> own domain (`patient_accounts`, scope `patient`, capabilities `self.*`). It holds no tenant membership, no staff
> role and no clinical capability. §3.1's statement that a patient is not a principal continues to govern the
> **staff plane** unchanged; `POB-13` and `POB-14` govern the patient plane, and the two are reconciled in
> `..._Architecture_V1.3.md` §I.7.4.

**Why revision notes and not rewrites.** An `OWNER-APPROVED` record is append-only in spirit: rewriting it destroys
the trail that makes the decision auditable. A dated note leaves both the original ruling and the change visible.

### W.4 Technical blockers (`B-1`…`B-9`)

| ID | Blocker | Blocks | Design in place | Resolution requires | Status |
|---|---|---|---|---|---|
| `B-1` | **No isolated test database.** `amsdp`/`amsdp_demo` are forbidden as test targets | every database-backed test's *execution* | §Q.1, `WPA-12` | owner approval of `P-1`…`P-5` | **OPEN** |
| `B-2` | **No SMS provider module exists.** `POB-27` makes the SMS OTP mandatory at sign-up **and** at sign-in, so the delivery port (`SmsDeliveryPort`, §I.3.2) is a **release dependency of the whole identity programme**, not an optional enhancement; the *channel* is decided (SMS only), the *provider* is not (`Q-A`), and no vendor code is written under the deferral. Email is **not** a fallback: an SMTP relay cannot satisfy this blocker | every `VERIFIED` state, every sign-up, **every sign-in** (`WPA-7`, `WPA-15`) | §I.3.1, §I.3.2, §I.5, `WPA-13` | provider selection and approved credentials + sender ID (`Q-A`), then the `WPA-13` package | **OPEN** |
| `B-3` | **`AppShell.js` is owner work in flight** | `WPA-10` | §H.4, §T | explicit approval to modify it | **OPEN** |
| `B-4` | **`pages/login.js` is owner-authored and untracked** | the **mobile + SMS-OTP** login form (`POB-27`, §I.6) | §I.6, §T | explicit approval to diff and edit the owner's file | **OPEN** |
| `B-5` | **The membership backfill (`M-2`) has no approval and is one-way in practice** | `WPA-4`'s completion | §N.4's reconciliation query | backfill approval, with the reconciliation gate | **OPEN** |
| `B-6` | **The `R-2` role-value move is a data act** | `WPA-6`'s rename completion | §K.5 | its own approval, under `.clinerules` §15.3 | **OPEN** |
| `B-7` | **`MT-01`'s record-recovery question needs a live read**; it cannot be answered statically | closing `MT-01` fully | the predecessor's read-only diagnostics | approval to run a **read-only** query and record the output | **OPEN** |
| `B-8` | **Eight open sub-decisions** (`D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `D-8.1`, `D-8.2`, `I-2`) | the package each one gated | §W.2's resolution table | **all eight answered by the baseline** | **CLOSED** |
| `B-9` | **The legacy `assistant` rows need an approved mapping** to `floor_assistant` or `doctor_assistant` | `M-12`, and therefore `WPA-14`'s completion | §G.7, §N.2, §N.5 | a reviewed mapping table and a data-act approval | **OPEN** |

**`B-8` is closed and `B-9` replaces the part of it that was real.** `B-9` is not a policy question — the roles are
settled by `POB-06`…`POB-08` — but a **data** question: which existing `assistant` row becomes which role, and on
what evidence. It cannot be answered by reading the code, and it changes authority, so it needs its own approval
exactly as `R-2` does.

### W.5 Risks, stated plainly

| # | Item | Assessment |
|---|---|---|
| W-1 | **`MT-01`'s record-recovery question cannot be answered statically** | The predecessor's read-only diagnostics remain the right first step; no repair is authorised (`B-7`) |
| W-2 | **No test database exists** (`B-1`) | Every DB-backed acceptance criterion is unexecutable until one is authorised. The largest risk to *evidence*, not to *security* |
| W-3 | **No SMS provider module exists** (`B-2`) | Under `POB-27` there is **no alternative channel**: without the provider, nobody can complete sign-up and nobody can sign in. Registration and patient self-service cannot be activated at all, and the application must **refuse** rather than fall back (`503 CHANNEL_NOT_CONFIGURED`, §I.3.2). This is now a *release* risk, not a *verification* gap (`§I.3.1`, `§I.7.3`) |
| W-4 | **`AppShell.js` is owner work in flight** (`B-3`) | `WPA-10` cannot proceed without explicit approval; a diff against uncommitted owner work is the riskiest change in the programme |
| W-5 | **The membership migration is effectively one-way once traffic depends on it** | Hence the backfill approval and reconciliation gate (`§N.4`) |
| W-6 | **`is_super_admin` is derived from the token role** (`auth.py:301–309`) | Any `PERMISSIONS` edit changes who counts as a platform administrator; matrix edits and the platform plane must land together (`WPA-6`) |
| W-7 | **Two `PLATFORM_ROLES` definitions exist** (`common/permissions.py:183`, `organization/voice_pack_policy.py:67`) | `WPA-6` unifies them; until then a reader may believe the wrong one |
| W-8 | **`RK-3` — the managed-organisation rule is per *verified identity*, not per human** (§G.8) | A determined person with two fully verified identifiers can hold two managed organisations. Disclosed, not hidden; no claim of unforgeability |
| W-9 | **Effective dating is enforced by lock + check, not yet by a database constraint** (§G.5.1, `Q-F`) | A future writer that ignores the lock and the overlap check could create overlapping ranges; `WPA-11`'s reconciliation query would detect it, but detection is not prevention |
| W-10 | **Two data acts sit inside `WPA-6` and `WPA-14`** (`R-2`, `M-12`) | Each needs its own approval; neither can be folded into a deployment (`§15.3`) |
| W-11 | **The 21 legacy organisations and a stray Uttara branch are recorded but unverified** | Deferred; this report neither counts nor touches them |
| W-12 | **The programme cannot be delivered in one release** | Most of the sixteen packages change behaviour; a single deployment would be unreviewable and unsafe. Every gate is deliberate |
| W-13 | **The rename touches a role value in data, in seeds and in the interface** | ~175 occurrences in five classes (inherited count, `§K.5`). Two of the three stages change data or an index predicate, which is why `M-9a` creates the new index **before** dropping the old |

### W.6 Open matters — what is still unresolved, and what would close it

**Nothing in this register blocks the Product Owner's review of this document.** Each row states what it blocks, so a
reader can approve the architecture while knowing exactly which package it gates. Where a matter is deliberately
outside this document's scope, it says so.

| ID | The exact question | Why it is still open | Affected component / package | What it blocks | What closes it |
|---|---|---|---|---|---|
| `Q-A` | **Which SMS provider is used** — vendor, credentials, sender ID/alpha name, coverage and throughput for Bangladesh numbers? | No provider module exists anywhere in the repository; `POB-27` fixes the **channel** (SMS only, mandatory) and defers the provider, and `POB-15`/`POB-27` leave vendor selection open. Nothing in the code, the environment files or the earlier documents names a vendor, so none is invented here | `WPA-13`, `WPA-7`, `WPA-15` (all delivery) | **every** `VERIFIED` state, sign-up completion **and** sign-in; the identity programme cannot reach release without it (§I.3.1). It does **not** block authoring, nor `TESTED` against the in-memory fake, nor this document's approval | a PO decision on the provider plus approved credentials and an outbound-network decision (`B-2`), then the `WPA-13` package |
| `Q-O` | **Does the retained `email` column have any authorised purpose at all** — contact data, notification, receipt, password-recovery route — or does it stay a legacy field that nothing reads? | `POB-27` removes email from authentication entirely and says nothing about its other uses; `POB-15`'s "email MVP alternative" is withdrawn. The column exists in `staff_users` today and cannot simply be dropped, so the question is what may legitimately read it. **No email-based authentication, verification or recovery route is designed, and none may be added without this ruling** | `M-3b` (index retained), `WPA-7` (field validation), future notification work, `IAM §6.3` reset flow | nothing in the current design; the email field is validated as contact data and used for nothing else | a PO ruling per purpose. Until then: email is stored, validated, never authenticates, is never a fallback channel, and no reset/notification feature depends on it |
| `Q-P` | **Three account-and-number questions:** (a) at sign-in, are **password *and* an SMS OTP** both required, or is the OTP alone sufficient once the number is verified? (b) what happens to accounts that already exist **without a mobile number** — forced enrolment, staff-assisted capture, or blocked sign-in until captured, and who authorises the `NOT NULL` step? (c) may **one mobile number** hold both a staff identity and a patient account, or is the number unique across the identity planes? | `POB-27` requires a mobile for **every** account and an SMS OTP at sign-in, but does not say whether the password survives beside it (a) nor how pre-existing rows acquire a number (b); the design keeps the namespace-keyed challenge (`M-3b`) precisely because the number is unique *within* a plane, and whether it may span planes (c) changes `resolve_patient_link` and the duplicate-identity rule | `WPA-7` (sign-in proof), `WPA-15` (link resolution), `M-3b` (`NOT NULL` step), §G.2 model note | (a) and (c) the **sign-in contract** and part of `WPA-15`'s matching rule; (b) the `NOT NULL` migration for `mobile`, and therefore the enrolment of every existing row. None of them blocks the schema's shape or this document's approval | a PO ruling on each. Until then: the conservative reading stands — password **and** a consumed SMS challenge are both required (a); existing accounts without a number cannot sign in until captured, and **no backfill is designed or authorised** (b); the number is unique **per plane**, never merged across planes (c) |
| `Q-S` | **What are the OTP policy numbers** — code length, time-to-live, maximum verification attempts, resend cooldown, resend cap, per-number and per-IP rate limits, lockout, and the anti-pumping spend ceiling? | `POB-27` mandates the channel and forbids shortcuts, but fixes **no** numeric policy; inventing one here would be a business decision dressed as a design, and the pumping/toll-fraud exposure (§I.4's abuse table) is a spending risk the owner must size. The mechanism is designed (§I.3.2, §I.4); only the numbers are absent | `WPA-7`, `WPA-13`, `WPA-15`, the throttle layer (`saas-api-throttling.md`) | the **values** used by `WPA-7`'s and `WPA-13`'s tests and by the sign-in flow; not the design, and not this document's approval | a PO ruling, or a designed default set proposed for approval before `WPA-7` is accepted. Until then no number is asserted anywhere in this document, and no claim of an implemented limit is made |
| `Q-B` | Is `docs/chatgpt/` a ratified home for planning documents, or must the roadmap move? | It is a **documentation-placement** question, not an architecture one; the baseline does not address it, and this document has no authority over it | none in this programme (documentation governance) | nothing in this architecture; a separate Docs Index / placement task | a PO ruling on placement (`PD-7`), recorded in the Docs Index; not required for V1.3 |
| `Q-C` | Which existing `assistant` row becomes `floor_assistant`, and which becomes `doctor_assistant`? | The **roles** are settled (`POB-06`…`POB-08`); the **data mapping** changes who holds which authority and cannot be inferred from code or documents | `M-12`, `WPA-14` | `WPA-14`'s completion; **not** the matrix design, and not V1.3 | a reviewed mapping table (counts per organisation and branch), then a data-act approval (`B-9`) |
| `Q-D` | Does `amsdp_admin` **outrank** `org_admin`, and may it appoint or revoke `org_admin` inside its own organisation? | `POB-20` fixes the **name**; V1.1's capability-set statement was mislabelled `D-7.2`, and the baseline's `D-7.2` is the **alias-removal timing**. The question is therefore unanswered rather than forgotten | `WPA-6`; `can_grant_role`; `ROLE_HIERARCHY` | `WPA-6`'s **acceptance**, not its implementation: the interim behaviour is stated (§K.5) | a PO ruling; until then the conservative behaviour in §K.5 stands |
| `Q-E` | Which values does `organizations.facility_type` actually store, and do they map one-to-one onto the four canonical types? | The stored values were **not read** — no database was queried (§A.4), and the design must not invent them | `WPA-14`, `M-11` (no), possible data mapping | `WPA-14`'s per-type policy **if** the stored vocabulary differs; not V1.3 | a read-only `select distinct facility_type from organizations`, recorded; then a mapping decision if needed |
| `Q-F` | Do we add the exclusion constraint (`btree_gist`) and a role-conditional branch/floor check, or explicitly decline them? | Both are **hardening** beyond the lock-and-check design, and the extension's availability was not verified (no database was queried) | `M-10`, `M-11`, `WPA-14`, `WPA-11` | the **strength** of the overlap guarantee — not the design, and not V1.3 | a technical decision at `M-10` approval time, after verifying the extension; recorded either way with a reason |
| `Q-G` | Is BMDC verification a **gate** on doctor activation, or a **record** captured at onboarding? | `POB-26` states the proofing *path*, not whether it blocks activation; both readings fit the wording | `WPA-7` (verification scope), doctor creation flow | only the shape of doctor onboarding; **not** V1.3, and not `WPA-1` | a PO ruling; until then the field is validated, stored and displayed, and does **not** block doctor creation (§I.8) |
| `Q-H` | Is a cross-organisation patient identity wanted, so one human holds one patient login across tenants? | `patients` is per-organisation with `organization_id NOT NULL`; a global patient identity needs a cross-tenant person model the baseline does not authorise | none in this programme (deferred, §S) | a future patient-identity decision; nothing now | a PO decision to design a cross-tenant patient identity; explicitly **out of scope** here |
| `Q-I` | Is a dedicated test database authorised, with its own instance, role and credential? | `.clinerules` §13.5 requires an explicit reviewed plan and owner approval, and `P-1`…`P-5` have none | `WPA-12`; every DB-backed test | **all database-backed test execution** across every package; not V1.3, not `WPA-1` | approval of `P-1`…`P-5` and a recorded smoke run (`B-1`) |
| `Q-J` | Are the two data acts — the membership backfill (`M-2`) and the role-value moves (`R-2`, `M-12`) — authorised, and in what order? | Each changes live rows; approval for one act is never approval for the next (§13.5, §15.3) | `WPA-4`, `WPA-6`, `WPA-14` | those packages' **completion**; not their design | three separate approvals, each with preflight, backup and reconciliation evidence (§N.4) |
| `Q-K` | Does an organisation with self-service **disabled** still permit staff to create patient accounts with a **verified mobile**? | `POB-13` says staff-assisted workflows continue; it does not say whether the *verification* step (now an SMS challenge, `POB-27`) is still offered | `WPA-15` | the shape of staff-assisted registration only | a PO ruling if the distinction matters to the owner; the design currently allows it, because staff-assisted flows "must not be blocked" (`POB-15`) |
| `Q-L` | **How long should the exact provisioning response body be kept in the idempotency store?** | `POB-17` fixes the **replay guarantee**, not body fidelity over time; V1.2's `expires_at` implied a window the baseline never authorised, and no duration can be inferred from code or documents | `M-14`, `WPA-8` | **nothing** — the exactly-once effect holds for the life of the organisation either way (§J.3.3); only the echoed body can degrade, and a pruned replay says so | a PO ruling on a retention window; until then bodies are retained **indefinitely** and no pruning job exists |
| `Q-M` | **Does an administrative *suspension surface* ship in the MVP** — a screen plus a staff-facing endpoint for suspend and lift — or is suspension modelled and exercised only through the platform/administrative API? | `POB-10` requires suspension to be **reversible**; it does not say where the control is surfaced, and the baseline names no screen | `WPA-14`, `WPA-5` (UI only) | the **shape of the admin UI and one endpoint**; not the data model (§G.5.2 is settled) and not any authorisation rule | a PO ruling on the MVP surface; until then the control exists server-side, the UI question is open, and no unbuilt capability is claimed |
| `Q-N` | **May a verified contact with no matching patient record create its own patient record through self-service**, or must an authorised staff member create it? | `POB-13` requires self-service booking and forbids duplicate patient records; `POB-15`/`POB-27` require a **verified mobile** before activation and leave staff-assisted flows unblocked. Neither says who may **create** a patient record, and a self-created record duplicates an existing one whenever that record carries a different contact value from the one verified. Revision 5 therefore adopts the conservative reading (staff create it) and registers the question rather than deciding it | `WPA-15` — the *no-match* branch of `resolve_patient_link` and its onboarding UX | **one onboarding branch** (`no_match`): a person with no existing record cannot complete activation without staff. It blocks nothing else — single-match and ambiguous-match behaviour, the schema, the state machine and every other acceptance criterion are complete | a PO ruling: either "self-service may create the record under §I.7.6's constraints" or "staff create it" (the current reading); until then staff creation stands, and no unbuilt capability is claimed |

**What is *not* in this register, deliberately.** The eight `D-x.y` sub-decisions (answered — §W.2); the receptionist
branch question and the two-role question (`POB-05`, `POB-06`…`POB-08`); the hierarchy and per-type-level question
(`POB-01`, `POB-02`); effective dating (`POB-10`); the patient principal (`POB-13`); multi-organisation work
(`POB-16`); replay versus refusal (`POB-17`). All are **decided**, and this document must not reopen them.

### W.7 What this document asserts with confidence, and what it does not

**Confident (static, cited, or measured in this revision):** the route count (**172**, 92 write / 80 read, 36
modules); the table count (**32**, 23 with `organization_id`); the existence and shape of `facility_floors`,
`facility_departments` and `facility_rooms`; the six-role matrix and its capability sets; the absence of membership,
platform-identity, patient-account and idempotency schema; the tenant source of every write path it names; the audit
behaviour of the handlers it read; the frontend's raw-id organisation chip.

**Not confident, explicitly marked:** anything depending on **data** — organisation counts, which roles the seeded
users actually hold, which `facility_type` values are stored, whether `btree_gist` is available, the deployed
`alembic_version`; the tenant behaviour of the §M.3 modules; the **inherited** `super_admin` occurrence counts in
§K.5, which were not re-measured; and every runtime fact, because no service was called.

---

## §X — Rollback and recovery

### X.1 Application code

Every package is a single commit (or an import-closed layer, per `.clinerules` §14.2). Rollback is
`git revert <sha>` — never `reset --hard`, never `clean`, never a rebase of published history. A reverted package
leaves its schema in place; every migration above is designed so an inert table or an unused nullable column harms
nothing.

### X.2 Schema

| Migration | If it must be undone |
|---|---|
| `M-1` membership table | drop it **only** before any membership serves a request; otherwise leave inert |
| `M-2` backfill | **not** automatically reversible: deleting rows it created is a data act needing its own approval |
| `M-3a` / `M-3b` | drop the column/table; the verification timestamps may stay (defaulted and ignored by old code) |
| `M-4` organisation provenance | drop the columns; no business row loses meaning |
| `M-5` platform tables | drop them; nothing tenant-facing depends on them |
| `M-6` nullable organisation | `SET NOT NULL` succeeds only if no row lacks a value — a genuine safety check |
| `M-8` sessions | drop the table; tokens carrying `jti` are then refused, so re-login is expected — acceptable only in the low-traffic window before `WPA-7` |
| `M-9` / `M-9a` | drop or recreate the index with the other predicate; **never** leave neither in place |
| `M-10` ranges | drop the columns; the membership table reverts to a status-only model, which is why `M-10` lands with `M-1`, not later |
| `M-10a` suspensions | drop the table; every suspension is then silently lifted, so drop it only when no suspension is live and record the lifted set first — a dropped suspension is access restored, not access removed |

| `M-11` scope columns | drop them; the two assisting roles then lose their scope and must be disabled first |
| `M-12` role data | **no automatic reverse** — restore only by a second approved mapping |
| `M-13` patient accounts | drop the table **only** if no patient account exists; otherwise disable the flag instead. The drop also removes the partial unique index and the composite FK, so it removes the guarantee that a patient record has at most one account — it is not a neutral act |
| `M-14` idempotency | drop the table (a schema downgrade only). The exactly-once guarantee goes with it: in-flight retries would then create duplicates, so drop it only outside a retry window, and never "clean" the table as an operational act — the design has no delete path at all (§J.3.3). A pruned body is already `NULL`; the drop loses nothing that retention had not already released, and it loses the **row**, which is why it needs the retry-window rule |

**No rollback restores, replaces or resets a database.** A failed package is rolled back in code, reported, and
repaired forward.

### X.3 The reported clinical record (`MT-01`)

Nothing in this document authorises a repair:

- the predecessor's **§J.2 read-only diagnostics** (including "how many other clinical rows are in the same state")
  remain the mandatory first step;
- **§J.3** remains the menu of options, with **fix-forward** recommended;
- manual `UPDATE`, deletion, re-seed and impersonation remain **prohibited** as repair mechanisms.

One factual correction carries forward: since the demo has no separate platform organisation (§D.2.1), a record
created by the platform administrator lives **inside the tenant the admin's staff row names**, not in an ownerless
"platform tenant". Any repair plan must start by identifying that organisation and those rows — which is precisely
what the read-only diagnostics do.

---

## §Y — Implementation and deployment boundaries

### Y.1 What producing this document did

- Read the documents listed in §Z.1, read-only, including the **full text of V1.3.1** (3,463 lines), its change log
  and its review-reconciliation matrix, and the `POB-15`/`POB-23` rulings in the decision baseline in full.
- Ran no new measurement of the application source: the route, table and role counts above are Revision 4's, and
  Revision 6 changed no statement about the codebase. The only measurements taken were of **documents** — byte sizes,
  line counts, line endings, SHA-256 hashes and the V1.3.1 → V1.3.2 diff — recorded in the change log (§2) and in the
  matrix (§2).
- Created Architecture V1.3.2 (a byte-copy of V1.3.1, then corrected), its change log and its
  review-reconciliation matrix. V1.3.1 and its own three companion files, V1.3 and its own three, V1.2 and its own
  four, and V1.1 and V1.0 were left byte-identical; nothing was overwritten, moved, renamed or deleted.
- Registered the three new documents in `docs/governance/AMSDP_Docs_Index_V1.0.md` as **awaiting Product Owner
  approval**. That is an index act, not an approval (§Z.4).

### Y.2 What it did **not** do — and what nothing else may do either without separate approval

| Not done | Authority required next time |
|---|---|
| Any application-code change | PO approval of this architecture, then `WPA-3` |
| Any schema change or migration | explicit migration approval (§13.5, §15.3) |
| Any seed, reset, restore, backfill or data mutation | explicit data approval, with backup and reconciliation |
| Any database query | read-only diagnostics approval (§W.6 `Q-E`, `B-7`) |
| Any deployment to the Ubuntu host | `.clinerules` §15 covers *deployment*, not migration or data |
| Any `.env` or credential change | explicit approval (§15.3) |
| Any protected frontend file change | `WPA-10` approval (§T) |
| Any test execution | `WPA-12`'s guard and an approved test database |
| Any live registration activation or public launch | out of scope entirely |
| Any provider selection or account | `Q-A`, `B-2` |
| Any Git staging, commit, push or deploy | **not performed**; this task's boundaries exclude publication |

---

## §Z — Governance, compliance and verification performed

### Z.1 Documents and sources read for this revision (`.clinerules` §12)

| Source | Used for |
|---|---|
| `.clinerules` | precedence, non-negotiables, evidence standard, docs placement, DB/SSH rules, git and deployment authority |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (Part B, `POB-01`…`POB-26`) | **the decision authority for the content**, except where `POB-27` supersedes it |
| `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` | **the decision authority for Revision 7** — the eight-point instruction the Product Owner issued on 2026-12-11 and the agent recorded, with its supersession tables against `POB-15`/`POB-23` (Part C) and its open-matter routing (Part E). Created by this task; the eight points it records are the same eight applied in §A.2d |
| `docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` | findings `JR-01`…`JR-25` |
| `docs/po-recovery/AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md` | verified dispositions and corrections `V-01`…`V-15`; `PD-1`…`PD-9` |
| `docs/architecture/..._Architecture_V1.1.md` (full) | the predecessor text and the defect surface |
| `docs/architecture/..._Architecture_V1.2.md` (full) | **the base text of Revision 4**: V1.3 is a copy of V1.2 with the four corrections applied, so every change is traceable to the paragraph it replaced |
| `docs/architecture/..._Architecture_V1.3.md` (full) | **the base text of Revision 5**: V1.3.1 is a copy of V1.3 with the three consistency corrections applied, read end to end in this session, so every change is traceable to the paragraph it replaced |
| `docs/architecture/..._Architecture_V1.3.1.md` (full) | **the base text of Revision 6**: V1.3.2 is a byte-copy of V1.3.1 with one wording correction applied, read end to end in this session, so every change is traceable to the paragraph it replaced; also the file swept for the five defective forms of §A.2c |
| `docs/architecture/..._Architecture_V1.3.2.md` (full) | **the base text of Revision 7**: V1.3.3 is a byte-copy of V1.3.2 with `POB-27` applied, read end to end in this session, so every change is traceable to the paragraph it replaced; also the file swept for every `POB-23`/`POB-15` position that `POB-27` supersedes |
| `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` (full) | what Revision 5 changed and why, so this revision re-opens none of it; swept for the "MVP channel" form and for any claim that email is primary — **no hit**, so it was not edited |
| `docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` (full) | the Revision 5 verdicts this revision must keep intact, the `§8` acceptance block it leaves to the owner, and the same sweep — **no hit**, so it was not edited |
| `docs/architecture/AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` (full) | the V1.3 verdicts this revision must keep intact, and the `§9` acceptance block it leaves to the owner |
| `docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` (full) | which statements V1.3 deliberately changed, so the three corrections do not re-open one of them |
| `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` | the PO baseline as recorded on 10 December 2026; **read, unchanged** |
| `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` | the planning artefact and its gate identifiers; **not** an authority over PO decisions |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | navigation and the registration of V1.0/V1.1 |
| `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` (via the review's cited anchors and §3.1) | the approved identity design and the patient-principal conflict |
| `backend/common/models.py`, `backend/common/permissions.py`, `backend/organization/facility.py` | read-only source inspection for the measured facts of §C and §E |

Routing-table rows applied (`.clinerules` §4): *Authentication, login, sessions, RBAC, permissions*;
*Multi-tenant data, org/branch isolation*; *Backend API/service endpoints*; *Database schema, migrations*;
*Frontend UI*; *Audit/data integrity*; *Documentation*. No row was applied whose scope this task excludes.

### Z.2 Skills

**No skill was available or used.** Verified: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/` directory
exists, and no Cline skill configuration is present in this workspace (`.clinerules` §5). The governance documents
above were used instead, and this section says so rather than implying otherwise.

### Z.3 Verification actually performed for this revision

| Check | Method | Result |
|---|---|---|
| Assessed revision | `git rev-parse HEAD` | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a`, branch `hackathon-mvp` |
| Route count | scripted regex over `backend/**/*.py`, excluding `tests/`, `alembic/`, `__pycache__` | **172** total — `get` 80, `post` 53, `patch` 17, `delete` 11, `put` 11; **92 write / 80 read**; 36 modules |
| `doctor_name_announcement.py` route count | same script, per file | **7** (V1.1 recorded 3) |
| Table count / tenant-key count | scripted count of class definitions and `organization_id = Column` in `models.py` | **32** tables; **23** with `organization_id` |
| Facility hierarchy present | class and column inspection in `models.py` | `FacilityFloor`, `FacilityDepartment`, `FacilityRoom`; each with `organization_id` **and** `branch_id`; `rooms.floor_id`/`department_id` nullable |
| Facility routes present | decorator listing in `organization/facility.py` | **17** routes (floors, departments, rooms, specialties, aggregate) |
| Tenant roles as built | `PERMISSIONS` and `ROLE_HIERARCHY` in `permissions.py` | six roles incl. a single `assistant`; platform roles declared but unreachable |
| Tests run | — | **none** — and the reason is recorded (§A.4, §Q.1) |
| Database queried / service called / container inspected | — | **none** |
| Deployment performed | — | **none**; `.clinerules` §15 was not used |
| Protected files modified | — | **none** (§T) |
| `super_admin` occurrence counts in §K.5 | **not re-measured** | inherited from V1.1 and labelled as inherited |
| **Size of the revision (Revision 5)** | `git diff --no-index --numstat` V1.3 → V1.3.1, with the hunk count taken from a **zero-context** diff (`-U0`), measured **after** the last edit | recorded in the completion report (`§5.2`), not asserted here: a diff of this file cannot be measured before this file stops changing, and no figure is quoted that was not measured |
| **Defect sweep (Revision 5)** | case-insensitive search of the whole file for the three defective forms and their consequences: `COALESCE(staff_user_id, patient_account_id)` **without** `owner_kind`, `patient_id … NOT NULL` in `patient_accounts`, `status = 'active'` written beside `contact_verified_at`, `response_body` declared `NOT NULL`, `"Verified but not active"`, and every `pending_verification` / `pending_patient_link` / `patient_link_confirmed_at` occurrence | every hit read; the surviving hits are the deliberate ones (a defect quoted as the thing being corrected, or a state name used with its §I.7.6 definition). The counts are recorded in the completion report (`§5.3`) |
| **V1.3 left intact** | byte count, line count and `Get-FileHash` | `..._V1.3.md` remains **289,289 bytes**, **3,235 lines**, SHA-256 `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` — the value measured when V1.3 was closed, re-measured in this session and unchanged, so V1.3 was read, never written; V1.3.1 is a separate file, not a rewrite |
| **V1.2 and its companions left intact** | byte count, line count and `Get-FileHash` | unchanged from the values Revision 4 recorded (V1.2 **238,012 bytes**, **2,791 lines**, `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92`) |
| **Size of the revision (Revision 6)** | `git --no-pager diff --no-index --numstat` V1.3.1 → V1.3.2, with hunk counts at `-U0`, `-U1` and git's default `-U3`, measured **after** the last edit | **+144 / −57 lines across 25 hunks at zero context — 18 at one line, 17 at three** (net +87); `##` count **27, unchanged**; `###` **107 → 108** (`§A.2c` added); `####` **13 → 14** (`§I.3.1` added); open matters still **14** (`Q-A`…`Q-N` — **none added, none closed**) |
| **Wording sweep (Revision 6)** | case-insensitive search of the whole file for `MVP channel`, `MVP alternative`, `primary channel`, `preferred`, `OTP`, counted **excluding this verification row and its neighbour** (which quote the searched terms in order to report on them) | `MVP channel` — **7 lines, every one a quotation of the defective wording** (§A.2c's register, the correction-scope header, §Z.1); **no live statement uses it**. `MVP alternative` — **14**, all in the corrected form. `primary channel` — **0**. `preferred` — **18**, each one either the approved `POB-15` preference for mobile OTP or a sentence stating that email is **not** preferred. Whole-file totals including these two rows: 9 / 16 / 0 / 19 |
| **Companion documents swept, not edited** | the same search over `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` and `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | `MVP channel` **0**, `MVP alternative` **0**, `primary channel` **0** in both — they contain no occurrence of the defect, so **neither was edited**, and neither was moved or renamed |
| **V1.3.1 left intact** | byte count, line count and `Get-FileHash` taken **before** this session's edits and re-taken after the last one | `..._V1.3.1.md` remains **322,621 bytes**, **3,463 lines**, SHA-256 `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` — unchanged, so V1.3.1 was **copied and read, never written** |
| **Size of the revision (Revision 7)** | `git --no-pager diff --no-index --numstat` V1.3.2 → V1.3.3, hunk counts at `-U0`/`-U1`/`-U3`, section counts | measured **after** the last edit of this file, so the figures are recorded in the **change log (§7)** and the **matrix (§9)** rather than asserted here |
| **Supersession sweep (Revision 7)** | case-insensitive search of the whole file for every position `POB-27` withdraws: `mobile is optional`, `email is the MVP alternative` as a live claim, `email verification` as an activation path, `preferred channel`, `SMTP` as an authentication channel, `http_api`/`HTTP-API` adapter, and each statement that signup or login can complete without SMS | every hit read; the surviving hits are the deliberate ones — a defect quoted as the thing being superseded (§A.2c, §W.1's `POB-23` row), or a sentence stating that the withdrawn form is no longer used. Counts are recorded in the change log (§7) |
| **V1.3.2 left intact** | byte count, line count and `Get-FileHash`, taken before this session's first edit and re-taken after the last one | `..._V1.3.2.md` remains **335,662 bytes**, **3,550 lines**, SHA-256 `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498` — unchanged, so V1.3.2 was **copied and read, never written** |
| This file's own size, line count and SHA-256 | measured after the final edit | recorded in the **change log (§7)** and the **matrix (§9)**, not inside itself: a file cannot state its own hash without changing it |

### Z.4 Placement and index obligations (`.clinerules` §11, §12)

- Written to `docs/architecture/` — an existing subfolder, chosen because these are architecture documents. **No new
  folder was created.** The companion change log and matrix sit beside their V1.3.1 predecessors, in the same folder.
- **V1.0, V1.1, V1.2, V1.3, V1.3.1 and V1.3.2 are not overwritten, moved or deleted.** All six remain the historical
  record; **V1.3.3 is a new versioned file, created as a byte-copy of V1.3.2** and then revised for `POB-27`. V1.3.2's own
  three companion documents are also untouched.
- **No migration manifest entry is required**: nothing was moved, renamed or deleted, so the `.clinerules` §11 migration
  procedure has no act to record. No owner-controlled document was modified, and no `OWNER-APPROVED` specification was
  edited — the two IAM revision notes remain **proposals** (§W.3).
- **The Docs Index WAS updated by this task**, on the task's explicit instruction and as `.clinerules` §12 requires
  ("keep the index current"). What that update does and does not say:
  1. **three `architecture/` rows** are registered with measured byte size, line count and SHA-256 —
     `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md`,
     `AMSDP_Architecture_V1.3.1_to_V1.3.2_Change_Log.md` and
     `AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md`;
  2. each row's status reads **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**. The index registers a document and its
     state; it **does not imply approval**, and nothing in these rows says `APPROVED` or `ACCEPTED`;
  3. **the V1.3.1 package remains unregistered.** That gap is pre-existing and recorded by Revision 5 itself (`Z.4` of
     V1.3.1) and as open item `O-2` of `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`. This revision
     does **not** silently register it, does **not** mark any predecessor row `SUPERSEDED`, and does **not** read the
     index's older revision row as a statement about V1.3.2. Both are separate index acts for the Product Owner to
     direct.
- **Revision 7's own index update (2026-12-11)** registers **four** rows — this document plus the three companion
  documents of this revision (`AMSDP_Architecture_V1.3.2_to_V1.3.3_Change_Log.md`,
  `AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md`,
  `AMSDP_Architecture_V1.3.2_to_V1.3.3_Correction_Completion_Report_V1.0.md`) — and **one `decisions/` row** for
  `AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md`. Every row is registered with
  measured byte size, line count and SHA-256, and status **`REVISED — AWAITING PRODUCT OWNER APPROVAL`** for the
  architecture documents and **`RECORDED — PRODUCT OWNER DECISION (verbatim instruction, 2026-12-11)`** for the decision
  record. The V1.3.2 rows are annotated as the **predecessor**, never as `SUPERSEDED`, and none is deleted.
- No secret, credential, token, connection string or provider value appears in this document; the `AMSDP_*`
  variable **names** in §I.5 are names, never values.

### Z.5 What this document is not

It is not an approval, not an acceptance, and not evidence of runtime behaviour. It is
**`REVISED — AWAITING PRODUCT OWNER APPROVAL`** and, in evidence terms,
**`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**.

**Implementation status: `BLOCKED` pending that approval and the open matters of §W.6.** No production code,
migration, test execution, database act, deployment or publication has been performed under this revision, and none
may be until the Product Owner approves it and the relevant gates open.

**The next act is the Product Owner's: review, then approve, amend or reject.** Only after that approval may `WPA-1`
be considered for separate authorisation.

**End of document.**
