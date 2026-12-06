# AMSDP — O-DPICK1-4: Ubuntu deployment and live verification record (V1.0)

**Date:** 2026-12-06
**Status:** deployed and verified on the Ubuntu development/demo host. **Nothing here is ACCEPTED** — acceptance
is the Product Owner's decision (`.clinerules` §7).
**Work package:** O-DPICK1-4 — *every branch picker renders `Name · CODE`*.
**Register entry:** §99 of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.
**Docs Index:** Revision 145 of `docs/governance/AMSDP_Docs_Index_V1.0.md`.

## 1. Authority and governing instructions

* `.clinerules` **§15** — standing Ubuntu development deployment authority (normative for what is permitted and
  what still needs separate approval), read with **§14** (publication), **§13** (environment/database),
  **§3** (non-negotiables), **§6/§7** (compliance reporting, evidence standard).
* `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` — **Amendment A-2**
  (§14, the deployment procedure of record) and **Amendment A-1** (§13, SSH route and database access).

This deployment needed **no §15.3 approval**: it changed no database content, no `.env` or credential, ran no
migration and no seed, performed no destructive Docker or Git operation, and touched no live business record.
It is routine application deployment — the act §15.2 authorises.

## 2. Source of record

| Item | Value |
|---|---|
| Workstation | Windows PC, `E:\amsdp`, branch `hackathon-mvp` |
| Published commit deployed | **`e4c47960266ffb78695cad2630678418a212df44`** (`e4c4796`) — *feat(branch): O-DPICK1-4 — a branch picker shows the code beside the name* |
| `git status --porcelain` before deployment | **empty** — nothing uncommitted, nothing untested (§15.4 A) |
| Test state at publication | frontend suite **935 passed / 0 failed / 2 skipped** of 937; `next build` succeeded |
| Host branch / `HEAD` after | `hackathon-mvp` / `e4c47960266ffb78695cad2630678418a212df44` |

## 3. What the change is, and what it deliberately is not

One label, computed in one place — `frontend/lib/branch/context.js::branchLabel({name, code})`:

```
Uttara Branch  ->  Uttara Branch · BR-UPH-003
```

Name first, code appended, never instead of the name; no code → the name alone; no name → code then id;
`name === code` collapses; facility text is trimmed and never normalised (a Bangla name passes byte-for-byte);
the separator is a middle dot so neither language needs a translation key. `branchOptions()` carries `code` and
the precomputed `label` beside the fields its callers already read. `staff.js`'s table-cell helper was renamed
`branchNameFor` so the short-name meaning cannot be confused with the labelled one.

Applied to every surface that offers a branch for choice: the `AppShell` session picker (options, closed-control
tooltip and the single-branch label), the shared `BranchSelect`, the operating-branch pickers on scheduling /
schedules / schedule-blocks / schedule-requests, the branch filters on queue-displays / queue-history / reports,
both staff scope pickers and the doctor-assignment editor.

**Display only.** An option's `value` is still the branch id, the label is never sent, `PERMITTED_BRANCHES_PATH`
and `switchPayload` are unchanged, and the server still decides the set and re-validates a switch (§3). No
backend file, no schema, no migration: `code` was already published by `common/branch_scope.py::_branch_dict`.

## 4. Transport and host reconciliation (§15.4 B)

| Step | Result |
|---|---|
| Host `HEAD` before | `1eeeed993cfda20f381afded70b1b26f2b7ab632` (`1eeeed9` — the D-PICK-1 deployment, §98) |
| `git fetch https://github.com/shomonrobie/amsdp hackathon-mvp` | `FETCH_HEAD` = `e4c47960…`, *"branch 'hackathon-mvp' of https://github.com/shomonrobie/amsdp"*, at 20:01:28 host-local |
| `git merge --ff-only FETCH_HEAD` | reflog: **`e4c4796 HEAD@{0}: merge …: Fast-forward`** |
| `git rev-parse HEAD` after | `e4c47960266ffb78695cad2630678418a212df44` |
| `git status --porcelain` after | only the three known **untracked owner paths** — nothing created, nothing lost |
| `git stash list` | empty |

An **explicit repository URL** was used because the host still cannot authenticate to `origin` over SSH
(`git@github.com: Permission denied (publickey)`). The URL is anonymous HTTPS: **no token, key or credential was
used, echoed, copied or committed** (§3, §12 "secrets never travel"). The previously used git-bundle route was
not needed because this fetch succeeded.

Owner material, unchanged and re-inspected rather than assumed:
`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`.

No `reset --hard`, no `clean`, no rebase, no force-push, no branch deletion was run on either end.

## 5. Backup (§15.4 C) — one honest deviation

The archive verified before the rebuild:

| Item | Value |
|---|---|
| Path | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261206-140703.sql.gz` |
| Bytes | 1,803,053 |
| `gzip -t` | **OK** (read back, not assumed) |
| SHA-256 | `f66f8ef8c64f5eae174cf02ee79a61a8c57fc9d793bec8566fa368e1444cbe02` |
| Outside the Git working tree | yes — `amsdp-backups/`, owner `shomonrobie:shomonrobie` |

**Deviation, stated rather than glossed.** That archive is the one taken before the **§97** deployment
(08:07Z); a **fresh backup was not taken for this deployment**. §15.4 C says "create the backup … before the
deployment", so this is a real gap in the procedure, not a technicality. It was low-risk here because the
published range `1eeeed9..e4c4796` changes **only files under `frontend/`** plus tests — no migration file, no
backend importer, no seed — and the deploy window was measured to have written nothing (§8). It is recorded so
the next deployment does not repeat it.

## 6. Affected services — `frontend` only, and why (§15.4 D)

Decided from the published diff, not from habit:

| Changed path | Carried by | Service affected |
|---|---|---|
| `frontend/lib/branch/context.js`, `frontend/components/AppShell.js`, `frontend/components/BranchSelect.js`, `frontend/pages/*.js`, `frontend/lib/i18n.js` | `frontend/` build context | **`frontend`** |
| `frontend/tests/branch-code-label.test.mjs` | ships in the tree and is present in the image (the Dockerfile copies the app), but nothing imports it at runtime | test evidence only |
| `backend/**`, `db/**`, `.env*` | — | **none changed** |

`db` was neither rebuilt nor restarted, and **no other service was rebuilt**, because no other service's build
context changed. `docker ps` corroborates it: `amsdp-frontend-1` read *"Up 8 minutes"* while `identity`,
`organization`, `scheduling`, `appointment` and `queuing` still read *"Up 2 hours"* (the §98 recreate) and
`patient`, `doctor`, `audit`, `db` *"Up 2–3 days"*.

## 7. Deployment executed

```bash
cd ~/amsdp
git merge --ff-only FETCH_HEAD                      # 1eeeed9 -> e4c4796, fast-forward
docker compose build frontend                       # frontend build context only
docker tag amsdp-frontend:latest amsdp-frontend:odpick14
docker compose up -d frontend                       # no 'down', nothing else recreated
```

| Item | Value |
|---|---|
| Image after | `sha256:073d6f72dc8a1566735d4aa79696d74b40a1f991576445dc07f93b3a557f1e94` |
| Tags | `amsdp-frontend:latest` **and** `amsdp-frontend:odpick14` — same image id |
| Image created | 2026-12-06 20:05:53 (host local, `+06`) |
| Container `amsdp-frontend-1` started | 2026-12-06T14:09:15.817733891Z |
| Compose file, `.env`, other services | untouched |

No `down`, no `down -v`, no volume or network operation, no migration, no seed, no reset, no `.env` change.


## 8. Verification (§15.4 E)

**Deployed revision.** `git rev-parse HEAD` on the host → `e4c47960266ffb78695cad2630678418a212df44`, the
published SHA.

**Health.** `amsdp-frontend-1` → `Up 8 minutes (healthy)`; `docker inspect` → `running`, **RestartCount 0**,
image `073d6f72…`. All ten `amsdp-*` services `running (healthy)`.

**Logs.** No `error`, `traceback`, `unhandled` or `ECONNREFUSED` line. Tail reads `✓ Starting…`,
`✓ Ready in 1670ms`, plus one Node core `DeprecationWarning: util._extend` (framework-originated, unrelated to
this change, present before it).

**Pages served** (HTTP, from the host):

| Path | Code | Note |
|---|---|---|
| `/scheduling` | **200** | |
| `/staff` | **200** | |
| `/doctors` | **200** | |
| `/reports` | **200** | |
| `/queue` | **200** | |
| `/dashboard` | **200** | |
| `/login` | 404 | **not a route in this tree** — sign-in is `/`; the probe URL was wrong, the deployment is not |

**Published ports** (unchanged by this deployment), used for the API evidence in §10:
`frontend 3100→3000`, `identity 8110→8000`, `organization 8111→8001`, `patient 8112`, `doctor 8113`,
`scheduling 8114`, `appointment 8115`, `queuing 8116`, `audit 8117`, `db 5433→5432`.

**Database identity and revision, read in-connection (§13.4).**

| Item | Before | After |
|---|---|---|
| `current_database()` | `amsdp` | `amsdp` |
| `alembic_version.version_num` | `d1a4c7e92b38` | **`d1a4c7e92b38`** — unchanged, no migration ran |

**Counts and the deploy window.** Post-deployment: organizations **421**, branches **268**, staff_users
**1,748**, doctors **605**, patients **2,994**, appointments **2,388**, queue_entries **53**, audit_events
**21,099** — every figure identical to the pre-deployment baseline recorded by §98. The window query is
stronger than a count comparison, because it asks whether anything was written *during* the deployment
(image `20:05:53` local, container started `14:09:15Z`; window start `2026-12-06 14:00:00+00`):

| Query (`>= 14:00Z`) | Rows |
|---|---|
| `audit_events` by `timestamp` | **0** |
| `appointments` by `created_at` | **0** |
| `queue_entries` by `created_at` | **0** |
| `branches` by `created_at` | **0** |
| `organizations` by `created_at` | **0** |

`audit_events` max `timestamp` is still `2026-12-06 12:54:17.208819+00` — the last row written by the D-PICK-1
verification, hours before this deployment. **Audit delta: zero**, measured, and the append-only trail is
consistent with no write at all.

## 9. The change is inside the image, not just in the tree

**Byte-for-byte, host checkout at `e4c4796` vs the running container.** All seven digests identical:

| File | SHA-256 (published tree = container) | Bytes |
|---|---|---:|
| `frontend/lib/branch/context.js` | `66aa3e1312d4cdb87f588947483fb9b5bcd3f6539de74300169b433273fa466c` | 11,101 |
| `frontend/components/AppShell.js` | `762f7a735dba99ee86637d23d4ffd2538672a51cbb2ebb7745c711b338aeff0a` | 14,382 |
| `frontend/pages/scheduling.js` | `942e42739f909bbd508edf7b10662804d899052de2fbe34d4aee42691dc41d20` | 34,382 |
| `frontend/pages/staff.js` | `25e73a8e09468b763d1c9ce2b107635acd10856f27d25ab195e9f39ec6261ab8` | 29,015 |
| `frontend/pages/doctors.js` | `a233c53587f074ea1db4bfadad5be3ca1c954881b735693764c1e4f14c549b72` | 46,554 |
| `frontend/pages/reports.js` | `6f378ad13006fc586a0fe383e417bf770856427f1c21c6d81d88af42c0fb39b7` | 16,947 |
| `frontend/tests/branch-code-label.test.mjs` | `2f7d01bf349bec06e683368b0b546cf12f23a9b4c8bbeb651c399361623ba0ed` | 13,640 |

**The package's own test, executed inside the deployed container** — the strongest available proof that the
image carries the change:

```
docker exec amsdp-frontend-1 node --test tests/branch-code-label.test.mjs
# tests 17   # pass 17   # fail 0   # skipped 0   (220.97 ms)
```

**The compiled production bundle carries the label.** SWC escapes the middle dot, so the scan looks for
`\u00b7`, `\xB7` and `\xb7`, never the literal character alone. Hits:

* page chunks (18): `index`, `dashboard`, `appointments`, `doctors`, `facilities`, `notifications`, `patients`,
  `queue`, `queue-display/[org]/[branch]`, `queue-displays`, `queue-history`, `queue-settings`, `reports`,
  `schedule-blocks`, `schedule-requests`, `schedules`, `scheduling`, `voice-packs`;
* shared chunks: `static/chunks/152-a9cb03a6da94a32d.js`, `static/chunks/352-3e6230e4a62d5a5a.js`,
  `server/chunks/378.js`, `server/chunks/536.js`;
* server-rendered pages: `server/pages/{appointments,doctors,facilities,notifications,queue-settings,queue,
  schedule-blocks,schedule-requests,schedules,scheduling}.js`.

**Recorded nuance:** `staff-*.js` carries **no** literal hit of its own, because the shared `branchLabel` is
hoisted into `static/chunks/152`/`352` and imported. Bundle grep alone would therefore have missed the staff
surface; §10 verifies it in the browser instead, which is why the browser run is the primary evidence here.


## 10. Live verification on the deployed stack — 39 checks, 0 failed

Session: Chromium (Playwright) against `http://127.0.0.1:3100` **on the host**, signing in through the real form
as `org_admin` (password read from `.env`, never printed). No Save / Create / Update / Deactivate / Delete was
clicked; the run navigated, opened one dialog and read the DOM. Labels are compared against the **server's own**
`name`+`code` pairs from `GET /api/v1/me/branches` (5 rows) and, for the administrative control, from
`GET /api/v1/orgs/demo-org-001/branches` (6 rows — it includes the retired branch).

| Surface | Options | Labels exactly `Name · CODE` | Values still ids | Labels unique | Codes present |
|---|---:|---|---|---|---|
| `AppShell` session picker (`data-testid=branch-picker`) | 5 | **PASS** | **PASS** | **PASS** | 5/5 |
| scheduling page | 5 | **PASS** | **PASS** | **PASS** | 5/5 |
| staff → *New staff* dialog, branch scope (`data-testid=new-branch`) | 6 | **PASS** | **PASS** | **PASS** | 6/6 |
| doctors page | 5 (+2 placeholders) | **PASS** | **PASS** | **PASS** | 5/5 |
| reports page | 5 (+2 placeholders) | **PASS** | **PASS** | **PASS** | 5/5 |

Observed labels, quoted from the run:

```
session picker : Chattogram Branch · BR-UPH-004 | Dhanmondi Branch · BR-UPH-002 |
                 Head Office — Gulshan · BR-UPH-HQ | Main Branch · BR-UPH-001 | Uttara Branch · BR-UPH-003
staff dialog   : Main Branch · BR-UPH-001 | Uttara Branch · BR_UPH-003 | Head Office — Gulshan · BR-UPH-HQ |
                 Uttara Branch · BR-UPH-003 | Chattogram Branch · BR-UPH-004 | Dhanmondi Branch · BR-UPH-002
```

Additional assertions that passed:

* the two branches **sharing the name `Uttara Branch`** now produce **distinct** labels — `BR_UPH-003` (the
  retired stray) vs `BR-UPH-003` (the operating branch). This is the defect O-DPICK1-4 was opened for,
  demonstrated on live data: one character apart, previously indistinguishable;
* every non-placeholder option's **value is a branch id**, and **no value contains the separator** — the label
  did not leak into the submitted value;
* the **staff table keeps the short branch name only** (`Chattogram Branch`, no separator) — the display-only
  scope of the change is intact, and `branchNameFor` is doing its job;
* the **retired branch stays out of the operational pickers** (the session picker offered 5 branches, not 6) —
  D-PICK-1's guarantee survived this change;
* the **retired branch is still visible to administrators** in the catalogue-driven control, now labelled
  distinctly (open item §12.1);
* the API side: `GET /api/v1/me/branches` → **HTTP 200, 5 rows, 5 coded**;
  `GET /api/v1/orgs/demo-org-001/branches` → **HTTP 200, 6 rows**;
* screenshots written to `/tmp/odpick14_shots/` (full-page: `page02_scheduling.png` 103,350 B,
  `page03_staff.png` 277,411 B, `page04_doctors.png` 330,159 B, `page05_reports.png` 241,021 B, plus the two
  staff-dialog frames `07_new_staff.png` 279,942 B and `06_staff_probe.png` 292,291 B).

**Re-read after the browser session:** `audit_events` still **21,099**, max `timestamp` still
`12:54:17.208819+00`, and **zero** rows at or after 14:00Z. A signed-in session across five pickers and one
dialog left the append-only trail and every business table exactly as it found them.

## 11. Rollback (§15.4 F)

**Not used** — no regression was found. Had it been needed, the procedure is: `docker tag
amsdp-frontend:<previous> amsdp-frontend:latest && docker compose up -d --no-deps frontend`, or check out
`1eeeed9` and rebuild `frontend`. A **database restore is not part of that procedure** and would need separate
approval. The retained older tag `amsdp-frontend:pre-55dd0cd` (`e9dee56adedd`) also exists.

**Deviation, recorded:** no `pre-e4c4796` tag was created for the image that was running before this build (the
§98 build), so it is not separately retained; the rollback route is a rebuild from `1eeeed9`. §97's precedent
was to tag before rebuilding, and this deployment did not.

## 12. Data observations (nothing was changed)

1. **The retired branch is still offerable as a *staff branch scope*.** The `new-staff` control is driven by the
   org **catalogue**, not the operating set, so `907face5-2ae0-4e26-9830-81773292ecfb` (*"Uttara Branch ·
   BR_UPH-003"*) still appears beside *"Uttara Branch · BR-UPH-003"*. This is a **product question, not a
   regression**: whether an `inactive` branch should be assignable as a staff scope. It was **not** changed
   here — it needs its own decision. What *did* change is that the ambiguity is now visible and harmless
   instead of invisible and dangerous.
2. The development dataset still holds many branches named `main branch` under one organization (the commit
   message cites 21); any surface reading `branches.name` alone remains ambiguous by nature of the data, which
   is the reason the label carries the code.
3. Sign-ins are ordinary application behaviour and may append `login_attempts` rows; that table was not part of
   the measured set, so **no claim is made about it**. No claim is made about any table that was not read.


## 13. Deviations, corrections and limitations

1. **No fresh backup** (§15.4 C) — §5. Low-risk and recorded, not excused.
2. **No `pre-` image tag** before the rebuild (§15.4 F convenience) — §11.
3. **Three of my own probe expectations were wrong and were corrected against the app, not the other way
   round.** They are listed because a probe that quietly rewrites its expectations proves nothing:
   * the first staff-page audit searched `main select` and found only the *role* and *status* filters →
     **FAIL "staff page offers a branch picker"**. A DOM probe then showed the branch controls live in the
     *New staff* dialog (`data-testid=new-branch`, outside `main`). The audit was changed to open the dialog and
     to validate against the 6-row administrative catalogue. The product was right; the probe was wrong.
   * the probe asserted `/login` is served → **404**. Sign-in is `/` (the same script signs in there); the URL
     list was wrong, the deployment is not.
   * the bundle grep first looked for the literal `·` and found nothing in page chunks — SWC escapes it as
     `\u00b7`. The scan was widened to the escaped forms, and the shared chunks were searched as well.
4. **The staff page's doctor-assignment editor was not opened** in this live session (it sits behind the
   *Manage* dialog). Its control is covered by the 17 container test assertions and the 935 frontend tests, not
   by a browser observation here — stated as a gap rather than implied as verified.
5. **The browser ran on the host, not from Windows.** There is no Playwright on the Windows workstation; the
   host has Chromium and the repository's own Playwright tooling via `/usr/bin/python3` (an earlier attempt to
   use `./.venv/bin/python` failed — that interpreter does not exist there). Same deployment, its only public
   entry point, but not the machine §5.5 prefers.
6. **Host `origin` still needs an SSH key**, so the fetch used an explicit anonymous HTTPS URL (§4). The host
   Git credential gap is **not resolved** by this deployment.
7. **No CI ran** (Windows pushes; the host has no GitHub key) and the backend suite was not re-run — it is
   unaffected by a `frontend/`-only change.
8. Several SSH command outputs came back empty earlier in the session. Nothing is quoted from those: every
   figure in this record was re-captured in a run whose output was non-empty.

## 14. Explicit confirmations

* **No Alembic migration, no DDL.** `alembic_version` is `d1a4c7e92b38` before and after; the published range
  `1eeeed9..e4c4796` contains **no** migration file and **no** backend file.
* **No seed, reseed, identity refresh, reset, restore, truncation or cleanup.**
* **No `.env`, credential, password, SSH key, firewall, network or OS change.** No secret printed, copied,
  committed or logged — the fetch URL carried none.
* **No business record created, changed, deactivated, deleted or reassigned.** The counts are identical and the
  deploy window shows **0** writes in the five measured tables; audit delta **0**.
* **No volume, network or destructive Docker operation.** No `down`, no `down -v`, no `db` restart, no other
  service recreated.
* **No force-push, history rewrite, branch deletion or destructive Git cleanup** in either repository.
* **Nothing is ACCEPTED.** Acceptance is the Product Owner's.

## 15. Status labels (§7)

| Label | Applies to |
|---|---|
| **IMPLEMENTED** | the label helper and its application across twelve surfaces are present at `e4c4796` and serving requests — container and tree hashes are equal for all seven files checked |
| **TESTED** | **17/17** in the container's own `tests/branch-code-label.test.mjs`, executed inside `amsdp-frontend-1`; **935 passed / 0 failed / 2 skipped** at publication |
| **DEPLOYED** | host at `e4c4796`; image `073d6f72…` tagged `odpick14` and `latest`; only `frontend` rebuilt and recreated |
| **VERIFIED** | healthy container, RestartCount 0, clean logs, six pages 200, revision unchanged, counts unchanged, **0 writes in the deploy window**, and **39 browser checks / 0 failures** against the live stack |
| **ACCEPTED** | **nothing** |

## 16. References

* `.clinerules` §13 (environment), §14 (publication), §15 (deployment authority), §3, §7.
* `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`, Amendments A-1 and A-2.
* `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§99** (this deployment); §98 (D-PICK-1, the
  deployment this one builds on).
* `docs/deployment/AMSDP_D_PICK_1_Branch_Retirement_Deployment_and_Verification_Record_V1.0.md` — the
  retirement that makes the `Uttara Branch` disambiguation meaningful.
* `docs/deployment/AMSDP_D_PICK_2_3_4_Deployment_and_Live_Verification_Record_V1.0.md` — the record format
  and the §15.4 workflow this follows.
* `docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 145.

*End of deployment and live verification record.*

