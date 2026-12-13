# AMSDP — `POB-27`: Mandatory Mobile and SMS-First Authentication — Decision Record

**Document ID:** `AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0`
**Version:** 1.0
**Date of decision:** 2026-12-11
**Date recorded:** 2026-12-11
**Decided by:** the **Product Owner**
**Recorded by:** Cline (agent) — **recording act only**, on the Product Owner's instruction
**Authority created by this document:** **NONE** — it records a decision the Product Owner already issued; it does not
approve, authorise or implement anything
**Status of the decision:** **`APPROVED — PRODUCT OWNER DECISION (issued 2026-12-11)`**
**Status of this record:** **`RECORDED — PRODUCT OWNER DECISION (verbatim in substance, 2026-12-11)`**
**Applied in:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md`, §A.2d
and throughout
**Implementation:** **`IMPLEMENTATION: NOT AUTHORIZED`** — no code, schema, migration, configuration, test run,
deployment or publication is authorised by this record
**Evidence level of this document:** `RECORDED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`

---

## Part A — Recording notice

### A.1 What this document is

A durable record, inside the AMSDP document tree, of a **direct Product Owner instruction issued on 2026-12-11**. The
instruction changes the product's identity requirement itself: a mobile number becomes mandatory for every AMSDP user
account, and SMS OTP becomes the required authentication method for signup and login, with email expressly excluded as
an alternative and as a fallback.

It has five parts:

| Part | Contains |
|---|---|
| **A** | This notice — what the document is, and its own limits |
| **B** | The decision of record — the eight points of the instruction |
| **C** | What `POB-27` supersedes, and what it does not — row by row against `POB-15` and `POB-23` |
| **D** | What the decision obliges — architecture consequences, implementation gates and the release dependency |
| **E** | What the decision does **not** settle — routed to the open matters `Q-A`, `Q-O`, `Q-P`, `Q-S` |

### A.2 Source of record, and the one limitation it has

The instruction was issued by the Product Owner **in direct conversation with the agent on 2026-12-11**. Unlike the
10 December 2026 baseline — which was recorded from a file the Product Owner supplied, byte for byte, at
`docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` — **this instruction has no separate source file in the tree.**

The agent therefore states the limitation plainly rather than glossing it:

- **Part B is the agent's transcription of the eight points, in substance**, written to preserve each requirement
  completely and without softening it. It is **not** a byte-for-byte reproduction, because no byte-level source exists
  to reproduce.
- **No requirement was added, narrowed, merged, reordered or omitted** in that transcription, and every point is
  traceable to the Product Owner's words as received.
- **If any wording in Part B does not match the Product Owner's intention, the Product Owner's intention governs and
  Part B is to be corrected.** The agent does not claim authority over the decision's wording — only over the accuracy
  of its recording.
- **Part C, Part D and Part E are the agent's analysis, not the Product Owner's words.** They are marked as such and
  are subject to Product Owner correction in the same way.

### A.3 What this record does not do

It does **not** approve architecture V1.3.3, which remains **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**. It does not
authorise `WPA-7`, `WPA-13`, `WPA-15` or any other work package. It does not select an SMS provider, name a vendor,
state a price, configure a credential, or promise a delivery date. It records a requirement and the consequences that
follow from it, and it stops.

---

## Part B — The decision of record (`POB-27`)

The Product Owner's instruction of **2026-12-11**, in substance, as eight points:

| # | Point |
|---|---|
| **1** | A **mobile phone number is mandatory for every AMSDP user**. |
| **2** | **SMS OTP is the primary and required authentication method** for signup and login. |
| **3** | **Email is not an alternative** to the mandatory mobile number. |
| **4** | **Email verification must not be used as a fallback** that bypasses required mobile verification or SMS OTP authentication. |
| **5** | The **SMS provider module will be developed later** as a separate implementation package. |
| **6** | **No SMS provider has yet been selected or configured.** |
| **7** | Until that module is implemented, configured and tested, **SMS-dependent signup/login must not be represented as operational or complete**. |
| **8** | The future module must use a **provider-independent integration boundary**, so provider selection does not require redesigning the identity and authentication architecture. |

### B.1 Scope of "every AMSDP user" — as recorded, and as applied

Point 1 says **every AMSDP user**, without exception and without a role carve-out. The record applies it exactly that
way, and states the one distinction that is a matter of definition rather than of exemption:

| Principal | Is it an AMSDP user account? | Mobile | SMS OTP at signup and login |
|---|---|---|---|
| Platform administrator (`amsdp_admin`, legacy `super_admin`) | yes — separate identity plane | **required** | **required** |
| Organisation administrator (`org_admin`) | yes | **required** | **required** |
| Branch administrator (`branch_admin`) | yes | **required** | **required** |
| Receptionist | **account optional** (`POB-05`); if the account exists, this decision binds it | **required** | **required** |
| Floor assistant / doctor assistant | yes | **required** | **required** |
| Doctor | yes | **required** | **required** |
| Any other staff member, including the legacy `staff` role | yes | **required** | **required** |
| Patient **with a self-service user account** (`patient_accounts`) | yes, where self-service is enabled (`POB-13`) | **required** | **required** |
| A `patients` **record with no user account** (created by staff) | **no** — it is a patient record, not a user account | **not imposed by `POB-27`** | **not applicable** |

**The last row is a definition, not an exemption.** `POB-27` governs *accounts*, and a staff-created `patients` row is
not an account. The moment a patient holds an AMSDP user account, every point above binds that account exactly as it
binds an administrator's. **No principal class is exempt**, and no path — platform, tenant, branch, self-service or
legacy — may be implemented with an email-only or mobile-less account.

---

## Part C — What `POB-27` supersedes, and what it does not

`POB-27` is the Product Owner's most recent instruction on this subject, so it governs. It supersedes **specific
phrases** of two earlier rulings and leaves the rest of each ruling standing, unchanged. Both earlier records are
**preserved unchanged** — nothing was edited in
`docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`.

### C.1 `POB-15` — Contact verification (baseline, 2026-12-10)

Recorded wording, quoted from that baseline (Part B, `POB-15`):

> "Use a provider-independent adapter design. Mobile OTP is a preferred Bangladesh-facing channel; email verification
> is an MVP alternative. Do not bind to a specific SMS provider before due diligence. Verified contact is required
> before activating patient self-service accounts. Walk-in registration and staff-assisted workflows must not be
> blocked solely because a patient lacks verified contact. Doctor credential verification is separate; BMDC verification
> may be used for doctors, with no general additional proofing requirement for all staff in MVP. Actual SMS provider
> selection remains open pending coverage, reliability, pricing, sender-ID and support review."

| `POB-15` component | Verdict under `POB-27` | Where it says so |
|---|---|---|
| "provider-independent adapter design" | **STANDS** — and is now *required* by point 8, not merely preferred | §I.3, §I.3.2 |
| "Mobile OTP is a **preferred** … channel" | **SUPERSEDED** — mobile OTP is not preferred, it is the **required** method for signup and login (points 1, 2) | §I.3.1 rule 1, §I.3.2, §T `O-1` |
| "email verification is an MVP **alternative**" | **SUPERSEDED and WITHDRAWN** — email is not an alternative (point 3) and email verification may not serve as a fallback (point 4). No email activation path exists | §I.3.1 rule 3, §I.4, §W.4 `WPA-7`/`WPA-13` |
| "Do not bind to a specific SMS provider before due diligence" | **STANDS**, reinforced by points 5, 6 and 8 | §I.3.2, §W.6 `Q-A` |
| "Verified contact is required before activating patient self-service accounts" | **STANDS** — and the contact is now the **mobile number** | §I.7.5, §I.7.6, `M-3b`, `ck_patient_active_requires_link` |
| "Walk-in registration and staff-assisted workflows must not be blocked solely because a patient lacks verified contact" | **STANDS** — unchanged. `POB-27` binds *accounts*, and a staff-created patient record is not an account (Part B, §B.1) | §I.7.1, §S |
| "Doctor credential verification is separate; BMDC … no general additional proofing requirement for all staff in MVP" | **STANDS** — unchanged, and not in tension: `POB-27` governs *authentication*, not professional credentialing | §I.8, §S |
| "Actual SMS provider selection remains open pending coverage, reliability, pricing, sender-ID and support review" | **STANDS** — provider selection remains **open** (point 6), and the module remains deferred (point 5) | §W.6 `Q-A` |

### C.2 `POB-23` — Mobile requirement (baseline, 2026-12-10)

Recorded wording, quoted in full:

> "Mobile is optional for staff onboarding in MVP while email verification is available. Do not require mobile before a
> provider and operational policy are selected."

| `POB-23` component | Verdict under `POB-27` | Where it says so |
|---|---|---|
| "Mobile is **optional** for staff onboarding in MVP" | **SUPERSEDED, in full** — mobile is **mandatory** for every AMSDP user account (point 1) | §A.2d, §M.2 (`staff_users.mobile`), §I.2, §I.3.1 |
| "while email verification is available" | **SUPERSEDED** — email verification is not an available alternative to mobile, and confers no authentication (points 3, 4) | §I.3.1 rule 3, §I.6, §T `O-1` |
| "Do not require mobile **before** a provider and operational policy are selected" | **NARROWED, not simply withdrawn.** The product requirement now stands independently of provider readiness: the **design** requires mobile (point 1), while **operational delivery** still depends on a provider that is not selected (points 5–7). What `POB-23` correctly anticipated is that SMS cannot be *operational* yet; its remedy — dropping the mobile requirement — is superseded, and the requirement is instead **implementation-gated** and **explicitly not claimed as operational** (point 7) | §I.3.1 (four separate facts), §I.3.2, `B-2`, §W.6 `Q-A` |

### C.3 The `D-5.2` architecture ruling

`D-5.2` was recorded in the architecture as "Mobile optional; email is MVP alternative", derived from `POB-23` and
`POB-15`. **`D-5.2` is withdrawn in its substantive content by `POB-27`**; its row in §W.2 is marked
`WITHDRAWN — superseded by POB-27`, preserved rather than deleted, and its subject matter is now governed by §I.3.1
and §I.3.2. The parent ruling `D-5` is **not** withdrawn: what survives is its operative half — the verified contact
becomes the login identifier — with "verified contact" now meaning a **verified mobile number**.

---

## Part D — What the decision obliges

### D.1 In the architecture

The decision is applied by architecture V1.3.3, and these are the obligations it creates there. Each is a
**requirement**, not a proposal:

| Obligation | Consequence | Where |
|---|---|---|
| Mobile is mandatory for every account | `staff_users.mobile` and `patient_accounts`' mobile are the account's identity anchor. `mobile` is documented as mandatory even though the column is **nullable today** — a `NOT NULL` constraint needs a backfill plan and is registered as `Q-P`, not invented | §A.2d, §M.2 |
| A mobile-less signup must be rejected | Registration without a mobile number is refused at the API, not merely at the UI. The refusal is a validation failure, audited as a denial, and the UI is never the safety boundary | §I.2, §K.3, §U.2 (`test_registration_without_mobile_is_rejected`) |
| SMS OTP is the required signup and login method | Signup completes only by consuming an SMS challenge; login resolves a **verified mobile** and requires a **consumed SMS challenge**. A password no longer suffices on its own (`Q-P`) | §I.3.2, §I.6, §T `O-1` |
| Email authenticates nothing | No email activation path exists; an email is optional contact data at most, its permitted purpose being `Q-O`. A verified email cannot activate, authenticate or authorise anything | §I.3.1 rule 3, §I.4, §I.6 |
| No fallback of any kind | When SMS cannot be delivered the system **fails closed** with `503 CHANNEL_NOT_CONFIGURED` (or an equivalent non-disclosing refusal). It never falls back to email, to a password-only path, or to a console channel outside `development` | §I.3.2, §W.5 (`W-3`), §P |
| Delivery is not verification | An accepted or delivered message proves nothing. Only a **consumed challenge** verifies. The OTP is never logged, never audited, never stored in plaintext | §I.3.2, §P (`T-20`…`T-25`), §U.2 (`test_delivery_failure_is_not_verification`, `test_otp_is_never_logged_or_audited`) |
| The retry path is SMS only | Resend re-sends SMS under throttle; it never offers "send by email instead" | §I.3.2, §U.2 (`test_resend_is_sms_only`) |
| Patient activation rules are unchanged in substance | A patient account still activates only after its contact is verified **and** its record linkage is resolved; the verified contact is now the mobile number | §I.7.5, §I.7.6 |
| The delivery boundary is designed once | §I.3.2 defines the provider-independent port and `SmsDeliveryPort`; no provider, protocol or credential appears in the architecture | §I.3.2, §W.5 (`WPA-13`) |

### D.2 The four facts that must not be conflated

The single most likely misreading of `POB-27` is to treat "the SMS provider module is deferred" as "mobile is optional
after all". §I.3.1 keeps the four facts apart, and this record endorses that separation:

| # | Fact | Status after `POB-27` |
|---|---|---|
| 1 | **The requirement** — mobile mandatory, SMS OTP required | **DECIDED** (`APPROVED`, this record) |
| 2 | **The delivery boundary** — a provider-independent port, designed in the architecture | **DESIGNED** — static only, no code |
| 3 | **The provider implementation** — a vendor adapter, credentials, sender ID, pricing | **DEFERRED** — a separate package (point 5); provider **not selected** (point 6) |
| 4 | **Operational readiness** — can a real user sign up or sign in today? | **NOT OPERATIONAL** and must not be represented as such (point 7) |

### D.3 The release dependency, stated plainly

Point 5 defers the *implementation*, and point 7 forbids claiming readiness. Together they produce a hard release
consequence that this record states on the Product Owner's behalf and in the Product Owner's own terms:

- **The SMS provider module is a release dependency for account-based signup and login.** With mobile mandatory and
  SMS OTP required, and with email excluded as a fallback, **there is no alternative channel**. Until the module is
  implemented, configured and tested, **no AMSDP user can complete signup or sign in** by design.
- Therefore **"deferred" means deferred in sequence, not optional in scope.** A release that depends on staff or
  patient self-service authentication cannot be declared complete before that module is delivered — and no document
  may describe it as complete, operational, ready or done in the meantime (point 7).
- This is the deliberate trade the Product Owner made: the requirement is fixed now, and the delivery is sequenced
  later. **The architecture must not be re-opened to escape it**, which is what point 8 is for — a provider-independent
  boundary keeps the eventual vendor choice a *configuration* decision, not a redesign.
- **Staff-assisted and walk-in workflows remain available** under `POB-15`, unchanged: patients can still be registered
  by staff without an account, and staff-created records are not accounts (Part B, §B.1). What the dependency blocks is
  **account-based self-service signup and login**, not the clinic's ability to serve a patient.

### D.4 Implementation gates

Nothing is authorised by this record. The obligations above land in work packages that remain blocked:

| Package | What it would carry | Status |
|---|---|---|
| `WPA-7` | Registration, verification and login enforcing points 1–4, 7 | **`IMPLEMENTATION: NOT AUTHORIZED`** |
| `WPA-13` | **SMS provider module** — the adapter behind the port, provider selection, credentials, sender ID | **`IMPLEMENTATION: NOT AUTHORIZED`** — deferred by point 5, provider open by point 6 |
| `WPA-15` | Patient-account identity as mobile-only | **`IMPLEMENTATION: NOT AUTHORIZED`** |
| `WPA-10` | Login form: mobile + SMS OTP step | **`IMPLEMENTATION: NOT AUTHORIZED`** |

---

## Part E — What the decision does **not** settle

`POB-27` fixes the requirement and the sequence. It does not answer the questions the requirement exposes. The agent
**invented no answers**; each is registered as an open matter in architecture V1.3.3 §W.6 and needs a separate Product
Owner decision.

| Open matter | The question `POB-27` leaves open | Why it cannot be assumed |
|---|---|---|
| **`Q-A`** | **Which SMS provider?** Vendor, credentials, sender ID, coverage, reliability, price, support. | Point 6 says none is selected. Naming one would be inventing a decision, and would breach "do not bind to a specific SMS provider before due diligence" (`POB-15`). |
| **`Q-O`** | **Does a retained email address have any authorised purpose at all** — contact, receipt, recovery of *nothing*, or should the field be dropped from accounts entirely? | Point 3 says email is not an alternative to mobile; point 4 says it is not an authentication fallback. Neither says whether a *non-authenticating* email may be stored. Until answered, an email confers no capability and no recovery path. |
| **`Q-P`** | **Three linked questions:** is **OTP alone** sufficient for sign-in, or is a password still required *in addition*; how are **existing accounts with no mobile number** to be handled (backfill, forced enrolment, or disablement); and what is the **uniqueness scope** of a mobile number — per organisation, per branch, or platform-wide. | Point 1 makes mobile mandatory but says nothing about accounts that already exist without one, and point 2 says SMS OTP is required without saying whether a password coexists. The `NOT NULL` constraint cannot be applied to `staff_users.mobile` until the backfill rule exists. |
| **`Q-S`** | **The OTP's own policy** — length, numeric-only or alphanumeric, TTL, attempt limit, resend cooldown, reuse window. | The architecture designs the *mechanism* (hashed, single-use, TTL-bounded, attempt-counted); it does not state the numbers, because stating them would be inventing a security parameter the Product Owner has not set. Abuse controls are designed in §I.4 and are not a substitute for the policy. |

**Two further matters the record notes without resolving:**

1. **Existing development data.** The dev/demo database contains staff accounts created before this decision. Whether
   they are backfilled, forced to enrol a mobile at next sign-in, or reset is part of `Q-P` and is **also** a database
   act requiring separate approval under `.clinerules` §13.5 and §15.3. **No data was touched by this record.**
2. **The frontend's current login form.** The owner's untracked `pages/login.js` implements username-or-email plus
   password. It is **not** modified by this record or by architecture V1.3.3, which describes the target form
   (mobile + SMS OTP) as a `WPA-10` design obligation only.

---

## Part F — Recording and verification record

### F.1 What was read to produce this record

| Source | What it was used for |
|---|---|
| The Product Owner's instruction of 2026-12-11, as received in conversation | Part B, in substance |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, Part B | The exact recorded wording of `POB-15` and `POB-23`, quoted in Part C, and the `D-5.2` derivation row |
| `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` | The section references in Parts C, D and E; §A.2d and §W.6 in particular |
| `docs/architecture/AMSDP_RBAC_..._Architecture_V1.3.2.md` | The predecessor text, to confirm which statements the decision corrects |

### F.2 What was **not** done

- **No application source was read, changed or executed.** No file outside `docs/` was touched.
- **No database was queried, migrated, seeded, reset or restored**; no SSH session was opened; no row, count or
  `alembic_version` was read.
- **No service was started, restarted or deployed**; no test, linter, build or HTTP request was run.
- **No credential, provider account, API key, sender ID or `.env` value was created, read or changed.** No secret
  appears in this document, and no provider is named.
- **No SMS was sent, and none can be sent.** The module does not exist.
- **No other document was modified** except architecture V1.3.3 (its §A.2d reference to this record), the three
  companion documents of this revision and the Docs Index.

### F.3 Evidence level

| Claim | Level |
|---|---|
| This record reproduces the eight points of the 2026-12-11 instruction in substance | **`RECORDED`** — the Product Owner's words, transcribed by the agent, no source bytes to compare against (§A.2) |
| `POB-15` and `POB-23` are quoted accurately | **`VERIFIED (static)`** — read from the baseline file in this session |
| V1.3.3 applies the decision in the sections cited | **`DESIGNED`** — the statements exist in the document; none is implemented, tested or verified in code |
| SMS signup or login is operational | **`FALSE`** — and no document may claim otherwise (point 7) |

---

## Part G — Stop

**This record decides nothing and authorises nothing.** It preserves a Product Owner decision, states exactly which
earlier wording that decision supersedes, states what follows from it, and states what it leaves open.

**The next act belongs to the Product Owner:** review architecture V1.3.3, decide `Q-A`, `Q-O`, `Q-P` and `Q-S`, and
then approve, amend or reject the architecture. **Only after that** may any work package be considered for separate
authorisation — and `WPA-13`, the SMS provider module, remains a **release dependency** for account-based signup and
login until it is implemented, configured and tested (point 7).

**End of document.**


