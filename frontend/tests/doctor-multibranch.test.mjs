/* DR-WORK-03 — the branch picker, the branch switch and the read-only overview.
 *
 * The pages are JSX and this project ships no DOM renderer, so this module proves
 * the things that *can* be proved here (the same split as
 * `doctor-worklist.test.mjs` and `dashboard-tiles.test.mjs`):
 *
 *  1. the pure rules — how many branches a principal has, which one is active, how
 *     the overview payload is normalised so a table cannot render `undefined`;
 *  2. the page contracts — the shell switches the branch through the **server**
 *     endpoint (never in sessionStorage alone), the picker is offered only when
 *     there is more than one branch, and the overview page offers no action at
 *     all;
 *  3. the backend contract this code relies on — the three paths exist with the
 *     verbs it calls, and the permitted set is derived from `doctor_branches` on
 *     the server.
 *
 * What it does not prove: that a browser renders it, or that the token behaves as
 * described against a live service.  Both are reported separately.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT, t } from '../lib/i18n.js';
import {
  BRANCH_OVERVIEW_PATH, BRANCH_STATES, BRANCH_SWITCH_PATH, PERMITTED_BRANCHES_PATH,
  activeBranchId, branchOptions, branchState, defaultBranchId, isReadOnly,
  overviewRows, overviewTotals, switchPayload,
} from '../lib/branch/context.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');
const read = (...parts) => fs.readFileSync(path.join(FE, ...parts), 'utf8');
const readRepo = (...parts) => fs.readFileSync(path.join(REPO, ...parts), 'utf8');

const SHELL = read('components', 'AppShell.js');
const PAGE = read('pages', 'branch-overview.js');
const CONTEXT = read('lib', 'branch', 'context.js');
const WORKLIST = readRepo('backend', 'appointment', 'worklist.py');
const IDENTITY = readRepo('backend', 'identity', 'main.py');
const ORGANIZATION = readRepo('backend', 'organization', 'main.py');
const SCOPE = readRepo('backend', 'common', 'branch_scope.py');

const PERMITTED = [
  { id: 'br-a', name: 'Alpha', is_primary: true, is_staff_branch: true },
  { id: 'br-b', name: 'Beta', is_primary: false, is_staff_branch: false },
];

// ---------------------------------------------------------------------------
// 1. How many branches, and which one is active
// ---------------------------------------------------------------------------

test('no branch, one branch and several branches are three different states', () => {
  assert.equal(branchState([]), BRANCH_STATES.none);
  assert.equal(branchState(null), BRANCH_STATES.none);
  assert.equal(branchState([PERMITTED[0]]), BRANCH_STATES.single);
  assert.equal(branchState(PERMITTED), BRANCH_STATES.multi);
});

test('an unnamed branch renders its id rather than disappearing', () => {
  const options = branchOptions([{ id: 'br-x' }, { id: '' }, null]);
  assert.deepEqual(options.map((o) => o.id), ['br-x'], options);
  assert.equal(options[0].name, 'br-x');
});

test('a saved branch is honoured only while it is still permitted', () => {
  assert.equal(activeBranchId(PERMITTED, 'br-b', 'br-a'), 'br-b');
  // Saved but revoked: fall back to the branch the session's token carries.
  assert.equal(activeBranchId([PERMITTED[0]], 'br-b', 'br-a'), 'br-a');
});

test('an unresolvable active branch is empty, never a silent guess', () => {
  assert.equal(activeBranchId(PERMITTED, '', ''), '');
  assert.equal(activeBranchId([], '', 'br-a'), '');
  assert.equal(activeBranchId(PERMITTED, 'br-none', 'br-other'), '');
});

test('the default branch is the primary one, else the first offered', () => {
  assert.equal(defaultBranchId(PERMITTED), 'br-a');
  assert.equal(defaultBranchId([PERMITTED[1], PERMITTED[0]]), 'br-a');
  assert.equal(defaultBranchId([{ id: 'br-z' }, { id: 'br-y' }]), 'br-z');
  assert.equal(defaultBranchId([]), '');
});

test('the switch request names one branch and nothing else', () => {
  assert.deepEqual(switchPayload('br-b'), { branch_id: 'br-b' });
  assert.deepEqual(switchPayload(undefined), { branch_id: '' });
  assert.equal(BRANCH_SWITCH_PATH, '/api/v1/staff/session/branch');
  assert.equal(PERMITTED_BRANCHES_PATH, '/api/v1/me/branches');
  assert.equal(BRANCH_OVERVIEW_PATH, '/api/v1/worklist/branches');
});


// ---------------------------------------------------------------------------
// 2. The overview payload — figures separate, never merged, never undefined
// ---------------------------------------------------------------------------

/** The payload `GET /api/v1/worklist/branches` answers (shape from the server). */
const OVERVIEW = {
  facility_today: '2026-12-03',
  active_branch_id: 'br-a',
  doctor_scope: ['doc-1'],
  windows: [7, 30, 90],
  read_only: true,
  actionable: false,
  count: 2,
  branches: [
    {
      branch_id: 'br-a', branch_name: 'Alpha', is_primary: true,
      is_active_branch: true, today_total: 2,
      counts: { scheduled: 1, confirmed: 1, checked_in: 0 },
      queue: { waiting: 1, called: 0, in_consultation: 0 },
      pending_total: 3,
      pending_windows: [{ days: 7, count: 2 }, { days: 30, count: 3 }, { days: 90, count: 3 }],
      next_appointment_date: '2026-12-03',
    },
    {
      branch_id: 'br-b', branch_name: 'Beta',
      today_total: 1,
      counts: { checked_in: 1 },
      queue: { called: 1 },
      pending_total: 1,
      pending_windows: [{ days: 7, count: 0 }, { days: 30, count: 0 }, { days: 90, count: 1 }],
      next_appointment_date: '2027-01-12',
    },
  ],
  totals: {
    today_total: 3,
    counts: { scheduled: 1, confirmed: 1, checked_in: 1 },
    queue: { waiting: 1, called: 1 },
    pending_total: 4,
    pending_windows: [{ days: 7, count: 2 }, { days: 30, count: 3 }, { days: 90, count: 4 }],
  },
};

test('each branch keeps its own figures and its own queue', () => {
  const rows = overviewRows(OVERVIEW);
  assert.deepEqual(rows.map((r) => r.branchId), ['br-a', 'br-b']);
  assert.equal(rows[0].todayTotal, 2);
  assert.equal(rows[0].queueWaiting, 1);
  assert.equal(rows[0].queueCalled, 0);
  assert.equal(rows[1].todayTotal, 1);
  assert.equal(rows[1].queueWaiting, 0);
  assert.equal(rows[1].queueCalled, 1);
  assert.equal(rows[0].isActive, true);
  assert.equal(rows[1].isActive, false);
});

test('a missing field renders as zero, never as undefined', () => {
  const row = overviewRows({ branches: [{ branch_id: 'br-c' }] })[0];
  for (const [key, value] of Object.entries(row)) {
    assert.notEqual(value, undefined, `${key} is undefined`);
  }
  assert.equal(row.name, 'br-c');
  assert.equal(row.todayTotal, 0);
  assert.equal(row.pending7, 0);
  assert.equal(row.nextDate, '');
});

test('the three pending windows are read by their day counts', () => {
  const row = overviewRows(OVERVIEW)[0];
  assert.equal(row.pending7, 2);
  assert.equal(row.pending30, 3);
  assert.equal(row.pending90, 3);
  // A window the server did not send is zero, not a guess from another window.
  const partial = overviewRows({ branches: [{ pending_windows: [{ days: 30, count: 5 }] }] })[0];
  assert.equal(partial.pending7, 0);
  assert.equal(partial.pending30, 5);
});

test('the totals are the server’s sums, not a client re-calculation', () => {
  const totals = overviewTotals(OVERVIEW);
  assert.equal(totals.todayTotal, 3);
  assert.equal(totals.pendingTotal, 4);
  assert.equal(totals.queueWaiting, 1);
  assert.equal(totals.queueCalled, 1);
  assert.deepEqual([totals.pending7, totals.pending30, totals.pending90], [2, 3, 4]);
  // An empty payload is all zeroes — the table still renders.
  const empty = overviewTotals(null);
  assert.equal(empty.todayTotal, 0);
  assert.equal(empty.pending90, 0);
});

test('the overview is read-only only when the server says both things', () => {
  assert.equal(isReadOnly(OVERVIEW), true);
  assert.equal(isReadOnly({ read_only: true, actionable: true }), false);
  assert.equal(isReadOnly({ read_only: false, actionable: false }), false);
  assert.equal(isReadOnly(null), false);
});



// ---------------------------------------------------------------------------
// 3. The screen contracts — the server switches, the page only reports
// ---------------------------------------------------------------------------

test('the shell switches the branch through the server, and keeps the new token', () => {
  assert.match(SHELL, /apiFetch\(BRANCH_SWITCH_PATH/, 'the switch is not a server call');
  assert.match(SHELL, /method:\s*'POST'/, 'the switch is not a POST');
  assert.match(SHELL, /sessionStorage\.setItem\('amsdp_token'/,
    'the re-issued token is not stored');
  assert.match(SHELL, /setActiveBranch\(chosen\)/,
    'the active branch is not recorded after the server agreed to it');
});

test('the picker is offered only when there is more than one branch', () => {
  assert.match(SHELL, /state === 'multi'/);
  assert.match(SHELL, /state === 'single'/);
  assert.match(SHELL, /state === 'none'/);
  assert.match(SHELL, /branchNone/,
    'the no-assignment case is not told to the user');
  // The options come from the server's list, never from a free-text field.
  assert.doesNotMatch(SHELL, /<input[^>]*branch/i);
});

test('the default-branch fallback is for a doctor, never for an organization-wide role', () => {
  // A doctor with no branch on their staff record but an active assignment needs
  // a working session; an org_admin's default is the whole organization, and
  // narrowing it in the browser would change what their dashboard reports.
  assert.match(SHELL, /role !== 'doctor'\)\s*return;/);
  const effect = SHELL.slice(SHELL.indexOf('PERMITTED_BRANCHES_PATH'),
                             SHELL.indexOf('const switchBranch'));
  const guard = effect.indexOf("role !== 'doctor'");
  const call = effect.indexOf('switchToBranch(defaultBranchId(list)');
  assert.ok(guard !== -1 && call !== -1 && guard < call,
    'the default branch is taken before the role is checked');
});

test('the overview page only reads, and says so', () => {
  assert.match(PAGE, /BRANCH_OVERVIEW_PATH/);
  assert.match(PAGE, /isReadOnly\(payload\)/);
  assert.doesNotMatch(PAGE, /method:\s*'(POST|PUT|PATCH|DELETE)'/,
    'the read-only overview offers a write');
  assert.match(PAGE, /can\('appointment\.read'\)/,
    'the page does not state the capability the route enforces');
});

test('the permitted set is never filtered in the browser', () => {
  // Every branch the server sent is offered — no role test, no hidden branch.
  const options = branchOptions(PERMITTED);
  assert.deepEqual(options.map((o) => o.id), ['br-a', 'br-b']);
  assert.doesNotMatch(CONTEXT, /role\s*===/,
    'the client is deciding which branches to offer');
});

// ---------------------------------------------------------------------------
// 4. The backend contract this code relies on
// ---------------------------------------------------------------------------

test('the three paths exist with the verbs this code calls', () => {
  assert.match(IDENTITY, /@app\.post\("\/api\/v1\/staff\/session\/branch"/);
  assert.match(ORGANIZATION, /@app\.get\("\/api\/v1\/me\/branches"\)/);
  assert.match(WORKLIST, /@router\.get\("\/branches"\)/);
});

test('the permitted set is derived from doctor_branches on the server', () => {
  assert.match(SCOPE, /from \.models import Branch, DoctorBranch/);
  assert.match(SCOPE, /DoctorBranch\.status == "active"/);
  assert.match(SCOPE, /MULTI_BRANCH_ROLES = \("doctor",\)/);
  assert.match(ORGANIZATION, /permitted_branches\(/,
    'the branch list endpoint does not use the shared permitted set');
  assert.match(WORKLIST, /permitted_branches\(/,
    'the overview does not use the shared permitted set');
  assert.match(IDENTITY, /permitted_branches\(/,
    'the switch endpoint does not validate against the permitted set');
});

test('a switch is audited, and a refusal is a recording denial', () => {
  assert.match(IDENTITY, /BRANCH_SWITCH_ACTION = "session\.branch\.switched"/);
  assert.match(IDENTITY, /action=BRANCH_SWITCH_ACTION/);
  assert.match(IDENTITY, /before=\{"branch_id": previous\}/);
  // The refusal path is a 404 the service-wide denial audit already records.
  assert.match(IDENTITY, /raise HTTPException\(404, "not found"\)/);
});

test('the overview is read-only in the payload, not only on the screen', () => {
  assert.match(WORKLIST, /"read_only": True/);
  assert.match(WORKLIST, /"actionable": False/);
});

// ---------------------------------------------------------------------------
// 5. Every string this package added exists in both languages
// ---------------------------------------------------------------------------

const NEW_KEYS = [
  'branchOverview', 'branchOverviewHint', 'branchReadOnly', 'branchNone',
  'branchNoneHint', 'branchActive', 'branchSwitchFailed', 'branchNext',
];

test('the new keys resolve in Bangla and English', () => {
  for (const key of NEW_KEYS) {
    assert.ok(key in DICT.bn, `DICT.bn.${key} is missing`);
    assert.ok(key in DICT.en, `DICT.en.${key} is missing`);
    assert.notEqual(t(key), key, `${key} falls back to its own name`);
  }
});

test('every literal key the overview page asks for exists', () => {
  const missing = [];
  for (const match of PAGE.matchAll(/(?<![\w$.])t\(\s*'([A-Za-z0-9_$]+)'/g)) {
    if (!(match[1] in DICT.bn) || !(match[1] in DICT.en)) missing.push(match[1]);
  }
  assert.deepEqual(missing, [], `unknown keys: ${missing.join(', ')}`);
});

test('every literal key the shell asks for exists', () => {
  const missing = [];
  for (const match of SHELL.matchAll(/tIn\(\s*'[a-z]{2}'\s*,\s*'([A-Za-z0-9_$]+)'/g)) {
    if (!(match[1] in DICT.bn) || !(match[1] in DICT.en)) missing.push(match[1]);
  }
  assert.deepEqual(missing, [], `unknown keys: ${missing.join(', ')}`);
});

