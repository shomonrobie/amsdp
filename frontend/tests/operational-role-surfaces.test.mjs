/* VS-05 — operational role surfaces: the client-side decisions.
 *
 * What is pinned:
 *  - the permission mirror carries the two new assisting roles, and neither
 *    holds a clinical-record capability on either side (`POB-08`);
 *  - reception disabled (`POB-05`) withholds every receptionist capability in
 *    the mirror and empties the receptionist landing surface — the server
 *    refuses the capability regardless (`AuthContext.has_capability`);
 *  - each operational role has exactly one landing surface (`VS-05` P11).
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';

import { ROLE_PERMISSIONS, hasPermission } from '../lib/auth.js';
import { DICT } from '../lib/i18n.js';
import { landingFor, landingPathFor, ROLE_SURFACES } from '../lib/role-surface.js';
import { ROLE_KEYS } from '../lib/staff-policy.js';

test('the mirror carries the two distinct assisting roles and no legacy alias confusion', () => {
  for (const role of ['floor_assistant', 'doctor_assistant']) {
    assert.ok(ROLE_PERMISSIONS[role], role + ' is in the mirror');
    assert.equal(hasPermission({ role }, 'queue.view'), true, role);
    assert.equal(hasPermission({ role }, 'appointment.read'), true, role);
    assert.equal(hasPermission({ role }, 'schedule.manage'), false, role);
    assert.equal(hasPermission({ role }, 'staff.manage'), false, role);
  }
  // The doctor assistant is the narrower basket: no reorder, no unscheduled.
  assert.equal(hasPermission({ role: 'doctor_assistant' }, 'queue.reorder'), false);
  assert.equal(hasPermission({ role: 'doctor_assistant' }, 'appointment.create_unscheduled'), false);
  assert.equal(hasPermission({ role: 'floor_assistant' }, 'queue.reorder'), true);
});

test('no assisting role holds a clinical-record capability', () => {
  for (const role of ['receptionist', 'floor_assistant', 'doctor_assistant', 'assistant']) {
    for (const capability of ['patient.clinical.read', 'patient.clinical.write', 'clinical.read']) {
      assert.equal(hasPermission({ role }, capability), false, role + ' · ' + capability);
    }
  }
});

test('reception disabled withholds the receptionist capability in the mirror', () => {
  const disabled = { role: 'receptionist', reception_enabled: false };
  assert.equal(hasPermission(disabled, 'appointment.read'), false);
  assert.equal(hasPermission(disabled, 'queue.view'), false);
  assert.equal(hasPermission(disabled, 'patient.read'), false);

  // Absent or true keeps the matrix; another role is not affected at all.
  assert.equal(hasPermission({ role: 'receptionist' }, 'appointment.read'), true);
  assert.equal(hasPermission({ role: 'receptionist', reception_enabled: true }, 'appointment.read'), true);
  assert.equal(hasPermission({ role: 'floor_assistant', reception_enabled: false }, 'queue.view'), true);
});

test('each operational role has one landing surface', () => {
  for (const role of Object.keys(ROLE_SURFACES)) {
    const surface = landingFor({ role });
    assert.ok(surface, role);
    assert.equal(surface.disabled, false, role);
    assert.ok(surface.links.length >= 1, role);
    assert.ok(DICT.en[surface.titleKey] && DICT.bn[surface.titleKey], surface.titleKey);
    for (const link of surface.links) {
      assert.ok(DICT.en[link.key] && DICT.bn[link.key], link.key);
    }
  }
  assert.equal(landingPathFor({ role: 'floor_assistant' }), '/queue');
  assert.equal(landingPathFor({ role: 'doctor_assistant' }), '/queue');
  assert.equal(landingPathFor({ role: 'org_admin' }), '/dashboard');
  assert.equal(landingFor({ role: 'org_admin' }), null);
});

test('reception disabled empties the receptionist landing surface', () => {
  const surface = landingFor({ role: 'receptionist', reception_enabled: false });
  assert.equal(surface.disabled, true);
  assert.deepEqual(surface.links, []);
  assert.equal(surface.noticeKey, 'workspaceReceptionDisabled');
  assert.ok(DICT.en[surface.noticeKey] && DICT.bn[surface.noticeKey]);
  assert.equal(landingPathFor({ role: 'receptionist', reception_enabled: false }), '/dashboard');
});

test('every role label key resolves in both languages', () => {
  for (const [role, key] of Object.entries(ROLE_KEYS)) {
    assert.ok(DICT.en[key] && DICT.bn[key], role + ' → ' + key);
  }
});
