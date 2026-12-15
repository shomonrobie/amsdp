# AMSDP — `VS-07` Doctor Availability, Schedules, Slots and Double-Booking Prevention — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-07** — doctor availability, schedules, appointment slots and double-booking prevention |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-07 (P1–P13) |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |

---

## 1. What was delivered

VS-07's scheduling core already existed in the tree (weekly sessions with chambers, slot arithmetic, seat
allocation, blocks, overbooking, appointment lifecycle). This work package adds the two P4 capabilities
that were missing and the evidence the six acceptance criteria require:

1. **Date-scoped availability — one-off extra sessions.**  A session's effective range is now honoured by
   every slot reader and by the overlap guard:
   * `common/slots.py`: `template_covers_date`, `templates_for_date` (the date-aware form of
     `templates_for_day`; an unreadable bound covers nothing — the closed direction).
   * `scheduling/sessions.py::sync_slot_templates` carries `effective_from`/`effective_to` into the
     `schedule.slot_templates` projection, so a date-limited session is no longer republished on every
     matching weekday.
   * `scheduling/main.py::get_available_slots` and `appointment/main.py::_published_templates` read with
     `templates_for_date`.
   * `overlapping_session` / `assert_no_conflict` compare **effective date ranges** as well as clock times
     (`_date_ranges_overlap`), so a one-off session is not refused as a collision with a weekly session it
     can never meet in time; create, update and preview all share the rule.
   * One-off extra session = `POST /api/v1/schedules/{id}/sessions` with `effective_from == effective_to == the date`;
     leave/holiday = the existing `ScheduleBlock` (removes availability; appointments untouched).
2. **Expiring booking hold.**  An appointment in `AWAITING_CONFIRMATION` is the hold; it now carries
   `hold_expires_at`:
   * Additive migration **`a3f7c1d9e5b2`** (`appointments.hold_expires_at` timestamptz NULL, index
     `idx_appt_hold_expiry (status, hold_expires_at)`), applied to `amsdp_test` only.
   * `PATCH /api/v1/appointments/{id}/status` accepts `hold_minutes` (default 30, bounded 1–1440) when moving
     into `AWAITING_CONFIRMATION`; the server computes the instant; moving out of the hold (confirm/cancel/
     reschedule) clears it. The payload carries `hold_expires_at`.
   * `appointment/holds.py::expire_due_holds` cancels due holds (`status_history` reason `hold_expired`,
     system actor, append-only `appointment.hold.expired` audit row, tracking revoked, seat released).
   * Expiry is enforced three ways: the availability read and the booking capacity guard ignore a lapsed hold
     by predicate (the read and the write path cannot disagree), the booking write expires due holds for the
     doctor inside its own transaction under the doctor lock, and `HoldSweep` (started from the appointment
     service startup, stopped on shutdown; injectable expiry/clock for tests) expires rows while nobody books.
3. **The six acceptance-criteria tests** in the new `backend/tests/test_vs07_availability_holds.py`.

No patient/staff booking screens were added — those are VS-09 / VS-10; the hold API and the schedule
editor's existing surface are what they consume. No frontend file changed in this work package.

## 2. Pre-existing foundation relied on (read, not rebuilt)

| Capability | Where it lives |
|---|---|
| Weekly sessions per doctor + branch, optional floor/room, capacity, overlap refusal, partial unique indexes | `scheduling/sessions.py`, `schedule_sessions` (`uq_session_doctor_start`, `uq_session_room_start`) |
| Slot arithmetic shared by scheduling and appointment | `common/slots.py` (`slot_starts`, `slot_window`, `slot_for`) |
| Capacity/seat integrity (`SELECT … FOR UPDATE` + `slot_allocations` unique seat) | `appointment/main.py::_lock_doctor`, `common/capacity.py`, `common/models.py::SlotAllocation` |
| Blocks (leave/holiday) that remove availability and keep appointments | `scheduling/blocks.py`, `common/schedule_blocks.py` |
| Appointment lifecycle, overbooking, walk-in, reschedule, chamber snapshot | `appointment/main.py` |
| Operational date/time in `Asia/Dhaka` (facility zone) | `common/timeutil.py`, `test_wave2_scheduling_window.py` |

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`backend/alembic/versions/a3f7c1d9e5b2_add_appointment_hold_expires_at.py` — forward-only, idempotent,
one nullable column and one index; no row rewritten, no backfill. Applied to `amsdp_test` as
`d5b9e3f1a742 -> a3f7c1d9e5b2` using `_tools/amsdp_test_db_env.ps1 -DbUser amsdp` (the documented migration
role; the default least-privilege test runner cannot DDL existing tables — the same boundary VS-03
recorded). **`amsdp` / `amsdp_demo` were not migrated or touched.**

## 4. Acceptance criteria — evidence

| # | Criterion | Test (in `backend/tests/test_vs07_availability_holds.py` unless stated) | Result |
|---|---|---|---|
| 1 | N concurrent bookings of one slot produce exactly one appointment; others get a deterministic conflict; count is 1 | `test_concurrent_bookings_of_one_slot_produce_exactly_one_appointment` — 5 threads, one slot, capacity 1 → `[201] + [422]×4`, every refusal carries `slot_full`, 1 `Appointment` row, 1 `SlotAllocation` row | **passed** |
| 2 | Overlapping sessions for the same doctor and branch rejected at write time | `test_facility_doctor.py::test_doctor_double_booking_is_refused`, `test_a_chamber_cannot_hold_two_doctors` (re-run green) + the date-aware overlap path in `test_a_one_day_session_adds_availability_only_on_that_date` | **passed** |
| 3 | A branch-A slot never appears in branch-B availability (set comparison) | `test_branch_a_slots_never_appear_in_branch_b_availability` — slot-start sets disjoint; a branch-A time booked under branch B is `422` with no row | **passed** |
| 4 | Booking beyond session capacity is rejected, never queued | `test_booking_beyond_capacity_is_rejected_and_never_queued` — second booking `422 slot_full`, one row kept; also `test_wave2_seat_allocation.py` (re-run green) | **passed** |
| 5 | A leave exception removes availability while existing appointments stay intact (counts verified) | `test_leave_block_removes_availability_and_keeps_existing_appointments` — before: 1 appointment, slot available 1; blocked: all slots `blocked`, `available 0`, appointment still `BOOKED` on its date, new booking refused, count stays 1; cancel block restores the slot | **passed** |
| 6 | A 23:59-local booking is stored and displayed on the correct date | `test_booking_at_2359_local_is_stored_on_its_local_date` — 23:50 in a 23:00–23:59 session stored on the requested local date, listed under that date, absent from the next date; the clock rollover itself is covered by `test_wave2_scheduling_window.py` (re-run green) | **passed** |

New P4 capabilities: `test_a_one_day_session_adds_availability_only_on_that_date`,
`test_a_booking_hold_occupies_its_seat_until_it_expires`, `test_confirming_a_hold_clears_its_expiry`,
`test_the_expiry_helper_cancels_only_due_holds_and_the_sweep_wraps_it` — all **passed**.

## 5. Files changed

**Backend**

* `backend/common/slots.py` — `template_covers_date`, `templates_for_date` (and the private bound parser).
* `backend/scheduling/sessions.py` — date-scoped projection keys; `_date_ranges_overlap`;
  `overlapping_session` / `assert_no_conflict` accept effective ranges; create/update/preview pass them;
  effective range computed before the conflict check with an ordering guard.
* `backend/scheduling/main.py` — available-slots uses `templates_for_date`; occupancy excludes a lapsed hold.
* `backend/appointment/main.py` — `templates_for_date`; `hold_minutes` on the status body; hold deadline set /
  cleared in `_apply_status_transition`; `hold_expires_at` in the appointment payload; capacity count excludes
  a lapsed hold; booking write expires due holds for the doctor; `HoldSweep` started/stopped with the app.
* `backend/appointment/holds.py` — **new**: hold bounds, `hold_deadline`, `expire_due_holds`, `sweep_once`,
  `configured_interval`, `HoldSweep`.
* `backend/common/models.py` — `Appointment.hold_expires_at` column and `idx_appt_hold_expiry`.
* `backend/alembic/versions/a3f7c1d9e5b2_add_appointment_hold_expires_at.py` — **new** migration.

**Tests**

* `backend/tests/test_vs07_availability_holds.py` — **new**, 9 tests (criteria 1/3/4/5/6, one-off session,
  hold lifecycle, confirm clears expiry, expiry helper + sweep wrapper). No existing assertion weakened.

**Docs**

* this report; register §139; Docs Index Revision 195.

## 6. Tests and results (this session, 15 December 2026, `amsdp_test`)

| Run | Result |
|---|---|
| `pytest tests/test_vs07_availability_holds.py -q` | **9 passed** |
| `pytest tests/test_facility_doctor.py tests/test_doctor_multibranch.py tests/test_doctor_schedule_and_queue_scope.py tests/test_schedule_change_requests.py tests/test_schedule_audit_coverage.py -q` | first run **136 passed / 4 failed** — all four were `test_schedule_audit_coverage.py` using a light-weight session double without `effective_from`; fixed with `getattr` (behaviour identical for real rows); `test_schedule_audit_coverage.py` re-run **17 passed** → the five modules are green (140) |
| `pytest tests/test_scheduling_front_desk.py tests/test_wave2_scheduling_window.py tests/test_wave2_seat_allocation.py tests/test_overbooking_api.py tests/test_overbooking_contract.py tests/test_operational_role_surfaces.py -q` | **168 passed** |
| `pytest scheduling/tests appointment/tests tests/test_schedule_read_authorization.py tests/test_schedule_request_contract.py tests/test_doctor_directory_scope.py tests/test_doctor_read_authorization.py -q` | **interrupted — not a result**: the Ubuntu host `192.168.68.108` became unreachable (SSH banner timeout, TCP 5433 hung) while the run was in progress; the hung process was stopped. These modules are **unexecuted/unverified** for this change (`.clinerules` §13.6), not failed |
| Frontend | no frontend file changed; the VS-06 session's `npm test` result (1,124 tests — 1,122 passed, 2 pre-existing skips) is unchanged and not re-claimed for VS-07 |

The migration `a3f7c1d9e5b2` had already been applied to `amsdp_test` before the host became unreachable; the
9 VS-07 tests that query `hold_expires_at` passed against that schema. Not run: the rest of `backend/tests`,
browser/e2e, mutation checks.

## 7. Frontend, localisation, mobile

No screen was added or edited. The schedule editor, weekday/time labels and Bangla/English strings already
exist from earlier facility work; the hold is an appointment state whose consuming screens are VS-09
(patient) and VS-10 (staff). The payload additions (`hold_expires_at`, `hold_minutes`) are backwards
compatible for existing clients.

## 8. Governance and Skill Compliance (`.clinerules` §6)

* **Routing (§4).** Domains: scheduling / appointment backend, multi-tenant data, database migration,
  documentation. Read and applied: `.clinerules` §3, §4, §11, §12, §14, §15; Task List §6 VS-07;
  `backend/scheduling/{main,sessions}.py`, `backend/appointment/main.py`, `backend/common/{slots,capacity,models,timeutil}.py`,
  `backend/alembic/env.py` and the previous head migration, existing schedule/appointment tests.
* **Skills (§5).** No installed skill packages; none claimed.
* **Non-negotiables (§3).** Tenant and branch always from the authenticated principal or a branch the caller
  may book into (existing guards untouched); refusals are non-disclosing (`404` paths unchanged); no secret
  copied or printed (the credential helper read the host password into the process environment only); every
  hold expiry writes an append-only audit row; migration is forward-only and idempotent; no capability is
  claimed beyond what the tests prove.
* **Precedence (§1).** Recurring multi-month templates beyond the bookable horizon remain the named open item
  `VS-07-OPEN-01` (P5), not invented.
* **Evidence level (§7).** `IMPLEMENTED`, `TESTED` for the runs listed in §6. **Not `VERIFIED`** — no
  deployment, no browser run. **Not `ACCEPTED`.**

## 9. Gates, limits and open items

* `GATE-MIG` exercised on **`amsdp_test` only** (`a3f7c1d9e5b2`); `amsdp` untouched (`VS-04-FU-02` carried).
* `GATE-TESTDB` — the concurrency proof ran against the dedicated test database with the run lock; the
  interrupted batch is reported as unexecuted, not as passed.
* **`VS-07-OPEN-01`** — recurring multi-month templates beyond the bookable horizon (P5 named exclusion), not
  built.
* **Limitation `VS-07-OPEN-02`** — the existing partial unique indexes (`uq_session_doctor_start`,
  `uq_session_room_start`) still refuse two *active* same-weekday, same-start sessions even when their
  effective date ranges are disjoint. The service's overlap guard is date-aware, so this is a conservative
  database-level refusal that needs a `GATE-MIG` index redesign to relax; it is not worked around.
* Holds are cancelled by expiry; no automatic refund/notification beyond the existing hook path is added.
* Carried open items unchanged: `VS-06-OPEN-01` (cross-organisation BMDC duplicate policy), `VS-04-FU-02`,
  `M-12` / `Q-C`, `Q-3`, `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE`.
* `GATE-PO-ACCEPT` is not self-granted.

## 10. Where this report is written

`docs/implementation/AMSDP_VS-07_Availability_Slots_and_Double_Booking_Implementation_Report_V1.0.md`
(`.clinerules` §11; new file, no collision, no migration manifest entry needed). Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 195.

## Amendment A-1 — 15 December 2026 — the interrupted batch re-executed after the host recovered

**Host and target verified before any test ran.** SSH to `192.168.68.108` succeeded; the host repository is
`hackathon-mvp` at `90a081f`, which is an ancestor of the published `561baa0` (the host's `origin` SSH URL
cannot fetch from the host, but HTTPS read-only `ls-remote` resolves the published branch); the three
host-only untracked paths were present and untouched. From inside PostgreSQL: `current_database()` =
`amsdp` on the development database at revision `d1a4c7e92b38`, and `amsdp_test` at revision
`a3f7c1d9e5b2` with `hold_expires_at` present; `amsdp_test_runner` logged in with `rolsuper=f`,
`rolcreatedb=f`, `rolcreaterole=f`, DML only on `amsdp_test`, **zero grants on `amsdp`**. The Windows
environment probe (`_tools/amsdp_test_db_env.ps1 -Verify`) confirmed `connected database = amsdp_test;
role = amsdp_test_runner; alembic revision = a3f7c1d9e5b2; least-privilege check` passed.

**No migration was run in this recovery.**

| Run | Result |
|---|---|
| `pytest scheduling/tests appointment/tests -q` | **290 passed, 7 warnings in 745.61 s** (12m25s) |
| `pytest tests/test_schedule_read_authorization.py tests/test_schedule_request_contract.py tests/test_doctor_directory_scope.py tests/test_doctor_read_authorization.py -q` | first run **1 failed, 143 passed**: `test_the_new_revision_is_the_single_head_of_the_chain` still pinned `d1a4c7e92b38`. The chain itself is linear with a single head `a3f7c1d9e5b2` (checked with Alembic `ScriptDirectory.get_heads()`). The stale pin in `test_schedule_request_contract.py`, and the same stale `EXPECTED_HEADS` pin in `tests/test_announcement_delivery_reference_contract.py`, were moved to the current head — a test-only one-line pin update, no migration or chain change |
| `pytest tests/test_schedule_read_authorization.py tests/test_schedule_request_contract.py tests/test_doctor_directory_scope.py tests/test_doctor_read_authorization.py tests/test_announcement_delivery_reference_contract.py -q` (after the pin update) | **161 passed, 5 warnings in 16.51 s** |

**Post-test database check.** `amsdp`: revision still `d1a4c7e92b38`; organizations/patients/appointments
`422 / 2,994 / 2,403` — identical to the pre-run baseline; `amsdp_test_runner` still has zero grants on
`amsdp`. `amsdp_test`: revision still `a3f7c1d9e5b2`.

**Effect on the evidence statement.** The batch recorded as "interrupted — not a result" in §6 is now
executed, with real results above. This does not change the status: VS-07 remains `IMPLEMENTED · TESTED`,
**not `VERIFIED`** (no deployment, no browser run) and **not `ACCEPTED`**.


