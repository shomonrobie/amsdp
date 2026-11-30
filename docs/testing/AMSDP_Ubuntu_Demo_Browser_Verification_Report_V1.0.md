# AMSDP — Ubuntu Demo Host: Verification Report (credentials, MP-38, MP-04, MP-46)

| | |
|---|---|
| **Document** | `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` |
| **Version** | 1.0 |
| **Date** | 2026-11-28 |
| **Host verified** | `192.168.68.108` (owner-declared Ubuntu demo instance) |
| **Local tree verified** | branch `hackathon-mvp`, HEAD `32ae59a`; `.clinerules` still modified and untouched by this task |
| **Status** | **API-level verification complete. Browser/DOM verification NOT performed** (no browser or automation framework in this session). One product defect found on the running instance (§5). D-6 proposal presented, **not applied** (§10). |
| **Authorisation basis** | Owner instruction of this session: identify the running demo instance, produce working demo credentials, inspect MP-38 / MP-04 / MP-46, present (do not apply) the D-6 F-03 day-basis patch. Read-only: no restarts, no migrations, no database changes, no account creation, no queue entries, no commit, no push. |

---

## 1. Scope, and what was deliberately not done

**Authorised and performed:** network identification of the running instance; read-only HTTP against it; authentication of the documented demo accounts (required to answer "do these credentials work"); authenticated read-only reads of org/branch/display/voice-pack/audit state; static inspection of the served frontend bundle; drafting of the D-6 proposal.

**Not done, by instruction or by absence of a capability in this session:**

| Not done | Why |
|---|---|
| Screenshots, rendered-DOM assertions, DevTools network captures | No browser, and no Playwright / Puppeteer / jsdom in this workspace (all checked: absent). The OA-8/B-2 plan's three-part evidence standard (§5 of that plan) therefore **cannot** be met here |
| Creating, disabling or re-scoping a display | A write; not authorised |
| Creating queue entries, or touching any queue row | Explicitly excluded by the owner ("Stop before creating any queue entry") |
| Uploading/creating a voice pack, or playing audio | A write plus an audio-output act; not authorised |
| Creating a staff account, re-seeding, restarting a container, running a migration | Excluded by the standing invariants |
| Using the `admin` account | Its password exists only in the host `.env` (`AMSDP_DEMO_PASSWORD_ADMIN`); not in the repository, and guessing is forbidden |

---

## 2. The running instance, identified

| Port | What answers | Fingerprint |
|---:|---|---|
| **3100** | **AMSDP frontend (owner-declared entry point)** | Next.js, `buildId=1VuqrP7MqU8FEQndqEp2P`; `__rewrites` proxies every `/api/v1/*` prefix; serves `/`, `/queue-display/…`, `/voice-packs`, `/queue-displays` |
| 3000 | a **second**, different frontend | `lang="en-GB"`, different build — not the entry point; ignored |
| **8110–8117** | the eight AMSDP backend services | titles and versions read from each `/openapi.json` (§2.1) |
| **5433** | the stack's PostgreSQL | compose maps `5433:5432` |
| 8000 | **not AMSDP** — a PostgREST for a *different* application | schema exposes `beta_users`, `import_batches`, `customer_factors`, `comments`, `domain_events`, `queue_settings`; no AMSDP table exists there, and `organizations` answers `401` for the anonymous role |

### 2.1 Service inventory (from each service's own `/openapi.json`)

| Port | Title | Paths | Relevant surface |
|---:|---|---:|---|
| 8110 | AMSDP Identity & Access Service v0.1.0 | 8 | `/api/v1/staff/login`, `/validate`, `/capabilities`, `/users` |
| 8111 | AMSDP Organization Service v0.1.0 | 34 | `/orgs`, `/branches`, **12 voice-pack paths**, `queue-calling-config`, `announcement-config` |
| 8112 | AMSDP Patient Service v0.1.0 | 2 | — |
| 8113 | AMSDP Doctor Service v0.1.0 | 10 | — |
| 8114 | AMSDP Scheduling Service v0.1.0 | 9 | — |
| 8115 | AMSDP Appointment Service v0.1.0 | 21 | dashboard, reports, `/api/v1/dashboard/audit` |
| 8116 | AMSDP Queue Management Service v0.1.0 | 13 | `/api/v1/queue/display/{org}/{branch}`, `/queue/displays` (admin) |
| 8117 | AMSDP Audit Service v0.1.0 | 2 | `/api/v1/audit/organization/{org_id}`, `/api/v1/audit/{target_id}` |

The port map matches `docker-compose.yml` exactly (`8110→8000` … `8117→8007`, `3100→3000`, `5433→5432`), so the running stack is this repository's compose stack.

### 2.2 Which database it uses — positively identified as the **demo** database

The owner's rule was to establish the database before creating anything. It is established from inside the application; **no database console was opened**.

| Evidence | Value |
|---|---|
| `GET /api/v1/orgs` | **exactly one** organisation: `{"id":"demo-org-001","code":"UPH-001","name":"Uposhak Hospital","timezone":"Asia/Dhaka","locale":"bn","created_at":"2026-11-07 08:53:04"}` |
| `GET /api/v1/orgs/demo-org-001/branches` | `demo-br-001` (`BR-UPH-001`, "Main Branch"), `demo-br-002`, and `907face5-…` (`BR_UPH-003`, "Uttara Branch", created 2026-11-15) |
| `GET /api/v1/queue/displays` | ids `demo-disp-br1-cardio` and `demo-disp-br1-main` — **the seed's own identifiers** (`backend/seed/seed_demo.py:154`, `:168`) |
| Identity `/validate` | `organization_id: demo-org-001`, `branch_id: demo-br-001` |
| Organisation record | one tenant, fictional address `12 Gulshan Avenue, Dhaka 1212`, created by the seed run — not an operating hospital's dataset |

`seed_demo.py` is the only writer of `demo-*` identifiers (`DEMO_DISPLAYS`, `_seed_displays`), and `_tools/init_demo_env.sh` seeds them into `amsdp_demo` on its own volume (`amsdp_demo_pg_data`). A single-tenant, `demo-*`-keyed, seeded dataset is the demo database, not a developer or production one. **No real patient identifiers were read**: every probe was aggregate, configuration, or a public board carrying zero patients.

---

## 3. Demo credentials — verified, not assumed

### 3.1 Result: 5 of 5 documented accounts authenticate

Verified **twice**: directly against the Identity service (`POST :8110/api/v1/staff/login`) and **through the frontend proxy the browser actually uses** (`POST :3100/api/v1/staff/login`). Both returned `HTTP 200` with a `token` and a `user` object for every account below.

| Account | Role returned | Org / branch in the token context | Direct 8110 | Via 3100 (browser path) |
|---|---|---|---:|---:|
| `org_admin` | `org_admin` | `demo-org-001` / `demo-br-001` | 200 | **200** |
| `br_admin` | `branch_admin` | `demo-org-001` / `demo-br-001` | 200 | **200** |
| `receptionist` | `receptionist` | `demo-org-001` / `demo-br-001` | 200 | **200** |
| `doctor` | `doctor` | `demo-org-001` / `demo-br-001` | 200 | **200** |
| `assistant` | `assistant` | `demo-org-001` / `demo-br-001` | 200 | **200** |
| `admin` | *not tested* | — | — | — |

**Passwords are deliberately not reproduced here.** They are the values in the owner-controlled `docs/demo/AMSDP_Demo_Credentials_V1.0.md`, which is unchanged and was validated as-is: the account names and passwords in that document are the ones that returned 200 above. `.clinerules` §3 and the OA-8/B-2 plan §4 both forbid copying credentials into a report, a log or a reply, so this document cites the source instead of copying from it.

**The one gap:** `admin` (platform super administrator). Its password is supplied at seed time from the host's gitignored `.env` (`AMSDP_DEMO_PASSWORD_ADMIN`, falling back to `AMSDP_DEMO_PASSWORD`); it does not exist in the repository and was not guessed. It remains **NOT TESTED**. Two options: read it from the host `.env`, or run `_tools/verify_demo_login.sh` on the host, which reads `.env` itself and prints OK/FAIL per account without printing any secret.

### 3.2 What the token proves, and what it does not

The `user` object carries `username, role, organization_id, branch_id, doctor_id, doctor_ids, display_name, email, mobile, locale, status`. The JWT payload carries `sub, role, org, branch, exp`. `/api/v1/staff/validate` returned `{"valid":true,"organization_id":"demo-org-001","branch_id":"demo-br-001","role":"org_admin","locale":"bn"}`.

This is **authentication** evidence: the credential is accepted and the server-side context is the demo tenant. It is **not** evidence that any role's screens render correctly — that needs the browser step still outstanding (§9).

### 3.3 A point of order for the demo

The documented credentials file names API base **8110**, while the running browser entry point is **3100** (which proxies to 8110). Both answer; the browser must use **3100**. All five accounts work on both paths today.

---

## 4. The owner-supplied board URLs are malformed — this is *not* a product defect

The URLs given for MP-38 verification were:

```
/queue-display/BR-UPH-001/cardio
/queue-display/BR-UPH-001/main-hall
```

The route contract is `/{org_code}/{branch_code}` with an optional `?display=<code>` (`backend/queuing/display.py:382`; frontend `boardUrl()` at `pages/queue-display/[org]/[branch].js:64`). `BR-UPH-001` is the **branch** code and `UPH-001` is the **organisation** code, so the URLs above ask for organisation `BR-UPH-001`, branch `cardio` — which does not exist, and the public endpoint fails closed with `404 {"detail":"not found"}` by design ("unknown *or non-active* → 404 (non-disclosing)", `display.py:7`).

**The correct URLs** (verified `200` through the 3100 proxy):

```
http://192.168.68.108:3100/queue-display/UPH-001/BR-UPH-001
http://192.168.68.108:3100/queue-display/UPH-001/BR-UPH-001?display=cardio
http://192.168.68.108:3100/queue-display/UPH-001/BR-UPH-001?display=main-hall
```

`cardio` and `main-hall` are the two **configured displays** of that branch, not branches.

---

## 5. MP-38 — **FAIL on the running instance**: the deployed frontend predates the fix

This is the most consequential finding of the session.

### 5.1 What the API returns (correct behaviour)

`GET :8116/api/v1/queue/display/UPH-001/BR-UPH-001?display=cardio` → `200`:

```json
{"organization":{"name":"Uposhak Hospital","code":"UPH-001"},
 "branch":{"name":"Main Branch","code":"BR-UPH-001"},
 "display":{"code":"cardio","name":"Cardiology Board","language":"bn","scope_type":"department",
            "footer_text":"কার্ডিওলজি বিভাগ — চেম্বার ২০১"},
 "doctors":[], "board_version":"3acc65deefe05e0ed6a84e19dfc49e4a",
 "operational_date":"2026-11-28","timezone":"Asia/Dhaka",
 "updated_at":"2026-11-28T05:47:50.020784+00:00"}
```

`?display=main-hall` → `200` with `language: "en"`, `scope_type: "branch"`, footer `Please keep your token visible`. `ETag: W/"…"` and `Cache-Control: public, max-age=10` are present on both. **Server-side DQDS behaviour is correct.**

### 5.2 What the served bundle contains (the defect)

The compiled page chunk `/_next/static/chunks/pages/queue-display/[org]/[branch]-f186bf1abd357345.js` (6,444 B) renders the scope line as:

```js
(T,"doctors"===E.scope_type?tr("dispScopeDoctors"):"department"===E.scope_type?tr("dispScopeDepartment"):
 "room"===E.scope_type?tr("dispScopeRoom"):tr("dispScopeBranch"))
```

Measured facts about that chunk: **`tr(` is called 4 times and `tr` is defined 0 times** in the module, while the component's own translator is minified to `I` (`I("branch")`, `I("dispScope")`). The pre-fix source explains the shape exactly: `git show 1f16882` shows the old line `scopeLabel(display,T)` calling a helper whose body called `tr(...)`, and the minifier inlined that helper, leaving the dangling `tr` behind as `(T, <body using tr>)`.

Evaluated verbatim in Node 24 (`E:\Temp\mp38_repro.mjs`, expression copied character-for-character):

```
deployed  -> throws ReferenceError: tr is not defined
fixed(bn) -> বিভাগ
fixed(en) -> Department
```

`scope_type` for `cardio` is `department`, so the guard `display.scope_type!=='branch'` is **true** and the expression is evaluated on every render of that board. The cardio board therefore throws `ReferenceError` during render; the `main-hall` board (scope `branch`) never evaluates it.

**Conclusion:** the running frontend is built from a revision **before commit `1f16882`** ("fix(frontend): pass the board's translator into the scope label"). MP-38 is **fixed in source at HEAD** (page lines 254–296, `scopeLabel(display,tr)`), **tested in source**, and **not deployed**. On the running instance it is **FAIL**.

### 5.3 What this means operationally

- The owner's MP-38 browser check **will fail on `?display=cardio`** — as a blank/error screen, not as a visible "undefined", because the exception happens during render.
- `?display=main-hall` is unaffected and should render normally.
- The remedy for the demo is a **frontend rebuild and redeploy of 3100 from a revision ≥ `1f16882`** (`ffc3346` is also newer than the deployed build, which matters for §7). That is a deployment act, not a code act, and is **not** performed here. **This is the single highest-value action for the demo.**

### 5.4 Translation strings are present and correct in source

`frontend/lib/i18n.js`: Bengali `dispScope: 'পরিধি'`, `dispScopeDepartment: 'বিভাগ'`, `dispScopeDoctors: 'নির্বাচিত ডাক্তার'`, `dispScopeRoom: 'কক্ষ'`, `dispScopeBranch: 'সার্কিটের সব ডাক্তার'`, `dqdsNowServing: 'বর্তমানে সেবা'`; English equivalents at `:821–835`. Once the build is current, the department board's label resolves in both languages (demonstrated by `fixed(bn)` / `fixed(en)` in §5.2).

### 5.5 Two MP-38 sub-checks that cannot be closed while the queue is empty

Both boards returned `"doctors": []` — the database holds no active queue entries for `2026-11-28`. Therefore:

- **"no queue bleed between cardio and main-hall"** — NOT TESTED. Scoping is enforced in SQL (`_scope_predicate`, `display.py:408`) and the code was read, but an empty board cannot demonstrate non-bleed. It needs at least one queue entry behind a department display, which the owner excluded.
- **"no blank or `undefined` labels"** — NOT TESTED at DOM level; §5.2 says what will actually happen.

---

## 6. MP-04 — voice packs: the library on the running instance is **empty**

| Check | Result |
|---|---|
| `GET :8111/api/v1/voice-packs` (org_admin) | `200 {"packs":[]}` |
| `GET :8111/api/v1/orgs/demo-org-001/queue-calling-config` | `200 {"doctor_queue_calling_enabled":false,"default_doctor_queue_calling_enabled":false,"facility_type":"hospital","updated_at":"","updated_by":""}` |
| `GET :8111/api/v1/orgs/demo-org-001/announcement-config` | `200`; `resolved.language="bn"`, `resolved.voice_packs={"bn":null,"en":null}`, `resolved.sources={"bn":"none","en":"none"}`, `warnings[0]={"language":"bn","source":"builtin","reason":"no_voice_pack"}`, `available_packs:[]` |
| `GET :3100/voice-packs` (page) | `200`, 1,451 B shell (client-rendered) |
| 12 voice-pack endpoints present | list, create, approve, reject, submit, publish, retire, availability, validate, manifest, preview, assets |

**Reading.** The QUE-006 W3 server-side surface is live and behaves correctly for an empty library: it resolves to the builtin fallback and says so explicitly (`no_voice_pack`) rather than silently pretending a pack exists. Queue calling is **switched off** for this organisation.

**What is therefore blocked:** the OA-8/B-2 plan's MP-04 steps 1–4 (find, preview, hear, publish/retire a pack) all require a pack that does not exist; creating or uploading one is a write and was not performed. Step 6 (the board plays the selected pack) is additionally an audio act. **MP-04 stays PARTIAL**; the only new evidence is that the read paths answer and the empty state is honest. Playback was **NOT TESTED**.

---

## 7. MP-46 — ready to execute, awaiting approval (nothing was triggered)

### 7.1 What the live audit trail contains today

`GET :8117/api/v1/audit/organization/demo-org-001` → `200`, **113 events**, of which **78 are `request.denied`**:

| Observation | Value |
|---|---|
| `request.denied` by reason | `denied status=404` ×34, `denied status=403` ×24, `denied status=422` ×20 |
| `target_type` on every one of them | `http_request` — the **generic** denial marker |
| Rows mentioning a capability | **0** |
| Rows with `target_id` | 78, but the value is a request line, e.g. `"GET /api/v1/queue"` |
| `queue.display.denied` rows | **0** |

The domain-specific row MP-46 implements (`backend/queuing/displays.py`, `DENIED_ACTION = "queue.display.denied"`, carrying `capability` and `target_id` of the display itself) **has never been produced on this instance**. That is consistent with `ffc3346` being newer than the deployed backend, and it means MP-46 is **not verified here** — only "the generic marker works" is.

### 7.2 The exact test proposed (needs one word of approval)

| Field | Value |
|---|---|
| Account | `receptionist` (role `receptionist`, org `demo-org-001`, branch `demo-br-001`) — holds no `queue.display.manage` |
| Action A | `PATCH :3100/api/v1/queue/displays/demo-disp-br1-cardio` with `{"show_room": false}` and that session's token |
| Expected A | **403**, refused server-side inside the route (not by a dependency), invoked through the 3100 proxy so the browser path is exercised |
| Action B | `PATCH :3100/api/v1/queue/displays/<a display id that does not exist>` |
| Expected B | **404** whose body and headers are **indistinguishable** from a cross-tenant miss — the non-disclosing contract |
| Expected audit | exactly **one** `queue.display.denied` row per refusal (never also a generic `request.denied`), carrying `capability: queue.display.manage`, `target_id` = the id asked for, `target_type: queue_display`, and the **caller's** org/branch |
| Read-back | `GET :8117/api/v1/audit/organization/demo-org-001` — proving the denial is investigable **without** database access |
| Writes | two attempt rows on an append-only trail; **no** display row changes, because both attempts are refused |

**Decision requested (D-10):** approve Action A + Action B against `demo-disp-br1-cardio` and a non-existent id. If the deployment predates `ffc3346`, the expected `capability` field will be absent — which would itself be the finding (the backend, like the frontend, is behind HEAD).

---

## 8. Host-level observations worth keeping

| # | Observation | Consequence |
|---|---|---|
| 1 | Port **8000** runs a PostgREST for an unrelated application (`beta_users`, `import_batches`, `customer_factors`) | Not an AMSDP surface; do not cite it as one, and do not treat its tables as AMSDP data |
| 2 | A second frontend answers on **3000** with a different build (`lang="en-GB"`) | Two frontends exist on the host; only **3100** is the declared entry point |
| 3 | Both boards returned `"doctors": []` | No active queue for `2026-11-28`; the demo has no live queue traffic to show |
| 4 | `/api/v1/staff/login` works through the 3100 rewrite | The browser path is functional; earlier 404s were non-existent routes (`/api/v1/health`, `/api/v1/staff/me`), not a broken proxy |
| 5 | The public board honours `ETag` + `max-age=10` | Matches the MD-15 / MP-43 expectations at the API layer |

**Disclosure.** These probes wrote **one** audit row: `2026-11-28T05:49:53.489678+00:00 request.denied | denied status=422 | GET /api/v1/queue | org_admin` — my own malformed queue read (the endpoint requires `doctor_id` and `date`). The trail held 113 events before and after that read; nothing was deleted, rewritten or truncated. No display, queue, patient or staff row was created or modified.

---

## 9. What remains genuinely unverified (and needs the owner's browser)

| Item | Status | Prerequisite |
|---|---|---|
| Rendered DOM of any screen, screenshots, DevTools captures | **NOT TESTED** | a browser; no automation framework is installed |
| Bengali visual rendering on the boards | **NOT TESTED** (strings verified in source, §5.4) | browser |
| MP-38 department board renders | **FAIL predicted** on 3100 as built (§5.2) | rebuild frontend ≥ `1f16882`, then browser |
| Queue bleed between `cardio` and `main-hall` | **NOT TESTED** | at least one queue entry behind a department display |
| MP-04 pack preview / playback | **BLOCKED** | a voice pack to exist, and audio output |
| MP-46 domain denial row | **READY** | approval of §7.2 |
| `admin` account | **NOT TESTED** | password from the host `.env` |

---

## 10. D-6 — the F-03 fixture day-basis patch (PROPOSAL ONLY, nothing applied)

### 10.1 What the investigation proposed, and the two corrections the code forces

`docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md` §9 proposes four steps: derive the operational day instead of `date.today()`, lazily; add an AST guard; keep every assertion. Re-reading the six modules shows its step 1 cannot be applied literally to all six:

1. **`test_sequence4.py` reads no clock of its own.** It does `from test_sequence3 import (DOC, PAT, TODAY, ...)` (`:25`) and already calls `operational_today()` at `:163` and `:183`. Fixing `test_sequence3` fixes it — **provided the import is changed with it**, or the module keeps receiving the stale value.
2. **`test_facility_doctor.py` uses a different expression:** `day = datetime.now().weekday()` (`:934`). A guard that only bans `date.today()` would leave this defect in place.

Neither correction widens the change; both keep it fixture-only.

### 10.2 The patch, file by file

Every edit is inside `backend/`, in test files only. **No product code, no assertion, no marker, no skip.**

| # | File | Line(s) | Before | After |
|---:|---|---|---|---|
| 1 | `backend/tests/test_dqds.py` | 73 (used at 81) | `TODAY = date.today()` | module-level `def _today(session, org_id): return operational_today(session, org_id)`; the row-creating helper calls it at write time |
| 2 | `backend/tests/test_multidisplay.py` | 50 | `TODAY = date.today()` | the same lazy helper |
| 3 | `backend/queuing/tests/test_queue.py` | writes at **97, 955**; query strings at **269, 630, 650, 774, 988, 1011, 1096, 1156, 1167, 1182, 1205, 1221, 1240, 1249, 1268, 1283, 1299, 1409, 1431, 1464, 1468, 1484, 1499, 1537, 1573** | `appointment_date=date.today()` and `...date={date.today().isoformat()}` | one helper `_today()` → `operational_today()`, used by both the writes and the query strings, computed **once per test** |
| 4 | `backend/tests/test_sequence3.py` | 55 | `TODAY = date.today()` | the same lazy helper (symbol name preserved where practical) |
| 5 | `backend/tests/test_sequence4.py` | 25 | `from test_sequence3 import (..., TODAY, ...)` | import the helper instead of the frozen value; **no other change** |
| 6 | `backend/tests/test_facility_doctor.py` | 934 | `day = datetime.now().weekday()` | `day = operational_today().weekday()` — the facility weekday, which is what the walk-in path files against |

**Why lazily.** T-10's collection guard points pytest at an unreachable DSN; an import-time `operational_today(session, …)` would open a connection during collection and break collection purity. The helper must be called from inside the test/helper body, never at module import.

**Why once per test, not per call.** Two `date.today()` calls in one test can straddle midnight; a single value per test cannot. The same applies to the operational day.

### 10.3 The regression guard (mirrors the Q-1 / MP-44 precedent)

New: `backend/tests/test_fixture_facility_day.py`, mirroring
`backend/patient/tests/test_patient_facility_day.py::test_the_module_no_longer_reads_the_local_clock` (`:136–146`), which walks the AST via `_called_names()` and flags `X.today()` and `X.now().date()`.

For the fixtures it must flag **three** shapes across the six files:

| Shape | Example | Why |
|---|---|---|
| `X.today()` | `date.today()` | the host clock — the original defect |
| `X.now().date()` | `datetime.now().date()` | the same, spelled differently |
| `X.now()` **with no argument** | `datetime.now().weekday()` (`test_facility_doctor.py:934`) | a naive read is the container clock; a zone-aware `now(zone)` is acceptable |

Allowed: `operational_today(...)`, `operational_now(...)`, `datetime.now(<tz>)`. The guard also asserts it found the six files (a stale-guard check, in the manner of `test_the_facility_day_is_read_once_per_request`'s "the guard is stale" assertion).

### 10.4 Test plan — including the one run that actually proves the fix

| # | Run | Purpose |
|---:|---|---|
| 1 | The new AST guard alone | proves no host-clock read remains, **without touching a database** |
| 2 | `tests/test_dqds.py` alone | 26 passed expected (the F-03 re-run figure) |
| 3 | `queuing/tests/test_queue.py` alone | 94 passed expected |
| 4 | `tests/test_multidisplay.py` alone | 34 passed expected |
| 5 | `tests/test_sequence3.py` + `tests/test_sequence4.py` + `tests/test_facility_doctor.py` | 82 passed expected |
| 6 | The same four invocations **inside the 18:00–24:00 UTC window** on this UTC+0 host | **the only run that proves the patch.** In that window the old fixtures write `2026-11-27` while the service queries `2026-11-28`; if patched fixtures are green there and unpatched ones are red in the same window, the causal claim is demonstrated rather than reasoned |

Runs 2–5 on a clock where the two dates already agree **cannot distinguish** a fix from the defect; that limitation is stated up front so a green result is not over-read. Each run preceded by the existing `E:\Temp\amsdp_target_guard.py amsdp_t10_a_1127` (disposable cluster, port 55432 only).

### 10.5 Risk register

| Risk | Mitigation |
|---|---|
| Import-time DB read breaks collection (T-10) | lazy helper only; run #1 needs no database |
| `test_sequence3.TODAY` is imported by `test_sequence4` (and possibly others) | search every importer before renaming; keep the symbol name where practical |
| A test straddling midnight | one value per test, computed once |
| The fixture organisation may have no `organizations` row, so `operational_today(session, org)` falls back | the fallback is `AMSDP_FACILITY_TZ` → `Asia/Dhaka`, exactly what the 37 failures need; assert the resolved date against the fixture's expectation instead of assuming the source |
| A green re-run at a coincident clock mistaken for proof | §10.4 run #6 is the proof; runs 2–5 are regression checks |
| Scope creep into product code | forbidden by the authorisation and by this proposal; F-03b (`doctor_branches`) stays dropped |

### 10.6 The scope amendment being requested

- **D-6 (unchanged in substance):** amend the F-03 remediation to drop `doctor_branches` seeding entirely, and adopt the fixture-only day-basis patch in §10.2–§10.3.
- **D-6a (new, this report):** accept the two corrections in §10.1 — `test_sequence4` inherits its day from `test_sequence3`, and `test_facility_doctor` must be patched at `:934` through `datetime.now()`, not `date.today()`.

**Nothing in §10 has been applied.** The working tree contains no change to any file under `backend/`.

---

## 11. Evidence inventory

All scripts are read-only by construction (HTTP GET/POST-login and TCP connect only), and all are outside the repository, in `E:\Temp\`.

| Artefact | What it is |
|---|---|
| `amsdp_scan2.py` | port-range scan (8090–8175, 7990–8050, 3001–3010, 3101–3110) |
| `amsdp_api_inventory.py` → `openapi_8110.json` … `openapi_8117.json` | per-service title/version/path inventory |
| `amsdp_reads.py`, `amsdp_board_probe.py`, `board_*.json` | public-board probes (owner URLs and corrected variants) |
| `amsdp_login_check.py` | the five documented accounts against `:8110` |
| `amsdp_phase_d.py` | the same five **through the `:3100` proxy**, JWT claim names, `/validate` |
| `amsdp_state_read.py` | orgs / branches / voice packs / display registry / audit baseline |
| `amsdp_chunk_find.py`, `amsdp_chunk_get.py`, `amsdp_chunk_dump.py` → `dqds_chunk.js` | build-manifest lookup and the deployed queue-display chunk (6,444 B) |
| `mp38_repro.mjs` | the deployed scope expression evaluated verbatim + the fixed form |
| `amsdp_mp04.py` | voice-pack, queue-calling and announcement configuration reads |
| `amsdp_final_evidence.py` | corrected URLs through the proxy + audit delta |

**Not produced, because the capability is absent:** screenshots, HAR/DevTools captures, rendered-DOM assertions, audio captures.

---

## 12. Governance and Skill Compliance

**Applicable governance documents (routed by `.clinerules` §4).**

| Domain | Document / artefact applied |
|---|---|
| Reading and writing rules | `.clinerules` §1–§12; `docs/governance/AMSDP_Docs_Index_V1.0.md` (read first, then Revision 64 appended) |
| Frontend UI / DQDS board | `frontend/pages/queue-display/[org]/[branch].js`, `frontend/lib/i18n.js`, `frontend/tests/display-board.test.mjs`, Assessment §3 (as adapted) |
| Backend API / queue / audit | `backend/queuing/display.py`, `backend/queuing/displays.py`, `backend/common/denial_audit.py`, Business Rules Parts V–VII and Part X |
| Authentication / RBAC | `backend/identity/main.py` (`/api/v1/staff/login`), `docs/security/AMSDP_M2_Security_Implementation_Report.md`, Business Rules §7–§8 |
| Multi-tenant isolation | `backend/common/auth.py` behaviour observed through `/validate` and the 404 fail-closed board route; Business Rules §4–§6 |
| Queue / workflow transition | Business Rules Parts V–VII; `docs/testing/AMSDP_OA8_B2_Local_Stack_Verification_Plan_V1.0.md` (expectation set, three-part evidence standard) |
| Audit / integrity | `docs/architecture/AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` MD-19, AC-21; `.clinerules` §3 (append-only, denials recorded) |
| Documentation placement | `.clinerules` §11 (this report's location), §12 (index update) |

**Skills.** **None installed** — verified again this session: no `.clinerules/skills/`, no `.claude/skills/`, no repository `skills/` directory, no Cline skill configuration. Governance documents were used instead, and **no skill is claimed**.

**Non-negotiables honoured, item by item.**

| Rule | How |
|---|---|
| No secret logged or exposed | Passwords appear in no report, log or reply; the token file an early script wrote was deleted, and later scripts never persisted a token; only presence/length and claim *names* were reported |
| UI is never the safety boundary | Every finding is stated against server behaviour (HTTP status, audit rows, SQL predicates), never against a hidden or absent control |
| Org/branch derived server-side | `/validate` returns `demo-org-001`/`demo-br-001` from the token; no probe ever sent an org or branch in a body |
| Cross-tenant fails closed with 404 | Observed on the public board (unknown org/branch → `404 {"detail":"not found"}`) |
| Audit trail append-only | Read only; the one row my probe caused is disclosed in §8; nothing deleted or rewritten |
| No schema change / migration | none run |
| Nothing claimed beyond evidence | §9 lists every unverified item explicitly; IMPLEMENTED / TESTED / VERIFIED / ACCEPTED are kept apart (`VERIFIED` is claimed only where a second independent artefact exists — the credentials, the MP-38 bundle defect) |

**Tests and verification actually performed.** No test suite was run and no server was started. The only executable check was a 7-line Node reproduction of the deployed expression (§5.2), whose output is quoted verbatim. Everything else is HTTP observation against the running instance, recorded with status codes and response bodies in §2–§8.

**Deviations and open items.**

1. **Browser verification was not possible** in this session (no browser, no automation framework). The OA-8/B-2 plan's standard is three-part evidence; this report meets none of its three parts, and says so rather than substituting API calls for a browser.
2. **`admin` remains untested** (§3.1).
3. **The running instance is behind HEAD** — frontend certainly (§5), backend probably (§7.1). The report treats this as a deployment finding, not a code finding.
4. **D-10** (denial test) and **D-6 / D-6a** (F-03 scope) are decisions for the Product Owner.

---

## 13. Decisions requested

| # | Decision | Consequence of approval |
|---|---|---|
| **D-10** | Run the two MP-46 denials in §7.2 | MP-46's domain denial row gets its first live verification, and the deployed backend's revision becomes observable |
| **D-6** | Amend F-03 to drop `doctor_branches` seeding and adopt the day-basis patch | F-03 remediation becomes applicable and verifiable (§10) |
| **D-6a** | Accept the two corrections in §10.1 | the patch targets the right lines in `test_sequence3`/`test_sequence4`/`test_facility_doctor` |
| **Deploy** | Rebuild and redeploy `3100` from a revision ≥ `1f16882` | MP-38 stops failing on the running instance; MP-46's backend half becomes testable |
| **Optional** | Run `_tools/verify_demo_login.sh` on the host | closes the `admin` account gap without any credential leaving `.env` |

<!-- End of report — 2026-11-28 -->




---



