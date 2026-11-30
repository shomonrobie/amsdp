# AMSDP — Wave 2 Verification and W3.4/MP-11 Token Numbering: Implementation Report V1.0

> **Task ID:** `AMSDP-WAVE2-W3.4-MP11-2026-11-28`
> **Date:** 28 November 2026 · **Branch:** `hackathon-mvp` · **Baseline HEAD:** `32ae59a`
> **Programme:** **W2.1**, **W2.2** (schedule management, appointment lifecycle) and **W3.4 / MP-11**
> (configurable token numbering — findings **F-W1-01**, **F-W1-03**).
> **Report location:** `docs/implementation/` (`.clinerules` §11). Design record:
> `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md`.
> **Status:** Wave 2 verified where the code is verifiable without PostgreSQL, and the new tests are **TESTED**;
> MP-11's numbering surface is **IMPLEMENTED + TESTED**, with continuous mode, room scope, the settings screen and
> the UNIQUE constraint **designed and not implemented**, each for a stated reason.
> **Nothing is VERIFIED. PostgreSQL remains BLOCKED** (§6).

---

## 1. What this window did

| Item | Deliverable | State |
|---|---|---|
| W2.1 — evening shift across date boundaries and operational-day rules | `backend/tests/test_wave2_scheduling_window.py` — 24 database-free tests over `common.slots`, `common.timeutil` and the 90-day plan | TESTED |
| W2.2 — capacity released only by the approved rule | `backend/tests/test_wave2_seat_allocation.py` — 7 SQLite-scratch tests over `common.capacity` | TESTED |
| W2.2 — lifecycle coherence | terminal states, reachability, no backwards transitions (same module) | TESTED |
| W3.4 / MP-11 — **F-W1-01** | configurable prefix: `resolve_numbering`, `numbering_prefix`, `prefix_collisions`, `token_for(prefix=, serial_width=)` | IMPLEMENTED + TESTED |
| W3.4 / MP-11 — **F-W1-03** | `duplicate_tokens()` pre-check + a documented migration plan | PRE-CHECK IMPLEMENTED + TESTED; migration planned |
| MP-11 continuous mode / room scope / settings screen / UNIQUE index | design only, with reasons | NOT IMPLEMENTED (by design) |

**No existing token changes.** `token_for(doctor_id, serial)` is byte-identical; every new parameter is optional.
The deployed demo seed (F-W1-02) was not touched, and the atomic allocator's SQL was not edited.

---

## 2. Files

| File | Lines | Bytes | Change |
|---|---:|---:|---|
| `backend/common/queue_tokens.py` | 259 | 12 334 | **+157 lines.** `NUMBERING_MODES`, `NUMBERING_SCOPES`, `TOKEN_NUMBERING_DEFAULTS`, `NumberingError`, `_clean_prefix`, `resolve_numbering`, `numbering_prefix`, `prefix_collisions`, `prefix_for`, `token_for(..., prefix, serial_width)`, `allocate_daily_token(..., numbering=)`, `duplicate_tokens`. The `INSERT … ON CONFLICT … RETURNING` statement is unchanged. |
| `backend/tests/test_wave2_scheduling_window.py` | 255 | 11 792 | **New.** 24 tests: slot arithmetic for 15/20/30/45/60-minute evenings, folding, closing-time refusal, weekday filter, the midnight-end limitation (**F-W2-01**), malformed templates, UTC-vs-local date boundary, the plan's evening spread, and the appointment lifecycle. |
| `backend/tests/test_wave2_seat_allocation.py` | 137 | 5 496 | **New.** 7 tests: lowest-first seats, full-slot refusal, release → re-sale, savepoint does not poison the transaction, per-(doctor, day, slot) numbering, stored window, zero-capacity behaviour. |
| `backend/tests/test_token_numbering.py` | 267 | 11 738 | **New.** 20 tests: legacy format, the 14-doctor collision, per-doctor prefixes, organization-wide prefix insufficiency, normalisation/limits, every malformed configuration, `continuous`/`room` refusals, allocator pass-through, duplicate pre-check (clean / planted / per-doctor scope). |
| `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md` | 170 | 10 550 | **New.** The MP-11 design: rules, current facts, decisions D1–D8, what is implemented, four open questions for the owner. |

No migration, no frontend file, no schema change, no service restart, no deploy, no commit, no push.

---

## 3. Wave 2 — what is verified here, and what is not

### W2.1 Schedule management

| Checklist item | Where it is answered | State |
|---|---|---|
| *Inspect current schedule APIs and screens; reuse rather than duplicate* | `scheduling/main.py`, `scheduling/sessions.py`, `scheduling/blocks.py`, `common/slots.py`; the schedule screen already exists (MP-16/MP-18 work). Nothing was re-implemented | read |
| *Multiple doctors, distinct weekly schedules and shift patterns* | the 90-day plan: 14 doctors, 48 weekday sessions across morning/afternoon/evening, two doctors working two branches with different shifts | TESTED (plan) |
| *7:00 PM–11:00 PM shifts across date boundaries and operational-day rules* | the new module — the window publishes slots ending exactly at 23:00 for every duration; a booking at 23:00 is outside; the shift recurs across ≥60 distinct days spanning the anchor; local-vs-UTC date rollover is demonstrated for a western facility and the planner's UTC conversion is checked | **TESTED (new)** |
| *Branch, room, department and doctor scope enforced* | `schedule_blocks`, the scheduling service tests, and `test_role_coverage.py`'s branch/doctor scope assertions (previous package) | TESTED (DB-free part); DB suites unrun |
| *Schedule changes must not silently rewrite existing appointments* | MP-18's `schedule.templates_changed` audit plus its AST guard (`test_schedule_audit_coverage.py`) | TESTED in an earlier window; not re-run here |
| *UI affordances only where a gap exists* | no gap found within this window's scope; no frontend change made | n/a |
| *Tests for overlapping schedules, time zones, operational-day boundaries, disabled doctors, branch isolation* | time zones and operational-day boundaries are covered by the new module; overlapping-session refusal by `_validate_schedule_tree`; disabled doctors and branch isolation are service-level and need PostgreSQL | partial — recorded |

### W2.2 Appointment lifecycle

| Checklist item | Where it is answered | State |
|---|---|---|
| *Registration and booking for each supported role* | the role matrix + `test_role_coverage.py` (who may create what) | TESTED (authorization) |
| *Confirmation, rescheduling, cancellation paths* | `appointment.main.VALID_TRANSITIONS` — now asserted: every state is reachable from `BOOKED`, terminals have no exits, nothing moves back to `BOOKED`, cancellation is refused after completion | **TESTED (new)** |
| *Cancellation status and timestamps recorded accurately* | `status_history` is written by the service; the plan asserts the recorded history path for every generated status | TESTED (plan) |
| *Cancelled appointments release capacity only by the approved rule* | `common.capacity`: a seat is claimed once and released only by `release_seat`; the new tests prove a released seat is the only one that becomes re-sellable, and that a losing claim does not poison the transaction | **TESTED (new, SQLite)** |
| *Synthetic cancellation rate 20–30 % without changing policy* | plan validator: an exact 25.00 % per organisation-day quota | TESTED |
| *History and patient-facing status consistent* | the tracking-token flow (Wave 3); not in this window's scope | open |

### W2.3 Patient appointment access

Not worked in this window. The patient path is the tracking-token flow, which belongs with **W3.3** (QR workflow).
Its rate limiting, revocation and cross-tenant refusal are already implemented
(`common/tracking_tokens`, `common/rate_limit`, `appointment/tracking.py`) and are covered by the database-backed
suites that cannot run here. Recorded as open — not claimed.

---

## 4. Test evidence (exact)

```
..\.venv\Scripts\python.exe -m pytest \
  tests/test_synthetic_scenario_plan.py tests/test_synthetic_scenario_writer.py \
  tests/test_role_coverage.py tests/test_wave2_scheduling_window.py \
  tests/test_wave2_seat_allocation.py tests/test_token_numbering.py \
  tests/test_collection_purity.py -q -p no:cacheprovider -W ignore::DeprecationWarning
```

```
170 passed in 32.73s
```

*Re-run later in the same window, unchanged tree: **`170 passed in 36.12s`** — the count is stable, the wall clock
is not (these modules hash, write and validate synthetic data).*

| Module | Tests | Needs |
|---|---:|---|
| `test_synthetic_scenario_plan.py` | 49 | nothing |
| `test_synthetic_scenario_writer.py` | 23 | SQLite scratch |
| `test_role_coverage.py` | 45 | nothing |
| `test_wave2_scheduling_window.py` | **24** | nothing |
| `test_wave2_seat_allocation.py` | **7** | SQLite scratch |
| `test_token_numbering.py` | **20** | nothing / SQLite scratch |
| `test_collection_purity.py` | 2 | nothing (subprocess guard) |

51 new tests in this window (24 + 7 + 20). The previous package's 119 are unchanged and still green, so nothing in
this window regressed the generator, the accounts or the role matrix — the allocator is used by all three.

### 4.1 Three wrong expectations found by the new tests (and corrected in the tests, not the product)

1. A 45-minute slot in a 19:00–23:00 window ends at **22:45–23:00**, not 22:30 — the arithmetic was right, my
   assertion was not.
2. `duration: 0` in a template means **unset**, so it falls back to 15 minutes (`0 or DEFAULT`); only a *negative*
   capacity is refused. The product behaviour is defensible and is now pinned with an explicit test rather than
   quietly assumed.
3. `VALID_TRANSITIONS` returns **empty lists** for terminal states, not empty tuples — `transitions.get(state, ())`
   compared unequal. Fixed to a falsy check.

### 4.2 One product limitation pinned as a finding, not "fixed"

**F-W2-01** — a published window that ends at `00:00` is unusable (`normalise_template` requires `end > start`,
and `to_minutes("00:00")` is 0). No approved rule needs a midnight-ending window: BR §31's evening shift is
19:00–23:00. Treating `00:00` as 1440 would make every comparison ambiguous between an opening and a closing time,
so the behaviour is recorded and pinned by a test with its reason, rather than changed on a database this host
cannot test.

---

## 5. MP-11 / W3.4 — summary (full design in `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md`)

* **F-W1-01 is now addressable without changing a single issued token.** The prefix became configuration
  (`prefix`, per-doctor `doctor_prefixes`), validated by `resolve_numbering`, with `prefix_collisions` as the
  detector a settings screen must call before saving. A per-doctor map removes the collision; an
  organization-wide prefix deliberately cannot, and the design says why.
* **F-W1-03 now has its required pre-check.** `duplicate_tokens(session)` reports every `(doctor, date, token)`
  held by more than one entry. The UNIQUE index itself is **not** added: MP-11 requires the pre-check to be empty
  first, and an unverified migration on this host would be worse than a documented plan.
* **The canonical allocator is unchanged.** One function still produces every serial, from `queue_sequences`, in
  the caller's transaction. No second allocator exists and no `COUNT(*)` was introduced.
* **Not implemented, by design, and refused by name:** continuous mode (needs a migration), room scope (deferred
  by DQD-002 / D-08), the settings endpoint/screen, and the UNIQUE index.

---

## 6. PostgreSQL — still **BLOCKED**, and still not worked around

The same four probes as the previous package were not re-run to a different conclusion, because nothing on this
host changed: `5432`, `5433` and `5434` are closed; `55432` accepts TCP and never completes the PostgreSQL
handshake; there is no Docker CLI. Therefore:

* `common.capacity`'s seat allocation is TESTED on **SQLite**, where the UNIQUE constraint is enforced by the same
  dialect-independent DDL — but a genuine two-connection race needs a server, and that remains unproven;
* MP-11's UNIQUE-index migration stays **planned**, not written;
* no row of any dataset is **VERIFIED**, and the Ubuntu demo database was not contacted.

**BLOCKED (B-5, unchanged).**

---

## 7. Governance and skill compliance (`.clinerules` §6)

| Governance document | How it was applied |
|---|---|
| `.clinerules` §1 precedence / §3 non-negotiables | Business Rules win: the canonical allocator was preserved, no token format changed, no schema was altered, the audit trail is untouched, and the deployed demo seed (F-W1-02) was not modified. |
| `.clinerules` §7 evidence standard | TESTED is used for a named, run test; DESIGNED/NOT IMPLEMENTED is used for continuous mode, room scope, the settings screen and the UNIQUE index. Nothing is upgraded to VERIFIED. |
| `.clinerules` §11 / §12 | The docs index was read first; the design went to `docs/architecture/`, the report to `docs/implementation/`; no document was moved or renamed; the index gains a revision in the same task. |
| MP-11 acceptance criteria (BR §31/§52, DQD-002 / D-08, PO-13) | "No second allocator", "no `COUNT(*) + 1`", "reset preserves history" (nothing is rewritten), "room scope deferred" — each is either implemented or explicitly refused by name. |
| `saas-api-throttling.md` §concurrency (adapted) | The allocator's atomicity is unchanged and still the only counter; the new configuration cannot introduce a second numbering source. |
| `saas-multitenant-data.md` (adapted) | Numbering is per doctor and day, and every token stays scoped by the queue entry's `organization_id`. |

**Skills:** none installed (`.clinerules` §5, re-verified). Governance documents used instead; no skill claimed.

**Deviations:** none from the approved rules. One deliberate *non*-change is recorded as finding **F-W2-01**
(midnight-ending window) with the reason it was not altered.

---

## 8. Findings, blockers and what comes next

| ID | Item | State |
|---|---|---|
| **F-W1-01** | Prefix derived from `doctor_id[:6]` → identical tokens across doctors | **ADDRESSED** — configurable, validated, with a collision detector; the default is unchanged so no issued token moves |
| **F-W1-03** | No UNIQUE constraint on `queue_entries.token` | **PRE-CHECK DELIVERED**; the index stays planned (§6) |
| **F-W2-01** | A window ending at `00:00` publishes nothing | recorded and pinned; no approved rule needs it |
| **B-5** | No usable PostgreSQL on this host | **BLOCKED, unchanged** |
| **L-7** | Continuous numbering, room-scoped numbering, the numbering settings endpoint/screen and the UNIQUE index | designed, not implemented |
| **L-8** | The service-level appointment/scheduling suites (`appointment/tests/`, `scheduling/tests/`, `queuing/tests/`) collect but cannot run here | blocked by B-5 |

**Next unblocked work, in the programme's order:** **W3.2** — the staff-side token slip with QR (reuse the existing
print block and the QR component on the tracking page), then **W3.3** (QR workflow end-to-end, including the
phone-camera operator checklist), then **W3.1**'s remaining queue-lifecycle concurrency tests (which need a
database and therefore stay blocked), then the Wave 4 settings screens and CSV export.

---

## 9. Where the evidence lives

| Artefact | Path |
|---|---|
| This report | `docs/implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md` |
| MP-11 design | `docs/architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md` |
| Numbering tests | `backend/tests/test_token_numbering.py` |
| Wave 2 tests | `backend/tests/test_wave2_scheduling_window.py`, `backend/tests/test_wave2_seat_allocation.py` |
| Previous package's report (unchanged) | `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md` |
| Programme task list (updated) | `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` |
| Work-package register (updated) | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` |
| Documentation index (updated) | `docs/governance/AMSDP_Docs_Index_V1.0.md` |



