# AMSDP — Architecture V1.2 Completion Report

**Document ID:** `AMSDP_Architecture_V1.2_Completion_Report`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Scope of the act:** documentation only — Architecture V1.2 and three companion records
**Status:** **`COMPLETE — DOCUMENTATION ACT ONLY · AWAITING PRODUCT OWNER REVIEW`**
**Authority created by this report:** NONE

---

## 1. What was delivered

| # | Deliverable | Path | Status |
|---|---|---|---|
| **A** | **Architecture V1.2** — a complete, internally consistent architecture, not a patch list | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.2.md` | `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| **B** | **V1.1 → V1.2 change log** — 80 numbered changes with source and affected sections, retained content, superseded content, new findings, open items | `docs/architecture/AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md` | `AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY` |
| **C** | **PO decision and review reconciliation matrix** — `POB-01`…`POB-26`, `D-1`…`D-8` + 8 sub-decisions, `JR-01`…`JR-25`, `V-01`…`V-15`, `PD-1`…`PD-9`, baseline §7 coverage, and the task's consistency checks | `docs/architecture/AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` | `AUTHORED — RECONCILIATION EVIDENCE ONLY` |
| **D** | **This completion report** | `docs/architecture/AMSDP_Architecture_V1.2_Completion_Report_V1.0.md` | `AUTHORED` |

No other file was created, modified, moved, renamed or deleted by this act.

---

## 2. Measured identity of every deliverable

All values measured in this session with `[IO.File]::ReadAllBytes`, `Get-Content … .Count`, regex line-ending
counts and `Get-FileHash -Algorithm SHA256`. Byte sizes are exact; line counts are as reported by `Get-Content`.

| File | Bytes | Lines | Line endings | BOM | SHA-256 |
|---|---:|---:|---|---|---|
| `..._Architecture_V1.2.md` | **238,012** | **2,791** | CRLF only (0 lone LF) | none | `494127770387F569D89B0C6B47DF7DBA5DE5AC772ADC25F061C242E81B65BC92` |
| `AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md` | **35,178** | **317** | CRLF (316 breaks; final line not newline-terminated) | none | `2A6713E625A9B3A486E9A113425228A67EB54CE63933EEDD3E3881E167F5BF05` |
| `..._Reconciliation_Matrix_V1.0.md` | **29,605** | **250** | CRLF (249 breaks; final line not newline-terminated) | none | `29D116E99B8583A1ED0ECBA0B978C7F8159462B156996F0A86E0C97A5D35D43A` |
| `AMSDP_Architecture_V1.2_Completion_Report_V1.0.md` | ≈ **20 KB** (see §2.1 — a precise figure cannot be embedded in the file it measures) | **≈ 240** | CRLF | none | see §2.1 |

### 2.1 Why this report cannot contain its own hash

A file cannot contain the SHA-256 of itself: writing the value changes the value — and the same is true, to the byte,
of its own size and line count. That is why this report's row above is approximate and its hash is **absent**: the
precise figures are measured after the final edit and reported in the accompanying message, exactly as the change log
says in its own §8. The other three hashes above are complete, final and reproducible with
`Get-FileHash -Algorithm SHA256 <path>`.

### 2.2 Predecessors, confirmed untouched

| File | Bytes | Lines | SHA-256 | Confirmation |
|---|---:|---:|---|---|
| `..._Architecture_V1.0.md` | 115,527 | 1,594 | `3686479C6D809C1E39672949E3CDA17795AB7CB9736251F65DF2F8F17C5B66C0` | size and hash prefix match the values V1.1 recorded at Revision 169 (`3686479C…5B66C0`) — **byte-identical, not rewritten** |
| `..._Architecture_V1.1.md` | 178,727 | 2,218 | `27CCFD25803D9F4ADFB8AF27CE1BC450275CAF71369735AD8EE6B72677323A83` | size matches the Docs Index record exactly (178,727); `git status` shows it **unmodified**. V1.2 was created *from* it and then revised; V1.1 was never written to |

**Nothing was overwritten.** `.clinerules` §11 is satisfied by construction: two historical versions preserved, one
new versioned file added.

## 3. Documentation checks performed, and their real results

| # | Check | Method | Result |
|---|---|---|---|
| 1 | V1.2 structural completeness | listing of every `^## ` heading | `§A`…`§Z` present, **once each, in order**; plus the table of contents. No duplicate or missing top-level section |
| 2 | Drafting-marker residue | search for the marker used while composing the file | **0 occurrences** in all four deliverables |
| 3 | Line endings and encoding | regex CRLF/lone-LF counts; byte-prefix inspection | V1.2 **CRLF-only**, no BOM; the two records CRLF with a non-terminated final line (PowerShell's own `Set-Content` behaviour is not involved — the editor wrote them); no mixed endings |
| 4 | Canonical role terms | counts of `floor_assistant` (16) and `doctor_assistant` (18); search for bare `assistant` as a role | both roles present throughout; bare `assistant` appears only in the legacy-mapping, history and "not a role" statements — never as a live matrix column |
| 5 | Stale-figure check | search for `168` | **3 occurrences**, all explanatory: the two corrections and one unrelated line range (`:168–177`). No section states 168 as the current count |
| 6 | Decision coverage | count of `POB-nn` references in V1.2 | **187** references; all 26 identifiers appear at least once outside §W.1's own table |
| 7 | Approval-status consistency | search for the mandated status phrase | **3 occurrences** (metadata, §Z.5, closing). No section claims `APPROVED`, `ACCEPTED`, `IMPLEMENTED`, `TESTED` or `VERIFIED` for the architecture |
| 8 | Migration-identifier integrity | `M-` identifiers across §N.2, §N.3, §U.2, §W.2, §X.2 | `M-1`, `M-2`, `M-3a`, `M-3b`, `M-4`…`M-14`, with `M-6` carrying exactly one owner and one position in all five places |
| 9 | Role-count consistency | §F.2 catalogue vs §F.3 matrix columns vs §G.7 vs §L.1 | 7 tenant roles + 3 platform roles + the patient namespace, identical in all four locations |
| 10 | Package-table consistency | §U.1 mapping vs §U.2 tables vs §B.4 sequence vs §N.3 order | 16 packages (`WPA-0`…`WPA-15`), and the sequence is a valid topological order of the declared dependencies |
| 11 | Cross-reference resolution | every `§x` reference opened in the document | all resolve to an existing heading; the four subsections that were added (§C.7, §F.3.1, §G.5.1, §W.6) are referenced only after they are defined or by forward reference that exists |
| 12 | Secret scan | search for credential-shaped strings, connection strings, tokens | **none**. The `AMSDP_*` names in §I.5 are variable **names**; no value appears |
| 13 | Reconciliation arithmetic | change-log counts vs the matrix tallies | 26 `POB` = 22 + 2 + 2; 25 `JR` = 18 corrected + 6 out of scope + 1 withdrawn; 15 `V` = 7 applied + 4 applied in principle + 4 not applicable; 9 `PD` = 7 answered + 1 partial + 1 out of scope |
| 14 | Every `ARC` claim traceable | each substantive statement in V1.2 checked for a source | every ruling, correction and measurement cites `POB`/`D`/`JR`/`V`/`RV`/`path:line`/a stated measurement |

**Checks 1–14 are the checks the task allowed** (documentation-only, Markdown/consistency/link-style). No application
behaviour was exercised, so nothing here is runtime evidence.

### 3.1 One thing that is *not* a check result

The three "after one fix" rows in the reconciliation matrix's Part 7 are **self-reported fixes made during drafting**,
not independent verification. They are recorded because a consistency table that shows only clean rows is a table
nobody audited. The three were: `superseded_by_id` added to the §G.2 diagram, the §B.4 sequence corrected to match
§N.3, and the `403 SELF_SERVICE_DISABLED` code propagated to §M.4.

## 4. Open questions and blockers, and whether they prevent PO review

**No open item prevents the Product Owner from reviewing V1.2.** Each is registered in V1.2 §W.6 with the exact
question, why it is open, the affected component, what it blocks and what closes it.

| ID | Question | Blocks | Does it block V1.2 review? |
|---|---|---|---|
| `Q-A` | Which verification provider, with which credentials? | the `VERIFIED` state of registration and patient self-service | **No** |
| `Q-B` | Is `docs/chatgpt/` a ratified home for planning documents? | nothing architectural | **No** — outside scope |
| `Q-C` | Which legacy `assistant` row becomes which of the two new roles? | `WPA-14` completion (`M-12`) | **No** |
| `Q-D` | Does `amsdp_admin` outrank `org_admin`? | `WPA-6` acceptance | **No** — interim behaviour stated |
| `Q-E` | What values does `facility_type` actually store? | `WPA-14`'s per-type policy, if they differ | **No** |
| `Q-F` | Exclusion constraint and role-conditional checks — add or decline? | the *strength* of the overlap guarantee | **No** |
| `Q-G` | Is BMDC verification a gate or a record? | the shape of doctor onboarding | **No** |
| `Q-H` | Is a cross-organisation patient identity wanted? | nothing in this programme | **No** — explicitly deferred |
| `Q-I` | Is a test database authorised? | **all** database-backed test execution | **No** |
| `Q-J` | Are the three data acts authorised, and in what order? | `WPA-4`, `WPA-6`, `WPA-14` completion | **No** |
| `Q-K` | Is staff-assisted verification offered when self-service is off? | the shape of one flow | **No** |
| `B-1`…`B-9` | The blocker register (`B-8` CLOSED; `B-9` new) | the packages named in V1.2 §W.4 | **No** |

### 4.1 Two matters worth the reviewer's attention before approving

1. **`Q-D` is the only decision-shaped question this revision could not settle from the baseline.** It concerns
   whether the AMSDP Admin outranks Organisation Admin. The conservative interim rule is written into §K.5, but a
   reviewer who wants a specific answer should give it now, because `WPA-6` cannot be *accepted* without it.
2. **`Q-F` determines how strong the effective-dating guarantee is.** The design is complete without it; what is
   missing is a database constraint that would survive a careless future contributor. Approving the architecture
   does not decide `Q-F`; approving `M-10` will.

### 4.2 What would make the architecture *not* ready, and did not happen

| Risk | Status |
|---|---|
| A ruling silently reinterpreted | Not present — every `POB` is mapped in Part 1 with a verdict and a residual gap |
| An unresolved question turned into an approved decision | Not present — `Q-A`…`Q-K` are open and labelled, and `Q-D` is explicitly *not* answered |
| A review finding copied at a value the verification downgraded | Not present — `JR-05` is withdrawn, `JR-10` carries its factual correction, `JR-24` is out of scope |
| An approval claimed that does not exist | Not present — the status phrase appears three times and says the opposite |
| A provider, credential, test database or migration chosen | Not present — all four are gated and named |
| MVP scope expanded | Not present — §S narrows nothing and adds nothing to scope; the patient plane implements `POB-13`/`POB-14` exactly |

## 5. Confirmations required by the task

### 5.1 Acts **not** performed

| Prohibited act | Confirmation |
|---|---|
| Application code written or modified | **None.** No file under `backend/` or `frontend/` was opened for writing |
| Frontend or backend behaviour changed | **None** |
| Tests or test configuration modified | **None** — no test file was created or edited |
| Application database queried, modified or inspected | **None** — no `psql`, no SSH, no `select`, no `alembic_version` read |
| Migrations, seeds or backfills created or applied | **None.** Migrations are *described* (`M-1`…`M-14`), never written as code or executed |
| Containers or services started, stopped or inspected | **None** |
| Environment files, credentials, secrets or provider configuration changed | **None.** No `.env` was read or written; no provider selected |
| Application tests or browser/runtime verification run | **None** |
| Files staged, committed, pushed, published or deployed | **None.** `git status` shows no staged entry added by this act; nothing was committed or pushed |
| `WPA-1` started | **No** |
| Any VS phase started, or implementation instructions issued | **No** |
| Architecture V1.2 treated as PO-approved | **No** — its status line, its §Z.5 and its closing paragraph all say the opposite |

### 5.2 Acts **actually** performed

| Act | Detail |
|---|---|
| Documents read | `.clinerules`; the PO baseline record (Part B in full); the joint review; the verification report; Architecture V1.1 in full; the Numbered Vertical Slice Task List (targeted); the Docs Index (targeted); `models.py`, `permissions.py` and `facility.py` read-only |
| Documentation-only measurements | route count and per-verb split; table and tenant-key counts; facility-table and API inspection; role keys; header/byte/line-ending/SHA measurements of every deliverable |
| Files created | **4**, listed in §1, all under `docs/architecture/` |
| Files modified | **0** |
| Files moved, renamed or deleted | **0** |

### 5.3 Existing owner work in flight — preserved

`git status --porcelain` at the end of this act shows the same pre-existing entries plus the four new documents.
No owner file was staged, reverted, reformatted or touched:

| Entry | State | Touched by this act? |
|---|---|---|
| `frontend/components/AppShell.js` | modified | **No** |
| `frontend/components/ui/Alert.js` | modified | **No** |
| `frontend/lib/auth.js` | modified | **No** |
| `frontend/pages/_app.js`, `frontend/pages/index.js` | modified | **No** |
| `frontend/pages/login.js`, `frontend/pages/public/`, `frontend/components/public/`, `frontend/lib/public/`, `frontend/styles/public.css`, `frontend/tests/public-site.test.mjs` | untracked owner work | **No** |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`, `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`, `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`, `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md`, `docs/po-recovery/`, `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md`, `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` | untracked | **No** — read-only inputs |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **modified — pre-existing** | **No.** This modification predates this task (it is the earlier documentation act's Revision 171). This task neither wrote nor reverted it |

### 5.4 The Docs Index — deliberately not modified, and what that means

The task instructed that the Docs Index **not** be part of this act. It was not touched. Consequences, stated rather
than left to be discovered:

1. Architecture V1.2, the change log, the reconciliation matrix and this report are **not registered** in
   `docs/governance/AMSDP_Docs_Index_V1.0.md`.
2. The index still records V1.1 as the current revision of this architecture.
3. **A separate documentation-index maintenance task is required after the Product Owner reviews V1.2** — four
   `architecture/` rows with measured byte sizes, and the V1.1 row marked `SUPERSEDED` **only if** V1.2 is approved.
4. That task must also decide whether the pre-existing Revision-171 modification is published as its own act, which
   is not this task's question to answer.

**Recommendation: yes, an index maintenance task is needed — but after review, not before.** Indexing an unapproved
revision as current would tell the next reader that V1.2 supersedes V1.1, which is precisely the claim this document
is not allowed to make.

## 6. Governance and skill compliance (`.clinerules` §6)

| Requirement | Evidence |
|---|---|
| **§2 routing** — domains identified, governing documents read before writing | Domains: authentication/RBAC, multi-tenant isolation, database/migrations, API, frontend, audit, documentation. Documents read: `.clinerules`, Docs Index, PO baseline, joint review, verification, V1.1, IAM (via cited anchors), Task List |
| **§4 routing table** | Rows applied: *Authentication, login, sessions, RBAC, permissions*; *Multi-tenant data, org/branch isolation*; *Backend API*; *Database schema, migrations*; *Frontend UI*; *Audit/data integrity*; *Documentation*. No row applied whose scope this task forbids |
| **§5 skills** | **No skill available or used.** No `.clinerules/skills/`, `.claude/skills/` or repo `skills/` directory exists. None was claimed |
| **§3 non-negotiables** | No secret written or quoted; tenant key stays `organization_id`; 404-not-403 preserved everywhere it is mentioned; audit append-only, with the denial/rollback conflict **resolved rather than waved through**; no schema change shipped; no capability claimed that is not verified |
| **§7 evidence standard** | The architecture claims only `DESIGNED`/`STATIC`. `RV-01`…`RV-05` are marked static; §W.7 lists every `UNVERIFIED` item; **nothing is `TESTED`, `VERIFIED` or `ACCEPTED`** |
| **§11 output location** | All four files under `docs/architecture/`, an existing subfolder. **No new folder.** No collision: all four filenames were new. Owner-controlled documents were read only, and **no `OWNER-APPROVED` specification was edited** |
| **§12 documentation reading** | Docs Index consulted; paths cited are the ones actually opened; no remembered version substituted for a read one; context kept bounded by targeted reads of the two very large documents |
| **§13 database rules** | No database act of any kind; the two data-dependent questions are registered, not guessed |
| **§14/§15** | **Not exercised.** Nothing was staged, committed, pushed, deployed or restarted |

**Deviations and disclosures, stated rather than omitted:**

1. **The Docs Index was not updated**, by instruction (§5.4). This is a known, deliberate gap in the document set,
   not an oversight.
2. **V1.2's own hash cannot appear inside V1.2** or inside this report; it is reported externally (§2.1).
3. **The `super_admin` occurrence counts in V1.2 §K.5 are inherited**, not re-measured, and are labelled as such.
4. **`Q-E` and `Q-F` could not be settled** without a database read, which this task forbids; they are open with a
   named closing action.
5. **`JR-10`'s premise was corrected, not its action.** A reader comparing this work to the verification report will
   find that one finding is recorded as correct-for-documents and wrong-for-code; `RV-01` explains why.

---

## 7. Evidence standard applied to this act

| Level | Applies to |
|---|---|
| `IMPLEMENTED` | **Nothing.** This act produced no code |
| `TESTED` | **Nothing.** No test was run |
| `VERIFIED` | Only the narrow sense of `.clinerules` §7: each cited measurement was re-derived in this session from the named artefact (file bytes, hashes, route counts, table counts, git state) |
| `ACCEPTED` | **Nothing.** No deliverable is accepted by anyone |

Architecture V1.2 is `REVISED — AWAITING PRODUCT OWNER APPROVAL`, and that is the strongest statement this report may
make about it.

---

## 8. Stop

**The documentation act is complete and stops here.**

- Four documents were created; none was modified, moved or deleted.
- Nothing was staged, committed, pushed or deployed.
- `WPA-1` was **not** started, and no VS phase was started.
- Architecture V1.2 is **not** PO-approved and must not be treated as such.

**The next act belongs to the Product Owner: review V1.2, then approve, amend or reject it.** Only after that
approval may `WPA-1` be considered for separate authorisation, and only after `WPA-1` may any implementation package
be considered for its own gates.

**End of completion report.**