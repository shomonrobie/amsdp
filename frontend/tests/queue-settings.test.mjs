/* MP-10 / W4.1 — the walk-in placement settings screen, asserted without a browser.
 *
 * What this file proves:
 *   - the options offered are the server's `allowed_walk_in_policies`, so a
 *     narrowed platform set cannot be bypassed from the screen;
 *   - a save carries the changed fields only: a no-op writes nothing (and would
 *     otherwise create an audit row for doing nothing);
 *   - the reserve control obeys the server's own `limits`, and a value outside them
 *     is refused before the request is made;
 *   - the screen is gated on `org.manage` in the UI **and** the API is gated
 *     server-side — a disabled control is not authorization;
 *   - every caption exists in Bangla and English;
 *   - the page talks to the tested endpoint and to nothing else.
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
  DEFAULT_LIMITS, RESERVE_MODES, RESERVE_POLICY, buildUpdate, configPath,
  draftFrom, isDirty, needsReserve, pendingChanges, policyChoices,
  policyHintKey, readView, reserveLimit,
} from '../lib/queue/walk-in-config.js';
import { PLACEMENT_POLICIES } from '../lib/queue/walk-in.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'queue-settings.js'), 'utf8');
const CARD = fs.readFileSync(
  path.join(FE, 'components', 'queue', 'DoctorNameAnnouncement.js'), 'utf8');
const SHELL = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
const API = fs.readFileSync(
  path.join(REPO, 'backend', 'organization', 'walk_in_config.py'), 'utf8');

/** What the server answers for a facility that has chosen reserved capacity. */
const SERVER_VIEW = {
  walk_in_policy: 'reserved_capacity',
  walk_in_reserve_mode: 'percent',
  walk_in_reserve_value: 20,
  allowed_walk_in_policies: ['end_of_queue', 'reserved_capacity'],
  limits: { percent: 100, count: 100 },
};

test('the view is normalised from the server payload, with the server default', () => {
  const view = readView(SERVER_VIEW);
  assert.equal(view.policy, RESERVE_POLICY);
  assert.equal(view.reserveMode, 'percent');
  assert.equal(view.reserveValue, 20);
  assert.deepEqual(view.allowed, ['end_of_queue', 'reserved_capacity']);
  assert.deepEqual(view.limits, { percent: 100, count: 100 });

  // A missing or unusable payload falls back to the policy the server falls back to.
  for (const bad of [null, undefined, {}, { walk_in_policy: 'invented' }]) {
    const fallback = readView(bad);
    assert.equal(fallback.policy, 'end_of_queue');
    assert.deepEqual(fallback.allowed, [...PLACEMENT_POLICIES]);
  }
  // Garbage numbers never become a negative or NaN reserve.
  assert.equal(readView({ walk_in_reserve_value: -5 }).reserveValue, 0);
  assert.equal(readView({ walk_in_reserve_value: 'x' }).reserveValue, 0);
  assert.deepEqual(readView({ limits: { percent: 0 } }).limits,
    { percent: 1, count: DEFAULT_LIMITS.count });
});

test('the screen offers only the policies the server allows', () => {
  const view = readView(SERVER_VIEW);
  assert.deepEqual(policyChoices(view).map((c) => c.value),
    ['end_of_queue', 'reserved_capacity']);
  for (const choice of policyChoices(view)) {
    assert.ok(choice.labelKey in DICT.bn && choice.labelKey in DICT.en, choice.labelKey);
  }
});

test('every policy has an explanation in both languages', () => {
  for (const policy of PLACEMENT_POLICIES) {
    const key = policyHintKey(policy);
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
});

test('a no-op save carries nothing at all', () => {
  const view = readView(SERVER_VIEW);
  assert.deepEqual(pendingChanges(view, draftFrom(view)), {});
  assert.equal(isDirty(view, draftFrom(view)), false);
  assert.deepEqual(buildUpdate(view, draftFrom(view)),
    { ok: false, error: 'wcNoChanges' });
  // ...and the same is true when the page passes the raw payload instead.
  assert.deepEqual(buildUpdate(SERVER_VIEW, draftFrom(SERVER_VIEW)),
    { ok: false, error: 'wcNoChanges' });
});

test('only the changed field travels', () => {
  const view = readView(SERVER_VIEW);
  const policyOnly = buildUpdate(view, { ...draftFrom(view), policy: 'end_of_queue' });
  assert.deepEqual(policyOnly, { ok: true, body: { walk_in_policy: 'end_of_queue' } });

  // The reserve only travels with the policy that uses it.
  const valueOnly = buildUpdate(view, { ...draftFrom(view), reserveValue: 30 });
  assert.deepEqual(valueOnly, {
    ok: true,
    body: { walk_in_reserve_value: 30, walk_in_reserve_mode: 'percent' },
  });
  const modeOnly = buildUpdate(view, { ...draftFrom(view), reserveMode: 'count' });
  assert.deepEqual(modeOnly, { ok: true, body: { walk_in_reserve_mode: 'count' } });
});

test('a reserve value outside the server limits never leaves the page', () => {
  const view = readView(SERVER_VIEW);
  for (const bad of [101, -1, 2.5]) {
    const result = buildUpdate(view, { ...draftFrom(view), reserveValue: bad });
    assert.equal(result.ok, false, String(bad));
    assert.equal(result.error, 'wcReserveRange', String(bad));
  }
  // The count mode has its own bound, from the same server payload.
  const countView = readView({ ...SERVER_VIEW, walk_in_reserve_mode: 'count',
    walk_in_reserve_value: 5, limits: { percent: 100, count: 10 } });
  assert.equal(reserveLimit(countView, 'count'), 10);
  assert.equal(buildUpdate(countView, { ...draftFrom(countView), reserveValue: 11 }).ok, false);
  assert.equal(buildUpdate(countView, { ...draftFrom(countView), reserveValue: 10 }).ok, true);
});

test('a policy outside the allowed set is refused before the request', () => {
  const view = readView(SERVER_VIEW);
  const refused = buildUpdate(view, { ...draftFrom(view), policy: 'staff_placement' });
  assert.deepEqual(refused, { ok: false, error: 'wcPolicyNotAllowed' });
  // The server refuses it too — the screen is a mirror, not the boundary.
  assert.ok(API.includes('is not available to '));
  assert.ok(API.includes('this organization; available:'));
});

test('the reserve controls only appear for the reserve policy', () => {
  assert.equal(needsReserve('reserved_capacity'), true);
  for (const policy of ['end_of_queue', 'first_come', 'staff_placement']) {
    assert.equal(needsReserve(policy), false, policy);
  }
  assert.deepEqual(RESERVE_MODES, ['percent', 'count']);
});

test('every refusal the screen can show has a sentence in both languages', () => {
  for (const key of ['wcNoChanges', 'wcPolicyNotAllowed', 'wcReserveMode',
    'wcReserveRange', 'wcSaveFailed', 'wcSaved', 'wcUnavailable', 'wcReadOnly']) {
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
  // ...and the screen uses those keys rather than printing an error code.
  // (O-P3A6-24 split the single `error` state: a save refusal now sets
  // `saveError`, so it can be shown beside the button instead of above the cards.)
  assert.match(PAGE, /setSaveError\(t\(built\.error\)\)/);
});

/* ------------------------------------------------------------------------- */
/* The page                                                                  */
/* ------------------------------------------------------------------------- */

test('the page reads and writes the tested endpoint', () => {
  assert.equal(configPath('org-1'), '/api/v1/orgs/org-1/walk-in-config');
  assert.equal(configPath('a/b'), '/api/v1/orgs/a%2Fb/walk-in-config');
  assert.match(PAGE, /apiFetch\(configPath\(orgId\)\)/);
  assert.match(PAGE, /method: 'PUT', body: JSON\.stringify\(built\.body\)/);
  // The organization comes from the token, never from a query parameter or a form.
  assert.match(PAGE, /const orgId = \(user && user\.organization_id\) \|\| ''/);
  assert.ok(!/org_id=\$\{/.test(PAGE));
});

test('the screen disables its controls without org.manage, and says why', () => {
  assert.match(PAGE, /const mayManage = can\('org\.manage'\)/);
  assert.match(PAGE, /data-testid="wc-read-only"/);
  assert.match(PAGE, /disabled=\{!mayManage\}/);
  // The buttons are not rendered at all for a reader.
  assert.match(PAGE, /\{mayManage && \(/);
  // ...and the API enforces the same capability independently.
  assert.match(API, /require_permission\("org\.manage"\)/);
});

test('the server, not the screen, decides the policy ceiling', () => {
  // The platform-only narrowing is the API's decision, and the screen never sends it.
  assert.match(API, /only a platform administrator may change the available/);
  // (The page's *comment* names the field; its code must not.)
  assert.ok(!/allowed_walk_in_policies\s*:/.test(PAGE),
    'the screen must not build the platform-only option set');
  assert.ok(!PAGE.includes('body.allowed_walk_in_policies'));
});

test('the screen states that a change is prospective', () => {
  assert.match(PAGE, /data-testid="wc-prospective"/);
  assert.match(PAGE, /t\('wcProspective'\)/);
  assert.ok(API.includes('Prospective only.'));
});

test('the screen is reachable, and only for someone who can act on it', () => {
  assert.match(SHELL, /\{ href: '\/queue-settings', perms: \['queue\.view', 'org\.manage'\], key: 'queueSettings' \}/);
  assert.ok('queueSettings' in DICT.bn && 'queueSettings' in DICT.en);
  assert.ok(fs.existsSync(path.join(FE, 'pages', 'queue-settings.js')));
});

/* ------------------------------------------------------------------------- */
/* Owner decision 2026-11-30 — the doctor's name card on the same screen     */
/* ------------------------------------------------------------------------- */

test('the announcement card lives on this screen, next to the walk-in card', () => {
  // One page, two independent settings surfaces: the walk-in policy (MP-10) and
  // the include-the-doctor's-name policy (2026-11-30, superseding OD-3/ANN-007).
  assert.match(PAGE, /import DoctorNameAnnouncement from '\.\.\/components\/queue\/DoctorNameAnnouncement'/);
  assert.match(PAGE, /<DoctorNameAnnouncement orgId=\{orgId\} \/>/);
  // The card is a component file, so the page keeps its single top-level return.
  assert.ok(fs.existsSync(path.join(FE, 'components', 'queue', 'DoctorNameAnnouncement.js')));
  // It calls its own endpoint, not the walk-in config.
  assert.match(CARD, /apiFetch\(organizationPath\(orgId\)\)/);
  // The walk-in save is untouched: still one PUT of the changed fields only.
  assert.match(PAGE, /method: 'PUT', body: JSON\.stringify\(built\.body\)/);
});

test('the announcement card is gated on its own capabilities, not the page\'s', () => {
  // The walk-in card is gated once on `org.manage`; the name card re-derives its
  // two capabilities from the signed-in user, because it also has a platform slot.
  assert.match(CARD, /const mayWrite = mayManageOrganization\(user\)/);
  assert.match(CARD, /const mayPlatform = mayManagePlatform\(user\)/);
  assert.match(CARD, /data-testid="dna-read-only"/);
});


