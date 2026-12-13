# AMSDP — Architecture V1.3.3 Completion Report

| Field | Value |
|---|---|
| Document ID | `AMSDP_Architecture_V1.3.2_to_V1.3.3_Correction_Completion_Report_V1.0` |
| Version | 1.0 |
| Date | 2026-12-11 |
| Work package | Implement `POB-27` in the RBAC / multi-tenancy / self-service onboarding architecture |
| Decision authority | Product Owner instruction of 2026-12-11, recorded as `POB-27` |
| Architecture delivered | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` |
| Document status | `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| Evidence level | `DESIGNED — STATIC ONLY — NOT TESTED — NOT VERIFIED — NOT ACCEPTED` |
| Implementation authorisation | **NOT AUTHORISED** |
| Code changed | **none** |

## 1. What was produced

Five documents, all under `docs/`, all documentation-only:

| # | Artefact | Path | Purpose |
|---|---|---|---|
| 1 | Architecture V1.3.3 | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` | the revision that implements `POB-27` |
| 2 | Decision record | `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` | records the Product Owner's instruction as eight points plus a scope table, with what it supersedes and what it does not settle |
| 3 | Change log | `docs/architecture/AMSDP_Architecture_V1.3.2_to_V1.3.3_Change_Log.md` | every edited region, the method, the defects found, the measurements |
| 4 | Reconciliation matrix | `docs/architecture/AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md` | statement-by-statement verdict for all 20 `POB-27` statements, plus 7 residuals |
| 5 | This report | `docs/architecture/AMSDP_Architecture_V1.3.2_to_V1.3.3_Correction_Completion_Report_V1.0.md` | what was done, what was not, and on what evidence |

**The revision was produced by copy-then-edit, not by regeneration.** V1.3.2 was copied byte-for-byte to V1.3.3 and then
edited in place, so every change appears in a diff. V1.3.2 itself was hashed before the work started and after the last
edit; the hash is identical (§5.2), which is what makes the change log checkable rather than asserted.

## 2. Scope boundaries — what this task did not do

- **No code was written, changed, run or tested.** No Python, no JavaScript, no SQL, no migration, no test file.
- **No database was opened, queried, migrated or seeded.** No schema change, no data act, no backfill.
- **No deployment** to the Ubuntu host, no service rebuild, no container restart.
- **`frontend/pages/login.js` was not read, diffed or modified.** It is owner-authored and untracked; `POB-27` requires its
  form to change, and V1.3.3 states what the form must accept (§I.6, §O `O-1`) while leaving the edit to a separate
  approval. This is `R-4` in the reconciliation matrix.
- **No provider was selected, no credential created, no vendor named.** `Q-A` remains open.
- **No OTP number was invented** — no code length, TTL, attempt cap, resend window or rate limit is asserted as decided;
  the TTL values present are marked *designed defaults* (`Q-S`).
- **Nothing was committed or pushed.** No file was staged.
- **No earlier document was deleted, renamed, moved or corrected** — V1.3.2, the baseline decision file and the IAM
  specification are all untouched.

### 2.1 Pre-existing working-tree state, disclosed rather than glossed

`git status` at the start of the session already showed modified files and untracked documents that this task did **not**
create and did **not** touch — among them `docs/governance/AMSDP_Docs_Index_V1.0.md` (modified), five `frontend/` files,
and the untracked V1.2/V1.3/V1.3.1/V1.3.2 architecture documents and their companion reports. **This task edited exactly one
of the pre-existing items — the Docs Index — and only additively** (§5.5). The rest were left exactly as found, because

## 3. The four decisions the revision forced

`POB-27` is a short decision with wide consequences. Four design decisions had to be made to apply it without inventing
anything, and each is recorded in the document rather than left implicit.

**3.1 Separate the four facts — requirement, boundary, implementation, readiness.** V1.3.2 collapsed *"which channel"*,
*"which provider"* and *"is it available"* into single statements. Under `POB-27` those are four different facts with four
different answers: the **requirement** is SMS (`POB-27`), the **boundary** is `SmsDeliveryPort` (§I.3.2), the
**implementation** does not exist (`B-2`), and the **readiness** is *not operational* (point 7). §I.3 was restructured into
§I.3.1 (the requirement and the three anti-shortcut rules) and §I.3.2 (the boundary, 1,128 words), and every other section
points at one of the two instead of restating them.

**3.2 Define who is an account.** *"Every AMSDP user"* is precise only if *user* is defined. §A.2d states that `POB-27`
governs **user accounts**, and that a staff-created `patients` row is a **master record, not an account** — so no OTP is
imposed on desk registration. Without that sentence the mandate is either unenforceable at the desk or reads as an
exemption; the reconciliation matrix treats the distinction as its highest-risk row (§3 there).

**3.3 Put the boundary where the provider will go, and give it an outcome vocabulary.** §I.3.2 defines the port, its
outcome enum (`accepted` / `delivered` / `unavailable` / …), its timeout, its masking rule and its prohibitions — the module
may not mint, store, compare or consume a code, and may not touch an identity table. This is what makes point 8
(*"provider-independent boundary"*) true by construction rather than by intention.

**3.4 Withdraw rather than defer, annotate rather than delete.** §S gained an explicit **`WITHDRAWN — not deferred`** row
for email authentication, because *deferred* tells a planner to wait for something that will never arrive. `POB-15`'s and
`POB-23`'s superseded phrases are struck through **in place** with dated sentences, so the reason the current code diverges
from the new requirement stays readable (§4 of the matrix).

## 4. Static consistency checks performed, and their results

Every check below was performed by reading the file, not by assuming it. Results are stated as they came out.

| # | Check | Result |
|---|---|---|
| 1 | Every `POB-27` point present in §A.2d, verbatim in substance | **pass** — eight numbered points, lines 197–207 |
| 2 | The principal scope table exists in §A.2d and covers all nine decision-record principals | **pass** — nine rows, plus the *record ≠ account* paragraph |
| 3 | `§A.3 Authority and precedence` heading present after the §A.2d insertion | **pass after repair** — the insertion had consumed it; restored at line 238 (change log §5.1) |
| 4 | `§I.3.2` exists as a heading and is cited from every section that depends on the boundary | **pass** — §I.4, §I.5, §M.4, §N.2, §U.2, §V, §W.5, §W.6 |
| 5 | `Q-A`, `Q-O`, `Q-P`, `Q-S` all exist in §W.6 and are cited from the sections they constrain | **pass** — each has a row with question, evidence, what it blocks, what it does not, and the closing act |
| 6 | No residual `smtp` / `http_api` presented as an authentication channel | **pass** — `smtp` appears only re-scoped as *contact data only*, `http_api` only as withdrawn history |
| 7 | No residual *"mobile optional"*, *"email is the MVP alternative"* or *"preferred channel"* asserted as current | **pass** — every occurrence is inside a strikethrough or an explicit supersession sentence |
| 8 | No `NOT NULL` asserted over `staff_users.mobile`; no backfill claimed | **pass** — deliberately absent (`R-1`, `Q-P`) |
| 9 | No provider, vendor, credential, sender ID or OTP policy number invented | **pass** — §I.5 carries *names only* and says so |
| 10 | No `email_verified_at` writer anywhere; the removed branch annotated as removed | **pass** — §I.3 workflow |
| 11 | Status vocabulary preserved (`REVISED — AWAITING…`, `DESIGNED — STATIC ONLY…`, `IMPLEMENTATION NOT AUTHORIZED`) | **pass** — unchanged in front matter and in this report |
| 12 | Every dangling `§`-reference introduced by this revision resolves | **pass** — all change-log §3.x/§5.x/§7.x references checked against the heading list |

**Two checks failed first and were repaired**: check 3 (the consumed heading) and the §V acceptance wording, which still said
*"with a configured channel"* after §I.3 had been rewritten (change log §5.3, `S-1` and `S-4`). Both are recorded rather than
quietly fixed, because a completion report that lists only passes is not a report.


## 5. Measurements

### 5.1 The artefacts — measured, not estimated

| Artefact | Size | Lines | SHA-256 (first 16) |
|---|---|---|---|
| Architecture V1.3.3 | **376,097 bytes** | **3,826** | `19442DC1098F513C` |
| Change log | **49,686 bytes** | **570** | `347D59AB23EC4319` |
| Reconciliation matrix | **19,113 bytes** | **188** | `D13CEDFF9FC8F4E3` |
| `POB-27` decision record | **23,497 bytes** | **291** | `3DD5FEC798DE6BF9` |

**V1.3.3 is UTF-8, no BOM, CRLF throughout**: 3,826 CRLF sequences and 0 lone `LF` — the line count and the ending count
agree, so the file was edited without a mixed-ending accident. The other three artefacts were measured the same way.

**This report is not measured inside itself, on purpose.** A byte count written into the file it describes is wrong the
moment it is written. Its size is registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 174) after the final
edit instead.

### 5.2 Predecessor integrity, and the size of the change

| Measurement | Value |
|---|---|
| V1.3.2 before the work | 335,662 bytes / 3,550 lines / `3EEE86FC902B2C984C17E8968DF9C66CCE9FAF344DB55D66D2EF78151D112498` |
| V1.3.2 after the last edit | **identical on all three** |
| V1.3.3 minus V1.3.2 | `446 insertions − 170 deletions = 276`, and `3,826 − 3,550 = 276` — the two agree exactly, so no line is unaccounted for |

**The agreement is the point.** A diff total that equals the line delta means there is no hidden wholesale rewrite: every
changed line is in the diff, and nothing was regenerated.

### 5.3 Defects found during the revision

The change log records them in three classes rather than one, because they were not the same kind of error: **§5.1** the one
structural defect this revision *caused* (the §A.3 heading consumed by the §A.2d insertion, detected by walking the heading
list and restored); **§5.2** `C-1`…`C-8`, the inherited defects the sweep found in V1.3.2 and fixed here; **§5.3** `S-1`…`S-5`,
self-review corrections made after the first pass — including `S-4`, the method lesson that design sections and acceptance
sections do not share a paragraph, so an "email"/"channel" sweep has to run over the whole document and not just the
sections being rewritten.

### 5.4 Files read and **not** modified

`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md` (measured, byte-preserved),
the V1.3→V1.3.1 and V1.3.1→V1.3.2 change logs (read to confirm this revision re-opens nothing they settled), the V1.3.2
reconciliation matrix, `docs/AMSDP_Business_Rules_V1.1.md` and `docs/product/AMSDP_Business_Rules_V1.0.md`,
`docs/AMSDP_Master_Feature_List_V2.3_Consolidated_Draft.md`, and the owner decisions baseline. All are read-only by
`.clinerules` §11 and none was touched.

### 5.5 The Docs Index

Updated **additively** in the same task, as `.clinerules` §12 requires: **five rows** added to the live tables — V1.3.3, its
change log, its reconciliation matrix and this report in `architecture/`, and the `POB-27` decision record in `decisions/`
— plus one **Revision 174** entry at the end of the revision log. **No existing row was altered, reordered, marked
`SUPERSEDED` or removed**, V1.3.2 is registered as its **predecessor**, and no document is marked approved. No file was
moved or renamed, so no migration-manifest entry is required (§11).

## 6. Governance and skill compliance

### 6.1 Applicable governance, and how it was applied

| Domain (§4 of `.clinerules`) | Documents applied | How the instruction was followed |
|---|---|---|
| Authentication, RBAC, permissions | `saas-auth-and-authorisation.md` (as adapted, Assessment §3); Business Rules §7–8; `backend/common/permissions.py` | the revision is confined to identity and authentication; no role, capability or permission boundary was widened |
| Multi-tenant data and isolation | `saas-multitenant-data.md` (adapted); `backend/common/auth.py` scope checks | `POB-27` touches no tenant key, no scope derivation and no isolation rule; §4 of the matrix verifies this as a *did-not-touch* list |
| Database schema and migrations | `saas-multitenant-data.md` §4–5; Alembic chain; `backend/common/models.py` | **no migration was written, proposed or implied.** `staff_users.mobile` stays nullable (`R-1`), and V1.3.3 says so explicitly rather than asserting a constraint the schema does not have |
| Documentation | `.clinerules` §11 and §12; `AMSDP_Docs_Index_V1.0.md`; the migration manifest | every artefact was placed by §11's subject-subfolder rule; the index was read first and updated additively; nothing was moved, so the manifest is untouched |
| Audit and data integrity | `saas-observability.md` (adapted); Business Rules Part X | append-only audit and denial recording are named as *unchanged* by `POB-27`; the OTP design records outcomes without writing a code or a secret into an audit event |

**Read first, as §2 step 3 requires:** `docs/governance/AMSDP_Docs_Index_V1.0.md` was opened before planning, and the
documents it maps to the authentication and multi-tenancy domains were loaded from it.


### 6.2 Skills

**No skill package is installed in this workspace** — verified, not assumed: there is no `.clinerules/skills/`, no
`.claude/skills/` and no repo `skills/`. No skill was used, and none is claimed. The available knowledge artefacts
(product documents, architecture documents, milestone reports, the governance assessment and the skill-routing
architecture) were used as **governance input**, which is what `.clinerules` §5 says they are.

### 6.3 Non-negotiables checked (`.clinerules` §3)

| Non-negotiable | Result |
|---|---|
| No secret, token, key or credential logged or exposed | **held** — no credential appears; `AMSDP_SMTP_*` is discussed as **key names only**, and §I.5 states that no value is ever logged |
| UI is never the safety boundary | **held** — V1.3.3 states that a hidden or disabled control is not enforcement, and the mobile requirement is enforced at the API, not the form |
| Access enforced server-side; principal scope from the token | **held** — unchanged, and named as unchanged |
| Cross-tenant/branch access fails closed with **404** | **held** — untouched; restated as not superseded |
| Tenant key is `organization_id` only | **held** — no second tenant column introduced |
| Audit append-only; denials recorded | **held** — the new failure outcomes are audited; no audit row is deleted or rewritten by the design |
| Forward-only, idempotent Alembic migration for every schema change | **held by not acting** — no schema change is made; the one place a constraint would be needed (`mobile NOT NULL`) is deliberately left unimplemented and routed to `Q-P` |
| Never claim an unverified capability | **held** — no test is claimed, no provider named, no readiness asserted; §8 lists what is *not* established |
| No ad-hoc production schema modification | **held** — no database was touched |

### 6.4 Deviations and exceptions

1. **`frontend/pages/login.js` was not changed**, though `POB-27` requires its form to stop offering email. Editing an
   owner-authored file needs its own approval; the requirement is stated in §I.6 and §O `O-1` and tracked as `R-4`.
2. **`staff_users.mobile` was not made `NOT NULL`.** A migration is not authorised, and the decision does not say how
   existing accounts are backfilled (`Q-P`(b)). Recorded as `R-1`.
3. **Tool-level friction, disclosed because it bounds the evidence.** Several measurement and search commands returned
   empty output during this session; the figures in §5 were therefore taken from one successful measurement run of the final
   files, and the sweep results are reported as read rather than as machine-verified counts. Nothing in this report depends
   on a command whose output was empty.
4. **No line-number citation is offered for the §A.2d, §I.3.2 and §V edits** beyond those the change log records, because a
   line number is invalidated by the next insertion; section numbers are used as the stable reference instead.


## 7. Unresolved ambiguity, reported honestly

| # | The ambiguity | Why the architecture did not resolve it |
|---|---|---|
| 1 | **`Q-P`(a)** — sign-in with *mobile + OTP* alone, or *password + OTP + mobile*? | `POB-27` mandates the SMS OTP at sign-in and does not say whether the password survives. Both readings satisfy the decision's words; they produce different endpoint surfaces, throttles and tests, so the architecture describes both as open and picks neither |
| 2 | **`Q-P`(b)** — what happens to accounts that already exist without a mobile | a data-migration decision; the design records the consequence (they cannot authenticate) rather than choosing a remedy |
| 3 | **`Q-O`** — whether a retained `email` column has any authorised purpose | removing or keeping a column is a data decision; the design removes email from every *authentication* path and leaves the storage question open |
| 4 | **`Q-A` / `Q-S`** — provider and OTP policy numbers | business and spend decisions; no vendor and no number is invented |
| 5 | **`M-3b`'s email index** — keep, drop or re-scope | depends on `Q-O`; the existing shape is preserved and annotated, not silently changed |
| 6 | **the exact SMS provider integration timing** | point 5 of `POB-27` defers the module while making it a release dependency, so the design fixes the boundary and the readiness statement but not a delivery date |

**None of these was resolved by guessing.** Where the decision was silent, the document says so, names the question, and
routes it — that is the whole of what a documentation revision may do with a business question.

## 8. What is claimed, and what is not

| Claim | Level |
|---|---|
| The architecture document implements all eight `POB-27` points, each traceable to a section | **IMPLEMENTED** — and reconciled statement by statement in the matrix |
| The predecessor is byte-unchanged and the diff is fully accounted for | **VERIFIED** — by hash and by the insertions/deletions arithmetic |
| The wording sweep over the whole document returns no live contradiction | **VERIFIED by reading** — reported as read, not as a machine count |
| Any code, endpoint, migration or test exists for SMS OTP | **NOT CLAIMED** — nothing was written or executed |
| The design has been tested, or is accepted | **NOT CLAIMED** — `NOT TESTED · NOT VERIFIED · NOT ACCEPTED` |
| Any provider, credential or OTP policy is decided | **NOT CLAIMED** — `Q-A` and `Q-S` are open |
| Implementation may begin | **NOT CLAIMED** — `IMPLEMENTATION NOT AUTHORIZED` |

## 9. Stop

The revision is complete as a **documentation** act: V1.3.3 implements `POB-27`, the decision record states the decision and
its scope, the change log accounts for every edit, the matrix verdicts all 20 statements and reports 7 residuals, and this
report states what was and was not done. Nothing was committed, pushed, deployed, migrated or tested.

**What the Product Owner is being asked for:** (1) approval of V1.3.3 as a design, on the strength of the matrix; and
(2) rulings on `Q-P`, `Q-A`, `Q-O` and `Q-S`, in that order of consequence. Until those arrive, the honest status of the
whole package is `REVISED — AWAITING PRODUCT OWNER APPROVAL — NOT TESTED — NOT VERIFIED — NOT ACCEPTED`, and `WPA-7` and
`WPA-13` remain unauthorised.

another work package owns them and `.clinerules` §9 forbids tidying the tree.
