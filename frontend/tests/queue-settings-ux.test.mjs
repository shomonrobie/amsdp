/* O-P3A6-24 — the queue-settings screen's UX and accessibility corrections.
 *
 * The queue-settings screenshot investigation found eight defects. This file
 * asserts the corrections, and it is deliberately blunt about what it can and
 * cannot prove: there is no DOM, no jsdom and no React test renderer in this
 * project's devDependencies, so nothing here renders a component. Behaviour that
 * lives in a pure function (`readOrgView`, `draftFrom`, `isDirty`) is tested as
 * behaviour; behaviour that lives in JSX or a stylesheet is asserted against the
 * source, which proves the code is written and reachable but *not* that it looks
 * right in a browser. The visual result stays unverified until the owner looks at
 * the deployed page.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import {
  draftFrom, isDirty, readOrgView,
} from '../lib/queue/doctor-name-announcement.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'queue-settings.js'), 'utf8');
const CARD = fs.readFileSync(
  path.join(FE, 'components', 'queue', 'DoctorNameAnnouncement.js'), 'utf8');
const CSS = fs.readFileSync(path.join(FE, 'styles', 'global.css'), 'utf8');
const ALERTS = fs.readFileSync(path.join(FE, 'components', 'ui', 'Alert.js'), 'utf8');

/** The JSX of a button, from its testid to its closing tag. */
function button(source, testid) {
  const start = source.indexOf('data-testid="' + testid + '"');
  assert.ok(start > -1, testid + ' exists');
  return source.slice(start, source.indexOf('</button>', start));
}

/** Which file renders a given caption key. */
function sourceOf(key) {
  return PAGE.includes("t('" + key + "')") ? PAGE : CARD;
}

/** Source with JSX comment blocks removed. A regex count of tags must not count
 *  an example written in prose inside a comment. */
function code(source) {
  return source.replace(/\{\/\*[\s\S]*?\*\/\}/g, '');
}

/* ------------------------------------------------------------------------- */
/* A1 — radios and checkboxes keep their intrinsic size                      */
/* ------------------------------------------------------------------------- */

test('radios and checkboxes are exempt from the text-field width rule', () => {
  // The defect: one rule for every input, so a radio filled the row.
  assert.match(CSS, /input,select,textarea \{ width:100%/);
  // The correction, and it must set width — not padding alone.
  assert.match(CSS,
    /input\[type="radio"\],\s*input\[type="checkbox"\] \{[\s\S]{0,400}?width:\s*auto/);
  // The touch-target height is a text-field height; a 44px radio is a 44px box.
  assert.match(CSS,
    /input\[type="radio"\],\s*input\[type="checkbox"\] \{[\s\S]{0,400}?min-height:\s*0/);
  // The text-field chrome must not be drawn around a native control.
  assert.match(CSS,
    /input\[type="radio"\],\s*input\[type="checkbox"\] \{[\s\S]{0,400}?border:\s*0/);
  // Text inputs keep the sizing they were meant to have. (The border colour moved
  // from #ccc to #767676 in VS-14 for the 3:1 non-text contrast requirement —
  // `tests/vs14-contrast.test.mjs` — while the width, padding and 1px border stay.)
  assert.match(CSS, /input,select,textarea \{ width:100%; padding:0\.5rem; border:1px solid #767676/);
});

test('the control row does not depend on a Tailwind utility being generated', () => {
  // `flex items-center gap-2` only works if the content glob saw the class; the
  // row now has its own rule, so the layout is not contingent on the build.
  assert.match(CSS, /\.choice-row \{ display:flex; align-items:flex-start/);
  for (const source of [PAGE, CARD]) {
    assert.match(source, /className="choice-row"/);
  }
});

test('paragraph-length help is not rendered as a pill', () => {
  // `.org-ctx` is a 0.75rem inline pill. It stays for a clause; long help moves to
  // `.help-text`, which has a real size, line-height and measure.
  assert.match(CSS, /\.help-text \{ font-size:0\.85rem; color:#4a5a66; line-height:1\.55/);
  for (const key of ['wcIntro', 'wcProspective', 'dnaIntro', 'dnaVoiceNote', 'dnaUnspeakable']) {
    assert.match(sourceOf(key),
      new RegExp("className=\"help-text\"[^>]*>\\{t\\('" + key + "'\\)"),
      key + ' uses help-text');
  }
});

test('the explanatory text is inside the group it explains', () => {
  // `wcProspective` used to sit between the two policy groups, where it read as a
  // heading for the priority setting.
  const policyGroup = PAGE.indexOf('data-testid="wc-policy-group"');
  const prospective = PAGE.indexOf('data-testid="wc-prospective"');
  const priority = PAGE.indexOf('data-testid="wc-priority-policy"');
  assert.ok(policyGroup > -1 && prospective > -1 && priority > -1);
  assert.ok(prospective > policyGroup, 'inside the placement group');
  assert.ok(prospective < priority, 'before the independent priority group');
});

/* ------------------------------------------------------------------------- */
/* A2 — Cancel restores the persisted values, and writes nothing              */
/* ------------------------------------------------------------------------- */

test('the Cancel handler calls a function that exists', () => {
  // The defect: `doctorNameDraft` was neither imported nor defined, so Cancel
  // threw a ReferenceError and the draft stayed changed.
  assert.ok(!CARD.includes('setDraft(doctorNameDraft('),
    'the undefined identifier is gone');
  assert.match(CARD, /\bdraftFrom\b/);
  assert.match(button(CARD, 'dna-reset'), /setDraft\(draftFrom\(view\)\)/);
  assert.match(button(PAGE, 'wc-reset'), /setDraft\(draftFrom\(view\)\)/);
});

test('Cancel performs no write of any kind', () => {
  for (const [name, block] of [
    ['dna-reset', button(CARD, 'dna-reset')],
    ['wc-reset', button(PAGE, 'wc-reset')],
  ]) {
    assert.ok(!block.includes('apiFetch'), name + ' calls no API');
    assert.ok(!/method:\s*'(PUT|POST|PATCH|DELETE)'/.test(block), name + ' sends no write verb');
  }
});

test('the restored draft equals the persisted values it came from', () => {
  // The behaviour Cancel depends on, asserted as behaviour: what `draftFrom`
  // produces is by definition not dirty, and a real change is.
  const view = readOrgView({
    organization_id: 'org-1',
    include_doctor_name: false,
    branches: [
      { branch_id: 'demo-br-003', branch_name: 'Uttara Branch', branch_code: 'BR-UPH-003' },
    ],
  });
  const restored = draftFrom(view);
  assert.equal(isDirty(view, restored), false);
  assert.equal(isDirty(view, { ...restored, organization: 'disabled' }), true);
});

/* ------------------------------------------------------------------------- */
/* A3 — the save result is visible where the save happened                   */
/* ------------------------------------------------------------------------- */

test('the feedback is no longer above the cards', () => {
  // The defect: one alert block at the top of the page, so a save at the bottom
  // was confirmed off-screen. The block is now inside the card, beside the button.
  for (const [source, card, feedback, save] of [
    [PAGE, 'data-testid="wc-form"', 'data-testid="wc-feedback"', 'data-testid="wc-save"'],
    [CARD, 'data-testid="dna-panel"', 'data-testid="dna-feedback"', 'data-testid="dna-save"'],
  ]) {
    const cardStart = source.indexOf(card);
    const feedbackAt = source.indexOf(feedback);
    assert.ok(cardStart > -1 && feedbackAt > -1);
    assert.ok(feedbackAt > cardStart, feedback + ' is inside the card');
    assert.ok(feedbackAt < source.indexOf(save), 'and before the button that fills it');
  }
  // Nothing renders a success notice at page level any more.
  const head = PAGE.slice(0, PAGE.indexOf('data-testid="wc-form"'));
  assert.ok(!/\{notice && <SuccessAlert>/.test(head));
});

test('success is a persistent polite live region; failure stays an alert', () => {
  for (const [source, testid] of [[PAGE, 'wc-feedback'], [CARD, 'dna-feedback']]) {
    // The region must exist before its text does or it is often not announced:
    // the wrapper is unconditional, only its child is conditional.
    assert.match(source, new RegExp(
      'role="status" aria-live="polite"\\s*\\r?\\n?\\s*data-testid="' + testid + '"'));
  }
  assert.ok(!/role="status"[^>]*aria-live="assertive"/.test(PAGE + CARD));
  // A refusal must not lose its assertive semantics, so it keeps ErrorAlert —
  // `role="alert"` — and it is a different region from the success one.
  assert.match(ALERTS, /export function ErrorAlert[\s\S]{0,160}?role="alert"/);
  for (const source of [PAGE, CARD]) {
    assert.match(source, /data-testid="(wc|dna)-feedback-error">\s*\r?\n?\s*\{saveError && <ErrorAlert>/);
  }
});

test('a save is only reported after the server answered', () => {
  // `notice` is set after the `await` — never before the request.
  for (const source of [PAGE, CARD]) {
    assert.ok(source.indexOf("setNotice(t('") > source.indexOf('await '),
      'the notice follows the awaited write');
  }
  assert.match(PAGE, /setNotice\(t\('wcSaved'\)\)/);
  assert.match(CARD, /setNotice\(t\('dnaSaved'\)\)/);
});

test('Save and Cancel say which setting they belong to', () => {
  // Both cards render a button whose visible text is "Save"/"Cancel". The design
  // keeps that text; the accessible name carries the context.
  assert.match(PAGE, /aria-label=\{t\('save'\) \+ ' — ' \+ t\('placementPolicy'\)\}/);
  assert.match(PAGE, /aria-label=\{t\('cancel'\) \+ ' — ' \+ t\('placementPolicy'\)\}/);
  assert.match(CARD, /aria-label=\{t\('save'\) \+ ' — ' \+ t\('dnaTitle'\)\}/);
  assert.match(CARD, /aria-label=\{t\('cancel'\) \+ ' — ' \+ t\('dnaTitle'\)\}/);
  // ...and the visible labels are unchanged.
  assert.match(PAGE, /saving \? t\('pleaseWait'\) : t\('save'\)/);
});

test('the unreachable no-change message now explains the disabled button', () => {
  // It was unreachable because Save is disabled until something differs. The
  // button stays disabled — a no-op action must not be enabled just to show text.
  assert.match(PAGE, /t\('wcNoChanges'\)/);
  assert.match(PAGE, /data-testid="wc-no-changes"/);
  assert.match(PAGE, /\{!isDirty\(view, draft\) && \(/);
  assert.match(PAGE, /disabled=\{saving \|\| !isDirty\(view, draft\)\} onClick=\{save\}/);
});

/* ------------------------------------------------------------------------- */
/* A4 — two branches really are called "Uttara Branch"                       */
/* ------------------------------------------------------------------------- */

test('the demo organization genuinely holds two branches of the same name', () => {
  // Read-only evidence, captured 2026-12-09 from the Ubuntu host:
  //   demo-br-003                          Uttara Branch  BR-UPH-003  active
  //   907face5-2ae0-4e26-9830-81773292ecfb Uttara Branch  BR_UPH-003  inactive
  // Two different primary keys and two different codes (hyphen vs underscore).
  // Nothing is duplicated by a join or by rendering: they are distinct rows.
  const view = readOrgView({
    organization_id: 'demo-org-001',
    branches: [
      { branch_id: 'demo-br-003', branch_name: 'Uttara Branch', branch_code: 'BR-UPH-003' },
      { branch_id: '907face5-2ae0-4e26-9830-81773292ecfb',
        branch_name: 'Uttara Branch', branch_code: 'BR_UPH-003' },
    ],
  });
  assert.equal(view.branches.length, 2, 'both branches survive normalisation');
  assert.deepEqual(view.branches.map((b) => b.branchName), ['Uttara Branch', 'Uttara Branch']);
  assert.deepEqual(view.branches.map((b) => b.branchCode), ['BR-UPH-003', 'BR_UPH-003']);
  // The identity that tells them apart is the id (and the code), never the name.
  const ids = new Set(view.branches.map((b) => b.branchId));
  assert.equal(ids.size, 2);
  const codes = new Set(view.branches.map((b) => b.branchCode));
  assert.equal(codes.size, 2);
  // ...and their settings are tracked separately, so one override cannot leak
  // into the other.
  const draft = draftFrom(view);
  assert.deepEqual(Object.keys(draft.branches).sort(),
    ['907face5-2ae0-4e26-9830-81773292ecfb', 'demo-br-003']);
});

test('the row prints the code beside the name, and keys on the id', () => {
  assert.match(CARD, /key=\{row\.branchId\}/);
  assert.match(CARD, /className="branch-code"/);
  assert.match(CARD, /data-testid=\{'dna-branch-code-' \+ row\.branchId\}/);
  assert.match(CSS, /\.branch-code \{/);
  // The name is not replaced or renamed: it is still shown first, then the code.
  assert.match(CARD, /row\.branchName \|\| row\.branchCode \|\| row\.branchId/);
  // ...and the code only when there is a name to distinguish it from.
  assert.match(CARD, /\{row\.branchCode && row\.branchName && \(/);
});

test('the branch table can scroll at a narrow width', () => {
  assert.match(CARD, /<div className="table-wrap">[\s\S]{0,200}?<table>/);
  assert.match(CSS, /\.table-wrap \{ overflow-x:auto; \}/);
});

/* ------------------------------------------------------------------------- */
/* A5 — real groups, real names                                              */
/* ------------------------------------------------------------------------- */

test('each radio group is a fieldset with a legend', () => {
  for (const [name, source, groups] of [
    ['queue-settings', PAGE, ['wc-policy-group', 'wc-priority-policy']],
    ['announcement card', CARD, ['dna-organization', 'dna-platform', 'dna-branches']],
  ]) {
    const fieldsets = code(source).match(/<fieldset/g) || [];
    const legends = code(source).match(/<legend>/g) || [];
    assert.equal(fieldsets.length, groups.length, name + ': one fieldset per group');
    assert.equal(legends.length, groups.length, name + ': each group has a legend');
    for (const id of groups) {
      assert.match(code(source), new RegExp(
        '<fieldset[^>]*data-testid="' + id + '">\\s*\\r?\\n?\\s*<legend>'),
      id + ' is a named group');
    }
    // A `<label>` immediately above a stack of radios named nothing.
    assert.ok(!/<\/legend>\s*\r?\n?\s*<label>/.test(code(source)),
      name + ': no bare label standing in for a legend');
  }
  // The fieldset the browser draws a border around is reset by the stylesheet.
  assert.match(CSS, /\.card fieldset \{ border:0;/);
  assert.match(CSS, /\.card legend \{/);
});

test('every branch-specific select names its own branch', () => {
  // One select per branch, all with the same purpose: a shared accessible name
  // would leave five identical "Branch setting" controls.
  assert.match(CARD, /aria-label=\{t\('dnaBranchSetting'\) \+ ': '/);
  assert.match(CARD, /\+ \(row\.branchName \|\| row\.branchCode \|\| row\.branchId\)\}/);
});

test('the reserve controls have distinct accessible names', () => {
  assert.match(PAGE, /aria-label=\{t\('wcReserveModeLabel'\)\}/);
  assert.match(PAGE, /aria-label=\{t\('wcReserveAmount'\)\}/);
  // The name is not `wcReserveMode`, which is an error sentence.
  assert.notEqual(DICT.bn.wcReserveModeLabel, DICT.bn.wcReserveMode);
  assert.notEqual(DICT.en.wcReserveModeLabel, DICT.en.wcReserveMode);
  for (const key of ['wcReserveModeLabel', 'wcReserveAmount']) {
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
});

test('keyboard and focus behaviour is not removed by the corrections', () => {
  // Radios stay real radios in one named group per setting, so arrow-key group
  // navigation still applies, and nothing is made unfocusable.
  for (const source of [PAGE, CARD]) {
    assert.ok(!/tabIndex=\{-1\}/.test(source));
    assert.match(source, /type="radio" name="/);
  }
  // Focus visibility comes from the shared token rule, which is untouched.
  const tokens = fs.readFileSync(path.join(FE, 'styles', 'tokens.css'), 'utf8');
  assert.match(tokens, /:where\(a, button, input, select, textarea, \[tabindex\]\):focus-visible/);
});



