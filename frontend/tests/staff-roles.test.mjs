/* VS-04 — the staff-roles screen and the effective-date helpers behind it.
 *
 * The backend proves the rules (`tests/test_staff_invitations_and_roles.py`).  This
 * file proves the browser cannot misstate them:
 *
 *   - a naive `datetime-local` value is converted **as Asia/Dhaka**, explicitly,
 *     and the screen always names the zone it means;
 *   - a scheduled change is shown as scheduled and is never reported as the
 *     person's current role — the browser does not promote rows by reading the
 *     clock, because the server does not either;
 *   - the role ladder offered is the server's ladder, parsed from Python;
 *   - a `409` is shown as "already has an active role", never as success;
 *   - every string exists in both locales, and the endpoints and payload fields
 *     named here exist in the backend.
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
  ASSIGNMENT_STATUS_KEYS, DHAKA_LABEL, OPERATIONAL_ROLES, ROLE_LEVEL,
  canCancelAssignment, canGrantRole, cancelPath, currentAssignment,
  dhakaLocalToIso, formatEffective, isoToDhakaLocal, nextChange, validateChange,
} from '../lib/staff-roles.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'staff-roles.js'), 'utf8');
const SERVER = fs.readFileSync(
  path.join(REPO, 'backend', 'identity', 'staff_admin.py'), 'utf8');
const PERMISSIONS = fs.readFileSync(
  path.join(REPO, 'backend', 'common', 'permissions.py'), 'utf8');

/* ------------------------------------------------------------------------- */
/* The mirrors                                                               */
/* ------------------------------------------------------------------------- */

test('the operational-role list is the server\u2019s list', () => {
  const match = /OPERATIONAL_ROLES = \(([^)]+)\)/.exec(SERVER);
  assert.ok(match, 'the server declares OPERATIONAL_ROLES');
  const serverRoles = match[1]
    .split(',').map((part) => part.trim().replace(/^"|"$/g, ''))
    .filter(Boolean);
  assert.deepEqual([...OPERATIONAL_ROLES], serverRoles);
});

test('the ladder mirrors ROLE_HIERARCHY in both directions', () => {
  const block = /ROLE_HIERARCHY: dict\[str, int\] = \{([\s\S]*?)\}/.exec(PERMISSIONS);
  assert.ok(block, 'ROLE_HIERARCHY is declared');
  const server = {};
  for (const [, role, level] of block[1].matchAll(/"(\w+)":\s*(\d+)/g)) {
    server[role] = Number(level);
  }
  assert.deepEqual({ ...ROLE_LEVEL }, server);
});

test('a role is never granted at or above the grantor\u2019s own level', () => {
  assert.equal(canGrantRole('org_admin', 'branch_admin'), true);
  assert.equal(canGrantRole('branch_admin', 'receptionist'), true);
  assert.equal(canGrantRole('branch_admin', 'branch_admin'), false);
  assert.equal(canGrantRole('receptionist', 'branch_admin'), false);
  assert.equal(canGrantRole('super_admin', 'org_admin'), true, 'the platform administrator may');
});

/* ------------------------------------------------------------------------- */
/* The instant is Dhaka, and it says so                                       */
/* ------------------------------------------------------------------------- */

test('a Dhaka wall time is converted to the right UTC instant', () => {
  assert.equal(dhakaLocalToIso('2026-12-14T09:00'), '2026-12-14T03:00:00.000Z');
  assert.equal(dhakaLocalToIso('2026-12-14T00:30'), '2026-12-13T18:30:00.000Z',
    'a change just after midnight Dhaka belongs to the previous UTC day');
});

test('the conversion round-trips and refuses rubbish', () => {
  const iso = dhakaLocalToIso('2026-12-14T09:15');
  assert.equal(isoToDhakaLocal(iso), '2026-12-14T09:15');
  assert.equal(dhakaLocalToIso('14/12/2026 09:00'), null);
  assert.equal(isoToDhakaLocal('not-a-date'), '');
});

test('a rendered instant names its zone', () => {
  const text = formatEffective('2026-12-14T03:00:00.000Z', 'en');
  assert.match(text, /Asia\/Dhaka/);
  assert.match(text, /14/);
  assert.match(text, /09:00/);
  assert.equal(DHAKA_LABEL, 'Asia/Dhaka');
});

/* ------------------------------------------------------------------------- */
/* Scheduled is not active                                                   */
/* ------------------------------------------------------------------------- */

const ASSIGNMENTS = [
  { id: 'a1', role: 'receptionist', status: 'ended', effective_from: '2026-01-01T00:00:00Z', effective_to: '2026-12-20T03:00:00Z' },
  { id: 'a2', role: 'assistant', status: 'active', effective_from: '2026-12-20T03:00:00Z', effective_to: null },
  { id: 'a3', role: 'branch_admin', status: 'scheduled', effective_from: '2027-01-01T03:00:00Z', effective_to: null },
];

test('the current role is the active row, not the next one', () => {
  assert.equal(currentAssignment(ASSIGNMENTS).id, 'a2');
  assert.equal(currentAssignment([{ id: 'x', status: 'scheduled' }]), null,
    'a scheduled row is never reported as current');
});

test('the next change is the earliest scheduled row', () => {
  const later = { id: 'a4', role: 'doctor', status: 'scheduled', effective_from: '2027-06-01T03:00:00Z' };
  assert.equal(nextChange([...ASSIGNMENTS, later]).id, 'a3');
  assert.equal(nextChange([ASSIGNMENTS[1]]), null);
});

test('every assignment state has a translation in both locales', () => {
  for (const key of Object.values(ASSIGNMENT_STATUS_KEYS)) {
    assert.ok(DICT.bn[key], `bn is missing ${key}`);
    assert.ok(DICT.en[key], `en is missing ${key}`);
  }
});

test('a change the server would refuse is refused here first', () => {
  assert.deepEqual(validateChange({ role: '', grantorRole: 'org_admin' })
    .map((p) => p.key), ['roleRequired']);
  assert.deepEqual(validateChange({ role: 'nope', grantorRole: 'org_admin' })
    .map((p) => p.key), ['roleUnknown']);
  assert.deepEqual(validateChange({ role: 'org_admin', grantorRole: 'org_admin' })
    .map((p) => p.key), ['roleTooHigh']);
  assert.equal(validateChange({ role: 'assistant', grantorRole: 'org_admin' }).length, 0);
});

/* ------------------------------------------------------------------------- */
/* What the page does                                                        */
/* ------------------------------------------------------------------------- */

test('the page converts the instant explicitly and names the zone', () => {
  assert.match(PAGE, /dhakaLocalToIso\(form\.effective\)/,
    'a naive picker value must not be sent as if it were UTC');
  assert.match(PAGE, /t\('roleEffectiveHint'\)/);
  assert.match(PAGE, /type="datetime-local"/);
  assert.match(PAGE, /formatEffective\(/);
});

test('the page separates scheduled from current and never fabricates success', () => {
  assert.match(PAGE, /currentAssignment\(assignments\)/);
  assert.match(PAGE, /nextChange\(assignments\)/);
  assert.match(PAGE, /t\('roleScheduled'\)/);
  assert.match(PAGE, /err\.status === 409 \? t\('roleConflict'\)/,
    'a conflict must be reported as a conflict');
  assert.match(PAGE, /setDone\(t\('roleScheduledDone'\)\)/,
    'the success message is set only after the request resolves');
});

test('the form is offered only to a caller who may manage staff', () => {
  assert.match(PAGE, /const mayManage = can\('staff\.manage', user\)/);
  assert.match(PAGE, /\{mayManage && \(/);
  assert.match(PAGE, /can\('staff\.read', user\)/);
});

test('the endpoint and payload the page uses are the server\u2019s', () => {
  assert.match(SERVER, /@router\.post\("\/api\/v1\/staff\/users\/\{user_id\}\/role-assignments"/);
  assert.match(SERVER, /@router\.get\("\/api\/v1\/staff\/users\/\{user_id\}\/role-assignments"/);
  assert.match(PAGE, /\/api\/v1\/staff\/users\/\$\{selected\}\/role-assignments/);
  for (const field of ['role', 'effective_from', 'reason']) {
    assert.ok(new RegExp(`\\b${field}\\b`).test(SERVER), `${field} must exist on the server`);
    assert.match(PAGE, new RegExp(field));
  }
});

test('every string the page asks for exists in both locales', () => {
  const keys = new Set();
  for (const match of PAGE.matchAll(/\bt\(\s*'([^']+)'\s*\)/g)) keys.add(match[1]);
  for (const value of Object.values(ASSIGNMENT_STATUS_KEYS)) keys.add(value);
  for (const key of Object.values(ROLE_LEVEL)) keys.add(String(key));
  assert.ok(keys.size > 8);
  for (const key of keys) {
    if (/^\d+$/.test(key)) continue;
    assert.ok(DICT.bn[key], `bn is missing ${key}`);
    assert.ok(DICT.en[key], `en is missing ${key}`);
  }
});

/* ------------------------------------------------------------------------- */
/* Cancelling a scheduled change (VS-04-FU-01)                               */
/* ------------------------------------------------------------------------- */

test('only a scheduled assignment may be cancelled', () => {
  assert.equal(canCancelAssignment({ id: 'a3', status: 'scheduled' }), true);
  assert.equal(canCancelAssignment({ id: 'a2', status: 'active' }), false,
    'an active role is ended by a scheduled successor, never cancelled early');
  assert.equal(canCancelAssignment({ id: 'a1', status: 'ended' }), false);
  assert.equal(canCancelAssignment({ id: 'a5', status: 'cancelled' }), false);
  assert.equal(canCancelAssignment(null), false);
});

test('the cancel path is the server route', () => {
  assert.equal(cancelPath('u1', 'a3'),
    '/api/v1/staff/users/u1/role-assignments/a3/cancel');
  assert.match(SERVER,
    /"\/api\/v1\/staff\/users\/\{user_id\}\/role-assignments\/\{assignment_id\}\/cancel"/);
});

test('the page offers the cancel control on a scheduled row only', () => {
  assert.match(PAGE, /canCancelAssignment\(row\)/);
  assert.match(PAGE, /\{mayManage && canCancelAssignment\(row\) \? \(/,
    'the control is rendered only for a caller who may manage staff, and only on a scheduled row');
  assert.match(PAGE, /cancelPath\(selected, assignmentId\)/);
  assert.match(PAGE, /method: 'POST'/);
  assert.match(PAGE, /setDone\(t\('roleCancelledDone'\)\)/,
    'success is claimed only after the request resolves');
  assert.match(PAGE, /err\.status === 409 \? t\('roleCancelConflict'\)/,
    'a row that is no longer scheduled is reported as a conflict');
});

test('the cancel strings exist in both locales', () => {
  for (const key of ['roleAssignmentsTitle', 'roleCancel', 'roleCancelledDone',
    'roleCancelConflict']) {
    assert.ok(DICT.bn[key], `bn is missing ${key}`);
    assert.ok(DICT.en[key], `en is missing ${key}`);
  }
});
