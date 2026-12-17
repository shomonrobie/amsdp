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
 * `GATE-PROTECTED-FE` was answered on 2026-12-17 (PO decision `D-3`, record
 * `POB-39`): `components/AppShell.js` and `pages/login.js` are ordinary scanned
 * files now and are asserted clean like every other screen — there is no
 * exemption list left. The public marketing site (`pages/public/**`,
 * `components/public/**`) keeps its own dictionary (`lib/public/content.js`)
 * and stays out of this scan.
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

/** D-3 (`POB-39`): the two formerly protected files are scanned, not exempt. */
const FORMERLY_PROTECTED = ['components/AppShell.js', 'pages/login.js'];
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
const SCANNED = ALL.filter((f) => !isPublic(f));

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
  // D-3: both files the gate protected are inside the scan now — no exemption.
  assert.ok(SCANNED.includes('components/AppShell.js'));
  assert.ok(SCANNED.includes('pages/login.js'));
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

test('the two formerly protected files are clean — the D-3 act, pinned', () => {
  // GATE-PROTECTED-FE was per-act: these two files were the act (`POB-39`),
  // and the sweep now asserts them clean instead of reporting them.
  const found = FORMERLY_PROTECTED.flatMap(findings);
  assert.deepEqual(found, [],
    `literals left in the D-3 files:\n  ${found.join('\n  ')}`);

  const shell = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
  assert.ok(shell.includes("tIn(locale, 'menuLabel')"),
    'the drawer button aria-label no longer resolves through the dictionary');
  assert.ok(shell.includes("tIn(locale, 'breadcrumbLabel')"),
    'the breadcrumb nav aria-label no longer resolves through the dictionary');
  const login = fs.readFileSync(path.join(FE, 'pages', 'login.js'), 'utf8');
  assert.ok(login.includes("t('loginDemoHint')"),
    'the sign-in card prints its demo hint without the dictionary');
  assert.ok(!/#888\b/i.test(login), 'the demo hint is back on the #888 grey');
  assert.ok(!/#ccc\b/i.test(login), 'the sign-in fields are back on the #ccc border');
});

test('the three D-3 keys resolve in Bangla and English, and differ', () => {
  for (const key of ['menuLabel', 'breadcrumbLabel', 'loginDemoHint']) {
    assert.ok(key in DICT.bn, `${key} missing from DICT.bn`);
    assert.ok(key in DICT.en, `${key} missing from DICT.en`);
  }
  assert.equal(DICT.bn.menuLabel, 'মেনু');
  assert.equal(DICT.en.menuLabel, 'Menu');
  assert.equal(DICT.bn.breadcrumbLabel, 'ব্রেডক্রাম্ব');
  assert.equal(DICT.en.breadcrumbLabel, 'Breadcrumb');
  assert.equal(
    DICT.bn.loginDemoHint,
    'ডেমো: admin · পাসওয়ার্ড হোস্টের .env ফাইলে (AMSDP_DEMO_PASSWORD)');
  assert.equal(
    DICT.en.loginDemoHint,
    'Demo: admin · password in the host .env (AMSDP_DEMO_PASSWORD)');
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
