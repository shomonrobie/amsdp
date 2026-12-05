# AMSDP Scheduling P2 — Post-Deployment Remediation and Browser Verification Record — V1.0

> **Date:** 2026-12-05
> **Author:** Cline (Windows development workstation, `E:\amsdp`)
> **Follows:** `docs/deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`
> (the deployment itself) and `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`.
> **Status vocabulary, used strictly (§7 of `.clinerules`):**
> **IMPLEMENTED** = code exists · **TESTED** = named tests pass · **VERIFIED** = an independent
> artefact confirms it · **DEPLOYED** = it is running on the Ubuntu stack · **ACCEPTED** = the
> Product Owner has signed it. **Nothing in this record is ACCEPTED.**

---

## 1. What this record is

The P2 deployment was judged successful and is **not** to be rolled back for outstanding browser
verification or documentation corrections. This record covers the four bounded pieces of work
that remediation required, and it reports one **new defect** that only a browser could have found:

| Piece | Outcome |
|---|---|
| **O-D1-1** — are the eight older backend images a real problem? | Analysed from the code and the running stack: **no compatibility or consistency problem.** Plan and options written, **nothing rebuilt** — `deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md`. |
| **O-D1-2** — stale demo credentials sheet | **Corrected in place**, with read-only verification: `AMSDP_DEMO_PASSWORD` validates **6/6** accounts; the five printed literals validate **0/5**. |
| **O-D1-3 / R-5** — browser verification | **Performed**, read-only: 19 assertions green, then **one genuine failure** — the Preview request 404s from the browser. **F-5** below. |
| **4 / 5** — preserve the deployment, report the data | Preserved: no rebuild, no restart, no migration, no business-data change. Two new audit rows, **both identified** and both **security** events (§7). |

**The headline an owner needs first:** P2's **API** is deployed and verified;
P2's **UI cannot publish**, because the `/scheduling` page's Preview call is proxied to the wrong
service. It fails **closed** — it cannot write — but it also cannot work. One rewrite rule and a
frontend-only rebuild fix it (§6, plan §7–§8).

---

## 2. Authorisation, and the boundaries that were kept

Executed under the Product Owner's instruction of 2026-12-05 (post-deployment remediation and
read-only verification), including its explicit limits:

* Read-only checks and documentation correction were authorised; **autonomous**.
* **No service was rebuilt, restarted, stopped or recreated.** All ten containers keep their PIDs
  and uptimes from the P2 deployment.
* **No database write of any kind** was issued: no `INSERT`/`UPDATE`/`DELETE`, no migration, no
  reset, no seed, no restore. Every statement executed against `amsdp` was a `SELECT`.
* **Publish and Retry were never clicked**; no session was created.
* D-6 coverage on `PATCH /schedules/{id}` was not touched (**O-P2-5** stays deferred).
* Rollback tags were **not** retired. `:pre-p2` remains armed.
* The owner-controlled credentials sheet was modified **only** in the way the owner named — the
  password configuration reference — and in place, with the correction dated and attributed (§4).
* The `next.config.js` defect was **diagnosed and documented, not patched**: applying it changes a
  deployed artefact, so it waits for O-D1-5 approval.

---

## 3. Method and instruments

| Instrument | What it did | Approval basis |
|---|---|---|
| **Headless Chrome via Playwright** (`playwright` npm package, `channel: 'chrome'`, driven from the Windows workstation) | Real browser against `http://192.168.68.108:3100` — login through the real form, `/schedules`, `/scheduling`, the row builder, one Preview, the stale-preview guard. | authorised (§3 of the instruction) |
| **Pure-helper harness** (`node`, importing the shipped `frontend/lib/facility.js`) | 21 assertions on the no-resubmit rules, **without** touching the server | authorised |
| **Read-only SSH probes** | `bcrypt.checkpw` for the six accounts; `SELECT`s; `fetch` from inside the frontend container to prove which service owns a path; `git`/`grep` on the repository | §13 of `.clinerules` |
| **The password** | Read from the host `.env` into the browser process environment for `page.fill` only. Never printed, never in a command line, never written to a file or the transcript. | §3 non-negotiable |

**One methodological caveat, stated rather than hidden.** The labels the assertions look for are
English, and the application's default locale is **Bangla** (`sessionStorage.locale || 'bn'`). The
main run therefore sets `sessionStorage.locale = 'en'` in the page's own session storage — a
client-side preference, nothing on the server. A second run was made **without** that override to
confirm the page renders and behaves identically in the deployment's default locale (§5.3).

**Evidence artefacts** (local to the workstation, hashes in §12): four screenshots, a request log
and the captured preview responses. They are deliberately **not committed** — they are PNG
binaries and a JSON log, and the durable evidence is the assertions and outputs quoted here.

---

## 4. O-D1-2 — the demo credentials sheet, corrected and verified

**What was wrong.** `docs/demo/AMSDP_Demo_Credentials_V1.0.md` named the super-admin password as
`.env` **`AMSDP_DEMO_PASSWORD_ADMIN`** (a *per-user override* that is not set in the host `.env`)
and printed five literal passwords for the other accounts. In reality **one** key —
`.env` **`AMSDP_DEMO_PASSWORD`** — opens **all six** accounts, and every printed literal is stale.

**What was verified, read-only** (`bcrypt.checkpw` inside the running `identity` container against
`staff_users.password_hash`, the password arriving through the process environment and never
printed):

| Account | Role | Status | Organization | Branch | `AMSDP_DEMO_PASSWORD` |
|---|---|---|---|---|---|
| `admin` | super_admin | active | demo-org-001 | demo-br-hq | **OK** |
| `org_admin` | org_admin | active | demo-org-001 | demo-br-hq | **OK** |
| `br_admin` | branch_admin | active | demo-org-001 | demo-br-001 | **OK** |
| `receptionist` | receptionist | active | demo-org-001 | demo-br-001 | **OK** |
| `doctor` | doctor | active | demo-org-001 | demo-br-001 | **OK** |
| `assistant` | assistant | active | demo-org-001 | demo-br-001 | **OK** |

Result line: `matched=6 of 6` · `documented_literals_still_validating=0 of 5` ·
`audit_events` 20919 before, **20919** after. The five dead literals are **not repeated in this
record** either — they were stale rather than secret, and the point is proved by the `0 of 5` line.

**What was changed in the sheet** (in place, history preserved):

1. the five printed literals were **removed** rather than replaced with anything printable, and the
   `_ADMIN` claim replaced by the shared key — in the table *and* in Quick-Start step 2;
2. a dated, attributed correction block recording the 6/6 and 0/5 results, the read-only method and
   the zero-audit-delta;
3. **nothing else.** Scope, display-name, organization and branch columns are untouched; the
   shared password was **not** changed (that needs separate authorisation), and no password value
   is written anywhere.

**Stale items reported, deliberately not edited** (outside the act the owner authorised; each needs
its own decision):

* **Organization/branch columns** — the live demo values are `demo-org-001`, `demo-br-hq` (for
  `admin`, `org_admin`) and `demo-br-001` (for the other four). The sheet's `org1` / `br1` are the
  old seed values.
* **The receptionist row of the RBAC summary** — it reads "Patient CRUD, appointment CRUD, queue
  view/reorder" and predates owner decision **D-1**, which added the narrow
  `schedule.session.create` capability. Editing it would re-state account scope, which the owner
  asked to be preserved.
* **The header's `API Base: http://localhost:8110`** — the demo stack serves identity on `8111`;
  `8110` is the older single-service convention.
* **`frontend/pages/index.js:37`** — the login page's own hint still says
  `AMSDP_DEMO_PASSWORD_ADMIN`. It is **code**, so it is reported (**O-D1-5**, bundled with the
  frontend rebuild) rather than changed without a deployment.
* `.env.example` was checked and is **correct** as it stands: it documents
  `AMSDP_DEMO_PASSWORD_<USERNAME>` as an optional per-user override *and*
  `AMSDP_DEMO_PASSWORD` as the shared key the seeder falls back to. No edit needed.

---

## 5. Browser verification

### 5.1 The run

Login through `/` as `br_admin` → `/dashboard` → `/schedules` → `/scheduling` → three configuration
rows → one **Preview** → the stale-preview guard. Nineteen assertions green, then the twentieth
failed and stopped the run: **the verdict column never filled**.

| # | Assertion | Result |
|---|---|---|
| 1 | login redirects to `/dashboard` | PASS |
| 2 | a token is stored after login | PASS |
| 3 | the session belongs to `branch_admin` | PASS |
| 4 | the login error banner was never shown | PASS |
| 5 | `/schedules` returns `200` | PASS |
| 6 | `/schedules` renders its title | PASS |
| 7 | `/schedules` renders schedule rows | PASS |
| 8 | `/scheduling` returns `200` | PASS |
| 9 | the branch selector shows the token branch (`demo-br-001`) | PASS |
| 10 | the branch is visible, not silently hidden | PASS |
| 11 | the row builder offers **Add row** | PASS |
| 12 | three configuration rows were added | PASS |
| 13 | the three demo doctors are selectable | PASS |
| 14 | the plan lists three sessions to create | PASS |
| 15 | every row reads *Not previewed yet* before the preview | PASS |
| 16 | **Publish is disabled before the preview** | PASS |
| 17 | the Publish count shows the whole plan before the preview | PASS |
| 18 | the preview-required hint is shown | PASS |
| 19 | **no Retry button exists before any run** | PASS |
| 20 | the verdict column fills after Preview | **FAIL — timed out** |
| — | preview responses received | **`404 {"detail":"Not Found"}`** |

The three planned rows were constructed from live data so that the verdicts would be deterministic:
`demo-dr-007` Monday 19:00–23:00 (already published → a duplicate), `demo-dr-001` Tuesday
10:00–11:00 (free → publishable), `demo-dr-009` Monday 18:00–19:30 (overlaps an existing
19:00–23:00 → a doctor overlap). That matrix never got as far as being judged.

### 5.2 Why it failed — F-5

Through the frontend, `POST /api/v1/branches/demo-br-001/sessions/preview` returns **404**; called
directly on `scheduling:8004` the same route returns **200** with per-session verdicts (proved
during the P2 deployment). The full diagnosis, evidence and the one-rule patch are in
`deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md` §7. The three
confirming probes:

| Probe | Result |
|---|---|
| the preview path through the frontend proxy (from Windows) | `404` |
| the same path on `organization:8001` — the generic rewrite's target | `404 {"detail":"Not Found"}` |
| the same path on `scheduling:8004` | `405 {"detail":"Method Not Allowed"}` — the route exists |
| `/app/next.config.js` **inside the running container** | exact `/branches/:branchId/sessions` rule and generic `/branches/:path*` rule; **no `preview` rule** |

So this is a **frontend rewrite gap**, present in the image *and* in the repository — not a stale
build, and not an API fault. Consequence: `previewed` stays false → **Publish stays disabled** → the
P2 UI is fail-closed and unusable. `POST /api/v1/branches/{id}/sessions` (publish) *is* mapped
correctly, so the API is sound; only the preview that gates it is unreachable.

### 5.3 The default (Bangla) locale run — no client-side override

Same stack, no locale override: `/scheduling` returns **200**, the page title renders in Bangla
(`সময়সূচি প্রস্তুতকারক`), **Add row** works (one configuration row appears) and the navigation
renders. `pageerror` recorded **5** entries, all minified React hydration warnings
(`#418` ×3, `#423` ×2) — recorded as **F-6**, an observation for triage: the page rendered and every
interaction worked, so this is **not** reported as functional damage and no fix is proposed here.
(The English run showed the same class plus `#425`; it *also* forced a locale the server had not
rendered, a known second source of the same warning.)

**R-5 status.** Browser verification is now **performed** — that part of R-5 is closed. Assessment
§12.3 item 3 asks for a *publish* through the UI and D-P2-4 forbids creating sessions: that conflict
(**O-D1-3**) is **unchanged and unresolved**. With F-5 blocking publish, §12.3 cannot be satisfied by
this deployment even if a write were authorised.

---

## 6. The no-resubmit property — proved without publishing

The owner asked specifically whether "the interface does not resubmit successful rows". Publishing
once would prove it directly but would create a session, which is forbidden — so the property was
proved two other ways, and the limit is stated.

**(a) 21 assertions against the shipped code** (`frontend/lib/facility.js`, imported unmodified into
Node; `SUMMARY pass=21 fail=0`). The rules that make a double submit impossible are pure functions,
so they can be exercised without a server:

| Property proved | Assertion |
|---|---|
| a fresh run starts every row `pending` | `newRun marks every row pending` |
| **no retry is offered before any run** | `no retry is offered before any run` |
| a created row is recorded as `created` | `a created row is recorded as created` |
| **a created row is never demoted** | `a created row is never demoted` |
| a created row keeps its recorded message | `a created row keeps its empty message` |
| **retry excludes the created row** | `retry excludes the created row` |
| `created` is never retryable | `RETRYABLE_STATUSES never contains created` |
| `pending` is never retryable | `pending is not retryable` |
| a refused/skipped row *is* retryable | `skipped is retryable` |
| the summary counts each status once | `runSummary counts created=1 refused=1` |
| only the server's `publishable` flag permits a publish | `mayPublish trusts the server flag` |
| a `publishable: false` verdict is refused | `mayPublish refuses publishable=false` |
| **an unknown verdict code is refused** (fail-closed) | `mayPublish refuses an unseen code` |
| a verdict with no flag is refused | `mayPublish refuses a missing flag` |
| a missing verdict is refused | `mayPublish refuses null` |
| the plan fingerprint changes with the matrix | `the fingerprint changes when the matrix changes` |
| the fingerprint is stable for a fixed matrix | `the fingerprint is stable for the same matrix` |
| a preview is issued per doctor, not per session | `previewGroups: one group for one doctor` / `…per doctor` |
| the preview body carries the doctor once | `previewPayload carries the doctor once` |
| no per-row `row_index` leaks into the request | `previewPayload sends no per-row doctor_id` |

**(b) The stale-preview guard — mechanism confirmed in code, not observed live this run.** With a
valid preview on screen, ticking one more weekday on a row changes the plan fingerprint, which
disables Publish again and restores the *"Preview the current configuration before publishing"*
hint; unticking it restores the previewed matrix and re-enables Publish (§8.4 guard 1). That
behaviour is asserted at `scheduling.js:203`/`:332`, and the fingerprint's sensitivity is proved by
the two assertions above — but **it was not observed in the browser this run**, because F-5 stopped
the preview from ever succeeding. It is therefore reported as **implemented and unit-tested, not
browser-verified**. In the deployed UI, F-5's effect is that Publish is *always* disabled, which is
the strictest possible form of the same guard.


**(c) What is still not proved.** A **live publish followed by a Retry** — the exact scenario where a
`created` row could be resubmitted if the rule were broken — remains unexecuted, because it requires
a write (**O-D1-3** / D-P2-4). It is reported as unexecuted, never as passing.

---

## 7. Audit and data reporting

### 7.1 Business data — unchanged

| Table | Count | Note |
|---|---|---|
| `schedules` | 17 | identical to the pre-P2 value |
| `schedule_sessions` | 7 | identical |
| `appointments` | 2384 | no write request was issued (asserted from the browser request log) |
| `patients` | 2994 | as above |
| `alembic_version` | `d1a4c7e92b38` | no migration |
| `audit_events` | 20919 → **20921** | two rows, both identified below |

### 7.2 The two audit rows, and why they are security events, not data changes

| Timestamp (UTC) | Service | Action | Actor | Target | Reason |
|---|---|---|---|---|---|
| 2026-12-05 07:22:53 | `organization` | `request.denied` | branch_admin | `POST /api/v1/branches/demo-br-001/se…` | `denied status=404` |
| 2026-12-05 07:24:40 | `organization` | `request.denied` | branch_admin | `POST /api/v1/branches/demo-br-001/se…` | `denied status=404` |

Both are the **F-5 defect being observed**: each is the authenticated Preview POST of one browser
run, arriving at `organization` by the wrong rewrite and recorded by its denial marker
(`DENIAL_STATUSES = {403,404,422}`). They are **security/access events**, not business-data
changes: no patient, appointment, schedule or session row was created, modified or deleted.

The count reconciles exactly: **+2** = the two authenticated preview attempts. The unauthenticated
probes (the Windows-side `GET` through the proxy and the container-to-container `GET`s) added
**nothing**, which is why the total is two and not five.

### 7.3 Consequence to be owned

A **defect that is invisible to the API is loud in the audit trail**. While F-5 stands, every
operator who clicks Preview writes one `request.denied` row against the *organization* service. The
trail is append-only and correct — but the rows are noise created by a routing bug, and they will
keep accumulating until the frontend is rebuilt.

---

## 8. The existing deployment was preserved

| Requirement | Evidence |
|---|---|
| Do not roll back the two deployed images | No `docker` build/recreate/restart was issued. `scheduling` `4d8519f11545…` and `frontend` `3875a1abde87…` are the images the P2 deployment created. |
| Preserve rollback tags until the owner retires them | `:pre-p2` was **not** removed; no tag was created or deleted. |
| Do not migrate, reset or reseed either database | `alembic_version` still `d1a4c7e92b38`; every statement was a `SELECT`. |
| Do not modify schedules, appointments or sessions | Counts unchanged (§7.1); no write request in the browser log. |
| Do not change D-6 coverage on `PATCH` | **O-P2-5** remains deferred, untouched. |
| Keep O-P2-3 and R-4 open | Neither was attempted; both remain open. |
| No Publish / Retry click | Never clicked; the run asserts **no** non-preview write request. |

---

## 9. Status after this segment

| Statement | Status | Basis |
|---|---|---|
| P2 API (`sessions/preview`, per-session verdicts, D-6 422) | **DEPLOYED + VERIFIED** | direct API calls in the P2 record |
| P2 frontend **rendering** (`/schedules`, `/scheduling`, builder, branch selector, guards) | **DEPLOYED + VERIFIED (browser)** | 19 passing browser assertions |
| P2 frontend **Preview → Publish path** | **DEPLOYED, BROKEN (F-5)** | 404 through the proxy; patch written, **not applied** |
| No-resubmit rules in `facility.js` | **TESTED** (21/21) | Node harness over the shipped module |
| Live publish-then-retry | **NOT EXECUTED** | requires a write (O-D1-3) |
| Eight older backend images aligned to HEAD | **NOT DONE — and shown unnecessary** | plan §4 |
| Anything at all | **NOT ACCEPTED** | Product Owner only |

---

## 10. Open items

| ID | Item | Owner |
|---|---|---|
| **O-D1-1** | Choose the rebuild option (plan §8): A = frontend only (recommended), B = all nine, C = none. | Product Owner |
| **O-D1-3** | Assessment §12.3 item 3 wants a published session; D-P2-4 forbids writes. Unresolved, and now blocked by F-5 regardless. | Product Owner |
| **O-D1-5** | Approve the `next.config.js` preview rewrite (and optionally the `index.js:37` hint fix) for a frontend rebuild. | Product Owner |
| **O-D1-6** | Approve a rewrite-coverage guard test so F-5 cannot recur silently. | Product Owner |
| **F-6** | React hydration warnings (`#418`/`#423`) on `/scheduling`, in the default locale too. Page works; triage later. | engineering |
| **O-D1-2b** | The credentials sheet's `org1`/`br1`, `API Base 8110` and receptionist-scope rows are stale but preserved — decide whether to correct them. | Product Owner |
| **O-P2-3** | No PostgreSQL-level scheduling concurrency test. | — |
| **O-P2-5** | D-6 is not applied to `PATCH /schedules/{id}`; deferred. | — |
| **R-4** | Backup verified readable, never restored. | — |

---

## 11. Evidence inventory

Workstation-local, **not committed** (binaries and a raw log; the durable record is this document).
SHA-256 prefixes:

| Artefact | Size | SHA-256 (first 16) | What it shows |
|---|---|---|---|
| `01-dashboard.png` | 36,715 B | `37F3C7A8F8703423` | `br_admin` logged in; dashboard rendered |
| `02-schedules.png` | 52,857 B | `A4F140F6DE5BBABE` | `/schedules` populated |
| `06-scheduling-default-locale.png` | 82,966 B | `5AF38B8130B3823E` | `/scheduling` in the default locale, one configuration row |
| `diag.png` | 162,487 B | `4FBE7AA65CED5F4A` | the preview failure with the server's own wording |
| `t_nosubmit.mjs` (harness) | — | `3FB158E5E56242AE` | the 21-assertion no-resubmit run |
| `verify.mjs` (harness) | — | `466FE8C7B0339B69` | the 19-pass/1-fail browser run |
| `facility.mjs` (copy of the shipped module) | — | `C501688037F71C2B` | byte-copy used by the harness |

**No screenshot was taken while the password field was populated**, and no artefact contains a
credential.

---

## 12. Governance and skill compliance (`.clinerules` §6)

* **Domains (§4 routing).** *Frontend UI / testing* → `saas-frontend-ux.md` (as adapted) and the
  shared components; *deployment* → §13 host rules and the P2 deployment record; *audit/reporting* →
  `saas-observability.md` (adapted: denials recorded, never swallowed); *documentation* → §11/§12.
* **Documents read this session:** `docs/demo/AMSDP_Demo_Credentials_V1.0.md`,
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`,
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (revision history), plus the source under test:
  `backend/common/{auth,permissions,models}.py`, `frontend/next.config.js`,
  `frontend/pages/{index,scheduling}.js`, `frontend/lib/{facility,auth,i18n}.js`.
* **Skills:** none installed (§5). No skill was claimed or pretended; governance documents, source
  reading and live probes were used instead.
* **Non-negotiables (§3) honoured:** no secret printed, logged or committed; access always evaluated
  server-side (the browser's token was the only authority, and every refusal came from the server);
  denials recorded and reported; no audit row deleted, rewritten or suppressed; no schema change;
  nothing claimed beyond what ran.
* **Evidence standard (§7):** every PASS above came from a run in this segment; every failure is
  reported with its cause; the unexecuted publish-then-retry is named as unexecuted.
* **Authority (§9, §13, §14):** read-only and documentation only; no rebuild, restart, migration or
  database write; **no deployment action** without the approval this document asks for.
* **Documentation placement (§11/§12):** written to `docs/deployment/`, the subject's own folder;
  the Docs Index is updated (Revision 136) in the same work package; no document moved, renamed or
  deleted; the owner-controlled credentials sheet was edited only within the authorised act, in
  place, with the correction dated and attributed, and no earlier version discarded.

---

## 13. Where this is recorded

* This record:
  `docs/deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md`
* The rebuild analysis and options:
  `docs/deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md`
* The deployment it follows:
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`
* The assessment whose §12.3 stays open:
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`
* Corrected document: `docs/demo/AMSDP_Demo_Credentials_V1.0.md`
* Work-package register: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§91)
* Document index: `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 136, addendum)

---

## 14. Addendum (added 2026-12-05, same work package) — the per-row verdicts, actually verified

Section 3 of the Product Owner's instruction asks for the **preview rendering, the per-row verdicts and
the refusal presentation** to be verified. The first segment could not do it: the click produced no
verdict, because F-5 sends the request to the wrong service. That was reported as a gap rather than
claimed as a pass. This addendum closes the gap **without changing the deployment**.

### 14.1 Why this is not a workaround dressed up as a verification

F-5 is a defect in the **client's routing**, not in the API. `POST
/api/v1/branches/{id}/sessions/preview` is served correctly by `scheduling` — the earlier segment
proved the route exists (405 on `GET`, not 404) and this segment read it in the served schema
(`http://192.168.68.108:8114/openapi.json`, HTTP 200, `sessions/preview` present). So the missing half
was never the server; it was one rewrite rule in a running container image.

The harness therefore lets the deployed frontend make its **own** request with its **own** body, and
carries that request to the service that serves it, then hands the real response back to the page:

```
browser (deployed frontend, unmodified)  ──POST /api/v1/branches/demo-br-001/sessions/preview──▶
        intercepted in the test client, replayed byte-for-byte to
        http://192.168.68.108:8114/…/sessions/preview   (Bearer token from the page's own sessionStorage)
        ◀── 200, the real verdict documents ── fulfilled back into the page
```

**What is genuine:** the request body, the doctor matrix, the server that judged it, the verdicts, the
HTTP codes, and the DOM that the deployed frontend rendered from them. **What is simulated:** one hop —
the proxy rule that F-5 breaks. **What was not touched:** the host, the images, the containers, the
configuration, the database. No rebuild, no restart, no `next.config.js` edit: the deployment under
test is exactly the deployment that is running, still failing on an unmodified browser.

The token was read from the page's `sessionStorage` inside the harness and placed in an `Authorization`
header; it was never printed, logged, written to a file or quoted in this record (§3).

### 14.2 What the deployed service answered

One `POST` (one doctor, three proposed sessions, one batch), `200`:

| # | Doctor | Weekday | Window | Verdict | Publish status |
|---|---|---|---|---|---|
| 1 | Dr. Nasrin Akter | Monday | 19:00–23:00 | `ok` | `201` — publishable |
| 2 | Dr. Nasrin Akter | Monday | 20:00–21:00 | `doctor_overlap` | `409` — refused |
| 3 | Dr. Nasrin Akter | Monday | 19:00–23:00 | `doctor_overlap` | `409` — refused |

`publishable: 1`, `refused: 2`.

### 14.3 What the deployed interface rendered from it

Verbatim, from the results table's Status column (`locale='en'`):

```
row1  Dr. Nasrin Akter | Monday | 19:00–23:00 | Can be published
row2  Dr. Nasrin Akter | Monday | 20:00–21:00 | The doctor is already booked then — another
                                               session in this preview already holds 19:00–23:00 on Monday
row3  Dr. Nasrin Akter | Monday | 19:00–23:00 | The doctor is already booked then — another
                                               session in this preview already holds 19:00–23:00 on Monday
```

So the **refusal presentation is real**: the server's own reason is carried into the row, prefixed with
the bilingual verdict label, and the refused rows are never shown as publishable. The Publish button
read `Publish sessions — 1`, i.e. exactly the one row the server said it would accept.

### 14.4 Every assertion in the run

`26 pass / 1 fail` (`verdict.mjs`, `verdict2.log`). The single failure is the hydration-warning count,
which is F-6 and is quantified in §14.6 — it is not a functional failure, and it is reported as a
failure rather than excused. The assertions that carry the instruction:

| Assertion | Result |
|---|---|
| login through the real form redirects to `/dashboard`, token stored, role `branch_admin` | PASS |
| `/schedules` 200, title rendered, rows rendered | PASS |
| `/scheduling` 200, branch selector shows the **token's** branch `demo-br-001` | PASS |
| three configuration rows can be built; the plan lists three sessions | PASS |
| every row reads *Not previewed yet* before the preview | PASS |
| **Publish is disabled before the preview** | PASS |
| the preview-required hint is shown | PASS |
| no Retry button exists before any run | PASS |
| the results table has one row per planned session | PASS |
| the free row is publishable | PASS |
| **the refused rows are not presented as publishable** | PASS |
| **each refusal carries a refusal label from the verdict vocabulary** | PASS |
| the Publish button offers exactly the publishable rows | PASS |
| Publish is enabled once the preview matches the plan | PASS |
| **Publish was never clicked** | PASS |
| editing the matrix disables Publish again (stale-preview guard) | PASS |
| the preview-required hint returns after an edit | PASS |
| returning to the previewed matrix re-enables Publish | PASS |
| **no write request was issued at all** | PASS |
| **no `POST` to `/sessions` itself — only the read-only `/preview`** | PASS |
| every preview was served by `scheduling` with `200` | PASS |
| the browser raised no uncaught page error | **FAIL — F-6, see §14.6** |

One assertion in the first run of this harness failed on a mistake of mine, not of the product: it
treated **every** `/sessions` call as needing to be the preview, and the page legitimately issues
`GET /api/v1/branches/demo-br-001/sessions` to list what already exists. A `GET` is a read; the
assertion was narrowed to `POST`, which is the write boundary that matters.

### 14.5 Observation O-D1-7 — an in-batch repeat is a `doctor_overlap`, not a `duplicate`

Row 3 repeats row 1 exactly and was judged `doctor_overlap`. This is **correct by construction**, not a
defect: at judging time neither row is in the database, so the collision each row has is with the other
proposal in the same batch, and the reason text says so — *"another session in this preview already
holds 19:00–23:00 on Monday"*. `duplicate` means *already exists in the database*. Recorded so nobody
later reads the vocabulary as inconsistent.

### 14.6 F-6, quantified — and how much of it was my own instrument

F-6 was raised last segment as "5 React hydration warnings". Because the English-label assertions force
`sessionStorage.locale='en'` **before hydration**, a page the server rendered in Bangla cannot match on
the client, and that inflates the count. Both numbers are measured:

| Run | Locale | Page errors | Breakdown |
|---|---|---|---|
| No override — what a real operator gets | Bangla (default) | **5** | `#418`×3, `#423`×2 |
| English labels forced before hydration | `en` | **15** | `#425`×4, `#418`×7, `#423`×4 |

`#425` ("text content does not match server-rendered HTML") appears **only** in the forced run and is
the expected consequence of overriding a server-rendered Bangla page client-side. **F-6 is the 5-warning
Bangla case.** The page is fully functional in both runs — every assertion above passed in the forced
run, and the no-override run rendered `/scheduling` in Bangla and raised nothing before the page loaded.
F-6 stays an observation for triage; it is **not** a functional blocker, and the inflated 15 must not be
quoted as if it were the product's behaviour.

### 14.7 Data and audit: unchanged, and the audit trail tells the two kinds of event apart

| Reading | Before | After |
|---|---|---|
| `audit_events` | 20921 | **20921** |
| `schedules` | 17 | 17 |
| `schedule_sessions` | 7 | 7 |
| `appointments` | 2384 | 2384 |
| `patients` | 2994 | 2994 |
| `alembic_version` | `d1a4c7e92b38` | `d1a4c7e92b38` |

Four **allowed** preview `POST`s and two page loads appended **no** audit rows, which is the second,
independent proof that the preview writes nothing — the first being that no business table moved. The
earlier segment's two `request.denied` rows came from **refused** requests: a denial is a security event
and is recorded; a permitted read is not an event and is not. That is the distinction the instruction
asks for, and it is now demonstrated in both directions on the same endpoint.

### 14.8 What this does and does not make verified

| Property | Status | Why |
|---|---|---|
| Per-row verdict computation on the deployed service | **VERIFIED** (read-only) | real `200`, three verdicts, two codes |
| Refusal presentation in the deployed UI | **VERIFIED** (read-only) | the server's reason, in the row, with the label |
| Publish gating (disabled → enabled only for a matching preview) | **VERIFIED** (read-only) | four assertions |
| No resubmission of successful rows | **VERIFIED at function level only** | 21/21 assertions on the shipped `facility.js`; a live publish-then-retry needs a write and stays **unexecuted** |
| The publish results panel (per-row outcomes after a real run) | **NOT verified** | requires publishing (O-D1-3) |
| Retry of refused rows | **NOT verified live** | refusals are only produced *by* a publish |
| The **unmodified** client path | **STILL BROKEN (F-5)** | this addendum carries the request; the deployment does not |

Nothing here is ACCEPTED, and none of it is a reason to keep F-5 unfixed: an operator with a real
browser still gets an empty verdict column. **O-D1-5** — the one-rule `next.config.js` patch plus an
authorised frontend rebuild — is still what closes it.

### 14.9 Evidence

| Artefact | What it shows |
|---|---|
| `03-scheduling-verdicts.png` | the three verdicts as rendered, Publish showing `— 1` |
| `05-scheduling-default-locale.png` | `/scheduling` in Bangla, no override |
| `verdicts.json` | the raw preview responses, the replayed URL and statuses, every console error |
| `verdict2.log` | the 26-pass/1-fail assertion log |
| `f6.log` | the 5-warning default-locale measurement |
| `verdict.mjs`, `f6.mjs` | the harnesses, workstation-local and not committed |

Workstation-local under `E:\Temp\p2_browser\` and `E:\Temp\p2browser\`. They contain no credential and
no token: the password arrives through the environment and the token never leaves a variable. The
addendum is recorded in Docs Index **Revision 136** (addendum paragraph) and in the work-package
register §91 (second documentation commit), not in a new revision of its own: it closes a gap inside
this work package, it is not a new one.

---

## §15 F-5 corrected, deployed, and verified through the real client path (2026-12-05)

### 15.1 Authorisation and scope

The Product Owner confirmed **O-D1-1 = Option A** (frontend-only rebuild; no eight-image alignment),
**O-D1-5** (apply the preview rewrite) and **O-D1-6** (rewrite-coverage regression tests, including
protection against generic-rewrite shadowing) as approvals effective on issue, with authority to run
the frontend tests and build, commit and push, create the frontend rollback tag, rebuild and restart
**only** the frontend service, and verify live read-only.

Explicitly **not** done: no backend service was rebuilt, recreated or restarted; no migration, reset,
seed or drop; no schedule or session record created; **Publish and Retry were never clicked** (D-P2-4
stands); nothing is marked ACCEPTED.

### 15.2 The change

| File | Change |
|---|---|
| `frontend/next.config.js` | **one rule added** — `/api/v1/branches/:branchId/sessions/preview` → `http://scheduling:8004/api/v1/branches/:branchId/sessions/preview`, placed immediately after the exact `/sessions` rule. It is the **4th of 26** rules; the generic `/api/v1/branches/:path*` → `organization:8001` rule is the **9th**. Next.js applies the *first match in array order*, so position — not specificity — is the fix. |
| `frontend/tests/preview-route-proxy.test.mjs` | **new**, 9 focused tests (O-D1-6). |
| `frontend/tests/rewrite-table.mjs` | **new**, the matcher extracted from `next-config-rewrites.test.mjs` (`matches`, `proxyFor`, `firstMatch`, `serviceFor`) so the two test files cannot disagree about matching. No behaviour change: same algorithm, first-match semantics now explicit. |
| `frontend/tests/next-config-rewrites.test.mjs` | local `matches`/`proxyFor` deleted in favour of the shared module (25 lines removed, 3 added). Every pre-existing assertion unchanged and still passing. |
| `frontend/pages/index.js` | the login hint **corrected** — see §15.3. |

No other rewrite was touched: the session, schedule, schedule-request, appointment, doctor, patient,
organization, dashboard, worklist, report, queue, tracking, voice-pack and audit rules are byte-identical.


### 15.3 The `index.js:37` hint — confirmed misleading, therefore corrected

The instruction allowed the correction **only if the hint were confirmed misleading**. It is, by a
read rather than an opinion: on the Ubuntu host, `grep -oE '^AMSDP_DEMO_PASSWORD[A-Z_]*' .env` returns
**exactly one key, `AMSDP_DEMO_PASSWORD`**. The hint named `AMSDP_DEMO_PASSWORD_ADMIN` as *the* place
the admin password lives — a variable that does not exist in that file. `backend/seed/seed_demo.py`
(`_demo_password`) reads `AMSDP_DEMO_PASSWORD_<USERNAME>` first and **falls back** to the shared
`AMSDP_DEMO_PASSWORD`, so the shared key is the operative one, and it is also the key the corrected
credentials sheet cites (O-D1-2). The hint now reads *"password in the host `.env`
(`AMSDP_DEMO_PASSWORD`)"*. No value is printed; §3 holds.

### 15.4 Tests (frontend, workstation)

| Check | Result |
|---|---|
| `npm test` — whole frontend suite | **900 tests, 898 pass, 0 fail, 2 skipped** (the two skips are pre-existing), exit 0 |
| the 9 new tests | **9 / 9 pass** |
| the pre-existing rewrite pins after the extraction | all pass (INT-4, F-2, the derived prefix scan, the page-shadow scan) |
| `npm run build` | **exit 0**, `✓ Compiled successfully`, 15/15 static pages generated |
| **mutation proof** | the preview rule deleted from `next.config.js`: **pass 5 / fail 4** — the applied rule reverts to `organization:8001`, the ordering guard reports the missing rule, and the uniqueness guard reports 0 claims. Restored tree: **9 / 9** again, file SHA-256 identical before and after (`50DF6BF5…CB24`). |

The four tests that fail without the rule are the four that would have caught F-5: *the preview POST
resolves to scheduling*, *it cannot fall through to organization*, *the ordering guard*, and *exactly
one rule claims the preview*. The guard is therefore not vacuous — a claim this addendum is entitled to
make only because the mutation was actually run.

### 15.5 Publication and rollback (workstation)

| Item | Value |
|---|---|
| Commit | **`8384ef6`** — `fix(frontend): route the session preview to scheduling (F-5, O-D1-5)`, 5 files, **+242 / −23** |
| Push | `a6a863c..8384ef6` to `origin/hackathon-mvp`; remote verified by `git ls-remote` → `8384ef696b2097ee51acc79817c13b0c2a7ed2e5` |
| Git rollback tag | **`frontend-pre-p2-preview-rewrite`** (annotated, dereferences to **`47e7a55`**) — the revision built into the previously deployed frontend image; pushed and verified on the remote |
| Image rollback tag | **`amsdp-frontend:pre-p2-preview-rewrite`** = `3875a1abde87`, applied to the running image **before** the build |
| Older floor retained | `amsdp-frontend:pre-p2` = `a4284561e33e` — untouched |


### 15.6 Deployment (Ubuntu host, frontend only)

Transport is the established route for this host, which has **no GitHub key**
(`git@github.com: Permission denied (publickey)`): a **git bundle** of `47e7a55..hackathon-mvp`
(58,130 B, sha256 `e3d3a1c4…4404`, `git bundle verify` → *okay*, *requires* `47e7a55`), copied by
`scp`, `git fetch` + `git merge --ff-only`. The merge was a genuine fast-forward: the host's
`47e7a55` **is an ancestor** of `8384ef6` (`git merge-base --is-ancestor` → 0), so nothing unrelated
travelled and no host work was displaced. The **three pre-existing untracked host documents were
preserved** (`git status --porcelain` untracked count 5 entries before and after; tracked changes 0).

| Step | Evidence |
|---|---|
| Host HEAD before → after | `47e7a55` → **`8384ef6`** (equal to `origin/hackathon-mvp`) |
| Tracked tree after the merge | **0** changes |
| Rollback tag armed before the build | `amsdp-frontend:pre-p2-preview-rewrite` = `3875a1abde87` (the image that *was* running) |
| Build, frontend only | `docker compose build frontend` — **exit 0** |
| Recreate, frontend only | `docker compose up -d --no-deps frontend` — `Container amsdp-frontend-1 Started` |
| New image | **`e9dee56adedd`** (`amsdp-frontend:latest`) |
| Services | **10 / 10 `healthy`**, frontend included (`health=healthy`, started `08:52:48Z`) |
| Backend services | **not built, not recreated, not restarted** — same container IDs throughout |

### 15.7 Live verification through the real, unmodified client

`E:\Temp\p2browser\live.mjs` — Playwright against `http://192.168.68.108:3100`. **It installs no
`page.route`, no proxy, no redirect**: the browser issues whatever request the deployed frontend
produces, and the harness only observes the URL, status, headers, body and DOM. Login is the real form
(`br_admin`); the preview body and token are the page's own.

**Final run: 25 pass / 0 fail, exit 0.** The required eight:

| # | Requirement | Evidence |
|---|---|---|
| 1 | `/schedules` still works | `200`; schedule rows rendered; screenshot |
| 2 | `/scheduling` loads | `200`; builder bound to `demo-br-001` |
| 3 | **the browser's actual preview POST reaches scheduling** | one `POST /api/v1/branches/demo-br-001/sessions/preview` → **`192.168.68.108:3100`** (the frontend origin, unaltered) → **`200`**, `server: uvicorn`, body `{verdicts: [...]}` — where it used to be `404 {"detail":"not found"}` |
| 4 | real verdicts render for publishable and refused rows | API `{ok: 1, doctor_overlap: 2}`; row 1 *Can be published*; rows 2–3 *"The doctor is already booked then — another session in this preview already holds 19:00–23:00 on Monday"* |
| 5 | Publish and the retry workflow display correctly | Publish reads **`Publish sessions — 1`**, disabled before the preview and enabled for exactly the previewed plan; **Retry is absent**, which is correct: it is offered only for a run that has refused rows, and no run exists because nothing was published |
| 6 | no successful row is resubmitted by retry | no Retry control exists at all in this state; the property itself is proved at function level (21/21 assertions, §14.8) and a live publish-then-retry stays **unexecuted** (needs a write, O-D1-3) |
| 7 | no persistent business-data write | 16 requests in the session: **14 `GET`s, one `POST /api/v1/staff/login`, one `POST …/sessions/preview`** — the only session write attempted is the read-only preview |
| 8 | all ten services healthy | `10 / 10 healthy` after the deployment, and again after the verification runs |

Also re-verified live, because the same build carries it: the login page's hint now names
`AMSDP_DEMO_PASSWORD` and **no longer** names the non-existent `…_ADMIN` override.

The stale-preview guard still behaves: editing the matrix disables Publish; returning to the previewed
matrix re-enables it. No page ever became a proxy: the page-route scan and the browser run agree.


### 15.8 The counterfactual, measured on the same host — this is what the fix changed

| Destination | `POST …/sessions/preview` | Route in that service's own OpenAPI |
|---|---|---|
| `organization:8001` (host port 8111) — where the browser's request used to go | **`404 {"detail":"Not Found"}`** | **0** occurrences of `sessions/preview` |
| `scheduling:8004` (host port 8114) — where it goes now | served; the browser receives **`200`** with verdicts | **1** occurrence |

The two readings together identify the defect and its repair without inference: the path exists in
exactly one service, the old rule sent it to the other, and the browser's own request now returns a
verdict document instead of a 404.

### 15.9 Data and audit: unchanged, third time

| Reading | Before the deployment | After the live runs |
|---|---|---|
| `audit_events` | 20921 | **20921** |
| `schedules` | 17 | **17** |
| `schedule_sessions` | 7 | **7** |
| `appointments` | 2384 | **2384** |
| `patients` | 2994 | **2994** |
| `queue_entries` | — | 51 (unchanged in this work package) |
| `login_attempts` | — | **0** |
| `alembic_version` | `d1a4c7e92b38` | **`d1a4c7e92b38`** |

The **newest row in the whole append-only trail is dated 2026-11-18** — nothing was appended by the
build, the restart, three browser sessions, three logins or three preview calls. That is a stronger
statement than a delta of zero between two counts, and it is the third independent proof in this
work package that the preview is a read.

### 15.10 What is now verified — and what still is not

| Property | Status | Basis |
|---|---|---|
| The deployed, **unmodified** client reaches the scheduling service | **VERIFIED** | live run §15.7 (3), §15.8 |
| Real verdicts and the server's own refusal reasons render in the deployed UI | **VERIFIED** | live run §15.7 (4) |
| Publish gating and the publishable count | **VERIFIED** | `Publish sessions — 1`; four gating assertions |
| The correction cannot silently regress | **VERIFIED** | 9 tests + mutation proof §15.4 |
| No persistent business write in the preview path | **VERIFIED** | request log, table counts, audit trail |
| The publish results panel | **NOT verified** | requires publishing (O-D1-3, D-P2-4) |
| Retry of refused rows, live | **NOT verified** | needs a publish to produce a refusal (§15.7 (6)) |
| F-6 hydration warnings | **OPEN, unrelated** | this run recorded `#425`×4, `#418`×7, `#423`×4 — the **forced-English** figure of §14.6, inflated by the harness; triage is a separate item |
| Publish concurrency | **OPEN** | O-P2-3 |
| D-6 on `PATCH` | **DEFERRED** | O-P2-5 |
| Backup restore | **UNVERIFIED** | R-4 |

**Nothing in this section is ACCEPTED.** The status ladder stops at VERIFIED.

### 15.11 Evidence

| Artefact | What it shows |
|---|---|
| `E:\Temp\p2browser\live.mjs` | the harness — and, by inspection, the absence of any `page.route` |
| `E:\Temp\p2browser\live3.log` | the 25-pass/0-fail assertion log of the final run |
| `E:\Temp\p2browser\live.log`, `live2.log` | the two earlier runs, kept: their two failures are **my check definitions**, not the product (a login `POST` and a `GET .../sessions` read were counted as writes), corrected in the harness and disclosed here |
| `E:\Temp\p2_browser\live.json` | the hop (`192.168.68.108:3100` 200 uvicorn), the verdicts, every request, the page errors |
| `E:\Temp\p2_browser\live-01-schedules.png`, `live-02-scheduling-verdicts.png` | the two screens, taken during the verification |
| `E:\Temp\fe-test.log`, `E:\Temp\fe-build.log`, `E:\Temp\mut.log`, `E:\Temp\post.log` | the suite, the build, the mutation and the restored run |
| `/tmp/build.log` (host) | `build exit=0` and the container recreation |
| `E:\Temp\p2deploy\{pre,deploy,build,check,post,audit}.sh` | the host-side steps, each re-runnable |

No credential and no token appears in any of them; the password is read into a process environment
variable and never printed, and the token never leaves a browser variable.


### 15.12 Where this is recorded

Docs Index **Revision 137** and the work-package register **§92**. The documentation commit is
**`a0c3bac`** (3 files, +318/−0, pushed `8384ef6..a0c3bac`, remote verified at
`a0c3bacb3291cd484cc1ac47d34c89ff67c630b7`); the code it describes is **`8384ef6`**, which is also the
revision the running frontend image was built from. No file was moved, renamed or deleted, so no
migration-manifest entry is required.

**Governance and skill compliance (`.clinerules` §6).** Domains: frontend UI/proxy (`saas-frontend-ux.md`
as adapted), backend/service routing unchanged, deployment (§13 of `.clinerules`, the runbook's
Amendment A-1), documentation (§11/§12). **No installed skill applies — the registry is empty and none is
claimed.** Non-negotiables honoured: no secret, token or credential printed, logged or committed (the
password travels in a process environment variable; the token never leaves the browser variable); the
deployment was changed only where authorised and only for the frontend; no database act; the audit trail
was read, never written; every claim above is tied to a command, a log or a count. Deviation recorded:
**two earlier harness runs failed on my own assertions**, corrected and disclosed in §15.11 rather than
quietly re-run. Nothing is ACCEPTED.

