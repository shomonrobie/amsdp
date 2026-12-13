# AMSDP — Architecture V1.3.2: PO Review Reconciliation Matrix

**Document ID:** `AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix`
**Version:** 1.0
**Date:** 2026-12-11
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md` (Revision 6)
**Companion change log:** `docs/architecture/AMSDP_Architecture_V1.3.1_to_V1.3.2_Change_Log.md`
**Predecessor matrix:** `docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` — **not superseded, not superseding, not edited**
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This matrix **reconciles**; it approves nothing and decides nothing.

---

## 1. Purpose, scope and method

### 1.1 What this matrix is for

The V1.3.1 matrix reconciled Architecture V1.3.1 against the three consistency defects the Product Owner identified,
element by element. This matrix does a narrower job: it reconciles Architecture **V1.3.2** against the **approved
contact-verification direction** the Product Owner restated on 2026-12-11, statement by statement, so that a reviewer can
check each correction line by line instead of re-reading 3,550 lines.

For every statement the correction touched it asks: **is the approved direction now unambiguous in the document, and
what exactly in the document makes it so?** It does not re-audit sections the correction does not touch.

### 1.2 The approved direction being reconciled against

Taken from `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, read in full:

| # | Direction | Source |
|---|---|---|
| 1 | **Mobile number is optional** | `POB-23` |
| 2 | **Mobile OTP is the preferred Bangladesh-facing verification channel** | `POB-15` |
| 3 | **Email verification is an MVP alternative** | `POB-15`, `POB-23` |
| 4 | **No verification provider has been selected** | `POB-15` ("actual SMS provider selection remains open pending coverage, reliability, pricing, sender-ID and support review") |
| 5 | **Email must not be implied to be the preferred or primary channel merely because it is the available MVP alternative** | The Product Owner's instruction of 2026-12-11; the implication of 1–4 |

### 1.3 What was reconciled, and against what

| Reconciled | Against | Where |
|---|---|---|
| The five statements that obscured the direction (`D/1`…`D/5`) | Directions 1–5 above, and the corrected text | §3 |
| The new normative subsection `§I.3.1` | The distinction between **preference**, **availability** and **provider selection** | §4 |
| The metadata, history and cross-reference edits (`M/1`…`M/19`) | Internal consistency of V1.3.2 with itself and with V1.3.1 | §5 |
| The `POB` decisions and rulings the wording actually put at risk | `POB-13`, `POB-15`, `POB-23`, `D-5.2` | §6 |
| The 14 open matters `Q-A`…`Q-N`, and the 9 blockers `B-1`…`B-9` | V1.3.2 §W.4, §W.6 | §7 |
| V1.3.1 and its companions | Byte-for-byte preservation | §8 |
| The three files produced | Measured size, lines, SHA-256, encoding | §9 |

### 1.4 Verdict vocabulary

| Verdict | Meaning |
|---|---|
| `RESOLVED` | The required direction is satisfied in V1.3.2 without qualification |
| `RESOLVED — NORMATIVE` | Satisfied **and** stated as a rule elsewhere in the document (§I.3.1), so the same defect cannot silently recur |
| `RESOLVED — OPEN ITEM` | Satisfied as wording, but a defined part of it depends on a registered `Q-*` decision |
| `PARTIAL` | Satisfied in part; the missing part is named |
| `NOT RESOLVED` | Not satisfied — a defect in V1.3.2, and a finding more important than this matrix's verdict |

### 1.5 Precedence and evidence level

The baseline governs; this matrix is a reading of V1.3.2 against it and has **no authority of its own**. Every location
cited was opened in V1.3.2 in this session, at the line numbers stated.

**Nothing was run**: no code, no migration, no query, no service, no test, no container, no deployment. Every statement
in §I.3.1 is a **design and wording statement** until the package it gates is separately approved and built, and nothing
here converts a documented rule into a verified one (`.clinerules` §7). This matrix is
**`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**.

---

## 2. Verdict summary

| Group | Count | Verdict |
|---|---|---|
| The five obscuring statements (`D/1`…`D/5`) | 5 | **5 `RESOLVED — NORMATIVE`**, 0 `PARTIAL`, 0 `NOT RESOLVED` |
| The three-fact distinction (§I.3.1, `D/6`) | 6 checks | **6 satisfied** — preference, availability, provider selection, mobile-optional, configuration-selected, no-provider-selected |
| Metadata and reference reconciliation (`M/1`…`M/19`) | 19 | **19 consistent**; no dangling reference to V1.3.1 as "this document" survives (§5) |
| Decisions and rulings at risk | 4 | **4 `RESOLVED`** — `POB-13`, `POB-15`, `POB-23`, `D-5.2`; **none changed** |
| Open matters | 14 | **14 unchanged, `Q-A` still `OPEN`**; none added, none closed |
| Technical blockers | 9 | **9 unchanged**; `B-2` description corrected, **status still `OPEN`** |
| Additional findings reported | 4 (`R-1`…`R-4`) | **carried to the Product Owner**, deliberately **not** fixed (change log §6) |

---

## 3. Statement-by-statement reconciliation

### 3.1 `D/1` — §I.2, the staff registration workflow's closing paragraph

| Required direction | Present in V1.3.2? | Verdict |
|---|---|---|
| Mobile optional, and no route may require it | **Yes** — "no route may require a mobile number before an SMS provider and an operational policy exist" | `RESOLVED — NORMATIVE` |
| Email described as the MVP **alternative**, not the channel | **Yes** — "**Email verification is the MVP alternative — not the preferred channel:**" | `RESOLVED — NORMATIVE` |
| Mobile OTP stated as **preferred** | **Yes** — "mobile OTP is the preferred Bangladesh-facing channel (`POB-15`)" | `RESOLVED — NORMATIVE` |
| Availability separated from preference | **Yes** — "email is the channel the MVP can actually deliver while no SMS provider is selected" | `RESOLVED — NORMATIVE` |
| Pointer to the single normative statement | **Yes** — "Preference, availability and provider selection are three separate facts, stated once in **§I.3.1**" | `RESOLVED — NORMATIVE` |

**The defect it replaced:** V1.3.1 read "email verification is the MVP channel" — a superlative that reads as *the*
channel, i.e. the preferred one, and that dropped the word *alternative* while §I.3 of the same document said mobile OTP
was preferred.

### 3.2 `D/2` — §I.6, the identifier section's closing paragraph

| Required direction | Present in V1.3.2? | Verdict |
|---|---|---|
| Email described as the MVP **alternative** where identifiers are defined | **Yes** — "**email verification is the MVP alternative**, not a preferred channel" | `RESOLVED — NORMATIVE` |
| Mobile OTP still stated as **preferred** in the same breath | **Yes** — "mobile OTP stays the preferred Bangladesh-facing channel (`D-5.2` → `POB-23`, `POB-15`; §I.3.1)" | `RESOLVED — NORMATIVE` |
| Mobile remains optional for login identity | **Yes** — "mobile is optional"; §I.6's table row "an account with a verified email and no mobile is complete and can log in" is unchanged | `RESOLVED` |

### 3.3 `D/3` — §W.2, the `D-5.2` ruling-resolution row

| Required direction | Present in V1.3.2? | Verdict |
|---|---|---|
| The ruling table does not call email "the MVP channel" | **Yes** — the cell now reads "**Optional** — and **email is the MVP alternative**, not the preferred channel: mobile OTP stays the preferred Bangladesh-facing channel, and no provider is selected (§I.3.1)" | `RESOLVED — NORMATIVE` |
| The ruling table agrees with §W.1's `POB-23` row | **Yes** — §W.1's `POB-23` row ("Mobile optional; email is the MVP alternative") is unchanged and is now the only form used | `RESOLVED` |
| No ruling is changed | **Yes** — `D-5.2`'s **answer** ("Optional") is unchanged; only the explanatory clause was reworded. `D-8.1`, `D-8.2`, `D-5.1`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2` rows untouched | `RESOLVED` |

### 3.4 `D/4` — §W.4, technical blocker `B-2`

| Required direction | Present in V1.3.2? | Verdict |
|---|---|---|
| The blocker states the **provider** is missing, not that the channel does not exist | **Yes** — "**No verification provider is configured.** Neither channel can deliver until one is selected and its credentials approved … The *channel design* exists; the *provider* does not (§I.3.1)" | `RESOLVED — NORMATIVE` |
| Email is not implied to be preferred or unavailable-in-principle | **Yes** — "email, the MVP **alternative**, needs a configured SMTP relay" | `RESOLVED` |
| The blocker keeps its identity, what it blocks, and its status | **Yes** — ID `B-2`, blocks "`WPA-7`'s and `WPA-15`'s `VERIFIED` state", resolution requires provider selection and credentials, status **`OPEN`** | `RESOLVED — OPEN ITEM` |

The last verdict is deliberately `OPEN ITEM`: the *wording* is resolved, and the *blocker* is correctly still open,
because provider selection is `Q-A` and is the Product Owner's to close.

### 3.5 `D/5` — §W.5, risk `W-3`

| Required direction | Present in V1.3.2? | Verdict |
|---|---|---|
| The risk register does not say "no email/SMS channel exists" | **Yes** — "**No verification provider is configured** (`B-2`) … This is a *provider* gap, not a channel-design gap" | `RESOLVED — NORMATIVE` |
| The risk still states the real consequence | **Yes** — "Registration cannot be verified end to end and patient self-service cannot be activated until one is selected and approved" | `RESOLVED` |
| Both channels' status is stated correctly | **Yes** — "email is the MVP alternative and mobile OTP the preferred channel, and neither can deliver yet" | `RESOLVED` |

### 3.6 Adjacent statements the correction had to reach, or deliberately did not

| Location | Handling | Verdict |
|---|---|---|
| §B.3 item 5 (executive-summary consequences) | "the verification channel (`B-2`) are still absent" → "**no verification provider is configured** (`B-2`), so no channel can deliver even though email is the MVP alternative" | `RESOLVED` |
| §A.2c (new) | The defect register itself, quoting all five V1.3.1 statements | `RESOLVED` |
| §I.3 opening paragraph | **Unchanged** — already said "mobile OTP as the preferred Bangladesh-facing channel and email verification as the MVP alternative" | `RETAINED` |
| §I.3 "Channels that ship" row, §I.5 provider names, §W.6 `Q-A` | **Unchanged** — adapter list, variable names only, provider selection recorded as open | `RETAINED` |
| §W.5 `T-25` "(no branch, no channel)", §W.4 `B-4` "an email-identifier login form" | **Unchanged**, reasons recorded (change log §5) — neither asserts a preference | `RETAINED` |

---

## 4. The three-fact distinction, reconciled (§I.3.1)

§I.3.1 states the distinction **once**, so every other sentence has something to be checked against. Six checks:

| # | Check | What V1.3.2 says | Verdict |
|---|---|---|---|
| 1 | **Preference** is stated, and attributed | Fact 1 — "**Mobile OTP is the preferred Bangladesh-facing verification channel** … `POB-15` — approved and not re-opened here … Settled" | Satisfied |
| 2 | **Availability in the MVP** is stated, and is *not* preference | Fact 2 — "**Email verification is the MVP alternative** — the channel the MVP can deliver now. It is *not* the preferred channel" | Satisfied |
| 3 | **Provider selection** is stated as open, not as a design gap | Fact 3 — "**No verification provider has been selected** … `POB-15` (explicit), `Q-A`, `B-2` … **OPEN**" | Satisfied — and consistent with §W.6 `Q-A` and §W.4 `B-2` |
| 4 | The **rules** that follow are checkable, not rhetorical | Five numbered rules — preference ≠ availability; availability ≠ selection; mobile optional everywhere, always; the channel is chosen by configuration never by a request; nothing here selects a provider and nothing may | Satisfied |
| 5 | The **consequence** is stated without over-claiming | "Until a provider is selected and approved, registration cannot be completed end to end (`B-2`, `W-3`), and no statement in this document claims otherwise" | Satisfied — no capability is claimed as available |
| 6 | The section **selects nothing** | No vendor, credential, sender ID, price or coverage claim appears; `Q-A` remains the place where selection happens | Satisfied |

**Why this matters more than the five sentence fixes.** Each of `D/1`…`D/5` was the same collapse of three facts into
one word ("channel"). Correcting the sentences without naming the distinction invites the sixth relapse the moment
somebody writes a summary. §I.3.1 is therefore the part of this revision a reviewer should read first.

**What §I.3.1 does not do.** It selects no provider, changes no `WPA-13` scope, adds no configuration variable, alters
no adapter interface, and does not convert `B-2` into a design change. It converts an ambiguity into a rule.

---

## 5. Metadata, history and reference reconciliation (`M/1`…`M/19`)

The change log carries the full register. This is the reviewer's compact check that V1.3.2 is **internally consistent as
a document**, and that no stale self-reference to V1.3.1 survives.

| Check | Method | Result |
|---|---|---|
| Front matter identifies **this** document | read lines 3–15 | ID `..._V1.3.2`; Version "1.3.2 (Revision 6)"; `Date` 2026-12-11; `Predecessor` names V1.3.1 as Revision 5; `Correction scope` names the single defect `D`; `Status` `REVISED — AWAITING PRODUCT OWNER APPROVAL`; `Implementation` `NOT AUTHORIZED` |
| No line calls V1.3.1 "this document" | `Select-String 'V1\.3\.1'` over all 3,550 lines, **every hit read** | **37 lines** mention V1.3.1 (24 in V1.3.1, raised by this revision's own new rows) and **every one is a historical, predecessor or explicitly-about-V1.3.1 reference** — base text, change log, matrix, measurements, preservation. The revision-history row 5 no longer says "**This document.**" |
| Revision history is honest about status | read §A.1 and its following paragraph | Row 5 = `SUPERSEDED` by Revision 6 for architecture content, preserved byte-for-byte, **never approved**; row 6 = this document, `REVISED — AWAITING PRODUCT OWNER APPROVAL`, not `APPROVED`/`ACCEPTED`/`IMPLEMENTED` |
| The change log and matrix are discoverable from the document | read §A.6, §W.1, §Z.1 | §A.6 points at this log and this matrix; §W.1's map names this matrix; §Z.1 lists this log and matrix as sources |
| Blocker, risk and question agree with each other | read §W.4, §W.5, §W.6 | `B-2`, `W-3` and `Q-A` now say the same thing; `B-2` still `OPEN`; `Q-A` still `OPEN` |
| Verification claims are not overstated | read §Y, §Z | §Y.1 records document measurements only; §Z.3 records the measured counts; §Z.5 keeps `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED` |
| Index state is described truthfully | read §Z.4 | It states that the **three new V1.3.2 documents are registered as awaiting approval**, that the **V1.3.1 package remains unregistered** (`R-2`), that **no predecessor row was marked `SUPERSEDED`**, and that both are owner-directed index acts |

---

## 6. Decisions at risk — and their verdicts

| Decision | What the wording had put at risk | Where it is now satisfied | Verdict |
|---|---|---|---|
| `POB-15` | The preferred channel could be read as email, contradicting the ruling the document implements; provider selection could appear decided | §I.3 opening (unchanged, already correct), §I.2, §I.3.1, §W.1's `POB-15` row (unchanged), §W.6 `Q-A` (still open) | `RESOLVED` — applied, **not amended** |
| `POB-23` | "email is the MVP channel" dropped the baseline's word *alternative* and, read as a preference, could later justify requiring mobile | §I.2, §I.6, §W.2 `D-5.2`, §I.3.1 rule 3 ("mobile is optional, everywhere, always") | `RESOLVED` — applied, **not amended**; finding `R-3` (baseline worded for staff onboarding, architecture applies it more broadly) **reported, not changed** |
| `D-5.2` | The ruling-resolution table answered "email is the MVP channel", contradicting §W.1's own `POB-23` row | §W.2 `D-5.2` row | `RESOLVED` — answer unchanged ("Optional"), explanation corrected |
| `POB-13` | A preference reading of email could have been used to relax the verification precondition, or to block staff-assisted flows | §I.3.1 rule 3; §I.3's "verified contact is required before a patient self-service account is activated — and never before a staff account can be created by an administrator" and "walk-in and staff-assisted flows are not blocked" (both unchanged); §I.7 unchanged | `RESOLVED` — untouched, and re-read to confirm |

**No other `POB` decision is engaged.** `POB-01`…`POB-12`, `POB-14`, `POB-16`…`POB-22` and `POB-24`…`POB-26` are not
touched by any hunk of this revision.

---

## 7. Open matters and blockers — unchanged

| Register | V1.3.1 | V1.3.2 | Change |
|---|---|---|---|
| Open matters `Q-A`…`Q-N` (§W.6) | 14 | **14** | none added, none closed, none answered; **`Q-A` (provider selection) still `OPEN`** |
| Technical blockers `B-1`…`B-9` (§W.4) | 9 (7 `OPEN`) | **9 (7 `OPEN`)** | `B-2`'s **description** corrected; ID, what it blocks, what resolves it and status unchanged |
| Risks `W-1`… (§W.5) | 9 | **9** | `W-3`'s **description** corrected; assessment direction unchanged |
| Migrations `M-*` (§N) | 18 | **18** | none added, none removed, none altered |
| Work packages `WPA-*` (§U) | unchanged | **unchanged** | no boundary moved, no gate changed |

**`Q-A` is the honest headline.** This revision makes the document say "no provider is selected" in one voice; it does
**not** select one, and `B-2` continues to block `WPA-7`'s and `WPA-15`'s `VERIFIED` state until the Product Owner
closes `Q-A`.

---

## 8. What was preserved, and the evidence for it

| File | Preserved? | Evidence |
|---|---|---|
| `..._Architecture_V1.3.1.md` | **Yes — byte-for-byte** | Shot 1: measured **before** the copy — 322,621 bytes, 3,463 lines, SHA-256 `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8`. Shot 2: the destination after `Copy-Item` — identical on all three. Shot 3: V1.3.1 re-measured **after the last edit** to V1.3.2 — identical again. V1.3.1 was **copied and read, never written** |
| `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` | **Yes — not edited** | 29,407 bytes, 256 lines, unchanged; swept for `MVP channel`, `MVP alternative`, `primary channel` → **0 hits**, so it carried no part of the defect |
| `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | **Yes — not edited** | 25,280 bytes, 247 lines, unchanged; the same sweep → **0 hits**; its `§8` acceptance block remains blank |
| `..._Architecture_V1.3.md` | **Yes — not edited** | 289,289 bytes, 3,235 lines, SHA-256 `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` (the value V1.3.1's own verification recorded) |
| V1.2, V1.1, V1.0 and their companions | **Yes — not edited** | V1.2 remains 238,012 bytes, 2,791 lines, `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` |
| Owner-controlled documents, `.clinerules`, product documents, application code, protected frontend files | **Yes — not touched** | No file outside the three new `docs/architecture/` documents and the Docs Index was written in this task |

**Nothing was moved, renamed or deleted**, so `.clinerules` §11's migration procedure has **no act to record** and no
manifest entry is required.

---

## 9. The files produced — measured

All figures measured in this session at the stated paths. A document cannot state its own hash without changing it, so
this matrix's own size and SHA-256 are recorded in the **Docs Index row** for it and in the task's completion report.

| File (`docs/architecture/`) | Bytes | Lines | SHA-256 | Encoding |
|---|---|---|---|---|
| `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md` | **335,662** | **3,550** | **`3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498`** | UTF-8, no BOM, CRLF throughout (3,550 CRLF, 0 bare LF) |
| `AMSDP_Architecture_V1.3.1_to_V1.3.2_Change_Log.md` | **28,517** | **242** | **`1585F50358C3AC1CB82E277F5172241932824812DE14F3934F689DADA0F7D265`** | UTF-8, no BOM, CRLF (242 CRLF, 0 bare LF) |
| `AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md` (this file) | measured after the final edit | measured after the final edit | recorded in its Docs Index row and the completion report | UTF-8, no BOM, CRLF |

**Diff V1.3.1 → V1.3.2:** `+144 / −57` lines, **25 hunks at zero context** (18 at one line, 17 at git's default three),
net **+87**; `##` 27 unchanged, `###` 107 → 108, `####` 13 → 14, `Q-*` 14 unchanged.

**Nothing here is `TESTED`, `VERIFIED` at runtime or `ACCEPTED`.** The package is `DESIGNED · STATIC ONLY`.

---

## 10. Product Owner acceptance

A reviewer can accept the architecture by initialling the statements they agree with. This block is **blank on
purpose** — an agent must not fill a signature line, and nothing in this matrix implies approval.

| # | Statement to be accepted | Initials / date |
|---|---|---|
| 1 | The contact-verification wording correction `D` is the **complete** set of changes V1.3.2 was asked to make | ______ |
| 2 | The document now states consistently that **mobile OTP is the preferred Bangladesh-facing channel** and **email verification is the MVP alternative** (§I.2, §I.6, §W.2, §I.3.1) | ______ |
| 3 | **No verification provider is selected**, and nothing in the document implies that one is — `Q-A` remains open and `B-2` remains `OPEN` on that basis (§I.3.1, §W.4, §W.6) | ______ |
| 4 | **Mobile remains optional** in every flow, and no route may require it (§I.3.1 rule 3, §I.2, §I.6; `POB-23`) | ______ |
| 5 | The distinction between **preference**, **availability** and **provider selection** is preserved, and §I.3.1 is the normative statement of it | ______ |
| 6 | No approved PO decision was changed or re-interpreted, and no open PO question was closed (§6, §7) | ______ |
| 7 | V1.3.1 and its three companion documents remain unmodified and byte-identical (§8) | ______ |
| 8 | The four additional findings `R-1`…`R-4` are **reported, not fixed**, and are the Product Owner's to direct | ______ |
| 9 | V1.3.2 and its companion documents are **registered as awaiting approval**, not approved, and no predecessor row was marked `SUPERSEDED` (§9, architecture §Z.4) | ______ |
| 10 | The package is **documentation only** — nothing was implemented, tested, migrated, deployed or published, and no implementation is authorised by this approval | ______ |

**Decision:**  ☐ `APPROVED`   ☐ `APPROVED WITH AMENDMENTS` (listed below)   ☐ `REJECTED` (reasons below)

**Amendments, conditions or reasons:**

```
(Product Owner to complete)



________________________________________          ____________________
Product Owner signature                          Date
```

---

## 11. Stop

This matrix is evidence of a **documentation act and of a reading**. It confers no approval, authorises no work
package, opens no gate and changes no decision. V1.3.2 is **`REVISED — AWAITING PRODUCT OWNER APPROVAL`** and, in
evidence terms, **`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**.

**The next act is the Product Owner's:** review §3 (the five corrected statements), §4 (the three-fact distinction),
§6 (the decisions at risk) and §10 (this acceptance block) — then approve, amend or reject.

**End of matrix.**
