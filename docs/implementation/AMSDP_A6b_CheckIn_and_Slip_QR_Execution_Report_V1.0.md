# AMSDP - A-6b execution report: the approved check-in and slip-QR run was refused by the deployment, not by the business rules

**Version:** 1.0
**Date:** 2026-11-30
**Author:** Cline (agent execution record)
**Status:** **STOPPED - zero business writes.** A-6b remains **unconsumed**. The order's final two steps (print the slip, scan it on a phone) were **not performed** and are **not claimed**.
**Folder:** `docs/implementation/` (section 11 of `.clinerules`: an execution record belongs with the implementation records).

---

## 1. Authority, boundaries and what this report is

The Product Owner approved **A-6b** on 2026-11-30 with these boundaries, quoted verbatim:

- Use only `demo-appt-2026-11-30-05`.
- Treat its scheduled time as Bangladesh local time.
- Follow the normal check-in and slip-print workflow; do not bypass business rules or alter its scheduled time.
- Make only the listed synthetic-data writes.
- Print the slip and have the owner scan it on a phone.
- Stop if the normal workflow refuses the operation; report the reason without trying an alternative write.

This report records what happened against that authorisation, in order, with the real
HTTP codes and the real server-side cause. It does **not** apply a migration, rebuild or
recreate a service, reset a password, seed, or touch any business record: none of that was
inside A-6b.

**What the approval expected to be written** (from the eligibility record, F-5a document
section 17.5): one appointment status transition (`CONFIRMED` -> `CHECKED_IN`), one queue
entry, one `queue_sequences` counter, one tracking-token row, and the audit rows
`appointment.checked_in` / `pqt.token_issued` / `queue.slip_printed`.

**What was actually written: nothing.** Section 4 proves it with a measured before/after.

---

## 2. Verified starting state (read-only)

Read over SSH to `192.168.68.108`, through the container's own `psql` (section 13.3 of
`.clinerules`), `SELECT`-only.

| Fact | Value observed |
|---|---|
| Dhaka-local time at pre-check | `2026-11-30 19:21:41` (`now() at time zone 'Asia/Dhaka'`) |
| The approved appointment | `demo-appt-2026-11-30-05`, `CONFIRMED`, `2026-11-30` `10:30`, `demo-br-001`, `demo-dr-008`, `demo-org-001` |
| Queue entries for it | **0** |
| Tracking tokens for it | **0** |
| Totals before | 642 appointments, 11 queue entries, 12 tokens (9 `active`), 20,497 audit rows, **0** `queue.slip_printed`, 68 `queue_sequences` |
| Staff in `demo-org-001` | `admin`, `assistant`, `br_admin`, `doctor`, `org_admin`, `receptionist` - all `active` |
| Capability check (source) | `receptionist` holds `appointment.check_in`, `appointment.modify` and `queue.view` (`backend/common/permissions.py:82-103`) |
| Database migration version | `alembic_version = e1b7c4a9d236` |
| `appointments` has `is_overbook` | **no** (0 columns matched) |
| `queue_entries` has `priority_level`, `priority_reason`, `priority_set_at`, `priority_set_by`, `priority_history` | **no** (0 of 5 present) |
| `appointments` does have | `appointment_type`, `override_reason` (present) |
| Queue entries in `demo-org-001` / `demo-br-001` / `2026-11-30` | 6 (`qe-T-DR001-001…002`, `qe-T-DR002-001…004`) |

The appointment's scheduled time was treated as Bangladesh local time throughout: no time
was derived, shifted or written, and `start_time` stayed `10:30` in every read.

**Candidate selection was already settled** by the A-6 eligibility record: this appointment
is `CONFIRMED`, holds no queue entry and no active token, so both refusal branches
(`no_appointment`, `already_issued` at `backend/queuing/slip.py:115-121`) are clear for it.


---

## 3. What was executed, step by step

All requests ran on the Ubuntu host against the loopback-published services
(`identity` 8110, `appointment` 8115, `queuing` 8116, `frontend` 3100). The JWT and the
demo password were held in shell variables and files with mode 0600; neither was printed,
and no credential, secret or patient column was read into this report.

| # | Action | Result |
|---|---|---|
| 1 | `POST /api/v1/staff/login` as `receptionist`, first attempt | **401** `{"detail":"invalid credentials"}` - my `.env` extraction produced an 8-byte string; the stored bcrypt hash verifies a 6-byte value |
| 1b | Diagnosis: bcrypt comparison of every configured/documented demo value against every stored hash, inside the `identity` container (values passed by stdin, only **source names** printed) | every account matched its own `AMSDP_DEMO_PASSWORD_*` entry, and the receptionist also matched the documented `rec123`; the container itself receives **no** `AMSDP_DEMO_PASSWORD_*` variable (`container_env_len=0`), so the seed values came from the host `.env` at seed time |
| 1c | Same login, credential read with the extraction the diagnosis proved | **200**, `role=receptionist`, `branch=demo-br-001`, `org=demo-org-001`, `user=0bc1ae3e-...` |
| 2 | `POST /api/v1/appointments/demo-appt-2026-11-30-05/check-in` with `{"status":"CHECKED_IN","reason":"A-6b owner-approved synthetic slip/QR verification"}` - the body shape the route requires, because `AppointmentStatusUpdate.status` is mandatory in `backend/appointment/main.py` | **503** `{"detail":"check-in could not be completed ... the appointment and the queue were left unchanged"}` |
| 3 | `docker compose logs appointment`, same minute | `psycopg2.errors.UndefinedColumn: column appointments.is_overbook does not exist`, raised at `/app/main.py:1807 check_in_appointment` -> `/app/main.py:910 _scoped_write_appointment` |
| 4 | `GET /api/v1/appointments?date=2026-11-30` as the same actor (read-only route) | **500**, body `Internal Server Error` (21 bytes) |
| 5 | `GET /api/v1/queue/qe-T-DR002-001/slip` (read-only preview; that entry is `demo-org-001` / `demo-br-001` / `2026-11-30`, i.e. in the actor's own scope) | **404** `{"detail":"Not Found"}` |
| 6 | Route table of the **deployed** queuing image (read-only introspection) | 13 routes, `slip_routes=NONE`, `priority_routes=NONE`; `/app` contains no `slip.py` module at all |
| 7 | Image ages | `amsdp-appointment` built **2026-11-30, about one hour before the run** (301 MB, `6c367fc68367`); `amsdp-queuing` built **2026-11-26 22:03:03 +06** (272 MB, `8bbaf0c2d7d8`) |
| 8 | Repository HEAD on the host | `ed7239f` (2026-11-30 12:28:55Z), "docs: record the F-5a / O-F5a-9 / O-3 deployment..." |

The 404 in row 5 is decisive and is **not** a scope refusal: `_scoped_entry_or_404`
(`backend/queuing/main.py`) answers `{"detail":"queue entry not found"}` when an entry is
missing or out of scope, whereas FastAPI answers `{"detail":"Not Found"}` when **no such
route exists**. Row 6 confirms the second reading.

---

## 4. The stop, and the proof that nothing was written

The approval says: *stop if the normal workflow refuses the operation; report the reason
without trying an alternative write.* The normal workflow did refuse it, so the run stopped
at step 2. No alternative write was attempted - no direct `INSERT`, no `UPDATE` of the
appointment, no standalone token issuance, no second route, no reseed.

**Why the refusal is not a business-rule refusal.** `check_in_appointment` never reached a
business guard. It failed while loading the appointment row for update: the running
appointment image maps `appointments.is_overbook` (`backend/common/models.py:707`) but the
live database has no such column, so the `SELECT` raises `UndefinedColumn`. The route's
generic handler caught the exception, rolled the transaction back, and answered 503. That is
exactly what its message says: the appointment and the queue were left unchanged.

**Measured after the attempt (identical to section 2):**

| Fact | Before | After |
|---|---|---|
| Appointments | 642 | **642** |
| Queue entries (total) | 11 | **11** |
| Queue entries for `demo-appt-2026-11-30-05` | 0 | **0** |
| Tracking tokens (total / `active`) | 12 / 9 | **12 / 9** |
| Tracking tokens for this appointment | 0 | **0** |
| Audit rows | 20,497 | **20,497** |
| `queue.slip_printed` rows | 0 | **0** |
| Appointment status | `CONFIRMED` | **`CONFIRMED`** |
| `login_attempts` rows | 0 | **0** |

The only side effects were four authentication requests (one 401 caused by my own
extraction error, three 200s) and two read-only `GET`s. No migration, seed, reset, drop,
deployment, restart, `.env` or Compose change occurred.

---

## 5. Root cause: two independent deployment-parity defects

### 5.1 The appointment service runs code the database cannot satisfy

- The repository's model declares `is_overbook` (`backend/common/models.py:707`), added by
  migration `b8e4c1a7d930_add_appointment_overbooking.py`, whose `down_revision` is
  `f2c8d1a4b907_add_queue_entry_priority.py`; both were published in commit `4f1c18b`
  (2026-11-30, "feat(backend): publish the wave 1-6 service surface...").
- The database is still at `e1b7c4a9d236`, so those **two revisions are unapplied**: five
  `queue_entries.priority_*` columns and `appointments.is_overbook` do not exist.
- The appointment image was **rebuilt after** that commit (about an hour before this run),
  so the deployed code now selects a column the schema lacks.
- SQLAlchemy selects every mapped column, so the drift is **not** confined to the
  overbooking feature: it breaks **every** authenticated appointment read and write.
  Row 4 of section 3 shows an ordinary calendar read returning 500.

This contradicts the working assumption in the F-1 ledger, where the unapplied migrations
were recorded as **"expected"** and therefore treated as inert. They are not inert: the
appointment API is down because of them.

### 5.2 The queuing service predates the slip feature entirely

The deployed queuing image was built **2026-11-26 22:03 +06**, four days before the slip
work. Its route table has no `/slip` route and no priority route, and its `/app` has no
`slip.py`. The printed slip and the QR it carries **do not exist** on this deployment: step
four of the order would answer 404 even if check-in had succeeded.

Consequence for the earlier deployment record: F-5a section 16 states that O-3 was verified
**in the image**. That is true of `AMSDP_PUBLIC_BASE_URL` propagation and of the
`appointment` image; it is not true of the platform as a whole, because a second image in
the same stack is four days stale with respect to the routing the order depends on.

### 5.3 A minor documentation defect noticed while reading

F-5a section 16 cites "section 13 of the Wave 7 record" for the F-1 schema drift.
`docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
ends at section 11, so that cross-reference does not resolve. It is recorded here rather
than silently repaired, because that document is a historical record.

---

## 6. What is and is not evidenced by this run

**IMPLEMENTED (unchanged by this run):** check-in, slip preview/print and QR issuance exist
in the repository and are covered by database-free tests (`backend/tests/test_queue_slip.py`,
35 passing, run in the predecessor task).

**TESTED here: nothing new.** No test module was executed in this task; the run was an
operational execution against the live deployment, and the PostgreSQL-backed suites remain
**unexecuted** (`.clinerules` 13.5) and are **not** claimed as passing.

**VERIFIED here (live, independent artefacts):**

1. The receptionist can authenticate and receives a token for
   `demo-org-001` / `demo-br-001`.
2. A normal check-in of `demo-appt-2026-11-30-05` is currently **refused with 503**, and the
   appointment, its queue-entry count, its token count and the audit trail are unchanged.
3. An authenticated appointment **read** currently returns **500** for the same reason.
4. The deployed queuing image serves **no slip route at all**.
5. The live database is at `e1b7c4a9d236` and lacks six columns the deployed code maps.

**NOT VERIFIED, and not claimed:** the slip payload, the printed QR, the phone scan, the
`queue.slip_printed` audit row, and the tracking page. **F-5 stays OPEN.** ACCEPTED:
nothing.

---

## 7. The one act that would unblock A-6b (owner approval required)

Both defects are deployment actions, not business writes, and neither is inside A-6b
(`.clinerules` 13.5 and 14.3). The minimum ordered set is:

1. **Back up `amsdp`** (custom-format `pg_dump`), then apply the pending revisions
   `f2c8d1a4b907` -> `b8e4c1a7d930` to `amsdp` and confirm `alembic_version` equals
   `alembic heads`. Note that `f2c8d1a4b907`'s own docstring says it was "not applied here
   to any deployment database": that decision is now what breaks the API, and reversing it
   is a Product Owner decision.
2. **Rebuild and recreate `queuing`** (and any other image older than the code that touches
   the paths under test), because a rebuild - not a restart - is what puts the slip routes
   on the deployment.
3. **Re-run A-6b unchanged**: it writes only the listed rows, and it still uses the same
   appointment and the same 10:30 Dhaka time.

**Gate worth adopting (evidence standard, `.clinerules` 7):** a deployment is not "done"
until `alembic heads` equals the database's `alembic_version` **and** every service whose
code changed in the deployed commit has been rebuilt after it. This run failed both halves.

---

## 8. Statuses after this task

| Item | Before | After |
|---|---|---|
| **A-6b** | granted | **attempted, zero writes - remains unconsumed and directly re-runnable** |
| **F-5** (printed-slip QR journey) | OPEN | **OPEN** (the journey was not reached) |
| **F-1** (unapplied migrations) | OPEN, "expected" | **OPEN and BLOCKING** - it now stops the appointment API |
| **O-F5a-5** | OPEN | **OPEN** |
| Deployment parity | assumed | **FAILED** (appointment image newer than schema; queuing image older than the slip feature) |
| **ACCEPTED** | nothing | **nothing** |

---

## 9. Governance and skill compliance

- **Documents applied:** `.clinerules` 2 (routing: backend API, queue/workflow, audit,
  Docker/deployment rows), 3 (non-negotiables: no secret echoed, server-side enforcement,
  audit never rewritten, no invented capability), 7 (evidence standard - the phone scan is
  not claimed), 9 (no destructive git verb, small logs), 11/12 (this record's placement and
  the index update), 13 (host access over SSH, container `psql`, `SELECT`-first, no database
  act), 14 (publication workflow); the Docs Index (Revision 97); the F-5a record sections
  16-17; the register section 46; and the source paths cited above.
- **Skills:** **none installed** (`.clinerules` section 5) - none used and none claimed.
- **Read-only database discipline:** every SQL statement in this task was a `SELECT` over
  the container's own `psql`, plus `information_schema` lookups. No migration, seed, reset,
  drop, credential change or role change.
- **Secrets:** the demo password and the JWT were held in host-side variables and files with
  mode 0600 and were never printed, logged, committed or echoed; the diagnostic printed only
  environment **variable names**, lengths and bcrypt match results.
- **Unverified items declared:** section 6 lists them, and no status is inflated.

---

## 10. Where this record lives, artefacts, and cleanup

- This report: `docs/implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md`
  (new document; `docs/` `.md` count 217 -> **218**).
- Appended summary: **section 47** of
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.
- Appended cross-reference: **section 18** of
  `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`.
- Index: **Revision 97** of `docs/governance/AMSDP_Docs_Index_V1.0.md`, with this
  document's row registered and the F-5a and register rows re-measured.
- No file was moved or renamed, so no migration-manifest entry arises.
- Host scratch artefacts (`/tmp/amsdp_a6b*.sh`, `/tmp/a6b/`) were removed after the run; no
  token, QR image or slip payload was ever produced, so none was retained.

**End of the A-6b execution record.**

---

## Appendix A — Outcome, added 30 November 2026 (later annotation; §1–§10 above are unchanged)

The unblocking set this record requested in §7 was authorised and executed the same day. A-6b was then
re-run **unchanged** against the same appointment, and it succeeded up to the printed QR:

| Step | Result |
|---|---|
| Check-in `POST /api/v1/queue/check-in` | **201** — entry `6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0`, token `T-DEMO-D-001`, position 1 |
| Slip preview `GET …/slip` | **200** (the route now exists; a **500** caused by an unguarded relative import was found and fixed first) |
| `POST …/slip/print` | **200**, `audit_action=queue.slip_printed`, `print_count=1` |
| QR `GET /api/v1/track/{token}/qr` | **200**, `image/png`, 677 B |
| Tracking page, via `AMSDP_PUBLIC_BASE_URL` | **200**, and the QR's SHA-256 equals the saved copy |

Schema: `alembic current` = `alembic heads` = `b8e4c1a7d930`. Image: `queuing` rebuilt to
`6f19657f93ac`; code fix commit `2392b20`. The **physical print and the phone scan remain the Product
Owner's acts**, so **F-5 is still OPEN** and **nothing is ACCEPTED**. Full evidence:
`docs/implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md`; register §48;
F-5a preparation record §19; Docs Index Revision 98.

**Addendum, 30 November 2026 — the phone scan arrived.** The Product Owner supplied a phone screenshot of
the **public tracking page opened by scanning the generated QR**: host `192.168.68.108`, token
`T-DEMO-D-001`, Dr. Rezaul Karim, Main Branch, 2026-11-30 10:30, status `Waiting (কিউতে)`, 0 ahead, `≈ 0
minutes`. That closes A-6b's **scan** step and V6's rendering half. A-6b's **physical thermal print** step is
still unconfirmed — the scan medium (paper or screen) was not stated — so **F-5 remains OPEN, narrowed to the
print half**, and **ACCEPTED: nothing**. Recorded in F-5a §20, register §49, the remediation report §10.2,
the phone checklist §7.1 and Docs Index Revision 99. The screenshot binary itself is **not** in this
workspace (open item **O-F5-1**): only a redacted copy may be committed, and the raw tracking token must
never be transcribed (§20.5).

**Second addendum, 30 November 2026 — the physical print is DEFERRED.** With no thermal printer available, the
Product Owner recorded A-6b's last step as **DEFERRED** rather than pending, and instructed that work not wait
for it: the **scan and rendering stay VERIFIED**, **F-5 stays OPEN — partially verified**, and **ACCEPTED:
nothing**. Deferral is not a pass — the criterion (a phone opening a slip printed after the F-5a change) is
unchanged and unmet on present evidence. F-5a §21; register §50.



