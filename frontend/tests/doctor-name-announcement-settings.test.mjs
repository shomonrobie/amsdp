/* Owner decision 2026-11-30 — Include Doctor's Name in Queue Announcements.
 *
 * Supersedes OD-3 / ANN-007, which kept the doctor's name out of the audible
 * announcement. The new rule has three authorities and one precedence (branch →
 * organization → platform → disabled), resolved server-side. This file asserts the
 * *settings screen's* half of it, without a browser:
 *
 *   - only a real `true` reads as enabled, so a corrupt or missing value can never
 *     be displayed — or treated — as permission to speak a name;
 *   - `inherit` is a distinct third branch state, never collapsed into "disabled",
 *     and never inferred from a raw boolean in the payload;
 *   - a save sends the changed scopes only, in precedence order, with `follow`
 *     expressed as DELETE (absence) and never as `false` (a decision to be silent);
 *   - the platform slot refuses a caller without `platform.admin` rather than
 *     dropping the change silently;
 *   - every caption and every refusal exists in Bangla and English.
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
  BRANCH_VALUES, DEFAULT_INCLUDE_DOCTOR_NAME, INHERIT, ORGANIZATION_VALUES,
  PLATFORM_VALUES, branchChoiceLabelKey, branchPath, branchPayload, branchState,
  draftFrom, isDirty, mayManageOrganization, mayManagePlatform, mayReadSettings,
  noticeKeyFor, organizationChoiceHintKey, organizationChoiceLabelKey,
  organizationOverridesPlatform, organizationPath, organizationWithdrawPath,
  pendingChanges,
  platformChoiceLabelKey, platformDraftValue, platformPath, readOrgView, savePlan,
  sourceLabelKey, stateLabelKey,
} from '../lib/queue/doctor-name-announcement.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'queue-settings.js'), 'utf8');
const CARD = fs.readFileSync(
  path.join(FE, 'components', 'queue', 'DoctorNameAnnouncement.js'), 'utf8');
const API = fs.readFileSync(
  path.join(REPO, 'backend', 'organization', 'doctor_name_announcement.py'), 'utf8');

/** What the server answers for an organization whose admin has decided "off". */
const SERVER_VIEW = {
  organization_id: 'org-1',
  organization_name: 'Shastho Clinic',
  facility_type: 'clinic',
  include_doctor_name: false,
  source: 'organization',
  default_include_doctor_name: false,
  organization: { value: false, updated_at: '2026-11-30T09:00:00', updated_by: 'admin-1' },
  platform: { value: true, updated_at: '2026-11-29T09:00:00', updated_by: 'root' },
  branches: [
    {
      branch_id: 'br-1', branch_name: 'Dhanmondi', branch_code: 'DHK',
      include_doctor_name: true, source: 'branch',
      branch_value: 'enabled', branch_overrides_organization: true,
      organization_include_doctor_name: false, organization_source: 'organization',
      default_include_doctor_name: false,
      updated_at: '2026-11-30T09:05:00', updated_by: 'admin-1',
    },
    {
      branch_id: 'br-2', branch_name: 'Mirpur', branch_code: 'MPR',
      include_doctor_name: false, source: 'organization',
      branch_value: INHERIT, branch_overrides_organization: false,
      organization_include_doctor_name: false, organization_source: 'organization',
      default_include_doctor_name: false, updated_at: '', updated_by: '',
    },
  ],
  branch_summary: {
    total: 2, override_enabled: 1, override_disabled: 0, inheriting: 1,
    effective_enabled: 1,
  },
};

test('the view is read from the server payload, and only a real true is enabled', () => {
  const view = readOrgView(SERVER_VIEW);
  assert.equal(view.orgId, 'org-1');
  assert.equal(view.includeDoctorName, false);
  assert.equal(view.source, 'organization');
  assert.equal(view.organization.value, false);
  assert.equal(view.organization.updatedBy, 'admin-1');
  assert.equal(view.platform.value, true);
  assert.equal(view.branches.length, 2);
  assert.equal(view.branches[0].includeDoctorName, true);
  assert.equal(view.branches[0].branchValue, 'enabled');
  assert.equal(view.branches[1].branchValue, INHERIT);
  assert.deepEqual(view.summary, {
    total: 2, inheriting: 1, overrideEnabled: 1, overrideDisabled: 0,
    effectiveEnabled: 1,
  });

  // A corrupt or missing configuration must never read as "speak the name".
  for (const bad of [null, undefined, {}, [], 'yes']) {
    const empty = readOrgView(bad);
    assert.equal(empty.includeDoctorName, false, String(bad));
    assert.equal(empty.organization.value, null, String(bad));
    assert.deepEqual(empty.branches, [], String(bad));
    assert.equal(empty.defaultIncludeDoctorName, DEFAULT_INCLUDE_DOCTOR_NAME);
  }
  for (const value of ['true', 1, 'yes', [], {}]) {
    const loose = readOrgView({ include_doctor_name: value });
    assert.equal(loose.includeDoctorName, false, String(value));
  }
  // ...and the API is what refuses to speak it: the resolver type-checks the block.
  assert.match(API, /isinstance\(value, bool\)/);
});

test('a branch has three states: inherit is not disabled', () => {
  assert.deepEqual([...BRANCH_VALUES], ['inherit', 'enabled', 'disabled']);
  assert.equal(branchState(true), INHERIT);        // a raw boolean is not a state
  assert.equal(branchState(undefined), INHERIT);
  assert.equal(branchState('enabled'), 'enabled');
  assert.equal(branchState('disabled'), 'disabled');
  // `"inherit"` travels as the string, so the server can tell it from `false`.
  assert.equal(branchPayload('enabled'), true);
  assert.equal(branchPayload('disabled'), false);
  assert.equal(branchPayload(INHERIT), INHERIT);
  assert.notEqual(branchPayload(INHERIT), false);

  const view = readOrgView(SERVER_VIEW);
  assert.equal(view.branches[1].branchValue, INHERIT);
  assert.equal(view.branches[1].includeDoctorName, false);   // resolved, not overridden
  assert.equal(view.branches[1].branchOverridesOrganization, false);
});

test('the organization and platform slots are read separately and never merged', () => {
  const view = readOrgView(SERVER_VIEW);
  // The Organization Admin said "off" while the platform policy says "on".
  assert.equal(view.organization.value, false);
  assert.equal(view.platform.value, true);
  assert.equal(organizationOverridesPlatform(view), true);
  assert.equal(platformDraftValue(view), 'enabled');

  const undecided = readOrgView({ ...SERVER_VIEW, organization: { value: null } });
  assert.equal(organizationOverridesPlatform(undecided), false);
  assert.equal(platformDraftValue(readOrgView({ ...SERVER_VIEW, platform: {} })), 'withdraw');
});

test('a no-op save carries nothing at all', () => {
  const view = readOrgView(SERVER_VIEW);
  assert.deepEqual(pendingChanges(view, draftFrom(view)), {});
  assert.equal(isDirty(view, draftFrom(view)), false);
  assert.deepEqual(savePlan(view, draftFrom(view), { mayManagePlatform: true }),
    { ok: false, error: 'dnaNoChanges' });
  // An unknown branch or an invented value is not a change either.
  const nonsense = { ...draftFrom(view), branches: { 'br-1': 'invented', 'br-9': 'enabled' } };
  assert.deepEqual(pendingChanges(view, nonsense), {});
});

test('only the changed scope travels, as a payload the API accepts', () => {
  const view = readOrgView(SERVER_VIEW);

  const branchOnly = savePlan(view,
    { ...draftFrom(view), branches: { 'br-2': 'enabled' } },
    { mayManagePlatform: false });
  assert.equal(branchOnly.ok, true);
  assert.deepEqual(branchOnly.requests, [{
    scope: 'branch', branchId: 'br-2', method: 'PUT',
    path: '/api/v1/orgs/org-1/branches/br-2/doctor-name-announcement-config',
    body: { include_doctor_name: true },
  }]);

  // Clearing an override sends the string, not `false`.
  const cleared = savePlan(view,
    { ...draftFrom(view), branches: { 'br-1': INHERIT } },
    { mayManagePlatform: false });
  assert.deepEqual(cleared.requests[0].body, { include_doctor_name: INHERIT });

  const orgOnly = savePlan(view, { ...draftFrom(view), organization: 'enabled' },
    { mayManagePlatform: false });
  assert.deepEqual(orgOnly.requests, [{
    scope: 'organization', method: 'PUT',
    path: '/api/v1/orgs/org-1/doctor-name-announcement-config',
    body: { include_doctor_name: true },
  }]);
});

test('withdrawing an organization decision is DELETE, not a disabled value', () => {
  const view = readOrgView(SERVER_VIEW);
  const plan = savePlan(view, { ...draftFrom(view), organization: 'follow' },
    { mayManagePlatform: false });
  assert.equal(plan.ok, true);
  assert.deepEqual(plan.requests, [{
    scope: 'organization', method: 'DELETE',
    // The withdrawal has its own sub-path; the shorter config path would 404.
    path: '/api/v1/orgs/org-1/doctor-name-announcement-config/organization',
    body: null,
  }]);
  // The three organization states are distinct, and `follow` is the empty one.
  assert.deepEqual([...ORGANIZATION_VALUES], ['enabled', 'disabled', 'follow']);
  assert.deepEqual([...PLATFORM_VALUES], ['enabled', 'disabled', 'withdraw']);
  // ...and the backend really mounts that sub-path rather than a DELETE of the config.
  assert.match(API, /@router\.delete\("\/organization"\)/);
});

test('the plan is ordered weakest authority first: platform, organization, branches', () => {
  const view = readOrgView(SERVER_VIEW);
  const plan = savePlan(view, {
    ...draftFrom(view),
    platform: 'disabled',
    organization: 'enabled',
    branches: { 'br-1': 'disabled', 'br-2': 'enabled' },
  }, { mayManagePlatform: true });
  assert.equal(plan.ok, true);
  assert.deepEqual(plan.requests.map((r) => r.scope),
    ['platform', 'organization', 'branch', 'branch']);
  assert.deepEqual(plan.requests[0], {
    scope: 'platform', method: 'PUT',
    path: '/api/v1/platform/doctor-name-announcement-config',
    // Scoped to this organization: a policy for every facility is a platform-wide
    // act, not something a facility's settings screen may perform.
    body: { include_doctor_name: false, organization_ids: ['org-1'] },
  });
  assert.deepEqual(plan.requests[1].body, { include_doctor_name: true });
  assert.deepEqual(plan.requests[2].body, { include_doctor_name: false });
  assert.deepEqual(plan.requests[3].body, { include_doctor_name: true });
});

test('the platform slot refuses a caller who may not write it', () => {
  const view = readOrgView(SERVER_VIEW);
  const plan = savePlan(view, { ...draftFrom(view), platform: 'disabled' },
    { mayManagePlatform: false });
  assert.deepEqual(plan, { ok: false, error: 'dnaPlatformOnly' });
  // ...and the screen never offers the control to that caller.
  assert.match(CARD, /\{mayPlatform && \(/);
  assert.match(CARD, /const mayPlatform = mayManagePlatform\(user\)/);
});

test('withdrawing the platform policy sends "inherit" for this organization only', () => {
  const view = readOrgView(SERVER_VIEW);
  const plan = savePlan(view, { ...draftFrom(view), platform: 'withdraw' },
    { mayManagePlatform: true });
  assert.deepEqual(plan.requests[0].body,
    { include_doctor_name: INHERIT, organization_ids: ['org-1'] });
});

test('the paths match the routes, and encode their identifiers', () => {
  assert.equal(organizationPath('org-1'),
    '/api/v1/orgs/org-1/doctor-name-announcement-config');
  assert.equal(branchPath('org-1', 'br-1'),
    '/api/v1/orgs/org-1/branches/br-1/doctor-name-announcement-config');
  assert.equal(platformPath(), '/api/v1/platform/doctor-name-announcement-config');
  assert.equal(organizationPath('a/b'), '/api/v1/orgs/a%2Fb/doctor-name-announcement-config');
  assert.equal(organizationWithdrawPath('org-1'),
    '/api/v1/orgs/org-1/doctor-name-announcement-config/organization');
  assert.equal(organizationWithdrawPath('a/b'),
    '/api/v1/orgs/a%2Fb/doctor-name-announcement-config/organization');
  assert.equal(branchPath('o', 'b/c'),
    '/api/v1/orgs/o/branches/b%2Fc/doctor-name-announcement-config');
  // The backend mounts the same operations the screen calls.
  for (const route of ['@router.get', '@router.put', '@router.delete',
    '@branch_router.get', '@branch_router.put',
    '@platform_router.get', '@platform_router.put']) {
    assert.ok(API.includes(route), route);
  }
});

test('capabilities mirror the routes the screen talks to', () => {
  assert.equal(mayManageOrganization({ role: 'org_admin' }), true);
  assert.equal(mayManageOrganization({ role: 'branch_admin' }), false);
  assert.equal(mayManageOrganization({ role: 'receptionist' }), false);
  assert.equal(mayManagePlatform({ role: 'super_admin' }), true);
  // An Organization Admin is emphatically not a platform administrator (Q-1).
  assert.equal(mayManagePlatform({ role: 'org_admin' }), false);

  assert.equal(mayReadSettings({ role: 'receptionist' }), true);
  assert.equal(mayReadSettings({ role: 'doctor' }), true);
  assert.equal(mayReadSettings({ role: 'patient' }), false);
  assert.equal(noticeKeyFor({ role: 'receptionist' }), 'dnaReadOnly');
  assert.equal(noticeKeyFor({ role: 'patient' }), 'dnaNoAccess');
  assert.equal(noticeKeyFor({ role: 'org_admin' }), '');
  // The API enforces both, independently of any control the screen disables.
  assert.match(API, /require_permission\("org\.manage"\)/);
  assert.match(API, /platform\.admin/);
});

test('every caption and every refusal exists in Bangla and English', () => {
  const keys = new Set([
    'dnaTitle', 'dnaIntro', 'dnaOrganizationTitle', 'dnaOrganizationHint',
    'dnaEffective', 'dnaUpdatedBy', 'dnaBranchesTitle', 'dnaBranchesHint',
    'dnaBranch', 'dnaBranchSetting', 'dnaAnnouncing', 'dnaOverridesOrganization',
    'dnaPlatformTitle', 'dnaPlatformHint', 'dnaPlatformOverridden',
    'dnaVoiceNote', 'dnaUnspeakable', 'dnaSaved', 'dnaSaveFailed',
    'dnaNoChanges', 'dnaPlatformOnly', 'dnaReadOnly', 'dnaNoAccess', 'dnaUnavailable',
  ]);
  for (const value of ORGANIZATION_VALUES) {
    keys.add(organizationChoiceLabelKey(value));
    keys.add(organizationChoiceHintKey(value));
  }
  for (const value of BRANCH_VALUES) keys.add(branchChoiceLabelKey(value));
  for (const value of PLATFORM_VALUES) keys.add(platformChoiceLabelKey(value));
  for (const source of ['branch', 'organization', 'platform', 'default', 'invented']) {
    keys.add(sourceLabelKey(source));
  }
  keys.add(stateLabelKey(true));
  keys.add(stateLabelKey(false));
  for (const key of keys) {
    assert.ok(key in DICT.bn, `no Bangla string for ${key}`);
    assert.ok(key in DICT.en, `no English string for ${key}`);
  }
  // An unknown authority is reported as the safe default, not as an authority.
  assert.equal(sourceLabelKey('invented'), 'dnaSourceDefault');
});

test('the page shows the resolved value and the authority it came from', () => {
  assert.match(CARD, /data-testid="dna-panel"/);
  assert.match(CARD, /data-testid="dna-organization"/);
  assert.match(CARD, /data-testid="dna-organization-effective"/);
  assert.match(CARD, /data-testid="dna-branch-summary"/);
  assert.match(CARD, /t\(sourceLabelKey\(row\.source\)\)/);
  // The screen builds no request body of its own: the plan does, and it is tested.
  assert.match(CARD, /savePlan\(view, draft, \{ mayManagePlatform: mayPlatform \}\)/);
  assert.ok(!/include_doctor_name\s*:/.test(CARD),
    'the card must not hand-build an include_doctor_name payload');
  assert.ok(!/JSON\.stringify\(\{/.test(CARD));
  // And the page it belongs to only mounts it, inside the shell.
  assert.match(PAGE, /<DoctorNameAnnouncement orgId=\{orgId\} \/>/);
});

