/* VS-14 — no screen prints its own English any more, asserted by scanning.
 *
 * Before this task the strings that never reached `lib/i18n.js` were the ones
 * an operator saw at the worst moment: the error banner when the queue failed
 * to load, the confirm dialog that cancels a patient's place in line, the
 * placeholder inside the phone field, the "Active/Inactive" options of the
 * organisation form.  The Bangla dictionary existed for all of it; the screens
 * simply printed literal English instead.
 *
 * This file scans the shared app surface for user-facing literals and fails on
 * any it finds.  It is deliberately a *literal* scan — it cannot prove that
 * every sentence a human reads came from the dictionary, only that no obvious
 * English literal is left in the markup and in the error paths.
 *
 * Protected files (GATE-PROTECTED-FE) — `components/AppShell.js`,
 * `pages/login.js` and the public landing page `pages/public/index.js` — are
 * never asserted zero: they are reported so the outstanding change stays
 * visible instead of being silently excluded.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

/** GATE-PROTECTED-FE — read for evidence only; never edited without approval. */
const PROTECTED = [
  'components/AppShell.js',
  'pages/login.js',
  'pages/public/index.js',
];
/** The public marketing site keeps its own dictionary (`lib/public/content.js`). */
const PUBLIC_SITE = ['pages/public', 'components/public'];

/* A literal is user-facing when it lands in one of these places. */
const ATTRS = /\b(placeholder|aria-label|title|alt|aria-description|header|message|caption|label|hint)\s*[:=]\s*["']([^"']*)["']/g;
const SINKS = /\b(?:set(?:Error|Msg|Notice|Message|Banner|Feedback|Info|Status|ErrorText)|alert|confirm|toast)\s*\(\s*["']([^"']{4,})["']/g;
const TEXT = />([^<>{}]+)</g;

const WORD = /[A-Za-z]{3,}/;
const PROSE = /^[\sA-Za-z][A-Za-z\s,'’.:!?&()\/-]*$/;

function listJs(rel, acc = []) {
  for (const entry of fs.readdirSync(path.join(FE, rel), { withFileTypes: true })) {
    const next = `${rel}/${entry.name}`;
    if (entry.isDirectory()) listJs(next, acc);
    else if (entry.name.endsWith('.js')) acc.push(next);
  }
  return acc;
}

const ALL = [...listJs('pages'), ...listJs('components')];
const isPublic = (f) => PUBLIC_SITE.some((p) => f === p || f.startsWith(p + '/'));
const SCANNED = ALL.filter((f) => !PROTECTED.includes(f) && !isPublic(f));

/** Strip block and line comments: prose in a comment is documentation. */
function stripComments(src) {
  return src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
}

/** Every user-facing English literal in one file, with where it was found. */
function findings(file) {
  const src = stripComments(fs.readFileSync(path.join(FE, file), 'utf8'));
  const out = [];
  for (const m of src.matchAll(ATTRS)) {
    if (WORD.test(m[2])) out.push(`${file}: ${m[1]}="${m[2].slice(0, 50)}"`);
  }
  for (const m of src.matchAll(SINKS)) {
    if (WORD.test(m[1])) out.push(`${file}: sink("${m[1].slice(0, 50)}")`);
  }
  for (const m of src.matchAll(TEXT)) {
    const text = m[1].replace(/\s+/g, ' ').trim();
    if (text.length > 1 && WORD.test(text) && PROSE.test(text) && !/[()=;]/.test(text)) {
      out.push(`${file}: text "${text.slice(0, 50)}"`);
    }
  }
  return out;
}

test('the scan is reading the whole shared app surface', () => {
  assert.ok(SCANNED.length > 40, `only scanned ${SCANNED.length} files`);
  assert.ok(SCANNED.includes('pages/queue.js'));
  assert.ok(SCANNED.includes('pages/doctors.js'));
  assert.ok(SCANNED.includes('pages/patient/index.js'));
  assert.ok(SCANNED.includes('components/ui/SearchInput.js'));
  assert.ok(!SCANNED.includes('components/AppShell.js'));
  assert.ok(!SCANNED.includes('pages/login.js'));
});

test('no page or component prints its own English', () => {
  const found = SCANNED.flatMap(findings);
  assert.deepEqual(found, [],
    `these literals bypass the dictionary:\n  ${found.join('\n  ')}`);
});

test('the swept screens reach the dictionary for the strings they used to print', () => {
  const queue = fs.readFileSync(path.join(FE, 'pages', 'queue.js'), 'utf8');
  for (const key of [
    'queueLoadFailed', 'queueRefreshFailed', 'actionFailed', 'checkInFailed',
    'walkInFailed', 'missedTurnFailed', 'recoveryFailed', 'reorderFailed',
    'priorityFailed', 'cancelQueueTitle', 'cancelQueueMsg',
  ]) {
    assert.ok(queue.includes(`t('${key}')`), `pages/queue.js does not translate ${key}`);
  }
  const search = fs.readFileSync(path.join(FE, 'components', 'ui', 'SearchInput.js'), 'utf8');
  assert.ok(search.includes("t('clearSearch')"));
  assert.ok(search.includes("t('search')"));
  const orgs = fs.readFileSync(path.join(FE, 'pages', 'orgs.js'), 'utf8');
  assert.ok(orgs.includes("t('orgStatusActive')"));
  assert.ok(orgs.includes("t('orgStatusInactive')"));
});

test('protected files are reported, not asserted — the gate is still open', (t) => {
  const reported = [];
  for (const file of PROTECTED) {
    reported.push(...findings(file));
  }
  t.diagnostic(`GATE-PROTECTED-FE open — ${reported.length} literal(s) remain in protected files`);
  for (const line of reported) t.diagnostic(`  ${line}`);
  // The scan must still see the files it is deliberately not enforcing.
  for (const file of PROTECTED) {
    assert.ok(fs.existsSync(path.join(FE, file)), `${file} is missing`);
  }
});

test('every VS-14 key resolves in Bangla and English, and they are not the same string', () => {
  const vs14 = [
    'langBangla', 'langEnglish', 'loadFailed', 'queueLoadFailed', 'queueRefreshFailed',
    'actionFailed', 'checkInFailed', 'walkInFailed', 'missedTurnFailed', 'recoveryFailed',
    'reorderFailed', 'priorityFailed', 'cancelQueueTitle', 'cancelQueueMsg',
    'auditLoadFailed', 'clearSearch', 'orgStatusActive', 'orgStatusInactive',
    'docMobilePlaceholder', 'docRegPlaceholder', 'docQualPlaceholder', 'feeHint', 'search',
  ];
  const missing = vs14.filter((k) => !(k in DICT.bn) || !(k in DICT.en));
  assert.deepEqual(missing, [], `VS-14 keys missing from a language: ${missing}`);
  // Values that must actually differ: a Bangla screen that prints the English
  // sentence is the failure this whole work package exists to remove.
  const translated = [
    'loadFailed', 'queueLoadFailed', 'queueRefreshFailed', 'actionFailed', 'checkInFailed',
    'walkInFailed', 'missedTurnFailed', 'recoveryFailed', 'reorderFailed', 'priorityFailed',
    'cancelQueueTitle', 'cancelQueueMsg', 'auditLoadFailed', 'clearSearch',
    'orgStatusActive', 'orgStatusInactive',
  ];
  for (const key of translated) {
    assert.notEqual(DICT.en[key], DICT.bn[key], `${key} is the same string in both languages`);
  }
  // The language switch names each language in its own script, in both locales.
  assert.equal(DICT.bn.langBangla, 'বাংলা');
  assert.equal(DICT.en.langBangla, 'বাংলা');
  assert.equal(DICT.bn.langEnglish, 'English');
  assert.equal(DICT.en.langEnglish, 'English');
});
