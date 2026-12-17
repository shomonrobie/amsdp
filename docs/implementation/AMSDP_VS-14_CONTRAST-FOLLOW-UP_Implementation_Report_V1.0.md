# AMSDP — VS-14 — Contrast Follow-up (`D-5`) — Implementation Report — V1.0

| | |
|---|---|
| **Document** | `docs/implementation/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Implementation_Report_V1.0.md` |
| **Status** | `IMPLEMENTED · TESTED` — **not `VERIFIED`** (no browser run), **not `ACCEPTED`** (`D-4` deferred) |
| **Authority** | Product Owner instruction `AMSDP-PO-DECISIONS-D5-D6-01` (2026-12-17), §1 `D-5` — **APPROVED**; recorded in `docs/decisions/AMSDP_POB-40_D-5_VS-14_Contrast_Follow-Up_and_D-6_Branch_Session_Response_Decision_Record_V1.0.md` §2 |
| **Change request** | `docs/decisions/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Change_Request_V1.0.md` — answered, see its §7 |
| **Date** | 2026-12-17 |
| **Scope** | Two inline `field` style objects in two non-protected pages, plus one new contrast test. **No other file changed for `D-5`** |
| **Not authorised / not performed** | No deployment, no rebuild of `amsdp-frontend`, no migration, no `VS-14-OPEN-05` token decision, no protected-file change (`AppShell.js`, `login.js` untouched) |

---

## 1. What was changed — exact

| File | Line | Before | After |
|---|---|---|---|
| `frontend/pages/onboarding.js` | 28 (`const field = { … }`) | `width: '100%', padding: '0.6rem', border: '1px solid #ccc',` | `width: '100%', padding: '0.6rem', border: '1px solid #767676',` |
| `frontend/pages/staff-roles.js` | 36 (`const field = { … }`) | `width: '100%', padding: '0.5rem', border: '1px solid #ccc',` | `width: '100%', padding: '0.5rem', border: '1px solid #767676',` |
| `frontend/tests/vs14-contrast.test.mjs` | appended test (line 233) | — | `test('the onboarding and staff-roles field borders meet the 3:1 non-text floor', …)` — verbatim from the change request §3; no existing assertion modified |

The two style objects are the ones applied at `onboarding.js` lines 43 and 154 (one `<input>`, one `<select>`) and
`staff-roles.js` lines 135, 166, 181, 189 (two `<select>`, two `<input>`) — six controls in total, which is the
finding the change request measured (`#ccc` = 1.61:1 on the card, 1.43:1 on the canvas). `#767676` is the value
`styles/global.css` already uses (4.54:1 on white, 4.05:1 on the canvas).

**Nothing else changed for `D-5`:** no logic, copy, dictionary key, validation, API call, role policy, behaviour,
form layout or token. `var(--border)` was **not** used — the token remains `0 0% 80%` (`#cccccc`) while
`VS-14-OPEN-05` is open.

---

## 2. The test, and the proof it catches the original defect (test-first order)

The approved test reads `const field` from each page's source (no copied colour), rejects `#ccc` explicitly and
requires **≥ 3:1** against both the card (`#fff`) and the canvas (`--background`, parsed from `styles/tokens.css`).
It also pins the number of `style={field}` applications (2 and 4) so a moved style object cannot silently drop
out of the check.

The test was appended **before** the two page edits and run against the unmodified tree:

```
✖ the onboarding and staff-roles field borders meet the 3:1 non-text floor
  AssertionError [ERR_ASSERTION]: onboarding.js: the field border is back on the 1.61:1 #ccc grey
✖ failing tests:
test at tests\vs14-contrast.test.mjs:233:1
ℹ tests 10 · pass 9 · fail 1
```

After the two edits the same file reported `tests 10 · pass 10 · fail 0`.

---

## 3. Real results (2026-12-17, Windows workstation, `E:\amsdp\frontend`)

| Check | Command | Result |
|---|---|---|
| Focused contrast suite (before edits) | `node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/vs14-contrast.test.mjs` | **10 tests — 9 pass, 1 fail** (the new test; catches the defect) |
| Focused contrast suite (after edits) | same | **10 tests — 10 pass, 0 fail** |
| Whole frontend suite | `npm test` | **1,163 tests — 1,161 pass, 0 fail, 2 skipped** (the 2 pre-existing `calendar-render` skips, `VS-14-OPEN-03`; matches the change request §4 prediction exactly) |
| Localisation sweep | `node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/vs14-localisation-sweep.test.mjs` | **6 tests — 6 pass, 0 fail** (a colour value does not enter that sweep) |
| Production build | `npx next build` | **Compiled successfully**, `Generating static pages (29/29)`, no warning or error |
| Browser evidence | — | **NOT PRODUCED.** No headless browser is installed and nothing is deployed. `VS-14-OPEN-02` remains **OPEN**; **no live-browser verification is claimed** |

No live-browser verification is claimed, and `VS-14` overall is **not** re-declared `VERIFIED` or `ACCEPTED` by
this act.

---

## 4. `VS-14` status after this follow-up

| Item | State |
|---|---|
| The six inline `#ccc` control borders | **fixed and TESTED** — `#767676`, ≥ 3:1 on card and canvas, pinned by the new test |
| `VS-14` deliverable | unchanged: `IMPLEMENTED · TESTED` — **not `VERIFIED`** (no browser run), **not `ACCEPTED`** (`D-4` DEFERRED) |
| `VS-14-OPEN-01` (`GATE-PROTECTED-FE`) | closed for the `D-3` act (unchanged); this follow-up touched no protected file |
| `VS-14-OPEN-02` (browser evidence) | **OPEN** — needs a real browser run; this report produces none |
| `VS-14-OPEN-03` (two skipped tests) | **OPEN** — pre-existing `calendar-render` skips unchanged |
| `VS-14-OPEN-04` (stale `amsdp-frontend` image) | **OPEN** — no rebuild or deployment authorised or performed |
| `VS-14-OPEN-05` (`--border` / `--input` token `0 0% 80%`) | **OPEN** — deliberately untouched; the literals stay `#767676` until the token is decided |

---

## 5. Governance and skill compliance (`.clinerules` §6)

- **Applicable governance (`.clinerules` §4):** frontend UI/UX (`saas-frontend-ux.md` as adapted; shared
  components; `frontend/tests/`); documentation (§11/§12 placement and registration); publication (§14);
  deployment boundary (§15.3 — nothing deployed).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Documents read for this report:** the contrast follow-up change request (§1–§6), `POB-39` (format
  precedent), `frontend/pages/onboarding.js`, `frontend/pages/staff-roles.js`,
  `frontend/tests/vs14-contrast.test.mjs`, the `VS-14` implementation report (`VS-14-OPEN-05` and the observed
  follow-up), the `VS-15` closure evidence record §12, `docs/governance/AMSDP_Docs_Index_V1.0.md`.
- **Constraints honoured:** only the two identified pages and the one authorised test file were changed for
  `D-5`; no protected file edited; no unrelated styling; no token decision; tests and build run for real and
  their actual results recorded; no verification or acceptance claimed without evidence.
- **Written to:** `docs/implementation/` (`.clinerules` §11), registered in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 209) and in
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§167, §168). No document was moved or renamed, so no
  migration-manifest entry applies.
