# AMSDP — `VS-09` Patient Self-Service Discovery and Booking — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-09** — patient self-service discovery and booking |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-09 (P1–P13) |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |
| Prior slice evidence | VS-06, VS-07 and VS-08 reports and statuses preserved unchanged. The VS-07 regression rerun (**451 passed**) recorded in the VS-08 report remains evidence only; it is **not** PO acceptance of VS-06/VS-07/VS-08. |

---

## 1. What was delivered

VS-09 adds the patient-plane discovery and booking flow on top of the VS-07 slots
and the VS-08 patient principal:

1. **Published-doctor discovery** — `GET /api/v1/self/doctors` and the patient
   availability read `GET /api/v1/self/doctors/{doctor_id}/availability?date=…`
   (optional `branch_id`) on the appointment service. Only active doctors in the
   patient token’s organisation are returned; doctor contact details are not
   published; branches and configured floor/department/room locations come from
   active `doctor_branches` and `schedule_sessions`; branch/floor/room values
   are shown only where configured.
2. **Authoritative availability** — the slot calculation formerly embedded in
   `scheduling.main.get_available_slots` is extracted to
   `common/availability.py::schedule_availability` and used by both the staff
   route and the patient route. The patient response contains only genuinely
   free slots (`available > 0` and not blocked), by branch.
3. **Patient booking** — `POST /api/v1/self/appointments` derives the patient
   from the verified patient token (a `patient_id` in the body is ignored) and
   calls the existing `appointment.main.create_appointment` write path through
   a narrow patient-scoped auth adapter. The doctor-row lock, VS-07 hold expiry,
   blocked-period guard, capacity arithmetic and database seat claim are
   therefore the same ones a receptionist booking obeys; `booking_source` is
   `online`, `appointment_type` is `scheduled`.
4. **Own appointments and cancellation** — `GET /api/v1/self/appointments`,
   `GET /api/v1/self/appointments/{id}` and
   `POST /api/v1/self/appointments/{id}/cancel` return only the token
   patient’s own operational record (no clinical symptoms or notes). The
   cancel route applies the existing BR §19 cancellation-deadline rule; a
   patient holds no `appointment.cancel_late` capability, so a late
   cancellation is refused with the rule’s message; repeating cancellation is
   an idempotent no-op and frees the seat exactly once.
5. **Rate limiting** — per-principal sliding-window limits on discovery
   (`DISCOVERY_LIMIT = 60`/min) and booking (`BOOKING_LIMIT = 20`/min), returning
   **429** with `Retry-After` and rate headers. The limiter is in-process; a
   durable cross-process limiter is a VS-15 hardening item.
6. **Mobile-first bilingual patient page** — `frontend/pages/patient/index.js`,
   a new page reachable at `/patient` by URL, using the one shared dictionary
   (`lib/i18n.js`, Bangla + English keys added) and `useLocale`; persistent
   language choice through the existing locale store; accessible labels,
   `role="alert"`, polite live status, 44 px minimum controls and a visible
   plain-language cancellation policy. Protected frontend files
   (`AppShell.js`, `pages/login.js`, etc.) were **not** edited, so the page is
   not linked from the shell (`GATE-PROTECTED-FE` carried).
7. **Next.js rewrites** — `/api/v1/self/doctors/:path*` and
   `/api/v1/self/appointments/:path*` go to the appointment service (where the
   shared write path lives); the generic `/api/v1/self/:path*` goes to the
   patient service (login/me/patients).

No migration, schema change, seed, credential change or new dependency was
introduced. `amsdp` / `amsdp_demo` were not touched; only `amsdp_test` was used
by tests, at its existing head `c6f2a9d4e7b1`.

## 2. Pre-existing foundation relied on (read, not rebuilt)

| Capability | Where it lives |
|---|---|
| Patient principal, activation predicate, setting re-read on every request | `common/patient_auth.py::require_patient` (VS-08) |
| Organisation patient-self-service flag | `organizations.patient_self_service_enabled` (VS-08, default off) |
| Slot arithmetic, date-scoped templates, blocked periods | `common/slots.py`, `common/schedule_blocks.py`, VS-07 |
| Availability calculation | moved to `common/availability.py` and reused by `scheduling/main.py` |
| Appointment write path (doctor lock, hold expiry, capacity, seat claim, audit) | `appointment/main.py::create_appointment`; `appointment/holds.py`; `common/capacity.py` |
| Cancellation deadline policy | `appointment/cancellation.py`, `common/config.py::get_cancellation_config` |
| Denial audit for 403/404/422 | `common/denial_audit.py`, installed on the appointment service |
| Shared Bangla/English dictionary and locale store | `frontend/lib/i18n.js`, `frontend/lib/use-locale.js` |

## 3. Prerequisites and gates checked before starting

- **VS-07 slots** — present; availability is now shared rather than copied.
- **VS-08 patient principal and setting** — present; `require_patient` enforces
  active status, verified contact, linked patient, confirmed link and the
  organisation flag on every request.
- **VS-12 contact adapter** — not yet implemented; the existing activation
  predicate is enforced, but production patient login cannot complete while the
  SMS OTP channel is absent (`VS-08-OPEN-01` carried). No substitute channel
  was added.
- **Task List MVP inclusion** — VS-09 is marked `OPEN` in §5.1; this work is
  delivered under the standing implementation authority and remains **not
  accepted**; a PO acceptance decision is still the PO’s.
- **Gates** — `GATE-ARC` passed (`POB-28`, architecture V1.3.3); `GATE-TESTDB`
  recorded MET (`POB-29` Amendment A-1, least-privilege `amsdp_test_runner`);
  `GATE-MIG` not engaged (no migration); `GATE-MSG` / `GATE-CRED` remain
  unpassed (no provider selection/credentials; truthful fail-closed path only);
  `GATE-PROTECTED-FE` remains unpassed and no protected file was edited.
- **No unresolved PO decision blocks this implementation slice.** The genuine
  open PO matters are carried as open items, not invented here: the
  provider/payment selections (`GATE-MSG`, `GATE-CRED`, `GATE-PAY`), patient
  self-service MVP inclusion (`VS-09` OPEN in §5.1), `D-PICK-1`, `Q-3`, `Q-5`,
  `M-12`/`Q-C`, and the earlier carried follow-ups.

## 4. Acceptance criteria — evidence

All named tests are in `backend/tests/test_vs09_patient_self_service.py` and ran
against PostgreSQL `amsdp_test` with the real appointment app, real patient
tokens and the real staff booking path.

| # | Criterion | Test and evidence | Result |
|---|---|---|---|
| 1 | With the setting off, no patient discovery or booking route responds for that organisation — fail-closed | `test_setting_off_refuses_every_patient_route_and_creates_nothing` — `/doctors`, `/doctors/{id}/availability`, `GET/POST /appointments` with a valid patient token all return **403 `SELF_SERVICE_DISABLED`**; zero appointments written; a `request.denied` row is recorded with `actor_role='patient'` | **passed** |
| 2 | A patient never sees another organisation’s doctors or slots, nor another patient’s appointments | `test_cross_tenant_and_cross_patient_never_leak` — A1 discovers only ORG doctors, not ORG_B; foreign doctor/availability/branch are **404**; A1 lists only own booking; A2’s appointment and ORG_B access are **404**; response bodies contain no other patient id/name/mobile; a body-supplied `patient_id` is ignored and the token patient is stored | **passed** |
| 3 | A patient booking and a receptionist booking for the same slot are mutually exclusive — one wins deterministically | `test_patient_and_receptionist_race_has_one_winner` — two concurrent requests through the same client: `{201, 422}`, refusal contains `slot_full`, exactly 1 `Appointment` row and 1 `SlotAllocation` row | **passed** |
| 4 | An unverified patient cannot reach the booking action | `test_unverified_patient_cannot_reach_the_booking_action` — unverified/pending account token gets **403 `account is not active`** on discovery, availability and booking; zero appointment rows | **passed** |
| 5 | A cancelled booking frees the slot exactly once | `test_cancelling_frees_the_slot_exactly_once_and_rebooking_works` — after booking the 09:00 slot disappears from availability; cancellation returns `CANCELLED`, releases the one allocation, writes one audited status change with `actor_role='patient'`, makes 09:00 free again; a second cancel returns 200 with no extra audit/release; patient A2 can rebook 09:00 | **passed** |
| 6 | No response, including an error message, contains another patient’s identifying data | Covered by `test_cross_tenant_and_cross_patient_never_leak` (404 bodies and list bodies checked for the other patient’s id/name/mobile; discovery body checked for doctor contact) | **passed** |

Additional P9 coverage: `test_discovery_and_booking_endpoints_are_rate_limited`
proves **429 + `Retry-After`** once the discovery or booking window is
exhausted, and that resetting the window restores service.

## 5. Files changed

**Backend**

* `backend/common/availability.py` — **new**: shared authoritative slot
  availability calculation, extracted from `scheduling/main.py`.
* `backend/scheduling/main.py` — uses `common.availability.schedule_availability`;
  keeps `ACTIVE_BOOKING_STATUSES` importable for existing callers.
* `backend/appointment/self_booking.py` — **new**: patient discovery,
  availability, booking, own-appointment reads, cancellation and the
  per-principal rate limiter; reuses `create_appointment` through a narrow
  patient-scoped auth adapter and `_apply_status_transition` for cancellation.
* `backend/appointment/main.py` — includes the patient self-service router.

**Tests**

* `backend/tests/test_vs09_patient_self_service.py` — **new**, 6 tests covering
  the six acceptance criteria plus the rate-limit check.

**Frontend**

* `frontend/pages/patient/index.js` — **new** mobile-first bilingual patient
  page (library use, accessible controls, 44 px minimum, visible cancellation
  policy).
* `frontend/lib/i18n.js` — VS-09 keys added in both `bn` and `en`.
* `frontend/next.config.js` — `/api/v1/self/doctors/:path*` and
  `/api/v1/self/appointments/:path*` routed to the appointment service; generic
  `/api/v1/self/:path*` routed to the patient service.
* `frontend/tests/patient-self-service.test.mjs` — **new**, 4 frontend contract
  tests.

**Docs**

* this report; register §144; Docs Index implementation row and next revision.
  No migration, seed or data change; no protected frontend file changed.

## 6. Tests and results (this session, 15 December 2026, `amsdp_test`)

| Run | Result |
|---|---|
| `pytest -q tests/test_vs09_patient_self_service.py --tb=short` | **6 passed**, 5 warnings in 29.57 s (including the race, cancellation and rate-limit tests) |
| `pytest -q tests/test_vs07_availability_holds.py tests/test_vs08_patient_accounts.py scheduling/tests/test_scheduling.py appointment/tests/test_appointment_reliability.py appointment/tests/test_capacity_integrity.py --tb=short` | **108 passed**, 7 warnings in 311.74 s (5:11), exit 0 — confirms the availability extraction and shared booking path did not regress VS-07/VS-08 scheduling, capacity or reliability |
| `cd frontend && node --test tests/patient-self-service.test.mjs tests/i18n-coverage.test.mjs tests/next-config-rewrites.test.mjs` | **23 tests, 22 passed, 1 failed** on the first run because the page lacked a direct `patientBook` label; the label was added as the slot button’s accessible name and the focused test then **4 passed** |
| `cd frontend && npm test` | **1,128 tests — 1,126 passed, 0 failed, 2 pre-existing skipped** |
| Prior evidence carried (not re-run, not acceptance) | VS-07 regression rerun **451 passed** already recorded in the VS-08 report/register §142; VS-06/VS-07/VS-08 remain `IMPLEMENTED · TESTED`, not `VERIFIED`, not `ACCEPTED` |
| Not run | the remainder of `backend/tests`, browser/e2e, mutation checks. No migration or database write to `amsdp`; `amsdp_test` stays at `c6f2a9d4e7b1` |

## 7. Frontend, localisation, mobile

The `/patient` page is mobile-first (`max-w-3xl`, stacked sections, 44 px
minimum controls), uses the shared `lib/i18n.js` dictionary in both languages
through `useLocale`/`tIn`, and persists the language choice through the
existing `setLocale` store. It shows a visible plain-language cancellation
policy, labelled inputs/buttons, `role="alert"` errors, a polite status live
region, and honest login messaging when the setting is off or the SMS channel
is unconfigured. No page-local dictionary exists. Protected files were not
edited; therefore the page is reachable at `/patient` by URL but is not linked
from `AppShell.js` (`GATE-PROTECTED-FE` carried). It was not browser-run in this
slice.

## 8. Governance and Skill Compliance (`.clinerules` §6)

* **Routing (§4).** Domains: frontend UI, backend API, authentication/RBAC,
  multi-tenant data, audit/denials, documentation. Read and applied:
  `.clinerules` §1–§15; `docs/governance/AMSDP_Docs_Index_V1.0.md`; Task List
  §6 VS-09; `POB-13`, `POB-14`, `POB-15`; `backend/common/{patient_auth,availability,slots,capacity,auth,config}.py`,
  `backend/scheduling/main.py`, `backend/appointment/{main,holds,cancellation,self_booking}.py`,
  `backend/doctor/main.py`, existing VS-07/VS-08 tests and the VS-08 report
  template.
* **Skills (§5).** No installed skill packages; none claimed. Applicable
  governance documents were used directly.
* **Non-negotiables (§3).** Patient scope and organisation come only from the
  verified patient token; foreign reads/writes are non-disclosing `404`;
  denials are recorded by the service-wide middleware; booking, cancellation
  and denials are audited (append-only); no secret or token is printed; no
  capability is claimed beyond the executed tests; no protected file was
  edited; no migration or ad-hoc schema change.
* **Honest provider posture.** `GATE-MSG`/`GATE-CRED` remain open. The patient
  routes are implemented and tested with real minted tokens for active,
  verified, linked accounts; production login still stops at
  `503 CHANNEL_NOT_CONFIGURED` (`VS-08-OPEN-01`). No email/password-only/console
  substitute was added.
* **Evidence level (§7).** `IMPLEMENTED`, `TESTED` for the runs in §6. **Not
  `VERIFIED`** — no deployment or browser run. **Not `ACCEPTED`** —
  `GATE-PO-ACCEPT` is not self-granted.

## 9. Gates, limits and open items

* **`GATE-MIG`** not engaged — no migration in VS-09; `amsdp` remains at
  `d1a4c7e92b38`, `amsdp_test` at `c6f2a9d4e7b1`.
* **`GATE-MSG` / `GATE-CRED`** remain open; no SMS provider/credential was
  invented. `VS-08-OPEN-01` is carried as **`VS-09-OPEN-01`**: production
  patient login cannot complete and no route mints a patient token until the
  SMS OTP channel exists (VS-12/provider selection).
* **`VS-09-OPEN-02`** — the rate limiter is in-process (single-worker); a
  durable cross-process limiter is deferred to VS-15 hardening.
* **`VS-09-OPEN-03`** — the patient page is unlinked from `AppShell.js` because
  that file is protected (`GATE-PROTECTED-FE`).
* **VS-09 MVP inclusion is `OPEN` in Task List §5.1**; this report does not
  decide inclusion or acceptance.
* Carried open items unchanged: `VS-07-OPEN-01`, `VS-07-OPEN-02`,
  `VS-06-OPEN-01`, `VS-04-FU-02`, `M-12` / `Q-C`, `Q-3`, `Q-5`, `D-PICK-1`,
  `GATE-PROTECTED-FE`, `GATE-CRED`, `GATE-MSG`.
* No deployment was performed; no seed; no credential change; no migration on
  `amsdp`; no browser or live API `VERIFIED` evidence exists for this slice.
  `GATE-PO-ACCEPT` is not self-granted.

## 10. Where this report is written

`docs/implementation/AMSDP_VS-09_Patient_Self_Service_Discovery_and_Booking_Implementation_Report_V1.0.md`
(`.clinerules` §11; new file, no collision, no migration-manifest entry needed).
Registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` and
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §144.



