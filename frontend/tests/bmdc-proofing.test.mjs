/* VS-06 — BMDC proofing on the doctor screen.
 *
 * The server owns the rule (`backend/doctor/verification.py`): the form helper
 * in `lib/facility.js` is a mirror so an obviously malformed number does not
 * make a round trip, and the screen shows the API's own message when the
 * server refuses (the mirror is never the boundary).
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  BMDC_MIN_LEN, BMDC_MAX_LEN, normalizeBmdcNumber,
} from '../lib/facility.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const DOCTORS = read('pages', 'doctors.js');
const BACKEND = read('..', 'backend', 'doctor', 'verification.py');

test('blank stays blank and a valid number is canonical upper-case', () => {
  assert.equal(normalizeBmdcNumber(''), '');
  assert.equal(normalizeBmdcNumber('   '), '');
  assert.equal(normalizeBmdcNumber(null), '');
  assert.equal(normalizeBmdcNumber(undefined), '');
  assert.equal(normalizeBmdcNumber('  bmdc-a-12345  '), 'BMDC-A-12345');
  assert.equal(normalizeBmdcNumber('a-12345'), 'A-12345');
  assert.equal(normalizeBmdcNumber('41235'), '41235');
});

test('malformed numbers are refused, matching the backend rule', () => {
  for (const bad of ['A', 'AB--12', '12 34', '-----', 'ABCDEF',
    'BMDC-1234-5678-9012-3456-7890-1', '-12345', '12345-', 'A/B']) {
    assert.equal(normalizeBmdcNumber(bad), null, bad);
  }
  assert.equal(BMDC_MIN_LEN, 3);
  assert.equal(BMDC_MAX_LEN, 30);
  assert.equal(normalizeBmdcNumber('A1B'), 'A1B');
  assert.equal(normalizeBmdcNumber('A'.repeat(BMDC_MAX_LEN)), null);
  assert.equal(normalizeBmdcNumber('1'.repeat(BMDC_MAX_LEN)),
    '1'.repeat(BMDC_MAX_LEN));
});

test('the mirror repeats the backend bounds rather than inventing its own', () => {
  assert.match(BACKEND, /BMDC_MIN_LEN = 3/);
  assert.match(BACKEND, /BMDC_MAX_LEN = 30/);
  assert.match(BACKEND, /r"\^\[A-Z0-9\]\[A-Z0-9-\]\*\[A-Z0-9\]\$"/);
  assert.match(BACKEND, /performs_lookup = False/);
});

test('the doctor form validates, normalises and sends the evidence field', () => {
  assert.match(DOCTORS, /normalizeBmdcNumber/);
  assert.match(DOCTORS, /problems\.registration_number = t\('invalidBmdc'\)/);
  assert.match(DOCTORS, /registration_number: registrationNumber/);
  assert.match(DOCTORS, /evidence_ref: verify\.evidence_ref/);
  assert.match(DOCTORS, /formErrors\.registration_number/);
});

test('both locales name the new messages', () => {
  for (const locale of ['bn', 'en']) {
    assert.ok(DICT[locale].invalidBmdc, locale + ': invalidBmdc');
    assert.ok(DICT[locale].bmdcEvidenceRef, locale + ': bmdcEvidenceRef');
    assert.ok(DICT[locale].bmdcNote, locale + ': bmdcNote');
  }
});
