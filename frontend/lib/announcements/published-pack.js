/* P3-2 / A-6 — the queue terminal speaks the *published* voice pack.
 *
 * Before this module the queue panel only ever read the bundled catalogue
 * (`/audio/manifest.json`, the built-in draft pack). A published organisation or
 * platform pack could be uploaded, validated, approved and published, and its
 * configuration saved, but no terminal consumer existed — so the published pack
 * was never heard. This is that consumer.
 *
 * Three facts decide the design, all read from the backend rather than assumed:
 *
 *  1. `GET /api/v1/orgs/{org_id}/announcement-pack` is the *terminal's* read and
 *     it is gated on `queue.view`. It answers the resolved selection and nothing
 *     else — `{language, voice_packs, sources, warnings}` — and the server
 *     resolves it (`voice_pack_policy.resolve_config`), so the terminal cannot
 *     disagree with the configuration screen about which pack is in force.
 *     (Until O-P3A6-1 this module read
 *     `GET /api/v1/orgs/{org_id}/announcement-config`, which is gated on
 *     `org.read`. No queue-operating role holds `org.read` — only `super_admin`
 *     and `org_admin` do — so a `branch_admin` or a `receptionist` was refused,
 *     this loader fell back to the built-in draft, and a published pack was never
 *     heard at the terminals the feature exists for.)
 *  2. `GET /api/v1/voice-packs/{id}/manifest` and
 *     `GET /api/v1/voice-packs/{id}/assets/{path}` are gated on `queue.view` —
 *     `_may_stream` in `backend/organization/voice_packs.py` says so in as many
 *     words ("a receptionist must be able to play a published pack without
 *     being able to change it").
 *  3. Organisation packs are never public URLs, so the audio is fetched with the
 *     caller's own bearer token and handed to the player as `blob:` object URLs.
 *     The prerendered player only ever receives a `src` string, so the object
 *     URLs are looked up by the exact `src` the player computes.
 *
 * Nothing here invents a second configuration store, a second precedence rule or
 * a second player: the selection is the server's own resolver
 * (`voice_pack_policy.resolve_config`, read through the narrow route — never
 * re-derived here), the paths are `voice-pack-audition.js`'s validated asset path,
 * and the audio is the existing `createPrerecordedPlayer`. Every refusal falls
 * back to the built-in catalogue and reports *why*, so a terminal never speaks a
 * pack the selection rule would reject and never silently pretends to be
 * configured.
 */
import { joinBasePath, normalisePack } from './segments.js';
import { auditionPath } from '../voice-pack-audition.js';

/** Why the published pack was not used. `''` means it was. */
export const PACK_REASON = Object.freeze({
  READY: '',
  // The session has no organization at all, so there is nothing to ask about.
  // Deliberately *not* used when a request was refused or was not attempted —
  // an organization that exists is never reported as a missing one.
  NO_ORGANIZATION: 'no_organization',
  // A tenant is known but no read was made (no request function, or no shipped
  // catalogue to fall back to), so the terminal never asked the server.
  NO_REQUEST: 'no_request',
  // The pack-selection read was refused: 401/403 from the narrow route.
  NO_CONFIG_PERMISSION: 'no_config_permission',
  // The read failed or answered something unusable: network, 5xx, malformed.
  CONFIG_UNREADABLE: 'config_unreadable',
  NO_PUBLISHED_PACK: 'no_published_pack',
  MANIFEST_UNREADABLE: 'manifest_unreadable',
  ASSETS_UNAVAILABLE: 'assets_unavailable',
  PACK_TOO_LARGE: 'pack_too_large',
});

/** A pack bigger than this is not prefetched onto a terminal. */
export const MAX_PACK_CLIPS = 60;

/** The language a terminal assumes before it has read its configuration. */
export const DEFAULT_ANNOUNCEMENT_LANGUAGE = 'bn';

/**
 * A supported announcement language, or `''` when *value* is not one.
 *
 * O-P3A6-14. The facility's language is resolved on the server and arrives as the
 * narrow route's `language`; this is the only check the terminal applies to it, so
 * an unexpected value is ignored rather than spoken, and a supported language is
 * never mapped onto a different one (`segments.js` refuses those too).
 *
 * @param {unknown} value
 * @returns {'en'|'bn'|''}
 */
export function announcementLanguage(value) {
  return value === 'en' || value === 'bn' ? value : '';
}

/**
 * Server limits for the language assertion (R-2). A real assertion is ~300
 * characters; anything larger is not one, and is dropped rather than relayed.
 */
export const MAX_ATTESTATION_LENGTH = 4096;

/**
 * The signed assertion of the facility's language, or `''` when *value* is not
 * one.
 *
 * R-2 (decision O-1). The narrow route answers `language_attestation` beside the
 * resolved `language`: a short-lived signature, minted by the organisation
 * service, of exactly that value. The terminal does not check it — it cannot, and
 * must not be trusted to — it simply **relays** it on the delivery claim, where
 * the queue service verifies it and records the language the facility resolved
 * instead of the terminal's own claim.
 *
 * An unexpected value is dropped (`''`), never repaired or truncated: a partial
 * token could not verify anyway, and relaying one would put a value into the
 * request that no service minted.
 *
 * @param {unknown} value
 * @returns {string}
 */
export function languageAttestation(value) {
  if (typeof value !== 'string') return '';
  const token = value.trim();
  if (!token || token.length > MAX_ATTESTATION_LENGTH) return '';
  return token;
}

/** Ids the server generates: they are one path segment and nothing else. */
const ID_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$/;

function idOf(value) {
  const id = typeof value === 'string' ? value.trim() : '';
  return ID_RE.test(id) ? id : '';
}

/**
 * The organisation's pack-selection read, or `''` when the id is not usable.
 *
 * The narrow route (O-P3A6-1): `queue.view`-gated, resolved on the server, and
 * carrying no configuration surface. The configuration *screen* lives at
 * `/announcement-config` and stays behind `org.read`; a terminal must never ask
 * for it.
 */
export function announcementPackPath(organizationId) {
  const id = idOf(organizationId);
  return id ? '/api/v1/orgs/' + id + '/announcement-pack' : '';
}

/** One pack's authenticated asset catalogue, or `''`. */
export function packManifestPath(packId) {
  const id = idOf(packId);
  return id ? '/api/v1/voice-packs/' + id + '/manifest' : '';
}

/** Where that pack's audio is served from — the descriptor's `basePath`. */
export function assetBasePath(packId) {
  const id = idOf(packId);
  return id ? '/api/v1/voice-packs/' + id + '/assets' : '';
}


/**
 * Turn the manifest route's answer into a pack descriptor the player accepts.
 *
 * The route returns `{id, language, version, status, manifest, manifest_checksum}`
 * and deliberately carries no `basePath`: organisation packs are not static
 * files, so the base is the authenticated asset route for that pack id.
 *
 * @param {object} payload the `/manifest` response
 * @param {'organization'|'platform'} [source] where the selection came from
 * @returns {object|null} a descriptor, or null when the answer is not one
 */
export function packFromManifest(payload, source = 'organization') {
  const body = payload && typeof payload === 'object' ? payload : {};
  const basePath = assetBasePath(body.id);
  const manifest = body.manifest && typeof body.manifest === 'object'
    ? body.manifest : null;
  if (!basePath || !manifest || !Array.isArray(manifest.assets)) return null;
  return {
    id: String(body.id),
    language: typeof body.language === 'string' ? body.language : '',
    version: Number.isFinite(body.version) ? body.version : 1,
    status: typeof body.status === 'string' ? body.status : '',
    scope: source === 'platform' ? 'platform' : 'organization',
    source: source === 'platform' ? 'platform' : 'organization',
    basePath,
    manifest,
  };
}

/**
 * Every playable clip of a pack, as `{assetId, src, path}`.
 *
 * `src` is what the player will compute (`joinBasePath`), and `path` is the
 * encoded request path (`auditionPath`, the same validator the audition uses).
 * Both derive from the same two inputs, so the lookup by `src` cannot miss.
 * An asset with no `playbackFile` is not audio and is skipped silently; an asset
 * whose path would not survive re-validation is reported.
 *
 * @param {object} pack descriptor
 * @returns {{clips: Array<object>, refused: Array<string>}}
 */
export function packClipPaths(pack) {
  const normalised = normalisePack(pack);
  const basePath = normalised.basePath;
  const clips = [];
  const refused = [];
  normalised.assets.forEach((asset) => {
    if (!asset || typeof asset.playbackFile !== 'string' || !asset.playbackFile) return;
    const path = auditionPath(basePath, asset.playbackFile);
    if (!path) {
      refused.push(typeof asset.id === 'string' && asset.id ? asset.id : asset.playbackFile);
      return;
    }
    clips.push({
      assetId: typeof asset.id === 'string' ? asset.id : '',
      src: joinBasePath(basePath, asset.playbackFile),
      path,
    });
  });
  return { clips, refused };
}

/**
 * Fetch a pack's audio once, as object URLs keyed by the `src` the player uses.
 *
 * The bytes are fetched with the caller's own credentials; nothing is written
 * server-side and no second copy of the audio is stored anywhere.
 *
 * @param {object} options
 * @param {object} options.pack descriptor
 * @param {(path: string) => Promise<Blob>} options.request authenticated fetch
 * @param {(blob: Blob) => string} options.createObjectURL
 * @param {(url: string) => void} [options.revokeObjectURL]
 * @param {number} [options.maxClips]
 * @returns {Promise<{ok: boolean, urls: Map<string,string>, reason: string,
 *                    refused: Array<string>, revoke: () => void}>}
 */
export async function fetchPackClips(options = {}) {
  const request = options.request;
  const createObjectURL = options.createObjectURL;
  const maxClips = Number.isFinite(options.maxClips) ? options.maxClips : MAX_PACK_CLIPS;
  const { clips, refused } = packClipPaths(options.pack);
  const urls = new Map();
  const created = [];

  const revoke = () => {
    created.forEach((url) => {
      try {
        if (typeof options.revokeObjectURL === 'function') options.revokeObjectURL(url);
      } catch (err) { /* there is nothing left to release */ }
    });
    created.length = 0;
    urls.clear();
  };

  if (typeof request !== 'function' || typeof createObjectURL !== 'function') {
    return { ok: false, urls, reason: PACK_REASON.ASSETS_UNAVAILABLE, refused, revoke };
  }
  if (!clips.length) {
    // A pack that declares no playable audio is not a pack this terminal can
    // speak with: say so rather than reporting a ready capability.
    return { ok: false, urls, reason: PACK_REASON.ASSETS_UNAVAILABLE, refused, revoke };
  }
  if (clips.length > maxClips) {
    return { ok: false, urls, reason: PACK_REASON.PACK_TOO_LARGE, refused, revoke };
  }

  try {
    await Promise.all(clips.map(async (clip) => {
      const blob = await request(clip.path);
      if (!blob) throw new Error('empty_asset');
      const url = createObjectURL(blob);
      if (!url) throw new Error('no_object_url');
      created.push(url);
      urls.set(clip.src, url);
    }));
  } catch (err) {
    revoke();
    return { ok: false, urls, reason: PACK_REASON.ASSETS_UNAVAILABLE, refused, revoke };
  }
  return { ok: true, urls, reason: PACK_REASON.READY, refused, revoke };
}

/**
 * An `audioFactory` for the prerendered player that maps a pack `src` onto the
 * object URL holding those bytes, and leaves every other `src` alone.
 *
 * A built-in catalogue path is not in the map, so it is passed through
 * unchanged: the same player serves both sources and nothing has to be
 * re-created when the pack changes.
 *
 * @param {Map<string,string>|(() => Map<string,string>)} urlsOrGetter
 * @param {(url: string) => object} [createAudio] defaults to `new Audio(url)`
 * @returns {(src: string) => object}
 */
export function createAssetAudioFactory(urlsOrGetter, createAudio) {
  const lookup = typeof urlsOrGetter === 'function' ? urlsOrGetter : () => urlsOrGetter;
  const make = typeof createAudio === 'function' ? createAudio : (url) => new Audio(url);
  return function audioFromPack(src) {
    let urls = null;
    try { urls = lookup(); } catch (err) { urls = null; }
    const mapped = urls && typeof urls.get === 'function' ? urls.get(src) : '';
    return make(typeof mapped === 'string' && mapped ? mapped : src);
  };
}

/**
 * The pack id in force for *language*, and the precedence level it came from.
 *
 * The answer is the server's own (`backend/organization/voice_pack_policy.py`
 * `resolve_config`, through `GET /api/v1/orgs/{org_id}/announcement-pack`), so
 * the terminal cannot speak a pack the configuration screen does not show as in
 * force. There is no second precedence rule here on purpose: a client-side copy
 * of the rule could disagree with the server, and a terminal that guessed would
 * speak a pack nobody chose.
 *
 * `source` is `'organization'` or `'platform'` when a pack is chosen, and
 * `'none'` when the server says nothing is in force for that language.
 *
 * @param {object} payload the narrow read's answer
 * @param {'bn'|'en'} language the language this terminal announces in
 * @returns {{id: string, source: string}}
 */
function chosenPackId(payload, language) {
  const packs = payload.voice_packs && typeof payload.voice_packs === 'object'
    ? payload.voice_packs : {};
  const id = typeof packs[language] === 'string' ? packs[language].trim() : '';
  if (!id) return { id: '', source: 'none' };
  const sources = payload.sources && typeof payload.sources === 'object'
    ? payload.sources : {};
  return { id, source: sources[language] === 'platform' ? 'platform' : 'organization' };
}

/**
 * Resolve, fetch and prepare the published pack for one terminal.
 *
 * Order of preference, and the reason recorded when each step declines:
 *   1. no organisation on the session        → `no_organization`
 *   2. no read was attempted                 → `no_request`
 *   3. the selection read is refused         → `no_config_permission`
 *   4. the selection read fails/is unusable  → `config_unreadable`
 *   5. no published pack is in force         → `no_published_pack`
 *   6. its manifest cannot be read           → `manifest_unreadable`
 *   7. its audio cannot be fetched           → `assets_unavailable` / `pack_too_large`
 *
 * Every one of them returns the built-in descriptor, so the terminal keeps
 * working offline and speaks nothing it was not told to speak. `status` carries
 * the HTTP status of the refused/failed read (0 when no response was involved)
 * so the caller can log *why* the fallback happened without putting a server
 * error in front of a patient.
 *
 * @param {object} options
 * @param {string} [options.organizationId] the token's organisation, never a request body
 * @param {'bn'|'en'} [options.language] **pre-read default only** — the language in
 *   force is the server's resolved `language` (O-P3A6-14); this value is used only
 *   until that answer arrives, and when no answer ever does
 * @param {object|null} [options.builtin] the bundled catalogue descriptor
 * @param {(path: string) => Promise<object>} [options.requestJson]
 * @param {(path: string) => Promise<Blob>} [options.requestBlob]
 * @param {(blob: Blob) => string} [options.createObjectURL]
 * @param {(url: string) => void} [options.revokeObjectURL]
 * @param {number} [options.maxClips]
 * @returns {Promise<{pack: object|null, urls: Map<string,string>, source: string,
 *                    reason: string, status: number, language: string,
 *                    attestation: string, revoke: (() => void)|null}>}
 *   `language` is the facility's resolved language whenever the server answered,
 *   so the caller can play and claim in the same language it announced in. On a
 *   `source: 'builtin'` answer the `pack` is the descriptor the caller supplied;
 *   the loader never relabels it, so the caller describes that catalogue for the
 *   returned `language` (the queue panel re-describes it through
 *   `builtinFor(language)`). `attestation` is the server's signed assertion of
 *   that language (R-2), for the caller to relay on the delivery claim — empty
 *   whenever the server did not answer, because a language nobody vouched for
 *   must never be posted as if it were authoritative.
 */
export async function loadPublishedPack(options = {}) {
  // O-P3A6-14. The caller's language is a *pre-read default*, never the decision:
  // the facility's language is resolved on the server
  // (`voice_pack_policy.resolve_config`, read through the narrow route as
  // `language`) and adopted below the moment it arrives. An operator's UI locale
  // therefore cannot choose the language a facility speaks, and no request carries
  // a language a client picked.
  const requested = announcementLanguage(options.language)
    || DEFAULT_ANNOUNCEMENT_LANGUAGE;
  let language = requested;
  // R-2: the server's assertion of `language`, relayed as it arrived and never
  // constructed here. It survives the fallbacks taken *after* the server has
  // answered (an unreadable manifest, unusable audio), because the facility's
  // language is still known in those cases; it is `''` whenever no selection was
  // read.
  let attestation = '';
  const builtin = options.builtin && typeof options.builtin === 'object'
    ? options.builtin : null;
  const requestJson = options.requestJson;
  // `language` is reported on every answer, so a caller can switch the player and
  // the delivery claim to the language actually in force — including on the
  // fallbacks taken *after* the server has answered.
  const fallback = (reason, status = 0) => ({
    pack: builtin, urls: new Map(), source: 'builtin', reason, status, language,
    attestation, revoke: null,
  });

  const selectionPath = announcementPackPath(options.organizationId);
  if (!selectionPath) {
    // No organisation on the session at all: there is nothing to ask about, and
    // this is the one case that is honestly `no_organization`.
    return fallback(PACK_REASON.NO_ORGANIZATION);
  }
  if (typeof requestJson !== 'function') {
    // A tenant is known, but no authenticated read is available. Reporting this
    // as a missing organisation would be a lie about an organisation that exists.
    return fallback(PACK_REASON.NO_REQUEST);
  }

  let selection = null;
  try {
    selection = await requestJson(selectionPath);
  } catch (err) {
    const status = err && typeof err.status === 'number' ? err.status : 0;
    return fallback(status === 401 || status === 403
      ? PACK_REASON.NO_CONFIG_PERMISSION : PACK_REASON.CONFIG_UNREADABLE, status);
  }
  if (!selection || typeof selection !== 'object'
      || !selection.voice_packs || typeof selection.voice_packs !== 'object') {
    // Not the contract the narrow route documents: report an unreadable answer
    // rather than guessing which pack the server meant.
    return fallback(PACK_REASON.CONFIG_UNREADABLE);
  }

  // The narrow route answers the selection the server resolved
  // (`voice_pack_policy.resolve_config`) as `{language, voice_packs, sources,
  // warnings}` — deliberately the same shape the client resolver produces, but
  // authoritative. So the server's answer is consumed as it arrives: whatever
  // the configuration screen says is in force is what this terminal speaks.
  //
  // O-P3A6-14: `selection.language` is the facility's resolved language, and it
  // replaces the caller's pre-read default here — this is the line that stops an
  // operator's UI locale from deciding what a facility speaks. An absent or
  // unsupported value leaves the default in place rather than mapping one
  // language onto another.
  language = announcementLanguage(selection.language) || language;
  // R-2: the assertion that travels beside the resolved language. It is read from
  // the same answer, so it can only ever describe the value this loader adopts
  // above; a server that answered without one leaves it `''` (never repaired
  // client-side).
  attestation = languageAttestation(selection.language_attestation);
  const chosen = chosenPackId(selection, language);
  if (!chosen.id || chosen.source === 'none') {
    return fallback(PACK_REASON.NO_PUBLISHED_PACK);
  }
  const source = chosen.source;

  const manifestPath = packManifestPath(chosen.id);
  if (!manifestPath) return fallback(PACK_REASON.MANIFEST_UNREADABLE);

  let payload = null;
  try {
    payload = await requestJson(manifestPath);
  } catch (err) {
    return fallback(PACK_REASON.MANIFEST_UNREADABLE);
  }
  const pack = packFromManifest(payload, source);
  if (!pack) return fallback(PACK_REASON.MANIFEST_UNREADABLE);

  const assets = await fetchPackClips({
    pack,
    request: options.requestBlob,
    createObjectURL: options.createObjectURL,
    revokeObjectURL: options.revokeObjectURL,
    maxClips: options.maxClips,
  });
  if (!assets.ok) return fallback(assets.reason);

  return { pack, urls: assets.urls, source, reason: PACK_REASON.READY,
           status: 0, language, attestation, revoke: assets.revoke };
}
