/* DR-WORK-01 — the doctor day view, upcoming totals and patient history.
 *
 * The pages are JSX and this project ships no DOM renderer (see the note in
 * `dashboard-tiles.test.mjs`), so this module proves three things that *can* be
 * proved here:
 *
 *  1. the pure rules — which tile opens which list, how the day/upcoming/history
 *     payloads are read, and that a missing field never renders as `undefined`;
 *  2. the page contracts — the tiles are bound to the rule by position and that
 *     order equals the page's own tile order, the pages call the work-list
 *     endpoints (not a new ad-hoc read), and the Patients page opens the same
 *     history panel the dashboard does;
 *  3. the backend contract the frontend relies on — the three paths exist in
 *     `appointment/worklist.py` with the verbs this code calls, and the router is
 *     mounted in `appointment/main.py`.
 *
 * What it does not prove: that a browser renders it.  That is the owner's own
 * walk-through and a live run, reported separately.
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
  BUCKET_LABELS, QUEUE_STATUS_LABELS, TILE_ACTIONS, TILE_ORDER, bucketLabelKey,
  dayQuery, dayRow, dayRows, pendingByBranch, queueStatusKey, tileAction,
  tileActionAt, upcomingQuery, upcomingWindows,
} from '../lib/worklist/day.js';
import {
  historyPath, historyPatient, isEmptyHistory, splitHistory,
} from '../lib/patients/history.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');
const PAGE = fs.readFileSync(path.join(FE, 'pages', 'dashboard.js'), 'utf8');
const PATIENTS = fs.readFileSync(path.join(FE, 'pages', 'patients.js'), 'utf8');
const PANEL = fs.readFileSync(path.join(FE, 'components', 'PatientHistoryPanel.js'), 'utf8');
const API = fs.readFileSync(path.join(REPO, 'backend', 'appointment', 'worklist.py'), 'utf8');
const MAIN = fs.readFileSync(path.join(REPO, 'backend', 'appointment', 'main.py'), 'utf8');

/** The `t('…')` keys of the page's `{ label: t('…'), value: … }` tiles, in order. */
function pageTileKeys() {
  const out = [];
  const re = /\{\s*label:\s*t\('([^']+)'\),\s*value:/g;
  let m;
  while ((m = re.exec(PAGE)) !== null) out.push(m[1]);
  return out;
}

// ---------------------------------------------------------------------------
// 1. Which tile opens which list
// ---------------------------------------------------------------------------

test('the tile order the page renders is the order this rule assumes', () => {
  assert.deepEqual(pageTileKeys(), TILE_ORDER,
    'a tile was added, removed or reordered without updating lib/worklist/day.js');
});

test('each appointment tile opens its own bucket, and Waiting opens the queue', () => {
  assert.deepEqual(tileAction('booked'), { kind: 'bucket', bucket: 'scheduled' });
  assert.deepEqual(tileAction('checkedIn'), { kind: 'bucket', bucket: 'checked_in' });
  assert.deepEqual(tileAction('completedT'), { kind: 'bucket', bucket: 'completed' });
  assert.deepEqual(tileAction('cancelledT'), { kind: 'bucket', bucket: 'cancelled' });
  assert.deepEqual(tileAction('noShow'), { kind: 'bucket', bucket: 'no_show' });
  // DR-SCOPE-02: Waiting is a queue figure, so it must not open an
  // appointment-status list that cannot explain it.
  assert.deepEqual(tileAction('waiting'), { kind: 'link', href: '/queue' });
});

test('an unlisted tile is inert rather than defaulting to some other list', () => {
  assert.equal(tileAction('somethingNew'), null);
  assert.equal(tileAction(''), null);
  assert.equal(tileActionAt(99), null);
  assert.equal(tileActionAt(-1), null);
});

test('Waiting is the only tile that is not an appointment bucket', () => {
  const buckets = Object.values(TILE_ACTIONS).filter((a) => a.kind === 'bucket');
  assert.equal(buckets.length, TILE_ORDER.length - 1);
  assert.equal(new Set(buckets.map((b) => b.bucket)).size, buckets.length,
    'two tiles must not open the same bucket');
});


// ---------------------------------------------------------------------------
// 2. Query builders and labels
// ---------------------------------------------------------------------------

test('the day query carries only what was chosen', () => {
  assert.equal(dayQuery(), '');
  assert.equal(dayQuery({ bucket: 'scheduled' }), '?bucket=scheduled');
  assert.equal(dayQuery({ branchId: 'br-1', date: '2026-12-03' }),
    '?branch_id=br-1&date=2026-12-03');
  assert.equal(dayQuery({ branchId: 'br 1', bucket: 'no_show' }),
    '?branch_id=br%201&bucket=no_show');
});

test('the upcoming query carries the branch, never a horizon the server rejects', () => {
  assert.equal(upcomingQuery(), '');
  assert.equal(upcomingQuery({ branchId: 'br-1' }), '?branch_id=br-1');
  assert.ok(!/horizon/.test(upcomingQuery({ branchId: 'br-1' })),
    'the 7/30/90-day horizon is the server\'s decision, not the page\'s');
});

test('every bucket and queue status has a label in both languages', () => {
  const missing = [];
  for (const key of Object.values(BUCKET_LABELS).concat(Object.values(QUEUE_STATUS_LABELS))) {
    if (tIn('bn', key) === key) missing.push('bn:' + key);
    if (tIn('en', key) === key) missing.push('en:' + key);
  }
  assert.deepEqual(missing, [], 'missing translations: ' + missing.join(', '));
});

test('an unknown bucket or queue status maps to no key rather than a guess', () => {
  assert.equal(bucketLabelKey('scheduled'), 'stScheduled');
  assert.equal(bucketLabelKey('nonsense'), '');
  assert.equal(queueStatusKey('in_consultation'), 'repQsInConsultation');
  assert.equal(queueStatusKey(''), '');
  assert.equal(queueStatusKey('archived'), '');
});

// ---------------------------------------------------------------------------
// 3. Reading the day payload
// ---------------------------------------------------------------------------

test('a day row never renders undefined, and keeps the queue status separate', () => {
  const empty = dayRow({});
  assert.equal(empty.patientName, '');
  assert.equal(empty.patientMobile, '');
  assert.equal(empty.queueStatus, '');
  assert.equal(empty.bucket, '');
  const real = dayRow({
    appointment_id: 'a-1', patient_id: 'p-1', patient_name: 'Rahim',
    patient_mobile: '01800000101', appointment_time: '09:00',
    appointment_date: '2026-12-03', status: 'BOOKED', status_bucket: 'scheduled',
    queue_status: 'called', branch_name: 'A', doctor_name: 'Dr One',
    reason: 'fever', token_number: 'A-001', location_label: 'Room 204',
  });
  assert.equal(real.patientName, 'Rahim');
  assert.equal(real.status, 'BOOKED');
  assert.equal(real.queueStatus, 'called');
  assert.equal(real.reason, 'fever');
  assert.equal(real.location, 'Room 204');
});

test('a malformed day payload yields an empty list, not an exception', () => {
  assert.deepEqual(dayRows(null), []);
  assert.deepEqual(dayRows({ items: 'nope' }), []);
});

// ---------------------------------------------------------------------------
// 4. Reading the upcoming payload
// ---------------------------------------------------------------------------

test('the windows are the server\'s, in the server\'s order', () => {
  const windows = upcomingWindows({ windows: [
    { days: 7, count: 1, to: '2026-12-09' },
    { days: 30, count: 4, to: '2027-01-01' },
    { days: 90, count: 9, to: '2027-03-02' },
  ] });
  assert.deepEqual(windows.map((w) => w.days), [7, 30, 90]);
  assert.deepEqual(windows.map((w) => w.count), [1, 4, 9]);
  assert.deepEqual(upcomingWindows(null), []);
});

test('pending totals are named by branch, largest first, and never dropped', () => {
  const rows = pendingByBranch({ by_branch: [
    { branch_id: 'br-1', branch_name: 'Uttara', count: 2 },
    { branch_id: 'br-2', branch_name: '', count: 5 },
  ] });
  assert.deepEqual(rows, [
    { branchId: 'br-2', name: 'br-2', count: 5 },   // unnamed branch shows its id
    { branchId: 'br-1', name: 'Uttara', count: 2 },
  ]);
  assert.deepEqual(pendingByBranch({}), []);
});


// ---------------------------------------------------------------------------
// 5. Reading a patient's history
// ---------------------------------------------------------------------------

test('the history path is the endpoint the service serves', () => {
  assert.equal(historyPath('pat-1'),
    '/api/v1/worklist/patients/pat-1/appointments');
  assert.equal(historyPath('a/b c'),
    '/api/v1/worklist/patients/a%2Fb%20c/appointments');
  assert.ok(API.includes('@router.get("/patients/{patient_id}/appointments")'),
    'the route the page calls is not in the service any more');
});

test('the split is the server\'s: nothing is re-sorted or re-split here', () => {
  const payload = {
    patient: { id: 'p-1', name: 'Rahim', mobile: '01800000101', sex: 'male' },
    facility_today: '2026-12-03',
    previous: [{ appointment_id: 'a-old', appointment_date: '2026-11-28' }],
    upcoming: [{ appointment_id: 'a-new', appointment_date: '2026-12-10' },
               { appointment_id: 'a-newer', appointment_date: '2026-12-20' }],
    truncated: true,
  };
  const split = splitHistory(payload);
  assert.deepEqual(split.previous.map((r) => r.appointmentId), ['a-old']);
  assert.deepEqual(split.upcoming.map((r) => r.appointmentId), ['a-new', 'a-newer']);
  assert.equal(split.truncated, true);
  assert.equal(split.facilityToday, '2026-12-03');
  assert.equal(isEmptyHistory(payload), false);
});

test('a payload with no visits is empty, and a missing payload is not a crash', () => {
  assert.equal(isEmptyHistory({ previous: [], upcoming: [] }), true);
  assert.equal(isEmptyHistory(null), true);
  assert.deepEqual(historyPatient(null),
    { id: '', name: '', mobile: '', sex: '', dateOfBirth: '' });
});

test('a truncated history is reported, not silently shortened', () => {
  assert.equal(splitHistory({ previous: [], upcoming: [], truncated: true }).truncated, true);
  assert.match(PANEL, /history\.truncated/, 'the panel must say the record is truncated');
});

// ---------------------------------------------------------------------------
// 6. Page contracts
// ---------------------------------------------------------------------------

test('the dashboard calls the work-list routes, not an ad-hoc read', () => {
  assert.match(PAGE, /\/api\/v1\/worklist\/day/);
  assert.match(PAGE, /\/api\/v1\/worklist\/upcoming/);
  assert.match(PAGE, /dayQuery\(\{ branchId, date, bucket: openBucket \}\)/,
    'the day list must be queried through the shared builder');
  assert.match(PAGE, /upcomingQuery\(\{ branchId \}\)/);
});

test('the tiles are activated through the shared rule, not a hard-coded switch', () => {
  assert.match(PAGE, /tileActionAt\(index\)/);
  assert.match(PAGE, /activateTile\(index\)/);
  assert.ok(!/if \(label === 'booked'\)/.test(PAGE),
    'a label switch in the page would drift from lib/worklist/day.js');
});

test('a patient row opens their history from both screens', () => {
  assert.match(PAGE, /openHistory\(row\.patientId\)/);
  assert.match(PATIENTS, /openHistory\(p\.id\)/,
    'the Patients page must open the record from a row');
  assert.match(PATIENTS, /historyPath\(patientId\)/);
});

test('both pages render the same history panel component', () => {
  assert.match(PAGE, /<PatientHistoryPanel /);
  assert.match(PATIENTS, /<PatientHistoryPanel /);
  assert.match(PANEL, /splitHistory\(payload\)/);
  assert.match(PANEL, /t\('previousVisits'\)/);
  assert.match(PANEL, /t\('upcomingVisits'\)/);
});

test('the panel states that the scope is the server\'s, not the panel\'s', () => {
  assert.match(PANEL, /out-of-scope patient is a 404/i);
  assert.ok(!/toISOString\(\)/.test(PANEL),
    'the split comes from the facility day; the browser must not compute one');
});

test('every label the panel asks for exists in both languages', () => {
  const keys = new Set();
  const re = /\bt\('([A-Za-z0-9_]+)'\)/g;
  let m;
  while ((m = re.exec(PANEL)) !== null) keys.add(m[1]);
  assert.ok(keys.size > 5, 'expected a vocabulary, found ' + keys.size);
  const missing = [];
  for (const key of keys) {
    if (tIn('bn', key) === key) missing.push('bn:' + key);
    if (tIn('en', key) === key) missing.push('en:' + key);
  }
  assert.deepEqual(missing, [], 'missing translations: ' + missing.join(', '));
});

test('every new dashboard label exists in both languages', () => {
  const keys = ['dayList', 'upcomingAppts', 'nextDays', 'pendingByBranch',
                'noPending', 'stScheduled', 'patientHistory', 'previousVisits',
                'upcomingVisits', 'noAppointments', 'historyTruncated'];
  const missing = keys.filter((k) => tIn('bn', k) === k || tIn('en', k) === k);
  assert.deepEqual(missing, [], 'missing translations: ' + missing.join(', '));
});


// ---------------------------------------------------------------------------
// 7. The backend contract the page depends on
// ---------------------------------------------------------------------------

test('the three routes exist, with the verbs this code uses', () => {
  assert.ok(API.includes('router = APIRouter(prefix="/api/v1/worklist"'),
    'the work-list prefix changed');
  assert.ok(API.includes('@router.get("/day")'));
  assert.ok(API.includes('@router.get("/upcoming")'));
  assert.ok(API.includes('@router.get("/patients/{patient_id}/appointments")'));
  assert.ok(MAIN.includes('app.include_router(worklist_router)'),
    'the work-list router is not mounted');
});

test('the day route validates its bucket instead of answering an empty page', () => {
  assert.ok(API.includes('if bucket and bucket not in BUCKET_KEYS'),
    'an unknown bucket must be a 422');
  assert.ok(API.includes('bucket_counts(appointments)'),
    'the day counts must come from the shared bucket rule');
});

test('the patient history route gates on both permissions', () => {
  assert.ok(API.includes('require_permission("patient.read")(auth)'));
  assert.ok(API.includes('require_permission("appointment.read")(auth)'));
});

test('the work-list module is read-only', () => {
  for (const verb of ['@router.post(', '@router.patch(', '@router.put(', '@router.delete(']) {
    assert.ok(!API.includes(verb), 'the work list must not write: found ' + verb);
  }
  assert.ok(!/session\.commit\(\)/.test(API), 'the work list must not commit');
});
