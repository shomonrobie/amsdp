/* DR-SCOPE-02 — a slip action is offered only where the server would allow it.
 *
 * The live finding: signed in as a doctor, the queue page offered a **slip**
 * button for an entry belonging to another doctor.  Clicking it opened
 * `/slip/qe-…`, which answered with the slip page's non-disclosing message —
 * "that queue entry was not found, or you may not view it".  The backend refusal
 * is the correct behaviour and stays; the defect was that the screen offered an
 * action that could only fail.
 *
 * Two things are asserted here:
 *
 *   1. `slipAvailable(entry, canPrintSlip)` — the decision itself: the role
 *      mirror **and** the server's per-entry `slip_available` must both be true,
 *      and a missing field reads as "no" (an older backend must not be guessed at);
 *   2. the queue page uses that decision for **both** slip surfaces (the row
 *      reprint and the post-check-in banner), and clears a requested board it
 *      could not read instead of leaving the previous doctor's rows on screen.
 *
 * Neither is an authorization boundary: `GET /api/v1/queue/{id}/slip` and the
 * print route still refuse a foreign entry, and the backend source is checked
 * here so the two halves cannot drift.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { slipAvailable, slipHref } from '../lib/queue/slip.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const QUEUE = fs.readFileSync(path.join(FE, 'pages', 'queue.js'), 'utf8');
const QUEUE_API = fs.readFileSync(
  path.join(REPO, 'backend', 'queuing', 'main.py'), 'utf8');
const SLIP_API = fs.readFileSync(
  path.join(REPO, 'backend', 'queuing', 'slip.py'), 'utf8');

test('an entry the server marks printable is offered its slip', () => {
  assert.equal(slipAvailable({ id: 'qe-1', slip_available: true }, true), true);
});

test('a foreign entry the server refuses is never offered a slip', () => {
  assert.equal(slipAvailable({ id: 'qe-1', slip_available: false }, true), false);
});

test('a payload without the field hides the action rather than guessing', () => {
  // An older backend sends no `slip_available`; offering the action would
  // reproduce the dead button this work package removes.
  assert.equal(slipAvailable({ id: 'qe-1' }, true), false);
  assert.equal(slipAvailable({ id: 'qe-1', slip_available: 'true' }, true), false,
    'only a boolean true is an answer; a string is not');
  assert.equal(slipAvailable(null, true), false);
  assert.equal(slipAvailable(undefined, true), false);
});

test('the role mirror still hides the action from a role that cannot print', () => {
  assert.equal(slipAvailable({ id: 'qe-1', slip_available: true }, false), false);
});

test('the queue page gates both slip surfaces on the per-entry decision', () => {
  assert.match(QUEUE,
    /import \{ slipAvailable, slipHref \} from '\.\.\/lib\/queue\/slip'/);
  // The reprint action in the row.
  assert.match(QUEUE, /\{slipAvailable\(r, canPrintSlip\) && \(/);
  assert.match(QUEUE, /href=\{slipHref\(r\.id\)\}/);
  // The banner shown after a check-in or a walk-in.
  assert.match(QUEUE, /\{slipEntry && slipAvailable\(slipEntry, canPrintSlip\) && \(/);
  // The href helper is still the only way a slip URL is built.
  assert.ok(!QUEUE.includes("'/slip/'"), 'queue.js must not build a slip path');
});

test('a requested board that could not be read is cleared, not kept', () => {
  /* The stale-rows half of the finding: a failed non-quiet load used to leave the
   * previous doctor's entries — and their slip buttons — on screen.  A quiet
   * background refresh keeps its rows on purpose (QUE-006 / W2). */
  const catchBlock = QUEUE.split('const loadQueue =')[1].split('const loadRefs')[0]
    .split('.catch(')[1];
  assert.match(catchBlock, /if \(!quiet\) \{/);
  assert.match(catchBlock, /setEntries\(\[\]\)/);
  assert.match(catchBlock, /setCounts\(null\)/);
});

test('the backend publishes the same decision it enforces', () => {
  // The queue payload carries `slip_available`, computed by one function...
  assert.match(QUEUE_API, /payload\["slip_available"\] = bool\(may_open_slip\(auth, e\)\)/);
  assert.ok(QUEUE_API.includes('auth=auth'), 'every entry payload reports the decision');
  // ...which asks both halves of the rule the routes themselves apply.
  assert.match(SLIP_API, /def may_open_slip\(auth: AuthContext, entry\) -> bool:/);
  const fn = SLIP_API.split('def may_open_slip')[1].split('def ')[0];
  assert.match(fn, /auth\.may_read_doctor\(entry\.doctor_id\)/);
  assert.match(fn, /may_print_slip\(auth, entry\.branch_id\)/);
  // The slip routes keep their own scope check: the UI never becomes the boundary.
  // VS-05: the literal role pair was replaced by the shared `doctor_scope()` rule,
  // which covers every doctor-scoped role (`DOCTOR_SCOPED_ROLES`) — the assertion
  // still pins that the slip route's own check is present.
  assert.match(SLIP_API, /if auth\.doctor_scope\(\) is not None and not auth\.can_access_doctor\(entry\.doctor_id\)/);
});

test('the slip URL for a row is still built from the entry id', () => {
  assert.equal(slipHref('qe-T-DR008-004-2026-12-03'),
    '/slip/qe-T-DR008-004-2026-12-03');
});
