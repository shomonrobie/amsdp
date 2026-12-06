# AMSDP — D-PICK-2/3/4, O-DPICK1-1 and O-DPICK1-1b: Ubuntu deployment and live verification record (V1.0)

**Date:** 2026-12-06
**Status:** deployed and verified on the Ubuntu development/demo host. **Nothing here is ACCEPTED** — acceptance
is the Product Owner's decision (`.clinerules` §7).
**Register entry:** §97 of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.
**Docs Index:** Revision 143 of `docs/governance/AMSDP_Docs_Index_V1.0.md`.

## 1. Authority and governing instructions

This is the **first routine deployment executed under the standing authority** granted by the Product Owner and
formalised in:

* `.clinerules` **§15** — Standing Ubuntu Development Deployment Authority (normative for what is permitted and
  what still needs separate approval);
* `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` **§14, Amendment A-2**
  (the procedure of record), read with **Amendment A-1** (§13 of that document) for the SSH route and the
  database access rules.

Both were read in full before any host contact. Where they differ, `.clinerules` §15 governs (§15.5).

**One path discrepancy, recorded rather than silently corrected.** The task brief cited the runbook at
`docs/deployment/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`. The file is at
`docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` (59,038 B) — the path
`.clinerules` §10, §15.5 and Amendment A-2 itself cite. The tree was treated as the authority and the
`docs/implementation/` copy was read; no document was moved, copied or renamed to match the brief.

## 2. Source of record

| Item | Value |
|---|---|
| Workstation | Windows PC, `E:\amsdp`, branch `hackathon-mvp` |
| `git status --porcelain` before deployment | **empty** — nothing uncommitted, nothing untested (§15.4 A) |
| Local `HEAD` | `55dd0cdaa1237d82d2c77e843a0bf4092438ca23` (`55dd0cd`) |
| `git ls-remote origin hackathon-mvp` | `55dd0cdaa1237d82d2c77e843a0bf4092438ca23` — **identical** |
| Work packages already published and tested | D-PICK-2/3/4 (`4cf7e11`), O-DPICK1-1 (`eb6a6de`), O-DPICK1-1b (`8671371`), plus their documentation commits |

Nothing was written, staged or committed on the workstation to perform this deployment.

## 3. Scope — what was deployed, and what was deliberately not

In scope, per the owner's task: D-PICK-2 (test-pollution safeguards), D-PICK-3 (bilingual empty state, API failure
distinguished from a genuine empty result), D-PICK-4 (approved branch context and default selection), O-DPICK1-1
(truthful `branch.updated` snapshots) and O-DPICK1-1b (truthful `organization.updated` snapshots).

**Out of scope and not performed:** D-PICK-1 (the stray Uttara branch retirement). Branch
`907face5-2ae0-4e26-9830-81773292ecfb` was **read only** and remains `active` — verified before and after
(§9, §14).

## 4. Host pre-deployment state (preserved, not tidied)

| Item | Value |
|---|---|
| Host | `shomonrobie@192.168.68.108` (`shomonrobie-H81M-DS2`), repository `/home/shomonrobie/amsdp` |
| Branch / `HEAD` | `hackathon-mvp` / `8384ef696b2097ee51acc79817c13b0c2a7ed2e5` (`8384ef6`) |
| Staged / stashed | none (`git stash list` empty) |
| Tracked working tree | clean — **no** modified or deleted tracked file |
| Untracked (owner material) | three paths, exactly as `§15.4 B` lists them, re-inspected rather than assumed |
| Compose project | `amsdp`, ten services, all `running (healthy)` before the change |
| Disk | `/dev/sda2` 938G total, **444G available** (51% used) |
| Backup destination | `/home/shomonrobie/amsdp-backups/` present (`drwxrwxr-x`, outside the Git tree) |

Owner material, hashed **before** the merge and re-hashed **after** it — all five digests identical:

| Path | Bytes | SHA-256 (before = after) |
|---|---:|---|
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | 245,460 | `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | 33,424 | `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` |
| `docs/qwaiting/qmatic_onboarding` | 354,367 | `e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272` |
| `docs/qwaiting/qwaiting-dashboard-1.png` | 157,158 | `6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086` |
| `docs/qwaiting/qwaiting-dashboard-2.png` | 217,720 | `49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2` |

## 5. Transport — the established bundle route, because the host cannot reach GitHub

`git fetch --prune origin` **failed on the host**: `git@github.com: Permission denied (publickey)`. That is the
condition `.clinerules` §15.4 B and the runbook anticipate, and it is *not* permission to overwrite the host. The
documented Windows → Ubuntu route was used (`docs/plan/…Register` §7x / DR-WORK precedent):

| Step | Result |
|---|---|
| `git bundle create E:\Temp\dpick234.bundle 8384ef6..hackathon-mvp` | 188 objects, 137,545 B |
| `git bundle verify` (Windows) | *okay*; contains `55dd0cda…`; **requires exactly `8384ef696b2097ee51acc79817c13b0c2a7ed2e5`** |
| SHA-256 (Windows) | `BE71BF69CACF1A3F247353A40FA7DAA8FE4A32766A484614ADBF7F0C8A40750E` |
| `scp` to `/tmp/dpick234.bundle` | 137,545 B, **same** SHA-256 on the host |
| `git bundle verify` (host) | *okay*; requires `8384ef6…` — i.e. the ref the host was actually on |
| `git fetch /tmp/dpick234.bundle hackathon-mvp` | `FETCH_HEAD` = `55dd0cdaa1237d82d2c77e843a0bf4092438ca23` |
| `git merge --ff-only FETCH_HEAD` | **`Updating 8384ef6..55dd0cd` — Fast-forward**, 26 files, **+4565 / −82** |
| `git rev-parse HEAD` after | `55dd0cdaa1237d82d2c77e843a0bf4092438ca23` |
| `git status --porcelain` after | still only the three untracked owner paths — nothing created, nothing lost |

No `reset --hard`, no `clean`, no rebase, no force-push, no branch deletion was run on either end.

## 6. Mandatory verified backup (§15.4 C)

**Identity first, in-connection, not assumed** (`§13.4`):
`select current_database(), now()` → **`amsdp`**, read at `2026-12-06 08:06:47.345018+00`.
(`inet_server_port()` is `NULL` on the socket-based `docker compose exec` connection — explainable, and why the
container route is the preferred one.) Alembic revision: **`d1a4c7e92b38`**.

Baseline business-record counts, read before any change:

| organizations | branches | staff_users | staff_doctor_assignments | doctors | doctor_branches | patients | schedules | schedule_sessions | appointments | queue_entries | audit_events |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 421 | 268 | 1,748 | 291 | 605 | 15 | 2,994 | 17 | 37 | 2,386 | 51 | 21,040 |

Archive, produced by the approved `_tools/pg_backup.sh` with the destination passed as its argument so the file
lands **outside** the Git working tree:

| Item | Value |
|---|---|
| Path | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261206-140703.sql.gz` |
| Bytes | **1,803,053** (9,941,691 uncompressed, 81.9%) |
| `gzip -t` | **OK** (read back, not assumed) |
| SHA-256 | `f66f8ef8c64f5eae174cf02ee79a61a8c57fc9d793bec8566fa368e1444cbe02` |
| Script's own spot check | `organizations=421`, `patients=2994` — equal to the baseline above |
| Outside the repository tree | yes — `/home/shomonrobie/amsdp-backups/`, owner `shomonrobie:shomonrobie`, mode `drwxrwxr-x` |
| Secrets printed | **none** — the script sources `.env` itself; no DSN, password or token was echoed, copied or committed |

## 7. Affected services, and why exactly two were rebuilt

Decided from the published diff `8384ef6..55dd0cd`, not from habit:

| Changed path | Carried by | Service affected |
|---|---|---|
| `backend/organization/main.py` | `organization/Dockerfile` copies `organization/` + `common/` | **`organization`** — O-DPICK1-1 and O-DPICK1-1b |
| `frontend/pages/scheduling.js`, `frontend/lib/i18n.js`, `frontend/lib/auth.js` | `frontend/` build context | **`frontend`** — D-PICK-3 and D-PICK-4 |
| `backend/common/test_safety.py` | copied into **all eight** backend images | **no runtime importer**: the only importers are `backend/conftest.py`, `backend/seed/*`, `backend/tests/*` (verified by search), so no service behaviour changes |
| `backend/conftest.py`, `backend/tests/*`, `backend/seed/seed_demo.py` | **not copied into any image** — each Dockerfile copies `<service>/` and `common/` only | none: these run from the host `.venv` against the reconciled working tree, which is how `_tools/amsdp_autostart.sh` and `_tools/init_demo_env.sh` invoke the seed |
| `.clinerules`, `docs/**`, `.github/workflows/ci.yml`, `.env.example` | — | none |

`_tools/amsdp_rebuild.sh` maps `backend/common/*` to all eight backends as a conservative heuristic. That
heuristic was **not** applied here, because the changed shared module has no runtime importer and rebuilding seven
extra services would restart patient, appointment, queue and identity traffic for no behavioural gain
(`§15.4 D`: "only the application services the published change actually affects"). **Residual fact, stated
plainly:** the other seven backend images still carry the previous copy of `common/test_safety.py`; it is inert in
them, and the seed that uses it runs on the host venv.

`db` was neither rebuilt nor restarted.

## 8. Deployment executed (§15.4 D)

```bash
cd ~/amsdp
docker tag amsdp-organization:latest amsdp-organization:pre-55dd0cd   # rollback target, kept
docker tag amsdp-frontend:latest     amsdp-frontend:pre-55dd0cd       # rollback target, kept
nohup _tools/amsdp_rebuild.sh organization frontend > /tmp/dpick234_deploy.log 2>&1 &
```

`_tools/amsdp_rebuild.sh` is the documented path (§14.5): it builds the named services, recreates them with
`up -d --no-deps`, waits for real readiness on all ten services, then verifies. It never runs `down`, never removes
a volume, never migrates, seeds or resets, and prints no secret.

| Service | Image before | Image after | Pre-deployment tag kept |
|---|---|---|---|
| `organization` | `a918af74069e` | **`d61e3ee399dc`** | `amsdp-organization:pre-55dd0cd` → `a918af74069e` |
| `frontend` | `e9dee56adedd` | **`c72b2a679d57`** | `amsdp-frontend:pre-55dd0cd` → `e9dee56adedd` |
| `db`, `identity`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit` | — | **unchanged image IDs** | n/a — not touched |

## 9. Post-deployment verification (§15.4 E)

**Deployed revision.** `git rev-parse HEAD` on the host → `55dd0cdaa1237d82d2c77e843a0bf4092438ca23`.

**Health and readiness** — the rebuild script's own verification pass: all ten services `running` / `healthy` /
probe `ok` (`db`, `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`,
`frontend`). Plus `appointments/list` without a token → **HTTP 401** ("route deployed, auth enforced") and
`http://127.0.0.1:3100/appointments` → **HTTP 200**.

**Restart counts** (`docker inspect … {{.RestartCount}}`): `db` 0, `organization` **0**, `frontend` **0**,
`identity` 0, `scheduling` 0, `appointment` 0 — nothing crash-looped after recreate.

**Logs.** `organization`: uvicorn up on 0.0.0.0:8001, only `/health/ready` 200s, **no traceback / no error / no
500**. `frontend`: `next start`, `✓ Ready in 1087ms`, **no unhandled error, no ECONNREFUSED**, no unexpected
restart.

**Database integrity (read-only).**

| | Before | After |
|---|---|---|
| `current_database()` | `amsdp` | `amsdp` |
| `alembic_version.version_num` | `d1a4c7e92b38` | **`d1a4c7e92b38`** — unchanged, no migration ran |
| organizations | 421 | 421 |
| branches | 268 | 268 |
| staff_users | 1,748 | 1,748 |
| staff_doctor_assignments | 291 | 291 |
| doctors | 605 | 605 |
| doctor_branches | 15 | 15 |
| patients | 2,994 | 2,994 |
| schedules | 17 | 17 |
| schedule_sessions | 37 | 37 |
| appointments | 2,386 | 2,386 |
| queue_entries | 51 | 51 |
| **audit_events** | **21,040** | **21,040** |

**Audit-event delta: zero.** Not "explained away" — the count is identical, so the deployment, the rebuild, the
probes and the browser session appended nothing to the append-only trail. No migration, no seed, no
identity-refresh and no business-data write occurred.

## 10. D-PICK-2 — the test-safety safeguards, verified on the deployed tree

Run on the host from the reconciled working tree with the `.venv` interpreter. **No protected database was a
session target:** `AMSDP_DATABASE_URL` named a database that does not exist and is not reserved
(`amsdp_scratch_none`), so a defective guard could only have failed to connect, never written.

| Evidence | Result |
|---|---|
| `pytest tests/test_protected_database_refusal.py tests/test_test_safety_guard.py tests/test_purge_org_safety.py -q` | **85 passed in 1.39s** |
| `refuse_reserved_database("amsdp")` | refused — *"…it is a reserved database (RESERVED_DATABASES)"* |
| `refuse_reserved_database("amsdp_demo")` | refused |
| `refuse_reserved_database("postgres"/"template0"/"template1")` | refused as server databases |
| `refuse_reserved_database("amsdp_scratch_none")` | allowed (an ordinary dedicated test-database name) |

`test_protected_database_refusal.py` is the module that proves **ordering**, not just refusal: it replaces the
session factory with a tripwire and asserts the refusal still happens, so a future change that moved the guard
behind the first query fails loudly instead of quietly writing. Destructive test modules were **not** run against
`amsdp` or `amsdp_demo` (§13.5), and the demo seed was **not** run against the deployment database.

## 11. D-PICK-3 — branch empty state, verified in a real browser session

Session: Chromium (Playwright) against `http://127.0.0.1:3100` **on the host**, signing in through the
deployment's own form (password read from `.env`, never printed). No Save / Publish / Create / Update / Deactivate /
Delete was clicked; the browser issued **zero** POST/PUT/PATCH/DELETE requests after sign-in.

| Check | Result |
|---|---|
| A genuinely empty branch renders the approved Bangla sentence | **PASS** — `শাখা: Uttara Branch` / `এই শাখায় কোনো সক্রিয় ডাক্তার বা চেম্বার পাওয়া যায়নি। অনুগ্রহ করে অন্য শাখা নির্বাচন করুন অথবা শাখার ডাক্তার ও চেম্বার বরাদ্দ পরীক্ষা করুন।` |
| The English counterpart is the approved text | **PASS** — verified in `frontend/lib/i18n.js` at the deployed SHA: `No active doctors or chambers are available in this branch. Select another branch or check its doctor and chamber assignments.` |
| A failed read is distinguishable from a genuine empty result | **PASS** — with `/api/v1/doctors` deliberately aborted the page rendered `data-testid="branch-lists-failed"` (*"ডাক্তার ও চেম্বারের তালিকা লোড করা যায়নি — এটি খালি শাখা নয়, সার্ভার ত্রুটি…"*) and the empty-state element was **absent** |
| The failure sentence differs from the empty-state sentence | **PASS** — both texts captured and compared |
| A branch with assignments still offers its choices | **PASS** — `demo-br-001`: **8** doctor options and **9** chamber options in the builder's per-row pickers; no empty state |
| No branch, doctor, chamber or schedule data modified | **PASS** — §9 counts unchanged, audit delta zero |

## 12. D-PICK-4 — branch context and default selection, verified in the same session

| Check | Result |
|---|---|
| The page defaults to the principal's own branch | **PASS** — `default='demo-br-hq'`, `own='demo-br-hq'` |
| Head Office identity preserved in the session picker | **PASS** — `data-testid="branch-picker"` title `'Head Office — Gulshan'`, value `demo-br-hq` |
| Choosing an operating branch does **not** silently switch the session branch | **PASS** — `amsdp_branch` before `'demo-br-hq'`, after `'demo-br-hq'`, while the chosen operating branch was `907face5-…` |
| The choice is remembered only in the approved user-scoped key | **PASS** — `amsdp_scheduling_branch:<user id>` = the chosen branch; `amsdp_branch` untouched |
| Another screen keeps its own branch context | **PASS** — `/appointments` HTTP 200, `amsdp_branch` still `'demo-br-hq'` |
| Existing staff branch assignments intact | **PASS** — the receptionist signs in with their `branch_id` present |

## 13. O-DPICK1-1 and O-DPICK1-1b — audit corrections

**Proven deployed, byte for byte.** The running container's file was hashed against the published tree:

| File | Published source (SHA-256) | Inside the running container | Equal |
|---|---|---|---|
| `backend/organization/main.py` | `05e65115377589490cb3a9bae9d85797dc609e00152ad49c9b076c70ee94d959` | `/app/main.py` → `05e65115377589490cb3a9bae9d85797dc609e00152ad49c9b076c70ee94d959` | **yes** |
| `frontend/lib/i18n.js` | `1463e1f3b81e6978ad10d5648ba650c856855941961a92d0f75de223c2dd63ec` | `/app/lib/i18n.js` → same | **yes** |
| `frontend/pages/scheduling.js` | `d13e2469bf5871dfa480c7616efd962bbdd01ffdff748657beafd6138bc8c777` | `/app/pages/scheduling.js` → same | **yes** |

The code that builds the `before` snapshot *before* the `setattr` loop — for `name`, `address`, `phone`, `status`
on a branch and `name`, `address`, `timezone`, `locale`, `status` on an organization — is therefore the code
serving requests.

**Test evidence: not re-executed here, and not claimed.** `backend/organization/tests/test_branch_update_audit.py`
and `test_org_update_audit.py` import `purge_org` and are classed destructive by `backend/conftest.py`; their own
docstrings require the **dedicated test database**, which does not exist and which §13.5 forbids creating without a
separate approved plan. They therefore remain, in this session, **unexecuted** — the recorded results from their
publication work packages (§94, §95) stand as the test evidence, and no live branch or organization was mutated to
exercise the endpoints here. `audit_events` unchanged (**21,040**) is the corroborating fact that no live update
audit row was created.

## 14. Regression — the repository's own live probe, from Windows

`python _tools/amsdp_live_readonly_check.py --host 192.168.68.108` → **"PASSED — every assertion held."**
It proved, against the deployment and with no credentials: every service answers `/health`; every `GET` the
deployment publishes in its own `/openapi.json` refuses an anonymous caller; and all **26** frontend pages the tree
defines are **served (HTTP 200)**, including `/scheduling`, `/appointments`, `/queue`, `/staff`, `/orgs`,
`/branches`, `/doctors`, `/facilities`, `/reports`. The stray-branch behaviour, doctor/branch scoping, scheduling
selection and the audit endpoints are covered by §10–§13 above.

## 15. Deviations, limitations and corrections made during verification

1. **The runbook path.** The brief named `docs/deployment/…Runbook…`; the file is in `docs/implementation/`. The
   tree was treated as the authority (§12) and nothing was moved or copied. Raised as an open item, not fixed here.
2. **Browser verification ran on the host, not from Windows.** §5.5 prefers the Windows machine; Playwright is not
   installed there, while the host has Chromium plus the repository's own Playwright tooling. The session spoke to
   `127.0.0.1:3100`, the same deployment, through its only public entry point. Recorded as a deviation, not as an
   equivalent.
3. **The bundle route was used** because the host cannot authenticate to GitHub (`Permission denied (publickey)`).
   This is the established, recorded transport, and the bundle was verified on both ends before it was used.
4. **Three assertions in my own probe were wrong and were corrected** — recorded because a probe that quietly
   rewrites its expectations to match reality proves nothing:
   * it first asserted a receptionist must see only their own branch in
     `GET /api/v1/orgs/{org_id}/branches`. That endpoint is **org**-scoped by design
     (`backend/organization/main.py:355-360`, `get_current_user` + `require_org_access`), as the RBAC audit records.
     **The probe was wrong, not the product**; the check now asserts what the design claims.
   * it first asserted `amsdp_branch` must stay *absent* after choosing an operating branch. `AppShell` legitimately
     seeds `amsdp_branch` from the token on load, so the correct assertion is that it stays *unchanged* and never
     becomes the chosen operating branch.
   * it first treated "the default branch must be populated" as a premise. It is not: Head Office — Gulshan has
     **no doctor assignments and no chambers** in this dataset, so the empty state it renders is correct. The
     populated-branch check now selects a branch that actually has assignments.
5. **Sign-ins are ordinary application behaviour.** The probe logged in through the real form; that may append
   `login_attempts` rows, which were not part of the measured set, so no claim is made about that table. It writes
   nothing to `audit_events`, `patients`, `appointments` or any other business table — measured, not assumed.
6. **No CI was triggered** and the full backend suite was not run as one selection in this session.

## 16. Data observations the owner may want to know (no change was made)

* **Head Office — Gulshan (`demo-br-hq`) has 0 active doctor assignments and 0 chambers.** All 14 doctors and 15
  active assignments sit on other branches (`demo-br-001` has 8 doctors and 9 chamber options). Any user whose
  session branch is Head Office therefore now sees the *correct* empty-state message where they previously saw an
  empty picker with no explanation. This is the D-PICK-3 behaviour working, and it may read as a change to a user.
* **Two branches are named "Uttara Branch"** — the legitimate one and the stray test-created
  `907face5-2ae0-4e26-9830-81773292ecfb`, which remains **`active`**. The duplicate name in the picker is exactly
  why D-PICK-1 remains worth deciding.

## 17. Rollback

**Not used.** No regression was found, so no code or image rollback was performed and no `git revert` was published.

Had it been needed, the prepared targets were `amsdp-organization:pre-55dd0cd` (`a918af74069e`) and
`amsdp-frontend:pre-55dd0cd` (`e9dee56adedd`), with §15.4 F and runbook §14.7 as the procedure: retag and
`up -d --no-deps` the affected service, or publish a `git revert` and redeploy it. A database restore is **not**
part of that procedure and would have required separate approval.

## 18. Explicit confirmations

* **No Alembic migration and no DDL** ran. `alembic_version` is `d1a4c7e92b38` before and after; the published
  range `8384ef6..55dd0cd` contains **no** migration file.
* **No seed, no reseed, no identity refresh, no database reset, restore, truncation or cleanup.**
* **No `.env`, credential, password, SSH key, host-access, firewall, network or OS change.** No secret was printed,
  copied, committed or logged.
* **No business record was created, changed, deactivated, deleted or reassigned.** Twelve table counts and the
  audit count are identical before and after.
* **D-PICK-1 was not performed.** Branch `907face5-2ae0-4e26-9830-81773292ecfb` remains present, `active` and
  unchanged; it was read only, and its 0-doctor/0-chamber state is what produced the empty-state evidence.
* **No volume, network or destructive Docker operation.** No `down`, no `down -v`, no `db` restart.
* **No force-push, history rewrite, branch deletion or destructive Git cleanup** in either repository.
* **Nothing is ACCEPTED.** Acceptance is the Product Owner's.

## 19. Status labels (§7)

| Label | Applies to |
|---|---|
| **IMPLEMENTED** | the five work packages' code is present at `55dd0cd` and serving requests (container and source hashes are equal) |
| **TESTED** | D-PICK-2 safety modules: **85 passed** on the deployed tree. O-DPICK1-1/1b modules: **not re-executed** (they need the dedicated test database); their publication-record results stand |
| **DEPLOYED** | host at `55dd0cd`; `organization` and `frontend` rebuilt and recreated; the eight other services and `db` untouched |
| **VERIFIED** | health/readiness on all ten services; restart counts 0; clean logs; revision and twelve counts unchanged; audit delta 0; D-PICK-3 and D-PICK-4 behaviours in a real browser session; the repository's own read-only probe **PASSED** |
| **ACCEPTED** | **nothing** |

## 20. References

* `.clinerules` §13 (environment), §14 (publication), §15 (deployment authority).
* `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` Amendment A-1 (§13) and
  Amendment A-2 (§14).
* `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §93, §94, §95, **§97** (this deployment).
* `docs/implementation/AMSDP_Scheduling_Branch_Picker_Hardening_Implementation_Report_V1.0.md` (D-PICK-2/3/4),
  `docs/implementation/AMSDP_Branch_Update_Audit_Snapshot_Implementation_Report_V1.0.md` (O-DPICK1-1),
  `docs/implementation/AMSDP_Organization_Update_Audit_Snapshot_Implementation_Report_V1.0.md` (O-DPICK1-1b).
* `docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` — the still-open D-PICK-1 decision.
* `docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 143.

## 21. Publication

The record above, register **§97** and Docs Index **Revision 143** were committed as
**`a9fb7d42baf65ec3f23cbccd116ea41ed369aebc`** (`a9fb7d4`, **3 files, +439 / −0**) and pushed
`55dd0cd..a9fb7d4` to `origin/hackathon-mvp`; `git rev-parse HEAD` equals `git ls-remote origin hackathon-mvp`
and `git status --porcelain` was empty afterwards. Staged by explicit path — never `git add -A`. This paragraph
was added by the follow-up commit that carries it, because a commit cannot cite its own SHA (§93 precedent).

*End of deployment and live verification record.*
