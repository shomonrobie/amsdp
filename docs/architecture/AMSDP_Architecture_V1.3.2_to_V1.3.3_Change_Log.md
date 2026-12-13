# AMSDP — Architecture V1.3.2 → V1.3.3 Change Log

**Document ID:** `AMSDP_Architecture_V1.3.2_to_V1.3.3_Change_Log`
**Version:** 1.0
**Date:** 2026-12-11
**Author:** Cline (agent), on the Windows development workstation
**Applies to:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md`
→ `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md`
**Decision authority for every substantive change below:** **`POB-27`** — the Product Owner's mandatory-mobile and
SMS-first authentication instruction of 2026-12-11, recorded at
`docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md`
**Status of this log:** **`RECORDED`** — it describes changes made; it approves none of them
**Status of V1.3.3:** **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**
**Evidence level:** `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`

---

## 1. Method, and how to read this log

V1.3.3 was produced by **copying V1.3.2 byte-for-byte** and then editing the copy. V1.3.2 was never opened for writing,
never moved and never renamed; its integrity was measured before and after (§7.1). That means every change below is a
**diff-visible edit to a known predecessor**, not a rewrite, and the log can state what each edit replaced.

The log is organised by **decision requirement**, not by file order, because a single requirement of `POB-27` reaches
several sections. Each register row gives: the section, what it said in V1.3.2, what it says now, and why the change was
forced. Nothing was changed that `POB-27` does not reach — except the cross-references that would otherwise have become
false, which are listed separately in §3.7 and in §6.

**Three rules were applied throughout, and they explain most of the shape of the diff:**

1. **Supersede by annotation, never by deletion.** Where V1.3.2 stated something `POB-27` withdraws, the text is
   corrected *and* the withdrawal is recorded — §A.2c's revision history, §W.1's `POB-23` row, §W.2's `D-5.2` row and
   §A.2d's addendum all keep the old position visible and marked. History is evidence; deleting it would destroy the
   audit trail (`.clinerules` §3, §11).
2. **State the requirement once, then refer to it.** `POB-27`'s four separate facts live in **§I.3.1**; the delivery
   boundary lives in **§I.3.2**; every other section points at one of the two instead of restating them differently.
   V1.3.2's central defect was the same fact stated in several places in several ways.
3. **Invent nothing.** No provider is named, no OTP length or TTL is stated, no `NOT NULL` constraint is asserted over a
   column that is nullable today, and no existing account is declared migratable. Every such gap is routed to §W.6
   (`Q-A`, `Q-O`, `Q-P`, `Q-S`) as an open Product Owner decision.

## 2. Scale of the revision

| Measure | V1.3.2 | V1.3.3 | Delta |
|---|---|---|---|
| Bytes | 335,662 | 376,097 | **+40,435** |
| Lines | 3,550 | 3,826 | **+276** |
| Line endings | CRLF throughout (3,550) | CRLF throughout (3,826) | unchanged convention |
| SHA-256 | `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498` | `19442DC1098F513C8E6D811600D4D3439200FE84C8865C5177A30A5D89FC32DB` | — |
| `git diff --no-index --numstat` | — | — | **446 insertions / 170 deletions** |

**How each figure was produced.** Byte counts from `Get-Item`; line and CRLF counts from `[IO.File]::ReadAllText` and a
`[char]13+[char]10` match count; hashes from `Get-FileHash -Algorithm SHA256`; insertions/deletions from
`git --no-pager diff --no-index --numstat` between the two files. Insertions minus deletions (**446 − 170 = 276**) reconciles
exactly with the line-count difference (3,826 − 3,550), which is the check that the file was copied and edited rather than
regenerated.

**These figures were re-measured after the last edit to V1.3.3 and supersede every earlier figure in this session.** The
first measurement (373,755 bytes / 3,811 lines / 427 insertions / 166 deletions) was taken before the final four edits
(§A.2c addendum, §M.4 paragraph, §T `T-11`, restored §A.3 heading) and before the last sweep (§S row, §V rows, §U.2 mapping
row). A recorded figure that no longer matches the file is worse than no figure, so the table is stated once, here, against
the final artefact.

**The largest single addition is §I.3.2** (the SMS delivery boundary — **1,128 words** measured on the final V1.3.3), not a
wording change: V1.3.2 had no delivery boundary at all, because under `POB-23` the mobile was optional.


---
## 3. The change register

Every edited region is listed below in document order, grouped by the requirement that forced the change. **A row that
says "replaced" quotes the V1.3.2 wording as the diff shows it**; where the change was structural (a new subsection, a
rewritten table) the row describes the shape instead of quoting a fragment.

### 3.1 Document control — §A front matter, §A.1, §A.3, §A.6

| Region | V1.3.2 | V1.3.3 | Why |
|---|---|---|---|
| Front matter, `Document ID` / `Version` | `..._V1.3.2`, "1.3.2 (Revision 6)" | `..._V1.3.3`, "1.3.3 (Revision 7)" | a new versioned file, never an overwrite (§A.1) |
| Front matter, `Predecessor` | named V1.3.1 … V1.0 | names **V1.3.2** as Revision 6 and keeps V1.3.1 … V1.0 behind it, all marked *preserved unchanged* | the chain must show six preserved precedents, not five |
| Front matter, `Decision authority` | the 10 December 2026 baseline plus the four correction instructions | **`POB-27`** named first, with the explicit sentence *"This revision creates no PO decision of its own"* | `POB-27` is the authority; the agent recorded it, it did not decide it |
| Front matter, `Correction scope` | scope `D` — one contact-verification **wording** inconsistency | scope **`E`** — mandatory mobile and SMS-first authentication, with the list of corrected sections and the *"no provider is selected, no SMS delivery is implemented"* disclaimer | the change is no longer a wording correction; it changes the identity requirement |
| §A.1 row 6 (V1.3.2) | "**This document.**" — status `REVISED — AWAITING PRODUCT OWNER APPROVAL` | V1.3.2 becomes a **superseded precedent**: *"its wording correction stands, its decision content (mobile optional, email the MVP alternative) does not"*, marked *never approved* | history is annotated, not rewritten — and a partial supersession is stated as partial |
| §A.1 row 7 (V1.3.3) | — | new row: **This document**, listing what Revision 7 applies and what remains deferred | the revision history must name the revision a reader is holding |
| §A.1 closing paragraph | "V1.0, V1.1, V1.2 and V1.3 remain in the tree … All **five** remain the historical evidence" | six precedents (V1.0 … V1.3.2), *"V1.3.3 is a new versioned file: it was created as a **byte-copy of V1.3.2**"* | the copy-not-rewrite method is the evidence that nothing was silently regenerated |
| §A.3 **Authority and precedence** | heading + precedence table + the "code vs document" paragraph | **provisional loss, then restored** — see §5.1. The content is byte-identical to V1.3.2 | a self-review found the heading had been consumed by the §A.2d insertion; a section heading is not optional |
| §A.6 "How to read this revision" | rows pointing at `..._V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md` for the current correction; row *"What changed from V1.3.1 and why"* | **`POB-27`** row now points at the decision record **Part C** *and* the **V1.3.3** reconciliation matrix, with the V1.3.2 matrix retained as historical; a new row *"What changed from V1.3.2 and why"* points at this log, and the V1.3.2 log is retained as historical | the reading map must reach the current artefacts first and the historical ones second |


### 3.2 §A.2c — the Revision-6 record, annotated but not rewritten

`POB-27` withdraws the position §A.2c was written to defend, so §A.2c had to be handled without being falsified. Two
edits, both annotations:

1. **The recorded direction is struck through, not deleted.** V1.3.2 read *"the direction as Revision 6 understood it is
   settled and is **not** re-decided here: the **mobile number is optional**, **mobile OTP is the preferred
   Bangladesh-facing verification channel**, **email verification is the MVP alternative**, and **no verification
   provider has been selected**"*. V1.3.3 keeps all four statements inside `~~…~~` and adds, in bold, *"(all four
   statements SUPERSEDED by `POB-27`: mobile is mandatory for every AMSDP user account; SMS OTP is required for signup
   and login; email is neither an alternative nor a fallback; and no SMS provider has been selected or configured —
   §A.2d, §I.3.1, §I.3.2)"*. The five-row `D/1`…`D/5` finding table is **unchanged**: what Revision 6 *found* remains
   true, and §I.3.1/§I.3.2 are the fix it pointed at.
2. **A Revision-7 addendum** records that the closing sentence of §A.2c — *"the sentence 'email is the MVP alternative'
   was already correct wherever it appeared"* — is precisely what `POB-27` withdraws, and that the "checked and
   deliberately left unchanged" paragraph beneath it describes **Revision 6's** decision, not the current state, because
   Revision 7 also revised the §W.1 `POB-15`/`POB-23` rows and the §W.6 `Q-A` entry (§3.7, §3.23).

### 3.3 §A.2d — the new subsection (47 lines, the largest single block)

**New**, inserted between §A.2c and §A.3. It contains, in this order: the eight `POB-27` points; the supersession
statement (what of `POB-15`/`POB-23` is withdrawn and what survives — contact verification before activation and
staff-assisted workflows not being blocked both survive, now as *mobile* verification); a **nine-row scope table** naming
every principal class with two separate columns — *mobile required* and *SMS OTP required for signup and login* — including
the **patient with an account** (bound) and the **patient record with no account** (*"not imposed by `POB-27` … not
applicable"*), so that "every account" cannot be misread as "every row in `patients`"; and a closing pointer to §W.6 for
what `POB-27` could not decide. No provider, credential, OTP length, TTL or sender ID appears in it.

### 3.4 §B.3 — the five things the Product Owner most needs to know

Item 5 previously read *"…no verification provider is configured (`B-2`), so no channel can deliver … though email is the
MVP alternative (§I.3.1)."* It now states V1.3.3's position: **no SMS provider is configured**, there is **no alternative
channel**, and **account signup and login are not operational until `WPA-13` ships** — with the release-dependency
consequence stated in the summary a reader is most likely to quote out of context.

### 3.5 §G.2 — the data-model diagram, and the asterisk that had to be explained

Two edits, both to the identity plane's **stated meaning**, not its shape:

1. The diagram line `id, username, password_hash, display_name, email*, mobile*, locale, status,` became
   `id, username, password_hash, display_name, email*, mobile (MANDATORY — `POB-27`), locale, status,`.
2. A new paragraph — **"`mobile` deliberately carries no asterisk"** — states the nuance that makes the whole revision
   honest: the requirement is **documentary and enforced by the API** (`WPA-7` refuses to create an account without a
   mobile number), while the **column remains nullable** because no backfill has been run; making it `NOT NULL` is a
   `M-3b`-style schema change that needs existing rows enrolled first, and that enrolment ruling is **`Q-P`**. No
   `NOT NULL` claim is made that a backfill has not earned.

The asterisk notation in that diagram marks *additions this programme proposes*; making `mobile` an un-starred field is
therefore a claim that it is an existing requirement being enforced, not a new column — which is exactly what `POB-27`
makes it.

### 3.6 §I.2 — the staff registration workflow

The five-step table was rewritten because four of its five rows asserted an email path:

| Step | V1.3.2 | V1.3.3 |
|---|---|---|
| 1 — Request an account | "name, email **or** mobile, password, terms acknowledgement" | mobile is **required**; email is optional contact data and authenticates nothing |
| 2 — Challenge issued | "single-use, hashed token, 24 h TTL, `used_at`, `issued_at`, attempt counter" | the same mechanics, restated as an **SMS OTP** challenge to the canonical mobile; no channel is chosen by the caller |
| 3 — Verify | "staff: sets `email_verified_at` / `mobile_verified_at`" | **"No email verification path exists"** (`POB-27`): the consumed challenge sets `mobile_verified_at` and nothing else — `email_verified_at` has **no writer at all** in this revision |
| 4 — Resend | throttled per identity and per IP | unchanged, and always an **SMS** resend |
| 5 — Sign in | "`POST /api/v1/staff/login` (extended) … resolves identity by **verified** email/mobile" | identity resolves by **verified mobile** plus the identifier rules of §I.6; **SMS OTP is required at sign-in**, not only at signup |

The paragraph that followed — *"**Mobile is optional throughout** (`POB-23`): no route may require a mobile number before
an SMS provider and operational policy exist"* — is **replaced** by its opposite, which is `POB-27` rule 1 in §I.3.1. This
is the single most consequential replacement in the document: under it, a test that creates an account without a mobile
number is a **failing** test, not a passing one.

### 3.7 §I.3 → §I.3.2 — the contact-verification section, restructured

This is where most of the new text went. §I.3 keeps its heading and its provider-independent *intent*; everything inside it
that described two channels is now single-channel, and the section gained two subsections.

| Region | V1.3.2 | V1.3.3 |
|---|---|---|
| §I.3 opening paragraph | *"No email or SMS provider is configured in this repository … a **provider-independent adapter**, with **mobile OTP as the preferred Bangladesh-facing channel** and **email verification as the MVP alternative**"* | the same opening, rewritten to state that **SMS OTP is the only authentication channel**, that no provider is configured, and that preference-alternative-availability selection are no longer three facts about two channels |
| §I.3 channel table | `VerificationChannel` interface with **four** implementations — "`smtp` (email), `http_api` (SMS gateway), `console` (**development only**), `disabled`" | **`SmsDeliveryPort`** with one required implementation (deferred), `console` for `development` only, and `disabled` — and the table now says what each may **not** do, which is the boundary of §I.3.2 |
| §I.3 workflow / SQL | verification pseudocode with an `email` branch and an `email_verified_at` write | the same pseudocode with the email branch **removed and commented as removed**: *"— NO email branch exists: this workflow never writes `email_verified_at`, and an email is never an alternative and never a fallback (§I.3.1 rule 3, §I.3.2, §W.6 Q-O)"* |
| §I.3 masking example | an email mask, `a***@e***.com` | a **number** mask, `+8801****6789` — the only destination form this design ever masks |
| **§I.3.1** | "Preference, availability and provider selection are **three** separate facts" | renamed and rewritten: **"Four separate facts: the requirement, the boundary, the implementation and the readiness"** — see below |
| **§I.3.2** | did not exist | **new**, 1,128 words: the SMS delivery boundary (§3.8) |

**The old §I.3.1 kept three facts apart because the Product Owner's problem in Revision 6 was that they had been collapsed
into one. `POB-27` makes a fourth fact necessary**, and this is the most important structural insight in the revision:

| Fact | Settled by | Status |
|---|---|---|
| 1 — the approved **product requirement** (mobile mandatory, SMS OTP required, email never a fallback) | `POB-27` | `SETTLED — CONTROLLING` |
| 2 — the designed **integration boundary** (the port, its contract, the split) | this revision, §I.3.2 | `DESIGNED — STATIC ONLY` |
| 3 — the deferred **provider implementation** | `POB-27` points 5–6, `Q-A`, `B-2` | `DEFERRED — NOT IMPLEMENTED` |
| 4 — **release readiness and end-to-end verification** | §V, §Q, §Z.3, `.clinerules` §7 | `NOT READY — NOT TESTED — NOT VERIFIED` |

The requirement does not depend on the boundary, the boundary does not depend on the provider, and the provider does not
depend on the readiness claim — so **"no SMS provider is configured" cannot be used to soften the requirement, and a
designed port cannot be reported as an implemented one**. Six checkable rules follow, including the one that matters most
for code review: *"no route, form, validation rule, seed, fixture, flag or workflow may treat a mobile number as optional,
and no account may be created without one"*.

### 3.8 §I.3.2 — the new delivery boundary

**New subsection. Nothing in it is implemented, tested or verified, and the subsection says so in its first line.** It
contains seven numbered parts:

1. **Where the boundary runs** — a two-row responsibility table: the identity module generates, salts, hashes, stores,
   expires, counts, compares, consumes and decides; the provider module *only* delivers and reports a result. Neither may
   do the other's job, and only the port crosses.
2. **The designed contract** — `SmsDeliveryPort.send(destination_e164, code, purpose, correlation_id, timeout_seconds)`
   and a `DeliveryResult` whose outcome set is `delivered | accepted | rejected | invalid_destination | auth_failed |
   timeout | unavailable`, with the explicit statement that **`accepted` and `delivered` mean neither that the user
   received the message nor that anything is verified**.
3. **Behaviour per outcome**, including the rule with no exception: on `unavailable` or no provider, the flow **fails
   closed** at `503 CHANNEL_NOT_CONFIGURED` outside `development` and **nothing is substituted**. That is the sentence
   that implements `POB-27` points 4 and 7.
4. **Recording without exposing the OTP** — what is recorded (masked destination, `destination_hash`, outcome, redacted
   error class, latency, attempt number, two append-only audit event names) and what is never recorded (the code, its
   salt, an unmasked destination, credentials, provider bodies).
5. **Retry, resend and invalidation** — one live challenge per `(namespace, owner, purpose)`, resend supersedes,
   single-use consumption, throttles. **Every numeric value is marked as an unapproved designed default and routed to
   `Q-S`**; nothing is invented.
6. **What the provider module's own package must contain** when separately authorised — including *"its own authorisation:
   separate from this architecture's approval, separate from `WPA-1`, and separate again from any deployment"*.
7. **The claims it forbids** — the only accurate statement until the module ships: *"the SMS delivery boundary is designed;
   no provider is selected or implemented; signup and login are not operational."*

### 3.9 §I.4 — abuse and enumeration controls

Three rows of the control table were rewritten, and three were added:

| Control | Change |
|---|---|
| Verification spam / one-live-challenge | kept, and now states that staff and patient owners are **separate namespaces**, so two owners with an identical identifier value never collide (`uq_challenge_live_owner`) |
| Verification replay | now "single-use hashed **code** + `consumed_at` + TTL + **atomic consumption**" — *token* became *code*, because the artefact is now an SMS OTP |
| **Duplicate identity** | replaced "unique index on the normalised identifier" with: the **canonical mobile** is the authenticating one (`POB-27`); a normalised email index is retained **for contact uniqueness only and confers no authentication** |
| **SMS pumping / toll fraud** (new) | sends only to the canonical mobile of an account or pending registration; per-mobile and per-IP send caps; **no endpoint may send to an arbitrary number** and no channel may be chosen by the caller |
| **OTP brute force** (new) | `attempts`/`max_attempts`, constant-time compare, uniform `400 INVALID_CODE`, single use, expiry — with the numeric limits explicitly routed to `Q-S` |
| **Number recycling / SIM swap** (new) | *"an OTP proves possession of the number at that moment, never identity"*; a verified mobile is not a verified person, and doctor proofing stays separate (`POB-26`, §I.8) |
| **Channel downgrade** (new) | *"there is no downgrade path: no email, password-only or console substitution exists"*, and the channel is checked at startup rather than chosen per request |
| **Enumeration through delivery outcomes** (new) | a delivery failure is indistinguishable by the caller from a success; `503` only when the channel is globally absent |

The first three rows are the ones an implementer of `WPA-7` would otherwise get wrong by carrying V1.3.2 forward: a
*verified email* satisfies no predicate, and a duplicate email is a **contact** collision, not an authentication one.

### 3.10 §I.5 — provider configuration, names only

The configuration table was rebuilt around one channel:

| Key | V1.3.2 | V1.3.3 |
|---|---|---|
| `AMSDP_VERIFICATION_CHANNEL` | `smtp`, `http_api`, `console`, `disabled` | `sms` \| `console` (**development only**) \| `disabled` — *"**`sms` is the only value under which signup or login may complete**; the former `smtp` value is no longer an authentication channel"* |
| `AMSDP_SMTP_*` | the MVP channel's credentials | **retained but re-scoped**: "transactional email relay — **contact data only, never an authentication or activation channel**", present *only if* `Q-O` retains an email purpose |
| `AMSDP_SMS_PROVIDER`, `_API_KEY`, `_SENDER_ID` | "SMS gateway, optional" | **required** when `channel=sms`, with *"names only: no provider is selected, and no value for these keys exists in this repository"* |
| `AMSDP_VERIFICATION_TTL_MINUTES`, `AMSDP_VERIFICATION_TIMEOUT_SECONDS` | present | present, with the TTL marked a **designed default, not a PO-approved value** (`Q-S`) and the send timeout named as the port's `timeout_seconds` (§I.3.2) |

**No value, host, vendor or credential is stated anywhere in the table.** Retaining the SMTP *names* while removing their
authentication role is deliberate: an implementer who finds the names must also find the sentence that forbids using them
to authenticate.

### 3.11 §I.6 — identifier login, uniqueness and namespaces

The heading gained `` (`POB-27`) ``. The section now states: the **verified mobile** is the authenticating identifier for
every account that can authenticate; **username compatibility** is kept for existing rows; **email is contact data that
authenticates nothing and resolves nothing**; the login-resolution rules are deterministic and stated once; and the
duplicate-identifier rules are the ones §I.4's duplicate row enforces in the schema. What did **not** change is the
namespace model itself — `POB-20`/`POB-22`/`POB-23`'s identifier semantics stand, narrowed to mobile.

### 3.12 §I.7 — patient accounts and self-service (many small edits)

§I.7 is the longest identity section, and `POB-27` reaches it in small places rather than one big one. The pattern is
consistent: wherever V1.3.2 said *"verified contact"* or *"email or mobile"*, V1.3.3 says **"verified mobile"**, and where
the patient account's schema named an identifier it was narrowed. The three edits that carry real weight:

1. **§I.7.1 — the requirement and its limit, stated together.** *"A verified mobile is required before activation
   (`POB-27`, superseding `POB-15`) — and it is not the only requirement: activation also requires **one confirmed patient
   record**"*, so a verified mobile with no match, or with several, leaves the account `pending_patient_link`. Immediately
   after: *"**The mandate attaches to accounts, not to patient records.** A patient registered at the desk by staff without
   a patient account is a **patient master record**, not a user account, and §A.2d's scope table does not impose an OTP on
   that workflow."* This is the sentence that prevents the most plausible misreading of `POB-27`.
2. **§I.7.2 — the schema's meaning narrowed without inventing a column.** *"`identifier_kind` is `'mobile'` only, guarded
   by `ck_patient_identifier_kind`, because a patient account whose authenticating identifier was an email address would be
   an account that cannot be activated under `POB-27`"*; `contact_verified_at` is set **only** by a consumed **SMS**
   challenge, so `ck_patient_active_requires_link` now means *"active implies a verified **mobile**"*. **No email column is
   added**: whether AMSDP stores a verified contact email at all is `Q-O`, and inventing the column here would pre-empt it.
3. **§I.7.5/§I.7.6 — unchanged in substance.** The five-state lifecycle, the linkage outcomes, the activation predicate and
   the staff-confirmation operation keep their V1.3.2 design; only the contact whose verification is required changed. That
   is deliberate: `POB-27` is an identity decision, not a patient-lifecycle decision.

### 3.13 §I.8 — doctor proofing

One clause was narrowed: the sentence that contrasted BMDC proofing with the *verified contact* now contrasts it with the
**verified mobile**, so the two mechanisms stay explicitly separate (`POB-26`). **A verified mobile is not proof of
professional identity**, and this section already said so.

### 3.14 §J.6 — duplicate and abuse policy

One row: *"Duplicate verified **identifier** — refused; one identity per normalised email/mobile (`M-3b`)"* became *"one
identity per **canonical mobile**, and per normalised email only where one is recorded — the mobile is the authenticating
identifier, the email authenticates nothing"*. The rest of the table — duplicate name allowed, duplicate code impossible,
one-managed-organisation, idempotent replay, `RK-3` residual risk — is unchanged.

### 3.15 §M.4 — the unauthenticated surface

The four-write paragraph is kept (it describes signup, verification and resend for the two principal planes), and a new
paragraph was added because `POB-27` makes the surface wider than V1.3.2 did: **sign-in itself now requires an OTP**, so
each plane gains a *request-a-code* and a *submit-the-code* endpoint, unauthenticated and write-shaped. Their **paths are
deliberately not fixed in this revision** — the paragraph states their settled properties instead (unauthenticated, `POST`,
throttled per IP and per identity, uniform responses, fail-closed `503`, no route that accepts an email as an
authenticator) and assigns them to `WPA-7`'s scope rather than inventing a new package.

### 3.16 §N.2 — the migration list

The `M-3b` row was extended, not restructured: the challenge table, `ck_challenge_one_owner`, the FK deferred to `M-13`,
`consumed_at`, `superseded_at` and `uq_challenge_live_owner` are unchanged; the two verification columns are unchanged in
*shape*; and the row now carries the `POB-27` sentence — *"the mobile is the only authenticating identifier for every
account, and the email index is retained for contact uniqueness only and confers no authentication"*. **No new migration was
### 3.17 §O — the work-package order table

Row `O-1` ("login against a global identity") said the login page accepts *email, mobile or username*. It now reads:
**mobile + SMS OTP** (`POB-27`), the username remains accepted as an identifier for existing accounts, and **email never
authenticates**. The row keeps its owner-file warning (`pages/login.js` is owner-authored, untracked), and §U.1's deferral
note was extended so the work is not lost: *if* `pages/login.js` must accept a mobile identifier and the SMS-OTP step, that
is a **separate approved edit of an owner file**, not a side effect of any package. No other row changed, and no package was
added, split or merged.

### 3.18 §Q.2 — the test matrix

The `WPA-7` row gained eight named tests, all of them asserting the *absence* of the old behaviour rather than the presence
of a new one: `test_registration_without_mobile_is_rejected`, `test_no_email_activation_path_exists`,
`test_unverified_email_confers_no_authentication`, `test_sms_unavailable_fails_closed_503`,
`test_delivery_failure_is_not_verification`, `test_login_requires_a_consumed_sms_challenge`, `test_resend_is_sms_only`,
`test_otp_is_never_logged_or_audited`. `WPA-13`'s row keeps its contract-test-only shape. **All of it remains DESIGNED —
STATIC ONLY**: naming a test is not writing it, and no test in this table has been executed.

### 3.19 §S — withdrawn vs deferred, and the residual capabilities

One row was **added**: *Email verification as an authentication or activation channel — **WITHDRAWN, not deferred***, with
the reason a reader needs (deferral implies it returns; this does not) and the `Q-O` pointer that keeps the non-authentication
question open. No existing §S row was deleted or downgraded — the password-reset row still needs *the same channel as
verification*, which now means **SMS**, and it remains `DEFERRED`. The distinction matters for planning: §S is where a reader
looks for *what is still coming*, and an item that will never come does not belong in that list unqualified.

### 3.20 §T — threat model

The `T-11` row was rewritten from a token-replay entry to **"Verification replay / OTP brute force"**, and its mitigation
column now names the mechanism `POB-27` forces: a **hashed, salted, single-use** SMS OTP; a **stored attempt counter** with
a maximum; **constant-time comparison**; and **resend supersedes rather than duplicates**. The previous row's SMTP/token
wording would have described a channel that no longer exists, and an implementer reading only §T would have built the wrong
thing. No other threat row changed; `T-9`'s no-plaintext-PHI rule and the masking rows stand.

### 3.21 §U.2 — packages `WPA-7`, `WPA-13` and `WPA-15`

Four rows were rewritten (the three packages plus the revision-mapping row) and §U.1's deferral note extended.

| Package | What V1.3.3 says |
|---|---|
| `WPA-7` | challenge mechanism **behind `SmsDeliveryPort`**; **verified mobile as the only login identifier (`POB-27`)**, username compatibility for existing accounts, **email retained as contact data that authenticates nothing**; mobile mandatory at registration |
| `WPA-13` | renamed in-place to **"SMS provider module"**, described as *"the delivery port, not a channel choice"*: the port and its outcome enum, the adapter for whichever provider `Q-A` selects, the startup self-check, the in-memory fake, masked-destination attempt recording — **no OTP secret stored or logged**. *"An SMTP adapter is **not** part of this package"* |
| `WPA-15` | patient completion branch requires **the SMS provider module `WPA-13`** for the `VERIFIED` state; `Q-P` governs accounts already in existence without a mobile |
| revision mapping | `WPA-13`'s gloss changed from *verification channel* to **SMS provider module** — the same package identity, so no package was renumbered and no register row is invalidated |

`WPA-13` was **not** renumbered, reopened or given new scope; it was re-scoped from *"a channel chosen later"* to *"the only
channel, provider pending"*. `POB-27`'s claim that the module is a **release dependency** is what makes that distinction
load-bearing: `B-2` was already `OPEN`, and it now blocks **every** sign-in, not merely first-time verification.

### 3.22 §V — acceptance criteria

Three acceptance rows changed, and they are the operational test of whether anyone actually read `POB-27`:

| Row | V1.3.2 | V1.3.3 |
|---|---|---|
| `WPA-7` | *"works end to end **with a configured channel**"* | *"works end to end **with the SMS provider module (`WPA-13`) implemented, configured and tested**"*; *"a registration submitted with **no mobile number is refused**, and no request, flag or fixture substitutes an email for it"* |
| `WPA-13` | "the adapter is selected by configuration…" | the module **implements `SmsDeliveryPort` and nothing else** — it cannot mint, store, compare or consume a code and touches no identity table; **`accepted` is never reported as delivered and neither is reported as verified** |
| `WPA-15` | *"with it **on** and a channel configured, a **verified patient**…"* | *"with it **on** and **the SMS provider module (`WPA-13`)** configured, a patient **whose mobile is verified**…"* |

The phrase *"with a configured channel"* was the single most dangerous string in V1.3.2's acceptance table: it is satisfiable
by an SMTP relay, which `POB-27` forbids. Every one of these rows is an acceptance criterion, not evidence — nothing here has
been tested.

### 3.23 §W — decisions, blockers, open matters

This is the section that tells a reader *what is settled*. Five sub-parts changed:

**§W.1 — two rows revised, one added.**
- `POB-15`: *"~~mobile preferred, email MVP~~ (that clause is **superseded by `POB-27`**, §I.3.1)"*; the verified mobile is the
  gate. The row is annotated, not deleted, so the earlier decision stays readable.
- `POB-23`: *"~~Mobile optional; email is the MVP alternative~~ — **SUPERSEDED by `POB-27` on 2026-12-11**"*, with the
  consequence stated in the same cell.
- **`POB-27`** added as its own row: *"Mandatory mobile for every account; SMS OTP for signup and at sign-in; no email
  fallback; provider module deferred but a release dependency"*, with the pointer to the decision record
  (`docs/decisions/AMSDP_POB-27_...Decision_Record_V1.0.md`) and to §A.2d, §I.3, §W.6.

**§W.2 — two ledger rows qualified.** `D-5` now says *verified **mobile** becomes the login identifier and the SMS OTP is
required **at sign-in***, the username keeps working, email confers no authentication. `D-5.2` ("is mobile required or
optional?") now records that `POB-23`'s answer is **WITHDRAWN** and that the question is answered by `POB-27` — leaving a
WITHDRAWN answer visible is the point: the old answer is why the code, the schema and the test names point the wrong way.

**§W.5 — `W-3` rewritten.** *"No SMS provider module exists (`B-2`)"* now says: under `POB-27` there is **no alternative
channel**, so without the provider **nobody can complete sign-up and nobody can sign in** — a strictly larger exposure than
V1.3.2's *"verification cannot complete"*.

**§W.6 — four open matters, and the honest label on each.** `Q-A` (which provider), `Q-O` (does the retained `email` column
have *any* authorised purpose), `Q-P` (three account-and-number questions, including whether password **and** OTP are both
required at sign-in) and `Q-S` (the OTP policy numbers). Each states what is decided, what is not, and what it does **not**
block. None of the four blocks authoring, static review or this document's approval; all four block a `VERIFIED` state.
`B-2` was rewritten to say the provider is a **release dependency**, not an enhancement, and that an SMTP relay cannot
satisfy it; `B-4` (`pages/login.js`, owner-authored) now names the **mobile + SMS-OTP** form.

### 3.24 Sections reviewed with no change — recorded deliberately

A change log that lists only its edits cannot be used to check that a switch went through. These sections were read against
`POB-27` and **needed no edit**, and each is recorded with the reason:

| Section | Why it needed nothing |
|---|---|
| §Z (closing statement) | it makes no channel claim and names no identifier; nothing in it is contradicted |
| §M.1–§M.3 | the handler inventory and the declared module gap are statements about the **code that exists**, not about the authentication channel; `POB-27` changes neither |
| §P (data-model overview) | it describes relationships and ownership, and the two verification columns it mentions keep their shape |
| §R (RBAC matrices) | roles, scopes and branch derivation are untouched by the choice of authenticating identifier |
| §L (frontend surface) | no page other than `pages/login.js` changes, and that file is outside the architecture's authority (§U) |

The absence of a change to `pages/login.js`'s description is **not** an omission: the file is owner-authored and untracked,
so V1.3.3 states what the form must accept (§I.6, §O `O-1`) and leaves the edit itself to a separate approval.

## §4 — Supersession summary

`POB-27` does not merely add a requirement; it **withdraws** two earlier ones. Both withdrawals are recorded by annotation
(strikethrough plus a dated sentence), never by deletion, so a reader can still see what the project used to require and why
the code looks the way it does.

| Superseded | By | Effect across the document |
|---|---|---|
| `POB-15`'s *"mobile preferred, email MVP"* clause | `POB-27` | email is removed as an MVP **authentication** channel; `POB-15`'s provider-independence requirement survives, satisfied by the SMS port |
| `POB-23`'s *"mobile optional; email is the MVP alternative"* | `POB-27` | the mobile becomes mandatory for every account that authenticates; the identifier-namespace model stands, narrowed to mobile |
| `WPA-13`'s framing as *"a verification channel chosen later"* | `POB-27` | the package is now the **SMS provider module**, and the identity programme is unreleasable without it |

**What `POB-27` did not change.** The tenant key, the nullability of `staff_users.mobile`, the migration ordering, the five
patient-account states, the org/branch isolation rules, the `404` discipline, the audit rules, the ownership of every table
and the package boundaries all stand. `POB-27` decides **which secret proves possession of which identifier**; it does not
redesign identity, and this revision was not an opportunity to.

**Severity of the reversal.** Two owner decisions — `POB-15` and `POB-23` — were each partly withdrawn on 2026-12-11, and
both had already been implemented *toward*: `M-3b`'s partial email index, the `smtp`/`http_api` channel values, the SMTP
credential names and the *"email or mobile"* login form all descend from them. Nothing in V1.3.3 pretends otherwise; the
divergence is reported as a defect (see §5) rather than smoothed over, because a reader who trusts V1.3.2 will build the
withdrawn path.

## §5 — Defects found, including one introduced and caught here

Two classes are recorded separately: defects **inherited from V1.3.2** (§5.2), which are the reason the revision was needed
beyond the decision itself; and defects **introduced during this revision and caught by self-review** (§5.1, §5.3), which are
the evidence that the review happened rather than a claim that it was unnecessary.

### 5.1 The §A.3 heading was lost and restored

The `§A.2d` insertion (§3.3) was made immediately above the `### A.3 Authority and precedence` heading, and the insertion's
replacement text ended without re-emitting that heading: the heading was **consumed**, so §A.3's content was left attached to
§A.2d with no title. Nothing was deleted and no sentence was lost, but a reader navigating by heading would have found §A.3
missing while its text sat under §A.2d — the worst kind of documentation defect, because the document still reads plausibly.

It was caught by re-reading the region after the edit, and the heading was restored at line 238 with its content untouched.
This is recorded rather than quietly fixed because it is the specific failure mode of the copy-then-insert method used
throughout: an insertion appended *before* a heading must re-emit that heading, and there is no mechanical guarantee that it
did. **The lesson applied to the rest of the session: every insertion whose anchor is a heading was re-read afterwards.**

### 5.2 Defects inherited from V1.3.2

These are contradictions or ambiguities that `POB-27` exposed. Each is fixed in V1.3.3 and each was live before it — a
reader, implementer or test author following V1.3.2 would have been misled, decision or no decision.

| # | Defect in V1.3.2 | Why it matters | Fixed at |
|---|---|---|---|
| `C-1` | §I.3 presented **SMTP (`smtp`) and an HTTP-API relay (`http_api`)** as interchangeable MVP channels | the decision removes both as authentication channels; a reader would implement the one thing `POB-27` forbids | §I.3.1, §I.3.2, §I.5 (§3.5–§3.10) |
| `C-2` | "**verified contact**" was used without saying *which* contact | the predicate `active ⇒ verified` was satisfiable by an email, which no longer authenticates | §I.7.1, §I.7.2, §I.6 (§3.11, §3.12) |
| `C-3` | acceptance said `WPA-7` works *"with a configured channel"* | satisfiable by an SMTP relay; the acceptance criterion contradicted the coming decision | §V (§3.22) |
| `C-4` | `T-11` described **token** replay against a token mechanism | the artefact is an OTP; the threat row named the wrong control set and would have produced the wrong implementation | §T (§3.20) |
| `C-5` | §W.2 `D-5` said mobile **is** the login identifier while `D-5.2` said mobile is **optional** | two adjacent ledger rows asserted opposites; an auditor could cite either | §W.2 (§3.23) |
| `C-6` | §O `O-1` described a login accepting **email, mobile or username** | the email option is withdrawn; the row would have sent an implementer to build it | §O (§3.17) |
| `C-7` | §I.4's duplicate-identity row implied a **verified email** was an authenticating identity | conflates a contact-uniqueness index with an authentication rule — exactly the confusion `POB-27` resolves | §I.4, §N.2 `M-3b` (§3.9, §3.16) |
| `C-8` | §U.2/§V called `WPA-13` a *"verification channel"* with no statement that it is **mandatory for release** | a reader could treat the module as an enhancement and ship an unusable identity programme | §U.2, §V, §W (`B-2`) (§3.21–§3.23) |

**`C-5` deserves a note.** It is not a wording slip: V1.3.2 carried `POB-23`'s answer (*"mobile optional, email is the MVP
alternative"*) in `D-5.2` while `D-5` already described a mobile-first login. Both rows were written in good faith, in
different revisions, and neither was reconciled. `POB-27` settles it by withdrawing the `D-5.2` answer, and `D-5.2` now shows
the withdrawal rather than a corrected assertion — a reader needs to know that the optional-mobile answer **existed**, because
it is the reason the current code and test names point the wrong way.

### 5.3 Other self-review corrections made before publication

| # | What was wrong | Correction |
|---|---|---|
| `S-1` | the `§A.3` heading consumed by the `§A.2d` insertion | heading restored, content untouched (§5.1) |
| `S-2` | the `§A.2c` addendum cited change log `§3.6, §3.7` for the `§W.1`/`§W.6` edits | corrected to `§3.23 and §3.7`; §3.6 is §I.2 and has nothing to do with the addendum |
| `S-3` | three cross-reference cells in the POB-27 decision record pointed at the wrong places (`§A.2e`, `§Z`) | corrected to `§M.2` and `§W.5 (\`W-3\`)` in the decision record itself |
| `S-4` | §V still said *"with a configured channel"* after §I.3 had been rewritten | three acceptance rows rewritten (§3.22) — the sweep had stopped at the design sections |
| `S-5` | §S listed no entry for the withdrawn email channel, so a planner would not learn it was gone | one WITHDRAWN row added (§3.19) |

`S-4` is the one that matters for method: the first pass edited §I, §J and §N, and the acceptance table three hundred lines
later still asserted the superseded behaviour. **Design sections and acceptance sections do not share a paragraph, so a
search for "email" and for "channel" had to be run across the whole document, not only across the section being edited.**

## §6 — Cross-reference repairs

`POB-27` moved content, so references had to follow it. Every reference introduced by this revision resolves **within
V1.3.3**; none points at the decision record, a report or a document outside the architecture except where the architecture
already cited it.

| Reference | State after this revision |
|---|---|
| `§A.2d` (scope of the mandate) | **new** — the authoritative statement of which accounts must have a mobile; cited from §A.1's requirement rows, §I.3.1, §I.7.1 and §W.1 |
| `§I.3.1` (the channel decision) | holds the requirement and the three anti-shortcut rules; cited by §I.4, §I.5, §I.6, §U.2 and §W |
| `§I.3.2` (the mechanism, seven parts) | the delivery-port design; cited by §I.4, §I.5, §M.4, §N.2, §U.2, §V, §W.5 (`W-3`) and §W.6 (`Q-A`, `Q-S`) |
| `§I.6` (identifier login) | the mobile-first resolution rules; cited by §O `O-1`, §V, §W.2 `D-5` |
| `§W.1` `POB-27` row | the single index entry for the decision; cites §A.2d, §I.3 and §W.6 |
| `§W.6` `Q-A` / `Q-O` / `Q-P` / `Q-S` | each is cited from the section whose work it blocks, not only from §W.6's own table |
| `§W.5` `W-3` | rewritten with `B-2`; §Z's closing statement needed no pointer and received none |

Two stale pointers were **removed rather than left to rot**: V1.3.2's §I.3 → §I.5 chain pointed at a *channel choice* that no
longer exists as a choice, and the §U.2 note that sent `WPA-13`'s channel decision to `POB-15` now sends providing-selection
to `Q-A`. A dangling reference is worse than no reference: it looks like evidence.

## §7 — Integrity measurements

### 7.1 The predecessor was not modified — before and after agree

The copy-not-rewrite method is only auditable if the source is provably untouched. V1.3.2 was hashed at the start of the
revision and again after the final edit to V1.3.3, and the two hashes are identical:

| Check | Before the revision | After the revision | Verdict |
|---|---|---|---|
| Bytes | 335,662 | 335,662 | unchanged |
| Lines (CRLF) | 3,550 | 3,550 | unchanged |
| SHA-256 | `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498` | `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498` | **identical** |

**A successor that edits its predecessor in place destroys the comparison it depends on**, and this revision's whole claim —
that `POB-27` changed these specific sentences and no others — rests on V1.3.2 still saying what it said. The unchanged hash
is the evidence for that claim; without it, the change register would be an assertion about a file nobody can check.

`V1.3.2` remains in place, is **not** deleted, is **not** marked `SUPERSEDED`, and is **not** corrected. It records what the
architecture said before `POB-27`, including the two clauses that decision withdraws.

### 7.2 The successor, measured once, against the final file

| Check | V1.3.3 |
|---|---|
| Bytes | 376,097 |
| Lines (CRLF throughout) | 3,826 |
| SHA-256 | `19442DC1098F513C8E6D811600D4D3439200FE84C8865C5177A30A5D89FC32DB` |
| `git diff --no-index --numstat` vs V1.3.2 | 446 insertions / 170 deletions |
| Reconciliation | 446 − 170 = 276 = 3,826 − 3,550 (**exact**) |
| `§I.3.2` length | 1,128 words |
| `§A.2d` length | 627 words |

The net addition is **276 lines and 40,435 bytes** for a decision that removes a channel and adds a boundary. Most of the
growth is two new subsections (§I.3.2, §A.2d), the six open matters in §W.6, and the acceptance and test-name rows that
would otherwise still describe email.

### 7.3 What these measurements do **not** establish

- **They are not verification of behaviour.** No code was written, executed or tested for this revision. Every status
  vocabulary item is preserved: the new content is `DESIGNED — STATIC ONLY — NOT TESTED — NOT VERIFIED — NOT ACCEPTED`, and
  `IMPLEMENTATION NOT AUTHORIZED` stands (§A, §W).
- **A hash proves the file did not change, not that it is correct.** It proves no post-measurement edit and, in §7.1, that
  the predecessor is intact.
- **Word counts are indicative.** They are whitespace-split counts used to size a subsection, not a measure of quality, and
  they are stated with the method that produced them because an unmethodical number is not evidence.
- **No claim is made about `pages/login.js`.** It is owner-authored and untracked; nothing in this revision read, diffed or
  modified it.

## §8 — Status of this revision

| Field | Value |
|---|---|
| Document produced | `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` |
| Decision implemented | `POB-27` (mandatory mobile, SMS-OTP at sign-up and sign-in, no email path or fallback) |
| Document status | `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| Evidence level | `DESIGNED — STATIC ONLY — NOT TESTED — NOT VERIFIED — NOT ACCEPTED` |
| Code changed | **none** |
| Predecessor | V1.3.2, intact, unmodified, not marked superseded |
| Open matters raised | `Q-A`, `Q-O`, `Q-P`, `Q-S` (§W.6) |
| Blockers that remain | `B-2` (no SMS provider module exists; release dependency), `B-4` (owner-authored login page) |
| Implementation authorisation | **NOT AUTHORISED** until the Product Owner approves this revision |

