# AMSDP — Appointment to Consultation Workflow (V1.0)

> **Work package:** **O-P3A6-23**, workstream D — the appointment→consultation workflow
> documented as Mermaid diagrams.
> **Date:** 2026-12-09 · **Branch:** `hackathon-mvp` · **Workstation HEAD at package start:**
> `5c2cbc1` (the record is the work-package register).
> **Written to:** `docs/architecture/` per `.clinerules` §11 (architecture subject, existing
> subfolder, `AMSDP_<Topic>_<Version>.md`). No file was migrated, so no manifest entry applies.
>
> **Every transition, capability and guard below was read out of the code named in §6.** Nothing
> here is aspirational: where the implementation does *not* do something a diagram might suggest
> — for example, the queue service does not write the appointment's status — this document says
> so explicitly.

---

## 1. Scope

The journey from **"an appointment exists"** to **"the consultation is finished"**, across three
cooperating parts:

| Part | Service | Owns |
|---|---|---|
| Appointment lifecycle | `backend/appointment/` | `appointments.status`, the seat, the token, the location snapshot |
| Queue lifecycle | `backend/queuing/` | `queue_entries.status`, queue position, call/announce events |
| Consultation surface | `backend/queuing/main.py` (`queue.consult`) | the `in_consultation` → `completed` queue actions |

**Out of scope, deliberately:** billing/payment (not in the MVP scope), clinical notes and
prescriptions (an EMR concern), notification delivery (`backend/common/notifications/`), and the
voice-announcement delivery record (QUE-006). The diagrams stop at the state changes the
appointment and queue services own.

---

## 2. Two lifecycles, joined by `appointment_id`

The structural fact a reader is most likely to get wrong: **the appointment service and the queue
service each keep their own status machine, and neither writes the other's `status`.**
`check_in_appointment` is the one place both change together, in one transaction. Afterwards:

* the queue entry moves `waiting → called → in_consultation → completed`
  (`backend/queuing/main.py::_TRANSITIONS`), while
* the appointment moves `CHECKED_IN → IN_QUEUE → IN_CONSULTATION → COMPLETED`
  (`backend/appointment/main.py::VALID_TRANSITIONS`), written by
  `PATCH /api/v1/appointments/{id}/status` under `appointment.modify`.

The join is `queue_entries.appointment_id`. The queue service reads the `Appointment` row only to
resolve the **location snapshot** for a display or an announcement; it never updates it (§6, row 7).

```mermaid
flowchart LR
  subgraph APPT["Appointment lifecycle — appointment service"]
    A1["BOOKED"] --> A2["AWAITING_CONFIRMATION"]
    A1 --> A3["CONFIRMED"]
    A2 --> A3
    A3 --> A4["CHECKED_IN"]
    A4 --> A5["IN_QUEUE"]
    A4 --> A6["IN_CONSULTATION"]
    A5 --> A6
    A6 --> A7["COMPLETED"]
  end

  subgraph QUEUE["Queue-entry lifecycle — queue service"]
    Q1["waiting"] --> Q2["called"]
    Q2 --> Q3["in_consultation"]
    Q3 --> Q4["completed"]
    Q1 --> Q5["skipped"]
    Q5 --> Q2
    Q5 --> Q1
  end

  A4 -- "check-in, one transaction:<br/>status + queue row + audit" --> Q1
  Q1 -.- join["joined by<br/>queue_entries.appointment_id"]
  Q3 -. "no automatic write back: the<br/>appointment status is a separate,<br/>permissioned act" .-> A6
```

---

## 3. End-to-end flow

```mermaid
flowchart TD
  START(["Patient needs to be seen"]) --> KIND{"How is the patient<br/>being accepted?"}

  KIND -- "inside published hours" --> SCHED["POST /api/v1/appointments<br/>appointment_type = scheduled"]
  KIND -- "outside every session,<br/>staff decision" --> UNSCHED["POST /api/v1/appointments<br/>appointment_type = unscheduled<br/>+ override_reason"]
  KIND -- "present at the facility now" --> WALKIN["POST /api/v1/appointments/walk-in"]

  SCHED --> P1["Patient belongs to this tenant?"]
  UNSCHED --> CAP1["requires appointment.create_unscheduled<br/>+ reason (>= 3 characters)"]
  WALKIN --> W1["resolve the active session covering<br/>the arrival; a reason is required when<br/>nothing covers it"]
  CAP1 --> P1
  W1 --> P1

  P1 -- no --> R404["422 patient not found"]
  P1 -- yes --> P2["Symptoms (ids / free text / onset)<br/>validated before any row is written"]
  P2 --> P3["Doctor is this tenant's, and a<br/>doctor/assistant works for them?<br/>non-disclosing 404"]
  P3 --> LOCK["SELECT ... FOR UPDATE on the doctor row:<br/>count-then-insert is serialised"]
  LOCK --> LOC["Resolve schedule + chamber for the branch.<br/>A named branch is strict (O-P3A6-22);<br/>a retired branch is refused (D-PICK-1)"]
  LOC --> SLOT{"_guard_slot:<br/>is the time inside a published slot,<br/>and is a seat free?"}

  SLOT -- "no slot covers the time" --> R422A["422 no_slot_covers_time /<br/>unscheduled_requires_override"]
  SLOT -- "slot full, no allowance" --> R422B["422 slot_full — names the window<br/>and the capacity"]
  SLOT -- "overbooking asked for, refused" --> R422C["422 overbooking_disabled /<br/>not_in_scope / overbook_limit"]
  SLOT -- "seat available, within<br/>capacity + authorised allowance" --> BLOCK{"_guard_blocked:<br/>inside a blocked period?"}

  BLOCK -- "yes, no override" --> R422D["422 blocked period"]
  BLOCK -- "no, or authorised override" --> WRITE["Insert appointment (BOOKED)<br/>serial + token from the locked count<br/>+ chamber snapshot"]

  WRITE --> SEAT["claim_seat: INSERT into slot_allocations.<br/>UNIQUE (doctor, date, slot, seat) is the<br/>database half of the guarantee"]
  SEAT -- "constraint lost the race" --> R422E["422 slot_full — same vocabulary"]
  SEAT -- "claimed" --> AUDIT["audit appointment.created<br/>(+ appointment.unscheduled_override,<br/>+ appointment.overbooked when used)"]
  AUDIT --> COMMIT(["One commit: appointment + seat<br/>+ symptoms + audit"])
  COMMIT --> REACHED(["Patient holds a slot and a token"])

  REACHED --> ARRIVE{"Did the patient arrive?"}
  ARRIVE -- "no, grace period elapsed" --> NOSHOW["POST /api/v1/appointments/{id}/no-show<br/>appointment.modify → NO_SHOW (terminal)"]
  ARRIVE -- "yes" --> CHECKIN["POST /api/v1/appointments/{id}/check-in<br/>appointment.check_in"]

  CHECKIN --> CHK["One transaction:<br/>1. status → CHECKED_IN (idempotent)<br/>2. allocate_daily_token<br/>3. queue entry 'waiting'<br/>4. audit queue.checkin"]
  CHK --> QWAIT(["In the queue"])

  QWAIT --> CALL["PATCH /api/v1/queue/{id}<br/>action = call / recall<br/>queue.manage, or a doctor calling<br/>own patients under organisation policy"]
  CALL --> QEMPTY{"Called, no answer?"}
  QEMPTY -- yes --> SKIP["action = skip → 'skipped'<br/>(reinsert returns it to waiting)"]
  SKIP --> CALL
  QEMPTY -- "patient present" --> CONSULT["action = start_consultation<br/>queue.consult"]
  CONSULT --> INDOC(["in_consultation"])
  INDOC --> DONE["action = complete_consultation<br/>queue.consult"]
  DONE --> FIN(["Queue entry 'completed'"])
  FIN -. "the appointment's own COMPLETED is<br/>a separate, permissioned status change" .-> APPTDONE(["Appointment COMPLETED"])
```

---

## 4. Appointment state machine (as declared in code)

`backend/appointment/main.py::VALID_TRANSITIONS` is the authority; a transition outside it is a
`422 cannot transition from A to B`. `APPOINTMENT_STATUSES` is derived from that table, so a
status cannot be filterable without being reachable.

```mermaid
stateDiagram-v2
  [*] --> BOOKED: create / walk-in
  BOOKED --> AWAITING_CONFIRMATION
  BOOKED --> CONFIRMED
  BOOKED --> CANCELLED
  BOOKED --> RESCHEDULED
  AWAITING_CONFIRMATION --> CONFIRMED
  AWAITING_CONFIRMATION --> CANCELLED
  AWAITING_CONFIRMATION --> RESCHEDULED
  CONFIRMED --> CHECKED_IN
  CONFIRMED --> CANCELLED
  CONFIRMED --> RESCHEDULED
  CONFIRMED --> NO_SHOW
  CHECKED_IN --> IN_QUEUE
  CHECKED_IN --> IN_CONSULTATION
  CHECKED_IN --> CANCELLED
  CHECKED_IN --> RESCHEDULED
  IN_QUEUE --> IN_CONSULTATION
  IN_QUEUE --> CANCELLED
  IN_QUEUE --> RESCHEDULED
  IN_CONSULTATION --> COMPLETED
  CANCELLED --> [*]
  NO_SHOW --> [*]
  COMPLETED --> [*]
  RESCHEDULED --> [*]
```

Three consequences worth stating, because each is a rule rather than an implementation detail:

1. **`IN_CONSULTATION` has exactly one exit: `COMPLETED`.** There is no
   `IN_CONSULTATION → CANCELLED`; a consultation that has started cannot be cancelled away.
2. **`CANCELLED`, `NO_SHOW`, `COMPLETED` and `RESCHEDULED` are terminal.** A reschedule does not
   edit the original: `reschedule_appointment` sets the original to `RESCHEDULED` (which releases
   its seat through `release_seat`) and creates a **new** appointment carrying
   `rescheduled_from`, in one transaction. The original stays in the history.
3. **Only one path writes `NO_SHOW`** — `POST /api/v1/appointments/{id}/no-show`, a human act
   after the grace period (BR §20).

`APPOINTMENT_ACTIVE_STATUSES = (BOOKED, AWAITING_CONFIRMATION, CONFIRMED, CHECKED_IN, IN_QUEUE)`
is the set that **occupies a seat**. `_apply_status_transition` calls `release_seat` for every
status outside it, which is what keeps `slot_allocations` and the status-based capacity count
from drifting apart.

---

## 5. Queue-entry state machine (as declared in code)

`backend/queuing/main.py::_TRANSITIONS` / `_NEXT_STATUS`. Actions are refusals first: an action
not listed for the current status is a `422`, and each action class has its own capability.

```mermaid
stateDiagram-v2
  [*] --> waiting: appointment check-in / walk-in / queue check-in
  waiting --> called: call
  waiting --> in_consultation: start_consultation
  waiting --> cancelled: cancel
  waiting --> no_show: mark_no_show
  called --> called: recall
  called --> in_consultation: start_consultation
  called --> cancelled: cancel
  called --> no_show: mark_no_show
  skipped --> called: call
  skipped --> waiting: reinsert
  skipped --> in_consultation: start_consultation
  skipped --> cancelled: cancel
  in_consultation --> completed: complete_consultation
  completed --> [*]
  cancelled --> [*]
  no_show --> [*]
```

Capabilities, read from `queue_action`:

| Action | Capability | Notes |
|---|---|---|
| `start_consultation`, `complete_consultation` | `queue.consult` | doctor and above |
| `cancel`, `mark_no_show`, `reinsert` | `queue.manage` | front desk and administrative roles |
| `call`, `recall` | `queue.manage`, **or** a doctor calling under the organisation policy | owner decision D (DEV-1) + MP-08; the own-patient rule is enforced afterwards by `can_access_doctor`, and a foreign entry is a non-disclosing 404 |

`recall` exists so that re-calling a patient who is already `called` is a first-class act, while
`call` from `called` stays a `422` — a retried or duplicated `call` request cannot announce twice.

**What is *not* automatic.** Completing the queue entry does **not** write the appointment's
`COMPLETED`. The appointment status is changed by
`PATCH /api/v1/appointments/{id}/status` under `appointment.modify`. This is by design (two
services, two capability sets) and is why the two state machines are drawn separately rather than
as one merged diagram.

---

## 5b. Technical sequence — the request path

**Status: PARTIALLY IMPLEMENTED.** Every call below exists in the tree and the arrows follow
the routes declared in the named modules. What is *not* asserted here is a single end-to-end
transaction executed against a live database: this task performed no business writes, no
check-in, no call and no announcement (O-P3A6-24 §2.2/§2.3). The diagram is a map of the code,
not evidence that a patient was seen.

Participants are the real service boundaries in `docker-compose.yml` (identity, appointment,
queuing, scheduling, organization) and the browser. Arrows are HTTP unless marked *(SQL)*.

```mermaid
sequenceDiagram
  autonumber
  actor R as Receptionist
  participant B as Browser (Next.js)
  participant I as identity
  participant A as appointment service
  participant S as scheduling
  participant P as PostgreSQL
  participant Q as queuing service
  participant T as Queue terminal

  Note over R,B: Appointment creation
  R->>B: appointments.js → AppointmentCalendar
  B->>B: grid.js slotWindowOf / bucketAppointments<br/>(client availability is advisory)
  B->>I: authenticated request (bearer token)
  I-->>B: principal (org + branch resolved from the token)
  B->>A: GET availability (branch, doctor, date)
  A->>S: published schedule + slot templates
  S-->>A: session windows, capacity
  A-->>B: free seats per slot window
  R->>B: select slot, submit
  B->>A: POST appointment (branch, doctor, slot)
  A->>A: _lock_doctor(doctor_id) — serialises this doctor's bookings
  A->>A: _guard_slot — the slot *window* is charged, not the typed minute
  A->>P: INSERT appointment (SQL)
  A->>P: claim_seat → slot_allocations UNIQUE(seat) (SQL)
  alt seat taken
    P-->>A: unique violation
    A-->>B: 409 slot full (stable refusal)
  else seat claimed
    A-->>B: 201 appointment PENDING/CONFIRMED
  end

  Note over R,A: Arrival and check-in
  R->>B: check in
  B->>A: POST /api/v1/appointments/{id}/check-in
  Note right of B: capability appointment.check_in
  A->>P: INSERT queue_entries(appointment_id) + status CHECKED_IN<br/>+ token + audit, one transaction (SQL)
  Note right of A: the only path where both machines<br/>change inside one transaction
  A-->>B: queue entry + position

  Note over T,Q: Call and announcement
  T->>Q: call / recall (queue.action capability)
  Q->>Q: validate transition (_TRANSITIONS) — refused actions are 422
  Q->>Q: resolve announcement (language, doctor-name policy)
  Q->>Q: resolver picks voice pack (facility → organization → platform → default)
  Q->>T: announcement payload + server-resolved pack identity
  T->>T: signed language attestation
  T-->>Q: delivery row (attested pack id/version)
  Q->>P: INSERT delivery record (SQL)
  Note right of Q: the delivery row is client-attested and is<br/>NOT compared with the server's resolution (O-P3A6-18, open)

  Note over Q,T: Consultation
  Q->>Q: start_consultation (waiting|called|skipped)
  Q->>P: queue status → in_consultation (SQL)
  Q->>Q: complete_consultation — the only exit, to completed
  Q->>P: queue status → completed (SQL)
  Q->>A: appointment status COMPLETED
  Q-->>B: refreshed queue + dashboard counts
```

Two asymmetries the diagram is meant to make obvious:

* **the queue service never writes `Appointment.status`.** The one place both machines change
  inside one transaction is `check_in_appointment`, and it lives in the **appointment** service
  (`POST /api/v1/appointments/{id}/check-in`, `appointment.check_in`), not in queuing;
* **`IN_QUEUE` is declared but not written by any path reviewed here.** `VALID_TRANSITIONS`
  allows `CHECKED_IN → IN_QUEUE` (`main.py:188`), and the *section heading* above
  `check_in_appointment` says "Check-in → IN_QUEUE" (`main.py:1893`) — but the code it
  introduces sets **`CHECKED_IN`** (`main.py:1929-1930`). The heading is a stale comment that
  contradicts its own function, which is how a document written from comments instead of code
  gets this state wrong. The open item stands (§7) and the comment is reported, not edited:
  this task changed no backend file.

## 6. Evidence — where each claim comes from


| # | Claim | Read from |
|---|---|---|
| 1 | Appointment transitions, and that `APPOINTMENT_STATUSES` is derived from them | `backend/appointment/main.py::VALID_TRANSITIONS`, `APPOINTMENT_STATUSES`, `_validate_transition` |
| 2 | The whole booking guard order: tenant patient → symptoms → tenant doctor → doctor scope → row lock → branch → slot → block → seat → audit | `backend/appointment/main.py::create_appointment` |
| 3 | Capacity is charged to the slot **window**, and overbooking raises a bounded ceiling instead of skipping the check | `_guard_slot`, `overbooking.py::overbook_decision`, `common/capacity.py::claim_seat` |
| 4 | The database half of the capacity guarantee is `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)` (+ `UNIQUE (appointment_id)`) | `common/models.py::SlotAllocation`, `docs/architecture/AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` §3.2 |
| 5 | `_apply_status_transition` releases the seat for every non-occupying status | `backend/appointment/main.py::_apply_status_transition` |
| 6 | Check-in writes status + token + queue entry + audit in one transaction, is idempotent, and refuses a second active entry for the same appointment | `backend/appointment/main.py::check_in_appointment` |
| 7 | The queue service never writes the appointment's status; it reads it only to resolve the location snapshot | `backend/queuing/main.py::_rooms_for` (and the absence of any `Appointment.status` write in that module) |
| 8 | Queue actions, next statuses and capabilities | `backend/queuing/main.py::_TRANSITIONS`, `_NEXT_STATUS`, `queue_action`, `_doctor_may_call` |
| 9 | Reschedule = original → `RESCHEDULED` + a new appointment, in one transaction | `backend/appointment/main.py::reschedule_appointment` |
| 10 | `NO_SHOW` has exactly one writer | `backend/appointment/main.py::mark_no_show` |

---

## 7. Open items this document does **not** settle

* **Seat capacity per window is N, not 1** (owner decision Q2). The diagrams therefore show
  `slot_full` as the refusal rather than "a time can hold one patient".
* **Overbooking is disabled by default** and bounded by a platform ceiling (BR §22 / MP-13). The
  diagram shows the authorised-exception branch; it does not suggest overbooking is enabled.
* **The same patient may hold two seats in one capacity-N window.** The cap is per slot, not per
  patient-and-slot pair, and the existing capacity tests book the same patient into one slot
  deliberately (`appointment/tests/test_capacity_integrity.py`). Whether that should be refused
  is a Product Owner decision, recorded as an open item in the O-P3A6-23 implementation report.
* **`IN_QUEUE` is reachable but not written by the paths reviewed here.** `VALID_TRANSITIONS`
  allows `CHECKED_IN → IN_QUEUE`, while `check_in_appointment` writes the queue entry directly and
  leaves the appointment at `CHECKED_IN`. Which path sets `IN_QUEUE`, and when, remains an open
  question rather than a documented step.



