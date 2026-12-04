# AMSDP — DR-WORK-03 Deployment and Live Verification Record (V1.0)

**Work package:** DR-WORK-03 — branch sessions, the branch picker, and the read-only all-branches overview.
**Code under deployment:** `4248d5e` (with its publication records `919d96d`, `ec3fc87`, `99d13ab`).
**Host:** Ubuntu PC `192.168.68.108`, repository of record `/home/shomonrobie/amsdp`.
**Date of execution:** 2026-12-03, 20:53–21:30 (+06).
**Authorisation:** the Product Owner's message of 2026-12-03 approving **D-W3-1 … D-W3-6**, quoted in §1.1.
**Predecessor documents:** `AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` (the scope executed here),
`AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md` (the procedure followed),
`AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`.

---

## 1. What was authorised, and what ran

### 1.1 The six decisions, as approved

| ID | Decision | As approved | Executed |
|---|---|---|---|
| **D-W3-1** | Deploy now, 20–30 minute window | **APPROVED** | Yes — 20:53 to ~21:30, inside the window |
| **D-W3-2** | Rebuild all nine application images; never rebuild/restart/recreate `db` | **APPROVED** | Yes — nine images, `db` untouched (§6) |
| **D-W3-3** | Fresh, verified database backup before deployment | **APPROVED** | Yes — verified with `gzip -t` and sha256 (§4) |
| **D-W3-4** | Both API and real-browser verification | **APPROVED** | Yes — §8 (API), §9 (browser) |
| **D-W3-5** | **Option A**: approved tests plus non-mutating live checks for unassigned/foreign/unknown refusals; **no** live SQL `UPDATE`/revert; record inactive/revoked assignment as not independently verified | **APPROVED** | Yes — §8.4; the inactive-assignment refusal is **NOT** verified live and is not claimed (§11) |
| **D-W3-6** | Run the PostgreSQL-backed dashboard/security/report batch against **`amsdp_test` only**, through the approved harness, verifying the database identity first | **APPROVED** | Yes — 115 passed, 1 failed; identity verified as `amsdp_test` (§10) |

Owner's further standing instructions, all honoured: repeat the final host checks and verify the five owner
artefacts and their hashes first; use the **verified bundle and fast-forward**, never `git pull`; preserve
`.env`, the database revision, all tenant data and the `db` container; **do not migrate, seed, reset or write**
to the application database; **arm the rollback tags before rebuilding**; stop and roll back on an unexpected
database change, owner-file collision, security regression or failed health check; keep IMPLEMENTED, TESTED,
DEPLOYED, VERIFIED and ACCEPTED distinct; nothing is ACCEPTED unless the owner accepts it.

### 1.2 What ran, in the documented order

Eleven gated steps, exactly the scope of the readiness assessment §12:

1. bundle created on Windows and verified; 2. `scp` to the host; 3. preserve + fetch + `merge --ff-only`;
4. confirm `HEAD`, tracked tree, artefacts; 5. backup, verified; 6. no-migration determination;
7. nine `pre-drwork03` rollback tags armed; 8. `_tools/amsdp_rebuild.sh --all`; 9. live API verification;
10. live browser verification; 11. this record.

### 1.3 Nothing outside that scope happened

No migration, no `downgrade`, no seed, no `--reset`, no `DROP`, no schema change. No `.env` edit. No `db`
rebuild, restart, recreate or tag. No `compose down`, no volume removal. No compose-file edit. No change to the
PostgreSQL exposure decision (PO-10). No audit row deleted or rewritten. No non-doctor multi-branch support
(Q-3), no branch-switch reason policy (O-DRW03-1), no travel/conflict rules (Q-5). No test against `amsdp`
itself. Nothing ACCEPTED.

---

## 2. Pre-flight: the state everything started from

Read-only, taken immediately before the bundle was applied (log `/tmp/drwork03_preflight_pre.log` on the host).

| Fact | Value |
|---|---|
| Host `HEAD` | `f8211e08c68ef3043b99697d3cff9459cb4d65d5` (4 commits behind `origin/hackathon-mvp`) |
| Tracked changes | **0** |
| Untracked files | **5** — the owner's artefacts |
| Containers | **10/10 healthy** |
| `db` container | created `2026-11-15T07:43:45Z`, started `2026-12-03T09:01:15Z`, **restarts 0**, image `sha256:aa6cb33c…` |
| `alembic_version` | `c9a2f4b8d1e7` |
| Row counts | orgs 421, branches 268, staff_users 1748, doctors 605, doctor_branches 15, patients 2994, appointments 2384, schedules 17, schedule_sessions 4, queue_entries 51, **audit_events 20,790** |
| Health probes | eight backends `/health` 200, appointment `/health/ready` 200, frontend `/` 200 |
| In-image markers | all seven zero or absent — the running images carried **none** of the DR-WORK-03 code |
| Multi-branch doctor | `demo-dr-006` (Dr. Mizanur Rahman), two **active** assignments: `demo-br-001` (primary), `demo-br-002` |

### 2.1 The five owner artefacts, verified before and after the merge

Byte-identical to the DR-WORK-01 record's values (SHA-256), and unchanged by the merge:

| Artefact | SHA-256 |
|---|---|
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | `86303a93…4850779` |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `dad15787…1a4950` |
| `docs/qwaiting/qmatic_onboarding` | `e6366d3b…01272` |
| `docs/qwaiting/qwaiting-dashboard-1.png` | `6d2cf762…b086` |
| `docs/qwaiting/qwaiting-dashboard-2.png` | `49ff666b…3cda2` |

`diff -u` of the before/after hash lists printed nothing: **IDENTICAL: all 5 untracked artefacts unchanged**.
The merge's 19 incoming paths were compared against the artefacts with `comm -12`: **no collision**.

---

## 3. Bundle, fetch, fast-forward (never `git pull`)

| Step | Command | Result |
|---|---|---|
| Bundle | `git bundle create E:\Temp\drwork03.bundle f8211e0..hackathon-mvp` | **94,691 bytes** |
| Verify | `git bundle verify` | "The bundle requires this ref: `f8211e08…`", sha1 — **complete and valid** |
| Transport | `scp` to `/tmp/drwork03.bundle` on the host | 94,691 bytes, matching |
| Fetch | `git fetch /tmp/drwork03.bundle hackathon-mvp` | `FETCH_HEAD=99d13abd6346c25849aa70629c2c80f5b413974c`, asserted equal before merging |
| Merge | `git merge --ff-only FETCH_HEAD` | `Updating f8211e0..99d13ab   Fast-forward` — **19 files, +3,850 / −41** |

The deployed tip is `99d13ab`, not the `919d96d` named in the readiness assessment: two **documentation-only**
commits (`ec3fc87` the assessment, `99d13ab` its publication record) landed between the assessment and the
deployment. No product file differs between the two (`git diff --name-only 919d96d..99d13ab` lists `docs/` paths
only). The deployment therefore ships the same code the assessment examined.

**After the merge:** `HEAD=99d13ab…`, tracked changes **0**, untracked **5** (hashes unchanged), and
`git status -sb` reports `## hackathon-mvp...origin/hackathon-mvp [ahead 95]` — the stale remote-tracking ref
the assessment recorded as **B-2**. It was **recorded, not "fixed"**: the host cannot fetch, so its
`origin/hackathon-mvp` ref is old, and rewriting refs is not authorised.

---

## 4. Backup and rollback tags

### 4.1 The backup (D-W3-3)

`_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` — unmodified, using the `pg_dump` **inside** the
`postgres:16` container so dumper and server versions match.

| Fact | Value |
|---|---|
| File | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-205530.sql.gz` |
| Size | **1,785,942 bytes** compressed / **9,803,613 bytes** uncompressed |
| Integrity | `gzip -t: OK` |
| SHA-256 | `9b1b0c22d69b2d5733dff4e81bc211d48c067635a853ee175a50031ce98573fb` |
| Contents | **34 `CREATE TABLE`** statements; row spot-check `organizations=421`, `patients=2994` — the pre-deployment figures |

### 4.2 The rollback tags, armed **before** the build

| Service | `:pre-drwork03` (and the running `:latest` at that moment) |
|---|---|
| appointment | `53d46250e4b3` |
| audit | `ad08ba2ca60b` |
| doctor | `e4074b555d9c` |
| frontend | `3bb90d110a6c` |
| identity | `f9dbe979c859` |
| organization | `e61e2104ca47` |
| patient | `55978321898c` |
| queuing | `a0f6e333a8fa` |
| scheduling | `c0bd04f8bb16` |

Each tag was compared with both `:latest` and the running container's image id: **nine of nine matched**. `db`
was not tagged, as instructed. **These tags were not used** (§12) and are still in place.

---

## 5. The no-migration determination — and one step that could not run

The determination stands on four independent facts:

1. The live revision is `c9a2f4b8d1e7`; the repository's newest migration script is
   `alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py` (22 scripts in total); the dedicated
   test database is also at `c9a2f4b8d1e7`.
2. The incoming range `f8211e0..99d13ab` touches **zero** paths under `backend/alembic/`.
3. The revision was **unchanged** after the rebuild (`c9a2f4b8d1e7`).
4. The rebuilt containers' last 400 log lines contain **0** matches for migration or seed activity.

**Deviation, recorded rather than hidden.** Step 6 of the readiness assessment requires
`alembic upgrade head` to be run and to print nothing. **It was not run, because no Alembic runtime exists on
this host or in these images**: there is no `.venv/bin/alembic` on the host, `python3 -m alembic` fails
(`No module named alembic.__main__`; `import alembic` resolves to the repository's `backend/alembic/`
directory), and the images contain no `alembic` module at all (`ModuleNotFoundError` inside `identity`). The
containers therefore **cannot** migrate themselves. Steps 1–4 above are the equivalent-or-stronger evidence,
and point 4 in particular could not have been obtained from a no-op `upgrade head`.

---

## 6. The rebuild: nine images, `db` untouched (D-W3-2)

`_tools/amsdp_rebuild.sh --all` (not `--check`, which is blind to merged commits — the assessment's **B-3**),
launched detached so the SSH session could not truncate it. It builds the eight backends + frontend,
`up -d --no-deps` them, waits for `/health/ready`, and runs its own verify pass.

| Service | image id before | image id after |
|---|---|---|
| appointment | `53d46250e4b3` | `5b5d472570eb` |
| audit | `ad08ba2ca60b` | `86ceab11689b` |
| doctor | `e4074b555d9c` | `dc1f2a173117` |
| frontend | `3bb90d110a6c` | `4338b9355c4b` |
| identity | `f9dbe979c859` | `e76ffbeb1f58` |
| organization | `e61e2104ca47` | `a918af74069e` |
| patient | `55978321898c` | `31c231ced222` |
| queuing | `a0f6e333a8fa` | `07955c3f1a01` |
| scheduling | `c0bd04f8bb16` | `4585955d1d01` |

Rebuild's own verify output: every service `running/healthy`, readiness "every service is ready",
`appointments/list without a token: HTTP 401 (route deployed, auth enforced)`, `/appointments: HTTP 200`.

**`db` was not rebuilt, restarted or recreated:** created `2026-11-15T07:43:45Z`, started
`2026-12-03T09:01:15Z`, **restarts 0**, image `sha256:aa6cb33c…` — identical to the pre-flight values, after
the deployment as before it. All nine rebuilt containers have **`RestartCount` 0** (no crash loop), and the
stack is **10/10 healthy** afterwards.

---

## 7. Deployed-code proof: the markers, and one marker that was wrong

Read from **inside** the running images (`/tmp/drwork03_markers.log`).

| # | Marker | Before | After | Verdict |
|---|---|---|---|---|
| 1 | `organization` `/app/common/branch_scope.py` | absent | **present** | flipped |
| 2 | `organization` `permitted_branches` in `/app/main.py` | 0 | **3** | flipped |
| 3 | `identity` `session/branch` in `/app/main.py` | 0 | **1** | flipped |
| 4 | `identity` `_reject_unpermitted_doctor_branch` in `/app/common/auth.py` | 0 | **3** | flipped |
| 5 | `appointment` literal `worklist/branches` in `/app/worklist.py` | 0 | **0** | **defective marker, §7.1** |
| 5c | `appointment` `router.get("/branches")` (**corrected**) | — | **1** | present |
| 6 | `appointment` `permitted_branches` in `/app/worklist.py` | 0 | **3** | flipped |
| 7 | `frontend` files naming `branch-overview` in `/app/.next` | 0 | **14** | flipped |
| + | `frontend` files naming `branch-picker` in `/app/.next` | — | **4** | the picker is in the bundle |
| + | `identity` `BranchSwitchResponse` in `/app/main.py` | — | **3** | the switch contract is in the image |

### 7.1 Finding — the assessment's marker 5 could never have flipped

Marker 5 greps the literal `worklist/branches` inside `appointment/worklist.py`. That literal **does not appear
in that file in any version**: the router is declared once as `APIRouter(prefix="/api/v1/worklist")` and the
route is `@router.get("/branches")`. The string exists only in the URL, never in the source. Marker 5 reads
**0 before and after** — it measured nothing.

This is a defect in the **readiness assessment's §6 marker table**, not in the deployment. It was caught
because the expected flip did not happen and was investigated instead of being assumed. The endpoint's presence
is proven three other ways: marker 6 (`permitted_branches` = 3 in the same file), the corrected marker 5c
(`router.get("/branches")` = 1), and a live `200` from `GET /api/v1/worklist/branches` with a real token (§8.6).

**No rollback trigger:** six of seven markers flipped, the seventh provably measures nothing, and the endpoint
it was meant to prove answered correctly live.

---

## 8. Live API verification — 61 assertions, 61 passed

Harness: `var/drwork03/api.py` with `var/drwork03/api.sh`, living in the **gitignored** `var/drwork03/`
workspace directory exactly as DR-WORK-01's harness lives in `var/drwork01/` (`/var/` is in `.gitignore`, so
these files are **not published** — the method and the paths are recorded here so the run can be repeated).
Every expected figure is read from the deployed database at run time; nothing is hard-coded. Requests are GETs
plus the sign-in POST and the branch-switch POST this package exists to verify.

### 8.1 What it discovered (not assumed)

| Fact | Value |
|---|---|
| Multi-branch doctor | `dr_mizanur` → `demo-dr-006`, two active assignments |
| Branch A (primary) | `demo-br-001` "Main Branch" — pending **10**, today 0 |
| Branch B | `demo-br-002` "Dhanmondi Branch" — pending **3**, today 0 |
| Branches in the organization | **6** |
| An unassigned active branch | `907face5-2ae0-4e26-9830-81773292ecfb` (the duplicate Uttara row, R-2) |
| A foreign-organization branch | `0694a610-…` |

### 8.2 The permitted set (A1–A10)

`GET /api/v1/me/branches` returned exactly the doctor's two assignments (each `source=doctor_branch`, the
primary flagged `is_primary`), exactly one branch for the single-branch doctor and for the receptionist
(**Q-3** still deferred), and all **six** organization branches for `org_admin` (`source=organization`). No
branch of another organization appeared in any set.

### 8.3 The switch and its audit trail (B1–B8)

A switch to `demo-br-002` returned `200` with a **new** token whose `branch` claim is `demo-br-002` while
`sub`/`org`/`role` were preserved; the response carried `active_branch_id` and the permitted set; and
`session.branch.switched` rose by exactly **1**, with an audit row naming `demo-br-001 → demo-br-002` for the
correct actor. Re-selecting the branch already active returned `200` and wrote **no** duplicate audit row.

### 8.4 The reads, per session (C1–C15)

| Assertion | Branch A token | Branch B token | SQL |
|---|---|---|---|
| `/worklist/upcoming` total | **10** | **3** | 10 / 3 |
| `by_branch` groups | only `demo-br-001` | only `demo-br-002` | — |
| `/worklist/day` `day_total` / `scoped_branch_id` | 0 / `demo-br-001` | 0 / `demo-br-002` | 0 / 0 |
| `/dashboard/today` total / `scoped_branch_id` | 0 / `demo-br-001` | 0 / `demo-br-002` | 0 / 0 |
| `/api/v1/queue` rows | only branch A entries | only branch B entries | matched |

The **10 vs 3** figures are the branch-scoping proof: the same doctor, the same endpoint, one branch per
session, exactly the SQL answer each time. The **old token asking for the other branch** (`?branch_id=`) is a
**404** in both directions — a permitted branch is not the branch a session holds (R-6's deliberate misuse of
the token). Queue reads never merge: each session sees its own branch's entries only. Cross-cutting
regressions: a foreign `branch_id` is a 404 on the queue (DR-SCOPE-02), another doctor's day is a 404
(DR-SCOPE-01's assignment scope) while `org_admin` may filter by that same doctor (`200`), and a patient known
in branch A yields **no** branch-A row when read from a branch-B session.

### 8.5 The refusal matrix (D1–D9)

| Attempted target | Expected | Observed |
|---|---|---|
| A real, active branch he is not assigned to | 404 | **404** |
| The duplicate Uttara branch row (`907face5-…`) | 404 | **404** |
| A branch of another organization | 404 | **404** |
| A UUID that does not exist | 404 | **404** |
| Blank `""` | 422 | **422** |
| Receptionist asking for a second branch | 404 | **404**, and **no token issued** |

The four refusal bodies were **byte-identical** (`distinct bodies: 1 of 4`): the shape of the answer discloses
nothing. Every refusal was **recorded** — `request.denied` rose by six in that section alone.

### 8.6 The overview (E1–E9)

`GET /api/v1/worklist/branches` returned `read_only: true`, `actionable: false`, `count: 2`, one row per
permitted branch, exactly one marked active (the session's), and each branch's 7/30/90 pending windows equal to
SQL — **10/10/10** for Main Branch and **3/3/3** for Dhanmondi. The `totals` block equals the **sum of the
figures** (today 0, waiting 0, pending **13**), each branch keeps its **own** `queue` object, and the payload
contained **no** `patient_id`, `patient_name` or `mobile`. For `org_admin` it returned all **6** rows,
including the duplicate Uttara branch (**R-2**, disclosed, not cleaned).

### 8.7 The DR-WORK-01 and DR-SCOPE regressions (F1–F5, G1–G4)

The doctor's six dashboard tiles reproduced their SQL figures exactly (scheduled 0, confirmed 0, checked-in 1,
completed 1, cancelled 1, no-show 1, **total 6**); the day list opened with the same 6 rows; the 7/30/90 windows
read **24/28/28** = SQL; the queue breakdown read waiting 1 / called 1 / in consultation 1 = SQL; and
`org_admin`'s organization-wide day total read **30** = SQL. Foreign branch → **404** (not 403), foreign
patient → **404**, foreign `branch_id` on the day list → **404**, unauthenticated read → **401**.

### 8.8 The four harness defects this run found in *itself*

The first execution reported 55 passed / 5 failed. All five were defects in the harness, not the product, and
each was diagnosed before it was changed:

| Check | Why it failed | Correction |
|---|---|---|
| B7 | queried `audit_events.created_at`; the column is **`timestamp`** | query fixed |
| C11, C12, C13 | called `/api/v1/queue` without its **required** `doctor_id` and `date` parameters (a correct 422) | parameters supplied |
| C14 | expected `200` for another doctor's day; the product answers the **non-disclosing 404** by design (`apply_doctor_scope`) | expectation corrected to 404, plus C14b proving `org_admin` gets `200` |

The re-run reported **61 passed, 0 failed**. Both runs are described here rather than only the clean one:
the first run is why the second can be believed.

---

## 9. Live browser verification — 48 assertions, 48 passed

Real Chromium via Playwright **on the host**, against `http://127.0.0.1:3100` — the same technique DR-WORK-01
used. Harness: `var/drwork03/ui.py` / `var/drwork03/ui.sh`; eight full-page screenshots in
`/tmp/drwork03_shots/`. The run reads pages and changes exactly one thing: the branch picker, which is the act
this work package exists to verify.

| Group | What it proved |
|---|---|
| **U1** | A single-branch doctor is offered **no picker**; the one branch is *named* (`branch-single`); no overview link. DR-WORK-01's screen is intact: tiles Booked 0 / Checked-in 1 / Completed 1 / Cancelled 1 / No-show 1, "Showing: 2026-12-03", the Checked-in tile opens a list of **1 row of 6**, and the 7/30/90 panel reads **24/28/28** |
| **U2** | The receptionist is offered **no picker** either, and her branch is named — Q-3 is not smuggled in through the UI |
| **U3** | `dr_mizanur` gets the picker with exactly **his two branch names**, starting on his primary (Main Branch), plus the overview link; his figures before switching are branch A's (10/10/10) |
| **U4** | Choosing **Dhanmondi Branch** switches the *session*: the picker shows it, the header names it, `amsdp_branch` is saved, the figures become branch B's (**3/3/3**), branch A's 7-day figure is gone, and **no error** is shown |
| **U5** | `/branch-overview` renders the read-only note and a table of **2 rows**: Main Branch `0,0,0,0,10,10,10`, Dhanmondi Branch `(current) 0,0,0,0,3,3,3`, totals row **13**. The page contains **0 buttons** and **0 forms** — it cannot write |
| **U6** | A stale saved branch (`demo-br-002`) planted in `sessionStorage` is **cleared by a new login**, and the context is re-established from the branch the fresh token holds (`demo-br-001`); the single-branch doctor still gets no picker |
| **U7** | `org_admin` is offered all **6** branches and the overview lists **6** rows including the duplicate Uttara row (R-2), with the totals row summing to the organization's day (**30**) |

### 9.1 The one assertion that was wrong first — and what it taught

The first browser run reported 45 passed / 1 failed: *"the new session carries no saved branch"* — after
re-login, `amsdp_branch` was `demo-br-001`, not empty. The **product is right and the assertion was wrong**:
`pages/index.js` does clear the stale value at login, and the shell then re-establishes a context from the
branch the fresh token holds (the comment in `pages/index.js` says exactly that). The assertion was rewritten to
state the designed rule — the stale value is gone **and** the saved context equals the token's branch — and the
re-run passed.

### 9.2 A behaviour stated plainly, which is *not* a DR-WORK-03 change

`org_admin`'s browser dashboard reads **0** for every tile while the organization holds **30** appointments
today. The cause is measured, not guessed: the header keeps a branch context (`demo-br-hq`, which holds 0
appointments today) and the dashboard page sends that `branch_id`; the organization-wide 30 is what the API
returns without a branch filter and what the overview's totals row shows.

This is **pre-existing** behaviour, not a DR-WORK-03 regression: the previous `AppShell` also wrote a branch
context (`setActiveBranch(first)` from `/me/branches`), so a browser dashboard was already branch-scoped for an
organization-wide role. DR-WORK-03 changes *which* branch is chosen — the staff record's branch rather than the
first alphabetically — which is more predictable, not narrower in a new way. Recorded as **O-DRW03-2** for a
Product Owner decision on whether an organization-wide role should carry a branch context at all. The DR-WORK-01
browser record contains **no** org_admin assertion, so no earlier expectation is being contradicted here.

---

## 10. The PostgreSQL-backed batch on `amsdp_test` (D-W3-6) — 115 passed, 1 failed

Run from the Windows workstation through the approved instrument `_tools/amsdp_test_db_env.ps1`, after the
database identity was **proven before the first test**:

```
connected database = amsdp_test; alembic revision = c9a2f4b8d1e7
```

The name contract (`amsdp*_test`), the three safety keys and the in-connection check all held; `amsdp` and
`amsdp_demo` were unreachable by construction. Modules run: `test_dashboard.py`, `test_security.py`,
`test_report_export_api.py`, `test_wave3_qr_workflow.py`, `test_wave3_queue_lifecycle.py`.

**Result: `1 failed, 115 passed in 81.25 s`.**

### 10.1 The failure, diagnosed — a stale test, not a product defect

`tests/test_dashboard.py::TestDashboardToday::test_waiting_and_in_queue_are_different_populations`:
`assert body["queue"]["completed"] == 0` → **`assert 1 == 0`**.

Four facts establish the cause:

1. `status_counts` (`common/queue_view.py`) and this assertion were both introduced by **`28af6ad`** (DR-SCOPE-02).
   `status_counts` deliberately counts **every** status, `completed` included, and the dashboard documents the
   field as *"queue.completed — consultations finished today"*.
2. A **sibling test written with that same change asserts the opposite and passes**:
   `test_doctor_schedule_and_queue_scope.py` asserts `dash["queue"]["completed"] == 1` and
   `active + completed == 3`. The suite therefore contradicts itself.
3. The capability report that recorded **116 passed, 0 failed** for this exact batch was committed
   **2026-12-02 10:04** — *before* `28af6ad`. The dashboard module was not re-executed afterwards, and the
   DR-SCOPE-02 deployment record claims no run of it. `test_dashboard.py` is one of the PostgreSQL-only modules,
   so every SQLite run skipped it silently.
4. **DR-WORK-03 is not implicated.** Its backend diff touches `appointment/worklist.py`, `common/auth.py`,
   `common/branch_scope.py`, `identity/main.py`, `identity/models.py`, `organization/main.py` and a new test
   module — **not** `dashboard.py`, not `queue_view.py`, not this test file.

Live confirmation that the product behaves as DR-SCOPE-02 documented: for `demo-dr-002` / `demo-br-001` today,
`API queue.completed = 1` and `SQL completed = 1` — equal. The **test's expectation** is stale, not the code.

Recorded as **D-W3-F1**. It was **not** repaired here: editing an assertion so that a run turns green, without a
decision, is exactly what the evidence standard forbids. The fix is one line in the test (expect the number of
completed entries, as its sibling test does) and needs the Product Owner's approval as its own work package.

---

## 11. What changed in the database: 32 audit rows, nothing else

| Table | Before | After | Change |
|---|---|---|---|
| `organizations` | 421 | 421 | **0** |
| `branches` | 268 | 268 | **0** |
| `staff_users` | 1748 | 1748 | **0** |
| `doctors` | 605 | 605 | **0** |
| `doctor_branches` | 15 | 15 | **0** |
| `patients` | 2994 | 2994 | **0** |
| `appointments` | 2384 | 2384 | **0** |
| `schedules` | 17 | 17 | **0** |
| `schedule_sessions` | 4 | 4 | **0** |
| `queue_entries` | 51 | 51 | **0** |
| `audit_events` | 20,790 | 20,822 | **+32** |

The 32 appended rows, itemised by action (query: `timestamp >= 2026-12-03 14:50Z`):

| Action | Rows | What wrote them |
|---|---|---|
| `session.branch.switched` | **4** | the four successful switches: API run 1, API run 2, browser run 1, browser run 2 — each `demo-br-001 → demo-br-002`, same actor |
| `request.denied` | **28** | the refusals this verification deliberately provoked |

The 28 denials by target: **12** `POST /api/v1/staff/session/branch` (the refusal matrix, twice over, plus one
422 per run), **8** `GET /api/v1/worklist/day` (the foreign/other-branch requests), **4** `GET /api/v1/queue`
(the DR-SCOPE-02 foreign-branch refusal, plus the two 422s of the harness's first run), **2**
`GET /api/v1/dashboard/today`, **2** `GET /api/v1/worklist/patients/{redacted}/appointments`. Nothing was
deleted, rewritten or tidied; the trail is append-only and the deletion of any row would have been visible as a
smaller count, not a larger one.

**No audit row was written by a page view, and no business row was written at all** — the deployment and its
verification changed *only* the audit trail, exactly as the readiness assessment declared (R-5).

---

## 12. Rollback: armed, and not used

No rollback trigger occurred. Every condition the owner set was checked:

| Trigger | Observed | Action |
|---|---|---|
| Unexpected database change | none — revision unchanged, ten of eleven tables unchanged | none needed |
| Owner-file collision | none — five artefacts byte-identical before and after the merge | none needed |
| Security regression | none found — foreign/cross-branch/cross-org reads all 404, tokens re-validated, denials recorded | none needed |
| Failed health check | none — readiness passed, 10/10 healthy, all restart counts 0 | none needed |

The nine `pre-drwork03` tags remain armed at the pre-deployment image ids (§4.2). The documented rollback
(`docker tag …:pre-drwork03 …:latest` + `up -d --no-deps` for the nine paired services, frontend and backends
together — R-1) would restore the previous images without touching the database, and is still available.

---

## 13. Status — the five words kept distinct

| Term | Applies to | Evidence |
|---|---|---|
| **IMPLEMENTED** | the DR-WORK-03 code | `4248d5e`, 19 incoming paths, no migration |
| **TESTED** | the 28 backend and 23 frontend tests shipped with it; 61 live API assertions; 48 live browser assertions; 115 of 116 PostgreSQL-backed tests | §8, §9, §10 |
| **DEPLOYED** | yes — `99d13ab` on the host, nine new image ids, 10/10 healthy, markers flipped | §3, §6, §7 |
| **VERIFIED** | branch switching, token replacement, branch-specific queue isolation, the all-branches overview, the refusals, the 10 vs 3 figures, and the DR-WORK-01 / DR-SCOPE-01 / DR-SCOPE-02 regressions — each by a second artefact (SQL, a rendered page, or a screenshot) | §8, §9 |
| **ACCEPTED** | **nothing** | acceptance is the Product Owner's act and no one else's |

### 13.1 Explicitly **not** verified, and not claimed

* An **inactive or revoked** doctor assignment being refused. Every demo assignment is `active`; proving it
  live needs an `UPDATE` + revert on `amsdp`, which **D-W3-5 option A** excluded. It stays **TESTED** (SQLite)
  and is **not** verified live.
* **Nothing** about production scale, concurrency or load — one doctor, one organization, one host.
* **Nothing** about non-doctor multi-branch work: **Q-3** remains deferred and the receptionist's set is one
  branch, live.
* **Nothing** about the branch-switch *reason* policy (**O-DRW03-1**) or travel/cross-branch conflicts (**Q-5**).
* The duplicate Uttara branch (R-2) remains in the demo tenant: **disclosed, not cleaned** — that is a database
  write nobody has approved.
* The live data is thin for the multi-branch doctor: **no appointments today in either branch** (the "today"
  assertions are equality-with-zero) and **no schedule sessions at all**. The branch-scoping proof is the
  **10 vs 3** pending figure and the overview's per-branch windows, not a busy board.
* `test_dashboard.py`'s stale assertion (**D-W3-F1**) is **unfixed** — reported, not repaired.

---

## 14. Governance and skill compliance (`.clinerules` §6)

**Domains routed (§4):** Docker/deployment/infrastructure; database schema and migrations; multi-tenant data
and branch isolation; authentication and authorisation; audit and data integrity; documentation reading,
placement and publication.

**Documents read and applied:** `.clinerules` (§2 routing, §3 non-negotiables, §4 table, §7 evidence standard,
§9 execution boundaries, §11 placement, §12 reading, §13 environment, §14 git authority); the Docs Index
(§12 step 3); the DR-WORK-03 decision brief §9 (the approval); the DR-WORK-03 readiness assessment (the
executed scope); the DR-WORK-01 and DR-SCOPE-02 deployment records (procedure and record shape);
`docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` (§10's
batch); `_tools/amsdp_rebuild.sh`, `_tools/pg_backup.sh`, `_tools/amsdp_test_db_env.ps1`, `docker-compose.yml`;
and the service contracts read in the tree (`backend/common/branch_scope.py`, `backend/appointment/worklist.py`,
`backend/appointment/appt_filters.py`, `backend/identity/main.py`, `backend/common/queue_view.py`,
`frontend/components/AppShell.js`, `frontend/pages/branch-overview.js`, `frontend/lib/branch/context.js`,
`frontend/pages/index.js`).

**Skills:** the §5 registry records **no installed skill packages**; re-checked — no `.clinerules/skills/`, no
`.claude/skills/`, no repository `skills/`. **No skill was used and none is claimed.**

| Non-negotiable (§3) | How this execution obeyed it |
|---|---|
| No secret exposed | The DB password and the JWT secret were never printed, written or quoted. Both harnesses read the demo password from the gitignored `.env` inside a wrapper and never echo it; the backup tool sources `.env` without printing it. No token appears in this record |
| The UI is never the boundary | The permitted set is computed server-side; the picker's options are the server's answer; a forged branch id is a 404 (§8.5) |
| Cross-tenant/cross-branch fails with **404** | Verified live in eight places, with byte-identical bodies (§8.5) |
| Tenant key stays `organization_id` | No schema change; no second tenant column introduced |
| Audit append-only; denials recorded | +32 rows, all itemised (§11); nothing deleted, rewritten or tidied |
| Forward-only, idempotent migrations | None run, none written; revision unchanged (§5) |
| Never claim an unverified capability | §13.1 lists what is *not* verified; D-W3-F1 is reported unfixed |
| Database safety (§13.5) | `amsdp` was **never** written: no migration, seed, reset or destructive suite. The only writes were the product's own audit rows. The PostgreSQL batch ran against `amsdp_test`, identity proven in-connection first |
| No destructive Git (§9, §14.2) | Bundle + `merge --ff-only` only; no `pull`, no reset, no checkout, no stash, no history rewrite |

**Deviations in this execution, all stated where they occurred:** `alembic upgrade head` could not be run
because no Alembic runtime exists on the host or in the images (§5); marker 5 of the assessment is defective
and was corrected rather than dropped (§7.1); the deployed tip is `99d13ab` rather than the assessment's
`919d96d`, with a documentation-only delta (§3); two harness/assertion defects and one stale product test were
found by the verification itself and are recorded rather than hidden (§8.8, §9.1, §10.1).

---

## 15. Open items this record adds or carries

| ID | Item | Owner |
|---|---|---|
| **D-W3-F1** | `test_dashboard.py::test_waiting_and_in_queue_are_different_populations` asserts the pre-DR-SCOPE-02 meaning of `queue.completed`; one-line fix, needs approval | Product Owner |
| **O-DRW03-2** | Whether an organization-wide role (`org_admin`) should carry a header branch context at all — its browser dashboard is branch-scoped today (pre-existing) | Product Owner |
| **D-W3-F2** | The readiness assessment's §6 marker 5 measured nothing; replaced in practice by marker 5c | Agent, recorded here |
| **D-W3-5 remainder** | Inactive/revoked assignment refusal is TESTED, not VERIFIED live | Product Owner, if a scoped write is ever approved |
| Carried | **O-DRW03-1** (branch-switch reason), **Q-3** (non-doctor multi-branch), **Q-5** (travel/conflict), the non-doctor stale-claim limitation, **P10**, **DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **R-2** (duplicate Uttara row), **PO-10** (PostgreSQL exposure) | as recorded elsewhere |

---

## 16. Where this is recorded

| Artefact | Location |
|---|---|
| This record | `docs/deployment/AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` |
| The scope executed | `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` |
| The approval | `docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` §9 |
| The ledger | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — §77 (the package), §78 (the readiness assessment), **§79** (this deployment) |
| Documentation index | `docs/governance/AMSDP_Docs_Index_V1.0.md` — a `deployment/` row for this record and **Revision 121** |
| The harnesses (workspace only — `/var/` is gitignored, so **not published**) | `var/drwork03/` — `preflight.sh`, `merge.sh`, `backup_and_tag.sh`, `markers.sh`, `api.py`, `api.sh`, `ui.py`, `ui.sh`, `final_snapshot.sh`, `audit_delta.sh`, `measure_orgadmin.sh`, `probe_completed.py` |
| Host-side logs (not committed) | `/tmp/drwork03_preflight_{pre,post}.log`, `drwork03_merge.log`, `drwork03_backup_tag.log`, `drwork03_markers.log`, `drwork03_api{,2}.log`, `drwork03_ui{,2}.log`, `drwork03_final.log`; screenshots in `/tmp/drwork03_shots/` |
| The backup | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-205530.sql.gz`, sha256 in §4.1 |

---

## 17. Amendment — 2026-12-04: O-DRW03-2 approved, D-W3-F1 and D-W3-F2 closed

The Product Owner approved **O-DRW03-2** and instructed that the two findings this record raised be
investigated and corrected, with the correct contract established before any assertion changed:

| Item (§15) | Status after 2026-12-04 | Where |
|---|---|---|
| **O-DRW03-2** — should an organization-wide role carry a header branch context at all? | **Decided and implemented.** The dashboard now opens organization-wide for `org_admin` (all branches of its own organization), the selector narrows on demand, the active scope is labelled on screen from the server's answer, and a *named* branch outside the organization is the non-disclosing 404. The header context itself is unchanged — it remains the branch a session works in. **Not deployed**: the host still runs `99d13ab`'s images | decision brief §10; `implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` |
| **D-W3-F1** — `test_dashboard.py` asserted the pre-DR-SCOPE-02 meaning of `queue.completed` | **Resolved.** The contract was established first (five sources, §2.1 of the new record), the assertion corrected to `== 1` — stricter, not weaker — and the same PostgreSQL batch that returned `1 failed, 115 passed` now returns **116 passed, 0 failed** on `amsdp_test` | ditto §2.1, §5.3 |
| **D-W3-F2** — the readiness assessment's marker 5 measured nothing | **Corrected in place**, with the marker kept beside its correction and its discriminating power proven against both trees (`f8211e0` 0 → `99d13ab` 1) | this repository, `deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` **§6.1** |

Everything else in §13–§16 stands unchanged: the deployment itself is still **IMPLEMENTED · TESTED ·
DEPLOYED · VERIFIED** for DR-WORK-03 as it was on 2026-12-03, the follow-up work package is **IMPLEMENTED
and TESTED only — not DEPLOYED, nothing VERIFIED, nothing ACCEPTED**, and **D-W3-5 remainder** (inactive /
revoked assignment refusal: TESTED, not verified live) and **R-2** (the duplicate Uttara branch row) remain
open exactly as recorded. No database was touched by this amendment's work package.








