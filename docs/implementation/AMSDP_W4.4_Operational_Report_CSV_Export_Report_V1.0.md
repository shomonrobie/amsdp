# AMSDP — W4.4 / MP-23 Operational Report CSV Export — Implementation Report v1.0

- **Date:** 2026-11-28
- **Work package:** WP-09 (Master Implementation Programme **W4.4**, feature **MP-23 / BR §43**)
- **Domain(s):** backend API (report rendering), authorization, tenant isolation, frontend UI (report screen), data-integrity / audit preservation (unchanged, and stated as unchanged)
- **Status, stated per artefact —** IMPLEMENTED **yes** · TESTED (backend rendering, frontend rules, source
  contract, production build) **yes** · TESTED (database-backed API) **no — PostgreSQL BLOCKED (B-5)** ·
  VERIFIED **no** (no browser save and no live authenticated download on this host; the route's HTTP shape
  was exercised in-process against a stubbed payload, which is *not* a verified figure)
- **Report location:** `docs/implementation/` (§11). No document was moved, renamed or overwritten; no
  migration-manifest entry is required. No owner-controlled document was modified.

---

## 1. What the package asked for, and what governs it

The programme's W4.4 checklist (`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`,
the eight boxes under *W4.4 — Operational report CSV export*) asks to:

1. inspect the MP-23 report UI/API and the existing report filters;
2. implement CSV export for the operational report **using the same authorized query/filter scope**;
3. enforce report permissions **server-side**;
4. prevent cross-tenant export **and formula injection in spreadsheet software**;
5. use safe encoding, stable headers, documented date/time formats and Bangla/Unicode support;
6. ensure export totals match the report screen **for identical filters**;
7. add tests for permissions, filters, large datasets, Unicode, CSV escaping and formula injection;
8. verify an exported file opens and matches the on-screen report.

Governing documents read before any code was written (§4 routing rows *Backend API*,
*Authentication, login, sessions, RBAC, permissions*, *Multi-tenant data*, *Frontend UI*,
*Audit / data integrity*):

| Document | What it decided here |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §43 (with §4–§8 and Part X) | The five report dimensions, the headline counts, the facility-calendar day, and the rule that a report never widens what the reader may already see. |
| `frontend/lib/operational-report.js` and the MP-23 report it mirrors | The approved surface: **one** reporting endpoint and one screen. The export attaches to that endpoint; it is not a second report. |
| `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3 (adapted `saas-application-security.md`, `saas-auth-and-authorisation.md`, `saas-multitenant-data.md`, `saas-frontend-ux.md`) | The UI is never the safety boundary; the principal's organisation and branch come from the token, never from the query string; cross-tenant access fails closed as **404**; no second tenant column. |
| `.clinerules` §3, §6, §7 | Denials are recorded, never swallowed; audit is append-only (no new audit event was needed, and none was invented); never claim a capability that is not verified; report compliance and evidence honestly. |

**Two decisions taken against the temptation to add things:**

* **No `report.export` capability was invented.** The export carries the route's existing
  `require_permission("appointment.read")`. Adding a capability means changing the permission matrix by
  hand, which is a governance act and not an implementation detail — and an export grants **no data** a
  reader could not already see: it is a rendering of the payload, not a wider query.
* **No CSV is assembled in the browser.** A client-side CSV would be a second implementation of the
  figures, free to drift from the screen. The browser asks the server for the file and saves the bytes.

---

## 2. The report the export renders (read from the source, not from a summary)

`backend/appointment/reports.py`, read before a line was written and **restructured only enough to share one
computation**:

| Item | As it is now |
|---|---|
| Route (screen) | `GET /api/v1/reports/operational` → `operational_report(...)` → `_build_report(...)` → JSON |
| Route (file) | `GET /api/v1/reports/operational.csv` → `operational_report_csv(...)` → **the same** `_build_report(...)` → `render_report_csv(payload)` |
| Authority | Both routes: `Depends(require_permission("appointment.read"))`. There is no other gate, and no capability was added. |
| Parameters | Both routes: `date`, `from_date`, `to_date`, `branch_id`, `doctor_id` — identical declarations, identical defaults, identical 422s |
| Branch scope | `scoped_branch = branch_id`; if empty and the caller is **not** an org admin, `scoped_branch = auth.branch_id` — a receptionist asking for "no branch" gets their own branch, never the organisation. A `branch_id` outside the token's scope is `require_branch_access`'s non-disclosing **404**. |
| Doctor scope | A `doctor_id` not owned by the organisation is **404** ("a doctor outside this tenant is not disclosed as such"). |
| Payload keys | `from`, `to`, `facility_today`, `branch_id`, `requested_branch_id`, `doctor_id`, `appointments{total,by_day,by_doctor,by_branch}`, `status_counts`, `br43{booked,completed,cancelled,no_show,present}`, `walk_ins`, `booking_sources[]`, `queue_activity{entries,by_status,by_source,calls,transitions,avg_wait_minutes,avg_service_minutes}`, `utilisation{…,by_doctor[]}`, `reconciliation{…}` |

**Why `_build_report` was extracted.** Before this package the figures were computed inside the route
function. Two routes calling two inline copies would have been two computations, and requirement 6 — "export
totals match the screen" — would have been a promise instead of a property. There is now exactly one place the
numbers are made; `tests/test_report_export.py` enforces it with an AST guard that fails if the CSV route
acquires a query of its own.

---

## 3. What was built

### 3.1 `backend/appointment/report_export.py` — the rendering (new)

Opens no session, reads no table, counts nothing of its own: a payload in, a document out.

| Export | What it decides, and why it is there |
|---|---|
| `CSV_HEADER = ("section", "metric", "key", "value")` | The one header row, ever. **Language-neutral identifiers**, so a spreadsheet, a script or a test can rely on them and a translation can never move a column. |
| `MEDIA_TYPE = "text/csv; charset=utf-8"` | The same declaration the bytes carry (BOM). |
| `BOM = "\ufeff"` | Excel needs it to decode UTF-8; without it Bangla arrives as mojibake. |
| `LINE_TERMINATOR = "\r\n"` | RFC 4180 line ending, which every spreadsheet reader accepts. |
| `TRIGGER_CHARS`, `TEXT_PREFIX = "'"` | The formula-injection guard: `=`, `+`, `-`, `@`, tab, CR. |
| `safe_cell(value)` | Prefixes a cell whose **first non-space** character is a trigger char with an apostrophe — `" =1+1"` is still evaluated by some readers, so the probe skips spaces. A smuggled BOM cannot hide a formula. `None` renders as an empty cell, **never `0`**. |
| `build_rows(payload)` | The five dimensions in the screen's reading order as four-column rows: `report` scope, `headline`, `appointments`, `appointments_by_day` / `_by_doctor` / `_by_branch`, `status`, `walk_ins`, `booking_source`, `queue`, `queue_status`, `queue_source`, `utilisation`, `utilisation_by_doctor`, `reconciliation`. Defensive about **absence**, never about invention: a dimension the payload omits contributes no rows, a scalar it omits contributes an empty value. |
| `render_csv(rows)` | `csv.writer` with `QUOTE_MINIMAL` and CRLF does the quoting and escaping (commas, quotes, newlines) rather than a hand-written regex; `safe_cell` runs on every cell **including the header**. |
| `render_report_csv(payload)` | The single entry point. |
| `_day_text`, `download_filename(d0, d1)` | `amsdp-operational-report_<day>.csv` for a day, `…_<from>_to_<to>.csv` for a range. An unusable date degrades to `unknown`, never to a lie. |
| `content_disposition(filename)` | Built from a **whitelist** — the name is reduced to `[A-Za-z0-9._-]` before it enters the header, so a CR, a quote or a path separator cannot break the header or suggest a directory. |

**Shape: long, not wide.** A wide table would need a column per dimension, leave most of them empty, and
silently change its header when a doctor is added. `section,metric,key,value` is stable under every change the
report can undergo.

**The cost of the guard, stated rather than hidden.** A genuinely negative number would be rendered as text.
This report never produces one: every figure is a count, a duration or a percentage of a count, and all are
non-negative. `test_no_forbidden_figure_is_exported` pins the payload keys the file is allowed to read.


### 3.2 `backend/appointment/reports.py` — the route (modified, +84 lines)

```python
@router.get("/operational.csv")
def operational_report_csv(..., auth=Depends(require_permission("appointment.read"))):
    payload = _build_report(date, from_date, to_date, branch_id, doctor_id, auth)
    return Response(
        content=render_report_csv(payload),
        media_type=REPORT_CSV_MEDIA_TYPE,
        headers={
            "Content-Disposition": content_disposition(
                download_filename(payload.get("from"), payload.get("to"))),
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
```

The route adds **download headers and nothing else**. `Cache-Control: no-store` keeps an operational extract
out of any shared cache; `nosniff` stops a browser from second-guessing a declared type that is already
correct. The import of `report_export` is package-first with a top-level fallback, because the service is
imported both as `appointment.reports` (tests) and as a bare module (container entry point). No other line of
`reports.py` changed: the module docstring gained a paragraph stating the export's rule, and the report
computation moved into `_build_report` **verbatim** so both routes could call it.

### 3.3 `frontend/lib/report-export.js` — the browser's half (new)

| Export | What it decides |
|---|---|
| `EXPORT_URL_SUFFIX = '/operational.csv'`, `DEFAULT_FILENAME` | The route, next to the report it renders; the name used only when the server sends none. |
| `exportUrl(filters)` | `reportQuery(filters).replace('/operational', '/operational.csv')` — built by **rewriting the screen's own query**, not by repeating it, so the file cannot answer a different question from the report above it. |
| `filenameFromDisposition(header)` | Reads the server's name (quoted form first, then a bare token, stray quotes stripped), returns `''` rather than inventing one. The server already reduced the name to `[A-Za-z0-9._-]`, so this reads it and does not re-sanitise. |
| `fallbackFilename(filters)` | Mirrors the server's convention (`amsdp-operational-report_<day>.csv` / `…_<from>_to_<to>.csv`), so a fallback is indistinguishable from the normal case and a day and a range never share a name. |
| `exportErrorKey(status)` | `401 → loginRequired`, `403 → repNoAccess`, `404 → repNotFound` (the non-disclosing scope answer, not a bug), `422 → repBadRange`, else `repExportFailed`. A refusal is never folded into one generic "failed", which reads like a transient fault. |
| `fetchExport(fetchImpl, url, token)` | A **GET** with `Authorization` only when a token exists, `cache: 'no-store'`, returning `{ blob, filename }` or throwing with `.status`. An error body is **never** read as a file — a JSON refusal must not be saved as a `.csv` full of `{`. |
| `saveFile(blob, filename)` | Returns `false` when there is no `document` / `URL.createObjectURL` (server render, node tests) instead of pretending a file was saved; revokes the object URL immediately so the report does not stay alive as a blob. |

`fetchImpl` is injected, so status handling, header parsing and body reading are all testable without a
browser. Only `saveFile` touches the DOM, and it says so by returning `false`.

### 3.4 `frontend/pages/reports.js` — the control (modified, +57 lines)

- New state `exporting` / `exported` / `exportErr`.
- `onExport()` is guarded by `!mayRead || exporting || loading || badRange` **before** any request, and the
  button is additionally disabled while `loading`, while the range is bad, and for a day mode with no day.
- `data-testid="rep-export"` — an **outline** Button (a download is not the screen's primary action), with
  `loading={exporting}` and the label switching to `repExporting`.
- `rep-export-hint` states, in both languages, that the file is the server's own rendering of exactly what is
  displayed and that the server authorises it; `rep-export-done` prints the **saved filename**, so an operator
  can compare the file they got with the report they are reading; a failure is an `ErrorAlert` carrying the
  mapped message.
- The success path renders the confirmation **only** when `saveFile` returned `true` — a headless render
  reports the failure instead of claiming a download.

### 3.5 `frontend/lib/i18n.js` — five keys, both languages

`repExport`, `repExporting`, `repExportHint`, `repExportDone`, `repExportFailed`, added to the single
dictionary from MP-28 in **both** `bn` and `en`. No page-local dictionary and no page-local translator. The
messages an export can show (`loginRequired`, `repNoAccess`, `repNotFound`, `repBadRange`) already existed and
are re-used rather than duplicated, so a refusal reads the same in the export as in the report body.



---

## 4. Tests and evidence

### 4.1 `backend/tests/test_report_export.py` — 44 DB-free tests, green

| Group | What is asserted |
|---|---|
| Shape (3) | The header is the same four names in the same order; every row carries exactly four cells; the headings are language-neutral identifiers |
| Figures (12) | The headline figures are the payload's headline figures; the total is the published total; status rows keep the server's order; every counted dimension sums to the exported total; queue status rows sum to the queue entry count; utilisation has one row per figure per doctor; the reconciliation rows are the published reconciliation; the scope is written into the file; a withheld figure is **empty, not zero**; a true zero is written as `0`; a decimal keeps its published precision; an empty report is a valid file with zero totals |
| Formula injection (6) | A cell starting with a trigger char is neutralised (parameterised over `=`, `+`, `-`, `@`, tab, CR); a leading space does not smuggle a formula; a BOM smuggled into a value cannot hide one; ordinary values are not prefixed; a payload value cannot execute when the file is opened; the guard covers **every** column, not only the obvious one |
| Escaping (3) | Commas, quotes and newlines survive the round trip; rows end with CRLF; a semicolon or pipe needs no quoting |
| Unicode (3) | Bangla survives byte for byte; the file announces UTF-8 with a BOM; a Bangla value does not disturb the structure |
| Scale (1) | A year of days and hundreds of doctors are all written exactly once |
| Filename (4) | ISO-dated and ASCII; a day and a range never share a filename; an unusable date degrades to `unknown`, not to a lie; `Content-Disposition` is a whitelist, not a quote |
| Source contract (7) | The export is a `GET` on the reports router; **both routes are gated by the same server-side capability**; the export route has **no query of its own**; the screen route is the same computation rendered as JSON; the renderer imports nothing that could reach around the payload; the download is not cacheable; no forbidden figure is exported |

### 4.2 `frontend/tests/report-export.test.mjs` — 21 tests, green

| Group | What is asserted |
|---|---|
| URL parity (5) | The export URL is the report URL with the file suffix; a day export asks for a day and a range export for a range; an unset filter is omitted rather than sent empty; a filter value is encoded so it cannot add a parameter; the suffix is the CSV route and not a second report |
| Filename (4) | The server's name is read from `Content-Disposition`; an unusable header yields nothing rather than a guess; the fallback name is the server's own convention; the fallback prefix is the one the backend writes (the test **reads `backend/appointment/report_export.py`**, so the two cannot drift) |
| Refusals and i18n (3) | Each refusal has its own message; every message an export can show exists in **both** languages; the success message names the file |
| Request path (5) | The export is a credentialed GET that is never cached; a caller with no token sends **no** `Authorization` header at all; a missing `Content-Disposition` falls back instead of breaking; a refusal throws with its status and its body is **never** read as a file (`res.calls.blob === 0`); a network failure with no response still throws |
| Browser edge (1) | Outside a browser `saveFile` reports that it saved nothing |
| Page contract (3) | The page asks the lib rather than assembling a file (no `text/csv`, no `createObjectURL`, no `.join(',')` in the page); the export is authorized by the route, not by the button; the export button is a labelled, non-committing action |

### 4.3 `backend/tests/test_report_export_api.py` — 21 tests, **collected and BLOCKED (B-5)**

**21 tests collected** (2.39 s with this window's `--collect-only`; the run itself then reports `21 errors in
18.92 s`). They cannot execute on this host: PostgreSQL is not reachable — `psycopg2.OperationalError:
connection to server at "127.0.0.1", port 5433 failed: Connection refused` — so each test errors at fixture
setup. They are recorded as **BLOCKED**, not as passing.

| Group | What they will prove once a database exists |
|---|---|
| Download (2) | `text/csv; charset=utf-8`, `attachment` with a dated name, `no-store`, `nosniff`, BOM, header row; a range puts both days in the filename |
| Authorization (3) | A caller without `appointment.read` is **403 on both routes** (a `platform_admin` is used: `check_granted("appointment.read", "platform_admin", [])` is `False`, verified against `common/permissions.py` in this window); no token is 401/403; a foreign branch is the **non-disclosing 404** on both |
| Scope (3) | A receptionist exports only their own branch — even asking for another — and the file names the derived branch; an org admin sees the whole organisation; another organisation's rows never enter the export |
| Fidelity (3) | The exported figures equal the screen's figures for identical filters; the exported day counts still reconcile; the doctor filter keeps both reports in step |
| Refusals (1, 6 cases) | Both routes refuse the same six bad filter shapes with the **same** status |
| Data shape (4) | A Bangla booking source survives the download; a formula-shaped value is inert; an empty day downloads a valid empty report; a larger day exports every row once |

The constructors and helpers in that module were checked against the existing, proven DB-backed suite
(`backend/tests/test_operational_reports.py`): the `Appointment(...)` and `QueueEntry(...)` argument lists are
identical, so the only thing standing between these tests and a run is the missing database.

### 4.4 Negative control (mutation)

Removing `"@"` from `TRIGGER_CHARS` — the smallest possible weakening of the guard — produced:

```
FAILED tests/test_report_export.py::test_a_cell_that_starts_a_formula_is_neutralised[@]
FAILED tests/test_report_export.py::test_a_payload_value_cannot_execute_when_the_file_is_opened
FAILED tests/test_report_export.py::test_the_guard_covers_every_column_not_only_the_obvious_one
3 failed, 41 passed in 0.20s
```

`report_export.py` was then restored from a pre-mutation copy and verified **byte-identically** by SHA-256
(`1D8AF8F2…76FB` before, `1D8AF8F2…76FB` after), and the module re-ran **`44 passed in 0.07s`**. The guard is
therefore load-bearing: the suite fails when it is weakened, and passes again when it is whole.

### 4.5 The route exercised in-process (DB-free) — and what it does **not** prove

The real route and the real `report_export.py`, driven through a `TestClient` on `appointment.main:app` with
`_build_report` replaced by a fixed payload and `get_current_user` overridden — **no database, and no figures
of its own**. The probe is kept as `var/w44_route_probe.py`; its output is `var/w44_route_probe.txt`:

| Observation | Result |
|---|---|
| `GET /api/v1/reports/operational.csv?date=2026-03-10` | **200** |
| `content-type` | `text/csv; charset=utf-8` |
| `content-disposition` | `attachment; filename="amsdp-operational-report_2026-03-10.csv"` |
| `cache-control` / `x-content-type-options` | `no-store` / `nosniff` |
| Body | starts with the UTF-8 BOM; **51 CSV lines, 0 bare LF**; header `section,metric,key,value`; **50 data rows**, all four columns |
| Figures echoed | `appointments,total,,3`, `headline,booked,,1`, `walk_ins,count,,1`, `queue,entries,,2`, `utilisation,capacity,,10`, `reconciliation,by_day_sum,,3` — all present |
| A `=1+1` booking source | written as `'=1+1`; `+SUM(A1)` as `'+SUM(A1)`; **no cell in the document begins with a trigger character** |
| A Bangla booking source | `booking_source,count,অনলাইন,0` — the value survives the round trip |
| An undefined average | `queue,avg_wait_minutes,,` — an empty value, not `0` |
| `GET …/operational?date=…` | **200**, same payload |

**What this does not prove:** that the numbers are the *database's* numbers — the payload was supplied by
hand. The claim it supports is narrow and stated as such: the route, the headers, the encoding, the escaping
and the guard behave as designed end to end inside the application. It is **not** a VERIFIED figure and **not**
a live authenticated download.

### 4.6 What actually ran

| Command | Result | Log |
|---|---|---|
| `pytest backend/tests/test_report_export.py -q` | **`44 passed`** (0.08 s; a second run logged 0.07 s — the count is the claim, not the clock) | `var/w44_be_tests.txt` |
| `pytest backend/tests/test_report_export_api.py --collect-only -q` | **`21 tests collected`** | `var/w44_be_collect.txt` |
| `pytest backend/tests/test_report_export_api.py` (run) | **cannot run** — `21 errors in 18.92 s`, all at fixture setup: `psycopg2.OperationalError … port 5433 failed: Connection refused` | `var/w44_api_tests.txt`, `var/w44_api_collect.txt` |
| mutation of `TRIGGER_CHARS` | **`3 failed, 41 passed`**, restored byte-identically, re-run **`44 passed`** | `var/w44_mutation.txt` |
| `node --test tests/report-export.test.mjs` | **21 passed** | `var/w44_node_tests.txt` |
| `npm test` (frontend, full) | **`tests 627 · pass 625 · fail 0 · skipped 2`** — from `606 / 604 / 0 / 2`, i.e. +21 tests, +21 passes, the two pre-existing skips unchanged | `var/w44_fe_tests.txt` |
| `npm run build` | **Compiled successfully**; `/reports` **7.71 kB / 128 kB** | `var/w44_build.txt` |
| in-process route exercise (§4.5) | **200**, the download headers, BOM, **51 CSV lines / 0 bare LF**, the formula guard observed, Bangla intact | `var/w44_route_probe.txt` |

**Every figure above is the tail of a log in `var/` written by the command in column 1 during this wave; the
backend suite (`44 passed`) and the route probe were re-run in the closing window and reproduced exactly.** The
`var/` logs are git-ignored (`.gitignore` line 50, `/var/`): they are reproducible local evidence, and the command
in column 1 is what reproduces them. Wall-clock times are stated where measured but are not part of any claim —
the counts are.


---

## 5. The eight checklist items, closed one by one

| # | Requirement | How it is met | State |
|---|---|---|---|
| 1 | Inspect the report UI/API and filters | `reports.py`, `report_export.py`, `frontend/lib/operational-report.js` and `frontend/pages/reports.js` read before writing; the payload keys, both routes and both capability declarations are listed in §2 | done |
| 2 | Export using the same authorized query/filter scope | `operational_report_csv` calls `_build_report` with the same five query parameters and the same defaults; `exportUrl` rewrites `reportQuery`'s own output, so the file answers the question on screen | **TESTED** (source contract + URL parity) |
| 3 | Enforce report permissions server-side | `Depends(require_permission("appointment.read"))` on the CSV route, identical to the screen's; the button's guard is a convenience, and the suite asserts the route is the gate | **TESTED** (route contract); the 403 pair is BLOCKED (B-5) |
| 4a | Prevent cross-tenant export | Organisation from the token; `scoped_branch` derived from the token when the caller is not an org admin; foreign branch/doctor → non-disclosing **404**; no scope field in any filter the screen builds | **TESTED** (rendering + source); the 404 pair is BLOCKED (B-5) |
| 4b | Prevent formula injection | `safe_cell` on every cell, header included; trigger set `= + - @ TAB CR`; leading spaces and smuggled BOMs do not evade it; the negative control proves the guard is load-bearing | **TESTED** (44 green, mutation red) |
| 5 | Safe encoding, stable headers, documented dates, Bangla/Unicode | UTF-8 + BOM, RFC 4180 CRLF, `csv.writer` quoting, a fixed four-name header, ISO 8601 `YYYY-MM-DD` (the report carries no timestamps, so none is invented), decimal minutes as published; Bangla asserted byte for byte | **TESTED** |
| 6 | Totals match the screen for identical filters | One computation, two renderings: the CSV route has no query of its own and the renderer receives the payload only | **TESTED** (source + DB-free); figures against real rows **BLOCKED (B-5)** |
| 7 | Tests for permissions, filters, large datasets, Unicode, escaping, injection | 44 backend DB-free + 21 frontend + 21 collected DB-backed (BLOCKED) | **TESTED** wherever a database is not required |
| 8 | Verify an exported file opens and matches the screen | **Not done.** No spreadsheet was opened and no live download was performed on this host; §4.5 verifies the document's shape, not its figures | **not VERIFIED — stated, not claimed** |

---

## 6. Limits, deviations, and the things this report refuses to claim

- **No VERIFIED claim.** A VERIFIED state needs a second, independent artefact: a browser saving the file, a
  live authenticated download, or an exported file opened beside the screen. None happened here. The closest
  artefacts are the in-process route exercise (§4.5) and the production build, and both are described for
  exactly what they are.
- **BLOCKED (B-5).** PostgreSQL is unreachable, so the 21 API tests cannot run. They are excluded from every
  count in this report; no frontend or DB-free backend count includes them.
- **Requirements 3, 4a and 6 are proven where they can be proven without a database** — by route contracts and
  by a single shared computation — and left BLOCKED where they need rows.
- **One behaviour is a deliberate trade-off:** the apostrophe prefix turns a genuinely negative figure into
  text. The report publishes none, and `test_no_forbidden_figure_is_exported` pins the payload keys the file may
  read, so a future figure cannot quietly acquire a negative value on the way into the export.
- **No audit event was added, and none was removed.** Reading a report is not audited today (nor was it before
  this package), and the export is the same read. The denial paths it relies on (`require_permission`,
  `require_branch_access`) are the existing, audited ones.
- **No schema change, no migration.** The package adds a route and a renderer.
- **No frontend dependency was added.** `saveFile` uses `URL.createObjectURL` and an `<a download>`, both
  platform APIs.
- **The two pre-existing frontend skips** (`skipped 2`) are unchanged by this package and are not counted as
  passes.


---

## 7. Governance and skill compliance

| §4 routing row | Document applied | Evidence it was followed |
|---|---|---|
| Backend API / service endpoints | `saas-application-security.md` (as adapted, Assessment §3); Business Rules Parts II–X | One new route on the existing router; no new capability; no privileged bypass; refusals are `HTTPException`s with statuses the screen already understands |
| Authentication, RBAC, permissions | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–§8, `backend/common/permissions.py` | The route re-uses `require_permission("appointment.read")`; `check_granted` was read to confirm `platform_admin` lacks it, which grounds the 403 test instead of assuming it |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (adapted), Business Rules §4–§6, `common/auth.py` scope checks | Branch derived from the token when the caller is not an org admin; foreign branch or doctor → 404; no second tenant column; no `organization_id` accepted from the request |
| Audit / data integrity | `saas-observability.md` (adapted), Business Rules Part X | No audit write invented and no audit row removed; the export renders a read that was already permitted |
| Frontend UI | `saas-frontend-ux.md` (adapted), shared components, `frontend/lib/i18n.js` | Shared `Button`, `ErrorAlert`, `SuccessAlert`; outline rather than primary; loading state; both languages; a hint that explains the effect and the authority |
| Documentation | §11 and §12, Docs Index | This report lives in `docs/implementation/`; the execution register, the programme task list and the Docs Index were updated in the same task |

- **Skills.** §5 of `.clinerules` records that **no skill packages are installed** in this workspace (verified:
  no `.clinerules/skills/`, `.claude/skills/` or repository `skills/`). No skill was used and none is claimed;
  the governance documents above were used instead, which is what §4 prescribes for an empty slot.
- **LLM routing (§8).** This package was executed directly by the agent in the IDE session; no local-model
  routing was exercised for it and no local-model output is claimed.
- **Tests and verification performed** are listed in §4.6 with their real results. Nothing unrun is reported as
  run, and the mutation control in §4.4 is reported with both its red and its restored-green state.

---

## 8. Files touched

| File | State | Lines |
|---|---|---|
| `backend/appointment/report_export.py` | **new** | the renderer: header, BOM, CRLF, `safe_cell`, `build_rows`, `render_csv`, `render_report_csv`, `download_filename`, `content_disposition` |
| `backend/appointment/reports.py` | modified | `_build_report` extracted (+ new `GET /operational.csv`; ~+84 lines, no other behaviour changed) |
| `backend/tests/test_report_export.py` | **new** | 44 DB-free tests, green |
| `backend/tests/test_report_export_api.py` | **new** | 21 DB-backed tests, collected, BLOCKED (B-5) |
| `frontend/lib/report-export.js` | **new** | `exportUrl`, `filenameFromDisposition`, `fallbackFilename`, `exportErrorKey`, `fetchExport`, `saveFile` |
| `frontend/tests/report-export.test.mjs` | **new** | 21 tests, green |
| `frontend/pages/reports.js` | modified | `onExport`, `exporting` / `exported` / `exportErr`, `rep-export`, hint, done line, error alert (~+57 lines) |
| `frontend/lib/i18n.js` | modified | `repExport`, `repExporting`, `repExportHint`, `repExportDone`, `repExportFailed` — bn **and** en |
| `docs/implementation/AMSDP_W4.4_…_Report_V1.0.md` | **new** | this report |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | modified | W4.4 row, status and evidence |
| `docs/plan/…Master Implementation Programme…` | modified | MP-23 / W4.4 task state |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | modified | this report registered with its *Read when* |

No file was overwritten, no document was moved, and no migration-manifest entry is required — this report is a
new document in an existing subfolder (§11).

---

## 9. What is left, and what the next session should do first

1. **Run the 21 DB-backed tests** the moment PostgreSQL is available
   (`pytest backend/tests/test_report_export_api.py -q`). They are the only thing between requirement 6 and a
   TESTED figure, and they are already written and collected.
2. **Turn requirement 8 into a VERIFIED state** with one live download: sign in, open *Reports*, export a day,
   open the file beside the screen, and record the comparison. That single act closes items 6 and 8 together.
3. **Then W4.5 / Wave 5** as written in the execution register.

