# AMSDP — F-03 Fixture Day-Basis Investigation

**Version:** 1.0 · **Date:** 2026-11-28 · **Author:** engineering agent (Cline)
**Status of the finding:** **CONFIRMED FIXTURE DEFECT** (F-03a) · **F-03b reclassified as non-causal**
**Run A remains NOT GREEN.** This document does not re-label it, and does not re-run it into a pass.

---

## 1. What was authorised, and what this document answers

The Product Owner (2026-11-28) authorised **limited-scope F-03 remediation**: correct the affected test
fixtures so that they seed the required `doctor_branches` relationships; follow existing fixture patterns;
preserve every branch-scoped and cross-tenant assertion; weaken, skip or delete nothing; change no product
code unless a separate defect is demonstrated; run the affected module independently first; report exact
results and inspect the diff before any whole-suite execution.

Instruction 4 of the same answer required this investigation to distinguish:

- the **confirmed fixture defect**;
- the **affected test modules**;
- the **independently reproduced failures**;
- the **tests not yet investigated**;
- any **additional failures** discovered after remediation.

The investigation produced a result that changes the remediation's mechanism, so this document stops at
the evidence and at a **scope-amendment request** (§9). No fixture was edited in this pass.

---

## 2. Method — one variable, one database, one code tree

Three candidate explanations existed for the 37 Run A failures:

| # | Candidate | How it was tested |
|---|---|---|
| 1 | Missing `doctor_branches` links (the F-03 hypothesis recorded in the OA-1 report) | Row-level probe + source read of the failing query's predicates |
| 2 | Test data left behind by earlier runs masking/altering behaviour | Row probe of the same database before the re-run |
| 3 | The **calendar window** in which Run A executed | Re-run of the same modules, same database, same code, only wall-clock changed |

The control is deliberately narrow: database `amsdp_t10_a_1127`, the tree at `32ae59a`, unchanged test
files, unchanged product code. The only difference between the failing observation (2026-11-27, ~21:31–21:51
UTC) and the passing observation (2026-11-28, 05:15–05:20 UTC) is **the host clock**.

Every run below was preceded by `E:\Temp\amsdp_target_guard.py amsdp_t10_a_1127`, which refuses unless
`AMSDP_DATABASE_URL` resolves to the disposable cluster (port 55432) and to that exact database, and which
lists the catalogue. `amsdp` and `amsdp_verify_1129` were never contacted. Nothing was created, dropped or
reset.

---

## 3. Results — the 37 failures are exactly the six modules re-run here

| Module | Run A (2026-11-27) | Independent re-run (2026-11-28) | Log |
|---|---|---|---|
| `tests/test_dqds.py` | 8 failed | **26 passed** in 2.42 s | `amsdp_f03_dqds_1128.txt` |
| `queuing/tests/test_queue.py` | 14 failed | **94 passed** in 12.02 s | `amsdp_f03_queue_1128.txt` |
| `tests/test_multidisplay.py` | 12 failed | **34 passed** in 3.91 s | `amsdp_f03_mdisp_1128.txt` |
| `tests/test_facility_doctor.py` + `tests/test_sequence3.py` + `tests/test_sequence4.py` | 3 failed | **82 passed** in 30.41 s | `amsdp_f03_misc_1128.txt` |
| **Total** | **37 failed** | **236 passed, 0 failed** | — |

The failure counts add up to the whole Run A failure set exactly (8 + 14 + 12 + 3 = 37). No failing test
lies outside these four invocations, and every one of them is green in the re-run.

---

## 4. Confirmed defect (F-03a): fixtures derive "today" from the host clock

The queue board computes the operational day from the **facility** zone, per Business Rules §8:

- `backend/queuing/display.py:403` — `today = operational_today(session, org.id)`
- then `display.py:413–422` filters `QueueEntry.date == today`
- `backend/common/timeutil.py:26` — `DEFAULT_TZ = "Asia/Dhaka"`; the zone is
  `organizations.timezone`, then `AMSDP_FACILITY_TZ`, then `DEFAULT_TZ`.

The fixtures compute it from the **host** clock:

- `backend/tests/test_dqds.py:73` — `TODAY = date.today()`, written into every row at `:81`
- `backend/tests/test_multidisplay.py:50` — `TODAY = date.today()`
- `backend/queuing/tests/test_queue.py` — `appointment_date=date.today()` and queue-list queries keyed on
  `date={date.today().isoformat()}`

**This host is `GMT Standard Time` (UTC+0)**, so the two agree for most of the day and disagree for the six
hours after 18:00 UTC. Run A sat inside that window: the failing payload carries
`"updated_at": "2026-11-27T21:50:43.971005+00:00"`, i.e. **2026-11-28 03:50 in Dhaka**.

| Clock | Value during Run A |
|---|---|
| Host `date.today()` (what the fixtures wrote) | `2026-11-27` |
| `operational_today(...)` (what the board queried) | `2026-11-28` |

A one-day mismatch on an equality predicate produces exactly the observed signature: an empty `doctors`
array, `assert 0 == 2`, `IndexError` on the first element, and the *inverted* result in
`test_dqds_timezone_today_only` (an entry the test believed was "yesterday" landed on the queried day —
the direction of the error flips because both sides moved one day).

**Corroboration inside a single run:** after the isolated queue run at ~21:5x UTC the database holds one
`queue_entries` row for `m5-org` dated **2026-11-28**, written by the queue service (which uses
`operational_today`) while the fixture's appointment row is dated 2026-11-27 (which uses `date.today()`).
So the two clocks disagree *within the same test*, not merely between runs.

**Consequence for the dev database.** This is a **clock-window** defect, not a data-pollution defect. The
earlier green whole-suite runs happened when host and facility dates coincided; they did not "supply the
missing rows by accident" as the OA-1 report inferred. The dev database never had a relevant advantage.

---

## 5. F-03b — the `doctor_branches` observation, reclassified as non-causal

The original hypothesis (OA-1 report §4.2) was that the fixtures omit a `doctor_branches` link and the
branch-scoped display query therefore finds nothing. **That is contradicted by the evidence:**

1. **The failing query has no `doctor_branches` join.** The historic board joins `queue_entries` → `doctors`
   only (`display.py:413–422`). `doctor_branches` feeds the *configured* display's room label
   (`display.py:481`, `_room_labels`) and the walk-in chamber, not doctor selection.
2. **`test_multidisplay.py` already seeds three links** (`mdisp-db-a/b/c`, `:130–135`) and still failed 12/12.
3. **Decisive control:** `doctor_branches` rows for `dqds-doc-1`, `dqds-doc-2` and `m5-doc` are **still
   absent** after the 120 green tests in those two modules (re-probed after the runs: `[]`). The tests pass
   without the links.

Therefore: seeding `doctor_branches` into `test_dqds.py` and `test_queue.py` would be **inert fixture data
that fixes nothing**, and it would make the F-03 record claim a remedy that was never verified. It is
reclassified as **F-03b: observed gap, no demonstrated defect, no product defect, no remediation proposed**
(unless the Product Owner wants fixture realism as a separate, non-blocking work package).

`test_facility_doctor.py::test_walk_in_takes_todays_chamber_and_degrades_without_one` failed in Run A with
`422 "reason required: this arrival is outside the doctor's published session"` — a session/time comparison,
consistent with the same day-basis mechanism; it passes in the re-run.

---

## 6. Affected test modules (confirmed)

| File | Host-clock day derivation | Run A failures |
|---|---|---|
| `backend/tests/test_dqds.py` | `TODAY = date.today()` (`:73`), written at `:81` | 8 |
| `backend/queuing/tests/test_queue.py` | `appointment_date=date.today()`, `date={date.today()...}` | 14 |
| `backend/tests/test_multidisplay.py` | `TODAY = date.today()` (`:50`) | 12 |
| `backend/tests/test_sequence3.py` | date-dependent reminder assertion | 1 |
| `backend/tests/test_sequence4.py` | shared-counter allocation | 1 |
| `backend/tests/test_facility_doctor.py` | walk-in chamber vs published session | 1 |

---

## 7. Attribution limits — what is *not* claimed

- **Module-level attribution, not per-test.** Each of the 37 tests sits inside the four green invocations, but
  the mapping from a specific assertion to the clock was reasoned from the DQDS family and spot-checked via
  the inverted timezone result; it was not instrumented test by test.
- **The other 1034 passing tests were not re-run** in this investigation. Their state is exactly as Run A
  left it.
- **Cross-module ordering is not covered.** Module-isolated runs cannot reveal an inter-module dependency;
  only a whole-suite run can, which is why one is still required
  (`docs/testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md`).
- **No additional failures** were discovered after remediation, because no remediation was applied.
- **No test was skipped, weakened or removed**, and **no product code was changed** in this pass.

---

## 8. Run A is preserved and is still a failed run

| Item | Value |
|---|---|
| Log | `E:\Temp\amsdp_t10_runA_1127.txt` |
| Size / SHA-256 | **25,833 B** · `18F28BEA05F00A2C617B30A48A0DFF77E3C84EE13E062CE68F824A1051FE5A5E` |
| Result as recorded | **37 failed, 1034 passed in 1183.72 s (19:43)** |
| Treatment | unmodified; not re-labelled; not superseded by the re-runs |

The re-runs are **separate observations**, recorded as such in §3. A green module run at a different clock
does not convert Run A into a pass; it explains it. Consequently T-10 stays **IMPLEMENTED + collection-level
TESTED**, with execution-level TESTED withheld.

---

## 9. Proposed remediation (NOT applied) and the scope-amendment request

The approved mechanism would not work (§5). The remediation the evidence supports is a **fixture-only
change to the day basis**, and it is deliberately *narrower* than what was authorised — no product code, no
assertion touched:

1. In each of the six modules, derive the operational day the way the service does:
   `operational_today(session, ORG)` instead of `date.today()`.
2. Compute it **lazily**, inside the row-creating helpers — never at import time, because T-10's guard points
   pytest at an unreachable DSN and an import-time read would break collection purity.
3. Add an **AST regression guard** in the manner of
   `backend/patient/tests/test_patient_facility_day.py::test_the_module_no_longer_reads_the_local_clock`
   (the precedent set when Q-1/MP-44 fixed this same class of defect in product code), so `date.today()`
   cannot creep back into these fixtures.
4. Keep every assertion, marker and module boundary exactly as it is.

**Decision requested (D-6):** amend the F-03 remediation scope to the four steps above, and **drop**
`doctor_branches` seeding from that scope, since §5 shows it is not required by any failing path and is
already present where it is required.

Until that decision arrives nothing is edited: applying the authorised `doctor_branches` change would be a
remedy that cannot be verified, and widening the scope without asking would breach a limited-scope
authorisation.

---

## 10. Evidence inventory (all outside the repository)

| Artefact | Size | SHA-256 (first 16) |
|---|---|---|
| `E:\Temp\amsdp_t10_runA_1127.txt` (Run A, preserved) | 25,833 B | `18F28BEA05F00A2C` |
| `E:\Temp\amsdp_f03_dqds_1128.txt` | 2,686 B | `006B7F4591C75991` |
| `E:\Temp\amsdp_f03_queue_1128.txt` | 2,872 B | `90D4221A01A2606E` |
| `E:\Temp\amsdp_f03_mdisp_1128.txt` | 2,686 B | `EA88FB388F93723B` |
| `E:\Temp\amsdp_f03_misc_1128.txt` | 5,068 B | `8F035A6526EABDC7` |
| `E:\Temp\amsdp_f03_probe.py` (read-only probe) | — | source retained |

Database state: `amsdp_t10_a_1127` and `amsdp_t10_b_1127` both retained, both at head `e1b7c4a9d236`.
Nothing was created, dropped, or destructively reset under the OA-3 permission, which covers those two
databases only.

---

## 11. Governance and Skill Compliance

**Applicable governance documents.** `.clinerules` §1 (precedence), §2 (routing), §3 (non-negotiables), §4
(domain routing: QA / backend / database rows), §6 (compliance reporting), §7 (evidence standard), §9
(execution boundaries), §11 (document placement), §12 (reading and retrieval);
`docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/product/AMSDP_Business_Rules_V1.0.md` §8 (facility-local
operational day); the OA-1 execution report; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.

**Skills.** **None installed** — verified: no `.clinerules/skills/`, no `.claude/skills/`, no repository
`skills/` directory. Governance documents were used instead and no skill is claimed.

**Instructions followed.** Read the index and routing table before acting; established the true cause before
editing; ran the affected modules independently; preserved the Run A log byte-for-byte; wrote no product
code; changed no test; appended to the register and index rather than rewriting history; left `amsdp` and
`amsdp_verify_1129` untouched; created no database.

**Evidence status.** The defect is **VERIFIED** by a second, independent artefact: the same modules green on
the same database at a different clock, with the row-level probe confirming the links are still absent. The
remediation is **PROPOSED, not implemented**. T-10 remains **not TESTED at execution level**.

**Deviations and open items.** D-6 (scope amendment, §9). The `doctor_branches` remedy in the OA-1 report is
superseded by §5 here; the superseded text there is annotated in place rather than rewritten. OA-8/B-2
remains blocked — see `docs/deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md`.

<!-- End of report -->



