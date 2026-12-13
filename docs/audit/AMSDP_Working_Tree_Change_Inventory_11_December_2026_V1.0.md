# AMSDP — Working-Tree Change Inventory, 11 December 2026 — V1.0

| Field | Value |
|---|---|
| **Document ID** | `AMSDP-WORKING-TREE-INVENTORY-2026-12-11` |
| **Version** | 1.0 |
| **Date** | 11 December 2026 |
| **Author** | Cline (agent), Windows development workstation, `E:\amsdp` |
| **Authority** | Product Owner directive `AMSDP-PO-EXECUTION-RESUME-01` §2 — *resolve repository and documentation accounting before further implementation* |
| **Purpose** | Account for every modified and untracked path in the working tree, correct the attribution error that called accumulated Cline work *"another work package's work"*, and establish what may and may not be published |
| **Status** | `RECORDED · VERIFIED by direct read (§2) · NOT ACCEPTED` |
| **Effect on the repository** | None. This document records; it resets, cleans, reverts and commits nothing |

---

## 1. The finding, stated once

Between 2026-12-10 and 2026-12-11 this delegation loop produced nine documentation revisions and several code packages **without committing them**. Because the tree was not clean, two earlier reports described the uncommitted material as *"another work package's uncommitted work"* and *"other work packages in flight"*. That phrasing implied an external contributor and is **wrong**.

**Cline is the sole worker in this repository** (`.clinerules` §14). Every uncommitted path below was produced by Cline in an earlier turn. No other person or agent contributed any of it. The three affected statements now carry dated corrections:

| Document | Location | Correction |
|---|---|---|
| `docs/decisions/AMSDP_POB-29_Platform_Level_Organization_Creation_Decision_Record_V1.0.md` | §6.3 blockquote, §11.3 | Attribution retracted; `GATE-PROTECTED-FE` recorded as passed per-act and the fix applied |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 178 (correction note) and Revision 179 | The 684-insertion diff is cumulative revisions 170–178, not one package, and not foreign work |
| `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | §2.2, §13, Amendment A-1 | "Other work packages" corrected to *earlier Cline turns of the same loop* |

No historical sentence was deleted. Each original stands, with the correction beside it.

## 2. Measured repository state (this session, by command)

| Measurement | Value | Command |
|---|---|---|
| Repository root | `E:/amsdp` | `git rev-parse --show-toplevel` |
| Branch | `hackathon-mvp` | `git rev-parse --abbrev-ref HEAD` |
| HEAD | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` | `git rev-parse HEAD` |
| `origin/hackathon-mvp` | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` — **identical** | `git ls-remote origin hackathon-mvp` |
| Staged | **nothing** | `git diff --cached --stat` |
| Modified (tracked) | **11 files, +823 / −78** | `git diff --stat` |
| Untracked | **53 path entries** | `git status --porcelain=v1 -uall` |
| Commits created this cycle | **0** | — |

### 2.1 The tracked diff, file by file

| File | +/− | Origin |
|---|---|---|
| `backend/common/permissions.py` | +10 / −0 | **POB-29** — `org.create` removed from `org_admin` |

## 3. Untracked paths, classified

### 3.1 POB-29 (this work package)

| Path | Size | Purpose |
|---|---|---|
| `backend/tests/test_org_create_authority.py` | 7,965 B | New module: 18 authorization assertions (matrix + route dependency), no database needed |
| `docs/decisions/AMSDP_POB-29_…Decision_Record_V1.0.md` | 23,269 B | The decision record, now with Amendment A-1 |

### 3.2 Earlier Cline work — architecture chain (`docs/architecture/`, 19 files)

V1.2 → V1.3 → V1.3.1 → V1.3.2 → V1.3.3 architecture documents, their change logs, completion reports and PO-review reconciliation matrices. **Read-only design documents; no implementation.** The V1.3.3 architecture is the one `POB-28` approved.

### 3.3 Earlier Cline work — decision records and baselines

| Path | Purpose |
|---|---|
| `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` | The approved decision baseline (`POB-01`…`POB-26`) |
| `docs/decisions/AMSDP_POB-27_…V1.0.md` | Mobile-mandatory / SMS-OTP-first authentication decision |
| `docs/decisions/AMSDP_POB-28_…V1.0.md` | `Q-P` resolution and Architecture V1.3.3 approval (`GATE-ARC`) |
| `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` | Owner-authored baseline note — **non-standard filename**, registered as-is, not renamed (§11) |

### 3.4 Earlier Cline work — plans and audits

| Path | Purpose | Index state |
|---|---|---|
| `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` | `VS-01`…`VS-16` task list (self-declared PLANNING ONLY; §4 gates) | registered (Rev 171) |
| `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` | Remaining-work plan | registered |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` | Programme reconciliation audit | **unregistered — index defect**, fixed in Rev 179 |
| `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md` | Preparation-only roadmap | folder registered |

### 3.5 Earlier Cline work — `docs/po-recovery/` (3 files, ~200 KB)

`AMSDP-PO-RESTORE-01-REPORT.md`, `AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md`, `AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md`. **Unregistered in the Docs Index and in a folder not listed in `.clinerules` §11.** Reported here as an index/placement defect, not migrated and not renamed in this cycle (§11 forbids silent movement).

### 3.6 Earlier Cline work — public website (`frontend/`, 16 files)

`components/public/PublicLayout.js`, `PublicPage.js`; `lib/public/config.js`, `content.js`; `pages/login.js`; `pages/public/{index,features,solutions,pricing,demo,faq,about,contact,privacy,terms}.js`; `styles/public.css`; `tests/public-site.test.mjs`. Described by `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`. Not this cycle's work, not touched by it, and **not yet verified in a browser**.

### 3.7 Working artefact

`_tools/wpa1_routes.tsv` — 14,221 B / 169 lines. The extract `WPA-1` used to build the route→capability inventory. It is reproducible from the tree and is **not** a document; it should not be committed unless a later package decides to keep it as evidence.

| `backend/organization/main.py` | +26 / −0 | **POB-29** — `create_org` gated on `platform.admin` |
| `backend/organization/tests/test_organization.py` | +33 / −0 | **POB-29** — inverted to platform-admin-creates + org-admin-refused |
| `backend/tests/test_role_coverage.py` | +4 / −0 | **POB-29** — `org.create` moved into `org_admin`'s denied tuple |
| `frontend/lib/auth.js` | +10 / −0 | **POB-29** — mirror corrected (2 lines), carrying 8 lines of public-website edit from an earlier turn |
| `_tools/amsdp_test_db_env.ps1` | +62 / −0 | **This cycle** — least-privilege `amsdp_test_runner` default, host-side credential, least-privilege assertion |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | +684 / −0 | **Cumulative** — Revisions 170–178 plus registration rows (see §4) |
| `frontend/components/AppShell.js` | +18 / −0 | Earlier turn — public-website package |
| `frontend/components/ui/Alert.js` | +2 / −0 | Earlier turn — public-website package |
| `frontend/pages/_app.js` | +1 / −0 | Earlier turn — public-website package |

## 4. The 684-insertion Docs Index diff, decomposed

`git diff --numstat` reports **684 insertions, 0 deletions** for `docs/governance/AMSDP_Docs_Index_V1.0.md`. The diff adds **nine revision blocks**, Revisions **170–178**:

| Revision | Subject | Lines (approx.) | Package |
|---|---|---|---|
| 170 | PO baseline of 10 December recorded | ~40 | Baseline |
| 171 | Vertical-slice Task List prepared | ~45 | Task List |
| 172 | VS-01 attempted, stopped at the gate check | ~30 | VS-01 |
| 173 | Architecture V1.3.2 contact-verification wording | ~50 | Architecture |
| 174 | Architecture V1.3.3: `POB-27` implemented | ~70 | Architecture |
| 175 | Standing delegation preflight | ~40 | Delegation |
| 176 | Development database and demo-data authorisation | ~60 | Environment |
| 177 | `POB-28` recorded, `WPA-1` completed, `GATE-WPA1` closed | ~110 | WPA-1 |
| 178 | `POB-29` recorded, `WPA-1` `F-1` remediated | **96** | **POB-29** |
| rows | Registration rows added by the revisions above (`architecture/`, `decisions/`, `implementation/`, `plan/`) | ~140 | mixed |

**So: ≈98 of the 684 insertions belong to POB-29** (Revision 178's 96 lines, the `decisions/` row for `POB-29`, and the `implementation/` row correction for `WPA-1`). **The remaining ≈586 are Revisions 170–177 and their registration rows — earlier Cline work.** The Docs Index therefore **cannot** be published as a POB-29-only change; it would have to be published as an import-closed documentation layer with every contained revision enumerated (`.clinerules` §14.2).

## 5. Anomalies and genuine defects found

| # | Item | Class | Action taken |
|---|---|---|---|
| 1 | *"Another work package's uncommitted work"* in the POB-29 record, Docs Index Rev 178 and the VS-01 report | **Attribution error** | Corrected in place, dated, originals preserved |
| 2 | `docs/po-recovery/` holds three substantive reports but is unregistered and is not a `.clinerules` §11 subfolder | **Index + placement defect** | Registered in Rev 179; placement reported as an open item. Not migrated |
| 3 | `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` unregistered | **Index defect** | Registered in Rev 179 |
| 4 | `docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` and `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md` do not follow `AMSDP_<Topic>_<Version>.md` | **Naming defect** | Registered under their actual names; renaming requires a manifest entry under §11 and was not attempted |
| 5 | `_tools/wpa1_routes.tsv` is a scratch extract in a tool directory | **Hygiene** | Left in place, marked non-committable |
| 6 | Ubuntu host repository is **7 commits behind** published `HEAD` (`90a081fb` vs `4e1efe1`) | **Environment state, not a defect** | Recorded; no deployment performed (directive §7 forbids it) |

No accidental change, no unexplained difference and no conflict was found. Nothing was reset, cleaned, stashed, reverted, deleted or overwritten.

## 6. What this cycle did **not** do

- No commit, no push, no deployment, no service restart (directive §7; `.clinerules` §14/§15).
- No file discarded to make the diff smaller (`.clinerules` §9, §14.2).
- No historical report silently rewritten.
- No database act against `amsdp` or `amsdp_demo`; the only database work was the creation of a **test-only** role and its privileges on `amsdp_test` (directive §3.3).

## 7. Publication recommendation (for the Product Owner)

The documentation layer is import-closed only if published as **one** commit containing Revisions 170–179 and every document they register — 53 untracked paths plus the index. Publishing "POB-29 only" is impossible without either a partial index (a broken index) or a fake package boundary (§14.2 forbids both). Recommendation: authorise a **documentation-layer commit** enumerating the contained items, separate from the code layer (`permissions.py`, `organization/main.py`, the two test modules, `frontend/lib/auth.js`, `_tools/amsdp_test_db_env.ps1`), which is import-closed on its own.

| `frontend/pages/index.js` | +51 / −0 | Earlier turn — public-website package |
