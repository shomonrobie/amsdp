/* O-P3A6-14 — the queue terminal speaks the *facility's* language, not the
 * operator's UI locale.
 *
 * The defect this pins: `QueueAnnouncements.js` decided the announcement language
 * from `getLocale()`, while `GET /api/v1/orgs/{id}/announcement-pack` was already
 * answering the server-resolved `language` and the panel ignored it. A
 * Bangla-configured facility with an English-UI browser spoke English, and a
 * facility that published only a Bangla pack was never heard on an English-UI
 * terminal at all (`voice_packs.en` resolves to null, so the built-in English
 * catalogue won).
 *
 * The contracts asserted here were read from the backend, not assumed:
 * `backend/organization/announcement_config.py` (`get_organization_pack_selection`
 * → `{language, voice_packs, sources, warnings}`, projected by
 * `resolved_pack_selection`) and `backend/organization/voice_pack_policy.py`
 * (`resolve_config`: organisation → platform → nothing, and `DEFAULT_LANGUAGE`).
 *
 * Run: cd frontend && npm test        (node --test, no dependency added)
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  PACK_REASON, DEFAULT_ANNOUNCEMENT_LANGUAGE, MAX_ATTESTATION_LENGTH,
  announcementLanguage, announcementPackPath, loadPublishedPack,
} from '../lib/announcements/published-pack.js';
import { resolveSegments } from '../lib/announcements/segments.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const read = (rel) => fs.readFileSync(path.join(FE, rel), 'utf8');

const PANEL = read('components/queue/QueueAnnouncements.js');
const QUEUE_PAGE = read('pages/queue.js');
const DELIVERY = read('lib/announcements/delivery.js');
const CATALOGUE = JSON.parse(read('public/audio/manifest.json'));

const ORG = '7f0a1c2e-0000-4000-8000-000000000001';
const OTHER_ORG = '7f0a1c2e-0000-4000-8000-000000000002';
const PACK_BN = 'vp-bn-0001';
const PACK_EN = 'vp-en-0001';

/** Which language each pack speaks; the `/manifest` route answers per pack. */
const PACK_LANGUAGE = { [PACK_BN]: 'bn', [PACK_EN]: 'en' };

/** The bundled catalogue, described for one language — what the panel builds. */
function builtinFor(language) {
  return {
    id: 'platform.' + language + '.draft.v1',
    language,
    version: 1,
    scope: 'platform',
    source: 'builtin',
    status: 'draft',
    basePath: '/audio',
    manifest: CATALOGUE,
  };
}

/** The narrow route's answer, in the documented shape (four fields + R-2's assertion). */
function selectionAnswer(language, packs, attestation) {
  const sources = {};
  Object.keys(packs).forEach((lang) => {
    sources[lang] = packs[lang] ? 'organization' : 'none';
  });
  const answer = { voice_packs: packs, sources, warnings: [] };
  // Deliberately omitted by one test: the route always sends `language`, but a
  // response without it must not be guessed from the operator's locale.
  if (language !== undefined) answer.language = language;
  // R-2: also omitted by tests that pin the "no proof, no language" behaviour.
  if (attestation !== undefined) answer.language_attestation = attestation;
  return answer;
}

/**
 * Stand-ins for the two authenticated reads. Every manifest answers for the pack
 * id in its own path, so a test can assert *which* pack was fetched and which
 * language's clips were pulled.
 */
function fakeApi(answer, org = ORG) {
  const calls = [];
  const selectionPath = announcementPackPath(org);
  const json = async (target) => {
    calls.push(target);
    if (target === selectionPath) return answer;
    const m = /^\/api\/v1\/voice-packs\/([^/]+)\/manifest$/.exec(target);
    if (m) {
      const id = decodeURIComponent(m[1]);
      const language = PACK_LANGUAGE[id] || '';
      return { id, language, version: 1, status: 'published', manifest: { assets: [
        { id: language + '.phrase.token-number', playbackFile: language + '/phrase/token-number.mp3' },
        { id: language + '.digit.1', playbackFile: language + '/digit/1.mp3' },
      ] } };
    }
    throw Object.assign(new Error('unexpected ' + target), { status: 404 });
  };
  const blob = async (target) => {
    calls.push(target);
    return { path: target, size: 4 };
  };
  return { json, blob, calls };
}

/** Loader options in the shape the panel uses. */
function loader(api, language, org = ORG) {
  return {
    organizationId: org,
    language,
    builtin: builtinFor(language),
    requestJson: api.json,
    requestBlob: api.blob,
    createObjectURL: (blob) => 'blob:' + blob.path,
    revokeObjectURL: () => {},
  };
}

/** Every clip path the loader asked for, for language assertions. */
const clipCalls = (calls) => calls.filter((p) => p.includes('/assets/'));

// ---------------------------------------------------------------------------
test('operator UI English, facility Bangla: the facility speaks Bangla', async () => {
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'en'));

  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.language, 'bn', 'the facility language, not the UI locale');
  assert.equal(result.pack.id, PACK_BN, 'the Bangla pack is the one in force');
  assert.equal(result.pack.language, 'bn');
  const clips = clipCalls(api.calls);
  assert.deepEqual(clips, [
    '/api/v1/voice-packs/' + PACK_BN + '/assets/bn/phrase/token-number.mp3',
    '/api/v1/voice-packs/' + PACK_BN + '/assets/bn/digit/1.mp3',
  ], 'the clips fetched are the facility language');
  assert.ok(!api.calls.some((p) => p.includes('/assets/en/')),
    'not one English clip is fetched by an English-UI operator');
});

test('operator UI Bangla, facility English: the facility speaks English', async () => {
  const api = fakeApi(selectionAnswer('en', { bn: null, en: PACK_EN }));
  const result = await loadPublishedPack(loader(api, 'bn'));

  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.language, 'en', 'the facility language, not the UI locale');
  assert.equal(result.pack.id, PACK_EN);
  assert.ok(clipCalls(api.calls).every((p) => p.includes('/assets/en/')),
    'every clip fetched is English');
  assert.ok(!api.calls.some((p) => p.includes('/assets/bn/')),
    'no Bangla clip is fetched for an English facility');
});

test('operator and facility languages agree: nothing changes', async () => {
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'bn'));

  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.language, 'bn');
  assert.equal(result.pack.id, PACK_BN);
});

test('a facility language that is missing falls back, it is not guessed', async () => {
  // The route always sends `language`; if it ever did not, the pre-read default
  // stands rather than inventing a language for the facility.
  const api = fakeApi(selectionAnswer(undefined, { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'bn'));

  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.language, 'bn', 'the pre-read default, honestly reported');
  assert.equal(result.pack.id, PACK_BN);
});

test('an unsupported facility language is ignored, never spoken and never mapped', async () => {
  // `voice_pack_policy.LANGUAGES` is ("bn", "en"); the server cannot emit "fr",
  // but a malformed or future value must not reach the player or the claim.
  const api = fakeApi(selectionAnswer('fr', { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'bn'));

  assert.equal(result.language, 'bn', 'an unsupported value is not adopted');
  assert.equal(result.pack.id, PACK_BN, 'and it does not select another pack');
  assert.ok(!JSON.stringify(result).includes('"fr"'));
});

test('announcementLanguage accepts exactly the languages the backend declares', () => {
  assert.equal(announcementLanguage('bn'), 'bn');
  assert.equal(announcementLanguage('en'), 'en');
  for (const value of ['fr', 'BN', 'en-US', '', null, undefined, 0, {}, ['en']]) {
    assert.equal(announcementLanguage(value), '', 'rejected ' + JSON.stringify(value));
  }
  assert.equal(DEFAULT_ANNOUNCEMENT_LANGUAGE, 'bn',
    'the pre-read default matches voice_pack_policy.DEFAULT_LANGUAGE');
});

// ---------------------------------------------------------------------------
// 2. Pack availability is decided in the resolved language, and only that one
// ---------------------------------------------------------------------------

test('a pack published in the resolved language is the pack used', async () => {
  // Bangla facility, Bangla pack published, operator on an English UI: the
  // published Bangla pack wins over the browser's locale, and the answer says so.
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'en'));

  assert.equal(result.source, 'organization');
  assert.equal(result.pack.id, PACK_BN);
  assert.equal(result.urls.size, 2, 'the manifest assets were resolved');
  assert.deepEqual([...result.urls.keys()].sort(), clipCalls(api.calls).sort(),
    'the map is keyed by the src the player computes, and every key is Bangla');
});

test('no pack in the resolved language never borrows the other language', async () => {
  // A Bangla facility with no Bangla pack, on an English-UI terminal, has an
  // English pack available. Substituting it would speak a language the facility
  // did not choose, so the built-in Bangla catalogue speaks instead.
  const api = fakeApi(selectionAnswer('bn', { bn: null, en: PACK_EN }));
  const result = await loadPublishedPack(loader(api, 'en'));

  assert.equal(result.reason, PACK_REASON.NO_PUBLISHED_PACK);
  assert.equal(result.source, 'builtin');
  assert.equal(result.language, 'bn', 'the facility language still governs');
  assert.equal(result.urls.size, 0);
  assert.ok(!api.calls.some((p) => p.includes('/voice-packs/')),
    'the English pack is not even fetched');
  // The loader hands back the descriptor it was given and never relabels it; the
  // caller describes that catalogue for `result.language`, which the panel does.
  assert.equal(result.pack.language, 'en', 'the caller-supplied descriptor, unchanged');
  assert.match(PANEL, /builtin = builtinFor\(language\);/,
    'the panel re-describes the built-in catalogue for the language in force');
  assert.ok(PANEL.lastIndexOf('builtin = builtinFor(language);')
    > PANEL.indexOf('language = published.language;'),
  'and it re-describes after adopting the server language, not before');
});

test('the bundled catalogue really can speak Bangla, so the fallback is honest', () => {
  // The claim above is only worth making if the shipped audio covers Bangla.
  assert.deepEqual(CATALOGUE.catalogue.languages.slice().sort(), ['bn', 'en']);
  const resolution = resolveSegments({ token: '14' }, builtinFor('bn'));
  assert.equal(resolution.ok, true, 'Bangla built-in reason: ' + resolution.reason);
  assert.equal(resolution.language, 'bn');
  assert.ok(resolution.segments.length > 0);
  const english = resolveSegments({ token: '14' }, builtinFor('en'));
  assert.equal(english.language, 'en');
});

// ---------------------------------------------------------------------------
// 3. Tenant isolation and the seam that makes the fix reachable
// ---------------------------------------------------------------------------

test('the terminal reads its own tenant, and no other', async () => {
  assert.equal(announcementPackPath(ORG), '/api/v1/orgs/' + ORG + '/announcement-pack');
  assert.notEqual(announcementPackPath(ORG), announcementPackPath(OTHER_ORG));

  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }), ORG);
  await loadPublishedPack(loader(api, 'bn', ORG));

  assert.equal(api.calls[0], announcementPackPath(ORG), 'the token tenant is read first');
  assert.ok(!api.calls.some((p) => p.includes(OTHER_ORG)), 'no other tenant is touched');
  // The tenant comes from the session, never from a prop, a query or a form field,
  // so a terminal cannot be pointed at another organisation by URL.
  assert.match(PANEL, /const organizationId = \(user && user\.organization_id\) \|\| '';/);
  assert.ok(!/useRouter|router\.query/.test(PANEL), 'the panel cannot be re-tenanted by URL');
});

test('a terminal with no session organisation reads no pack at all', async () => {
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN }), ORG);
  const result = await loadPublishedPack(loader(api, 'bn', ''));
  assert.equal(result.reason, PACK_REASON.NO_ORGANIZATION);
  assert.deepEqual(api.calls, [], 'nothing is requested without a tenant');
});

test('the operator locale is a default in the panel, never the decision', () => {
  // The old line decided the announcement language from the interface locale.
  assert.ok(!/const language = getLocale\(\)/.test(PANEL),
    'the UI locale no longer names the announcement language');
  assert.match(PANEL, /const localeLanguage = getLocale\(\) === 'en' \? 'en' : 'bn';/);
  assert.match(PANEL, /let language = localeLanguage;/,
    'the locale is a starting value that the server answer replaces');
  // The server's resolved language is adopted, and only a supported value is.
  assert.match(PANEL, /if \(published\.language === 'en' \|\| published\.language === 'bn'\) \{/);
  assert.match(PANEL, /language = published\.language;/);
  // The controller — which speaks *and* fills the delivery claim — is switched.
  assert.match(PANEL, /controller\.setLanguage\(language\);/);
  assert.ok(PANEL.indexOf('controller.setLanguage(language)')
    < PANEL.indexOf('controller.refresh()'),
  'the language is set before the panel is told the pack is ready');
  // The request carries no language, so there is nothing for a client to choose.
  assert.ok(!/apiFetch\([^)]*language/.test(PANEL),
    'the pack request sends no language the client picked');
  // The claim records the language the announcement actually used.
  assert.match(QUEUE_PAGE, /language: state\.language/,
    'the delivery claim follows the announcement language');
});

test('the built-in catalogue is language-neutral, so a switch is a selection', () => {
  const ids = CATALOGUE.assets.map((asset) => asset.id);
  assert.ok(ids.includes('bn.phrase.token-number') && ids.includes('en.phrase.token-number'),
    'both locales ship in one catalogue under `<lang>.` ids');
  assert.equal(CATALOGUE.catalogue.languages.length, 2);
});


// ---------------------------------------------------------------------------
// R-2 (decision O-1): the language the terminal reads also becomes provable
//
// O-P3A6-14 made the facility's language decide what is *spoken*. R-2 makes the
// same value decide what is *recorded*: the narrow route now answers
// `language_attestation` beside `language`, and the terminal relays it on the
// delivery claim instead of relying on its own account. Nothing here verifies the
// token — that is the queue service's job — so these tests pin only that the
// terminal passes on exactly what it was given, and fabricates nothing.
// ---------------------------------------------------------------------------

test('R2 the assertion the server sent is the one the terminal reports', async () => {
  const token = 'attestation.bn.signature';
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }, token));
  const result = await loadPublishedPack(loader(api, 'en'));

  assert.equal(result.reason, PACK_REASON.READY);
  assert.equal(result.language, 'bn');
  assert.equal(result.attestation, token, 'relayed verbatim');
});

test('R2 an answer without an assertion reports none, and never invents one', async () => {
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }));
  const result = await loadPublishedPack(loader(api, 'bn'));

  assert.equal(result.language, 'bn', 'the language is still adopted');
  assert.equal(result.attestation, '',
    'no proof is reported as none, so the claim records "" and says why');
});

test('R2 a value that cannot be an assertion is dropped rather than repaired', async () => {
  for (const value of ['', '   ', 7, null, {}, []]) {
    const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }, value));
    const result = await loadPublishedPack(loader(api, 'bn'));
    assert.equal(result.attestation, '', JSON.stringify(value));
  }
  const padded = await loadPublishedPack(loader(
    fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }, '  a.b.c  ')), 'bn'));
  assert.equal(padded.attestation, 'a.b.c', 'surrounding whitespace is not a token');

  const tooLong = 'x'.repeat(MAX_ATTESTATION_LENGTH + 1);
  const dropped = await loadPublishedPack(loader(
    fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null }, tooLong)), 'bn'));
  assert.equal(dropped.attestation, '', 'an oversized value is not relayed at all');
});

test('R2 no read, no assertion — and a failure after the read keeps it', async () => {
  // No tenant: nothing was asked, so nothing can be proven.
  const none = await loadPublishedPack(loader(
    fakeApi(selectionAnswer('bn', { bn: PACK_BN }, 'attestation.bn.signature')), 'bn', ''));
  assert.equal(none.reason, PACK_REASON.NO_ORGANIZATION);
  assert.equal(none.attestation, '');

  // The server answered the selection and *then* the manifest failed: the
  // facility's language is still known and still proven, so the terminal keeps
  // both — the terminal speaks the built-in catalogue in that same language.
  const api = fakeApi(selectionAnswer('bn', { bn: PACK_BN, en: null },
    'attestation.bn.signature'));
  const broken = { ...api, json: async (target) => {
    if (target.includes('/manifest')) throw Object.assign(new Error('gone'), { status: 404 });
    return api.json(target);
  } };
  const result = await loadPublishedPack(loader(broken, 'bn'));
  assert.equal(result.reason, PACK_REASON.MANIFEST_UNREADABLE);
  assert.equal(result.source, 'builtin');
  assert.equal(result.language, 'bn');
  assert.equal(result.attestation, 'attestation.bn.signature');
});

test('R2 the panel holds the assertion and the page relays it on the claim', () => {
  // The panel keeps what the loader answered ...
  assert.match(PANEL, /const \[languageAttestation, setLanguageAttestation\] = React\.useState\(''\);/);
  assert.match(PANEL, /setLanguageAttestation\(\s*typeof published\.attestation === 'string'/);
  assert.match(PANEL,
    /return \{ state, announce, activate, cancel, packInfo, languageAttestation \};/);
  // ... the page maps it onto the descriptor the announcer reads ...
  assert.match(QUEUE_PAGE,
    /languageAttestation: announcementsRef\.current\.languageAttestation,/);
  // ... and the claim carries it as `language_attestation`.
  assert.match(DELIVERY, /language_attestation: attestation\.length > MAX_ATTESTATION_LENGTH/);
  // The panel never builds a token: it has no secret, no signer and no crypto.
  assert.ok(!/createHmac|\bcrypto\b|\bjwt\b|mint\(/i.test(PANEL),
    'the terminal relays an assertion; it never produces one');
});




