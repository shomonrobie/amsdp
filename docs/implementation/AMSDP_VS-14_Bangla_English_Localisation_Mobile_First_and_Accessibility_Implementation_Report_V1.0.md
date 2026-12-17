# AMSDP — VS-14 — Bangla/English Localisation, Mobile-First Behaviour and Accessibility — Implementation Report — V1.0

| | |
|---|---|
| **Document** | `docs/implementation/AMSDP_VS-14_Bangla_English_Localisation_Mobile_First_and_Accessibility_Implementation_Report_V1.0.md` |
| **Work package** | **VS-14** — Bangla/English localisation, mobile-first behaviour and accessibility across the slices |
| **Gates** | `ARC` (satisfied by the existing architecture — no architectural change), **`PROTECTED-FE` — APPROVED AND IMPLEMENTED 2026-12-17** (`D-3`, `POB-39`; §9) |
| **Opened by this package** | `docs/decisions/AMSDP_VS-14_GATE-PROTECTED-FE_Change_Request_V1.0.md` (answered 2026-12-17 — §9) |
| **Status** | **`IMPLEMENTED · TESTED`** (2026-12-16; the `PARTIAL, GATE-PROTECTED-FE OPEN` qualifier was retired on 2026-12-17 — §9); **not `VERIFIED`**, **not `ACCEPTED`** |
| **Date** | 2026-12-16 |
| **Where written** | `docs/implementation/` (`.clinerules` §11) |

---

## 1. What was delivered

| Area | What changed |
|---|---|
| **Dictionary** | `frontend/lib/i18n.js`: **1,288 → 1,310 keys** in each of `DICT.bn` and `DICT.en` (+22, both languages, 0 keys missing on either side). The new entries are the last hard-coded English strings found on the swept screens: `loadFailed`, `queueLoadFailed`, `queueRefreshFailed`, `actionFailed`, `checkInFailed`, `walkInFailed`, `missedTurnFailed`, `recoveryFailed`, `reorderFailed`, `priorityFailed`, `cancelQueueTitle`, `cancelQueueMsg`, `auditLoadFailed`, `clearSearch`, `search`, `orgStatusActive`, `orgStatusInactive`, `docMobilePlaceholder`, `docRegPlaceholder`, `docQualPlaceholder`, `feeHint`, `langBangla`/`langEnglish` |
| **Screens swept** | `pages/queue.js`, `pages/doctors.js`, `pages/audit.js`, `pages/notifications.js`, `pages/orgs.js`, `pages/patient/index.js`, `components/ui/SearchInput.js` — English literals, error text, placeholders, `aria-label`/`title` attributes and confirmation dialogs now come from the dictionary |
| **Locale persistence** | `getLocale` / `setLocale` / `subscribeLocale`: `localStorage` first, `sessionStorage` mirrored, **`bn` by default** when nothing is stored (and during SSR); an unknown value is refused and **not written**; a storage that throws (private mode, quota) is caught so the page still renders; subscribers are notified only on a real change |
| **Locale-aware formatting** | `localizeDigits`, `fmtNumber`, `fmtCurrency`, `fmtDate`, `fmtTime` — table-driven, **no `Intl`**, so server and browser emit byte-identical output and hydration cannot mismatch. Bangla digits (০–৯), 2-2-3 grouping (`১,২৫০`), trailing zeros kept (`১,২৫০.০০`), money `৳ ১,২৫০.০০` / `Tk 1,250.00`, 24-hour time, invalid / negative / **non-integer minor units return `''`** |
| **Contrast (WCAG AA)** | `styles/tokens.css`: `--muted-foreground` 45%→42% (now `#606d76`, 5.32:1 on card / 4.74:1 on canvas), `--warning` 35%→30% (`#995c00`, 5.40:1), status-waiting 47%→36% (`#b85300`, 4.91:1). `styles/global.css`: `.crumb-sep` `#bbb`→`#5b6b77` (5.51:1); legacy secondary greys raised; **input/select/textarea border `#ccc` (1.61:1) → `#767676` (4.54:1)** and `.branch-select` `#b8cdd8` (1.65:1) → `#767676` — WCAG **1.4.11** non-text contrast, previously failing on every field in the product |
| **Responsive** | `.modal` `min-width:400px` → `min(400px, calc(100vw - 2rem))` — the old floor was wider than a 375 px phone and the `<=360px` override never fired at 375. New phone rule `.content table { display:block; overflow-x:auto; max-width:100% }` inside the `<=768px` block: seven pages (`orgs`, `branches`, `patients`, `staff`, `schedules`, dashboard) render a bare `<table>` straight into the page column, which pushed the whole page sideways instead of scrolling inside itself |
| **Tests** | Four new suites, **32 tests**, all green (see §4) |
| **Out-of-scope repair** | `frontend/pages/staff-roles.js` line 253 — a trailing comma inside a computed index (`ASSIGN[expr,]`) made `next build` fail at HEAD. See §5 |

---

## 2. Acceptance criteria — evidence

| # | Criterion | Evidence | Status |
|---|---|---|---|
| 1 | Every shared screen renders Bangla and English from one dictionary | `vs14-localisation-sweep.test.mjs` block 1 — scans **>40 shared files**, excludes the protected and public trees, asserts the scan really saw them; block 2 — `deepEqual(findings, [])` | **TESTED** |
| 2 | Swept screens actually use the keys | block 3 — `pages/queue.js`, `components/ui/SearchInput.js`, `pages/orgs.js` call the expected `t('<key>')` (e.g. `t('search')`, `t('cancelQueueTitle')`) | **TESTED** |
| 3 | Both dictionaries carry the same keys and the Bangla value is really Bangla | block 5 — every VS-14 key present in `DICT.bn` **and** `DICT.en`, the two values differ, `langBangla`/`langEnglish` literals present | **TESTED** |
| 4 | The two protected files are reported, never silently passed | at 2026-12-16: block 4 reported them (`t.diagnostic`) — `VS-14-OPEN-01`. **After `D-3` (2026-12-17, §9):** the two files are inside the scan and **asserted clean** (`deepEqual(findings, [])`), the act is pinned, and the three keys are asserted in Bangla and English | **TESTED — gate closed for the act** (§9) |
| 5 | The locale survives a restart, defaults to Bangla, refuses unknown values, cannot break the page | `vs14-locale-format.test.mjs` — 12 tests: storage round-trip, default with empty storage and on the server, unknown locale refused **and not stored**, throwing storage tolerated, subscriber notified once per real change | **TESTED** |
| 6 | Numbers, money, dates and times format per locale, identically on server and browser | same suite — 2-2-3 grouping, trailing zeros, `৳ ১,২৫০.০০` / `Tk 1,250.00`, 24-hour time, explicit-locale SSR and browser agreement, Bangla-digit consistency, `''` for invalid input | **TESTED** |
| 7 | Text meets WCAG AA (4.5:1) on every surface it is printed on | `vs14-contrast.test.mjs` — 8 tests reading the **live** `tokens.css`, `global.css` and `Badge.js` text; token-pair table, legacy `color`+`background` rules, secondary text on card and canvas, sidebar link and brand, every `Badge` tone, plus the maths sanity checks (21:1, 1:1, `#767676` = 4.54) | **TESTED** |
| 8 | Control boundaries meet 3:1 (WCAG 1.4.11) | same suite — `input,select,textarea` and `.branch-select` borders ≥3:1 on card **and** canvas; the old `#ccc` asserted to be below 3:1, so the test cannot pass on the defect | **TESTED** |
| 9 | 360 px / 375 px layout holds; nothing pinned wider than a phone; zoom never disabled | `vs14-responsive.test.mjs` — 7 tests: modal floor is viewport-capped, table scrolls at ≤768 px and only there, sidebar hidden + drawer button shown, 44 px touch targets, `.content` can shrink, no fixed `width` >320 px, no `user-scalable=no` / `maximum-scale=1` anywhere in `pages/`, `components/`, `styles/` | **TESTED** |
| 10 | The frontend builds | `npx next build` — **Compiled successfully**, 29 static pages generated (§4) | **TESTED** |
| 11 | Viewport meta is emitted in the served HTML (otherwise a phone renders at 980 px and none of the responsive work is reachable) | the prerendered `frontend/.next/server/pages/404.html` contains `<meta name="viewport" content="width=device-width"/>` — emitted by Next's default document; there is no `pages/_document.js` and none is needed (§4) | **TESTED** |
| 12 | Live browser evidence at 360 px and 1440 px, and contrast measured from computed styles | **no headless browser is installed in `frontend/node_modules`** (no playwright, no puppeteer); the deployed frontend image on the Ubuntu host predates this work package (§5) | **NOT PRODUCED — `VS-14-OPEN-02`** |

---

## 3. Files changed

| File | Change |
|---|---|
| `frontend/lib/i18n.js` | +22 keys in **both** dictionaries; `LOCALE_STORAGE_KEY`, `getLocale`, `subscribeLocale`, `setLocale` reworked for persistence and safe failure; `tIn`, `localizeDigits`, `fmtNumber`, `fmtCurrency`, `fmtDate`, `fmtTime` added/rewritten; `fmtCurrency` now rejects non-integer minor units |
| `frontend/components/ui/SearchInput.js` | `aria-label` default `'Search'` → `t('search')`; clear button `aria-label="Clear search"` → `t('clearSearch')` |
| `frontend/pages/queue.js` | error and confirmation strings → `t('queueRefreshFailed')`, `t('priorityFailed')`, `t('cancelQueueTitle')`/`t('cancelQueueMsg')` and the rest of the queue set |
| `frontend/pages/doctors.js` | placeholders and qualification text → dictionary keys |
| `frontend/pages/audit.js`, `notifications.js`, `orgs.js`, `patient/index.js` | load-failure and status text → dictionary keys |
| `frontend/pages/staff-roles.js` | **build repair only** — the trailing comma in `ASSIGNMENT_STATUS_KEYS[ … ,]` removed (§5) |
| `frontend/styles/tokens.css` | `--muted-foreground`, `--warning`, status-waiting raised to AA |
| `frontend/styles/global.css` | `.crumb-sep` colour; input/select/textarea and `.branch-select` borders → `#767676` (1.4.11); `.modal` viewport-capped floor; `.content table` scroll rule at ≤768 px |
| `frontend/tests/vs14-localisation-sweep.test.mjs` (new) | 5 tests — the sweep, the zero-findings assertion, key usage, protected-file reporting, dictionary parity |
| `frontend/tests/vs14-locale-format.test.mjs` (new) | 12 tests — persistence, defaults, refusal, storage failure, subscribers, formatters, SSR/browser agreement |
| `frontend/tests/vs14-contrast.test.mjs` (new) | 8 tests — AA token pairs, legacy rules, sidebar, Badge tones, 1.4.11 control borders, maths sanity |
| `frontend/tests/vs14-responsive.test.mjs` (new) | 7 tests — modal floor, table scroll, drawer breakpoint, touch targets, shrinkable column, no over-wide fixed width, zoom never disabled |
| `frontend/tests/queue-announcement-w2-integration.test.mjs`, `queue-priority.test.mjs` | the two assertions that pinned the **English** literals in `queue.js` now pin the translated call (`t('queueRefreshFailed')`, `t('priorityFailed')`) — same intent, the string moved into the dictionary |
| `frontend/tests/queue-settings-ux.test.mjs` | one pinned regex followed the input border from `#ccc` to `#767676` (width, padding and 1px border unchanged) |

No backend file changed. No schema, no migration, no seed. `components/AppShell.js` and
`pages/login.js` are **unmodified** (gate open). The public site (`pages/public/**`,
`lib/public/**`) is unmodified and is excluded from the sweep by design.

---

## 4. Tests and results (this session, 16 December 2026, Windows workstation)

| Run | Command | Result |
|---|---|---|
| **Whole frontend suite** | `powershell -NoProfile -ExecutionPolicy Bypass -File var\run_vs14_fe.ps1` (`npm test` in `frontend/`) | **tests 1160 · pass 1158 · fail 0 · skipped 2** (`var/vs14_fe_tests.txt`, `exit=0`) |
| VS-14 sweep | `node --test tests/vs14-localisation-sweep.test.mjs` | **5 pass, 0 fail** |
| VS-14 locale + formatting | `node --test tests/vs14-locale-format.test.mjs` | **12 pass, 0 fail** |
| VS-14 contrast | `node --test tests/vs14-contrast.test.mjs` | **8 pass, 0 fail** |
| VS-14 responsive | `node --test tests/vs14-responsive.test.mjs` | **7 pass, 0 fail** |
| Sweep probe | `node var\vs14_sweep_probe.mjs` | **57 files scanned · attr hits 0 · phrase hits 0 · text hits 2**, both in the protected `pages/login.js` |
| Contrast probe | `node var\vs14_contrast_probe.mjs` | `muted-foreground 5.32 on card / 4.74 on canvas`, `warning 5.40`, `status-waiting 4.91`, `.crumb-sep 5.51`, `#767676` border 4.54 |
| **Production build** | `npx next build` (in `frontend/`) | **Compiled successfully**, 29/29 static pages (`var/vs14_fe_build.txt`) |
| Viewport meta | grep of the prerendered `frontend/.next/server/pages/404.html` | `<meta name="viewport" content="width=device-width"/>` present |

**The two skipped tests are pre-existing and unrelated.** They are the `calendar-render`
SWC-loading tests (`tests/calendar-render.test.mjs`); the same `skipped 2` line appears in
the earlier full-suite captures `var/w6_final_frontend_suite.txt` and
`var/w7_frontend_tests.txt`. Run on its own, `node --test tests/calendar-render.test.mjs`
**passes** (`ok 1 … ok 2 …`) — the skip is an artefact of running that file beside the whole
suite, not a VS-14 regression. It is carried as `VS-14-OPEN-03`, not fixed here.

**A failure found and repaired on the way.** The first `npx next build` of this session
failed with `x Expression expected` at `pages/staff-roles.js:251`. The cause is a trailing
comma inside a computed member access — `ASSIGNMENT_STATUS_KEYS[ … : 'cancelled', ]` — which
is valid in an array literal and **not** valid in `[ ]` indexing. It was introduced by
commit `9bc5ac2` (`VS-04-FU-01`, 2026-12-14), a file this work package did not otherwise
touch. Removing the one character is the whole repair; the build then compiles all 29 pages.
This is reported as an out-of-scope repair, not as VS-14 work.

**Not run, and why.** No browser-driven test: `frontend/package.json` has no playwright,
puppeteer or similar, and `frontend/node_modules` contains none — so no 360 px / 1440 px
screenshot and no computed-style contrast reading was produced in this session
(`VS-14-OPEN-02`). No backend test: no backend file changed.

---

## 5. Two pre-existing environment findings (recorded, not fixed here)

1. **The build was broken at HEAD** since 2026-12-14 by the `staff-roles.js` syntax error in
   §4. Anything that rebuilt the frontend image between 14 and 16 December would have failed
   to build.
2. **The deployed frontend image is stale.** `docker image inspect amsdp-frontend` on the
   Ubuntu host reports `Created 2026-12-09T18:00:21+06:00` — *before* `VS-04-FU-01` and
   before VS-10…VS-13 were published. The running container is healthy, so nothing alarms;
   it simply does not contain those packages' frontend work. This is why browser evidence
   against `192.168.68.108:3100` could not stand in for evidence about this work package:
   what is served there predates it.

Neither finding is a VS-14 defect and neither was repaired beyond the one-character build
fix. Rebuilding and redeploying the frontend is a separate act under `.clinerules` §15 and
is recorded in the register, not here.

---

## 6. Governance and Skill Compliance (`.clinerules` §6)

**Documents read this session (`.clinerules` §12).** `docs/governance/AMSDP_Docs_Index_V1.0.md`
(read first; Revisions 200–202 and the `implementation/` table for the report convention);
`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §5.1 (VS-14 row, `GATE-PROTECTED-FE`
definition, §6 VS-13) and §4 gate table; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
§152–§153 for the publication-record format; `docs/implementation/AMSDP_VS-13_Payment_Recording_Refunds_and_Provider_Boundary_Implementation_Report_V1.0.md`
for the report structure; `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md`
for the decision-request format; `.clinerules` §3, §4, §5, §7, §9, §11, §12, §14.

**Domain routing (`.clinerules` §4).** This task is *Frontend UI, components, pages, forms,
tables, dialogs, a11y, responsive* (+ the *Documentation* row for this report). Governing
documents applied: `saas-frontend-ux.md` as adapted in the governance assessment §3, the
AMSDP UI/UX assessment, the shared components in `frontend/components/`, and
`frontend/lib/i18n.js`.

**Skills: none installed** (`.clinerules` §5 — verified: no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). No skill is claimed.

**Non-negotiables checked.**

- No secret, token or credential was logged, quoted or committed; the demo hint names the
  environment variable and prints no password; `docs/demo/AMSDP_Demo_Credentials_V1.0.md`
  was not read this session.
- No authorisation boundary was touched — this package changed presentation only; the
  server-side scope checks, 404-not-403 rule and the `organization_id` tenant key are
  untouched.
- No audit, schema or migration change; nothing was deleted.
- Protected files (`components/AppShell.js`, `pages/login.js`) and the public marketing site
  are **byte-for-byte unchanged**; the gate was respected, and the request that would
  unlock it was written instead of being acted on.
- No invented capability: every green line above comes from a run in this session whose
  output is on disk under `var/`.
- Unverified work is labelled unverified: browser evidence is `NOT PRODUCED`, the two
  protected files are `OPEN`, and the status is `PARTIAL`.

**Deviations and exceptions.**

1. `frontend/pages/staff-roles.js` — one-character repair of a **pre-existing**
   build-blocking syntax error introduced by `9bc5ac2`, outside the VS-14 file list. It is
   carried in this commit because the build could not otherwise be demonstrated at all.
2. `frontend/tests/queue-settings-ux.test.mjs` — one pinned regex updated to follow the
   input border colour from `#ccc` to `#767676`; the property the test guards (text-field
   sizing) is unchanged.
3. `frontend/tests/queue-announcement-w2-integration.test.mjs` and `queue-priority.test.mjs`
   — assertions that pinned English literals in `queue.js` now pin the `t()` call.
4. `_tools/write_frontend.py` still carries a copy of the old CSS (it is a scaffolding
   generator, not served code); left untouched and noted, not repaired.

---

## 7. Gates, limits and open items

| Item | State | Note |
|---|---|---|
| **`GATE-PROTECTED-FE`** | **CLOSED for the act — 2026-12-17** | `VS-14-OPEN-01` closed. The Product Owner approved the exact change request (`D-3`, `POB-39`); the changes were implemented and tested on 2026-12-17 — **§9**. Per-act: no general licence to edit the two files was granted |
| **`VS-14-OPEN-02`** | OPEN | No live browser evidence (360 px / 1440 px screenshot, computed-style contrast, keyboard focus order). No headless-browser package is installed; adding one is a dependency decision, and the deployed frontend image predates this package, so it cannot serve as evidence |
| **`VS-14-OPEN-03`** | OPEN, pre-existing | `tests/calendar-render.test.mjs` skips 2 tests when run beside the whole suite and passes when run alone (`swc` availability under the test runner). Present before VS-14 (`var/w6_final_frontend_suite.txt`, `var/w7_frontend_tests.txt`) |
| **`VS-14-OPEN-04`** | OPEN, pre-existing | The Ubuntu frontend image (`amsdp-frontend`, built 2026-12-09) predates VS-04-FU-01 and VS-10…VS-13. A rebuild + routine deployment under §15 is authorised but was **not** performed in this package |
| **`VS-14-OPEN-05`** | OPEN, decision | `--border` / `--input` tokens are `0 0% 80%` (`#cccccc`, 1.61:1) and are used for card and divider borders. Control borders are fixed (1.4.11); decorative card borders were **not** changed because that alters every card in the product and is a design decision |
| `GATE-ARC` | not triggered | No architectural change |
| `GATE-MIG` | not triggered | No migration; `amsdp` / `amsdp_demo` untouched |
| `GATE-CRED`, `GATE-MSG`, `GATE-PAY` | not triggered | No credential, channel or provider involved |

**Status: `IMPLEMENTED · TESTED — PARTIAL, GATE-PROTECTED-FE OPEN`.** Not `VERIFIED`
(no independent second artefact), not `ACCEPTED`.

**Update 2026-12-17 (§9): the gate was answered and the act implemented — `VS-14` = `IMPLEMENTED · TESTED`
(the `PARTIAL` qualifier retired). Still not `VERIFIED` (no browser run) and not `ACCEPTED` (`D-4` deferred).**

---

## 8. Where this report is written

`docs/implementation/AMSDP_VS-14_Bangla_English_Localisation_Mobile_First_and_Accessibility_Implementation_Report_V1.0.md`,
registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 203) and in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§154). No document was moved or
renamed, so no migration-manifest entry applies (`.clinerules` §11). The change request it
opens is in `docs/decisions/`, the folder used for the existing
`AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md`.

---

## 9. Post-approval closure — `GATE-PROTECTED-FE` answered and implemented (2026-12-17)

**Authority:** Product Owner instruction `AMSDP-PO-VS16-DECISIONS-01`, item 3; recorded in
`docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`
and in the change request §9. **Exact changes only** — nothing in §1–§8 above is rewritten; §6's statement that
the two protected files were byte-for-byte unchanged describes the 2026-12-16 state and is superseded for the
gate by this section.

| Change | Result |
|---|---|
| `frontend/lib/i18n.js` | `menuLabel` (`মেনু` / `Menu`), `breadcrumbLabel` (`ব্রেডক্রাম্ব` / `Breadcrumb`), `loginDemoHint` (`ডেমো: admin · পাসওয়ার্ড হোস্টের .env ফাইলে (AMSDP_DEMO_PASSWORD)` / `Demo: admin · password in the host .env (AMSDP_DEMO_PASSWORD)`) added to **both** dictionaries |
| `frontend/components/AppShell.js` | line 228 `aria-label="Menu"` → `aria-label={tIn(locale, 'menuLabel')}`; line 229 `aria-label="Breadcrumb"` → `aria-label={tIn(locale, 'breadcrumbLabel')}` |
| `frontend/pages/login.js` | lines 32, 34 border `#ccc` → `#767676`; line 39 demo hint → `{t('loginDemoHint')}` at `color:'var(--muted-foreground)'` |
| `frontend/tests/vs14-localisation-sweep.test.mjs` | protected-file reporting block replaced by a zero-findings assertion for the two files (no exemption list), the act pinned, the three keys asserted in both languages |
| `frontend/tests/vs14-contrast.test.mjs` | new test: the sign-in borders ≥3:1 on card and canvas, `#888` gone, `--muted-foreground` ≥4.5:1 |

**One recorded implementation detail.** The change request wrote `t('menuLabel')` / `t('breadcrumbLabel')`; the
shell uses `tIn(locale, …)`, its existing helper for every other string, because `t()` reads the session locale
the server cannot see and a server-rendered component calling it produces the hydration mismatch
(error #418/#423) documented in `frontend/lib/i18n.js`. The rendered strings and the dictionary keys are exactly
the approved ones; the change request §7's "sidebar links … already call `t()`" was imprecise.

**Tests (real runs, 2026-12-17, Windows workstation):** the five related suites together **37 passed / 0 failed**;
whole frontend suite `npm test` **1,162 tests — 1,160 pass, 0 fail, 2 skipped** (the pre-existing
`calendar-render` artefact, `VS-14-OPEN-03`); `npx next build` **Compiled successfully**, 29/29 static pages;
prerendered `.next/server/pages/login.html` contains the Bangla hint and not the English one.

**Not produced:** live browser evidence (no headless browser; nothing deployed) — `VS-14-OPEN-02` remains
**OPEN**. Status after this section: **`IMPLEMENTED · TESTED`**, not `VERIFIED`, not `ACCEPTED`. No release or
deployment is authorised by the gate answer.

**Observation recorded while verifying the act — NOT fixed (outside `D-3`'s exact-change scope).** Two
**non-protected** pages carry their own inline control border at the old grey: `frontend/pages/onboarding.js`
line 28 (`field = { …, border: '1px solid #ccc', … }`, applied to every onboarding input at line 43) and
`frontend/pages/staff-roles.js` line 36 (`field = { …, border: '1px solid #ccc', … }`). An inline style
overrides the `#767676` rule in `styles/global.css`, so those inputs are still at 1.61:1 (WCAG 1.4.11) — the
statement in the change request §5 that "no input in the product is left below 3:1" is therefore **not true of
these two pages**. Neither file was edited: `D-3` approved exact changes to `AppShell.js` and `login.js` only,
and the VS-14 sweep is a literal scan that does not look at colour values. Proposed follow-up for a separate
PO decision: change both to `#767676` (or `var(--border)` once `VS-14-OPEN-05` is decided) and add both files
to the contrast test's control-border check.



