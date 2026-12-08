/* O-P3A6-15 (assessment D-3 / plan item P1-3) — the upload rules, tested.
 *
 * `/voice-packs` could do everything to a pack except create one; `POST
 * /api/v1/voice-packs` had no caller in `frontend/`. `lib/voice-pack-upload.js`
 * now holds the rules — what a draft must contain, which file name means which
 * role, what the request body is — and this file holds it to two independent
 * truths:
 *
 *  * **the backend**, parsed from `backend/organization/voice_pack_policy.py`, so
 *    a mirrored ceiling, id charset or accepted extension cannot drift silently;
 *  * **the terminal's catalogue** (`lib/announcements/segments.js` `ROLES`), so the
 *    asset ids this form mints are exactly the ids the announcement resolver
 *    looks up. A form that uploaded a pack the terminal cannot address would pass
 *    its own tests and fail at the reception desk.
 *
 * It also checks the two things a reviewer of this change should not have to take
 * on trust: the SHA-256 is a real SHA-256 (against `node:crypto`), and the screen
 * creates a *draft* — it has no approve/publish control, because the server would
 * answer those with 403 to the very role that may upload (D-5).
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

import {
  DIGIT_IDS, EXTENSION_CONTAINER, MAX_ASSET_BYTES, MAX_PACK_ASSETS, MAX_PACK_BYTES,
  PACK_ID_RE, PROBLEM_LABELS, REQUIRED_TEXT_FIELDS, ROLE_KEYS, ROLE_LABELS,
  ROLE_STEMS, SAFE_SEGMENT_RE, UPLOAD_CAPABILITY, UPLOAD_LANGUAGES, UPLOAD_PATH,
  acceptedStems, assetForPath, base64ToBytes, buildManifest, bytesToBase64,
  describeFile, describeFiles, digitAssetId, familyOf, isSafePath, mayUpload,
  missingDigits, missingRoleKeys, nextVersionOf, packProblems, pathOfFile,
  phraseAssetId, problemLabel, problemReason, problemSubject, requiredIds, roleMap,
  sha256Hex, slugOf, suggestPackId, stemOf, uploadPayload,
} from '../lib/voice-pack-upload.js';
import { DICT } from '../lib/i18n.js';
import { ROLES } from '../lib/announcements/segments.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const read = (...parts) => fs.readFileSync(path.join(...parts), 'utf8');
const POLICY = read(REPO, 'backend', 'organization', 'voice_pack_policy.py');
/* O-P3A6-14 residual R-1: `LANGUAGES` is declared once, in the shared module the
   queuing image also carries, and the policy layer re-exports it. Only the
   declaration's location moved; this assertion still compares the form's
   languages with the backend's. */
const LANGUAGE_POLICY = read(REPO, 'backend', 'common', 'announcement_language.py');
const ROUTER = read(REPO, 'backend', 'organization', 'voice_packs.py');
const PAGE = read(FE, 'pages', 'voice-packs.js');
const FORM = read(FE, 'components', 'voice-packs', 'PackUploadForm.js');
const LIB = read(FE, 'lib', 'voice-pack-upload.js');

/** A Python integer constant whose value is a product (`8 * 1024 * 1024`). */
function policyInt(name) {
  const m = POLICY.match(new RegExp('^' + name + ' = (.+)$', 'm'));
  assert.ok(m, name + ' is not declared in the policy');
  return m[1].split('*').map((part) => Number(part.trim()))
    .reduce((total, factor) => {
      assert.ok(Number.isFinite(factor), name + ' is not a number product');
      return total * factor;
    }, 1);
}

/** A Python compiled regex, as its source string. */
function policyRegex(name) {
  const at = POLICY.indexOf(name + ' = re.compile(r"');
  assert.ok(at >= 0, name + ' is not declared in the policy');
  const start = POLICY.indexOf('"', at) + 1;
  return POLICY.slice(start, POLICY.indexOf('"', start));
}

/** A quoted tuple such as `LANGUAGES: tuple[str, ...] = ("bn", "en")`. */
function policyTuple(name, source = POLICY) {
  const at = source.indexOf(name + ': tuple');
  assert.ok(at >= 0, name + ' is not declared in the policy');
  const open = source.indexOf('=', at);
  const close = source.indexOf(')', open);
  return [...source.slice(open, close).matchAll(/"([a-z_]+)"/g)].map((x) => x[1]);
}

/** `EXTENSION_CONTAINER` as a name -> container map, read from the source. */
function policyExtensionContainers() {
  const start = POLICY.indexOf('EXTENSION_CONTAINER = {');
  assert.ok(start >= 0, 'EXTENSION_CONTAINER is not declared in the policy');
  const block = POLICY.slice(start, POLICY.indexOf('}', start));
  const out = {};
  for (const m of block.matchAll(/"(\w+)": "(\w+)"/g)) out[m[1]] = m[2];
  return out;
}

/** A file row as `describeFile` shapes it, with real (tiny) audio bytes. */
function clip(name, size = 64) {
  const bytes = new Uint8Array(size);
  for (let i = 0; i < size; i += 1) bytes[i] = (i * 7 + 11) % 256;
  return {
    name,
    path: name,
    bytes: size,
    base64: bytesToBase64(bytes),
    checksum: sha256Hex(bytes),
  };
}

/** The fourteen clips a pack must contain to be addressable: 4 phrases + 10 digits. */
function completeFiles(language = 'en') {
  const phrases = Object.keys(ROLE_STEMS[language]).map((stem) => clip(stem + '.wav'));
  const digits = DIGIT_IDS.map((stem) => clip(stem + '.mp3'));
  return phrases.concat(digits);
}

/** A draft that passes every client-side check. */
function completeDraft(overrides = {}) {
  return Object.assign({
    id: 'ruby-en-v1',
    language: 'en',
    voice_name: 'Ruby',
    description: 'Warm reception voice',
    personality: 'Calm, clear, unhurried',
  }, overrides);
}


test('every mirrored constant is the policy constant, read from the policy file', () => {
  assert.equal(PACK_ID_RE.source, policyRegex('PACK_ID_RE'));
  assert.equal(SAFE_SEGMENT_RE.source, policyRegex('SAFE_SEGMENT_RE'));
  assert.equal(MAX_ASSET_BYTES, policyInt('MAX_ASSET_BYTES'));
  assert.equal(MAX_PACK_BYTES, policyInt('MAX_PACK_BYTES'));
  assert.equal(MAX_PACK_ASSETS, policyInt('MAX_PACK_ASSETS'));
  assert.deepEqual(Object.assign({}, EXTENSION_CONTAINER), policyExtensionContainers());
  assert.deepEqual([...UPLOAD_LANGUAGES], policyTuple('LANGUAGES', LANGUAGE_POLICY));
  assert.deepEqual([...REQUIRED_TEXT_FIELDS], ['voice_name', 'description', 'personality']);
});

test('the route and the capability are the ones the router declares', () => {
  assert.equal(UPLOAD_PATH, '/api/v1/voice-packs');
  assert.ok(ROUTER.includes('prefix="/api/v1/voice-packs"'),
    'the router no longer lives at /api/v1/voice-packs');
  assert.ok(ROUTER.includes('@router.post("", status_code=201)'),
    'the create route is not a POST to the collection');
  assert.equal(UPLOAD_CAPABILITY, 'org.manage');
  assert.ok(ROUTER.includes('Depends(require_permission("org.manage"))'),
    'creating a pack no longer requires org.manage');
  /* D-5: an upload is not a publication. The create route must not run a
     lifecycle transition — publication is a separate, platform-only POST. */
  const createRoute = ROUTER.slice(ROUTER.indexOf('@router.post("", status_code=201)'),
    ROUTER.indexOf('def _file_problems'));
  assert.ok(createRoute.length > 0, 'the create route could not be located');
  assert.ok(!createRoute.includes('_transition('),
    'the create route now moves the pack through its lifecycle');
  assert.ok(!createRoute.includes('AUDIT_ACTION['),
    'the create route now records a lifecycle step');
  assert.ok(createRoute.includes('policy.PACK_STATUS["DRAFT"]'),
    'a new pack is no longer created as a draft');
  assert.ok(createRoute.includes('available_to_organizations=False'),
    'a new pack is now selectable before it is published');
});

test('sha256Hex is SHA-256 — compared against node:crypto over awkward lengths', () => {
  const lengths = [0, 1, 3, 55, 56, 63, 64, 65, 127, 128, 1000, 4096, 70000];
  for (const length of lengths) {
    const bytes = new Uint8Array(length);
    for (let i = 0; i < length; i += 1) bytes[i] = (i * 31 + 7) % 256;
    const expected = createHash('sha256').update(Buffer.from(bytes)).digest('hex');
    assert.equal(sha256Hex(bytes), expected, 'wrong digest at ' + length + ' bytes');
  }
  assert.equal(sha256Hex(new Uint8Array(0)),
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855');
  assert.match(sha256Hex(new Uint8Array([1, 2, 3])), /^[0-9a-f]{64}$/);
});

test('base64 round-trips the bytes it is given', () => {
  for (const length of [0, 1, 2, 3, 1000, 40000]) {
    const bytes = new Uint8Array(length);
    for (let i = 0; i < length; i += 1) bytes[i] = (i * 13) % 256;
    const back = base64ToBytes(bytesToBase64(bytes));
    assert.equal(back.length, length);
    assert.deepEqual([...back], [...bytes]);
  }
});

test('the asset ids this form mints are the ids the terminal resolves', () => {
  for (const language of UPLOAD_LANGUAGES) {
    const catalogue = ROLES[language];
    assert.ok(catalogue, 'the catalogue has no roles for ' + language);
    /* Every phrase slot the announcement resolver names is a stem this form
       accepts, and produces the same id the catalogue holds. */
    for (const [slot, assetId] of Object.entries(catalogue)) {
      const stem = assetId.split('.phrase.')[1];
      assert.ok(ROLE_KEYS.includes(slot), 'unknown catalogue role ' + slot);
      assert.equal(ROLE_STEMS[language][stem], slot,
        language + ': stem ' + stem + ' does not fill ' + slot);
      assert.equal(phraseAssetId(language, stem), assetId);
    }
    /* ...and the digits are `<language>.digit.<n>`, exactly as `digitIds` builds. */
    for (let digit = 0; digit <= 9; digit += 1) {
      assert.equal(digitAssetId(language, digit), language + '.digit.' + digit);
    }
    assert.equal(requiredIds(language).length, 14);
    assert.equal(acceptedStems(language).length, 14);
  }
});

test('a file name maps to one role, a digit, or nothing', () => {
  assert.deepEqual(assetForPath('en', 'no-room.mp3'),
    { id: 'en.phrase.no-room', role: 'noRoom' });
  assert.deepEqual(assetForPath('bn', 'room-locative.wav'),
    { id: 'bn.phrase.room-locative', role: 'roomSuffix' });
  assert.deepEqual(assetForPath('en', 'digit-7.wav'),
    { id: 'en.digit.7', role: '' });
  assert.equal(assetForPath('en', 'in-the-room.wav'), null);
  /* The extension is not part of the role: `no-room.ogg` still names the
     `noRoom` slot, and it is `packProblems` that refuses the container. */
  assert.deepEqual(assetForPath('en', 'no-room.ogg'),
    { id: 'en.phrase.no-room', role: 'noRoom' });
  assert.equal(stemOf('/clips/NO-ROOM.WAV'), 'no-room');
  assert.equal(pathOfFile('C:\\clips\\digit-3.wav'), 'digit-3.wav');
});

test('roleMap and the coverage helpers agree with each other', () => {
  const paths = ['no-room.wav', 'digit-3.wav', 'digit-9.mp3'];
  assert.deepEqual(roleMap('en', paths), { noRoom: 'en.phrase.no-room' });
  assert.deepEqual(missingRoleKeys('en', paths), ['prefix', 'roomPrefix', 'roomSuffix']);
  assert.deepEqual(missingDigits('en', paths), ['0', '1', '2', '4', '5', '6', '7', '8']);
  const all = completeFiles('en').map((f) => f.path);
  assert.deepEqual(missingRoleKeys('en', all), []);
  assert.deepEqual(missingDigits('en', all), []);
});

test('the manifest describes the audio being uploaded, and nothing it invents', () => {
  const files = completeFiles('bn');
  const manifest = buildManifest('bn', files);
  assert.equal(manifest.language, 'bn');
  assert.equal(manifest.assets.length, 14);
  assert.deepEqual(Object.keys(manifest).sort(), ['assets', 'language']);
  assert.equal(manifest.roles, undefined,
    'a hand-written roles map can only disagree with the clips that exist');

  const digit = manifest.assets.find((asset) => asset.id === 'bn.digit.3');
  assert.equal(digit.category, 'digit');
  assert.equal(digit.playbackFile, 'digit-3.mp3');
  const phrase = manifest.assets.find((asset) => asset.id === 'bn.phrase.room-locative');
  assert.equal(phrase.category, 'phrase');
  assert.equal(phrase.language, 'bn');
  assert.equal(phrase.required, true);

  /* Every asset's declared digest is the digest of the bytes in the same
     request — the server cross-checks both (B-10). */
  const byPath = {};
  files.forEach((file) => { byPath[file.path] = file; });
  manifest.assets.forEach((asset) => {
    assert.match(asset.playbackChecksum, /^[0-9a-f]{64}$/);
    assert.equal(asset.playbackChecksum, byPath[asset.playbackFile].checksum);
  });
});

test('a complete draft raises nothing; every fault raises its own code', () => {
  const clean = completeFiles('en');
  assert.deepEqual(packProblems(completeDraft(), clean), []);

  const has = (problems, code) => problems.includes(code);
  const withFiles = (change) => {
    const files = completeFiles('en').slice();
    change(files);
    return packProblems(completeDraft(), files);
  };

  assert.ok(has(packProblems(completeDraft({ id: '-nope' }), clean), 'pack:invalid_id'));
  assert.ok(has(packProblems(completeDraft({ id: 'a'.repeat(81) }), clean), 'pack:invalid_id'));
  const wrongLanguage = packProblems(completeDraft({ language: 'fr' }), clean);
  assert.ok(has(wrongLanguage, 'pack:invalid_language'));
  assert.ok(!wrongLanguage.some((p) => p.endsWith(':missing_required_asset')),
    'a language with no role table cannot also be judged for missing roles');
  assert.ok(has(packProblems(completeDraft({ description: '   ' }), clean),
    'pack:missing_description'));
  assert.ok(has(packProblems(completeDraft({ personality: '' }), clean),
    'pack:missing_personality'));

  const none = packProblems(completeDraft(), []);
  assert.ok(has(none, 'manifest:no_assets'));
  assert.equal(none.filter((p) => p.endsWith(':missing_required_asset')).length, 14);

  /* Target a named clip, so the assertion names the file the fault is on. */
  const on = (files, path, change) => {
    const file = files.find((f) => f.path === path);
    assert.ok(file, 'no clip named ' + path);
    change(file);
  };

  assert.ok(has(withFiles((files) => { on(files, 'digit-5.mp3', (f) => { f.bytes = 0; }); }),
    'file digit-5.mp3:empty_payload'));
  assert.ok(has(withFiles((files) => { on(files, 'no-room.wav', (f) => { f.path = 'no-room.ogg'; }); }),
    'file no-room.ogg:unsupported_extension'));
  assert.ok(has(withFiles((files) => {
    on(files, 'proceed-to-room.wav', (f) => { f.bytes = MAX_ASSET_BYTES + 1; });
  }), 'file proceed-to-room.wav:asset_too_large'));
  assert.ok(has(withFiles((files) => { files.forEach((f) => { f.bytes = 5 * 1024 * 1024; }); }),
    'pack:too_large'));
  assert.ok(has(withFiles((files) => { files[0].path = '../no-room.wav'; }),
    'file ../no-room.wav:path_traversal'));
  assert.ok(has(withFiles((files) => {
    files.push(Object.assign({}, files.find((f) => f.path === 'no-room.wav')));
  }), 'file no-room.wav:duplicate_file'));
  assert.ok(has(withFiles((files) => { files.push(clip('in-the-room.wav')); }),
    'ui:role_not_recognised:in-the-room.wav'));
  assert.ok(has(withFiles((files) => { files.push(clip('NO-ROOM.wav')); }),
    'ui:duplicate_role:en.phrase.no-room'));

  const noDigits = packProblems(completeDraft(), completeFiles('en')
    .filter((file) => !/^digit-/.test(file.path)));
  assert.equal(noDigits.filter((p) => p.endsWith(':missing_required_asset')).length, 10);
  assert.ok(has(noDigits, 'asset en.digit.0:missing_required_asset'));
});


test('the request body sends one organisation id — the caller\'s own — and no version', () => {
  const files = completeFiles('en');
  const draft = completeDraft({ organization_id: 'somebody-else', version: 9 });
  const body = uploadPayload({ organization_id: 'org-own' }, draft, files);

  assert.equal(body.organization_id, 'org-own',
    'the form field must never choose the organisation');
  assert.equal(body.version, undefined,
    'the server assigns the version; sending one could claim an existing version');
  assert.equal(body.id, draft.id);
  assert.equal(body.language, 'en');
  assert.equal(body.manifest.assets.length, 14);
  assert.equal(body.files.length, 14);

  body.files.forEach((entry) => {
    assert.deepEqual(Object.keys(entry).sort(), ['checksum', 'contentBase64', 'path']);
    assert.ok(entry.contentBase64.length > 0);
  });
  const declared = body.manifest.assets.map((a) => a.playbackChecksum).sort();
  const uploaded = body.files.map((f) => f.checksum).sort();
  assert.deepEqual(uploaded, declared,
    'both declarations must describe the same bytes');

  /* A caller with no organisation omits the key rather than sending an empty one. */
  const platform = uploadPayload({}, draft, files);
  assert.equal('organization_id' in platform, false);
  assert.equal(uploadPayload(null, draft, files).files.length, 14);
});

test('the suggested id and version follow the family already stored', () => {
  const packs = [
    { id: 'ruby-en-v1', language: 'en', voice_name: 'Ruby', version: 1, status: 'published' },
    { id: 'ruby-en-v2', language: 'en', voice_name: 'Ruby', version: 2, status: 'draft' },
    { id: 'ruby-bn-v1', language: 'bn', voice_name: 'Ruby', version: 1, status: 'draft' },
    { id: 'meera-en-v1', language: 'en', voice_name: 'Meera', version: 1, status: 'draft' },
  ];
  assert.equal(nextVersionOf(packs, 'en', 'Ruby'), 3);
  assert.equal(nextVersionOf(packs, 'bn', 'Ruby'), 2);
  assert.equal(nextVersionOf(packs, 'en', 'Nobody'), 1);
  assert.equal(familyOf(packs, 'en', 'Ruby').length, 2);
  assert.equal(suggestPackId(packs, 'en', 'Ruby'), 'ruby-en-v3');
  assert.equal(suggestPackId(packs, 'bn', 'Ruby'), 'ruby-bn-v2');
  assert.equal(suggestPackId([], 'en', 'Ruby Female (warm)'), 'ruby-female-warm-en-v1');
  assert.equal(suggestPackId([], 'en', '\u09b0\u09c1\u09ac\u09bf'), 'pack-en-v1',
    'a non-ASCII name needs a fallback');
  assert.ok(PACK_ID_RE.test(suggestPackId([], 'en', 'A'.repeat(200))));
  assert.equal(slugOf('  Ruby -- Female  '), 'ruby-female');
});

test('the form opens only for a role the policy names as a pack manager', () => {
  const managers = policyTuple('VOICE_CONFIG_ROLES');
  for (const role of managers) {
    assert.equal(mayUpload({ role }), true, role + ' may not open the upload form');
  }
  for (const role of ['doctor', 'receptionist', 'patient', '', undefined]) {
    assert.equal(mayUpload({ role }), false, role + ' must not open the upload form');
  }
  assert.equal(mayUpload(null), false);
  assert.deepEqual(managers.slice().sort(), ['org_admin', 'super_admin']);
});


test('a problem code keeps its subject and finds its translation', () => {
  assert.equal(problemReason('file a.mp3:checksum_mismatch'), 'checksum_mismatch');
  assert.equal(problemReason('pack:invalid_id'), 'invalid_id');
  assert.equal(problemReason('ui:duplicate_role:en.phrase.no-room'), 'duplicate_role');
  assert.equal(problemReason('manifest:no_assets'), 'no_assets');
  assert.equal(problemSubject('file a.mp3:checksum_mismatch'), 'a.mp3');
  assert.equal(problemSubject('asset en.digit.4:missing_required_asset'), 'en.digit.4');
  assert.equal(problemSubject('pack:invalid_id'), '');
  assert.equal(problemSubject('manifest:no_assets'), '');
  assert.equal(problemSubject('ui:role_not_recognised:x.wav'), 'x.wav');
  assert.equal(problemLabel('pack:invalid_id'), 'vpuProblemInvalidId');
  assert.equal(problemLabel('file a.mp3:not_a_real_code'), 'vpuProblemOther');
});

test('every code the upload validator appends has a wording, in both languages', () => {
  const codes = new Set();
  for (const match of POLICY.matchAll(/problems\.append\(\s*f?"[^"]*:([a-z_]+)"\s*\)/g)) {
    codes.add(match[1]);
  }
  assert.ok(codes.size >= 15, 'the validator vocabulary did not parse: ' + [...codes]);
  for (const code of codes) {
    const key = PROBLEM_LABELS[code];
    assert.ok(key, 'the server can answer with ' + code + ' and the screen has no ' +
      'wording for it');
    assert.equal(typeof DICT.en[key], 'string', code + ' has no English wording');
    assert.equal(typeof DICT.bn[key], 'string', code + ' has no Bangla wording');
    assert.ok(DICT.en[key].length > 0 && DICT.bn[key].length > 0);
  }
  assert.ok(DICT.en.vpuProblemOther && DICT.bn.vpuProblemOther);
});

test('every label the form uses is translated in both languages', () => {
  for (const key of Object.values(ROLE_LABELS)) {
    assert.equal(typeof DICT.en[key], 'string', key + ' has no English wording');
    assert.equal(typeof DICT.bn[key], 'string', key + ' has no Bangla wording');
  }
  for (const key of Object.keys(DICT.en).filter((k) => k.startsWith('vpu'))) {
    assert.equal(typeof DICT.bn[key], 'string',
      key + ' is in the English dictionary and missing from the Bangla one');
  }
  for (const match of FORM.matchAll(/\bt\(\s*'([a-zA-Z0-9_.]+)'/g)) {
    assert.equal(typeof DICT.en[match[1]], 'string', 'unknown key t(\'' + match[1] + '\')');
    assert.equal(typeof DICT.bn[match[1]], 'string', 'unknown Bangla key ' + match[1]);
  }
});

test('the screen creates a draft and offers nothing it cannot do', () => {
  /* The page mounts the form only behind the capability, and only on its tab. */
  assert.ok(PAGE.includes("from '../components/voice-packs/PackUploadForm'"),
    'the page no longer imports the upload form');
  assert.ok(PAGE.includes('<PackUploadForm'), 'the form is never rendered');
  assert.ok(/mayCreate/.test(PAGE), 'the page has no create gate');
  assert.ok(PAGE.includes("tab === 'upload' && mayCreate"),
    'the upload tab is not gated on the capability');
  assert.ok(PAGE.includes('UPLOAD_CAPABILITY'), 'the page does not name the capability');
  assert.ok(PAGE.includes('mayUpload'), 'the page does not check the role');
  assert.ok(FORM.includes('vpu-denied'), 'the form has no refusal state');
  /* `can(perm, user)` takes two arguments; the page and the form must ask the
     same question — the caller's own permissions, not a cached guess. */
  assert.ok(FORM.includes('can(UPLOAD_CAPABILITY, user)'),
    'the form no longer passes the user to can()');
  assert.ok(PAGE.includes('can(UPLOAD_CAPABILITY, user)'),
    'the page and the form no longer check the same capability the same way');

  /* Nothing in this module or the form publishes, approves or retires: those are
     `platform.admin` endpoints (D-5), refused with 403 to `org.manage`. */
  for (const verb of ['approve', 'publish', 'retire', 'reject']) {
    assert.ok(!new RegExp('export function ' + verb + '\\b').test(LIB),
      'lib/voice-pack-upload.js must not export ' + verb + '()');
    assert.ok(!new RegExp('\\b' + verb + '\\s*\\(').test(FORM),
      'the form must not call ' + verb + '()');
  }

  /* The one route the form posts to, and the idempotent re-read after it. */
  assert.ok(FORM.includes('UPLOAD_PATH'), 'the form does not name the route it posts to');
  assert.ok(FORM.includes('apiFetch(UPLOAD_PATH'), 'the form does not post to the route');
  assert.ok(FORM.includes("method: 'POST'"), 'the form does not send a POST');
  assert.ok(FORM.includes('onCreated'), 'the form cannot tell the page to re-read');
  assert.ok(FORM.includes('.problems'),
    'a 422 is not read for its problems list, so refusals would be shown as one string');
});

test('describeFile reads, hashes and base64s the same bytes once', async () => {
  const bytes = new Uint8Array(300);
  for (let i = 0; i < bytes.length; i += 1) bytes[i] = (i * 5 + 3) % 256;
  const file = {
    name: 'clips/no-room.wav',
    arrayBuffer: async () => bytes.buffer.slice(0),
  };
  const row = await describeFile(file);
  assert.equal(row.name, 'no-room.wav');
  assert.equal(row.path, 'no-room.wav', 'a browser never gives a directory, but never assume');
  assert.equal(row.bytes, 300);
  assert.equal(row.checksum, createHash('sha256').update(Buffer.from(bytes)).digest('hex'));
  assert.deepEqual([...base64ToBytes(row.base64)], [...bytes]);

  const many = await describeFiles([file, Object.assign({}, file, { name: 'digit-4.mp3' })]);
  assert.deepEqual(many.map((r) => r.path), ['no-room.wav', 'digit-4.mp3']);
  assert.deepEqual(packProblems(completeDraft(), many.slice(0, 2)).length > 0, true,
    'two clips are not a complete pack');
});
