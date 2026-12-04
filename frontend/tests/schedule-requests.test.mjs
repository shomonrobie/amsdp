/* DR-WORK-04 — the leave / schedule-change request screen, asserted without a browser.
 *
 * What this file proves:
 *   - a filed request carries exactly the fields the service reads, and never a
 *     doctor, branch, organization or status: all four come from the schedule the
 *     request is addressed to, because a body that named a doctor could file
 *     leave for a colleague;
 *   - the bounds the service enforces (dates, 366 days, both-or-neither times, a
 *     reason of 3–200 characters) are mirrored, and the mirror is asserted
 *     against the backend source so the two cannot drift;
 *   - an **approval cannot be sent without the affected count** — the count the
 *     service showed — and a rejection cannot be sent without a reason;
 *   - only a reviewer may decide and only the requester may withdraw, which is
 *     what the two routes enforce server-side;
 *   - the collision warning mirrors the server's 409 rule, including the
 *     "touching windows do not overlap" case;
 *   - the screen is gated on `schedule.request` and `schedule.approve` in the UI
 *     **and** the API is gated server-side — a disabled control is not
 *     authorization;
 *   - every caption exists in Bangla and English, and the two dictionaries hold
 *     the same keys.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import { can } from '../lib/auth.js';
import {
  MAX_REASON_LENGTH, MAX_REQUEST_DAYS, MIN_REASON_LENGTH, PENDING,
  QUEUE_PATH, REQUEST_CAPABILITY, REQUEST_TYPES, REVIEW_CAPABILITY, STATUSES,
  canDecide, canWithdraw, decisionPath, emptyDraft, impactHeadline, impactPath,
  isPending, overlappingPending, pendingDecision, pendingRequest, queueQuery,
  readRequest, readRequests, requestsPath, statusKey, typeKey, windowKind,
} from '../lib/scheduling/requests.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'schedule-requests.js'), 'utf8');
const SHELL = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
const API = fs.readFileSync(path.join(REPO, 'backend', 'scheduling', 'requests.py'), 'utf8');
const RULES = fs.readFileSync(
  path.join(REPO, 'backend', 'common', 'schedule_requests.py'), 'utf8');

/** One row as the API returns it (shape taken from `request_dict`). */
function serverRow(overrides = {}) {
  return {
    id: 'r1', organization_id: 'o1', branch_id: 'br1', schedule_id: 's1',
    doctor_id: 'd1', doctor_name: 'Dr Rahman', request_type: 'planned_leave',
    type_label: 'planned leave', start_date: '2026-12-10',
    end_date: '2026-12-12', start_time: '', end_time: '', whole_day: true,
    window_label: 'all day', reason: 'family wedding', status: 'pending',
    requested_by: 'u-doc', requested_at: '2026-12-04 10:00:00',
    decided_by: '', decided_at: '', decision_reason: '',
    applied_block_id: '', impact: {},
    ...overrides,
  };
}


// ---------------------------------------------------------------------------
// The POST body
// ---------------------------------------------------------------------------

test('a whole-day request sends the four fields and nothing else', () => {
  const built = pendingRequest({
    requestType: 'planned_leave', startDate: '2026-12-10',
    endDate: '2026-12-12', startTime: '', endTime: '', reason: 'family wedding',
  });
  assert.equal(built.ok, true);
  assert.deepEqual(built.body, {
    request_type: 'planned_leave', start_date: '2026-12-10',
    end_date: '2026-12-12', reason: 'family wedding',
  });
  for (const forbidden of ['doctor_id', 'organization_id', 'branch_id',
    'schedule_id', 'status', 'requested_by']) {
    assert.equal(forbidden in built.body, false, forbidden + ' must not travel');
  }
});

test('an omitted end date is the start date, and a window travels both times', () => {
  const one = pendingRequest({ requestType: 'sick_leave', startDate: '2026-12-10',
    reason: 'influenza' });
  assert.equal(one.ok, true);
  assert.equal(one.body.end_date, '2026-12-10');
  assert.equal('start_time' in one.body, false);

  const windowed = pendingRequest({ requestType: 'adjusted_hours',
    startDate: '2026-12-10', startTime: '09:00', endTime: '11:00',
    reason: 'theatre list' });
  assert.deepEqual(windowed.body, {
    request_type: 'adjusted_hours', start_date: '2026-12-10',
    end_date: '2026-12-10', reason: 'theatre list',
    start_time: '09:00', end_time: '11:00',
  });
});

test('the reason is mandatory and bounded, exactly as the service bounds it', () => {
  const base = { requestType: 'planned_leave', startDate: '2026-12-10' };
  assert.equal(pendingRequest({ ...base, reason: '' }).error, 'scrReasonRequired');
  assert.equal(pendingRequest({ ...base, reason: '   ' }).error, 'scrReasonRequired');
  assert.equal(pendingRequest({ ...base, reason: 'ab' }).error, 'scrReasonShort');
  assert.equal(pendingRequest({ ...base, reason: 'abc' }).ok, true);
  assert.equal(pendingRequest({ ...base, reason: 'x'.repeat(MAX_REASON_LENGTH) }).ok, true);
  assert.equal(pendingRequest({ ...base, reason: 'x'.repeat(MAX_REASON_LENGTH + 1) }).error,
    'scrReasonLong');
  assert.equal(pendingRequest({ ...base, reason: '  ab  ' }).error, 'scrReasonShort');
});

test('dates must exist, must not invert, and may not exceed one year', () => {
  const base = { requestType: 'planned_leave', reason: 'leave' };
  assert.equal(pendingRequest({ ...base, startDate: '' }).error, 'scrStartRequired');
  assert.equal(pendingRequest({ ...base, startDate: '2026-2-1' }).error, 'scrDateFormat');
  assert.equal(pendingRequest({ ...base, startDate: '2026-02-30' }).error, 'scrDateFormat');
  assert.equal(pendingRequest({ ...base, startDate: '2026-12-05',
    endDate: '2026-12-01' }).error, 'scrEndBeforeStart');
  assert.equal(MAX_REQUEST_DAYS, 366);
  assert.equal(pendingRequest({ ...base, startDate: '2026-01-01',
    endDate: '2026-12-31' }).ok, true);
  assert.equal(pendingRequest({ ...base, startDate: '2026-01-01',
    endDate: '2027-01-02' }).error, 'scrTooLong');
});

test('an unknown type and a half window are refused, not guessed', () => {
  assert.equal(pendingRequest({ requestType: 'holiday', startDate: '2026-12-10',
    reason: 'leave' }).error, 'scrTypeRequired');
  const base = { requestType: 'planned_leave', startDate: '2026-12-10', reason: 'leave' };
  assert.equal(pendingRequest({ ...base, startTime: '09:00' }).error, 'scrHalfWindow');
  assert.equal(pendingRequest({ ...base, endTime: '11:00' }).error, 'scrHalfWindow');
  assert.equal(pendingRequest({ ...base, startTime: '9:00', endTime: '11:00' }).error,
    'scrTimeFormat');
  assert.equal(pendingRequest({ ...base, startTime: '11:00', endTime: '11:00' }).error,
    'scrWindowOrder');
});

test('the mirrored bounds are the backend’s own constants and routes', () => {
  assert.match(RULES, new RegExp('MAX_REQUEST_DAYS = ' + MAX_REQUEST_DAYS));
  assert.match(RULES, new RegExp('MIN_REASON_LENGTH = ' + MIN_REASON_LENGTH));
  assert.match(RULES, new RegExp('MAX_REASON_LENGTH = ' + MAX_REASON_LENGTH));
  for (const type of REQUEST_TYPES) {
    assert.ok(RULES.includes('"' + type + '"'), type);
  }
  for (const status of STATUSES) {
    assert.ok(RULES.includes('"' + status + '"'), status);
  }
  assert.match(API, /@router\.post\("\/api\/v1\/schedules\/\{schedule_id\}\/requests"/);
  assert.match(API, /@router\.get\("\/api\/v1\/schedule-requests"\)/);
  assert.match(API, /\/impact"\)/);
  assert.match(API, /\/approve"\)/);
  assert.match(API, /\/reject"\)/);
  assert.match(API, /\/withdraw"\)/);
  assert.equal(requestsPath('s 1'), '/api/v1/schedules/s%201/requests');
  assert.equal(QUEUE_PATH, '/api/v1/schedule-requests');
  assert.equal(impactPath('r 1'), '/api/v1/schedule-requests/r%201/impact');
  assert.equal(decisionPath('r1', 'approve'), '/api/v1/schedule-requests/r1/approve');
  // An unknown action cannot build a route that does not exist.
  assert.equal(decisionPath('r1', 'delete'), '/api/v1/schedule-requests/r1/');
});


// ---------------------------------------------------------------------------
// Decisions: the count, the reason, and who may act
// ---------------------------------------------------------------------------

test('an approval carries the count the reviewer was shown', () => {
  const built = pendingDecision('approve', { acknowledgeImpact: 3, reason: 'fine' });
  assert.equal(built.ok, true);
  assert.deepEqual(built.body, { acknowledge_impact: 3, reason: 'fine' });
  // Zero is a real answer: a request that covers nothing is approveable.
  assert.deepEqual(pendingDecision('approve', { acknowledgeImpact: 0 }).body,
    { acknowledge_impact: 0, reason: '' });
  // A missing or nonsensical count is refused before the round trip.
  assert.equal(pendingDecision('approve', {}).error, 'scrImpactMissing');
  assert.equal(pendingDecision('approve', { acknowledgeImpact: null }).error,
    'scrImpactMissing');
  assert.equal(pendingDecision('approve', { acknowledgeImpact: -1 }).error,
    'scrImpactMissing');
  assert.equal(pendingDecision('approve', { acknowledgeImpact: 1.5 }).error,
    'scrImpactMissing');
});

test('a rejection states its reason; a withdrawal need not', () => {
  assert.equal(pendingDecision('reject', {}).error, 'scrDecisionReasonRequired');
  assert.equal(pendingDecision('reject', { reason: '  ' }).error,
    'scrDecisionReasonRequired');
  assert.equal(pendingDecision('reject', { reason: 'ab' }).error, 'scrReasonShort');
  assert.deepEqual(pendingDecision('reject', { reason: 'clinic is full' }).body,
    { reason: 'clinic is full' });
  assert.deepEqual(pendingDecision('withdraw', {}).body, { reason: '' });
  assert.equal(pendingDecision('withdraw', { reason: 'ab' }).error, 'scrReasonShort');
  assert.equal(pendingDecision('cancel', {}).error, 'scrActionUnknown');
});

test('only a reviewer decides, and only the requester withdraws', () => {
  const row = readRequest(serverRow());
  assert.equal(canDecide(row, true), true);
  assert.equal(canDecide(row, false), false);
  assert.equal(canWithdraw(row, 'u-doc', true), true);
  assert.equal(canWithdraw(row, 'u-other', true), false);
  assert.equal(canWithdraw(row, 'u-doc', false), false);
  // A decided request can be neither decided nor withdrawn again.
  const approved = readRequest(serverRow({ status: 'approved' }));
  assert.equal(isPending(approved), false);
  assert.equal(canDecide(approved, true), false);
  assert.equal(canWithdraw(approved, 'u-doc', true), false);
});

test('the capabilities are the ones the server gates the routes on', () => {
  assert.equal(REQUEST_CAPABILITY, 'schedule.request');
  assert.equal(REVIEW_CAPABILITY, 'schedule.approve');
  // The client mirror answers exactly what the matrix does.
  assert.equal(can('schedule.request', { role: 'doctor' }), true);
  assert.equal(can('schedule.approve', { role: 'doctor' }), false);
  for (const role of ['org_admin', 'branch_admin', 'super_admin']) {
    assert.equal(can('schedule.approve', { role }), true, role);
  }
  for (const role of ['receptionist', 'assistant']) {
    assert.equal(can('schedule.request', { role }), false, role);
  }
});


// ---------------------------------------------------------------------------
// The collision warning mirrors the server's 409
// ---------------------------------------------------------------------------

test('a pending request on the same days is warned about', () => {
  const rows = readRequests([serverRow()]);
  const warn = (draft) => overlappingPending(rows, draft).length;
  assert.equal(warn({ startDate: '2026-12-11', reason: 'x' }), 1);
  assert.equal(warn({ startDate: '2026-12-01', endDate: '2026-12-10', reason: 'x' }), 1);
  assert.equal(warn({ startDate: '2026-12-13', reason: 'x' }), 0);
});

test('two windows warn only where the hours intersect', () => {
  const rows = readRequests([serverRow({
    start_date: '2026-12-10', end_date: '2026-12-10',
    start_time: '09:00', end_time: '10:00', whole_day: false,
    window_label: '09:00–10:00',
  })]);
  const warn = (startTime, endTime) => overlappingPending(rows, {
    startDate: '2026-12-10', startTime, endTime, reason: 'x',
  }).length;
  assert.equal(warn('09:30', '09:45'), 1);
  assert.equal(warn('10:00', '11:00'), 0);   // touches — the service accepts it
  assert.equal(warn('08:00', '09:00'), 0);   // touches
  assert.equal(warn('07:00', '08:00'), 0);   // before
});

test('a decided request, a bad draft and an empty list warn about nothing', () => {
  assert.deepEqual(overlappingPending(readRequests([serverRow({ status: 'rejected' })]),
    { startDate: '2026-12-10', reason: 'x' }), []);
  assert.deepEqual(overlappingPending(readRequests([serverRow()]),
    { startDate: '', reason: 'x' }), []);
  assert.deepEqual(overlappingPending(null, { startDate: '2026-12-10' }), []);
});


// ---------------------------------------------------------------------------
// Reading the list and the impact preview
// ---------------------------------------------------------------------------

test('rows are normalised without inventing a field, and pending comes first', () => {
  const rows = readRequests([
    serverRow({ id: 'r3', status: 'approved', start_date: '2026-12-01',
      end_date: '2026-12-01' }),
    serverRow({ id: 'r2', status: 'pending', start_date: '2026-12-20',
      end_date: '2026-12-20' }),
    serverRow({ id: 'r1', status: 'pending', start_date: '2026-12-10',
      end_date: '2026-12-12' }),
  ]);
  assert.deepEqual(rows.map((r) => r.id), ['r1', 'r2', 'r3']);
  assert.equal(rows[0].windowLabel, 'all day');
  assert.equal(rows[0].doctorName, 'Dr Rahman');
  // A missing payload is an empty list, never a crash.
  assert.deepEqual(readRequests(null), []);
  assert.deepEqual(readRequests({}), []);
  // An unknown status reads as pending, which is what the service stores.
  assert.equal(readRequest({ id: 'x' }).status, 'pending');
});

test('the impact preview is reduced to what the dialog shows', () => {
  const headline = impactHeadline({
    impact: { count: 3, days: 2, by_status: { BOOKED: 2, CONFIRMED: 1 },
      truncated: true },
    appointments: [{ id: 'a1' }, { id: 'a2' }],
    enforceable: { enforceable: false, past_only: true },
  });
  assert.equal(headline.count, 3);
  assert.equal(headline.days, 2);
  assert.deepEqual(headline.byStatus, { BOOKED: 2, CONFIRMED: 1 });
  assert.equal(headline.pastOnly, true);
  assert.equal(headline.enforceable, false);
  assert.equal(headline.listed.length, 2);
  assert.equal(headline.truncated, true);
  // An empty payload is a zero, never a crash.
  assert.equal(impactHeadline(null).count, 0);
  assert.deepEqual(impactHeadline(undefined).byStatus, {});
});

test('the blank draft is a planned leave for the day it is given', () => {
  assert.deepEqual(emptyDraft('2026-12-10'), {
    requestType: 'planned_leave', startDate: '2026-12-10',
    endDate: '2026-12-10', startTime: '', endTime: '', reason: '',
  });
});

test('the queue query carries only the filters it is given', () => {
  assert.equal(queueQuery({}), '');
  assert.equal(queueQuery({ status: 'pending' }), '?status=pending');
  assert.equal(queueQuery({ status: 'pending', branchId: 'br1' }),
    '?status=pending&branch_id=br1');
  assert.equal(queueQuery({ requestType: 'sick_leave', dateFrom: '2026-12-01' }),
    '?request_type=sick_leave&date_from=2026-12-01');
});

test('the type and status labels are keys, never sentences', () => {
  assert.equal(typeKey('planned_leave'), 'scrTypePlannedLeave');
  assert.equal(typeKey('sick_leave'), 'scrTypeSickLeave');
  assert.equal(typeKey('adjusted_hours'), 'scrTypeAdjustedHours');
  assert.equal(typeKey('schedule_change'), 'scrTypeScheduleChange');
  assert.equal(typeKey('invented'), 'scrTypePlannedLeave');
  assert.equal(statusKey('pending'), 'scrStatusPending');
  assert.equal(statusKey('approved'), 'scrStatusApproved');
  assert.equal(statusKey('rejected'), 'scrStatusRejected');
  assert.equal(statusKey('withdrawn'), 'scrStatusWithdrawn');
  assert.equal(statusKey('invented'), 'scrStatusPending');
  assert.equal(windowKind('', ''), 'whole_day');
  assert.equal(windowKind('09:00', ''), 'incomplete');
});


// ---------------------------------------------------------------------------
// The page contract
// ---------------------------------------------------------------------------

test('the screen posts to the tested routes and offers no edit path', () => {
  assert.match(PAGE, /requestsPath\(scheduleId\)/);
  assert.match(PAGE, /method: 'POST'/);
  assert.match(PAGE, /decisionPath\(review\.id, action\)/);
  assert.match(PAGE, /decisionPath\(row\.id, 'withdraw'\)/);
  assert.match(PAGE, /impactPath\(row\.id\)/);
  // No update route exists on the service; a PUT/PATCH here would answer 405.
  assert.equal(/method:\s*'(PUT|PATCH|DELETE)'/.test(PAGE), false, 'no edit request');
  assert.match(PAGE, /data-testid="scr-no-edit"/);
});

test('the approval is gated on the count, and each control on its capability', () => {
  assert.match(PAGE, /can\(REQUEST_CAPABILITY\)/);
  assert.match(PAGE, /can\(REVIEW_CAPABILITY\)/);
  assert.match(PAGE, /data-testid="scr-read-only"/);
  assert.match(PAGE, /data-testid="scr-review-only"/);
  // The approve button is disabled until the impact has been read.
  assert.match(PAGE, /disabled=\{saving \|\| !impact\}/);
  assert.match(PAGE, /acknowledgeImpact: action === 'approve' && impact \? impact\.count : null/);
  // The API is the boundary, not the screen: four writes, four capability checks.
  const guarded = API.match(/require_permission\(/g) || [];
  assert.ok(guarded.length >= 4, String(guarded.length));
  assert.match(API, /REQUEST_CAPABILITY = "schedule\.request"/);
  assert.match(API, /REVIEW_CAPABILITY = "schedule\.approve"/);
  // Tenant scope: the organization comes from the token on every query.
  assert.match(API, /ScheduleChangeRequest\.organization_id == auth\.organization_id/);
  assert.match(API, /branch_accessible\(auth, row\.branch_id\)/);
});

test('the page sends no scope field of its own', () => {
  assert.equal(/doctor_id:/.test(PAGE), false);
  assert.equal(/organization_id:/.test(PAGE), false);
  assert.equal(/branch_id:/.test(PAGE), false);
  assert.equal(/acknowledge_impact:/.test(PAGE), false, 'the body is built by the rules');
});

test('the screen is reachable from the staff navigation', () => {
  const nav = SHELL.slice(SHELL.indexOf('const NAV'));
  assert.match(nav, /href: '\/schedule-requests'/);
  assert.match(nav, /key: 'scheduleRequests'/);
});

test('the page file closes like a component file', () => {
  const tail = PAGE.replace(/\s+$/, '').split('\n');
  assert.equal(tail[tail.length - 1], '}');
  const returns = PAGE.match(/\n {2}return \(/g) || [];
  assert.equal(returns.length, 1, 'exactly one component-level return');
  assert.ok(PAGE.indexOf('</AppShell>') > PAGE.indexOf('\n  return ('),
    'the shell closes after the returned JSX');
});


// ---------------------------------------------------------------------------
// i18n
// ---------------------------------------------------------------------------

test('every caption the screen uses exists in Bangla and English', () => {
  const keys = new Set([...PAGE.matchAll(/t\('([A-Za-z0-9_]+)'\)/g)].map((m) => m[1]));
  for (const key of keys) {
    assert.ok(DICT.bn[key], 'missing Bangla caption: ' + key);
    assert.ok(DICT.en[key], 'missing English caption: ' + key);
  }
  assert.ok(keys.size >= 25, String(keys.size));
  assert.ok(DICT.bn.scheduleRequests && DICT.en.scheduleRequests);
});

test('every refusal the rules produce has a caption in both languages', () => {
  const keys = new Set(
    [...fs.readFileSync(path.join(FE, 'lib', 'scheduling', 'requests.js'), 'utf8')
      .matchAll(/error: '([A-Za-z0-9_]+)'/g)].map((m) => m[1]));
  assert.ok(keys.size >= 10, String(keys.size));
  for (const key of keys) {
    assert.ok(DICT.bn[key], 'missing Bangla caption: ' + key);
    assert.ok(DICT.en[key], 'missing English caption: ' + key);
  }
});

test('the Bangla and English dictionaries hold the same request keys', () => {
  const requestKeys = (dict) => Object.keys(dict).filter((k) => k.startsWith('scr'));
  assert.deepEqual(requestKeys(DICT.bn).sort(), requestKeys(DICT.en).sort());
  assert.ok(requestKeys(DICT.bn).length >= 50, String(requestKeys(DICT.bn).length));
});
