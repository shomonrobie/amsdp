# AMSDP — W5.1 / MP-09 Priority Management — Implementation Report

**Document:** `docs/implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md`
**Task:** `AMSDP-W5.1-MP09-PRIORITY-2026-11-28`
**Date:** 28 November 2026
**Status:** **IMPLEMENTED + TESTED (contract, database-free) — NOT VERIFIED.**
The behavioural suite is written and **BLOCKED** by environment item **B-5** (no PostgreSQL on this host), exactly
as the W4.4 and W4.5 reports recorded for their own database-dependent halves. Nothing in this package was exercised
against a live service, a browser session or a database.

---

## 1. What the package asked for

The Master Implementation Programme, **W5.1 / MP-09**, lists eight items. Each is answered below with the artefact
that satisfies it, or with the reason it is not satisfied.

| # | Requirement | Where it is answered | State |
|---|---|---|---|
| 1 | Inspect queue model, ordering, capability model, audit conventions | §2 | **done** |
| 2 | Implement priority state and safe ordering semantics | §4, §5 | **done** |
| 3 | A server-side permission/capability for priority management | §3 | **done — an existing capability, no new permission** |
| 4 | API to assign/remove priority with a bounded reason | §5 | **done** |
| 5 | Append-only before/after audit with actor identity | §5.3 | **done (code); rows unread — B-5** |
| 6 | Staff UI controls and clear indication where permitted | §6 | **done (source + build + rule tests)** |
| 7 | Priority must not bypass tenant, doctor, branch or clinical-safety boundaries | §5.4 | **done (code + contract); 403/404 paths unrun — B-5** |

---

## 2. What was read before anything was written

Only the files that decide the answer were read, in this order:

| File | What it settled |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §26–§28 | "authorized priority entries" are a queue content type (§26); a manual queue change records previous/new position, actor, timestamp and reason (§27.2); §28.1 Super Admin defines the options, §28.2 Facility Admin assigns permissions, §28.3 authorised staff assign/remove, §28.4 it is audit-logged, **§28.5 AMSDP does not assess or triage clinical urgency**, §28.6 priority reorders *only* per facility policy and authorised action |
| `backend/common/models.py` (`QueueEntry`, `QueueSequence`, `Appointment`) | the row already carries `status_history` and `position_history` JSON; position is a per-doctor daily integer |
| `backend/queuing/placement.py` | the house pattern for a position change: `_shift_from` shifts affected rows, appends to `position_history`, writes one `queue.reposition` audit row per moved row |
| `backend/queuing/recovery.py` | `_scoped_entry` (lock + org + branch + doctor scope → non-disclosing 404) |
| `backend/queuing/main.py` | `_entry_to_dict`, `get_queue` (`order_by(QueueEntry.position)`, doctor/assistant scoping, branch filtering), `queue_action`, `reorder_queue` |
| `backend/queuing/displays.py` | the MP-46 denial pattern: capability decided inside the route, one row, `DOMAIN_DENIAL_HEADER`, no duplicate generic row |
| `backend/common/permissions.py` | the approved matrix: `queue.reorder` (receptionist, branch_admin, org_admin), `queue.reposition`/`queue.recover` (doctor), `DELEGABLE_CAPABILITIES` |
| `backend/common/config.py`, `backend/organization/walk_in_config.py` | the facility-policy pattern: closed platform set, `org.manage` writes, audited before/after, malformed values fall back |
| `frontend/pages/queue.js`, `queue-settings.js`, `lib/queue/walk-in-config.js`, `lib/i18n.js`, `components/ui/ConfirmDialog.js` | the staff-side conventions: `can()` gates, `ConfirmDialog` with `requireReason`, one i18n dictionary in two languages |
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` §W5.1 | the eight requirements above |

Two source facts changed the design before a line was written:

1. **There is no second ordering authority anywhere in the queue.** The staff list, the public board
   (`queuing/display.py`, `order_by(Doctor.name, QueueEntry.position)`) and the patient tracking page all read
   `position`. A `priority` sort key would have made the board and the desk disagree — so priority writes a
   **position** or writes nothing, and never adds an `ORDER BY`.
2. **`queue.reorder` is the capability that already means "change the order of this queue".** Inventing
   `queue.priority` would have added vocabulary the business rules never approved (§3).

---

## 3. The capability decision — an existing capability, and why

BR §28 is explicit about *who decides* and silent about *what the capability is called*. The programme asks for
"a server-side permission/capability"; the instruction for this wave is not to introduce a new permission where an
approved one already covers the operation.

**`PRIORITY_CAPABILITY = "queue.reorder"`.** A priority flag does one thing: it changes where a patient sits in the
queue. That is the operation `queue.reorder` governs, and the matrix already answers the question:

| role | `queue.reorder` | may assign/remove priority |
|---|---|---|
| receptionist | yes | **yes** |
| branch_admin | yes | **yes** |
| org_admin | yes | **yes** |
| doctor | no (`queue.reposition`, `queue.recover` only) | **no** — 403 |
| assistant | no | **no** — 403 |
| super_admin | via `queue.*` | **yes** |

Consequences, stated rather than hidden:

* **No new capability, no matrix edit, no `DELEGABLE_CAPABILITIES` entry.**
  `tests/test_queue_priority_contract.py` asserts that no capability in any role list contains the word `priority`,
  so the feature cannot quietly grow one.
* **A doctor cannot prioritise, even their own patient.** That is the matrix's existing answer for reordering, not a
  rule invented here. If the owner wants doctors to prioritise their own patients, that is a **matrix change** or a
  per-facility grant — an owner decision, recorded as **open item O-W5.1-1** instead of being smuggled in.
* **BR §28.1/§28.2's "Super Admin defines / Facility Admin assigns"** is answered the way every other capability is:
  the administrator decides who holds the role, and staff-level grants widen the same capability via
  `check_granted`. A *separable* per-facility priority grant would be new vocabulary and needs approval.


---

## 4. The state and the ordering semantics

### 4.1 State — five additive columns on `queue_entries`

| Column | Type | Meaning |
|---|---|---|
| `priority_level` | `Integer NOT NULL DEFAULT 0` | `0` none, `1` priority. **Not a scale** — BR §28.5 |
| `priority_reason` | `String(200)` | the bounded reason the assigning actor recorded |
| `priority_set_at` | `TIMESTAMPTZ` | when the flag last changed (kept after removal) |
| `priority_set_by` | `String` | who changed it (kept after removal) |
| `priority_history` | `JSON` | append-only `{action, level, reason, actor, role, position, previous_position, policy, at}` |

`priority_history` mirrors the existing `status_history`/`position_history` convention, and is what makes removal
readable: the assignment survives the clearing.

**Migration** `backend/alembic/versions/f2c8d1a4b907_add_queue_entry_priority.py` —
`down_revision = 'e1b7c4a9d236'`, the head reported by `alembic heads` in this window. Forward-only, idempotent
(each column is added only when `inspector.get_columns` does not already list it), and additive: no table, no index,
no existing column, no row is touched. Historic rows read as `priority_level = 0`, which is the truthful reading —
they were never prioritised. **The migration has not been applied to any database** (§8).

### 4.2 Ordering — one authority, two behaviours

`POSITION` remains the only thing the queue is ordered by. The facility chooses what a priority flag *does*:

| `queue_config.priority_policy` | Behaviour |
|---|---|
| `front_of_queue` (**default**) | the entry moves to the **end of the existing priority block** — ahead of everyone not prioritised, behind the emergencies already recorded — through the ordinary position path: `position_history` appended, one `queue.reposition` audit row per row that shifts |
| `flag_only` | the flag and the reason are recorded and **nobody moves** |

Why the end of the block and not the very front: a new priority should not leapfrog a patient who was recognised as
an emergency two minutes earlier. Two emergencies keep the order they were recognised in, which is the only reading
of "priority" that survives a second caller.

Why the move is not a renumbering: the queue legitimately has gaps (a cancelled entry leaves a hole). The shift
arithmetic is the same one `placement._shift_from` and `recovery._renumber` use, and
`tests/test_queue_priority_contract.py::test_plan_move_keeps_a_gapped_queue_gapped_and_unique` pins that the result
is unique and order-preserving on a gapped queue.

**Removal does not move the patient.** BR §27.4 forbids a queue action from silently changing what came before it,
and §27.6 keeps position, status, appointment time and token as separate concepts. Clearing the flag restores no
remembered position: that would be an unauthorised reorder performed by whoever clicked *remove*. A staff member who
wants the row moved uses the reorder/reposition action, which is authorised and audited on its own terms.

### 4.3 The facility policy, and how a facility sets it

`common/config.py` gains `PRIORITY_POLICIES = ("front_of_queue", "flag_only")`,
`DEFAULT_PRIORITY_POLICY = "front_of_queue"` and `get_priority_policy(org_config)`, which returns the stored value or
the default **without raising** for a missing, unknown or non-string value — a corrupt config block must never make
assigning priority answer a 500, and must never silently promote a facility to a behaviour nobody chose.

The policy is written through the existing facility queue-policy route
(`PUT /api/v1/orgs/{org_id}/walk-in-config`, `org.manage`, audited `walk_in_config.updated` with before/after) as a
new validated field `priority_policy`; the read view publishes it (`queue_config.priority_policy`) so the screen,
the route and the audit trail cannot disagree. The route keeps its historic name (renaming it would break every
caller for a cosmetic gain) and its `queue_config` block now carries both facility queue decisions.


---

## 5. The API — one route, two actions

`backend/queuing/priority.py` (23 565 B / 493 lines), mounted by `queuing/main.py` as part of the queue service.

### 5.1 `POST /api/v1/queue/{entry_id}/priority`

```json
{ "action": "assign" | "remove", "reason": "chest pain, doctor notified" }
```

| Case | Answer |
|---|---|
| caller lacks `queue.reorder` | **403** `insufficient permissions` — decided **before** the lookup |
| entry belongs to another tenant / branch / doctor | **404** `queue entry not found` (identical text for all three) |
| entry is not `waiting`/`called`/`in_consultation`/`skipped` | **422** `cannot manage priority for a <status> entry` |
| `assign` on an already-prioritised entry | **422** `entry is already prioritised` |
| `remove` on an entry that is not prioritised | **422** `entry is not prioritised` |
| reason missing / blank / < 3 / > 200 / multi-line | **422** with the specific message |
| success | **200** with the entry's priority fields, new `position`, `priority_policy`, `moved_rows` |

A success payload (additive to the queue row):

```json
{ "id": "…", "queue_entry_id": "…", "token": "P-003", "position": 1, "status": "waiting",
  "priority": true, "priority_level": 1, "priority_reason": "chest pain, doctor notified",
  "priority_set_at": "2026-11-28T…", "priority_set_by": "…",
  "priority_history": [ { "action": "assign", "level": 1, "reason": "…", "actor": "…",
                          "role": "receptionist", "position": 1, "previous_position": 3,
                          "policy": "front_of_queue", "at": "…" } ],
  "priority_policy": "front_of_queue", "moved_rows": 3 }
```

One route rather than two: the assign and the remove share the gate, the scope checks, the reason rule and the audit
shape, and a second route would be a second place for them to drift apart (the repo's own convention — see
`PATCH /api/v1/queue/{entry_id}` with an `action` field).

### 5.2 The bounded reason

`normalise_reason` strips, refuses a blank value, refuses anything shorter than 3 or longer than 200 characters, and
refuses a string containing CR, LF, TAB or NUL — a multi-line reason would let a caller forge the shape of a log line,
and the reason is copied into an append-only audit row. `parse_action` refuses anything that is not `assign`/`remove`
by name. Both raise `ValueError` with the caller-facing text the route returns as 422.

### 5.3 Audit

| Action | When | `before` | `after` |
|---|---|---|---|
| `queue.priority.assign` | every successful assign | `{priority_level, priority_reason, position}` | `{priority_level, priority_reason, position, policy, status, moved_rows}` |
| `queue.priority.remove` | every successful remove | as above | as above |
| `queue.reposition` | **per row that shifts** | `{position}` | `{position}` |
| `queue.priority.denied` | every refused request | — | `{status, capability: "queue.reorder", request: "<why>"}` |

Every row carries `actor_id`, `actor_role`, `organization_id`, `branch_id` (the entry's stored branch for a resolved
target, the caller's own branch otherwise), `target_type="queue_entry"`, `target_id` and the **reason the caller
gave**. The rows are append-only; nothing in this package updates or deletes an audit row.

**One denial, one row.** `_denied()` writes its row and then raises with `DOMAIN_DENIAL_HEADER` set, which
`common/denial_audit.py` strips and uses to skip its generic `request.denied` row — the contract MP-46 established.
If the row cannot be written the header is omitted, so the generic recorder still leaves the denial visible.

### 5.4 Isolation, in the order that matters

1. **Capability first.** `_require_reorder()` runs before any lookup, so a caller without `queue.reorder` cannot tell
   a foreign id from an unknown one — the endpoint is not an existence oracle.
2. **Tenant from the token.** The lookup filters `organization_id == auth.organization_id`; a foreign id is
   indistinguishable from a missing one.
3. **Branch from the stored row.** `branch_accessible(auth, entry.branch_id)` — not from the request body.
4. **Doctor scope.** A `doctor`/`assistant` must satisfy `auth.can_access_doctor(entry.doctor_id)`; a missing
   assignment fails closed.
5. **Queue scope for the move.** The active queue is read by `organization_id + doctor_id + date` — the same scope
   token allocation uses — so a move never collides with rows the caller cannot see.
6. **No cross-cutting write.** Nothing touches the `Appointment` row, its `appointment_date`, `start_time`,
   `serial_number`, `token_number` or `status`; no token is allocated; no capacity is consumed.


---

## 6. The staff interface

### 6.1 `frontend/lib/queue/priority.js` (4 415 B / 102 lines)

The rules the screens need, React-free and therefore assertable without a browser: `PRIORITY_ACTIONS`,
`PRIORITY_POLICIES`, `DEFAULT_PRIORITY_POLICY`, `MIN_REASON`/`MAX_REASON` (mirrors of the server's), `priorityPath`,
`isPrioritised`, `priorityActionFor`, `priorityToggleKey`/`priorityTitleKey`/`priorityMessageKey`, `priorityReason`,
`priorityBody` (validates the reason exactly as the server does), `readPriorityPolicy`, `policyChoices`.

The reason bounds are duplicated on purpose: they are a *usability copy* of a server rule, and the server re-checks
every request. If the two ever disagree, the server is right and the screen shows its 422.

### 6.2 `frontend/pages/queue.js`

* a **Priority** column rendering `badge badge-warn` for a prioritised row (`data-testid="priority-badge"`); the
  badge's `title` carries the recorded reason for a caller who holds `queue.reorder`, and the generic explanation for
  everyone else — the reason is staff-facing operational text, not something to publish to every viewer;
* a **toggle** in the actions cell (`data-testid="priority-row"`) gated on `can('queue.reorder')`, caption from
  `priorityToggleKey` (Priority / Remove priority);
* a `ConfirmDialog` with **`requireReason`** for both directions, whose message states what the action will do
  (moved to the end of the priority block, or flag cleared and position kept);
* the reason is validated locally first and the server's refusal is surfaced verbatim (`Priority failed: …`), never
  swallowed;
* the queue is reloaded after a write because the policy may have moved the row.

### 6.3 `frontend/pages/queue-settings.js` and `lib/queue/walk-in-config.js`

The facility's priority policy sits beside the walk-in placement policy it shares a config block with: two radios
(`front_of_queue` / `flag_only`) with a one-line consequence each, disabled without `org.manage`, saved with the
**changed fields only** so a no-op writes no audit row, and refused locally if the value is not an approved policy.
`readView`/`draftFrom`/`pendingChanges` gained `priorityPolicy` and `priority_policy`, defaulting to the server's
default so a payload that does not carry the field is never mistaken for a change.

### 6.4 Deliberate non-inventions on the patient-facing side

The **public board** (`GET /api/v1/queue/display/{org}/{branch}`) is unauthenticated and publishes no per-patient
flag. It shows *who is being served and how many are waiting*, and its order already reflects the priority move
because it reads `position`. Publishing "this token is an emergency" to a corridor screen is a clinical disclosure
the business rules never asked for (`§28.5`), and "subject to permissions" cannot apply to a screen with no
permissions — so the flag is staff-facing and the board is unchanged. If the owner wants a public priority marker,
it is a one-field change and an explicit product decision (**open item O-W5.1-2**).

### 6.5 i18n

Twenty-one keys added to **both** languages in `frontend/lib/i18n.js` (`priority`, `priorityBadge`, `priorityAssign`,
`priorityRemove`, `priorityTitleAssign`, `priorityTitleRemove`, `priorityMsgAssign`, `priorityMsgRemove`,
`priorityHint`, `priorityReasonRequired`, `priorityReasonShort`, `priorityReasonLong`, `priorityReasonOneLine`,
`priorityPolicy`, `priorityFrontOfQueue`, `priorityFlagOnly`, `priorityHintFront`, `priorityHintFlagOnly`,
`prioritySaved`, `priorityCleared`, `priorityPolicyUnknown`). The existing coverage test verifies key parity and that
every literal key a page asks for exists in both dictionaries; it passes.


---

## 7. Tests and what actually ran

### 7.1 The contract suite — ran, green

`backend/tests/test_queue_priority_contract.py` (15 702 B / 373 lines) — **46 tests, no database, no session**:

| Group | What it pins |
|---|---|
| actions | the default action is `assign`; case/whitespace insensitive; an unknown action is refused *by name*; there is no third action (a severity scale would be clinical triage) |
| reason | required; blank/whitespace refused; `< 3` and `> 200` refused; exactly 200 accepted; CR/LF/TAB refused; trimmed but otherwise preserved, including Bangla |
| place in queue | first priority goes to the front; an empty queue has one place; a prioritised block is not leapfrogged; a fully prioritised queue appends; `flag_only` (and any unknown policy) moves nobody; malformed levels count as not prioritised |
| moves | no move when already ahead; `plan_move` shifts the rows above; a gapped queue stays gapped and unique; the prioritised row lands second with the rest in order; no move ⇒ empty plan |
| payload | `priority_fields` is additive and `None`-safe, describes a flagged entry, returns a **copy** of the history; `_entry_to_dict` (the real serializer the list uses) carries the fields and leaves `position` alone |
| authorisation | `PRIORITY_CAPABILITY == "queue.reorder"`; the matrix answers receptionist/branch_admin/org_admin **yes**, doctor/assistant/unknown **no**; a staff grant widens a doctor; **no capability anywhere contains "priority"** |
| policy | the default is an approved policy; 6 malformed configs fall back; a stored policy is honoured; the queue view publishes the policy it will apply |
| one route | exactly one route, `POST /api/v1/queue/{entry_id}/priority`; the module orders by `position` and never by priority; the list still orders by `position` only |
| schema | the five columns exist, `priority_level` is `NOT NULL DEFAULT 0`, `priority_reason` is 200 chars; the migration's `revision`/`down_revision` are `f2c8d1a4b907` → `e1b7c4a9d236`, it inspects before adding, and it creates and drops nothing else |

### 7.2 The behavioural suite — written, BLOCKED (B-5)

`backend/tests/test_queue_priority.py` (20 685 B / 494 lines) — **27 tests** covering: a receptionist assigning
priority (position 1, others shifted, relative order preserved), the audit row's actor/reason/before/after, a
`position_history` entry per moved row, the append-only priority history, a second priority landing behind the first,
assigning to the row already first moving nobody, removal clearing the flag without moving, both refusals
(already/never prioritised), a doctor and an assistant refused **403 with one denial row and no generic duplicate**,
a foreign-tenant entry **404** (denial recorded in the caller's org), another branch of the same tenant **404**, a
granted doctor prioritising their own patient but getting **404** on a colleague's, six invalid-reason cases changing
nothing, an unknown action, a finished entry, `flag_only` moving nobody, the appointment row and its token unchanged,
no new token allocated, two concurrent assignments leaving a unique ordered queue, the staff list order, and the
public board still reading the same queue with no priority field in it.

| Command | Result |
|---|---|
| `pytest backend/tests/test_queue_priority_contract.py -q` | **`46 passed, 2 warnings in 1.54 s`** (`var/w51_contract_tests.txt`); a verification re-run at the end of the window reported **`46 passed in 1.19 s`** — the count is the claim, not the clock |
| `pytest backend/tests/test_queue_priority.py -q` | **`27 errors in 88.50 s`** — every one at fixture setup, `postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp … Connection refused` (`var/w51_db_tests.txt`). **BLOCKED (B-5)**, not skipped: a skip would let this report claim a coverage it does not have |
| `pytest tests/test_queue_priority_contract.py tests/test_denial_audit_contract.py -q` | **`64 passed in 1.27 s`** — the W4.5 contract is untouched by this package |
| `pytest tests/ --collect-only -q` | **`781 tests collected`**, no collection error (the whole tree still imports) |


### 7.3 Frontend — ran, green

| Command | Result |
|---|---|
| `node --test tests/queue-priority.test.mjs` | **`tests 12 · pass 12 · fail 0`** |
| `npm test` (whole suite) | **`tests 639 · pass 637 · fail 0 · skipped 2`** (`var/w51_frontend_suite.txt`) — the two skips are pre-existing, and the i18n-coverage and permissions-mirror suites are green with the new keys |
| parse check (`next/dist/compiled/babel/parser`, `jsx`) | `pages/queue.js`, `pages/queue-settings.js`, `lib/queue/priority.js`, `lib/queue/walk-in-config.js` all parse |
| `npm run build` | **✓ Compiled successfully** — `/queue` **20.2 kB / 155 kB**, `/queue-settings` **3.04 kB / 115 kB** (`var/w51_build.txt`) |

The 12 frontend tests assert what can be asserted without a browser: the toggle's action and captions, both payload
shapes of "is prioritised", the reason rule including the exact server bounds (`MIN_REASON`/`MAX_REASON` are read back
from `backend/queuing/priority.py`), the path and the single POST, the `queue.reorder` gate in both the page and the
route, the badge, the `requireReason` dialog, the two policy choices in both languages, policy normalisation with its
default, "a payload without the field is not dirty", "changing only the policy saves only that field", and an invented
policy refused before it is sent.

### 7.4 What was **not** run

* the 27 behavioural tests (B-5);
* any browser session — no click on the control, no dialog, no reload;
* the migration against a database (`alembic upgrade`). Offline rendering is also unavailable in this environment
  because the venv has `psycopg2` but no `psycopg`, which the configured `postgresql://` URL resolves to — an
  environment fact, not a property of the migration, and the reason §8 does not claim a rendered script;
* no service was started, restarted, deployed, committed or pushed.

### 7.5 A route probe that needs no database

The route's **mounting and method restriction** were probed in-process, because an unmounted router would have made
every argument above academic:

| Probe | Result |
|---|---|
| `POST /api/v1/queue/q-1/priority` with no credential | **`401 {"detail": "authentication required"}`** — the route is mounted and the first gate is authentication, not a `404` |
| `GET /api/v1/queue/q-1/priority` | **`405`** — only `POST` is served |
| the denial middleware's own log line | `denied request without tenant context: service=queuing POST /api/v1/queue/q-1/priority status=401` — a `401` is **logged, not stored** (no verified tenant), exactly as `common/denial_audit.py` documents |

This is not a substitute for the behavioural suite: the probe never reaches the capability check, the lookup or the
write, because authentication stops it one layer earlier.

---

## 8. What this report refuses to claim

* **MP-09 is not VERIFIED.** VERIFIED requires a second, independent artefact — a browser run, a live API call or a
  DB read. None exists. The evidence here is a green contract suite and a successful production build.
* **Not TESTED in the behavioural sense.** The 27 tests that would prove persistence, audit rows, the 403/404 paths,
  cross-tenant isolation and concurrent behaviour **did not execute**. The code for each is written; the evidence is
  missing.
* **Not ACCEPTED.** Nothing was signed off by the project owner.
* **The migration is unapplied.** `f2c8d1a4b907` is authored, reviewed and referenced by the model, but no database
  has it. Until it is applied the columns exist only in the tree.
* **`front_of_queue` has never moved a real row.** The arithmetic is proven on lists of positions; the locked
  `SELECT … FOR UPDATE` path around it is proven by reading, not by running.
* **No claim is made about the public board under priority** beyond "it reads `position` and is unchanged" — the DB
  test that would show it is in the blocked suite.

---

## 9. Open items

| Id | Item | Owner |
|---|---|---|
| **O-W5.1-1** | Should a **doctor** be able to prioritise their own patient? Today they cannot (`queue.reorder` is not in the doctor matrix). Changing that is a matrix change, not a feature patch | Product Owner |
| **O-W5.1-2** | Should the **public board** show a priority marker? Deliberately not published (no permissions on an unauthenticated screen; §28.5) | Product Owner |
| **O-W5.1-3** | Does BR §28.1/§28.2 require a priority capability **separable** from `queue.reorder` per facility? The approved matrix offers no per-facility capability selection today | Product Owner |
| **B-5** | PostgreSQL unavailable → the 27 behavioural tests stay BLOCKED | Environment |


---

## 10. Governance and Skill Compliance

Required by `.clinerules` §6 for every implementation report.

### 10.1 Governance documents applied (per the §4 routing table)

| Domain routed (`.clinerules` §4) | Document read in this session | How it governed the work |
|---|---|---|
| Queue / scheduling / workflow transitions; audit | `docs/product/AMSDP_Business_Rules_V1.0.md` §26–§28, §40 (audit) | §28 is the whole feature: no clinical triage, facility-decided ordering, audit-logged assignment/removal. §26 lists priority entries as a queue content type. §27.2/§27.4 shaped the move-and-record rule and the "removal does not reorder" decision |
| Backend API / service endpoints | `ai_factory/docs/agent-rules/saas-application-security.md` (as adapted in governance assessment §3) | capability decided server-side inside the route; no authorisation in the client; bounded reason; no secret or credential in any payload; a refusal is never silent |
| Authentication, RBAC, permissions | `ai_factory/docs/agent-rules/saas-auth-and-authorisation.md` (adapted) | re-used `queue.reorder` rather than inventing a capability; `check_granted` (role ∪ staff grants); 403 before lookup so the id is not an oracle |
| Multi-tenant data, org/branch isolation | `ai_factory/docs/agent-rules/saas-multitenant-data.md` (adapted) | `organization_id` from the token only; `branch_accessible` on the **stored** branch; cross-tenant/cross-branch is a non-disclosing 404, never 403; queue scope for the move is `org + doctor + date`, the same scope token allocation uses |
| Database schema, migrations | `saas-multitenant-data.md` §4–§5, `saas-cicd-workflow.md` §3 (adapted) | one forward-only idempotent migration on the current head; additive only; no ad-hoc schema change; no deploy |
| Audit / data integrity | `ai_factory/docs/agent-rules/saas-observability.md` (adapted) | append-only audit with actor, role, reason and before/after; one denial one row via `DOMAIN_DENIAL_HEADER`; nothing deleted |
| Documentation reading/writing | `docs/governance/AMSDP_Docs_Index_V1.0.md`, `.clinerules` §11–§12 | this report is in `docs/implementation/`; index and register updated in the same task; no document moved, renamed or deleted |

### 10.2 Skills

**No skill package is installed in this workspace** — verified again in this session: `.clinerules/skills/`,
`.claude/skills/`, `.cline/skills/` and a repo-level `skills/` directory are all absent. The routing table's skill
slot therefore reads "none installed → governance docs", and no skill use is claimed. Per `.clinerules` §5,
installing one requires project-owner approval.

### 10.3 Non-negotiables checked (`.clinerules` §3)

| Rule | Evidence |
|---|---|
| No secret or credential exposed | the route's payloads carry ids, a token that is already published on the patient's slip, the reason and the policy — no JWT, key, password or environment value; `var/w51_*` logs contain test output only |
| The UI is never the safety boundary | the control is hidden without `queue.reorder`, **and** the route decides the capability itself; the contract test asserts the server-side constant |
| Org/branch derived from the token | `_locked_entry` filters `organization_id == auth.organization_id`; the body carries no org/branch field at all (`PriorityRequest` is `action` + `reason`) |
| Cross-tenant/cross-branch fails closed with 404 | `_denied(..., status_code=404, detail="queue entry not found")` for missing, foreign-tenant, foreign-branch and foreign-doctor alike |
| One tenant key | `organization_id` only; no second tenant column was introduced |
| Audit append-only | only inserts (`record_audit`) and JSON appends to `priority_history`; no update or delete of an audit row anywhere in this package |
| Denials recorded | `queue.priority.denied` before every 403/404/422 this route raises |
| Migration forward-only and idempotent | `f2c8d1a4b907`, guards on `has_table`/`get_columns`, additive only |
| No invented capability or CI gate | no permission added; no CI claim made — the pipeline was not consulted for this package |
| Not claiming unverified capability | §8; the 27 behavioural tests are reported as **errors**, not as passing |

### 10.4 Deviations and exceptions

* **Both new backend tests were added in the same task**, which is a 2-file-plus change — permitted here because the
  package is a governed work item executed under the project-owner instruction to complete W5.1 end to end, not an
  isolated local-model edit.
* **`TESTED` is used narrowly.** The contract suite is TESTED; the feature is not. The status line says so.
* **No build of the backend service was attempted** (no container start, no uvicorn); `tests/ --collect-only` is the
  import evidence used instead.

---

## 11. Where this document lives

`docs/implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md`, per `.clinerules` §11 (subject subfolder,
`AMSDP_<Topic>_<Version>.md`). No existing document was moved, renamed, overwritten or deleted, so no
migration-manifest entry is owed. The Docs Index is updated in **Revision 75** and the Work Package Execution
Register in **§26**, both in this task.

<!-- End of W5.1 / MP-09 implementation report. -->

| 8 | Tests for ordering, authorisation, audit, concurrency, display consistency | §7 | **written; 46 contract tests pass, 27 behavioural tests BLOCKED** |
