/* O-P3A6-22 — a language switch has to reach the screen that is already open.
 *
 * `lib/i18n.js` `setLocale` wrote sessionStorage and notified nobody, and
 * `AppShell` kept its own copy in local state, so the voice-pack screens kept the
 * language they mounted with: the operator switched to English and the page stayed
 * Bangla until they navigated. The server's own problem codes were also printed
 * raw, in English, inside an otherwise translated list.
 *
 * This file guards the three parts of the fix:
 *
 *   1. `setLocale` notifies subscribers, once, and only on a real change;
 *   2. `useLocale()` subscribes through `useSyncExternalStore`, so a page that
 *      renders `t()` re-renders in place (and the server snapshot stays the
 *      default locale, so hydration cannot mismatch);
 *   3. the voice-pack screens ask for the locale and translate problem codes.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { getLocale, setLocale, subscribeLocale } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (rel) => fs.readFileSync(path.join(FE, rel), 'utf8');

/** The browser pieces `i18n.js` guards on, faked for one test at a time. */
function withSession(run) {
  const store = new Map();
  const previous = { window: globalThis.window, sessionStorage: globalThis.sessionStorage };
  globalThis.window = globalThis;
  globalThis.sessionStorage = {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => { store.set(k, String(v)); },
    removeItem: (k) => { store.delete(k); },
    clear: () => { store.clear(); },
  };
  try {
    return run(store);
  } finally {
    if (previous.window === undefined) delete globalThis.window;
    else globalThis.window = previous.window;
    if (previous.sessionStorage === undefined) delete globalThis.sessionStorage;
    else globalThis.sessionStorage = previous.sessionStorage;
  }
}

test('the session locale is the default locale until one is chosen', () => {
  assert.equal(getLocale(), 'bn', 'without a browser the default is Bangla');
  withSession(() => {
    assert.equal(getLocale(), 'bn', 'an unset session falls back to Bangla');
    setLocale('en');
    assert.equal(getLocale(), 'en');
  });
});

test('setLocale notifies subscribers once, and only on a real change', () => {
  withSession(() => {
    const seen = [];
    const off = subscribeLocale((l) => seen.push(l));
    setLocale('en');
    assert.deepEqual(seen, ['en'], 'a real change notifies once');
    setLocale('en');
    assert.deepEqual(seen, ['en'], 'setting the same locale again is silent');
    setLocale('bn');
    assert.deepEqual(seen, ['en', 'bn'], 'switching back notifies too');
    off();
    setLocale('en');
    assert.deepEqual(seen, ['en', 'bn'], 'an unsubscribed listener is not called');
  });
});

test('a listener that throws does not stop the others', () => {
  withSession(() => {
    const seen = [];
    const offBad = subscribeLocale(() => { throw new Error('boom'); });
    const offGood = subscribeLocale((l) => seen.push(l));
    setLocale('en');
    assert.deepEqual(seen, ['en']);
    offBad(); offGood();
  });
});

test('useLocale subscribes to the same store, with a server snapshot', () => {
  const src = read('lib/use-locale.js');
  assert.match(src, /useSyncExternalStore\(subscribeLocale, getLocale, serverLocale\)/,
    'the hook reads the one locale store, not a copy of it');
  assert.match(src, /function serverLocale\(\) \{\s*\n\s*return 'bn';/,
    'the server snapshot is the default locale, so hydration cannot mismatch');
});

test('the voice-pack screen asks for the locale and translates problem codes', () => {
  const pageSrc = read('pages/voice-packs.js');
  assert.match(pageSrc, /import \{ useLocale \} from '\.\.\/lib\/use-locale';/);
  assert.match(pageSrc, /useLocale\(\);/, 'the page re-renders when the language changes');
  assert.match(pageSrc, /t\(problemLabel\(p\)\)/, 'server problem codes are translated');
  assert.doesNotMatch(pageSrc, /\.map\(\(p\) => <li key=\{p\}>\{p\}<\/li>\)/,
    'no raw problem code is printed as the caption');
});

test('the upload form was already translated, and stays so', () => {
  const form = read('components/voice-packs/PackUploadForm.js');
  assert.match(form, /t\(problemLabel\(p\)\)/);
  assert.match(form, /t\(ROLE_LABELS\[role\]\)/);
  assert.doesNotMatch(form, /label="[A-Z][a-z]+ [a-z]+/, 'no hardcoded English label');
});
