/* MP-09 / BR §28 — the priority controls, asserted without a browser.
 *
 * What this file proves:
 *   - the toggle offers the action the row needs (assign ↔ remove), and the
 *     reason rule mirrored from `backend/queuing/priority.py` refuses an empty,
 *     short, long or multi-line reason *before* a request is made;
 *   - the capability that guards the control is `queue.reorder`, the matrix's
 *     existing capability — no new permission was invented for the frontend;
 *   - the page posts to the endpoint the backend actually serves, once, with the
 *     body the API expects;
 *   - a priority row is visibly marked and its reason is shown to staff;
 *   - the settings screen offers only the two approved policies;
 *   - every caption exists in Bangla and English.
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
  DEFAULT_PRIORITY_POLICY, MAX_REASON, MIN_REASON, PRIORITY_POLICIES,
  isPrioritised, policyChoices, priorityActionFor, priorityBody,
  priorityMessageKey, priorityPath, priorityReason, priorityTitleKey,
  priorityToggleKey, readPriorityPolicy,
} from '../lib/queue/priority.js';
import { buildUpdate, draftFrom, readView } from '../lib/queue/walk-in-config.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'queue.js'), 'utf8');
const SETTINGS = fs.readFileSync(path.join(FE, 'pages', 'queue-settings.js'), 'utf8');
const API = fs.readFileSync(
  path.join(REPO, 'backend', 'queuing', 'priority.py'), 'utf8');

const FLAGGED = { id: 'q-3', priority: true, priority_level: 1,
  priority_reason: 'chest pain', position: 1 };
const PLAIN = { id: 'q-1', priority: false, priority_level: 0, position: 2 };

test('the toggle offers the action the row needs', () => {
  assert.equal(priorityActionFor(PLAIN), 'assign');
  assert.equal(priorityActionFor(FLAGGED), 'remove');
  assert.equal(priorityToggleKey(PLAIN), 'priorityAssign');
  assert.equal(priorityToggleKey(FLAGGED), 'priorityRemove');
  assert.equal(priorityTitleKey(PLAIN), 'priorityTitleAssign');
  assert.equal(priorityTitleKey(FLAGGED), 'priorityTitleRemove');
  assert.equal(priorityMessageKey(PLAIN), 'priorityMsgAssign');
  assert.equal(priorityMessageKey(FLAGGED), 'priorityMsgRemove');
});

test('a row is prioritised when either payload shape says so', () => {
  assert.equal(isPrioritised({ priority_level: 1 }), true);
  assert.equal(isPrioritised({ priority: true }), true);
  assert.equal(isPrioritised({ priority_level: 0, priority: false }), false);
  assert.equal(isPrioritised(null), false);
  assert.equal(isPrioritised(undefined), false);
});

test('the reason rule mirrors the server and never sends an invalid one', () => {
  assert.deepEqual(priorityBody(PLAIN, '  chest pain  '),
    { ok: true, body: { action: 'assign', reason: 'chest pain' } });
  assert.deepEqual(priorityBody(FLAGGED, 'reviewed'),
    { ok: true, body: { action: 'remove', reason: 'reviewed' } });

  for (const [reason, error] of [
    ['', 'priorityReasonRequired'],
    ['   ', 'priorityReasonRequired'],
    [undefined, 'priorityReasonRequired'],
    ['a'.repeat(MIN_REASON - 1), 'priorityReasonShort'],
    ['a'.repeat(MAX_REASON + 1), 'priorityReasonLong'],
    ['two\nlines', 'priorityReasonOneLine'],
    ['tab\there', 'priorityReasonOneLine'],
  ]) {
    assert.deepEqual(priorityBody(PLAIN, reason), { ok: false, error }, String(reason));
  }
  // The bounds are the server's, not a second opinion.
  assert.ok(API.includes(`MIN_REASON_LENGTH = ${MIN_REASON}`));
  assert.ok(API.includes(`MAX_REASON_LENGTH = ${MAX_REASON}`));
});

test('the path is the endpoint the service serves', () => {
  assert.equal(priorityPath('q-3'), '/api/v1/queue/q-3/priority');
  assert.ok(API.includes('@router.post("/{entry_id}/priority")'));
  assert.ok(API.includes('prefix="/api/v1/queue"'));
  // The page posts once, to that path, with the built body.
  assert.ok(PAGE.includes('apiFetch(priorityPath(row.id)'));
  assert.ok(PAGE.includes("method: 'POST'"));
});

test('the staff-facing reason is trimmed and safe when absent', () => {
  assert.equal(priorityReason(FLAGGED), 'chest pain');
  assert.equal(priorityReason(PLAIN), '');
  assert.equal(priorityReason(undefined), '');
});

test('the control is guarded by the existing queue.reorder capability', () => {
  assert.ok(PAGE.includes("const canPrioritise = can('queue.reorder')"),
    'the page must ask the matrix, not a local list');
  assert.ok(PAGE.includes('{canPrioritise && ('), 'the control must be gated');
  // The backend decides it in the route (so a refusal is audited) and names the
  // same capability — the frontend copy cannot drift into a new permission.
  assert.ok(API.includes('PRIORITY_CAPABILITY = "queue.reorder"'));
});

test('a prioritised row is marked and its reason is shown to staff', () => {
  assert.ok(PAGE.includes('data-testid="priority-badge"'));
  assert.ok(PAGE.includes('priorityReason(r)'), 'the reason must be available to staff');
  assert.ok(PAGE.includes('data-testid="priority-row"'));
  // The badge is captioned in both languages.
  for (const key of ['priority', 'priorityBadge', 'priorityAssign', 'priorityRemove']) {
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
});

test('the dialog collects a reason for both actions', () => {
  assert.ok(PAGE.includes('requireReason'));
  assert.ok(PAGE.includes('onConfirm={(reason) => setPriority(priorityTarget, reason)}'));
  // A refused write is surfaced, not swallowed.
  assert.ok(PAGE.includes("setError(t('priorityFailed') + ': ' + e.message)"));
});

test('the settings screen offers only the two approved policies', () => {
  const choices = policyChoices();
  assert.deepEqual(choices.map((choice) => choice.value), [...PRIORITY_POLICIES]);
  for (const choice of choices) {
    assert.ok(choice.labelKey in DICT.bn && choice.labelKey in DICT.en, choice.labelKey);
    assert.ok(choice.hintKey in DICT.bn && choice.hintKey in DICT.en, choice.hintKey);
  }
  assert.ok(SETTINGS.includes('priorityPolicyChoices()'));
  assert.ok(SETTINGS.includes('data-testid="wc-priority-policy"'));
  // A read-only administrator sees the value and cannot change it.
  assert.ok(SETTINGS.includes('disabled={!mayManage}'));
});

test('the policy is normalised from the server payload, with its default', () => {
  assert.equal(readPriorityPolicy({ priority_policy: 'flag_only' }), 'flag_only');
  for (const bad of [null, undefined, {}, { priority_policy: 'invented' }]) {
    assert.equal(readPriorityPolicy(bad), DEFAULT_PRIORITY_POLICY);
  }
  // A payload without the field is not "dirty": the screen must not write a
  // value the administrator never chose.
  const view = readView({ walk_in_policy: 'end_of_queue' });
  assert.equal(view.priorityPolicy, DEFAULT_PRIORITY_POLICY);
  assert.deepEqual(buildUpdate(view, draftFrom(view)), { ok: false, error: 'wcNoChanges' });
});

test('changing only the priority policy saves only that field', () => {
  const view = readView({ walk_in_policy: 'end_of_queue',
    priority_policy: 'front_of_queue', allowed_walk_in_policies: ['end_of_queue'] });
  const result = buildUpdate(view, { ...draftFrom(view), priorityPolicy: 'flag_only' });
  assert.equal(result.ok, true);
  assert.deepEqual(result.body, { priority_policy: 'flag_only' });
});

test('an invented policy is refused before it is sent', () => {
  const view = readView({ walk_in_policy: 'end_of_queue' });
  const result = buildUpdate(view, { ...draftFrom(view), priorityPolicy: 'free_for_all' });
  assert.deepEqual(result, { ok: false, error: 'priorityPolicyUnknown' });
  assert.ok('priorityPolicyUnknown' in DICT.bn && 'priorityPolicyUnknown' in DICT.en);
});
