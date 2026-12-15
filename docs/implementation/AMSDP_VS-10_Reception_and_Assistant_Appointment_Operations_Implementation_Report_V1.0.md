# AMSDP — `VS-10` Reception and Assistant Appointment Operations — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-10** — reception and assistant appointment operations: check-in, serial/queue, cancel, reschedule, no-show |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-10 (P1–P13) |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |
| Prior slice evidence | VS-06, VS-07, VS-08 and VS-09 reports/statuses preserved. The 451-test VS-07 rerun remains evidence only, not PO acceptance. |

---

## 1. What was delivered

Most VS-10 capabilities already existed in the appointment and queuing services:
check-in through both doors, token/serial allocation, queue transitions, queue
recovery, reschedule, no-show and cancellation.  The slice closed the
remaining gaps against its acceptance criteria:

1. **One active queue entry per appointment, enforced by the database** — new
   forward-only, idempotent migration **`e9b4c2f7a1d3`**
   (`uq_queue_active_appointment`, partial unique index on
   `queue_entries (organization_id, appointment_id)` where `appointment_id IS
   NOT NULL AND status IN ('waiting','called','in_consultation','skipped')`).
   The model declaration matches the migration, so schema/model drift is not
   introduced.
2. **Concurrent check-in serialisation** — `queuing.main.check_in_appointment`
   now locks the appointment row (`with_for_update()`) before the duplicate
   check, and translates a database `IntegrityError` on the active-entry index
   into the deterministic **422 `appointment is already queued`**.  The
   appointment check-in route, which already locked the appointment row, now
   gives the same deterministic refusal for the database constraint.
3. **Idempotent staff cancellation** — `appointment.main.cancel_appointment`
   returns the existing cancelled record on a repeated call without writing a
   second audit row or releasing the seat a second time (VS-10 criterion 6).
   The first cancellation remains the audited BR §19 transition.
4. **VS-10 evidence** — new `backend/tests/test_vs10_queue_and_appointment_operations.py`
   (6 tests) covering every acceptance criterion, plus a contract-test update
   that follows the VS-09 move of `ACTIVE_BOOKING_STATUSES` to
   `common/availability.py` without weakening the assertion.

No frontend file changed: the existing queue and appointments screens already
provide the check-in, queue, token/serial, cancel and reschedule controls in
Bangla and English.  The queue service's other existing operations (walk-in,
reorder, priority, missed-turn recovery, slip) were unchanged.

## 2. Acceptance criteria — evidence

All named tests are in `backend/tests/test_vs10_queue_and_appointment_operations.py`
and ran against PostgreSQL `amsdp_test` with the real appointment and queuing
apps and real JWTs.

| # | Criterion | Test and evidence | Result |
|---|---|---|---|
| 1 | An illegal transition is rejected server-side and audited | `test_illegal_transition_is_rejected_server_side_and_audited` — an org admin (who passes the permission gate) attempts `complete_consultation` on a `waiting` entry → **422**; entry remains `waiting`; a `request.denied` audit row records that actor. An appointment `BOOKED → COMPLETED` PATCH is also **422** | **passed** |
| 2 | Queue order is deterministic for the same input under repeated and concurrent execution | `test_concurrent_check_in_of_different_appointments_is_deterministic` — two rounds of concurrent check-ins on different dates both allocate positions `{1, 2}`, two distinct tokens, and the queue read is ordered by position; no duplicate position/token | **passed** |
| 3 | Two staff checking in the same patient concurrently produce one queue entry, not two | `test_two_staff_concurrently_checking_in_same_appointment_make_one_entry` — concurrent `/api/v1/queue/check-in` by receptionist and org admin ⇒ `{201, 422}`, exactly one `QueueEntry`, appointment `IN_QUEUE`; a direct second active row for one appointment is refused by the partial unique index (`IntegrityError`) | **passed** |
| 4 | A branch-scoped receptionist cannot check in at another branch: 404 plus a denial | `test_branch_receptionist_cannot_check_in_at_another_branch` — receptionist of branch 2 checking in a branch-1 appointment gets **404**, no queue entry, appointment stays `CONFIRMED`; a `request.denied` row records that actor | **passed** |
| 5 | A doctor assistant cannot advance another doctor’s queue | `test_doctor_assistant_cannot_advance_another_doctors_queue` — assistant assigned to DOC gets **404** on DOC2’s queued entry’s `missed-turn`; entry stays `waiting`; the same assistant may check in its own doctor’s appointment (201) | **passed** |
| 6 | Cancellation releases the slot exactly once, and re-running is idempotent | `test_cancellation_frees_the_seat_once_and_repeating_is_idempotent` — first cancel returns `CANCELLED`, removes the one `SlotAllocation`, writes one `CANCELLED` status-change audit; the repeat returns 200 without a second release/audit; the cancelled row is preserved and the 09:00 slot is bookable again | **passed** |

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`backend/alembic/versions/e9b4c2f7a1d3_add_active_queue_entry_uniqueness.py` —
forward-only, idempotent, one partial unique index; no row rewritten. Applied to
**`amsdp_test` only** as `c6f2a9d4e7b1 -> e9b4c2f7a1d3` using the documented
migration role (`-DbUser amsdp` for DDL), then confirmed with the least-privilege
runner: `connected database = amsdp_test; role = amsdp_test_runner; alembic
revision = e9b4c2f7a1d3; least-privilege check` passed. `amsdp` / `amsdp_demo`
were not migrated or touched.

## 4. Files changed

* `backend/alembic/versions/e9b4c2f7a1d3_add_active_queue_entry_uniqueness.py` — **new** migration.
* `backend/common/models.py` — `QueueEntry` partial unique index declaration.
* `backend/queuing/main.py` — appointment-row lock on check-in; deterministic 422 on
  `IntegrityError` from the active-entry index.
* `backend/appointment/main.py` — `IntegrityError` handling on check-in; repeated
  staff cancellation returns the cancelled record idempotently.
* `backend/tests/test_vs10_queue_and_appointment_operations.py` — **new**, 6 tests.
* `backend/tests/test_schedule_request_contract.py` — occupying-status contract
  follows the VS-09 shared `common/availability.py` definition (and head pin
  moved to the current single head).
* `backend/tests/test_announcement_delivery_reference_contract.py` — head pin
  moved to `e9b4c2f7a1d3` (test-only).

Docs: this report; register §146; Docs Index implementation row and next revision.

## 5. Tests and results (this session, 15 December 2026, `amsdp_test`)

| Run | Result |
|---|---|
| `pytest -q tests/test_vs10_queue_and_appointment_operations.py --tb=short` (first run) | **4 passed / 2 failed**: a permission (403) preceded the transition check for a receptionist and one audit count included the earlier `CONFIRMED` row; the test was corrected to use an org admin for the transition and to count only `CANCELLED` audit rows — no application assertion was weakened |
| Same module re-run | **6 passed**, 7 warnings in 26.44 s |
| `pytest -q appointment/tests/test_check_in_permissions.py tests/test_wave3_queue_lifecycle.py tests/test_vs09_patient_self_service.py tests/test_schedule_request_contract.py tests/test_announcement_delivery_reference_contract.py --tb=short` | first run **94 passed / 1 failed** (`test_the_occupying_statuses_match_both_services_that_define_them` still parsed the old location of `ACTIVE_BOOKING_STATUSES`); the contract was updated to follow the shared `common/availability.py` definition and to assert no re-declaration in `scheduling/main.py`; re-run of the two contract modules **55 passed** in 0.77 s |
| Frontend | no frontend file changed; the existing queue/appointments screens and the prior `npm test` result are unchanged and not re-claimed here |
| Database | migration `e9b4c2f7a1d3` applied to `amsdp_test` only; runner probe confirms revision and least privilege; `amsdp` / `amsdp_demo` untouched |
| Not run | the remainder of `backend/tests`, queuing/appointment full suites outside the named modules, browser/e2e, mutation checks |

## 6. Frontend, localisation, mobile

No frontend change was needed in this slice: the existing `/queue` and
`/appointments` screens already call the same check-in/cancel/reschedule routes
and render the queue in the existing Bangla/English dictionary, with the
existing mobile-first controls.  The new backend guarantees (one active entry,
deterministic concurrent refusal, idempotent cancel) back those screens without
changing their contract.  No protected frontend file was edited.  Browser
verification was not performed.

## 7. Governance and Skill Compliance (`.clinerules` §6)

* **Routing (§4).** Domains: queue/scheduling/workflow transitions, multi-tenant
  data, database migration, audit/denials, documentation. Read and applied:
  `.clinerules` §1–§15; Docs Index; Task List §6 VS-10;
  `backend/appointment/main.py`, `backend/queuing/{main,placement,recovery}.py`,
  `backend/common/{models,queue_tokens,auth,audit}.py`,
  `appointment/tests/test_check_in_permissions.py`,
  `tests/test_wave3_queue_lifecycle.py`, and the VS-09 availability extraction.
* **Skills (§5).** No installed skill packages; none claimed.
* **Non-negotiables (§3).** Tenant/branch scope from the token; foreign and
  cross-branch access is non-disclosing `404`; denials are recorded by the
  service-wide middleware; every transition is audited; the migration is
  forward-only and idempotent; no secret was printed; no capability is claimed
  beyond the executed runs.
* **Evidence level (§7).** `IMPLEMENTED`, `TESTED` for §5. **Not `VERIFIED`** —
  no deployment or browser run. **Not `ACCEPTED`** — `GATE-PO-ACCEPT` is not
  self-granted.

## 8. Gates, limits and open items

* **`GATE-MIG`** exercised on **`amsdp_test` only** (`e9b4c2f7a1d3`); `amsdp`
  remains at `d1a4c7e92b38` (`VS-04-FU-02` carried).
* **`VS-10-OPEN-01`** — the `QueueEntry` unique guarantee covers active entries;
  terminal history rows remain multiple by design.  A future re-check-in of the
  same appointment is allowed only after the prior entry is terminal, as the
  predicate states.
* **Carried open items unchanged:** `VS-09-OPEN-01`..`03`, `VS-07-OPEN-01`,
  `VS-07-OPEN-02`, `VS-06-OPEN-01`, `VS-04-FU-02`, `M-12` / `Q-C`, `Q-3`,
  `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE`, `GATE-CRED`, `GATE-MSG`.
* No deployment, seed or credential change; no migration on `amsdp`; no browser
  or live API `VERIFIED` evidence. `GATE-PO-ACCEPT` is not self-granted.

## 9. Where this report is written

`docs/implementation/AMSDP_VS-10_Reception_and_Assistant_Appointment_Operations_Implementation_Report_V1.0.md`
(`.clinerules` §11; new file, no collision, no migration-manifest entry needed).
Registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` and
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §146.


