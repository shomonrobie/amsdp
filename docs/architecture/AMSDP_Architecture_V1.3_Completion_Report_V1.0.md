# AMSDP — Architecture V1.3 Completion Report

| Field | Value |
|---|---|
| Document ID | `AMSDP_Architecture_V1.3_Completion_Report_V1.0` |
| Version | 1.0 |
| Date | 2026-12-10 |
| Status | **`DOCUMENTATION COMPLETE · AWAITING PRODUCT OWNER REVIEW`** |
| Scope | The V1.3 revision of the RBAC / multi-tenancy / self-service-onboarding architecture, its change log, and its PO-decision reconciliation matrix |
| Workspace | Windows workstation, `E:\amsdp`, branch `hackathon-mvp` |
| Written to | `docs/architecture/` — an existing subject subfolder, per `.clinerules` §11 |
| Predecessor | `AMSDP_Architecture_V1.2_Completion_Report_V1.0.md` |

---

## 1. What this report records

It closes the V1.3 documentation work package. It states what was produced, what was **measured**, what was
deliberately **not** done, and what remains open before the revision can be approved.

It does **not** approve anything. Approval is the Product Owner's act and belongs in §9 of the reconciliation matrix,
which is blank on purpose.

---

## 2. Deliverables of this work package

| # | Document | Purpose | State |
|---|---|---|---|
| 1 | `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.md` | The architecture itself: V1.2 plus corrections **A** (membership lifecycle), **B** (patient contact verification), **C** (provisioning idempotency and retention), **D** (suspension, revocation and history) | `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| 2 | `AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` | Every change, keyed to section names and grouped by correction, with the verification figures and the statements the revision overturns | Complete |
| 3 | `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | All 26 baseline `POB` decisions, the 8 rulings `D-1`…`D-8`, the 8 answered sub-decisions and the 13 open matters, each with a verdict and a pointer to the section that satisfies it | Complete |

**Not deliverables of this package, and not modified:** `…_V1.2.md`, `AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md`,
`AMSDP_Architecture_V1.2_Completion_Report_V1.0.md`,
`AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`. They remain untracked in the tree, as
they were before this package began.

---

## 3. Governance and skill compliance (`.clinerules` §6)

**Domains identified (§4 routing).** *Documentation — writing reports, doc placement* and *Architecture / multi-tenant
data and security design*. Both rows route to governance documents; **no skill is installed in this workspace (§5)**, so
no skill was used and none is claimed.

| Requirement | How it was met | Evidence |
|---|---|---|
| §2.3 read the Docs Index before acting | `docs/governance/AMSDP_Docs_Index_V1.0.md` was read in the earlier session that produced these documents | stated here; **not** re-read this session |
| §11 write to the single authoritative tree | all three documents are in `docs/architecture/`; no new folder created; no existing filename collided | §6 below |
| §11 never overwrite, never delete | V1.2 and its three companions are byte-identical to their closed state (SHA-256 in §5) | §5 |
| §11 owner-controlled documents | none touched: not the Business Rules, not MVP scope, not the master feature lists, not the system architecture V1.0, not the UI/UX blueprint, not the demo credentials/limitations | §4 |
| §3 secrets | none read, none written, none quoted; no `.env`, credential or token appears in any of the three documents | §4 |
| §7 evidence standard | every claim below is labelled as a document artefact; nothing is presented as `TESTED`, `VERIFIED` or `ACCEPTED` | §5, §9 |
| §9 execution boundaries | no script, server, container or test suite was run; the only commands executed were **read-only measurement** commands and one in-place whitespace trim on a document this package created | §4 |
| §14 / §15 | **not used**: nothing was committed, pushed or deployed | §4 |

---

## 4. Acts deliberately not performed

| Category | Performed? | Note |
|---|---|---|
| Application code written or modified | **No** | no file outside `docs/architecture/` was changed |
| Tests written or executed | **No** | zero tests run; nothing is reported as passing |
| Database read, written, migrated, seeded, reset or dropped | **No** | no connection opened; no `alembic` command issued |
| Container built, started, stopped, rebuilt or inspected | **No** | `.clinerules` §15 deployment authority was not used |
| Health, API, browser or regression check | **No** | the stack was not contacted |
| Git stage / commit / push | **No** | nothing staged; `git status` was read only |
| Docs Index modified | **No** | deliberate — see §8, which records the resulting omission *and* the pre-existing uncommitted modification the file already carried from unrelated work |
| Owner-controlled document modified | **No** | none of the documents listed in `.clinerules` §11 was written |
| Secret, credential or token read or quoted | **No** | none appears in any deliverable |

The only commands executed were **read-only measurement** commands (byte counts, line counts, `Get-FileHash`, regex
counts, `git diff --no-index`, `git status --porcelain`) and **one in-place whitespace trim** at end-of-file of the
matrix document, which this package itself created. No other file was touched by a write operation.

---

## 5. Verification actually performed, with real figures

Measured on 2026-12-10 on this tree. Because this session's terminal output did not render legibly, each script wrote
its results to a scratch file outside the document set, which was read back and then deleted; the commands are named so
any figure can be reproduced.

### 5.1 The documents as bytes

| Document | Bytes | Lines | SHA-256 | Encoding |
|---|---|---|---|---|
| `…_V1.3.md` | **289,289** | **3,235** | `333BA09724209205B9FD2DA1328789C034AF45BC6509723F196450A5BEBAD7CE` | CRLF throughout (CR 3,235 / LF 3,235 / CRLF 3,235, **lone LF 0**), no BOM, final newline present |
| `…_V1.2.md` | **238,012** | **2,791** | `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` | same; identical to the hash recorded when V1.2 was closed — V1.2 was read, never written |
| `…_V1.2_to_V1.3_Change_Log.md` | **37,637** | **294** | `15460266E0ACE0527B7B60C07B416F132D4C316BBAB8132F136EA2E313405AEA` | same |
| `…_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | **28,512** | **300** | `574119FDB341A29F7C35A5A40CA04B9365F0ED06799852FE08CCADE5A891CAEE` | same |

### 5.2 The revision measured against V1.2

| Check | Method | Result |
|---|---|---|
| Size of the change | `git --no-pager diff --no-index --numstat` V1.2 → V1.3 | **+585 / −141**, net **+444** |
| Hunk count, and its dependence on context | `git --no-pager diff --no-index --unified=N`, `^@@` counted | **89** at zero context, **61** at one line, **46** at git's default three — the change log now states the width, because "89 hunks" without it is not reproducible |
| Structure | `^## `, `^### `, `^#### ` counts on both files | V1.2 **27 / 105 / 5** → V1.3 **27 / 106 / 12** |
| Open matters | rows whose first cell is a `Q-` code | V1.2 **11** (`Q-A`…`Q-K`) → V1.3 **13** (`Q-A`…`Q-M`, all thirteen distinct) |
| Contradiction sweep re-run | case-insensitive whole-file search on the final file | `expires_at` **17**, `housekeeping` **5**, `scheduler` **6**, `cron` **3**, `lazily` **1**, `used_at` **3**, `immutab` **4**, `never rewritten` **5**, `four transitions` **3**, `status='active'` **19**, `contact_verified_at` **13**, `pending_verification` **9**, `membership_suspensions` **12**, `M-10a` **6**, `V1.2` **43** |
| Working-tree entries | `git --no-pager status --porcelain -- docs/architecture` | **seven `??`** at the snapshot, **eight** once this report existed — all untracked, none staged; see §6 |
| Docs Index left alone | `git status --porcelain`, `diff --numstat` and a case-insensitive whole-file search | reported as ` M` with **+139 / −0** by **unrelated** PO-baseline work, not by this package; **0** references to `V1.3` — see §8 |

### 5.3 Corrections this re-measurement forced

The earlier session's figures had **no visible corroborating output**, so they were re-measured rather than asserted.
Four things changed as a result, and each was corrected **in the documents, not just here**:

1. **V1.3's own size and hash** moved from 288,912 bytes / `7EF1B0…` to **289,289 bytes / `333BA097…`**, because the
   §Z.3 correction inside V1.3 was edited after that first reading. The change log records both and says why.
2. **The hunk count's context width** was not stated. "89 hunks" is true at `-U0` and 46 at default context; both V1.3
   §Z.3 and the change log now say so, and the method attribution inside V1.3 was corrected from `--stat` (which does
   not count hunks) to `--numstat` plus a `-U0` hunk count.
3. **The working-tree entry count** was recorded as six; it is **seven**. Four untracked documents from the V1.2 work
   package are still untracked beside this package's three.
4. **Three contradiction-sweep counts** (16 / 12 / 36) were stale by one to seven, because §Z.3 was edited after the
   sweep. The change log now quotes the re-measured values and explains the direction.

A related defect was fixed silently but is recorded here for completeness: the matrix document had accumulated seven
trailing blank lines at end-of-file and now ends in exactly one CRLF, consistent with the other documents.

---

## 6. Working-tree state

`git --no-pager status --porcelain -- docs/architecture` returned **seven** entries, all **`??` (untracked)**, at the
moment of measurement — before this report existed. Immediately after this report was created it returns **eight**, the
eighth being this document. Nothing is staged, nothing is committed, nothing is deleted, and there is no modification to
any tracked file in that folder.

| Entry | Belongs to | State |
|---|---|---|
| `AMSDP_RBAC_…_V1.3.md` | **this package** | untracked, new |
| `AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` | **this package** | untracked, new |
| `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | **this package** | untracked, new |
| `AMSDP_Architecture_V1.3_Completion_Report_V1.0.md` | **this package** | untracked, new — this document |
| `AMSDP_RBAC_…_V1.2.md` | V1.2 package | untracked, unchanged |
| `AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md` | V1.2 package | untracked, unchanged |
| `AMSDP_Architecture_V1.2_Completion_Report_V1.0.md` | V1.2 package | untracked, unchanged |
| `AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | V1.2 package | untracked, unchanged |

Eight documents appear above but seven are listed as untracked in §5 because **this report did not exist when the
`git status` snapshot was taken**; it was created immediately afterwards, in the same folder, and is untracked by
construction. This is stated rather than glossed so the count is not read as an error.

Measurement scratch files created in `E:\amsdp` during this session were deleted before the report was closed, so they
do not appear in the tree.

---

## 7. What remains open before approval

| Item | Why it is open | Where it is recorded |
|---|---|---|
| **`Q-F` — `btree_gist` availability** | No database was contacted, so whether the exclusion constraint can be added is **unverified**. The overlap guarantee rests on the serialised check (§G.4 `G-I1`), not on the constraint | V1.3 §Q.2; matrix §7 |
| `Q-L` — provisioning body retention | A Product Owner decision. The exactly-once guarantee holds for any value, including "forever", which is today's behaviour | V1.3 §J.3.3; matrix §7 |
| `Q-M` — does the console surface suspend/lift? | A product/UI decision. The server-side control exists either way | V1.3 §G.5.2; matrix §7 |
| `Q-A`, `Q-C`, `Q-D`, `Q-E`, `Q-G`, `Q-H`, `Q-I`, `Q-J`, `Q-K`, `Q-B` | Carried from V1.2 unchanged; each row states what it blocks | matrix §7 |
| Docs Index registration | Deliberately not done in this package — see §8 | §8 below |
| Product Owner approval of V1.3 | The one act that closes this revision | matrix §9 (left blank) |

---

## 8. The Docs Index omission, recorded

`.clinerules` §12 requires the index to be kept current when a document is created. **It was not updated here, and that
is a known, deliberate omission** rather than an oversight:

- `docs/governance/AMSDP_Docs_Index_V1.0.md` was **not modified by this package**, and no line of it was written in this
  session. It is, however, **not clean in the working tree**: `git status` reports it as ` M` with `+139 / −0`
  (`git --no-pager diff --numstat`), and that uncommitted change belongs to **unrelated work** — the recording of the
  Product Owner baseline of 10 December 2026, which added two rows and a revision note about that baseline. It is not
  staged, not mine, and was left exactly as it was found. Recording this matters because "I did not modify it" and "it is
  unmodified" are different statements, and only the first is true.
- Consequently the index does **not** list `…_V1.3.md`, `AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` or
  `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`, and it still names an earlier revision
  as current for this architecture. **Verified, not assumed:** a case-insensitive whole-file search of the index returns
  **0** hits for `V1.3`, **0** for `V1.2_to_V1.3` and **0** for `Reconciliation_Matrix`.
- The reason is precedence, not convenience: the index must not record a revision as current before the Product Owner
  has approved it, and the index edit needs the approved document's status line, filename and "read when" entry — all of
  which are the outcome of the review in matrix §9.
- **Required follow-up, in one task, after approval:** add the three rows to the index (path, purpose, status,
  *Read when*), mark V1.3 as the current revision only if the Product Owner approves it, and keep V1.2 listed as the prior
  revision. No migration manifest entry is required, because nothing was moved or renamed.

---

## 9. Status lines

- **Architecture V1.3:** `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED` — `REVISED — AWAITING PRODUCT OWNER APPROVAL`.
- **Change log:** inherits the architecture's status exactly; it is evidence of a documentation act, nothing more.
- **Reconciliation matrix:** `COMPLETE — EVIDENCE OF A READING`; it approves nothing and closes no open matter.
- **This report:** `DOCUMENTATION COMPLETE · AWAITING PRODUCT OWNER REVIEW`.

At `.clinerules` §7's evidence levels these documents reach **`IMPLEMENTED`** (they exist and are reachable) and no
higher. Nothing here is `TESTED`, `VERIFIED` or `ACCEPTED`.

---

## 10. The next acts, in order

1. **Product Owner:** read V1.3 against the change log, then complete matrix §9 — approve, approve with amendments, or
   reject.
2. **Only then:** the Docs Index task described in §8.
3. **Only then:** consider `WPA-1` for authorisation, with `Q-I` (test database) and `Q-J` (data acts) resolved first.
4. Nothing in this package authorises implementation, a migration, a data act, a deployment or a publication.

**End of document.**
