/* O-DPICK1-4 — a branch picker must say *which* branch, not only its name.
 *
 * After D-PICK-1 retired the duplicate `Uttara Branch` row the picker no longer
 * offers two branches with one name (the permitted set excludes a retired branch),
 * but the underlying hazard is not gone: `branches.name` is facility-entered data
 * with no uniqueness guarantee.  The development database already carries 21
 * branches called `main branch` under one organization, and the demo organization
 * carried two `Uttara Branch` rows whose codes differed by a single punctuation
 * character.  A picker that shows only the name cannot answer "which branch is
 * this?" in exactly the situation where the wrong answer creates a session in the
 * wrong branch.
 *
 * This file asserts three things:
 *
 *   1. `branchLabel` — the one label a branch picker renders — is `name · code`,
 *      falls back to the bare name when a catalogue has no codes (so nothing looks
 *      different for facilities that never set one), never repeats an identical
 *      name and code, and passes Bangla names through untouched;
 *   2. every surface that offers a branch for **choice** uses it — the session
 *      picker in `AppShell`, the shared `BranchSelect`, the operating-branch
 *      pickers on the scheduling and schedule pages, the branch filters on the
 *      queue/report pages, the staff scope pickers and the doctor-assignment
 *      editor — so no screen still offers a bare name;
 *   3. the change is **display only**: an option's `value` is still the branch id,
 *      the label is never sent to the server, and the permitted set still comes
 *      from `/api/v1/me/branches` (`.clinerules` §3 — the interface is never the
 *      authorisation boundary).
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  BRANCH_LABEL_SEPARATOR, branchLabel, branchOptions,
} from '../lib/branch/context.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const CONTEXT = read('lib', 'branch', 'context.js');

/* The surfaces that offer a branch to choose. (The `branch-overview` page is
 * deliberately absent: it *reports* on branches rather than offering one, and its
 * payload carries names only.) */
const CHOOSERS = [
  ['components', 'AppShell.js'],
  ['components', 'shared', 'BranchSelect.js'],
  ['pages', 'scheduling.js'],
  ['pages', 'schedules.js'],
  ['pages', 'schedule-blocks.js'],
  ['pages', 'schedule-requests.js'],
  ['pages', 'queue-displays.js'],
  ['pages', 'queue-history.js'],
  ['pages', 'reports.js'],
  ['pages', 'staff.js'],
  ['pages', 'doctors.js'],
];

/* ------------------------------------------------------------------------- */
/* 1. The label itself                                                        */
/* ------------------------------------------------------------------------- */

test('a branch label is its name followed by its code', () => {
  assert.equal(branchLabel({ name: 'Main Branch', code: 'BR-UPH-001' }),
    'Main Branch' + BRANCH_LABEL_SEPARATOR + 'BR-UPH-001');
  assert.equal(branchLabel({ name: 'Head Office — Gulshan', code: 'BR-UPH-HQ' }),
    'Head Office — Gulshan' + BRANCH_LABEL_SEPARATOR + 'BR-UPH-HQ');
});

test('the separator is the middle dot, not a word needing translation', () => {
  assert.equal(BRANCH_LABEL_SEPARATOR, ' \u00b7 ');
  // No alphanumeric character, no colon and no hyphen: a code such as
  // `BR-UPH-003` must not read as an extension of a hyphenated sentence, and the
  // string must render identically in the Bangla and the English interface.
  assert.match(BRANCH_LABEL_SEPARATOR, /^\s\u00b7\s$/);
});

test('a catalogue without codes looks exactly as it did before', () => {
  assert.equal(branchLabel({ name: 'Main Branch' }), 'Main Branch');
  assert.equal(branchLabel({ name: 'Main Branch', code: null }), 'Main Branch');
  assert.equal(branchLabel({ name: 'Main Branch', code: '   ' }), 'Main Branch');
});

test('a row with no name renders something, and never a separator alone', () => {
  assert.equal(branchLabel({ code: 'BR-UPH-009' }), 'BR-UPH-009');
  assert.equal(branchLabel({ id: 'a1b2c3d4-0000' }), 'a1b2c3d4-0000');
  assert.equal(branchLabel({ name: '', code: '' }), '');
  assert.equal(branchLabel({}), '');
  assert.equal(branchLabel(null), '');
  assert.equal(branchLabel(undefined), '');
  assert.ok(!branchLabel({ code: 'BR-1' }).includes('\u00b7'));
});

test('a code that merely repeats the name is not shown twice', () => {
  assert.equal(branchLabel({ name: 'Uttara', code: 'Uttara' }), 'Uttara');
  assert.equal(branchLabel({ name: 'Uttara', code: 'uttara' }), 'Uttara');
});

test('surrounding whitespace in facility-entered data is trimmed', () => {
  assert.equal(branchLabel({ name: '  Uttara Branch  ', code: '  BR-UPH-003 ' }),
    'Uttara Branch' + BRANCH_LABEL_SEPARATOR + 'BR-UPH-003');
});

test('a Bangla branch name is passed through untouched', () => {
  const bangla = 'উত্তরা শাখা';
  assert.equal(branchLabel({ name: bangla, code: 'BR-UPH-003' }),
    bangla + BRANCH_LABEL_SEPARATOR + 'BR-UPH-003');
  // Byte-for-byte: the label must not normalise or transliterate facility data.
  assert.ok(branchLabel({ name: bangla }).includes(bangla));
});

test('two branches that share a name no longer share a label', () => {
  // The exact pair the demo organization held before D-PICK-1 retired one of them.
  const stray = { id: 'br-a', name: 'Uttara Branch', code: 'BR_UPH-003' };
  const live = { id: 'br-b', name: 'Uttara Branch', code: 'BR-UPH-003' };
  assert.notEqual(branchLabel(stray), branchLabel(live));
  assert.equal(stray.name, live.name, 'the names are identical — that is the point');
});

/* ------------------------------------------------------------------------- */
/* 2. The permitted set the pickers read                                      */
/* ------------------------------------------------------------------------- */

test('branchOptions carries the code and a ready-made label', () => {
  const options = branchOptions([
    { id: 'br-1', name: 'Main Branch', code: 'BR-001', is_primary: true, status: 'active' },
    { id: 'br-2', name: 'Uttara Branch', code: 'BR-002', status: 'active' },
  ]);
  assert.equal(options.length, 2);
  assert.equal(options[0].code, 'BR-001');
  assert.equal(options[0].label, 'Main Branch' + BRANCH_LABEL_SEPARATOR + 'BR-001');
  assert.equal(options[1].label, 'Uttara Branch' + BRANCH_LABEL_SEPARATOR + 'BR-002');
  // The fields existing callers already read are untouched.
  assert.equal(options[0].isPrimary, true);
  assert.equal(options[0].status, 'active');
  assert.equal(options[0].isStaffBranch, false);
  // The id stays the id — the label is never used as a value.
  assert.deepEqual(options.map((o) => o.id), ['br-1', 'br-2']);
});

test('branchOptions keeps a missing code as an empty string, not "undefined"', () => {
  const [option] = branchOptions([{ id: 'br-1', name: 'Main Branch' }]);
  assert.equal(option.code, '');
  assert.equal(option.label, 'Main Branch');
  assert.ok(!/undefined|null/.test(option.label));
});

/* ------------------------------------------------------------------------- */
/* 3. Every surface that offers a branch uses the label                       */
/* ------------------------------------------------------------------------- */

test('no screen still offers a bare branch name as an option', () => {
  for (const parts of CHOOSERS) {
    const source = read(...parts);
    const name = parts.join('/');
    assert.match(source, /branchLabel/,
      `${name} does not use the shared branch label`);
    // The defect shape: an option whose text is the name and nothing else.
    assert.ok(!/<option key=\{b\.id\} value=\{b\.id\}>\s*\{b\.name\}/.test(source),
      `${name} still renders a bare branch name in its picker`);
    assert.ok(!/value=\{branch\.id\}>\s*\{branch\.name\}/.test(source),
      `${name} still renders a bare branch name in its picker`);
  }
});

test('the session picker names the branch it is in, in all three of its states', () => {
  const shell = read('components', 'AppShell.js');
  assert.match(shell, /const activeBranchLabel = branchLabel\(chosen\)/,
    'the active branch label is not derived from the branch row');
  // The option list, the tooltip of the closed control and the single-branch
  // label all carry the code — a session with one branch has no picker at all,
  // so the label is the only thing naming the branch there.
  assert.match(shell,
    /<option key=\{b\.id\} value=\{b\.id\}>\{branchLabel\(b\)\}<\/option>/,
    'the picker options do not use the label');
  assert.match(shell, /title=\{activeBranchLabel\}/,
    'the closed picker says only the name');
  const single = shell.slice(shell.indexOf('data-testid="branch-single"'));
  assert.ok(single.slice(0, 160).includes('activeBranchLabel'),
    'the single-branch label does not carry the code');
});

test('the shared BranchSelect labels its options and keeps the id as the value', () => {
  const select = read('components', 'shared', 'BranchSelect.js');
  assert.match(select, /import \{ branchLabel \} from '\.\.\/\.\.\/lib\/branch\/context'/,
    'BranchSelect does not import the shared label');
  assert.match(select,
    /<option key=\{branch\.id\} value=\{branch\.id\} title=\{branchLabel\(branch\)\}>/,
    'BranchSelect offers a branch without its code');
  assert.match(select, /onChange\(event\.target\.value\)/,
    'BranchSelect must still report the branch id, never the label');
});

test('the operating-branch pickers and the filters use the label', () => {
  // Scheduling: the operator must see which branch they are publishing into.
  const scheduling = read('pages', 'scheduling.js');
  assert.match(scheduling,
    /<option key=\{b\.id\} value=\{b\.id\} title=\{branchLabel\(b\)\}>/,
    'the scheduling picker does not name the branch code');
  // D-PICK-4 is untouched: the page still never rescopes the whole session.
  assert.ok(!/setActiveBranch\(/.test(scheduling));

  for (const page of ['schedules.js', 'schedule-blocks.js', 'schedule-requests.js',
    'queue-displays.js', 'queue-history.js', 'reports.js']) {
    const source = read('pages', page);
    assert.match(source, /title=\{branchLabel\(b\)\}/,
      `${page} does not name the branch code in its picker`);
    assert.match(source, /\{branchLabel\(b\)\}/,
      `${page} does not render the branch label`);
  }
});

test('the staff scope pickers and the doctor-assignment editor use the label', () => {
  const staff = read('pages', 'staff.js');
  // Both pickers (new staff, edit staff) render `title` and text from the label,
  // which is why the pattern counts the whole option line twice over.
  const options = staff.match(/title=\{branchLabel\(b\)\}>\{branchLabel\(b\)\}/g) || [];
  assert.equal(options.length, 2,
    'both staff branch pickers (new staff, edit staff) must use the label');
  // The table cell keeps the short name — renamed so the two meanings cannot be
  // confused by the next edit.
  assert.match(staff, /function branchNameFor\(branches, id\)/,
    'the staff table helper was not renamed away from `branchLabel`');
  assert.ok(!/function branchLabel\(/.test(staff),
    'a local `branchLabel` shadows the shared one');

  const doctors = read('pages', 'doctors.js');
  assert.match(doctors, /\{branchLabel\(b\)\}/,
    'the doctor-assignment editor offers branches by name alone');
});

/* ------------------------------------------------------------------------- */
/* 4. The change is a label, not a permission                                 */
/* ------------------------------------------------------------------------- */

test('the label is computed from the row and never from a request', () => {
  // `branchLabel` is pure: no i18n lookup, no fetch, no storage, no store.
  assert.ok(!/apiFetch|fetch\(|localStorage|sessionStorage/.test(CONTEXT.replace(
    /\/\*[\s\S]*?\*\//g, '')),
  'lib/branch/context.js must stay a pure client-side label/derivation module');
  const labelBody = CONTEXT.slice(CONTEXT.indexOf('export function branchLabel'),
    CONTEXT.indexOf('/** The permitted branches as picker options'));
  assert.ok(labelBody.length > 0, 'the label function moved — update this assertion');
  assert.ok(!/(?<![A-Za-z])t\(/.test(labelBody),
    'the label must not depend on the dictionary: it is facility data');
  assert.ok(!/is_primary|is_staff_branch|isPrimary|isStaffBranch/.test(labelBody),
    'the label must not read anything but the row\'s own name/code/id');
  // Same input, same output — no locale, no clock, no randomness.
  const row = { name: 'Uttara Branch', code: 'BR-UPH-003' };
  assert.equal(branchLabel(row), branchLabel({ ...row }));
});

test('the permitted set still comes from the server', () => {
  assert.match(CONTEXT,
    /export const PERMITTED_BRANCHES_PATH = '\/api\/v1\/me\/branches'/);
  assert.match(CONTEXT,
    /export const BRANCH_SWITCH_PATH = '\/api\/v1\/staff\/session\/branch'/);
  assert.match(CONTEXT,
    /export function switchPayload\(branchId\) \{\s*return \{ branch_id: String\(branchId \|\| ''\) \};/,
    'the switch body must still carry the id, never a label');
  const shell = read('components', 'AppShell.js');
  assert.match(shell, /apiFetch\(BRANCH_SWITCH_PATH/,
    'the switch must still go through the endpoint that re-issues the token');
});
