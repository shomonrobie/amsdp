/* O-DRW03-2 — the dashboard's active scope, without a browser.
 *
 * Product Owner decision, 2026-12-04: an organization-wide role (`org_admin`) must
 * open on an **organization-wide overview across all branches of its own
 * organization**, with a branch selector for branch-specific views and the active
 * scope stated on screen. The defect this fixes was measured live on 2026-12-03:
 * the `org_admin`'s tiles read **0** while the organization held **30**
 * appointments that day, because the page seeded its branch from the header
 * context and sent it, and the server honestly answered for that one branch.
 *
 * Two rules matter and both are asserted here rather than in a rendered page (this
 * repository ships no DOM renderer — see `dashboard-tiles.test.mjs`):
 *
 *  * **what the screen asks for** — `defaultBranchScope`: the organization for an
 *    organization-wide role, and exactly the branch a branch-scoped role already
 *    had, so the doctor's branch picker and the branch-admin restrictions are
 *    unchanged;
 *  * **what the screen says it is showing** — `scopeSummary`: taken from the
 *    server's own `scoped_branch_id`, so a stale client value can never mislabel a
 *    response.
 *
 * Neither is an authorization boundary: the server derives the tenant, the branch
 * and the doctor scope from the token, and answers a foreign branch with the
 * non-disclosing 404 (`backend/tests/test_dashboard_org_scope.py` proves that
 * against a real request chain).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { tIn } from '../lib/i18n.js';
import {
  defaultBranchScope, scopeOptions, scopeSummary,
} from '../lib/dashboard.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const PAGE = fs.readFileSync(path.join(FE, 'pages', 'dashboard.js'), 'utf8');
const POLICY = fs.readFileSync(path.join(FE, 'lib', 'dashboard.js'), 'utf8');

const ROSTER = [
  { id: 'br-hq', name: 'Head Office' },
  { id: 'br-uttara', name: 'Uttara Branch' },
];

// ---------------------------------------------------------------------------
// What the screen asks for
// ---------------------------------------------------------------------------

test('an organization administrator opens on the whole organization', () => {
  const admin = { role: 'org_admin', branch_id: 'br-hq' };
  assert.equal(defaultBranchScope(admin, 'br-hq'), '',
    'the header branch must not seed an org-wide role\'s scope (the 0-vs-30 defect)');
  assert.equal(defaultBranchScope(admin, ''), '');
});

test('the platform administrator opens on the organization too', () => {
  assert.equal(defaultBranchScope({ role: 'super_admin' }, 'br-hq'), '');
});

test('a branch-scoped user keeps exactly the branch the session holds', () => {
  const receptionist = { role: 'receptionist', branch_id: 'br-uttara' };
  assert.equal(defaultBranchScope(receptionist, 'br-uttara'), 'br-uttara');
  assert.equal(defaultBranchScope({ role: 'doctor', branch_id: 'br-hq' }, 'br-hq'), 'br-hq');
  assert.equal(defaultBranchScope({ role: 'branch_admin', branch_id: 'br-hq' }, 'br-hq'), 'br-hq');
});

test('a branch-scoped user with nothing saved falls back to the token branch', () => {
  assert.equal(defaultBranchScope({ role: 'doctor', branch_id: 'br-uttara' }, ''), 'br-uttara');
});

test('missing session data is an empty scope, never a crash', () => {
  assert.equal(defaultBranchScope({}, ''), '');
  assert.equal(defaultBranchScope(null, null), '');
  assert.equal(defaultBranchScope(undefined, undefined), '');
});

// ---------------------------------------------------------------------------
// What the selector offers
// ---------------------------------------------------------------------------

test('the organization-wide option is offered first to an org-wide role', () => {
  const options = scopeOptions(ROSTER, { role: 'org_admin' });
  assert.equal(options.length, 3);
  assert.equal(options[0].id, '');
  assert.equal(options[0].organization, true);
  assert.deepEqual(options.slice(1).map((o) => o.id), ['br-hq', 'br-uttara']);
});

test('a branch-scoped user is never offered an "all branches" choice', () => {
  const options = scopeOptions([{ id: 'br-hq', name: 'Head Office' }],
    { role: 'receptionist', branch_id: 'br-hq' });
  assert.equal(options.length, 1);
  assert.ok(!options.some((o) => o.id === ''),
    'a blank option would be silently narrowed back to their own branch by the server');
});

test('a malformed roster is an empty option list, not a crash', () => {
  assert.deepEqual(scopeOptions(null, { role: 'org_admin' }), [
    { id: '', name: '', organization: true },
  ]);
  assert.deepEqual(scopeOptions([null, { id: '' }], { role: 'receptionist' }), []);
});

// ---------------------------------------------------------------------------
// What the screen says it is showing
// ---------------------------------------------------------------------------

test('an organization-wide answer is labelled organization-wide', () => {
  const scope = scopeSummary({
    user: { role: 'org_admin' }, branchId: '', branches: ROSTER,
    payload: { scope: 'organization', scoped_branch_id: '' },
  });
  assert.equal(scope.kind, 'organization');
  assert.equal(scope.labelKey, 'scopeOrganization');
});

test('a branch answer is labelled with the branch name from the roster', () => {
  const scope = scopeSummary({
    user: { role: 'org_admin' }, branchId: 'br-uttara', branches: ROSTER,
    payload: { scope: 'branch', scoped_branch_id: 'br-uttara' },
  });
  assert.equal(scope.kind, 'branch');
  assert.equal(scope.name, 'Uttara Branch');
});

test("the server's answer wins over a stale client branch", () => {
  /* The page may still hold a branch the user has just changed, while the counts
   * came back for something else. The label must describe the response. */
  const scope = scopeSummary({
    user: { role: 'org_admin' }, branchId: 'br-hq', branches: ROSTER,
    payload: { scope: 'organization', scoped_branch_id: '' },
  });
  assert.equal(scope.kind, 'organization',
    'a branch was requested and the organization was answered — say the organization');
});

test('an unnamed branch id falls back to the id rather than an empty label', () => {
  const scope = scopeSummary({
    user: { role: 'org_admin' }, branchId: 'br-new', branches: [],
    payload: { scope: 'branch', scoped_branch_id: 'br-new' },
  });
  assert.equal(scope.name, 'br-new');
});

test('a branch-scoped user with no branch is told so, not shown "all branches"', () => {
  const scope = scopeSummary({
    user: { role: 'doctor' }, branchId: '', branches: ROSTER,
    payload: { scope: 'branch', scoped_branch_id: '' },
  });
  assert.equal(scope.kind, 'none');
  assert.equal(scope.labelKey, 'branchNone');
});

test('a payload without a scope falls back to the requested branch', () => {
  const scope = scopeSummary({
    user: { role: 'receptionist' }, branchId: 'br-hq', branches: ROSTER,
    payload: {},
  });
  assert.equal(scope.kind, 'branch');
  assert.equal(scope.name, 'Head Office');
});

test('no payload at all is still an answer, never an exception', () => {
  assert.equal(scopeSummary().kind, 'none');
  assert.equal(scopeSummary({ user: { role: 'org_admin' }, payload: null }).kind,
    'organization');
});

// ---------------------------------------------------------------------------
// The page contract
// ---------------------------------------------------------------------------

test('the page seeds its scope from the shared rule, not from the header branch', () => {
  assert.match(PAGE, /useState\(\(\) => defaultBranchScope\(user, activeBranch\)\)/,
    "O-DRW03-2: `useState(activeBranch || '')` is the defect this package fixes");
  assert.ok(!/useState\(activeBranch \|\| ''\)/.test(PAGE));
});

test('the selector lists the options the shared rule allows', () => {
  assert.match(PAGE, /scopeOptions\(branches, user\)\.map/);
  assert.match(PAGE, /b\.organization \? t\('allBranches'\) : b\.name/);
});

test('the active scope is stated on screen, from the server response', () => {
  assert.match(PAGE, /data-testid="dashboard-scope"/);
  assert.match(PAGE, /scopeSummary\(\{ user, branchId, branches, payload: today \}\)/,
    'the label must be derived from the response, not from the request');
  assert.match(PAGE, /t\('scopeLabel'\)/);
});

test('every label the scope line asks for exists in both languages', () => {
  for (const key of ['scopeLabel', 'scopeOrganization', 'branches', 'allBranches', 'branchNone']) {
    assert.notEqual(tIn('bn', key), key, 'missing bn translation: ' + key);
    assert.notEqual(tIn('en', key), key, 'missing en translation: ' + key);
  }
});

test('the policy module states that the scope rules are not a boundary', () => {
  assert.match(POLICY, /None of it is an authorization boundary/i);
  assert.match(POLICY, /non-disclosing 404/i);
});
