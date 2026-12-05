# AMSDP — Scheduling P2 Deployment Readiness Assessment V1.0

**Prepared:** 2026-12-05 · **Status:** READINESS ONLY. Nothing in this document has
been executed. `amsdp` on the Ubuntu host has **not** been migrated, reset,
reseeded or redeployed, no service has been restarted, and no demo row has been
created, changed or deleted.

**Scope of the approval requested:** a deployment window authorising the transport
of one bundle, one fast-forward, one verified backup, two image rebuilds and the
API/browser verification in §12 — nothing wider.

## 1. Purpose and status

The P2 scheduling package and the Product Owner's follow-up decisions (**O-P2-1**,
**A-TD-5**) are implemented and tested. This assessment answers a different
question from the implementation report: *if* the Product Owner authorises a
deployment to the Ubuntu development/demo stack, what exactly would change, what
would be verified, what would be backed up, and how would it be undone?

It is written from readings taken on 2026-12-05, cited inline. Where a fact was
not observed it is marked as not observed.

**State of the work, kept distinct (`.clinerules` §7):**

| Level | P2 scheduling package |
|---|---|
| IMPLEMENTED | Yes — code exists and is reachable in this tree |
| TESTED | Yes — counts in §12.1 and in the implementation report |
| VERIFIED | Partly — API-level tests only; **no browser run yet**, and nothing on the Ubuntu stack |
| DEPLOYED | **No** |
| ACCEPTED | **No** — no Product Owner sign-off is claimed or implied |

## 2. What is being deployed

| Item | Contents |
|---|---|
| `28fa90d` | P2 feature commit: read-only session preview, per-row publish results, retry of refused rows, D-6 on the session paths, front-desk empty-container condition |
| `dc22ffd` | Register entry for `28fa90d` |
| this package | O-P2-1 (D-6 extended to `POST /api/v1/schedules`), A-TD-5 migration of `amsdp_test`, test-horizon corrections, this assessment and the register/index updates |

Behaviour that would become live:

* `POST /api/v1/branches/{branch_id}/sessions/preview` — a **read-only** batch
  verdict endpoint (new).
* The publish flow reports a result **per row** and retries only the refused rows;
  one session POST per accepted weekday-period combination is preserved.
* **D-6** — a request-supplied `effective_from` earlier than the facility
  operating day is refused (422) on session create, session update, the preview —
  and, from this package, on `POST /api/v1/schedules` too.
* The receptionist's empty-container path is unchanged: no date is invented for it,
  and supplying one is still a 403.

Explicitly **not** in this package:

* **O-P2-5** — `PATCH /api/v1/schedules/{id}` still accepts a past
  `effective_from`. The owner's O-P2-1 decision named three surfaces and this is
  not one of them, so it is reported as an open item (§13, §14) rather than
  silently extended. (The identifier is **O-P2-5**, not O-P2-2: O-P2-2 is already
  the preview's `schedule_id` selection item in the implementation report §9.)
* No change to `/schedules` list, read, slots or update contracts.
* No schema change reaches `amsdp` — see §7.

## 3. Git — local, remote, host

| Location | Revision / state |
|---|---|
| Local workstation `E:\amsdp` | `dc22ffda7b9cebf3a5b6ba6d178c1dbeb46580ea`; six files modified by this package, nothing else |
| `origin/hackathon-mvp` | `dc22ffd` — `git rev-list --left-right --count origin/hackathon-mvp...HEAD` returned `0  0` before this package was written |
| Ubuntu host `/home/shomonrobie/amsdp` | `656db8ed80a3ddb6d86923e65146f1aa7523cffc` on `hackathon-mvp` |

The six modified files, all inside the package's own footprint:

```
M backend/scheduling/main.py
M backend/scheduling/tests/test_schedule_blocks.py
M backend/scheduling/tests/test_scheduling.py
M backend/tests/test_e2e.py
M backend/tests/test_facility_doctor.py
M backend/tests/test_scheduling_front_desk.py
```

Host working tree: three untracked paths exist and are **not** this package's —
`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`,
`docs/qwaiting/`. They must be preserved untouched by any fast-forward; the
runbook's preserve-then-merge step is what does that, and their hashes should be
re-taken before and after.

**Transport.** The host cannot fetch from GitHub (`B-1` in
`AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` §3). The transport of
record is **git bundle → `scp` → `git fetch <bundle>` → `git merge --ff-only`**,
used four times. Range for this package: `656db8e..hackathon-mvp`.

## 4. Services affected, and exactly which images

Two images, not nine.

| Service | Running image | Image ID | Container | Age at reading |
|---|---|---|---|---|
| `scheduling` | `amsdp-scheduling:latest` | `997dd602b2e4` | `amsdp-scheduling-1` (`8aadf2b73260`) | 14 hours |
| `frontend` | `amsdp-frontend:latest` | `a4284561e33e` | `amsdp-frontend-1` (`778809230e09`) | 13 hours |

`db`, `identity`, `organization`, `patient`, `doctor`, `appointment`, `queuing`
and `audit` are **not** rebuilt: this package touches `backend/scheduling/**`,
`backend/tests/**`, `docs/**` and `frontend/**` only, and nothing under
`backend/common/`, which is the shared code every backend image copies. Per
runbook §2.2 the rebuild should still be **named explicitly**
(`_tools/amsdp_rebuild.sh scheduling frontend`) rather than left to
auto-detection, so the scope is a decision and not a heuristic.

All ten containers were `Up … (healthy)` at the reading.

## 5. Proof that the running stack does **not** already carry this code

| Probe | Reading | Meaning |
|---|---|---|
| `curl -s http://localhost:8114/openapi.json \| grep -c 'sessions/preview'` | **0** | The preview route is absent from the live scheduling service |
| `docker images` creation ages | scheduling 14 h, frontend 13 h | Both images were built **before** `28fa90d` (committed 2026-12-04 20:35:44 +0000) |
| host `git rev-parse HEAD` | `656db8e` | The host repository does not contain the P2 commit at all |
| `curl -s -o /dev/null -w '%{http_code}' http://localhost:8114/health` | `200` | The service is reachable and healthy, so the `0` above is a real absence, not a dead port |

## 6. Databases — identity, revision and the data that must survive

Both readings were taken with `docker compose exec -T db psql -U amsdp -d <db>`,
i.e. from inside the container, against the database named in the command, and
`current_database()` was asserted in the same call.

**`amsdp` — the development/demo database of record:**

| Field | Value |
|---|---|
| `current_database()` | `amsdp` |
| `alembic_version.version_num` | `d1a4c7e92b38` |
| organizations / branches / doctors | 421 / 268 / 605 |
| staff_users / patients / appointments | 1748 / 2994 / 2384 |
| schedules / schedule_sessions | 17 / 7 |
| schedule_change_requests | 1 |
| audit_events | 20917 |

**`amsdp_test` — the automated PostgreSQL test database**, after today's approved
A-TD-5 migration (§7): `current_database()` = `amsdp_test`,
`alembic_version.version_num` = `d1a4c7e92b38`.

The two are not interchangeable and nothing in this package treats them as such:
`amsdp` is the demo runtime, `amsdp_test` is the automated test target.

## 7. Migration — none is required for `amsdp`, and that is a reading, not a guess

| Check | Reading |
|---|---|
| Local chain heads | `d1a4c7e92b38 (head)` — a single head, no branch |
| `d1a4c7e92b38.down_revision` | `c9a2f4b8d1e7` |
| Migration file identity in both repositories | git blob `50a4b3d00960211ba7020ded832885493503b6dc` in **both** — the same reviewed revision. The on-disk SHA-256 differs only because the Windows checkout stores CRLF (`core.autocrlf=true`) |
| `amsdp` revision | `d1a4c7e92b38` — **already at head** |

**Therefore the deployment contains no migration step.** `alembic upgrade head`
against `amsdp` would apply nothing; this assessment does not authorise running it
anyway, and it should not be run as part of the deployment.

**A-TD-5 — what was migrated today, and where.** The owner's approval covered
`amsdp_test` only. It was executed with every pre-condition checked first:

| Pre-condition (owner's list) | Evidence |
|---|---|
| `current_database()` is exactly `amsdp_test` | probe printed `connected database = amsdp_test`, asserted inside the connection |
| current revision is exactly `c9a2f4b8d1e7` | probe printed `alembic revision = c9a2f4b8d1e7` |
| the chain is exactly `c9a2f4b8d1e7` → `d1a4c7e92b38` | `down_revision` in the file; single head; identical blob in both repos |
| a recoverable backup exists and is verified | §8 |
| stop on any failure | none failed |

Result: `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38, add_schedule_change_requests`,
then the post-probe printed `alembic revision = d1a4c7e92b38`.

Nothing was rewritten. The nine business tables counted identically before and
after (`70 | 72 | 109 | 219 | 190 | 103 | 11 | 0 | 1486` for organizations,
branches, doctors, staff_users, patients, appointments, schedules,
schedule_sessions, audit_events). The new table carries its five indexes — the
partial unique `uq_request_pending_duplicate … WHERE status = 'pending'` included
— its two check constraints and its five foreign keys, read back with `\d`.
No reset and no reseed was performed.

## 8. Backup — the procedure, already exercised today

The plan for `amsdp` is the procedure that was executed against `amsdp_test` today,
not a promise:

```bash
cd /home/shomonrobie/amsdp
mkdir -p /home/shomonrobie/amsdp_backups
docker compose exec -T db pg_dump -U amsdp -d amsdp -Fc -f /tmp/amsdp_pre_<tag>.dump
docker compose exec -T db pg_restore --list /tmp/amsdp_pre_<tag>.dump | wc -l   # readable
docker compose exec -T db sha256sum /tmp/amsdp_pre_<tag>.dump                   # container side
docker compose exec -T db cat /tmp/amsdp_pre_<tag>.dump \
  > /home/shomonrobie/amsdp_backups/amsdp_pre_<tag>.dump
sha256sum /home/shomonrobie/amsdp_backups/amsdp_pre_<tag>.dump                  # host side
```

Today's execution against `amsdp_test` produced: 262,040 bytes; **281** entries
listed by `pg_restore --list`; SHA-256
`5e8aba369e4ce4861659b80f5af6843249f0e615df6caf1e56f4362ce379fc78` **identical** on
the container side and the host side; the file stored at
`/home/shomonrobie/amsdp_backups/` — outside the repository, so it cannot be
committed. Disk headroom at reading: 448 GB available on `/`.

**Residual risk, stated plainly:** the archive was verified *readable and
complete* (`pg_restore --list`), not *restored*. A restore test needs a scratch
database, and creating one requires separate approval (`.clinerules` §13.5). The
restore path is therefore proven by the archive's integrity and the documented
command, not by a trial restore.

## 9. Demo-data preservation checks

Before the rebuild, re-take the §6 `amsdp` readings and compare, field by field.
The five figures that make the check discriminating are revision
(`d1a4c7e92b38`), organizations (421), appointments (2384), audit_events (20917)
and schedule_change_requests (1).

After the rebuild they must be **identical**. A change in `organizations`,
`appointments` or `audit_events` would mean the deployment touched demo data,
which it must not. A change in `audit_events` alone would be a deployment writing
to the append-only trail, which is a defect.

## 10. Rebuild and restart plan — not run

```bash
# 1. arm the rollback tags BEFORE building
docker tag amsdp-scheduling:latest  amsdp-scheduling:pre-p2
docker tag amsdp-frontend:latest    amsdp-frontend:pre-p2

# 2. backup (§8) and take the §6/§9 readings

# 3. transport and fast-forward (§3), preserving the three untracked host paths

# 4. rebuild exactly two services, named, never auto-detected
_tools/amsdp_rebuild.sh scheduling frontend
```

`_tools/amsdp_rebuild.sh` is present on the host (`d42049c`) and runs
`docker compose build <targets>` → `docker compose up -d --no-deps <targets>` →
readiness wait (`/health/ready` on the backends, `GET /` on the frontend, 240 s) →
`--verify`. Expected window: 10–20 minutes.

## 11. Rollback procedure

1. `docker compose up -d --no-deps scheduling frontend` **after** re-tagging
   `amsdp-scheduling:pre-p2` / `amsdp-frontend:pre-p2` back to `:latest` — those
   images exist from step 1 of §10 and are independent of the repository state.
2. Repository rollback, if the code itself must go back: `git revert` the deployed
   commit on the host (never `reset --hard`, never a history rewrite —
   `.clinerules` §14.2).
3. Database: **nothing to undo**, because no migration is applied to `amsdp`.
4. If the backup must be restored, the command is
   `docker compose exec -T db pg_restore -U amsdp -d amsdp --clean --if-exists -`
   fed from the verified archive — a destructive act needing its own approval, and
   the reason the archive exists.

## 12. Post-deployment verification plan

### 12.1 Already established by tests on this tree (2026-12-05)

| Module | Result | Target |
|---|---|---|
| `tests/test_scheduling_front_desk.py` | **39 passed** | SQLite scratch (no database approval needed) |
| `tests/test_facility_doctor.py` | **40 passed** (was 40 errors) | `amsdp_test` |
| `scheduling/tests/test_scheduling.py` | **54 passed** (was 54 errors) | `amsdp_test` |
| `scheduling/tests/test_schedule_blocks.py` | **35 passed** | `amsdp_test` |
| `scheduling/tests/test_schedule_audit.py` + `tests/test_announcement_delivery_set_null.py` | **18 passed** | `amsdp_test` |
| `appointment/tests/test_capacity_integrity.py`, `test_appointment_reliability.py`, `tests/test_overbooking_api.py` | **71 passed** — the PostgreSQL duplicate-index and concurrency modules | `amsdp_test` |
| `tests/test_e2e.py` | **21 passed** | `amsdp_test` |
| Regression set (7 scheduling-adjacent modules) | **214 passed** | SQLite scratch |

### 12.2 Live API checks after the rebuild — the exact calls

Read-only, safe to run without further approval:

1. `curl -s -o /dev/null -w '%{http_code}' http://localhost:8114/health/ready` → `200`.
2. `curl -s http://localhost:8114/openapi.json | grep -c 'sessions/preview'` → must
   now be **1** (it is `0` today, §5 — this single digit is the proof the new code
   is live, not merely built).
3. `POST /api/v1/branches/{branch_id}/sessions/preview` as an authorised
   administrator with **one** proposed session for a real demo doctor — the preview
   writes nothing, so it can be called against demo data. Expected: `200` with one
   verdict object carrying `code`, `publishable` and `http_status`.
4. A **negative** D-6 check that also writes nothing: `POST /api/v1/schedules` with
   `effective_from` set to yesterday → `422` with
   `must not be earlier than the facility operating day (<date>)`.

Not run without separate approval, because they persist business data:
`POST /api/v1/schedules` with a valid date, and any session publish. Those are
covered by the tests in §12.1 instead.

### 12.3 Browser checks

Against the demo frontend on port 3100, signed in as the demo administrator
(credentials by reference: `docs/demo/AMSDP_Demo_Credentials_V1.0.md` — no
credential is quoted in this document):

1. `/schedules` opens and the existing list still renders.
2. The multi-day session flow opens the **preview** step and shows one verdict per
   proposed session, including a duplicate that is refused before publish.
3. Publishing shows a **per-row** result; a refused row can be retried **on its
   own**, and the successful rows are not resubmitted.
4. The schedule container for a doctor with no assignment is offered to the front
   desk only as an **empty** container, with no effective date filled in.

Screenshots and the exact readings belong in the live-verification record, which
does not exist yet.

## 13. Decisions required before anything runs

| # | Decision | Why it is the owner's |
|---|---|---|
| D-P2-1 | Authorise the deployment window (§10), 10–20 minutes | it changes the running demo |
| D-P2-2 | Authorise the bundle transport and fast-forward to `hackathon-mvp` | it moves the host repository |
| D-P2-3 | Authorise the `amsdp` backup pre-step (§8) | it writes a file outside the repository |
| D-P2-4 | Confirm live verification stays **read-only** (§12.2) | creating demo sessions would be a persistent business write |
| D-P2-5 | **O-P2-5** — should D-6 also cover `PATCH /api/v1/schedules/{id}`? | it is a business rule the owner set, and the gap is a decision |

## 14. Risks and blockers

| # | Risk | Status |
|---|---|---|
| R-1 | The host cannot fetch from GitHub | **Managed** — bundle transport, used four times |
| R-2 | Scheduling-side concurrency is still unproven at PostgreSQL level | **Open gap.** The appointment-side concurrency modules pass (71), but there is no PG-level test of `assert_no_conflict`'s row lock, or of `uq_request_pending_duplicate` firing under two real connections; `tests/test_wave2_scheduling_window.py` states the same limitation about itself. Not claimed as verified anywhere |
| R-3 | D-6 does not cover `PATCH /api/v1/schedules/{id}` | **Open item O-P2-5** (§13) |
| R-4 | Backup verified by archive listing, not by a restore | **Accepted residual** (§8); a restore test needs a scratch database |
| R-5 | Nothing has been browser-verified | **Open**; §12.3 is the plan, not a result |
| R-6 | Three untracked host paths could be disturbed by a merge | **Managed** — hash before and after; they are not in this package |
| R-7 | A demo-data write during verification would corrupt the preservation check | **Managed** — §12.2 keeps verification read-only |

## 15. What this assessment does not claim

* It does not claim anything is deployed, migrated or accepted.
* It does not claim browser verification, live API verification, or that the
  frontend renders the preview correctly.
* It does not claim PostgreSQL-level concurrency for the scheduling paths (R-2).
* It does not claim D-6 is complete across every route that accepts a date
  (R-3, O-P2-5).
* It does not quote a credential.

## 16. Governance and skill compliance (`.clinerules` §6)

**Documents read and applied:** `docs/governance/AMSDP_Docs_Index_V1.0.md`;
`docs/product/AMSDP_Business_Rules_V1.0.md` (BR §7–§8, §14–§15, §23);
`docs/deployment/AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` (§3
transport, §11 scope discipline);
`docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` (§2.2 scope
trap, §3 apply/verify);
`docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` (A-TD ids);
`docs/implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md`;
`.clinerules` §3, §7, §9, §11, §12, §13, §14.

**Skills:** none installed in this workspace (`.clinerules` §5), so no skill was
used and none is claimed. The work followed the governance documents above.

**Evidence discipline:** every number in this document was read from a command in
this session; none is remembered. The three items that are *not* evidence — browser
behaviour, concurrency under two live connections, and a restored backup — are
named as gaps (§14) rather than implied by a green suite.

**Deviations:** (1) O-P2-2 is reported, not implemented (§2, §13) — the owner named
three surfaces, and adding a fourth without a decision would be a silent override;
(2) the `amsdp_test` migration was performed under A-TD-5 and is reported here
because a deployment assessment must account for the schema state; (3) the backup
restore test was not run (§8).

## 17. Where this is recorded

* This assessment: `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md`
* Test-database strategy and the A-TD-5 run record:
  `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md`
* Implementation report (P2 + O-P2-1):
  `docs/implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md`
* Work-package register: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
* Document index: `docs/governance/AMSDP_Docs_Index_V1.0.md`
