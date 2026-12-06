/* D-PICK-1 — a retired branch is not offered, not claimed, and not guessed at.
 *
 * The Product Owner retired the stray duplicate `Uttara Branch` on 2026-12-06 by
 * setting its `status` to `inactive`.  The server now does the excluding
 * (`permitted_branches` filters on status, the catalogue answers `?status=active`,
 * the write guard refuses new work), so what is left for the interface is smaller
 * but not optional:
 *
 *   1. the scheduling picker must **ask** for the operating branches rather than
 *      rely on a filter it applies itself;
 *   2. a branch the session still holds but the server no longer offers must not be
 *      silently replaced: the shell asks the server whether that branch was
 *      *retired*, and only then says so — with the approved bilingual sentence;
 *   3. no silent switch: nothing in that path re-issues a token, and the session's
 *      branch is cleared for **display** only;
 *   4. a blank/absent status still reads as operating, matching the backend rule;
 *   5. D-PICK-3's distinction between "empty branch" and "failed read" survives.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import {
  activeBranchId, branchIsOperating, branchOptions, branchState,
} from '../lib/branch/context.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const PAGE = read('pages', 'scheduling.js');
const SHELL = read('components', 'AppShell.js');

const ACTIVE = { id: 'br-active', name: 'Main Branch', status: 'active' };
const LEGITIMATE = { id: 'br-uttara', name: 'Uttara Branch', status: 'active' };
const RETIRED = { id: 'br-retired', name: 'Uttara Branch', status: 'inactive' };
// What the server publishes once the retired branch is excluded: there is no
// `?filter` the client could have got wrong — the excluded row is not in the payload.
const PERMITTED = [ACTIVE, LEGITIMATE];

/* ------------------------------------------------------------------------- */
/* The rule, as the shell reads it                                            */
/* ------------------------------------------------------------------------- */

test('a retired branch row is not an operating branch', () => {
  assert.equal(branchIsOperating(RETIRED), false);
  assert.equal(branchIsOperating(ACTIVE), true);
  assert.equal(branchIsOperating(LEGITIMATE), true);
});

test('a blank or absent status reads as operating, like the backend does', () => {
  assert.equal(branchIsOperating({ id: 'x' }), true);
  assert.equal(branchIsOperating({ id: 'x', status: '' }), true);
  assert.equal(branchIsOperating(null), true);
  assert.equal(branchIsOperating({ id: 'x', status: 'Active' }), true);
});

/* ------------------------------------------------------------------------- */
/* No silent selection of a branch the server did not offer                    */
/* ------------------------------------------------------------------------- */

test('the picker options are exactly what the server published', () => {
  const ids = branchOptions(PERMITTED).map((option) => option.id);
  assert.deepEqual(ids, ['br-active', 'br-uttara']);
  assert.ok(!ids.includes(RETIRED.id));
});

test('a session holding a retired branch is not quietly moved to another one', () => {
  assert.equal(activeBranchId(PERMITTED, RETIRED.id, ''), '',
    'an unpermitted saved branch must resolve to "no branch", never to another one');
});

test('the legitimate branch is still selectable', () => {
  assert.equal(activeBranchId(PERMITTED, LEGITIMATE.id, ''), LEGITIMATE.id);
  assert.equal(branchState(PERMITTED), 'multi');
  assert.equal(branchState([]), 'none');
});

/* ------------------------------------------------------------------------- */
/* What the two surfaces actually ask for                                      */
/* ------------------------------------------------------------------------- */

test('the scheduling page asks the server for operating branches only', () => {
  assert.match(PAGE, /\/branches\?status=active/,
    'the exclusion must be the server\'s, not a client-side filter');
});

test('the shell asks the server before claiming a branch was retired', () => {
  assert.match(SHELL, /branchIsOperating\(/);
  assert.match(SHELL, /'\/api\/v1\/branches\/' \+ encodeURIComponent\(sessionBranch\)/);
  assert.match(SHELL, /data-testid="branch-retired"/);
});

test('the retirement notice never switches the session for the user', () => {
  // The block that decides the notice ends where the current-branch resolution
  // begins; nothing inside it may call the switch endpoint or re-issue a token.
  const start = SHELL.indexOf('const sessionBranch = String(getActiveBranch()');
  assert.ok(start > 0, 'the retirement check must be present');
  const block = SHELL.slice(start, SHELL.indexOf('if (current) {', start));
  assert.ok(block.length > 0, 'the retirement block must be locatable');
  assert.ok(!block.includes('switchToBranch('), 'no silent switch');
  assert.ok(!block.includes('amsdp_token'), 'no token is re-issued here');
});

test('the retirement notice has its own bilingual sentence', () => {
  const bn = DICT.bn.branchRetired;
  const en = DICT.en.branchRetired;
  assert.ok(bn && en, 'both locales must carry the key');
  assert.notEqual(bn, en, 'the two languages must not be the same string');
  assert.match(bn, /[\u0980-\u09FF]/, 'the Bangla text must be Bangla');
  assert.match(en, /no longer active/i);
});

test('D-PICK-3 keeps "empty branch" and "failed read" apart in both languages', () => {
  for (const locale of ['bn', 'en']) {
    const empty = DICT[locale].schedulingEmptyBranch;
    const failed = DICT[locale].schedulingListsFailed;
    assert.ok(empty && failed, `${locale}: both messages must exist`);
    assert.notEqual(empty, failed, `${locale}: one sentence cannot mean both`);
  }
});
