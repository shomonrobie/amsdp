/* D-PICK-3 and D-PICK-4 — the scheduling page's two "nothing to show" states,
 * and the branch the page operates on.
 *
 * D-PICK-3 (Product Owner, 2026-12-04) exists because the page could not tell
 * three situations apart.  A failed read was silently converted into an empty
 * list (`catch(() => setDoctors([]))`), an empty *branch* rendered exactly like
 * a branch nothing had been chosen for, and the two pickers' hints named neither
 * the branch nor the reason.  This file asserts the three are now separate:
 *
 *   1. the empty-state message renders only after **both** reads succeeded and
 *      neither failed (`listsSettled && !listsFailed`), so a slow or broken API
 *      can never be reported as an empty branch;
 *   2. a failed read renders the *error* state with a Retry and the server's own
 *      sentence, and never the empty-state message;
 *   3. the empty state names the branch and carries the approved bilingual
 *      sentence in Bangla and English — the two languages say different things
 *      from the failure message, which is what "distinguish" means;
 *   4. D-PICK-4: choosing a branch is explicit, remembered per user, and never
 *      touches `amsdp_branch` (the session-wide context `AppShell` switches by
 *      re-issuing the token), so no other screen's scope changes.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import { getSchedulingBranch, setSchedulingBranch } from '../lib/auth.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const PAGE = read('pages', 'scheduling.js');
const AUTH = read('lib', 'auth.js');

/* ------------------------------------------------------------------------- */
/* D-PICK-3 — an empty branch and a failed read are different states          */
/* ------------------------------------------------------------------------- */

test('the empty state is gated on both reads succeeding and neither failing', () => {
  assert.match(PAGE, /const listsFailed = Boolean\(doctorsState\.error \|\| roomsState\.error\)/,
    'a failure must be tracked for both lists');
  assert.match(PAGE, /const listsSettled = Boolean\(branchId\) && doctorsState\.loaded && roomsState\.loaded/,
    'the empty state must wait until both reads have settled');
  assert.match(PAGE, /const branchIsEmpty = listsSettled && !listsFailed/,
    'an empty branch may only be claimed when nothing failed');
  assert.match(PAGE, /\{branchIsEmpty && \(/,
    'the empty-state block is not gated on branchIsEmpty');
});

test('a failed read is no longer turned into an empty list', () => {
  // The exact defect: the catch that made an API error look like "no doctors".
  assert.doesNotMatch(PAGE, /catch\(\(\) => setDoctors\(\[\]\)\)/,
    'the doctors read still swallows its failure into an empty list');
  assert.doesNotMatch(PAGE, /catch\(\(\) => setRooms\(\[\]\)\)/,
    'the chambers read still swallows its failure into an empty list');
  assert.match(PAGE, /setDoctorsState\(\{ loaded: true, error: String\(/,
    'the doctors failure is not recorded');
  assert.match(PAGE, /setRoomsState\(\{ loaded: true, error: String\(/,
    'the chambers failure is not recorded');
});

test('the failure state is an error with a Retry, not an empty-state message', () => {
  assert.match(PAGE, /data-testid="branch-lists-failed"/,
    'the failure state has no anchor of its own');
  assert.match(PAGE, /role="alert"/, 'a failure must be announced as an alert');
  assert.match(PAGE, /onClick=\{\(\) => setReloadNonce\(\(n\) => n \+ 1\)\}/,
    'the failure state offers no way to retry');
  // The two states must be rendered from different conditions.
  assert.match(PAGE, /data-testid="branch-empty-state"/);
  const emptyBlock = PAGE.slice(PAGE.indexOf('data-testid="branch-empty-state"'));
  assert.ok(!emptyBlock.slice(0, 400).includes('listsFailed'),
    'the empty-state block must not itself test for a failure');
});

test('the empty state names the branch and is announced, not just displayed', () => {
  assert.match(PAGE, /role="status" data-testid="branch-empty-state"/,
    'the empty state is not announced as a status');
  const block = PAGE.slice(PAGE.indexOf('data-testid="branch-empty-state"'),
    PAGE.indexOf('data-testid="branch-empty-state"') + 400);
  assert.match(block, /\{t\('branch'\)\}: \{branchName \|\| branchId\}/,
    'the empty state does not name the branch it is talking about');
});

test('the approved bilingual sentences exist and are distinct from the failure', () => {
  const approvedBn = 'এই শাখায় কোনো সক্রিয় ডাক্তার বা চেম্বার পাওয়া যায়নি। অনুগ্রহ করে '
    + 'অন্য শাখা নির্বাচন করুন অথবা শাখার ডাক্তার ও চেম্বার বরাদ্দ পরীক্ষা করুন।';
  const approvedEn = 'No active doctors or chambers are available in this branch. '
    + 'Select another branch or check its doctor and chamber assignments.';
  assert.equal(DICT.bn.schedulingEmptyBranch, approvedBn,
    'the Bangla empty state is not the approved sentence');
  assert.equal(DICT.en.schedulingEmptyBranch, approvedEn,
    'the English empty state is not the approved sentence');
  assert.notEqual(DICT.bn.schedulingListsFailed, DICT.bn.schedulingEmptyBranch);
  assert.notEqual(DICT.en.schedulingListsFailed, DICT.en.schedulingEmptyBranch);
  assert.match(DICT.bn.schedulingListsFailed, /খালি শাখা নয়/,
    'the Bangla failure must say it is not an empty branch');
  assert.match(DICT.en.schedulingListsFailed, /not an empty branch/,
    'the English failure must say it is not an empty branch');
});

test('the per-picker hint names the condition instead of pointing elsewhere', () => {
  assert.match(PAGE, /\{t\('noActiveDoctors'\)\}/,
    'the empty doctor picker still shows the generic branch/chamber hint');
  assert.doesNotMatch(PAGE, /\{t\('assignBranches'\)\}/,
    'the doctor picker keeps the hint that named neither the branch nor the reason');
});

/* ------------------------------------------------------------------------- */
/* D-PICK-4 — explicit, page-scoped operating-branch selection                */
/* ------------------------------------------------------------------------- */

test('the page never changes the session-wide branch context', () => {
  assert.doesNotMatch(PAGE, /setActiveBranch\(/,
    'the page must not call the session-wide switch: it rescopes every screen');
  assert.doesNotMatch(PAGE, /staff\/session\/branch/,
    'the page must not re-issue a token');
});

test('choosing a branch is explicit and remembered for that user', () => {
  assert.match(PAGE, /setSchedulingBranch\(user\.id, next\)/,
    'the explicit choice is not remembered for this user');
  assert.match(PAGE, /const remembered = getSchedulingBranch\(user\.id\)/,
    'the page does not read the remembered operating branch');
  // The preference order states the priority, and only the last fallback is
  // "whatever the server listed first" — never an automatic switch.
  const effect = PAGE.slice(PAGE.indexOf('const remembered = getSchedulingBranch'),
    PAGE.indexOf('if (first) setBranchId(first.id)'));
  assert.ok(effect.indexOf('remembered') < effect.indexOf('saved'),
    'the remembered operating branch must outrank the session context');
  assert.ok(effect.indexOf('saved') < effect.indexOf('list[0]'),
    'the session context must outrank the first listed branch');
});

test('the remembered branch is per user and safe without browser storage', () => {
  assert.match(AUTH, /const SCHEDULING_BRANCH_PREFIX = 'amsdp_scheduling_branch:'/);
  assert.match(AUTH, /function schedulingBranchKey\(userId\)/,
    'the key does not carry the user id, so a shared tab would inherit a choice');
  assert.match(AUTH, /sessionStorage\.setItem\(schedulingBranchKey\(userId\)/);
  // In Node (no window) both helpers are inert rather than throwing.
  assert.equal(getSchedulingBranch('demo-admin'), '');
  assert.equal(setSchedulingBranch('demo-admin', 'demo-br-001'), undefined);
});

test('the page tells the operator the choice is page-scoped', () => {
  assert.match(PAGE, /\{t\('schedulingBranchHint'\)\}/,
    'nothing explains that other screens keep their own branch');
  assert.ok(DICT.bn.schedulingBranchHint && DICT.en.schedulingBranchHint);
});
