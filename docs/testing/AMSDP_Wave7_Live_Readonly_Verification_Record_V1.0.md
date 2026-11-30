# AMSDP — Wave 7: Live Read-Only Verification Record (V1.0)

**Date:** 2026-11-30
**Branch / HEAD at the time of measurement:** `hackathon-mvp` / `32ae59a` (equal to `origin/hackathon-mvp`)
**Deployment measured:** Ubuntu host `192.168.68.108`, ports `8110`–`8117` (services) and `3100` (frontend), PostgreSQL read through `docker compose exec db psql`
**Instrument:** `_tools/amsdp_live_readonly_check.py` — new, repeatable, read-only
**Authorisation basis:** this session's instruction — build a repeatable read-only live-deployment probe, evidence Wave 7 verification readiness against the running stack, then resume authorised work. Nothing was created, migrated, seeded, restarted, reset, staged, committed or pushed.
**Status of the deployment after this record:** **reachable, healthy, serving a build consistent with HEAD**, with **one failed assertion** (schema drift, F-1) and **two defects at HEAD** (F-2, F-3) recorded below. **Wave 7 remains NOT ACCEPTED.**

---

## 1. What this record is, and what it is not

It is **evidence of what the running deployment actually serves**, obtained without a credential, a login, a
database connection of my own, or a browser. Every request was a `GET`. The only command executed on the host was
one `SELECT version_num FROM alembic_version`.

It is **not** a substitute for the acceptance probe and not a milestone sign-off:

| Instrument | What it proves |
|---|---|
| `_tools/amsdp_acceptance_probe.py` (existing) | what **this tree** mounts — it imports the application and inspects its routers |
| `_tools/amsdp_live_readonly_check.py` (**this record**) | what a **running deployment** serves over HTTP |

The distinction matters for every claim in the Wave 7 plan: a package that is IMPLEMENTED in the tree can still be
absent from the image, and a route published in `/openapi.json` can still answer the wrong thing at the edge.

---

## 2. The instrument

`_tools/amsdp_live_readonly_check.py` (15,932 B / 370 lines, SHA-256 `99B3A815D1F2CA22283633242228AE273610B848878FE51497D95752C7B2DC2F`).

Four assertions, in order:

1. **Health.** Every service on `8110`–`8117` answers `/health` with `200` **and names itself** — a service
   answering on the wrong port cannot hide behind a generic `200`.
2. **Anonymous refusal.** The probe fetches each service's own `/openapi.json`, and for **every path that publishes
   a `GET`** it issues an unauthenticated `GET` with a syntactically valid placeholder UUID for each path
   parameter. The answer must be one of `401`, `403`, `404`, `405`, `422`. An unexplained `2xx` is a **failure**,
   never a pass; no response at all and any other code also fail. `PUBLIC_BY_DESIGN` names the only routes allowed
   to answer anonymously (`/health`, `/openapi.json`, `/docs`, `/redoc` — none carries tenant data), and each entry
   must state why. **`POST`/`PATCH`/`DELETE` are never issued** — the probe reads the schema to find `GET` routes and
   fires only those.
3. **Frontend inventory.** The frontend root must answer `200`. Then each page file in `frontend/pages/` is turned
   into a route and requested; each is reported **served** or **absent**. This is an inventory, not a verdict: a page
   that exists only in an uncommitted working tree is legitimately absent until it is committed and the image rebuilt.
4. **Schema head.** With `--ssh`, one `psql` `SELECT` reads `alembic_version` on the host; the probe also establishes
   the head **this tree** expects by reading alembic's script directory (no engine, no connection) and **fails** when
   the two differ — a stack whose schema predates the tree cannot verify the migrations the tree carries.

`--host` is required; `--ssh <account>@host` is optional (its absence skips assertion 4 and is reported as skipped);
`--json <file>` writes the full evidence record. Exit `0` = every assertion held, `1` = at least one finding
(printed), `2` = the probe could not run at all (no pages directory / bad arguments).

---

## 3. Run 1 — service health (8/8)

| Service | Port | `/health` | Reports |
|---|---:|---:|---|
| identity | 8110 | 200 | `identity` |
| organization | 8111 | 200 | `organization` |
| patient | 8112 | 200 | `patient` |
| doctor | 8113 | 200 | `doctor` |
| scheduling | 8114 | 200 | `scheduling` |
| appointment | 8115 | 200 | `appointment` |
| queuing | 8116 | 200 | `queuing` |
| audit | 8117 | 200 | `audit` |

All eight answered and each named itself. No finding.

---

## 4. Run 2 — anonymous refusal (60/60 `GET` routes refused)

| Service | Paths published in `/openapi.json` | `GET` paths exercised | Refused anonymously | Anomalies |
|---|---:|---:|---:|---:|
| identity | 8 | 5 | 5 | 0 |
| organization | 34 | 21 | 21 | 0 |
| patient | 2 | 2 | 2 | 0 |
| doctor | 10 | 7 | 7 | 0 |
| scheduling | 9 | 7 | 7 | 0 |
| appointment | 21 | 12 | 12 | 0 |
| queuing | 13 | 4 | 4 | 0 |
| audit | 2 | 2 | 2 | 0 |
| **Total** | **99** | **60** | **60** | **0** |

`/openapi.json` itself answered `200` on all eight services, so the enumeration is the deployment's own statement of
what it serves — not a list taken from the tree. **No `GET` route that the deployment publishes served an anonymous
caller.** No `PUBLIC_BY_DESIGN` exception was even needed: `/health`, `/docs`, `/redoc` and `/openapi.json` are not
`paths` entries in FastAPI's schema, so they were exercised by assertion 1 and by the schema fetch itself.

This measures the `.clinerules` §3 boundary ("the user interface is never the fallback safety boundary") from the
outside: hiding a control is not what refuses these requests — the service is.

---

## 5. Run 3 — frontend inventory (18 served, 5 absent)

Root `/` answered `200`, build id **`Pk4biChrNDCE7MirGh61l`**. Twenty-three page routes were inventoried:

**Served (18):** `/`, `/appointments`, `/audit`, `/branches`, `/dashboard`, `/doctors`, `/facilities`,
`/notifications`, `/orgs`, `/patients`, `/queue`, `/queue-display/x/x`, `/queue-displays`, `/queue-history`,
`/reports`, `/schedules`, `/staff`, `/voice-packs`.

**Absent (5):** `/doctor-mobile-policy`, `/queue-settings`, `/schedule-blocks`, `/slip/x`, `/track/x` — all `404`.

Four of the five absent routes are page files that this working tree does **not** track
(`frontend/pages/doctor-mobile-policy.js`, `queue-settings.js`, `schedule-blocks.js`, `slip/[entryId].js`): they exist
here and nowhere else, so their absence from the image is expected and is **not** a deployment defect. The fifth,
`/track/x`, is a tracked file and a different story — F-2.

The build's own manifest settles what the image contains. The deployed
`.next/server/pages-manifest.json` maps `"/track/[token]"` → `pages/track/[token].html` and
`"/queue-display/[org]/[branch]"` → its `.html` file, and `ls .next/server/pages/track` inside the `frontend`
container lists `[token].html`. So the tracking page is **in the build and in the image**, which is what makes F-2 a
runtime routing defect rather than a missing image.

---

## 6. Run 4 — deployed schema head vs the tree (one failed assertion)

| Figure | Value | How it was obtained |
|---|---|---|
| Deployed `alembic_version` | **`e1b7c4a9d236`** (`e1b7c4a9d236_add_tracking_rate_buckets`) | one `SELECT version_num` inside the `db` container over SSH |
| Head of the **committed** tree (`HEAD 32ae59a`) | **`e1b7c4a9d236`** — *identical to the deployed value* | alembic head computed over the **19 tracked** `backend/alembic/versions/*.py` files |
| Head of the **working tree** (tracked + untracked) | **`b8e4c1a7d930`** (`b8e4c1a7d930_add_appointment_overbooking`) | `python -m alembic -c alembic.ini heads` in `backend/`, and alembic's script directory read by the probe (21 revision files, **one** head) |
| Distance | **two untracked migrations** | `e1b7c4a9d236` → `f2c8d1a4b907` (`add_queue_entry_priority`) → `b8e4c1a7d930` (`add_appointment_overbooking`) |
| Probe verdict | **FAIL — exit 1**, one finding | the probe compares the deployed value with the working tree's head and refuses to call a drifted stack a pass |

**The deployment is in step with what was committed.** The deployed revision equals the committed tree's own head
exactly; the drift is entirely the working tree's, since both intervening migrations are **untracked**
(`?? backend/alembic/versions/f2c8d1a4b907_*.py`, `?? backend/alembic/versions/b8e4c1a7d930_*.py`). So the running
stack is not stale relative to HEAD — **the working tree is ahead of the deployed HEAD** by 31 modified and 106
untracked paths, two of them migrations. The probe fails on that gap on purpose: it is told what this tree expects, and
this tree is not what was deployed.

---

## 7. Findings

### F-1 — the deployed schema is two untracked migrations behind this working tree (recorded, expected, not a defect)

Severity: **informational for the deployment, blocking for verification.** The deployed revision is exactly the
**committed** head, so nothing is stale; but the columns that W5.1 and W5.2 need are added by migrations that exist only
in the working tree. Consequence: no Wave 7 check of
**MP-09 (priority management)** or **MP-13 (controlled overbooking)** can pass against this instance as it stands —
the columns those packages read and write are added by the two unapplied migrations and do not exist in the running
database. Disposition: either commit the working tree and rebuild/re-migrate the host under owner authorisation, or
record MP-09/MP-13 as unverifiable against the current instance. **No migration was run and none will be run without
an approved plan and owner approval (`.clinerules` §13.5).**

### F-2 — the PQT tracking page is unreachable on the deployment: a rewrite shadows it (defect at HEAD)

`GET http://192.168.68.108:3100/track/x` returns `404` with `server: uvicorn` and body `{"detail":"not found"}` — the
answer comes from the **appointment service**, not from Next.js. Meanwhile `/queue-display/a/b`, an equally dynamic
client-only page, returns `200` with `text/html`. The difference is one committed rule in `frontend/next.config.js`:

```
{ source: '/track/:path*', destination: 'http://appointment:8005/api/v1/track/:path*' }
```

The booking flow hands the patient a URL of the form `{AMSDP_PUBLIC_BASE_URL}/track/{token}`
(`backend/common/tracking_tokens.py:63`, default base `http://localhost:3100`), and `/api/v1/track/{token}/qr` encodes
**that** URL into the printed QR image. Because the rule above matches the *page* path as well, a browser that
follows a QR code reaches the appointment service's JSON instead of the page: a `404` for an unknown token, and for a
valid token the raw tracking payload with no page around it. Routing does not depend on token validity, so the
unknown-token measurement settles the route. The page bundle is in the build (§5); it is never asked.

A second rule, `/api/v1/track/:path*`, already exists and is the one the page itself needs — its own comment says so.
The `/track/:path*` rule is therefore **redundant and harmful at HEAD**.

One nuance worth stating, because it hides the defect from casual testing: the printed slip fetches its QR **image**
through `/api/v1/track/<token>/qr` (`backend/queuing/slip.py:299`), which the working rewrite serves — so the slip
renders correctly and the QR renders correctly. Only **scanning** it fails, because
`tracking_qr` encodes `tracking_url(token)` (`backend/appointment/tracking.py:338`), i.e. the `/track/<token>` page
path. The failure therefore appears on a phone, not on the counter screen.

**Disposition — owner decision O-3, 2026-11-30: the correction is applied in the tree.** The Product Owner approved
the narrowly scoped change, and it was carried out in its own work package immediately after this measurement window:

- **Removed** from `frontend/next.config.js`, and nothing else in that file:
  `{ source: '/track/:path*', destination: 'http://appointment:8005/api/v1/track/:path*' }`. The `/api/v1/track/:path*`
  rule and every other rule are untouched; a comment now records why no rewrite may cover `/track/`.
- **Tests**, in `frontend/tests/next-config-rewrites.test.mjs`: the tracking test was extended to require that
  `/api/v1/track/<token>` **and** `/api/v1/track/<token>/qr` are proxied exactly once to `appointment:8005`; a new
  F-2 pin asserts `/track/<token>` matches **no** rewrite; a new derived invariant walks `pages/` and asserts **no page
  route is captured by any rewrite** — the general form of this defect, so a future screen is covered when it is added.
- **Results:** the file passes **12/12**; the whole frontend suite is **712 tests, 710 pass, 0 fail, 2 skipped**
  (baseline before the change: 710 / 708 / 0 / 2 — **+2 tests, no regression**); `npm run build` exits `0` and compiles;
  reading the compiled `.next/routes-manifest.json` back shows **22** rewrites, no `/track/:path*`, and the compiled
  regexes matching `/track/<43 chars>` with **`[]`** while matching `/api/v1/track/<43 chars>` and its `/qr` sibling.
- **What is still not proven:** the deployment. The running image is the pre-fix build from `32ae59a`, so `/track/<token>`
  is still `404` **on the host** until the frontend is rebuilt there — which O-3 does not authorise and O-4 does not yet
  either. F-2 is therefore **IMPLEMENTED** and **TESTED**, not **VERIFIED**, and not ACCEPTED. The full record of the
  change, its measurements and its residual observations is register **§39**.

### F-3 — MP-38's deployed-bundle defect is no longer present (a published correction to the 2026-11-28 finding)

`docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` §5 measured the served queue-display chunk
calling `tr(...)` four times with **zero** definitions, concluded the deployed frontend predated commit `1f16882`, and
predicted the department-scope board would crash. Re-measured on build `Pk4biChrNDCE7MirGh61l`:

| Item | 2026-11-28 | 2026-11-30 |
|---|---|---|
| Page chunk | `tr(` called 4×, defined 0× | `[branch]-39a28babfd48c4ee.js`: `tr(` **0×**, definitions 0× |
| What the scope label calls | `tr("dispScope…")` | `S("dispScope")`, `S("doctors"===I.scope_type?"dispScopeDoctor…")` — the page's own translator |
| Conclusion | deployed bundle predates `1f16882`; MP-38 **FAIL** on the instance | the fix **is** deployed; the dangling `tr` is gone |

(`tr(` occurrences still appear in `polyfills-*.js` and `framework-*.js`, where `tr` is defined locally — those are
not the defect, and each was checked for a definition before being dismissed.)

Scope of this correction: it retires the *deployed-bundle* half of MP-38's failure. It does **not** verify MP-38 in a
browser at `?display=cardio`, and does not touch the empty-queue sub-checks that report left open. MP-38 remains
**not ACCEPTED**.

### F-4 — what the probe itself cannot see

The probe has no credential, so it proves **refusal**, not **authorisation correctness**: it cannot tell a `403` that
should have been a `404` (cross-tenant non-disclosure) from a `403` that is right. That comparison needs a logged-in
principal, which is what the MP-46 live-denial procedure
(`docs/testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md`) exists for — still **prepared, not executed**.
Likewise it issues no `POST`/`PATCH`/`DELETE`, so no write path was exercised at all.

---

## 8. What this changes for Wave 7 readiness

| Previous statement | Standing after this record |
|---|---|
| "The deployment's state is unknown; nothing proves the services are healthy." | **Settled.** 8/8 services healthy and self-identifying; 60/60 published `GET` routes refuse an anonymous caller. |
| "MP-38 fails on the deployed bundle; the build predates the fix." | **Corrected.** The served build contains the fix (F-3). MP-38's browser-level check and its empty-queue sub-checks are still open. |
| "MP-09 / MP-13 can be verified against the host once the code exists." | **Narrowed.** The code exists in the tree only; the host schema lacks the columns (F-1). Unverifiable until an authorised rebuild + migration. |
| "The QR → tracking journey is implemented (Wave 3)." | **Was refuted at HEAD; the code defect is fixed, the deployment is not.** F-2 was the reason the journey was unreachable on the deployment. The route is corrected in the tree under O-3 (tests and build pass — register §39), but the host still serves the pre-fix image, so the journey stays unreachable **there** until it is rebuilt. What deploying it requires — and what still blocks the phone step — is assessed without being executed in `docs/deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` §7 and §10–§11 (finding **F-5**: the printed QR encodes `http://localhost:3100`, so a scan cannot pass even once F-2 is fixed). |
| "Wave 7 has no repeatable way to re-measure the deployment." | **Resolved.** One command, read-only, exit code as the verdict, JSON evidence on request. |

Nothing here promotes a package to ACCEPTED. Only the Product Owner can do that (`.clinerules` §7).

---

## 9. What this record does not claim

* It does not claim any authenticated behaviour is correct — no login was performed (F-4).
* It does not claim the working tree's uncommitted work is verified: the deployment being measured was built from
  `32ae59a`, and the tree's uncommitted paths are **not** in it.
* It does not claim MP-38, MP-09, MP-13, MP-14, MP-15, the Wave-4 screens or the Wave-6 packages are verified. Where
  the probe touched them it touched only their **reachability**.
* It does not claim cross-tenant non-disclosure (`403` vs `404`). That needs a principal.
* **No `pytest` module was run.** Nothing in this *measurement* window changed product code, so no suite was implied; the
  database-backed modules remain unexecuted and are reported as unexecuted (`.clinerules` §13.5 — no approved test
  database or role). The executed artefacts here are `py_compile` and the probe. The later O-3 correction did change
  product code (one rewrite, one test file); its frontend test and build results are recorded in §7 F-2 and register §39,
  and they are **not** `pytest` results either.
* No database was created, migrated, seeded or reset; no container was restarted; no file was committed. The host's
  only contribution was one `SELECT` and three `ls`/`cat` reads of its own build artefacts.

---

## 10. Governance and Skill Compliance

| Domain (`.clinerules` §4) | Governance applied | Skill |
|---|---|---|
| Deployment / infrastructure / database access | **§13** (two machines, ports, correct DB access, `docker compose exec db psql`, "synthetic data is not disposable"), runbook Amendment A-1 | none installed |
| Audit / denials / observability | `saas-observability.md` (adapted): denial is recorded, non-disclosure by default; §3 non-negotiables | none installed |
| Authentication / authorisation | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–8 — measured from outside, not modified | none installed |
| Frontend routing (the O-3 follow-up only) | `saas-frontend-ux.md` (adapted), the shared-config convention in `frontend/next.config.js`, the rewrite contract test | none installed |
| Documentation | §11 (write to `docs/testing/`), §12 (index in step with the tree) | none installed |

* **Skills:** no skill package is installed in this workspace (§5); the compliance route was governance documents, and
  that is what was used. No skill usage is claimed.
* **§3 non-negotiables touched:** anonymous-refusal assertion is the "UI is never the safety boundary" rule measured
  externally; no secret was read, echoed or written (`--ssh` uses the agent's existing key, `BatchMode=yes`, no
  password on any command line); no audit trail was deleted, rewritten or appended to; no schema change was made.
* **§9 execution boundaries:** read-only requests plus one `SELECT` and three build-artefact reads on the host. Three
  throw-away analysis scripts under `%TEMP%` (`amsdp_alembic_heads.py`, `amsdp_tracked_heads.py`,
  `amsdp_mp38_chunk_check.py`) — outside the repository, no repository artefact.
* **§7 evidence standard:** the probe is **IMPLEMENTED** (compiles, runs) and **TESTED** (four runs in this session:
  with `--ssh`, without `--ssh`, repeat run for determinism, exit codes 0 and 1 both observed). Its results are
  **VERIFIED** for the HTTP surface by a second artefact — the deployment's own `pages-manifest.json`, its served
  chunks and the `uvicorn` origin of `/track/x`. Nothing here is ACCEPTED.
* **Change control for the O-3 follow-up (§7 F-2):** the change was made only after the owner's written approval, was
  confined to the one named rewrite plus its contract test, and touched no schema, data, service, container or
  owner-authored document. Not staged, not committed, not pushed (`git status` unchanged apart from the two edited
  files). The frontend suite and production build were run and their numbers are real: **712 / 710 pass / 0 fail /
  2 skipped**, `npm run build` exit `0`. Nothing was restarted or rebuilt on the host.

---

## 11. Reproduction

```
python -m py_compile _tools\amsdp_live_readonly_check.py
python _tools\amsdp_live_readonly_check.py --host 192.168.68.108
python _tools\amsdp_live_readonly_check.py --host 192.168.68.108 --ssh <account>@192.168.68.108 --json <file>.json
```

Expected today: exit `1`, exactly one finding — the F-1 drift message. If that becomes exit `0`, the host has been
migrated to `b8e4c1a7d930` and F-1 is closed. If `/track/x` reports `served`, F-2 has been fixed and rebuilt.

---

## 12. Registration

Written to `docs/testing/` per `.clinerules` §11 (subject: executed test evidence). Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` (row + revision entry) and cross-referenced from the work-package
execution register. No file was moved or renamed, so no migration-manifest entry arises (§11).

---

## 13. Re-run after the F-5a / O-3 deployment, 2026-11-30

The probe of §11 was re-run from the Windows workstation against the same host after `appointment` and
`frontend` were rebuilt and recreated from published source (`7f1eaf0`, `37b4dba`):

```
python _tools\amsdp_live_readonly_check.py --host 192.168.68.108 --ssh shomonrobie@192.168.68.108 --json <temp>.json
```

**Result: exit `1`, exactly one finding** — precisely the behaviour §11 predicted for the state in which F-2 has
been fixed and rebuilt and F-1 is untouched.

| Assertion | Result |
|---|---|
| route probes (24 routes) | **all `served`** — `/`, `/appointments`, `/audit`, `/branches`, `/dashboard`, `/doctor-mobile-policy`, `/doctors`, `/facilities`, `/notifications`, `/orgs`, `/patients`, `/queue`, `/queue-display/x/x`, `/queue-displays`, `/queue-history`, `/queue-settings`, `/reports`, `/schedule-blocks`, `/schedules`, `/slip/x`, `/staff`, `/track/x`, `/voice-packs` → HTTP 200 |
| **`/track/x`** | **`served` by `track/[token].js`, HTTP 200 — F-2 is closed.** The page is no longer shadowed by a rewrite |
| deployed schema head | `e1b7c4a9d236` (read-only `SELECT` from `alembic_version`) |
| schema the tree expects | `b8e4c1a7d930` |
| findings raised | **F-1 only** — "deployed schema is at `e1b7c4a9d236`, the tree expects `b8e4c1a7d930` — the running stack predates the migrations this tree carries" |

**F-1 is expected and deliberately not closed here.** The two pending Alembic migrations (queue priority,
overbooking) are outside the deployment's authorisation: the tracking journey needs neither, and no migration,
seed, reset or schema change was performed. The deployed revision is therefore **unchanged before and after**
this deployment, as the order requires.

**What this section does not claim.** The probe measures routes and the schema revision; it does not scan a QR
code. The printed-slip, physical-phone verification (F-5) stays **OPEN** — nine tokens are `active`, but the
table stores only `token_hash`/`token_prefix`, so no raw token can be recovered to regenerate a slip, and
issuing a new one is an unapproved business write (**A-6**). Full deployment evidence is §16 of
`docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`. Nothing here is ACCEPTED.

**Boundaries honoured.** Read-only HTTP requests and one `SELECT` from the host's `alembic_version`; no database
write, no migration, no service started or restarted by the probe; JSON evidence written under `%TEMP%`, outside
the repository; no secret or real token read, echoed or stored. Skills: none installed (§5).

## §14 A-6 attempt (2026-11-30): the slip-QR journey has no eligible candidate — nothing was written

A-6 was granted for one controlled synthetic token issuance with a printed-slip QR test. The
eligibility survey (read-only `SELECT`s against the host's `amsdp`) found no record that can
legally reach the slip's QR path. Of **11** queue entries, exactly **one** is linked to an
appointment, and that appointment already holds an **active** tracking token (`m9b-org`, created
`2026-11-23 13:58:51Z`) — its slip would print `qr_unavailable: already_issued`. The other ten
entries carry `appointment_id = NULL`, so their slips would print `no_appointment`. Token
issuance at appointment level *is* available (`demo-org-001` holds 48 token-free appointments,
21 of them future), but the printed slip — and therefore the QR the phone must scan — is defined
by a **queue entry**, not by an appointment, and creating one is the business write A-6 forbids.

**Result: F-5 stays OPEN.** No token was minted, no slip was printed (`queue.slip_printed` audit
rows = **0** on this deployment), no patient column was queried, no credential was read, and every
count this survey measured is unchanged by it (appointments 642, queue entries 11, tokens 12 with
9 active, audit 20,497). The refusal branches that block the journey are pinned by named passing
tests: `backend/tests/test_queue_slip.py` — **35 passed** (SQLite in-memory, database-free),
including `test_an_already_issued_token_is_never_replaced` (exactly the state of the only linked
entry), `test_a_walk_in_slip_prints_the_token_alone` and
`test_a_qr_is_issued_when_everything_lines_up`.

The three ways forward — **A-6b** (check in one existing synthetic appointment, then print its
slip), **A-6c** (token plus a QR card, no slip) and **A-6d** (revoke and re-issue, not
recommended) — are compared with their exact record writes in §17.5 of
`docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`. Under every option the
physical phone scan remains an owner act. Nothing here is ACCEPTED.

<!-- §14 appended 2026-11-30; §1-§13 untouched. -->




