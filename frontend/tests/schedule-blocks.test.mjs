/* MP-16 / W4.2 — the blocked-period screen, asserted without a browser.
 *
 * What this file proves:
 *   - a new block carries exactly the fields the service reads, and never a
 *     doctor/organization/branch: the service takes all three from the schedule,
 *     because a body that named a doctor could block somebody who never asked;
 *   - the bounds the service enforces (dates, 366 days, both-or-neither times,
 *     a reason of 3–200 characters) are mirrored, so the operator gets a sentence
 *     instead of a round trip — and the mirror is asserted against the backend
 *     source so the two cannot drift silently;
 *   - **overlap warns, never refuses**: the service accepts overlapping blocks
 *     (they are a union of unavailable hours), so refusing here would invent a
 *     rule the backend does not have;
 *   - there is **no edit path**: no PUT/PATCH in the page, and the screen says so,
 *     because MP-16's approved design is "cancel, never delete";
 *   - the branch's schedules come from its own session list, so a schedule id
 *     from another branch cannot be typed in;
 *   - the screen is gated on `schedule.manage` in the UI **and** the API is gated
 *     server-side — a disabled control is not authorization;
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
  MAX_BLOCK_DAYS, MAX_REASON_LENGTH, MIN_REASON_LENGTH, blocksPath, canCancel,
  cancelPath, dayCount, emptyDraft, isActive, isIsoDate, listQuery,
  overlappingBlocks, pendingBlock, pendingCancel, rangesOverlap, readBlock,
  readBlocks, schedulesFromSessions, windowKind, windowLabel,
} from '../lib/scheduling/blocks.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'schedule-blocks.js'), 'utf8');
const SHELL = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
const API = fs.readFileSync(
  path.join(REPO, 'backend', 'scheduling', 'blocks.py'), 'utf8');

/** One row as the API returns it (shape taken from `block_dict`). */
function serverBlock(overrides = {}) {
  return {
    id: 'b1', organization_id: 'o1', branch_id: 'br1', schedule_id: 's1',
    doctor_id: 'd1', doctor_name: 'Dr Rahman',
    start_date: '2026-12-01', end_date: '2026-12-01',
    start_time: '', end_time: '', whole_day: true,
    window_label: 'all day', reason: 'annual leave', status: 'active',
    created_by: 'u1', created_at: '2026-11-28 10:00:00',
    cancelled_by: '', cancelled_at: '', cancel_reason: '',
    ...overrides,
  };
}


// ---------------------------------------------------------------------------
// The POST body
// ---------------------------------------------------------------------------

test('a whole-day block sends dates and reason only — never a scope field', () => {
  const built = pendingBlock({
    startDate: '2026-12-01', endDate: '2026-12-01', startTime: '', endTime: '',
    reason: 'annual leave',
  });
  assert.equal(built.ok, true);
  assert.deepEqual(built.body, {
    start_date: '2026-12-01', end_date: '2026-12-01', reason: 'annual leave',
  });
  // The service takes doctor/branch/organization from the schedule row. A body
  // that carried them could block a doctor who is not on this schedule.
  for (const forbidden of ['doctor_id', 'organization_id', 'branch_id', 'status']) {
    assert.equal(forbidden in built.body, false, forbidden + ' must not travel');
  }
});

test('an omitted end date is the start date, and a window travels both times', () => {
  const one = pendingBlock({ startDate: '2026-12-01', reason: 'leave' });
  assert.equal(one.ok, true);
  assert.equal(one.body.end_date, '2026-12-01');
  assert.equal('start_time' in one.body, false);

  const windowed = pendingBlock({
    startDate: '2026-12-01', startTime: '09:00', endTime: '11:00', reason: 'surgery',
  });
  assert.deepEqual(windowed.body, {
    start_date: '2026-12-01', end_date: '2026-12-01',
    reason: 'surgery', start_time: '09:00', end_time: '11:00',
  });
});

test('the reason is mandatory and bounded, exactly as the service bounds it', () => {
  const base = { startDate: '2026-12-01' };
  assert.equal(pendingBlock({ ...base, reason: '' }).error, 'blkReasonRequired');
  assert.equal(pendingBlock({ ...base, reason: '   ' }).error, 'blkReasonRequired');
  assert.equal(pendingBlock({ ...base, reason: 'ab' }).error, 'blkReasonShort');
  assert.equal(pendingBlock({ ...base, reason: 'abc' }).ok, true);
  assert.equal(pendingBlock({ ...base, reason: 'x'.repeat(MAX_REASON_LENGTH) }).ok, true);
  assert.equal(pendingBlock({ ...base, reason: 'x'.repeat(MAX_REASON_LENGTH + 1) }).error,
    'blkReasonLong');
  // The trimmed value is what is stored, so "  ab  " is refused like "ab".
  assert.equal(pendingBlock({ ...base, reason: '  ab  ' }).error, 'blkReasonShort');
});

test('dates must exist, must not invert, and may not exceed one year', () => {
  const base = { reason: 'leave' };
  assert.equal(pendingBlock({ ...base, startDate: '' }).error, 'blkStartRequired');
  assert.equal(pendingBlock({ ...base, startDate: '2026-2-1' }).error, 'blkDateFormat');
  assert.equal(pendingBlock({ ...base, startDate: '2026-02-30' }).error, 'blkDateFormat');
  assert.equal(pendingBlock({ ...base, startDate: '2026-12-05', endDate: '2026-12-01' }).error,
    'blkEndBeforeStart');
  assert.equal(MAX_BLOCK_DAYS, 366);
  assert.equal(dayCount('2026-01-01', '2026-12-31'), 365);
  assert.equal(pendingBlock({ ...base, startDate: '2026-01-01', endDate: '2026-12-31' }).ok, true);
  assert.equal(pendingBlock({ ...base, startDate: '2026-01-01', endDate: '2027-01-02' }).error,
    'blkTooLong');
});

test('a half window is refused, not guessed', () => {
  const base = { startDate: '2026-12-01', reason: 'leave' };
  assert.equal(pendingBlock({ ...base, startTime: '09:00' }).error, 'blkHalfWindow');
  assert.equal(pendingBlock({ ...base, endTime: '11:00' }).error, 'blkHalfWindow');
  assert.equal(pendingBlock({ ...base, startTime: '9:00', endTime: '11:00' }).error,
    'blkTimeFormat');
  assert.equal(pendingBlock({ ...base, startTime: '11:00', endTime: '11:00' }).error,
    'blkWindowOrder');
  assert.equal(pendingBlock({ ...base, startTime: '12:00', endTime: '11:00' }).error,
    'blkWindowOrder');
});

test('the mirrored bounds are the backend’s own constants', () => {
  assert.match(API, new RegExp('MAX_BLOCK_DAYS = ' + MAX_BLOCK_DAYS));
  assert.match(API, new RegExp('MIN_REASON_LENGTH = ' + MIN_REASON_LENGTH));
  assert.match(API, new RegExp('MAX_REASON_LENGTH = ' + MAX_REASON_LENGTH));
  // Same route shape the screen builds.
  assert.match(API, /@router\.post\("\/api\/v1\/schedules\/\{schedule_id\}\/blocks"/);
  assert.match(API, /@router\.delete\("\/api\/v1\/schedules\/\{schedule_id\}\/blocks\/\{block_id\}"/);
  assert.equal(blocksPath('s 1'), '/api/v1/schedules/s%201/blocks');
});

// ---------------------------------------------------------------------------
// Overlap: a warning, never a refusal
// ---------------------------------------------------------------------------

test('overlap finds the blocks a candidate would double-cover', () => {
  const wholeDay = readBlocks([serverBlock()], 's1');
  // Same day, candidate also whole-day → overlap.
  assert.equal(overlappingBlocks(wholeDay, {
    startDate: '2026-12-01', endDate: '2026-12-01', reason: 'leave',
  }).length, 1);
  // Same day, candidate is a window and the existing block is whole-day → overlap.
  assert.equal(overlappingBlocks(wholeDay, {
    startDate: '2026-12-01', startTime: '09:00', endTime: '10:00', reason: 'x',
  }).length, 1);
  // Another day → no overlap.
  assert.equal(overlappingBlocks(wholeDay, {
    startDate: '2026-12-02', endDate: '2026-12-02', reason: 'leave',
  }).length, 0);
  // A multi-day candidate that spans the blocked day → overlap.
  assert.equal(overlappingBlocks(wholeDay, {
    startDate: '2026-11-30', endDate: '2026-12-03', reason: 'leave',
  }).length, 1);
});

test('two windows only overlap when the hours intersect', () => {
  const windowed = readBlocks([serverBlock({
    start_time: '09:00', end_time: '10:00', whole_day: false, window_label: '09:00–10:00',
  })], 's1');
  const at = (startTime, endTime) => overlappingBlocks(windowed, {
    startDate: '2026-12-01', startTime, endTime, reason: 'x',
  }).length;
  assert.equal(at('09:30', '09:45'), 1);   // inside
  assert.equal(at('08:00', '09:30'), 1);   // overlaps the start
  assert.equal(at('09:30', '11:00'), 1);   // overlaps the end
  assert.equal(at('10:00', '11:00'), 0);   // touches — the API treats this as free
  assert.equal(at('08:00', '09:00'), 0);   // touches
  assert.equal(at('07:00', '08:00'), 0);   // before
});

test('a cancelled block is history: it neither warns nor blocks', () => {
  const cancelled = readBlocks([serverBlock({ status: 'cancelled' })], 's1');
  assert.equal(isActive(cancelled[0]), false);
  assert.equal(canCancel(cancelled[0]), false);
  assert.equal(overlappingBlocks(cancelled, {
    startDate: '2026-12-01', reason: 'leave',
  }).length, 0);
});

test('an invalid draft produces no overlap noise', () => {
  const rows = readBlocks([serverBlock()], 's1');
  assert.deepEqual(overlappingBlocks(rows, { startDate: '', reason: 'x' }), []);
  assert.deepEqual(overlappingBlocks(rows, { startDate: '2026-12-05', endDate: '2026-12-01' }), []);
  assert.deepEqual(overlappingBlocks(null, { startDate: '2026-12-01' }), []);
});


// ---------------------------------------------------------------------------
// Reading the list
// ---------------------------------------------------------------------------

test('rows are normalised without inventing a field, and ordered by date', () => {
  const rows = readBlocks([
    serverBlock({ id: 'b3', start_date: '2026-12-05', end_date: '2026-12-05' }),
    serverBlock({
      id: 'b2', start_time: '09:00', end_time: '10:00',
      whole_day: false, window_label: '09:00–10:00',
    }),
    serverBlock({ id: 'b1' }),
  ], 's1');
  assert.deepEqual(rows.map((r) => r.id), ['b1', 'b2', 'b3']);
  assert.equal(rows[0].scheduleId, 's1');
  assert.equal(rows[0].windowLabel, 'all day');
  assert.equal(rows[1].windowLabel, '09:00–10:00');
  // An unknown status is treated as active, which is what the service stores.
  assert.equal(readBlock({ id: 'x' }).status, 'active');
  // A missing payload is an empty list, never a crash.
  assert.deepEqual(readBlocks(null), []);
  assert.deepEqual(readBlocks({}), []);
});

test('the window label degrades the way the backend degrades', () => {
  assert.equal(windowKind('', ''), 'whole_day');
  assert.equal(windowKind('09:00', ''), 'incomplete');
  assert.equal(windowKind('09:00', '9:30'), 'malformed');
  assert.equal(windowKind('11:00', '10:00'), 'malformed');
  assert.equal(windowLabel({ start_time: '09:00', end_time: '10:00' }), '09:00–10:00');
  assert.equal(windowLabel({ start_time: '9:00', end_time: '10:00' }), 'all day');
  assert.equal(windowLabel({}), 'all day');
});

test('the screen’s schedules come from the branch’s own session list', () => {
  const sessions = [
    { schedule_id: 's2', doctor_id: 'd2', doctor_name: 'Dr B' },
    { schedule_id: 's1', doctor_id: 'd1', doctor_name: 'Dr A' },
    { schedule_id: 's1', doctor_id: 'd1', doctor_name: 'Dr A' },
    { doctor_id: 'd3' },                          // a session without a schedule
  ];
  const list = schedulesFromSessions(sessions);
  assert.deepEqual(list.map((s) => s.scheduleId), ['s1', 's2']);
  assert.equal(list[0].sessionCount, 2);
  assert.equal(list[1].doctorName, 'Dr B');
  // A session that carries no doctor_name falls back to the doctor list.
  assert.equal(schedulesFromSessions([{ schedule_id: 's9', doctor_id: 'd9' }],
    [{ id: 'd9', name: 'Dr Z' }])[0].doctorName, 'Dr Z');
  assert.deepEqual(schedulesFromSessions(null), []);
});

test('the list query and the cancel path carry only what they are given', () => {
  assert.equal(listQuery({}), '');
  assert.equal(listQuery({ includeCancelled: true }), '?include_cancelled=true');
  assert.equal(listQuery({ dateFrom: '2026-12-01', dateTo: '2026-12-31' }),
    '?date_from=2026-12-01&date_to=2026-12-31');
  assert.equal(cancelPath('s1', 'b1'), '/api/v1/schedules/s1/blocks/b1');
  assert.equal(cancelPath('s1', 'b1', '  wrong dates '),
    '/api/v1/schedules/s1/blocks/b1?reason=wrong%20dates');
});

test('a cancellation reason is optional but bounded when given', () => {
  assert.deepEqual(pendingCancel(''), { ok: true, body: { reason: '' } });
  assert.deepEqual(pendingCancel('  '), { ok: true, body: { reason: '' } });
  assert.equal(pendingCancel('ab').error, 'blkReasonShort');
  assert.equal(pendingCancel('abc').ok, true);
  assert.equal(pendingCancel('x'.repeat(MAX_REASON_LENGTH + 1)).error, 'blkReasonLong');
});

test('the blank draft is a whole-day block for the day it is given', () => {
  assert.deepEqual(emptyDraft('2026-12-01'), {
    startDate: '2026-12-01', endDate: '2026-12-01',
    startTime: '', endTime: '', reason: '',
  });
});

test('date maths is inclusive and never trusts an unreadable value', () => {
  assert.equal(rangesOverlap('2026-12-01', '2026-12-01', '2026-12-01', '2026-12-05'), true);
  assert.equal(rangesOverlap('2026-12-01', '2026-12-02', '2026-12-03', '2026-12-04'), false);
  assert.equal(rangesOverlap('nonsense', '2026-12-02', '2026-12-01', '2026-12-04'), false);
  assert.equal(isIsoDate('2028-02-29'), true);   // a leap day exists
  assert.equal(isIsoDate('2026-02-29'), false);  // 2026 is not a leap year
  assert.equal(dayCount('2026-12-01', '2026-12-01'), 1);
  assert.equal(dayCount('2026-12-02', '2026-12-01'), null);
});


// ---------------------------------------------------------------------------
// The page contract
// ---------------------------------------------------------------------------

test('the screen talks to the tested endpoints and invents no edit path', () => {
  assert.match(PAGE, /blocksPath\(scheduleId\)/, 'create posts to the blocks route');
  assert.match(PAGE, /method: 'POST'/);
  assert.match(PAGE, /cancelPath\(scheduleId, cancelling\.block\.id/);
  assert.match(PAGE, /method: 'DELETE'/);
  // No update route exists on the service; a PUT/PATCH here would be a control
  // that answers 405.
  assert.equal(/method:\s*'(PUT|PATCH)'/.test(PAGE), false, 'no edit request');
  assert.match(PAGE, /data-testid="blk-no-edit"/);
});

test('create and cancel are gated on schedule.manage in the UI as well', () => {
  assert.match(PAGE, /can\('schedule\.manage'\)/);
  assert.match(PAGE, /mayManage && scheduleId/);
  assert.match(PAGE, /canCancel\(b\) && mayManage/);
  assert.match(PAGE, /data-testid="blk-read-only"/);
  // The API is the boundary, not the screen: two writes, two capability checks.
  const guarded = API.match(/require_permission\("schedule\.manage"\)/g) || [];
  assert.equal(guarded.length, 2);
  // WPA-1 F-2.3 (VS-01 criterion 1): the read now declares `schedule.read` — a
  // block carries its leave reason, so reading one is reading scheduling data.
  assert.match(API,
    /def list_blocks\([\s\S]*?Depends\(require_permission\("schedule\.read"\)\)/);
  // Tenant scope: the organization comes from the token on every lookup.
  assert.match(API, /Schedule\.organization_id == auth\.organization_id/);
  assert.match(API, /ScheduleBlock\.organization_id == auth\.organization_id/);
  assert.match(API, /branch_accessible\(auth, schedule\.branch_id\)/);
});

test('the page sends no scope field of its own', () => {
  // The body is built by pendingBlock, which never adds these; the page must not
  // add them either.
  assert.equal(/doctor_id:/.test(PAGE), false);
  assert.equal(/organization_id:/.test(PAGE), false);
  assert.equal(/branch_id:/.test(PAGE), false);
});

test('the screen is reachable from the staff navigation', () => {
  const nav = SHELL.slice(SHELL.indexOf('const NAV'));
  assert.match(nav, /href: '\/schedule-blocks'/);
  assert.match(nav, /key: 'blockedPeriods'/);
});

test('the page file closes like a component file', () => {
  // Regression guard for a real defect found on 2026-11-28: a mis-nested helper
  // left `return (` inside an arrow and the component unterminated, so the page
  // built but rendered nothing. A component page must have exactly one
  // component-level `return (` and must end with the component's closing brace.
  for (const file of ['schedule-blocks.js', 'queue-settings.js', 'doctor-mobile-policy.js']) {
    const source = fs.readFileSync(path.join(FE, 'pages', file), 'utf8');
    const tail = source.replace(/\s+$/, '').split('\n');
    assert.equal(tail[tail.length - 1], '}', file + ' must end with the component close');
    const returns = source.match(/\n {2}return \(/g) || [];
    assert.equal(returns.length, 1, file + ' has exactly one component-level return');
    // The JSX must be inside the shell, i.e. the closing tag comes after it.
    assert.ok(source.indexOf('</AppShell>') > source.indexOf('\n  return ('),
      file + ' closes its shell after the returned JSX');
  }
});

// ---------------------------------------------------------------------------
// i18n
// ---------------------------------------------------------------------------

test('every caption the screen uses exists in Bangla and English', () => {
  const keys = new Set([...PAGE.matchAll(/t\('([A-Za-z0-9_]+)'\)/g)].map((m) => m[1]));
  const libKeys = new Set(
    [...fs.readFileSync(path.join(FE, 'lib', 'scheduling', 'blocks.js'), 'utf8')
      .matchAll(/error: '([A-Za-z0-9_]+)'/g)].map((m) => m[1]));
  [...libKeys].forEach((key) => keys.add(key));
  assert.ok(keys.size >= 30, 'the screen and its rules use a full caption set');
  for (const key of keys) {
    assert.ok(DICT.bn[key], 'missing Bangla caption: ' + key);
    assert.ok(DICT.en[key], 'missing English caption: ' + key);
  }
  assert.ok(DICT.bn.blockedPeriods && DICT.en.blockedPeriods);
});

test('the Bangla and English dictionaries hold the same block keys', () => {
  const blockKeys = (dict) => Object.keys(dict).filter((k) => k.startsWith('blk'));
  assert.deepEqual(blockKeys(DICT.bn).sort(), blockKeys(DICT.en).sort());
  assert.ok(blockKeys(DICT.bn).length >= 35);
});

