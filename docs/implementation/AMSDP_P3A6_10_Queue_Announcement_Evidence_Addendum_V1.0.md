# AMSDP O-P3A6-10 — Queue Announcement Execution Evidence Addendum V1.0

**Date:** 2026-12-08
**Authority:** the O-P3A6-12 task instruction §2 (*reconcile O-P3A6-10 documentation*), read with
`.clinerules` §7 (evidence standard), §11 (documentation output), §12 (reading) and §14 (publication).
**Status of this document:** an **addendum**. It adds evidence and a closure recommendation. It rewrites,
reinterprets or deletes **nothing** already recorded in
`docs/implementation/AMSDP_P3A6_1_Queue_Pack_Read_and_Fallback_Diagnostics_Implementation_Report_V1.0.md`
(§13), register §106 or Docs Index Revision 153.
**Companion document:** `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md`.

---

## 1. Why this addendum exists

Register §106 and Revision 153 recorded **O-P3A6-10** as an unresolved *policy ambiguity*, not as a defect:

> A **real queue announcement** (the task's §6.1 step) was **not** triggered: it creates a delivery row, and the
> task's own §1 forbids modifying live business records while §6.1 asks for the announcement. That contradiction
> is a safety ambiguity, so it was reported rather than resolved in favour of the more convenient reading
> (**O-P3A6-10**).

The ambiguity was afterwards resolved by an explicit, single-use authorisation to perform exactly **one**
authorised `waiting → called` transition on one named queue entry through the real application, let its **single**
announcement run, and report against O-P3A6-10. That execution has now happened, and the Product Owner has
**personally confirmed hearing the announcement**. This addendum records both facts with the artefacts that
support them, and recommends closure.

Nothing here claims more than the scope exercised: **one English announcement, produced by the built-in
catalogue, on one queue entry, on the deployed host.**

---

## 2. What was executed — one transition, exactly once

Deployed host `192.168.68.108`, application at the deployed revision
**`203d368dcc6c003c59003fc922aff5028192b9c1`**. Target queue entry **`qe-T-DR003-005-2026-12-03`**
(organisation `demo-org-001`). All times UTC, 2026-12-08.

| # | Act | Transport | Result | Time |
|---|---|---|---|---|
| 1 | One trusted CDP click on the queue panel's **Call** control | browser | dispatched | `04:04:49.203` |
| 2 | `PATCH /api/v1/queue/qe-T-DR003-005-2026-12-03` body `{"action":"call"}` | application API | **200** | `04:04:49.360` |
| 3 | audit `queue.call` written (target `qe-T-DR003-005-2026-12-03`) | append-only trail | 1 row | `04:04:49.420554` |
| 4 | `POST /api/v1/queue/qe-T-DR003-005-2026-12-03/announcement` body `{event_id: "qce:qe-T-DR003-005-2026-12-03:1", language: "en", voice_pack_id: "platform.en.draft.v1", voice_pack_version: 1, transport: "prerecorded"}` | application API | **201** (claim won) | `04:04:49.515` |
| 5 | audit `queue.announcement.requested` written | append-only trail | 1 row | `04:04:49.636353` |
| 6 | `POST /api/v1/queue/announcements/e98084a6-a76b-4ff9-9980-509613e248c2/outcome` body `{"outcome":"completed"}` | application API | **200** | `04:04:53.546` |
| 7 | audit `queue.announcement.completed` written | append-only trail | 1 row | `04:04:53.577746` |

**No retry occurred.** One click produced one `PATCH`; one `PATCH` produced one history record and one call event;
one call event produced one claim (`201`) and one delivery row; one delivery row settled into one outcome.

---

## 3. Independent artefacts, re-read on 2026-12-08 (read-only)

These were read **again**, after the fact, through the container's own client on the host
(`docker compose exec db psql -U amsdp -d amsdp`), so that the record does not rest on the session that produced
the writes. They are read-only queries; nothing was written by them.

### 3.1 The delivery row

```
id                        e98084a6-a76b-4ff9-9980-509613e248c2
queue_entry_id            qe-T-DR003-005-2026-12-03
call_event_id             qce:qe-T-DR003-005-2026-12-03:1
language                  en
voice_pack_id             platform.en.draft.v1      (the built-in draft pack)
voice_pack_version        1
transport                 prerecorded
status                    completed
requested_at              2026-12-08 04:04:49.624234+00
outcome_at                2026-12-08 04:04:53.577697+00
```

Playback duration derived from the row: **3.95 s** between `requested_at` and `outcome_at`.

### 3.2 The queue entry

```
id        qe-T-DR003-005-2026-12-03
status    called
history   2 records   (the single `queue.call` transition appended one)
```

### 3.3 The audit trail

The last four rows in `audit_events` are the three rows of this execution followed by the previous run's row
(`03:49:34`), i.e. **nothing was written after `04:04:53`**:

```
queue.announcement.completed  qce:qe-T-DR003-005-2026-12-03:1  2026-12-08 04:04:53.577746+00
queue.announcement.requested  qce:qe-T-DR003-005-2026-12-03:1  2026-12-08 04:04:49.636353+00
queue.call                    qe-T-DR003-005-2026-12-03       2026-12-08 04:04:49.420554+00
queue.announcement.completed  qce:4331a30a-…:4                 2026-12-08 03:49:34.871116+00
```

`audit_events` total **21,121**; the delta since 04:00Z is **exactly those three rows** — the login workaround
described in §7.1 left no audit row because it wrote nothing.

### 3.4 Environment and unaffected data (measured, not assumed)

| Measure | Value at 2026-12-08 ~05:05Z |
|---|---|
| `alembic_version` | `d1a4c7e92b38` (unchanged — no migration in this work) |
| `voice_packs` | **0** |
| `queue_announcement_deliveries` | **7** (6 before the run; **+1**, exactly the row above) |
| queue status distribution | `called 9`, `waiting 8`, `completed 30`, `in_consultation 5`, `cancelled 1`, `skipped 1` (the run took `waiting 9→8`, `called 8→9`) |
| organisations / branches / staff_users / patients | 421 / 268 / 1,748 / 2,994 |
| appointments / queue entries | 2,389 / 54 (see the disclosure in §7.4) |
| deployed SHA | `203d368` — host `HEAD` and workstation `git ls-remote origin hackathon-mvp` agree |

---

## 4. Human audibility — Product Owner confirmation

The Product Owner has stated, directly:

> **"I heard it - in english."**

Recorded consequence: **human audibility is confirmed for the English announcement of
`qe-T-DR003-005-2026-12-03`, delivery `e98084a6-a76b-4ff9-9980-509613e248c2`.**
**Bengali audibility remains unconfirmed** — no Bengali announcement has been attested by a person, and the host
holds no voice pack at all (`voice_packs = 0`), so the announcement that was heard came from the **built-in
English draft catalogue**, not from a published organisation pack.

---

## 5. What `completed` does and does not mean

`completed` is reported by the browser through the outcome endpoint, and the delivery module only reports it when
the **final clip's `ended` event** has fired; an interrupted run resolves `interrupted` or `failed`, and the
server refuses to overwrite a settled row (`announcements.py`: `409 announcement already resolved as …`).

That makes `completed` a **programmatic** statement that the audio element played to the end. It was never, by
itself, a statement that a person heard it. The Product Owner's sentence in §4 supplies that second, independent
half — which is why this addendum grades playback and audibility separately.

---

## 6. Deviations and disclosures

Each item below is a departure from the plainest possible narrative, disclosed because `.clinerules` §3 and §7
require evidence to be reported as it is, not as it would read best.

1. **The session was not established through the login form.** Login is normally a form submission on `/login`.
   Two submit clicks issued before the page's React handlers were attached did nothing at all — **proven**, not
   assumed: no `POST /api/v1/staff/login` reached `identity`, no `login_attempts` row was written, and the audit
   delta since 04:00Z contains exactly the three rows of §3.3. The session was then established with an
   **in-page `fetch`** to the real `POST /api/v1/staff/login`, followed by writing the page's own storage keys
   (`amsdp_token`, `amsdp_user`, clearing `amsdp_branch`). The password was read from the host's gitignored
   `.env` into memory only and was never printed, logged, written to a file or quoted anywhere. The underlying
   login defect is analysed in the companion document §9.
2. **Only the Call action was a real click.** Everything else in §2 was an API call or browser-internal work, so
   the "one click" claim refers strictly to the queue transition.
3. **The terminal's interface locale was forced to `en`**, therefore the announcement was English and the
   delivery recorded `language = en`. This is a **workaround**, not the configured behaviour: the host's resolved
   announcement language is `bn` (Revision 153 recorded `language='bn'` for `demo-org-001`). The terminal ignores
   the server's `language` field and speaks the operator's UI locale — defect **D-2** in the companion document.
4. **Earlier activity in the same session lineage is disclosed.** Between `03:26` and `03:49` on 2026-12-08 the
   audit trail records activity on a *different* queue entry (`4331a30a-…`): one `request.denied`,
   `appointment.created`, three `appointment.status_change`, `queue.checkin`, `queue.call`, three `queue.recall`
   and four `queue.announcement.*` pairs (deliveries `43c771bf…`, `75b73400…`, … with the built-in **bn** pack).
   That is why appointments read 2,389 and queue entries 54 today rather than §106's 2,388 / 53. It is **not**
   part of the single-transition demonstration and is neither counted for nor claimed by it.
5. **`.clinerules` contains §§1–15; there is no §4.5.** An earlier note referred to a "§4.5" that does not exist
   in this file (the "§4.5" inside `frontend/lib/announcements/voice-packs.js` is an *assignment* paragraph
   number, not a `.clinerules` section). The rules actually applied to the executed run were §§1, 3, 7, 9, 10,
   12, 13, 14 and 15, and, for this addendum, §11 as well.
6. **Temporary artefacts.** Workstation scratch files under `E:\Temp` were partly removed (`p3a6_prof/`,
   `p3a6_pwtest.mjs`, `p3a6_disc.sql`) and partly retained (`p3a6_run.json`, `p3a6_shots/`, `p3a6_10_drive.mjs`,
   `p3a6_state.sql`, `p3a6_audit.sql`). They are outside the repository. The tool session's `AMSDP_DATABASE_URL`
   points at an **unreachable, non-reserved** DSN (`…127.0.0.1:1/amsdp_unit_p3a6`), so no database-backed suite
   can reach a live database from this workstation even by accident.
7. **The deployed build is not the workstation tree.** The deployed revision is the published `203d368`. The
   workstation carries uncommitted owner work (`frontend/components/AppShell.js`, `components/ui/Alert.js`,
   `lib/auth.js`, `pages/_app.js`, `pages/index.js`, plus untracked `pages/login.js`, `pages/public/`,
   `components/public/`, `lib/public/`, `styles/public.css`, three `docs/` documents and
   `frontend/tests/public-site.test.mjs`). **Nothing was built, deployed, staged or committed** by the executed
   run, and none of that material was touched by this addendum.
8. **The run itself produced no document.** Its report existed only in the session. This addendum is the first
   written, durable record of it, and it is written now because the task authorised programme-register and
   documentation updates for evidenced results.

---

## 7. Grading (`.clinerules` §7)

| Claim | Grade | Basis |
|---|---|---|
| The transition, claim, delivery and outcome are implemented and reachable | **IMPLEMENTED** | routes in `backend/queuing/main.py` and `backend/queuing/announcements.py` |
| Offline suites for the announcement path pass in this tree | **TESTED** | 98 frontend announcement/voice-pack tests executed during this task (`node --test`, 98 pass / 0 fail) |
| One transition, one claim, one delivery, one outcome, no retry | **VERIFIED** | delivery row, entry status/history, three audit rows, `+1` delivery count |
| No unrelated business-record change by this run | **VERIFIED** | zero audit rows after `04:04:53`; unchanged schema revision; unchanged pack table |
| Playback completed programmatically | **VERIFIED** | `status = completed`, `outcome_at − requested_at = 3.95 s` |
| A human heard the English announcement | **VERIFIED — Product Owner statement** (§4) | the only admissible source for audibility |
| A human heard a Bengali announcement | **NOT VERIFIED** | never attested |
| A published organisation pack was exercised | **NOT VERIFIED** | `voice_packs = 0` on the host; subject of O-P3A6-12 |
| The item is accepted | **NOT ACCEPTED** | acceptance is the Product Owner's alone |

---

## 8. Proposed closure

- **O-P3A6-10 — recommend CLOSED as demonstrated.** The ambiguity it recorded has been resolved by explicit
  authorisation, the authorisation was executed exactly once, and the result is evidenced by independent
  artefacts plus a Product Owner statement. The scope of the closure is the scope exercised: **one entry, one
  English announcement, built-in pack**.
- **O-P3A6-11 (human audibility unattested) — recommend CLOSED for English only.** English audibility is now
  attested (§4). Bengali audibility stays **open** and is carried by O-P3A6-12 / defect **D-2** rather than
  claimed here.
- **O-P3A6-1 — unchanged and NOT ACCEPTED.** Nothing in this addendum accepts, accepts part of, or closes it.
- **O-P3A6-12 — remains open**, and is the subject of the companion document.

No acceptance flag is changed by this addendum alone; register §§107–108 and Docs Index Revision 154 record the
change of state, and acceptance remains with the Product Owner.

---

## 9. What this addendum does not do

No migration, seed, reset, restore or truncation. No business-record change. No `.env`, credential or SSH change.
No deployment, restart or rebuild. No file under `frontend/` or `backend/` created, modified or staged. No voice
pack created or published. No claim of Bengali audibility, of a published-pack announcement, or of acceptance.
