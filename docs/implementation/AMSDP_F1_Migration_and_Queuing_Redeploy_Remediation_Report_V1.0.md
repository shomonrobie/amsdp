# AMSDP — F-1 Migration and Queuing Redeploy Remediation Report V1.0

**Date:** 30 November 2026
**Author:** Cline (agent), on the Windows development workstation, operating the Ubuntu host over SSH
**Authorisation:** Product Owner decision of 30 November 2026 — *F-1 migration and deployment remediation*
**Scope executed:** back up and migrate `amsdp`; rebuild and recreate the `queuing` service only; re-run A-6b
against `demo-appt-2026-11-30-05`; verify the printed-slip QR journey up to the physical scan.
**Predecessors:** `docs/implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md` (the refused
run), `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` §18, register §47,
Docs Index Revision 97.

---

## 1. Status at a glance

| Item | Before this task | After this task | Evidence class |
|---|---|---|---|
| **F-1** deployed schema behind the tree | OPEN and BLOCKING (`e1b7c4a9d236` vs head `b8e4c1a7d930`) | **CLOSED** — `alembic current` = `alembic heads` = `b8e4c1a7d930` | **VERIFIED** (§4, §5) |
| **Deployment parity** (image vs tree) | FAILED — `queuing` image of 2026-11-26 with no slip route | **RESTORED** — `queuing` rebuilt, 16 routes incl. `/slip`, `/slip/print`, `/priority` | **VERIFIED** (§6, §7) |
| **A-6b** | attempted, refused by the deployment, unconsumed | **EXECUTED** — check-in 201, slip preview 200, print 200 with QR, tracking page 200 | **VERIFIED** (§8) |
| **Physical print + phone scan** | not reached | **outstanding — Product Owner's act** (§10) | not verified |
| **F-5** printed-slip QR journey | OPEN | **OPEN until the owner scans the printed slip** | not verified |
| **O-F5a-5** demo overlay still `localhost` | OPEN | OPEN — untouched | unchanged |
| **ACCEPTED** | nothing | **nothing** — acceptance remains the Product Owner's | — |

Nothing in this report is marked ACCEPTED by the agent.

---

## 2. Pre-state, measured before any change (2026-11-30, ~19:42 +06)

| Measurement | Value |
|---|---|
| `alembic_version` | **`e1b7c4a9d236`** |
| `alembic heads` | **`b8e4c1a7d930`** (single head) |
| Missing columns | `appointments.is_overbook`, `appointments.overbook_reason`, `queue_entries.priority_level / _reason / _set_at / _set_by / _history` — **none present** |
| Counts | appointments **642**, queue_entries **11**, tracking_tokens **12** (**9** `active`), audit_events **20,499**, patients **2,963**, organizations **421**, branches **265**, staff_users **1,725** |
| `queuing` image | `8bbaf0c2d7d8`, built **2026-11-26 22:03 +06** — 13 routes, **no** `/slip`, no `slip.py` |
| Target appointment | `demo-appt-2026-11-30-05` — `CONFIRMED`, `10:30`, `2026-11-30`, `demo-br-001`, `demo-dr-008`, `demo-org-001` |

The 20,499 audit rows (register §47 recorded 20,497) are explained in §8.5: the two extra rows are the
`request.denied` records written by the two refused slip calls of the earlier attempt.

---

## 3. Backup, and proof that it is usable

**§3.1 Taken, before any schema change.** `_tools/pg_backup.sh backups` (the procedure of record; container
`amsdp-db-1`, database `amsdp`).

| Property | Value |
|---|---|
| File | `backups/amsdp_amsdp_20261130-194254.sql.gz` (on the Ubuntu host, inside the repository of record) |
| Compressed size | **1,707,414 B** (uncompressed 8,862,919 B, ratio 80.7 %) |
| SHA-256 | **`9e8974911f307906bb396befa07d798f1b20fd731d2e6887e130fd64244bdff5`** |
| Integrity | `gzip -t` → **OK** |
| Spot check at creation | organizations **421**, patients **2,963** — equal to the live pre-state |

**§3.2 Verified usable by an actual restore**, not by the backup's own exit code:
`_tools/pg_restore_test.sh backups/amsdp_amsdp_20261130-194254.sql.gz` restored into a throwaway database
`amsdp_restore_test`, and reported: **34 tables**; organizations 421, branches 265, staff_users 1,725,
patients 2,963, appointments **642**, audit_events **20,499**; `alembic_version` = `e1b7c4a9d236`; **SQLAlchemy
connectivity probe OK**; then *"RESTORE VERIFIED — temp database dropped"*. The throwaway database was removed
by the script; `amsdp` itself was never written to by this step.

## 4. The migration

**§4.1 Necessity confirmed before acting.** `alembic heads` returned a **single** head, `b8e4c1a7d930`, and the
database was at `e1b7c4a9d236`, so exactly the two revisions the owner named were pending, in the order
`f2c8d1a4b907` → `b8e4c1a7d930`. Both are **additive**: `f2c8d1a4b907_add_queue_entry_priority.py` adds
priority columns with server defaults, `b8e4c1a7d930_add_appointment_overbooking.py` adds
`is_overbook boolean NOT NULL DEFAULT false` plus a nullable reason. Neither drops, renames or rewrites a
column, so no destructive data effect was possible — the stop condition in the owner's order was not triggered.

**§4.2 Applied.** From `backend/` on the host, `alembic upgrade head`:

```
Running upgrade e1b7c4a9d236 -> f2c8d1a4b907, add_queue_entry_priority
Running upgrade f2c8d1a4b907 -> b8e4c1a7d930, add_appointment_overbooking
alembic current -> b8e4c1a7d930 (head)
```

**§4.3 Idempotent.** A second `alembic upgrade head` executed nothing (only the two `INFO` context lines). No
new revision appeared; `alembic heads` still returns one head.

**§4.4 Revision equality, the owner's gate.** `alembic current` → `b8e4c1a7d930 (head)`;
`alembic heads` → `b8e4c1a7d930 (head)`. **Equal.** The schema and the single head now agree.

**§4.5 Resulting schema** (read from `information_schema.columns`):

| Table.column | Type | Nullable | Default |
|---|---|---|---|
| `appointments.is_overbook` | boolean | NO | `false` |
| `appointments.overbook_reason` | varchar | YES | — |
| `queue_entries.priority_level` | integer | NO | `0` |
| `queue_entries.priority_reason` | varchar | YES | — |
| `queue_entries.priority_set_at` | timestamptz | YES | — |
| `queue_entries.priority_set_by` | varchar | YES | — |
| `queue_entries.priority_history` | json | YES | — |

**§4.6 Demo data preserved, measured after the migration.** appointments **642**, queue_entries **11**,
tokens **12 / 9 active**, audit_events **20,499**, patients **2,963** — every count identical to §2. No row was
backfilled wrongly: `is_overbook = true` → **0** rows; `priority_level <> 0` → **0** rows. No reset, drop, seed
or truncation was performed at any point.

**§4.7 A note for the next operator.** `backend/alembic/env.py` reads `AMSDP_DATABASE_URL`; the host shell does
not have it, and Compose's default points at `db:5432`, which is not resolvable from the host. The working
invocation sources the gitignored `.env` and appends the host-side port:

```bash
cd /home/shomonrobie/amsdp/backend
set -a; . ../.env; set +a
export AMSDP_DATABASE_URL="postgresql+psycopg2://amsdp:${POSTGRES_PASSWORD}@127.0.0.1:5433/amsdp"
../.venv/bin/alembic upgrade head
```

A first attempt that *grepped* the password out of `.env` instead of sourcing it failed with
`FATAL: password authentication failed for user "amsdp"` — the value is quoted in `.env`, and correct shell
sourcing strips the quotes. The error message is recorded; the value never was, and never is, printed.

---

## 5. Read-only health after the migration

| Check | Result |
|---|---|
| `alembic current` / `heads` | `b8e4c1a7d930` / `b8e4c1a7d930` |
| Authenticated appointment **read** (previously **500**) | reached through the A-6b flow in §8 (`GET …/slip` requires an appointment read; 200) |
| Appointment service `/health/ready` | **200** |
| Queuing service `/health/ready` | **200** |
| All ten containers | **10/10 running, healthy** (§7.6) |

---

## 6. The `queuing` rebuild

**§6.1 Source provenance — stated exactly, because the host cannot fetch.** `git fetch origin` on the Ubuntu
host fails (`git@github.com: Permission denied (publickey)`; no GitHub key is installed there), so the host tree
is at the published commit **`ed7239f`**. Before building, the queuing subtree was compared between the host
commit and my published tip (`72548bc`):

| Tree | `git ls-tree` of `backend/queuing` |
|---|---|
| host `ed7239f` | `040000 tree 253c8dbe63d362820f0aafdadb514afef1136c80` |
| Windows `72548bc` | `040000 tree 253c8dbe63d362820f0aafdadb514afef1136c80` |

Identical, so the code being built is the published code. `git status --porcelain backend/queuing backend/common`
on the host was empty at that point.

**§6.2 Rollback recorded before rebuilding.**

| Item | Value |
|---|---|
| Prior image | `amsdp-queuing:latest` = **`8bbaf0c2d7d8`** (2026-11-26 22:03 +06) |
| Rollback tag created | **`amsdp-queuing:pre-a6b`** → `8bbaf0c2d7d8` |
| Rollback procedure | `docker tag amsdp-queuing:pre-a6b amsdp-queuing:latest`, then `docker compose up -d --no-deps queuing`. A schema downgrade is **not** required: both revisions are additive and the pre-fix code never reads the new columns |

**§6.3 First build.** `docker compose build queuing` produced **`744402976267`**. Verified inside the container:
`/app/slip.py` present (18,054 B), `/app/main.py` 40,859 B; OpenAPI advertised **16 paths**, including
`/api/v1/queue/{entry_id}/slip` (GET), `/api/v1/queue/{entry_id}/slip/print` (POST) and
`/api/v1/queue/{entry_id}/priority` (POST); `/health/ready` → 200; unauthenticated `/slip` → **401** (route
present, auth enforced — not 404). Container recreated with `up -d --no-deps queuing`; **healthy**.

## 7. A defect the redeploy exposed, and its fix

**§7.1 Symptom.** With the slip routes finally present, A-6b's check-in **succeeded (201)** — F-1 was fixed — but
the slip routes returned **500**:

```
File "/app/slip.py", line 367, in print_slip
    entry = _entry_or_404(session, auth, entry_id)
File "/app/slip.py", line 233, in _entry_or_404
    from .main import _scoped_entry_or_404      # local: main imports this module
ImportError: attempted relative import with no known parent package
```

**§7.2 Root cause.** The image starts the service as `uvicorn main:app` (`backend/queuing/Dockerfile`:
`WORKDIR /app`, `COPY queuing/ ./`, `CMD ["uvicorn","main:app",…]`). In that mode `slip` is a **top-level**
module, so `.main` has no package to resolve against. Every other queuing module guards exactly this: e.g.
`backend/queuing/recovery.py:79-82` does `try: from .main import … except ImportError: from main import …`.
`slip.py` was the single unconditional site. **This is why 35 green tests proved nothing here**: they import
`queuing.slip`, where the relative form works.

**§7.3 Fix, published.** Commit **`2392b20`** — *"fix(queuing): resolve the queue-scope helper in both launch
modes"* — two files, `+28 / −2`:

- `backend/queuing/slip.py` — the guarded dual-mode import, in the shape `recovery.py` already uses.
- `backend/tests/test_queue_slip.py` — one new test
  (`test_the_queue_scope_helper_imports_when_slip_is_a_top_level_module`) that reads the module source and fails
  if the fallback disappears or the relative import becomes unguarded again.

**§7.4 Tests actually run.** `python -m pytest tests/test_queue_slip.py -q` → **36 passed** (35 pre-existing +
the new guard). Mutation proof for the guard: against the pre-fix source
(`git show HEAD~1:backend/queuing/slip.py`) the assertion `"from main import _scoped_entry_or_404" in source`
evaluates **False**, so the test fails on the defect and passes on the fix. No PostgreSQL-backed suite was
executed (§13.5); the run used a deliberately unreachable DSN so no test could touch `amsdp`.

**§7.5 Deployment of the fix — the honest deviation.** The host cannot fetch from GitHub (§6.1), and the owner's
order requires the image to be built from published source. Resolved without fabricating a commit:

1. Published the fix from Windows: `72548bc..2392b20`; `git ls-remote origin hackathon-mvp` =
   `2392b20e18f0fd399fb91446a7dd5d8a98466417` = local `HEAD`.
2. Copied the **exact committed file** to the host, normalised to the repository's LF
   (`sed -i 's/\r$//'`; the Windows copy arrived CRLF, which alone changed the hash).
3. Proved byte identity by content hash rather than by trust: host `git hash-object backend/queuing/slip.py` =
   **`e1c194ccdbcbcd26733173f632bd02e4282ecd15`** = `git rev-parse 2392b20:backend/queuing/slip.py`.

**Deviation:** the host working tree is at `ed7239f` with one modified file whose blob hash equals the published
commit's blob. The image therefore contains published source at a known revision, but the host tree is not
itself at `2392b20`. Rebuilding from a clean checkout of `2392b20` would need GitHub credentials on the host —
raised as **O-F1-2** (§11), not performed.

**§7.6 Second build, and the only container recreated.**

| Item | Value |
|---|---|
| Image | `amsdp-queuing:latest` = **`6f19657f93ac`** (previous: `8bbaf0c2d7d8`, kept as `amsdp-queuing:pre-a6b`) |
| Container | `amsdp-queuing-1` — **Recreated → Started**, `running healthy` |
| Command | `docker compose up -d --no-deps queuing` |
| `StartedAt`, this container | `2026-11-30T13:50:15Z` |
| Every other container | `06:25:43Z` (nine services), except `appointment` `12:24:49Z` and `frontend` `12:20:30Z` — both created **earlier today by the preceding F-5a work**, before this task began. **None was restarted or recreated here** |
| Health | `queuing` healthy, `/health/ready` **200**; unauthenticated `/slip` → **401**, `/api/v1/queue/x/priority` → **401** |

## 8. A-6b, re-run unchanged

**§8.1 Rules respected.** `demo-appt-2026-11-30-05` only. Its scheduled time was **not** altered (still `10:30`,
`2026-11-30`, Bangladesh local time as the application handles it). No status was forced, no validation
bypassed, no alternative workflow substituted. The write used the **normal** check-in route
(`POST /api/v1/queue/check-in`), not a direct database write.

**§8.2 Execution** (via the receptionist account — `demo-org-001` / `demo-br-001`; the credential was read from
the gitignored `.env` on the host and never printed or stored in the repository):

| Step | Call | Result |
|---|---|---|
| 1 | `POST /api/v1/staff/login` | **200** (session token 253 chars, not printed) |
| 2 | `POST /api/v1/queue/check-in` `{"appointment_id":"demo-appt-2026-11-30-05"}` | **201** — entry `6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0`, queue token **`T-DEMO-D-001`**, position **1**, status `waiting`, `entry_source=appointment` |
| 3 | `GET /api/v1/queue/{entry}/slip` | **200** (was **500** before §7) — token `T-DEMO-D-001`, date `2026-11-30`, position 1, `waiting`, doctor and branch names present, `identity.mode=token_only` (no patient name), `qr_url` empty by design on a preview |
| 4 | `POST /api/v1/queue/{entry}/slip/print` `{"layout":"thermal","issue_qr":true}` | **200** — `print_count=1`, `reprint=false`, `audit_action=queue.slip_printed`, `qr_url=/api/v1/track/<token>/qr`, 26 payload fields |
| 5 | `GET /api/v1/track/{token}/qr` (appointment service) | **200**, `image/png`, **677 B**, PNG signature verified |
| 6 | `GET /api/v1/track/{token}` | **200** — the public tracking page renders for the issued token |

**§8.3 The QR points at a reachable host, verified independently.** The deployed `AMSDP_PUBLIC_BASE_URL` is
**`http://192.168.68.108:3100`**; the QR encodes `BASE + /track/<token>` (one URL builder,
`backend/appointment/tracking.py:338`). Fetched through that base URL, not through loopback:

| Check | Result |
|---|---|
| `GET http://192.168.68.108:3100/track/<token>` | **200**, `text/html; charset=utf-8`, 1,435 B |
| `GET http://192.168.68.108:3100/api/v1/track/<token>/qr` | **200**, `image/png`, 677 B, **SHA-256 equal to the saved slip QR** |
| raw token present in the tracking page body | **no** (the page fetches client-side) |

**§8.4 Database effect, measured.**

| Measure | Before (§2) | After |
|---|---|---|
| `demo-appt-2026-11-30-05` | `CONFIRMED` 10:30 | **`IN_QUEUE`**, still 10:30, still `demo-br-001` / `demo-dr-008` |
| queue_entries (total) | 11 | **12** (+1, the approved entry) |
| tracking_tokens (total / active) | 12 / 9 | **13 / 10** (+1 active, prefix `xIcmUF_B`) |
| audit_events | 20,499 | **20,503** (+4) |
| appointments / patients | 642 / 2,963 | **642 / 2,963** (unchanged) |

**§8.5 The four audit rows** (append-only; UTC):

| Time | service | action | target |
|---|---|---|---|
| 13:46:00 | queuing | `appointment.status_change` | appointment |
| 13:46:00 | queuing | `queue.checkin` | queue_entry |
| 13:50:57 | queuing | `pqt.token_issued` | appointment |
| 13:50:57 | queuing | `queue.slip_printed` | queue_entry |

All four carry `actor_role=receptionist`. The two `request.denied` rows at **13:25:49** and **13:26:18** predate
this task: they are the denial records of the two refused slip calls of the earlier attempt (register §47),
which is why §2 measured 20,499 rather than the 20,497 §47 recorded.

**§8.6 Artefacts produced** for the physical print and the scan. On the host, directory
`/home/shomonrobie/amsdp-slips/`, mode `0600`:

| File | What it is |
|---|---|
| `a6b_slip_6a2773a0-….json` | the exact `slip/print` payload |
| `a6b_qr_6a2773a0-….png` | the 677-byte QR image the application served |
| `a6b_slip_6a2773a0-….html` | print-ready 80 mm slip built from the same payload with the QR embedded as base64 — printing does not depend on a browser session |

Copied to this workstation at **`E:\Temp\amsdp-a6b\`** (outside the repository). The application's own page
**`http://192.168.68.108:3100/slip/6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0`** also answers **200** for a signed-in
receptionist, if printing through the UI is preferred.

**§8.7 Not done by the agent.** The **physical print** and the **phone camera scan**. These are the Product
Owner's acts; they are the last two steps of A-6b, and F-5 stays OPEN until the scan succeeds.

## 9. Governance and skill compliance (`.clinerules` §6)

**Documents read and applied.** `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 97), the F-5a preparation
record (§§16–18), the A-6b execution report, register §§46–47, `.clinerules` §§2, 3, 7, 9, 11, 12, 13, 14, the
two migration files, `backend/queuing/slip.py`, `backend/queuing/main.py`, `backend/queuing/recovery.py`,
`backend/queuing/Dockerfile`, `_tools/pg_backup.sh`, `_tools/pg_restore_test.sh`.

**Skills:** **none installed** (`.clinerules` §5). None is claimed and no substitute was invented. Routing rows
exercised — database/migrations, Docker/deployment, backend API, audit — were satisfied from the governance
documents those rows name.

**Non-negotiables honoured.** No secret, token, JWT or credential was printed, logged, committed or placed in
this report: the demo password was read from the host `.env`, the session token stayed in process memory, and the
tracking token appears only as a short **prefix** and as `0600` artefacts. Access was enforced server-side by the
application; no scope check was bypassed and no header spoofed. The audit trail was appended to, never edited.
The schema change shipped as a forward-only, idempotent Alembic revision — no ad-hoc DDL. Each claim above names
the artefact that proves it; nothing is marked VERIFIED that a second, independent read did not confirm.

**Evidence vocabulary (§7).** IMPLEMENTED — the fix in §7.3 exists and is reachable. TESTED — 36 tests pass, with
a mutation proof. VERIFIED — live API responses, database reads, container introspection, content hashes.
ACCEPTED — **nothing**.

---

## 10. Remaining owner steps (A-6b completion)

1. **Print the slip** — either `E:\Temp\amsdp-a6b\a6b_slip_6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0.html` (80 mm,
   QR embedded; A4 renders too), or the app page
   `http://192.168.68.108:3100/slip/6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0` as a signed-in receptionist.
2. **Scan the printed QR** with a phone on the same network (`192.168.68.0/24`).
3. **Expect** the tracking page for `T-DEMO-D-001`: position 1, `waiting`, doctor and branch named, **no patient
   name**. The phone needs a route to `192.168.68.108:3100`; nothing else is required.
4. **Report the outcome.** On a successful scan, **F-5 can move to VERIFIED**; the owner's acceptance is a
   separate act.

**§10.1 Clarification added after a first owner attempt (30 November 2026).** Opening the *slip* page
`/slip/<entry>` **without a session** is not the F-5 test and does not fail it: that page is a staff page, and
the browser it is opened in must be signed in as a user holding `queue.view`. Unauthenticated, it renders
`authentication required` above the localised hint `slipEntryMissing` ("the queue entry was not found or you do
not have permission to view it"), because the page's own data call is `GET /api/v1/queue/{entry}/slip`. Measured
anonymously from this workstation:

| Request (no `Authorization` header) | Answer |
|---|---|
| `GET /api/v1/queue/6a2773a0-…/slip` | **401** `{"detail":"authentication required"}` — the staff gate, working as designed |
| `GET /api/v1/track/<unknown 40-char>` | **404** `{"detail":"not found"}`, `server: uvicorn` — public and non-disclosing, **no** authentication asked |
| `GET /track/<unknown 40-char>` (page shell) | **200**, `text/html` |
| `GET /slip/6a2773a0-…` (page shell) | **200**, `text/html` — the gate is on the data call, not the route |

`AMSDP_PUBLIC_BASE_URL` inside the running `appointment` container reads **`http://192.168.68.108:3100`**, so the
QR encodes `http://192.168.68.108:3100/track/<token>` — the **public** page. The phone test is a scan of the
printed QR (or of the QR on screen, `qr-large.html`), never a visit to `/slip/<entry>`; the slip page is only
how the paper is produced.

**§10.2 Outcome — the owner's scan, 30 November 2026.** The Product Owner scanned the QR and supplied a phone
screenshot of the **public tracking page**. Owner-transcribed fields: host `192.168.68.108`, token
`T-DEMO-D-001`, **Dr. Rezaul Karim**, **Main Branch**, appointment **2026-11-30 10:30** (Bangladesh local),
status **Waiting (কিউতে)**, **0 people ahead**, estimate **≈ 0 minutes**. Recorded at the grade `.clinerules`
§7 allows and no higher:

| Item | Level | Note |
|---|---|---|
| V5 — the QR payload is the LAN base URL, not `localhost` | **VERIFIED** | a phone cannot open a `localhost` URL at all |
| V6 — a phone opens the page and it renders | **VERIFIED (rendering half)** | owner-supplied screenshot; doctor, branch, date, time, status, ahead-count and `≈` estimate all present |
| V6 — `now serving` and "no patient identity anywhere" | **not reported** | recorded open, not assumed |
| **Physical thermal print** (`slip/print` produced paper) | **NOT VERIFIED** | `slip/print` **200** is a job accepted; the scan medium (paper or on-screen QR) was not stated |
| **F-5 overall** | **still OPEN — narrowed to the print half** | the claim is a phone opening a **printed** slip |
| Owner acceptance | **ACCEPTED: nothing** | separate act |

The screenshot binary is **not** in this workspace — `E:\amsdp`, `E:\Temp` and every user folder for this
account were searched and hold no such image — so the grade rests on the owner's transcription, labelled as
such (**O-F5-1**). Only a **redacted** copy may be committed, at
`docs/images/f5-tracking-scan/f5-phone-tracking-scan-2026-11-30-redacted.png`, because the address bar almost
certainly carries the raw tracking token (§3, §12 "secrets never travel"); no placeholder image is committed
and the token is never transcribed. The full record is **§20 of the F-5a preparation record**; the register
entry is **§49**; Docs Index **Revision 99**.

**Print half — DEFERRED (30 November 2026, owner decision).** No thermal printer is available, so the Product
Owner recorded the physical print as **DEFERRED** rather than pending and instructed that implementation not
wait for it. In the table above, row 2 becomes **DEFERRED** (not a pass), row 1 stays **VERIFIED**, and
**F-5 stays OPEN — partially verified**. Nothing is ACCEPTED. Wording: F-5a §21; register §50.

---

## 11. Open items raised or carried

| ID | Item | Status |
|---|---|---|
| **O-F1-1** | The development database contains organisations that look like **backend test-suite residue** (`appt-rel-org`, `appt-rel-other-org`, `apptcfg-org`, with non-`demo-` branch ids). Observed while selecting the receptionist account and **not cleaned** — deletion is a database act outside this approval (§13.5). Worth a reviewed cleanup plan: it suggests the purging suite has run against `amsdp` at some point | NEW, open |
| **O-F1-2** | The Ubuntu host has **no GitHub credentials**, so it cannot fetch a published commit. Deployments either build from the host's local commit (`ed7239f`) or receive files by `scp` with blob-hash proof (§7.5). A deploy key, or fetching from the Windows workstation, would remove the workaround | NEW, open |
| **O-F5a-5** | `docker-compose.demo.yml` still resolves to `localhost` | OPEN, untouched |
| **F-5** | Printed-slip QR journey | OPEN until the owner scans (§10) |
| **MP-33 / register §47 gate** | *A deployment is not complete until `alembic heads` equals the database's `alembic_version`, and every service whose code changed in the deployed commit has been rebuilt afterwards* — **both halves now pass** for this deployment | satisfied here |

---

## 12. Publication

| Act | Reference |
|---|---|
| Code fix | commit **`2392b20`** (`72548bc..2392b20`), pushed to `origin/hackathon-mvp`; remote SHA verified equal to `HEAD` |
| This report | `docs/implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md` |
| Cross-references updated | F-5a preparation record §19; register §48; Docs Index Revision 98; master roadmap Appendix I |
| Migration-manifest entry | **none** — no file was moved, renamed or deleted |
| Database acts | backup, restore-test into a throwaway database, `alembic upgrade head` ×2 (the second a no-op), and the one approved check-in. No seed, reset, drop or truncation |

**End of the F-1 migration and queuing redeploy remediation report.**




