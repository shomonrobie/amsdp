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
 *  1. `GET /api/v1/orgs/{org_id}/announcement-config` is gated on `org.read`,
 *     and it returns the *resolved* configuration: the organisation block, the
 *     platform defaults and the packs this caller may see.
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
 * a second player: the selection is `voice-packs.js`'s precedence resolver, the
 * paths are `voice-pack-audition.js`'s validated asset path, and the audio is the
 * existing `createPrerecordedPlayer`. Every refusal falls back to the built-in
 * catalogue and reports *why*, so a terminal never speaks a pack the selection
 * rule would reject and never silently pretends to be configured.
 */
import { resolveAnnouncementConfig } from './voice-packs.js';
import { joinBasePath, normalisePack } from './segments.js';
import { auditionPath } from '../voice-pack-audition.js';

/** Why the published pack was not used. `''` means it was. */
export const PACK_REASON = Object.freeze({
  READY: '',
  NO_ORGANIZATION: 'no_organization',
  NO_CONFIG_PERMISSION: 'no_config_permission',
  CONFIG_UNREADABLE: 'config_unreadable',
  NO_PUBLISHED_PACK: 'no_published_pack',
  MANIFEST_UNREADABLE: 'manifest_unreadable',
  ASSETS_UNAVAILABLE: 'assets_unavailable',
  PACK_TOO_LARGE: 'pack_too_large',
});

/** A pack bigger than this is not prefetched onto a terminal. */
export const MAX_PACK_CLIPS = 60;

/** Ids the server generates: they are one path segment and nothing else. */
const ID_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$/;

function idOf(value) {
  const id = typeof value === 'string' ? value.trim() : '';
  return ID_RE.test(id) ? id : '';
}

/** The organisation's configuration read, or `''` when the id is not usable. */
export function announcementConfigPath(organizationId) {
  const id = idOf(organizationId);
  return id ? '/api/v1/orgs/' + id + '/announcement-config' : '';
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
 * `config.resolved` is the server's own answer
 * (`backend/organization/voice_pack_policy.resolve_config`) and is used
 * verbatim, so the terminal cannot speak a pack the configuration screen does
 * not show as in force. When an older server omits `resolved`, the same
 * documented precedence rule is applied to the same inputs the server was
 * given — both agree on which level wins; only the author differs.
 *
 * @returns {{id: string, source: 'organization'|'platform'|'builtin'|'none'}}
 */
function chosenPackId(config, language) {
  const resolved = config.resolved && typeof config.resolved === 'object' ? config.resolved : null;
  const served = resolved && resolved.voice_packs && typeof resolved.voice_packs === 'object'
    ? resolved.voice_packs[language] : null;
  if (typeof served === 'string' && served) {
    const sources = resolved.sources && typeof resolved.sources === 'object' ? resolved.sources : {};
    return { id: served, source: sources[language] === 'platform' ? 'platform' : 'organization' };
  }

  const local = resolveAnnouncementConfig({
    organizationId: typeof config.organization_id === 'string' ? config.organization_id : null,
    organization: config.organization,
    platform: config.platform,
    packs: Array.isArray(config.available_packs) ? config.available_packs : [],
    builtin: {},
  });
  const pack = local.packs[language];
  return {
    id: pack && typeof pack.id === 'string' ? pack.id : '',
    source: local.sources[language] || 'none',
  };
}

/**
 * Resolve, fetch and prepare the published pack for one terminal.
 *
 * Order of preference, and the reason recorded when each step declines:
 *   1. no organisation on the session        → `no_organization`
 *   2. the config read is refused            → `no_config_permission`
 *   3. the config read fails                 → `config_unreadable`
 *   4. no published pack is in force         → `no_published_pack`
 *   5. its manifest cannot be read           → `manifest_unreadable`
 *   6. its audio cannot be fetched           → `assets_unavailable` / `pack_too_large`
 *
 * Every one of them returns the built-in descriptor, so the terminal keeps
 * working offline and speaks nothing it was not told to speak.
 *
 * @param {object} options
 * @param {string} [options.organizationId] the token's organisation, never a request body
 * @param {'bn'|'en'} [options.language] the language this terminal announces in
 * @param {object|null} [options.builtin] the bundled catalogue descriptor
 * @param {(path: string) => Promise<object>} [options.requestJson]
 * @param {(path: string) => Promise<Blob>} [options.requestBlob]
 * @param {(blob: Blob) => string} [options.createObjectURL]
 * @param {(url: string) => void} [options.revokeObjectURL]
 * @param {number} [options.maxClips]
 * @returns {Promise<{pack: object|null, urls: Map<string,string>, source: string,
 *                    reason: string, revoke: (() => void)|null}>}
 */
export async function loadPublishedPack(options = {}) {
  const language = options.language === 'en' ? 'en' : 'bn';
  const builtin = options.builtin && typeof options.builtin === 'object'
    ? options.builtin : null;
  const requestJson = options.requestJson;
  const fallback = (reason) => ({
    pack: builtin, urls: new Map(), source: 'builtin', reason, revoke: null,
  });

  const configPath = announcementConfigPath(options.organizationId);
  if (!configPath || typeof requestJson !== 'function') {
    return fallback(PACK_REASON.NO_ORGANIZATION);
  }

  let config = null;
  try {
    config = await requestJson(configPath);
  } catch (err) {
    const status = err && typeof err.status === 'number' ? err.status : 0;
    return fallback(status === 401 || status === 403
      ? PACK_REASON.NO_CONFIG_PERMISSION : PACK_REASON.CONFIG_UNREADABLE);
  }
  if (!config || typeof config !== 'object') {
    return fallback(PACK_REASON.CONFIG_UNREADABLE);
  }

  // The server resolves the configuration itself (`voice_pack_policy.resolve_config`)
  // and returns the answer as `resolved: {language, voice_packs, sources, warnings}`
  // — deliberately the same shape the client resolver produces. So the server's
  // answer is consumed first: whatever the configuration screen says is in force
  // is what this terminal speaks.
  const chosen = chosenPackId(config, language);
  if (!chosen.id || chosen.source === 'none' || chosen.source === 'builtin') {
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

  return { pack, urls: assets.urls, source, reason: PACK_REASON.READY, revoke: assets.revoke };
}
