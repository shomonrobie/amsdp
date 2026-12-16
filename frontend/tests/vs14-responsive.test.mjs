/* VS-14 — the narrow-screen contract, read out of the stylesheet.
 *
 * The product claims 360 px (a common Android phone) and a desk tablet. Three
 * things broke that claim and are asserted here:
 *
 *   - the modal had a 400 px floor, so on a 375 px phone the dialog was wider
 *     than the screen (the <=360 px rule never fired at 375);
 *   - most pages render a bare `<table>`, which pushed the whole page sideways
 *     instead of scrolling inside its own box;
 *   - the touch-target and drawer rules have to stay where they are.
 *
 * There is no browser in this suite — that is why these are structural
 * assertions on the shipped CSS, and why the live 360 px check is recorded
 * separately in the VS-14 report.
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
const CSS = fs.readFileSync(path.join(FE, 'styles', 'global.css'), 'utf8');

/** Every rule in the sheet, with the at-rule blocks it sits inside. */
function rules(css) {
  const out = [];
  const stack = [];
  let buf = '';
  for (let i = 0; i < css.length; i += 1) {
    const ch = css[i];
    if (ch === '/' && css[i + 1] === '*') {
      const end = css.indexOf('*/', i + 2);
      i = (end === -1 ? css.length : end + 1);
      continue;
    }
    if (ch === '{') {
      stack.push(buf.trim());
      buf = '';
    } else if (ch === '}') {
      out.push({
        selector: (stack.pop() || '').replace(/\s+/g, ' '),
        body: buf,
        media: stack.filter((s) => s.startsWith('@')).join(' | '),
      });
      buf = '';
    } else {
      buf += ch;
    }
  }
  return out;
}

const RULES = rules(CSS);
const find = (selector, media = null) => RULES.filter((r) => r.selector === selector
  && (media === null || r.media.includes(media)));
const px = (decl) => Number((/([\d.]+)px/.exec(decl) || [])[1] || NaN);

test('the stylesheet parses into rules, including the media blocks', () => {
  assert.ok(RULES.length > 100, `only ${RULES.length} rules parsed`);
  assert.ok(RULES.some((r) => r.media.includes('max-width:768px')));
  assert.ok(RULES.some((r) => r.media.includes('max-width: 360px')));
  assert.ok(RULES.some((r) => r.media.includes('pointer: coarse')));
});

test('the dialog has no fixed floor wider than a phone', () => {
  const modal = find('.modal')[0];
  assert.ok(modal, '.modal is missing');
  const minWidth = /min-width:\s*([^;]+);/.exec(modal.body);
  assert.ok(minWidth, '.modal has no min-width');
  // A bare `400px` is the bug this replaced: it cannot shrink below 400.
  assert.ok(!/^\s*\d+px\s*$/.test(minWidth[1]),
    `the modal floor is a fixed ${minWidth[1].trim()} and cannot shrink on a phone`);
  assert.match(minWidth[1], /min\(/, 'the floor is capped with min()');
  assert.match(minWidth[1], /vw/, 'the cap is expressed against the viewport');
  assert.ok(px(minWidth[1]) <= 400, 'the desktop floor is unchanged');
  // The 360 px screen keeps its own override.
  const tiny = find('.modal', 'max-width: 360px')[0];
  assert.ok(tiny, 'the <=360 px modal rule is gone');
  assert.match(tiny.body, /width:\s*100%/, 'a 360 px modal takes the full width');
  assert.match(tiny.body, /min-width:\s*0/, 'a 360 px modal has no floor');
});

test('a table scrolls inside itself on a phone instead of widening the page', () => {
  const wrap = find('.table-wrap')[0];
  assert.ok(wrap && /overflow-x:\s*auto/.test(wrap.body), 'the .table-wrap wrapper stopped scrolling');
  // Most pages render a bare table straight into the page column.
  const phone = find('.content table', 'max-width:768px')[0];
  assert.ok(phone, 'no phone rule for a bare table inside .content');
  assert.match(phone.body, /overflow-x:\s*auto/, 'the table does not scroll');
  assert.match(phone.body, /max-width:\s*100%/, 'the table is not capped to its column');
  assert.match(phone.body, /display:\s*block/,
    'without display:block the overflow is computed on the table box and ignored');
  // The rule must live inside the narrow-screen block, not apply to a desktop.
  assert.ok(!find('.content table').some((r) => !r.media),
    'the table scroll rule leaked out of the phone breakpoint');
});

test('the phone breakpoint hides the fixed sidebar and offers the drawer button', () => {
  const side = find('.sidebar-desktop', 'max-width:768px')[0];
  assert.ok(side, 'the sidebar is not hidden at 768 px');
  assert.match(side.body, /display:\s*none/);
  const btn = find('.menu-btn', 'max-width:768px')[0];
  assert.ok(btn && /display:\s*inline-block/.test(btn.body), 'the menu button is not shown at 768 px');
  // The drawer is a full-height panel on a phone, not a pushed column.
  const drawer = find('.drawer')[0];
  assert.ok(drawer && /position:\s*fixed/.test(drawer.body));
});

test('the thumb targets stay at 44 px on touch and narrow screens', () => {
  const touch = RULES.filter((r) => r.media.includes('pointer: coarse'));
  assert.ok(touch.length > 0, 'the coarse-pointer block is gone');
  const flat = touch.map((r) => `${r.selector} {${r.body}}`).join('\n');
  for (const sel of ['.btn', '.btn-outline', '.btn-danger', 'input', 'select', 'textarea']) {
    assert.ok(flat.includes(sel), `${sel} has no 44 px touch target`);
  }
  assert.match(flat, /min-height:\s*44px/);
});

test('the page column can shrink, and nothing is pinned wider than a phone', () => {
  const content = find('.content')[0];
  assert.ok(content && /min-width:\s*0/.test(content.body),
    '.content without min-width:0 is a flex child that cannot shrink');
  // Fixed pixel widths wider than a 320 px phone, outside `max-width`.
  const wide = [];
  for (const r of RULES) {
    for (const m of r.body.matchAll(/(?<![-\w])width:\s*(\d+)px/g)) {
      if (Number(m[1]) > 320) wide.push(`${r.selector} width:${m[1]}px`);
    }
  }
  assert.deepEqual(wide, [], `a fixed width wider than a phone: ${wide.join('; ')}`);
});

test('zoom is never disabled — that is a WCAG 1.4.4 failure, not a layout fix', () => {
  const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) return e.name === 'node_modules' || e.name === '.next' ? [] : walk(p);
    return /\.(js|jsx|css|html)$/.test(e.name) ? [p] : [];
  });
  const offenders = [];
  for (const file of [...walk(path.join(FE, 'pages')), ...walk(path.join(FE, 'components')),
    ...walk(path.join(FE, 'styles'))]) {
    const source = fs.readFileSync(file, 'utf8');
    if (/user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?![\d.])/.test(source)) {
      offenders.push(path.relative(FE, file));
    }
  }
  assert.deepEqual(offenders, [], `zoom disabled in: ${offenders.join(', ')}`);
});
