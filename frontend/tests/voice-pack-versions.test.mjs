/* MP-47 / W6.2 — the version-history surface.
 *
 * `policy.versions_of` existed, was unit-tested, and no route consumed it, so an
 * operator could not see that v2 sits in draft on top of a published v1 — the one
 * fact a rollback depends on. These tests pin the presentation rules and the
 * route contract, reading the backend source so the screen cannot promise a
 * history the server does not produce.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { SELECTABLE_STATUS, versionRows } from '../lib/voice-pack-admin.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const read = (...parts) => fs.readFileSync(path.join(...parts), 'utf8');
const PAGE = read(FE, 'pages', 'voice-packs.js');
const ROUTER = read(REPO, 'backend', 'organization', 'voice_packs.py');
const POLICY = read(REPO, 'backend', 'organization', 'voice_pack_policy.py');

/** The `list_pack_versions` route, as source, for the read-only assertions. */
function routeSource() {
  const start = ROUTER.indexOf('def list_pack_versions');
  assert.ok(start > -1, 'the versions route no longer exists');
  const rest = ROUTER.slice(start);
  const end = rest.indexOf('@router');
  return (end > 0 ? rest.slice(0, end) : rest);
}

const HISTORY = {
  pack_id: 'platform.en.female.v2',
  language: 'en',
  voice_name: 'female',
  scope: 'platform',
  next_version: 3,
  latest_version: 2,
  published_count: 1,
  versions: [
    {
      id: 'platform.en.female.v1', version: 1, status: SELECTABLE_STATUS,
      selectable: true, retired_at: '', current: false,
    },
    {
      id: 'platform.en.female.v2', version: 2, status: 'draft',
      selectable: false, retired_at: '', current: true,
    },
  ],
};

test('the history reads newest first, whatever order the server sent', () => {
  const shuffled = { ...HISTORY, versions: HISTORY.versions.slice().reverse() };
  assert.deepEqual(versionRows(shuffled).rows.map((r) => r.version), [2, 1]);
});

test('current and selectable are the server flags, not a local verdict', () => {
  const { rows } = versionRows(HISTORY);
  assert.equal(rows[0].current, true);
  assert.equal(rows[0].published, false);
  assert.equal(rows[0].selectable, false);
  assert.equal(rows[1].current, false);
  assert.equal(rows[1].published, true);
  assert.equal(rows[1].selectable, true);
});

test('an older server without a current flag falls back to the id on screen', () => {
  const legacy = {
    ...HISTORY,
    versions: HISTORY.versions.map(({ current, ...rest }) => rest),
  };
  const { rows } = versionRows(legacy, 'platform.en.female.v1');
  assert.equal(rows.find((r) => r.version === 1).current, true);
  assert.equal(rows.find((r) => r.version === 2).current, false);
});

test('next and latest come from the server, with a stated fallback', () => {
  assert.equal(versionRows(HISTORY).next, 3);
  assert.equal(versionRows(HISTORY).latest, 2);
  const legacy = { versions: HISTORY.versions };
  assert.equal(versionRows(legacy).next, 3);        // latest + 1
  assert.equal(versionRows({}).next, 1);
  assert.equal(versionRows(null).latest, 0);
  assert.deepEqual(versionRows(null).rows, []);
});

test('published is counted from the statuses, never guessed', () => {
  assert.equal(versionRows(HISTORY).published, 1);
  assert.equal(versionRows({ versions: [] }).published, 0);
});

test('rows without a numeric version are ignored rather than rendered blank', () => {
  const noisy = {
    versions: [
      null,
      'v1',
      { id: 'x' },
      { id: 'y', version: '2' },
      { id: 'z', version: 3, status: 'retired', retired_at: '2026-01-01T00:00:00' },
    ],
  };
  const { rows } = versionRows(noisy);
  assert.deepEqual(rows.map((r) => r.id), ['z']);
  assert.equal(rows[0].retired, true);

/* --------------------------------------------------------- route contract */

test('the versions route is read-only, scoped, and reuses the policy', () => {
  const source = routeSource();
  assert.match(source, /require_permission\("org\.read"\)/);
  assert.match(source, /_visible_or_404\(/);
  assert.match(source, /policy\.versions_of\(/);
  assert.match(source, /policy\.next_version\(/);
  assert.match(source, /policy\.SELECTABLE_STATUS/);
  // A read must not write to the append-only trail.
  assert.doesNotMatch(source, /record_audit\(/);
  assert.doesNotMatch(source, /record_platform_audit\(/);
  assert.doesNotMatch(source, /session\.commit\(/);
});

test('the family is the tuple the unique constraint already uses', () => {
  const source = routeSource();
  assert.match(source, /VoicePack\.organization_id == pack\.organization_id/);
  assert.match(source, /VoicePack\.language == pack\.language/);
  assert.match(source, /VoicePack\.voice_name == pack\.voice_name/);
  assert.match(ROUTER,
    /UniqueConstraint\("organization_id", "language", "voice_name", "version"/);
});

test('the route is declared before the sibling static routes it shares a prefix with', () => {
  assert.ok(ROUTER.indexOf('"/{pack_id}/versions"') > -1);
  assert.ok(ROUTER.indexOf('"/{pack_id}/versions"') < ROUTER.indexOf('"/{pack_id}/preview"'));
  assert.ok(ROUTER.indexOf('"/{pack_id}/versions"') < ROUTER.indexOf('"/{pack_id}/assets'));
});

test('the policy still sorts newest first, which the screen relies on', () => {
  const start = POLICY.indexOf('def versions_of');
  assert.ok(start > -1, 'policy.versions_of was removed');
  const body = POLICY.slice(start, start + 900);
  assert.match(body, /reverse=True/);
});

test('the page asks the server for the history and renders it', () => {
  assert.match(PAGE, /\/versions'\)/);
  assert.match(PAGE, /t\('vpVersionsTitle'\)/);
  assert.match(PAGE, /<VersionList history=\{history\} selectedId=\{selected\.id\} \/>/);
  // A failure of the second read must not raise over the pack itself.
  assert.match(PAGE, /setHistory\(null\);/);
});

test('the history sentences exist in both languages', () => {
  ['vpVersionsTitle', 'vpVersionsNext', 'vpVersionsCurrent', 'vpVersionsSelectable']
    .forEach((key) => {
      assert.ok(DICT.en[key], 'missing English ' + key);
      assert.ok(DICT.bn[key], 'missing Bangla ' + key);
    });
});

});
