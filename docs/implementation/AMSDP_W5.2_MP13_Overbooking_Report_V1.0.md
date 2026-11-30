# AMSDP — W5.2 / MP-13 Controlled Appointment Overbooking

**Milestone:** W5.2 · **Feature:** MP-13 · **Business Rules Part:** §22, with §17.4,
§23.7–8, §51 and §78
**Status:** **IMPLEMENTED + TESTED (contract), NOT VERIFIED, NOT ACCEPTED**
**Date:** 2026-11-28 · **Version:** 1.0

> Evidence standard (`.clinerules` §7). This report claims **IMPLEMENTED** (the
> code exists and is reachable) and **TESTED** (the named contract tests pass in
> this tree). It does **not** claim VERIFIED (no second independent artefact: no
> browser run, no live API call against a database) and it does **not** claim
> ACCEPTED (the Product Owner has not signed it). The database-backed suite is
> **BLOCKED** — 33 tests, all failing at fixture setup on PostgreSQL
> (`127.0.0.1:5433`, connection refused), environment item **B-5**.

---

## 1. Scope, and what the task asked for

The window asked for controlled overbooking with seven properties: an explicit
elevated permission, a bounded numerical allowance, a defined
organization/branch/doctor/schedule/date scope, mandatory reason capture, actor
and before/after audit records, consistent enforcement across booking,
rescheduling and transfer, and concurrent safety. It also required that the
normal capacity guard stay the default and that existing capacity tests are not
weakened.

Two of those requirements were answered by reading the approved Business Rules
before designing anything, and one of them changed the shape of the whole
implementation (§2 and §4 below).

## 2. Does an approved bounded overbooking rule already exist?

**Yes. BR §22 "Overbooking" is an approved product rule**, not a gap and not a
blank canvas. It is eight numbered clauses, and every one of them is a
requirement this implementation had to meet rather than invent:

| BR §22 clause | What it demands | Where it is implemented |
|---|---|---|
| 22.1 | Overbooking is configurable and **disabled by default** | `DEFAULT_OVERBOOKING_ENABLED = False`; `get_overbooking_config` returns `enabled: False` for every unconfigured organization; the guard is unchanged when nothing is configured |
| 22.2 | Facility Admin configures limits **within Super Admin limits** | `MAX_OVERBOOKING_ALLOWANCE = 5` is a platform constant; `PUT /orgs/{id}/appointment-config` (`org.manage`) rejects any value outside `1..5` |
| 22.3 | Limits may be scoped by doctor, schedule, date, branch/location or model | `overbooking_doctor_ids`, `overbooking_branch_id`, `overbooking_date_from/_to`; the **slot template is the unit** the allowance attaches to, which is where capacity is charged |
| 22.4 | **Only authorized users** may exceed normal capacity | `appointment.overbook`, checked before any database work (`_overbook_gate`) |
| 22.5 | Every overbooking requires a reason and an audit record | Mandatory reason (≥ 3 chars) and one `appointment.overbooked` event with actor, role, reason, `before` and `after` |
| 22.6 | Distinguish normal capacity from additional capacity | `appointments.is_overbook` + `overbook_reason`; the seat number itself runs past the published capacity; `before`/`after` carry `normal_capacity`, `allowance` and `extra_used` |
| 22.7 | Cannot bypass tenant isolation or create an invalid slot/serial assignment | The organization comes from the token; a foreign doctor is a non-disclosing 404; the policy scope is validated against this tenant's own doctors and branches |
| 22.8 | If disabled or the limit is reached, reject with a clear explanation | Three distinct refusal prefixes — `overbooking_disabled`, `overbooking_not_in_scope`, `overbook_limit` — each naming the capacity and the next step |

Two further approved sentences made the scope explicit rather than inferred:

* **BR §17.4** — a transfer destination needs "permitted availability/capacity
  **unless authorized overbooking applies**". Transfers are therefore part of the
  rule, not an afterthought.
* **BR §23.7–8 and §51** — capacity is validated atomically at save time and
  "concurrent bookings cannot exceed capacity except through authorized
  overbooking". That clause is what forbids the obvious-but-wrong
  implementation (a boolean that skips the check) and forces the one chosen here
  (§6).

**What the Business Rules do not specify** is recorded in §10 as open Product
Owner decisions rather than guessed at: whether the capability is delegable, what
the numeric platform ceiling should be, whether a walk-in registration may use
the allowance, and what the interface for exercising the override should be.

---


## 3. What was implemented

### 3.1 The decision module (new, database-free)

`backend/appointment/overbooking.py` holds every rule, and imports no FastAPI, no
SQLAlchemy and no database:

| Function | Purpose |
|---|---|
| `effective_capacity(capacity, reserved)` | the bookable capacity: published capacity minus the walk-in reserve, never below one — the arithmetic `_guard_slot` has always used, lifted so the allowance and the check cannot drift |
| `resolve_allowance(cfg, doctor, branch, date)` | `(allowance, reason)`; `0` when disabled, out of scope, or the policy is malformed |
| `overbook_decision(normal, booked, allowance)` | the single arithmetic: `limit = normal + allowance`, the seat this booking takes, `extra_used`, `extra_remaining`, `is_overbook` |
| `scope_label(cfg)` | the audit-friendly scope sentence |
| `disabled_message` / `out_of_scope_message` / `limit_message` / `refusal_message` | BR §22.8 explanations, each quoting the number that applies |

The numeric bounds live in `backend/common/config.py`
(`DEFAULT_OVERBOOKING_ENABLED`, `DEFAULT_OVERBOOKING_ALLOWANCE`,
`MAX_OVERBOOKING_ALLOWANCE`) and are re-exported by the service module, so there
is exactly one authority for a configuration limit — the same arrangement the
sibling `MAX_UNSCHEDULED_DAILY_LIMIT` already uses.

### 3.2 The guard: a raised ceiling, never a skipped check

`_guard_slot` gained one optional argument:

```python
def _guard_slot(..., appointment_type="scheduled", overbook: Optional[dict] = None)
```

Three outcomes, and the default is the first:

1. **`overbook is None`** (every caller that does not ask) — the pre-existing
   `slot_full` refusal, **byte for byte**:
   `slot_full: capacity {effective} reached for the {start}–{end} slot ({booked} booked, 0 free) — choose another slot`.
   The frontend still maps that exact string.
2. **an authorised allowance** — the ceiling becomes `effective + allowance`; the
   guard returns the slot with `claim_capacity = limit` and an `overbooking`
   block, and `_claim_seat` claims against **that** number.
3. **requested but not permitted** — the §22.8 refusal that names the reason, well
   before any row is written.

`_claim_seat` reads `claim_capacity` **only when it is present**:

```python
capacity = ((slot or {}).get("claim_capacity")
            or (slot or {}).get("max_patients") or 1)
```

so an ordinary booking claims against the published capacity exactly as before.
This is the whole of the "concurrency" design (see §6).

### 3.3 Three paths, one rule

| Path | Gate (before any database work) | Plan | Record |
|---|---|---|---|
| `POST /api/v1/appointments` | `_overbook_gate(..., action="booking")` | `_overbook_plan(...)` | `_apply_overbooking(..., path="create")` |
| `POST /api/v1/appointments/{id}/reschedule` | `... action="rescheduling"` | same, resolved for the **destination** doctor/branch/date | `path="reschedule"` |
| `POST /api/v1/appointments/{id}/transfer` | `... action="transferring"` | same, resolved for the **receiving** doctor/branch/date | `path="transfer"` |

All three request models gained one field, `override_overbook: bool = False`. The
allowance is **never** taken from the request: it is read from the organization's
configuration and resolved for that doctor, branch and date.

An `unscheduled` appointment cannot also request overbooking: it already draws on
a different bounded pool (`unscheduled_daily_limit`), and asking for two
allowances for one seat is refused with an explanation rather than silently
honoured.

### 3.4 The record (BR §22.5, §22.6)

Every overbooking writes, inside the booking transaction:

* `appointments.is_overbook = True` and `appointments.overbook_reason`;
* exactly one audit event `appointment.overbooked` with
  `before = {normal_capacity, booked, allowance, scope}` and
  `after = {appointment_id, doctor_id, appointment_date, start_time, seat, limit, extra_used, allowance_remaining, path}`,
  plus `actor_id`, `actor_role` and `reason`.

The ordinary `appointment.created` / `appointment.rescheduled` /
`appointment.transferred` events also gained `is_overbook`, so a reader of the

---

## 4. The permission: a name, not a new privilege

BR §22.4 requires that exceeding capacity be authorised. No existing capability
means that, so `appointment.overbook` is a new **name**. It is deliberately *not*
a new kind of authority, and the matrix needed **no edit** to add it:

| Role | Holds `appointment.overbook`? | Why |
|---|---|---|
| `receptionist` | **No** | holds explicit capabilities only (`appointment.create`, `appointment.modify`, `appointment.check_in`, `appointment.create_unscheduled`, …) and no `appointment.*` wildcard |
| `doctor` | **No** | explicit list only |
| `assistant` | **No** | explicit list only |
| `branch_admin` | Yes | holds `appointment.*`, and is the role BR §22.2 says configures the limit |
| `org_admin` | Yes | holds `appointment.*` |
| `super_admin` | Yes | holds `appointment.*`; BR §22.2's platform ceiling authority |

The split is the one the Business Rule assumes: **the person who books cannot
overbook; the administrator who sets the limit can.** The rule is enforced
server-side by `require_permission` plus `_require_capability`, before any lookup,
so an unauthorised request cannot even learn whether an appointment exists.

**No privilege was invented to enable a UI.** The capability was *not* added to
`DELEGABLE_CAPABILITIES` (the closed list of per-person grants), because BR §22.4
does not say a facility may delegate it — see **O-W5.2-2**.

## 5. The policy surface: reused, not multiplied

BR §22.2 needs an administrative write path; one already existed for the sibling
override. `PUT /api/v1/orgs/{org_id}/appointment-config` (`org.manage`,
already audited with before/after) gained six optional fields:

```json
{"overbooking_enabled": true, "overbooking_allowance": 2,
 "overbooking_doctor_ids": ["doc-1"], "overbooking_branch_id": "br-1",
 "overbooking_date_from": "2026-12-01", "overbooking_date_to": "2026-12-31"}
```

* `null` means *leave unchanged*; an empty list / empty string is the explicit way
  to **clear** a scope dimension.
* Validation: allowance `1..5`; dates `YYYY-MM-DD` and not reversed; a doctor or
  branch that is not **this organization's** is a 422, never a silently inert
  scope (BR §22.7).
* **A merge hazard was found and closed while implementing this.** The existing
  `merge_appointment_config` rebuilds the `appointment_config` block from the
  *known unscheduled keys*, so a later edit of `unscheduled_daily_limit` would
  have silently erased an administrator's overbooking policy. The endpoint now
  writes the full `overbooking_*` set on every update, carrying unchanged values
  forward, and a test asserts the property
  (`test_changing_the_unscheduled_limit_does_not_erase_the_overbooking_policy`).
* `GET` publishes the policy through the same reader the booking path uses, plus
  `max_allowance`, so the view cannot advertise a limit that is not in force.

## 6. Concurrency: why the allowance cannot be raced

The naive implementation — a boolean that skips the capacity check — would break
BR §23.7, because two requests could both pass a check that is never enforced
again. This implementation raises a **number** instead:

1. the guard computes `limit = effective_capacity + allowance`;
2. the guard returns `claim_capacity = limit` with the slot;
3. `claim_seat` asks for a free seat in `1..limit`;
4. the database's `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)` on
   `slot_allocations` still refuses two transactions the same seat.

So the ceiling is enforced by the same constraint that has always enforced
capacity; overbooking only tells it a larger ceiling. Seats are handed out in
order, so seat `capacity + allowance` is the last bookable one and the numbering
has no gap a request could jump into.

The concurrency claim is **tested twice**: arithmetically in
`test_concurrent_claims_cannot_exceed_the_permitted_capacity` (contract suite,
passing today) and with two real threads in
`test_two_simultaneous_overbookings_cannot_both_take_the_last_surplus_seat`
(database suite, **blocked on B-5**).

## 7. Schema, migration, and what was *not* changed

Migration `b8e4c1a7d930_add_appointment_overbooking`, chained on the W5.1 head
`f2c8d1a4b907`, adds two **additive** columns to `appointments`:

| Column | Type | Why |
|---|---|---|
| `is_overbook` | `Boolean NOT NULL DEFAULT false` | BR §22.6: make additional capacity distinguishable, and keep every historical row truthfully "normal capacity" |
| `overbook_reason` | `String(200)` | BR §22.5: the reason on the row it excused |

Forward-only and idempotent (`has_table` / `get_columns` guards, one
`add_column` per missing column). **Not applied to any database** — no PostgreSQL
was reachable.

Deliberately unchanged: `slot_allocations` and its uniqueness (the guarantee
§6 rests on), the `slot_full` message text, the walk-in reserve arithmetic, and
every existing capacity test.


---

## 8. Tests and evidence (real results, this tree)

### 8.1 Contract suite — PASSED

`backend/tests/test_overbooking_contract.py` — **54 tests, 54 passed, 0.74 s**
(`.venv\Scripts\python.exe -m pytest backend/tests/test_overbooking_contract.py -q`).

It proves: the default is disabled; the allowance is clamped to the platform
ceiling; a zero/negative/`"many"`/float allowance cannot become unlimited or
raise; a truthy string cannot switch the feature on; a malformed block never
raises; an unreadable date bound **disables** the allowance instead of widening
it; doctor/branch/date scoping positive and negative (inclusive bounds,
open-ended windows, combined dimensions); the arithmetic `limit = capacity +
allowance` over a matrix of capacities and allowances; the simulated concurrent
claim sequence fills exactly `capacity + allowance` seats with no duplicate and no
gap; the capability matrix (booking roles no, administrative roles yes, unknown
roles nothing); the three refusal messages are distinct, prefixed and quote their
numbers; the three routes each pass an allowance and gate before
`SessionFactory()`; the pre-existing `slot_full` text is untouched; the model and
migration declare the two columns, the migration chains onto the W5.1 head, and
`SlotAllocation`'s unique seat constraint is unchanged.

Two genuine defects were found *by* these tests and fixed rather than asserted
around:

1. `get_overbooking_config({"appointment_config": ["nonsense"]})` raised
   `AttributeError` — a corrupt block would have made booking answer 500. It now
   falls back to *disabled*.
2. `_iso_day` returned a 10-character slice of anything, so `"31/12/2026"` became
   a usable bound. It now parses, and an unparseable **configured** bound marks
   the policy `invalid`, which disables the allowance (fail closed, never widen).

### 8.2 Database suite — BLOCKED (B-5), 33 tests

`backend/tests/test_overbooking_api.py` — **33 tests, 33 errors in 81.91 s**, every
one at fixture setup:

```
engine = Engine(postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp)
dsn = 'host=127.0.0.1 dbname=amsdp user=amsdp port=5433'
```

They are **errors, not skips**: a skipped test would let this report claim a
coverage it does not have. The 33 cases cover, per the window's requirement 9:
ordinary capacity rejection (positive and negative), authorised bounded overrides
(booking, reschedule, transfer), an exhausted allowance, unauthorised overrides
(403 before any row), missing/blank reasons, disabled policy, doctor/branch/date
scope (each negative and one positive), tenant isolation (foreign doctor 404;
another organization's policy 404; a policy write cannot scope a foreign doctor),
two-thread concurrency, and the policy endpoint's own authorisation, bounds,
validation and audit.

### 8.3 Frontend — PASSED

* `frontend/tests/overbooking-refusal.test.mjs` — **6 tests, 6 passed**.
* `cd frontend && npm test` — **645 tests, 643 passed, 0 failed, 2 skipped**
  (previously 639/637/0/2: +6 new). One existing guard needed a deliberate update:
  `appointment-booking-feedback.test.mjs` asserts the number of refusal codes
  (17), so adding three codes required bumping it to 20 **with the reason written
  in the test** — the per-code dictionary assertions above it are unchanged and
  still cover every code.
* `cd frontend && npm run build` — **Compiled successfully**.

The three new bilingual refusal sentences (`aptErrOverbookLimit`,
`aptErrOverbookDisabled`, `aptErrOverbookScope`) exist in both `bn` and `en`, and
each carries a next step rather than a restatement of the fault (BR §22.8).

### 8.4 A route probe that needs no database

With no PostgreSQL reachable, the two surfaces were still probed in-process
(`TestClient`, no fixtures, no session), which proves the routes are mounted and
that authentication is enforced **before** any database work:

```
POST /api/v1/appointments                     -> 401 {'detail': 'authentication required'}
PUT  /api/v1/orgs/acme/appointment-config     -> 401 {'detail': 'authentication required'}
GET  /api/v1/orgs/acme/appointment-config     -> 401 {'detail': 'authentication required'}
```

`app.openapi()` renders for both services, with `override_overbook` present on
all three appointment request models and the six `overbooking_*` fields on
`AppointmentConfigUpdate` — a schema-level check that needs no database.

### 8.5 Not weakened

The existing capacity tests were **not touched**: `test_capacity_is_enforced_per_slot`,
`TestCapacityAtomicity`, `TestRescheduleCapacity`, and the frontend
`appointment-booking-feedback` assertions still run against the default path,
which is unchanged (§3.2). The audit-and-roadmap document warned that MP-13
"will require amending existing capacity tests"; that is **not** what happened
here, because the guard was extended rather than relaxed.


---

## 9. Frontend

A booking dialog cannot yet *request* an overbooking (see **O-W5.2-4**), but it
must not mis-explain one: the three refusals are mapped in
`lib/calendar/booking.js` (`overbookDisabled`, `overbookScope`, `overbookLimit`)
ahead of the general `slot_full` marker, and a 403 for the missing capability maps
to the ordinary permission refusal. `pages/queue.js`, `pages/appointments.js` and
every other page were left alone — no UI control was invented for an authority no
staff role currently holds.

## 10. Open Product Owner decisions

**O-W5.2-1 — Is the capability delegable?** BR §22.4 says "only authorized users"
but does not say whether a Facility Admin may grant `appointment.overbook` to a
named receptionist. Today only `branch_admin` / `org_admin` / `super_admin` hold
it, and `DELEGABLE_CAPABILITIES` was **left untouched**. The narrower reading was
chosen (fail closed) and is asserted by
`test_the_capability_is_not_grantable_while_that_decision_is_open`.

**O-W5.2-2 — What is the platform ceiling?** `MAX_OVERBOOKING_ALLOWANCE = 5` was
chosen as a small, explicit number in the same spirit as the sibling
`MAX_UNSCHEDULED_DAILY_LIMIT = 100`, because BR §22.2 requires *a* Super Admin
limit to exist. The owner may set a different number; it is one constant.

**O-W5.2-3 — May a walk-in registration use the allowance?** BR §22 does not
distinguish sources. Overbooking was wired into the three paths the window named
(booking, reschedule, transfer); a walk-in registration that arrives at a full
slot is still refused by the unchanged guard. If walk-ins should also be able to
use it, `WalkInCreate` needs the same flag — a deliberate decision, not an
oversight.

**O-W5.2-4 — What interface should exercise the override?** No page offers the
control today, so overbooking is reachable only through the API. BR §22 does not
say who sees the button; adding one without that decision would present an
authority to staff who do not hold it.

**O-W5.2-5 — Appointment-model scoping.** BR §22.3 lists "appointment model"
among the possible scope dimensions. Slots are published per template with one
capacity, and the allowance attaches to that capacity, so models were not added as
a scope dimension; doctor, branch and date are. If per-model limits are required,
that is a scheduling-model change rather than an overbooking one.


---

## 11. Governance and Skill Compliance

**Applicable governance documents (read this session, per `.clinerules` §4/§12):**

| Document | Used for |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §16–§23 (read at source), §51, §78 | the authority for §22's eight clauses, §17.4's transfer sentence and §23.7–8's concurrency clause |
| `.clinerules` §1–§12 | precedence, non-negotiables, evidence standard, execution boundaries, documentation placement |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | document navigation (read first; updated in this task, §12) |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | work-package evidence (updated, §28) |
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` | the W5.2 block (updated) |
| `docs/implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md` | the house pattern for a contract suite, a blocked database suite and a route probe |
| `docs/implementation/AMSDP_Remaining_Features_Audit_and_Implementation_Roadmap_V1.0.md` | the recorded warning that MP-13 means touching a tested invariant |
| `ai_factory/docs/agent-rules/` | **not applied**: no rule there governs capacity policy; adapting them would have added requirements the Business Rules do not contain |

**Skills:** none installed (`.clinerules` §5) — no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/` package exists. No skill was used and none is
claimed.

**Non-negotiables observed:**

* No secret, token or credential was read, logged or quoted.
* Authorisation is server-side and decided **before** any lookup; the organization
  comes from the token, never from the request.
* A foreign tenant/branch answer is a **404**, never a 403.
* One tenant key: `organization_id`.
* The audit trail is append-only; the overbooking event is one row added, and no
  existing row was rewritten.
* Denials are recorded by the existing denial middleware, not swallowed.
* One forward-only, idempotent migration, unapplied.
* No capability is claimed unverified: this report says IMPLEMENTED + TESTED
  (contract), NOT VERIFIED, NOT ACCEPTED.

**Execution boundaries:** no database was reached; no service was started,
restarted or deployed; no migration was run anywhere; nothing was committed,
pushed, reset or cleaned; the Ubuntu demo database was not touched.

**Written to:** `docs/implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md`
(`.clinerules` §11 — implementation subfolder, new filename, no collision).

## 12. Files touched

| File | Change |
|---|---|
| `backend/appointment/overbooking.py` | **new** — the decision module |
| `backend/appointment/main.py` | `_guard_slot(overbook=)`, `_claim_seat` ceiling, `_overbook_gate`, `_overbook_plan`, `_apply_overbooking`, three routes, three schemas, `_appt_to_dict` |
| `backend/common/config.py` | `DEFAULT_OVERBOOKING_*`, `MAX_OVERBOOKING_ALLOWANCE`, `get_overbooking_config`, date-bound parsing |
| `backend/common/models.py` | `Appointment.is_overbook`, `Appointment.overbook_reason` |
| `backend/alembic/versions/b8e4c1a7d930_add_appointment_overbooking.py` | **new** — additive, idempotent, chained on `f2c8d1a4b907` |
| `backend/organization/appointment_config.py` | six policy fields, validation, merge-safety, audit before/after |
| `backend/tests/test_overbooking_contract.py` | **new** — 54 tests, passing |
| `backend/tests/test_overbooking_api.py` | **new** — 33 tests, blocked on B-5 |
| `frontend/lib/calendar/booking.js` | three refusal markers + codes |
| `frontend/lib/i18n.js` | three sentences × `bn`/`en` |
| `frontend/tests/overbooking-refusal.test.mjs` | **new** — 6 tests, passing |
| `frontend/tests/appointment-booking-feedback.test.mjs` | refusal-code count 17 → 20, with the reason recorded |
