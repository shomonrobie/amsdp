# AMSDP — W5.3 / MP-14 No-Show & Grace, and W5.4 / MP-15 Cancellation Deadline

**Milestones:** W5.3 (MP-14) and W5.4 (MP-15) · **Business Rules Parts:** §20, §21,
§19, with §18.1 (the lifecycle that allows `NO_SHOW` only from `CONFIRMED`)
**Status:** **IMPLEMENTED + TESTED (contract), NOT VERIFIED, NOT ACCEPTED**
**Date:** 2026-11-28 · **Version:** 1.0

> Evidence standard (`.clinerules` §7). IMPLEMENTED: the code exists and is
> reachable. TESTED: the named contract tests pass in this tree. **Not** VERIFIED:
> no browser run and no live database call. **Not** ACCEPTED: unsigned by the
> Product Owner. Both database suites are **BLOCKED (B-5)** — 17 tests failing at
> fixture setup on PostgreSQL (`127.0.0.1:5433`, connection refused).
>
> The two windows are reported together because they are one policy block, one
> module pattern, one evidence run and — materially — **one shared hazard**: the
> `appointment_config` block is rebuilt on every write, so a feature that is not
> written back is erased by an unrelated change (§6).

---

## 1. What the approved rules already say

Both features are *time rules with an approval*, not designs waiting for one.

**BR §20 (no-show):** the facility configures a grace period (20.1); after the
scheduled time plus grace the system **may flag a potential no-show** (20.2); it
**must not** automatically assert that the patient failed to attend (20.3);
**authorised staff confirms `NO_SHOW`** (20.4); staff may correct the flag if the
patient arrived (20.5); record actor, timestamp and reason (20.6); a no-show does
not delete appointment or queue history (20.7).

**BR §21 (late arrival):** the grace is facility-configurable (21.1); the system
*indicates* lateness (21.2); lateness never cancels or marks a no-show by itself
(21.3); an authorised staff member decides what happens next (21.4); and **with no
grace configured, use zero minutes for the late indicator** (21.6).

**BR §19 (cancellation):** the policy is configurable within platform limits
(19.1); support configurable deadlines **and exceptional cancellation permissions**
(19.2); routine cancellation needs cancellation permission (19.3); **late/
exceptional cancellation may require higher permission according to facility
configuration** (19.4); capture a reason (19.5); preserve the record and its
history (19.6); do not erase token or queue audit history (19.7); **if no deadline
is configured, an authorised staff member may cancel at any time, with reason and
audit entry** (19.8).

Every clause is met by the implementation described below, and §19.8/§21.6 are the
reason two of the defaults are **zero** rather than "unset": both rules give zero a
meaning, and adding a feature must not silently start refusing or flagging things
it never refused or flagged.


## 2. What was implemented

### 2.1 Two pure modules, no write path in either

`backend/appointment/attendance.py` (BR §20, §21):

* `evaluate(status, appointment_date, start_time, now, no_show_grace_minutes, late_grace_minutes)`
  returns `{applicable, scheduled_at, minutes_overdue, late, potential_no_show,
  no_show_grace_minutes, late_grace_minutes}`;
* `inapplicable_reason(...)` → `closed` / `present` / `no_slot`;
* `too_early_message(...)` and `not_applicable_message(...)` — the two refusals.

`backend/appointment/cancellation.py` (BR §19):

* `evaluate(appointment_date, start_time, now, cutoff_minutes)` returns
  `{deadline_applies, late, minutes_to_start, cutoff_minutes, reason}`;
* `late_message(...)` — the §19.4 refusal, naming the capability, the cutoff and
  the timing.

Neither module imports FastAPI or SQLAlchemy, and **neither can change a status**:
they compute, the routes decide, and the existing single status-write performs the
change. That is what makes §20.3 structural rather than a promise — there is no
code in either module that could assert a patient failed to attend.

### 2.2 The indication is computed, never stored

"Potential no-show" and "late" are derived from the stored appointment, the
facility's configured graces and the facility's own wall clock
(`operational_now`, BR §8) at read time. Nothing writes a flag, so nothing can
drift, and BR §20.5's "correct the flag" needs no field: when the patient arrives
the appointment is checked in, and the question stops applying (`present`).

`GET /api/v1/appointments/{id}/attendance` returns the indication **with the
graces that produced it**, behind the same tenant and branch scope as every other
read (`appointment.read`; a foreign id is a non-disclosing 404), plus
`no_show_confirmation = {actor, at, reason}` read from the appointment's own
`status_history` — the record the transition wrote — rather than from a second
stored field that could disagree with it (BR §20.6).

### 2.3 The confirmation (§20.4–§20.7)

`POST /api/v1/appointments/{id}/no-show` is **the only writer of `NO_SHOW`** in the
service (asserted structurally: one `new_status="NO_SHOW"` in the tree, and no
background task anywhere that could set it). It requires:

* `appointment.modify` — the existing authorisation for "authorised staff", decided
  by the FastAPI dependency **before** the route body runs. No new capability was
  invented: BR §20.4 says "authorised staff" and does not define a separate
  permission, so inventing `appointment.no_show` would have been vocabulary the
  rule never used (**O-W5.3-1** records the doctor question);
* a reason (unchanged from before this release);
* the grace to have elapsed — otherwise `422 no_show_too_early: ...`, naming the
  grace, the minutes overdue, the minutes remaining and the alternative (cancel
  with a reason, which BR §19 does allow);
* the question to apply — otherwise `422 no_show_not_applicable: ...` naming
  `present`, `closed` or `no_slot`.

The transition then writes actor, timestamp and reason (already its behaviour) and
the policy's own numbers — `no_show_grace_minutes`, `late_grace_minutes`,
`minutes_overdue`, `scheduled_at`, `potential_no_show` — into the same audit event,
inside the same transaction. The appointment and its history are preserved; the
seat is released by the existing transition, so capacity stays consistent.

### 2.4 The deadline (§19.1–§19.4, §19.8)

`POST /api/v1/appointments/{id}/cancel` keeps its two existing requirements
(`appointment.modify`, a reason) and adds one:

* **if** the facility has configured a deadline **and** the cancellation falls
  inside it, the caller must also hold `appointment.cancel_late`; otherwise
  `403 late_cancellation_requires_capability: ...` naming the cutoff, the timing
  and the capability;
* with **no** deadline configured (the default, `0`) the route behaves exactly as
  before — BR §19.8.

The audit event gains `cancellation_cutoff_minutes`, `minutes_to_start`,
`late_cancellation` and `late_capability`, so the trail says which rule applied.
Nothing else was re-implemented: §19.6–§19.7 (record preserved, token and queue
history untouched) hold because the existing audited transition is reused.

**The elevated capability.** `appointment.cancel_late` is a new *name* for the
"higher permission" §19.4 explicitly allows, and **no matrix edit was needed**: the
administrative roles hold `appointment.*` and therefore hold it, while a
receptionist — who cancels routinely under §19.3 — does not. It was **not** added
to `DELEGABLE_CAPABILITIES` (**O-W5.4-1**).

### 2.5 One status write, and no client-supplied audit numbers

Two refactors were needed, both to avoid a smaller hack:

1. `_apply_status_transition` gained an optional `detail` dict merged into the
   audit `after`. It is **server-computed**: the route that holds the policy
   numbers passes them, and `AppointmentStatusUpdate` has **no** `detail` field, so
   a request body cannot write to the append-only trail (asserted by a test).
2. The scope-and-write pair was hoisted into `_write_status` plus
   `_finish_status_change`, so the cancel and no-show routes carry their numbers
   into the single F-07 write **without** re-implementing the transition and
   without calling the status route function directly (the exact shortcut F-07
   exists to prevent).


## 3. The configuration, and the erasure hazard it exposed

Three new keys, on the existing audited policy endpoint
(`GET`/`PUT /api/v1/orgs/{id}/appointment-config`, `org.read`/`org.manage`):

| Key | Default | Bound | Rule |
|---|---|---|---|
| `no_show_grace_minutes` | **15** | 0–240 | §20.1 |
| `late_grace_minutes` | **0** | 0–240 | §21.1, §21.6 (zero is the documented "unconfigured" rule) |
| `cancellation_cutoff_minutes` | **0** | 0–10080 (a week) | §19.1, §19.2, §19.8 (zero = no deadline) |

**The hazard.** `merge_appointment_config` rebuilds the `appointment_config` block
from the four *known unscheduled* keys. Any policy key not written back on the
next save is therefore **silently erased** — W5.2 hit this with the overbooking
policy and closed it by always writing the full set; W5.3/W5.4 inherit the same
fix and extend it. The endpoint now composes every policy group (unscheduled,
overbooking, attendance, cancellation) on every update, carrying unchanged values
forward, and two tests pin the property: W5.2's
`test_changing_the_unscheduled_limit_does_not_erase_the_overbooking_policy` and
this window's `test_one_feature_update_does_not_erase_another`.

## 4. Tests and evidence (real results, this tree)

### 4.1 Contract suite — PASSED

`backend/tests/test_attendance_cancellation_contract.py` — **42 tests, 42 passed**
(part of the 160-passing group in §4.5).

Time is the one input a test can control completely, so every boundary is asserted
exactly rather than approximately: nothing flagged before the appointment; nothing
flagged one minute before the grace; **flagged exactly at** the grace; flagged
beyond it; a zero grace flags at the scheduled minute; the late indicator follows
its **own** grace and a zero late grace means "late at the scheduled minute, not
never"; lateness alone never implies a no-show. Then: present patients and closed
records are never flagged; an appointment with no start time has no grace to
measure; a timezone-aware `now` is compared on the facility clock (the naive and
aware spellings produce identical results); both refusals name their numbers.
Cancellation: no deadline means cancel any time (§19.8); outside the deadline is
ordinary; **the boundary itself is still ordinary** and one minute nearer is late;
a start in the past is late; no start time means no deadline to breach; the
refusal names the capability, the cutoff and the timing. Configuration: malformed
values fall back, above-ceiling values clamp, **zero is preserved**, a non-object
block reads as the defaults. Capability: the elevated name is held by the
administrative roles only and is not delegable; no `no_show` capability was
invented anywhere. Structural: one writer of `NO_SHOW`, no `detail` field on the
request model, both policy routes carry their numbers into the single write, and
the attendance read is scoped and read-only.

**Two defects were found by these tests and fixed rather than asserted around:**

1. `evaluate` clamped a *negative* overdue to zero, which — with the default zero
   late grace — reported a patient as **late before their appointment**. It now
   returns nothing flagged when the appointment has not started.
2. The cancellation boundary was under-specified in the first draft; the test
   forced the question, and the rule is now stated: **at** the cutoff is still
   ordinary, one minute nearer is late.

### 4.2 Database suite — BLOCKED (B-5), 17 tests

`backend/tests/test_attendance_cancellation_api.py` — **17 tests, 17 errors in
43.74 s**, every one at fixture setup (`postgresql+psycopg2://amsdp@127.0.0.1:5433`
… connection refused, `var/w53_db_tests.txt`). Errors, not skips. They cover: the
indication before/after the grace and with a configured grace; a present patient;
a foreign visit as a 404; a no-show refused before the grace and accepted after it
with its numbers in the audit and its confirmation readable back; a no-show for a
present patient; a no-show without a reason; cancellation with no deadline
(unchanged behaviour, audit says so); outside the deadline as a receptionist;
inside it refused with the capability named; inside it accepted for an
administrator with `late_capability` in the audit; a cancellation without a
reason; a cancelled appointment freeing its seat; and the policy endpoint's bounds,
merge-safety and `org.manage` gate.

### 4.3 Frontend — PASSED

* `frontend/tests/attendance-refusal.test.mjs` — **4 tests, 4 passed**.
* `cd frontend && npm test` — **649 tests, 647 passed, 0 failed, 2 skipped**
  (from 645/643/0/2: +4 new, `var/w53_frontend_suite.txt`).
* One existing guard again needed a deliberate update:
  `appointment-booking-feedback.test.mjs` counts refusal codes, so three new codes
  raised it 20 → **23**, with the reason written into the test.
* `cd frontend && npm run build` — **Compiled successfully** (`var/w53_build.txt`).

Three bilingual sentences (`aptErrNoShowTooEarly`, `aptErrNoShowNotApplicable`,
`aptErrLateCancellation`) exist in `bn` and `en`, each with a next step.

### 4.4 A route probe that needs no database

```
GET  /api/v1/appointments/x/attendance          -> 401 authentication required
POST /api/v1/appointments/x/no-show             -> 401 authentication required
POST /api/v1/appointments/x/cancel              -> 401 authentication required
GET  /api/v1/orgs/acme/appointment-config       -> 401 authentication required
```

`app.openapi()` renders for both services with the new route and the three new
policy fields — a schema-level check that needs no database.

### 4.5 Not weakened

No existing test was amended except the refusal-code **count** guard described
above (whose per-code assertions are untouched and still cover every code). The
status route's behaviour, the check-in path, the capacity guard and every
W5.1/W5.2 contract are unchanged and re-ran green: the four contract suites
together are **160 passed in 1.88 s** (`var/w53_contract_tests.txt`).

   forced the question, and the rule is now stated: **at** the cutoff is still

---

## 5. Frontend

The three refusals are mapped in `lib/calendar/booking.js` so a receptionist reads
a next step in Bangla or English rather than an English server sentence: too early
(wait for the grace, or cancel with a reason), not applicable (the patient is
present), and late cancellation (ask an administrator). No screen was added for
configuring the graces or the deadline, and no no-show button was added — see
**O-W5.3-2** and **O-W5.4-2**: both need a product decision about where the control
lives and who sees it.

## 6. Open Product Owner decisions

**O-W5.3-1 — May a doctor confirm a no-show for their own patient?** BR §20.4 says
"authorised staff". Today that is `appointment.modify`, which a doctor does not
hold (the matrix deliberately keeps cancel/reschedule/transfer as front-desk work).
A doctor who is the only staff member present therefore cannot clear their own
list. This was **not** changed silently.

**O-W5.3-2 — Where does staff see and confirm it?** The indication is available
from one read route; no screen calls it yet, so no button exists. BR §20.4 requires
a human confirmation, and where that control lives is a product decision.

**O-W5.3-3 — Should the indication survive a reschedule?** A rescheduled visit is a
new row (BR §18.1), so the indication follows the new date and the original keeps
its history. If the owner wants a "no-show count" per patient, that is a reporting
decision, not a status one.

**O-W5.4-1 — Is the elevated cancellation capability delegable?** BR §19.4 says the
higher permission applies "according to facility configuration" but does not say
whether a Facility Admin may grant it to a named receptionist. Left closed
(`DELEGABLE_CAPABILITIES` untouched), asserted by
`test_the_elevated_capability_is_not_delegable_while_that_is_open`.

**O-W5.4-2 — Where are the cutoff and the exception configured/shown?** The
endpoint accepts them; no screen does. An exceptional-cancellation workflow (§19.2)
with a reason is the API's behaviour today; a guided flow is a product decision.

**O-W5.4-3 — Is there a patient cancellation path to apply the rule to?** The
window asks for consistency between patient and staff cancellation. **There is no
patient cancellation route in this tree** — patient access is a read-only tracking
token (`appointment/tracking.py` exposes a token, its revocation, the public status
and a QR, and nothing that writes). The rule is therefore applied to the only path
that exists, and the consistency requirement is unmet for a path that does not
exist rather than quietly satisfied.

---

## 7. Governance and Skill Compliance

**Applicable governance documents (read this session, per `.clinerules` §4/§12):**

| Document | Used for |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §18.1, §19, §20, §21 (read at source) | the three rules implemented, clause by clause |
| `.clinerules` §1–§12 | precedence, non-negotiables, evidence standard, execution boundaries, documentation placement |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | navigation (read first; updated as Revision 77) |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | work-package evidence (§28) |
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` | the W5.3 and W5.4 blocks |
| `docs/implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md` | the merge hazard, the contract-suite pattern and the blocked-suite convention |
| `ai_factory/docs/agent-rules/` | **not applied**: nothing there governs attendance or cancellation policy |

**Skills:** none installed (`.clinerules` §5); none used, none claimed.

**Non-negotiables observed:** no secret read or quoted; authorisation server-side
and decided before the lookup; foreign tenant and branch answer **404**; one tenant
key; the audit trail is append-only (fields *added* to one event, no row
rewritten); denials recorded by the existing middleware; one forward-only,
idempotent migration in W5.2 and **no migration at all here** (no schema change was
needed — the indication is computed and the history already existed).

**Execution boundaries:** no database reached; no service started, restarted or
deployed; no migration run; nothing committed, pushed, reset or cleaned; the Ubuntu
demo database untouched.

**Written to:** `docs/implementation/AMSDP_W5.3_W5.4_MP14_MP15_Attendance_And_Cancellation_Report_V1.0.md`
(`.clinerules` §11 — implementation subfolder, new filename, no collision).

## 8. Files touched

| File | Change |
|---|---|
| `backend/appointment/attendance.py` | **new** — `evaluate`, `inapplicable_reason`, the two refusals |
| `backend/appointment/cancellation.py` | **new** — `evaluate`, `late_message`, `LATE_CANCELLATION_CAPABILITY` |
| `backend/appointment/main.py` | `_apply_status_transition(detail=)`, `_write_status`, `_finish_status_change`, the cancel gate, the no-show gate, `GET …/attendance` |
| `backend/common/config.py` | `get_attendance_config`, `get_cancellation_config`, the two graces and the cutoff, with bounds |
| `backend/organization/appointment_config.py` | three policy fields, validation, merge-safety for all four policy groups |
| `backend/tests/test_attendance_cancellation_contract.py` | **new** — 42 tests, passing |
| `backend/tests/test_attendance_cancellation_api.py` | **new** — 17 tests, blocked on B-5 |
| `frontend/lib/calendar/booking.js` | three refusal markers + codes |
| `frontend/lib/i18n.js` | three sentences × `bn`/`en` |
| `frontend/tests/attendance-refusal.test.mjs` | **new** — 4 tests, passing |
| `frontend/tests/appointment-booking-feedback.test.mjs` | refusal-code count 20 → 23, with the reason recorded |
