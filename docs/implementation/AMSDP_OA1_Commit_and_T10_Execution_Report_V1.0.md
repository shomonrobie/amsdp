# AMSDP — OA-1 Commit Execution and T-10 Disposable Database Execution Report V1.0

**Date:** 27–28 November 2026 (fifth window, third sitting)
**Author:** Engineering agent (Cline)
**Written to:** `docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` (§11 placement policy: subject is
milestone execution → `docs/implementation/`)
**Authorisation basis:** Product Owner message of 27 November 2026 (PO Decisions 1 and 2, OA-1, OA-3, OA-8/B-2)

---

## 1. What was authorised, and what was executed

| Authority | Scope authorised | Executed | Verdict |
|---|---|---|---|
| PO Decision 1 + OA-1 | Sequence **A**, five local commits, `.clinerules` excluded, hunk-splitting for mixed files, explicit docs allowlist, verify before each commit, stop on any mismatch, **no push** | All five commits created and verified | **COMPLETE** |
| PO Decision 2 | Temporary-index hunk-splitting for the two mixed test files | Used for A‑1 and A‑2 `test_display_admin.py`; `tracking_tokens` split by the same mechanism | **COMPLETE** |
| OA‑3 | T‑10 execution on `amsdp_t10_a_1127` / `amsdp_t10_b_1127` on 55432, guard-first, both retained | Guard, creation, migration, Run A, Run B | **EXECUTED — Run A not green** (§4) |
| OA‑8 / B‑2 | Isolated `amsdp_demo` overlay browser verification | Not executed | **BLOCKED by environment** (§7) |

Nothing outside these four grants was performed. No push, no remote operation, no deploy, no database dropped, no
deferred or demo-sequenced roadmap item touched, no status promoted.

---

## 2. OA-1 — commits created

`HEAD` advanced from `71226e8` to `32ae59a`. Five commits, in the approved order:

| # | Hash | Subject | Files | Ins/Del |
|---|---|---|---|---|
| A‑1 | `d721178937eda1780ef0d0ed9ff26b0cdd7dcecf` | test: five pre-existing corrections that blocked the queued work | 3 | 96 / 13 |
| A‑2 | `ffc3346bc2e4ab0b7da2c020739478f2fbdb8ab6` | feat(queuing): record capability and target id on both display denial paths | 2 | 40 / 3 |
| A‑3 | `1f168824a7ab94b5b37553b41175e693e828a167` | fix(frontend): pass the board's translator into the scope label | 2 | 28 / 3 |
| A‑4 | `c6886cf88b2165c25853573ef5f7413185adfcc7` | test: stop pytest collection from writing to the database (T‑10) | 9 | 463 / 50 |
| A‑5 | `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f` | docs: OA-1 manifest, T-10 and OA-8/B-2 plans, reconciliation and deviation | 14 | — |

**Aggregate `71226e8..HEAD`: 28 files changed, 6,156 insertions(+), 69 deletions(−).** The −69 is exactly the source-tree
removal count the manifest projected, which confirms `.clinerules` and the documentation were not mis-staged.

### 2.1 Per-commit gate results

Each commit was gated on an exact `numstat` comparison against the approved manifest, and the gate aborted the commit on
any difference. All five gates matched on the first attempt.

| Commit | Expected staged `numstat` | Observed |
|---|---|---|
| A‑1 | `50/6` display_admin, `9/0` operational_reports, `37/7` tracking_tokens; 3 paths | identical |
| A‑2 | `21/3` displays.py, `19/0` display_admin; 2 paths | identical |
| A‑3 | `6/3` board page, `22/0` display-board.test.mjs; 2 paths | identical |
| A‑4 | 7 modified rows + exactly 2 new modules; 9 paths | identical (`23/3` tracking_tokens confirms A‑1 took the other 37/7) |
| A‑5 | the 14 allowlisted docs paths, `.clinerules` absent | identical |

A‑1 reproduces the manifest's arithmetic exactly: **50/6 + 9/0 + 37/7 = 96/13**, and A‑2's `21/3 + 19/0 = 40/3` closes the
`displays.py` + `test_display_admin.py` pair with nothing unassigned.

### 2.2 Mechanisms used, as instructed

- **Hunk splitting, not file-level staging**, for both mixed test files. Patches were **regenerated from the live diff and
  `--check`-clean immediately before use**, because they are derived artefacts valid only while those diffs are unchanged.
- **`git apply --cached`** staged only the named hunks. A dry run (A‑1 against a throwaway `GIT_INDEX_FILE`) produced the
  same `50/6, 9/0, 37/7` and left the repository index empty; the real staging then reproduced it.
- **A‑4 used whole-file `git add` legitimately**: after A‑1 took correction #5's `37/7`, the remaining
  `test_tracking_tokens.py` diff was exactly the T‑10 `23/3`. No hunk surgery was needed there, and none was pretended.
- **Docs staged by explicit 14-path allowlist**, never `git add docs`. An assertion rejected the commit had `.clinerules`
  appeared in the staged set.
- **Commit messages were extracted programmatically from manifest §12** into five BOM-free ASCII files, so message text
  and command cannot drift; each file was checked for BOM absence, fence leakage and subject line before use.

### 2.3 One correction made before execution

Manifest §12's `msg_a5` body said the register "gains section 20". It gains **sections 20 and 21**. The manifest text was
corrected **before** any commit was created, so no published commit carries the inaccurate message.

### 2.4 Post-OA-1 state (observed)

```
## hackathon-mvp...origin/hackathon-mvp [ahead 5]
 M .clinerules                      <- untouched, unstaged, uncommitted
```

`git diff --cached` is empty. No push occurred; the branch is **ahead 5 and unpublished**.

---

## 3. T-10 — target establishment (OA-3)

**Cluster identity, measured:** `127.0.0.1:55432`, PostgreSQL 16.4, `TimeZone = Europe/London`, `current_date = 2026-11-27`.

Catalogue before this work (read-only probe):

```
['amsdp', 'amsdp_mp16_scratch', 'amsdp_verify_1127', 'amsdp_verify_1127b',
 'amsdp_verify_1128', 'amsdp_verify_1129', 'amsdp_verify_2829', 'postgres',
 'template0', 'template1']
```

**Observation, recorded because it was not in the plan:** the 55432 cluster also hosts a database named `amsdp`. The
guard forbids that name outright, and no command in this session ever named it, connected to it or read from it. The same
applies to `amsdp_verify_1129`, which is present and untouched.

Created (the creation script refuses if the name already exists):

| Database | Created | Guard result | Migration | Head |
|---|---|---|---|---|
| `amsdp_t10_a_1127` | yes | `TARGET VERIFIED` (name + port + server-reported name) | `alembic upgrade head` | `e1b7c4a9d236 (head)` |
| `amsdp_t10_b_1127` | yes | `TARGET VERIFIED` | `alembic upgrade head` | `e1b7c4a9d236 (head)` |

Both retained, as instructed. Migration output retained for both
(`amsdp_t10_a_alembic_1127.txt`, `amsdp_t10_b_alembic_1127.txt`, 6,294 B each). The guard ran **before every** pytest
invocation against the named database, never after.

---

## 4. Run A — full suite on `amsdp_t10_a_1127`

```
37 failed, 1034 passed, 50 warnings in 1183.72s (0:19:43)
```

- **Collection purity held.** No collection error, no import-time connection, and `test_collection_purity.py` (which
  points pytest at an unreachable DSN) passed inside this run against a real database. T‑10's stated defect — collection
  writing to the database — did not recur.
- **The run finished inside the plan's 20-minute bound** (19:43), so the hard stop was not reached and no truncation is
  involved.
- **The suite is not green on a pristine schema.** That is the result, and it is recorded rather than repaired: per the
  authorisation, nothing was patched mid-flight.

### 4.1 Failure distribution

| Module | Failures |
|---|---|
| `queuing/tests/test_queue.py` | 14 |
| `tests/test_multidisplay.py` | 12 |
| `tests/test_dqds.py` | 8 |
| `tests/test_sequence4.py` | 1 |
| `tests/test_sequence3.py` | 1 |
| `tests/test_facility_doctor.py` | 1 |

Symptom shape: boards and queue reads return **empty collections** (`assert [] == ['Dr. Dina']`, `StopIteration` from a
lookup that finds no row, `IndexError` on `[0]`), plus one direction-reversed case where an unexpected row appears.

### 4.2 Diagnosis, with evidence

1. **Not cross-module ordering.** `pytest queuing/tests/test_queue.py` alone on the same database reproduced **14 failed,
   80 passed in 16.49 s** — the identical failure set. The module fails on its own.
2. **Not the fixture wrapper's mechanics.** The diff is faithful: `_ensure_org()` / `_ensure()` was moved verbatim into a
   `@pytest.fixture(scope="module", autouse=True)`; no assertion and no test body changed.
3. **Not a shared conftest.** `backend/conftest.py` is 24 lines of path bootstrap only — no fixtures, no purges, no resets.
4. **The seeded graph is incomplete.** Read-only probe of the disposable database after Run A:

   | Fact | Value |
   |---|---|
   | `organizations` for `dqds-org` | 1 |
   | `branches` for `dqds-org` | 1 |
   | `doctors` for `dqds-org` | 2 |
   | `queue_entries` for `dqds-org` after the run | 0 |
   | **`doctor_branches` for `dqds-doc-1` / `dqds-doc-2`** | **0** |
   | **`doctor_branches` for `m5-doc`** | **0** |
   | `doctor_branches` total in the database | 14 |

   The org, branch and doctors exist. The **doctor→branch link the branch-scoped display query depends on does not.** The
   tests are otherwise self-contained (`_clear()` → `_queue(...)` → GET board), so the empty board is explained by the
   missing link, not by the test's own data.

**Conclusion — finding F‑03 (new):** these modules' fixtures create organisations, branches and doctors but not the
`doctor_branches` rows (nor chambers) that the display and queue queries require, and `conftest.py` supplies nothing.
Against the long-lived developer database those rows existed by accident — accumulated from other modules and earlier
runs — which is why the same suite reports 1,069 passing there. Against a pristine, migrated database the assumption is
exposed. It is the same masking class as D‑3, in tests rather than application code.

> **Superseded 2026-11-28** — see `docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md`.
> The `doctor_branches` inference above is **withdrawn**. The failing board query joins `queue_entries → doctors` and
> never touches `doctor_branches` (`queuing/display.py:413–422`); `tests/test_multidisplay.py` already seeded three
> links and still failed 12/12; and `doctor_branches` for `dqds-doc-1/2` and `m5-doc` is **still empty** after 120
> green tests in those modules. The confirmed defect is the **day basis**: fixtures write `date.today()` (host clock),
> the service reads `operational_today(...)` (facility zone, `Asia/Dhaka`), and Run A executed at 21:31–21:51 UTC —
> after Dhaka's midnight. The "developer database had the rows by accident" explanation is therefore withdrawn as
> well: the masking was a **clock window**, not accumulated data. Run A's numbers and its **NOT GREEN** status are
> unchanged by this correction.


**Status impact:** T‑10 stays **IMPLEMENTED** with collection-level coverage only. It does **not** become TESTED at
execution level, because the execution meant to earn that status was not green.

---

## 5. Run B — capability negative control on `amsdp_t10_b_1127`

**Selector correction (owner-approved).** The plan specified `-k "refused or cross_tenant"` and required exactly 2
selected tests, with a stop condition if the count differed. It selected **5** (13 in the module, 8 deselected):

```
test_a_receptionist_is_refused_and_the_refusal_is_one_row      <- asserts capability
test_a_duplicate_code_in_the_same_branch_is_refused            <- refusal only
test_a_scope_target_from_another_tenant_is_refused_with_422    <- refusal only
test_a_doctor_not_posted_to_the_branch_is_refused              <- refusal only
test_a_cross_tenant_patch_is_a_404_and_a_recorded_denial       <- asserts capability
```

The control was halted at that gate, `displays.py` restored immediately and verified byte-exact, and the owner was asked.
The owner approved the explicit two-node-ID selector, which was verified to collect exactly 2 **before** mutating.

| Step | Action | Observation |
|---|---|---|
| 1 | Pre-mutation SHA-256 of `displays.py` | `E0B8FC89D2BA02519028F1CCC6176C4C56AA42833FF8F48F7D9E5C0D0E1D6C72` |
| 2 | Byte copy to `E:\Temp\displays_before_1127.py` | 22,671 B |
| 3 | Mutation: delete line 149 `"capability": DISPLAY_MANAGE,` | exactly 1 candidate line; `numstat 0/1`; hash `D162E741E221DFFF599DD0145CC1F01C9990A6521DC0D6C4D2DED2CAED4956DC` |
| 4 | Guard on `amsdp_t10_b_1127` | `TARGET VERIFIED` |
| 5 | Run the two node IDs | **2 failed** in 3.53 s — the control fails as designed |
| 6 | Restore from the byte copy | hash **identical** to step 1; `numstat` empty; porcelain empty |
| 7 | Run the two node IDs again | **2 passed** in 3.20 s |

The capability assertion therefore has a working negative control: remove the field, both tests go red; restore it, both
go green, with no residue in the tree. **MP‑46 remains TESTED** — Run B proves the control works; it adds no browser or
UI observation and promotes nothing.

---

## 6. Evidence inventory (retained)

| Artefact | Size |
|---|---|
| `E:\Temp\amsdp_t10_runA_1127.txt` (Run A, full) | 25,833 B |
| `E:\Temp\amsdp_t10_runA_err_1127.txt` (empty) | 0 B |
| `E:\Temp\amsdp_t10_a_alembic_1127.txt` | 6,294 B |
| `E:\Temp\amsdp_t10_b_alembic_1127.txt` | 6,294 B |
| `E:\Temp\amsdp_t10_diag_queue_1127.txt` (isolated-module diagnostic) | 4,332 B |
| `E:\Temp\amsdp_t10_runB_mutated_1127.txt` | 3,794 B |
| `E:\Temp\amsdp_t10_runB_restored_1127.txt` | 2,684 B |
| `E:\Temp\displays_before_1127.py` (restore source) | 22,671 B |
| `E:\Temp\amsdp_target_guard.py` / `amsdp_create_db.py` / `amsdp_hunkstage.py` | 1,451 / 631 / 4,687 B |

---

## 7. OA-8 / B-2 — not executed, and why

**Blocked by the environment before any preflight could pass.** On this Windows host:

| Check | Result |
|---|---|
| `Get-Command docker` | **not found on PATH** |
| `C:\Program Files\Docker\Docker\resources\bin\docker.exe` | absent |
| `C:\ProgramData\DockerDesktop\cli-bin\docker.exe` | absent |
| `podman` | absent |
| `wsl` | present — out of scope; Ubuntu/O‑1 excluded by the authorisation |
| ports 3100 / 5433 / 8116 | free |
| `.env` at repository root | absent |

There is no container runtime on this host, so the `amsdp_demo` overlay cannot be started and no browser verification is
possible here. **No compose command was attempted, no image pulled, no container started or stopped, no browser opened,
no O‑1 contact.** The task is reported blocked rather than approximated; the choice belongs to the owner (§9).

Note also: even with a runtime, the audio-dependent MP‑04 checks require human confirmation, which no agent can supply.

---

## 8. Deviations, exceptions and open items

| Id | Item | Handling |
|---|---|---|
| D‑1 | Run B's approved selector selected 5 tests, not 2 | Stopped at the gate, source restored byte-exact, owner asked, explicit two-node selector approved and used |
| D‑2 | Diagnostics beyond the plan: one isolated module run on DB A, four read-only DB probes | Declared here. The isolated run wrote test data only to disposable DB A; every probe was `SELECT`-only |
| D‑3 | `msg_a5` inaccuracy in the manifest | Corrected **before** committing; no commit carries it |
| D‑4 | The 55432 cluster also hosts a database named `amsdp` | Recorded; the guard forbids the name; it was never contacted |
| O‑1 | **F‑03**: `doctor_branches` links (and chambers) not seeded by the affected fixtures | Remediation not started — needs a work package and authorisation |
| O‑2 | OA‑8/B‑2 blocked: no container runtime on this host | Owner guidance required (§9) |
| O‑3 | This report, index Revision 62 and register §22 are **uncommitted** | Only the five authorised commits exist |

---

## 9. Decisions requested

1. **F‑03 remediation** — authorise a work package that adds the missing `doctor_branches`/chamber seeding to the affected
   fixtures (`test_queue.py`, `test_dqds.py`, `test_multidisplay.py` and the three single-failure modules), then re-runs
   Run A on a fresh disposable database. Until then T‑10 cannot reach execution-level TESTED.
2. **OA‑8/B‑2** — either (a) designate a host that has a container runtime, (b) authorise installing Docker Desktop here as
   a separate, explicitly-scoped change, or (c) accept API-level verification only and record the browser, visual and audio
   checks as human-required.
3. **Disposition of this report** — written but uncommitted; committing it needs its own authorisation.

---

## 10. Status ledger — deliberately unchanged

| Item | Status | Evidence position |
|---|---|---|
| MP‑04 | **PARTIAL** | Demo-stack browser verification not performed (§7) |
| MP‑46 | **TESTED** | Run B proves the negative control; no browser verification |
| Display band | **TESTED** | Run A shows board-level failures on a pristine schema (F‑03) |
| T‑10 | **IMPLEMENTED** (collection-level only) | Run A executed and **not green** (§4) |
| D‑3 | **CLOSED** (defect) | Unchanged |
| MP‑33 | **BLOCKED on OA‑1** | OA‑1 is now committed; the unblock is the owner's call, not the agent's |
| F‑03 | **NEW, OPEN** | Evidence in §4.2 |

No status was promoted. No claim here rests on an unrun test.

---

## 11. Governance and Skill Compliance

**Applicable governance** (routing per `.clinerules` §4):

| Domain | Documents applied |
|---|---|
| Commit / repository operations | `.clinerules` §3 and §9 (no destructive git; verify before staging), manifest §5, §6, §12 |
| Database / migrations | `AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` §3–§10 (guard-first, per-database identity, no drop) |
| Verification and evidence | `.clinerules` §7 (IMPLEMENTED / TESTED / VERIFIED / ACCEPTED), §6 (this section) |
| Documentation placement | `.clinerules` §11 (this file's location), §12 (index revision below) |
| Deployment / containers | `AMSDP_OA8_B2_Local_Stack_Verification_Plan_V1.0.md` §2–§4 (preflight before any container action) |

**Skills:** none installed in this workspace (`.clinerules` §5). No skill was used, claimed or implied; governance
documents were used instead, exactly as §5 directs.

**Verification performed:** five per-commit `numstat` gates; a throwaway-index dry run before real staging; SHA‑256 hash
equality across the Run B mutation/restore cycle; a pre-commit assertion that `.clinerules` was not staged; guard-before-
every-run on both T‑10 databases; a post-run read-only database probe.

**Evidence standard reached:**

- OA‑1 = **TESTED** — five commits exist, every gate's output is retained, and the recorded hashes match the branch.
- Run A = **TESTED and failing** — a measured result, not a defect claim and not a promotion.
- Run B = **TESTED** — the negative control is proven in both directions.
- OA‑8/B‑2 = **not executed**.

**Non-claims.** No push. No remote operation. No status promotion. No claim that the suite is green. No claim that
`amsdp_verify_1129`, the developer `amsdp` database, Ubuntu or O‑1 were contacted — none was. No claim that any skill was
used. No claim that the T‑10 databases were dropped — both are retained, as instructed.

<!-- End of report. Written 2026-11-28 into docs/implementation/ per .clinerules §11. Uncommitted by design: only the five
     OA-1 commits are authorised. Index Revision 62 and execution register §22 record it. -->







