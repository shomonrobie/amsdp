/* W6.1 / MP-04 — the audition rules, and the contract they must not break.
 *
 * The page's "Audition" button used to open a panel of metadata: a reviewer could
 * approve a voice they had never heard. The rules that make an audition real live
 * in `lib/voice-pack-audition.js`, so they are tested here without a browser —
 * and, as in `voice-pack-admin.test.mjs`, the tests also read the backend and the
 * JSX so the mirror cannot drift from the route that actually serves the bytes.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  ASSET_BASE_PREFIX, AUDITION, FAILURE, MAX_AUDITION_CLIPS, MAX_PLAYBACK_FILE,
  PLAY_RESULT, SEGMENT_RE, auditionClips, auditionPath,
  createAuditionController,
} from '../lib/voice-pack-audition.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const read = (...parts) => fs.readFileSync(path.join(...parts), 'utf8');
const PAGE = read(FE, 'pages', 'voice-packs.js');
const PANEL = read(FE, 'components', 'voice-packs', 'PackAudition.js');
const LIB = read(FE, 'lib', 'voice-pack-audition.js');
const ROUTER = read(REPO, 'backend', 'organization', 'voice_packs.py');
const POLICY = read(REPO, 'backend', 'organization', 'voice_pack_policy.py');

const BASE = '/api/v1/voice-packs/platform.en.female.v1/assets';

/** A descriptor exactly as `policy.pack_descriptor` shapes it. */
function descriptor(assets, basePath = BASE) {
  return { id: 'platform.en.female.v1', language: 'en', version: 1, basePath, assets };
}

/** A media element that can be driven by the test. */
function fakeAudio(url) {
  const listeners = {};
  const element = {
    url,
    src: url,
    played: 0,
    paused: 0,
    ended: false,
    addEventListener(name, fn) { (listeners[name] = listeners[name] || []).push(fn); },
    removeEventListener(name, fn) {
      listeners[name] = (listeners[name] || []).filter((item) => item !== fn);
    },
    play() { element.played += 1; return Promise.resolve(); },
    pause() { element.paused += 1; },
    fire(name) { (listeners[name] || []).slice().forEach((fn) => fn()); },
    listenerCount(name) { return (listeners[name] || []).length; },
  };
  return element;
}

/** A controller wired to observable fakes. */
function harness(overrides = {}) {
  const created = [];
  const revoked = [];
  const elements = [];
  const requests = [];
  const controller = createAuditionController({
    request: (p) => {
      requests.push(p);
      return Promise.resolve({ bytes: p });
    },
    createObjectURL: (blob) => {
      const url = 'blob:test/' + created.length;
      created.push({ url, blob });
      return url;
    },
    revokeObjectURL: (url) => revoked.push(url),
    audioFactory: (src) => {
      const element = fakeAudio(src);
      elements.push(element);
      return element;
    },
    ...overrides,
  });
  return { controller, requests, created, revoked, elements };
}

/* ------------------------------------------------------------------ paths */

test('the audition path is the asset route the server actually serves', () => {
  assert.equal(auditionPath(BASE, 'en/phrase/welcome.wav'),
    BASE + '/en/phrase/welcome.wav');
  // The router declares `/assets/{asset_path:path}`, so one slash is a segment.
  assert.match(ROUTER, /assets\/\{asset_path:path\}/);
  assert.equal(ASSET_BASE_PREFIX, '/api/v1/voice-packs/');
  assert.ok(BASE.startsWith(ASSET_BASE_PREFIX));
});

test('a path that would escape the pack directory is refused, never encoded away', () => {
  const bad = [
    '..',
    '../secret.wav',
    'en/../../secret.wav',
    '/etc/passwd',
    'en\\phrase\\welcome.wav',
    'en/phrase/welcome .wav',
    '',
    'en/phrase/.hidden.wav',
  ];
  bad.forEach((file) => {
    assert.equal(auditionPath(BASE, file), '', 'accepted ' + JSON.stringify(file));
  });
});

test('a base that is not the voice-pack asset route is refused', () => {
  [
    '', '/', '//evil.example/x', 'https://evil.example/assets',
    '/audio', '/api/v1/queue/1/announcement', '/api/v1/voice-packs',
    '/api/v1/voice-packs/../admin',
    '/api/v1/voice-packs/x/assets ',
  ].forEach((base) => {
    assert.equal(auditionPath(base, 'welcome.wav'), '', 'accepted base ' + JSON.stringify(base));
  });
});

test('the segment rule is the policy rule, not a second opinion', () => {
  const declared = POLICY.match(/SAFE_SEGMENT_RE = re\.compile\(r"(\^[^"]+)"/);
  assert.ok(declared, 'policy no longer declares SAFE_SEGMENT_RE');
  assert.equal(SEGMENT_RE.source, declared[1]);
  assert.equal(MAX_PLAYBACK_FILE, 200);
});

test('only audio assets become clips, in manifest order, without duplicates', () => {
  const { clips, refused } = auditionClips(descriptor([
    { id: 'en.phrase.welcome', playbackFile: 'en/phrase/welcome.wav', required: true },
    { id: 'en.digit.table', playbackFile: '' },                       // not audio
    { id: 'en.phrase.room', playbackFile: 'en/phrase/room.wav' },
    { id: 'en.phrase.welcome2', playbackFile: 'en/phrase/welcome.wav' }, // duplicate file
    'not-an-object',
    { id: 'en.phrase.broken', playbackFile: 'en/../../escape.wav' },
  ]));

  assert.deepEqual(clips.map((c) => c.assetId),
    ['en.phrase.welcome', 'en.phrase.room']);
  assert.equal(clips[0].required, true);
  assert.equal(clips[0].path, BASE + '/en/phrase/welcome.wav');
  assert.deepEqual(refused, [{ assetId: 'en.phrase.broken', reason: FAILURE.UNSAFE_PATH }]);
});

test('a pack with no playable clip reports zero clips and no refusals', () => {
  assert.deepEqual(auditionClips(descriptor([{ id: 'table', playbackFile: '' }])),
    { clips: [], refused: [] });
  assert.deepEqual(auditionClips(null), { clips: [], refused: [] });
});

test('the clip list is bounded and the excess is reported, not silently dropped', () => {
  const assets = [];
  for (let i = 0; i <= MAX_AUDITION_CLIPS; i += 1) {
    assets.push({ id: 'clip' + i, playbackFile: 'en/phrase/clip' + i + '.wav' });
  }
  const { clips, refused } = auditionClips(descriptor(assets));
  assert.equal(clips.length, MAX_AUDITION_CLIPS);
  assert.equal(refused.length, 1);
  assert.equal(refused[0].reason, FAILURE.TOO_MANY);
});

test('a descriptor without a base path yields no clips at all', () => {
  const bare = { manifest: { assets: [{ id: 'a', playbackFile: 'a.wav' }] } };
  const { clips, refused } = auditionClips(bare);
  assert.equal(clips.length, 0);
  assert.deepEqual(refused, [{ assetId: 'a', reason: FAILURE.UNSAFE_PATH }]);
});


/* ------------------------------------------------------------- controller */

const ONE = [{ id: 'en.phrase.welcome', playbackFile: 'en/phrase/welcome.wav' }];
const tick = () => new Promise((resolve) => setImmediate(resolve));

test('one clip plays through the authenticated route and is released when it ends', async () => {
  const h = harness();
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');

  await tick();
  assert.deepEqual(h.requests, [BASE + '/en/phrase/welcome.wav']);
  assert.equal(h.elements.length, 1);
  assert.equal(h.elements[0].url, h.created[0].url);
  assert.equal(h.elements[0].played, 1);
  assert.equal(h.controller.getState().status, AUDITION.PLAYING);

  h.elements[0].fire('ended');
  const result = await playing;
  assert.deepEqual(result,
    { status: PLAY_RESULT.PLAYED, assetId: 'en.phrase.welcome', reason: '' });
  assert.deepEqual(h.revoked, [h.created[0].url]);
  assert.equal(h.controller.getState().status, AUDITION.IDLE);
  assert.equal(h.controller.isBusy(), false);
});

test('an unknown clip is refused before anything is fetched', async () => {
  const h = harness();
  h.controller.load(descriptor(ONE));
  assert.deepEqual(await h.controller.play('does.not.exist'),
    { status: PLAY_RESULT.FAILED, assetId: 'does.not.exist', reason: FAILURE.NO_CLIP });
  assert.deepEqual(h.requests, []);
});

test('a controller with no byte fetch refuses instead of pretending to play', async () => {
  const h = harness({ request: null });
  h.controller.load(descriptor(ONE));
  assert.equal((await h.controller.play('en.phrase.welcome')).reason, FAILURE.NO_REQUEST);
  assert.equal(h.elements.length, 0);
});

test('an authorisation failure is reported, and no blob URL is created', async () => {
  const h = harness({
    request: () => Promise.reject(Object.assign(new Error('nope'), { status: 403 })),
  });
  h.controller.load(descriptor(ONE));
  const result = await h.controller.play('en.phrase.welcome');
  assert.equal(result.status, PLAY_RESULT.FAILED);
  assert.equal(result.reason, FAILURE.FORBIDDEN);
  assert.equal(h.created.length, 0);
  assert.equal(h.controller.getState().reason, FAILURE.FORBIDDEN);
});

test('a missing asset is reported as missing, not as a permission problem', async () => {
  const h = harness({
    request: () => Promise.reject(Object.assign(new Error('gone'), { status: 404 })),
  });
  h.controller.load(descriptor(ONE));
  assert.equal((await h.controller.play('en.phrase.welcome')).reason, FAILURE.NOT_FOUND);
});

test('a media element that errors ends the audition and releases its URL', async () => {
  const h = harness();
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');
  await tick();
  h.elements[0].fire('error');
  assert.deepEqual(await playing,
    { status: PLAY_RESULT.FAILED, assetId: 'en.phrase.welcome', reason: FAILURE.MEDIA_ERROR });
  assert.deepEqual(h.revoked, [h.created[0].url]);
});

test('a browser that refuses to start playback is a refusal, not a silent success', async () => {
  const h = harness({
    audioFactory: (src) => Object.assign(fakeAudio(src), {
      play: () => Promise.reject(new Error('NotAllowedError')),
    }),
  });
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');
  await tick();
  await tick();
  assert.equal((await playing).reason, FAILURE.AUDIO_UNAVAILABLE);
  assert.deepEqual(h.revoked, [h.created[0].url]);
});

test('a second clip cannot start while the first is in flight', async () => {
  let release;
  let calls = 0;
  const h = harness({
    request: () => { calls += 1; return new Promise((resolve) => { release = resolve; }); },
  });
  h.controller.load(descriptor([
    { id: 'a', playbackFile: 'a.wav' },
    { id: 'b', playbackFile: 'b.wav' },
  ]));
  const first = h.controller.play('a');
  await tick();
  assert.deepEqual(await h.controller.play('b'),
    { status: PLAY_RESULT.BUSY, assetId: 'b', reason: '' });
  assert.equal(calls, 1);
  release({ bytes: 'a' });
  await tick();
  h.elements[0].fire('ended');
  assert.equal((await first).status, PLAY_RESULT.PLAYED);
});

test('stopping during a fetch cancels it: nothing is created and nothing plays', async () => {
  let release;
  const h = harness({ request: () => new Promise((resolve) => { release = resolve; }) });
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');
  await tick();
  assert.deepEqual(h.controller.stop(),
    { status: PLAY_RESULT.STOPPED, assetId: 'en.phrase.welcome' });
  release({ bytes: 'late' });
  await tick();
  assert.deepEqual(await playing, { status: PLAY_RESULT.STOPPED, assetId: 'en.phrase.welcome' });
  assert.equal(h.created.length, 0);
  assert.equal(h.elements.length, 0);
});

test('stopping mid-clip pauses the element and revokes its URL', async () => {
  const h = harness();
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');
  await tick();
  h.controller.stop();
  assert.equal((await playing).status, PLAY_RESULT.STOPPED);
  assert.equal(h.elements[0].paused, 1);
  assert.deepEqual(h.revoked, [h.created[0].url]);
  // Handlers are detached, so a late `ended` cannot resolve a stopped audition.
  assert.equal(h.elements[0].listenerCount('ended'), 0);
});

test('disposing releases everything and refuses further playback', async () => {
  const h = harness();
  h.controller.load(descriptor(ONE));
  const playing = h.controller.play('en.phrase.welcome');
  await tick();
  h.controller.dispose();
  assert.equal((await playing).reason, FAILURE.DISPOSED);
  assert.deepEqual(h.revoked, [h.created[0].url]);
  assert.equal(h.controller.getState().clips.length, 0);
  assert.equal((await h.controller.play('en.phrase.welcome')).reason, FAILURE.DISPOSED);
});


/* ------------------------------------------------- the screen and the words */

test('the page renders the audition from the preview descriptor', () => {
  assert.match(PAGE, /import PackAudition from '\.\.\/components\/voice-packs\/PackAudition'/);
  assert.match(PAGE, /<PackAudition descriptor=\{preview\.descriptor\} \/>/);
});

test('the panel sends the caller\'s own credential: a media element cannot', () => {
  // The asset route is guarded by an authenticated dependency, so the bytes must
  // be fetched with a Bearer header — that is the whole reason for this module.
  assert.match(PANEL, /import \{ getToken \} from '\.\.\/\.\.\/lib\/auth'/);
  assert.match(PANEL, /headers\.Authorization = 'Bearer ' \+ token/);
  assert.match(PANEL, /URL\.createObjectURL/);
  assert.match(PANEL, /URL\.revokeObjectURL/);
  assert.doesNotMatch(PANEL, /\bapiFetch\(/);
  assert.match(ROUTER, /def get_pack_asset[\s\S]{0,3000}FileResponse/);
  assert.match(ROUTER, /def get_pack_asset\([\s\S]{0,200}queue\.view/);
});

test('the logic module never reaches for the network itself', () => {
  assert.doesNotMatch(LIB, /fetch\(/);
  assert.match(LIB, /options\.request/);
});

test('the panel says what an audition proves — and what it does not', () => {
  assert.match(PANEL, /t\('vpAuditionNotProof'\)/);
  assert.ok(DICT.en.vpAuditionNotProof.includes('not that a facility'));
});

test('every audition sentence exists in both languages', () => {
  const keys = [...PANEL.matchAll(/'(vpAudition[A-Za-z]+)'/g)].map((m) => m[1]);
  assert.ok(keys.length >= 8, 'expected the panel to use its own keys');
  keys.forEach((key) => {
    assert.ok(DICT.en[key], 'missing English ' + key);
    assert.ok(DICT.bn[key], 'missing Bangla ' + key);
    assert.notEqual(DICT.en[key], '', key + ' is empty in English');
    assert.notEqual(DICT.bn[key], '', key + ' is empty in Bangla');
  });
});

test('a refusal code never reaches the operator as a code', () => {
  const codes = Object.values(FAILURE);
  codes.forEach((code) => {
    assert.match(PANEL, new RegExp('\\[FAILURE\\.' + code.toUpperCase() + '\\]'),
      'no sentence for ' + code);
  });
});

