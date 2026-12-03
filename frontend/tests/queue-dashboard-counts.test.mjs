/* DR-SCOPE-02 — the queue and the dashboard must report the same counts.
 *
 * The live finding (2026-12-03): the queue page showed one **waiting** and one
 * **called** entry; the dashboard tile labelled *Waiting* read **2**.  Nothing was
 * miscounted — `queue_length` is every live entry (waiting, called, in
 * consultation, skipped) and the label named one of the four.  Q-2's rule that
 * `in_queue` must not stand in for the queue was right, and this is the same
 * mistake one level down.
 *
 * What is asserted here:
 *
 *   1. the counting helpers (`lib/queue/counts.js`, `lib/dashboard.js`) — each
 *      status by name, the active total derived from them, a completed
 *      consultation excluded from both, and a legacy payload that is *not*
 *      re-labelled;
 *   2. the pages — the Waiting tile reads `queue.waiting`, and the queue panel
 *      publishes called / in-consultation / active by name;
 *   3. the contract with the backend — the active status list and the counting
 *      helper are the ones `common/queue_view.py` publishes, and the queue route
 *      and the dashboard route both use it.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  ACTIVE_QUEUE_STATUSES, QUEUE_STATUSES, activeQueueCount, countByStatus,
  queueCounts, queueSummary,
} from '../lib/queue/counts.js';
import { queueFigures } from '../lib/dashboard.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const DASHBOARD = fs.readFileSync(path.join(FE, 'pages', 'dashboard.js'), 'utf8');
const QUEUE = fs.readFileSync(path.join(FE, 'pages', 'queue.js'), 'utf8');
const QUEUE_VIEW = fs.readFileSync(
  path.join(REPO, 'backend', 'common', 'queue_view.py'), 'utf8');
const QUEUE_API = fs.readFileSync(
  path.join(REPO, 'backend', 'queuing', 'main.py'), 'utf8');
const DASHBOARD_API = fs.readFileSync(
  path.join(REPO, 'backend', 'appointment', 'dashboard.py'), 'utf8');

/** The live scenario: one waiting, one called, one finished, no consultation. */
const LIVE_DAY = {
  date: '2026-12-03',
  queue_length: 2,
  in_queue: 1,
  checked_in: 1,
  queue: { waiting: 1, called: 1, in_consultation: 0, skipped: 0,
           completed: 1, cancelled: 0, no_show: 0, active: 2 },
};

test('each queue status is counted by name', () => {
  const counts = countByStatus([
    { status: 'waiting' }, { status: 'waiting' }, { status: 'called' },
    { status: 'completed' }, { status: 'nonsense' }, null,
  ]);
  assert.equal(counts.waiting, 2);
  assert.equal(counts.called, 1);
  assert.equal(counts.completed, 1);
  assert.equal(counts.skipped, 0, 'every known status is present');
  assert.equal(counts.active, 3, 'waiting + called');
  for (const status of QUEUE_STATUSES) {
    assert.equal(typeof counts[status], 'number', `missing ${status}`);
  }
});

test('the active total never includes a completed entry', () => {
  assert.equal(activeQueueCount({ waiting: 1, called: 1, in_consultation: 1,
    skipped: 1, completed: 7, cancelled: 3 }), 4);
  assert.equal(activeQueueCount({}), 0);
  assert.equal(activeQueueCount(null), 0);
});

test("the server's breakdown wins over local counting, and active is recomputed", () => {
  const fromServer = queueCounts({
    counts: { waiting: 1, called: 1, active: 99 },
    entries: [{ status: 'waiting' }, { status: 'waiting' }, { status: 'waiting' }],
  });
  assert.equal(fromServer.waiting, 1, 'the server is authoritative');
  assert.equal(fromServer.active, 2, 'active is derived, never trusted blindly');
});

test('a payload without a breakdown is counted from its rows', () => {
  const legacy = queueCounts({ entries: [{ status: 'waiting' }, { status: 'called' }] });
  assert.equal(legacy.waiting, 1);
  assert.equal(legacy.called, 1);
  assert.equal(legacy.active, 2);
});

test('the summary names the statuses and hides an empty skipped row', () => {
  const summary = queueSummary(LIVE_DAY.queue);
  assert.deepEqual(summary.rows.map((r) => r.status),
    ['waiting', 'called', 'in_consultation']);
  assert.equal(summary.rows[0].count, 1);
  assert.equal(summary.active, 2);
  const withSkipped = queueSummary({ ...LIVE_DAY.queue, skipped: 2, active: 4 });
  assert.ok(withSkipped.rows.some((r) => r.status === 'skipped'));
});


test('the dashboard reads Waiting as the waiting status only', () => {
  const figures = queueFigures(LIVE_DAY);
  assert.equal(figures.waiting, 1, 'Waiting is status waiting, not every live entry');
  assert.equal(figures.called, 1);
  assert.equal(figures.inConsultation, 0);
  assert.equal(figures.completed, 1);
  assert.equal(figures.active, 2, 'active is the live population');
  assert.notEqual(figures.waiting, LIVE_DAY.queue_length,
    'the live finding: Waiting used to equal queue_length');
});

test('a legacy payload is not re-labelled as waiting', () => {
  const figures = queueFigures({ queue_length: 2 });
  assert.equal(figures.active, 2, 'the live total is still available');
  assert.equal(figures.waiting, 0, 'an unknown waiting count is not the active total');
});

test('the dashboard binds its Waiting tile to the waiting status', () => {
  assert.match(DASHBOARD, /const queue = queueFigures\(today\)/);
  assert.match(DASHBOARD, /\{ label: t\('waiting'\), value: queue\.waiting \}/);
  assert.ok(!DASHBOARD.includes('value: today.queue_length'),
    'the Waiting tile must not read the live total');
  for (const key of ['waitingKey', 'calledKey', 'inConsultationKey', 'queueActive',
    'inQueueRecords', 'queueCountsHint']) {
    assert.ok(DASHBOARD.includes(`t('${key}')`), `dashboard must show ${key}`);
  }
});

test('the queue page shows the same breakdown it lists', () => {
  assert.match(QUEUE,
    /import \{ queueCounts, queueSummary \} from '\.\.\/lib\/queue\/counts'/);
  assert.match(QUEUE, /const summary = queueSummary\(counts\)/);
  assert.match(QUEUE, /data-testid="queue-counts"/);
  assert.match(QUEUE, /\{t\('queueActive'\)\}: \{summary\.active\}/);
  // The counts arrive with the queue read, and are cleared with it.
  assert.match(QUEUE, /setCounts\(queueCounts\(d\)\)/);
});

test('the two screens ask the backend the same question', () => {
  // One status list, one counting helper, in `common/queue_view.py`.
  assert.match(QUEUE_VIEW,
    /ACTIVE_QUEUE_STATUSES = \("waiting", "called", "in_consultation", "skipped"\)/);
  assert.match(QUEUE_VIEW, /def status_counts\(entries\) -> dict:/);
  // The queue route publishes it...
  assert.match(QUEUE_API, /from common\.queue_view import status_counts/);
  assert.match(QUEUE_API, /counts = status_counts\(entries\)/);
  // ...and so does the dashboard, from the same population query.
  assert.match(DASHBOARD_API,
    /from common\.queue_view import ACTIVE_QUEUE_STATUSES, status_counts/);
  assert.match(DASHBOARD_API, /queue_counts = status_counts\(qq\.all\(\)\)/);
  // The dashboard's "active" is the same four statuses as this module's.
  assert.deepEqual([...ACTIVE_QUEUE_STATUSES],
    ['waiting', 'called', 'in_consultation', 'skipped']);
});

