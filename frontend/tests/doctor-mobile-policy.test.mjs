/* MP-17 / W4.3 — the doctor mobile-number duplicate policy screen, asserted
 * without a browser.
 *
 * What this file proves:
 *   - the rule shown is the server's answer: a missing, corrupt or non-boolean
 *     block reads as *unique*, exactly like `get_doctor_mobile_policy`, so the
 *     screen can never display a looser rule than the server enforces;
 *   - a save carries the one changed field and nothing else — no organization
 *     id, no actor, no `updated_at`: the server derives all three from the token
 *     and the clock, and a body that named a tenant would be a second source of
 *     truth for the tenant key;
 *   - the write is gated on `org.manage` **and** `platform.admin` (BR §9.7: only
 *     the Super Admin grants the exception), which is exactly the route's pair;
 *     the screen states the refusal and the server enforces it anyway — a
 *     disabled radio button is not authorization;
 *   - every caption exists in Bangla and English;
 *   - the page talks to the tested endpoint only, and closes like a component
 *     file (regression guard for the defect found on 2026-11-28).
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
  DEFAULT_ALLOW_DUPLICATE, POLICY_OPTIONS, buildUpdate, draftFrom, isDirty,
  isPlatformAdmin, mayChangePolicy, mayReadPolicy, noticeKeyFor, optionHintKey,
  pendingChanges, policyPath, readView,
} from '../lib/doctors/mobile-policy.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'doctor-mobile-policy.js'), 'utf8');
const SHELL = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
const ROUTE = fs.readFileSync(path.join(REPO, 'backend', 'doctor', 'profile.py'), 'utf8');
const HELPER = fs.readFileSync(path.join(REPO, 'backend', 'common', 'config.py'), 'utf8');

/** Tokens as `lib/auth.js` mirrors them. */
const SUPER = { role: 'super_admin', organization_id: 'org-1' };
const ORG_ADMIN = { role: 'org_admin', organization_id: 'org-1' };
const BRANCH_ADMIN = { role: 'branch_admin', organization_id: 'org-1' };
const RECEPTION = { role: 'receptionist', organization_id: 'org-1' };

/** What the API answers, in the shape both methods return. */
const VIEW_UNIQUE = {
  organization_id: 'org-1', doctor_mobile_policy: { allow_duplicate_mobile: false },
};
const VIEW_ALLOW = {
  organization_id: 'org-1', doctor_mobile_policy: { allow_duplicate_mobile: true },
};

test('the endpoint path is the tested one, and the id is escaped', () => {
  assert.equal(policyPath('org-1'), '/api/v1/orgs/org-1/doctor-mobile-policy');
  assert.equal(policyPath('a/b'), '/api/v1/orgs/a%2Fb/doctor-mobile-policy');
});

test('the default is unique, and it is the server default', () => {
  assert.equal(DEFAULT_ALLOW_DUPLICATE, false);
  // The mirror cannot drift silently: the backend constant is asserted here too.
  assert.ok(HELPER.includes('DEFAULT_DOCTOR_MOBILE_POLICY = {"allow_duplicate_mobile": False}'));
  assert.equal(readView({}).allowDuplicateMobile, false);
  assert.equal(readView({ doctor_mobile_policy: {} }).allowDuplicateMobile, false);
});

test('a corrupt block is never read as permission', () => {
  const corrupt = [
    null, undefined, 'yes', [], 1,
    { doctor_mobile_policy: null },
    { doctor_mobile_policy: 'allow_duplicate_mobile' },
    { doctor_mobile_policy: [] },
    { doctor_mobile_policy: { allow_duplicate_mobile: 'yes' } },
    { doctor_mobile_policy: { allow_duplicate_mobile: 1 } },
    { doctor_mobile_policy: { allow_duplicate_mobile: 'false' } },
    { doctor_mobile_policy: { allow_duplicate_mobile: null } },
  ];
  for (const payload of corrupt) {
    assert.equal(readView(payload).allowDuplicateMobile, false,
      JSON.stringify(payload) + ' must read as unique');
  }
});


test('the view carries the organization and, when the server sends it, the stamp', () => {
  const view = readView(VIEW_ALLOW);
  assert.equal(view.orgId, 'org-1');
  assert.equal(view.allowDuplicateMobile, true);
  assert.equal(view.updatedAt, '');
  assert.equal(view.updatedBy, '');

  // The PATCH response adds the stamp; the GET does not.
  const stamped = readView({
    organization_id: 'org-1',
    doctor_mobile_policy: {
      allow_duplicate_mobile: true,
      updated_at: '2026-11-28T10:00:00+00:00',
      updated_by: 'u-1',
    },
  });
  assert.equal(stamped.updatedAt, '2026-11-28T10:00:00+00:00');
  assert.equal(stamped.updatedBy, 'u-1');
  assert.equal(readView({ organization_id: 7 }).orgId, '');
});

test('the draft mirrors the view and starts clean', () => {
  assert.deepEqual(draftFrom(readView(VIEW_UNIQUE)), { allowDuplicateMobile: false });
  assert.deepEqual(draftFrom(readView(VIEW_ALLOW)), { allowDuplicateMobile: true });
  assert.deepEqual(draftFrom(null), { allowDuplicateMobile: false });
});

test('a no-op save carries nothing at all', () => {
  const view = readView(VIEW_UNIQUE);
  assert.deepEqual(pendingChanges(view, draftFrom(view)), {});
  assert.equal(isDirty(view, draftFrom(view)), false);
  assert.deepEqual(buildUpdate(view, draftFrom(view)),
    { ok: false, error: 'dmNoChanges' });
});

test('a real change carries the one field and nothing else', () => {
  const view = readView(VIEW_UNIQUE);
  const built = buildUpdate(view, { allowDuplicateMobile: true });
  assert.equal(built.ok, true);
  assert.deepEqual(built.body, { allow_duplicate_mobile: true });
  assert.deepEqual(Object.keys(built.body), ['allow_duplicate_mobile'],
    'no organization id, actor or stamp travels in the body');

  // ...and withdrawing it is the same switch, not a second rule.
  const back = buildUpdate(readView(VIEW_ALLOW), { allowDuplicateMobile: false });
  assert.deepEqual(back, { ok: true, body: { allow_duplicate_mobile: false } });
});

test('a draft that is not a boolean is refused before the request', () => {
  const view = readView(VIEW_UNIQUE);
  for (const draft of [{ allowDuplicateMobile: 'yes' }, { allowDuplicateMobile: 1 },
    {}, null, undefined]) {
    assert.deepEqual(buildUpdate(view, draft), { ok: false, error: 'dmInvalid' },
      JSON.stringify(draft) + ' must never be sent');
    assert.equal(isDirty(view, draft), false);
  }
});

test('exactly two settings are offered, each with an explanation', () => {
  assert.deepEqual(POLICY_OPTIONS.map((o) => o.value), [false, true]);
  for (const option of POLICY_OPTIONS) {
    assert.ok(option.labelKey in DICT.bn, option.labelKey + ' (bn)');
    assert.ok(option.labelKey in DICT.en, option.labelKey + ' (en)');
    assert.ok(option.hintKey in DICT.bn, option.hintKey + ' (bn)');
    assert.ok(option.hintKey in DICT.en, option.hintKey + ' (en)');
  }
  assert.equal(optionHintKey(true), 'dmAllowHint');
  assert.equal(optionHintKey(false), 'dmUniqueHint');
  // Anything that is not `true` is the default, so the hint cannot disagree with
  // what `readView` decided.
  assert.equal(optionHintKey('yes'), 'dmUniqueHint');
});

test('only a platform administrator may change it (BR §9.7)', () => {
  assert.equal(isPlatformAdmin(SUPER), true);
  assert.equal(isPlatformAdmin(ORG_ADMIN), false);

  assert.equal(mayChangePolicy(SUPER), true);
  assert.equal(mayChangePolicy(ORG_ADMIN), false);
  assert.equal(mayChangePolicy(BRANCH_ADMIN), false);
  assert.equal(mayChangePolicy(RECEPTION), false);
  assert.equal(mayChangePolicy(null), false);

  // Reading is the GET's capability, which the facility administrator does hold.
  assert.equal(mayReadPolicy(SUPER), true);
  assert.equal(mayReadPolicy(ORG_ADMIN), true);
  assert.equal(mayReadPolicy(BRANCH_ADMIN), true);
  assert.equal(mayReadPolicy(RECEPTION), false);
  assert.equal(mayReadPolicy(null), false);
});

test('the screen says which refusal applies, in the server\u2019s own terms', () => {
  assert.equal(noticeKeyFor(SUPER), '');
  assert.equal(noticeKeyFor(ORG_ADMIN), 'dmPlatformOnly');
  assert.equal(noticeKeyFor(BRANCH_ADMIN), 'dmPlatformOnly');
  assert.equal(noticeKeyFor(RECEPTION), 'dmNoAccess');
  assert.equal(noticeKeyFor(null), 'dmNoAccess');
  for (const key of ['dmPlatformOnly', 'dmNoAccess']) {
    assert.ok(key in DICT.bn && key in DICT.en, key);
  }
});

/* ------------------------------------------------------------------------- */
/* The route the screen mirrors                                               */
/* ------------------------------------------------------------------------- */

test('the route requires the two capabilities the screen mirrors', () => {
  // GET — reading is the doctor-registration capability.
  assert.match(ROUTE,
    /@router\.get\("\/api\/v1\/orgs\/\{org_id\}\/doctor-mobile-policy"\)[\s\S]{0,200}require_permission\("doctor\.manage"\)/);
  // PATCH — the write asks for the facility capability *and* the platform one.
  assert.match(ROUTE,
    /@router\.patch\("\/api\/v1\/orgs\/\{org_id\}\/doctor-mobile-policy"\)[\s\S]{0,260}require_permission\("org\.manage"\)/);
  assert.match(ROUTE,
    /is_super_admin/);
  assert.ok(ROUTE.includes('only a platform administrator may change the doctor '),
    'the 403 must still explain itself');
  assert.ok(ROUTE.includes('"no changes supplied"'),
    'an empty PATCH is still a 422');
});

test('the write audits the organization, not a doctor', () => {
  assert.ok(ROUTE.includes('"organization.doctor_mobile_policy.update"'));
  assert.match(ROUTE, /target_type="organization"/);
  assert.match(ROUTE, /before=before, after=after/);
  // The stamp is the server's: the screen never sends it.
  assert.match(ROUTE, /"updated_at"\] = datetime\.now/);
  assert.match(ROUTE, /"updated_by"\] = auth\.user_id/);
});

test('the server scopes the tenant, and refuses a foreign organization', () => {
  assert.match(ROUTE, /require_org_access\(org_id, service=SERVICE\)\(auth\)/g);
  // The allowance is read from the organization row, never from the request body.
  assert.match(ROUTE, /get_doctor_mobile_policy\(row\.config\)/);
  assert.ok(!/data\.organization_id/.test(ROUTE));
});

test('the policy helper keeps the default, and the enforcement predicate exists', () => {
  assert.ok(HELPER.includes('def get_doctor_mobile_policy('));
  assert.ok(HELPER.includes('def doctor_mobile_must_be_unique('));
  assert.ok(HELPER.includes('def merge_doctor_mobile_policy('));
  // A non-dict block cannot raise: the helper type-checks it (the AttributeError
  // the first version would have raised on a string block).
  assert.match(HELPER,
    /get_doctor_mobile_policy[\s\S]{0,1200}isinstance\(block, dict\)/);
});

/* ------------------------------------------------------------------------- */
/* The page                                                                   */
/* ------------------------------------------------------------------------- */

test('the page reads and writes the tested endpoint, with PATCH', () => {
  assert.match(PAGE, /apiFetch\(policyPath\(orgId\)\)/);
  assert.match(PAGE, /method: 'PATCH', body: JSON\.stringify\(built\.body\)/);
  // There is no PUT and no DELETE: MP-17 is one switch, not a resource CRUD.
  assert.ok(!/'PUT'/.test(PAGE));
  assert.ok(!/'DELETE'/.test(PAGE));
  // The organization comes from the token, never from a query parameter or a form.
  assert.match(PAGE, /const orgId = \(user && user\.organization_id\) \|\| ''/);
  assert.ok(!/org_id=\$\{/.test(PAGE));
});

test('the screen never builds a body of its own', () => {
  // No literal field name in the page: it is `buildUpdate`'s, and the test above
  // asserts the body has exactly one key.
  assert.ok(!/allow_duplicate_mobile\s*:/.test(PAGE),
    'the page must not assemble the PATCH body inline');
  // ...and no tenant, actor or stamp is written anywhere in the page.
  assert.ok(!/organization_id\s*:/.test(PAGE));
  assert.ok(!/updated_by\s*:/.test(PAGE));
  // The radio's `name` attribute is the only appearance of the field name, and it
  // is markup, not a payload.
  assert.ok(PAGE.includes('name="allow_duplicate_mobile"'));
});

test('the controls are disabled, and the refusal stated, without the capability', () => {
  assert.match(PAGE, /const mayChange = mayChangePolicy\(user\)/);
  assert.match(PAGE, /const noticeKey = noticeKeyFor\(user\)/);
  assert.match(PAGE, /disabled=\{!mayChange\}/);
  assert.match(PAGE, /data-testid="dm-read-only"/);
  // The buttons are not rendered at all for a reader.
  assert.match(PAGE, /\{mayChange && \(/);
  // The screen does not fetch for a caller the GET would refuse.
  assert.match(PAGE, /if \(!orgId \|\| !mayRead\)/);
});

test('the screen states that a change is prospective, and who may make it', () => {
  assert.match(PAGE, /data-testid="dm-prospective"/);
  assert.match(PAGE, /t\('dmProspective'\)/);
  assert.match(PAGE, /data-testid="dm-gates"/);
  assert.match(PAGE, /t\('dmGates'\)/);
  assert.ok(ROUTE.includes('Prospective only.'));
});

test('the page file closes like a component file', () => {
  const source = PAGE;
  const tail = source.replace(/\s+$/, '').split('\n');
  assert.equal(tail[tail.length - 1], '}',
    'doctor-mobile-policy.js must end with the component close');
  const returns = source.match(/\n {2}return \(/g) || [];
  assert.equal(returns.length, 1, 'exactly one component-level return');
  assert.ok(source.indexOf('</AppShell>') > source.indexOf('\n  return ('),
    'the shell closes after the returned JSX');
  assert.match(source, /^export async function getServerSideProps\(\)/);
});

/* ------------------------------------------------------------------------- */
/* i18n                                                                       */
/* ------------------------------------------------------------------------- */

test('every caption the screen uses exists in Bangla and English', () => {
  const used = new Set();
  for (const match of PAGE.matchAll(/t\('([A-Za-z0-9_]+)'\)/g)) used.add(match[1]);
  for (const option of POLICY_OPTIONS) {
    used.add(option.labelKey);
    used.add(option.hintKey);
  }
  // The refusal keys are chosen by the rules module, not spelled in the page.
  used.add('dmPlatformOnly');
  used.add('dmNoAccess');
  // ...and the two error keys `buildUpdate` can return.
  used.add('dmNoChanges');
  used.add('dmInvalid');
  for (const key of used) {
    assert.ok(key in DICT.bn, key + ' missing from Bangla');
    assert.ok(key in DICT.en, key + ' missing from English');
    assert.ok(String(DICT.bn[key]).trim().length > 0, key + ' is empty in Bangla');
    assert.ok(String(DICT.en[key]).trim().length > 0, key + ' is empty in English');
  }
  // The `dm` namespace exists in both languages with the same members: a caption
  // added to one language and forgotten in the other fails here.
  const bn = Object.keys(DICT.bn).filter((k) => k.startsWith('dm')).sort();
  const en = Object.keys(DICT.en).filter((k) => k.startsWith('dm')).sort();
  assert.deepEqual(bn, en);
  assert.ok(bn.length >= 16, 'the policy namespace is present (' + bn.length + ' keys)');
});

test('the screen is reachable, and only for someone who can read the rule', () => {
  const nav = SHELL.slice(SHELL.indexOf('const NAV'));
  assert.match(nav,
    /\{ href: '\/doctor-mobile-policy', perms: \['doctor\.manage', 'org\.manage'\], key: 'doctorMobilePolicy' \}/);
  assert.ok('doctorMobilePolicy' in DICT.bn && 'doctorMobilePolicy' in DICT.en);
  assert.ok(fs.existsSync(path.join(FE, 'pages', 'doctor-mobile-policy.js')));
});
