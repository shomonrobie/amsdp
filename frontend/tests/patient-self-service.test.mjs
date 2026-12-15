/* VS-09 — patient self-service frontend contract.
 *
 * Pins the bilingual keys, the mobile-first controls and the reverse-proxy
 * routing: patient discovery/booking go to the appointment service (where the
 * shared booking write path lives), while login and own-profile stay on the
 * patient service.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import { firstMatch, matches } from './rewrite-table.mjs';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const PAGE = fs.readFileSync(path.join(FE, 'pages', 'patient', 'index.js'), 'utf8');
const rewrites = await require('../next.config.js').rewrites();

test('every VS-09 key exists in Bangla and English', () => {
  for (const key of [
    'patientTitle', 'patientLogin', 'patientDoctors', 'patientAvailability',
    'patientBook', 'patientAppointments', 'patientCancel',
    'patientCancelPolicy', 'patientLoginUnavailable',
  ]) {
    assert.ok(DICT.bn[key], `bn missing ${key}`);
    assert.ok(DICT.en[key], `en missing ${key}`);
    assert.notEqual(DICT.bn[key], key);
  }
});

test('the patient page uses the shared dictionary and mobile-first controls', () => {
  assert.match(PAGE, /tIn\(locale,\s*key\)/);
  assert.doesNotMatch(PAGE, /const\s+L\s*=\s*\{\s*bn:/);
  for (const key of ['patientDoctors', 'patientBook', 'patientAppointments',
                     'patientCancelPolicyText']) {
    assert.match(PAGE, new RegExp(`L\\('${key}'\\)`), key);
  }
  assert.match(PAGE, /min-h-\[44px\]/);
  assert.match(PAGE, /role="alert"/);
  assert.match(PAGE, /aria-live="polite"/);
  assert.match(PAGE, /setLocale\('bn'\)/);
  assert.match(PAGE, /setLocale\('en'\)/);
});

test('patient API paths are proxied to the right service, specific first', () => {
  const cases = [
    ['/api/v1/self/doctors', 'appointment:8005'],
    ['/api/v1/self/doctors/doc-1/availability', 'appointment:8005'],
    ['/api/v1/self/appointments', 'appointment:8005'],
    ['/api/v1/self/appointments/a-1/cancel', 'appointment:8005'],
    ['/api/v1/self/login', 'patient:8002'],
    ['/api/v1/self/me', 'patient:8002'],
  ];
  for (const [target, service] of cases) {
    const rule = firstMatch(rewrites, target);
    assert.ok(rule, `no rewrite for ${target}`);
    assert.equal(rule.destination.split('/')[2], service, target);
  }
});

test('the patient page itself is not captured by an API rewrite', () => {
  const apiRules = rewrites.filter((rule) => rule.source.startsWith('/api/'));
  assert.equal(apiRules.some((rule) => matches(rule.source, '/patient')), false);
  assert.equal(apiRules.some((rule) => matches(rule.source, '/patient/')), false);
});
