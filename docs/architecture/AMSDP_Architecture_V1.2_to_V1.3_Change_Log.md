# AMSDP — Architecture V1.2 → V1.3 Change Log

**Document ID:** `AMSDP_Architecture_V1.2_to_V1.3_Change_Log`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.2.md` → `..._V1.3.md`
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This log records changes; it approves nothing.

---

## 1. Method, and how to read this log

**V1.2 was not edited.** V1.3 carries V1.2 as its **base text** and was then revised, so the trail shows exactly
what changed. V1.0, V1.1 and V1.2 remain in the tree, byte-identical to the versions the Docs Index and the V1.2
completion report recorded, and V1.3 is a new versioned file (`.clinerules` §11). No file was overwritten, moved,
renamed or deleted.

**Sources for every change**, in the precedence order applied (`V1.3 §A.3`):

| Source | What it authorises |
|---|---|
| The Product Owner's review of V1.2, which named four implementation-critical ambiguities — `A` membership lifecycle, `B` patient contact verification, `C` provisioning idempotency and retention, `D` suspension, revocation and history | the corrections that define this revision |
| `V1.3 §A.2a` (the four `A`–`D` rows) and `§A.1b` (what was not settled) | the defects **as stated in the document's own words** |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (`POB-01`…`POB-26`) | the business decisions each correction must still satisfy |
| `V1.2 §W.6` (`Q-A`…`Q-K`) | which questions were **already** registered open, so no correction silently answers one |
| Source code, read **only** | two factual corrections: no unique `(person, organisation)` index exists to conflict on (§G.10), and `patient_accounts` carries `contact_verified_at` and `status` (§I.7.2) |

**Rule applied throughout:** no approved decision was changed or re-interpreted. Each correction settles a
**design detail inside** an already-approved decision. Where the baseline could not settle the detail, the item
became a **registered open matter** — `Q-L` (body-retention period) and `Q-M` (whether suspension or revocation
surfaces exist in the MVP console) — rather than an assumption dressed as a decision.

**Types used below:** `ADDED` (new content), `REVISED` (content changed), `REPLACED` (removed and re-authored),
`CORRECTED` (a factual or reference error fixed), `SUPERSEDED` (V1.2 content deliberately overturned).

**How each register row was produced.** The rows below were derived from the measured diff between the two files,
not from memory: every one of the **89 hunks** of `git diff --no-index -U0` V1.2 → V1.3 was mapped to the heading
that contains it, and the register covers all 89. Where a single hunk spans several of the changes described, the
row says so.

---

## 2. Scale of the revision

All values measured in this session — byte size with `[IO.File]::ReadAllBytes`, line counts with `Get-Content … .Count`,
heading counts with `Select-String '^#{2,4} '`, and the diff with `git --no-pager diff --no-index --no-color -U0`.

| Measure | V1.2 | V1.3 |
|---|---|---|
| Bytes | 238,012 | **288,912** |
| Lines | 2,791 | **3,235** |
| Diff V1.2 → V1.3 | — | **+585 / −141 lines across 89 hunks** (net +444) |
| Top-level sections | `##` count 27 (26 sections `§A`…`§Z` + contents heading) | **unchanged — 27** |
| Subsection headings | 105 `###` + 5 `####` | **106 `###` + 12 `####`** (+1, +7) |
| Open matters (`Q-*` rows) | 11 (`Q-A`…`Q-K`) | **13** (`Q-A`…`Q-M`) |
| Migrations named anywhere in the document | 17 distinct codes (`M-1`…`M-14`, plus `M-3a`, `M-3b`, `M-9a`; `M-3` appears only as the retired predecessor) | **18 — `M-10a` added, and no other migration changed** (§3.5) |
| Work packages | `WPA-0`…`WPA-15` | unchanged — 16 |
| Register items in this log | — | **52** (`A-01`…`A-12`, `B-01`…`B-05`, `C-01`…`C-10`, `D-01`…`D-06`, `X-01`…`X-06`, `T-01`…`T-05`, `F-01`…`F-08`) |
| Status | `REVISED — AWAITING PRODUCT OWNER APPROVAL` | `REVISED — AWAITING PRODUCT OWNER APPROVAL` (unchanged; V1.3 is **not** approved) |

**What the numbers do not say.** A larger file is not a better one. The growth is concentrated: §G.5 (lifecycle),
§I.3/§I.7.5 (verification), §J.2–§J.3.3 (idempotency) and §N.2 (migrations) account for the great majority of the
added lines, because those are the four places where a decision was previously **asserted without a mechanism**.

---


## 3. The change register

The register is grouped by the correction it belongs to. `Section` values are V1.3 section names, not line numbers,
because a line number is wrong the moment the file is edited again.

### 3.1 Correction A — the membership lifecycle (`A`, hunks 15–38)

**The ambiguity as the owner stated it:** V1.2 called `status` a cached label in one place and let `G-I1`'s
uniqueness rest on `status='active'` in another; it said activation "needs no scheduler" without saying what, if
anything, writes the label; and it never said whether suspension is a state of the assignment row or something else.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `A-01` | `REVISED` | §G.4 `G-I1` | Uniqueness no longer rests on `status='active'`. The **serialised overlap check under the person-row lock** is named the primary control (the only mechanism that can see *future* ranges); the partial unique index on the derived label is demoted to a **belt that fires only if reconciliation is wrong** | ambiguity A; §G.5.1 |
| `A-02` | `REVISED` | §G.4 `G-I4` | A revoked, suspended or ended membership fails **on the next request** through the single predicate; the refusal is `403` because it concerns the caller's own session, not an existence oracle | ambiguity A |
| `A-03` | `REVISED` | §G.4 `G-I7` | "Never rewritten" is narrowed to **assignment facts**; the append-only audit is named as what preserves the previous value of every lifecycle-metadata write | ambiguity A; `POB-12` |
| `A-04` | `ADDED` | §G.4 `G-I11`, `G-I12`, `G-I14` | Three new invariants: `status` **is a derived label and can never grant access**; **only the four transitions `T1`–`T4` write lifecycle metadata**, so any other `UPDATE` on the table is a defect `WPA-11` must detect; a **terminal row's range is frozen**, and a wrong range is corrected by revoke + new grant, never by editing the past | ambiguity A |
| `A-05` | `REPLACED` | §G.5 opening ruling | Re-scoped from "assignments are never overwritten" to **"the facts of an assignment are never overwritten"**, and the document now says plainly that it *does* update lifecycle metadata — a total-immutability claim would describe a system this design does not have | ambiguity A |
| `A-06` | `ADDED` | §G.5 | A **fact-versus-metadata table**: which columns are write-once facts (who, what, where, from when, granted by) and which are lifecycle metadata written only by `T1`–`T4` | ambiguity A |
| `A-07` | `ADDED` | §G.5 | **One access predicate, written once and applied on every read**, with the explicit comment that `status` does not appear in it. Predecessor and successor hand over at the same instant through the *same query* — no actor, no cron, no worker | ambiguity A; `POB-16` |
| `A-08` | `ADDED` | §G.5 | **`T1` (`schedule_change`) specified step by step**: person-row `FOR UPDATE` → re-read the current assignment → overlap test **including scheduled rows** → insert the successor as `scheduled` → plan the predecessor's `effective_to`/`superseded_by_id`/`closed_reason='planned_successor'` → audit **both** rows → `reconcile_membership_status` | ambiguity A |
| `A-09` | `ADDED` | §G.5 | The **`T1`–`T4` table** (what each does, the exact columns it writes, the audit event it emits) plus the rationale: cancellation restores the predecessor's planned end; **suspension is not one of the four**; revocation is immediate while a **natural end is not an act at all and writes no audit event**; **nothing happens at the effective instant** (intent audited at `T`, outcome lives in the data); and `reconcile_membership_status` defined exactly — two `UPDATE`s in **close-then-promote** order, four callers, read-only detector mode, and the statement that it **cannot grant or withhold access** | ambiguity A; `POB-10`, `POB-12` |
| `A-10` | `ADDED` | §G.5.2 | Two tables replacing overlapping prose: the **five states** (`scheduled`, `active`, `suspended`, `ended`, `revoked`) with definition, access, terminality and exit; and the **six situations** (scheduled change, time-arrival, suspension, revocation, natural end, historical correction) with what acts, what decides, what the next request sees, session effect and audit event. Plus the **asymmetry** V1.2 left implicit — three states are time-relative, two are terminal facts — and the statement that **sessions are not destroyed** by suspension or revocation, because no authorisation decision is taken from the session row | ambiguity A |
| `A-11` | `REVISED` | §H.3 | Capability discovery now returns memberships, effective capabilities, and the branch/floor where the role carries one — consistent with the predicate being the authority | ambiguity A |
| `A-12` | `REVISED` | §G.10 | The backfill guard is **`WHERE NOT EXISTS` on `(staff_user_id, organization_id, effective_from)`**, not `ON CONFLICT DO NOTHING` — no unique `(person, organisation)` index exists for a conflict clause to fire on, so V1.2's wording described an insert that could not work as written. Every inserted row passes through `reconcile_membership_status` (caller **(b)**), so the backfill is re-runnable without changing a single label | measured fact; `CORRECTED` |

### 3.2 Correction B — patient contact verification (`B`, hunks 43–47)

**The ambiguity as the owner stated it:** V1.2 said a patient account becomes "verified", and separately that it
becomes "active", without saying whether those are one act or two — so a design that wrote only one of them could
leave an account `active` with no verified contact, or verified but unable to log in.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `B-01` | `REPLACED` | §I.2 verify row, §I.3 completion transaction | The completion block no longer has one anonymous "mark verified" step. It has **exactly one branch**, chosen by `ck_challenge_one_owner`: **staff** → `email_verified_at`/`mobile_verified_at` via `COALESCE` (never re-stamping a verification); **patient** → one statement writing `contact_verified_at = now()` **and** `status = 'active'` **together**, with `status = 'pending_verification'` **in the predicate** | ambiguity B |
| `B-02` | `ADDED` | §I.3 | **Four properties** the ordering buys, each previously asserted without a mechanism: "verified but not active" and "active but unverified" cannot exist; `pending_verification` being part of the predicate stops a stale code resurrecting a `locked` or `disabled` account; a **zero-row** patient update still consumes the challenge; and `contact_verified_at` has **exactly one writer** — `M-3b` gives it no default and no endpoint sets it | ambiguity B |
| `B-03` | `REVISED` | §I.3 challenge record, §I.4 table | The challenge table is stated as **one table with two possible owners** (`owner_kind` + exclusive-owner `CHECK`), one live challenge per owner (`uq_challenge_live_owner`, staff *or* patient), and the abuse table's verification row now states the same rule for both namespaces | ambiguity B |
| `B-04` | `REVISED` | §I.7.2 `patient_accounts` | The column comment makes the invariant explicit: `contact_verified_at` is **set only** by the §I.3 consumption transaction, together with `status='active'` — the schema is what makes the pairing unfalsifiable | ambiguity B |
| `B-05` | `ADDED` | §I.7.5 | A **patient verification end to end**, step by step, with the two facts that make it safe: **the organisation is on the account, never on the request** (a challenge issued through organisation A can only activate organisation A's account), and **patient-record linkage happens at or after completion, never at registration** — because the rule matches on the *verified* identifier, which does not exist until consumption | ambiguity B; `POB-13` |

### 3.3 Correction C — provisioning idempotency and retention (`C`, hunks 48–58)

**The ambiguity as the owner stated it:** V1.2 approved `POB-17`'s replay rule but gave the store an `expires_at`
and an "expiry housekeeping" job, so a **successful** record could be deleted and the replay guarantee then fail
silently; and it never said what makes two payloads *the same* payload, nor how the key is scoped.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `C-01` | `REPLACED` | §J.2 step 1.5 | The idempotency lookup is now a real step with three branches: **no row** → continue, the key is reserved at 5.5; **row with equal `payload_hash`** → replay the stored status and body, **write no audit**, and if the body was pruned reconstruct the response from `organization_id`; **row with a different `payload_hash`** → `409 IDEMPOTENCY_KEY_REUSED`, denial audited, nothing created. Scope printed in the step: `(staff_user_id, operation, idempotency_key)` | ambiguity C; `POB-17` |
| `C-02` | `ADDED` | §J.2 step 5.5 | The key is **reserved in the same transaction as the creation**, before the membership grant — so an attempt that fails later leaves **no** idempotency row and a retry is a clean first attempt | ambiguity C |
| `C-03` | `REVISED` | §J.2 concurrency paragraph | Two defences are distinguished: the person-row lock for the one-managed-organisation rule, and the **unique index on `(staff_user_id, operation, idempotency_key)`** for retries — two concurrent identical submissions cannot both insert; the loser re-reads the winner's committed row and replays it | ambiguity C |
| `C-04` | `REVISED` | §J.3 case table | Three cases added or sharpened: **same key, different operation** → the key is *not found in this operation's scope* and the request proceeds as a new key, never replaying another operation's result; **concurrent identical requests** → one commits, the other blocks and replays; **missing key** → `400 IDEMPOTENCY_KEY_REQUIRED`, because the key is mandatory on this endpoint | ambiguity C |
| `C-05` | `REPLACED` | §J.3 store table (`M-14`) | The store is specified column by column: `operation` (the scope token), `idempotency_key`, `payload_hash` over the **canonical** payload, `status_code`, `response_body`, `organization_id`, `created_at`, `body_retained_until`/`body_pruned_at`, and **`UNIQUE (staff_user_id, operation, idempotency_key)`**. The row now says in the document itself: **there is no `expires_at` and no delete path; a successful row is never removed** | ambiguity C |
| `C-06` | `ADDED` | §J.3 | The guarantee is stated **so it can be tested**: for each `(person, operation, key)`, at most one organisation is ever created and the result is reproducible; a refusal is never replayed as a success; and "the same payload" means the same **canonical** payload | ambiguity C |
| `C-07` | `ADDED` | §J.3.1 | **Canonicalisation** — the hash is taken over the canonical form of the **validated** payload: sorted keys, NFC-normalised strings, absent distinguished from explicit `null`, unknown fields rejected *before* hashing. Without this, dictionary ordering alone turns a legitimate retry into a `409` | ambiguity C; measured risk |
| `C-08` | `ADDED` | §J.3.2 | Why the key is scoped to **(person, operation)** and not to the person alone: a person-only scope is a **worse** failure mode — one client key could silently replay a *different* endpoint's result. `operation` is a **closed token set**, so a route rename cannot orphan stored keys | ambiguity C |
| `C-09` | `ADDED` | §J.3.3 | **Retention affects the body, never the row.** `response_body` may be pruned after `body_retained_until`; the row, `status_code`, `organization_id` and `payload_hash` live forever, so the replay guarantee survives pruning by reconstruction. **No timer, no housekeeping job, no cron** is introduced for this table. This is the substantive `POB-17` fix | ambiguity C; `SUPERSEDED` |
| `C-10` | `REVISED` | §J.7 row 4, §K row 4 | The concurrency-control inventory lists idempotency on `(staff_user_id, operation, idempotency_key)`, and the ambiguity register's idempotency row is closed **against that triple**, not against a vague "key" | ambiguity C |

### 3.4 Correction D — suspension, revocation and history (`D`, hunks 35–42, 83–84)

**The ambiguity as the owner stated it:** V1.2 used suspension and revocation almost interchangeably, never said
where a suspension is stored, and never said what happens to a suspension when the assignment it was applied to
ends or is replaced.

| ID | Type | Section | What changed | Driver |
|---|---|---|---|---|
| `D-01` | `ADDED` | §G.4 `G-I13` | **Suspension is a separate control keyed on (person, organisation), never a state of the assignment row** — `membership_suspensions` plus the `NOT EXISTS` arm of the predicate; suspending writes **no** assignment column | ambiguity D |
| `D-02` | `ADDED` | §G.5, §G.5.2 | Why suspension is not one of the four transitions, and what it means that it is **slot-keyed**: it **outlives any single assignment row**, so a successor **passes** the range test and **fails** the suspension test — a suspension therefore **does not cancel a planned change**, and collapsing the two is refused by design. Lifting writes `lifted_at`/`lifted_by` and **rebuilds nothing**; if the range has ended meanwhile, lifting restores nothing, which is the correct outcome rather than an oversight | ambiguity D |
| `D-03` | `REVISED` | §G.6 | **A suspension does not free the managed slot**: the one-managed-organisation rule is evaluated over assignments, so a suspended administrator still occupies it and a second organisation cannot be created by suspending the first | ambiguity D; `POB-09` |
| `D-04` | `REVISED` | §H.5 step 6, refusal table | The request path re-resolves `mem` through the §G.5 predicate on **every** request, with rows for **membership suspended** and **membership revoked**, and the statement of **why `ver` is not bumped**: `ver` exists to invalidate cached capability sets, and there is none — the membership is re-read, so a suspended person resumes on lift without a forced re-login, and a revoked person keeps a session that resolves to nothing | ambiguity D |
| `D-05` | `REVISED` | §X.2 rollback table | `M-10a` and `M-14` now have explicit rollback rows, and the `M-10a` one states the trap: **dropping the table silently lifts every suspension — access restored, not removed** — so it may be dropped only when no suspension is live, with the lifted set recorded first. `M-14`'s row says the drop is a *schema* downgrade only and that the design has **no delete path at all** | ambiguity D |
| `D-06` | `REVISED` | §O-8, §U.2 | The frontend row now includes **suspend / lift**, notes the control is **server-side by design** and that whether the MVP surfaces it is `Q-M`; `WPA-4`'s dependency list now names `M-10a` alongside `M-1`, `M-2`, `M-9`, `M-10` | ambiguity D |

### 3.5 Migrations touched (hunks 59–63)

| ID | Type | Migration | What changed | Why |
|---|---|---|---|---|
| `X-01` | `REVISED` | `M-2` | Backfill guard changed from `ON CONFLICT DO NOTHING` to **`WHERE NOT EXISTS` on `(staff_user_id, organization_id, effective_from)`**; the row keeps its "own approval before it runs" stamp and its reversal note (deleting the rows it created) | V1.2's clause had no index to conflict on |
| `X-02` | `REVISED` | `M-3b` | Now **`account_verification_challenges` as one polymorphic table** with an exclusive-owner `CHECK` and one-live-challenge-per-owner, instead of a staff-only challenge table | correction B |
| `X-03` | `REVISED` | `M-10` | Adds **`revoked_at`, `revoked_by`, `reconciled_at`** and a column comment marking `status` a **derived label** | corrections A, D |
| `X-04` | `ADDED` | `M-10a` | **`CREATE TABLE membership_suspensions`** — `suspended_at`, `suspended_by`, `suspend_reason`, `suspended_until` (NULL = indefinite), `lifted_at`, `lifted_by`, `lift_reason`; **partial unique `(staff_user_id, organization_id) WHERE lifted_at IS NULL`** plus an index supporting the predicate's `NOT EXISTS` arm. A separate migration because it is a **new table, not a column**, it must be **independently reversible**, and it must **outlive** the assignment rows it suspends | correction D |
| `X-05` | `REVISED` | `M-13` | Now also lands the **`account_verification_challenges.patient_account_id` → `patient_accounts.id` foreign key** (the column itself ships in `M-3b`), so a challenge's owner cannot dangle | correction B |
| `X-06` | `REVISED` | §N.3 ordering | The dependency chain now reads `M-1, M-2, M-9, M-10, M-10a` for `WPA-4` | correction D |

**No other migration changed.** `M-14`'s row already carried the triple and the `UNIQUE` constraint; what V1.3 adds
around it is the *semantics* (`§J.3.1`–`§J.3.3`) and the explicit "no `expires_at`, no expiry index, no delete path"
note. **No migration was run, and this log authorises none.**

### 3.6 Tests, threats and acceptance (hunks 58, 65–69, 73–75)

| ID | Type | Section | What changed | Why |
|---|---|---|---|---|
| `T-01` | `REVISED` | §Q.2 `WPA-4` | The test row now covers **suspension, lift, cancellation, natural end and the stale-label detector**, and names **eleven** new `test_*` cases (e.g. `test_suspension_survives_successor_becoming_effective`, `test_natural_end_writes_no_audit_event`, `test_stale_active_label_still_fails_the_predicate`) so acceptance is a list, not an adjective | corrections A, D |
| `T-02` | `REVISED` | §Q.2 `WPA-8` | The test row now covers the **idempotency contract**: key-order independence, defaulted-field omission, per-operation scope ("the same key under a different operation is a different key"), **no row deletion**, and `body_pruned` replay | correction C |
| `T-03` | `REVISED` | §Q.3 | The isolation matrix's entity list adds **membership assignments and membership suspensions**; the adversarial list adds a **suspended** membership token, a **second managed membership attempted while the incumbent is suspended**, and a **provisioning replay whose stored body was pruned** | corrections A, C, D |
| `T-04` | `ADDED` | §P `T-23` | New threat row: **idempotency-key abuse** — replaying another person's result, or forcing a key collision — with the control (per-person scope, canonical payload hash, `404`/`409` without disclosure) | correction C |
| `T-05` | `REVISED` | §V acceptance criteria | `WPA-4`, `WPA-8` and `WPA-15` acceptance rows updated, including the **one-statement invariant** for `WPA-15`: no `patient_accounts` row `active` with `contact_verified_at` NULL, and none `pending_verification` with it non-NULL | corrections B, C, D |

**Every one of these is a *specified* test, not a run test.** No test in this family has been executed; §4 of the
V1.3 completion report records that plainly.

### 3.7 Front matter, registers and self-references (hunks 1–14, 70, 76–89)

These are not cosmetic in every case: `F-01` and `F-07` fix **wrong statements about which document is which**, which
is exactly the class of error that makes a revision untrustworthy.

| ID | Type | Section | What changed |
|---|---|---|---|
| `F-01` | `CORRECTED` | Header | `Document ID` and the `Assessed revision` line moved from V1.2 to V1.3 |
| `F-02` | `REVISED` | §A.1 revision history | A **Revision 4 — V1.3** row added; the **V1.2** row relabelled as its own act, not "this document"; the closing note now says all three predecessors remain byte-identical to what their own revisions produced |
| `F-03` | `ADDED` | §A.2a | **"Why Revision 4 exists: four implementation-critical ambiguities"** — the `A`–`D` rows in the owner's terms, so a reader meets the defect before the fix |
| `F-04` | `REVISED` | §A.6 how to read this revision | Rows added for the **membership lifecycle**, **patient contact verification** and **idempotency** (canonicalisation, concurrency, retention); the reconciliation-matrix row now names **both** matrices; a **V1.2 → V1.3 change log** row added; the V1.1 → V1.2 log relabelled **historical** |
| `F-05` | `REVISED` | §B.2 | Requirements 3, 4 and 8 now point at the sections that actually perform them (§G.5.2, §G.5.3, §I.3.4, §J.3.1–§J.3.3), with the note that **Revision 4 adds no eleventh requirement** |
| `F-06` | `REPLACED` | §B.3 item 3 | The five-things summary no longer asserts that activation "needs no scheduler" as an aside; it states the **four transitions**, the **derived label** and the **suspension control**, and points at §G.5.2 |
| `F-07` | `CORRECTED` | §W.1, §W.2, §W.3, §W.6 | Stale `V1.2` self-references corrected to **V1.3** (§W.2, §W.3, §W.6 `Q-B`/`Q-C`/`Q-E`/`Q-F`/`Q-G`/`Q-I`); **`Q-L` and `Q-M` added** to the open-matters table; **two stray blank lines removed** so the table renders as one table and the following heading is not swallowed; the §W.1 intro now names both matrices |
| `F-08` | `REVISED` | §T, §Y.1, §Z.1, §Z.3, §Z.4 | §T's protected-files row widened to include **V1.2**; §Y.1's "what producing this document did" now describes **V1.3** and its companions; §Z.1 gained the row declaring that **`..._Architecture_V1.2.md` (full) is the base text of this revision**; §Z.3 gained the measured **revision size** (`+585 / −141`, 89 hunks), the **contradiction-sweep** record and the **V1.2-intact** row; §Z.4's Docs-Index bullet restated so the omission is named, not implied |

---

## 4. V1.2 content deliberately retained

Retained **without change** — the register above does not touch any of it:

- **§A** precedence and the four-correction framing; **§B** requirement reconciliation apart from the rows named.
- **The 26 `POB` decisions and the 8 `D` rulings** as they landed in V1.2 — no decision was re-interpreted.
- **§C–§F**: the role matrix, the three planes, tenant/platform separation, the branch → floor → room hierarchy, the
  plan tiers and the one-tenant-key rule (`organization_id`).
- **§G.1–§G.3, §G.7–§G.9**: organisation types, the membership model, scoping rules, and the one-managed-organisation
  rule's **text** — only its interaction with suspension (`§G.6`, `D-03`) is new.
- **§H.1–§H.4, §H.6**: token shape, claims, and the capability payload.
- **§I.1, §I.2, §I.5, §I.6, §I.8**: registration routes, channel configuration, and BMDC proofing.
- **§J.1, §J.4–§J.6, §J.8**: the provisioning policy, the audit-consistency argument, denial recording, and the
  out-of-scope list (payments).
- **§K–§R**: the ambiguity register, the layer/capability maps, the test posture, the frontend impact table, the
  threat assessment, the isolated-isolation matrix apart from the added entities, the subscription readiness table.
- **§S–§Z** structure: deferrals, protected files, work packages, acceptance criteria, open matters, rollback,
  evidence sections.

---

## 5. V1.2 statements overturned

Five statements changed meaning. Each is **already counted** in §3 under the ID shown; they are collected here so a
reviewer can see exactly what V1.2 said and why it could not stand.

| # | V1.2 said | V1.3 says | Counted as |
|---|---|---|---|
| `S-01` | The idempotency store carries `expires_at` and is cleaned by "expiry housekeeping" | **No `expires_at`, no timer, no housekeeping, no delete path.** Only the response *body* is prunable; the row and its integrity fields live forever | `C-09` |
| `S-02` | Assignments "are never overwritten" | **The facts are never overwritten**; lifecycle metadata is written by exactly four audited transitions, with the prior value recorded in the append-only audit | `A-05`, `A-06` |
| `S-03` | `G-I1`'s uniqueness is enforced by the partial unique index on `status='active'` | The **serialised overlap check** is the control; the index is a belt on a derived label that can go stale | `A-01` |
| `S-04` | The membership backfill uses `ON CONFLICT DO NOTHING` | **`WHERE NOT EXISTS` on `(staff_user_id, organization_id, effective_from)`** — no unique index exists for the conflict clause to fire on | `A-12` |
| `S-05` | Patient verification and patient activation are described as separate steps | **One statement in one transaction** writes `contact_verified_at` and `status='active'` together, with `pending_verification` in the predicate — neither state can exist without the other | `B-01`, `B-02` |

---

## 6. What this revision deliberately did not do

| Not done | Why, and what it would take |
|---|---|
| **No `POB` decision was changed, added or re-interpreted** | The four corrections are design detail *inside* approved decisions. Changing a decision is the Product Owner's act, not a revision act |
| **`Q-L` and `Q-M` were not answered** | The baseline does not answer them. Guessing a retention period or assuming a console surface would be a silent decision; both are registered with what closes them |
| **The Docs Index was not modified** | Explicit task instruction. V1.3 and its three companion documents are therefore **not yet registered** — the omission is recorded in §Z.4 and must be closed by a separate index-maintenance task after review |
| **No code, migration, seed or data act** | Documentation act only. Nothing in §3 authorises implementation, and §N of the architecture already requires separate approval per migration |
| **No test was executed; no database, service or container was queried** | Same. Every test named in §3.6 is **specified**, not run |
| **No deployment** | `.clinerules` §15 was not used, and there is nothing deployable |
| **No Git action** | Nothing was staged, committed or pushed while producing these documents. At the time of writing all six files — V1.2, its three companions, V1.3 and this log — are **untracked** in the working tree; publication is a separate act under `.clinerules` §14 and has not been taken |
| **The exclusion constraint was not added** | `Q-F` remains open: `btree_gist` availability was never verified because no database was queried. §G.5.1 says so rather than claiming a constraint the migration does not contain |
| **Two pre-existing Markdown table splits were left alone** | In §N.2 and §X.2 a blank line divides a long table into two blocks. V1.2 has the same shape; repairing it is a formatting change unrelated to corrections `A`–`D`, and this revision does not perform unrelated rewrites |

---

## 7. Open items this revision leaves behind

| Item | What it is | What closes it |
|---|---|---|
| `Q-L` | How long the exact provisioning **response body** is retained before pruning | A Product Owner decision; the replay guarantee is unaffected for any value, because the row survives and the response is reconstructed from `organization_id` |
| `Q-M` | Whether the MVP console **surfaces** suspend / lift, or the control stays API/operations-only | A Product Owner or product decision; the server-side control exists either way (§G.5.2, `G-I13`) |
| `Q-F` (carried) | Whether the exclusion constraint is added or explicitly declined | `WPA-14` acceptance, with `btree_gist` availability verified against a real database |
| `M-10a` ordering | It must ship **after** `M-10` and **before** any code that evaluates the suspension arm of the predicate | §N.3's chain, and `WPA-4`'s package boundary |
| New tests | Eleven `WPA-4` cases and seven `WPA-8` cases are **named**, not written | `WPA-4` / `WPA-8`, when those packages are separately authorised |
| Canonicalisation dependency | `T-23`'s control depends on §J.3.1 being implemented as written, not merely described | `WPA-8` acceptance |

---

## 8. Verification actually performed for these documents

Every figure below was measured on this tree, and is reproducible with the command named. **Re-measured on 2026-12-10**
for sign-off: the script wrote its output to a scratch file outside the document set, which was then read back and
deleted, because this session's terminal output did not render legibly. **Four figures changed at that point** and are
recorded below at their corrected values — V1.3's own size and SHA-256 (the §Z.3 correction edited V1.3 after the first
measurement), the hunk context width (the first pass did not state it), the working-tree entry count (four untracked
documents from the V1.2 work package sit beside this package's documents), and three contradiction-sweep counts (the
sweep row is part of the file it sweeps, so editing §Z.3 raised them).

| Check | Method | Result |
|---|---|---|
| Every hunk accounted for | `git --no-pager diff --no-index -U0` V1.2 → V1.3, each hunk mapped to its containing heading | **89 hunks at zero context** — 61 at one line, 46 at git's default three — **89 mapped**; the seven register groups in §3 cover all of them |
| Revision size | the same diff, `--numstat` and hunk counting | **+585 / −141 lines, net +444, 89 hunks** (zero-context count; the same change is 46 hunks at default context, which is why the width is stated) |
| V1.3 identity | `[IO.File]::ReadAllBytes`, `ReadAllLines`, CR / LF / CRLF regex counts, `Get-FileHash` | **289,289 bytes**, **3,235 lines**, **no BOM**, **CR 3,235 / LF 3,235 / CRLF 3,235, lone LF 0**, **final newline present**, SHA-256 `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` — see the provenance note above: the earlier 288,912 / `7EF1B0…` reading predates the §Z.3 correction |
| V1.2 untouched | same byte and line measurement, plus `Get-FileHash` | **238,012 bytes**, **2,791 lines**, SHA-256 `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` — **identical to what its own V1.2 completion report recorded**, so V1.2 was read, never written |
| Structure | `^## `, `^### `, `^#### ` counts on both files | V1.2 **27 / 105 / 5** → V1.3 **27 / 106 / 12** |
| Open matters | rows whose first cell is a `Q-` code, both files | V1.2 **11** (`Q-A`…`Q-K`) → V1.3 **13** (`Q-A`…`Q-M`) |
| Contradiction sweep | case-insensitive whole-file search, re-run on the final file; every matching line printed and read | `expires_at` **17**, `housekeeping` **5**, `scheduler` **6**, `cron` **3**, `lazily` **1**, `used_at` **3**, `immutab` **4**, `never rewritten` **5**, `four transitions` **3**, `status='active'` **19**, `contact_verified_at` **13**, `pending_verification` **9**, `membership_suspensions` **12**, `M-10a` **6**, `V1.2` **43**. Three counts are higher than the first pass recorded (16 / 12 / 36) because §Z.3 itself was edited after that pass and the new text names patterns — the direction is upward **because the sweep row is part of the file it sweeps**, which is why the counts are quoted as measured rather than as meaningful |
| Sweep outcome | reading those hits | Every surviving hit is deliberate: **descriptions of the defect** (the §A.2a rows, §A.3, §J.3.3, §G.5.4), **other tables' `expires_at`** (sessions §H.3–§H.5, challenges §I.3, and `M-14`'s explicit *absence* of one), **negative statements** ("no cron, no worker, no queue", "no scheduler is required or introduced"), **the derived-label caution** (`status='active'` listed only in predicate/index/defect contexts), and **lineage** (`V1.2` as predecessor, base text or defect). Each count includes the §Z.3 sweep row itself, which names the patterns — so no pattern is clean, and none needed to be |
| Git working-tree state | `git --no-pager status --porcelain -- docs/architecture` | **seven `??` entries** — this package's three (`AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md`, `AMSDP_RBAC_…_V1.3.md`, `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`) plus four still-untracked documents from the V1.2 work package (`…_V1.1_to_V1.2_Change_Log.md`, `…_V1.2_Completion_Report_V1.0.md`, `…_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`, `AMSDP_RBAC_…_V1.2.md`). Nothing staged, nothing committed, nothing deleted |

**What is *not* verified.** Nothing here verifies runtime behaviour, because nothing was run: no test, no migration,
no query, no container, no deployment. V1.3 is **`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**,
and this log inherits that status exactly. The only "verified" claims in this document are about **bytes, lines,
headings, diff hunks and search hits** — artefacts of a documentation act, at the evidence level `.clinerules` §7
calls `IMPLEMENTED` for a document and nothing beyond it.

---

## 9. Stop

This log records a documentation act. It approves nothing and authorises no implementation, no migration, no data act,
no deployment and no publication.

The next act belongs to the Product Owner: read V1.3 against this log, then **approve, amend or reject** it. Until that
happens `WPA-1` may not be considered for authorisation, `Q-L` and `Q-M` stay open, and the Docs Index continues to
record an earlier revision as current for this architecture.

**End of document.**
