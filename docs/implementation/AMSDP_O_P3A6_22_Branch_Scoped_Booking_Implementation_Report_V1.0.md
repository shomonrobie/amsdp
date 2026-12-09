# AMSDP — O-P3A6-22: a booking lands in the branch whose slot was on screen

**Implementation report · V1.0 · 2026-12-08**

**Status: IMPLEMENTED · TESTED · NOT VERIFIED live · NOT ACCEPTED.**

| Claim | Grade | What backs it |
|---|---|---|
| The booking route honours a branch the caller names | **IMPLEMENTED** | `backend/appointment/main.py`: new optional `branch_id` on the create payload, a tenant-membership check, a booking-authority check, and a strict resolution flag |
| A slot shown in branch A can no longer be written into branch B | **IMPLEMENTED + TESTED** | 7 behavioural HTTP/SQL tests in `backend/appointment/tests/test_branch_scoped_booking.py`, 10 contract tests in `backend/tests/test_appointment_branch_scope_contract.py`, 9 frontend tests in `frontend/tests/appointment-branch-scope.test.mjs` |
| The screen sends the branch it displayed | **IMPLEMENTED + TESTED** | `frontend/lib/calendar/grid.js` carries `branch_id`/`schedule_id`/`branch_ids`; `frontend/pages/appointments.js` scopes the grid, the doctor list and the write body to it |
| A language switch reaches the screen already open | **IMPLEMENTED + TESTED** | `lib/i18n.js` subscriber set, `lib/use-locale.js` (`useSyncExternalStore`), 6 tests in `frontend/tests/voice-pack-localisation.test.mjs` |
| It works against a real database | **TESTED** | `22 passed` in 34.93 s against `amsdp_test` — the connected database and Alembic revision were printed by the harness probe |
| It works in a browser, and is deployed | **NOT VERIFIED** | No browser run was performed and nothing was deployed (§7) |
| The Product Owner has signed it | **NOT ACCEPTED** | No acceptance exists |

**Label note.** The work was commissioned as `O-P3A6-18`. That label is **already assigned** — register
§108, line 8507, the client-attested voice-pack delivery row — and `O-P3A6-1…O-P3A6-21` are all in use.
This package therefore carries the next free label, **`O-P3A6-22`**, and the 21 comment occurrences of the
old string in the files below were renamed to it before publication (`O-P3A6-18` no longer appears in any
file this package owns; its own subject — the client-attested delivery row — is untouched).

---

## §1 Task and authority

The instruction was to make a booking land in the branch whose slot was displayed: no cross-branch
borrowing, no slot on screen that the displayed branch never published, without deleting the Q4
`appointment.book_cross_branch` grant and without breaking locale reactivity on the voice-pack screen.

| Governing document | What it decided here |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §4–§8 | Branch and organisation are the location of an appointment; a booking is filed where the doctor is published |
| `.clinerules` §3 | Server-side enforcement; the principal's branch from the token, never the body; a foreign branch answers **404**, never 403; denials audited |
| `.clinerules` §4 | Routes the task to the backend-API, multi-tenant and frontend rows; no installed skill, so the governance documents are the source |
| `.clinerules` §13.5 | A destructive, purging suite may only run against a dedicated test database |
| `docs/implementation/AMSDP_Owner_Decisions_Q1_Q5_Appointment_Reliability_Implementation_Report_V1.0.md` | Q4: the cross-branch capability is a real, granted, audited path — it must survive this fix |

**Skills.** None installed (§5 of `.clinerules`: no `.clinerules/skills/`, `.claude/skills/` or repo
`skills/`). No skill was used or claimed; the governance documents above were used instead.

---

## §2 The defect, stated precisely

Two **independent** fallbacks had to be corrected, because fixing either alone leaves the defect reachable.

| # | Where | What it did | Why it produced a wrong branch |
|---|---|---|---|
| 1 | `frontend/lib/calendar/grid.js` `slotsForDate` | Merged every schedule the caller could read into one cell per start time, keeping only `doctor_id` | A cell was an anonymous time. 16:00 published by branch B appeared in branch A's grid, and the cell carried no way to say which branch published it |
| 2 | `frontend/pages/appointments.js` | Built the doctor list from `getActiveBranch()` and fell back to *every* doctor when the scoped list came back empty | The "empty answer" — the correct answer for a branch where nobody works — was overwritten with another branch's directory |
| 3 | `backend/appointment/main.py` `create_appointment` → `_resolve_location` | Resolved the branch from `auth.branch_id`, then fell back to **any** reachable branch's schedule for that doctor | The write landed wherever a schedule happened to exist, not where the operator was working. A branch-scoped `org_admin` could therefore book 16:00 into a branch that never published 16:00 |

The observable symptom, in the owner's words, was a booking that "jumped" to another branch, and a grid
that offered hours the displayed branch did not publish.

---

## §3 What changed

### 3.1 Backend — `backend/appointment/main.py` (+61 / −7)

1. **New optional payload field** `branch_id: Optional[str] = None` on `AppointmentCreate`, documented as
   *the branch whose slots the operator was looking at*. Optional, because older clients send nothing and a
   branch-scoped caller's branch already comes from the token.
2. **Tenant membership first, then authority** — in that order, both answering the same non-disclosing
   `404 "branch not found"`:

   ```python
   if requested_branch is not None and not branch_in_organization(
           session, requested_branch, auth.organization_id):
       raise HTTPException(404, "branch not found")
   if requested_branch is not None and not _may_book_branch(auth, requested_branch):
       raise HTTPException(404, "branch not found")
   ```

   The order is load-bearing. `branch_accessible` answers `True` for an `org_admin` **without looking at the
   tenant at all**, so asking "may I book there?" first would let a foreign branch reach resolution and be
   answered "this doctor publishes nothing there" — the right status code for the wrong reason, from the
   wrong layer. Tenant membership is asked first, so a foreign branch never becomes a scheduling question.
3. **`strict_branch`** on `_resolve_location`, set to `bool(requested_branch)`. When true the cross-branch
   fallback loop is skipped, and "nothing published in the branch that was asked for" raises

   ```
   422 doctor_not_at_branch: this doctor has no published schedule at the selected branch
       on that date — pick another doctor or branch
   ```

   a next step that reads differently from "that slot is full", which is what it is.
4. **The resolved branch is used consistently** — the retirement guard and the appointment's own branch now
   fall back to `booking_target` (`requested_branch or auth.branch_id`) instead of `auth.branch_id`.

**What was deliberately *not* changed.** A caller that names **no** branch keeps the pre-feature resolution
exactly: the token's branch first, then any branch it may book into. That is not an oversight. The Q4
`appointment.book_cross_branch` grant *is* a branch-scoped receptionist booking into a branch she did not
name; making every token branch strict would delete that path. Strictness follows **what the caller named**,
not what the token carries — and the grid now names the branch on every booking, so the flow that had the
defect is the flow that is strict. `appointment/tests/test_cross_branch_capability.py` still passes (5
tests), which is the guard against this fix quietly removing Q4.

### 3.2 Frontend — the grid carries the branch, the page obeys it

| File | Change |
|---|---|
| `frontend/lib/calendar/grid.js` (+19 / −1) | `slotsForDate` stamps each cell with `branch_id`, `schedule_id` and the full `branch_ids` it was seen in. A doctor publishing 09:00 in two branches yields one cell that knows both |
| `frontend/lib/calendar/booking.js` (+2 / −0) | 24th refusal: marker `doctor_not_at_branch` → `branchNoSchedule` → caption key `errBranchNoSchedule` |
| `frontend/pages/appointments.js` (+76 / −19) | `branchContext` = the page's own branch filter, else the token's branch, else organisation-wide (**`getActiveBranch()` is deliberately not used** — it would silently turn "all branches" into one branch); `branchSchedules` filters the schedule list once and is used by the grid, the day view, the slot picker and `preferredDoctor`; the doctor fetch no longer falls back to every doctor when a scoped answer is empty; `openBooking` records the branch that published the clicked cell; the POST body sends `branch_id: book.branchId \|\| branchContext \|\| ''` |
| `frontend/lib/i18n.js` (+30 / −0) | `subscribeLocale`/`notifyLocale`; `setLocale` notifies **once, and only on a real change**; `t()` stays a pure read. Plus `aptErrBranchNoSchedule` in Bangla and English |
| `frontend/lib/use-locale.js` (new, 26 lines) | `useLocale()` = `useSyncExternalStore(subscribeLocale, getLocale, serverLocale)`; the server snapshot is `'bn'`, so hydration cannot mismatch |
| `frontend/pages/voice-packs.js` (+12 / −2) | Subscribes with `useLocale()`; server problem codes render as `t(problemLabel(p))` **with the verbatim code beside them in `<code>`**, so nothing the server said is lost |
| `frontend/tests/appointment-booking-feedback.test.mjs` (+5 / −2) | `REFUSAL_KEYS` count 23 → **24**, with the reason the new code needs its own next step |

`problemLabel` already existed at HEAD in `frontend/lib/voice-pack-upload.js` (line 533, unmodified by this
package) — the screen was not translating the codes it printed, it was printing them raw.

### 3.3 Not committed in this package, and why

`frontend/components/AppShell.js` carries one hunk of this work — the shell reads `useLocale()` instead of
keeping its own `useState` copy, which is what let a switch re-render the navigation and leave the page in
the old language. That file **also** carries the owner's in-flight public-site work (a `publicT` import, a
`/public?lang=` link, the language link's `href`). `.clinerules` §14.2 forbids committing unrelated work, so
the shell's one-line subscription is **left uncommitted** with the owner's branch. Nothing in the published
tree depends on it: `setLocale` still notifies, every page that renders `t()` subscribes itself, and the
HEAD shell keeps its own copy — coherent, just not yet reactive. Raised as **D-1** and open item **O-2**.

---

## §4 The tests, and what each class proves

| Module | Tests | Class | What it pins down |
|---|---|---:|---|
| `backend/tests/test_appointment_branch_scope_contract.py` | 10 | **pure AST — opens no database of its own** (though the pytest session still has to be pointed at a permitted test database, because the harness guard is session-level) | the contract carries the branch the operator was looking at; a named branch must belong to the caller's tenant **before** anything is asked about it; the resolution is strict only when a branch was named; the cross-branch fallback is *gated, not removed*; an empty branch answers `doctor_not_at_branch` instead of guessing; the resolution never reads the branch from the token; the booking authority is the narrow cross-branch grant; both written branches and the audit follow the resolved location; the screen sends the branch it displayed |
| `backend/appointment/tests/test_branch_scoped_booking.py` | 7 | **behavioural — real HTTP, real rows, dedicated test database** | naming a branch that published nothing → `422 doctor_not_at_branch`, **nothing written anywhere**; the refusal names the next step; three times published only by the other branch are all refused; naming the branch the doctor works in → `201` filed there, and the audit event carries the same branch; another tenant's branch → `404 "branch not found"`, never a confirmation; a caller naming no branch keeps the pre-feature resolution (`201`, the only published branch answers); a branch-scoped caller without the grant naming no branch is still refused |
| `appointment/tests/test_cross_branch_capability.py` | 5 | regression, unchanged | Q4 survives: without the grant the other branch is unreachable; with it the booking crosses and is audited as such; the grant does not unlock reading; revocation applies to the next request |
| `frontend/tests/appointment-branch-scope.test.mjs` | 9 | node --test, source contract | the grid stamps the publishing branch; the page scopes schedules, doctors and the POST body; `strict_branch=bool(requested_branch)` is exactly what the server received; the empty answer is not back-filled with every doctor |
| `frontend/tests/voice-pack-localisation.test.mjs` | 6 | node --test, one real module + source contract | `setLocale` notifies once and only on a real change; a throwing listener does not stop the others; `useLocale` subscribes through `useSyncExternalStore` with a `'bn'` server snapshot; the voice-pack screen subscribes and translates codes; the upload form stays translated |

The behavioural module deliberately compares **audit counts** rather than demanding an empty table: the
audit trail is append-only and outlives `purge_org`, so "empty" is not an assertion a correct system can make
(`.clinerules` §3).

---

## §5 The runs, as they actually happened

| # | Command | Result |
|---|---|---|
| 1 | `cd backend; . ../_tools/amsdp_test_db_env.ps1 -Verify` | `connected database = amsdp_test; alembic revision = d1a4c7e92b38` — the target proven from inside the connection, not from a variable |
| 2 | `python -m pytest -q --tb=short tests/test_appointment_branch_scope_contract.py appointment/tests/test_branch_scoped_booking.py appointment/tests/test_cross_branch_capability.py` | **22 passed**, 3 warnings, **34.93 s**, exit 0 |
| 2b | `python -m pytest -q tests/test_appointment_branch_scope_contract.py`, re-run alone **after** the label rename | `.......... 10 passed in 0.52s` |
| 3 | `cd frontend; npm test` | **1029 tests · 1027 pass · 0 fail · 2 skipped**, exit 0 — recorded twice in the same tree (3 857 ms, then 3 186.87 ms), identical counts |
| 4 | `node --test tests/appointment-branch-scope.test.mjs tests/voice-pack-localisation.test.mjs` | **15 tests · 15 pass · 0 fail · 0 skipped**, 112 ms, exit 0 — the 15 new ones |
| 5 | `npm run build` | `✓ Compiled successfully` — full route table emitted, no compile error |
| 6 | label rename check | `O-P3A6-18` occurrences left in this package's files: **0**; `git diff --numstat` unchanged, so the rename touched comments only |
| 7 | refusal vocabulary, executed rather than read | `REFUSAL_KEYS` = **24** keys, `branchNoSchedule` present, `refusalCode({detail:'doctor_not_at_branch'})` returns the **string** `'branchNoSchedule'`; `aptKey()` in `appointments.js` prefixes `apt` and capitalises, so the caption resolved is `aptErrBranchNoSchedule` — which exists in Bangla (`i18n.js:372`) and English (`i18n.js:1258`). The chain closes with no gap |
| 8 | **no lint gate exists** | `eslint` is not a dependency, there is no `.eslintrc*` or `eslint.config.*` in `frontend/` or the repository root, and `npx eslint` would fetch an unconfigured tool from the registry — so **it was not used as evidence and no lint result is claimed**. Module parsing is covered by `node --test`, which imports every changed frontend module, and by the build |
| 9 | the harness guard fired, and that is recorded | running the AST-only module **without** the environment was refused before the first test — `ERROR: this session would write to a database no test may use … refusing a test session against 'amsdp'`. The module opens no connection, but the guard is **session-level**, so it was re-run under `_tools/amsdp_test_db_env.ps1` (row 2b). Recorded because it corrects a tempting claim: "database-free test, no harness needed" is false here |

**The database this ran against.** `_tools/amsdp_test_db_env.ps1` refuses `amsdp`, `amsdp_demo`, `postgres`,
`template0` and `template1` by name before it reads a credential, refuses any name not matching
`amsdp[A-Za-z0-9_]*_test`, and sets `AMSDP_TEST_MODE=destructive` / `AMSDP_TEST_TARGET` /
`AMSDP_TEST_CONFIRM` from what it just chose. `amsdp` — the development/demo database of record
(`.clinerules` §13.5) — was **not** touched, and no migration, seed, reset or DDL was run by this work
package: the Alembic revision is the same before and after (`d1a4c7e92b38`).

The two skipped frontend tests are the same two skipped in earlier records of this suite; this package
neither added nor removed a skip.

---

## §6 What is *not* verified

| Gap | Why it matters | Status |
|---|---|---|
| **No browser run.** Nothing clicked a cell in branch A in a real browser and watched the POST carry branch A | The logic is asserted; the rendered behaviour is not | **NOT VERIFIED** — **O-3** |
| **Nothing deployed.** The Ubuntu host still runs the previously published revision | The fix is not in front of a user | **NOT DEPLOYED** — **O-4**. `.clinerules` §15 would authorise the deployment; it was not performed in this package |
| **The full backend suite was not run** — the affected modules plus the Q4 regression module were | A wide regression is CI's job (`.github/workflows/ci.yml`: pytest on PostgreSQL 16 in the destructive class, plus the seed class) | Unexecuted here, and reported as unexecuted (**D-4**) |
| **The build was run against the working tree**, which also holds the owner's in-flight public-site files | It proves the tree compiles; it is not evidence for the published subset *alone* | Disclosed as **D-5** |
| **Accepted** | — | **NOT ACCEPTED** |

---

## §7 Governance and skill compliance (`.clinerules` §6)

| Domain (§4 routing table) | Document applied | Evidence it was followed |
|---|---|---|
| Backend API / service endpoints | `saas-application-security.md` (as adapted, Assessment §3), Business Rules Parts II–X | the branch is enforced server-side in the route, not in the screen; the refusal is a typed code the client translates; the tenant check precedes the authority check |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (adapted), Business Rules §4–§6, `backend/common/branch_scope.py` | `branch_in_organization` is the tenant gate; a foreign branch answers `404 "branch not found"`; `organization_id` remains the only tenant key |
| Authentication, authorisation, RBAC | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–§8, `backend/common/permissions.py` | `_may_book_branch` decides whether a named branch is bookable; the Q4 capability is unchanged and the principal's branch still comes from the token |
| Frontend UI, components, pages, forms | `saas-frontend-ux.md` (adapted), `frontend/lib/i18n.js` | every new caption exists in Bangla and English; the refusal is translated rather than pasted; the page follows the control in front of the operator |
| Audit / data integrity | `saas-observability.md` (adapted, redaction + denial recording), `backend/common/audit.py`, Business Rules Part X | the audit event is written with the resolved branch; the tests compare counts because the trail is append-only; no audit row is deleted or rewritten |
| LLM / agent execution | `.clinerules` §8–§9 | no secret was read, printed or committed; the environment probe prints a database name and a revision only |

**Skills.** None installed; none used or claimed. The routing rows above resolve to governance documents, as
`.clinerules` §5 requires when a skill is unavailable. This is stated rather than dressed up as skill use.

**Non-negotiables checked one by one (§3).** No secret, token or credential is logged or exposed. The screen
is not the boundary: the server refuses a wrong-branch booking even if a client sends one, and the tests
prove it through HTTP. The principal's organisation and branch come from the token; the body's `branch_id` is
a *request* that is checked, never trusted. A cross-tenant branch fails closed as **404**, not 403. The tenant
key is unchanged. The audit trail is appended, never rewritten. The refusal is recorded, not swallowed. No
schema change, so no migration was needed or written. No capability is claimed that was not verified — §6
lists the gaps.

## §8 Deviations and disclosures

| # | Deviation | Reason | Consequence |
|---|---|---|---|
| **D-1** | The `AppShell.js` locale subscription is **not in this commit** | The file also carries the owner's in-flight public-site hunks; §14.2 forbids committing unrelated work | The published shell keeps its own locale copy: pages re-render on a switch, the shell's own nav still updates through its `setL`. No published file imports anything missing |
| **D-2** | The label was **renamed** from the commissioned `O-P3A6-18` to `O-P3A6-22` | `O-P3A6-18` was already assigned (register §108, line 8507) and `O-P3A6-1…21` are all in use | 21 comment occurrences renamed **before** publication; both test suites were re-run afterwards, so every recorded run is post-rename |
| **D-3** | No browser run | Not performed | `NOT VERIFIED` for rendered behaviour; the contract and the HTTP surface are covered |
| **D-4** | Only the affected backend modules were executed (22 tests), not the full collection | Time and the CI parity rule: the full destructive class belongs to CI's PostgreSQL job | Reported as unexecuted, never as passing |
| **D-5** | `npm run build` ran against the working tree, which also holds the owner's in-flight frontend work | A stash is forbidden (`.clinerules` §9/§14.2), so the tree could not be reduced to the published subset | The compile result is evidence for the tree as it stands, not for the subset alone |
| **D-6** | The commit cannot cite its own SHA | Mechanical | The SHA is added by a second, documentation-only commit, following the Revision 122/117 precedent |

## §9 Open items

| # | Item | Owner decision needed? |
|---|---|---|
| **O-1** | Ratify `O-P3A6-22` as this package's label, or renumber it | Yes — label policy |
| **O-2** | Commit `AppShell.js`'s `useLocale()` subscription when the owner's public-site work is published (D-1) | No — it rides with the owner's commit |
| **O-3** | Perform the browser run: switch branch, click a cell, watch the POST body carry that branch, and confirm the refusal appears in the operator's language | No — verification work |
| **O-4** | Deploy the published revision to the Ubuntu host (§15 authorises it; no migration is required — the Alembic revision is unchanged) | No — standing authority |
| **O-5** | A caller that names **no** branch keeps the old cross-branch resolution. If the owner wants strictness there too, that is a **Q4 decision** — it would remove the receptionist cross-branch path, not fix a defect | Yes — it reverses Q4 |
| **O-6** | The locale listener set in `lib/i18n.js` is module-level; in dev fast-refresh a stale listener could survive until unmount. The unsubscribe is returned and the test covers unsubscribe, but only a browser run proves the dev behaviour (O-3) | No — verification work |

---

## §10 Files in this work package

| File | Δ / size | Purpose |
|---|---|---|
| `backend/appointment/main.py` | +61 / −7 | the payload field, the tenant gate, the authority gate, `strict_branch`, the typed refusal, `booking_target` |
| `backend/tests/test_appointment_branch_scope_contract.py` | **new**, 202 lines, 10 tests | AST contract; runs without a database |
| `backend/appointment/tests/test_branch_scoped_booking.py` | **new**, 164 lines, 7 tests | behavioural HTTP/SQL evidence on the dedicated test database |
| `frontend/lib/calendar/grid.js` | +19 / −1 | a cell knows which branch(es) published it |
| `frontend/lib/calendar/booking.js` | +2 / −0 | the 24th refusal code and its caption key |
| `frontend/lib/i18n.js` | +30 / −0 | locale subscribers; `aptErrBranchNoSchedule` in both languages |
| `frontend/lib/use-locale.js` | **new**, 26 lines | `useSyncExternalStore` hook with a server snapshot |
| `frontend/pages/appointments.js` | +76 / −19 | branch context, scoped schedules and doctors, slot→branch, POST body |
| `frontend/pages/voice-packs.js` | +12 / −2 | locale subscription; translated problem codes |
| `frontend/tests/appointment-branch-scope.test.mjs` | **new**, 136 lines, 9 tests | the screen half of the contract |
| `frontend/tests/voice-pack-localisation.test.mjs` | **new**, 110 lines, 6 tests | locale reactivity and code translation |
| `frontend/tests/appointment-booking-feedback.test.mjs` | +5 / −2 | `REFUSAL_KEYS` 23 → 24 |
| `docs/implementation/AMSDP_O_P3A6_22_Branch_Scoped_Booking_Implementation_Report_V1.0.md` | this file | the record |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §118 | the register row |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | Revision 164 + one `implementation/` row | the index obligation of §12 |

No schema change, no migration, no dependency added, no `package.json` change, no `.env` or compose change, no
deployment.

## §11 Publication

**Staged by explicit path, never wholesale.** `.clinerules` §14.1 steps 4–6, reviewed with
`git diff --cached` before the commit. The working tree also holds the owner's in-flight public-site work,
which was **left unstaged**: `frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`,
`frontend/lib/auth.js`, `frontend/pages/_app.js`, `frontend/pages/index.js`, `frontend/pages/login.js`,
`frontend/pages/public/`, `frontend/lib/public/`, `frontend/components/public/`, `frontend/styles/public.css`,
`frontend/tests/public-site.test.mjs`, and the three untracked owner documents under `docs/`.

**Import closure.** Every module the published files import is published with them: `lib/use-locale.js` is
new and included; `lib/i18n.js` still exports `getLocale`/`setLocale`/`t`/`tIn`, so the HEAD `AppShell.js`
keeps compiling; `lib/voice-pack-upload.js` is unmodified at HEAD and already exports `problemLabel`.

**Commit SHA, the pushed remote reference and the host's state at deployment time are recorded in register
§118 and Docs Index Revision 164.** Published as **`338572c900f636e44f8980370879fcbdba384ea4`**
(`1a62a2e..338572c`, **15 files, +1252 / −31**), confirmed by `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp` returning the same SHA. A commit cannot cite its own SHA (D-6), so it is
recorded here by a second, documentation-only commit, following the Revision 122 and 117 precedent. The trail:
`338572c` (this work package) → `afde73c` (the SHA recorded here, in register §118 and in Docs Index Revision
164) → `cfe6b41` (six blank lines trimmed from this report). This paragraph is added by the last
documentation-only commit of the package; its own SHA is `git log -1`.
**Deployment state at publication: not deployed** — the Ubuntu host still ran `ab94dc4` (register §117), so at that
moment the fix was in the branch, not in front of a user. **Superseded on 2026-12-09: the package is deployed.**
See §12.

---

## §12 Deployment record (2026-12-09)

Executed under `.clinerules` §15 and runbook Amendment A-2 §14 — routine application deployment only: **no
migration, no seed, no reset, no `.env` or credential change, no volume or network operation**, and `db` was
neither rebuilt nor restarted. Full table in register §118; this section is the package-level record.

| Safeguard | Evidence |
|---|---|
| **A — source** | Windows `hackathon-mvp`, `HEAD = 1c2941b` = `git ls-remote origin hackathon-mvp`; the owner's 14 working-tree entries were **not** deployed |
| **B — host** | `ab94dc4` → **`1c2941b`**, fast-forward only, `git stash list` empty, the three host-only untracked paths untouched |
| **Transport** | the host has **no GitHub credential** (`Permission denied (publickey)`; DNS, `https` → 200 and TCP 22 fine), so `git fetch origin` cannot run there and the recorded bundle transport was used — 57 287 B, verified on both ends, fetched into `refs/remotes/origin/hackathon-mvp`, then `--ff-only` |
| **C — backup** | `amsdp_amsdp_20261209-105154.sql.gz`, **1 818 029 B**, `gzip -t` OK, SHA-256 `e5ed8b2b…eea3069`, mode-700 directory outside the tree |
| **D — deploy** | **`appointment` + `frontend` only**, decided from the published diff; `pre-1c2941b` images tagged first; `_tools/amsdp_rebuild.sh appointment frontend` |
| **E — verify** | 10/10 healthy, **0 restarts**; the two rebuilt containers started `2026-12-09T04:55:59Z`, `db` still `2026-12-03T09:01:15Z`; `doctor_not_at_branch` × 2 in the running `/app/main.py`; the new caption inside `_app-f9284d83770d7277.js`; 8110–8117 + 3100 → 200; booking route → 401; 0 tracebacks / 0 errors; Alembic `d1a4c7e92b38` unchanged |
| **No data written** | 421 / 268 / 2 994 / 2 390 / 21 200 / 15 — identical before and after |

**What this changes about the grade.** The deployed artefact is now confirmed by independent host-side reads, so
`NOT DEPLOYED` is retired and **O-4** is closed. It does **not** make the package `VERIFIED` in the browser sense:
**O-3** — the rendered switch-branch → click-cell → POST → refusal path — has still not been run, and neither has
**O-2**'s full backend suite. Status: **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT
ACCEPTED**.

**New open item O-7.** The host cannot fetch from GitHub, so the bundle transport was needed on this deployment as
on the previous ones. Either the host gets a read-only deploy key or the runbook records the bundle as the normal
path; both are owner decisions, and until one is taken every deployment re-diagnoses the same gap.

**One measurement correction, disclosed.** An early probe reported `HEAD=1c2941b` as the host's revision. It was
not: the sample sat inside a PowerShell double-quoted string, so `$(git rev-parse HEAD)` executed on **Windows**
(the accompanying `wc` failure was the tell). The host's true state, `ab94dc4`, was re-established from
`git reflog` and re-read with no substitution. Every host value in this section was obtained that way.
