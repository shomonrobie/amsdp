/* DR-SCOPE-01 — the doctor role's scope, asserted on the interface side.
 *
 * The live review found a doctor who could see other doctors' branches, was
 * offered a branch-creation form, opened the Patients table with no paging, saw
 * an empty queue with no explanation and no audio control.  Each of those is a
 * *decision*, and each decision lives in a `lib/` module this file can execute —
 * the pages themselves are JSX, and this project deliberately ships no DOM
 * renderer, so the page-level contracts are pinned by reading the source.
 *
 * None of this is an authorization boundary.  The server enforces the scopes
 * (`backend/tests/test_doctor_scope_isolation.py` proves that); these tests prove
 * the interface no longer *offers* what the server would refuse, and no longer
 * hides what it should offer.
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
  confinedDoctorIds, defaultQueueDoctor, ownDoctorId, queueDoctorOptions,
  queueEmptyHintKey, resolveQueueDay,
} from '../lib/queue/queue-defaults.js';
import {
  PATIENT_PAGE_SIZES, PATIENT_SORT_FIELDS, ariaSort, pageWindow, patientQuery,
  stepPage, toggleSort,
} from '../lib/patients/table.js';
import { ACTIVATION } from '../lib/announcements/controller.js';
import { activationControl } from '../lib/announcements/activation-control.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...parts) => fs.readFileSync(path.join(FE, ...parts), 'utf8');

const QUEUE_PAGE = read('pages', 'queue.js');
const PATIENTS_PAGE = read('pages', 'patients.js');
const BRANCHES_PAGE = read('pages', 'branches.js');
const DASHBOARD_PAGE = read('pages', 'dashboard.js');
const SHELL = read('components', 'AppShell.js');
const AUDIO_PANEL = read('components', 'queue', 'QueueAnnouncements.js');

const DOCTOR = Object.freeze({
  role: 'doctor', doctor_id: 'demo-dr-004', doctor_ids: ['demo-dr-004'],
  branch_id: 'demo-br-002', organization_id: 'demo-org-001',
});
const RECEPTIONIST = Object.freeze({
  role: 'receptionist', branch_id: 'demo-br-002', doctor_ids: [],
});
const ORPHAN_DOCTOR = Object.freeze({ role: 'doctor', doctor_id: null, doctor_ids: [] });

// ---------------------------------------------------------------------------
// 1. The queue opens on the caller's own board, on the facility's day
// ---------------------------------------------------------------------------

test("a doctor's queue page opens on their own doctor record", () => {
  assert.equal(ownDoctorId(DOCTOR), 'demo-dr-004');
  assert.equal(defaultQueueDoctor(DOCTOR), 'demo-dr-004');
  assert.match(QUEUE_PAGE, /useState\(\(\) => defaultQueueDoctor\(getUser\(\)\)\)/,
    'the page must default the doctor selector instead of starting empty');
});

test('a doctor with no assignment gets no default and no fallback to everyone', () => {
  assert.deepEqual(confinedDoctorIds(ORPHAN_DOCTOR), []);
  assert.equal(defaultQueueDoctor(ORPHAN_DOCTOR), '');
  assert.equal(queueEmptyHintKey({ doctorId: '', canLoad: false }), 'queueNoDoctorAccess');
});

test('an unconfined role is not restricted, and keeps the full picker', () => {
  assert.equal(confinedDoctorIds(RECEPTIONIST), null);
  const rows = [{ id: 'a' }, { id: 'b' }];
  assert.deepEqual(queueDoctorOptions(rows, RECEPTIONIST), rows);
});

test('the picker offers a doctor only the doctors they may read', () => {
  const rows = [{ id: 'demo-dr-004', name: 'Anwar' }, { id: 'demo-dr-002', name: 'Mizanur' }];
  assert.deepEqual(queueDoctorOptions(rows, DOCTOR).map((d) => d.id), ['demo-dr-004']);
  assert.match(QUEUE_PAGE, /setDoctors\(queueDoctorOptions\(/, 'the page must filter with the helper');
});

test("the day is the facility's, not the browser's UTC date", () => {
  // 02:00 in Dhaka is still "yesterday" in UTC; the board must show the clinic day.
  assert.equal(resolveQueueDay({ chosen: '', facilityToday: '2026-12-03', today: '2026-12-02' }), '2026-12-03');
  // A day the operator picked always wins.
  assert.equal(resolveQueueDay({ chosen: '2026-11-30', facilityToday: '2026-12-03', today: '2026-12-02' }), '2026-11-30');
  // Last resort only.
  assert.equal(resolveQueueDay({ chosen: '', facilityToday: '', today: '2026-12-02' }), '2026-12-02');
  assert.match(QUEUE_PAGE, /resolveQueueDay\(/, 'the page must resolve the day through the helper');
});

test('an empty board says which of the three facts it is', () => {
  assert.equal(queueEmptyHintKey({ doctorId: '', canLoad: true }), 'queuePickDoctor');
  assert.equal(queueEmptyHintKey({ doctorId: 'demo-dr-004', canLoad: true }), 'queueEmptyToday');
  assert.equal(queueEmptyHintKey({ loading: true, doctorId: 'demo-dr-004' }), 'loading');
  assert.match(QUEUE_PAGE, /queueEmptyHintKey\(\{ doctorId: docId/);

// ---------------------------------------------------------------------------
// 2. The audio control: always present, honest about its state
// ---------------------------------------------------------------------------

const READY = {
  enabled: true, supported: true, capability: 'ready',
  activation: ACTIVATION.UNKNOWN, transport: 'prerecorded',
};

test('the requested Bangla label exists in both languages', () => {
  assert.equal(DICT.bn.enableAudio, 'অডিও চালু করুন');
  assert.equal(t('enableAudio'), 'অডিও চালু করুন');
  assert.ok(DICT.en.enableAudio, 'the English control label exists too');
  assert.ok(DICT.en.audioEnabledLabel && DICT.bn.audioEnabledLabel,
    'the enabled state has a label of its own');
});

test('the control is offered whenever the caller may announce', () => {
  const control = activationControl(READY, true);
  assert.equal(control.visible, true);
  assert.equal(control.mode, 'action');
  assert.equal(control.actionable, true);
  assert.equal(control.labelKey, 'enableAudio');
});

test('a browser that cannot speak still shows the control, disabled, with a reason', () => {
  const control = activationControl({ ...READY, supported: false, capability: 'unsupported' }, true);
  assert.equal(control.visible, true);
  assert.equal(control.disabled, true);
  assert.equal(control.actionable, false);
  assert.equal(control.hintKey, 'announceAudioUnsupportedHint');
});

test('a pending voice list is still pressable — the press is the user gesture', () => {
  const control = activationControl({ ...READY, supported: false, capability: 'pending_voices' }, true);
  assert.equal(control.actionable, true, 'the control must not vanish while voices load');
});

test('once unlocked the control reports the enabled state instead of disappearing', () => {
  const control = activationControl({ ...READY, activation: ACTIVATION.GRANTED }, true);
  assert.equal(control.visible, true);
  assert.equal(control.mode, 'on');
  assert.equal(control.disabled, true);
  assert.equal(control.labelKey, 'audioEnabledLabel');
});

test('a blocked browser offers a retry', () => {
  const control = activationControl({ ...READY, activation: ACTIVATION.BLOCKED }, true);
  assert.equal(control.actionable, true);
  assert.equal(control.mode, 'blocked');
});

test('announcements switched off by configuration say so', () => {
  const control = activationControl({ ...READY, enabled: false }, true);
  assert.equal(control.mode, 'off');
  assert.equal(control.hintKey, 'announceAudioDisabledHint');
});

test('a caller who may not announce is offered no control at all', () => {
  assert.equal(activationControl(READY, false).visible, false);
});

test('the panel renders the control from the helper and never calls the queue API', () => {
  assert.match(AUDIO_PANEL, /activationControl\(state, !!canAnnounce\)/);
  assert.match(AUDIO_PANEL, /data-testid="audio-activation"/);

// ---------------------------------------------------------------------------
// 3. The patients table is paged, sorted and filtered server-side
// ---------------------------------------------------------------------------

test('every table control becomes a query parameter', () => {
  const qs = patientQuery({ q: 'rahim', name: '', mobile: '017', sort: 'name', order: 'asc', page: 2, limit: 50 });
  assert.ok(qs.startsWith('?'), qs);
  assert.match(qs, /q=rahim/);
  assert.match(qs, /mobile=017/);
  assert.match(qs, /sort=name/);
  assert.match(qs, /order=asc/);
  assert.match(qs, /page=2/);
  assert.match(qs, /limit=50/);
  assert.doesNotMatch(qs, /name=/, 'an empty filter is omitted, never sent as an empty match');
});

test('an unknown sort or order is not forwarded to the server', () => {
  const qs = patientQuery({ sort: 'drop table', order: 'sideways', page: 1, limit: 20 });
  assert.doesNotMatch(qs, /sort=/);
  assert.doesNotMatch(qs, /order=/);
});

test('paging cannot ask for an impossible page or size', () => {
  const qs = patientQuery({ page: 0, limit: 0 });
  assert.match(qs, /page=1/);
  assert.match(qs, new RegExp('limit=' + PATIENT_PAGE_SIZES[0]));
});

test('a column header sorts a new column ascending and the same column in reverse', () => {
  assert.deepEqual(toggleSort({ sort: 'created', order: 'desc' }, 'name'), { sort: 'name', order: 'asc' });
  assert.deepEqual(toggleSort({ sort: 'name', order: 'asc' }, 'name'), { sort: 'name', order: 'desc' });
  assert.deepEqual(toggleSort({ sort: 'name', order: 'asc' }, 'nope'), { sort: 'name', order: 'asc' });
  assert.equal(ariaSort({ sort: 'name', order: 'asc' }, 'name'), 'ascending');
  assert.equal(ariaSort({ sort: 'name', order: 'asc' }, 'mobile'), 'none');
  assert.deepEqual(PATIENT_SORT_FIELDS, ['created', 'name', 'mobile']);
});

test('the pager reports the visible window and clamps to the real page range', () => {
  assert.deepEqual(pageWindow({ total: 45, page: 3, limit: 20 }), {
    total: 45, pages: 3, page: 3, from: 41, to: 45, hasPrev: true, hasNext: false,
  });
  assert.deepEqual(pageWindow({ total: 0, page: 1, limit: 20 }), {
    total: 0, pages: 0, page: 1, from: 0, to: 0, hasPrev: false, hasNext: false,
  });
  assert.equal(pageWindow({ total: 45, page: 9, limit: 20 }).page, 3, 'clamped to the last page');
  assert.equal(stepPage({ page: 1, pages: 3 }, -1), 1);
  assert.equal(stepPage({ page: 3, pages: 3 }, 1), 3);
});

test('the page sends the query to the API and renders no local filtering', () => {
  assert.match(PATIENTS_PAGE, /fetch\('\/api\/v1\/patients' \+ qs/);
  assert.match(PATIENTS_PAGE, /setPager\(pageWindow\(d, limit\)\)/);
  assert.match(PATIENTS_PAGE, /toggleSort\(cur, field\)/);
  // The list must never be sliced in the browser: the server pages it.
  assert.doesNotMatch(PATIENTS_PAGE, /items\.slice\(/, 'no client-side paging');
  assert.doesNotMatch(PATIENTS_PAGE, /\.sort\(\(a, b\)/, 'no client-side sorting');
});

// ---------------------------------------------------------------------------
// 4. Branch management is administrative, in the menu and on the page
// ---------------------------------------------------------------------------

test('branch creation is offered only to a role that may manage branches', () => {
  assert.match(BRANCHES_PAGE, /can\('branch\.manage', u\)/);
  assert.doesNotMatch(BRANCHES_PAGE, /u\.role!=='super_admin'&&/, 'the inverted role test is gone');
});

test('the Branches menu entry no longer reaches a doctor through queue.view', () => {
  const line = SHELL.split('\n').find((l) => l.includes("href: '/branches'"));
  assert.ok(line, 'the branches entry exists');
  assert.doesNotMatch(line, /queue\.view/);
  assert.match(line, /branch\.manage/);
});

// ---------------------------------------------------------------------------
// 5. The dashboard does not claim activity a role may not read
// ---------------------------------------------------------------------------

test('recent activity is requested only by a caller holding audit.read', () => {
  assert.match(DASHBOARD_PAGE, /can\('audit\.read', user\)/);
  assert.match(DASHBOARD_PAGE, /\{mayReadAudit && \(/);
});

  assert.match(AUDIO_PANEL, /data-audio-mode=\{control\.mode\}/);
  // Enabling audio is a controller call; it must not touch a queue endpoint.
  assert.doesNotMatch(AUDIO_PANEL, /\/api\/v1\/queue/);
});

});

