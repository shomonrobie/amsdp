/* VS-14 — the date, the time, the amount and the remembered language.
 *
 * Three things are asserted here that the screens depend on:
 *
 *   1. the language choice is remembered across a browser restart (it used to
 *      live in `sessionStorage` only, so it was forgotten every morning);
 *   2. an unknown or unreadable stored value degrades to Bangla, never to a
 *      crash and never to a half-translated screen;
 *   3. a date, a clock time and a taka amount are printed in the same form on
 *      the server and in the browser — `fmtDate` no longer goes through
 *      `Intl`, whose ICU data can differ between Node and the browser and
 *      print Bangla digits on one and Latin digits on the other.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';

import {
  DICT, t, tIn, getLocale, setLocale, subscribeLocale,
  localizeDigits, fmtNumber, fmtCurrency, fmtDate, fmtTime, LOCALE_STORAGE_KEY,
} from '../lib/i18n.js';

/** A storage with the two methods the locale code uses. */
function storage(initial = {}) {
  const map = new Map(Object.entries(initial));
  return {
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => { map.set(k, String(v)); },
    removeItem: (k) => { map.delete(k); },
    dump: () => Object.fromEntries(map),
  };
}

/** Run `fn` with a fake browser whose two stores are the ones given. */
function withBrowser(session, local, fn) {
  const previous = globalThis.window;
  globalThis.window = { sessionStorage: session, localStorage: local };
  try {
    return fn();
  } finally {
    if (previous === undefined) delete globalThis.window;
    else globalThis.window = previous;
  }
}

const BANGLA_DIGITS = /[০-৯]/;

test('the language is a preference: it survives closing the browser', () => {
  const session = storage();
  const local = storage();
  withBrowser(session, local, () => {
    setLocale('en');
    assert.equal(getLocale(), 'en');
    assert.equal(local.dump()[LOCALE_STORAGE_KEY], 'en');
    assert.equal(session.dump()[LOCALE_STORAGE_KEY], 'en');
  });

  // A new tab, tomorrow: the session is empty, only the preference is left.
  withBrowser(storage(), storage(local.dump()), () => {
    assert.equal(getLocale(), 'en');
    assert.equal(t('cancelQueueTitle'), DICT.en.cancelQueueTitle);
  });
});

test('without a stored preference the screen is Bangla — the server default', () => {
  assert.equal(getLocale(), 'bn');              // no window at all (SSR)
  withBrowser(storage(), storage(), () => {
    assert.equal(getLocale(), 'bn');
    assert.equal(tIn('bn', 'clearSearch'), DICT.bn.clearSearch);
  });
});

test('an unknown locale is refused, not stored and not rendered', () => {
  const session = storage();
  const local = storage();
  withBrowser(session, local, () => {
    setLocale('fr');
    assert.equal(getLocale(), 'bn');
    assert.deepEqual(local.dump(), {});
  });
  // A store that was filled by something else is ignored rather than trusted.
  withBrowser(storage(), storage({ [LOCALE_STORAGE_KEY]: 'klingon' }), () => {
    assert.equal(getLocale(), 'bn');
  });
});

test('storage that throws (private mode, full quota) cannot break the page', () => {
  const broken = {
    getItem: () => { throw new Error('SecurityError'); },
    setItem: () => { throw new Error('QuotaExceededError'); },
  };
  withBrowser(broken, broken, () => {
    assert.equal(getLocale(), 'bn');
    assert.doesNotThrow(() => setLocale('en'));
    assert.equal(getLocale(), 'bn');
  });
});

test('a locale change notifies each subscriber once, and only on a real change', () => {
  const calls = [];
  let unsubscribe = () => {};
  withBrowser(storage(), storage(), () => {
    unsubscribe = subscribeLocale((l) => calls.push(l));
    setLocale('en');
    setLocale('en');
    setLocale('bn');
    assert.deepEqual(calls, ['en', 'bn']);
  });
  unsubscribe();
  withBrowser(storage(), storage(), () => setLocale('en'));
  assert.deepEqual(calls, ['en', 'bn'], 'an unsubscribed listener is not called again');
});

test('digits follow the locale; everything that is not a digit is left alone', () => {
  assert.equal(localizeDigits('2026-01-05', 'bn'), '২০২৬-০১-০৫');
  assert.equal(localizeDigits('2026-01-05', 'en'), '2026-01-05');
  assert.equal(localizeDigits('7', 'bn'), '৭');
  assert.equal(localizeDigits('', 'bn'), '');
  assert.equal(localizeDigits(null, 'bn'), '');
  assert.equal(localizeDigits('রুম ১২', 'bn'), 'রুম ১২');
});

test('numbers group the way each language groups them', () => {
  assert.equal(fmtNumber(123456, 'en'), '123,456');
  assert.equal(fmtNumber(123456, 'bn'), '১,২৩,৪৫৬');   // South Asian 2-2-3
  assert.equal(fmtNumber(1234.5, 'en'), '1,234.5');
  assert.equal(fmtNumber(1234.5, 'bn'), '১,২৩৪.৫');
  assert.equal(fmtNumber(1200, 'en'), '1,200', 'trailing zeros of a whole number stay');
  assert.equal(fmtNumber(0, 'en'), '0');
  assert.equal(fmtNumber(0, 'bn'), '০');
  assert.equal(fmtNumber(-1500, 'en'), '-1,500');
  assert.equal(fmtNumber(null), '');
  assert.equal(fmtNumber(''), '');
  assert.equal(fmtNumber('not a number'), '');
});

test('a taka amount is printed from minor units, in the locale currency convention', () => {
  assert.equal(fmtCurrency(125000, 'en'), 'Tk 1,250.00');
  assert.equal(fmtCurrency(125000, 'bn'), '৳ ১,২৫০.০০');
  assert.equal(fmtCurrency(0, 'en'), 'Tk 0.00');
  assert.equal(fmtCurrency(0, 'bn'), '৳ ০.০০');
  assert.equal(fmtCurrency(500, 'en'), 'Tk 5.00');
  assert.equal(fmtCurrency(12000000, 'bn'), '৳ ১,২০,০০০.০০');   // 1,20,000 = a lakh
  // Not money this system records: refused rather than formatted into nonsense.
  assert.equal(fmtCurrency(-1, 'en'), '');
  assert.equal(fmtCurrency(12.5, 'en'), '');
  assert.equal(fmtCurrency(null, 'en'), '');
  assert.equal(fmtCurrency('abc', 'en'), '');
});

/* A local `Date` is turned into an ISO string so the test says what it means in
 * every time zone the suite might run in. */
const local = (y, m, d, hh = 9, mm = 7) => new Date(y, m - 1, d, hh, mm).toISOString();

test('a date is written in each language’s own month names and digits', () => {
  const iso = local(2026, 1, 5);
  assert.equal(fmtDate(iso, 'en'), '5 Jan 2026');
  assert.equal(fmtDate(iso, 'bn'), '৫ জানুয়ারি ২০২৬');
  assert.equal(fmtDate(local(2026, 12, 31), 'bn'), '৩১ ডিসেম্বর ২০২৬');
  assert.equal(fmtDate(local(2026, 12, 31), 'en'), '31 Dec 2026');
  assert.ok(!/[0-9]/.test(fmtDate(iso, 'bn')), 'a Bangla date carries no Latin digit');
  assert.equal(fmtDate(''), '');
  assert.equal(fmtDate(null), '');
  assert.equal(fmtDate('not a date'), 'not a date', 'an unparseable value is echoed, not invented');
});

test('a clock time is 24-hour and in the locale’s digits', () => {
  const iso = local(2026, 3, 9, 9, 7);
  assert.equal(fmtTime(iso, 'en'), '09:07');
  assert.equal(fmtTime(iso, 'bn'), '০৯:০৭');
  assert.equal(fmtTime(local(2026, 3, 9, 17, 45), 'en'), '17:45');
  assert.equal(fmtTime(local(2026, 3, 9, 17, 45), 'bn'), '১৭:৪৫');
  assert.equal(fmtTime(''), '');
  assert.equal(fmtTime('not a time'), 'not a time');
});

test('the formatting helpers take the language explicitly, so SSR and the browser agree', () => {
  const iso = local(2026, 6, 15, 14, 30);
  // Same input, two runtimes: the value depends on the argument, not on a store.
  withBrowser(storage({ locale: 'en' }), storage({ locale: 'en' }), () => {
    assert.equal(fmtDate(iso), '15 Jun 2026');
    assert.equal(fmtDate(iso, 'bn'), '১৫ জুন ২০২৬');
    assert.equal(fmtTime(iso), '14:30');
    assert.equal(fmtCurrency(250000), 'Tk 2,500.00');
    assert.equal(fmtCurrency(250000, 'bn'), '৳ ২,৫০০.০০');
  });
});

test('the dictionary and the formatters agree about which digits are Bangla', () => {
  // A price shown on a Bangla screen must not mix a Bangla label with a Latin amount.
  assert.match(fmtCurrency(250000, 'bn'), BANGLA_DIGITS);
  assert.doesNotMatch(fmtCurrency(250000, 'en'), BANGLA_DIGITS);
  assert.match(fmtNumber(1234, 'bn'), BANGLA_DIGITS);
  assert.doesNotMatch(fmtNumber(1234, 'en'), BANGLA_DIGITS);
});
