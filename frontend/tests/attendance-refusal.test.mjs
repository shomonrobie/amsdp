/* No-show and late-cancellation refusals — MP-14 / MP-15 (BR §20–§21, §19).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 *
 * Three refusals that must not read as a generic failure:
 *   * too early to confirm a no-show (BR §20.2/§20.4) — wait, or cancel;
 *   * a no-show that does not apply (BR §20.3/§20.5) — the patient is present;
 *   * a cancellation inside the facility's deadline (BR §19.4) — needs permission.
 * Proved: the mapping and both languages. Not proved: how the dialog renders.
 */
import test from 'node:test';
import assert from 'node:assert/strict';

import { refusalCode, REFUSAL_KEYS } from '../lib/calendar/booking.js';
import { DICT } from '../lib/i18n.js';

const refusal = (status, detail) =>
  Object.assign(new Error(String(detail)), { status, body: detail });

const aptKey = (k) => 'apt' + String(k).charAt(0).toUpperCase() + String(k).slice(1);

test('confirming a no-show before the grace reads as its own refusal', () => {
  assert.equal(refusalCode(refusal(422,
    'no_show_too_early: the no-show grace period of 15 minute(s) after the '
    + 'scheduled time has not elapsed (4 minute(s) past it, 11 to go)')), 
    'noShowTooEarly');
});

test('a no-show that does not apply reads as its own refusal', () => {
  assert.equal(refusalCode(refusal(422,
    'no_show_not_applicable: the patient is already checked in')), 
    'noShowNotApplicable');
});

test('a late cancellation reads as a permission answer, not a capacity one', () => {
  const code = refusalCode(refusal(403,
    "late_cancellation_requires_capability: this facility's cancellation deadline "
    + 'is 60 minute(s) before the appointment and it starts in 15 minute(s) — a '
    + 'late cancellation needs appointment.cancel_late as well as a reason'));
  assert.equal(code, 'lateCancellation');
  assert.notEqual(code, 'forbidden');
  assert.notEqual(code, 'slotFull');
});

test('each of the three has a sentence in both languages', () => {
  for (const code of ['noShowTooEarly', 'noShowNotApplicable',
                      'lateCancellation']) {
    const key = aptKey(REFUSAL_KEYS[code]);
    for (const lang of ['bn', 'en']) {
      assert.ok(DICT[lang][key], `${lang} is missing ${key}`);
      assert.ok(DICT[lang][key].trim().length > 20, `${key} must be a sentence`);
    }
    assert.notEqual(DICT.bn[key], DICT.en[key], `${key} must be translated`);
  }
});
