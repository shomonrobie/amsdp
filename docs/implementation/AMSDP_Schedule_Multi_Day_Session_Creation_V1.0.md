# AMSDP — Multi-Day Session Creation on `/schedules` (V1.0)

**Work package:** AMSDP-SCHEDULE-MULTIDAY-01
**Date:** 2026-12-04
**Status:** **IMPLEMENTED** and **TESTED** (frontend suite + build). **Not DEPLOYED.** **Nothing VERIFIED**
in the §7 sense — no second, independent artefact (browser run, live call) has confirmed the rendered
control yet. **Nothing ACCEPTED.**

---

## 1. What the Product Owner asked for

> "I am adding schedule for Doctors, Uttara Branch. Because one doctor can, for example, schedule for the
> branch for multiple days and same time, rather than creating schedule for each day one by one, I want to
> have option to select multiple days."

The live screen (`/schedules` → **সেশন যোগ করুন**) offered one weekday per submission. A doctor holding the
same chamber at the same hours on Monday, Wednesday and Friday required three complete trips through the
dialog: doctor, day, chamber, start, end, slot length, capacity, save — three times.

**The ask is a repeat of one window, not a new rule.** The same doctor, chamber, start time, end time, slot
length and capacity on several weekdays is still *several distinct clinic sessions*, one per weekday, which
is exactly what the data model already stores (`schedule_sessions.day_of_week`), what the partial unique
indexes already constrain (`uq_session_doctor_start`, `uq_session_room_start`), and what the conflict check
already decides per weekday (`assert_no_conflict`). Nothing in the business rules changes: a doctor may not
hold two overlapping sessions on the same weekday, and a chamber may not be double-booked on the same
weekday. Selecting three days creates three legal sessions, not one illegal one.

## 2. What changed, and what deliberately did not

| Layer | Change |
|---|---|
| `frontend/pages/schedules.js` | **Add** dialog asks for a *set* of weekdays (seven tick-boxes); submission publishes the same window once per ticked day and reports the outcome per day. **Edit** keeps the single weekday picker. |
| `frontend/lib/facility.js` | Four pure helpers: `toggleDay`, `dayListText`, `dayConflicts`, `sessionBodies`. |
| `frontend/lib/i18n.js` | Five new keys in **both** languages: `daysMulti`, `daysRequired`, `sessionsCreatedOn`, `sessionsNotAdded`, `dayBusyWarning`. |
| `frontend/tests/facility-doctor.test.mjs` | Five new tests (helper behaviour + one source contract). 21 → 26 tests in that file. |
| **Backend** | **No change.** No endpoint, no schema, no migration, no permission, no audit action. |
| **Database** | **No change.** No migration is required or implied; the existing rows and constraints already express a multi-day pattern. |
| **Deployment surface** | One image (`frontend`). `scheduling` and the other seven backends are untouched by this work package. |

**Why no batch endpoint.** A `POST /schedules/{id}/sessions` accepting `days_of_week: [...]` would have been
a new write contract with its own partial-failure semantics, its own audit question ("one event or five?"),
its own tests and its own deployment. Repeating the existing single-day call keeps every guard exactly where
it is: the 409 overlap check, the 422 branch-assignment check, the chamber/floor/department validation, the
`SELECT … FOR UPDATE` serialisation, and one `schedule.session.create` audit event per session — which is
what an auditor expects to find five of after five sessions were created. The cost is N requests instead of
one, for N ≤ 7 small writes on a local network. It is stated as a trade-off, not hidden.


## 3. Behaviour, stated precisely

1. **The picker.** Seven labelled tick-boxes (`.checkbox-row`, the existing primitive used by the doctor
   branch picker), in the storage order Monday…Sunday, `role="group"` + `aria-label` for screen readers.
   Nothing is ticked by default: the operator states which days the window applies to and Save refuses an
   empty set with **অন্তত একটি বার বেছে নিন**. Guessing "today" was rejected — a wrong default silently
   publishes clinic hours on the wrong day.
2. **One schedule, resolved once.** The doctor's schedule for the branch is found (or lazily created)
   **once**, before the loop — it must not be resolved once per weekday.
3. **One request per ticked day**, ascending weekday order, identical window, chamber, slot length and
   capacity. The bodies are produced by `sessionBodies(...)` and asserted by a test, so the screen cannot
   send a day the operator did not tick or drop one they did.
4. **Total success** closes the dialog and reports `t('sessionCreated')` for a single day, or
   **"সেশন যোগ হয়েছে — সোম, বুধ, শুক্র"** for several.
5. **Partial failure is not rolled back, and says so per day.** Each accepted day is a real, individually
   audited session; withdrawing it because a later day was refused would delete work the operator watched
   succeed. The dialog stays open with **only the refused days still ticked**, the success line reports what
   was created, and the error line names each refused day with the server's own reason (e.g.
   *"যোগ হয়নি — বুধবার: this doctor already holds 09:00-13:00 on Wednesday"*). The operator fixes the window
   and retries the remainder.
6. **Warning before the request, decision on the server.** Ticking days that already hold an overlapping
   session for that doctor or chamber shows **"এই বারগুলোতে আগের সেশন আছে — বুধ"** via `dayConflicts`. It is a
   warning, not a block: the submission may proceed and the service decides, exactly as the single-day flow
   always did. The client mirror and the server rule remain one rule, not two.
7. **Editing is unchanged** — one row *is* one weekday, so the edit dialog keeps its single `<select>`, its
   `clear_chamber` behaviour and its `windowConflicts` warnings.
8. **Authorization is untouched.** Ticking boxes grants nothing: every request still needs
   `schedule.manage`, still resolves the tenant from the token, still applies branch and doctor scope
   (`require_branch_assignment`, `require_doctor_scope`), and a doctor who may not manage schedules sees the
   same read-only screen as before. The UI is not a safety boundary here and was not used as one.

## 4. Files, sizes and hashes

| File | After | Before | SHA-256 (after, first 16) |
|---|---|---|---|
| `frontend/pages/schedules.js` | 21,216 B / 498 lines | 17,167 B / 361 lines | `2E743A6889F24694…` |
| `frontend/lib/facility.js` | 14,319 B / 325 lines | 11,600 B / 266 lines | `759F9A81E9CF7E81…` |
| `frontend/lib/i18n.js` | 148,295 B / 1,579 lines | 147,712 B / 1,571 lines | `83A25B196C7508ED…` |
| `frontend/tests/facility-doctor.test.mjs` | 23,494 B / 449 lines | 20,299 B / 370 lines | `E678C8CF014E09EA…` |

`git diff --stat`: 4 files, **+283 / −36**. The "Before" columns are the same files at `131de40`.

## 5. Evidence

| Check | Result |
|---|---|
| `cd frontend && node --test tests/facility-doctor.test.mjs` | **26 tests — 25 pass, 0 fail, 1 skip** (the SWC JSX test only skips when the Next build helper is unavailable) |
| Five new tests named | *a ticked day is added once, removed on a second click, and always sorted* · *one request body per ticked day, same window and chamber, never a stray day* · *the per-day report names only the days that would be refused* · *the day list reads in the active language, in weekday order* · *the schedules dialog asks for several weekdays and posts one request per day* |
| Full frontend suite `npm test` | **871 tests — 869 pass, 0 fail, 2 skipped** (both skips pre-existing), across the **65** files `tests/*.test.mjs` |
| i18n contract | Green — the five new keys exist in `bn` **and** `en` with non-empty values; every literal `t('…')` key the page asks for resolves (`i18n-coverage.test.mjs`) |

## 6. Stated limitations

* **Not atomic.** N sequential requests, so a transport failure mid-loop can leave the first k days
  published. That is *deliberate* (§3.5) but it is not transactional, and only a bulk endpoint could make it
  so.
* **One window per submission.** Slot length and capacity are shared by every ticked day; a doctor whose
  Monday and Friday capacities differ needs two submissions. Nothing in the data model prevents that; the
  dialog simply asks one question at a time.
* **No "select all" shortcut.** Seven boxes is at most six extra clicks, and an accidental select-all would
  publish clinic hours on days the doctor does not work — the same reason no day is pre-ticked.
* **No new business rule.** If the Product Owner wants a *single* schedule row spanning several weekdays,
  that is a different model and a different decision; this change deliberately does not bend the schema to
  the UI.

## 7. Open items

| Id | Item | Owner decision needed |
|---|---|---|
| **O-MD-1** | Deploy: rebuild the `frontend` image on `192.168.68.108` and recreate that one container. `.clinerules` §14.3 places service recreation outside commit/push authority, so this awaits authorisation. | **yes** |
| **O-MD-2** | Whether a batch endpoint should replace the N-request publish (atomicity, at the cost of a new write contract and its own audit semantics). | yes, if atomicity matters |
| **O-MD-3** | Browser click-through of the tick-boxes on the deployed page — the step that would turn IMPLEMENTED/TESTED into VERIFIED. | advisory |
| **O-MD-4** | Uttara Branch data entry itself: the sessions the owner creates are real rows, and each appends `schedule.session.create` plus, when the published windows move, `schedule.templates_changed`. Not a defect; the audit trail is meant to record it. | none |

## 8. Governance and Skill Compliance (`.clinerules` §6)

**Task routing (§2/§4).** The task spans *Frontend UI, components, pages, forms* (primary) and touches
*queue/scheduling* semantics read-only. Governing documents applied: `docs/governance/AMSDP_Docs_Index_V1.0.md`
(read first, §12), `saas-frontend-ux.md` **as adapted in**
`docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3, the AMSDP UI/UX assessment, the shared
components under `frontend/components/`, `frontend/lib/i18n.js`, and the facility/doctor frontend report row
of the index (`implementation/AMSDP_Facility_Doctor_Frontend_Implementation_Report_V1.0.md`).

**Skills registry (§5).** **No skill is installed in this workspace** — the earlier sessions of this tree
verified the absence of `.clinerules/skills/`, `.claude/skills/` and any repo `skills/`. No skill was used and
none is claimed. The knowledge artefacts used were the project documents above and the executable contract in
`backend/scheduling/sessions.py`.

**Non-negotiables (§3).** No secret, token or DSN was read, printed or written. Server-side enforcement is
unchanged: the tick-boxes grant nothing, and every write still re-checks permission, tenant, branch and doctor
scope. The tenant key remains `organization_id` and is still taken from the token. No audit rule was touched;
the change *increases* audit fidelity, because a repeated publish now produces one honest event per session
instead of a silent multi-day edit. No schema was altered and no migration was written.

**Evidence standard (§7).** IMPLEMENTED — the code exists and is reachable from the page. TESTED — named tests
pass in this tree, with a negative control. VERIFIED — **not claimed**: no browser or live run has confirmed
the rendered control, and no service has been rebuilt.

**Execution boundaries (§9).** No destructive git command was run (`status`, `diff`, `show` only). No server
was started and no database was touched. The only commands executed were the frontend suite, one negative
control with the file restored byte-for-byte, and `next build` — the post-implementation verification §2 step
10 requires.

**Documentation placement (§11/§12).** This report is written to `docs/implementation/`, an existing
subfolder, under the `AMSDP_<Topic>_<Version>.md` convention. The Docs Index is updated in the same work
package (new row + revision). No document was moved, renamed, deleted or duplicated, so **no migration-manifest
entry is required**, and no Product-Owner-controlled document was modified.

**What was not read line by line (disclosed).** `docs/product/AMSDP_Business_Rules_V1.0.md` §14–§15 were not
re-read in this session. The scheduling rules applied here were taken from the executable contract
(`backend/scheduling/sessions.py`, `backend/common/slots.py`) and from the existing frontend report, and the
change introduces **no new rule** — it repeats an existing, already-tested write. A reader who wants a
Business-Rules citation rather than a code citation for "one active session per (doctor, weekday, start)"
should treat that as the gap.

**Publication (§14).** One commit carrying the four source/test files and this documentation set, pushed to
`origin/hackathon-mvp`. Deployment is **not** part of that authority — see **O-MD-1**.

| JSX compile | Green — `schedules.js` parses through the Next SWC transform (`facility-doctor.test.mjs`) |
| **Negative control** | `sessionBodies` altered to send `day_of_week + 1` → that test **failed (1 fail)**; file restored, `sha256 759F9A81…` identical before and after. The test bites. |
| `npm run build` | **exit 0**; `/schedules` prerendered as dynamic, **3.31 kB / 150 kB** first load |

**What the evidence does and does not prove.** The helpers are the exact code the browser runs, so their
behaviour is genuinely tested. The source-contract test proves the page uses them, carries `days_of_week`, and
calls the existing single-day endpoint. `next build` proves the file compiles. **None of that renders the
dialog.** This host has no DOM harness — jsdom was abandoned here for memory reasons and that is recorded in
the front-end UX report — so "seven tick-boxes appear and tick" is **not** verified. It is a browser
click-through against the deployed page (**O-MD-3**).
