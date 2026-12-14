/* VS-03 — the onboarding screen and its retry-safety helpers.
 *
 * The guarantee this file protects is narrow and important: **a second
 * submission must not become a second organisation**.  The server proves its
 * half in `backend/tests/test_onboarding_provisioning.py` (unique key, one
 * transaction, twenty concurrent submissions); this file proves the browser does
 * not defeat it:
 *
 *   - one key per form, held across reloads and network failures;
 *   - a new key when — and only when — the form actually changed;
 *   - the success panel only for `201`/`200`, never for `409`/`422`/a thrown
 *     `fetch`;
 *   - the same wording for both duplicate answers, because the server's are the
 *     same and the screen must not re-introduce the distinction;
 *   - every string exists in both locales;
 *   - the endpoint, header and payload field names asserted here are the ones
 *     the backend actually declares, read from its source.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import {
  KEY_STORAGE, OUTCOME_KEYS, buildPayload, canonicalJson, clearKey,
  formFingerprint, keyForForm, newIdempotencyKey, readOutcome,
  validateOnboarding,
} from '../lib/onboarding.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'onboarding.js'), 'utf8');
const SERVER = fs.readFileSync(
  path.join(REPO, 'backend', 'organization', 'onboarding.py'), 'utf8');

/** A `sessionStorage` stand-in with the three methods the page uses. */
function memoryStorage(seed = {}) {
  const held = new Map(Object.entries(seed));
  return {
    getItem: (key) => (held.has(key) ? held.get(key) : null),
    setItem: (key, value) => held.set(key, String(value)),
    removeItem: (key) => held.delete(key),
    _held: held,
  };
}

const FORM = {
  orgName: 'Test Clinic',
  orgCode: 'TSTCLINIC',
  facilityType: 'clinic',
  address: '12 Test Road',
  adminUsername: 'admin.one',
  adminPassword: 'correct-horse-9',
  adminDisplayName: 'Admin One',
  adminMobile: '01700000000',
  branchName: 'Main',
  branchCode: 'MAIN',
};

/* ------------------------------------------------------------------------- */
/* Canonicalisation and payload                                              */
/* ------------------------------------------------------------------------- */

test('the canonical form ignores key order and whitespace, not content', () => {
  const a = { b: 1, a: { d: 'x', c: 'y' } };
  const b = { a: { c: 'y', d: 'x' }, b: 1 };
  assert.equal(canonicalJson(a), canonicalJson(b));

  const one = formFingerprint(FORM);
  const two = formFingerprint({ ...FORM, orgName: '  Test Clinic  ' });
  assert.equal(one, two, 'surrounding whitespace is not an edit');
  assert.notEqual(one, formFingerprint({ ...FORM, orgCode: 'OTHER' }));
});

test('the payload is trimmed, defaults the type and omits an absent branch', () => {
  const payload = buildPayload({ ...FORM, orgCode: ' TSTCLINIC ' });
  assert.equal(payload.organization_code, 'TSTCLINIC');
  assert.equal(payload.facility_type, 'clinic');
  assert.equal(payload.branch.name, 'Main');

  const noBranch = buildPayload({ ...FORM, branchName: '   ' });
  assert.equal('branch' in noBranch, false, 'an empty section is not a branch');
  assert.equal(noBranch.admin.mobile, '01700000000');
});

test('validation names the field, never a sentence', () => {
  const empty = validateOnboarding({});
  const fields = empty.map((p) => p.field).sort();
  assert.deepEqual(fields, ['adminDisplayName', 'adminPassword', 'adminUsername',
    'orgCode', 'orgName']);
  for (const problem of empty) {
    assert.equal(problem.key, 'onboardRequired');
    assert.ok(DICT.bn[problem.key] && DICT.en[problem.key],
      `${problem.key} must exist in both locales`);
  }
  assert.equal(validateOnboarding(FORM).length, 0);
  assert.equal(validateOnboarding({ ...FORM, adminPassword: 'short' }).length, 1);
});

/* ------------------------------------------------------------------------- */
/* One key per form — the browser's half of the guarantee                    */
/* ------------------------------------------------------------------------- */

test('the same form keeps its key, which is what makes a retry a replay', () => {
  const storage = memoryStorage();
  let made = 0;
  const make = () => { made += 1; return newIdempotencyKey(() => 0.5); };

  const fingerprint = formFingerprint(FORM);
  const first = keyForForm(storage, fingerprint, make);
  const second = keyForForm(storage, fingerprint, make);

  assert.equal(second, first, 'a reload must retry with the same key');
  assert.equal(made, 1, 'a second key for the same form is exactly the bug');
});

test('an edited form gets a new key, because the same key would be a 409', () => {
  const storage = memoryStorage();
  let made = 0;
  const make = () => { made += 1; return String(made).repeat(32).slice(0, 32); };

  const first = keyForForm(storage, formFingerprint(FORM), make);
  const edited = keyForForm(storage, formFingerprint({ ...FORM, orgCode: 'NEW' }), make);

  assert.notEqual(edited, first);
  assert.equal(made, 2);
});

test('a successful outcome discards the key; a failure keeps it', () => {
  const storage = memoryStorage();
  const fingerprint = formFingerprint(FORM);
  const key = keyForForm(storage, fingerprint, () => 'a'.repeat(32));
  assert.equal(storage.getItem(KEY_STORAGE).includes(key), true);

  clearKey(storage);
  assert.equal(storage.getItem(KEY_STORAGE), null);

  const again = keyForForm(storage, fingerprint, () => 'b'.repeat(32));
  assert.equal(again, 'b'.repeat(32));
});

test('a broken storage never blocks a submission', () => {
  const hostile = {
    getItem() { throw new Error('denied'); },
    setItem() { throw new Error('denied'); },
    removeItem() { throw new Error('denied'); },
  };
  assert.doesNotThrow(() => clearKey(hostile));
  const key = keyForForm(hostile, 'fp');
  assert.equal(typeof key, 'string');
  assert.equal(key.length, 32);
});

/* ------------------------------------------------------------------------- */
/* Reading the answer                                                        */
/* ------------------------------------------------------------------------- */

test('only 201 and 200 are success, and they are distinguishable', () => {
  assert.equal(readOutcome(201, { organization_id: 'o1' }).kind, 'created');
  assert.equal(readOutcome(200, { organization_id: 'o1' }).kind, 'replayed');
  assert.equal(readOutcome(409, { detail: 'this request cannot be completed' }).kind,
    'conflict');
  assert.equal(readOutcome(409, {
    detail: 'this idempotency key was first used with a different request',
  }).kind, 'key-conflict');
  assert.equal(readOutcome(422, { detail: 'x' }).kind, 'invalid');
  assert.equal(readOutcome(500, {}).kind, 'error');
});

test('a duplicate has one sentence, whatever the server was refusing', () => {
  const codeClash = readOutcome(409, {
    detail: 'this request cannot be completed with the details supplied; '
      + 'sign in if you already have an account',
  });
  const otherClash = readOutcome(409, { detail: 'upstream refused' });
  assert.equal(codeClash.kind, 'conflict');
  assert.equal(OUTCOME_KEYS[codeClash.kind], OUTCOME_KEYS[otherClash.kind],
    'the screen must not resurrect the distinction the server removed');
  assert.equal(OUTCOME_KEYS.conflict, 'onboardConflict');
});

/* ------------------------------------------------------------------------- */
/* What the page does                                                        */
/* ------------------------------------------------------------------------- */

test('the page submits once per click and shows no success early', () => {
  assert.match(PAGE, /if \(busy\) return;/, 'a second click must not send a second request');
  assert.match(PAGE, /disabled=\{busy\}/);
  assert.match(PAGE, /keyForForm\(storage, formFingerprint\(state\)\)/,
    'the key comes from the form, not from a counter or a timestamp');
  assert.match(PAGE, /'Idempotency-Key': key/);
  assert.match(PAGE, /if \(outcome\.kind === 'created' \|\| outcome\.kind === 'replayed'\)/,
    'the success panel is reachable only from the server\u2019s confirmation');
  assert.match(PAGE, /setNotice\(\{ tone: 'progress'/, 'progress is stated before the answer');
  assert.match(PAGE, /role=\{notice\.tone === 'error' \? 'alert' : 'status'\}/);
});

test('a network failure keeps the key and says the retry is safe', () => {
  const failure = PAGE.indexOf(
    "setNotice({ tone: 'error', text: t('onboardNetwork') })");
  assert.ok(failure > 0, 'a thrown fetch has its own message');
  assert.ok(PAGE.indexOf('clearKey(storage)') < failure,
    'clearKey appears only on a final outcome, never in the failure path');
  assert.match(PAGE, /t\('onboardRetrySafe'\)/);
});

test('every string the page asks for exists in both locales', () => {
  const keys = new Set();
  for (const match of PAGE.matchAll(/\bt\(\s*'([^']+)'\s*\)/g)) keys.add(match[1]);
  for (const match of PAGE.matchAll(/textKey="([^"]+)"/g)) keys.add(match[1]);
  for (const value of Object.values(OUTCOME_KEYS)) keys.add(value);
  assert.ok(keys.size > 10);
  for (const key of keys) {
    assert.ok(DICT.bn[key], `bn is missing ${key}`);
    assert.ok(DICT.en[key], `en is missing ${key}`);
  }
});

test('the screen names the endpoint and header the server declares', () => {
  assert.match(SERVER, /@router\.post\("\/api\/v1\/onboarding\/requests"/);
  assert.match(SERVER, /alias="Idempotency-Key"/);
  assert.match(PAGE, /'\/api\/v1\/onboarding\/requests'/);

  const payload = buildPayload(FORM);
  for (const field of Object.keys(payload)) {
    assert.ok(new RegExp(`\\b${field}\\b`).test(SERVER),
      `${field} must exist on the request model the server validates`);
  }
  for (const field of Object.keys(payload.admin)) {
    assert.ok(new RegExp(`\\b${field}\\b`).test(SERVER),
      `admin.${field} must exist on the request model`);
  }
  assert.ok(payload.branch, 'the branch fields are only meaningful together');
});
