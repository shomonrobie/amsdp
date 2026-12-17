/* VS-14 — every text colour on a known background meets WCAG 2.1 AA (4.5:1).
 *
 * The colours are read from the stylesheets and the components, not copied into
 * this file: a token that is tuned down to pass will fail here again, and a token
 * changed back by accident fails immediately.
 *
 * Three sources are checked, because the product draws text from three:
 *
 *   1. the semantic tokens in `styles/tokens.css` (the Tailwind layer);
 *   2. the legacy component classes in `styles/global.css`;
 *   3. the inline HSL tones in `components/ui/Badge.js`.
 *
 * Checked as text contrast only. A 3:1 non-text ratio (a border, a focus ring)
 * is a different rule and is not asserted here.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

const AA = 4.5;

/* ---------- colour maths ---------- */
const channel = (c) => { const v = c / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
const luminance = ([r, g, b]) => 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
const contrast = (a, b) => {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

function hslToRgb(h, s, l) {
  const sat = s / 100;
  const lig = l / 100;
  const a = sat * Math.min(lig, 1 - lig);
  const f = (n) => {
    const k = (n + h / 30) % 12;
    return Math.round(255 * (lig - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))));
  };
  return [f(0), f(8), f(4)];
}

function hexToRgb(hex) {
  const s = hex.replace('#', '');
  const full = s.length === 3 ? s.split('').map((c) => c + c).join('') : s;
  return [0, 2, 4].map((i) => parseInt(full.slice(i, i + 2), 16));
}

const round = (n) => Math.round(n * 100) / 100;
const show = ([r, g, b]) => `rgb(${r},${g},${b})`;

/* ---------- the stylesheets ---------- */
const TOKENS_CSS = fs.readFileSync(path.join(FE, 'styles', 'tokens.css'), 'utf8');
const GLOBAL_CSS = fs.readFileSync(path.join(FE, 'styles', 'global.css'), 'utf8');
const BADGE_JS = fs.readFileSync(path.join(FE, 'components', 'ui', 'Badge.js'), 'utf8');

const tokens = {};
for (const m of TOKENS_CSS.matchAll(/--([a-z0-9-]+):\s*([\d.]+)\s+([\d.]+)%\s+([\d.]+)%/g)) {
  tokens[m[1]] = [Number(m[2]), Number(m[3]), Number(m[4])];
}

const CANVAS = tokens.background;
const CARD = tokens.card;

test('the token file is really being read', () => {
  assert.ok(Object.keys(tokens).length > 20, `parsed ${Object.keys(tokens).length} tokens`);
  assert.ok(Array.isArray(CANVAS) && Array.isArray(CARD));
  // A token renamed away would silently empty a pair below; the pair list is
  // therefore checked against the parsed token names, not left to luck.
  assert.ok('muted-foreground' in tokens);
  assert.ok('warning' in tokens);
});

test('every semantic text token meets AA on the surfaces it is printed on', () => {
  const pairs = [
    ['foreground', 'background'], ['foreground', 'card'], ['foreground', 'muted'],
    ['muted-foreground', 'card'], ['muted-foreground', 'background'],
    ['primary-foreground', 'primary'], ['primary', 'card'], ['primary', 'background'],
    ['secondary-foreground', 'secondary'], ['accent-foreground', 'accent'],
    ['destructive-foreground', 'destructive'], ['destructive', 'card'],
    ['destructive', 'danger-soft'],
    ['success', 'card'], ['success', 'success-soft'],
    ['warning', 'card'], ['warning', 'warning-soft'],
    ['info', 'card'], ['info', 'info-soft'],
    ['neutral', 'card'], ['neutral', 'neutral-soft'],
    ['status-scheduled', 'card'], ['status-confirmed', 'card'], ['status-checked-in', 'card'],
    ['status-waiting', 'card'], ['status-in-consultation', 'card'], ['status-completed', 'card'],
    ['status-cancelled', 'card'], ['status-no-show', 'card'], ['status-rescheduled', 'card'],
  ];
  const failures = [];
  for (const [fg, bg] of pairs) {
    assert.ok(tokens[fg] && tokens[bg], `unknown token in the pair table: ${fg} on ${bg}`);
    const ratio = contrast(hslToRgb(...tokens[fg]), hslToRgb(...tokens[bg]));
    if (ratio < AA) failures.push(`${fg} on ${bg}: ${round(ratio)}:1`);
  }
  assert.deepEqual(failures, [],
    `below ${AA}:1 — ${failures.join('; ')}`);
});

test('every legacy rule that sets both a colour and a background meets AA', () => {
  const failures = [];
  let checked = 0;
  // Split into rules; a rule is `selector { declarations }`.
  for (const chunk of GLOBAL_CSS.split('}')) {
    const open = chunk.indexOf('{');
    if (open === -1) continue;
    const selector = chunk.slice(0, open).split('*/').pop().trim();
    const body = chunk.slice(open + 1);
    const fg = /\bcolor:\s*(#[0-9a-fA-F]{3,6})\b/.exec(body);
    const bg = /\bbackground:\s*(#[0-9a-fA-F]{3,6})\b/.exec(body);
    if (!fg || !bg) continue;
    checked += 1;
    const ratio = contrast(hexToRgb(fg[1]), hexToRgb(bg[1]));
    if (ratio < AA) failures.push(`${selector} ${fg[1]} on ${bg[1]}: ${round(ratio)}:1`);
  }
  assert.ok(checked >= 2, `only ${checked} colour/background rules found`);
  assert.deepEqual(failures, [], `below ${AA}:1 — ${failures.join('; ')}`);
});

test('legacy secondary text is readable on the card and on the canvas', () => {
  const selectors = [
    '.loading', '.empty', '.muted', '.crumbs', '.bns-alias',
    '.dqds-upd', '.dqds-label', '.dqds-footer', '.dqds-org-code', '.dqds-loading',
    '.slip-hint', '.slip-privacy', '.pqt-print-hint', '.crumb-sep',
  ];
  const failures = [];
  for (const sel of selectors) {
    const rule = new RegExp(`^\\s*\\${sel}\\s*\\{([^}]*)\\}`, 'm').exec(GLOBAL_CSS);
    assert.ok(rule, `${sel} is not in global.css any more`);
    const fg = /\bcolor:\s*(#[0-9a-fA-F]{3,6})\b/.exec(rule[1]);
    assert.ok(fg, `${sel} has no colour`);
    for (const [name, bg] of [['card', [255, 255, 255]], ['canvas', hslToRgb(...CANVAS)]]) {
      const ratio = contrast(hexToRgb(fg[1]), bg);
      if (ratio < AA) failures.push(`${sel} ${fg[1]} on ${name}: ${round(ratio)}:1`);
    }
  }
  assert.deepEqual(failures, [], `below ${AA}:1 — ${failures.join('; ')}`);
});

test('the sidebar links and the brand stay readable on the sidebar colour', () => {
  const side = /\.sidebar-desktop\s*\{[^}]*background:\s*(#[0-9a-fA-F]{3,6})/.exec(GLOBAL_CSS);
  assert.ok(side, 'the sidebar background is not declared in global.css any more');
  const link = /\.app-sidebar a\s*\{[^}]*color:\s*(#[0-9a-fA-F]{3,6})/.exec(GLOBAL_CSS);
  const brand = /\.app-sidebar \.brand\s*\{[^}]*color:\s*(#[0-9a-fA-F]{3,6})/.exec(GLOBAL_CSS);
  assert.ok(link && brand, 'the sidebar link or brand colour moved');
  for (const [label, fg] of [['link', link[1]], ['brand', brand[1]]]) {
    const ratio = contrast(hexToRgb(fg), hexToRgb(side[1]));
    assert.ok(ratio >= AA, `sidebar ${label} ${fg} on ${side[1]}: ${round(ratio)}:1`);
  }
});

test('every Badge tone prints its text at AA on its own background', () => {
  const tones = [...BADGE_JS.matchAll(
    /(\w+):\s*'[^']*bg-\[hsl\(([\d.]+)[ _]([\d.]+)%[ _]([\d.]+)%\)\][^']*text-\[hsl\(([\d.]+)[ _]([\d.]+)%[ _]([\d.]+)%\)\]/g,
  )];
  assert.ok(tones.length >= 3, `only parsed ${tones.length} badge tones`);
  const failures = [];
  for (const [, name, bh, bs, bl, fh, fs2, fl] of tones) {
    const ratio = contrast(
      hslToRgb(Number(fh), Number(fs2), Number(fl)),
      hslToRgb(Number(bh), Number(bs), Number(bl)),
    );
    if (ratio < AA) failures.push(`${name}: ${round(ratio)}:1`);
  }
  assert.deepEqual(failures, [], `badge tones below ${AA}:1 — ${failures.join('; ')}`);
});

test('the contrast maths itself is right', () => {
  // Black on white is 21:1 and a colour on itself is 1:1; a broken formula would
  // make every assertion above pass.
  assert.equal(round(contrast([0, 0, 0], [255, 255, 255])), 21);
  assert.equal(round(contrast([120, 120, 120], [120, 120, 120])), 1);
  assert.equal(round(contrast(hexToRgb('#767676'), [255, 255, 255])), 4.54);
  assert.equal(show(hslToRgb(0, 0, 100)), 'rgb(255,255,255)');
});

test('a control boundary meets the 3:1 non-text requirement (WCAG 1.4.11)', () => {
  // A field you cannot see the edge of is a field you cannot find. The rule
  // that draws the border of every text field, select and textarea, and the
  // branch picker, must clear 3:1 against the two surfaces they sit on.
  const NON_TEXT = 3;
  const borderOf = (selector) => {
    const rules = [...GLOBAL_CSS.matchAll(new RegExp(`${selector}\\s*\\{([^}]*)\\}`, 'g'))]
      .map((m) => m[1]).filter((body) => /border\s*:/.test(body));
    assert.ok(rules.length > 0, `no border rule found for ${selector}`);
    const hex = (/#([0-9a-fA-F]{3,6})/.exec(rules[0].match(/border\s*:[^;]*/)[0]) || [])[1];
    assert.ok(hex, `${selector} border is not a hex colour: ${rules[0]}`);
    return hex;
  };
  for (const selector of ['input,select,textarea', '\\.branch-select']) {
    const border = borderOf(selector);
    for (const [name, surface] of [['card', hslToRgb(...CARD)], ['canvas', hslToRgb(...CANVAS)]]) {
      const ratio = round(contrast(hexToRgb(border), surface));
      assert.ok(ratio >= NON_TEXT,
        `${selector} border #${border} on ${name} is ${ratio}:1, below ${NON_TEXT}:1`);
    }
  }
  // The old value, for the record: it was the defect this test exists for.
  assert.ok(round(contrast(hexToRgb('#cccccc'), hslToRgb(...CARD))) < NON_TEXT);
});

test('the sign-in card fields and demo hint meet the contrast floor (D-3)', () => {
  // POB-39 / GATE-PROTECTED-FE: the two sign-in fields drew their own #ccc
  // border (1.61:1) and the demo hint printed at #888 (3.54:1) — the only
  // inputs and the only 12 px sentence in the product below the floor.
  const LOGIN_JS = fs.readFileSync(path.join(FE, 'pages', 'login.js'), 'utf8');
  const borders = [...LOGIN_JS.matchAll(/border:'1px solid (#[0-9a-fA-F]{3,6})'/g)]
    .map((m) => m[1]);
  assert.equal(borders.length, 2,
    `expected the two sign-in field borders, found ${borders.length}`);
  for (const border of borders) {
    assert.notEqual(border.toLowerCase(), '#ccc',
      'a sign-in field border is back on the 1.61:1 #ccc grey');
    for (const [name, surface] of [['card', [255, 255, 255]], ['canvas', hslToRgb(...CANVAS)]]) {
      const ratio = round(contrast(hexToRgb(border), surface));
      assert.ok(ratio >= 3,
        `sign-in field border ${border} on ${name} is ${ratio}:1, below 3:1`);
    }
  }
  // The demo hint now uses the token, not its own grey.
  assert.ok(!/#888\b/i.test(LOGIN_JS), 'the demo hint still prints at #888');
  assert.match(LOGIN_JS, /color:'var\(--muted-foreground\)'/,
    'the demo hint does not use the --muted-foreground token');
  const muted = round(contrast(hslToRgb(...tokens['muted-foreground']), [255, 255, 255]));
  assert.ok(muted >= AA, `--muted-foreground on card is ${muted}:1, below ${AA}:1`);
});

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
