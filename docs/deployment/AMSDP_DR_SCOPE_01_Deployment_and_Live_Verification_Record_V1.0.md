# AMSDP — DR-SCOPE-01 Doctor-Role Corrections: Deployment and Live Verification Record V1.0

**Date:** 2026-12-03 (host clock, Asia/Dhaka) · **Host:** Ubuntu PC `192.168.68.108`, repository of record
`/home/shomonrobie/amsdp` · **Workstation:** Windows PC `E:\amsdp` (the only contributor, `.clinerules` §14).

**Status: DEPLOYED and VERIFIED — 152 API assertions and 27 browser assertions, both `OVERALL: PASS`, zero
failures. No migration ran, no schema changed, no seed ran, no `.env` was edited, and the deployment itself
created, moved or deleted no row. Nothing is ACCEPTED.**

This is the evidence record for taking the published DR-SCOPE-01 work — the doctor-role scope correction
(register **§69**) and the administrator-controlled doctor directory (register **§70**) — from the repository
onto the running demo stack, and proving it live through the published API and a real Chromium browser. It
supersedes nothing. The plan remains `docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md`
§8 (the expected browser checks) and the decisions remain
`docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`.

---

## 1. What was deployed

| Item | Value |
|---|---|
| Published tip deployed | **`8d7f99b`** (`docs: complete the host transport record for register section 70`), `hackathon-mvp` |
| Host `git rev-parse HEAD` | **`8d7f99ba65133eca62982f4eb167a658caa1cc1f`** at the time of the rebuild — equal to `origin/hackathon-mvp` on the workstation. *(Afterwards the host's repository was fast-forwarded to the documentation commits `ed1b821`/`2607970` by bundle, with no image rebuilt and no container or service touched, so the code the stack runs is still `8d7f99b`'s.)* |
| Host worktree | clean for tracked files; 2 untracked documents under `docs/deployment/` and `docs/qwaiting/` — **not mine, left untouched** (`git status --porcelain`) |
| Host remote-tracking ref | `ed7239f` — stale; no `git fetch` was run this session (the host cannot fetch from GitHub). The deployed *tree* is the published tip; the stale ref changes nothing |
| Code contained | §69's correction (`2b2b894`, `f9d5394`, `eed8490`) and §70's administrator setting (`7835150`), plus documentation commits |

The host's containers had been running images built from `f50e48d`, i.e. **without** either correction. That is
what this deployment changed.

---

## 2. Gates observed before anything was touched

| Gate | How it was satisfied |
|---|---|
| A fresh, verified backup | `_tools/pg_backup.sh` → `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261203-154833.sql.gz`, **1,777,122 B**, `gzip -t` **OK**, `sha256 c188a050e602652532e3762faaccde26581d46532766a395c334bc4eb4f1f857`; 3 dumps retained |
| No migration is needed | `alembic_version` read **before** the rebuild = `c9a2f4b8d1e7`; the correction adds no revision |
| No schema change | No DDL, no `alembic upgrade`, no new table: the setting is stored in the existing `organizations.config` JSON |
| No reseed | The seed was not run. `--refresh-identity` was not run. No demo data was regenerated |
| No `.env` edit | The file was read (to obtain the shared demo password for the browser login) and never written; no value from it appears in this record or in any log |
| Read-only preflight | `git rev-parse`, `docker compose ps`, image IDs, `alembic_version`, whole-database and demo-org counts, `organizations.config` key presence, existing backups, disk |
| Tenant key unchanged | `organization_id` remains the only tenant column; `organizations` is keyed by `id`, which three of my own ad-hoc probe queries got wrong (§8) |

The preflight's whole-database counts (organizations, branches, staff_users, doctors, patients, appointments,
queue_entries, audit_events) were captured before the rebuild and re-read after it; they are identical (§4).

---

## 3. The rebuild — nine application images, database untouched

`docker compose build` + `docker compose up -d` for the nine application services; the `db` service was
**excluded** from the build and **not recreated**.

```
Container amsdp-identity-1      Recreated      Container amsdp-audit-1        Started
Container amsdp-organization-1  Recreated      Container amsdp-organization-1 Started
Container amsdp-patient-1       Recreated      Container amsdp-patient-1      Started
Container amsdp-doctor-1        Recreated      Container amsdp-identity-1     Started
Container amsdp-scheduling-1    Recreated      Container amsdp-queuing-1      Started
Container amsdp-appointment-1   Recreated      Container amsdp-doctor-1       Started
Container amsdp-queuing-1       Recreated      Container amsdp-scheduling-1   Started
Container amsdp-audit-1         Recreated      Container amsdp-appointment-1  Started
Container amsdp-frontend-1      Recreated      Container amsdp-frontend-1     Started
Container amsdp-identity-1      Healthy
==> Waiting for readiness (timeout 240s)
  every service is ready
```

Image identity after the rebuild (12 hex digits of the local image ID, and the container running it):

| Service | Image | Container | Service | Image | Container |
|---|---|---|---|---|---|
| identity | `cbdfc48c2de7` | `dc29c389a312` | appointment | `13d64ceb8cb3` | `a426166dcb49` |
| organization | `dfc8513da37f` | `83d56d5129bb` | queuing | `b93785480f18` | `03828ab47d0d` |
| patient | `767374528c42` | `56b6a9503baa` | audit | `5732b6dfa1e1` | `cb5b3541bf06` |
| doctor | `b91e7bf5b168` | `20986befd3a0` | frontend | `fdd59af7a2f9` | `d4a255cf82b5` |
| scheduling | `ff815cdad0de` | `2ee6998b8464` | **db (unchanged)** | `aa6cb33cf4c1` | `6b480ac016b8` |

Deployed-code check through the published surface, run at the end of the build:

```
appointments/list without a token: HTTP 401 (route deployed, auth enforced)  ok
http://127.0.0.1:3100/appointments: HTTP 200 (page present, not a broken build)
```

The route the correction adds — `GET /api/v1/orgs/{id}/doctor-directory-config` — answers `200` to an
authorised caller and `401` without a token (§5, P2). A healthy container alone would not prove the new code
is what runs; that route does.

---

## 4. The no-change proof

| Measure | Before the rebuild | After it |
|---|---|---|
| `alembic_version` | `c9a2f4b8d1e7` | **`c9a2f4b8d1e7`** |
| organizations | 421 | 421 |
| branches | 268 | 268 |
| staff_users | 1,748 | 1,748 |
| doctors | 605 | 605 |
| doctor_branches | 15 | 15 |
| patients | 2,994 | 2,994 |
| appointments | 2,384 | 2,384 |
| queue_entries | 51 | 51 |
| audit_events | 20,649 | **20,649** |

`organizations` is 421 and `doctors` 605 because 420 of those organizations are test tenants created by the
PostgreSQL-backed test modules; the demo tenant `demo-org-001` carries 14 active doctors, 3 of them in
`demo-br-002` (Dhanmondi). The counts above are whole-database counts and are the ones that had to survive the
rebuild. They did: identical counts, identical revision, and **no audit row written by the deployment
itself**. The audit rows discussed in §6 were written later, by the verification's own real configuration
changes, and are itemised there.

---

## 5. Live API verification — 152 assertions, 0 failures, `OVERALL: PASS`

Fixtures were read from the database, never hard-coded: `dr_anwar` = `demo-dr-004` (Dhanmondi,
`demo-br-002`), `dr_salma` = `demo-dr-005` (same branch), the other branch `demo-br-001`, a foreign
organization `02ada914-…`. Expected values printed once and then asserted:

```
foreign org=02ada914-c55a-4676-bac4-327975552c83  dr_anwar branch=demo-br-002  other branch=demo-br-001
anwar patients=56  salma patients=50  branch2 doctors=3  org doctors=14
salma-only patient=670f861e-…  anwar patient=5b237e42-…  salma appt=demo-appt-2026-12-08-005-04  anwar appt=demo-appt-2026-12-09-004-04
reference day 2026-11-30: anwar=2 salma=5 whole-branch=11
```

| Group | What it proves | Assertions |
|---|---|---|
| **P1** | 12 sign-ins through the browser origin resolve the expected role, organization and branch; `dr_anwar`'s token carries `demo-br-002` from the token, not the request | 13 |
| **P2** | An unset setting resolves to `own_profile_only` for `org_admin`, doctor and `super_admin` alike; the new route is `401` without a token and a non-disclosing `404` for a foreign organization | 11 |
| **P3** | A doctor, assistant, receptionist **and branch administrator** are all refused (`403`); unknown mode `422`; a foreign organization `404`; a missing field `422`; the stored value and the audit trail are untouched by every refused attempt | 9 |
| **P4** | Default mode: `dr_anwar` gets exactly one record — his own — with his own mobile intact; a branch filter cannot widen it; another branch's filter yields nothing; a colleague by name `0`, by id `404`; an other-branch doctor `404` | 12 |
| **P5** | The administrator's save takes effect: `200`, new value echoed, `updated_by` is the caller, re-read after the save, a brand-new login sees it, and it lives in `organizations.config` — **exactly one** organization carries the key, the other 420 are unchanged | 10 |
| **P6** | Exactly **one** audit row per real change, with `before → after`, the actor role, the actor id, the writing service, and the target; a no-op save is accepted and writes **no second row** | 8 |
| **P7** | Branch mode: every Dhanmondi doctor may now be listed and opened, but a colleague's mobile is blanked and flagged hidden, no other branch or organization appears, an other-branch doctor stays `404`, another branch still cannot widen the list, and editing a colleague is `403` | 15 |
| **P8** | Patient scope holds while branch mode is on: the doctor's patient total equals his appointment-linked patients (56), every patient in the page really has an appointment with him (`0` exceptions), a colleague-only patient is `404`, his own patient reads `200` | 6 |
| **P9** | Appointment, report, CSV, dashboard and queue scope: a day's list equals his own appointments (2 of the branch's 11 on 2026-11-30), a colleague's appointment `404`, the report and its CSV export carry no colleague, the dashboard roster is him alone, another branch `404` on dashboard and queue, his queue holds only his entries | 27 |
| **P10** | A doctor holds no branch authority: `POST` and `PATCH /branches` `403`; `GET /me/branches` lists exactly one branch; `GET /orgs/{id}/branches` returns names and codes with no doctor PII (an **observation**, recorded not asserted) | 4 |
| **P11** | No regression for the other roles: `org_admin`, `hq_admin`, `super_admin`, two `branch_admin`s and two receptionists each still see the whole 14-doctor directory with every mobile visible; the assistant sees exactly its assigned doctor (`demo-dr-002`); `dr_salma` in branch mode sees her own number and has `dr_anwar`'s blanked | 24 |
| **P12** | The agreed default is restored and holds: `own_profile_only`, `branch_directory_enabled=false`, `dr_anwar` back to one record, a colleague `404` again, the run having added **exactly two** audit rows (4 → 6) with the last recording the restore, one organization with the key, none touched | 11 |

Conventions confirmed live, exactly as the governance requires: **`404`, not `403`, for another tenant's or
another branch's record**; **`403`** for a role that genuinely lacks the capability (`org.manage`,
`branch.manage`, `doctor.*`); **one audit row per real change**, none for a no-op, none for a refused write.

Two items are worth calling out because they are easy to misread as defects:

* **`P5` line “updated_at is stamped [false]”** is a *pass*. On a first-ever save of a previously unset key
  there is no earlier timestamp to compare, so the assertion checks the provenance rule rather than the clock:
  with no prior audit row the field may legitimately be empty, and with a prior save it must be present. Both
  branches were exercised across the runs.
* **`P10` observation** — a doctor can read the organization's branch list (names and codes only). That is
  pre-existing behaviour outside DR-SCOPE-01's scope; it is recorded, not asserted, and it exposes no patient
  or doctor personal data.

---

## 6. Live browser verification — 27 assertions, 0 failures, `OVERALL: PASS`

A real Chromium (Playwright) drove the deployed frontend at `http://127.0.0.1:3100`, signing in through the
real login form with the shared demo password read from the gitignored `.env` (never echoed, never logged),
with the locale forced to English. Expected counts came from the database, not from constants: **3** doctors
in `dr_anwar`'s branch, **14** in the organization.

| Case | What the browser did | Result |
|---|---|---|
| **U1** | Administrator opens the settings screen; the stored mode is selected, the effective-experience sentence is shown, the last-changed stamp is shown, and **Save starts disabled** | 6 PASS |
| **U2** | Chooses `branch_directory_read_only` and saves: the button enables on change, the screen confirms the save, the described doctor experience changes, and **the choice survives a page refresh** | 5 PASS |
| **U3** | `dr_anwar` opens the directory in branch mode: the scope notice names the branch, he sees **3 of 3** branch doctors, a colleague's number reads **`Not shown`** (2 of 2), and no colleague number is exposed as a `tel:` link | 4 PASS |
| **U4** | The same doctor opens the settings screen: it is read-only, offers **no** save button, its mode radios are **disabled**, and the navigation does not offer the screen | 4 PASS |
| **U5** | Administrator restores `own_profile_only` from the screen; the described doctor experience reverts | 2 PASS |
| **U6** | `dr_anwar` in the default mode: told he sees only his own profile, **exactly one** record listed, no placeholder needed | 3 PASS |
| **U7** | Receptionist regression: the whole 14-doctor directory, no withheld number, and **no scope notice** | 3 PASS |

Screenshots (full page, on the host, `/tmp/drscope_shots/`):
`01_settings_own_profile_only.png`, `02_settings_branch_mode.png`,
`03_doctors_as_doctor_branch_mode.png`, `04_settings_read_only_doctor.png`,
`05_settings_restored.png`, `06_doctors_as_doctor_own_mode.png`, `07_doctors_as_receptionist.png`.

**The interface test changed real state, and that is disclosed.** U2 and U5 are genuine administrator saves
through the UI, so each run of the browser verifier writes **two** `doctor_directory_config.updated` audit rows
and flips the stored mode twice, ending where it started. Three runs were needed (the first to discover the
deployed copy's real test-ids, the second to prove the fixes, the third to prove the DB-derived counts); that
is **six** rows in total, all attributable to the same `org_admin`
`dc7e1fc2-4c68-4a79-9ed4-61d5bc25b5ac`:

| # | Time (UTC) | Transition |
|---|---|---|
| 1–2 | 09:59:05 · 09:59:19 | `own_profile_only → branch_directory_read_only` → `own_profile_only` |
| 3–4 | 10:01:03 · 10:01:16 | same pair (second API run) |
| 5–6 | 10:02:10 · 10:02:22 | same pair (third API run) |
| 7–8 | 10:06:33 · 10:06:44 | same pair (first browser run) |
| 9–10 | 10:08:42 · 10:08:49 | same pair (second browser run) |
| 11–12 | 10:10:12 · 10:10:19 | same pair (final browser run) |

The audit trail is append-only (`.clinerules` §3); these rows are not test scaffolding that may be tidied away,
they are the honest record of real administrator actions performed during verification. Every pair ends on
`own_profile_only`, so the mode the owner agreed is what the demo now runs.

**One test-quality defect found and fixed.** The first two runs asserted the receptionist's directory size
against a literal `14`. The final version derives it from the database
(`select count(*) from doctors where organization_id='demo-org-001' and status='active'` → 14) and prints
`14 vs 14 expected`, so the assertion can no longer pass by coincidence on a different dataset.

---

## 7. Service health, logs, and the absence of migration or seed activity

| Check | Result |
|---|---|
| `docker compose ps` | 10/10 services `Up` and healthy (db, identity, organization, patient, doctor, scheduling, appointment, queuing, audit, frontend) |
| Readiness on every published port | `:8110`–`:8117` and `:3100` all answering; `identity /health` **200**, frontend `/` **200**, `/doctor-directory-settings` **200** |
| Error-level log lines per application service (last 90 min) | **0** for each of identity, organization, patient, doctor, scheduling, appointment, queuing, audit, frontend |
| Application tracebacks | **none** |
| `alembic` / `upgrade` / `seed` / `migrat` in the service logs | **no lines** — nothing ran |
| Database container | not recreated; `db-1` kept its identity (`6b480ac016b8`) and its uptime through the rebuild |

**One honest footnote on the log.** The PostgreSQL container log does contain four `ERROR` lines at 09:47–09:48.
They are **my own read-only probe queries**, not application errors: I asked `organizations` for
`organization_id` (its key is `id`) and used the `jsonb` `?` operator on a `json` column without the
`config::jsonb` cast. Each was corrected immediately and re-run; they were superseded before the deployment
began, they are visible only because `psql` errors land in the container log, and they changed nothing. They
are recorded here rather than filtered out, because a log that is selectively quoted is not evidence.

---

## 8. Deviations, open items, and what this record does not claim

| Item | Status |
|---|---|
| `.clinerules` §14.3 deployment approval | The rebuild and container recreation were performed in this work package at the owner's express instruction for this session. They are **not** covered by commit/push authority, and no other configuration change was made under cover of it |
| No migration, schema change, seed, `.env` edit, database reset | **True and evidenced**: §2 gates, §4 counts, §7 logs |
| The verification scripts live on the host in `/tmp`, not in the repository | Deliberate: they are session tools that read the demo password from `.env` and write real configuration. They are described here in enough detail to be rebuilt, and their outputs are quoted verbatim. **They will not survive a reboot of `/tmp`**; the screenshots and both logs share that fate, which is why their contents are transcribed above |
| The 12 audit rows and the +34 total audit rows | **Real writes, disclosed, not removable** (§6). `audit_events` went 20,649 → 20,683: 12 configuration changes plus 22 sign-in/authorisation events across six verification runs. Nothing else in the database moved |
| API group **P10**'s observation (a doctor can read the organization's branch names/codes) | Recorded, out of scope, no PII |
| **P10** (the owner's own browser walk-through) | **Still outstanding — owner action.** This record substitutes machine execution for it, not the owner's judgement |
| **DV-6** (two "Uttara Branch" rows) | Unchanged, open |
| **D-8** (a live restore) | Not used; not needed |
| Anything ACCEPTED | **Nothing.** Acceptance is the Project Owner's, and this record does not anticipate it |

---

## 9. How to reproduce, and how to stop

Read-only first, always:

```bash
ssh shomonrobie@192.168.68.108
cd /home/shomonrobie/amsdp
git rev-parse HEAD                                     # expect 8d7f99b
docker compose ps                                      # expect 10/10 (healthy)
docker compose exec -T db psql -U amsdp -d amsdp -tAc "select version_num from alembic_version"
docker compose exec -T db psql -U amsdp -d amsdp -tAc \
  "select config::jsonb->'doctor_directory' from organizations where id='demo-org-001'"
```

The two verifiers print `OVERALL: PASS` and exit non-zero on any failed assertion; the browser one needs
`AMSDP_DEMO_PASSWORD` from `.env` (never echo it) and writes screenshots to `/tmp/drscope_shots/`. **Both
change the stored directory mode while they run and restore it at the end** — never point them at a
configuration you are not prepared to have flipped and restored, and never at a database you may not write to.

---

## 10. Evidence status (`.clinerules` §7)

| Level | Items |
|---|---|
| **IMPLEMENTED** | The corrections in `8d7f99b` — already recorded in register §69/§70 |
| **TESTED** | 152 live API assertions and 27 live browser assertions, both **`OVERALL: PASS`** in this tree, on this host, at `8d7f99b`. The unit/CI evidence for the same code remains as recorded in §69/§70 (38 + 28 backend tests, 752 frontend tests, build exit 0) |
| **VERIFIED** | Independent artefacts beyond the verifier's own exit code: the `doctor_directory` value read back from `organizations.config` through `psql`; the 12 audit rows read back with their transitions, actor and timestamps; `alembic_version` unchanged; whole-database counts identical before/after the rebuild; 0 error lines across nine service logs; 7 full-page screenshots |
| **ACCEPTED** | **Nothing.** Acceptance is the Project Owner's |

---

## 11. Governance and skill compliance (`.clinerules` §6)

**Domains touched** (§4 routing): deployment/infrastructure (Docker, ports, host), multi-tenant data
(`organization_id`, `organizations.config` JSON), authentication and RBAC (role denials, token-derived
branch), and reporting/audit (append-only trail, denial recording).

**Governance documents applied, and how:**

* `.clinerules` §13 — environment and database access: the only database read/written is the Ubuntu host's
  `amsdp`, reached through `docker compose exec -T db psql`, never a Windows-local instance; `127.0.0.1:5433`
  on Windows was not used as evidence of anything. §13.4's read-only discovery commands were used before each
  act. §13.5 was honoured: nothing destructive was run, no test database was created, no role or credential
  changed.
* `.clinerules` §3 — non-negotiables: no secret echoed (`AMSDP_DEMO_PASSWORD` read inside the host process
  and never printed); access enforced server-side and proven so (P3 refuses even a **branch** administrator);
  cross-tenant access `404`, not `403` (P2, P4, P7, P9); `organization_id` remains the only tenant key; audit
  append-only (§6); denials recorded and none silently swallowed.
* `.clinerules` §7 — evidence standard: IMPLEMENTED/TESTED/VERIFIED/ACCEPTED kept separate above.
* `.clinerules` §14 — Git authority: publication only; the deployment was executed under the owner's
  instruction for this session and is recorded as such (§8).
* `docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md` §8 — the exact browser checks this
  run performs, and the expectation that `dr_anwar`'s queue board is legitimately empty on the current demo
  data (observed, not treated as a defect).
* `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` — P-DRS-1…P-DRS-3 as implemented and now
  live, including the default the demo is left on.
* `backend/common/permissions.py` was **not** modified by this work package; no capability was added, removed
  or granted during verification.

**Skills:** **none installed** in this workspace (`.clinerules` §5). No skill was used and none is claimed; the
governance documents above were the governing material.

**Deviations:** (1) the deployment itself is an owner-authorised act outside commit/push authority (§8);
(2) the verifiers are session tools in `/tmp`, not repository artefacts (§8); (3) the one test-quality defect
(`14` hard-coded, now DB-derived) was found during the run and fixed within it (§6).

**Unavailable / not applicable:** no installed skill package; no CI gate was relied upon for this record (the
host is not a CI runner), and no claim of a CI pass is made here.

---

## 12. Where this is recorded

* **This document** — `docs/deployment/AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md`
  (new; the `deployment/` folder per `.clinerules` §11).
* **Register** — `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§71**, which summarises this run
  and links here.
* **Docs Index** — `docs/governance/AMSDP_Docs_Index_V1.0.md`, a new `deployment/` row and **Revision 113**.
* **Not changed:** the DR-SCOPE-01 security report, the decision record and the roadmap. Nothing in them was
  falsified by this run; §8's browser checks were executed, which the report already anticipated. No historical
  document was moved, renamed, rewritten or deleted (`.clinerules` §11).





