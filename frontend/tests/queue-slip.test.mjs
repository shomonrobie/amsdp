/* MP-12 / W3.2 — the staff token slip, asserted rather than described.
 *
 * What this file proves:
 *   - the printed token is the *server's* token (`payload.token`), never a string
 *     this frontend builds, formats or guesses;
 *   - the printed lines are exactly the fields the server sent — no patient name,
 *     no mobile number, and no empty "Room:" on a walk-in slip;
 *   - the QR the slip shows is the tracking endpoint for that same token, and a
 *     slip without one says why instead of leaving a blank square;
 *   - thermal and A4 are real page boxes, not a CSS class pretending;
 *   - the page posts to the print route before printing, waits for the QR image,
 *     and hides the controls from the paper;
 *   - the queue screen opens the slip at check-in / walk-in success, and the
 *     capability it mirrors is the one the backend requires;
 *   - the paper layouts in this frontend match `backend/queuing/slip.py`.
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
  DEFAULT_SLIP_LAYOUT,
  SLIP_LAYOUTS,
  entryIdFromPath,
  layoutFor,
  pageSizeCss,
  printBody,
  printPath,
  qrNoticeKey,
  qrSrc,
  slipFields,
  slipHref,
  slipPath,
  tokenLine,
  wantsAutoPrint,
} from '../lib/queue/slip.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'slip', '[entryId].js'), 'utf8');
const QUEUE = fs.readFileSync(path.join(FE, 'pages', 'queue.js'), 'utf8');
const CSS = fs.readFileSync(path.join(FE, 'styles', 'global.css'), 'utf8');
const SHELL = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
const SLIP_API = fs.readFileSync(
  path.join(REPO, 'backend', 'queuing', 'slip.py'), 'utf8');

/** A full appointment-backed slip, as `queuing/slip.py` produces it. */
const FULL = {
  slip_version: '1.0',
  entry_id: 'qe-1',
  token: 'T-SCN-DR-007',
  token_source: 'queue_entry',
  token_consistent: true,
  booking_token: 'T-SCN-DR-002',
  date: '2026-11-28',
  start_time: '19:30',
  status: 'waiting',
  position: 7,
  entry_source: 'appointment',
  doctor_name: 'Dr Ayesha Rahman',
  branch_name: 'Dhanmondi',
  floor: '2nd Floor',
  department: 'Cardiology',
  room: '204',
  location_label: '2nd Floor / Cardiology / 204',
  identity: { mode: 'token_only', includes_patient_identity: false, fields: [] },
  qr_url: '/api/v1/track/abc/def/qr',
  qr_unavailable: '',
  print_count: 1,
  reprint: false,
  layout: 'thermal',
};

/** The same entry as a walk-in: no appointment, so no room, floor or start time. */
const WALK_IN = {
  ...FULL,
  entry_source: 'walk_in',
  token: 'T-SCN-DR-008',
  booking_token: '',
  start_time: '',
  floor: '',
  department: '',
  room: '',
  location_label: '',
  qr_url: '',
  qr_unavailable: 'no_appointment',
};

test('the slip prints only the fields the server sent', () => {
  const fields = slipFields(FULL);
  assert.deepEqual(fields.map((f) => f.key),
    ['doctor_name', 'department', 'room', 'branch_name', 'date', 'start_time']);
  assert.deepEqual(fields.map((f) => f.value),
    ['Dr Ayesha Rahman', 'Cardiology', '204', 'Dhanmondi', '2026-11-28', '19:30']);
});

test('a walk-in slip prints the token, the doctor and the branch, and no empty lines', () => {
  const fields = slipFields(WALK_IN);
  assert.deepEqual(fields.map((f) => f.key), ['doctor_name', 'branch_name', 'date']);
  assert.ok(!fields.some((f) => f.key === 'room'), 'no room line for a walk-in');
});

test('every printed line carries a label that exists in both languages', () => {
  const missing = [];
  for (const row of slipFields(FULL)) {
    if (!(row.labelKey in DICT.bn) || !(row.labelKey in DICT.en)) missing.push(row.labelKey);
  }
  assert.deepEqual(missing, []);
});

test('the token printed is the server token, byte for byte', () => {
  assert.equal(tokenLine(FULL), FULL.token);
  // ...and the booking token is never substituted for it.
  assert.notEqual(tokenLine(FULL), FULL.booking_token);
  assert.equal(tokenLine({ ...FULL, token: 'T-X-000001' }), 'T-X-000001');
  assert.equal(tokenLine(null), '');
  assert.equal(tokenLine({}), '');
});

test('the QR is the tracking endpoint for the same token', () => {
  assert.equal(qrSrc(FULL), '/api/v1/track/abc/def/qr');
  assert.equal(qrSrc(WALK_IN), '');
});

test('a slip with no QR says why, in both languages', () => {
  assert.equal(qrNoticeKey(FULL), '');
  const expected = {
    not_requested: 'slipQrNotRequested',
    no_appointment: 'slipQrNoAppointment',
    not_authorised: 'slipQrNotAuthorised',
    already_issued: 'slipQrAlreadyIssued',
  };
  for (const [reason, key] of Object.entries(expected)) {
    assert.equal(qrNoticeKey({ qr_url: '', qr_unavailable: reason }), key);
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
  // An unknown reason still produces a sentence rather than crashing the page.
  assert.equal(qrNoticeKey({ qr_url: '', qr_unavailable: 'something-new' }), 'slipQrNoQr');
  assert.ok('slipQrNoQr' in DICT.bn && 'slipQrNoQr' in DICT.en);
});

test('the paths are the queue service paths', () => {
  assert.equal(slipPath('qe-1'), '/api/v1/queue/qe-1/slip');
  assert.equal(printPath('qe-1'), '/api/v1/queue/qe-1/slip/print');
  assert.equal(slipPath('a/b'), '/api/v1/queue/a%2Fb/slip');
  assert.equal(slipHref('qe-1'), '/slip/qe-1');
  assert.equal(slipHref('qe-1', { auto: true }), '/slip/qe-1?print=1');
  assert.equal(entryIdFromPath('/slip/qe-1'), 'qe-1');
  assert.equal(entryIdFromPath('/slip/q%2F1'), 'q/1');
  assert.equal(entryIdFromPath('/queue'), '');
});

test('thermal and A4 are real page boxes', () => {
  assert.deepEqual(SLIP_LAYOUTS, ['thermal', 'a4']);
  assert.equal(DEFAULT_SLIP_LAYOUT, 'thermal');
  assert.match(pageSizeCss('thermal'), /size:\s*80mm auto/);
  assert.match(pageSizeCss('a4'), /size:\s*A4 portrait/);
  // An unknown value never reaches `@page`.
  assert.equal(pageSizeCss('A3'), pageSizeCss('thermal'));
  assert.equal(layoutFor('a4'), 'a4');
  assert.equal(layoutFor(undefined), 'thermal');
  assert.equal(layoutFor('a4mm'), 'thermal');
});

test('the print body asks for a QR without ever naming a token', () => {
  assert.deepEqual(printBody({ layout: 'a4', issueQr: true }),
    { layout: 'a4', issue_qr: true });
  assert.deepEqual(printBody({ layout: 'roll', issueQr: 'yes' }),
    { layout: 'thermal', issue_qr: false });
  const body = JSON.stringify(printBody({ layout: 'thermal', issueQr: true }));
  assert.ok(!body.includes('T-'), 'the client never sends a token');
});

test('auto-print is an explicit query flag, not a default', () => {
  assert.equal(wantsAutoPrint('?print=1'), true);
  assert.equal(wantsAutoPrint('?print=1&x=2'), true);
  assert.equal(wantsAutoPrint('?x=2&print=1'), true);
  assert.equal(wantsAutoPrint('?print=10'), false);
  assert.equal(wantsAutoPrint(''), false);
  assert.equal(wantsAutoPrint(undefined), false);
  assert.equal(wantsAutoPrint('?print=0'), false);
});

/* ------------------------------------------------------------------------- */
/* The page                                                                  */
/* ------------------------------------------------------------------------- */

test('the page renders the server token and posts to the print route', () => {
  assert.match(PAGE, /apiFetch\(slipPath\(entryId\)\)/);
  assert.match(PAGE, /apiFetch\(printPath\(entryId\), \{/);
  assert.match(PAGE, /method: 'POST'/);
  assert.match(PAGE, /body: JSON\.stringify\(printBody\(\{ layout, issueQr: true \}\)\)/);
  assert.match(PAGE, /data-testid="slip-token"/);
  assert.match(PAGE, /\{token\}/);
  assert.match(PAGE, /const token = tokenLine\(slip\)/);
});

test('the page prints through the browser, after the QR image is ready', () => {
  assert.match(PAGE, /window\.print\(\)/);
  assert.match(PAGE, /if \(qrSrc\(slip\) && !qrReady\) return;/);
  assert.match(PAGE, /onLoad=\{\(\) => setQrReady\(true\)\}/);
  // No server-side PDF, and no second print mechanism.
  assert.ok(!/jsPDF|pdfkit|html2canvas/i.test(PAGE));
});

test('the slip reuses the existing print block and QR component', () => {
  assert.match(PAGE, /className="pqt-print-block slip-qr-block"/);
  assert.match(PAGE, /className="pqt-qr"/);
  assert.match(CSS, /\.pqt-print-block \{/);
  assert.match(CSS, /\.pqt-qr \{/);
  // The screen-only furniture is hidden from the paper.
  assert.match(CSS, /\.slip-controls \{ display:none !important; \}/);
});

test('the page prints no patient identity', () => {
  for (const forbidden of ['patient_name', 'patient_mobile', 'patient_id',
    'guardian', 'date_of_birth']) {
    assert.ok(!PAGE.includes(forbidden), `the slip page must not render ${forbidden}`);
  }
  // The privacy sentence is asserted from the dictionary, not hard-coded.
  assert.match(PAGE, /tr\('slipPrivacy'\)/);
});

test('the slip is opened from the check-in and walk-in success flow', () => {
  // DR-SCOPE-02: the page imports the per-entry decision as well as the href —
  // a slip action is offered only where the server says it may be opened.
  assert.match(QUEUE,
    /import \{ slipAvailable, slipHref \} from '\.\.\/lib\/queue\/slip'/);
  // Both success paths keep the entry the server returned.
  const checkIn = QUEUE.split("const checkIn = async")[1].split("const walkIn")[0];
  const walkIn = QUEUE.split("const walkIn = async")[1].split("const openWalkIn")[0];
  assert.match(checkIn, /setSlipEntry\(entry && entry\.id \? entry : null\)/);
  assert.match(walkIn, /setSlipEntry\(entry && entry\.id \? entry : null\)/);
  // ...and the banner links to the slip, auto-printing — but only when the
  // returned entry says this caller may open it.
  assert.match(QUEUE, /\{slipEntry && slipAvailable\(slipEntry, canPrintSlip\) && \(/);
  assert.match(QUEUE, /slipHref\(slipEntry\.id, \{ auto: true \}\)/);
  assert.match(QUEUE, /data-testid="slip-open"/);
  // A row action exists for a reprint — under the same per-entry decision.
  assert.match(QUEUE, /\{slipAvailable\(r, canPrintSlip\) && \(/);
  assert.match(QUEUE, /data-testid="slip-row"/);
});

test('the queue screen never builds a token of its own', () => {
  // The one place a token could be invented is a template string; there is none.
  assert.ok(!/['"`]T-[A-Z]/.test(QUEUE), 'queue.js must not format a token');
  assert.ok(!/'T-' \+/.test(QUEUE));
});

test('the button is gated on the capability the backend requires', () => {
  assert.match(QUEUE, /const canPrintSlip = canManage \|\| canConsult \|\| can\('appointment\.check_in'\)/);
  for (const capability of ['queue.manage', 'queue.checkin', 'queue.consult',
    'appointment.check_in']) {
    assert.ok(SLIP_API.includes(`"${capability}"`), `backend must require ${capability}`);
  }
});

test('the frontend paper list matches the backend', () => {
  const match = SLIP_API.match(/SLIP_LAYOUTS = \(([^)]*)\)/);
  assert.ok(match, 'SLIP_LAYOUTS not found in queuing/slip.py');
  const backend = [...match[1].matchAll(/"([a-z0-9]+)"/g)].map((m) => m[1]);
  assert.deepEqual(backend, SLIP_LAYOUTS);
  assert.ok(SLIP_API.includes(`DEFAULT_SLIP_LAYOUT = "${DEFAULT_SLIP_LAYOUT}"`));
});

/* ------------------------------------------------------------------------- */
/* W3.1 — queue history is reachable                                          */
/* ------------------------------------------------------------------------- */

test('queue history is reachable from the staff navigation', () => {
  assert.match(SHELL, /\{ href: '\/queue-history', perms: \['queue\.view'\], key: 'queueHistory' \}/);
  assert.ok('queueHistory' in DICT.bn && 'queueHistory' in DICT.en);
  assert.ok(fs.existsSync(path.join(FE, 'pages', 'queue-history.js')));
});
