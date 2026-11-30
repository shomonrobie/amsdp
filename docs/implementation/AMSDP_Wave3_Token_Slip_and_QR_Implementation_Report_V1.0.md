# AMSDP — Wave 3 Queue Lifecycle, Staff Token Slip and QR Workflow: Implementation Report V1.0

> **Task ID:** `AMSDP-WAVE3-W3.1-W3.2-W3.3-2026-11-28`
> **Date:** 28 November 2026 · **Branch:** `hackathon-mvp` · **Baseline HEAD:** `32ae59a`
> **Programme:** **W3.1** (queue check-in and status lifecycle), **W3.2 / MP-12** (staff-side token slip) and
> **W3.3** (complete QR workflow), executed in that order as instructed.
> **Report location:** `docs/implementation/` (`.clinerules` §11). Operator procedure:
> `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`.
> **Status:** **IMPLEMENTED + TESTED** (database-free, SQLite scratch and a production `next build`).
> **Nothing is VERIFIED. PostgreSQL remains BLOCKED (B-5)**, and no printer or phone camera was available
> (§9). No migration, no schema change, no deploy, no restart, no commit, no push.

---

## 1. What this window did

| Item | Deliverable | State |
|---|---|---|
| W3.2 — staff token slip | `backend/queuing/slip.py`: `GET /api/v1/queue/{id}/slip` (read-only preview) and `POST /api/v1/queue/{id}/slip/print` (records the print, mints the QR once); pure `slip_payload`, `qr_plan`, `may_print_slip`, `identity_leaks` | IMPLEMENTED + TESTED |
| W3.2 — the printed page | `frontend/pages/slip/[entryId].js` + `frontend/lib/queue/slip.js` + `.slip-*` print CSS; thermal (80 mm) and A4 page boxes; reuses `.pqt-print-block` / `.pqt-qr` | IMPLEMENTED + TESTED (build + source contract) |
| W3.2 — entering the flow | `frontend/pages/queue.js`: the check-in and walk-in responses are kept, and a "slip ready" banner opens `/slip/{id}?print=1`; a per-row `Slip` action reprints | IMPLEMENTED + TESTED |
| W3.3 — QR workflow | one encoder (`common/qr.py`), one URL builder (`common.tracking_tokens.tracking_url`), one servable predicate (`token_is_servable`), one public payload builder (`public_payload`) | IMPLEMENTED + TESTED |
| W3.3 — privacy | `common/pii.py`: one identity scan applied to the finished slip payload *and* the finished public payload | IMPLEMENTED + TESTED |
| W3.1 — lifecycle | `common/queue_view.py`: the live-status sets and the "currently serving" rule shared by the board and the patient page; `_TRANSITIONS` closed-table tests; `/queue-history` added to the staff navigation (it had a page and no way in) | IMPLEMENTED + TESTED |
| W3.4 gap from the previous window | the slip prints the token **once**, from the queue entry — the W3.4 checklist item *"same token string used by queue UI, display, print slip, QR and announcement"* now has a printed slip and a QR to agree with | CLOSED for the print/QR half |

**No token format changed.** The slip copies `queue_entries.token`; `allocate_daily_token` was not edited; the
deployed demo seed was not touched (F-W1-02 stands). No second allocator and no token-generation code was
introduced — the QR reuses `common.tracking_tokens.generate_raw_token`.

---

## 2. Files

| File | Lines | Bytes | Change |
|---|---:|---:|---|
| `backend/queuing/slip.py` | 393 | 18 447 | **New.** Slip payload, QR decision, capability rule, identity guard, preview and print routes, `queue.slip_printed` audit. No counter, no formatter. |
| `backend/common/tracking_tokens.py` | 158 | 6 764 | **+95 lines.** `DEFAULT_PUBLIC_BASE_URL`, `public_base_url`, `is_plausible_raw_token`, `tracking_url`, `existing_token_status`, `issue_tracking_token_row`, `token_prefix_of` — extracted from `appointment/tracking.py` so issuance and URL building have one implementation. |
| `backend/common/pii.py` | 65 | 3 297 | **New.** `PATIENT_IDENTITY_KEYS` + `identity_leaks` — one scanner for the slip and the public tracking payload. |
| `backend/common/qr.py` | 57 | 2 252 | **New.** `qr_png` and `qr_modules`; the only QR encoder in the tree. |
| `backend/common/queue_view.py` | 55 | 2 380 | **New.** `ACTIVE_QUEUE_STATUSES`, `WAITING_QUEUE_STATUSES`, `SERVING_PRIORITY`, `serving_entry`, `serving_token`. |
| `backend/appointment/tracking.py` | 343 | 14 432 | **Refactored, no contract change:** `public_payload` + `token_is_servable` extracted and used by both public routes, QR rendering delegated to `common.qr`, PII guard added before the response, URL builder delegated. Dead imports removed. |
| `backend/queuing/main.py` | 775 | 39 182 | **+11 lines.** Mounts the slip router. |
| `backend/queuing/display.py` | 573 | 25 719 | **+4 lines.** `_ACTIVE` / `_WAITING` now come from `common.queue_view`. |
| `backend/tests/test_queue_slip.py` | 475 | 21 516 | **New.** 35 tests (§7.1). |
| `backend/tests/test_wave3_qr_workflow.py` | 384 | 17 406 | **New.** 28 tests (§7.2). |
| `backend/tests/test_wave3_queue_lifecycle.py` | 254 | 11 589 | **New.** 19 tests (§7.3). |
| `frontend/lib/queue/slip.js` | 115 | 4 679 | **New.** Layouts, paths, `@page` rule, printed fields, token line, QR notice, auto-print flag. |
| `frontend/pages/slip/[entryId].js` | 222 | 8 523 | **New.** The printable slip page (prerendered, 2.93 kB). |
| `frontend/pages/queue.js` | 576 | 31 113 | **+44 / −16.** Keeps the check-in and walk-in responses, shows the slip link, adds the per-row `Slip` action, gates on `canPrintSlip`. |
| `frontend/styles/global.css` | 311 | 21 880 | **+35 lines.** `.slip-*` and the slip's `@media print` rules. |
| `frontend/lib/i18n.js` | 1 010 | 87 904 | **+23 keys in each language** (36 added lines): the slip's labels and its QR refusals, plus `queueHistory`. |
| `frontend/components/AppShell.js` | 142 | 6 510 | **+3 lines.** `/queue-history` navigation entry. |
| `frontend/tests/queue-slip.test.mjs` | 276 | 11 795 | **New.** 19 tests (§7.4). |
| `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` | — | — | **New.** The manual camera/printer procedure (§9). |


---

## 3. W3.2 / MP-12 — the staff-side token slip

| Checklist item | Where it is answered | State |
|---|---|---|
| *Reuse the existing patient tracking print mechanism and print stylesheet* | the slip renders inside `.pqt-print-block` and `.pqt-qr`, the same two classes the patient's card uses; one `@media print` block covers both | IMPLEMENTED |
| *Add a staff-side print action to the check-in / walk-in success flow* | `queue.js` keeps the returned queue entry and shows a "slip ready" banner linking to `/slip/{id}?print=1`; the page prints on load | IMPLEMENTED + TESTED |
| *Include the canonical token, doctor, department, room, branch, date and time* | `slip_payload` reads the token from the entry and the chamber from the **booking snapshot** (`floor_name` / `department_name` / `room_name`), never the doctor's current chamber; `slipFields` prints exactly those six values | IMPLEMENTED + TESTED |
| *Use the same token string as the queue display and patient tracking page* | one source: `queue_entries.token`. Asserted on all three surfaces (§7.2 `test_every_surface_reads_the_queue_entrys_own_token`); the slip has no formatter at all (`test_the_slip_never_formats_a_token` rejects `token_for(`, `COUNT(*)`, `%03d`) | IMPLEMENTED + TESTED |
| *Browser print, no server PDF* | `window.print()`; the test rejects `jsPDF` / `pdfkit` / `html2canvas` in the page | IMPLEMENTED + TESTED |
| *Usable on thermal widths and A4 without breaking the patient QR card* | `.slip-sheet` is 74 mm wide; the page injects `@page { size: 80mm auto }` or `size: A4 portrait` per selected layout, because a class cannot change a page box. The patient card's own rules were not touched | IMPLEMENTED (rendering unverified — §9) |
| *Avoid printing unnecessary patient-identifying information; default to token-only* | `slip_payload` is never given a `Patient` row; the payload declares `identity: {mode: "token_only", includes_patient_identity: false, fields: []}` and `identity_leaks` re-checks it before it leaves the route | IMPLEMENTED + TESTED |
| *QR on the slip resolves to the secure patient tracking flow* | `qr_url` is `/api/v1/track/{raw}/qr` — the existing public image route, which encodes `tracking_url(raw)`. Refusals are named (`no_appointment`, `not_authorised`, `already_issued`) and printed as sentences | IMPLEMENTED + TESTED |
| *Print preview / browser print CSS and responsive layout* | `.slip-*` styles plus a slip-specific `@media print` block that hides `.slip-controls` | IMPLEMENTED (visual check unverified — §9) |
| *If print audit is required, record actor, token/entry, timestamp and reprint indicator* | `queue.slip_printed` per print: actor, role, branch, `target_id` = queue entry, `after = {token, layout, print_count, reprint, qr}`. The reprint flag is **derived** from the append-only trail, so it cannot be reset | IMPLEMENTED + TESTED |
| *Tests for slip payload, permission, privacy fields and token consistency* | 35 tests in `test_queue_slip.py` | TESTED |
| *Document manual printer/browser verification* | §9 below and `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` | DONE |

### How the slip is produced, in order

1. `POST /api/v1/queue/check-in` (or `/queue/enqueue`) allocates the token through the existing atomic
   allocator and returns the queue entry.
2. The operator follows the banner to `/slip/{id}?print=1`. The page `GET`s the slip: a **read** — no token is
   issued and nothing is audited.
3. The page `POST`s `/api/v1/queue/{id}/slip/print` with `{layout, issue_qr: true}`. The server decides the QR
   (`qr_plan`), issues one through `issue_tracking_token_row` if allowed, writes `queue.slip_printed`, commits,
   and answers the payload.
4. The page prints **after the QR image has loaded**, so the paper never carries an empty square.
5. A second print of the same entry returns `print_count: 2, reprint: true` and — because an active token now
   exists — `qr_unavailable: "already_issued"`, so the patient's existing card keeps working.

### What the slip deliberately does not do

- **A walk-in has no QR.** `tracking_tokens.appointment_id` is a foreign key to `appointments`; a walk-in queue
  entry has none, so there is nothing for a tracking page to show. The slip says so (`slipQrNoAppointment`)
  rather than printing a QR that would 404.
- **A reprint does not re-issue a tracking token.** Replacing an active token would silently invalidate a card
  already in a patient's pocket.
- **No patient identity, even when a rule might allow it.** No approved Business Rule requires a name on the
  slip, so the default stands and there is no code path that could print one.


---

## 4. W3.3 — the complete QR workflow

| Checklist item | Where it is answered | State |
|---|---|---|
| *Trace the existing QR endpoint and tracking implementation (MP-25); reuse it* | `GET /api/v1/track/{token}/qr` and `GET /api/v1/track/{token}` were kept; their QR rendering became `common.qr.qr_png` and their payload `public_payload`. The slip points at the same image route | IMPLEMENTED + TESTED |
| *QR contains only an opaque, secure tracking reference — no name, phone, diagnosis* | the encoded string is `tracking_url(raw)` = `{base}/track/{raw}`; `common.pii.PATIENT_IDENTITY_KEYS` is checked against the public payload; the QR matrix for the URL differs from the matrix for the URL plus a name | IMPLEMENTED + TESTED |
| *Phone camera opens the intended page over the configured demo URL* | the URL is built from `AMSDP_PUBLIC_BASE_URL` in one place. **Camera not tested** — §9, and the operator checklist | NOT VERIFIED (manual) |
| *Patient sees only permitted appointment/queue status* | `public_payload` publishes five keys under `appointment`, two names, six under `queue`, and a privacy line; the payload is PII-scanned before it is sent | IMPLEMENTED + TESTED |
| *Invalid, expired, revoked and guessed tokens reveal nothing* | one predicate (`token_is_servable`) answers `active` only, used by both public routes; a short token is refused before any hash lookup (`is_plausible_raw_token`); the stored value is a peppered HMAC | IMPLEMENTED + TESTED (DB-free part) |
| *Rate limiting and abuse controls* | durable `tracking_rate_buckets` budget (MP-25) with the documented in-process fallback; `dependencies=[Depends(_rate_limited)]` on the data route; `Retry-After` and `X-RateLimit-*` on a 429 | IMPLEMENTED + TESTED (fallback exercised; durable counter needs PostgreSQL) |
| *QR on the staff-issued slip resolves to the same token/record* | §7.2 `test_the_slip_qr_resolves_to_that_queue_entry`: slip → `qr_url` → `tracking_url(raw)` → `public_payload.my_token`, all one token | TESTED (chain, no network) |
| *Queue display, printed slip and phone page show the same token and consistent status* | all three read `queue_entries.token`; the board and the page now share `common/queue_view` for the live-status set **and** the "currently serving" rule (**F-W3-01**, fixed) | IMPLEMENTED + TESTED |
| *End-to-end tests for issue → print/render → scan/open → status view* | the chain is asserted function-to-function; the HTTP hops and the database are **not** exercised (PostgreSQL BLOCKED) | PARTIAL — recorded |
| *Operator/browser checklist for a real phone camera* | `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` | DONE (procedure only) |

---

## 5. W3.1 — queue check-in and status lifecycle

| Checklist item | Where it is answered | State |
|---|---|---|
| *Scheduled check-in and walk-in registration use the same canonical allocator* | both routes call `_next_sequence` → `allocate_daily_token` and `_token_for` → `token_for`; `queuing/main.py` contains exactly one counter call and one formatter | IMPLEMENTED + TESTED |
| *Token allocation remains atomic under concurrent requests* | the statement is still `INSERT … ON CONFLICT (doctor_id, date) DO UPDATE … RETURNING`; a rolled-back enqueue does not burn a serial (SQLite); **a two-connection race needs PostgreSQL — BLOCKED** | TESTED (shape + rollback); race UNPROVEN |
| *Queue transitions and allowed state changes* | `_TRANSITIONS` / `_NEXT_STATUS` asserted as a closed table: seven statuses, three terminals with no exits, `call` refused from `called`, `cancel` only before the consultation, `skipped` recoverable | TESTED |
| *Queue display and patient tracking agree on the same token and status* | shared constants and shared `serving_entry`; **F-W3-01** fixed | IMPLEMENTED + TESTED |
| *Queue history is reachable from the appropriate staff interface* | it was **not**: `/queue-history` existed with no navigation entry. Added to `AppShell` for `queue.view` | IMPLEMENTED + TESTED (source contract) |
| *Branch/doctor/room display scopes cannot leak entries across tenants* | the board query is constrained to `QueueEntry.organization_id == org.id`, `QueueEntry.branch_id == branch.id` and `Doctor.organization_id == org.id`; the slip reuses `queuing/main._scoped_entry_or_404` and adds the doctor-assignment rule | IMPLEMENTED + TESTED (source contract); DB suites BLOCKED |
| *Tests for duplicate check-in, concurrent allocation, cancellation and invalid transitions* | transitions and cancellation: TESTED. Duplicate check-in: the guard is asserted at source; its HTTP behaviour needs the database. Concurrent allocation: BLOCKED | PARTIAL — recorded |


---

## 6. Findings

### F-W3-01 — the board and the patient page could name different "currently serving" patients (FIXED)

The waiting-room board prefers the patient **in consultation** and falls back to the lowest-position patient who
has been **called**. The patient's tracking page took the *first* entry in either status by position. With one
patient called (position 1) and another already in the room (position 2), the board said `…-002` and the phone
said `…-001` — the disagreement W3.1 asks to eliminate.

Fixed by extracting the rule to `common/queue_view.serving_entry` (consultation first, then called, then the
first live entry) and using it in `public_payload`. The board keeps its per-doctor aggregation, and its
expression (`b["in_consultation"] or b["called"]`) is pinned by
`test_the_board_publishes_the_consultation_before_the_called_patient`, so the two cannot drift silently.
Behaviour changes only when both statuses are present at once; no token, ordering or stored status is altered.

### F-W3-02 — a doctor cannot issue a tracking QR (OPEN, needs a product decision)

QR issuance is gated on `appointment.modify`, the same capability the standalone issuance route demands, so the
answer to "who may issue a patient tracking link" stays single. A receptionist holds it; a **doctor does not**
(and must not: `appointment.modify` also covers cancel and reschedule). A doctor working without a receptionist
can therefore print a slip but receives `qr_unavailable: "not_authorised"`.

This is deliberately **not** solved by inventing a capability. The options are a narrow delegated
`appointment.track_issue` capability, or extending `DELEGABLE_CAPABILITIES` — both are Product Owner decisions,
so the refusal is named and the slip still prints.

### Observation — the public tracking payload publishes an opaque appointment id

`public_payload` carries `appointment.id`. It is a surrogate key, not patient PII (no name, mobile, record
number or diagnosis), and the patient page has always received it, so it was **left unchanged** rather than
silently removed from a shipped public contract. `PATIENT_IDENTITY_KEYS` therefore does not cover it. If the
Product Owner wants the public payload minimised further, removing that key is a one-line change plus a page
edit.

### Observation — a walk-in patient has no tracking page

`tracking_tokens` links to `appointments`, so a walk-in queue entry cannot have one. The slip says so. Giving
walk-ins a tracking page is a data-model decision, not a printing one, and is not attempted here.


---

## 7. Evidence

All commands were run on this host on 28 November 2026. PostgreSQL is unreachable, so the runnable set is the
database-free and SQLite-scratch modules — the same set the previous two windows used, now 82 tests larger.

### 7.1 `backend/tests/test_queue_slip.py` — 35 tests, all pass

Covers: the token copied byte-for-byte from the entry (including a configured-width token), the booking-token
difference surfaced rather than resolved, the "no formatter here" scan, token-only identity plus the guard's
negative controls, the six printed fields and their provenance, a walk-in slip printing no room/floor/time,
layout validation, `print_count`/`reprint`, the capability set (front desk, doctor, assistant, admins; a role
with no queue work refused; a branch-narrowed grant answering only for its branch; every capability already in
the role matrix), the four QR refusals, the shared issuance helper, route mounting, scope reuse,
preview-is-a-read, print-is-audited, and the append-only reprint count on a scratch database.

### 7.2 `backend/tests/test_wave3_qr_workflow.py` — 28 tests, all pass

Covers: the QR matrix differing for URL vs URL+name and being deterministic, the PNG magic bytes and payload
dependence, an empty payload refused, the route using the one encoder, short/None/non-string tokens refused,
only `active` servable, a guessed token not reproducing the stored HMAC and the pepper changing it, the public
payload's exact key set, `my_token` from the queue entry, `patients_ahead` counting only waiting/called entries
ahead, no estimate before queueing, the in-process limiter refusing the eleventh request in a minute, the
route's rate-limit dependency and `Retry-After`, and the issue → slip → QR → page chain.

### 7.3 `backend/tests/test_wave3_queue_lifecycle.py` — 19 tests, all pass

Covers: one counter call and one formatter in `queuing/main.py`, both entry points going through them, no
`count(*) + 1`, the atomic statement's shape, a rolled-back allocation not burning a serial, serials advancing
per doctor, the closed transition table (7 statuses, 3 terminals, no repeat `call`, cancel boundaries, one
status per action, skipped recoverable), the duplicate-check-in guard, the shared live-status set and serving
rule, the board's token source, the board's tenant/branch/doctor predicates, the board publishing no patient
field, and the room snapshot's organisation predicate.

### 7.4 `frontend/tests/queue-slip.test.mjs` — 19 tests, all pass

Covers: the field list and order for a full slip, a walk-in's shortened list, every printed label existing in
both languages, the token line never substituting the booking token, the QR URL, every named no-QR reason
(including an unknown one degrading to a sentence), the four paths and `?print=1`, thermal/A4 page boxes with an
unknown layout falling back, the print body never carrying a token, the page's POST/dialog/QR-ready ordering,
the reuse of `.pqt-print-block` / `.pqt-qr`, the absence of any patient field in the page, the check-in and
walk-in success wiring, the capability mirror, the frontend/backend layout agreement, and `/queue-history` in
the navigation.

### 7.5 Runs

| What | Command | Result |
|---|---|---|
| Backend, runnable set | `python -m pytest tests/test_collection_purity.py tests/test_role_coverage.py tests/test_synthetic_scenario_plan.py tests/test_synthetic_scenario_writer.py tests/test_token_numbering.py tests/test_wave2_scheduling_window.py tests/test_wave2_seat_allocation.py tests/test_queue_slip.py tests/test_wave3_qr_workflow.py tests/test_wave3_queue_lifecycle.py -q` | **`252 passed` in 25.26 s** (170 previous + 35 + 28 + 19) |
| Frontend, whole suite | `npm test` | **`tests 546 · pass 544 · fail 0 · skipped 2`** in 1.31 s (527 + 19; the two skips are the pre-existing dataset/render skips) |
| Production build | `npm run build` | **compiled successfully**; `/slip/[entryId]` **2.93 kB**, prerendered (● Static) |
| Working tree | `git status --porcelain` | 44 entries, all expected; no file reverted, nothing committed |

The build was run **after** a first attempt failed with `Return statement is not allowed here` — my own
misplaced `if (!slip) return null;` after the component's closing brace. It was moved above the `return (` and
the build then succeeded. The failure is recorded rather than hidden: it is the reason a syntax check of a new
page is worth the two minutes.


---

## 8. What is NOT verified, and why

| Item | Why not | What would settle it |
|---|---|---|
| The two slip routes over HTTP (preview, print, audit row, reprint flag) | `SessionFactory` needs PostgreSQL; **B-5**: 5432/5433/5434 closed, 55432 accepts TCP but never completes the handshake, no Docker CLI | a PostgreSQL instance and the slip routes exercised end-to-end |
| Duplicate check-in refused, branch/doctor scope 404s on the slip | same | the queuing suite against a database |
| A genuine two-connection token-allocation race | SQLite serialises writers; a race there proves nothing | PostgreSQL with two sessions |
| The durable rate-limit bucket across workers | `tracking_rate_buckets` is a table | two workers against one database |
| Thermal/A4 rendering, margins, QR size on paper | no printer attached to this host | the manual procedure (§9) |
| A phone camera reading the QR and opening the page | no phone in this session | the operator checklist |

Nothing in this report is graded VERIFIED or ACCEPTED. The evidence standard (`.clinerules` §7) is applied
strictly: IMPLEMENTED means the code exists and is reachable, TESTED means the named tests pass in this tree.

---

## 9. Manual verification required

Detailed steps, with what counts as a pass and what to record, are in
`docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`. In short:

1. **Thermal (80 mm).** Print a slip from a real entry. Pass: one page, nothing clipped, the token readable at
   arm's length, the QR square and quiet zone intact. Record the printer model and the browser.
2. **A4.** Same slip with the layout set to A4. Pass: a single sheet, nothing spilling to a second page.
3. **Phone camera.** Scan the printed QR with a phone's own camera app (not a third-party scanner). Pass: the
   browser opens `…/track/<token>`, the page shows that token, the doctor, the date and the status, and no
   patient name or mobile number appears anywhere on the page or in its URL bar.
4. **Consistency.** The token on the paper, on `/queue`, and on the wall board are the same string.
5. **Reprint.** Print the same slip twice. Pass: the second paper says "reprint", the QR is the same one, and
   the first card still opens the page (a reprint must never invalidate it).

Do not record "camera verified" on the strength of a desktop QR reader: the checklist exists because a phone
camera, a printed thermal code and a demo hostname are three things that can each fail on their own.

---

## 10. Governance and skill compliance

| Requirement | How it was met |
|---|---|
| `.clinerules` §2 routing (read `docs/governance/AMSDP_Docs_Index_V1.0.md` first) | the index was read before any edit; the domains were frontend UI, backend API, multi-tenant scope, audit and queue/token workflow |
| §3 non-negotiables | tenant scope derived from the token (`_scoped_entry_or_404`, `branch_accessible`, `can_access_doctor`); cross-tenant and cross-branch answer **404**, not 403; the print refusal that *is* a capability refusal answers **403** only after the entry is already visible to the caller; audit is append-only and the reprint flag is derived from it; no secret, token or JWT is logged (only `token_prefix`); nothing was deleted or rewritten |
| §4 domain table rows applied | frontend UI (`saas-frontend-ux` as adapted), backend API (`saas-application-security`), multi-tenant data (`saas-multitenant-data`), dashboard/queue workflow (Business Rules Parts V–VII), audit (`saas-observability`), documentation (§11/§12) |
| §5 skills | **none installed**; the governance documents were used instead, and no skill is claimed |
| §6 compliance section | this section, with the real results in §7 and the unproven items in §8 |
| §7 evidence standard | every claim is marked IMPLEMENTED / TESTED / VERIFIED / ACCEPTED; nothing is upgraded by a green suite |
| §9 execution boundaries | no destructive git operation, no service restart, no deploy, no test run against the Ubuntu demo database; the two long suites were invoked read-only |
| §11 output location | this report in `docs/implementation/`, the checklist in `docs/operations/`; no new folder; no existing document overwritten |
| §12 reading policy | the index, the Business Rules sections for tokens/queue/audit, the MP-11 design, and the previous Wave 2 report were opened by path in this session |

**Product decisions required (F-W3-02):** whether doctors may issue patient tracking links. Everything else was
decidable from the approved rules.

---

## 11. Placement and index

- This report: `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md` (new file; no
  collision).
- Operator procedure: `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` (new file; no
  collision).
- `docs/governance/AMSDP_Docs_Index_V1.0.md`: **Revision 69** registers both documents and the changed source
  files.
- `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`: **WP-05** records this window.
- `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`: W3.1, W3.2 and W3.3 items ticked or
  annotated with their state.

No migration. No schema change. No new dependency (`qrcode` was already in use).
