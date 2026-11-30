# AMSDP — T-10 Whole-Suite Re-execution Plan

**Version:** 1.0 · **Date:** 2026-11-28 · **Author:** engineering agent (Cline)
**State:** **PREPARED — NOT AUTHORISED, NOT RUN.** No database was created, dropped or reset to write this.

---

## 1. Purpose and preconditions

Re-run the 1,071-test backend suite against a disposable database to earn **T-10 execution-level TESTED**,
after the F-03 fixture defect is corrected.

| # | Precondition | Status today |
|---|---|---|
| P-1 | F-03 remediation decided and applied (D-6, `docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md` §9) | **NOT MET** — awaiting the scope amendment |
| P-2 | The six affected modules green in isolation **after** the correction | not applicable until P-1 |
| P-3 | Diff inspected and reported before this run | plan §5 |
| P-4 | Target database authorised and verified | plan §3 |
| P-5 | Run A log preserved unchanged | **MET** — `18F28BEA…5A5E`, 25,833 B |

This plan is written now because execution must not begin before P-1 and P-2.

---

## 2. What "success" would and would not mean

**Would:** the suite completes with `0 failed, 0 errors` on a database that no other run has used, inside the
time bound, with collection purity intact — the evidence T-10 needs at execution level.

**Would not:** it would not promote MP-04 (still PARTIAL — needs a browser), MP-46 (TESTED), the display band
(TESTED), or D-3 (CLOSED). It would not close F-03b. It would not unblock MP-33, which needs a push and an
observable CI run.

---

## 3. Database suitability — can an existing authorised database support the run?

Both T-10 databases exist, are migrated to head `e1b7c4a9d236`, and are the only two the OA-3 permission
covers. Neither was dropped, reset or re-migrated while preparing this plan.

| Candidate | History | Deterministic on reuse? | Verdict |
|---|---|---|---|
| `amsdp_t10_a_1127` | Whole suite (Run A, 37 failed) + today's four module re-runs | **No** — holds Run A residue (queue entries, audit denial rows, fixture organisations) | **Not recommended** |
| `amsdp_t10_b_1127` | Run B only: two node IDs, three invocations, plus a denial audit row | **Largely** — never ran the suite; the residue is a handful of `test_display_admin.py` fixture rows and one append-only audit event | **Recommended, with a residue probe** |

**Recommendation: `amsdp_t10_b_1127`,** subject to the pre-run probe in §4. The residual risk is honest and
narrow: an append-only audit row left by Run B could interact with an audit-count assertion in the suite. The
probe in §4 measures it before the run, and it is recorded either way.

**No destructive reset is proposed.** If the owner prefers a guaranteed-pristine target, that needs a **third
database**, which the earlier permission does not cover: the request would name it (`amsdp_t10_c_1128`), create
it empty via `E:\Temp\amsdp_create_db.py` (which refuses if it exists), migrate it separately, and retain it.
**That request has deliberately not been made.**

---

## 4. Gates, in order (stop at the first failure)

1. **Target guard** — `python E:\Temp\amsdp_target_guard.py amsdp_t10_b_1127`; it refuses unless
   `AMSDP_DATABASE_URL` names that database on port 55432, prints the catalogue, and fails before pytest
   starts. The fallback DSN (`5433/amsdp`) must never be reachable from the run.
2. **Residue probe (read-only)** — row counts for the organisations the suite seeds, `queue_entries`,
   `audit_events`, `staff_users`, `doctor_branches`; captured before the run for comparison after it.
3. **Collection purity** — `python -m pytest --collect-only -q` → `1,071` collected, 0 errors, no connection
   attempt.
4. **Ports** — 55432 reachable; nothing else listening that the suite would dial.
5. **Clock window (recommended)** — run between **18:00 and 24:00 UTC**. That is the window in which the
   F-03 defect fired; executing there means an unfixed day-basis bug cannot hide behind a coincident date.

---

## 5. Diff review before execution

The correction must be inspected as a diff before the suite runs, and its shape reported:

- only the six test modules named in §6 of the investigation, plus an AST guard;
- no product code, no assertion text, no marker, no test deleted;
- `git diff --stat` and the full diff quoted in the run report;
- `git status` showing no stray edits outside that set.

---

## 6. The command (identical to Run A's, so the two are comparable)

From `backend/`, with the guard already passed:

```
..\.venv\Scripts\python.exe -m pytest -q --tb=short *>&1 | Tee-Object -FilePath E:\Temp\amsdp_t10_runC_1128.txt
```

- Suite size expected: **1,071**.
- Time bound: **hard stop at 20 minutes**. Run A took 1,183.72 s on the disposable database; the retained
  third-window dev-DB log took 548.80 s. A run that exceeds 20 minutes is recorded as exceeded, not extended.
- Nothing is piped through a filter that could drop lines: the log is the whole stdout/stderr.

**Run C, not a replacement for Run A.** The Run A log stays exactly as it is; Run C is a new observation.

---

## 7. Stop conditions (each is recorded, none is patched in-session)

| Condition | Action |
|---|---|
| Guard refuses | stop before pytest; record the refusal |
| Collection errors or ≠ 1,071 collected | stop; record — it contradicts E-4 |
| Any test writes at import | stop; that is a T-10 regression |
| Failures | finish the run, capture ids and tracebacks, **do not** patch a test or product code to go green |
| Time bound exceeded | record honestly, let the run finish or kill it as stated, report either way |

Fixing anything found is a **separate authorised work package**, not part of this run.

---

## 8. Evidence to capture

| Artefact | Location |
|---|---|
| Whole-tree log | `E:\Temp\amsdp_t10_runC_1128.txt` + SHA-256 and size |
| Guard output (catalogue proof) | pasted into the run report |
| Pre-run and post-run residue probes | `E:\Temp\amsdp_runC_probe_1128.py` (read-only) |
| Collection check | `--collect-only -q` output |
| Guard, hash and restore of anything touched | n/a — nothing may be touched |

---

## 9. Status rules after the run

| Package | Rule |
|---|---|
| **T-10** | execution-level **TESTED** only if `0 failed, 0 errors`, purity held and the bound was met; otherwise stays IMPLEMENTED / collection-level TESTED |
| **F-03 / F-03a** | CLOSED only when the correction is applied *and* Run C is green in the non-coincident window |
| **F-03b** | remains open as an observation, regardless of Run C |
| **MP-04** | PARTIAL, unchanged — a browser is required |
| **MP-46**, display band, D-3 | unchanged |
| **MP-33** | unchanged; needs push authorisation and an observable CI run |

---

## 10. What this plan does not authorise

No database creation, drop or destructive reset; no reuse of `amsdp` or `amsdp_verify_1129`; no push; no
deploy; no container start; no browser claim; no change to any status before the evidence exists.

---

## 11. Governance and Skill Compliance

Governance: `.clinerules` §3 (never trust a request; fail closed), §6, §7 (evidence standard), §9 (execution
boundaries), §11/§12; `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` (whose command,
guard and stop conditions the runner reproduces — this plan changes only the target and the clock-window
requirement); the register's T-10 and MP-33 rows. **Skills: none installed** — none used, none claimed.

<!-- End of plan -->

