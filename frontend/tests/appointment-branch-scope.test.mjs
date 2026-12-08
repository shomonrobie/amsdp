/* O-P3A6-22 — the slot on screen and the branch in the record must agree.
 *
 * The live finding was a booking offered in a branch where the doctor does not
 * work: the grid merged every schedule the caller could read, an empty branch
 * filter fell back to *all* doctors, and the write path resolved the branch from
 * the caller's session and then fell back to any other branch the doctor happened
 * to publish. Three independent fallbacks, each defensible alone, together
 * allowed a 16:00 booking in a branch that publishes no 16:00.
 *
 * This file guards the three fixes:
 *
 *   1. a slot knows which branch (and schedule) published it, and a branch-scoped
 *      view never shows another branch's hours;
 *   2. the page asks for the branch's doctors and does not fall back to everybody;
 *   3. the server enforces the branch the operator named instead of guessing —
 *      including the refusal that says so (`doctor_not_at_branch`).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { slotsForDate, templatesForDate } from '../lib/calendar/grid.js';
import { refusalCode, REFUSAL_KEYS } from '../lib/calendar/booking.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const ROOT = path.resolve(FE, '..');
const page = fs.readFileSync(path.join(FE, 'pages', 'appointments.js'), 'utf8');
const backend = fs.readFileSync(
  path.join(ROOT, 'backend', 'appointment', 'main.py'), 'utf8');

const DAY = '2026-12-14';   // a Monday

/** Two branches, same doctor, deliberately different hours. */
const SCHEDULES = [
  {
    id: 'sch-main', doctor_id: 'doc-1', branch_id: 'br-main', status: 'active',
    slot_templates: [{ day_of_week: 0, start_time: '09:00', end_time: '17:00', slot_duration_minutes: 60, max_patients: 4 }],
  },
  {
    id: 'sch-annex', doctor_id: 'doc-1', branch_id: 'br-annex', status: 'active',
    slot_templates: [{ day_of_week: 0, start_time: '09:00', end_time: '14:00', slot_duration_minutes: 60, max_patients: 2 }],
  },
];

test('a slot says which branch and schedule published it', () => {
  const slots = slotsForDate([SCHEDULES[0]], DAY);
  assert.ok(slots.length > 0);
  slots.forEach((slot) => {
    assert.equal(slot.branch_id, 'br-main', 'every slot names its branch');
    assert.equal(slot.schedule_id, 'sch-main');
    assert.deepEqual(slot.branch_ids, ['br-main']);
  });
});

test('a branch-scoped view cannot show another branch\'s hours', () => {
  const annex = slotsForDate(SCHEDULES.filter((s) => s.branch_id === 'br-annex'), DAY);
  assert.equal(annex[annex.length - 1].start, '13:00',
    'the annex publishes up to 14:00 — there is no 16:00 there');
  assert.ok(!annex.some((s) => s.start === '16:00'),
    '16:00 was the phantom slot: it belongs to the main branch, not this one');
  annex.forEach((slot) => assert.equal(slot.branch_id, 'br-annex'));
});

test('the organisation-wide view merges the same start, and remembers both branches', () => {
  const merged = slotsForDate(SCHEDULES, DAY).filter((s) => s.start === '09:00');
  assert.equal(merged.length, 1, 'one cell per start keeps the grid shape');
  assert.equal(merged[0].branch_id, 'br-main', 'the first publisher is the default');
  assert.deepEqual(merged[0].branch_ids, ['br-main', 'br-annex'],
    'both branches are recorded, so the dialog can book the one it is scoped to');
  assert.equal(merged[0].capacity, 4, 'capacity is still the larger of the two');
});

test('the templates the grid reads are unaffected by the branch scoping', () => {
  const pairs = templatesForDate([SCHEDULES[0]], DAY);
  assert.equal(pairs.length, 1);
  assert.equal(pairs[0].schedule.branch_id, 'br-main');
});


test('the page scopes doctors to the branch on screen and never falls back to all', () => {
  assert.match(page, /const branchContext = String\(\(query && query\.branch_id\) \|\| \(user && user\.branch_id\) \|\| ''\)/,
    'the branch filter wins, then the token\'s own branch');
  assert.match(page, /'\/api\/v1\/doctors'[\s\S]{0,120}?branch_id=' \+ encodeURIComponent\(branchContext\)/,
    'the directory request carries the branch');
  assert.doesNotMatch(page, /return apiFetch\('\/api\/v1\/doctors'\)\.then\(\(all\) => setDoctors/,
    'the branchless "offer everybody" fallback is gone');
  assert.doesNotMatch(page, /import[^;\n]*getActiveBranch/,
    'the shell\'s selected branch must not silently narrow an "all branches" view');
});

test('the grid, the slot picker and the click-to-book path all use branch schedules', () => {
  assert.match(page, /const branchSchedules = React\.useMemo\(/, 'one scoped derivation');
  assert.match(page, /schedules=\{scopedSchedules\}/);
  assert.match(page, /slotsForBooking\(\{ schedules: branchSchedules,/,
    'the dialog lists only the branch\'s slots');
  assert.match(page, /slotsForDate\(branchSchedules\.filter\(\(s\) => s\.doctor_id === chosen\), date\)/,
    'a clicked cell books the branch that published it');
});

test('the booking request names the branch, and a picked slot keeps it', () => {
  assert.match(page, /branch_id: book\.branchId \|\| branchContext \|\| '',/,
    'the POST body carries the branch the operator was looking at');
  assert.match(page, /branchId: s\.branch_id \|\| book\.branchId,/,
    'a slot button overrides it with the branch that published the slot');
});

test('the server takes the branch from the request and enforces it', () => {
  assert.match(backend, /class AppointmentCreate\(BaseModel\):[\s\S]{0,600}?branch_id: Optional\[str\] = None/,
    'the contract declares the branch');
  assert.match(backend, /if requested_branch is not None and not _may_book_branch\(auth, requested_branch\):\s*\n\s+raise HTTPException\(404, "branch not found"\)/,
    'a branch the token may not book into fails closed as 404, not 403');
  assert.match(backend, /strict_branch=bool\(requested_branch\)/,
    'only a branch the caller named is strict — the Q4 cross-branch grant books '
    + 'into a branch nobody named, and older clients send no field at all');
  assert.match(backend, /if schedule is None and not strict_branch:/,
    'the cross-branch schedule fallback is gated, not silently available');
  assert.match(backend, /if strict_branch and schedule is None and clinic is None:\s*\n\s+raise HTTPException\(\s*\n\s+422, "doctor_not_at_branch:/,
    'an empty branch answers honestly instead of borrowing another branch');
});

test('the branch unknown here is a refusal with words, not a server sentence', () => {
  const err = { status: 422, body: 'doctor_not_at_branch: this doctor has no '
    + 'published schedule at the selected branch on that date — pick another '
    + 'doctor or branch' };
  assert.equal(refusalCode(err), 'branchNoSchedule');
  const key = 'apt' + REFUSAL_KEYS.branchNoSchedule.charAt(0).toUpperCase()
    + REFUSAL_KEYS.branchNoSchedule.slice(1);
  assert.ok(DICT.bn[key] && DICT.bn[key].trim(), `${key} must be defined in Bangla`);
  assert.ok(DICT.en[key] && DICT.en[key].trim(), `${key} must be defined in English`);
});
