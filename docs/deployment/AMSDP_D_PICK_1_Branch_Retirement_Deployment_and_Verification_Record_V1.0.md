# AMSDP — D-PICK-1: the duplicate `Uttara Branch` retired, deployed and verified

> **Work package:** D-PICK-1 · **Product Owner authorisation:** 2026-12-06, explicit
> and limited to one branch
> **Date:** 2026-12-06 · **Written under:** `.clinerules` §§11, 14 and 15
> **Implementation commit:** `1eeeed9` · **Deployed on:** Ubuntu `192.168.68.108`,
> `~/amsdp`, stack `amsdp` · **Verified SHA on the host:** `1eeeed9`
> **Investigation this completes:** `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`
> **Companion:** `docs/deployment/AMSDP_D_PICK_2_3_4_Deployment_and_Live_Verification_Record_V1.0.md`
> (the guard rails this deployment followed)
> **Status:** IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · VERIFIED —
> **not ACCEPTED** (that is the Product Owner's decision)

---

## 1. The authorisation, and exactly what it covered

The Product Owner authorised, on 2026-12-06, retiring **one** branch by setting its
`status` to `inactive` through the supported application operation, together with the
code, tests, documentation, publication, deployment and verification needed to make
that change correct and safe. It was **not** blanket authority over branches or
business records, and it authorised **no deletion**.

| Authorised | Done | Authority |
|---|---|---|
| Inactivate `907face5-2ae0-4e26-9830-81773292ecfb` only | Yes — §8 | explicit Product Owner authorisation |
| Implement/test/publish the code and tests | Yes — §§4–6 | §14 |
| Deploy the application to Ubuntu | Yes — §7 | §15 standing authority |
| Read-only, narrowly scoped post-change verification | Yes — §9 | §15.4 E |
| Anything else on `branches`, or any other business table | **Not done** | — |

The operation used is the `branch.updated` path O-DPICK1-1 repaired (`eb6a6de`), which
is why the event in §8 can be quoted as evidence at all: before that repair it would
have read `active → active`.

---

## 2. The branch: target and legitimate, by UUID

A branch is never identified by its display name — the demo data holds two rows called
"Uttara Branch", which is the whole problem.

| Role | id | code | status before | status after |
|---|---|---|---|---|
| **Retired (target)** | `907face5-2ae0-4e26-9830-81773292ecfb` | `BR_UPH-003` | `active` | **`inactive`** |
| **Legitimate (untouched)** | `demo-br-003` | `BR-UPH-003` | `active` | `active` |

Both belong to `demo-org-001`. The codes differ by one character — a hyphen versus an
underscore — which is invisible in the picker; the retired one was created first
(2026-11-15) and held **no business rows at all**.

---

## 3. Pre-change dependency inventory — re-measured, not remembered

The assessment's figures were treated as historical. Everything below was measured
again, read-only, on the live database minutes before the change
(`docker compose -p amsdp exec -T db psql -U amsdp -d amsdp`).

| Reference (to `907face5-…`) | Rows | Same after |
|---|---:|---|
| `appointments` | 0 | 0 |
| `doctor_branches` | 0 | 0 |
| `schedules` | 0 | 0 |
| `schedule_sessions` | 0 | 0 |
| `facility_rooms` | 0 | 0 |
| `staff_users` (no session is based there) | 0 | 0 |
| `audit_events` with `branch_id` = it | 6 | 6 |
| `audit_events` mentioning it anywhere in the payload | 7 | 7 |

Nothing had been added since the assessment: the branch was still a shell with a
seven-row history and no operational dependency, which is the condition the
authorisation required. The legitimate branch held `doctor_branches` 2,
`schedule_sessions` 14 and `appointments` 244 — unchanged by this work.

**Decision point passed.** No unexpected new operational dependency existed, so the
inactivation proceeded rather than stopping for a discrepancy report.

---

## 4. What was implemented, and why each part was necessary

Retiring a row is one `PATCH`. Making `inactive` **mean** something is the work
package: before it, no clinical service read `branches.status` at all, so a retired
branch remained a nameable target for a new booking, schedule, session or queue entry.

| File | Change |
|---|---|
| `backend/common/branch_scope.py` | The one rule: `OPERATING_STATUS`, `is_operating_status()`, `operating_only()`, `branch_is_operating()`, `require_operating_branch()`. A NULL status still reads as operating (the convention `queuing.display._active` already used). `permitted_branches()` now also requires an operating branch, in **both** paths (organization-wide and doctor/staff). |
| `backend/common/operating_branch.py` *(new)* | Per-service ASGI guard: a **write** from a session whose branch was retired is refused `403 {"detail": "branch is not active"}`. Reads are never refused, so history stays readable. Deliberately not installed in `organization` (reactivating a branch is the repair path) or `identity` (login must work; the switch endpoint *is* the explicit selection). |
| `backend/appointment/main.py`, `backend/queuing/main.py`, `backend/scheduling/main.py` | `install_operating_branch_guard(...)`, installed **before** `install_denial_audit` so the refusal is recorded once, as `request.denied`. |
| `backend/organization/main.py` | `GET /api/v1/orgs/{org_id}/branches` gains `?status=active|inactive`, enforced server-side; an unknown value is `422`. No filter still returns every branch, so an administrator keeps visibility and the repair path. |
| `backend/appointment/main.py` | A booking may not resolve to a retired branch (`422`); the resolved branch is computed once and reused by the overbooking policy, so the two cannot disagree. |
| `backend/scheduling/main.py`, `backend/scheduling/sessions.py` | A schedule container and a clinic session may not be created for a retired branch (`422`) — the D-PICK-4 shape, where an organization-wide session in an active branch names another branch. |
| `frontend/pages/scheduling.js` | Asks the server for `?status=active`. |
| `frontend/components/AppShell.js` | If the session's branch is not among those the server offers, asks the server whether that branch was retired and only then shows the notice. Never switches the session, never re-issues a token; the saved branch is cleared **for display** only. |
| `frontend/lib/branch/context.js` | `branchIsOperating()` — display-only, matching the backend's NULL-is-operating reading. |
| `frontend/lib/i18n.js` | `branchRetired`, in Bangla and English. |

**Deliberately not built:** no deletion, no reference transfer, no bulk update, no new
"retirement subsystem", no schema change, no migration. The rule lives in
`branch_scope`; every surface reads it from there.

### 4.1 The frontend decision that matters most

When the branch a session holds disappears from the permitted set, the shell cannot
tell *why*: it could be retired, or it could be an id that never existed. Rather than
guess — or silently pick another branch, which would make the header claim a branch the
token does not hold — the shell **asks the server** for that branch row and reacts only
to a `status` it actually reads. If the answer is "no such branch", it says nothing. That
is the difference between "we know it was retired" and "we assume it was".

---

## 5. Tests, with the database named

Every module below ran against the **dedicated test database** `amsdp_test` on
`192.168.68.108:5433` (alembic `d1a4c7e92b38`), prepared by
`_tools/amsdp_test_db_env.ps1 -Verify`, which prints the target it confirmed from inside
the connection. `amsdp` was never a test session target (`.clinerules` §13.5).

| Selection | Result |
|---|---|
| `tests/test_operating_branch_guard.py` *(new)* | **15 passed** |
| `organization/tests/test_branch_retirement.py` *(new)* | **15 passed** |
| `organization/tests` (retirement + organization + branch/org audit) | **55 passed** |
| `scheduling/tests` | **101 passed** |
| `queuing/tests identity/tests` | **211 passed** |
| `appointment/tests` | **182 passed** |
| `patient/tests audit/tests` | **47 passed** |
| `doctor/tests` | **27 passed** |
| `backend/tests` (`-m "not seed"`, destructive class) | **1,412 passed, 73 failed** |
| the same selection on the unmodified baseline `76f3e95` (temporary worktree) | **1,397 passed, the same 73 failed** |
| `frontend` — `npm test` | **918 passed, 2 skipped, 0 failed** (920 total, including the 10 new) |

**The 73 failures are pre-existing, and that is measured, not assumed.** The identical
selection was run against a clean worktree of `76f3e95` — the published tip before this
work — and the same 73 tests fail there, by name, at the same points. The only difference
is **+15 passed**, exactly this package's new cross-service module. They are the
long-standing cross-service failures already on record (overbooking/tracking/sequence
modules whose fixtures depend on run order, plus one alembic-head expectation naming a
revision this environment does not have).

The worktree was removed afterwards (`git worktree remove`); it was a read-only
comparison aid, not a second working copy.

### 5.1 What the new modules pin down

`test_branch_retirement.py` — the authorised actor can retire the branch; the event reads
`active` before and `inactive` after; the row keeps its identity; a second retirement is a
no-op that says so; an unauthorised role gets 403 and another tenant's administrator gets
the non-disclosing 404, both leaving the row untouched; the catalogue keeps answering both
questions and refuses a typo'd filter; the permitted set drops the branch for an
organization-wide role *and* for a branch-scoped user; reactivation puts it back.

`test_operating_branch_guard.py` — a write from a retired-branch session is refused in
each of the three services with the guard's own sentence; the same write from an active
session is not refused; a **read** from the retired session still returns 200; the refusal
leaves exactly one `request.denied` row; the session is not moved; the retired branch
cannot be selected while an active one can; and an unknown branch id is **not** treated as
a retirement.

Two assertions in the first module were wrong on first run — they expected the module's
own history to be empty, but the audit trail is append-only, so earlier tests' events were
still there. They now compare against a baseline count. The product was right; the test was
wrong.

---

## 6. Publication (§14)

| Fact | Value |
|---|---|
| Commit | `1eeeed993cfda20f381afded70b1b26f2b7ab632` |
| Message | `feat(branch): D-PICK-1 — an inactive branch is not an operating branch` |
| Files | 14 (10 modified, 4 new), **+964 / −11** |
| Push | `76f3e95..1eeeed9  hackathon-mvp -> hackathon-mvp` |
| Local `HEAD` | `1eeeed9` |
| `git ls-remote origin hackathon-mvp` | `1eeeed993cfda20f381afded70b1b26f2b7ab632` |
| Working tree after commit | clean |

No secret, `.env`, credential, backup, screenshot or scratch artefact was staged; the diff
was reviewed file by file before staging, and the staged set inspected with
`git diff --cached --stat` before committing.

---

## 7. Deployment (§15, runbook Amendment A-2)

### 7.1 Source and host, verified first

| Check | Result |
|---|---|
| Windows repository | `E:\amsdp`, branch `hackathon-mvp`, clean at `1eeeed9` |
| Host before | `~/amsdp` on `hackathon-mvp` at **`55dd0cd`**, three known untracked owner paths |
| Transfer | `git bundle` 55dd0cd..1eeeed9 — **40,925 bytes**, SHA-256 `928ddbf615410e913a85b4794f1a7d75313fa19d9baecb98eb45bd7aeb8c710c` |
| Reconciliation | `git fetch /tmp/dpick1.bundle HEAD` + `git merge --ff-only` → **fast-forward only**, no reset, no clean, no rebase |
| Host after | HEAD `1eeeed9`; the three owner paths still untracked and unchanged |

### 7.2 Database backup, before anything changed

| Fact | Value |
|---|---|
| File | `/home/shomonrobie/backups/amsdp_amsdp_20261206-182810.sql.gz` (outside the Git tree) |
| Size | **1,808,252 bytes** |
| Integrity | `gzip -t` → **OK** |
| SHA-256 | `052e15fb6cdd289a007d40b22bf42e2fd5138979014532f2ca3a133290339cfb` |
| Identity | `current_database()` = `amsdp`; `alembic_version` = `d1a4c7e92b38` |

### 7.3 Rebuild — only the services the change actually affects

`_tools/amsdp_rebuild.sh organization identity appointment queuing scheduling frontend`

| Service | Image before | Image after |
|---|---|---|
| identity | `e76ffbeb1f58d03eab8f59906f5d4f790dfd0d651dd6be6504a055bbfc873d03` | `056fec4fd6544ab6e3f4b7b857973d91b669cd4ac81a159cb176f8b42d31a212` |
| organization | `d61e3ee399dce05ebc63be53bd451d75c7dd569d5d66dc5f4007a522becf5c59` | `12d90f95f498747d8ecb735e2ab1d31662871b4e99af172e6bc77b976d8670bd` |
| appointment | `68bd683d4f31e65f73bd3b9e6c3776be97585beabb10c187e00505dbc8158594` | `b209191c1a06f46ee67d26291952c7ad6e8ecafaa092f1166a33e56e72a564e2` |
| queuing | `07955c3f1a0162358a8a60a824cae156bb5f4e98e4e428a0cfc8e49a3bceee12` | `6b5fcf12411020f6ed91924856c2cff0cef8ccb3bec620c58f6af8620390ef92` |
| scheduling | `4d8519f115459cd29c832d51b7ae91df0441f7c6a003cbb486e59487337e71b0` | `bbaf379ae974bb069af5a5e4431744efb3c6ca09847e558645629878f9325cee` |
| frontend | `c72b2a679d57de5b0f07ae3d5d563a0d37ef4fa7c631060381afb488d5d45aa7` | `c62e1138375383284f01bf47f271b066ef615aaa825c173606375104600b4785` |
| db | `aa6cb33cf4c19c765cefcf48d96176258800870a9a1e930ad126200f9d825139` | **unchanged** |
| doctor / patient / audit | `dc1f2a17…`, `31c231ce…`, `86ceab11…` | **unchanged** |

No migration, no seed, no reset, no volume operation, no `.env` change.

### 7.4 Deployment order, as required

1. code deployed and healthy (10/10, readiness probe green, `appointments/list` 401 = route
   live, frontend 200);
2. **new-code pre-check, read-only** — catalogue 6 rows, `?status=active` 6 rows,
   `?status=retired` **422**, permitted set 6 rows with the target still offered (it was
   still active) → the guard rails were present *before* the branch was retired;
3. the branch was then inactivated (§8);
4. verification (§9).

---

## 8. The one business-data change

Performed by an authenticated `org_admin` of `demo-org-001` through
`PATCH /api/v1/branches/907face5-2ae0-4e26-9830-81773292ecfb` with the body
`{"status": "inactive"}` — the supported, permissioned (`branch.manage`), tenant-checked,
audited operation. No SQL, no bypass.

The script refused to proceed unless the row was the expected organisation, the expected
code and still `active`; all three held. Result: **HTTP 200**, and the read-back shows
`status = inactive` with `id`, `organization_id`, `name`, `code`, `address` and `phone`
unchanged — all six identity checks passed.

The audit row it produced (`branch.updated`, `org_admin`, `organization` service):

```
before: {"name": "Uttara Branch", "address": "Sec 17, Uttara, Dhaka",
         "phone": "+880-2-5551235", "status": "active"}
after : {"name": "Uttara Branch", "address": "Sec 17, Uttara, Dhaka",
         "phone": "+880-2-5551235", "status": "inactive"}
```

**Exactly the intended transition, and nothing else.** One row, truthful on both sides.

---

## 9. Verification — what was actually run, and what it returned

### 9.1 Services and schema

| Check | Result |
|---|---|
| `docker compose -p amsdp ps` | **10/10 `running (healthy)`** |
| Restart counts | **all ten `0`** — including the six just recreated |
| Untouched by uptime | `db` up 3 days; `audit`, `patient`, `doctor` up 2 days |
| `alembic_version` | **`d1a4c7e92b38`** — unchanged, no revision applied |

### 9.2 The API, against the live stack (`dpick1_verify.py`, read-only)

**14 checks, 0 failed.** The ones that carry the work package:

| Check | Observed |
|---|---|
| the retired branch is still readable (not deleted) | `HTTP 200` |
| its status is inactive | `inactive` |
| its organisation is unchanged | `demo-org-001` |
| its identity is unchanged | `BR_UPH-003 / Uttara Branch` |
| the administrative catalogue still lists it | `HTTP 200, 6 rows` |
| the operating catalogue excludes it | `HTTP 200, 5 rows` |
| the operating catalogue still offers the legitimate Uttara branch | `True` |
| an unknown status filter is refused, not ignored | `HTTP 422` |
| the permitted set no longer offers the retired branch | `HTTP 200, 5 rows` |
| the permitted set still offers the legitimate Uttara branch | `True` |
| selecting the retired branch is refused with the non-disclosing 404 | `HTTP 404 {"detail": "not found"}` |
| the legitimate Uttara branch is still active | `HTTP 200 status=active` |
| another branch still serves its facility read | `HTTP 200` |

Two of those checks are deliberately *negative* — a `422` and a `404` — and both left
exactly one recorded denial each (see §9.4). Refusing quietly is not a pass.

### 9.3 The browser, in Chromium on the host

`dpick1_ui.py`, five groups, **14 passed, 0 failed**, screenshots in `/tmp/dpick1_shots/`
(`01_dashboard.png`, `02_scheduling.png`, `03_retired_notice.png`,
`04_head_office_empty.png`). The run was **repeated to capture its output** to
`/tmp/dpick1_ui_rerun.log` rather than rely on a lost console, and returned the same
`14 passed, 0 failed`.

| Group | Result |
|---|---|
| 1. header branch picker | retired branch **not offered** (5 options); the legitimate Uttara branch still offered (`Uttara ×1`) |
| 2. scheduling branch selector | selector renders; retired branch **not offered** (5 options); legitimate offered (`demo-br-001`, `demo-br-hq`, `demo-br-003`, `demo-br-004`, `demo-br-002`); **only one "Uttara Branch"** labelled in the selector |
| 3. a session whose branch was retired | the explicit-selection notice is shown; it says the branch is *no longer active* and asks for an active operating branch; **no** competing "no branch" notice; **the session was not switched and no token re-issued** |
| 4. the notice clears | no notice once the saved branch is gone |
| 5. D-PICK-3 empty state | Head Office still reads as an empty branch, and is **not** reported as a load failure |

Group 3 is the one that matters. The retired branch is not silently swapped for another:
the header stops claiming a branch the token does not hold, and the user is asked to
choose — which is the only honest behaviour available when a session outlives its branch.

### 9.4 The database, before against after

Both draws used the **same** read-only SQL, written to `counts_before.txt` and
`counts_after.txt` and kept as the raw evidence.

| Metric | Before | After |
|---|---:|---:|
| `branches` total | 268 | 268 |
| `branches` active | 268 | **267** |
| `branches` inactive | 0 | **1** |
| `organizations` | 421 | 421 |
| `staff_users` | 1,748 | 1,748 |
| `staff_doctor_assignments` | 291 | 291 |
| `doctors` | 605 | 605 |
| `doctor_branches` | 15 | 15 |
| `patients` | 2,994 | 2,994 |
| `schedules` | 17 | 17 |
| `schedule_sessions` | 44 | 44 |
| `appointments` | 2,388 | 2,388 |
| `queue_entries` | 53 | 53 |
| `facility_rooms` | 146 | 146 |
| `facility_floors` / `facility_departments` | 159 / 123 | 159 / 123 |
| retired branch's `appointments` / `doctor_branches` / `schedules` / `schedule_sessions` / `facility_rooms` / `staff_users` | 0 / 0 / 0 / 0 / 0 / 0 | **identical** |
| audit rows with `branch_id` = retired branch | 6 | **7** |
| audit rows whose whole row text mentions it (same predicate both times) | 7 | **8** |

**The only change in the entire database is the one intended field, plus the one audit
row that records it.** Every reference count is unchanged, both for the retired branch
(0 → 0) and for the legitimate one.

### 9.5 Every audit row since the change, accounted for

`audit_events` moved **21,093 → 21,099** — six rows, not one. Rather than assert "no
unexpected writes" and stop there, all six were enumerated and each was attributed:

| # | Event | When | Cause |
|---|---|---|---|
| 1 | `branch.updated` (`organization`, `org_admin`) | 12:35:56Z | **the authorised change** (§8) |
| 2 | `request.denied` `GET /api/v1/orgs/demo-org-001/branches` → `422` | before the change | the read-only pre-check's deliberate bad filter (§7.4) |
| 3–4 | `request.denied` — `GET …/branches` → `422`, `POST /api/v1/staff/session/branch` → `404` | 12:37:42Z | verification probe, run 1 — its two deliberate negative checks |
| 5–6 | same two, same results | 12:54:17Z | verification probe, run 2 — same two negative checks |

Six out of six explained; **zero unexplained writes**. And rows 2–6 are not noise — they
are §3 ("denials are recorded, never silently swallowed") working on the real stack: the
refusals this work package introduced left a trail rather than vanishing.

**And the browser check wrote nothing at all.** After the re-run of §9.3 the ledger was
re-read: `audit_events` **21,099 → 21,099**, with **no row** at or after the re-run. A
signed-in browser session walked both pickers, the retired-session notice and the empty
branch, and left the database exactly as it found it — the reads this work package adds are
reads, not writes in disguise.


A note on the absolute total: `audit_events` is append-only and the demo is live, so the
ledger's running total drifts for reasons unrelated to any work package — `queuing` writes
`queue.announcement.requested` / `.completed` / `queue.recall` on its own cycle. That is
why the reconciliation above is by *enumeration of the window*, not by a grand total.

---

## 10. The legitimate Uttara branch was not touched

`demo-br-003` — `BR-UPH-003`, "Uttara Branch" — is the branch that actually carries the
work, and it was read at every stage, never written.

| Fact | Before | After |
|---|---|---|
| `status` | `active` | **`active`** |
| `doctor_branches` | 2 | 2 |
| `schedule_sessions` | 14 | 14 |
| `appointments` | 244 | 244 |
| offered to the picker, the scheduling selector and the permitted set | yes | **yes** (`Uttara ×1` in both pickers) |

The user-visible outcome of the whole package is exactly this table: two branches named
"Uttara Branch" before, one after — and the one that survives is the one with the data.

---

## 11. Deviations, and what is not proven

### 11.1 Deviations, all recorded rather than smoothed over

1. **The runbook lives in `docs/implementation/`, not `docs/deployment/`.** The task text
   pointed at the deployment folder; `.clinerules` §10 and the tree say otherwise, and the
   tree was followed. Amendment A-2 is in
   `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`.
2. **`doctor`, `patient` and `audit` were not rebuilt**, although `backend/common/` changed.
   `branch_scope.py` and `operating_branch.py` have no runtime importer in those three
   services, so rebuilding them would have restarted containers for no behavioural change.
   The residual is stated plainly: their images hold an **inert older copy** of
   `backend/common/` — harmless today, and any future use of `branch_scope` from those
   services requires a rebuild. `db` was never rebuilt or restarted.
3. **Four command outputs from the earlier session were lost.** The PATCH result, the
   before/after counts, `dpick1_verify.py` and the post-check were re-run in this session
   and captured to files. Every figure in §§8–9 comes from an observed run, not a
   remembered one, and two figures that had been *assumed* were **wrong** and were
   corrected against the database (the audit total is 21,099, not 21,095; the change
   landed at 12:35:56Z).
4. **A `.sh` written on Windows arrived CRLF-poisoned and mis-ran.** Rather than report a
   false failure, it was rewritten with LF endings, transferred and re-run; the malformed
   output is discarded and is not quoted as evidence anywhere. A `sed`-based conversion
   attempt also mangled a path (`shomonobie`), which is why the method is now "convert
   locally, then `scp`".
5. **The transfer used a git bundle**, because the Ubuntu host cannot authenticate to
   GitHub (`publickey`). `git bundle verify` refuses a bundle path under `/tmp` on this
   host, so the range was fetched from the bundle and the resulting commit then compared
   against the published SHA — the same guarantee by a different command.
6. **No CI ran.** Windows pushes to `origin`; the host has no key. The host-reported
   evidence in §9 is the release gate for this deployment, and it is recorded here.

### 11.2 What is *not* claimed

- **Not ACCEPTED.** Acceptance is the Product Owner's signature, not a green test count.
- **No rollback was needed or performed.** The documented rollback is application code or
  images only; a database restore is explicitly outside it (§15.4 F). The backup taken in
  §7.2 remains **unused and kept**.
- **Reactivation was exercised in tests, not on the live branch.** Reactivating
  `907face5-…` on the demo stack is a second business-data change and is **not authorised**
  by this record; §5's tests prove the capability exists.
- **The 73 pre-existing `backend/tests` failures remain.** They were not fixed, because
  fixing them is not this work package; they are recorded as pre-existing by the `76f3e95`
  comparison in §5.

### 11.3 Open items this closes, and what it leaves

| Item | State after this work |
|---|---|
| **D-PICK-1** — retire the duplicate Uttara branch | **CLOSED** (implemented, tested, published, deployed, verified) |
| **O-DPICK1-3** — the picker offers a branch the clinical services should not treat as available | **CLOSED** — the server filters, the clients ask for `?status=active`, and the permitted set excludes it |
| **O-DPICK1-4** — the picker shows the name only, not the code | **Still open.** The two rows that made it *dangerous* are down to one, so the ambiguity this case created is gone; showing `code` beside the name is still not implemented |
| **O-DPICK1-2** | Unchanged by this package |
| **P10 walkthrough, D-8, O-MP33-6, O-DRW03-1, Q-3, Q-5** | Untouched |

---

## 12. Governance and skill compliance (`.clinerules` §6)

**Documents read and applied** (§4 routing + §12, chosen from
`docs/governance/AMSDP_Docs_Index_V1.0.md`):

| Domain | Applied |
|---|---|
| Backend API / service | `saas-application-security.md` as adapted (Assessment §3); Business Rules Parts II–X |
| Auth, sessions, RBAC | `saas-auth-and-authorisation.md` as adapted; Business Rules §§7–8; `backend/common/permissions.py` |
| Multi-tenant isolation | `saas-multitenant-data.md` as adapted; Business Rules §§4–6; `backend/common/auth.py` scope checks |
| Frontend UI | `saas-frontend-ux.md` as adapted; `frontend/components/`, `frontend/lib/i18n.js` |
| Audit / integrity | `saas-observability.md` as adapted; `backend/common/audit.py`; Business Rules Part X |
| Deploy / infrastructure | `.clinerules` §15 and the runbook's Amendment A-2; §13 for every database act |
| Docs | `.clinerules` §§11–12; the Docs Index; the migration manifest (no move, so no entry) |

**Skills: none available, and none claimed.** The workspace has no installed skill package
(§5 — no `.clinerules/skills/`, `.claude/skills/`, repo `skills/`, and no Cline skill
configuration). Every domain row above therefore resolved to governance documents, as
`.clinerules` §4 requires. **No skill was used, simulated or cited.**

**Non-negotiables, each checked against this work** (§3):

| Rule | How it was honoured |
|---|---|
| never log or expose secrets | no credential, token or DSN is quoted anywhere here or in any log captured; the password is read from the host's gitignored `.env` at run time and never printed |
| the UI is never the safety boundary | the filter, the permitted set, the selection refusal and the write guard are all **server-side**; the frontend merely stops *offering* what the server will refuse |
| scope derives from the token | the subject branch and organisation are taken from the authenticated principal; the request body carries only `status` |
| cross-tenant fails closed with **404** | proven live: selecting the retired branch returns `404 {"detail": "not found"}`, and the cross-tenant tests get the same non-disclosing answer |
| `organization_id` is the only tenant key | no new column; the change touches one `status` field |
| audit is append-only and durable | nothing was deleted, truncated or rewritten; the module's two over-strict assertions were corrected *in the test*, not by relaxing the ledger |
| denials are recorded, never swallowed | proven live: each deliberate refusal left exactly one `request.denied` (§9.5) |
| forward-only idempotent migrations | **no schema change was made**, so no migration was needed; `alembic_version` is unchanged |
| never claim an unverified capability | §11 separates what was observed from what was assumed, and states that a skill was not used |

**Evidence standard** (§7): **IMPLEMENTED** — the code is reachable and deployed.
**TESTED** — named modules pass in this tree (§5), with the baseline comparison.
**VERIFIED** — independent artefacts: the deployed SHA read on the host, `14/14` live API
checks, `14/14` browser checks with four screenshots, `10/10` healthy services with zero
restarts, and before/after counts including a fully itemised audit delta.
**ACCEPTED** — **not claimed.**

---

## 13. Status, and where this was written

| Stage | State |
|---|---|
| IMPLEMENTED | **Yes** — §4 |
| TESTED | **Yes** — §5, on `amsdp_test`, with the `76f3e95` baseline comparison |
| PUBLISHED | **Yes** — §6, `1eeeed9` on `origin/hackathon-mvp` |
| DEPLOYED | **Yes** — §7, host at `1eeeed9`, six services rebuilt, `db` untouched |
| VERIFIED | **Yes** — §9, §10 |
| **ACCEPTED** | **No** — the Product Owner's decision, not mine |
| Retirement performed | **Yes** — one branch, `active → inactive`, one audit row |

**Where written.** This record is new and lives at
`docs/deployment/AMSDP_D_PICK_1_Branch_Retirement_Deployment_and_Verification_Record_V1.0.md`
— `docs/deployment/` per §11 (it is a deployment and verification record), alongside the
D-PICK-2/3/4 record it follows. The filename was checked for collision before writing;
**none existed**, so nothing was overwritten. Nothing was moved, renamed or deleted, so **no
migration-manifest entry is required** (§11). Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` as **Revision 144**, with the work package
recorded as **§98** of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.

**What this document does not do:** it changes no product behaviour, authorises no further
data change, and does not reactivate, delete or restore anything. The branch stays retired
until the Product Owner decides otherwise.







