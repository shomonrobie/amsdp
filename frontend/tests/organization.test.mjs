/* VS-02 — the organisation-type vocabulary, and the two screens that use it.
 *
 * POB-01 approved four organisation types.  `frontend/lib/organization.js` mirrors
 * the server's `ORG_TYPES` / `ORG_TYPE_DEFAULT` / `ORG_TYPE_LABELS`
 * (`backend/common/config.py`) so the create form can offer the approved four
 * before the organisation exists.  A mirror is only worth having if it is *the
 * same*, so this file parses the Python constants and fails on any divergence in
 * either direction — the technique `permissions-mirror.test.mjs` already uses for
 * the role matrix.
 *
 * It also pins the two behaviours VS-02 turns into assertions rather than prose:
 *
 *   * the type is a **label, not a privilege** — the create call carries the
 *     profile and nothing else, because `POST /api/v1/orgs` refuses a settings
 *     blob (settings have audited endpoints of their own, P4);
 *   * a branch is retired and restored, never deleted, and both directions are
 *     offered on the management screen with their own bilingual words.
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
  ORG_TYPES, ORG_TYPE_DEFAULT, ORG_TYPE_LABELS,
  isOrgType, orgTypeLabel, orgTypeOptions,
} from '../lib/organization.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');
const read = (...p) => fs.readFileSync(path.join(FE, ...p), 'utf8');
const CONFIG = fs.readFileSync(
  path.join(REPO, 'backend', 'common', 'config.py'), 'utf8');
const ORGS_PAGE = read('pages', 'orgs.js');
const BRANCHES_PAGE = read('pages', 'branches.js');

/** The block of a Python literal declaration, by its opening assignment. */
function block(header, close = '\n}') {
  const start = CONFIG.indexOf(header);
  assert.ok(start >= 0, header + ' could not be located in backend/common/config.py');
  const end = CONFIG.indexOf(close, start);
  assert.ok(end > start, header + ' has no closing ' + close.trim());
  return CONFIG.slice(start, end);
}

/** `ORG_TYPES` as an array, read from the Python source. */
function serverTypes() {
  const body = block('ORG_TYPES: tuple[str, ...] = (', '\n)');
  return [...body.matchAll(/"([a-z_]+)"/g)].map((m) => m[1]);
}

/** `ORG_TYPE_DEFAULT` as a string. */
function serverDefault() {
  const m = /^ORG_TYPE_DEFAULT = "([a-z_]+)"/m.exec(CONFIG);
  assert.ok(m, 'ORG_TYPE_DEFAULT could not be located');
  return m[1];
}

/** `ORG_TYPE_LABELS` as `slug -> { bn, en }`. */
function serverLabels() {
  const body = block('ORG_TYPE_LABELS: dict[str, dict[str, str]] = {');
  const out = {};
  for (const m of body.matchAll(
    /"([a-z_]+)":\s*\{\s*"bn":\s*"([^"]*)"\s*,\s*"en":\s*"([^"]*)"\s*\}/g)) {
    out[m[1]] = { bn: m[2], en: m[3] };
  }
  return out;
}

/** Every input alias the server accepts, as `typed -> slug`. */
function serverAliases() {
  const body = block('ORG_TYPE_ALIASES: dict[str, str] = {');
  const out = {};
  for (const m of body.matchAll(/"([^"]+)":\s*"([a-z_]+)"/g)) out[m[1]] = m[2];
  return out;
}

const SERVER_TYPES = serverTypes();
const SERVER_LABELS = serverLabels();

/* ------------------------------------------------------------------------- */
/* The mirror, compared with the server vocabulary                            */
/* ------------------------------------------------------------------------- */

test('the mirror carries exactly the four approved slugs, in order', () => {
  assert.deepEqual([...ORG_TYPES], SERVER_TYPES,
    'the interface must offer the approved types, in the approved order');
  assert.equal(SERVER_TYPES.length, 4,
    'POB-01 names four types; the fifth reading comes from the task list prose');
  assert.deepEqual(Object.keys(ORG_TYPE_LABELS).sort(), SERVER_TYPES.slice().sort());
});

test('the default type is the server default', () => {
  assert.equal(ORG_TYPE_DEFAULT, serverDefault());
  assert.ok(ORG_TYPES.includes(ORG_TYPE_DEFAULT),
    'a default that is not an approved type would be refused by the server');
});

test('every label is the server label, in both languages', () => {
  for (const slug of SERVER_TYPES) {
    assert.deepEqual({ ...ORG_TYPE_LABELS[slug] }, SERVER_LABELS[slug],
      slug + ': the mirror label must be the server label');
  }
});

test('the two languages are really two languages', () => {
  for (const slug of SERVER_TYPES) {
    const { bn, en } = ORG_TYPE_LABELS[slug];
    assert.ok(bn && en, slug + ': both languages must carry a label');
    assert.notEqual(bn, en, slug + ': one string cannot be both languages');
    assert.match(bn, /[\u0980-\u09FF]/, slug + ': the Bangla label must be Bangla');
  }
});

test('every accepted alias normalises onto an approved slug', () => {
  const aliases = serverAliases();
  assert.ok(Object.keys(aliases).length >= 5,
    'the alias table did not parse: ' + Object.keys(aliases).join(', '));
  for (const [typed, slug] of Object.entries(aliases)) {
    assert.ok(SERVER_TYPES.includes(slug),
      typed + ' normalises onto ' + slug + ', which is not an approved type');
    assert.ok(ORG_TYPES.includes(slug),
      typed + ' normalises onto a slug the interface cannot offer');
  }
});

/* ------------------------------------------------------------------------- */
/* The helpers, which the screens call                                        */
/* ------------------------------------------------------------------------- */

test('a known slug renders its own label in either language', () => {
  assert.equal(orgTypeLabel('independent_doctor', 'en'),
    'Independent Doctor / Chamber');
  assert.equal(orgTypeLabel('independent_doctor', 'bn'),
    ORG_TYPE_LABELS.independent_doctor.bn);
  assert.equal(orgTypeLabel('diagnostic_center', 'en'), 'Diagnostic Center');
});

test('an unknown locale falls back to English, never to an empty cell', () => {
  assert.equal(orgTypeLabel('clinic', 'fr'), 'Clinic');
  assert.equal(orgTypeLabel('clinic', ''), 'Clinic');
});

test('a stored value outside the four is echoed, never guessed at', () => {
  assert.equal(orgTypeLabel('nursing_home', 'en'), 'nursing_home',
    'a legacy row keeps showing what the database holds');
  assert.equal(orgTypeLabel('', 'en'), '');
  assert.equal(orgTypeLabel(null, 'en'), '');
});

test('the select options are the four slugs with their labels', () => {
  const options = orgTypeOptions('bn');
  assert.deepEqual(options.map((o) => o.value), SERVER_TYPES);
  assert.deepEqual(options.map((o) => o.label),
    SERVER_TYPES.map((slug) => SERVER_LABELS[slug].bn));
});

test('membership is exact — no alias is mistaken for a slug', () => {
  assert.equal(isOrgType('hospital'), true);
  assert.equal(isOrgType('Chamber'), false);
  assert.equal(isOrgType('diagnostic centre'), false);
  assert.equal(isOrgType(undefined), false);
});

/* ------------------------------------------------------------------------- */
/* What the two screens actually do                                           */
/* ------------------------------------------------------------------------- */

test('the organisation screen offers the type select on create and on edit', () => {
  assert.match(ORGS_PAGE, /orgTypeOptions\(/, 'the select must come from the mirror');
  assert.match(ORGS_PAGE, /facility_type:e\.target\.value/,
    'the select must write the value the server validates');
  assert.equal((ORGS_PAGE.match(/orgTypeOptions\(/g) || []).length, 1,
    'one option list feeds both dialogs');
  assert.match(ORGS_PAGE, /data-testid="org-type"/,
    'the table must show the stored type, not merely accept one');
  assert.match(ORGS_PAGE, /orgTypeLabel\(o\.facility_type,locale\)/);
});

test('the organisation screen edits the profile on the audited endpoint', () => {
  assert.match(ORGS_PAGE, /method:'PATCH'/);
  assert.match(ORGS_PAGE, /'\/api\/v1\/orgs\/'\+edit\.id/,
    'PATCH /api/v1/orgs/{org_id} is the one place the profile changes');
  assert.match(ORGS_PAGE, /status:f\.status/,
    'deactivating an organisation is a status value, not a delete');
});

test('creating an organisation carries the profile and nothing else', () => {
  const call = /fetch\('\/api\/v1\/orgs',\{method:'POST'[\s\S]*?\}\)/.exec(ORGS_PAGE);
  assert.ok(call, 'the create call could not be located');
  assert.match(call[0], /facility_type/);
  assert.ok(!/config/.test(call[0]),
    'POST /api/v1/orgs refuses a settings blob (VS-02 P4): settings are written '
    + 'through their own audited endpoints, never at provisioning');
});

test('a branch is retired and restored from the management screen', () => {
  assert.match(BRANCHES_PAGE, /method:'PATCH'/);
  assert.match(BRANCHES_PAGE, /setStatus\(b,'inactive'\)/, 'retire');
  assert.match(BRANCHES_PAGE, /setStatus\(b,'active'\)/, 'restore — not a one-way door');
  assert.match(BRANCHES_PAGE, /body:JSON\.stringify\(\{status\}\)/,
    'the status is the only field the act changes');
  assert.ok(!/DELETE/.test(BRANCHES_PAGE),
    'deactivation is a status change; nothing may delete a branch');
});

test('both acts are gated on branch.manage, which is what the server checks', () => {
  assert.match(BRANCHES_PAGE, /can\('branch\.manage', u\)/);
  // POB-32 (2026-12-13): the capability is now also held by a branch-scoped
  // role, so the row buttons are gated by capability **and** scope — the
  // organization-wide caller manages every row, a branch administrator only the
  // branch in its session (`canManageBranch`, pinned in
  // `branch-admin-scope.test.mjs`).  What must not happen either way is a button
  // offered to a role the server would refuse.
  assert.match(BRANCHES_PAGE, /const manageable = b => canManageBranch\(u, b\)/,
    'the buttons must not be offered to a role the server would refuse');
  assert.match(BRANCHES_PAGE, /\{hasManageable&&<td>\{manageable\(b\)/,
    'the action column appears only when at least one row may be managed');
});

test('the new words exist in Bangla and English, and are not the same word', () => {
  for (const key of ['orgTy', 'orgE', 'saveFailed', 'brnRetire', 'brnRestore']) {
    const bn = DICT.bn[key];
    const en = DICT.en[key];
    assert.ok(bn && en, key + ' must exist in both locales');
    assert.notEqual(bn, en, key + ': one string cannot serve both languages');
    assert.match(bn, /[\u0980-\u09FF]/, key + ': the Bangla string must be Bangla');
  }
});
