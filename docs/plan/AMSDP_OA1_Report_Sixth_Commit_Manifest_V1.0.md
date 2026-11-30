# AMSDP — OA-1 Report: Sixth Commit Manifest

**Version:** 1.0 · **Date:** 2026-11-28 · **Author:** engineering agent (Cline)
**Scope:** **documentation only.** No application code, no test code, no `.clinerules`, no push.
**State:** **PREPARED — NOT COMMITTED.** This document is the allowlist the Product Owner asked to see
*before* the commit exists.

---

## 1. What the commit contains, and why these paths

The sixth commit records the OA-1 execution window and the T-10 evidence. Two of the paths are the shared
registries the documentation policy requires to stay current (`.clinerules` §12), so they travel with the
reports they index rather than drifting behind them.

| # | Path | Status | Change |
|---|---|---|---|
| 1 | `docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` | new | the OA-1 / T-10 execution report |
| 2 | `docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md` | new | the F-03 investigation and the D-6 scope request |
| 3 | `docs/deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md` | new | the OA-8/B-2 host request |
| 4 | `docs/testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md` | new | the Run C plan and the database-suitability determination |
| 5 | `docs/plan/AMSDP_OA1_Report_Sixth_Commit_Manifest_V1.0.md` | new | this manifest |
| 6 | `docs/governance/AMSDP_Docs_Index_V1.0.md` | modified | Revision 62 (report) and Revision 63 (this set) |
| 7 | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | modified | §22 (OA-1/T-10), §23 (F-03, OA-8, MP-33 correction) |

---

## 2. Staged-diff expectations (from the live dry run)

Produced with a throwaway index, exactly as OA-1's staging was rehearsed:

```
$env:GIT_INDEX_FILE='E:\Temp\amsdp_sixth_index_1128'
git read-tree HEAD
git add -- <the seven paths in §1>
git diff --cached --numstat
```

| Path | + | − |
|---|---|---|
| `docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` | +337 | −0 |
| `docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md` | +244 | −0 |
| `docs/deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md` | +158 | −0 |
| `docs/testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md` | +154 | −0 |
| `docs/plan/AMSDP_OA1_Report_Sixth_Commit_Manifest_V1.0.md` | +105 | −0 |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | +107 | −0 |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | +113 | −6 |
| **Total (7 files)** | **+1218** | **−6** |

---

## 3. Excluded, with reasons

| Excluded | Why |
|---|---|
| ` .clinerules` (` M`, uncommitted before OA-1) | pre-existing working-tree modification that is **not** this commit's subject; the Product Owner excluded it explicitly |
| `backend/**`, `frontend/**` | no code changes exist; the F-03 correction is deliberately **not applied** pending D-6 |
| `E:\Temp\*` logs and probes | evidence lives outside the repository by policy; hashes are cited in the reports |
| `__pycache__/`, `.pytest_cache/` | build artefacts, already ignored |

---

## 4. Proposed commit message

```
docs: record the OA-1 commit window, the T-10 evidence and the F-03 finding

Five commits landed in the OA-1 sequence (d721178, ffc3346, 1f16882,
c6886cf, 32ae59a) and Run A executed the whole backend suite against a
disposable database: 37 failed, 1034 passed, inside the 20-minute bound.

This commit records what happened and what it proved, adds the F-03
investigation that supersedes the OA-1 report's doctor_branches inference,
requests an alternate host for the OA-8/B-2 browser verification (no
runtime exists on this host and installing one is not authorised), and
plans the whole-suite re-run without creating or resetting any database.

It also corrects MP-33's blocker: the local commits are complete, so what
remains is push authorisation and a CI run that can observe the branch.

Documentation only. No application or test code, no .clinerules, no push.
T-10 stays IMPLEMENTED with collection-level coverage only; Run A is not
re-labelled as a pass. MP-04, MP-46 and every VERIFIED/ACCEPTED status are
unchanged.
```

---

## 5. Pre-commit assertions (all must pass, or nothing is committed)

1. `git diff --cached --name-only` equals the seven paths in §1 **exactly** — no more, no fewer.
2. `git diff --cached --name-only | Select-String '^\.clinerules$'` returns **nothing**.
3. `git diff --cached --numstat` equals §2 line for line.
4. `git diff --cached --name-only` contains no path under `backend/`, `frontend/`, `ai_factory/` or `scripts/`.
5. Working tree after the commit: **only** ` M .clinerules` remains, exactly as before the commit.
6. No push.

---

## 6. What this commit does not claim

It does not claim T-10 TESTED, does not close F-03 or F-03b, does not verify any visual requirement, does not
unblock MP-33, and does not assert that CI can see this work.

<!-- End of manifest -->
