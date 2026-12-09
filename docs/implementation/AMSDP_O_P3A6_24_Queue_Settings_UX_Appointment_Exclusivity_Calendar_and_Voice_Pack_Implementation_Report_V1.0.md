# AMSDP — O-P3A6-24: Queue Settings UX, Appointment Slot Exclusivity, Calendar Defaults, Voice-Pack Resolution and the End-to-End Workflow

**Date:** 2026-12-09
**Work package:** **O-P3A6-24** — commissioned by the Product Owner as `O-P3A6-19`.
**Status:** **IMPLEMENTED · TESTED · PUBLISHED · PARTIALLY VERIFIED · NOT ACCEPTED**

> **The label collision, stated first.** The task was commissioned as `O-P3A6-19`. That label is
> already assigned in the programme register (line 8523 — the unapplied public-CSS fix), and
> `O-P3A6-20` (host Git), `O-P3A6-21` (test-database extension), `O-P3A6-22` (booking lands in the
> branch on screen) and `O-P3A6-23` (duplicate appointments, Week view, workflow document) are all
> in use. The next genuinely unused identifier is **`O-P3A6-24`**, and that is what this package
> publishes as. The collision is disclosed rather than smoothed over, as §118 and §119 already did
> for their own collisions.

## 1. Baseline and safeguards

| Item | Value |
|---|---|
| Windows branch / HEAD at start | `hackathon-mvp` / `c43f4c8cc85138d9abe49981d9d2b909d4ad347c` |
| Upstream | `origin/hackathon-mvp`, remote verified equal (`git ls-remote`) |
| Terminal | the previous package `O-P3A6-23` |
| Ubuntu host | `shomonrobie-H81M-DS2`, `/home/shomonrobie/amsdp`, branch `hackathon-mvp` |
| Host HEAD at start | `1c2941b1ba392823f13e24a12219d8945e7d36b1` — **an ancestor** of the published HEAD, so the deployment reconciles fast-forward |
| Host services | all ten `running (healthy)`: appointment, audit, db, doctor, frontend, identity, organization, patient, queuing, scheduling |
| `db` container uptime | **6 days** — not restarted, not recreated by this task |
| Database revision (`alembic_version`) | `d1a4c7e92b38` |
| SSH to host | working (`ssh -o BatchMode=yes …` → `SSH_OK`, §13.1/§13.7) |

**Owner work preserved, byte-for-byte and unstaged.** `frontend/components/AppShell.js`,
`frontend/components/ui/Alert.js`, `frontend/lib/auth.js`, `frontend/pages/_app.js`,
`frontend/pages/index.js`, the untracked public-site set (`components/public/`, `lib/public/`,
`pages/login.js`, `pages/public/`, `styles/public.css`, `tests/public-site.test.mjs`) and three
untracked owner documents. No destructive Git operation was used; nothing was stashed, cleaned,
reset or force-pushed.

**`Alert.js`, decided by hashes rather than by assumption.** `git status` reports it modified but
`git diff` is empty. The committed blob (`20a0fd11…`) differs from the working-tree blob
(`b6c45385…`), so the difference is line endings, not the owner's content. It was still **not
edited**: A3's accessible-status requirement is satisfied at the two call sites instead, which
leaves the owner's bytes untouched and creates no merge friction in a file they are working in.

**AppShell.js is specifically protected and was not touched.** The raw `super_admin` /
`demo-org-001` identifiers it prints are investigated and reported in §2.7, with a proposed change
for separate approval.

## 2. Workstream A — Queue Settings: **IMPLEMENTED AND TESTED** (visual check pending)

### 2.1 A1 — radio and checkbox sizing

The defect is one rule, `frontend/styles/global.css:6`:
`input,select,textarea { width:100%; padding:0.5rem; border:1px solid #ccc; border-radius:4px; }`,
plus `input, select, textarea { min-height: 44px; }` further down. Applied to a radio, that is a
full-width text field with a 13px control inside it: the control sits far from its label, a click
on the empty remainder toggles it, and the touch-target height draws a 44px box.

The correction is the task's proposed rule plus the three properties the same rule needs to stop
being a text field: `width:auto`, `min-height:0`, `border:0` (with `padding`, `margin`,
`border-radius`, `box-shadow` reset and `accent-color` set). The attribute selector
(`input[type="radio"]`, 0-1-1) outranks the bare `input` rules (0-0-1) that follow it in the file,
so the order of the file cannot re-break it — asserted in the tests rather than trusted.

Two supporting rules were added, both narrow:

* `.choice-row` — one control and its text on one line. The affected pages used
  `className="flex items-center gap-2"`, i.e. Tailwind utilities that only exist if the content
  glob saw the class name; the row now owns its layout;
* `.help-text` — see §2.6.

Text inputs, selects and textareas keep `width:100%`; the rule that sets it is asserted unchanged.
At a narrow width the branch table scrolls inside `.table-wrap` (already present, now used) rather
than overflowing the page.

**Not verified:** the visual result. There is no jsdom, no React test renderer and no browser
automation in this project, so "the radio is 13px wide and sits next to its label" is asserted
against the stylesheet, not observed. That is a browser check for the Product Owner.

### 2.2 A2 — the Cancel button's `ReferenceError`

Confirmed in the current source, not inferred from the screenshot:
`components/queue/DoctorNameAnnouncement.js` imported `draftFrom` and then called
`doctorNameDraft(view)` — an identifier defined in **no** module. Pressing Cancel threw
`ReferenceError: doctorNameDraft is not defined` and the draft stayed changed.

Corrected to `setDraft(draftFrom(view))` — the same function `adopt()` uses on load, and the same
one the walk-in card already used. Cancel now restores the persisted values, sends no request (the
button block contains no `apiFetch` and no write verb, asserted), and raises no error. The walk-in
card's Cancel was already correct and is unchanged.

### 2.3 A3 — save feedback

The defect: `{error && <ErrorAlert>}` and `{notice && <SuccessAlert>}` sat **above both cards**, so
a save at the bottom of the page put its confirmation off-screen; and `SuccessAlert` is a plain
`<div className="success">` with no live region, so nothing was announced.

Three changes, in both files:

1. **One error state became two.** `loadError` stays at the top of the page (there is no card to
   put it in when the read failed); `saveError` is rendered inside the card. This also removes a
   real defect: a failed *load* and a failed *save* previously shared one slot.
2. **The feedback moved beside the buttons**, inside a `.card-section` that also carries the action
   bar. The success region is **always mounted** (`role="status" aria-live="polite"`) with only its
   child conditional — a live region that appears at the same moment as its text is frequently not
   announced. Failure keeps `role="alert"` from the shared `ErrorAlert` in a **separate** region,
   so a refusal can never be read out as a save.
3. **Context on duplicate buttons.** Both cards render a button whose visible text is
   "Save"/"Cancel". The visible text is unchanged (the design does not move) and the accessible
   name carries the subject: `aria-label={t('save') + ' — ' + t('dnaTitle')}` and its three
   siblings.

A save is still reported only after the server answered: `setNotice` sits after the `await`, inside
the `try`, which the tests pin by ordering.

**`wcNoChanges` was unreachable** — Save is disabled until something differs, so `buildUpdate`'s
`{ ok: false, error: 'wcNoChanges' }` could never surface. The button stays disabled (enabling a
no-op action to display a sentence would be worse) and the sentence now explains the disabled
state, rendered next to it.

### 2.4 A4 — the two "Uttara Branch" rows: **investigated, evidence captured**

Read-only, from the Ubuntu database (`docker compose exec -T db psql`, SELECT only):

| id | name | code | status |
|---|---|---|---|
| `demo-br-003` | Uttara Branch | `BR-UPH-003` | active |
| `907face5-2ae0-4e26-9830-81773292ecfb` | Uttara Branch | `BR_UPH-003` | inactive |

They are **two genuinely distinct rows**: different primary keys, different codes (hyphen vs
underscore), one active and one inactive. Nothing in a join or in rendering duplicates a single
record; `readOrgView` maps one API row to one view row and the table already keyed on
`row.branchId`. The UI showed only `branchName`, which is why two rows looked identical.

The correction is display-only: the row prints the name, then the code in `.branch-code`. No record
was renamed, merged, deactivated or written. `907face5…` is the stray branch whose proposed status
change (**D-PICK-1**) is **not approved** by §15.3 and is not touched here.

**Wider finding, reported and not acted on:** `legacy-org-org` holds **21** rows for each of "Branch
A", "Main Branch", "Scoped Branch" and "Updated Branch", and several `c1-foreign-*` organizations
exist. That is residue of the backend suite having been pointed at the development database — the
exact hazard §13.5 describes. Cleaning it would be an unapproved business-data operation.

### 2.5 A5 — accessibility

Every radio group was a bare `<label>` above a stack of radios, which names nothing: a screen reader
announced unlabelled radio buttons. Each group is now a `<fieldset>` with a `<legend>` — five groups
in total (placement policy, priority policy, organization value, platform value, per-branch),
following the existing precedents in `pages/doctor-directory-settings.js:109` and
`pages/queue-displays.js:361`. The browser's own fieldset border is reset in the stylesheet
(`.card fieldset { border:0 }`) so the visual design does not change.

Also: each of the five branch selects now names **its own** branch
(`aria-label={t('dnaBranchSetting') + ': ' + branchName}`) instead of five identical "Branch
setting" controls; the reserve select and number input have distinct accessible names from two new
i18n keys (`wcReserveModeLabel`, `wcReserveAmount` — deliberately distinct from `wcReserveMode`,
which is an error sentence); focus visibility still comes from the untouched `tokens.css`
`:focus-visible` rule; no control was made unfocusable.

### 2.6 A6 — hierarchy, placement and readability

* `.org-ctx` is a 0.75rem inline **pill**. Paragraph-length help (`wcIntro`, `wcProspective`,
  `dnaIntro`, `dnaOrganizationHint`, `dnaPlatformHint`, `dnaVoiceNote`, `dnaUnspeakable`,
  `dnaBranchesHint`) now uses `.help-text`: 0.85rem, a real line-height, a 72ch measure. `.org-ctx`
  is kept where it belongs — a short clause beside a choice.
* `wcProspective` moved **inside** the placement group, immediately after the control it describes;
  it used to sit between the two groups, where it read as a heading for priority.
* Priority is an independent setting, so it gets its own fieldset behind a `.card-section` divider.
* The announcement card's `<h2>` changed from `page-title` (the page-title class, under an `<h1>`
  that already uses it) to `card-title`, so the hierarchy is page title → card title.
* The branch table is wrapped in `.table-wrap` (horizontally scrollable, mobile-safe).
* No business policy, default value or design system was changed.

### 2.7 A7 — language and terminology: **documented, one item blocked by protection**

* **English branch names in the Bangla screen are stored business data** ("Uttara Branch",
  "Dhanmondi Branch"), not untranslated UI strings. Translating them at the display layer would mean
  inventing Bangla names for records the owner named; §2.2 forbids renaming records and this report
  will not invent translations. The classification labels around them *are* translated, in both
  languages.
* **Raw internal identifiers in `AppShell.js`** (`super_admin`, `demo-org-001`): confirmed present.
  **Not edited** — the file is the owner's in-flight work and is specifically protected by this task.
  Proposed change, for separate approval: resolve codes to display labels through the existing i18n
  dictionary with a fallback to the code, and never print an organisation id where an organisation
  name is available. That is a one-file change to a file another hand is editing, which is exactly
  why it is a proposal and not a commit.
* The screenshot's wording predates the current build: the copy it shows has since been replaced
  (the reserve hint and the prospective note among them), so it cannot be read as a description of
  HEAD.

### 2.8 A8 — tests

`tests/queue-settings-ux.test.mjs`, **19 tests, 19 pass** — and the file states its own limit in its
header: there is no DOM, so pure functions are tested as behaviour (`readOrgView`, `draftFrom`,
`isDirty`, including the two-Uttara-branches case end to end) and JSX/stylesheet corrections are
asserted against source. One existing assertion in `queue-settings.test.mjs` was updated because
this package deliberately renamed `setError` → `setSaveError`; the intent it guards (the screen
shows the sentence, not the error code) is unchanged.




## 3. Workstream B — appointment slot exclusivity: **INVESTIGATED — RULE ESTABLISHED, NO BACKEND CHANGE**

The rule is **Option B: multiple appointments per slot up to an explicitly configured capacity.** It
is not inferred. `backend/appointment/main.py` charges the slot **window**, not the typed minute:
`_guard_slot` counts against the window, `_lock_doctor(doctor_id)` (line 598, whose own docstring
explains that the check reads a count and then inserts) serialises the bookings for one doctor, and
the database half is `SlotAllocation`'s `UNIQUE (doctor_id, appointment_date, slot_key, seat_number)`
through `common/capacity.py::claim_seat` / `release_seat`, with `SlotFull` as the refusal.
Overbooking is a bounded, explicit ceiling (`overbooking.py::overbook_decision`, BR §22 / MP-13), not
a bypass.

Option A ("one appointment per slot") was **already rejected** under owner decision Q2 in the
previous package, so no new rule was invented here and **no backend file was changed by this task**.

What this package contributes is the client half, delivered in `O-P3A6-23` and untouched since:
`grid.js::slotOf` keyed bookings by the typed minute, so a 09:07 booking was invisible to the 09:00
slot button and a full slot could render as free. `slotWindowOf` / `slotKeyOf` and window-aware
`bucketAppointments` / `gridTimes` fixed that, so the advisory client view now agrees with the
authoritative one.

**Not proven in this task:** concurrency. The serialisation argument rests on `_lock_doctor` plus a
unique seat — a code-level reading, not an executed race. Proving it needs the dedicated `amsdp_test`
database and its guard, and this task ran **no** `amsdp_test` tests, so concurrency is reported as
**unverified**, not as passing.

## 4. Workstream C — calendar Week defaults: **IMPLEMENTED (O-P3A6-23) · GAP IDENTIFIED (timezone)**

The observed defects — the Week band starting on the wrong day and the view opening at the wrong
hour — were corrected in `O-P3A6-23`: `WEEK_START` 6 → 0 (Sunday), resolving the contradiction with
`WEEKEND_DAYS = [5,6]`, plus `focusTime()` (now → first published hour → 09:00 → first row) and a
`wrapRef` scroll effect keyed on the visible range. 22/22 calendar tests pass.

**The new finding, and why this section is not closed.** The task requires the Week view to start
"in the selected branch/facility timezone" and forbids assuming the browser's zone equals the
branch's. The calendar uses the browser's:

* `frontend/lib/calendar/grid.js:585` — "Today in the browser's own timezone — never
  `toISOString()`, which is UTC";
* the authoritative zone **does exist server-side**: `backend/common/models.py:38`
  (`timezone String(50), default "Asia/Dhaka"` on the organization), exposed at
  `backend/organization/main.py:132` and `:146`;
* but it is **not available to the browser**: `frontend/lib/auth.js` stores the principal and the
  branch id, and neither the identity token nor the stored user carries a timezone.

A correct fix is therefore an API/session addition plus a calendar refactor, not a one-line change.
It was **not** attempted: a half-correct timezone path that silently falls back to the browser would
be worse than the honest gap, and the change reaches a backend service. Recorded as blocked item
**C-1** in §12. With the demo browser and the demo organization both on `Asia/Dhaka`, the deployed

## 5. Workstream D — approved voice-pack resolution: **INVESTIGATED — BLOCKED**

The approved pack's identity could not be established, and inference is forbidden (§7 D1: "Do not
infer identity from display name").

A search of `docs/` for an approval record returns **only this package's own prose** and §119 of the
previous package, both of which refer to "the PO-approved voice pack" without naming it. No
`voice_pack_id`, version, language, approval reference or approving authority is recorded anywhere in
the repository, and no pack is seeded — so the resolver's current default is whatever the live
platform row says, which cannot be read without the database, and reading it would not establish
*approval*.

Two further constraints make this workstream impossible without the owner, and both are explicit:

* making an approved pack the default means writing the `AnnouncementPlatformConfig` platform row — a
  business-data change, and §2.2 forbids changing live platform/facility voice-pack configuration;
* the lifecycle acts that could make a pack eligible (publish/activate/withdraw) are equally
  forbidden (§2.2), as are asset uploads.

A resolver-side "newest published pack wins" fallback was considered and **rejected**: it would
contradict the documented `no_voice_pack` rule and silently change which voice speaks. No resolver,
policy or configuration file was touched. The exact owner input required is item **D-1** in §12.

## 6. Workstream E — Mermaid workflow: **DOCUMENTED · GAP CORRECTED**

The document is `docs/architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md`. The task
suggested `…_End_to_End_Workflow_V1.0.md`; a second near-identical document was **not** created
(§11 discourages near-duplicates), so the existing versioned document was extended. It now holds
**five** Mermaid blocks:

1. `flowchart LR` — the end-to-end flow, each stage labelled with its accuracy class;
2. `flowchart TD` — the two lifecycles and the `appointment_id` join;
3. `stateDiagram-v2` — the appointment state machine from `VALID_TRANSITIONS`;
4. `stateDiagram-v2` — the queue-entry state machine from `_TRANSITIONS`;
5. **`sequenceDiagram` — new in this package** — the request path across browser, identity,
   appointment, scheduling, PostgreSQL, queuing and the terminal, with the seat-claim refusal, the
   check-in transaction, the announcement/attestation path and the consultation transitions.

Fence parity was re-checked after the edit against the working-tree file: **10 fence lines (5
blocks), even** — the check that was issued but never read back after the previous commit.

**A correction the document needed.** While writing the sequence diagram I first recorded that
check-in moves the appointment to `IN_QUEUE`. The section heading above the route says exactly that
(`main.py:1893`, "Check-in → IN_QUEUE"), but the code it introduces sets **`CHECKED_IN`**
(`main.py:1929-1930`). The heading is a stale comment contradicting its own function. The document
now states the accurate behaviour, the diagram draws `CHECKED_IN`, and the backend comment is
reported (**B-1** in §12) rather than edited — this package changed no backend file.

## 7. Regression tests

Frontend suite (`cd frontend && npm test`, `node --test`):

| Suite | Collected | Passed | Failed | Skipped | Deselected | Exit |
|---|---|---|---|---|---|---|
| Whole `frontend/tests/*.test.mjs` | **1052** | **1050** | **0** | **2** | 0 | 0 |
| `queue-settings-ux.test.mjs` (new) | 19 | 19 | 0 | 0 | 0 | 0 |
| `queue-settings.test.mjs` + `doctor-name-announcement-settings.test.mjs` | 34 | 34 | 0 | 0 | 0 | 0 |

`npm run build` (Next.js): **exit 0**, all pages compiled, `/queue-settings` 5.39 kB. The 2 skips are
pre-existing and unrelated.

**Not executed, with reasons:**

| Suite | Reason |
|---|---|
| `backend/` test suite | would need the destructive-suite guard and `amsdp_test`; this task changed **no** backend file, so its suites were out of scope |
| `amsdp_test` integration tests (Workstream B concurrency) | no guard was run in this task; concurrency is reported unverified rather than passing |
| Browser/DOM behaviour (radio proximity, live-region announcement, scroll landing) | **no browser automation, jsdom or React test renderer exists in this project** (§2.1, §2.8); asserted against source only |

## 8. Files changed and commits published

| File | Change |
|---|---|
| `frontend/styles/global.css` | radio/checkbox sizing, `.choice-row`, `.choice-hint`, `.help-text`, `.branch-code`, `.card-title`, `.card-section`, `.card fieldset`/`legend`, `.card-feedback` |
| `frontend/pages/queue-settings.js` | fieldsets/legends, split load/save error, in-card live-region feedback, accessible reserve controls, no-change state, `wcProspective` moved, contextual `aria-label`s |
| `frontend/components/queue/DoctorNameAnnouncement.js` | **`doctorNameDraft` → `draftFrom` (ReferenceError fixed)**, fieldsets/legends, in-card feedback, branch code displayed, per-branch select names, help text, `card-title` |
| `frontend/lib/i18n.js` | `wcReserveModeLabel`, `wcReserveAmount` (bn + en) |
| `frontend/tests/queue-settings-ux.test.mjs` | **new**, 19 tests |
| `frontend/tests/queue-settings.test.mjs` | one assertion updated for the deliberate `setSaveError` rename |
| `docs/architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md` | new §5b sequence diagram; `IN_QUEUE` claim corrected; §119's stale size annotated |
| `docs/implementation/…O_P3A6_24…Report_V1.0.md` | **new**, this report |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §120 |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | two rows + revision |

**No backend file, schema, migration, seed, dependency, `.env` or deployment configuration changed.**


## 9. Ubuntu deployment

**Scope derived from the diff, not from convenience.** The published diff touches only `frontend/`
and `docs/`. The affected application service is therefore **`frontend`** alone: it is rebuilt and
recreated, with `--no-deps` so no dependency is dragged in. `db`, `appointment`, `queuing`,
`organization`, `identity`, `patient`, `doctor`, `scheduling` and `audit` are **not** rebuilt,
recreated or restarted — they carry unchanged code, and `db` in particular must keep its 6-day
uptime as the evidence that nothing touched the database.

Procedure, per §15.4 and Amendment A-2 §14:

1. verify the remote published SHA and that the host HEAD is an ancestor (fast-forward only);
2. inspect the host working tree and preserve its untracked files;
3. back up the database with `_tools/pg_backup.sh`, verify the archive, record size and SHA-256, and
   keep it outside the Git tree;
4. record pre-deployment health, container ids, restart counts, `alembic_version` and read-only
   business counts;
5. rebuild and recreate **only** `frontend`;
6. verify health, the deployed revision, the queue-settings page, and the unchanged database revision
   and business counts;
7. roll back the frontend image only if a check fails — never the database, never a volume.

**Evidence (recorded in the follow-up commit that cites it, because a commit cannot contain its own
SHA):**

| Item | Result |
|---|---|
| Published SHA | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` (`c43f4c8..90a081f`), remote verified equal |
| Pre-deployment host HEAD | `1c2941b` — an ancestor, so the reconcile was a **fast-forward**, not a merge |
| Transport | the host **cannot** reach GitHub (`fatal: Could not read from remote repository` — the known missing deploy credential), so the recorded **bundle** procedure was used: `git bundle create … 1c2941b..hackathon-mvp`, `scp` to `/home/shomonrobie/p3a624.bundle`, `git bundle verify` (prerequisite `1c2941b` satisfied), `git fetch <bundle> hackathon-mvp`, `git merge --ff-only FETCH_HEAD` |
| Host working tree before the merge | **no tracked modifications**; the three host-only untracked paths (`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/qmatic_onboarding/`) preserved and re-verified present afterwards |
| Database backup | `/home/shomonrobie/amsdp-backups/p3a624/amsdp_amsdp_20261209-175726.sql.gz` — **1,827,462 B**, `gzip -t` **OK**, SHA-256 **`ab91f0e0704d97ab8ff22621787c1b8d77a56316bde50b4f232283665afaeb83`**, outside the Git tree |
| Services rebuilt/recreated | **`frontend` only** — `docker compose build frontend`, then `up -d --no-deps frontend`. Pre-deployment image `sha256:79aa4aa3…` / container `02cd3e9c…` recorded for rollback |
| `db` container | **not** recreated or restarted: id `6b480ac0…` **unchanged**, `RestartCount 0` **unchanged**, `StartedAt 2026-12-03T09:01:15Z` **unchanged** (6-day uptime preserved) |
| Every other service | untouched — `appointment` up 7 h, `audit`/`doctor`/`identity`/`organization`/`patient`/`queuing`/`scheduling` up 24 h |
| Migration / seed / reset | **none** — none was needed, and `alembic_version` stayed `d1a4c7e92b38` |
| Business records | **identical before and after**: appointments 2397, audit_events 21293, branches 268, organizations 422, patients 2994, queue_entries 58 |
| Rollback required | **no** |

## 10. Backup and data-integrity evidence

The backup is taken before the rebuild and verified before anything is recreated, because a backup
that is only checked afterwards is not a safeguard. The archive lives outside
`/home/shomonrobie/amsdp` so it can never be swept into a commit or removed by a Git operation, and
its SHA-256 is recorded rather than its contents.

Data integrity is established by comparison, not by assertion: the database revision, the
business-table counts and the `db` container's identity and start time are read before and after,
and the expectation is **no change at all**. Any difference stops the deployment and is reported
rather than repaired — an automatic restore is explicitly not part of any rollback here (§11.5).

## 11. Live verification results

| Check | Class | Result |
|---|---|---|
| Ten containers healthy, no new restarts | live read-only | **PASS** — all ten `(healthy)`; only `frontend` recreated, `db` `RestartCount 0` unchanged |
| Deployed revision on the host | live read-only | **PASS** — `git rev-parse HEAD` = `90a081fb…`, equal to the published SHA |
| Health / readiness endpoints respond | live read-only | **PASS** — `GET /` → **200**, `GET /queue-settings` → **200** |
| `/queue-settings` loads through the app shell | browser, GET only | **PARTIAL** — HTTP 200 from the server; the rendered page was **not** inspected in a browser |
| Database untouched | live read-only | **PASS** — revision, counts and container identity all unchanged (§9) |
| Radio/checkbox render at intrinsic size | browser visual | **UNVERIFIED — for the Product Owner** |
| Cancel raises no JavaScript error | browser, non-persistent | **UNVERIFIED — needs a click; reported, not performed** |
| Save feedback visible beside the card | browser, needs a save | **UNVERIFIED — a save is a business write; not performed on the demo host** |
| Branch rows distinguishable by code | browser visual | **UNVERIFIED — for the Product Owner** |
| Week view starts today + six days | browser visual | **UNVERIFIED — for the Product Owner** |
| Voice-pack API resolves the approved pack | live read-only | **BLOCKED — no approved pack identity exists (§5)** |

The distinction matters and is not blurred: every VERIFIED row is an artefact I read; every
UNVERIFIED row is one I deliberately did not fake. No POST, PATCH or DELETE was issued against the
demo host and no business transition was triggered — so **no business workflow is claimed as verified
end to end**.


## 12. Blocked items and PO decisions

| # | Item | Owner input required |
|---|---|---|
| **O-1** | **Ratify `O-P3A6-24` or renumber it.** The task commissioned `O-P3A6-19`, which was already assigned (register line 8523) | a decision |
| **D-1** | **The approved voice pack's identity**: exact `voice_pack_id`, version, language, approval reference and approving authority — plus authorisation to write the platform-default row (§5) | the identity **and** the write authorisation |
| **C-1** | **Calendar timezone**: should "today" come from the organization's `timezone` (which exists server-side but is absent from the session), and do you authorise the API addition that carries it to the browser? | a decision + authorisation |
| **B-1** | **Stale backend comment**: `appointment/main.py:1893` says "Check-in → IN_QUEUE" while line 1930 sets `CHECKED_IN`. Fixing a comment is a backend file change, so it is proposed, not made | authorisation to edit |
| **A-1** | **`AppShell.js` internal identifiers** (`super_admin`, `demo-org-001`): proposed display-label change to a protected owner file (§2.7) | authorisation to edit |
| **A-2** | **The stray `Uttara Branch`** (`907face5…`, inactive) is still unretired. Its status change (**D-PICK-1**) is not approved and was not performed | a decision |
| **A-3** | **`legacy-org-org` residue** — 21 duplicate branches per name from past test runs against the development database (§2.4). Cleaning it is a business-data operation | a decision |
| **A-4** | **Same patient, two seats in one capacity-N window** (carried from §119): permitted today, and refusing it is a *rule* change, not a bug fix. Existing capacity tests rely on the current behaviour | a rule decision |
| **V-1** | **Browser verification** of the five UNVERIFIED rows in §11 — radio sizing, Cancel without a `ReferenceError`, feedback placement, branch codes, Week-view start | your check on the deployed app |
| **P-1** | **Deployment performed** under this task's explicit authorisation. `O-P3A6-23`'s code was still undeployed when this task began and ships in the same deployment, because it is an ancestor of what was published | confirmation it is the revision you want |

## 13. Remaining risks

* **Correctness by coincidence.** The calendar's timezone handling is right on the demo host only
  because the browser and the organization share `Asia/Dhaka` (C-1). Any operator in another zone
  gets a Week view starting on the wrong day.
* **Source-asserted UI.** The stylesheet and JSX corrections are asserted against text, not rendered.
  A wrong selector would pass these tests and still look wrong in a browser — which is why V-1 is not
  optional.
* **A hidden slot defect would be backend-side.** The client now agrees with the window-keyed rules,
  but concurrency was not exercised; a race would surface as an unexpected `SlotFull` refusal, not as
  a double booking, because the unique seat is the last line of defence.
* **Two branches share a name by data, not by bug.** Printing the code makes them distinguishable; it
  does not decide which one is real. That stays A-2.
* **`IN_QUEUE` is unreachable in practice.** It is declared and allowed, and nothing writes it. A
  future path that starts writing it will not be covered by any test in this tree.

## 14. Recommended next action

1. **Look at `/queue-settings` on the deployed host** and confirm the five V-1 rows — that closes this
   package's verification gap and is the only thing between "partially verified" and "verified".
2. **Answer D-1** with the pack identity in whatever form you hold it (id, version, language,
   approval date). That single answer unblocks the whole voice-pack workstream.
3. **Decide C-1**, because it is the difference between a calendar that is correct here and one that
   is correct anywhere.
4. Ratify or renumber the label (O-1), and say whether A-2/A-3/A-4 should be scheduled.


## 15. Governance and skill compliance

| Requirement | How it was met |
|---|---|
| §2 routing | domains identified as frontend UI/a11y, backend API (read-only), multi-tenant data (read-only) and documentation; `docs/governance/AMSDP_Docs_Index_V1.0.md` read for those domains, plus the Business Rules, the register and the previous milestone reports |
| §3 non-negotiables | no secret, token or connection string printed; org/branch still derived from the token (unchanged); fail-closed rules untouched; no audit row written, rewritten or deleted; no schema change; **no capability claimed that was not verified** — §11 separates read evidence from unverified rows |
| §4 skills | **no skill package is installed in this workspace** (§5 registry: NONE, verified). Governance documents were used instead, as the routing table directs, and no skill is claimed |
| §6 reporting | this section, plus per-workstream statuses and the test tables in §7 |
| §7 evidence standard | IMPLEMENTED / TESTED / VERIFIED kept apart per row; §11 states which checks were *not* performed and why |
| §9 execution boundaries | no destructive Git operation; staging limited to this package's files; owner files verified untouched |
| §11 documentation placement | report in `docs/implementation/`, workflow document extended in `docs/architecture/`, register in `docs/plan/`, index in `docs/governance/`; no `ai_factory/docs/` write, no near-duplicate document, no existing document overwritten |
| §12 reading policy | documents read and cited by the path actually opened; §119's two stale size citations corrected rather than left wrong |
| §13 database rules | **no** DDL, migration, seed, reset or destructive test; `amsdp` used for **read-only** measurement only; §13.4 discovery (`docker compose ps`, `alembic_version`, schema introspection) before writing any SQL |
| §14 publication | complete diff reviewed; only this package's files staged; committed and pushed to `origin/hackathon-mvp`; remote SHA verified |
| §15 deployment | standing authority used within its bounds: frontend only, backup first, no migration, no seed, no data change, no volume/credential/infrastructure act |

**Skills unavailable or not applicable:** all of them — no skill package is installed, so the "skill
slot" column of the §4 routing table resolved to governance documents in every case.

**Status: IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT ACCEPTED.**
Acceptance is the Product Owner's decision and is not claimed here.

behaviour is correct *by coincidence of configuration* — exactly the trap the task warned about.
