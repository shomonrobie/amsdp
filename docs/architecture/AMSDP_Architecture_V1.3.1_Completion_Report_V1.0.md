# AMSDP — Architecture V1.3.1 Completion Report

**Document ID:** `AMSDP_Architecture_V1.3.1_Completion_Report`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Task:** narrow, documentation-only consistency correction of Architecture V1.3 (three defects: patient-account
lifecycle, verification-challenge ownership uniqueness, idempotency response-body nullability)
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Evidence level:** `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`
**Authority:** none. This report records what was done and measured; it approves nothing and authorises nothing.

---

## 1. What was produced

| # | File | Role |
|---|---|---|
| 1 | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md` | the corrected architecture — a **copy of V1.3** with the three corrections applied |
| 2 | `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` | 46 register rows covering every edit, with the measured scale and the statements overturned |
| 3 | `docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | 20 required elements reconciled element by element, plus a blank Product Owner acceptance block (§8) |
| 4 | `docs/architecture/AMSDP_Architecture_V1.3.1_Completion_Report_V1.0.md` | **this report** |

**This task created and wrote only the four files above.** V1.3 and its three companion documents, V1.2 and its four,
V1.1, V1.0, the Docs Index, the two PO baseline documents and every application file were **not** written by this task.
Two **pre-existing** uncommitted changes were already in the working tree when it began and were left exactly as found —
they are measured and disclosed in §2.1, not glossed.

---

## 2. Scope boundaries — what this task did not do

Each line is a statement about this session, not a plan.

| Not done | Evidence |
|---|---|
| No production or test code change | no file outside `docs/architecture/` was written |
| No database query, connection, migration, seed, backfill or schema execution | no client was invoked; no `psql`, no SSH, no container command |
| No test execution and no claim that tests passed | §8 lists what is claimed |
| No container, environment, `.env` or credential change | none attempted |
| No frontend change, and no owner-protected file touched | no frontend file was read, edited or reverted by this task; the five pre-existing `frontend/` modifications recorded in §2.1 were left as found |
| No Git staging, commit, push, merge or branch change | no state-changing Git command was run; the four files are untracked additions and the pre-existing changes in §2.1 are exactly as they were (working tree inspected read-only with `git status` / `git diff`) |
| No deployment, restart or browser verification | `.clinerules` §15 was not used |
| No implementation package started | `WPA-1` and every other package remain unauthorised |
| The Docs Index was not modified | §5.5 records its measured state and the zero hits for every V1.3.1 name |

### 2.1 Pre-existing working-tree changes, disclosed rather than glossed

The working tree was **not clean** when this task began. Two changes were already present; this task neither made them nor
touched, reverted, staged or committed them.

| Pre-existing change | Measured | Related to this revision? | Disposition |
|---|---|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | ` M`; **+139 insertions, 0 deletions** — two new index rows registering the PO baseline documents (`AMSDP-PO-BASELINE-2026-12-10.md`, `AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`) | **No.** Exact-string search of the diff: `V1.3.1` **0** hits | left as found; the index-maintenance obligation for **this** revision is recorded, not performed (§5.5) |
| `frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`, `frontend/lib/auth.js`, `frontend/pages/_app.js`, `frontend/pages/index.js` | `git diff --stat frontend` → **5 files, +21 / −53** | **No.** `V1.3.1` **0**, `patient_account` **0**, `idempotency` **0**, `challenge` **0**, `link_confirmed` **0** hits in the diff; the content is locale/i18n subscription work (`#423`, `O-P3A6-22`) | untouched — not read for this task beyond establishing that it is unrelated, and preserved (§14.2) |

**Why this is stated.** §1's "only the four files above" would otherwise be read against a `git status` that shows these
changes and look like an omission. They belong to other work packages awaiting publication, and `.clinerules` §9/§14.2
forbids discarding them to tidy the tree.

---

## 3. The three corrections, and the design decisions they forced

The full reasoning is in the document (§A.2b states the defects; §I.7.6, §I.3 and §J.3 state the fixes). This section
records the **decisions an implementer would otherwise have had to invent**, which is why the correction was needed.

### 3.1 Correction A — the patient-account lifecycle

| Decision | Chosen, and why | Where |
|---|---|---|
| Is `patient_id` nullable before linkage? | **Yes.** An account whose patient record is not yet determined has nothing to store in a `NOT NULL` column; the column is `NULL` until linkage is resolved | §I.7.2 |
| What stops that being a hole? | `ck_patient_active_requires_link` — `active` is impossible without `contact_verified_at`, `patient_id` **and** `patient_link_confirmed_at`; `ck_patient_link_facts_together` refuses a half-written link | §I.7.2 |
| Uniqueness with a nullable column | A **partial** unique index `(organization_id, patient_id) WHERE patient_id IS NOT NULL`, so "one account per patient record" is a stated rule over linked rows and unlinked rows are deliberately unconstrained | §I.7.2, `M-13` |
| Foreign keys | A **composite** FK `(organization_id, patient_id) → patients (organization_id, id) ON DELETE RESTRICT` makes the same-organisation rule a database fact; it needs one new unique index on `patients (organization_id, id)` | §I.7.2, §N.2 |
| States | **Five**: `pending_verification`, `pending_patient_link`, `active`, `disabled`, `locked`; only `active` authenticates | §I.7.6 |
| Is verification proof of the record? | **No.** Verification proves possession of the destination; linkage is confirmed separately and matches only on the **verified** identifier | §I.7.5, §I.7.6 |
| Match outcomes | one → link and activate; none → `pending_patient_link`; several → `pending_patient_link`, never a tie-break, audited | §I.7.2, §I.7.6 |
| Staff confirmation | `POST /api/v1/patient-accounts/{account_id}/link`, `patient.update`, same organisation only (`404`), one `UPDATE`, audited without contact values | §I.7.6 |
| Re-enable | the organisation flag refuses access and rewrites **no** account row; per-account `disabled` is a separate act; the existing account is reused | §I.7.2, §I.7.3 |
| Who creates a patient record when nothing matches? | **Not decided** — staff create it (conservative reading), registered as `Q-N` | §W.6 |

### 3.2 Correction B — the challenge ownership namespace

The uniqueness key becomes `(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose)`. `owner_kind` leads
because both owner columns are `text` drawn from different tables, so identical values are possible; the
exclusive-owner `CHECK` is what makes the `COALESCE` unambiguous. `purpose` stays in the key so `registration` and
`contact_change` are distinct intents. The provider-independent design, TTL, attempt counter, constant-time comparison,
single-use rule and consumption transaction are untouched, and no provider is selected (§I.3, §I.4, `M-3b`).

### 3.3 Correction C — idempotency body nullability

`response_body` becomes `jsonb NULL`, with
`CHECK (response_body IS NOT NULL OR body_pruned_at IS NOT NULL)` and
`CHECK (body_pruned_at IS NULL OR body_pruned_at >= created_at)`. The row, `status_code`, `organization_id` and
`payload_hash` are never pruned, the unique key stays `(staff_user_id, operation, idempotency_key)`, and **no pruning
or retention period is implemented or chosen** — `Q-L` remains open (§J.3, §J.3.3, `M-14`).

---

## 4. Static consistency checks performed, and their results

These are **documentation-only consistency checks**: reads, searches and byte/line/hash measurements of text files.
They are **not** tests, and none is described as a runtime verification or a test run (`.clinerules` §7).

| # | Check the task required | Method | Result |
|---|---|---|---|
| `C1` | Every affected schema declaration agrees with the lifecycle rules | read §I.7.2 against §I.7.6 against `M-13`, line by line | **AGREES.** `ck_patient_status` lists exactly the five states §I.7.6 defines; `active` requires the three facts §I.7.6's predicate names; `patient_id` is nullable everywhere it is described (`NULL` in the schema, conditional in `M-13`, `NULL` in the state table); the partial index and the composite FK appear identically in §I.7.2 and `M-13` |
| `C2` | Every state transition is defined and has a consistent activation rule | read §I.7.6's state table and §I.7.3's state row | **DEFINED.** Five states, each with entry and exit; only `pending_verification → pending_patient_link → active` is a forward path; `disabled` and `locked` are entered and left only by authorised acts and never by verification; one activation predicate is written once and referenced, not restated |
| `C3` | All affected acceptance criteria agree with the schema and state model | read §V (`WPA-7`, `WPA-8`, `WPA-15`) against §Q.2 and §I.7.6 | **AGREE.** `WPA-15` names the five states, the three `CHECK`s and the staff-confirmation behaviour; `WPA-7` names the namespace rule; `WPA-8` names the body-nullability invariant; every criterion has at least one named test in §Q.2 |
| `C4` | The challenge uniqueness scope is unambiguous | searched the whole file for the old expression `(COALESCE(staff_user_id, patient_account_id), purpose)` and for the corrected key | **UNAMBIGUOUS.** Old form: **0 occurrences**. Corrected key `(owner_kind, COALESCE(...), purpose)`: **3 occurrences** (§I.3 SQL, §I.3 explanation, §N.2). The exclusive-owner `CHECK` and the three-fact table state the relationship between owner type, owner identifier and purpose |
| `C5` | Idempotency nullability agrees with retention behaviour | read §J.3's store table against §J.3.3's rules and `M-14` | **AGREES.** `response_body` is `NULL`-able in §J.3, in `M-14` and in the acceptance criterion; the null is permitted only with `body_pruned_at` recorded; "no delete path" and "no `expires_at`" are unchanged; "pruning is not implemented" is stated as a rule, not an intention |
| `C6` | Cross-references and revision references are correct | searched every occurrence of `V1.3.1` (**25 occurrences**) and `this revision` (**31 lines**), and read each | **CORRECTED.** The stale self-references were fixed (the change log's `RF` rows list them: header, §A.2a's "new in this revision", §B.2's finding count, §W.2's "approving this V1.3", `WPA-0`'s revision range, §Y.1, §Z.1/§Z.3/§Z.4); the remainder are deliberate references to V1.3 as the predecessor or to Revision 5 as this document. The `§I.3.x` dangling references in §A.6 were corrected to `§I.3` |
| `C7` | The approved PO baseline remains unchanged | byte count, line count and SHA-256 of both baseline documents | **UNCHANGED** — see §5.4. Both were read only |
| `C8` | The required status lines are present verbatim | exact-string search of the corrected architecture | `REVISED — AWAITING PRODUCT OWNER APPROVAL` — **4 occurrences** (header, §A.1, §B.3, §Z.5); `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED` — **2 occurrences** (header, §Z.5); `IMPLEMENTATION: NOT AUTHORIZED` — **1 occurrence** (header) |

**What the checks do not establish.** They establish that the *text* is internally consistent. They cannot establish
that a `CHECK` constraint is enforceable as written, that the partial index compiles, that `resolve_patient_link`
behaves as described, or that any of it works — no database was touched and no code exists.

---

## 5. Measurements

Every figure below was produced in this session by the command named in §5.6. Nothing was copied from another report.

### 5.1 The four artefacts

| File | Bytes | Lines | Line endings | BOM | Final newline | SHA-256 |
|---|--:|--:|---|---|---|---|
| `..._Architecture_V1.3.1.md` | **322,621** | **3,463** | CRLF ×3,463, bare LF 0 | none | one | `32C1C44F7C6636BB52FFAA281AA9F77E39AC8DC6122F134D4E5518D9BC4B9BE8` |
| `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` | **29,407** | **256** | CRLF ×256, bare LF 0 | none | one | `4FD0AA236BC2F8BEDDC563257BF8848A5ED382CC0B1C5213DECAE7C9EE4E0211` |
| `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | **25,280** | **247** | CRLF ×247, bare LF 0 | none | one | `3F3EAA7F636BAE688E8C41BE9511A268DB38A797E94C9049880325965995EC12` |
| `AMSDP_Architecture_V1.3.1_Completion_Report_V1.0.md` (this file) | **not self-recorded** | **not self-recorded** | — | — | — | deliberately excluded |

**Why this file is excluded, stated plainly.** Recording a file's own byte size and SHA-256 inside that file changes
both: the figures would be wrong the moment they were written. V1.3's completion report quoted its own figures and they
went stale after two later edits; this report does not repeat that mistake. The command in §5.6 reproduces them for
anyone who needs them, and §5.2's diff covers V1.3 → V1.3.1 only, so **no other figure in this report depends on this
file's own bytes.**

### 5.2 Scale of the revision (V1.3 → V1.3.1)

| Measure | Value |
|---|---|
| `git diff --no-index --numstat` | **+360 / −132** lines (net +228) |
| Hunks at `-U0` | **68** |
| Hunks at `-U1` | **51** |
| Hunks at default `-U3` | **38** |
| Headings | `##` **27**, `###` **107**, `####` **13** (V1.3: 27 / 106 / 12) |
| Open matters | **14** (`Q-A`…`Q-N`; V1.3: 13) |

### 5.3 Defect sweep on the corrected architecture

| Pattern | Occurrences | Reading |
|---|--:|---|
| old challenge key `(COALESCE(staff_user_id, patient_account_id), purpose)` | **0** | the defective form is gone |
| corrected key `owner_kind, COALESCE` | **3** | §I.3 SQL, §I.3 explanation, §N.2 |
| `pending_patient_link` | **20** | the new state is used throughout, not only defined |
| `patient_link_confirmed_at` | **14** | the linkage fact is distinct from `contact_verified_at` everywhere it matters |
| `ck_patient_active_requires_link` | **7** | schema, rationale, acceptance, tests and rollback all name the same constraint |
| `response_body` | **16** | the store, the retention rules, `M-14`, acceptance and tests agree |
| `Q-N` | **7** | registered once and referenced from §A.2b, §I.7.2, §I.7.6, §U.2, §W.6 and the matrix |

### 5.4 Files that were read and not modified

| File | Bytes | Lines | SHA-256 | Verification |
|---|--:|--:|---|---|
| `..._Architecture_V1.3.md` | 289,289 | 3,235 | `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` | matches the value recorded when V1.3 was closed — V1.3 was read, never written |
| `AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` | 37,637 | 294 | `15460266E0ACE0527B7B60C07B416F132D4C316BBAB8132F136EA2E313405AEA` | unchanged |
| `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | 28,512 | 300 | `574119FDB341A29F7C35A5A40CA04B9365F0ED06799852FE08CCADE5A891CAEE` | unchanged |
| `AMSDP_Architecture_V1.3_Completion_Report_V1.0.md` | 15,600 | 211 | `456EDE89958E4FE04112F4719E53DDCEA7B940F9A72B6FDD6C7AE16F8B24265F` | unchanged |
| `..._Architecture_V1.2.md` | 238,012 | 2,791 | `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` | unchanged; matches the value recorded when V1.2 was closed |
| `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` | 14,942 | 174 | `B1322C94A59FC0C7AFAFBC1DDC704B039F1A0FB2657388650CDC29864B07B496` | read only; LF-only line endings, unchanged |
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` | 26,602 | 365 | `80CADC760094BC73ACF6797D032C9FE3E461FACDAEC91F91ECB7674FE3B35FCE` | read only; LF-only line endings, unchanged |

**One caveat, stated rather than glossed.** V1.3, V1.2 and several of these companions are **untracked** in Git, so
"unchanged" is established by hash against the value their own revision recorded — not by `git diff` against a
committed blob. The two PO baseline documents are likewise untracked. That is the strongest check available in this
working tree, and it is what the table reports.

### 5.5 The Docs Index

| Item | Measured |
|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | 931,147 bytes / 9,248 lines / SHA-256 `855838854CEA3B92C10CE19238266903C7357B21A227ACD2F33E978D61104725` |
| Hits for `V1.3.1` | **0** |
| Hits for `V1.3_to_V1.3.1` | **0** |
| Hits for `PO_Review_Reconciliation_Matrix` | **0** |
| Hits for `V1.3_PO_Decision` | **0** |
| Git state | ` M` — a **pre-existing, unrelated** modification from PO-baseline work, **not made by this task** (measured in §2.1) |

**This task did not modify the index** (explicit instruction). The consequence is stated where a reader will meet it:
§Z.4 of the architecture, §6 of the change log and §8 statement 11 of the matrix all record that V1.3.1 and its three companions
are **not yet registered**, and that a separate index-maintenance task is required **after** the Product Owner reviews
this revision.

### 5.6 How each figure was produced

```
[IO.File]::ReadAllBytes($p)                      # bytes
[IO.File]::ReadAllLines($p)                      # lines
Get-FileHash -LiteralPath $p -Algorithm SHA256   # SHA-256
[IO.File]::ReadAllText($p) + regex `\r\n / (?<!\r)\n   # line endings, BOM, final newline
git --no-pager diff --no-index --no-color [-U0|-U1|] -- $v13 $v131
Select-String -LiteralPath $p -Pattern '^## '   # heading counts (and '^### ', '^#### ')
[regex]::Matches($text, [regex]::Escape($literal))   # exact-string counts
```

---

## 6. Governance and skill compliance

### 6.1 Applicable governance, and where its instructions were followed

| Domain (`.clinerules` §4 row) | Governing document(s) applied | How it was applied |
|---|---|---|
| Documentation: writing reports, doc placement | §11 (output location, never overwrite), §12 (read before acting), `AMSDP_Docs_Index_V1.0.md` | This report was written to `docs/architecture/`, an existing subfolder, under the `AMSDP_<Topic>_<Version>.md` convention; no new folder was created; **no existing file was overwritten** (the destination filenames were checked as absent before creation); the Docs Index was consulted and **not** modified, with the obligation recorded rather than performed |
| Backend API / service endpoints | `saas-application-security.md` (as adapted, Assessment §3), Business Rules Parts II–X | The new patient-account route, the challenge-completion path and the idempotency replay path were specified server-side: tenant from the token/account, never the body; `404` for cross-tenant, never `403`; denials audited; no secret in any example |
| Authentication, login, sessions, RBAC, permissions | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–8, `backend/common/permissions.py` | The staff confirmation operation is gated by an existing capability (`patient.update`), the patient plane keeps its own namespace, and `require_patient` applies the full activation predicate on every request rather than trusting a token claim |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (adapted), Business Rules §4–6 | The composite FK keeps the patient account inside its organisation; `organization_id` remains the only tenant key; no second tenant column was introduced |
| Database schema, migrations | `saas-multitenant-data.md` §4–5, Alembic chain conventions | Every schema change was expressed as a **forward-only, idempotent** amendment to `M-3b`, `M-13` and `M-14`; `M-13`'s two extra DDL objects are stated explicitly; no migration was written or run |
| Audit / data integrity | `saas-observability.md` (adapted), Business Rules Part X, `backend/common/audit.py` | New audit events (`patient_account.link_confirmed`, `patient_account.link_ambiguous`) carry identifiers and a resolution kind, **never** a contact value, and the append-only rule is unchanged |
| Documentation: reading project docs | §12 and the Docs Index | The predecessor architecture (full), its change log, its matrix, both PO baseline documents and the V1.2 change log were read before any edit; every citation in the four deliverables points at a section that exists |

**Precedence check (§1).** No approved business rule was overridden. The three corrections sit inside `POB-13`,
`POB-14`, `POB-15` and `POB-17`, and where the baseline was silent (`Q-N`) the design did not invent an answer.

### 6.2 Skills

**No skill was available or used.** Verified: no `.clinerules/skills/`, `.claude/skills/` or repository `skills/`
directory exists in this workspace, and no Cline skill configuration is present (`.clinerules` §5). The governance
documents above were used instead. This report states that plainly rather than implying a skill was applied.

### 6.3 Non-negotiables checked (§3)

| Non-negotiable | Status |
|---|---|
| No secret, token, key or credential logged, exposed or quoted | **held** — no credential appears in any of the four documents; the `AMSDP_*` names in §I.5 are names only |
| No hidden/disabled UI element treated as authorisation | **held** — every rule added is server-side and database-enforced |
| Org/branch derived from the authenticated principal, never the body | **held and strengthened** — the patient account's organisation governs, and the verification update now matches on `organization_id` as well |
| Cross-tenant access fails closed with `404` | **held** — stated for the new link-confirmation route and for patient routes |
| One tenant key (`organization_id`) | **held** — no second tenant column introduced |
| Audit trail append-only; denials recorded | **held** — two new events, both additive |
| Schema changes only as forward-only idempotent migrations | **held** — described, not executed; no ad-hoc DDL claimed |
| Capability claims limited to what is verified | **held** — §8 states exactly what is and is not claimed |

### 6.4 Deviations and exceptions

| Item | Nature | Handling |
|---|---|---|
| The task's file list named four deliverables; the corrected architecture is one of them and is a **full revision file** rather than a diff | expected, not a deviation | V1.3 preserved byte-for-byte; the diff is recorded in §5.2 and the change log |
| `Q-N` was added, making 14 open matters instead of 13 | **deliberate** | The patient correction cannot be completed honestly without deciding who creates an unmatched record; the conservative reading is adopted and the question registered (§I.7.6, §W.6, matrix §7) |
| `M-13` gains two DDL objects outside `patient_accounts` | **disclosed** | Stated in §N.2 and in the change log `RA-12`, so the migration is not under-described; `M-13` remains schema-only and no data act |
| The Docs Index was not updated | **per instruction** | Recorded in §Z.4, change log §6 and matrix §8 statement 11 as an obligation for a later task |

---

## 7. Unresolved ambiguity, reported honestly

| Item | What is unresolved | What it blocks | How it is handled in the document |
|---|---|---|---|
| `Q-N` | Whether a verified contact with **no** matching patient record may create that record through self-service, or must wait for staff | one `WPA-15` onboarding branch — the *no-match* path. Nothing else | The conservative reading (staff create the record) is **stated as the interim rule** in §I.7.2 and §I.7.6 and registered in §W.6 with what closes it. It is not presented as a decision |
| Constraint enforceability | Whether `ck_patient_active_requires_link`, the two idempotency `CHECK`s and the **composite** FK are accepted by the target PostgreSQL as written (the composite FK needs a matching unique constraint, which `M-13` creates first) | `M-13`'s and `M-14`'s first migration run | Flagged in §N.2 as a forward-only migration obligation and in the change log's open-items table; **no database was queried**, so this is `UNVERIFIED` by construction |
| `patient.update` capability | The link-confirmation route reuses the capability that V1.3 already named for confirming an ambiguous match. It was **not re-read** in `backend/common/permissions.py` during this revision | the route's authorisation wording at implementation time | Stated as inherited: this revision changed no statement about the code and read no source (§A.4). `WPA-15` must confirm the capability exists before wiring the route |
| Administrative disable/unlock surfaces | Who may disable or lock a patient account, and through which screen | the `WPA-15` frontend scope | The **state model** is complete and server-enforced; the *surface* is deliberately left to the package, and no unbuilt capability is claimed |
| `Q-L`, `Q-M`, `Q-A`, `Q-K`, `Q-F`, `Q-H`, `Q-I`, `Q-J` | As registered in §W.6 | as each row states | Unchanged by this revision, and reproduced in the matrix §7 |

**What is not ambiguous, and is worth saying because it was the point of the task.** An account can exist without a
patient record; it cannot become `active` without one; verification does not choose the record; an ambiguous match is
never resolved automatically; and a pruned idempotency body can never cause a second organisation.

---

## 8. What is claimed, and what is not

Following `.clinerules` §7, and refusing to blur the levels:

| Level | Claim |
|---|---|
| `IMPLEMENTED` | **Nothing.** No code exists for any rule in V1.3.1, and none is claimed |
| `TESTED` | **Nothing.** No test was written, run or observed. Every test named in §Q.2 is **specified** |
| `VERIFIED` | **Nothing about runtime behaviour.** No database, service, container or browser was touched. The only verified facts are **file-level measurements** — byte sizes, line counts, line endings, hashes and diff statistics — each reproducible with §5.6 |
| `ACCEPTED` | **Nothing.** Acceptance is the Product Owner's act, and the matrix's §8 block is deliberately blank |
| `AUTHORED` / `DESIGNED` | The four documents in §1, and every schema declaration, state, transition, constraint, acceptance criterion and test name inside them |

**Specifically not claimed.** That the schema will compile; that the migrations will apply; that `resolve_patient_link`
works; that the uniqueness index prevents the collision it is designed to prevent; that the patient flows can be
exercised end to end (no verification channel exists — `B-2`); that any test suite is green (no test database exists —
`B-1`); that anything was deployed; that the Docs Index reflects this revision.

---

## 9. Stop, and what happens next

This report is the last act of this task. It confers no approval and authorises no implementation.

**The next acts are the Product Owner's, in this order:**

1. Read V1.3.1 against `AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` — the register is short and every row names
   its section.
2. Complete the acceptance block (§8) of `AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md`, including
   a decision on `Q-N` if one is offered.
3. Only after approval: authorise the **separate** documentation-index maintenance task that registers V1.3.1 and its
   three companions (and, if the owner wishes, V1.3's and V1.2's).
4. Only after that: consider `WPA-1` for separate authorisation. Approval of this architecture is not authorisation to
   implement it, and no migration or data act is authorised by it.

**Until then:** V1.3.1 is `REVISED — AWAITING PRODUCT OWNER APPROVAL`; `WPA-1` is unauthorised; `Q-N` is open; the
Docs Index records an earlier revision as current; and no code, migration, test, deployment or publication exists for
any of it.

**End of document.**
