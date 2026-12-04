# AMSDP — DR-WORK-04 Migration `d1a4c7e92b38` Deployment and Live Verification Record (Ubuntu host, 4 December 2026) — V1.0

**Task label (descriptive):** `AMSDP-DR-WORK-04-DEPLOY-01`
**Host:** `shomonrobie-H81M-DS2` (Ubuntu, `192.168.68.108`, host user `shomonrobie`)
**Database:** `amsdp` — the development/demo database of record, reached as `db:5432` inside the compose network
**Window:** 2026-12-04 22:26 → 22:52 local (+06) · 16:26 → 16:52 UTC
**Authorisation:** the Product Owner's explicit instruction of 2026-12-04 to deploy migration
`d1a4c7e92b38` to `amsdp`, with the necessary service restart or rebuild, under nine stated execution
requirements (`.clinerules` §1 level 2). The same instruction fixes what this may **not** touch: unrelated
migrations, feature changes, reseeding, destructive cleanup and any other database.
**Written to:** `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
(§11 output-location policy; no document was moved, renamed or deleted in this task, so **no migration-manifest entry is due**).

**Evidence grades used in this document** (`.clinerules` §7):

| Grade | Meaning here |
|---|---|
| IMPLEMENTED | the change exists and is reachable |
| TESTED | a named command or suite was run **in this tree, at this commit**, and its output is quoted |
| VERIFIED | a second, independent artefact confirms it — a `psql` read, a live HTTP call, `docker compose ps`, a log line |
| ACCEPTED | the Product Owner has signed it — **nothing in this record is ACCEPTED** |

---

## 1. Verdict, and one sentence for each requirement

The migration is **applied**, the two images that carry DR-WORK-04 are **rebuilt and running**, the tenant
data is **exactly as it was**, and DR-WORK-04 has been **exercised live through the deployed stack**: a doctor
filed a request, an administrator saw it, an approval that named the wrong impact was refused, and the
request was rejected with a reason that was kept. No appointment, schedule or block was created, moved or
cancelled.

| # | Requirement (owner's words, abbreviated) | Outcome | Grade |
|---|---|---|---|
| 1 | Confirm host, branch, revision, **`amsdp` not `amsdp_test`** | `shomonrobie-H81M-DS2` / `192.168.68.108`; branch `hackathon-mvp`; `amsdp` confirmed by `current_database()` | VERIFIED |
| 2 | Confirm the chain, and that `d1a4c7e92b38`'s parent is the runtime revision | `down_revision = c9a2f4b8d1e7`; runtime revision `c9a2f4b8d1e7`; **one** head | VERIFIED |
| 3 | Fresh, verified backup with location, size, checksum, successful integrity check | `backups/amsdp_amsdp_20261204-222712.sql.gz`, 1,789,552 B, `sha256 961d82b0…`, `gzip -t` OK, 34 tables, completion marker present, second copy off-host with the same checksum | VERIFIED |
| 4 | Apply `d1a4c7e92b38` once, unmodified | **one** `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38`; the file is the reviewed blob (`50a4b3d0…`, zero diff vs `HEAD`) | VERIFIED |
| 5 | Rebuild only what genuinely requires it; preserve the database container | two images rebuilt (`scheduling`, `frontend`); `db` never restarted (up 32 h); volumes untouched | VERIFIED |
| 6 | Verify revision, table, indexes, constraints, health, DR-WORK-04 functionality | 21 columns / 6 indexes / 2 checks / 5 FKs; 10/10 containers healthy; 8/8 readiness `200`; **eleven** live API checks passed; 26/26 pages served | VERIFIED |
| 7 | Tenant data intact; no reseeding, no refresh | appointments 2384, schedules 17, blocks 0, organizations 421, branches 268, staff 1748, patients 2994 — **identical**; `audit_events` +3 (the workflow's own events, append-only) | VERIFIED |
| 8 | Record the evidence; distinguish applied / restarted / tests / live-verified | this document, register **§85**, plan **Appendix O / Amendment A-12**, Docs Index **Revision 127** | TESTED |
| 9 | No `alembic downgrade` as the rollback plan | not used; §10 states the forward-fix / dump-restore position, now that a row exists | VERIFIED |

**What is still not true.** Nothing is **ACCEPTED**. The functional evidence is one controlled workflow, not
a suite run against PostgreSQL — the schema-and-lock assertions remain the review document's
(`deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md`, E1–E18). There is no load,
performance or query-plan measurement. And one **rejected request row now exists** in `amsdp` as the trace of
the live check — disclosed in §11.3, not deleted, because deleting it would be a destructive act nobody
authorised.

---

## 2. Target and pre-flight — two stop conditions found, and cleared

### 2.1 What the pre-flight read

Read-only, before anything was written (`.clinerules` §13.4 "discover before you operate"):

| Fact | Reading |
|---|---|
| Host identity | `shomonrobie-H81M-DS2`, `192.168.68.108` — the confirmed Ubuntu host, not the Windows PC |
| Repository | `/home/shomonrobie/amsdp`, branch `hackathon-mvp` |
| Deployed commit **before** | `061d07fe2b6b48b3bb8136b923cb3fbc5e92725f` — *docs(readiness): record the publication of a4a90fe* |
| Tracked changes | none (clean) |
| Containers | 10/10 up; `db` up 32 h, seven backends 25–26 h, `appointment` 4 h, `frontend` 25 h |
| Database | `current_database() = amsdp`; PostgreSQL **16.15** |
| Revision | `select version_num from alembic_version` → `c9a2f4b8d1e7` |
| DR-WORK-04 table | `to_regclass('public.schedule_change_requests')` → **NULL** (absent, as expected) |
| Readiness | 8/8 backends `200`; frontend `200` |

### 2.2 Stop condition 1 — the migration file was **not** on the host

`ls backend/alembic/versions/d1a4c7e92b38_add_schedule_change_requests.py` on the host returned **No such
file**, and `alembic heads` printed `c9a2f4b8d1e7 (head)`: the host's tree genuinely contained no DR-WORK-04
migration. It was **7 commits behind** `origin/hackathon-mvp` — exactly `c593669`, `6f41672`, `3c63d37`,
`67b6aeb`, `d127bb1`, `1ef3fbf`, `c535349`.

Two readings made clearing this a deployment act rather than a scope question:

* `061d07f` **is an ancestor** of `c535349` (`git merge-base --is-ancestor` → true), so the update is a
  fast-forward with nothing to reconcile; and
* `git diff --stat 061d07f..c535349 -- backend frontend` touches **only DR-WORK-04 files** — 16 of them: the
  migration, `common/models.py`, `common/permissions.py`, `common/schedule_requests.py`, `scheduling/main.py`,
  `scheduling/requests.py`, two test modules and six frontend files. Nothing unrelated travels with it.

The delivery route is the one the two preceding deployments used (`/tmp/drscope02.bundle`, `/tmp/drwork03.bundle`):
the host has **no GitHub key** (`git@github.com: Permission denied (publickey)`), so a **git bundle** was
carried over SSH instead of the tree being copied file by file.

| Step | Evidence |
|---|---|
| Bundle built on Windows | `git bundle create … 061d07f..hackathon-mvp`; **124,848 B**; `sha256 f11a5f3c557a95d6c76964717fe513e3fba84e3c4f18616be92d88cd7ee37387` |
| Bundle verified on the host | `git bundle verify` → *"/tmp/drwork04.bundle is okay"*; contains `c535349…`; **requires** `061d07f…` |
| Fast-forward only | `git fetch /tmp/drwork04.bundle hackathon-mvp`, then `git merge --ff-only FETCH_HEAD` |
| Result | `HEAD` `061d07f…` → **`c53534959faa66965b269cfcd8fa5990b173fb11`**; 0 tracked changes |
| Pre-existing untracked host work | 3 items before and after, **identical** by diff: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` — none touched, none committed |

### 2.3 Stop condition 2 — the host has no DSN for Alembic

`alembic current` failed with *"AMSDP_DATABASE_URL is not set and alembic.ini defines no sqlalchemy.url"*. The
host `.env` defines only `POSTGRES_PASSWORD`, `AMSDP_DEMO_PASSWORD` and `AMSDP_PUBLIC_BASE_URL`; containers get
their DSN from the compose file (`postgresql+psycopg2://***:***@db:5432/amsdp`, redacted here), and the backend
images do **not** contain Alembic (`ModuleNotFoundError: No module named 'alembic'`; `command -v alembic` →
nothing), so "run it in a container" was unavailable too.

The migration therefore ran from the **host venv** the runbook §4.3 describes — Alembic **1.20.1**, Python
**3.14.4**, psycopg2 **2.9.13**, all three verified present — with `AMSDP_DATABASE_URL` assembled in-process
from `POSTGRES_PASSWORD` and every Alembic line passed through a redacting filter. No password, DSN, token or
secret appears in this document, in a log or in a commit (`.clinerules` §3, §12). Host reachability was proved
before the upgrade: `psql -h 127.0.0.1 -p 5433 -U amsdp -d amsdp` answered `amsdp`.

### 2.4 The migration file is the reviewed file — proved by blob, not by name

The Windows working copy and the host checkout hash differently as files (`1c28d7e1…` vs `acf184ff…`) because
the Windows clone runs `core.autocrlf=true` and holds CRLF endings. The claim that matters is about the
**committed blob**, and both sides agree on it:

| Check | Windows | Host |
|---|---|---|
| `git hash-object <file>` | `50a4b3d00960211ba7020ded832885493503b6dc` | `50a4b3d00960211ba7020ded832885493503b6dc` |
| `git rev-parse HEAD:<file>` | `50a4b3d0…` | `50a4b3d0…` |
| `git diff --stat HEAD -- <file>` | — | **empty** (no local modification) |

The deployed migration is therefore the reviewed content, unmodified; the line-ending difference is checkout
behaviour, not a change. Reporting it as a mismatch would have been as wrong as hiding it.

---

## 3. The backup, and what its integrity check actually proves

| Item | Value |
|---|---|
| Command | `_tools/pg_backup.sh` — the established script: `pg_dump` **inside** the `postgres:16` container, `--clean --if-exists --no-owner --no-privileges` |
| Location | `/home/shomonrobie/amsdp/backups/amsdp_amsdp_20261204-222712.sql.gz` (gitignored, never committed) |
| Size | **1,789,552 B** (1.71 MiB); uncompressed 9,828,370 B |
| SHA-256 | `961d82b05d2a239e768fc3147291118777d62bc324f79dfe8e2f3c78727898c0` |
| `gzip -t` | **OK** |
| Decompressed | 33,645 lines; **34** `CREATE TABLE`; **34** `COPY public.*` blocks |
| Completion marker | `PostgreSQL database dump complete` present |
| It is a **pre-migration** dump | the string `schedule_change_requests` appears **nowhere** in it |
| Tenant data really inside | `COPY` blocks present for `appointments`, `organizations`, `branches`, `staff_users`, `patients` |
| Off-host copy (runbook §4.4: "it is the only copy at that point") | `var/drwork04/backup/amsdp_amsdp_20261204-222712.sql.gz`, 1,789,552 B, **same** `sha256 961d82b0…` |

**What this proves, precisely.** The file decompresses without error, is a complete dump of a 34-table
database (the marker line is written by `pg_dump` only after it finishes), contains the tenant rows, and
predates DR-WORK-04. **What it does not prove: that the dump restores.** A restore test needs a database to
restore into, and creating one is not among the acts this authorisation covers (`.clinerules` §13.5). The
drill that would prove it is `_tools/pg_restore_test.sh`, still available to an owner who authorises a scratch
target.

The pre-migration baseline was read in the same pass, so §7's "nothing changed" claim has something precise to
compare against: 34 tables, including `appointments=2384`, `schedules=17`, `schedule_blocks=0`,
`organizations=421`, `branches=268`, `staff_users=1748`, `doctors=605`, `patients=2994`, `queue_entries=51`,
`slot_allocations=519`, `audit_events=20890` — and **no** `schedule_change_requests`.

---

## 4. The migration, applied once

| # | Command | Output |
|---|---|---|
| D7 | `alembic current` (before) | `c9a2f4b8d1e7` |
| D8 | `alembic heads` | `d1a4c7e92b38 (head)` — **one** head |
| D9 | `alembic history -r -3:current` | `b8e4c1a7d930 -> c9a2f4b8d1e7`, `f2c8d1a4b907 -> b8e4c1a7d930`, `e1b7c4a9d236 -> f2c8d1a4b907` — the pending revision sits directly on the runtime revision |
| D10 | `alembic upgrade head` | **`Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests`** — one line, **exit status 0** |
| D11a | `alembic current` (after) | `d1a4c7e92b38 (head)` |
| D11b | `alembic upgrade head` again | **no `Running upgrade` line** — idempotent on the live database, as the review's E2 predicted |
| D11c | `select version_num from alembic_version` | `d1a4c7e92b38` — read independently of Alembic |
| D11d | `to_regclass('public.schedule_change_requests')` | `schedule_change_requests` |

Exactly one revision moved, it was the intended one, and its parent was where the runtime stood. No other
revision was applied, no `--sql` output was hand-edited, and the migration file itself was neither changed nor
re-generated (§2.4).

---

## 5. What the database now holds

`\d schedule_change_requests` on `amsdp` (D12), and the object counts (D13):

| Measure | Count |
|---|---|
| Columns | **21** |
| Indexes | **6** |
| Check constraints | **2** |
| Foreign keys | **5** |
| Primary key | **1** |
| Unique constraints (as constraints) | 0 — uniqueness is the partial **index**, below |
| Rows at that moment | **0** |

Indexes: `schedule_change_requests_pkey` · `idx_request_branch_status` · `idx_request_doctor_start` ·
`idx_request_org` · `idx_request_schedule_status` · **`uq_request_pending_duplicate`** — `UNIQUE, btree
(schedule_id, request_type, start_date, end_date, COALESCE(start_time, ''), COALESCE(end_time, '')) WHERE
status = 'pending'`.

Check constraints: `ck_request_dates_ordered CHECK (end_date >= start_date)` · `ck_request_window_pair CHECK
((start_time IS NULL) = (end_time IS NULL))`.

Foreign keys: `organization_id → organizations(id)` · `branch_id → branches(id)` · `doctor_id → doctors(id)` ·
`schedule_id → schedules(id)` · `applied_block_id → schedule_blocks(id)`.

These are the same numbers the review measured on `amsdp_test` (E4), which is the point of comparing two
independent runs rather than one: 21 / 6 / 2 / 5 / 1 on both.

**And nothing else moved (D14).** A full count of all 34 pre-existing tables, diffed against the baseline read
immediately before the backup, produced **one** difference: the new table appearing with 0 rows. No existing
table gained or lost a row, which is what an additive `CREATE TABLE` should show.

---

## 6. The rebuild — two images, and why not ten

**Rollback tags first**, following the convention every preceding deployment left on this host
(`pre-drscope02`, `pre-drwork01`, `pre-drwork03`, `pre-f5a`, …):

| Tag | Image id | Age at the time |
|---|---|---|
| `amsdp-scheduling:pre-drwork04` | `4585955d1d01` | 26 h |
| `amsdp-frontend:pre-drwork04` | `7d99d16d3d30` | 4 h |

**The rebuild**, through the established script rather than hand-rolled compose calls:

```
_tools/amsdp_rebuild.sh scheduling frontend
```

| Evidence | Output |
|---|---|
| Build | both images built from the single tree at `c535349` |
| Recreate | `amsdp-frontend-1 Recreated`, `amsdp-scheduling-1 Recreated`, then `Started` for both — **only** those two |
| Readiness gate | *"every service is ready"* |
| Verification pass | all ten containers `running healthy ok` |
| Deployed-code check through the published API | `/appointments: HTTP 200 (200/307 = page present, 5xx = broken build)` |
| New image ids | `amsdp-scheduling:latest = 997dd602b2e4`, `amsdp-frontend:latest = b1d02feb0bb3` |
| Untouched | `db` up 32 h — **the database container was not restarted, recreated or re-initialised**, and no volume was touched |

### 6.1 The scope decision, stated rather than glossed

`_tools/amsdp_rebuild.sh`'s own header says: *"backend/common/ is copied into ALL eight backend images, so a
change there must rebuild all eight — the usual way a stale image gets 'verified'."* DR-WORK-04 **did** change
`backend/common/models.py` and `backend/common/permissions.py`. Read literally, the rule asks for nine images;
this deployment rebuilt **two**. The reasoning, so the deviation is auditable rather than invisible:

* The only service that **imports** the new model, the new request service module and the new routes is
  `scheduling` (`scheduling/requests.py` imports `ScheduleChangeRequest`; `scheduling/main.py` mounts the
  router). The new page lives in `frontend`.
* The `common/` additions are **additive** — a new model class and a new capability string. The other seven
  images do not reference either, so their stale `common/` is behaviourally inert. That is an assertion, so it
  was checked rather than trusted: after the rebuild all seven answered `/health/ready` `200`, and the live
  probe (§9) exercised **75** published routes across all eight backends with 0 failures.
* The authorisation explicitly forbids carrying **unrelated feature changes** with this deployment. A nine-image
  rebuild would have re-laid images the change cannot affect — and, importantly, would have carried nothing new
  either: the last backend feature commit before the migration, `5a91f37` (dashboard org-scope), touched
  `backend/appointment/*` and `backend/common/branch_scope.py`, and the `appointment` image was already rebuilt
  earlier the same day from the same code (image `68bd683d4f31`, 4 h old).

**Consequence, disclosed:** the other seven images carry the pre-DR-WORK-04 `backend/common/`. If a future
package makes another service use `ScheduleChangeRequest`, that service must be rebuilt in **that** package.
Until then `_tools/amsdp_rebuild.sh --all` remains the correct tool for any change that is not confined to one
service.

---

## 7. Live verification of DR-WORK-04, through the deployed stack

Eleven checks against `http://127.0.0.1:3100` — the frontend proxy path a browser uses, not a backend port.
All passwords came from the host `.env` exactly as `_tools/verify_demo_login.sh` reads them and were never
printed; only usernames, roles, HTTP codes and payload fields appear below.

| # | Check | Result |
|---|---|---|
| V1 | Sign-in for a doctor, an organization administrator and a branch administrator | `HTTP 200` ×3, through the proxy |
| V2 | The doctor's own request queue, before anything exists | `HTTP 200`, **0** rows |
| V3 | A doctor files `planned_leave` 2027-03-15 → 2027-03-16 against their own schedule | **`HTTP 201`**, `id=89ed3f4f-b3a3-4ff4-b87b-3a00e9f882ba`, `status=pending`, `whole_day=True`, `branch=demo-br-001`, `doctor=demo-dr-002` |
| V4 | The same request filed again | **`HTTP 409`** — `duplicate_request: the same request is already pending for this doctor` (the partial unique index, reached through the API) |
| V5 | The reviewer's pending queue | `HTTP 200`, 1 pending, **our id present** |
| V6 | The impact preview (read-only) | `HTTP 200`, affected count **0**, 0 rows listed — March 2027 holds no appointments |
| V7 | A doctor trying to approve their own request | **`HTTP 403`** — `insufficient permissions`, and the refusal was **audited** (see below) |
| V8 | An approval naming the wrong impact count (`7` when the window holds `0`) | **`HTTP 409`** — `impact_mismatch: this window now holds 0 appointment(s) and the approval named 7; re-read the impact and decide again` — **nothing written** |
| V9 | The decision: reject with a reason | `HTTP 200`, `status=rejected`, `decided_by` set, `decided_at=2026-12-04 16:37:17.143899+00:00`, `decision_reason` kept verbatim |
| V10 | A decided request decided again | **`HTTP 409`** — `already_decided: this request already has a decision` |
| V11 | Listing by status | `?status=rejected` → our id present; `?status=pending` → **absent** |

**What this proves that a unit test cannot.** The row travelled through the deployed service, the deployed
database and the deployed proxy; the duplicate rule answered `409` from the *database's* index rather than from
a mock; the reviewer gate answered `409` from the recomputed count; and the four-state workflow moved
`pending → rejected` with an actor and a reason, in the live schema the migration just created.

---

## 8. Data integrity — what did not change

| Table | Before | After | Verdict |
|---|---|---|---|
| `appointments` | 2384 | **2384** | unchanged |
| `schedules` | 17 | **17** | unchanged |
| `schedule_blocks` | 0 | **0** | unchanged — the rejected request created **no** block |
| `organizations` | 421 | **421** | unchanged |
| `branches` | 268 | **268** | unchanged |
| `staff_users` | 1748 | **1748** | unchanged |
| `doctors` | 605 | **605** | unchanged |
| `patients` | 2994 | **2994** | unchanged |
| `queue_entries` | 51 | **51** | unchanged |
| `schedule_change_requests` | *(absent)* | **1** | the verification row of §7 — a `rejected` request |
| `audit_events` | 20890 | **20893** | **+3**, and this is the only growth |

The full 34-table count diff produced no other line. **No reseed, no refresh, no demo-data reload, no purge,
no `down -v`, no volume removal** — the authorisation's prohibitions were observed.

The three audit events, read back from the append-only trail:

| Action | Actor role | Service | Target | Timestamp (UTC) |
|---|---|---|---|---|
| `schedule.request_submitted` | `doctor` | `scheduling` | `schedule_change_request` | 2026-12-04 16:37:17.020 |
| `schedule.request_rejected` | `org_admin` | `scheduling` | `schedule_change_request` | 2026-12-04 16:37:17.148 |
| `request.denied` | `doctor` | — | `http_request` (`POST /api/v1…`) | same window, `reason = denied status=403` |

The third is the V7 refusal: **a denial was recorded rather than swallowed** (`.clinerules` §3). Both workflow
events carry the free-text reason the workflow was given, which is what makes the rejection reviewable later.

---

## 9. Health, logs, and an independent live probe

| Check | Result |
|---|---|
| Containers | 10/10 `running (healthy)`; `frontend` and `scheduling` up 7 min, the rest 4–32 h |
| Readiness | 8/8 backends `/health/ready` → `200` |
| Frontend | `/` → `200`; **`/schedule-requests` → `200`** (the page the rebuild was for) |
| Error lines in the two rebuilt services | `scheduling` **0**, `frontend` **0** (search for `traceback`, `ModuleNotFoundError`, `internal server error`, `ERROR:`) |
| Scheduling log tail | the workflow's own requests: `… /reject 409 Conflict`, `?status=rejected 200 OK`, `?status=pending 200 OK`, `GET /health/ready 200 OK` — no stack trace |
| Independent probe | `_tools/amsdp_live_readonly_check.py --host 192.168.68.108 --ssh …` → **PASSED — every assertion held** |

The probe is a second opinion that does not trust this session's own scripts. Its findings:

| Assertion | Result |
|---|---|
| Health | **8** services, all ok |
| Anonymous access to every published GET route | **75** route probes; **72** → `401`; 3 → `404` (`/api/v1/track/{token}`, `/api/v1/track/{token}/qr`, `/api/v1/queue/display/{org_code}/{branch_code}` — public-by-design routes answering an unknown token), and **no route returned 2xx to an anonymous caller** |
| OpenAPI documents | 8 read, **121** declared paths |
| Frontend pages | **26/26 served** (including `/schedule-requests`), 0 absent |
| Deployed schema head | `d1a4c7e92b38` — read by one `psql` SELECT; **matches the tree head** the probe computed locally |
| Failures | **0** |

---

## 10. The rollback position — and why it is not `downgrade`

The PostgreSQL review proved that `alembic downgrade -1` **refuses** as soon as one row exists, and this
deployment created exactly such a row (§7, V3). The runtime therefore has **no schema-revert path** for this
revision, by design:

```
RuntimeError: refusing to downgrade DR-WORK-04 ...      (the migration's own guard; E9–E11 of the review)
```

If a problem is found, the authorised position — the owner's ninth requirement, followed here — is:

1. **Stop.** Do not run `alembic downgrade`. Do not delete rows to make a downgrade possible: the request rows
   are the record of who asked and who decided (`.clinerules` §3; the audit trail is append-only).
2. **Preserve evidence** — container logs, `alembic current`, `to_regclass`, the count read — before changing
   anything.
3. **Forward-fix**: a new revision that corrects the defect, published through `.clinerules` §14.
4. Only if the migration itself must be undone: **restore the verified pre-migration dump** of §3
   (`961d82b0…`, also held off-host), through the documented restore procedure, on the Product Owner's
   decision, accepting that **everything written after the dump is lost** — here the three audit events and the
   rejected verification row. That is a data decision, never housekeeping, and it was **not** performed.
5. Image-level rollback *is* available and cheap: `amsdp-scheduling:pre-drwork04` and
   `amsdp-frontend:pre-drwork04` still exist (§6). It restores the **code**, not the schema — and the code rolls
   back cleanly because DR-WORK-04 added a table and modified no existing one.

---

## 11. Risks and open items after go-live

### 11.1 Carried, unchanged, and now operative

* **O-M1 — no `CHECK` on `status`.** The live table inherits the gap the review found: PostgreSQL would accept
  `status='banana'`, and because the duplicate index is partial on `status = 'pending'`, a stray status escapes
  duplicate protection and every review filter. The API cannot produce one; a script can. Fixing it needs a
  forward-only migration, outside this authorisation.
* **O-M2 — no composite tenant key.** `organization_id` combined with another organization's `branch_id` would
  be accepted, producing an *incoherent row* (never a cross-tenant disclosure — every read filters
  `organization_id` first). Fixing it needs a composite FK, which needs a unique index on the **core** table
  `branches`; `R-2` (the duplicate Uttara branch row) is still uncleaned.
* **O-1 … O-5** of the implementation report remain open and untouched.

### 11.2 New, and specific to this run

* **The seven other backend images carry the pre-DR-WORK-04 `backend/common/`** (§6.1). Inert today; a rebuild
  obligation the moment another service touches `ScheduleChangeRequest`.
* **No restore test of the backup** (§3). The dump is complete and integrity-checked, not restore-proven.
* **No performance measurement.** Six indexes on a table holding one row say nothing about plans once thousands
  of requests exist.

### 11.3 The verification row is left in place — deliberately

`schedule_change_requests` holds one row, `89ed3f4f-b3a3-4ff4-b87b-3a00e9f882ba`: a `rejected` `planned_leave`
for `demo-dr-002`, 2027-03-15 → 2027-03-16, requested by the demo doctor account, decided by the demo
organization administrator, reason *"DR-WORK-04 deployment verification: declined so no schedule change is
applied"*, `applied_block_id` **NULL**, `impact_snapshot` `{}`. Removing it would be a destructive act this
authorisation does not cover — and would strand the two audit events that reference it. It is therefore
**reported, not deleted**: an owner who wants the table empty before the first real request can authorise a
follow-up.

### 11.4 What a reader must not conclude

That the feature is finished because it is deployed. It is **deployed and live-verified**, not **ACCEPTED**, and
the two owner decisions the review raised — **O-M1**, **O-M2** — are still open.

---

## 12. What this record does not prove

* **Nothing is ACCEPTED.** Deployment is not acceptance.
* **No restore of the backup was performed** (§3), so the dump is checked, not restore-proven.
* **No load, concurrency or performance measurement** on `amsdp`. The reviewer-lock contention proof remains
  the review's E6–E8 on `amsdp_test`; it was not repeated here under production-ish load.
* **One controlled workflow**, not a suite, was exercised against PostgreSQL: create, duplicate-refusal,
  queue-read, impact-preview, permission-refusal, acknowledgement-refusal, reject, double-decide. Approve was
  **not** executed live — it would have created a `schedule_blocks` row, i.e. changed a doctor's availability as
  a side effect of a deployment check. Its behaviour is covered by §7's `impact_mismatch` refusal path plus the
  implementation report's 60 backend tests.
* **No browser automation.** The page was proved reachable (`/schedule-requests` → `200`, 26/26 pages served by
  the probe) and every API call a browser would make was driven directly; nothing was proved about rendering,
  layout or Bangla/English switching beyond the frontend suite's 26 assertions.
* **`amsdp_demo` was not touched** — not opened, not migrated (`.clinerules` §13.5). Its images are three weeks
  old and remain three weeks old.
* **The three untracked documents on the host were not committed.** They are pre-existing work whose ownership
  and purpose this task does not establish; they were preserved byte-for-byte (§2.2) and left alone.

---

## 13. Governance and Skill Compliance (`.clinerules` §6)

### 13.1 Applicable governance, per the §4 routing table

| Domain | Documents read and applied |
|---|---|
| Database schema, migrations | `saas-multitenant-data.md` §4–5 and `saas-cicd-workflow.md` §3 **as adapted** (Assessment §3); the Alembic chain; `backend/common/models.py`; the DR-WORK-04 review document's §6 procedure |
| Docker, deployment, ports, infrastructure | `.clinerules` **§13**; the Windows–Ubuntu runbook **Amendment A-1** with §3 (host inventory), §4.1–4.4 (lifecycle, migrations, backup), §9 (data and secrets) |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (adapted); Business Rules §4–6; the live check's token-scoped reads |
| Authentication, RBAC | `saas-auth-and-authorisation.md` (adapted); Business Rules §7–8; `backend/common/permissions.py` (`schedule.request`, `schedule.approve`) |
| Audit / data integrity / reporting | `saas-observability.md` (adapted, redaction + denial recording); `backend/common/audit.py`; Business Rules Part X |
| Documentation | §11 (output location), §12 (reading), `docs/governance/AMSDP_Docs_Index_V1.0.md`, the migration manifest |
| Publication | §14 (staging, commit, push, register record) |

**Skills:** the registry (§5) records **no installed skill packages** — re-verified for this task: no
`.clinerules/skills/`, `.claude/skills/` or repo `skills/`. No skill was claimed or invented; the governance
documents above were used instead, exactly as §4 requires when a row has no installed skill.

### 13.2 `.clinerules` §3 non-negotiables, checked one by one

| Non-negotiable | How it was honoured |
|---|---|
| Never log or expose secrets | The DSN was assembled in-process from `POSTGRES_PASSWORD`; every Alembic line passed a redacting filter; demo passwords were read from `.env` exactly as `verify_demo_login.sh` reads them; the compose-resolved DSN is quoted **redacted**. No secret appears in this document, a container log, a commit message or the register |
| The UI is never the safety boundary | Every V7/V8/V10 refusal came from the server; the 403 was produced by `require_permission` and **audited** even though a browser would hide the button |
| Access enforced server-side; scope from the token | The create route took `doctor_id`/`branch_id`/`organization_id` from the **schedule row**, never from the body; the reviewer's queue was filtered by the token's organization |
| Cross-tenant/cross-branch access fails closed with 404 | Untouched by this change; the probe re-proved 72/72 anonymous refusals across 8 services |
| Tenant key is `organization_id` | The new table carries `organization_id` and no second tenant column |
| Audit append-only and persistent | `audit_events` **grew** by 3; nothing was rewritten or deleted |
| Denials recorded, never swallowed | `request.denied … denied status=403` (§8) |
| Forward-only, idempotent migration | One forward revision; the second `upgrade head` was a no-op; **no** `downgrade` |
| Never claim an unverified capability | Every grade here is attached to a quoted artefact; §12 lists what is *not* proved |
| Don't use a tool merely because it exists | `_tools/pg_backup.sh`, `_tools/amsdp_rebuild.sh` and `_tools/amsdp_live_readonly_check.py` were used because they are this project's established instruments; no ad-hoc replacement was written for them |

### 13.3 Tests and verification actually performed

| Kind | Command | Result |
|---|---|---|
| Backend suites, this tree at `c535349` | `python -m pytest tests/test_schedule_change_requests.py tests/test_schedule_request_contract.py -q` | **60 passed**, 1 third-party deprecation warning (SQLite harness) |
| Frontend suite, this tree | `node --test frontend/tests/schedule-requests.test.mjs` | **26 tests, 26 pass, 0 fail** |
| Migration on the live database | `alembic current / heads / history / upgrade head / upgrade head` | one upgrade, exit 0, idempotent (§4) |
| Schema on the live database | `\d`, `pg_catalog` counts, constraint definitions | 21 / 6 / 2 / 5 / 1 (§5) |
| Data integrity | 35-table exact counts diffed against the pre-migration baseline | only the new table differs (§8) |
| Functional, live, through the proxy | 11 API checks (§7) | all as designed |
| Service health and logs | `docker compose ps`, 8 readiness probes, 2 log greps, `/` and `/schedule-requests` | 10/10 healthy, 0 error lines |
| Independent probe | `_tools/amsdp_live_readonly_check.py` | **PASSED**, 0 failures, 75 routes, 26/26 pages, head match |
| Transport | `git bundle verify`; `git hash-object` on both sides | identical blobs (§2.4) |

### 13.4 Deviations and exceptions, disclosed

1. **Rebuild scope**: two images, not the script's nine (§6.1) — reasoned, evidenced, and stated as a deviation
   rather than presented as the rule.
2. **One rejected request row, three audit events and one denial audit** now exist in `amsdp` (§8, §11.3). They
   are the necessary trace of a live check against a real database, not cleanup candidates.
3. **The host tree was fast-forwarded** 7 commits as part of the deployment (§2.2), because the migration file
   did not exist there. The bundle, its checksum and the file-level diff are recorded so the act is auditable.
4. **Two harness readings were wrong in the first pass and corrected**: the impact payload's count lives under
   `impact` (the first print showed `None`), and the per-table before/after loop printed `n/a` on a grep
   pattern. Neither affected the workflow; both were re-read and are reported correctly here.
5. **No `downgrade` was attempted** anywhere in this run, deliberately (§10).

---

## 14. What this changes in the document set

| Document | Change |
|---|---|
| `deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md` | **new** — this record |
| `deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md` | **appended** execution status after §11 — its §6 procedure is no longer hypothetical; nothing above the appended line rewritten |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§85** appended |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | **Appendix O / Amendment A-12** appended |
| `implementation/AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` | **second addendum** appended — the deployment half; earlier text untouched |
| `governance/AMSDP_Docs_Index_V1.0.md` | `deployment/` row added; **Revision 127** |

No file was moved, renamed or deleted → **no migration-manifest entry is required**. No owner-controlled
document (`docs/AMSDP_Master_Feature_List_*`, `Business_Rules_V1.0/V1.1`, `MVP_SCOPE`, the system architecture
document, the UI/UX blueprint, the demo credentials or limitations reports) was modified.

**The host stays at `c535349` on purpose.** The two documentation commits published after the deployment
(`9d34bb8`, the record and its appends; `996e8df`, the register's publication note) change no code, no
migration, no compose file and no `.env`, so the host was **not** fast-forwarded again — its `git log -3`
still reads `c535349`, `1ef3fbf`, `d127bb1`. When the host is next updated, the bundle routine of §2.2
carries them trivially. (Note for anyone re-running a probe: a `"… $(git rev-parse HEAD) …"` inside a
double-quoted `ssh` command is expanded **locally** by the caller's shell, so it reports the Windows
checkout's HEAD, not the host's. Use a host-side script, as §2.2 did, or single-quote the command.)


---

### Document control

| Field | Value |
|---|---|
| Version | V1.0, 4 December 2026 |
| Written by | the implementation agent (Cline), on the owner's explicit deployment authorisation |
| Authority | `.clinerules` §1 level 2 (owner instruction), §3 (non-negotiables), §6 (this section), §7 (grades), §11–§14 |
| Deployed commit | `c53534959faa66965b269cfcd8fa5990b173fb11` (host `hackathon-mvp`, fast-forwarded from `061d07f…`) |
| Migration | `d1a4c7e92b38` applied once to `amsdp`; revision now `d1a4c7e92b38` |
| Backup | `backups/amsdp_amsdp_20261204-222712.sql.gz`, 1,789,552 B, `sha256 961d82b0…`, second copy off-host |
| Images | `amsdp-scheduling` `997dd602b2e4`, `amsdp-frontend` `b1d02feb0bb3`; predecessors tagged `pre-drwork04` |
| Grades | migration **APPLIED / VERIFIED**; services **REBUILT / VERIFIED**; tests **60 + 26 passed**; live functionality **VERIFIED**; **nothing ACCEPTED** |
| Next owner decision | **O-M1** and **O-M2** — forward-only follow-up packages, or accepted as application-enforced for the MVP |

*End of record.*







