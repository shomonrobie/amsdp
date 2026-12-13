/* AMSDP-SCHED-MULTI-DIM-01 / P1 — several time periods per configuration row.
 *
 * P1 is the "row editor shell": a configuration row declares *more than one*
 * window (a morning clinic and an evening clinic in the same chamber), and
 * publishing resolves the row into one request per (weekday × period).  The two
 * things worth asserting are therefore the arithmetic and the contract:
 *
 *   1. `periodsProblem` refuses the period lists the service would refuse — an
 *      inverted window, a real overlap — while accepting windows that merely
 *      touch, because the service's overlap rule is half-open;
 *   2. `rowSessions` / `builderSessions` produce exactly one body per
 *      (row, weekday, period), in a fixed order, so nobody can publish a window
 *      they did not ask for or quietly lose one they did;
 *   3. `rowsProblem` reports the first thing to fix, with a code the page turns
 *      into a bilingual string;
 *   4. the page sends **no** bulk write (owner decision D-2) — it posts the
 *      single-session endpoint once per session — and keeps the shapes the
 *      accessibility pass relies on (`<fieldset>/<legend>`, `role="status"`,
 *      `role="alert"`).
 *
 * What this file does not prove: that the service accepts or refuses any of it.
 * The service half is proved through the API in
 * `backend/tests/test_scheduling_front_desk.py` — a disposable SQLite file built
 * from the product's own metadata, so no protected database is touched — and the
 * arithmetic here is what feeds it.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import { hasPermission } from '../lib/auth.js';
import {
  periodsProblem, rowSessions, builderSessions, rowsProblem, normalisePeriods,
  BUILDER_ROW_LIMIT,
  previewGroups, previewPayload, plannedFingerprint, verdictsFor, mayPublish,
  newRun, markResult, retryIndices, runSummary, UNPREVIEWED_VERDICT,
  RETRYABLE_STATUSES,
} from '../lib/facility.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const PAGE = read('pages', 'scheduling.js');
const SHELL = read('components', 'AppShell.js');

const period = (start_time, end_time) => ({ start_time, end_time });

/* ------------------------------------------------------------------------- */
/* The period list a row holds                                               */
/* ------------------------------------------------------------------------- */

test('a half-typed period is never passed on as undefined', () => {
  assert.deepEqual(normalisePeriods([{ start_time: ' 09:00 ', end_time: '13:00' }]),
    [period('09:00', '13:00')]);
  assert.deepEqual(normalisePeriods(null), []);
  assert.deepEqual(normalisePeriods([{}]), [period('', '')]);
});

test('the four ways a period list can be wrong are named, not printed', () => {
  assert.equal(periodsProblem([]), 'empty');
  assert.equal(periodsProblem([period('', '13:00')]), 'incomplete');
  assert.equal(periodsProblem([period('09:00', '')]), 'incomplete');
  assert.equal(periodsProblem([period('13:00', '13:00')]), 'inverted');
  assert.equal(periodsProblem([period('13:00', '09:00')]), 'inverted');
  assert.equal(periodsProblem([period('09:00', '12:00'), period('11:00', '13:00')]), 'overlap');
});

test('touching periods are accepted, in any order', () => {
  assert.equal(periodsProblem([period('09:00', '12:00'), period('12:00', '15:00')]), '');
  assert.equal(periodsProblem([period('17:00', '21:00'), period('09:00', '13:00')]), '');
  assert.equal(periodsProblem([period('09:00', '13:00')]), '');
});

/* ------------------------------------------------------------------------- */
/* The request set a row resolves into                                       */
/* ------------------------------------------------------------------------- */

test('a row resolves to one session per weekday and period', () => {
  const sessions = rowSessions({
    days_of_week: [2, 0],
    periods: [period('17:00', '21:00'), period('09:00', '13:00')],
  });
  assert.equal(sessions.length, 4);
  assert.deepEqual(sessions.map((s) => s.day_of_week), [0, 0, 2, 2]);
  // Within a weekday the earlier window comes first, whatever order it was typed.
  assert.deepEqual(sessions.map((s) => s.start_time),
    ['09:00', '17:00', '09:00', '17:00']);
});

test('a row with no day or no period asks for nothing', () => {
  assert.deepEqual(rowSessions({ days_of_week: [], periods: [period('09:00', '13:00')] }), []);
  assert.deepEqual(rowSessions({ days_of_week: [0], periods: [] }), []);
  assert.deepEqual(rowSessions(null), []);
  assert.deepEqual(rowSessions({ days_of_week: [7, -1, 'x'], periods: [period('09:00', '13:00')] }), []);
});

test('the bodies carry the row they came from, and the API defaults', () => {
  const jobs = builderSessions([
    { doctor_id: 'doc-1', branch_id: 'br-1', days_of_week: [0],
      periods: [period('09:00', '13:00')], room_id: '',
      slot_duration_minutes: '', max_patients: '' },
    { doctor_id: 'doc-2', branch_id: 'br-1', days_of_week: [1],
      periods: [period('10:00', '12:00')], room_id: 'room-1',
      slot_duration_minutes: '20', max_patients: '6' },
  ]);
  assert.equal(jobs.length, 2);
  assert.deepEqual(jobs[0], {
    row_index: 0, doctor_id: 'doc-1', branch_id: 'br-1', day_of_week: 0,
    start_time: '09:00', end_time: '13:00', room_id: null,
    slot_duration_minutes: 15, max_patients: 1,
  });
  assert.equal(jobs[1].row_index, 1);
  assert.equal(jobs[1].room_id, 'room-1');
  assert.equal(jobs[1].slot_duration_minutes, 20);
  assert.equal(jobs[1].max_patients, 6);
});

/* ------------------------------------------------------------------------- */
/* The first thing that stops a publish                                      */
/* ------------------------------------------------------------------------- */

test('the matrix refuses an empty form, an oversized one and an incomplete row', () => {
  assert.deepEqual(rowsProblem([]), { row_index: -1, code: 'rowsRequired' });
  const many = Array.from({ length: BUILDER_ROW_LIMIT + 1 }, () => ({
    doctor_id: 'doc-1', days_of_week: [0], periods: [period('09:00', '13:00')],
  }));
  assert.deepEqual(rowsProblem(many), { row_index: -1, code: 'rowLimit' });
  assert.deepEqual(rowsProblem([{ days_of_week: [0], periods: [period('09:00', '13:00')] }]),
    { row_index: 0, code: 'rowDoctorRequired' });
  assert.deepEqual(rowsProblem([{ doctor_id: 'doc-1', periods: [period('09:00', '13:00')] }]),
    { row_index: 0, code: 'rowDaysRequired' });
});

test('a bad period list is reported against the row that holds it', () => {
  const good = { doctor_id: 'doc-1', days_of_week: [0], periods: [period('09:00', '13:00')] };
  const bad = { doctor_id: 'doc-1', days_of_week: [0], periods: [period('13:00', '09:00')] };
  assert.deepEqual(rowsProblem([good, bad]), { row_index: 1, code: 'periodInverted' });
  assert.deepEqual(rowsProblem([{ ...bad, periods: [] }]), { row_index: 0, code: 'periodEmpty' });
  assert.deepEqual(
    rowsProblem([{ ...bad, periods: [period('09:00', '12:00'), period('11:00', '13:00')] }]),
    { row_index: 0, code: 'periodOverlap' });
  assert.equal(rowsProblem([good]), null);
});

/* ------------------------------------------------------------------------- */
/* P2 — the preview batch, the per-row record and the retry set               */
/* ------------------------------------------------------------------------- */

const job = (over = {}) => ({
  row_index: 0, doctor_id: 'doc-1', branch_id: 'br-1', day_of_week: 0,
  start_time: '09:00', end_time: '13:00', room_id: null,
  slot_duration_minutes: 15, max_patients: 1, ...over,
});

test('the preview is one request per doctor, keeping each row global index', () => {
  const groups = previewGroups([
    job({ doctor_id: 'doc-1' }),
    job({ doctor_id: 'doc-2' }),
    job({ doctor_id: 'doc-1', day_of_week: 2 }),
  ]);
  assert.equal(groups.length, 2);
  assert.equal(groups[0].doctor_id, 'doc-1');
  // The index addresses the plan, not the doctor batch: the server restarts its
  // own per-row index at 0 for every request it answers.
  assert.deepEqual(groups[0].entries.map((e) => e.index), [0, 2]);
  assert.deepEqual(groups[1].entries.map((e) => e.index), [1]);
  assert.deepEqual(previewGroups(null), []);
});

test('the preview body carries the session fields and nothing else', () => {
  const body = previewPayload('doc-1', [job({ room_id: '' })]);
  assert.equal(body.doctor_id, 'doc-1');
  assert.deepEqual(body.sessions, [{
    day_of_week: 0, start_time: '09:00', end_time: '13:00', room_id: null,
    slot_duration_minutes: 15, max_patients: 1,
  }]);
  assert.equal('row_index' in body.sessions[0], false);
});

test('the fingerprint follows the plan, not the form', () => {
  const base = [job(), job({ day_of_week: 1 })];
  assert.equal(plannedFingerprint(base),
    plannedFingerprint(base.map((one) => ({ ...one }))));
  assert.notEqual(plannedFingerprint(base),
    plannedFingerprint([job(), job({ day_of_week: 2 })]));
  assert.notEqual(plannedFingerprint(base),
    plannedFingerprint([job({ room_id: 'room-1' }), base[1]]));
  assert.notEqual(plannedFingerprint(base),
    plannedFingerprint([job({ max_patients: 4 }), base[1]]));
  assert.notEqual(plannedFingerprint(base), plannedFingerprint([base[0]]));
});

test('a row the server did not answer for is never publishable', () => {
  const verdicts = verdictsFor({ verdicts: [{ verdict: 'ok', publishable: true }] },
    [{ index: 3, job: job() }, { index: 7, job: job() }]);
  assert.equal(verdicts[3].verdict, 'ok');
  assert.equal(verdicts[3].index, 3);
  assert.equal(verdicts[7].verdict, 'unpreviewed');
  assert.equal(verdicts[7].publishable, false);
  assert.equal(mayPublish(verdicts[7]), false);
  assert.equal(verdictsFor(null, [{ index: 1, job: job() }])[1].verdict, 'unpreviewed');
});

test('only the server own flag makes a row publishable', () => {
  assert.equal(mayPublish({ verdict: 'ok', publishable: true }), true);
  assert.equal(mayPublish({ verdict: 'covered_by_leave', publishable: true }), true);
  for (const verdict of [
    { verdict: 'ok' },                          // no flag at all
    { verdict: 'ok', publishable: 'true' },     // truthy, not true
    { verdict: 'ok', publishable: 1 },
    { verdict: 'something_new', publishable: false },
    UNPREVIEWED_VERDICT,
    null,
    undefined,
  ]) {
    assert.equal(mayPublish(verdict), false);
  }
});

test('a created row is final: it is never resubmitted or demoted', () => {
  const run = newRun([job(), job({ day_of_week: 1 }), job({ day_of_week: 2 })]);
  assert.deepEqual(run.rows.map((row) => row.status), ['pending', 'pending', 'pending']);
  let state = markResult(run, 0, 'created', 201, '');
  state = markResult(state, 1, 'refused', 409, 'this doctor already holds 10:00-11:00 on Tuesday');
  state = markResult(state, 2, 'skipped', 409, 'this session already exists');
  assert.equal(state.rows[0].status, 'created');
  assert.ok(state.rows[1].message.includes('already holds'));
  // Re-marking a created row — a retry that walked the whole list — changes
  // nothing at all, which is what stops a double submit.
  state = markResult(state, 0, 'refused', 409, 'should not happen');
  assert.equal(state.rows[0].status, 'created');
  assert.equal(state.rows[0].message, '');
  // Only the unresolved rows may be resubmitted.
  assert.deepEqual(retryIndices(state), [1, 2]);
  assert.deepEqual(RETRYABLE_STATUSES, ['refused', 'failed', 'skipped']);
  assert.deepEqual(retryIndices(null), []);
  assert.deepEqual(runSummary(state),
    { total: 3, pending: 0, created: 1, refused: 1, failed: 0, skipped: 1 });
  assert.deepEqual(runSummary(null),
    { total: 0, pending: 0, created: 0, refused: 0, failed: 0, skipped: 0 });
});

test('the page refuses a stale publish and a retry on a changed matrix', () => {
  // §8.4 guard 1 and §8.3 rule 3 are page behaviour, so they are asserted on the
  // page source: a preview fingerprint is compared before either act.
  assert.match(PAGE, /preview\.fingerprint !== plannedFingerprint\(planned\)/);
  assert.match(PAGE, /results\.fingerprint !== plannedFingerprint\(planned\)/);
  assert.match(PAGE, /retryIndices\(results\)/);
  assert.match(PAGE, /newRun\(planned, preview\.fingerprint\)/);
  // The publish button is disabled until the preview matches the plan.
  assert.match(PAGE, /disabled=\{saving \|\| !previewed\}/);
});


/* ------------------------------------------------------------------------- */
/* The page's contract — what it may send, and what it must keep             */
/* ------------------------------------------------------------------------- */

test('the page posts the single-session endpoint, never a bulk write', () => {
  // Owner decision D-2 rejected a bulk endpoint; the orchestration is the
  // page's, and every session keeps the endpoint's own guards and audit event.
  assert.doesNotMatch(PAGE, /apiFetch\(\s*'[^']*bulk/i,
    'a request to a bulk write path must not reappear');
  assert.match(PAGE, /\/api\/v1\/schedules\/' \+ schedule\.id \+ '\/sessions'/);
  assert.match(PAGE, /method: 'POST'/);
  // The request set comes from the tested helper, not from a second expansion.
  assert.match(PAGE, /builderSessions\(/);
  assert.match(PAGE, /rowsProblem\(/);
  assert.doesNotMatch(PAGE, /sessionBodies\(/, 'the single-window helper is not the matrix');
  // P2 adds exactly one other call, and it is a read: the preview is keyed on
  // the branch and never on a schedule the page would have to create first.
  assert.match(PAGE, /\/api\/v1\/branches\/' \+ branchId \+ '\/sessions\/preview'/);
  assert.match(PAGE, /previewPayload\(/);
  assert.doesNotMatch(PAGE, /preview[^\n]*slot_templates/,
    'the preview must not carry a container body');
});

test('both capabilities open the page, and only they do', () => {
  // D-1: the administrative roles through `schedule.manage`, the front desk
  // through the narrow `schedule.session.create`.  The menu entry follows the
  // same two, and neither is a boundary — the API checks again.
  assert.match(PAGE, /can\('schedule\.manage'\) \|\| can\('schedule\.session\.create'\)/);
  assert.match(SHELL, /href: '\/scheduling'/);
  assert.match(SHELL, /perms: \['schedule\.manage', 'schedule\.session\.create'\]/);
});

test('the weekday and period groups stay named for a screen reader', () => {
  const fieldsets = PAGE.match(/<fieldset\b/g) || [];
  const legends = PAGE.match(/<legend>/g) || [];
  assert.ok(fieldsets.length >= 2, 'weekdays and periods each need their own group');
  assert.equal(fieldsets.length, legends.length,
    'every <fieldset> needs a <legend>, or the group is unnamed');
  assert.match(PAGE, /role="status"/);
  assert.match(PAGE, /role="alert"/);
  assert.match(PAGE, /<th scope="col">/);
  assert.match(PAGE, /<caption>/);
});

test('every string the page asks for exists in Bangla and English', () => {
  const keys = new Set(
    [...PAGE.matchAll(/(?<![\w$.])t\(\s*'([A-Za-z0-9_$]+)'/g)].map((m) => m[1]));
  assert.ok(keys.size > 10, `only ${keys.size} keys found — the scan is not reading the page`);
  const missing = [...keys].filter((k) => !(k in DICT.bn) || !(k in DICT.en));
  assert.deepEqual(missing, [], `unknown keys: ${missing.join(', ')}`);
  // The runtime codes `rowsProblem` returns are strings the page translates too.
  for (const code of ['rowsRequired', 'rowLimit', 'rowDoctorRequired', 'rowDaysRequired',
    'periodEmpty', 'periodIncomplete', 'periodInverted', 'periodOverlap']) {
    assert.ok(DICT.bn[code] && DICT.en[code], `${code} has no string`);
  }
});

test('the receptionist holds session create and nothing wider', () => {
  // The client mirror is not the boundary, but it must not disagree with the
  // server matrix either (`permissions-mirror.test.mjs` enforces the parity).
  assert.equal(hasPermission({ role: 'receptionist' }, 'schedule.session.create'), true);
  assert.equal(hasPermission({ role: 'receptionist' }, 'schedule.manage'), false);
  // WPA-1 F-2.3 (VS-01 criterion 1, 2026-12-11): the front desk reads schedules —
  // booking resolves a schedule and its availability before it writes — and the
  // namespace wildcard is still refused, so the read brings no write with it.
  assert.equal(hasPermission({ role: 'receptionist' }, 'schedule.read'), true);
  assert.equal(hasPermission({ role: 'receptionist' }, 'schedule.approve'), false);
  assert.equal(hasPermission({ role: 'receptionist' }, 'schedule.*'), false);
  // A doctor still authors nothing: DR-WORK-04 is their route to ask.
  assert.equal(hasPermission({ role: 'doctor' }, 'schedule.session.create'), false);
  // The administrative roles reach the same route through `schedule.manage`.
  assert.equal(hasPermission({ role: 'branch_admin' }, 'schedule.manage'), true);
  assert.equal(hasPermission({ role: 'org_admin' }, 'schedule.manage'), true);
});


