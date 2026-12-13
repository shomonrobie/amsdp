# AMSDP — Architecture V1.3.3 — PO Review Reconciliation Matrix

| Field | Value |
|---|---|
| Document ID | `AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0` |
| Version | 1.0 |
| Date | 2026-12-11 |
| Decision reconciled | `POB-27` — mandatory mobile, SMS-OTP at sign-up and sign-in, no email path or fallback |
| Decision record | `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` |
| Architecture reconciled | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` |
| Predecessor of that document | `…_V1.3.2.md` (unmodified, SHA-256 `3EEE86FC…112498`) |
| Predecessor of this matrix | `docs/architecture/AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md` |
| Document status | `RECORDED` — a statement-by-statement reconciliation, not an approval |
| Evidence level | `DESIGNED — STATIC ONLY — NOT TESTED — NOT VERIFIED — NOT ACCEPTED` |
| Implementation authorisation | **NOT AUTHORISED** |

## 1. Purpose and method

`POB-27` was recorded as **eight points plus a scope table** (decision record Part B, §B.1). This matrix takes each of them
individually and answers one question per statement: **where, in V1.3.3, is it satisfied, and by what text?**

The method is deliberately mechanical, because the failure mode this document exists to catch is a *general* claim of
compliance:

1. **One row per statement.** The eight decision points and the nine scope-table principals are enumerated separately. No
   row is allowed to stand for a group.
2. **Every verdict cites the section of V1.3.3 that carries the requirement**, not the change-log entry that describes it.
   A change-log entry is a claim *about* the document; the document is the artefact.
3. **Four verdicts only**: `COMPLIED` (the requirement is stated where it binds), `COMPLIED — STRUCTURAL` (stated and
   enforced by a design element such as a constraint, a port or a fail-closed default), `ROUTED` (deliberately not settled
   here and assigned to a named open decision), `NOT APPLICABLE` (the statement does not reach this document, with the
   reason). A statement may not be left unverdicted.
4. **Gaps are reported as gaps.** Where V1.3.3 satisfies a point only by design, and the database or the code still holds
   the opposite, the row says so and names the open matter. §6 lists these residuals together.

**What this document is not.** It does not approve V1.3.3, it does not authorise implementation, and it is not evidence
that anything works. V1.3.3 remains `REVISED — AWAITING PRODUCT OWNER APPROVAL`; every statement below is a statement
about **text on a page**.

## 2. The eight decision points

| # | `POB-27` statement | Where V1.3.3 carries it | Verdict |
|---|---|---|---|
| 1 | A **mobile phone number is mandatory for every AMSDP user** | §A.2d (the scope subsection, 627 words: which accounts, and why a staff-created `patients` row is not one); §A.1 requirement rows 6–7; §I.3.1 requirement; §I.6; §I.7.1 | `COMPLIED` + `COMPLIED — STRUCTURAL` (see §3 for the nullability caveat) |
| 2 | **SMS OTP is the primary and required authentication method** for signup **and login** | §I.3.1 (stated once); §I.3.2 (the mechanism); §I.6 (login resolution); §M.4 (the unauthenticated request-code / submit-code surface, now including sign-in); §Q.2 (`test_login_requires_a_consumed_sms_challenge`) | `COMPLIED — STRUCTURAL` |
| 3 | **Email is not an alternative** to the mandatory mobile | §I.3.1 rule 3; §I.5 (`smtp` is no longer an authentication channel value); §I.6 ("email authenticates nothing and resolves nothing"); §S (WITHDRAWN row); §W.2 `D-5` | `COMPLIED — STRUCTURAL` |
| 4 | **Email verification must not be a fallback** that bypasses mobile verification or SMS OTP | §I.3.1 rule 3 (no fallback, stated as its own rule); §I.3 workflow pseudocode (the email branch removed **and annotated as removed**); §I.4 "channel downgrade" row; §T `T-11` | `COMPLIED — STRUCTURAL` |
| 5 | The **SMS provider module will be developed later** as a separate package | §U.2 `WPA-13` ("**SMS provider module** — the delivery port, not a channel choice"), unchanged package identity; §I.3.2 (designed here, implemented later); §V `WPA-13` | `COMPLIED` |
| 6 | **No SMS provider has yet been selected or configured** | §I.5 (`AMSDP_SMS_PROVIDER`/`_API_KEY`/`_SENDER_ID` named with **no value or vendor anywhere**, marked *required when `channel=sms`*); §W.6 `Q-A`; §W.5 `W-3`; `B-2` | `COMPLIED` (nothing invented) |
| 7 | Until the module is implemented, configured and tested, **signup/login must not be represented as operational or complete** | §I.3.2 note *"the mechanism is designed; the channel is not implemented; signup and login are not operational"*; §B.3 item 5; §V `WPA-7` (fails closed `503`); §W.1 `POB-27` row; document front matter keeps `IMPLEMENTATION NOT AUTHORIZED` | `COMPLIED` |
| 8 | The future module must use a **provider-independent integration boundary**, so provider selection needs no redesign | §I.3.2 part 1 (`SmsDeliveryPort` and its outcome enum), parts 2–7; §V `WPA-13` ("implements `SmsDeliveryPort` and nothing else"); §U.2 `WPA-13` | `COMPLIED — STRUCTURAL` |

**Point 7 is the one most easily satisfied on paper and violated in practice**, because "not operational" is a claim about
*every* place the system is described. V1.3.3 keeps it in the front matter, in §B.3, in §I.3.2's own note and in the
acceptance rows — four places, deliberately, because a reader who opens only one of them must still learn it.


## 3. The principal scope (decision record §B.1, architecture §A.2d)

`POB-27` binds **every AMSDP user account** and nothing that is not one. V1.3.3 states the scope in §A.2d with a
per-principal table; this section reconciles each principal against it. The `Mobile required` verdict is `COMPLIED`
everywhere, with one shared residual — see `R-1` in §6: the requirement binds **by rule and by API enforcement** while
`staff_users.mobile` remains **nullable** in the schema until the backfill question (`Q-P`) is answered.

| Principal | Holds an AMSDP user account? | Mobile — `POB-27` | V1.3.3 §A.2d row | Verdict |
|---|---|---|---|---|
| Platform administrator (`amsdp_admin`, legacy `super_admin`) | yes — separate identity plane | required | present, cites §F.1, §G.9, §I.2, §I.3.1 | `COMPLIED` |
| Organisation administrator (`org_admin`) | yes | required | present, cites §I.2, §I.3.1, §K.1 | `COMPLIED` |
| Branch administrator (`branch_admin`) | yes | required | present, cites §I.2, §I.3.1 | `COMPLIED` |
| Receptionist | **account optional** (`POB-05`); if it exists, bound | required | present, and says so explicitly | `COMPLIED` |
| Floor assistant / doctor assistant | yes | required | present (§K.4 roles) | `COMPLIED` |
| Doctor | yes | required | present; §I.8 keeps BMDC proofing **separate** from mobile verification | `COMPLIED` |
| Any other staff member, incl. legacy `staff` | yes | required | present | `COMPLIED` |
| Patient **with a self-service account** | yes, where self-service is enabled (`POB-13`) | required | present, cites §I.7.1, §I.7.2, §I.7.5 | `COMPLIED` |
| **A `patients` record with no user account** | no | **not imposed** | present, and §I.7.1 repeats it in the patient section | `NOT APPLICABLE` — by definition, not exemption |

**The last row is the one that had to be got right in both directions.** A `patients` row created by staff is a **master
record**, not an account, and §A.2d and §I.7.1 both say so in the same words. The risk of a careless reading is symmetric:
impose an OTP on desk registration and the clinic cannot register a patient with no phone; read the exemption too broadly
and a patient *account* escapes the mandate. V1.3.3 closes both readings — the table row excludes the record, and the same
paragraph states that *"the moment a patient holds an AMSDP user account, every requirement binds it"*.

**No principal is exempt, and no plane is exempt.** The platform administrator sits on a **separate identity plane**
(`platform_accounts`, §F.1) and is the class most often assumed to be exempt; §A.2d requires the mobile there too, and §I.2
places the OTP in the platform registration workflow explicitly.

## 4. Supersession verdicts

`POB-27` supersedes **specific phrases** of two baseline rulings and **one** architecture ledger answer, and leaves the rest
standing. Each is reconciled separately, because "superseded" is the word most likely to be over-applied.

| Ruling | Phrase superseded | What survives | V1.3.3 location | Verdict |
|---|---|---|---|---|
| `POB-15` (contact verification) | *"mobile preferred, email MVP"* | contact must be verified before activation (now **mobile**); staff-assisted workflows must not be blocked; provider independence | §W.1 `POB-15` row (strikethrough + dated sentence); §I.3.1; §I.3.2 | `COMPLIED` — partial supersession, annotated |
| `POB-23` (mobile requirement) | *"Mobile optional; email is the MVP alternative"* | verified identifiers become login identifiers; the namespace model; no second tenant column | §W.1 `POB-23` row; §I.6; §I.4 | `COMPLIED` — partial supersession, annotated |
| §W.2 `D-5.2` (architecture ledger) | the answer *"Optional; email is the MVP channel"* | the **question** stays on the record as answered by `POB-27` | §W.2 `D-5.2` row ("answer **WITHDRAWN**") | `COMPLIED` — withdrawal recorded, not silently overwritten |

**Nothing was deleted.** Each superseded phrase is struck through **in place** with a dated sentence naming `POB-27`, so the
earlier position remains readable and the reason the current code diverges from it remains visible. This matters concretely:
`M-3b`'s normalised-email index, the `smtp`/`http_api` channel values and the *"email or mobile"* login form all descend
from the superseded phrases, and a reader who cannot see them will read the current code as a defect rather than as history.

**What `POB-27` explicitly did not touch** — verified, not assumed: tenant key (`organization_id`), the `404`-not-`403`
discipline, append-only audit, forward-only migrations, the five patient-account states, org/branch isolation, branch
derivation from the token, staff-assisted workflows (`POB-05`, `POB-13`), doctor proofing (`POB-26`), `M-6`'s
person-without-organisation, and every package boundary. `POB-27` decides *which secret proves possession of which

## 5. What `POB-27` did not settle — routing

The decision is silent on four matters. Each is registered as an open Product Owner decision in §W.6 of V1.3.3, and each is
**routed** here rather than answered: answering any of them in the architecture would be a business decision dressed as a
design.

| Open matter | The question | Why the architecture cannot answer it | Blocks | Does **not** block |
|---|---|---|---|---|
| `Q-A` | Which **SMS provider** — vendor, credentials, sender ID, coverage and throughput for Bangladesh numbers? | the decision fixes the **channel** and defers the **provider**; no vendor appears anywhere in the repository or the documents, and none may be invented | `WPA-13`, every `VERIFIED` state, sign-up completion and sign-in | authoring, static review, `TESTED` against the in-memory fake, approval of V1.3.3 |
| `Q-O` | Does the retained `email` column have **any** authorised purpose (contact, notification, receipt, recovery) — or does it become a legacy field with no writer? | `POB-27` says email is not an authenticator; it does not say whether AMSDP may *store* one. Removing a column is a data decision, not an authentication one | the `M-3b` email index's final form; any notification feature | the mobile requirement, the OTP design, the port contract |
| `Q-P` | **(a)** at sign-in, are **password *and* OTP** both required, or is the OTP alone sufficient once verified? **(b)** what happens to **existing accounts without a mobile**? **(c)** which identifier resolves an **ambiguous** mobile? | (a) is a security-usability trade-off, (b) is a migration/data decision, (c) is a business rule about shared handsets — all three are the Product Owner's | `WPA-7`'s sign-in path; the backfill migration; `NOT NULL` on `staff_users.mobile` | the design as written; sign-up; the port |
| `Q-S` | The **OTP policy numbers** — code length, TTL, max attempts, resend cooldown and cap, per-number and per-IP limits, lockout, anti-pumping spend ceiling | `POB-27` mandates the channel and forbids shortcuts but fixes **no** number; the pumping exposure is a spending risk the owner must size | `WPA-7` and `WPA-13` test values; the sign-in flow's limits | the **mechanism**, which is designed in §I.3.2 and §I.4 |

**How the four are recorded in V1.3.3.** Each has its own §W.6 row stating the question, the evidence that it is genuinely
open, what it blocks, what it does not, and the act required to close it. `Q-A` and `Q-S` are cited from the sections whose
work they constrain (§I.4, §I.5, §U.2, §V), so a reader meets the constraint where it bites rather than only in a register.

**The honest summary: the design is complete and the policy is not.** V1.3.3 designs the boundary, the challenge mechanism,
the failure modes and the tests; it does not choose the vendor, the numbers, or what happens to the accounts that already
exist. Those four answers are the whole of what stands between this design and an implementable one.

### 5.1 `Q-P` — **RESOLVED** 2026-12-11 by `POB-28`

The Product Owner resolved `Q-P` on 2026-12-11, in the instruction recorded at
`docs/decisions/AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0.md`
(authorisation `AMSDP-PO-APPROVAL-WPA1-01`). The §5 row above is **preserved unchanged** as the statement of the
question at reconciliation time; this subsection records the answer and must be read with it.

| Part | Question as registered in §5 | Resolution | Status |
|---|---|---|---|
| `Q-P`(a) | at sign-in, are password **and** OTP both required, or is the OTP alone sufficient once verified? | **Both.** Sign-up requires a password; sign-in requires **password + SMS OTP**; mobile verification is required **before account activation**; **email is not a substitute** for mobile verification or SMS OTP. | **RESOLVED** (`POB-28` points 1–5) |
| `Q-P`(b) | what happens to existing accounts without a mobile? | **They must complete mobile enrolment before using the new login flow.** No password-only path, no fabricated number, no fabricated verification or OTP result. | **RESOLVED as policy** (`POB-28` points 6–7). The **mechanism** — backfill by whom, invite flow, order of operations, and when `staff_users.mobile` may become `NOT NULL` — is **not** decided and remains a data act requiring its own approval. |
| `Q-P`(c) | which identifier resolves an **ambiguous** mobile (a shared handset, two accounts)? | **Not answered by `POB-28`.** Its seven points fix the mandate, the factors and the enrolment rule; none of them says how an ambiguous mobile is disambiguated. Under (a) the mobile alone is no longer sufficient to sign in, which narrows the exposure but does not remove it. | **OPEN — carried forward as a recorded residual**, not claimed resolved (`POB-28` §E, item `R-P28-1`). |

**What the resolution changes in the design, and what it does not.** It confirms the §I.3, §I.4, §I.5 and §I.7 paths
as built into V1.3.3 — password *plus* OTP, activation after verification, email demoted from authenticator to (at most)
a `Q-O` field — and therefore changes **no design line**. It changes the **scope of the data problem**: the 1,720 of
1,749 `staff_users` rows with a NULL or blank `mobile` (VS-01 report Addendum B, measured 2026-12-11) are now,
by `Q-P`(b), accounts that **cannot use the new login flow** until they enrol. That is a Product Owner decision's
consequence, not a defect discovered here.

`Q-A` (provider) and `Q-S` (OTP policy numbers) remain **OPEN** and unchanged by this resolution.

## 6. Residuals — the gaps this reconciliation does **not** close

| # | Residual | Where it shows | Why it is not closed here | Routed to |
|---|---|---|---|---|
| `R-1` | `staff_users.mobile` is **nullable** in the schema; the mandate binds by **rule and API enforcement**, not by a `NOT NULL` constraint | §N.2 `M-3b` (unchanged shape, deliberately) | a backfill decision and a data act are required before the constraint can exist; asserting `NOT NULL` now would falsify the schema | `Q-P` |
| `R-2` | the **`email` column and its normalised index remain**, and `email_verified_at` has **no writer at all** | §I.3 workflow (branch removed and annotated), §I.5, §I.7.2 | whether an email may be stored for a non-authentication purpose is `Q-O`; dropping a column is a data decision | `Q-O` |
| `R-3` | **no SMS provider module exists**; no sign-up and no sign-in can complete | §I.3.2 note, §W.5 `W-3`, `B-2`, §V | the module is deferred by the decision itself (§5 point 5) and cannot be authorised by a documentation revision | `Q-A`, then `WPA-13` |
| `R-4` | `frontend/pages/login.js` is **owner-authored and untracked** and its form still offers email as an identifier | §O `O-1`, §W.1 `B-4`, §U.1 note | editing an owner file requires explicit approval; V1.3.3 states what the form must accept and stops there | Product Owner approval for that specific edit |
| `R-5` | **no OTP numeric policy** is asserted anywhere; TTL values present are marked *designed defaults* | §I.5, §W.6 `Q-S` | inventing numbers would be a business decision | `Q-S` |
| `R-6` | **no test exists** for any of the eight `POB-27` test names; nothing was executed | §Q.2, §V, §7.3 of the change log | this is a documentation revision; no test may be claimed as written or passing | `WPA-7` (and §13.5 test-database gates) |
| `R-7` | **existing accounts without a mobile are not declared migratable** | §A.2d, §N.2, `Q-P` | whether they are backfilled, invited, or left unable to authenticate is `Q-P`(b) | `Q-P` |

**`R-1` and `R-2` are the residuals a reviewer should read first.** They are the ones where the *document* now says one thing
and the *database* still says another, and where a later reader could mistake the design for the schema. `R-3` is the one
that decides whether the programme can ship at all.

identifier*; it does not redesign identity.


## 7. Verification record

| Item | Evidence |
|---|---|
| Statements reconciled | `POB-27` points 1–8 (§2) and the nine principals of decision record §B.1 (§3), plus three supersession verdicts (§4) — **20 statements, none unverdicted** |
| Architecture inspected | `…_V1.3.3.md`, read statically in the regions cited above |
| Predecessor state | `…_V1.3.2.md`, **335,662 bytes / 3,550 lines / SHA-256 `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498`** — unchanged before and after the revision |
| Successor state | `…_V1.3.3.md`, **376,097 bytes / 3,826 lines / SHA-256 `19442DC1098F513C8E6D811600D4D3439200FE84C8865C5177A30A5D89FC32DB`** |
| Diff | `git --no-pager diff --no-index --numstat` = **446 insertions / 170 deletions**; net **+276** = the line delta exactly |
| Decision record inspected | `docs/decisions/AMSDP_POB-27_..._Decision_Record_V1.0.md`, Parts A–G |
| Method | static reading only; every verdict cites the section of V1.3.3 that carries the requirement |

**What was not done, and is not claimed.** No application source was read or modified for the reconciliation, no code was
written, no test was authored or executed, no database was opened, no migration was created or run, and no deployment was
performed. Nothing in this matrix is `TESTED`, `VERIFIED` or `ACCEPTED` (§7 of `.clinerules`): it is `RECORDED`.

**Why a hash is cited at all.** It is the only evidence that the two documents this matrix compares are the two documents it
says it compared, and that the predecessor was not quietly corrected to agree with its successor. A reconciliation whose
inputs cannot be pinned is an opinion.

## 8. Status, and what happens next

> **Amended in part, 2026-12-11 (later the same day).** This section records the status *at reconciliation
> time* and is preserved as written. The approval happened after it: **`Q-P` is now resolved** (§5.1) and the
> **document is approved as a design** (§9). Everywhere this section lists four open matters, read **three** —
> `Q-A`, `Q-O`, `Q-S` — plus `Q-P`(c) as residual `R-P28-1`; everywhere it says the first question is `Q-P`(a),
> that question is answered.

| Field | Value |
|---|---|
| This matrix | `RECORDED` — 20 statements reconciled, 7 residuals reported, 0 statements unverdicted |
| V1.3.3 | `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| Evidence level of V1.3.3 | `DESIGNED — STATIC ONLY — NOT TESTED — NOT VERIFIED — NOT ACCEPTED` |
| Implementation | **NOT AUTHORISED** |
| Commit / push | none for this revision (`.clinerules` §14 governs publication; nothing was staged) |

**The approval gate.** V1.3.3 can be approved as a **design** on the strength of this matrix. It cannot authorise
implementation until the Product Owner rules on the four open matters — `Q-A`, `Q-O`, `Q-P`, `Q-S` — because `WPA-7` and
`WPA-13` cannot be accepted without their answers, and `R-3` means no sign-up and no sign-in can complete until the provider
module exists.

**The first question to answer is `Q-P`(a)**, because it decides whether the sign-in flow is *mobile + OTP* or *password +
OTP + mobile*, and that single choice changes the endpoint surface, the throttles and the tests. `Q-A` is the second,
because it is the only one that unblocks a shipped path.

**Nothing in this matrix should be read as a PO decision.** Where it states a decision, it cites the decision record; where
it states a design, it cites V1.3.3; where it states a gap, it says so and names who must close it.

---

## 9. Product Owner approval — dated approval record, 2026-12-11

This section is the **dated approval record** §8 refers to. §8 is preserved above as the state *before* approval.

**Authorisation:** `AMSDP-PO-APPROVAL-WPA1-01` (Product Owner, 2026-12-11).
**Decision record:** `docs/decisions/AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0.md`
(`POB-28`; next identifier after `POB-27`, verified unused across `docs/` before allocation).

| Item | Record |
|---|---|
| Document approved | `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` (Revision 7) |
| Approved as | **design**, Gate 0 — not as implementation |
| Date | 2026-12-11 |
| `Q-P` | **RESOLVED** — §5.1; parts (a) and (b) answered by `POB-28` points 1–7 |
| `Q-P`(c) | **carried forward** as residual `R-P28-1` (ambiguous-mobile disambiguation), not claimed resolved |
| `Q-A`, `Q-O`, `Q-S` | **OPEN** — unchanged by the approval |
| Implementation authorised | **`WPA-1` only**, and it is strictly read-only |
| Deployment authorised | **none** — `.clinerules` §15 is not engaged by this approval |
| Evidence level | **unchanged**: the design remains `DESIGNED · STATIC ONLY`; approval is a decision, not a measurement |

### 9.1 `GATE-ARC` — verdict **PASS** (2026-12-11)

| Criterion | Evidence in this document | Verdict |
|---|---|---|
| Architecture approved as a design | this section, §9 | **PASS** |
| Every open question resolved **or** recorded open | `Q-P` resolved (§5.1); `Q-A`, `Q-O`, `Q-S` open and named (§5); `Q-P`(c) carried as `R-P28-1` | **PASS** |
| Approval names what it does not authorise | rows "Implementation authorised" / "Deployment authorised" above; `POB-28` §C | **PASS** |
| Decisions recorded in a register under a unique identifier | `POB-28`, allocated once, cited from V1.3.3 line 17, from §5.1 and from here | **PASS** |
| Content history preserved | V1.0–V1.3.2 untouched; V1.3.3 amended **additively only** (line 17 overlay) — no design line rewritten, no predecessor overwritten | **PASS** |
| Nothing claimed that was not verified | no test, migration, endpoint or screen is reported as built; `WPA-1` evidence is separated into its own report | **PASS** |

**`GATE-ARC: PASS`.** The gate is a documentation gate. It does not advance `GATE-TESTDB` or `GATE-PROTECTED-FE`,
which remain as the VS-01 report records them.

### 9.2 What this approval does **not** mean

- **It does not make the design built.** No `WPA` package other than the read-only `WPA-1` is authorised; `WPA-2`…`WPA-13`
  still need their own authorisation and, for `WPA-7`/`WPA-13`, `Q-A` and `Q-S`.
- **It does not authorise data.** The 1,720 accounts without a mobile (§5.1) stay as they are: no backfill, no schema
  constraint, no seed, no reset. `Q-P`(b) sets the policy; the data act needs its own approval.
- **It does not authorise a deployment** and engages nothing in `.clinerules` §15.
- **It does not close the route-level gaps.** `WPA-1` measured **28** authenticated routes that decide no capability;
  the approval of the architecture does not fix them, it makes them work to fix.

### 9.3 Documentation observation, recorded rather than silently repaired

While appending §5.1 and §9, the pre-existing text at the end of §6 was found to be a **broken sentence
fragment** (`… identifier*; it does not redesign identity.`), left from an earlier edit, and §7 contains a
stray control-character line (`C\u000717`) before `## 1. Purpose and method`. Neither is corrected here: this task
is an approval record, and rewriting narration is not an approved act. Both are reported to the Product Owner
as cosmetic defects of this matrix. Neither affects a verdict, a count or a citation.



