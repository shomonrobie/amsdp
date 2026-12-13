# AMSDP — Architecture V1.3.1 → V1.3.2 Change Log

**Document ID:** `AMSDP_Architecture_V1.3.1_to_V1.3.2_Change_Log`
**Version:** 1.0
**Date:** 2026-12-11
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md` → `..._V1.3.2.md`
**Companion matrix:** `docs/architecture/AMSDP_Architecture_V1.3.2_PO_Review_Reconciliation_Matrix_V1.0.md`
**Predecessor log:** `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` — **not superseded, not superseding, not edited**
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This log records changes; it approves nothing.

---

## 1. Method, and how to read this log

**V1.3.1 was not edited.** V1.3.2 was created as a **byte-copy of V1.3.1** (verified: identical 322,621 bytes and
SHA-256 `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` before the first edit) and then corrected,
so the trail shows exactly what changed. V1.3.1 and its three companion documents, V1.3, V1.2, V1.1 and V1.0 remain in
the tree byte-identical to the versions their own revisions recorded (`.clinerules` §11). No file was overwritten,
moved, renamed or deleted.

**Source for every change**, in the precedence order applied (V1.3.2 §A.3):

| Source | What it authorises |
|---|---|
| The Product Owner's instruction of 2026-12-11 (`AMSDP-ARCH-V1.3.2-CORRECTION-01`) | the correction this revision makes, and its four stated boundaries |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, **`POB-15`** and **`POB-23`**, read in full | the approved direction each statement must now agree with |
| V1.3.2 §A.2c (the five-statement register) | the defect **as the document's own text carries it** |
| The full text of V1.3.1, its change log and its review-reconciliation matrix | what Revision 5 had deliberately decided, so this revision re-opens none of it |
| No application source was read | this revision makes no new claim about the codebase |

**Rule applied throughout:** the correction is **wording, not design**. `POB-15` and `POB-23` are **applied, not
amended**; no provider is selected; no channel, schema, endpoint, migration, work package or acceptance criterion is
added, removed or re-scoped. Where a sentence could be read as "email is the preferred/primary channel", it was
replaced by the two-part statement the baseline actually makes — **mobile OTP preferred, email the MVP alternative** —
and the three facts (preference, availability, provider selection) were stated once so that no later statement can
collapse them again.

**Types used below:** `REVISED` (content changed), `ADDED` (new content), `CORRECTED` (a factual or reference error
fixed), `METADATA` (front matter or cross-reference), `RETAINED` (examined and deliberately left as-is).

**How each register row was produced.** Every row corresponds to an edit made to the file in this session, and every
edit was located by reading the V1.3.1 text first. The register covers **all 25 hunks** of the zero-context diff
(`git diff --no-index -U0`) V1.3.1 → V1.3.2, individually or through the row that names their section.

---

## 2. Scale of the revision

All values measured in this session — byte size with `[IO.File]::ReadAllBytes`, line counts with
`[IO.File]::ReadAllLines`, SHA-256 with `Get-FileHash`, and the diff with `git --no-pager diff --no-index --no-color`
(hunk counts at `-U0`, `-U1` and git's default `-U3`).

| Measure | V1.3.1 | V1.3.2 |
|---|---|---|
| Bytes | 322,621 | **335,662** |
| Lines | 3,463 | **3,550** |
| SHA-256 | `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` | **`3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498`** |
| Diff V1.3.1 → V1.3.2 | — | **+144 / −57 lines across 25 hunks at zero context — 18 at one line, 17 at git's default three** (net +87) |
| Top-level sections | `##` count 27 | **unchanged — 27** |
| Subsection headings | 107 `###` + 13 `####` | **108 `###` + 14 `####`** (+1, +1) — §A.2c and §I.3.1 |
| Open matters (`Q-*` rows) | 14 (`Q-A`…`Q-N`) | **14 — none added, none closed, none reworded in substance** |
| Migrations named | 18 (`M-1`…`M-14`, `M-3a`, `M-3b`, `M-9a`, `M-10a`) | **18 — unchanged** |
| Technical blockers (`B-*`) | 9 (`B-1`…`B-9`), 7 `OPEN` | **9, 7 `OPEN`** — `B-2`'s **description** corrected, its ID, blocks-with and status unchanged |
| Encoding / line endings | UTF-8, no BOM, CRLF | **UTF-8, no BOM, CRLF** — 3,550 CRLF, 0 bare LF, 0 replacement characters |
| V1.3.1 after this revision | — | **byte-identical**: 322,621 bytes, 3,463 lines, same SHA-256 (re-measured after the last edit) |

---

## 3. The change register

### 3.1 The five statements that obscured the approved direction

These are the corrections. Each row quotes the **V1.3.1 text verbatim** and the **V1.3.2 text** that replaced it.

| ID | Type | Where (V1.3.2) | V1.3.1 carried | V1.3.2 now reads | Why |
|---|---|---|---|---|---|
| `D/1` | `REVISED` | §I.2, closing paragraph | "**Mobile is optional throughout** (`POB-23`): email verification is the MVP channel, and no route may require a mobile number before a provider and an operational policy exist." | "**Mobile is optional throughout** (`POB-23`): no route may require a mobile number before an SMS provider and an operational policy exist. **Email verification is the MVP alternative — not the preferred channel:** mobile OTP is the preferred Bangladesh-facing channel (`POB-15`), and email is the channel the MVP can actually deliver while no SMS provider is selected. Preference, availability and provider selection are three separate facts, stated once in **§I.3.1**." | "the MVP channel" reads as *the* channel, i.e. the preferred one, and drops the word *alternative* — while §I.3 of the same document says mobile OTP is preferred. The two statements pulled against each other |
| `D/2` | `REVISED` | §I.6, closing paragraph | "`D-5.1` → `POB-22`); mobile is optional and email is the MVP channel (`D-5.2` → `POB-23`)." | "`D-5.1` → `POB-22`); mobile is optional and **email verification is the MVP alternative**, not a preferred channel — mobile OTP stays the preferred Bangladesh-facing channel (`D-5.2` → `POB-23`, `POB-15`; §I.3.1)." | the same collapse, in the section that defines identifiers and is read by `WPA-7`'s implementer |
| `D/3` | `REVISED` | §W.2, `D-5.2` row | "**Optional**; email is the MVP channel" | "**Optional** — and **email is the MVP alternative**, not the preferred channel: mobile OTP stays the preferred Bangladesh-facing channel, and no provider is selected (§I.3.1)" | the ruling table contradicted §W.1's own `POB-23` row three head-rows earlier, which correctly says "email is the MVP **alternative**" |
| `D/4` | `REVISED` | §W.4, blocker `B-2` | "**No email or SMS channel.** Verification cannot be sent anywhere … provider selection and credentials" | "**No verification provider is configured.** Neither channel can deliver until one is selected and its credentials approved — mobile OTP needs the SMS provider decision (`Q-A`, which the baseline leaves open), and email, the MVP **alternative**, needs a configured SMTP relay. The *channel design* exists; the *provider* does not (§I.3.1)" | says the *channel* is absent where the fact is that no *provider* is configured; it made email look as unselected as SMS. `B-2` stays `OPEN`; only its description changed |
| `D/5` | `REVISED` | §W.5, risk `W-3` | "**No email/SMS channel exists** (`B-2`)" | "**No verification provider is configured** (`B-2`) … This is a *provider* gap, not a channel-design gap: email is the MVP alternative and mobile OTP the preferred channel, and neither can deliver yet (`§I.3.1`, `§I.7.3`)" | the same conflation in the risk register a reviewer reads as the short list of what is missing |

### 3.2 The new subsection that states the distinction once

| ID | Type | Where | What it is | Why it was added |
|---|---|---|---|---|
| `D/6` | `ADDED` | §I.3.1, "Preference, availability and provider selection are three separate facts" — a 4-row table, five rules, one consequence paragraph | The three facts named separately: **1 preference** (`POB-15`, settled — mobile OTP preferred), **2 availability in the MVP** (`POB-15`, `POB-23`, settled — email the MVP alternative), **3 provider selection** (`Q-A`, `B-2`, **`OPEN`**). Then five checkable rules: preference ≠ availability; availability ≠ selection; mobile is optional everywhere, always; the channel is chosen by configuration, never by a request; nothing here selects a provider and nothing may. It closes with the MVP consequence: the adapter ships, email can deliver once a relay is configured, mobile OTP is a configuration of the *same* adapter, and registration cannot complete end to end until a provider is approved | Correcting five sentences without saying *why* invites the sixth relapse. This subsection is the statement every other sentence is now checked against, and it keeps the three facts — **preference, availability, provider selection** — apart |

### 3.3 Metadata, history and cross-reference reconciliation

| ID | Type | Where (V1.3.2) | Change |
|---|---|---|---|
| `M/1` | `METADATA` | Front matter lines 3–4 | Document ID `..._V1.3.1` → `..._V1.3.2`; Version "1.3.1 (Revision 5)" → "1.3.2 (Revision 6)" |
| `M/2` | `METADATA` | Front matter line 7 | `Date` 2026-12-10 → **2026-12-11** |
| `M/3` | `METADATA` | Front matter line 9 | "V1.3.1 read no new application source" → "**V1.3.2** read no new application source"; the assessed revision `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` is **unchanged** and no `path:line` claim was re-measured |
| `M/4` | `METADATA` | Front matter line 10 | `Predecessor` gains `..._Architecture_V1.3.1.md` (**Revision 5, preserved unchanged**); the four earlier versions shown as "(preserved unchanged)" |
| `M/5` | `METADATA` | Front matter line 11 | `Decision authority` gains "the Product Owner's contact-verification wording instruction of 2026-12-11 (§A.2c)" and states explicitly that **`POB-15` and `POB-23` are applied, not amended** |
| `M/6` | `REVISED` | Front matter line 13 | `Correction scope` replaced: three consistency defects `A`–`C` → **one wording inconsistency `D`**, naming the five locations, the two decisions involved and the `B-2`/`W-3` descriptions corrected in the same pass |
| `M/7` | `METADATA` | Front matter line 15 | "approval of V1.3.1 is not that approval" → "**approval of V1.3.2** is not that approval". `IMPLEMENTATION: NOT AUTHORIZED` unchanged |
| `M/8` | `REVISED` | §A.1 revision-history table | Row 5 (V1.3.1) loses "**This document.**", its status becomes `SUPERSEDED` by Revision 6 **for architecture content**, preserved **byte-for-byte** as `..._V1.3.1.md`, and it records that V1.3.1 was never approved. **Row 6 (V1.3.2) added** with the single-correction scope and status `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| `M/9` | `REVISED` | §A.1 paragraph after the table | "All four remain the historical evidence" → **five**; V1.3.1 "remains byte-identical to the file Revision 5 produced"; V1.3.2 "created as a **copy of V1.3.1** and then corrected"; the change log named is the V1.3.1 → V1.3.2 one |
| `M/10` | `ADDED` | §A.2c | **New subsection** — why Revision 6 exists, the five-statement register of §3.1 above, what it deliberately did not do, and what was checked and left unchanged |
| `M/11` | `REVISED` | §A.6 reading map | The matrix row now names all four matrices (V1.2, V1.3, V1.3.1, V1.3.2); **"What changed from V1.3.1 and why" points at this log**; the V1.3 → V1.3.1 log is retained and marked "(historical)" |
| `M/12` | `REVISED` | §B.3 item 5 | "Architecture V1.3.1 is `REVISED — AWAITING PRODUCT OWNER APPROVAL`" → **V1.3.2**; "the test database (`B-1`) and the verification channel (`B-2`) are still absent" → "the test database (`B-1`) is still absent and **no verification provider is configured** (`B-2`), so no channel can deliver even though email is the MVP alternative (§I.3.1)" |
| `M/13` | `REVISED` | §W.1 opening paragraph | The matrix map now separates "the consistency corrections of **Revision 5**" from "the contact-verification wording correction of **this revision**", naming this revision's matrix |
| `M/14` | `METADATA` | §W.2 opening paragraph | "approving this V1.3.1 is a separate act again" → "approving this **V1.3.2** is a separate act again" |
| `M/15` | `REVISED` | §T protected-files table, historical-versions row | The never-overwritten list gains `..._V1.3.1.md`; the sentence becomes "V1.3.2 is a new file, created from V1.3.1, and V1.3.1's own three companion documents are untouched" |
| `M/16` | `REVISED` | §Y.1 | Now records what producing **this** document did: read V1.3.1 in full (3,463 lines) with its log and matrix and the `POB-15`/`POB-23` rulings; measured documents only; created three files; **registered them in the Docs Index as awaiting approval** |
| `M/17` | `ADDED` | §Z.1 sources table | Three rows added — V1.3.1 read in full as "the base text of Revision 6", plus the V1.3 → V1.3.1 change log and the V1.3.1 matrix each "swept — **no hit**, so not edited" |
| `M/18` | `ADDED` | §Z.3 verification table | Five rows added — size of Revision 6, the wording sweep with its measured counts, the companion sweep, "V1.3.1 left intact" with its hash, and the reworded "this file's own size" row (a file cannot state its own hash without changing it) |
| `M/19` | `REVISED` | §Z.4 placement and index obligations | "The Docs Index was deliberately NOT modified" is **no longer true of this task** and was replaced: written to `docs/architecture/`; five versions never overwritten; no manifest entry required; **the index WAS updated** — three `architecture/` rows marked `REVISED — AWAITING PRODUCT OWNER APPROVAL`, never `APPROVED`/`ACCEPTED`; the **V1.3.1 package remains unregistered** (pre-existing gap `O-2`); no predecessor row marked `SUPERSEDED`; both left as owner-directed index acts |

---

## 4. What did **not** change

Revision 6 is **documentation only** and **wording only**. Verified by reading the full diff (§7), not by assertion:

| Not changed | Evidence |
|---|---|
| **No approved decision** | `POB-01`…`POB-26` untouched; §W.1's 26-row table is byte-identical except this revision does not touch it at all. `POB-15` and `POB-23` are **applied**, not amended |
| **No architecture ruling** | `D-1`…`D-8` and the eight sub-decisions unchanged; only the **answer cell of `D-5.2`** was reworded to match `POB-23`'s own wording |
| **No open matter added, closed or answered** | `Q-A`…`Q-N` still 14 rows; `Q-A` (provider selection) remains **OPEN**; `Q-N` untouched |
| **No blocker added, removed or closed** | `B-1`…`B-9` still nine, seven `OPEN`; `B-2`'s **description** corrected, its ID, what it blocks and its status unchanged |
| **No provider selected** | No vendor, credential, sender ID, price or coverage claim appears; §I.5 still lists **variable names only**; `Q-A` still open |
| **No schema, migration or data change** | 18 migrations, all unchanged; no `CREATE`/`ALTER` text altered; `M-3b`, `M-13`, `M-14` untouched by this revision |
| **No API, route or endpoint change** | §M untouched; §I.2's workflow table untouched (step 1 still "name, email **or** mobile") |
| **No work-package boundary moved** | §U unchanged; `WPA-7`, `WPA-13`, `WPA-15` keep the same scope and the same gates |
| **No acceptance criterion weakened** | §V unchanged; no criterion relaxed, no test renamed |
| **No security or tenancy rule touched** | 404-not-403, single tenant key, append-only audit, fail-closed scope checks — all untouched |
| **No PO acceptance block signed** | §W.6 and the matrix's §8 acceptance block remain blank; an agent must not initial a signature line |

**Not tested, not implemented, not verified at runtime.** No application code, migration, seed, test, service,
container, database, deployment or publication was involved; §A.4's statement of method is unchanged and still true.
Nothing in V1.3.2 is `IMPLEMENTED`, `TESTED`, `VERIFIED` or `ACCEPTED` (`.clinerules` §7).

---

## 5. Examined and deliberately **retained**

Every occurrence of `email`, `SMS`, `OTP`, `preferred`, `provider` and `channel` in V1.3.1 was read. The following
were considered and left unchanged, with the reason recorded so the next reviewer does not have to re-derive it:

| Where | Text | Why it was retained |
|---|---|---|
| §I.3, opening paragraph | "**mobile OTP as the preferred Bangladesh-facing channel** and **email verification as the MVP alternative**" | Already correct — this is the sentence the correction makes every other statement agree with |
| §I.3, "Channels that ship" row | "`smtp` (email), `http_api` (SMS gateway), `console` (**development only**), `disabled`" | A list of adapters, not a ranking. §I.3.1 now says explicitly that listing order implies no preference |
| §I.5 | `AMSDP_SMTP_*`, `AMSDP_SMS_*`, `AMSDP_VERIFICATION_CHANNEL` | **Names only**, never values; the table already states that no provider is selected |
| §W.1 rows `POB-15`, `POB-23` | "mobile preferred, email MVP"; "email is the MVP **alternative**" | Already correct, and the wording the correction propagates |
| §W.6 `Q-A` | "Which email or SMS provider is used, with which credentials, sender ID and coverage?" — **OPEN** | Correctly records provider selection as open; answering it is the Product Owner's act, not this revision's |
| §W.4 `B-4` | "an email-identifier login form" | Describes **which identifier** `pages/login.js` must accept, not which channel is preferred. Retained |
| §W.5 `T-25` (§P) | "Self-service enabled into a broken state (no branch, no channel)" | Threat-model shorthand for "no *deliverable* channel"; the row's mitigation is the enabling precondition, and §I.3.1 rule 2 now states the distinction normatively. Retained rather than reworded in a security table this revision does not otherwise touch |
| §I.7.3 enabling preconditions | "a working verification channel" | Correct — "working" already means configured and delivering |
| §I.2 workflow step 1 | "name, email **or** mobile" | Field list, not a preference. Retained |
| §S deferred items | password reset "needs the same channel as verification"; MFA "needs a TOTP/SMS dependency" | Dependency statements, not preference claims. Retained |
| §Q.2 | test names using the **in-memory fake adapter** only | Unchanged and correct: no test asserts on a real delivery, so no test asserts on a channel choice |

---

## 6. Additional findings — reported, **not fixed**

Scope was not silently expanded. Each item below was found during the sweep, is **outside** the contact-verification
wording correction, and is left exactly as V1.3.1 carries it so the Product Owner can decide.

| ID | Finding | Why it was not changed | What would close it |
|---|---|---|---|
| `R-1` | **The Docs Index still records an older revision as current for this architecture.** Until this task the index carried no row for V1.3, V1.3.1 or V1.3.2, so a reader of the index alone sees an earlier revision | Re-registering predecessors and marking rows `SUPERSEDED` is an index act about documents this revision did not write, and `.clinerules` §11 forbids treating a predecessor as superseded on the agent's own initiative | One owner-directed index-maintenance act after the review, marking predecessor rows `SUPERSEDED` **if and when** V1.3.2 is approved |
| `R-2` | **The V1.3.1 package remains unregistered** — its architecture, change log, matrix and completion report are not in the index. This is the pre-existing gap Revision 5 recorded (`Z.4` of V1.3.1) and open item `O-2` of `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | Registering V1.3.1 would be a second, separate documentation act; this task registers only the documents it created | The same index act as `R-1`, or an explicit instruction to register V1.3.1 as historical |
| `R-3` | **`POB-23` is worded for staff onboarding** ("Mobile is optional for staff onboarding in MVP while email verification is available"), while the architecture applies "mobile is optional throughout" to **every** flow, patient registration included | Matching the architecture to the narrower wording, or widening the baseline, would **re-interpret a PO decision** — forbidden by this task | A PO confirmation that the broader application is intended (it is consistent with `POB-15`'s "walk-in registration and staff-assisted workflows must not be blocked solely because a patient lacks verified contact") |
| `R-4` | **V1.3.1's own `Z.4` is now a stale description of the tree**: it states the index was deliberately not modified and that an index task is required later. That was true of the V1.3.1 task and remains its historical record | V1.3.1 is preserved byte-for-byte and **must not** be edited to reflect a later state — that is what a new revision is for | Nothing; recorded so no future reader treats V1.3.1's `Z.4` as the current index state. V1.3.2's own `Z.4` states the current state |

No other contradiction was found. In particular, after the five corrections **no statement in the package asserts that
email is the preferred, primary or default channel**, and the phrase "MVP channel" survives **only** as a quotation of
the defect inside §A.2c, the correction-scope header and §Z.1 (§7.2).

---

## 7. Verification actually performed

**No test, build, service, container, database, deployment or publication was involved.** Everything below is a
**document measurement or a text search**, and each command is named so the figures can be re-derived.

### 7.1 Copy fidelity and the predecessor's integrity

| Check | Method | Result |
|---|---|---|
| V1.3.1 size, lines, SHA-256 **before** the copy | `[IO.File]::ReadAllBytes`, `Get-Content`, `Get-FileHash -Algorithm SHA256` | **322,621 bytes**, **3,463 lines**, `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` |
| Copy fidelity | `Copy-Item -LiteralPath`, then the destination measured | destination **byte-identical** — same bytes, same lines, same SHA-256 |
| V1.3.1 **after** all edits to V1.3.2 | the same three measurements, re-run | **unchanged** — 322,621 bytes, 3,463 lines, `32C1C44F…B9BE8`. V1.3.1 was **copied and read, never written** |
| V1.3.1's companion documents | `Get-ChildItem` sizes and line counts; targeted searches | change log **29,407 bytes / 256 lines**, matrix **25,280 bytes / 247 lines** — both untouched, and both return **0** hits for `MVP channel`, `MVP alternative`, `primary channel` |

### 7.2 The document produced

| Check | Method | Result |
|---|---|---|
| Size and lines | `[IO.File]::ReadAllBytes`, `Get-Content` | **335,662 bytes**, **3,550 lines** |
| SHA-256 | `Get-FileHash -Algorithm SHA256` | **`3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498`** |
| Encoding and line endings | first three bytes; CRLF and LF counts over the decoded text | **UTF-8, no BOM** (first bytes `35 32 65` = `# A`); **3,550 CRLF, 0 bare LF, 0 U+FFFD** — no mojibake or encoding damage from the edits |
| Diff against V1.3.1 | `git --no-pager diff --no-index --numstat`, hunk counts at `-U0`, `-U1`, `-U3` | **+144 / −57**, **25 hunks at zero context**, 18 at one line, 17 at three |
| Structural counts | `Select-String` on `^## `, `^### `, `^#### ` and the `Q-*` rows | `##` **27** (unchanged), `###` **107 → 108**, `####` **13 → 14**, `Q-*` rows **14** (unchanged) |
| **Wording sweep** | case-insensitive search for `MVP channel`, `MVP alternative`, `primary channel`, `preferred`, `OTP`, counted **excluding V1.3.2's own verification row and its neighbour**, which quote the searched terms in order to report on them | `MVP channel` — **7 lines, every one a quotation of the defect** (§A.2c register, correction-scope header, §Z.1) — **no live statement uses it**; `MVP alternative` — **14**, all in the corrected form; `primary channel` — **0**; `preferred` — **18**, each either the `POB-15` preference for mobile OTP or a sentence stating email is **not** preferred. Whole-file totals including those two rows: **9 / 16 / 0 / 19** |
| The corrected statements, read back | read at their line numbers in the produced file | §I.2, §I.3.1, §I.6, §W.2 `D-5.2`, §W.4 `B-2`, §W.5 `W-3` all read as §3.1 and §3.2 record |
| The diff, reviewed end to end | all 25 hunks read line by line at zero context | every hunk is accounted for by a row of §3; no unintended change |
| Tests run | — | **none** |
| Database queried / service called / container inspected | — | **none** |
| Deployment performed | — | **none**; `.clinerules` §15 was not used |
| Git staging, commit, push | — | **none** — this task's boundaries exclude publication |
| Protected frontend files | `frontend/components/AppShell.js`, `frontend/pages/login.js` | **not opened for writing, not modified** |

**This log's own size, line count and SHA-256**, and the matrix's, are reported in the task's **completion report** and
in the Docs Index rows — a document cannot state its own hash without changing it.

---

## 8. Governance and skill compliance (`.clinerules` §6)

| Item | Detail |
|---|---|
| **Routing rows applied** (§4) | *Documentation* (primary); *Authentication, login, sessions, RBAC, permissions* and *Backend API / service endpoints* — not to change behaviour, but because the corrected text belongs to those domains and was checked against `saas-auth-and-authorisation.md`'s adapted rules. No row was applied whose scope this task excludes |
| **Governing documents used** | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (`POB-15`, `POB-23`); `.clinerules` §3, §7, §11, §12, §14; V1.3.1 in full with its change log and matrix; `docs/governance/AMSDP_Docs_Index_V1.0.md` |
| **Skills available or used** | **None.** Verified: no `.clinerules/skills/`, `.claude/skills/` or repository `skills/` directory exists and no Cline skill configuration is present in this workspace (`.clinerules` §5). The governance documents above were used instead, and this log says so rather than implying otherwise |
| **Non-negotiables respected** (§3) | No secret, credential, token, connection string or provider value was read, quoted or written; no tenancy, audit or authorisation rule was altered; no capability is claimed that was not measured |
| **Evidence standard** (§7) | Every figure here is a measurement taken in this session and each one names its command (§7). Nothing is `TESTED`, `VERIFIED` at runtime or `ACCEPTED`; the package is `DESIGNED · STATIC ONLY` |
| **Placement** (§11) | All three documents written to `docs/architecture/`, an existing subfolder. No new folder, no migration, **no manifest entry required** (nothing moved, renamed or deleted). No owner-controlled document touched |
| **Index obligation** (§12) | The three new documents are registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` as **`REVISED — AWAITING PRODUCT OWNER APPROVAL`** — registered, **not** approved. Predecessor rows were **not** marked `SUPERSEDED` (`R-1`) |
| **Boundaries honoured** | No application code or protected frontend file edited; no schema, migration, seed or data; no test run; no test database touched; no WPA-1 or implementation package started; no commit, push, deploy or restart; **no PO acceptance block filled or signed**; **no approved PO decision changed and no open PO question closed** |

---

## 9. Stop

V1.3.2 is **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**. It is not approved, not accepted, not implemented and not
tested. This log is evidence of a documentation act and nothing else: it confers no authority, opens no gate and
authorises no work package.

**The next act is the Product Owner's:** review the five corrected statements (§3.1), the new §I.3.1 (§3.2), the four
reported findings (§6) and the acceptance block in the matrix — then `APPROVED`, `APPROVED WITH AMENDMENTS` or
`REJECTED`.

**End of change log.**
