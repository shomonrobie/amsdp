/* P3-2 / A-6 — the queue terminal speaks the *published* voice pack.
 *
 * Before this module the queue panel only ever read the bundled catalogue, so a
 * pack could be uploaded, validated, approved and published and still never be
 * heard.  These tests pin the consumer: which routes it reads, that the audio is
 * fetched with the caller's own credentials, that the `src` it caches is exactly
 * the `src` the player computes, and that every refusal falls back to the
 * built-in catalogue rather than speaking a pack the selection rule rejects.
 *
 * The contracts asserted here were read from the backend, not invented:
 * `backend/organization/voice_packs.py` (the `/manifest` and `/assets/{path}`
 * routes, `_may_stream`) and `backend/organization/announcement_config.py`
 * (the `/api/v1/orgs/{org_id}/announcement-config` view).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { DICT } from '../lib/i18n.js';
import { joinBasePath } from '../lib/announcements/segments.js';
import {
  PACK_REASON, MAX_PACK_CLIPS, announcementConfigPath, packManifestPath,
  assetBasePath, packFromManifest, packClipPaths, fetchPackClips,
  createAssetAudioFactory, loadPublishedPack,
} from '../lib/announcements/published-pack.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (...parts) => fs.readFileSync(path.join(FE, ...parts), 'utf8');

const ORG = '7f0a1c2e-0000-4000-8000-000000000001';
const PACK = 'vp-0001';
const BASE = assetBasePath(PACK);

const ASSETS = [
  { id: 'en.phrase.token-number', playbackFile: 'en/phrase/token-number.wav',
    category: 'phrase', spokenText: 'Token number' },
  { id: 'en.digit.1', playbackFile: 'en/digit/1.wav', category: 'digit' },
];

function manifestOf(id = PACK, assets = ASSETS, language = 'en') {
  return { id, language, version: 2, status: 'published',
           manifest: { assets }, manifest_checksum: 'abc123' };
}

/** The built-in catalogue descriptor the panel hands in as the fallback. */
function builtin() {
  return { id: 'platform.en.draft.v1', language: 'en', version: 1,
           scope: 'platform', source: 'builtin', status: 'draft',
           basePath: '/audio', manifest: { assets: [] } };
}

/**
 * A stand-in for the two authenticated reads, so the loader is exercised without
 * a backend. Every manifest request answers for the pack id in its own path, so
 * a test can assert *which* pack was fetched.
 */
function fakeApi(options = {}) {
  const calls = [];
  const configPath = announcementConfigPath(ORG);
  const json = async (target) => {
    calls.push(target);
    if (target === configPath) {
      if (options.configError) throw options.configError;
      return options.config || {};
    }
    const m = /^\/api\/v1\/voice-packs\/([^/]+)\/manifest$/.exec(target);
    if (m) {
      if (options.manifestError) throw options.manifestError;
      const id = decodeURIComponent(m[1]);
      return options.manifest ? options.manifest(id) : manifestOf(id);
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
    language: 'en',
    builtin: builtin(),
    requestJson: api.json,
    requestBlob: api.blob,
    createObjectURL: (blob) => 'blob:' + blob.path,
    revokeObjectURL: () => {},
    ...extra,
  };
}


// ---------------------------------------------------------------------------
// 1. The routes, and nothing invented
// ---------------------------------------------------------------------------

test('the routes are the ones the backend actually serves', () => {
  assert.equal(announcementConfigPath(ORG), '/api/v1/orgs/' + ORG + '/announcement-config');
  assert.equal(packManifestPath(PACK), '/api/v1/voice-packs/vp-0001/manifest');
  assert.equal(BASE, '/api/v1/voice-packs/vp-0001/assets');
  // A pack id is one path segment or it is not used at all: an id that could
  // climb out of its own route is refused here, before a request is built.
  for (const bad of ['', ' ', '../admin', 'a/b', 'a b', 'x?y=1', '#frag', null, 7, {}]) {
    assert.equal(announcementConfigPath(bad), '', 'accepted org id ' + JSON.stringify(bad));
    assert.equal(packManifestPath(bad), '', 'accepted pack id ' + JSON.stringify(bad));
    assert.equal(assetBasePath(bad), '', 'accepted base id ' + JSON.stringify(bad));
  }
});

test('a manifest answer becomes a descriptor the player can use', () => {
  const pack = packFromManifest(manifestOf(), 'platform');
  assert.equal(pack.id, PACK);
  assert.equal(pack.language, 'en');
  assert.equal(pack.version, 2);
  assert.equal(pack.status, 'published');
  // The manifest route carries no `basePath`: organisation packs are not static
  // files, so the base is the authenticated asset route for that pack id.
  assert.equal(pack.basePath, BASE);
  assert.equal(pack.scope, 'platform');
  assert.equal(pack.source, 'platform');
  assert.equal(pack.manifest.assets.length, ASSETS.length);
  assert.equal(packFromManifest(manifestOf(), 'organization').source, 'organization');
});

test('an answer that is not a manifest is refused rather than guessed at', () => {
  for (const bad of [null, undefined, {}, { id: PACK }, { id: PACK, manifest: {} },
    { manifest: { assets: [] } }, { id: '../x', manifest: { assets: [] } },
    { id: PACK, manifest: { assets: {} } }]) {
    assert.equal(packFromManifest(bad), null, 'accepted ' + JSON.stringify(bad));
  }
});

// ---------------------------------------------------------------------------
// 2. The cached key is exactly the key the player will look up
// ---------------------------------------------------------------------------

test('every clip is keyed by the src the player computes', () => {
  const pack = packFromManifest(manifestOf());
  const { clips, refused } = packClipPaths(pack);
  assert.equal(clips.length, 2);
  assert.deepEqual(refused, []);
  clips.forEach((clip, i) => {
    const file = ASSETS[i].playbackFile;
    // `joinBasePath` is the player's own rule (`segments.js`), so the two cannot
    // drift: the object URL is stored under the string the player will ask for.
    assert.equal(clip.src, joinBasePath(BASE, file));
    assert.equal(clip.src, BASE + '/' + file);
    assert.equal(clip.path, BASE + '/' + file);
    assert.equal(clip.assetId, ASSETS[i].id);
  });
});

test('a path that would not survive re-validation is refused, not fetched', () => {
  const pack = packFromManifest(manifestOf(PACK, [
    { id: 'ok', playbackFile: 'en/phrase/ok.wav' },
    { id: 'climb', playbackFile: '../secret.wav' },
    { id: 'absolute', playbackFile: '/etc/passwd' },
    { id: 'space', playbackFile: 'en/phrase/has space.wav' },
    { id: 'not-audio', playbackFile: '' },
  ]));
  const { clips, refused } = packClipPaths(pack);
  assert.deepEqual(clips.map((c) => c.assetId), ['ok']);
  assert.deepEqual(refused.sort(), ['absolute', 'climb', 'space']);
});

test('an empty pack is refused rather than reported as ready', async () => {
  const pack = packFromManifest(manifestOf(PACK, []));
  const result = await fetchPackClips({ pack, request: async () => ({}),
    createObjectURL: () => 'blob:x' });
  assert.equal(result.ok, false);
  assert.equal(result.reason, PACK_REASON.ASSETS_UNAVAILABLE);
});

// ---------------------------------------------------------------------------
// 3. Audio is fetched with the caller's credentials, and released
// ---------------------------------------------------------------------------

test('the pack audio is fetched per clip and held as object URLs', async () => {
  const revoked = [];
  const asked = [];
  const pack = packFromManifest(manifestOf());
  const result = await fetchPackClips({
    pack,
    request: async (p) => { asked.push(p); return { path: p }; },
    createObjectURL: (blob) => 'blob:' + blob.path,
    revokeObjectURL: (url) => revoked.push(url),
  });
  assert.equal(result.ok, true);
  assert.equal(result.reason, PACK_REASON.READY);
  assert.deepEqual(asked.sort(), [
    BASE + '/en/digit/1.wav', BASE + '/en/phrase/token-number.wav',
  ]);
  assert.equal(result.urls.size, 2);
  assert.equal(result.urls.get(BASE + '/en/phrase/token-number.wav'),
    'blob:' + BASE + '/en/phrase/token-number.wav');

  result.revoke();
  assert.equal(result.urls.size, 0, 'revoking drops the map, not just the bytes');
  assert.equal(revoked.length, 2, 'every object URL is released');
  assert.equal(new Set(revoked).size, 2, 'no URL is released twice');
});

test('a pack that cannot be fetched completely leaks nothing', async () => {
  const revoked = [];
  const pack = packFromManifest(manifestOf());
  const result = await fetchPackClips({
    pack,
    request: async (p) => {
      if (p.endsWith('1.wav')) throw Object.assign(new Error('gone'), { status: 404 });
      return { path: p };
    },
    createObjectURL: (blob) => 'blob:' + blob.path,
    revokeObjectURL: (url) => revoked.push(url),
  });
  assert.equal(result.ok, false);
  assert.equal(result.reason, PACK_REASON.ASSETS_UNAVAILABLE);
  assert.equal(result.urls.size, 0, 'a half-loaded pack never reaches the player');
  assert.equal(revoked.length, 1, 'the clip that did load is released');
});

test('an oversized pack is not prefetched onto a terminal', async () => {
  assert.equal(MAX_PACK_CLIPS, 60);
  const assets = Array.from({ length: MAX_PACK_CLIPS + 1 }, (_v, i) => (
    { id: 'a' + i, playbackFile: 'en/phrase/a' + i + '.wav' }));
  const pack = packFromManifest(manifestOf(PACK, assets));
  let asked = 0;
  const result = await fetchPackClips({
    pack,
    request: async () => { asked += 1; return {}; },
    createObjectURL: () => 'blob:x',
  });
  assert.equal(result.ok, false);
  assert.equal(result.reason, PACK_REASON.PACK_TOO_LARGE);
  assert.equal(asked, 0, 'nothing is downloaded before the size is known');
});

// ---------------------------------------------------------------------------
// 4. The player is handed a URL for a pack clip, and its own path otherwise
// ---------------------------------------------------------------------------

test('the audio factory maps a pack src onto its object URL', () => {
  const src = BASE + '/en/phrase/token-number.wav';
  const urls = new Map([[src, 'blob:org-pack-1']]);
  const seen = [];
  const factory = createAssetAudioFactory(urls, (url) => { seen.push(url); return { url }; });

  assert.deepEqual(factory(src), { url: 'blob:org-pack-1' });
  // A built-in catalogue path is not in the map, so it is passed through: the
  // same player serves both sources and is never rebuilt when the pack changes.
  assert.deepEqual(factory('/audio/en/phrase/token-number.wav'),
    { url: '/audio/en/phrase/token-number.wav' });
  // A late read of a replaced map is still the live map, not a snapshot.
  const live = new Map();
  const viaClosure = createAssetAudioFactory(() => live, (url) => { seen.push(url); return { url }; });
  live.set(src, 'blob:org-pack-2');
  assert.deepEqual(viaClosure(src), { url: 'blob:org-pack-2' });
  assert.equal(seen.length, 3);
});

// ---------------------------------------------------------------------------
// 5. Which pack is in force — and every way it is refused
// ---------------------------------------------------------------------------

function configWith(packId, source = 'organization') {
  return {
    organization_id: ORG,
    organization: { language: 'en', voice_packs: { en: packId } },
    platform: { language: 'bn', voice_packs: {} },
    resolved: { language: 'en', voice_packs: { en: packId, bn: null },
                sources: { en: source }, warnings: [] },
    available_packs: [],
  };
}

test('the server’s resolved answer is the pack the terminal speaks', async () => {
  const api = fakeApi({ config: configWith(PACK) });
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.source, 'organization');
  assert.equal(result.pack.id, PACK);
  assert.equal(result.pack.basePath, BASE);
  assert.equal(result.urls.size, 2, 'the whole pack is ready to speak');
  // The configuration is read first, then the manifest, then the audio.
  assert.equal(api.calls[0], '/api/v1/orgs/' + ORG + '/announcement-config');
  assert.equal(api.calls[1], packManifestPath(PACK));
  assert.deepEqual(api.calls.slice(2).sort(), [
    BASE + '/en/digit/1.wav', BASE + '/en/phrase/token-number.wav',
  ]);
});

test('a platform default is reported as the platform', async () => {
  const api = fakeApi({ config: configWith(PACK, 'platform') });
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.source, 'platform');
  assert.equal(result.pack.scope, 'platform');
  assert.equal(result.pack.source, 'platform');
});

test('nothing published falls back to the built-in pack', async () => {
  const api = fakeApi({ config: configWith(null) });
  const result = await loadPublishedPack(loaderOptions(api));
  assert.equal(result.reason, PACK_REASON.NO_PUBLISHED_PACK);
  assert.equal(result.source, 'builtin');
  assert.equal(result.pack.id, builtin().id);
  assert.equal(result.urls.size, 0);
  assert.equal(result.revoke, null);
  assert.ok(!api.calls.some((p) => /\/voice-packs\//.test(p)),
    'no pack is even fetched when none is in force');
});

test('without the server answer the precedence rule still decides', async () => {
  // The same rule the configuration screen shows (W3), applied to the same
  // inputs, for a server that does not return `resolved`.
  const config = {
    organization_id: ORG,
    organization: { language: 'en', voice_packs: { en: 'vp-org' } },
    platform: { language: 'en', voice_packs: { en: 'vp-platform' } },
    available_packs: [
      { id: 'vp-org', language: 'en', status: 'published' },
      { id: 'vp-platform', language: 'en', status: 'published' },
    ],
  };
  const org = await loadPublishedPack(loaderOptions(fakeApi({ config })));
  assert.equal(org.pack.id, 'vp-org');
  assert.equal(org.source, 'organization');

  // A draft organisation pack is not selectable, so the platform default wins.
  const draft = {
    ...config,
    available_packs: [
      { id: 'vp-org', language: 'en', status: 'draft' },
      { id: 'vp-platform', language: 'en', status: 'published' },
    ],
  };
  const platform = await loadPublishedPack(loaderOptions(fakeApi({ config: draft })));
  assert.equal(platform.pack.id, 'vp-platform');
  assert.equal(platform.source, 'platform');

  // A pack in another language is never substituted for the one asked for.
  const wrongLanguage = {
    ...config,
    available_packs: [{ id: 'vp-org', language: 'bn', status: 'published' }],
    platform: { language: 'en', voice_packs: {} },
  };
  const none = await loadPublishedPack(loaderOptions(fakeApi({ config: wrongLanguage })));
  assert.equal(none.reason, PACK_REASON.NO_PUBLISHED_PACK);
  assert.equal(none.source, 'builtin');
});

test('a terminal with no organisation reads no configuration at all', async () => {
  const api = fakeApi({ config: configWith(PACK) });
  const result = await loadPublishedPack(loaderOptions(api, { organizationId: '' }));
  assert.equal(result.reason, PACK_REASON.NO_ORGANIZATION);
  assert.equal(result.source, 'builtin');
  assert.deepEqual(api.calls, [], 'nothing is requested without an organisation');
});

test('a refused configuration read is reported, and the terminal still speaks', async () => {
  for (const [status, reason] of [[403, PACK_REASON.NO_CONFIG_PERMISSION],
    [401, PACK_REASON.NO_CONFIG_PERMISSION],
    [500, PACK_REASON.CONFIG_UNREADABLE], [0, PACK_REASON.CONFIG_UNREADABLE]]) {
    const api = fakeApi({
      configError: Object.assign(new Error('refused'), status ? { status } : {}),
    });
    const result = await loadPublishedPack(loaderOptions(api));
    assert.equal(result.reason, reason, 'status ' + status);
    assert.equal(result.source, 'builtin');
    assert.equal(result.pack.id, builtin().id, 'the built-in pack is still there');
  }
  // A caller without `org.read` is not told anything about the pack library: the
  // refusal is a 403/401 from the server, and the client reports a fallback, not
  // the reason the server refused.
  assert.equal(PACK_REASON.NO_CONFIG_PERMISSION, 'no_config_permission');
});

test('an unreadable manifest or unusable audio falls back to the built-in pack', async () => {
  const unreadable = await loadPublishedPack(loaderOptions(fakeApi({
    config: configWith(PACK),
    manifestError: Object.assign(new Error('gone'), { status: 404 }),
  })));
  assert.equal(unreadable.reason, PACK_REASON.MANIFEST_UNREADABLE);
  assert.equal(unreadable.source, 'builtin');

  const notAManifest = await loadPublishedPack(loaderOptions(fakeApi({
    config: configWith(PACK),
    manifest: () => ({ id: PACK }),
  })));
  assert.equal(notAManifest.reason, PACK_REASON.MANIFEST_UNREADABLE);

  const revoked = [];
  const noAudio = await loadPublishedPack(loaderOptions(fakeApi({
    config: configWith(PACK),
    assetError: Object.assign(new Error('gone'), { status: 404 }),
  }), { revokeObjectURL: (url) => revoked.push(url) }));
  assert.equal(noAudio.reason, PACK_REASON.ASSETS_UNAVAILABLE);
  assert.equal(noAudio.source, 'builtin');
  assert.equal(noAudio.urls.size, 0);
  assert.equal(noAudio.revoke, null, 'a fallback holds no URLs to release');
});

// ---------------------------------------------------------------------------
// 6. The panel and the tracking page are wired to this, and to nothing else
// ---------------------------------------------------------------------------

const PANEL = read('components', 'queue', 'QueueAnnouncements.js');
const TRACK = read('pages', 'track', '[token].js');

test('the queue panel asks for the published pack, then falls back', () => {
  assert.match(PANEL, /import \{\s*loadPublishedPack, createAssetAudioFactory,\s*\}/);
  assert.match(PANEL, /loadPublishedPack\(\{/);
  // Only a caller who may read the organisation reads its configuration — the
  // panel does not probe a route the server would refuse.
  assert.match(PANEL, /can\('org\.read', user\)/);
  // The bytes are read with the caller's own bearer token: an organisation pack
  // is never a public URL.
  assert.match(PANEL, /Authorization: 'Bearer ' \+ token/);
  // The built-in catalogue is still the last resort, through the same resolver.
  assert.match(PANEL, /resolveAnnouncementConfig\(\{ builtin: \{ \[language\]: builtin \} \}\)/);
  // A published pack is used as it came back; it is never relabelled a built-in.
  assert.match(PANEL, /published\.pack && published\.source !== 'builtin'/);
  // Object URLs are released on unmount, so a page left open does not hold audio.
  assert.match(PANEL, /if \(releaseAssets\) releaseAssets\(\);/);
});

test('the panel can say which pack is in force', () => {
  assert.match(PANEL, /data-testid="announce-pack"/);
  assert.match(PANEL, /state\.packId/);
  assert.match(PANEL, /t\('announcePackInForce'\)/);
  for (const lang of ['bn', 'en']) {
    assert.ok(String(DICT[lang].announcePackInForce).trim().length > 0,
      lang + '.announcePackInForce is empty');
  }
});

test('the tracking page carries a real language control', () => {
  // The read and the write are the one i18n mechanism, not a page-local copy.
  assert.match(TRACK, /import \{ tIn, getLocale, setLocale \} from '\.\.\/\.\.\/lib\/i18n'/);
  assert.match(TRACK, /return getLocale\(\) === 'en' \? 'en' : 'bn';/);
  assert.match(TRACK, /setLocale\(next\);/);
  assert.ok(!/sessionStorage/.test(TRACK), 'the page does not read storage itself');
  // The control is on the card, and is offered while loading and on error too.
  assert.match(TRACK, /className="dqds-lang"/);
  assert.match(TRACK, /data-testid="pqt-lang"/);
  const button = TRACK.slice(TRACK.indexOf('const langButton'));
  assert.match(button, /tr\('pqtLangSwitchLabel'\)/);
  assert.match(button, /tr\('pqtLangSwitch'\)/);
  assert.equal(TRACK.split('{langButton}').length - 1, 3,
    'offered on the card, while loading and on error');
});

test('the switch names the other language, in both directions', () => {
  for (const lang of ['bn', 'en']) {
    assert.ok(String(DICT[lang].pqtLangSwitch).trim().length > 0,
      lang + '.pqtLangSwitch is empty');
    assert.ok(String(DICT[lang].pqtLangSwitchLabel).trim().length > 0,
      lang + '.pqtLangSwitchLabel is empty');
  }
  assert.notEqual(DICT.bn.pqtLangSwitch, DICT.en.pqtLangSwitch,
    'the button must name the language it switches to');
});

test('the language control is screen-only: the card prints without it', () => {
  const css = read('styles', 'global.css');
  assert.match(css, /\.dqds-lang \{/, 'the control has a style');
  const hide = css.indexOf('.pqt-print-side button, nav, .dqds-lang { display:none !important; }');
  assert.ok(hide > -1, 'the control is hidden when the card is printed');
  assert.ok(css.lastIndexOf('@media print', hide) > css.indexOf('.pqt-card'),
    'the hide rule sits inside the tracking page print block');
});
