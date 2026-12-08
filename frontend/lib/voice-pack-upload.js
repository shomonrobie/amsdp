/* Voice-pack upload — O-P3A6-15 (assessment D-3 / plan item P1-3).
 *
 * D-3: `/voice-packs` offered list, audition, lifecycle, history, configuration
 * and rollback — and **no create/upload form**. `POST /api/v1/voice-packs` had no
 * caller anywhere in `frontend/`, so creating an organisation pack required
 * `curl` with base64 audio. This module is the form's rules; the screen is
 * `components/voice-packs/PackUploadForm.js`.
 *
 * Three properties, in the same spirit as `lib/voice-pack-admin.js`:
 *
 *  * **The browser decides nothing.** The constants and codes below mirror
 *    `backend/organization/voice_pack_policy.py` only so the operator sees an
 *    obvious mistake before an upload, and so a mistyped file name does not
 *    produce a pack that validates but is silent at the terminal (D-4). Every
 *    refusal that matters is still the server's: it sniffs the real container
 *    from the bytes, checks both checksums (B-10), and stays the authority. The
 *    tests parse the Python and fail here if a mirrored number or code drifts.
 *
 *  * **Nothing is published from this screen.** `POST /api/v1/voice-packs`
 *    creates a `draft`; validate and submit are `org.manage`, but approve,
 *    reject, publish and retire are `platform.admin` (assessment D-5, still an
 *    open Product Owner decision). The form therefore promises exactly one
 *    thing: a draft handed to the platform for review. Offering a publish button
 *    here would be a lie the router would refuse with 403.
 *
 *  * **Clip names are the catalogue's role ids.** The terminal resolves an
 *    announcement by asset id (`lib/announcements/segments.js` `ROLES`), so the
 *    uploader derives each asset id from the file name and refuses a name it
 *    cannot place. An arbitrary name would pass the server's structural
 *    validation and then fail at the terminal with `missing_asset`.
 *
 * Checksums are computed in the browser and sent as *both*
 * `files[].checksum` and `manifest.assets[].playbackChecksum`, so the server's
 * B-10 cross-check has two truthful declarations to compare. `crypto.subtle` is
 * unavailable on a non-HTTPS origin (the demo host is plain `http`), so
 * `sha256Hex` carries a small pure-JS implementation rather than silently
 * omitting the checksum — verified against `node:crypto` in the suite.
 */

import { CONFIG_ROLES, PACK_LANGUAGES } from './voice-pack-admin.js';

/** The capability `POST /api/v1/voice-packs` demands (`org.manage`). */
export const UPLOAD_CAPABILITY = 'org.manage';

/** The route this module feeds — named once, so a test can assert it. */
export const UPLOAD_PATH = '/api/v1/voice-packs';

/** The only languages a pack may declare (`policy.LANGUAGES`). */
export const UPLOAD_LANGUAGES = PACK_LANGUAGES;

/** `policy.PACK_ID_RE` — also a directory name, so the charset is narrow. */
export const PACK_ID_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$/;

/** `policy.SAFE_SEGMENT_RE` — one path segment of a manifest file. */
export const SAFE_SEGMENT_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/;

/** Ceilings, copied from `voice_pack_policy.py` and asserted by the suite. */
export const MAX_ASSET_BYTES = 8 * 1024 * 1024;
export const MAX_PACK_BYTES = 64 * 1024 * 1024;
export const MAX_PACK_ASSETS = 250;

/** `policy.EXTENSION_CONTAINER` — a `.mp4` is an `m4a` container, not a type. */
export const EXTENSION_CONTAINER = Object.freeze({
  wav: 'wav', mp3: 'mp3', m4a: 'm4a', mp4: 'm4a',
});

/** Metadata the policy refuses to review without (`validate_pack_upload`). */
export const REQUIRED_TEXT_FIELDS = Object.freeze([
  'voice_name', 'description', 'personality',
]);

/**
 * File-name stem -> announcement role slot, per language.
 *
 * These are the catalogue's own role names, so the asset ids built from them are
 * exactly `segments.js` `ROLES[language]` and no `roles` map is needed in the
 * manifest. `en` and `bn` differ deliberately: the English room phrase is a
 * prefix plus a suffix, Bangla's is a prefix plus a locative.
 */
export const ROLE_STEMS = Object.freeze({
  en: Object.freeze({
    'token-number': 'prefix',
    'no-room': 'noRoom',
    'proceed-to-room': 'roomPrefix',
    'room-suffix': 'roomSuffix',
  }),
  bn: Object.freeze({
    'token-number': 'prefix',
    'no-room': 'noRoom',
    'room-prefix': 'roomPrefix',
    'room-locative': 'roomSuffix',
  }),
});

/** The four phrase slots every pack must fill, in announcement order. */
export const ROLE_KEYS = Object.freeze(['prefix', 'noRoom', 'roomPrefix', 'roomSuffix']);

/** Slot -> i18n key, so the screen names a missing clip without English. */
export const ROLE_LABELS = Object.freeze({
  prefix: 'vpuRolePrefix',
  noRoom: 'vpuRoleNoRoom',
  roomPrefix: 'vpuRoleRoomPrefix',
  roomSuffix: 'vpuRoleRoomSuffix',
});

/** Every digit the terminal may have to speak. */
export const DIGIT_IDS = Object.freeze(
  ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
    .map((d) => 'digit-' + d));

/** `en.digit.7` — the id `segments.js` `digitIds()` builds. */
export function digitAssetId(language, digit) {
  return language + '.digit.' + String(digit);
}

/** `en.phrase.no-room` — the id `segments.js` `ROLES` names. */
export function phraseAssetId(language, stem) {
  return language + '.phrase.' + String(stem);
}

/** The stem of a file name, without its directory or extension, lower-cased. */
export function stemOf(filePath) {
  const name = String(filePath == null ? '' : filePath).split('/').pop();
  const dot = name.lastIndexOf('.');
  return (dot > 0 ? name.slice(0, dot) : name).toLowerCase();
}

/** Every stem this language accepts, in the order the screen lists them. */
export function acceptedStems(language) {
  const roles = ROLE_STEMS[language] || {};
  return Object.keys(roles).concat(DIGIT_IDS);
}

/**
 * Which asset id a file name declares, and which phrase slot it fills.
 *
 * Returns `{ id, role }` with `role` empty for a digit clip, or `null` when the
 * name is not one the terminal's role table can place. A name it cannot place is
 * refused by `packProblems` with `ui:role_not_recognised:<path>`, because the
 * server would accept it structurally and the terminal would then refuse the
 * announcement with `missing_asset` — the worst moment to discover it.
 */
export function assetForPath(language, filePath) {
  const stem = stemOf(filePath);
  const roles = ROLE_STEMS[language] || {};
  if (roles[stem]) return { id: phraseAssetId(language, stem), role: roles[stem] };
  if (DIGIT_IDS.indexOf(stem) >= 0) {
    return { id: digitAssetId(language, stem.slice('digit-'.length)), role: '' };
  }
  return null;
}

/** The ids the terminal needs for one language: four phrases, ten digits. */
export function requiredIds(language) {
  const roles = ROLE_STEMS[language] || {};
  const phrases = Object.keys(roles).map((stem) => phraseAssetId(language, stem));
  const digits = DIGIT_IDS.map((stem) => digitAssetId(language, stem.slice('digit-'.length)));
  return phrases.concat(digits);
}

/** Phrase slot -> asset id, for the chosen files that fill a slot. */
export function roleMap(language, paths) {
  const map = {};
  (paths || []).forEach((path) => {
    const found = assetForPath(language, path);
    if (found && found.role) map[found.role] = found.id;
  });
  return map;
}

/** The four phrase slots that no chosen file fills yet. */
export function missingRoleKeys(language, paths) {
  const have = roleMap(language, paths);
  return ROLE_KEYS.filter((role) => !have[role]);
}

/** The ASCII digits no chosen file fills yet. */
export function missingDigits(language, paths) {
  const present = {};
  (paths || []).forEach((path) => {
    const found = assetForPath(language, path);
    if (found) present[found.id] = true;
  });
  return ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
    .filter((digit) => !present[digitAssetId(language, digit)]);
}

/** `true` when *path* is a plain relative path the policy would accept. */
export function isSafePath(path) {
  const text = String(path == null ? '' : path);
  if (!text || text.length > 200) return false;
  if (text.startsWith('/') || text.indexOf('\\') >= 0 || text.indexOf(':') >= 0) return false;
  return text.split('/').every((segment) => SAFE_SEGMENT_RE.test(segment));
}

/** The file name alone — a browser never gives a directory, but never assume. */
export function pathOfFile(name) {
  return String(name == null ? '' : name).split(/[\\/]/).pop();
}

/**
 * The manifest the server stores, built from the files actually chosen.
 *
 * No `roles` map is emitted: the asset ids are already the catalogue's own role
 * ids (`en.phrase.no-room`, `bn.digit.3`), which is what `segments.js` `ROLES`
 * resolves against, so a second, hand-written map could only disagree with the
 * clips that exist. `required: true` on every asset says the terminal needs all
 * of them; `playbackChecksum` is the digest of the bytes we are uploading, which
 * makes the manifest describe exactly the audio in the same request (B-10).
 */
export function buildManifest(language, files) {
  const assets = (files || []).filter(Boolean).map((file) => {
    const path = String(file.path || '');
    const found = assetForPath(language, path);
    const asset = {
      id: found ? found.id : phraseAssetId(language, stemOf(path)),
      language,
      category: (found && !found.role) ? 'digit' : 'phrase',
      playbackFile: path,
      required: true,
    };
    if (file.checksum) asset.playbackChecksum = String(file.checksum).toLowerCase();
    return asset;
  });
  return { language, assets };
}

/**
 * Everything wrong with a draft *before* it is uploaded, as short codes.
 *
 * Codes in the `pack:` / `manifest:` / `file …:` / `asset …:` namespaces are the
 * server's own vocabulary (`voice_pack_policy.validate_pack_upload`), reused so
 * the operator sees one wording for one fault. Codes prefixed `ui:` exist only
 * here — they are the checks the server does not make (D-4: it never asserts a
 * pack can actually announce), and they are marked so nobody mistakes them for a
 * server refusal.
 *
 * This is a convenience, not a gate: the browser cannot sniff a container or
 * re-hash 64 MB, and it is not the authority. A draft that passes here can still
 * be refused with 422, whose complete `problems` list the screen shows verbatim.
 */
export function packProblems(draft, files) {
  const source = draft || {};
  const rows = (files || []).filter(Boolean);
  const problems = [];

  const id = String(source.id == null ? '' : source.id);
  if (!PACK_ID_RE.test(id)) problems.push('pack:invalid_id');

  const language = String(source.language == null ? '' : source.language);
  const knownLanguage = UPLOAD_LANGUAGES.indexOf(language) >= 0;
  if (!knownLanguage) problems.push('pack:invalid_language');

  REQUIRED_TEXT_FIELDS.forEach((name) => {
    if (!String(source[name] == null ? '' : source[name]).trim()) {
      problems.push('pack:missing_' + name);
    }
  });

  if (!rows.length) problems.push('manifest:no_assets');
  if (rows.length > MAX_PACK_ASSETS) problems.push('manifest:too_many_assets');

  let total = 0;
  const seenPaths = {};
  const seenIds = {};
  rows.forEach((file) => {
    const path = String(file.path == null ? '' : file.path);
    if (!isSafePath(path)) {
      problems.push('file ' + path + ':path_traversal');
      return;
    }
    if (seenPaths[path]) {
      problems.push('file ' + path + ':duplicate_file');
      return;
    }
    seenPaths[path] = true;

    const extension = path.indexOf('.') >= 0
      ? path.split('.').pop().toLowerCase() : '';
    if (!EXTENSION_CONTAINER[extension]) {
      problems.push('file ' + path + ':unsupported_extension');
    }
    const bytes = Number(file.bytes || 0);
    if (!bytes) problems.push('file ' + path + ':empty_payload');
    else if (bytes > MAX_ASSET_BYTES) problems.push('file ' + path + ':asset_too_large');
    total += bytes;

    const found = assetForPath(language, path);
    if (!found) {
      problems.push('ui:role_not_recognised:' + path);
      return;
    }
    if (seenIds[found.id]) problems.push('ui:duplicate_role:' + found.id);
    seenIds[found.id] = true;
  });

  if (total > MAX_PACK_BYTES) problems.push('pack:too_large');

  if (knownLanguage) {
    requiredIds(language).forEach((required) => {
      if (!seenIds[required]) {
        problems.push('asset ' + required + ':missing_required_asset');
      }
    });
  }

  return Array.from(new Set(problems));
}

/**
 * The exact body for `POST /api/v1/voice-packs`.
 *
 * `organization_id` is the caller's **own** organisation id from the session, or
 * absent for a caller with none. It is never a field on the form: the server only
 * compares it with the token's organisation (`policy.resolve_scope`), and a
 * foreign value would be a non-disclosing 404, so offering the control could only
 * mislead. `version` is deliberately not sent — the server assigns the next
 * unused one, which is what makes a published version impossible to overwrite.
 */
export function uploadPayload(user, draft, files) {
  const source = draft || {};
  const rows = (files || []).filter(Boolean);
  const language = String(source.language == null ? '' : source.language);
  const body = {
    id: String(source.id == null ? '' : source.id),
    language,
    voice_name: String(source.voice_name == null ? '' : source.voice_name),
    description: String(source.description == null ? '' : source.description),
    personality: String(source.personality == null ? '' : source.personality),
    manifest: buildManifest(language, rows),
    files: rows.map((file) => {
      const entry = {
        path: String(file.path == null ? '' : file.path),
        contentBase64: String(file.base64 == null ? '' : file.base64),
      };
      if (file.checksum) entry.checksum = String(file.checksum).toLowerCase();
      return entry;
    }),
  };
  const own = String((user && user.organization_id) || '');
  if (own) body.organization_id = own;
  return body;
}

/** `value` reduced to a pack-id-safe slug (lower case, single dashes). */
export function slugOf(value) {
  return String(value == null ? '' : value).toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40);
}

/** The versions already stored for one language + voice, in any status. */
export function familyOf(packs, language, voiceName) {
  return (packs || []).filter((pack) => pack
    && pack.language === language && pack.voice_name === voiceName);
}

/** One above the highest stored version — `policy.next_version`'s answer. */
export function nextVersionOf(packs, language, voiceName) {
  return familyOf(packs, language, voiceName).reduce(
    (max, pack) => Math.max(max, Number(pack.version) || 0), 0) + 1;
}

/** A suggested new id: `<voice>-<language>-v<next>`, inside the id charset. */
export function suggestPackId(packs, language, voiceName) {
  const slug = slugOf(voiceName) || 'pack';
  return (slug + '-' + (language || 'en') + '-v'
    + nextVersionOf(packs, language, voiceName)).slice(0, 80);
}

/**
 * May this user open the upload form at all?
 *
 * Mirrors the route's gates without replacing them: the `org.manage` capability
 * (checked by the page through `can()`) and a role the policy lists as a pack
 * manager (`super_admin`, `org_admin`). The server still answers 403/422 for
 * anything else. Note what is **not** offered anywhere in this module: approve,
 * publish or retire stay `platform.admin` (D-5), so the upload screen cannot
 * pretend to complete the lifecycle.
 */
export function mayUpload(user) {
  return CONFIG_ROLES.indexOf(String((user && user.role) || '')) >= 0;
}

/* SHA-256 — needed twice, and not available everywhere.
 *
 * The server verifies the uploaded bytes against **both** `files[].checksum` and
 * the manifest's `playbackChecksum` (B-10), so the uploader should declare both
 * truthfully. `crypto.subtle` exists only in a secure context: the demo host is
 * served over plain `http` on the LAN, where `crypto.subtle` is `undefined`, so
 * relying on it would silently drop the checksums. This is the standard
 * FIPS 180-4 implementation instead — no dependency, ~40 lines, and the suite
 * compares it against `node:crypto` over several lengths.
 */
const K = [
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1,
  0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
  0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786,
  0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147,
  0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
  0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b,
  0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a,
  0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
  0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
];

function rotr(value, bits) {
  return (value >>> bits) | (value << (32 - bits));
}

/** Lower-case hex SHA-256 of *bytes* — the form the manifest expects. */
export function sha256Hex(bytes) {
  const data = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes || []);
  const h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];

  const bitLength = data.length * 8;
  const padded = new Uint8Array((((data.length + 9) + 63) >> 6) << 6);
  padded.set(data);
  padded[data.length] = 0x80;
  const view = new DataView(padded.buffer);
  view.setUint32(padded.length - 8, Math.floor(bitLength / 4294967296));
  view.setUint32(padded.length - 4, bitLength >>> 0);

  const w = new Array(64);
  for (let offset = 0; offset < padded.length; offset += 64) {
    for (let i = 0; i < 16; i += 1) w[i] = view.getUint32(offset + i * 4);
    for (let i = 16; i < 64; i += 1) {
      const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
      const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
    }
    let a = h[0]; let b = h[1]; let c = h[2]; let d = h[3];
    let e = h[4]; let f = h[5]; let g = h[6]; let hh = h[7];
    for (let i = 0; i < 64; i += 1) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (hh + S1 + ch + K[i] + w[i]) | 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) | 0;
      hh = g; g = f; f = e; e = (d + t1) | 0;
      d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    h[0] = (h[0] + a) | 0; h[1] = (h[1] + b) | 0; h[2] = (h[2] + c) | 0;
    h[3] = (h[3] + d) | 0; h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0;
    h[6] = (h[6] + g) | 0; h[7] = (h[7] + hh) | 0;
  }

  return h.map((word) => (word >>> 0).toString(16).padStart(8, '0')).join('');
}

/* Problem codes -> i18n keys.
 *
 * `packProblems` and the server share one vocabulary, so the screen needs one
 * translation table. Unrecognised codes fall back to `vpuProblemOther` and the
 * raw code is still shown, so a server code added later is visible rather than
 * silently swallowed — the report of a refusal is part of the refusal.
 */
export const PROBLEM_LABELS = Object.freeze({
  invalid_id: 'vpuProblemInvalidId',
  invalid_language: 'vpuProblemInvalidLanguage',
  missing_voice_name: 'vpuProblemMissingVoiceName',
  missing_description: 'vpuProblemMissingDescription',
  missing_personality: 'vpuProblemMissingPersonality',
  no_assets: 'vpuProblemNoAssets',
  too_many_assets: 'vpuProblemTooManyAssets',
  unsupported_extension: 'vpuProblemUnsupportedExtension',
  empty_payload: 'vpuProblemEmptyPayload',
  asset_too_large: 'vpuProblemAssetTooLarge',
  too_large: 'vpuProblemTooLarge',
  path_traversal: 'vpuProblemPathTraversal',
  invalid_path: 'vpuProblemInvalidPath',
  duplicate_file: 'vpuProblemDuplicateFile',
  missing_required_asset: 'vpuProblemMissingAsset',
  role_not_recognised: 'vpuProblemRoleNotRecognised',
  duplicate_role: 'vpuProblemDuplicateRole',
  /* The rest of the server's vocabulary: faults this module deliberately does not
     predict (it cannot sniff a container or re-hash the whole pack) but must still
     translate when the 422 arrives, because those are the codes an operator is most
     likely to meet with real audio. */
  invalid_payload: 'vpuProblemInvalidPayload',
  unrecognised_container: 'vpuProblemUnrecognisedContainer',
  extension_mismatch: 'vpuProblemExtensionMismatch',
  checksum_mismatch: 'vpuProblemChecksumMismatch',
  manifest_checksum_mismatch: 'vpuProblemManifestChecksum',
  orphan_asset: 'vpuProblemOrphanAsset',
  asset_not_object: 'vpuProblemAssetNotObject',
  not_a_list: 'vpuProblemNotAList',
  not_an_object: 'vpuProblemNotAnObject',
  language_mismatch: 'vpuProblemLanguageMismatch',
  invalid_checksum: 'vpuProblemInvalidChecksum',
  unsupported_container: 'vpuProblemUnsupportedContainer',
  sample_rate_out_of_range: 'vpuProblemSampleRate',
  channel_count_unsupported: 'vpuProblemChannels',
  duration_out_of_range: 'vpuProblemDuration',
  duplicate_asset_id: 'vpuProblemDuplicateAssetId',
  duplicate_asset_path: 'vpuProblemDuplicateAssetPath',
});

/** The trailing reason of a problem code (`file x.mp3:path_traversal`). */
export function problemReason(problem) {
  const text = String(problem == null ? '' : problem);
  if (text.indexOf('ui:') === 0) return text.slice(3).split(':')[0];
  const parts = text.split(':');
  return parts.length > 1 ? parts[parts.length - 1] : text;
}

/** The file or asset a problem is about, or '' when it is about the pack. */
export function problemSubject(problem) {
  const text = String(problem == null ? '' : problem);
  const reason = problemReason(text);
  /* `ui:<reason>:<subject>` puts the reason first; the server's own codes put it
     last, after the subject. Reading one as the other would make the screen hide
     a file-level problem in the pack-level list. */
  if (text.indexOf('ui:') === 0) {
    const head = 3 + reason.length;
    return text.length > head + 1 ? text.slice(head + 1) : '';
  }
  const prefix = text.slice(0, text.length - reason.length);
  let subject = prefix.replace(/:$/, '');
  const space = subject.indexOf(' ');
  if (space >= 0) subject = subject.slice(space + 1);
  else if (subject === 'pack' || subject === 'manifest' || subject === 'files'
    || subject === 'file') subject = '';
  return subject;
}

/** The i18n key for a problem's reason. */
export function problemLabel(problem) {
  return PROBLEM_LABELS[problemReason(problem)] || 'vpuProblemOther';
}

/* Browser-only readers, kept out of the pure checks above so the suite can import
 * this module under `node --test` where `File`, `atob` and `btoa` need not exist. */

/** `Uint8Array` -> base64, chunked so a multi-megabyte clip cannot overflow. */
export function bytesToBase64(bytes) {
  const data = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes || []);
  if (typeof btoa !== 'function') return '';
  let binary = '';
  const chunk = 0x8000;
  for (let i = 0; i < data.length; i += chunk) {
    binary += String.fromCharCode.apply(null, data.subarray(i, i + chunk));
  }
  return btoa(binary);
}

/** base64 -> `Uint8Array`, or `null` when the runtime cannot decode it. */
export function base64ToBytes(base64) {
  if (typeof atob !== 'function') return null;
  try {
    const binary = atob(String(base64 == null ? '' : base64));
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return bytes;
  } catch (error) {
    return null;
  }
}

/**
 * One chosen file -> `{ name, path, bytes, base64, checksum }`.
 *
 * `path` is the bare file name: the clip name *is* the role id, and the policy
 * refuses a nested directory it was not told to allow, so nothing here invents
 * one. Reading and hashing happen once, over the same bytes that are uploaded, so
 * the declared checksum cannot describe a different file.
 */
export async function describeFile(file) {
  const name = pathOfFile((file && file.name) || '');
  if (file && typeof file.arrayBuffer === 'function') {
    const buffer = await file.arrayBuffer();
    const bytes = new Uint8Array(buffer);
    return {
      name,
      path: name,
      bytes: bytes.length,
      base64: bytesToBase64(bytes),
      checksum: sha256Hex(bytes),
    };
  }
  const base64 = await readFileAsBase64(file);
  const bytes = base64ToBytes(base64);
  return {
    name,
    path: name,
    bytes: bytes ? bytes.length : Number((file && file.size) || 0),
    base64,
    checksum: bytes ? sha256Hex(bytes) : '',
  };
}

/** Older browsers without `Blob.arrayBuffer()`: read through `FileReader`. */
export function readFileAsBase64(file) {
  return new Promise((resolve) => {
    if (!file || typeof FileReader !== 'function') {
      resolve('');
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || '');
      const comma = result.indexOf(',');
      resolve(comma >= 0 ? result.slice(comma + 1) : '');
    };
    reader.onerror = () => resolve('');
    reader.readAsDataURL(file);
  });
}

/** Describe a whole `FileList` (or array), in the order the operator chose it. */
export async function describeFiles(fileList) {
  const files = Array.from(fileList || []);
  const described = [];
  for (let i = 0; i < files.length; i += 1) {
    described.push(await describeFile(files[i]));
  }
  return described;
}
