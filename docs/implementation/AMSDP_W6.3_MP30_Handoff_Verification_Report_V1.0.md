# AMSDP — W6.3 / MP-30 Handoff: verification, and the deliberate absence of new code

**Milestone:** W6.3 (MP-30 handoff) · **Business Rules Parts:** §27 (queue), §20/§21 (attendance), §43 (reporting)
**Status:** **VERIFIED BY INSPECTION + CONTRACT TESTS; the live round trip is BLOCKED (B-5) and the human handoff trial is PENDING; NOT ACCEPTED**
**Date:** 2026-11-29 · **Version:** 1.0

> **No application code was changed in this window.** MP-30 is defined (PO-01,
> `docs/product/AMSDP_Phase_Model_V1.1.md`) as *verification of the existing handoff
> surfaces with **no new clinical feature***. The instruction for W6.3 is therefore
> to inspect, verify, record, and implement only a **demonstrated** missing
> behaviour. None was demonstrated, and this report says why rather than inventing
> one.

---

## 1. What "handoff" means in this system

Four transitions, on four surfaces, all already implemented:

| Surface | Handoff | Where it lives | Verified property |
|---|---|---|---|
| **Front desk → clinician** | `waiting → called → in_consultation → completed` (plus `skip`, `recall`) | `queuing/main.py` (`_TRANSITIONS`, `ACTIVE_STATUSES`, `queue_action`), audited `queue.call` / `queue.start_consultation` / … | One transition table decides every status move; a body cannot name a status directly |
| **Call identity → announcement** | which *call event* a terminal may speak | `queuing/events.py` (`call_event_id` = `qce:<entry>:<history index>`), `queuing/announcements.py` (claim `ON CONFLICT DO NOTHING`) | The event id is derived from persisted `status_history`, so a recall is a new event and a retried `call` creates none |
| **Clinician → patient** | "who is being served", on the wall and on the phone | `common/queue_view.py` (`serving_entry`: consultation, then called, then first live), `queuing/display.py`, `appointment/tracking.py`, `frontend/pages/queue-display/`, `frontend/pages/track/[token]` | **One rule, three surfaces** — the board and the tracking page cannot disagree about the token |
| **System → patient (async)** | reminders and status messages | `common/notifications/{config,hooks,outbox,providers,worker}.py`, `organization/notification_config.py` | Outbox + dedup key + platform allow-list `AMSDP_NOTIFICATION_PROVIDERS` (default **`mock`**: nothing leaves the host) |

The patient-facing identity is **token-only by construction**: `common/tracking_tokens`
stores a hash, not the token; `appointment/tracking.py` imports `serving_entry` so the
public page answers from the same rule as the board, and `revoke_for_appointment`
closes the link when the consultation starts, the appointment is cancelled or it is
rescheduled.

## 2. What was actually run

| Suite | Result | Reading |
|---|---|---|
| `backend/queuing/tests/test_queue_events.py` | **16 passed in 0.03 s** | The call-event identity that every handoff and announcement depends on — database-free |
| `backend/tests/test_tracking_tokens.py` | **17 errors** | `psycopg2.OperationalError: connection to server at "127.0.0.1", port 5433 failed: Connection refused` — **BLOCKED (B-5)**, errors at fixture setup, never skips |
| `backend/tests/test_tracking_rate_limit.py` | **5 failed** | Same root cause: every failure is the PostgreSQL connection, not an assertion about behaviour |
| `frontend` suite (18 queue suites incl. `queue-call-control`, `queue-slip`, `queue-history`, `queue-refresh-safety`, `queue-walk-in-policy`, `queue-priority`, `queue-settings`, plus the announcement suites) | **684 passed / 0 failed / 2 skipped** (`var/w62_frontend_suite.txt`) | The handoff is exercised at contract level: eligibility, single-flight, recall, slip derivation, board/serving rule, refresh safety |

Raw output: `var/w63_handoff_tests.txt`.

**What that evidence establishes.** The transition table, the call-event identity,
the claim semantics, the single "currently serving" rule, the token-only public
payload and the notification outbox are all implemented and pinned by tests that do
not need a database. **What it does not establish:** that a real staff user, on a
real browser, moved a real patient from `waiting` to `completed` and that the board
and the phone agreed at each step.

## 3. Findings

1. **No missing behaviour was demonstrated.** W6.3's item 4 ("implement code only
   for a demonstrated missing behaviour") therefore produced no code. The gap found
   in Wave 6 belongs to the *announcement content* path, not the handoff path, and
   is recorded as **O-W6.1-3**.
2. **The board and the phone cannot diverge** — F-W3-01 was the defect where they
   could, and it is already closed by `common/queue_view.serving_entry`, which both
   routes import. Re-verified by inspection in this window.
3. **A recall is a handoff too**, and it is handled: `called → called` appends its
   own history record, so it produces a *new* call event rather than re-using the
   old one (MP-08). A duplicated `call` produces none.
4. **The notification handoff cannot leak to a third party by default.** The
   platform allow-list defaults to `mock`, so the outbox records events and no
   external provider is contacted — consistent with the standing prohibition on
   transmitting data to external services without authorisation.
5. **The human trial is the only thing that could still fail**, and it needs an
   operator.

## 4. Not verified

* **Human-in-the-loop handoff trial (O-W6.3-1).** W6.3 requires "a controlled
  human-in-the-loop handoff trial when an authorised browser/operator is available".
  No browser session and no operator exist in this environment. Recorded
  **PENDING**, not passed.
* **The live round trip (B-5).** No queue row was transitioned against PostgreSQL;
  the 22 blocked tests above are the ones that would have done it.
* **Nothing was deployed, restarted, committed or pushed**, and the Ubuntu demo

## 5. Open items

| Item | Question | Why it stays open |
|---|---|---|
| **O-W6.3-1** | Does a real operator move a patient front-desk → consultation, on a browser, with the board and the phone agreeing? | Needs a browser and a person; recorded PENDING |
| **O-W6.3-2** | Which notification provider (if any) is authorised for a real deployment? | The allow-list default is `mock`; enabling a provider is a platform/owner decision, and sending data externally is forbidden without it |
| **O-W6.3-3** | Is there a patient-side handoff action (cancel, reschedule from the tracking link)? | There is none in this tree, and W5.4 recorded the same absence as **O-W5.4-3**. Not invented here |
| **O-W6.3-4** | Should the display board announce, or only display? | The board is display-only by design; announcements belong to the operator terminal (`queuing/announcements.py`) |

## 6. Governance and Skill Compliance

**Applicable governance (`.clinerules` §4):** the queue/workflow row (Business Rules
Parts V–VII, `saas-api-throttling.md` adapted for the claim/dedupe), the audit row
(`saas-observability.md` adapted — denials recorded, redaction), the multi-tenant row
(`saas-multitenant-data.md` adapted — token-only public payloads, `404` for foreign
rows), and the frontend row for the board/tracking surfaces.
**Installed skills: NONE** (§5); no skill is claimed.

**Evidence of compliance.**

* §3: no secret, token or patient identifier is quoted in this report; the public
  tracking surface remains token-only and `common/pii.identity_leaks` re-checks the
  payload; no audit trail was modified; **no code was written**, so no rule was
  relaxed.
* §7: the status distinguishes three different things — verified by inspection and
  contract tests, **blocked** live evidence, and a **pending** human trial — rather
  than collapsing them into "done".
* §11: written under `docs/implementation/`, `AMSDP_<Topic>_<Version>.md`; nothing
  migrated, no manifest entry.
* §12: the Docs Index and the Phase Model / PO-01 decision were read to establish
  what MP-30 is; the code paths cited were opened in this session.
* §9: no service started or restarted, no deployment, no commit or push, no demo
  database access.

**Tests actually run:** `test_queue_events.py` 16/16; `test_tracking_tokens.py`
(0 runnable, 17 blocked), `test_tracking_rate_limit.py` (5 blocked — all PostgreSQL);
frontend suite 686/684/0/2. **Deviations:** none. **Unresolved:** O-W6.3-1…4 and B-5.

**Documents added:** this report (Docs Index Revision 78).

  database was not touched.
