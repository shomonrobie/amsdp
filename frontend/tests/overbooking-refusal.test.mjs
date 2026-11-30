/* Controlled overbooking refusals — MP-13 / BR §22.8.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 *
 * BR §22.8 requires a *clear explanation* when overbooking is disabled or its
 * limit is reached.  The appointment service answers three distinct prefixes;
 * each must reach the receptionist as its own sentence with its own next step,
 * because "choose another slot" and "ask an administrator to raise the limit"
 * are different instructions.  Proved: the mapping and the dictionary entries.
 * Not proved: how the dialog renders — no browser run was performed.
 */
import test from 'node:test';
import assert from 'node:assert/strict';

import { refusalCode, REFUSAL_KEYS } from '../lib/calendar/booking.js';
import { DICT } from '../lib/i18n.js';

/** An error shaped exactly as `lib/auth.apiFetch` builds it. */
const refusal = (status, detail) =>
  Object.assign(new Error(String(detail)), { status, body: detail });

const aptKey = (k) => 'apt' + String(k).charAt(0).toUpperCase() + String(k).slice(1);

test('a disabled organization reads as its own refusal', () => {
  const code = refusalCode(refusal(422,
    'overbooking_disabled: this slot is full (capacity 1) and this organization '
    + 'has not enabled overbooking — choose another slot, or ask an administrator '
    + 'to enable a bounded allowance'));
  assert.equal(code, 'overbookDisabled');
  assert.notEqual(code, 'slotFull');
});

test('an out-of-scope override reads as its own refusal', () => {
  assert.equal(refusalCode(refusal(422,
    'overbooking_not_in_scope: the slot is full (capacity 2) and overbooking is '
    + 'not permitted for this doctor — choose another slot, or ask an '
    + 'administrator to widen the policy')), 'overbookScope');
});

test('an exhausted allowance reads as its own refusal', () => {
  assert.equal(refusalCode(refusal(422,
    'overbook_limit: the slot is full (capacity 1) and the overbooking allowance '
    + 'of 1 patient(s) is also used (2 booked) — reject this booking or ask an '
    + 'administrator to raise the limit')), 'overbookLimit');
});

test('a plain full slot still reads as a plain full slot', () => {
  assert.equal(refusalCode(refusal(422,
    'slot_full: capacity 4 reached for the 09:00–09:15 slot (3 booked, 0 free) '
    + '— choose another slot')), 'slotFull');
});

test('missing the capability is a permission answer, not a capacity one', () => {
  assert.equal(refusalCode(refusal(403,
    "appointment.overbook is required to booking beyond the slot's capacity")),
    'forbidden');
});

test('every overbooking refusal has a Bangla and an English sentence', () => {
  for (const code of ['overbookLimit', 'overbookDisabled', 'overbookScope']) {
    const key = aptKey(REFUSAL_KEYS[code]);
    for (const lang of ['bn', 'en']) {
      assert.ok(DICT[lang][key], `${lang} is missing ${key}`);
      assert.ok(DICT[lang][key].trim().length > 20,
                `${key} must be a sentence with a next step`);
    }
    assert.notEqual(DICT.bn[key], DICT.en[key], `${key} must be translated`);
  }
});
