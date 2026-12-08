# AMSDP — O-P3A6-17 Range Deployment and Live Verification Record (V1.0)

> **Work package:** received as **O-P3A6-17** (see §1.1 — the register already assigns that label to a
> different gap; the collision is recorded as an open item, not silently resolved here).
> **What it is:** the execution of the deployment checklist published in
> `docs/deployment/AMSDP_O_P3A6_16_Deployment_Readiness_and_O1_Route_Verification_V1.0.md` — three
> published work packages (**R-1**, **O-P3A6-15 / D-3**, **R-2**) carried to the Ubuntu development/demo
> host, plus read-only live verification of the O-1 announcement contract and the voice-pack screen.
> **Authority:** `.clinerules` **§15** (standing routine development deployment), with **§14**
> (publication) satisfied before deployment began and **§13.5** (data safety) governing every database act.
> **Date:** 2026-12-08 · **Host:** `192.168.68.108`, `/home/shomonrobie/amsdp` · **Branch** `hackathon-mvp`
> **Written to:** `docs/deployment/` (`.clinerules` §11 — subject match, file newly created, destination
> collision checked first; nothing moved, renamed or deleted, so **no migration-manifest entry is due**).

---

## 1. Scope, and the boundaries it did not cross

### 1.1 The work-package label, and a collision stated rather than smoothed over

This deployment was commissioned under the label **O-P3A6-17**. In
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (risk table, line 8506) that same label is already
attached to a *different* item: *"The server accepts up to **250** assets; the terminal refuses more than
**60** clips and falls back, with no warning to the publisher — **O-P3A6-17**."*

Two different things cannot both be O-P3A6-17 without a decision, and inventing a different number for the
owner's instruction would be worse than recording the clash. Therefore:

- this record **uses the label it was given**;
- it states plainly that **the >60-clip disclosure gap is untouched** by this work — nothing here reads,
  validates or changes clip counts, the 250-asset limit or the terminal's 60-clip fallback; and
- it raises the collision as an **open item (O-1, §8)** for the Product Owner to ratify: either this
  deployment takes a new label, or the existing risk row is renumbered.

No claim in this document depends on which resolution is chosen.

### 1.2 What was actually deployed

14 commits, `c251b6e..ab94dc4`, carrying three published work packages and their documentation. The four
most recent:

| Commit | Subject |
|---|---|
| `f9b74fe` | R-2: the queue records the facility's resolved language, not the terminal's claim |
| `8cb90b5` | docs(queue): record the R-2 implementation SHA in register ¶115 and Docs Index Revision 161 |
| `158566b` | docs(deployment): execute the nine R-2 route tests and add the O-P3A6-16 deployment checklist |
| `ab94dc4` | docs(deployment): cite the O-P3A6-16 publication SHA in the readiness record (follow-up) |

R-1 and O-P3A6-15 / D-3 were published earlier and sit inside the same range.

### 1.3 What was deliberately **not** done

Under `.clinerules` §15.3 these need their own approval every time and were not approved here, so they did
not run:

- **No migration, no seed, no reset, no restore, no drop, no truncate.** The range contains no Alembic file;
  the database revision is unchanged (§6.5).
- **No business-record change.** No organization, branch, staff, doctor, patient, appointment, schedule or
  queue row was created, edited, deactivated or reassigned.
- **No live announcement, no queue transition, no voice-pack upload.** The upload screen was driven to a
  *disabled submit* and stopped there; every non-`GET` request the browser attempted was aborted by the
  probe and logged (§6.4) — the count was zero in every run.
- **No `.env`, credential, SSH-key or host-configuration change.** No secret was printed, logged, copied
  into a file or committed. The only credential use was an API login, whose password was read from the
  product's own demo-credentials document into a process variable.
- **No volume, network or destructive Docker operation.** No `down -v`; `amsdp_pg_data` untouched.

---

## 2. The approved source, and the state it was taken from

Verified on the Windows workstation **in this session**:

| Check | Result |
|---|---|
| Local `HEAD` | `ab94dc46449c995fccb5416e46b3041e77a0e4d8` |
| Local branch | `hackathon-mvp` |
| `git ls-remote origin hackathon-mvp` | `ab94dc46449c995fccb5416e46b3041e77a0e4d8` — **equal to local HEAD** |
| Deployed artifact | built from that tree only; **no uncommitted file reached the host** |

**The Windows working tree is not clean, and that is recorded rather than tidied.** It carries the Product
Owner's in-flight public-website work — modified `frontend/components/AppShell.js`,
`frontend/components/ui/Alert.js`, `frontend/lib/auth.js`, `frontend/pages/_app.js`,
`frontend/pages/index.js`, and untracked `frontend/pages/login.js`, `frontend/pages/public/`,
`frontend/components/public/`, `frontend/lib/public/`, `frontend/styles/public.css`,
`frontend/tests/public-site.test.mjs`, plus three untracked owner documents and the stray repository-root
artefact already recorded in register ¶115–¶116. **None of it was staged, committed or deployed** — the host
received the committed `ab94dc4` tree, which is why §6.4 verifies the session contract against `ab94dc4` and
not against the working copy.

**Publication note (appended after publication, so the record stays runnable by a reader).** This report was
published as **`bdeda9c`**, with a documentation-only follow-up **`6f46c4a`** that cites it (a commit cannot cite
itself), plus the note you are reading. Both follow-ups touch **`docs/` only** — no application file, image,
service or database. Consequently `origin/hackathon-mvp` now sits **ahead of `ab94dc4`**, while the host
deliberately stays at **`ab94dc4`**, the revision whose nine images are running. That is not drift: moving the host
forward would re-label code that nothing rebuilt, so the host is left where the running artefacts were built from.

---

## 3. The backup, taken before anything on the host changed

`.clinerules` §15.4 C requires a verified backup before a redeploy, and says: **if verification fails, do
not deploy.**

| Item | Value |
|---|---|
| Procedure | `_tools/pg_backup.sh` (the established procedure of record) |
| Archive | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261208-180434.sql.gz` |
| Size | **1,814,911 bytes** |
| Written | 2026-12-08 18:04:35 +0600 |
| Integrity | `gzip -t` → **OK** (exit 0) |
| SHA-256 | `4f9e054bbc86a98b041f71be0de3a667582ce8895fa7e9db8d0ab7ed589e1fbe` |
| Location | `/home/shomonrobie/amsdp-backups/` — **outside the Git working tree**, so it cannot be staged, committed or published by accident |

The target database identity was confirmed as `amsdp` before the dump. No connection string or password is
reproduced here (`.clinerules` §3, §12).

---

## 4. Reconciling the host — fast-forward only

| Step | Evidence |
|---|---|
| Host before | `c251b6ee10609b3e859bb772c771d61ae0ba76eb` |
| Host after | `ab94dc46449c995fccb5416e46b3041e77a0e4d8` — read **on the host** with `git rev-parse HEAD` |
| Method | `git merge --ff-only` after transferring the published objects as a **Git bundle** |
| Integrity | the bundle hash was compared on both sides and matched before it was applied |
| Range | 14 commits, `c251b6e..ab94dc4`, no deletions, **no Alembic file in the range** |
| Preserved, untracked | `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` — all three still present after the deployment (`git status --porcelain` on the host lists exactly these three) |
| Destructive Git commands | none: no `reset --hard`, no `clean`, no rebase, no force-push |

**Deviation D-1 (transport).** The range was carried as a Git bundle over the existing SSH access rather than
fetched from `origin` on the host. The published commit is the same object either way, and the bundle hash
made the transfer verifiable end-to-end; the deviation is disclosed because §15.4 B describes a fetch.

---

## 5. Build and deploy — the nine affected services, and only those

The readiness record (O-P3A6-16 §5.1) established that `common/` reaches **all eight backends**, so the
affected image set is **nine**, not the one or two a reader might expect from "R-2 is a queuing change".

| Service | New image ID | Image created |
|---|---|---|
| `appointment` | `ce8b1ec17f3a` | 2026-12-08 18:07:58 |
| `audit` | `7ec25b217fc1` | 2026-12-08 18:07:58 |
| `doctor` | `202d08fcd1a5` | 2026-12-08 18:07:58 |
| `identity` | `8391ec15fdf3` | 2026-12-08 18:07:58 |
| `organization` | `0b9308d3ff8e` | 2026-12-08 18:08:00 |
| `patient` | `d7d426d44018` | 2026-12-08 18:07:58 |
| `queuing` | `749c951f765b` | 2026-12-08 18:08:00 |
| `scheduling` | `2fb3564d1576` | 2026-12-08 18:07:58 |
| `frontend` | `984659ad8a0d` | 2026-12-08 18:10:15 |

All nine builds succeeded. The nine services were then recreated by a **targeted Compose invocation naming
those services with `--no-deps`**, so nothing else was dragged along:

| | Result |
|---|---|
| Recreated | the nine application services above, started 2026-12-08T12:13:40Z (frontend 12:13:57Z) |
| **Not** recreated | `amsdp-db-1` — started **2026-12-03T09:01:15Z**, five days earlier, so it was never touched |
| Other containers on the host | none running that are not part of the `amsdp` project |
| Data operation during deploy | none — no migration, no seed, no cleanup |
| Restart counts after deploy | **0** for all ten containers |

---

## 6. Verification (read-only, and enforced as read-only)

### 6.1 Infrastructure health

| Service | Host port | `/health` | `/ready` | Health status | Restarts |
|---|---|---|---|---|---|
| `identity` | 8110 | 200 | 404 (no such route) | healthy | 0 |
| `organization` | 8111 | 200 | 404 | healthy | 0 |
| `patient` | 8112 | 200 | 404 | healthy | 0 |
| `doctor` | 8113 | 200 | 404 | healthy | 0 |
| `scheduling` | 8114 | 200 | 404 | healthy | 0 |
| `appointment` | 8115 | 200 | 404 | healthy | 0 |
| `queuing` | 8116 | 200 | 404 | healthy | 0 |
| `audit` | 8117 | 200 | 404 | healthy | 0 |
| `frontend` | 3100 | 200 (`/`) | — | healthy | 0 |
| `db` | 5433 | — | — | healthy | 0 |

`organization` answers `{"status":"ok","service":"organization"}`. The `/ready` 404 is an observation, not a
defect: this revision exposes `/health`, and the Compose healthchecks use it.

### 6.2 Route liveness through the frontend's own origin

| Request | Result | Meaning |
|---|---|---|
| `GET /api/v1/orgs/demo-org-001/announcement-pack` **without a token** | **401** | the O-1 surface fails closed for anonymous callers |
| `GET /voice-packs` | **200** | the voice-pack screen route is served |
| `GET /queue` | **200** | the terminal route is served |
| `GET /settings/voice-packs` | **404** | **corrected assumption** — see deviation **D-3**; the screen's entry point at this revision is `/voice-packs`, and no `/settings/voice-packs` page exists |

### 6.3 O-1 announcement contract — API probe, **17 / 17 checks passed**

Probe: `var/op17/o1_api_readonly.py` (gitignored), executed on the host as `/tmp/op17/o1_api_readonly.py`;
raw output preserved at `var/op17/o1_host.json`. Every call was a `GET`; no token was printed.

| # | Check | Observed |
|---|---|---|
| 1–2 | `org_admin` and `receptionist` authenticate | `org_admin` @ `demo-org-001` / `demo-br-hq`; `receptionist` @ `demo-org-001` |
| 3 | pack route refuses an anonymous caller | **401** |
| 4 | pack route answers a `queue.view` caller | **200** |
| 5 | answer carries **exactly** the five O-1 fields | `language`, `language_attestation`, `sources`, `voice_packs`, `warnings` |
| 6 | resolved language is supported | `bn` |
| 7 | `language_attestation` present and signed-shaped | **3 segments**, 239 characters |
| 8 | no catalogue or configuration history leaks | the same five fields only |
| 9 | two different callers resolve the **same** language | `org_admin` `bn` = terminal read `bn` |
| 10 | the same voice-pack mapping for both | `{"bn": null, "en": null}` |
| 11 | `sources` records where each language resolved from | `{"bn": "none", "en": "none"}` |
| 12 | warnings are reported, not hidden | `no_voice_pack` for **both** `bn` and `en`, `source: builtin` |
| 13 | configuration screen answers `org_admin` | **200** |
| 14 | screen resolves the same language as the terminal read | `resolved: bn`; `organization: {}`; `platform.language: bn` |
| 15 | the three precedence levels stay apart | `organization`, `platform`, `resolved` |
| 16 | configuration screen stays closed to a `receptionist` | **403** |
| 17 | an org the caller does not own | **404**, non-disclosing |

Checks 12 and 14 are the ones worth reading twice: the environment holds **no voice packs**, so the API does
not pretend a clip exists — it reports the built-in fallback and warns, per language, instead of silently
substituting one.

### 6.4 The voice-pack screen, in a real browser — **18 / 18 checks passed**

Probe: `var/op17/ui_verify.py`, executed on the host with Playwright + Chromium; raw output at
`var/op17/ui_host.json`. **Read-only was enforced, not promised:** a Playwright route handler aborts every
non-`GET`/`HEAD`/`OPTIONS` request and records it, so a hidden write would have failed and been listed. The
only two `POST`s in the whole exercise were the `/api/v1/staff/login` calls made with `urllib` **outside** the
browser, before any page opened.

Session construction is faithful to the deployed revision: `git grep` at `ab94dc4` shows
`frontend/pages/index.js:13–14` writing `amsdp_token` **and** `amsdp_user` (the server's own `user` object)
into `sessionStorage`, so the probe seeds exactly those two keys plus `locale` — no invented user, no
fabricated role, no client-side permission.

| Group | Check | Observed |
|---|---|---|
| `org_admin` | Voice Packs page loads | `/voice-packs` rendered |
| | upload tab is offered to an authorised admin | 1 tab |
| | upload form renders, with **every** documented field | `missing: []` |
| | role/digit completeness panel renders | four phrases + ten digits; `Token-number lead-in: missing`, `No room: missing`, `Digits: 0…9` |
| | a chosen clip is listed with its own verdict | `bad-clip.mp3`, 64 bytes, `SHA-256: f5a5fd42d16a…`, *"The file name matches no announcement role"* |
| | validation messages render for an unusable draft | pack id, voice name, description, personality and clip problems, each with a stable code (`pack:invalid_id`, `pack:missing_voice_name`, …) |
| | submit stays disabled while the draft is incomplete | disabled |
| | no write request left the page | `blocked: []` |
| `receptionist` | upload tab withheld | count **0** |
| | no upload form reachable | absent |
| | the library itself stays closed | the page renders the nav shell only, with no library heading |
| | no write request left the page | `blocked: []` |
| terminal | queue terminal loads under both UI locales | `en`, `bn` |
| | the terminal reads the announcement pack over `GET` | true under both locales |
| | **the operator UI locale does not change the announcement language** | `en` → `bn`, `bn` → `bn` |
| | the terminal's read carries the attestation | true under both locales |
| | no announcement or queue write was attempted | `blocked: []` under both |

The bolded row is the deployed proof of the contract R-2 exists to guarantee: **the *operator's* interface
language is not the *facility's* announcement language**, and the read that establishes it is attested.

**Deviation D-2 (a failed first attempt, kept on the record).** The first browser run did not render the page:
the probe seeded `amsdp_token` + `locale` only, and the guard's `getUser()` also reads `amsdp_user`, so it saw
no identity. That run produced a traceback, not a pass, and it is reported because a probe that never failed
is a probe nobody checked. A second correction followed: demanding `vp-heading` for a `receptionist` was a
wrong assertion, not a defect — that role legitimately receives the refusal panel (`CONFIG_ROLES` at
`ab94dc4` is `['super_admin', 'org_admin']`). The 18/18 above is the result after both corrections.

### 6.5 Database — unchanged revision, and every change accounted for

| Check | Result |
|---|---|
| `alembic_version.version_num` | **`d1a4c7e92b38`** — identical to the pre-deployment read; **no migration ran** |
| `current_database()` | `amsdp` |
| `login_attempts` | **0** — the probe's four logins did not write login-attempt rows |
| Record counts after deployment | below |

| Table | Count |
|---|---|
| `announcement_deliveries` | 7 |
| `appointments` | 2389 |
| `audit_events` | **21174** |
| `branches` | 268 |
| `doctors` | 605 |
| `login_attempts` | 0 |
| `organizations` | 421 |
| `patients` | 2994 |
| `platform_audit_events` | 0 |
| `queue_entries` | 54 |
| `schedules` | 17 |
| `staff_users` | 1748 |
| `voice_packs` | 0 |

**The audit count moved, and the movement is fully explained.** Splitting the append-only trail at the
deployment instant (`2026-12-08 12:13:00Z`) gives **21 170 rows before, exactly 4 after**, and all four are
`request.denied`:

| Timestamp (UTC) | Actor role | Recorded target |
|---|---|---|
| 12:31:35 | `receptionist` | `GET /api/v1/orgs/demo-org-001/announcement-config` |
| 12:31:35 | `org_admin` | `GET /api/v1/orgs/{redacted}/announcement-pack` |
| 12:32:58 | `receptionist` | `GET /api/v1/orgs/demo-org-001/announcement-config` |
| 12:32:58 | `org_admin` | `GET /api/v1/orgs/{redacted}/announcement-pack` |

Two pairs, because the O-1 probe was run twice; each run performs the two deliberate refusal checks, and
`.clinerules` §3 requires denials to be **recorded, never silently swallowed**. So the deployment added zero
business rows and four audit rows that exist *because fail-closed behaviour was tested on purpose*. That the
denial record itself stores the foreign organization as `{redacted}` rather than its id is worth noting: the
record of a refusal does not become the disclosure the 404 was avoiding.

### 6.6 Voice-pack storage survives the recreate, and is writable

| Check | Result |
|---|---|
| Mount | `bind /home/shomonrobie/amsdp-voice-packs -> /var/voice-packs`, `rw=true` — **identical** before and after |
| Contents | **0 files** (no pack has been uploaded yet) |
| Writable | a zero-byte probe file was created and immediately removed; `write=OK` |

**Deviation D-5 (disclosed).** That write test is a write to the pack root and the only write this work
package made to persistent storage. It created no pack, touched no owner file, and the file was deleted in the
same command; the directory's mtime moved as a result.

### 6.7 The environment is provably all-default

This matters because "language resolves to `bn`" proves nothing if someone had configured `bn`:

| Query | Result |
|---|---|
| organizations carrying a `language` override | **0** — of 421 organizations, none has the key |
| `announcement_platform_config` rows | **0** |
| `voice_packs` rows | **0** |

The resolved `bn` in §6.3 is therefore the **built-in default** reached through the real precedence chain,
with `sources` reporting `none` and warnings reporting `no_voice_pack`. No configuration was created to make a
test pass.

---

## 7. Deviations, corrections and things that went wrong

| # | What | Disposition |
|---|---|---|
| **D-1** | Objects were carried as a **Git bundle** over SSH instead of `git fetch` on the host | §15.4 B describes a fetch; the deployed commit is identical and the bundle hash verified both sides. Disclosed, not hidden |
| **D-2** | The **first browser run failed** — the probe seeded `amsdp_token` + `locale` but not `amsdp_user`, so the page guard saw no identity and rendered nothing | Corrected; a second wrong assertion (demanding the library heading for a role that is legitimately refused it) was also corrected. Both are recorded in §6.4 rather than edited away |
| **D-3** | This record **corrects an earlier assumption** that `/settings/voice-packs` served the screen; at `ab94dc4` it is **404** and the screen lives at `/voice-packs` (200, and rendered in the browser) | No code change; the earlier statement is superseded by this one |
| **D-4** | The **Windows working copy is not the deployed code.** Reading `frontend/lib/auth.js` locally reflects the owner's uncommitted work, so the session contract was re-checked against the deployed commit with `git grep … ab94dc4` | Confirmed: `frontend/pages/index.js:13–14` at `ab94dc4` writes the same two keys the probe seeds |
| **D-5** | A zero-byte write-test file was created and deleted in the **voice-pack pack root** | No pack, no owner file, no business record affected; disclosed in §6.6 |
| **D-6** | `audit_events` grew by **4** during verification | Not a leak or a defect: four `request.denied` rows produced by the deliberate refusal checks, split 21 170 / 4 at the deployment instant (§6.5) |
| **D-7** | The **work-package label `O-P3A6-17` is already in use** in the register's risk table for the >60-clip disclosure gap | Raised as open item **O-1** (§8); the gap itself is untouched by this work |

Nothing in this list was repaired by touching the host, a document owned by the Product Owner, or the
audit trail. The audit rows above are **append-only history of my own probes** and were left exactly where
`.clinerules` §3 requires them: recorded.

---

## 8. Evidence grade, and the open items

Grading follows `.clinerules` §7 — *implemented*, *tested*, *verified*, *accepted* are four different things.

| Claim | Grade | Independent artefact |
|---|---|---|
| `ab94dc4` is deployed on the host | **VERIFIED** | `git rev-parse HEAD` read **on the host**; all nine images built from that tree |
| The nine application services run the new images | **VERIFIED** | `docker compose ps` image IDs + `docker inspect` start times |
| PostgreSQL was not recreated and holds the same data | **VERIFIED** | container started 2026-12-03; `counts`/revision re-read on the host; 21 170 / 4 audit split |
| The O-1 announcement contract behaves as published | **VERIFIED** | 17/17 API checks + the terminal's browser read under both UI locales |
| The voice-pack screen honours role gating in a real browser | **VERIFIED** | 18/18 browser checks, with non-`GET` requests aborted and counted |
| Everything is healthy | **VERIFIED** | ten containers healthy, **0** restarts, logs clean of errors |
| A **live announcement** actually plays with the right voice | **NOT VERIFIED** | no announcement was made; that writes business records and needs its own approval (§15.3) |
| A **voice-pack upload** succeeds end to end against the live API | **NOT VERIFIED** | the screen was driven only to a *disabled submit*; no `POST` left the browser |
| The **>60-clip gap** is addressed | **NOT VERIFIED — untouched** | no code in this range reads or changes that limit |
| Product Owner acceptance | **NOT ACCEPTED** | awaiting the owner |

**Open items raised by this work.**

- **O-1** — ratify or renumber the **`O-P3A6-17` label collision** (§1.1, D-7). No functional consequence;
  a traceability consequence.
- **O-2** — the raw probe JSON (`o1_host.json`, `ui_host.json`) lives under **gitignored `var/op17/`** (and
  `/tmp/op17/` on the host), matching the existing `var/drwork0X` convention. This document quotes the values,
  but the machine-readable copies are **not in the repository**; publishing them would need a decision on
  storing probe output in `docs/`.
- **O-3** — `/ready` is not a route on any backend (404). Harmless — Compose healthchecks use `/health` — but
  the honest status is *"health endpoint only"*, not *"health and readiness"*.


---

## 9. Governance and skill compliance (`.clinerules` §6)

**Documents read for this work (paths as opened in this session).**

| Document | Why |
|---|---|
| `.clinerules` §3, §7, §11, §13, §14, §15 | non-negotiables, evidence standard, docs placement, data safety, publication, deployment authority |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | §12 step 3 — navigation index, consulted before planning |
| `docs/deployment/AMSDP_O_P3A6_16_Deployment_Readiness_and_O1_Route_Verification_V1.0.md` | the checklist this record executes; §5.1's nine-service finding |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | work-package traceability; **line 8506 — the label collision** |
| `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md`, Amendment A-2 | procedure of record for the deployment |
| `docs/demo/AMSDP_Demo_Credentials_V1.0.md` | credential **source only**; nothing quoted (§3, §12) |
| `backend/organization/announcement_config.py`, `backend/common/models.py`, `backend/common/auth.py` (as read on the host at `ab94dc4`) | the contract being verified |
| `frontend/pages/index.js`, `frontend/pages/queue.js`, `frontend/pages/voice-packs.js`, `frontend/lib/voice-pack-admin.js` | session contract and screen structure, checked **at the deployed commit** (D-4) |

**Skills: none applied, and none claimed.** `.clinerules` §5 records that no skill package is installed in
this workspace. The §4 routing table's rows for *Docker, deployment, infrastructure* and *Audit / data
integrity* therefore resolve to governance documents rather than a skill, exactly as the table directs. No
skill use is reported here because none occurred.

**Domain routing applied.** *Docker/deployment/infrastructure* → §15 + runbook A-2. *Multi-tenant data /
database integrity* → §13.5 + Business Rules §4–6 (no data changed, so the scope was exercised only as a
read). *Audit* → §3 (denials recorded, trail append-only). *Documentation output* → §11/§12 (this file,
`docs/deployment/`, collision-checked, nothing moved).

**Commands run against the live host were read-only**, with three disclosed exceptions, each named in §7:
the backup (§3), the zero-byte writability probe (D-5), and the four denial audit rows the fail-closed checks
produced on purpose (D-6). No `POST`/`PUT`/`PATCH`/`DELETE` reached the application API; the probe's own
browser aborted and counted any attempt (`blocked: []`).

**Evidence standard.** The verification statements above are graded in §8 against independent artefacts, not
against this narrative. Nothing here is marked ACCEPTED.

---

## 10. Where this leaves the work, and what is *not* authorised by it

**Status: DEPLOYED and VERIFIED, not ACCEPTED.**

- Deployment of `ab94dc4` to `192.168.68.108` is complete and independently verified (§4, §6.1, §6.5).
- The O-1 announcement contract is verified live, read-only, **17/17**; the voice-pack screen and its role
  gating are verified in a real browser, **18/18** (§6.3, §6.4).
- No migration, no seed, no business-record change, no credential or configuration change, no volume
  operation (§1.3, §6.5).
- Routine rollback remains available by the documented application code/image procedure. **A database restore
  is not part of any automatic rollback** (§15.4 F).

**Explicitly not authorised by this record:** running a migration or seed; creating, editing or deleting
business records; retiring the stray Uttara branch; the proposed D-PICK-1 status change; uploading a real
voice pack; speaking a live announcement; changing `.env`, credentials or SSH access. Each needs its own
approval (§15.3).

**Suggested next steps, for the Product Owner to choose between:** accept this record and close O-P3A6-17
with the label collision resolved; or authorise a single, explicitly scoped live announcement in a demo branch
to move *"an announcement actually plays with the resolved voice"* from NOT VERIFIED to VERIFIED; or leave the
environment exactly as it is — it is currently all-default, healthy and untouched.

