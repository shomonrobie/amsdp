# AMSDP — VS-14 — Contrast Follow-up Change Request — V1.0

| | |
|---|---|
| **Document** | `docs/decisions/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Change_Request_V1.0.md` |
| **Question owner** | Product Owner |
| **Raised by** | `VS-14` follow-up to the observation recorded in the `VS-14` implementation report §9 and register §164 (2026-12-17) |
| **Relationship to `D-3`** | `D-3` (`AMSDP-PO-VS16-DECISIONS-01`) approved exact changes to `AppShell.js` and `login.js` only. These two pages were **outside** that scope and were recorded, not edited. This request asks for a **separate** act on two **non-protected** files |
| **Files the request covers** | `frontend/pages/onboarding.js` (one colour value in one style object) and `frontend/pages/staff-roles.js` (the same, in one style object) — **plus one new test** in `frontend/tests/vs14-contrast.test.mjs`. **No other file.** |
| **Status** | **PREPARED — NOT APPLIED** at issue. Neither page was edited to produce this brief; both were byte-for-byte as committed in `80a4ae6` |
| **Status after the answer** | **APPROVED (`D-5`), exact changes only — and implemented 2026-12-17.** PO instruction `AMSDP-PO-DECISIONS-D5-D6-01`, recorded in `POB-40` (`docs/decisions/AMSDP_POB-40_D-5_VS-14_Contrast_Follow-Up_and_D-6_Branch_Session_Response_Decision_Record_V1.0.md`) and in §7 below |
| **Status if unanswered** | The six controls on these two pages keep an inline `1px solid #ccc` border (1.61:1 on white, 1.43:1 on the canvas) — the only controls in the product still below the 3:1 non-text floor |
| **Related open item** | `VS-14-OPEN-05` (the `--border` / `--input` token is `0 0% 80%` = `#cccccc`) stays **OPEN** either way; this request does not decide that token |

---

## 1. The request, in one paragraph

Two pages that were *not* in the `D-3` scope each define their own inline `field` style object and apply it to
every control they draw. Both objects carry `border: '1px solid #ccc'` — the same 1.61:1 grey that
`styles/global.css` and the two sign-in fields no longer use. An inline style overrides the `#767676` rule in
`global.css`, so the onboarding form (one input, one select) and the staff-roles change form (two selects, two
inputs) are the only controls in the product still below the **3:1** non-text requirement (WCAG 1.4.11). The fix is
the same one applied to the sign-in card: `#ccc` → `#767676`. **Nothing here touches behaviour, copy, the
dictionary or the `--border` token.**

---

## 2. What was measured

| File | Line | What is there now | Why it is a finding |
|---|---|---|---|
| `frontend/pages/onboarding.js` | 28 (`const field = { … }`) | `border: '1px solid #ccc'`; applied at lines 43 (`<input … style={field}>`) and 154 (`<select … style={field}>`) | `#ccc` on white = **1.61:1**, on the canvas (`--background` 210 20% 98%) = **1.43:1** — below the 3:1 non-text floor for a control boundary |
| `frontend/pages/staff-roles.js` | 36 (`const field = { … }`) | `border: '1px solid #ccc'`; applied at lines 135, 166 (`<select … style={field}>`) and 181, 189 (`<input … style={field}>`) | same grey, same failure; the two selects and two inputs in the role-change form |

**Why `npm test` does not catch it.** `frontend/tests/vs14-contrast.test.mjs` proves the floor for (a) the
`input,select,textarea` rule and `.branch-select` read from `styles/global.css`, and (b) the two sign-in borders
read from `pages/login.js` (added with `D-3`). Inline style objects in other pages are read by no assertion —
the localisation sweep is a literal scan for hard-coded English and does not evaluate colour contrast.

**Not findings in these two files** (outside the control-boundary rule, not requested): `staff-roles.js:33`
`borderBottom: '1px solid #eee'` (table cell separator) and `:225` `border: '1px solid #b3261e'` (a destructive
button's outline); `onboarding.js:123` `border: '1px solid #a5d6a7'` (a success banner on `#e8f5e9`). None of
these is the visible edge of a text control.

**Reproduce (read-only, no change):** a scratch Node probe replicating the proposed test against the current tree
printed:

```
current tree: FAIL -> onboarding.js: still #ccc | onboarding.js: border #ccc on card is 1.61:1 | onboarding.js: border #ccc on canvas is 1.43:1 | staff-roles.js: still #ccc | staff-roles.js: border #ccc on card is 1.61:1 | staff-roles.js: border #ccc on canvas is 1.43:1
after proposed #767676: PASS
ratios #ccc/white 1.61 #767676/white 4.54 #767676/canvas 4.05
```

---

## 3. The change requested — exact

**`frontend/pages/onboarding.js`** — one value in the existing style object, no logic:

```diff
 const field = {
-  width: '100%', padding: '0.6rem', border: '1px solid #ccc',
+  width: '100%', padding: '0.6rem', border: '1px solid #767676',
   borderRadius: '4px', fontSize: '1rem', boxSizing: 'border-box',
 };
```

**`frontend/pages/staff-roles.js`** — the same value in its own style object, no logic:

```diff
 const field = {
-  width: '100%', padding: '0.5rem', border: '1px solid #ccc',
+  width: '100%', padding: '0.5rem', border: '1px solid #767676',
   borderRadius: '4px', fontSize: '1rem', boxSizing: 'border-box',
 };
```

`#767676` is the value `styles/global.css` already uses for the shared input rule (4.54:1 on white, 4.05:1 on the
canvas). **`var(--border)` must not be used**: the token is still `0 0% 80%` (`#cccccc`) until `VS-14-OPEN-05` is
decided, so it would keep the 1.61:1 border. If the Product Owner later decides `VS-14-OPEN-05` in favour of
`#767676`, a follow-up may replace both literals with the token; that is a separate act.

**`frontend/tests/vs14-contrast.test.mjs`** — one new test appended (no existing assertion changed):

```js
test('the onboarding and staff-roles field borders meet the 3:1 non-text floor', () => {
  // VS-14-OPEN-05 follow-up (the observation recorded 2026-12-17): two
  // non-protected pages kept their own inline 1.61:1 #ccc field border.  Each
  // page defines one `field` style object and applies it to every control it
  // draws; `const field` is read from the source, not copied here.
  const pages = {
    'onboarding.js': 2,   // one <input> and one <select>
    'staff-roles.js': 4,  // two <select> and two <input>
  };
  for (const [file, uses] of Object.entries(pages)) {
    const src = fs.readFileSync(path.join(FE, 'pages', file), 'utf8');
    const field = /const field = \{([^}]*)\};/.exec(src);
    assert.ok(field, `${file}: the field style object moved`);
    const border = /border:\s*'1px solid (#[0-9a-fA-F]{3,6})'/.exec(field[1]);
    assert.ok(border, `${file}: the field border is not a hex colour any more`);
    assert.notEqual(border[1].toLowerCase(), '#ccc',
      `${file}: the field border is back on the 1.61:1 #ccc grey`);
    for (const [name, surface] of [['card', [255, 255, 255]], ['canvas', hslToRgb(...CANVAS)]]) {
      const ratio = round(contrast(hexToRgb(border[1]), surface));
      assert.ok(ratio >= 3,
        `${file}: field border ${border[1]} on ${name} is ${ratio}:1, below 3:1`);
    }
    const applied = (src.match(/style=\{field\}/g) || []).length;
    assert.equal(applied, uses,
      `${file}: style={field} is applied ${applied} times, expected ${uses}`);
  }
});
```

The probe quoted in §2 is this exact logic run against the current tree (it fails on `#ccc`) and against the
same source with the two values substituted in memory (it passes). The regex for the style object matches the
current one-line and two-line forms in both files; the `style={field}` counts (2 and 4) were read from the files,
not assumed.

---

## 4. Verification after the act (what would make the change `TESTED`)

1. `cd frontend && npm test` — the new contrast test passes; whole suite expected **1,163 tests — 1,161 pass, 0
   fail, 2 skipped** (the pre-existing `calendar-render` skip count unchanged).
2. `npx next build` — **Compiled successfully**, 29/29 static pages.
3. `node frontend/tests/vs14-localisation-sweep.test.mjs` — still zero findings (a colour value does not enter
   that sweep).
4. A browser check of the two pages (`VS-14-OPEN-02` still needs browser evidence of its own; a narrow-screen
   screenshot of the onboarding form and the role-change form would also serve this).

---

## 5. What this request does **not** seek

- No change to `VS-14-OPEN-05` (the `--border` / `--input` tokens stay `0 0% 80%` and the decorative card borders
  are not touched).
- No change to any protected file (`AppShell.js`, `login.js` are untouched), no dictionary key, no copy.
- No change to onboarding logic, validation, idempotency, staff-role policy, API calls, or the role-change form's
  behaviour.
- No deployment: rebuilding `amsdp-frontend` is a separate act under `.clinerules` §15 and relates to the stale
  `amsdp-frontend` image (`VS-14-OPEN-04`); **nothing here authorises it**.

---

## 6. Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §3 (no claim beyond what was measured), §7 (evidence standard), §11/§12 (placement —
  `docs/decisions/` for a change request; registered in the index), §15.3 (deployment is a separate act).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Read for this brief:** `frontend/pages/onboarding.js`, `frontend/pages/staff-roles.js`,
  `frontend/styles/tokens.css` (`--border: 0 0% 80%`), `frontend/styles/global.css` (the `input,select,textarea`
  rule at `#767676`), `frontend/tests/vs14-contrast.test.mjs`, the `VS-14` implementation report §7 (`VS-14-OPEN-05`)
  and §9, and register §164.
- **Written to:** `docs/decisions/`; registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 208) and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§165).
- **Nothing was implemented by this brief:** neither page nor the test file was edited; a scratch probe under the
  OS temp directory (not the repository) was the only thing run.

---

## 7. Answer

**Recorded from Product Owner instruction `AMSDP-PO-DECISIONS-D5-D6-01` (2026-12-17), item 1, and from the
decision record `docs/decisions/AMSDP_POB-40_D-5_VS-14_Contrast_Follow-Up_and_D-6_Branch_Session_Response_Decision_Record_V1.0.md` §2.**
The wording below is the agent's record of the instruction, not a quotation.

| | |
|---|---|
| **Decision** | ☑ **Approved — exact changes only** (☐ as written · ☐ with changes · ☐ declined) |
| **Date and name** | 2026-12-17 · Product Owner (`AMSDP-PO-DECISIONS-D5-D6-01`, decision **`D-5`**) |
| **Conditions** | Only the two identified pages and the authorised regression test may change; no form redesign, no unrelated styling, no other protected file; the test must verify the 3:1 non-text floor and catch the original defect; run the relevant frontend tests, the complete frontend suite and `npx next build`; record real results and evidence; no live-browser claim without browser evidence; no overall `VS-14` verification or PO acceptance claim |

### 7.1 What was implemented (2026-12-17)

| Item | Result |
|---|---|
| `frontend/pages/onboarding.js` line 28 | `border: '1px solid #ccc'` → `border: '1px solid #767676'` in the `field` style object (one `<input>`, one `<select>`) |
| `frontend/pages/staff-roles.js` line 36 | `border: '1px solid #ccc'` → `border: '1px solid #767676'` in the `field` style object (two `<select>`, two `<input>`) |
| `frontend/tests/vs14-contrast.test.mjs` | the §3 test appended verbatim — no existing assertion changed |

### 7.2 Evidence (real runs, 2026-12-17)

- Test-first: the new test **failed** against the unmodified pages (`onboarding.js: the field border is back on
  the 1.61:1 #ccc grey`), proving it catches the original defect.
- `frontend/tests/vs14-contrast.test.mjs` after the edits: **10 tests — 10 pass, 0 fail**.
- Whole frontend suite `npm test`: **1,163 tests — 1,161 pass, 0 fail, 2 skipped** (pre-existing
  `calendar-render` skips, `VS-14-OPEN-03`).
- `frontend/tests/vs14-localisation-sweep.test.mjs`: **6 tests — 6 pass, 0 fail**.
- `npx next build`: **Compiled successfully**, 29/29 static pages.
- **No browser evidence** — no headless browser installed, nothing deployed. `VS-14-OPEN-02` stays OPEN.

**Status after this act: `VS-14` = `IMPLEMENTED · TESTED`, not `VERIFIED`, not `ACCEPTED` (`D-4` deferred).
`VS-14-OPEN-05` (the `--border` token) remains OPEN.** No deployment is authorised by this answer. Full report:
`docs/implementation/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Implementation_Report_V1.0.md`.

