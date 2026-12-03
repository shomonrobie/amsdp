/* P-DRS-3 — the doctor directory's two modes, asserted on the interface side.
 *
 * The Product Owner's decision of 2026-12-02 makes the doctor directory
 * administrator-configurable (`own_profile_only` by default,
 * `branch_directory_read_only` as the opt-in) and requires the backend to
 * enforce it. The enforcement is proven in
 * `backend/tests/test_doctor_directory_scope.py`; this file proves the interface
 * half:
 *
 *   1. the screen reads the server's answer the way the server writes it, and an
 *      unknown mode reads as the safe default rather than as permission;
 *   2. only the changed field is ever sent, so a no-op saves nothing;
 *   3. only `org.manage` is offered the control — and the page states that the
 *      server refuses regardless;
 *   4. a doctor is told which mode is in force, and a withheld mobile number is
 *      labelled rather than left looking like missing data;
 *   5. both languages carry the strings.
 *
 * The pages are JSX and this project ships no DOM renderer, so the page-level
 * contracts are pinned by reading the source — the same technique
 * `doctor-scope-ui.test.mjs` uses.
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import {
  BRANCH_DIRECTORY_READ_ONLY, DEFAULT_VISIBILITY, OWN_PROFILE_ONLY,
  VISIBILITY_MODES, bannerKey, buildUpdate, configPath, draftFrom,
  isDirty, isReadOnlyDirectory, mayChangeVisibility, mobileHidden,
  mobileLabelKey, noticeKeyFor, pendingChanges, readView, visibilityChoices,
} from '../lib/doctors/directory-visibility.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...parts) => fs.readFileSync(path.join(FE, ...parts), 'utf8');

const SETTINGS_PAGE = read('pages', 'doctor-directory-settings.js');
const DOCTORS_PAGE = read('pages', 'doctors.js');
const SHELL = read('components', 'AppShell.js');

const ORG_ADMIN = Object.freeze({ role: 'org_admin' });
const DOCTOR = Object.freeze({ role: 'doctor' });
const ASSISTANT = Object.freeze({ role: 'assistant' });
const BRANCH_ADMIN = Object.freeze({ role: 'branch_admin' });
const RECEPTIONIST = Object.freeze({ role: 'receptionist' });

// ---------------------------------------------------------------------------
// 1. Reading the server's answer
// ---------------------------------------------------------------------------

test('the default is own_profile_only and it is what an empty answer means', () => {
  assert.equal(DEFAULT_VISIBILITY, OWN_PROFILE_ONLY);
  assert.deepEqual([...VISIBILITY_MODES], [OWN_PROFILE_ONLY, BRANCH_DIRECTORY_READ_ONLY]);
  for (const payload of [null, {}, { visibility: '' },
    { visibility: 'branch_directory' }, { visibility: 42 },
    { visibility: 'everyone_everywhere' }]) {
    const view = readView(payload);
    assert.equal(view.visibility, OWN_PROFILE_ONLY, JSON.stringify(payload));
    assert.equal(view.branchDirectory, false, JSON.stringify(payload));
    assert.equal(view.stored, false, JSON.stringify(payload));
  }
});

test('the branch mode is read exactly, with its provenance', () => {
  const view = readView({
    organization_id: 'demo-org-001',
    visibility: BRANCH_DIRECTORY_READ_ONLY,
    default_visibility: OWN_PROFILE_ONLY,
    allowed_modes: [OWN_PROFILE_ONLY, BRANCH_DIRECTORY_READ_ONLY],
    updated_at: '2026-12-02T09:15:00+00:00',
    updated_by: 'user-1',
  });
  assert.equal(view.orgId, 'demo-org-001');
  assert.equal(view.visibility, BRANCH_DIRECTORY_READ_ONLY);
  assert.equal(view.branchDirectory, true);
  assert.equal(view.stored, true, 'a saved setting must not read as the default');
  assert.equal(view.updatedAt, '2026-12-02T09:15:00+00:00');
  assert.equal(view.updatedBy, 'user-1');
});

test('the options offered are the server\'s, never a separate local list', () => {
  const restricted = readView({ visibility: OWN_PROFILE_ONLY, allowed_modes: [OWN_PROFILE_ONLY] });
  assert.deepEqual(visibilityChoices(restricted).map((c) => c.value), [OWN_PROFILE_ONLY]);
  const both = readView({ visibility: OWN_PROFILE_ONLY });
  assert.deepEqual(visibilityChoices(both).map((c) => c.value),
    [OWN_PROFILE_ONLY, BRANCH_DIRECTORY_READ_ONLY]);
});

// ---------------------------------------------------------------------------
// 2. Saving: the changed field only
// ---------------------------------------------------------------------------

test('a save that changes nothing is refused before it is sent', () => {
  const view = readView({ visibility: OWN_PROFILE_ONLY });
  const draft = draftFrom(view);
  assert.deepEqual(pendingChanges(view, draft), {});
  assert.equal(isDirty(view, draft), false);
  assert.deepEqual(buildUpdate(view, draft), { ok: false, error: 'ddNoChanges' });
});

test('a real change sends one field and nothing else', () => {
  const view = readView({ visibility: OWN_PROFILE_ONLY });
  const draft = { visibility: BRANCH_DIRECTORY_READ_ONLY };
  assert.equal(isDirty(view, draft), true);
  const built = buildUpdate(view, draft);
  assert.equal(built.ok, true);
  assert.deepEqual(built.body, { visibility: BRANCH_DIRECTORY_READ_ONLY });
  // The organization, the actor and the timestamp are the server's, not ours.
  assert.deepEqual(Object.keys(built.body), ['visibility']);
});

test('a mode outside the approved set is refused here too', () => {
  const view = readView({ visibility: OWN_PROFILE_ONLY });
  assert.deepEqual(buildUpdate(view, { visibility: 'everyone' }),
    { ok: false, error: 'ddInvalid' });
  assert.deepEqual(buildUpdate(view, null), { ok: false, error: 'ddInvalid' });
});

// ---------------------------------------------------------------------------
// 3. Who may change it
// ---------------------------------------------------------------------------

test('only an organization administrator is offered the control', () => {
  assert.equal(mayChangeVisibility(ORG_ADMIN), true);
  for (const user of [DOCTOR, ASSISTANT, BRANCH_ADMIN, RECEPTIONIST]) {
    assert.equal(mayChangeVisibility(user), false, user.role);
    assert.equal(noticeKeyFor(user), 'ddReadOnly', user.role);
  }
  assert.equal(noticeKeyFor(ORG_ADMIN), '');
});

// ---------------------------------------------------------------------------
// 4. What a clinical role is told, and how a withheld number reads
// ---------------------------------------------------------------------------

test('a doctor is told which mode is in force', () => {
  assert.equal(bannerKey('doctor', readView({ visibility: OWN_PROFILE_ONLY })),
    'ddDoctorOwnNotice');
  assert.equal(bannerKey('doctor', readView({ visibility: BRANCH_DIRECTORY_READ_ONLY })),
    'ddDoctorBranchNotice');
  // An assistant's reach is their assigned doctor, in either mode.
  for (const mode of VISIBILITY_MODES) {
    assert.equal(bannerKey('assistant', readView({ visibility: mode })),
      'ddAssistantNotice', mode);
  }
  for (const role of ['receptionist', 'branch_admin', 'org_admin']) {
    assert.equal(bannerKey(role, readView({ visibility: OWN_PROFILE_ONLY })), '', role);
  }
});

test('the directory is read-only for exactly the clinical roles', () => {
  assert.equal(isReadOnlyDirectory('doctor'), true);
  assert.equal(isReadOnlyDirectory('assistant'), true);
  for (const role of ['receptionist', 'branch_admin', 'org_admin']) {
    assert.equal(isReadOnlyDirectory(role), false, role);
  }
});

test('a withheld number is labelled, and a missing one is not', () => {
  const withheld = { mobile: '', mobile_visible: false };
  assert.equal(mobileHidden(withheld), true);
  assert.equal(mobileLabelKey(withheld), 'ddMobileHidden');
  // The number is visible: an empty value here would be genuinely missing data.
  const none = { mobile: '', mobile_visible: true };
  assert.equal(mobileHidden(none), false);
  assert.equal(mobileLabelKey(none), '');
  assert.equal(mobileHidden({ mobile: '01700000001' }), false);
  assert.equal(mobileHidden(null), false);
});

test('the config path is the one the backend mounts', () => {
  assert.equal(configPath('demo-org-001'),
    '/api/v1/orgs/demo-org-001/doctor-directory-config');
  assert.equal(configPath('a/b'), '/api/v1/orgs/a%2Fb/doctor-directory-config');
});

// ---------------------------------------------------------------------------
// 5. The screens, pinned from source
// ---------------------------------------------------------------------------

test('the settings screen offers both modes and disables them without org.manage', () => {
  assert.match(SETTINGS_PAGE, /visibilityChoices\(view\)/,
    'the options must come from the server\'s allowed_modes');
  assert.match(SETTINGS_PAGE, /mayChangeVisibility\(user\)/);
  assert.match(SETTINGS_PAGE, /disabled=\{!mayManage\}/);
  assert.match(SETTINGS_PAGE, /noticeKeyFor\(user\)/);
  // Only the changed field is ever sent.
  assert.match(SETTINGS_PAGE, /buildUpdate\(view, draft\)/);
  assert.match(SETTINGS_PAGE, /JSON\.stringify\(built\.body\)/);
  // It must not invent its own endpoint or write an `<input>` value from nothing.
  assert.match(SETTINGS_PAGE, /configPath\(orgId\)/);
  assert.doesNotMatch(SETTINGS_PAGE, /\/api\/v1\/orgs\/'\s*\+\s*orgId\s*\+\s*'\/doctor-directory/,
    'the path belongs to the lib module, not the page');
});

test('the settings screen states that the default is in force, not chosen', () => {
  assert.match(SETTINGS_PAGE, /view\.stored/, 'the default note must be conditional');
  assert.match(SETTINGS_PAGE, /t\('ddDefaultNote'\)/);
  assert.match(SETTINGS_PAGE, /t\('ddDoctorBranchNotice'\)/);
  assert.match(SETTINGS_PAGE, /t\('ddDoctorOwnNotice'\)/);
});

test('the doctors screen shows the mode and labels a withheld number', () => {
  assert.match(DOCTORS_PAGE, /directoryConfigPath\(orgId\)/);
  assert.match(DOCTORS_PAGE, /readDirectoryView\(payload\)/);
  assert.match(DOCTORS_PAGE, /directoryBannerKey\(user\.role, directory\)/);
  assert.match(DOCTORS_PAGE, /data-testid="doctors-scope-notice"/);
  // The redaction is rendered as a statement, never as an empty string.
  assert.match(DOCTORS_PAGE, /mobileHidden\(doctor\) \? t\('ddMobileHidden'\)/);
  assert.match(DOCTORS_PAGE, /mobileHidden\(doctor\) \? \(/);
  // An unknown mode claims nothing.
  assert.match(DOCTORS_PAGE, /directory \? directoryBannerKey/);
});

test('the navigation entry needs the same capability the route enforces', () => {
  assert.match(SHELL, /href: '\/doctor-directory-settings', perms: \['org\.manage'\]/);
  assert.match(SHELL, /key: 'doctorDirectorySettings'/);
});

// ---------------------------------------------------------------------------
// 6. Both languages carry the strings
// ---------------------------------------------------------------------------

test('every P-DRS-3 string exists in Bangla and English, and differs', () => {
  const keys = [
    'doctorDirectorySettings', 'ddIntro', 'ddMode', 'ddOwnOnly', 'ddOwnOnlyHint',
    'ddBranch', 'ddBranchHint', 'ddSaved', 'ddSaveFailed', 'ddNoChanges',
    'ddInvalid', 'ddReadOnly', 'ddUnavailable', 'ddDefaultNote', 'ddUpdated',
    'ddDoctorOwnNotice', 'ddDoctorBranchNotice', 'ddAssistantNotice',
    'ddMobileHidden', 'ddMobileHiddenHint',
  ];
  for (const key of keys) {
    assert.ok(DICT.bn[key], `${key} missing in bn`);
    assert.ok(DICT.en[key], `${key} missing in en`);
    assert.notEqual(DICT.bn[key], DICT.en[key], `${key} is the same in both languages`);
  }
});
