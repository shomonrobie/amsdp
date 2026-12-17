# AMSDP — VS-14 — `GATE-PROTECTED-FE` Change Request — V1.0

| | |
|---|---|
| **Document** | `docs/decisions/AMSDP_VS-14_GATE-PROTECTED-FE_Change_Request_V1.0.md` |
| **Question owner** | Product Owner |
| **Raised by** | `VS-14` — Bangla/English localisation, mobile-first behaviour and accessibility sweep |
| **Gate** | **`GATE-PROTECTED-FE`** — *"the owner authorises the change to owner-authored work in flight (`AppShell.js`, `pages/login.js`, and any other file the owner declares)"*, **per-act**, Task List §4 gate table |
| **Files the request covers** | `frontend/components/AppShell.js` (2 attributes) and `frontend/pages/login.js` (1 line and 2 border colours). **No other file.** |
| **Status if unanswered** | `VS-14` stays `IMPLEMENTED · TESTED — PARTIAL, GATE OPEN`; the two files stay byte-for-byte as they are; the sweep test reports them instead of asserting them clean |
| **Status after the answer** | **APPROVED, exact changes only** — PO instruction `AMSDP-PO-VS16-DECISIONS-01` (2026-12-17), recorded in §9 and in `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`. **Implemented and tested 2026-12-17** (§9) |
| **Nothing is implemented by this brief** | Neither file was edited to produce it; both are untouched in the working tree |

---

## 1. The request, in one paragraph

`VS-14` swept every shared screen for hard-coded English and colour values that fail
contrast. Fifty-seven files were scanned and all but two were brought clean — the
assertion in `frontend/tests/vs14-localisation-sweep.test.mjs` is now
`deepEqual(findings, [])` for everything outside the gate. The two remaining files are the
owner-authored ones the gate protects: `components/AppShell.js` and `pages/login.js`.
Between them they hold **four** leftovers: two untranslated `aria-label`s in the shell, one
English-only demo hint on the sign-in card, and the same 1.61:1 field-border grey that
fails WCAG 1.4.11 on every other input in the product. **Authorising this change finishes
the sweep. Nothing here touches the login flow, the session, the API call or the public
landing site.**

---

## 2. What the gate actually says

> | **GATE-PROTECTED-FE** | Protected frontend files | the owner authorises the change to owner-authored work in flight (`AppShell.js`, `pages/login.js`, and any other file the owner declares) | per-act (`B-3`, `B-4`) |

The authority is **per-act**: this request asks for one act — the edits listed in §4 — and
approval of it authorises nothing else. It does not open the files to future sweeps, and it
does not authorise changes to the sign-in behaviour.

---

## 3. What the sweep measured in these two files

| File | Line | What is there now | Why it is a finding |
|---|---|---|---|
| `components/AppShell.js` | 228 | `aria-label="Menu"` on the drawer button | A Bangla user with a screen reader hears an English word. The visible glyph is `☰`; the label is the only name the control has. `t('menuLabel')` → `মেনু` / `Menu` |
| `components/AppShell.js` | 229 | `aria-label="Breadcrumb"` on the breadcrumb `<nav>` | Same. The visible crumbs themselves are already translated. `t('breadcrumbLabel')` → `ব্রেডক্রাম্ব` / `Breadcrumb` |
| `pages/login.js` | 39 | `Demo: <b>admin</b> · password in the host <code>.env</code> (<code>AMSDP_DEMO_PASSWORD</code>)` | The only English sentence a Bangla user sees on the first screen of the product. It also prints at `color:'#888'` on white = **3.54:1**, below the 4.5:1 AA floor for its 12 px text |
| `pages/login.js` | 32, 34 | `border:'1px solid #ccc'` on the username and password fields | `#ccc` on white = **1.61:1**, below the **3:1** non-text requirement (WCAG 1.4.11). The same grey was removed from `styles/global.css` in this work package (`#767676`, 4.54:1) and from `.branch-select`; the sign-in card keeps its own copy, so the two fields on the login screen would be the only inputs in the product still failing |

Nothing else in either file is a finding: every other visible string in `login.js` already
goes through `t('homeN')`, `t('homeU')`, `t('homeP')`, `t('homeL')`, `t('homeT')` and
`t('homeC')`, and every other colour in both files already meets AA (`#666` = 5.74:1,
`#1a5c7a` = 7.35:1, `#d32f2f` = 4.98:1).

**Reproduce:** `node frontend/tests/vs14-localisation-sweep.test.mjs` — the protected-file
block reports these two files and asserts they still exist; the probe
`node var/vs14_sweep_probe.mjs` prints `attr hits: 0  text hits: 2` with both text hits in
`pages/login.js`.

---

## 4. The change requested — exact

Three dictionary keys are added to **`frontend/lib/i18n.js`** (not protected, nothing else
changes there):

| Key | `bn` | `en` |
|---|---|---|
| `menuLabel` | `মেনু` | `Menu` |
| `breadcrumbLabel` | `ব্রেডক্রাম্ব` | `Breadcrumb` |
| `loginDemoHint` | `ডেমো: admin · পাসওয়ার্ড হোস্টের .env ফাইলে (AMSDP_DEMO_PASSWORD)` | `Demo: admin · password in the host .env (AMSDP_DEMO_PASSWORD)` |

**`frontend/components/AppShell.js`** — two attributes, no logic:

```diff
- <button className="btn-outline menu-btn" onClick={() => setDrawer(true)} aria-label="Menu">☰</button>
- <nav className="crumbs" aria-label="Breadcrumb">
+ <button className="btn-outline menu-btn" onClick={() => setDrawer(true)} aria-label={t('menuLabel')}>☰</button>
+ <nav className="crumbs" aria-label={t('breadcrumbLabel')}>
```

**`frontend/pages/login.js`** — one text node and two border colours, no logic:

```diff
- style={{padding:'0.5rem',border:'1px solid #ccc',borderRadius:'4px',fontSize:'1rem'}}   (×2, lines 32 and 34)
+ style={{padding:'0.5rem',border:'1px solid #767676',borderRadius:'4px',fontSize:'1rem'}}

- <div style={{marginTop:'0.75rem',fontSize:'0.75rem',color:'#888',textAlign:'center'}}>Demo: <b>admin</b> · password in the host <code>.env</code> (<code>AMSDP_DEMO_PASSWORD</code>)</div>
+ <div style={{marginTop:'0.75rem',fontSize:'0.75rem',color:'var(--muted-foreground)',textAlign:'center'}}>{t('loginDemoHint')}</div>
```

`#888` moves to `var(--muted-foreground)` (`#606d76`, 5.32:1 on white) — the token the
sweep already raised to AA in `styles/tokens.css`. The hint keeps naming the environment
variable and **no credential is printed**; the language toggle, the form, the
`/api/v1/staff/login` call and the post-login redirect are not in the diff.

**Verification after the act:** `frontend/tests/vs14-localisation-sweep.test.mjs` flips its
protected-file reporting block to an ordinary zero-findings assertion for these two files;
`tests/vs14-contrast.test.mjs` gains the `#767676`/`#888` pair; `npm test` and
`npx next build` re-run. Expected outcome: the sweep's `deepEqual(findings, [])` covers
every scanned file with no exemption list left.

---

## 5. What changes for the user

- A Bangla screen-reader user hears **মেনু** and **ব্রেডক্রাম্ব** instead of two English words.
- The first screen of the product is fully Bangla for a Bangla user, including the demo hint.
- The two sign-in fields and the demo hint become readable at the same contrast as the rest
  of the product; no input in the product is left below 3:1.
- Nothing visible changes for an English user except slightly darker field borders, which is
  the point.

---

## 6. What this request does **not** seek

- No change to authentication, session handling, the login endpoint, error handling,
  redirects or the `RequireLogin` boundary (`AppShell.js` session code is untouched).
- No change to `pages/public/**`, `lib/public/**` or the marketing site.
- No new dependency, no new page, no new API call, no schema or backend change.
- No general licence to edit these files in later work packages — the gate is per-act and
  this act is the list in §4.

---

## 7. Risk, and how it would be reverted

The diff is three attributes/lines of presentation code. The failure that matters is a
`t()` call made before the provider is mounted, so the risk was checked in advance: the two
`aria-label`s sit in the same rendered tree as the sidebar links, which already call `t()`
on every render, and `lib/i18n.js`'s `t()` is a plain function with no provider (it reads
the module-level locale, default `bn`), so a missing provider cannot occur. Render-safety is
proven by `npx next build` (29 pages) and by the existing AppShell render tests. Roll-back
is `git revert` of the single commit; no data is touched by the change.

---

## 8. If the question is left open

`VS-14` stays **partial**. It cannot be reported as complete while a sweep exemption list
exists, and the sweep test will keep naming the two files rather than asserting them clean.
Nothing else is blocked: the other 55 files, the formatters, locale persistence, the contrast
and responsive fixes are all in this work package and are unaffected by the answer.

---

## 9. Answer

**Recorded from Product Owner instruction `AMSDP-PO-VS16-DECISIONS-01` (2026-12-17), item 3, and from the
decision record `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`.**
The wording below is the agent's record of the instruction, not a quotation.

| | |
|---|---|
| **Decision** | ☑ **Approved — exact changes only** (☐ as written · ☐ with changes · ☐ declined) |
| **Date and name** | 2026-12-17 · Product Owner (`AMSDP-PO-VS16-DECISIONS-01`) |
| **Conditions** | Implement only these exact changes; no unrelated AppShell, login, authentication, layout or navigation redesign; preserve all existing login and authentication behaviour; test both Bangla and English; record the exact diff and test evidence; the approval is **not** a general release or deployment authorisation |

### 9.1 What was implemented (2026-12-17)

| Item | Result |
|---|---|
| `frontend/lib/i18n.js` | `menuLabel`, `breadcrumbLabel`, `loginDemoHint` added to `DICT.bn` and `DICT.en`, exact strings as §4 |
| `frontend/components/AppShell.js` 228–229 | `aria-label={tIn(locale, 'menuLabel')}` and `aria-label={tIn(locale, 'breadcrumbLabel')}` — see the one recorded detail below |
| `frontend/pages/login.js` 32, 34 | `border:'1px solid #767676'` (both fields) |
| `frontend/pages/login.js` 39 | `{t('loginDemoHint')}` at `color:'var(--muted-foreground)'`; the English text node and `#888` are gone |
| `frontend/tests/vs14-localisation-sweep.test.mjs` | protected-file block flipped to a zero-findings assertion for these two files; no exemption list left; the act pinned; the three keys asserted in both languages |
| `frontend/tests/vs14-contrast.test.mjs` | new test pinning `#767676` ≥ 3:1 on card and canvas, `#888` absent, `--muted-foreground` ≥ 4.5:1 |

**One recorded implementation detail.** §4 above wrote `t('menuLabel')` / `t('breadcrumbLabel')`. The shell
implements the lookup with **`tIn(locale, 'menuLabel')` / `tIn(locale, 'breadcrumbLabel')`** — the helper
`AppShell.js` already uses for every other string (including the sibling `aria-label={tIn(locale, 'branch')}`).
`frontend/lib/i18n.js` documents why: `t()` reads the session locale the server cannot see, so a server-rendered
component that calls `t()` renders Bangla on the server and English on the first client render — the hydration
mismatch error #418/#423. `tIn(locale, …)` renders the approved strings (`মেনু` / `Menu`, `ব্রেডক্রাম্ব` /
`Breadcrumb`) from the approved keys. §7's sentence "the sidebar links … already call `t()`" was imprecise: they
call `tIn(locale, …)`. No import line was touched.

### 9.2 Evidence (real runs, 2026-12-17)

- Five related suites together: **37 passed, 0 failed** (`vs14-localisation-sweep`, `vs14-contrast`,
  `i18n-coverage`, `a11y`, `vs14-responsive`).
- Whole frontend suite `npm test`: **1,162 tests — 1,160 pass, 0 fail, 2 skipped** (the pre-existing
  `calendar-render` SWC artefact, `VS-14-OPEN-03`).
- `npx next build`: **Compiled successfully**, 29/29 static pages, no warning or error.
- Prerendered `/login` HTML (`.next/server/pages/login.html`) carries the Bangla hint and not the old English
  one — server-rendered Bangla evidence.
- **No browser evidence**: no headless browser is installed and nothing is deployed. `VS-14-OPEN-02` stays open.

**Gate state after this act: `GATE-PROTECTED-FE` CLOSED for this act; `VS-14` = `IMPLEMENTED · TESTED`, not
`VERIFIED`, not `ACCEPTED` (`D-4` deferred).** No release or deployment is authorised by this answer.

