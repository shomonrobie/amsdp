# AMSDP — Architecture V1.3 → V1.3.1 Change Log

**Document ID:** `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.md` → `..._V1.3.1.md`
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This log records changes; it approves nothing.

---

## 1. Method, and how to read this log

**V1.3 was not edited.** V1.3.1 carries V1.3 as its **base text** and was then corrected, so the trail shows exactly
what changed. V1.0, V1.1, V1.2 and V1.3 remain in the tree, byte-identical to the versions their own revisions and
completion reports recorded, and V1.3.1 is a new versioned file (`.clinerules` §11). No file was overwritten, moved,
renamed or deleted, and V1.3's three companion documents were not touched.

**Sources for every change**, in the precedence order applied (`V1.3.1 §A.3`):

| Source | What it authorises |
|---|---|
| The Product Owner's review of V1.3, which named three consistency defects — `A` patient-account lifecycle, `B` verification-challenge ownership uniqueness, `C` idempotency response-body nullability | the corrections that define this revision |
| `V1.3.1 §A.2b` (the three defect rows) | the defects **as stated in the document's own words** |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (`POB-01`…`POB-26`) | the business decisions each correction must still satisfy |
| `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` | the recorded baseline; **read, unchanged** |
| The full text of V1.3, its `V1.2 → V1.3` change log and its reconciliation matrix | what V1.3 had deliberately decided, so this revision re-opens none of it |
| No application source was read | this revision makes no new claim about the codebase |

**Rule applied throughout:** no approved decision was changed or re-interpreted. Each correction settles a **design
detail inside** an already-approved decision (`POB-13`, `POB-14`, `POB-15`, `POB-17`). Where the baseline could not
settle the detail — who may create a patient record when no match exists — the item became a **registered open
matter** (`Q-N`, §W.6 of the architecture) rather than an assumption dressed as a decision.

**Types used below:** `REVISED` (content changed), `ADDED` (new content), `REPLACED` (removed and re-authored),
`CORRECTED` (a factual or reference error fixed), `SUPERSEDED` (V1.3 content deliberately overturned).

**How each register row was produced.** Every row below corresponds to an edit made to the file in this session, and
every edit was located by reading the V1.3 text first. The register covers **all 68 hunks** of the zero-context diff
(`git diff --no-index -U0`) V1.3 → V1.3.1, individually or through the row that names their section.

---

## 2. Scale of the revision

All values measured in this session — byte size with `[IO.File]::ReadAllBytes`, line counts with
`[IO.File]::ReadAllLines`, SHA-256 with `Get-FileHash`, and the diff with
`git --no-pager diff --no-index --no-color` (hunk counts at `-U0`, `-U1` and git's default `-U3`).

| Measure | V1.3 | V1.3.1 |
|---|---|---|
| Bytes | 289,289 | **322,621** |
| Lines | 3,235 | **3,463** |
| SHA-256 | `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` | `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` |
| Diff V1.3 → V1.3.1 | — | **+360 / −132 lines across 68 hunks at zero context — 51 at one line, 38 at git's default three** (net +228) |
| Top-level sections | `##` count 27 | **unchanged — 27** |
| Subsection headings | 106 `###` + 12 `####` | **107 `###` + 13 `####`** (+1, +1) — §A.2b and §I.7.6 |
| Open matters (`Q-*` rows) | 13 (`Q-A`…`Q-M`) | **14** (`Q-A`…`Q-N`; `Q-N` added) |
| Migrations named | 18 (`M-1`…`M-14`, `M-3a`, `M-3b`, `M-9a`, `M-10a`) | **18 — none added, none removed; `M-3b`, `M-13`, `M-14` changed in substance** |
| Work packages | `WPA-0`…`WPA-15` | unchanged — 16; `WPA-7`, `WPA-15` scope text revised |
| Register items in this log | — | **46 rows across 45 distinct edits** (`RA-01`…`RA-19`, `RB-01`…`RB-07`, `RC-01`…`RC-06`, `RF-01`…`RF-14`; `RA-17` and `RB-07` describe the same edit) |
| Status | `REVISED — AWAITING PRODUCT OWNER APPROVAL` | `REVISED — AWAITING PRODUCT OWNER APPROVAL` (unchanged; V1.3.1 is **not** approved) |
| Line endings / BOM / final newline | CRLF, no BOM, one trailing newline | **CRLF (3,463), no BOM, one trailing newline** |

**What the numbers do not say.** The growth is concentrated in three places: §I.7.2/§I.7.6 (the patient-account schema
and lifecycle), §I.3 (the challenge index and the consumption transaction) and §J.3/§J.3.3 (the idempotency store).
Those are exactly the three defects. Nothing outside them was rewritten: the diff touches 22 distinct sections, and
most of those are cross-references, acceptance criteria, test names or migration descriptions that had to stop
repeating the defective statement.

---

### 3.1 Correction A — the patient-account lifecycle

**The defect as the owner stated it:** `patient_accounts.patient_id` was declared `NOT NULL`, while the same section
described an account created and held *before* linkage was determined; and the verification transaction wrote
`contact_verified_at` and `status='active'` together, so "contact verified but patient record unresolved" had no
representable state and could not be stored.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `RA-01` | `REVISED` | §I.2 verify row | The patient clause no longer says verification sets `status='active'`. It sets `contact_verified_at` and then **resolves patient-record linkage in the same transaction**, and states that verification alone never activates a patient account | defect A |
| `RA-02` | `REPLACED` | §I.3 consumption transaction, step 5 | The patient branch now writes **`contact_verified_at` only**, adds `organization_id = :challenge_organization_id` to the predicate, and calls **`resolve_patient_link(account)`** in the same transaction — named as the only writer of `patient_id`, `patient_link_confirmed_at` and any transition to `active` | defect A |
| `RA-03` | `REVISED` | §I.3 properties 1–4 | Property 1 now says "active but unverified" **and "active but unlinked"** cannot exist, and that "verified but not yet linked" **can** — `pending_patient_link`, the state V1.3 could not represent. Property 2 adds that `disabled`/`locked` are never overwritten by verification. Property 3 adds that linkage does not run when the verification update matched no row. Property 4 extends the one-writer claim to the linkage columns | defect A |
| `RA-04` | `ADDED` | §I.3, before the consumption block | States that the transaction is also the **entry point of linkage**, which runs inside it so "verified and resolvable" cannot be observed as two points in time | defect A |
| `RA-05` | `REVISED` | §I.7.1 | "Verified contact is required before activation" now adds that it is **not the only requirement**: activation also needs one confirmed patient record | defect A; `POB-13`, `POB-15` |
| `RA-06` | `REPLACED` | §I.7.2 schema block and rationale | `patient_id` becomes **`NULL`-able until linkage is resolved**; adds `patient_link_confirmed_at`, `patient_link_source`, `last_link_attempt_at`; the plain `UNIQUE (organization_id, patient_id)` becomes a **partial unique index** `WHERE patient_id IS NOT NULL`; a **composite FK** `(organization_id, patient_id) → patients (organization_id, id) ON DELETE RESTRICT` replaces the comment "must belong to the same organisation"; three `CHECK`s added (`ck_patient_link_facts_together`, `ck_patient_active_requires_link`, `ck_patient_status`). Four numbered reasons explain why the nullability is not a hole, and the `patients` unique index the composite FK needs is stated | defect A |
| `RA-07` | `REPLACED` | §I.7.2 linkage rule and re-enable paragraph | Linkage is resolved **after** verification and has three named outcomes (single match → link and activate; no match → `pending_patient_link`; several → `pending_patient_link`, never a guess). The re-enable paragraph no longer claims that disabling writes `status='disabled'` on every account: the **organisation flag** refuses access and rewrites nothing, and `disabled` is a separate per-account administrative act | defect A; `POB-13` |
| `RA-08` | `REVISED` | §I.7.3 table | "When disabled" adds that **no account row is rewritten**; "Records on disable" no longer claims accounts move to `disabled`; "Re-enable" names how the same account and record are found; "Account states" is replaced by the **five states** with the activation reference; two rows added — **linkage resolution** and **staff confirmation** | defect A |
| `RA-09` | `REVISED` | §I.7.5 steps 1, 2, 3, 5 | Registration creates the account with **`patient_id NULL`** — no linkage decision on an unverified identifier; confirmation sets `contact_verified_at` and calls `resolve_patient_link` in the **same transaction**; "until then" becomes "until the account is `active`", covering both pending states; step 5 adds that verification proves possession of the destination, **not** ownership of a patient record | defect A |
| `RA-10` | `ADDED` | **§I.7.6** (new subsection) | The single place where the lifecycle is defined: the **five states** with what each means, its nullability, whether it authenticates and how it is entered/left; the **activation predicate written once**; the **three linkage outcomes** with what each writes and who may resolve it; the **staff confirmation operation** (authorisation, preconditions, transaction, refusals, audit, session); and what the design deliberately does not do | defect A |

| `RA-11` | `REVISED` | `M-13` (§N.2) | The migration now creates the nullable column, the composite FK, the partial unique index, the three `CHECK`s and the `patients` unique index — described as created, not implied | defect A |
| `RA-12` | `ADDED` | §N.2, after the `M-3` note | States the **two objects `M-13` creates outside `patient_accounts`** (the `patients (organization_id, id)` unique index and the partial unique index), that both are forward-only and idempotent, and that neither reads or rewrites a `patients` row — `M-13` stays schema-only | defect A |
| `RA-13` | `REVISED` | §N.5 data-act row | "Patient-account creation" now says explicitly that no `patients` row and no business `organizations` row is touched, and that staff link confirmation is ordinary audited application behaviour, not a data act | defect A; §N.5 |
| `RA-14` | `REVISED` | `WPA-15` (§U.2) | Scope now names the five states, the patient completion branch, `resolve_patient_link`, the staff confirmation endpoint, the full activation predicate and re-enable/duplicate prevention; `Q-N` added to `Blocked by` for the *no-match* branch only | defect A |
| `RA-15` | `REVISED` | §V `WPA-15` acceptance | The old one-statement invariant is replaced by measurable criteria: the five states are the only states; `active` impossible without verified contact **and** `patient_id` **and** a confirmed link; no-match and ambiguous-match stay pending and authenticate nothing; an ambiguous match never auto-links and never creates a record; staff confirmation links, activates and audits without contact values, refuses a record that already owns an account and is `404` across organisations; pending states cannot log in or book | defect A |
| `RA-16` | `REVISED` | §Q.2 `WPA-15` tests | Nine original test names retained (one renamed to `test_disable_does_not_rewrite_account_state`) and **thirteen lifecycle tests** added, each named | defect A |
| `RA-17` | `REVISED` | §Q.3 adversarial list | Adds a **pending-state account used as if active**, a **cross-organisation staff link confirmation**, and a **patient identifier identical to a staff identifier** (shared with `RB-07`) | defects A, B |
| `RA-18` | `ADDED` | §W.6 `Q-N` | Registers, with what it blocks, whether a verified contact with **no** matching patient record may create its own record through self-service; the conservative reading (staff create it) is adopted and labelled as the interim rule | defect A; `POB-13`, `POB-15` |
| `RA-19` | `REVISED` | §X.2 `M-13` rollback | The drop is stated as **not neutral**: it removes the partial unique index and the composite FK, and with them the "at most one account per patient record" guarantee | defect A |

### 3.2 Correction B — the verification-challenge ownership namespace

**The defect as the owner stated it:** the live-challenge uniqueness rule used
`COALESCE(staff_user_id, patient_account_id)` with no owner namespace, so a staff identity and a patient account whose
identifiers happened to carry the same value would collide — the second principal's live challenge would be refused
because of the first principal's.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `RB-01` | `REPLACED` | §I.3 `uq_challenge_live_owner` | The index is now `(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose)`, with a paragraph explaining that both columns are `text` drawn from different tables so an identical string is possible, that the namespace must therefore lead the key, and that `purpose` stays in the key so `registration` and `contact_change` are distinct intents | defect B |
| `RB-02` | `ADDED` | §I.3, after the index | A **three-fact table**: exactly one owner column is populated and matches `owner_kind` (`ck_challenge_one_owner`); the owner reference points at a real owner (both FKs); the uniqueness scope is (namespace, owner, purpose). Then the **effect on the two flows**: staff and patient live challenges are independent, resend supersedes only within one owner's own namespace, and the provider-independent design, TTL, attempt counter, constant-time comparison and single-use rule are untouched | defect B |
| `RB-03` | `REVISED` | §I.4 abuse table | The verification-spam row now names the **namespace** in the rule instead of "one live challenge per owner" | defect B |
| `RB-04` | `REVISED` | `M-3b` (§N.2) | The migration row states the corrected index key explicitly | defect B |
| `RB-05` | `REVISED` | `WPA-7` (§U.2) | Scope names the namespace-keyed index, and states that `WPA-7` delivers the **staff** completion path while the **patient** completion path belongs to `WPA-15` — the dependency the polymorphic table always implied | defect B |
| `RB-06` | `REVISED` | §V `WPA-7` acceptance, §Q.2 `WPA-7` tests | Acceptance adds that a staff identity and a patient account sharing an identifier value can each hold a live challenge, and that a second challenge **in the same namespace** supersedes; three named tests cover it (`…do_not_collide_on_equal_identifiers`, `…same_namespace_supersedes`, `…owner_kind_must_match…`) | defect B |
| `RB-07` | `REVISED` | §Q.3 adversarial list | Adds the identifier-equals-staff-identifier case to the adversarial set (the same edit as `RA-17`) | defect B |

### 3.3 Correction C — idempotency response-body nullability

**The defect as the owner stated it:** `provisioning_idempotency.response_body` was declared `NOT NULL`, while the
retention rule permitted setting it to `NULL` after an approved window — a schema declaration the documented future
pruning step would necessarily violate.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `RC-01` | `REVISED` | §J.3 store table | `response_body` becomes **`jsonb NULL`**, with the reason stated in the row; two `CHECK`s added — the body may be `NULL` only when `body_pruned_at` is set, and `body_pruned_at >= created_at` | defect C; `POB-17` |
| `RC-02` | `ADDED` | §J.3.3 rules | Two rows: **"Nullability agrees with that rule"** (the constraint now says exactly what the retention rule says) and **"Pruning is not implemented"** (no job exists, so every row `WPA-8` creates has a non-null body; the nullability is a future allowance `Q-L` would authorise) | defect C; `Q-L` |
| `RC-03` | `REVISED` | `M-14` (§N.2) | The migration row declares `response_body jsonb NULL` and both checks, and keeps "no `expires_at`, no expiry index, no delete path" | defect C |
| `RC-04` | `REVISED` | §V `WPA-8` acceptance | Adds the nullability invariant: a `NULL` body only on a row with `body_pruned_at` set, and an un-pruned row with a null body refused by the database | defect C |
| `RC-05` | `REVISED` | §Q.2 `WPA-8` tests | Adds `test_unpruned_row_cannot_have_null_response_body` | defect C |
| `RC-06` | `REVISED` | §X.2 `M-14` rollback | States that a pruned body is already `NULL`, so the drop loses nothing retention had not released — and that it loses the **row**, which is why the retry-window rule exists | defect C |

### 3.4 Front matter, registers and cross-references

These are not cosmetic: a document that still describes itself as V1.3, or still points at a matrix that does not
exist, is exactly the class of error that makes a revision untrustworthy.

| ID | Type | Section | What changed |
|---|---|---|---|
| `RF-01` | `CORRECTED` | Header | `Document ID` → `..._V1.3.1`, `Version` → `1.3.1 (Revision 5)`, the **Predecessor** line now names V1.3 first (and keeps V1.2, V1.1, V1.0), the status becomes `REVISED — AWAITING PRODUCT OWNER APPROVAL`, the correction-scope line names the **three** defects, and the evidence line becomes `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED` with `IMPLEMENTATION: NOT AUTHORIZED` |
| `RF-02` | `REVISED` | §A.1 revision history | A **Revision 5 — V1.3.1** row is added; the V1.3 row is relabelled `SUPERSEDED by Revision 5 for architecture content` and preserved byte-for-byte; the closing note now says all four predecessors are byte-identical to what their own revisions produced |
| `RF-03` | `ADDED` | §A.2b (new) | **"Why Revision 5 exists: three consistency defects"** — the `A`–`C` rows in the owner's terms, what the revision did not do, and the one question it had to register rather than decide |
| `RF-04` | `CORRECTED` | §A.2a row `B` | The historical row that recorded Revision 4's `contact_verified_at` + `status='active'` pairing now carries a parenthetical stating that Revision 5 corrects that pairing and pointing at §A.2b row A — the old text is preserved as history, not left standing as current design |
| `RF-05` | `REVISED` | §A.4 method | States that this revision read documents only and **re-inspected no application source**, so no statement about the codebase changed |
| `RF-06` | `REVISED` | §A.6 reading map | Adds rows for the V1.3 → V1.3.1 change log, the V1.3.1 matrix, the patient-account lifecycle (§I.7.6), the challenge namespace and idempotency body nullability; the V1.2 → V1.3 log is marked historical. Also corrects three dangling `§I.3.x` references that named subsections §I.3 does not have |
| `RF-07` | `REVISED` | §B.2 | Adds that **Revision 5 adds no twelfth requirement** and that the three corrections sit inside rows 4 and 8 |
| `RF-08` | `REVISED` | §B.3 items 2, 4, 5 | Item 2 states that the patient principal now has a representable "verified but unlinked" state; item 4 states that the response body is declared nullable and may be `NULL` only after recorded pruning; item 5 moves the status to V1.3.1 |
| `RF-09` | `REVISED` | §G.9 population row and `G-P5` | The patient-account row says `patient_id` exists **once linkage is resolved**; `G-P5` now states the two uniqueness rules precisely (one account per patient record, one account per verified identifier) instead of "one row per (organisation, patient)" |
| `RF-10` | `REVISED` | §W.1 | Names all three reconciliation matrices, with the V1.3.1 matrix as the one that reconciles these three corrections |
| `RF-11` | `CORRECTED` | `WPA-0` (§U.2) | "(done — Revisions 1–3)" → **"(done — Revisions 1–5)"**; the row had already been stale in V1.3 |
| `RF-12` | `REVISED` | §T | The historical-versions row now lists V1.3 and says V1.3.1 was created from it, and that V1.3's companions are untouched |
| `RF-13` | `REVISED` | §Y.1 | "What producing this document did" now describes V1.3.1 and its three companions, and states that no new application-source measurement was taken |
| `RF-14` | `REVISED` | §Z.1, §Z.3, §Z.4 | §Z.1 adds V1.3 (base text), the V1.3 change log, the V1.3 matrix and the PO baseline as sources; §Z.3 replaces the V1.2→V1.3 size and sweep rows with the Revision 5 method rows, and adds a **V1.3-left-intact** row (`289,289 bytes / 3,235 lines / 333BA097…`); §Z.4 restates the index obligation for V1.3.1 and its companions |

### 3.5 Documents this revision created

| File | Role |
|---|---|
| `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md` | the corrected architecture (§3.1–§3.4 above) |
| `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` | **this file** |
| `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | the decision-by-decision reconciliation of the three corrections, with a blank PO acceptance block |
| `AMSDP_Architecture_V1.3.1_Completion_Report_V1.0.md` | what was done, what was checked, every measured figure, and what remains unverified |

## 4. V1.3 content deliberately retained

Retained **without change** — the register above does not touch any of it:

- **§A.1–§A.3 and §A.5** apart from the rows named; **§B.1, §B.4**; **§C** in full; **§D** in full.
- **§E, §F** — the role catalogue, the staff capability matrix, the patient `self.*` namespace, the scope rules.
- **§G.1–§G.8, §G.10** — organisation types, the membership model, effective dating, the four transitions, the five
  states, suspension, the one-managed-organisation rule. Only §G.9's patient-account row and `G-P5` changed.
- **§H** in full — token shape, switching, `ver` + `jti`, the re-login ruling, platform naming.
- **§I.1, §I.5, §I.6, §I.8** — the registration route inventory, channel configuration names, identifier login and
  namespaces, BMDC proofing.
- **§J.1, §J.2, §J.4–§J.7** — the provisioning transaction, the lock, the denial-audit path, the abuse policy. Only the
  `M-14` store description and §J.3.3's retention rules changed.
- **§K, §L, §M, §O, §P, §R** — platform administration, boundaries, the API surface, frontend impact, the threat
  assessment (apart from the shared §Q.3 list), subscription readiness.
- **§S, §U.1, §U.3, §X.1, §X.3** — deferrals, package numbering, rollback summaries, the `MT-01` position.
- **The 26 `POB` decisions and the 8 `D` rulings** as they landed in V1.3 — none was re-interpreted, and none of the
  three corrections needed a decision change.

---

## 5. V1.3 statements overturned

Three statements change meaning. Each is already counted in §3 under the ID shown; they are collected here so a
reviewer can see exactly what V1.3 said and why it could not stand.

| # | V1.3 said | V1.3.1 says | Counted as |
|---|---|---|---|
| `S-06` | `patient_accounts.patient_id` is `NOT NULL`; an account can nevertheless be created and held before linkage is determined | `patient_id` is **`NULL` until linkage is resolved**, uniqueness is a **partial** index over linked rows, and `active` is impossible without a confirmed link (a database `CHECK`) | `RA-06`, `RA-10` |
| `S-07` | The patient verification transaction sets `contact_verified_at` **and** `status='active'` together, so "verified but not active" cannot exist | The transaction sets `contact_verified_at` and resolves linkage **in the same transaction**; **"verified but not yet linked" exists as `pending_patient_link`**, and "active but unlinked" cannot exist | `RA-01`…`RA-04`, `RA-07`, `RA-09` |
| `S-08` | The live-challenge uniqueness key is `(COALESCE(staff_user_id, patient_account_id), purpose)`; `response_body` is `NOT NULL` | The key is `(owner_kind, COALESCE(...), purpose)`; `response_body` is **nullable with the null tied to recorded pruning** | `RB-01`, `RC-01` |

---

## 6. What this revision deliberately did not do

| Not done | Why, and what it would take |
|---|---|
| **No `POB` decision was changed, added or re-interpreted** | The three corrections are design detail *inside* approved decisions (`POB-13`, `POB-14`, `POB-15`, `POB-17`). Changing a decision is the Product Owner's act, not a revision act |
| **`Q-N` was not answered** | The baseline does not say who may create a patient record when no match exists. Guessing would be a silent decision; the conservative reading is labelled an interim rule and the question is registered with what closes it |
| **`Q-L` was not answered and no pruning was designed** | The retention *period* remains the owner's decision. This revision only made the schema agree with the rule V1.3 had already written; it added no job, timer or endpoint |
| **The Docs Index was not modified** | Explicit task instruction. V1.3.1 and its three companions are therefore **not yet registered**; the omission is recorded in §Z.4 of the architecture and must be closed by a separate index-maintenance task after approval |
| **V1.3 and its three companion documents were not touched** | They are the historical record. V1.3 remains **289,289 bytes / 3,235 lines / `333BA097…`**, re-measured in this session |
| **No code, migration, seed or data act** | Documentation act only. Every `CHECK`, index and constraint described here is **proposed**, not created; `M-13`/`M-14` still require their own approvals (§13.5, §15.3) |
| **No test was executed; no database, service or container was queried** | Same. Every test named in §3 is **specified**, not run |
| **No deployment** | `.clinerules` §15 was not used, and there is nothing deployable |
| **No Git action** | Nothing was staged, committed, pushed or branched while producing these documents |
| **Unrelated sections were not rewritten** | The three defects are corrected where they live; the rest of V1.3 is carried forward byte-for-byte except for the cross-references §3.4 lists |

---

## 7. Open items this revision leaves behind

| Item | What it is | What closes it |
|---|---|---|
| `Q-N` (new) | Whether a verified contact with **no** matching patient record may create its own record through self-service | A PO ruling. Until then staff create it, and the *no-match* branch of `WPA-15` is the only thing blocked |
| `Q-L` (carried) | How long the exact provisioning **response body** is retained before pruning | A PO ruling. The replay guarantee is unaffected for any value, and no pruning exists today |
| `Q-M` (carried) | Whether the MVP console **surfaces** suspend / lift | A PO ruling; the server-side control exists either way |
| `Q-A`, `Q-K` (carried) | Provider selection, and whether a self-service-disabled organisation still offers staff-assisted verification | PO decisions; both gate `VERIFIED` evidence, not the design |
| `Q-F`, `Q-H`, `Q-I`, `Q-J` (carried) | Exclusion constraint, cross-organisation patient identity, test database, data-act approvals | As recorded in §W.6 of the architecture |
| New tests | Thirteen `WPA-15` lifecycle tests, three `WPA-7` namespace tests and one `WPA-8` nullability test are **named**, not written | `WPA-7`, `WPA-8`, `WPA-15`, when those packages are separately authorised |
| Database enforcement of the new rules | `ck_patient_active_requires_link` and the idempotency checks are design statements until `M-13`/`M-14` are approved and run | Migration approval, then execution, then an independent read of the catalogue |

---

## 8. Measurement provenance

Every figure in this log was produced in this session by the command named beside it, and none was copied from another
document. Three points are stated so the numbers cannot be over-read:

1. **The diff is context-dependent.** `+360 / −132` is line-based; the hunk count is **68** at `-U0`, **51** at `-U1`
   and **38** at git's default `-U3`. The context width is stated every time a hunk count is quoted.
2. **The SHA-256 of V1.3.1 is the value after its last edit.** Editing the file again would change it; the completion
   report carries the same value, and it is the artefact to check first if a later edit is suspected.
3. **This log does not hash itself, and neither does the architecture.** Both quote figures only where a second
   artefact can confirm them; the completion report carries the table that ties the four files together.

---

## 9. Stop

This log is evidence of a **documentation act**. It confers no approval, authorises no implementation, migration, data
act, deployment or publication, and closes no open matter.

Until the Product Owner completes the acceptance block of
`AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` §8, V1.3.1 stays
**`REVISED — AWAITING PRODUCT OWNER APPROVAL`**, `WPA-1` stays unauthorised, `Q-N` stays open, and the Docs Index keeps
recording an earlier revision as current for this architecture.

**End of document.**
