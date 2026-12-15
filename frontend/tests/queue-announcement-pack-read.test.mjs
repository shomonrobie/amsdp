/* O-P3A6-1 — the queue terminal reads its pack with `queue.view`, not `org.read`.
 *
 * The defect this pins: a `branch_admin` or a `receptionist` holds `queue.view`
 * and no `org.read`, the panel pre-checked `can('org.read', user)` and never
 * issued the request, and the terminal spoke the built-in draft forever while the
 * descriptor claimed the session had no organisation. The fix is a narrow,
 * `queue.view`-gated read plus an honest reason contract.
 *
 * The contracts asserted here were read from the backend:
 * `backend/organization/announcement_config.py` (`get_organization_pack_selection`
 * → `{language, voice_packs, sources, warnings}`) and
 * `backend/common/permissions.py` (the role matrix the client mirrors).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { ROLE_PERMISSIONS, hasPermission } from '../lib/auth.js';
import {
  PACK_REASON, announcementPackPath, loadPublishedPack,
} from '../lib/announcements/published-pack.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const PANEL = fs.readFileSync(
  path.join(FE, 'components', 'queue', 'QueueAnnouncements.js'), 'utf8');

const ORG = '7f0a1c2e-0000-4000-8000-000000000001';
const PACK = 'vp-0001';

/** Every role that operates a queue at a facility. */
const QUEUE_ROLES = ['branch_admin', 'receptionist', 'doctor', 'assistant',
  'floor_assistant', 'doctor_assistant'];

function builtin() {
  return { id: 'platform.bn.draft.v1', language: 'bn', version: 1,
           scope: 'platform', source: 'builtin', status: 'draft',
           basePath: '/audio', manifest: { assets: [] } };
}

/** The narrow route's answer, in the documented shape. */
function selection(packId = PACK, source = 'organization') {
  return {
    language: 'bn',
    voice_packs: { bn: packId, en: null },
    sources: { bn: source, en: 'none' },
    warnings: [],
  };
}

/**
 * A stand-in for the two authenticated reads. Every manifest request answers for
 * the pack id in its own path, so a test can assert which pack was fetched.
 */
function fakeApi(options = {}) {
  const calls = [];
  const path_ = announcementPackPath(ORG);
  const json = async (target) => {
    calls.push(target);
    if (target === path_) {
      if (options.selectionError) throw options.selectionError;
      return options.selection === undefined ? selection() : options.selection;
    }
    const m = /^\/api\/v1\/voice-packs\/([^/]+)\/manifest$/.exec(target);
    if (m) {
      if (options.manifestError) throw options.manifestError;
      const id = decodeURIComponent(m[1]);
      return { id, language: 'bn', version: 1, status: 'published',
               manifest: { assets: [
                 { id: 'bn.phrase.token-number', playbackFile: 'bn/phrase/token-number.wav' },
                 { id: 'bn.digit.1', playbackFile: 'bn/digit/1.wav' },
               ] } };
    }
    throw Object.assign(new Error('unexpected ' + target), { status: 404 });
  };
  const blob = async (target) => {
    calls.push(target);
    if (options.assetError) throw options.assetError;
    return { path: target, size: 4 };
  };
  return { json, blob, calls };
}

function loaderOptions(api, extra = {}) {
  return {
    organizationId: ORG,
    language: 'bn',
    builtin: builtin(),
    requestJson: api.json,
    requestBlob: api.blob,
    createObjectURL: (blob) => 'blob:' + blob.path,
    revokeObjectURL: () => {},
    ...extra,
  };
}


// ---------------------------------------------------------------------------
// 1. The role the panel runs as, and the capability it needs
// ---------------------------------------------------------------------------

test('a queue terminal holds queue.view and no org.read', () => {
  for (const role of QUEUE_ROLES) {
    const user = { role, organization_id: ORG };
    assert.equal(hasPermission(user, 'queue.view'), true, role + ' must hold queue.view');
    assert.equal(hasPermission(user, 'org.read'), false, role + ' must not hold org.read');
  }
  // The client mirror is the server matrix, entry for entry (the mirror test
  // enforces the whole table); this pins the two entries the fix turns on.
  assert.deepEqual(Object.keys(ROLE_PERMISSIONS).sort(),
    ['assistant', 'branch_admin', 'doctor', 'doctor_assistant', 'floor_assistant',
      'org_admin', 'receptionist', 'super_admin']);
});

test('the panel asks without a capability pre-gate, and only when a tenant exists', () => {
  assert.match(PANEL, /const organizationId = \(user && user\.organization_id\) \|\| '';/);
  assert.match(PANEL, /if \(builtin && organizationId\) \{/);
  // The old pre-gate is what made the request impossible for four of six roles.
  assert.ok(!/can\('org\.read', user\)/.test(PANEL), 'the org.read pre-gate is gone');
});

test('the request goes through the authenticated apiFetch, scoped to the token', () => {
  assert.match(PANEL, /import \{ getUser, getToken, apiFetch \} from '\.\.\/\.\.\/lib\/auth';/);
  assert.match(PANEL, /requestJson: \(path\) => apiFetch\(path\)/);
  assert.match(PANEL, /organizationId,/);
});


// ---------------------------------------------------------------------------
// 2. The route the terminal reads
// ---------------------------------------------------------------------------

test('the terminal reads the narrow pack-selection route', () => {
  assert.equal(announcementPackPath(ORG), '/api/v1/orgs/' + ORG + '/announcement-pack');
  assert.ok(!/announcement-config/.test(announcementPackPath(ORG)));
  for (const bad of ['', ' ', '../admin', 'a/b', 'a b', null, 7]) {
    assert.equal(announcementPackPath(bad), '', 'accepted ' + JSON.stringify(bad));
  }
});

test('the loader asks for the selection, then the manifest, then the audio', async () => {
  const api = fakeApi();
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.source, 'organization');
  assert.equal(result.pack.id, PACK);
  assert.equal(api.calls[0], '/api/v1/orgs/' + ORG + '/announcement-pack');
  assert.equal(api.calls[1], '/api/v1/voice-packs/' + PACK + '/manifest');
  assert.ok(!api.calls.some((p) => /announcement-config/.test(p)),
    'the configuration surface is never requested');
});


// ---------------------------------------------------------------------------
// 3. A successful answer is spoken
// ---------------------------------------------------------------------------

test('a resolved organization pack is selected and its audio prepared', async () => {
  const api = fakeApi();
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.status, 0);
  assert.equal(result.pack.manifest.assets.length, 2);
  assert.equal(result.urls.size, 2);
  assert.equal(typeof result.revoke, 'function');
  result.revoke();
});

test('a platform default is still reported as the platform', async () => {
  const api = fakeApi({ selection: selection(PACK, 'platform') });
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.source, 'platform');
  assert.equal(result.pack.scope, 'platform');
});


// ---------------------------------------------------------------------------
// 4. Every refusal falls back, with a reason that is true
// ---------------------------------------------------------------------------

test('a refused, failed, malformed or unusable read falls back to the built-in pack', async () => {
  const cases = [
    [{ selectionError: Object.assign(new Error('no'), { status: 403 }) },
      PACK_REASON.NO_CONFIG_PERMISSION, 403],
    [{ selectionError: Object.assign(new Error('no'), { status: 401 }) },
      PACK_REASON.NO_CONFIG_PERMISSION, 401],
    [{ selectionError: Object.assign(new Error('lost')) },
      PACK_REASON.CONFIG_UNREADABLE, 0],
    [{ selectionError: Object.assign(new Error('boom'), { status: 500 }) },
      PACK_REASON.CONFIG_UNREADABLE, 500],
    [{ selection: null }, PACK_REASON.CONFIG_UNREADABLE, 0],
    [{ selection: { voice_packs: null } }, PACK_REASON.CONFIG_UNREADABLE, 0],
    [{ selection: selection(null) }, PACK_REASON.NO_PUBLISHED_PACK, 0],
    [{ manifestError: Object.assign(new Error('gone'), { status: 404 }) },
      PACK_REASON.MANIFEST_UNREADABLE, 0],
    [{ assetError: Object.assign(new Error('gone'), { status: 404 }) },
      PACK_REASON.ASSETS_UNAVAILABLE, 0],
  ];
  for (const [options, reason, status] of cases) {
    const api = fakeApi(options);
    const result = await loadPublishedPack(loaderOptions(api));
    assert.equal(result.reason, reason, JSON.stringify(options));
    assert.equal(result.status, status, JSON.stringify(options));
    assert.equal(result.source, 'builtin', JSON.stringify(options));
    assert.equal(result.pack.id, builtin().id, 'the built-in pack is still usable');
    assert.equal(result.urls.size, 0);
  }
});


// ---------------------------------------------------------------------------
// 5. An organisation that exists is never called missing
// ---------------------------------------------------------------------------

test('no_organization means exactly one thing: the session has no tenant', async () => {
  const api = fakeApi();
  const withoutTenant = await loadPublishedPack(
    loaderOptions(api, { organizationId: '' }));
  assert.equal(withoutTenant.reason, PACK_REASON.NO_ORGANIZATION);
  assert.deepEqual(api.calls, []);

  // An organisation that exists is never labelled missing — not when the read
  // was refused, and not when it was never attempted.
  const refused = await loadPublishedPack(loaderOptions(fakeApi({
    selectionError: Object.assign(new Error('no'), { status: 403 }),
  })));
  assert.equal(refused.reason, PACK_REASON.NO_CONFIG_PERMISSION);
  assert.notEqual(refused.reason, PACK_REASON.NO_ORGANIZATION);

  const notAttempted = await loadPublishedPack({
    organizationId: ORG, language: 'bn', builtin: builtin(),
  });
  assert.equal(notAttempted.reason, PACK_REASON.NO_REQUEST);
  assert.notEqual(notAttempted.reason, PACK_REASON.NO_ORGANIZATION);

  // ... and the panel's own default makes the same distinction.
  assert.match(PANEL,
    /reason: organizationId \? PACK_REASON\.NO_REQUEST : PACK_REASON\.NO_ORGANIZATION,/);
});


// ---------------------------------------------------------------------------
// 6. The reason is kept, and playback stays non-disruptive
// ---------------------------------------------------------------------------

test('the reason and status survive in the descriptor and on the panel', async () => {
  const api = fakeApi({
    selectionError: Object.assign(new Error('no'), { status: 403 }),
  });
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.reason, PACK_REASON.NO_CONFIG_PERMISSION);
  assert.equal(result.status, 403);
  // The panel republishes it as an attribute, not as copy.
  assert.match(PANEL, /setPackInfo\(\{/);
  assert.match(PANEL, /data-pack-reason=\{\(packInfo\.reason \|\| ''\)\}/);
  assert.match(PANEL, /data-pack-source=\{\(packInfo\.source \|\| ''\)\}/);
  // No reason becomes an error surface, and the panel keeps its polite role.
  assert.ok(!/role="alert"/.test(PANEL));
  assert.match(PANEL, /role="status" aria-live="polite"/);
  assert.ok(!/PACK_REASON\.NO_CONFIG_PERMISSION/.test(PANEL),
    'a refusal is a fallback, not a message to the operator');
});


// ---------------------------------------------------------------------------
// 7. The administrator path is unchanged
// ---------------------------------------------------------------------------

test('the administrators keep both capabilities and lose nothing', () => {
  for (const role of ['super_admin', 'org_admin']) {
    const user = { role, organization_id: ORG };
    assert.equal(hasPermission(user, 'queue.view'), true, role);
    assert.equal(hasPermission(user, 'org.read'), true, role);
  }
  // The terminal's route is additive: the configuration route it is *not* is
  // untouched, and no capability assignment moved (the matrix tests prove the
  // table itself; this proves the path the terminal builds).
  assert.ok(!/announcement-config/.test(announcementPackPath(ORG)));
});
