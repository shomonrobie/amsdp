/* W6.1 / MP-04 — auditioning a pack's own audio from the voice-pack screen.
 *
 * `GET /api/v1/voice-packs/{id}/preview` answers with a *descriptor*: metadata,
 * the manifest and the problems validation found. It never returns sound, so the
 * button the page already labels "Audition" could only ever describe a pack.
 * This module is the missing half: it turns a descriptor into a list of clips and
 * plays one, using the asset route that already exists.
 *
 * Why the audio is fetched rather than pointed at
 * ----------------------------------------------
 * `GET /api/v1/voice-packs/{id}/assets/{path}` is authenticated by
 * `get_current_user` — a Bearer token in a header. An `<audio src="...">` element
 * cannot send that header, so a plain URL would be answered with 401. The bytes
 * are therefore fetched with the caller's own credentials and handed to the media
 * element as a blob URL, which is revoked as soon as playback ends. That is also
 * why a pack asset is never turned into a durable or shareable link.
 *
 * What this module deliberately does not do
 * -----------------------------------------
 * * it does not fetch anything by itself: `request` and the object-URL functions
 *   are injected, so the logic is provable without a browser;
 * * it never builds a path from untrusted input — every segment is re-validated
 *   and percent-encoded, and a refused clip is reported, never played;
 * * it reports `played` for *one clip in this browser*. That is evidence the
 *   bytes decode here; it is not evidence that a facility's speakers are
 *   audible, and the UI says so.
 */

/** The state of the audition control. */
export const AUDITION = Object.freeze({
  IDLE: 'idle',
  LOADING: 'loading',
  PLAYING: 'playing',
  FAILED: 'failed',
});

/** Why a clip could not be played, as codes the UI translates. */
export const FAILURE = Object.freeze({
  NO_REQUEST: 'no_request',
  UNSAFE_PATH: 'unsafe_path',
  NO_CLIP: 'no_clip',
  FORBIDDEN: 'forbidden',
  NOT_FOUND: 'not_found',
  AUDIO_UNAVAILABLE: 'audio_unavailable',
  MEDIA_ERROR: 'media_error',
  TOO_MANY: 'too_many',
  DISPOSED: 'disposed',
});

/** Results `play()` resolves with. */
export const PLAY_RESULT = Object.freeze({
  PLAYED: 'played',
  FAILED: 'failed',
  BUSY: 'busy',
  STOPPED: 'stopped',
});

/** A pack with more clips than this is auditioned in the queue, not here. */
export const MAX_AUDITION_CLIPS = 60;

/** Asset ids are one manifest segment, exactly as `voice_pack_policy` defines. */
export const SEGMENT_RE = Object.freeze(/^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/);

/** The only base the asset route is served from. */
export const ASSET_BASE_PREFIX = '/api/v1/voice-packs/';

/** Longest `playbackFile` accepted, mirroring the route contract. */
export const MAX_PLAYBACK_FILE = 200;

/**
 * One asset path, or `''` when anything about it is not exactly what the server
 * would serve.
 *
 * @param {unknown} basePath the descriptor's `basePath`
 * @param {unknown} playbackFile the manifest asset's `playbackFile`
 * @returns {string} a path under `/api/v1/voice-packs/...`, or `''`
 */
export function auditionPath(basePath, playbackFile) {
  const base = typeof basePath === 'string' ? basePath : '';
  if (!base || base[0] !== '/' || base.startsWith('//')) return '';
  if (base.includes('..') || base.includes('\\') || /\s/.test(base)) return '';
  if (!base.startsWith(ASSET_BASE_PREFIX)) return '';

  const file = typeof playbackFile === 'string' ? playbackFile : '';
  if (!file || file.length > MAX_PLAYBACK_FILE) return '';
  if (file.startsWith('/') || file.includes('..') || file.includes('\\')
      || /\s/.test(file)) return '';
  const segments = file.split('/');
  if (!segments.length || !segments.every((part) => SEGMENT_RE.test(part))) return '';

  const root = base.replace(/\/+$/, '');
  return root + '/' + segments.map((part) => encodeURIComponent(part)).join('/');
}


/** The manifest assets of a descriptor or a bare manifest, in a safe order. */
function assetsOf(descriptor) {
  const source = descriptor && typeof descriptor === 'object' ? descriptor : {};
  if (Array.isArray(source.assets)) return source.assets;
  const manifest = source.manifest && typeof source.manifest === 'object'
    ? source.manifest : null;
  return manifest && Array.isArray(manifest.assets) ? manifest.assets : [];
}

/**
 * The clips of one pack, and the ones refused before they were ever played.
 *
 * An asset without a `playbackFile` is not audio (a digits table, a note), so it
 * is skipped silently rather than reported as a fault. A clip whose path will not
 * survive re-validation is *reported*: a pack that declares an unreachable file
 * is a real defect and the reviewer should see it.
 *
 * @param {object|null} descriptor
 * @returns {{clips: Array<object>, refused: Array<object>}}
 */
export function auditionClips(descriptor) {
  const source = descriptor && typeof descriptor === 'object' ? descriptor : {};
  const basePath = typeof source.basePath === 'string' ? source.basePath : '';
  const clips = [];
  const refused = [];
  const seen = new Set();

  assetsOf(source).forEach((asset) => {
    if (!asset || typeof asset !== 'object') return;
    const file = asset.playbackFile;
    if (typeof file !== 'string' || file.trim() === '') return;
    if (seen.has(file)) return;
    seen.add(file);

    const assetId = typeof asset.id === 'string' && asset.id ? asset.id : file;
    const path = auditionPath(basePath, file);
    if (!path) {
      refused.push({ assetId, reason: FAILURE.UNSAFE_PATH });
      return;
    }
    if (clips.length >= MAX_AUDITION_CLIPS) {
      refused.push({ assetId, reason: FAILURE.TOO_MANY });
      return;
    }
    clips.push({
      assetId,
      playbackFile: file,
      path,
      required: asset.required === true,
    });
  });

  return { clips, refused };
}

function reasonForStatus(status) {
  if (status === 403 || status === 401) return FAILURE.FORBIDDEN;
  if (status === 404) return FAILURE.NOT_FOUND;
  return FAILURE.MEDIA_ERROR;
}


/**
 * One audition at a time, over one pack.
 *
 * `request` is the authenticated byte fetch (`(path) => Promise<Blob>`); the
 * object-URL functions are passed in so a test can observe exactly what is
 * created and revoked. Nothing here reaches for `window`.
 *
 * @param {object} options
 * @param {(path: string) => Promise<Blob>} options.request authenticated byte fetch
 * @param {(blob: Blob) => string} options.createObjectURL
 * @param {(url: string) => void} options.revokeObjectURL
 * @param {(src: string) => object} [options.audioFactory]
 * @param {(state: object) => void} [options.onState]
 */
export function createAuditionController(options = {}) {
  const request = typeof options.request === 'function' ? options.request : null;
  const createObjectURL = typeof options.createObjectURL === 'function'
    ? options.createObjectURL : null;
  const revokeObjectURL = typeof options.revokeObjectURL === 'function'
    ? options.revokeObjectURL : null;
  const audioFactory = typeof options.audioFactory === 'function'
    ? options.audioFactory : ((src) => new Audio(src));

  let clips = [];
  let refused = [];
  let disposed = false;
  let status = AUDITION.IDLE;
  let activeId = '';
  let reason = '';
  let owner = null;            // { resolve } while a clip owns the control
  let audio = null;
  let objectUrl = '';

  function snapshot() {
    return {
      status,
      assetId: activeId,
      reason,
      clips: clips.slice(),
      refused: refused.slice(),
    };
  }

  function emit() {
    if (typeof options.onState !== 'function') return;
    try { options.onState(snapshot()); } catch (err) { /* rendering must not break audio */ }
  }

  function detach() {
    if (!audio) return;
    try {
      if (typeof audio.removeEventListener === 'function') {
        audio.removeEventListener('ended', onEnded);
        audio.removeEventListener('error', onError);
      }
    } catch (err) { /* an element that cannot be cleaned up is still dropped */ }
  }

  /** Stop the element and forget the blob URL — always, on every path out. */
  function release() {
    detach();
    if (audio) {
      try {
        if (typeof audio.pause === 'function') audio.pause();
      } catch (err) { /* ignore */ }
      audio = null;
    }
    if (objectUrl) {
      try { if (revokeObjectURL) revokeObjectURL(objectUrl); } catch (err) { /* ignore */ }
      objectUrl = '';
    }
  }

  function finish(result, nextStatus, nextReason) {
    const settle = owner;
    owner = null;
    const assetId = result.assetId || '';
    release();
    status = nextStatus;
    reason = nextReason || '';
    if (status === AUDITION.IDLE) activeId = '';
    emit();
    if (settle) {
      settle.resolve({
        status: result.status,
        assetId,
        reason: nextReason || '',
      });
    }
  }

  function onEnded() {
    finish({ status: PLAY_RESULT.PLAYED, assetId: activeId }, AUDITION.IDLE, '');
  }

  function onError() {
    finish({ status: PLAY_RESULT.FAILED, assetId: activeId, reason: FAILURE.MEDIA_ERROR },
      AUDITION.FAILED, FAILURE.MEDIA_ERROR);
  }

  function load(descriptor) {
    const derived = auditionClips(descriptor);
    clips = derived.clips;
    refused = derived.refused;
    activeId = '';
    reason = '';
    status = AUDITION.IDLE;
    emit();
    return snapshot();
  }

  function stop() {
    const wasActive = activeId;
    const settle = owner;
    owner = null;
    release();
    status = AUDITION.IDLE;
    reason = '';
    activeId = '';
    emit();
    if (settle) settle.resolve({ status: PLAY_RESULT.STOPPED, assetId: wasActive });
    return { status: PLAY_RESULT.STOPPED, assetId: wasActive };
  }

  function fail(assetId, why) {
    finish({ status: PLAY_RESULT.FAILED, assetId, reason: why }, AUDITION.FAILED, why);
    return { status: PLAY_RESULT.FAILED, assetId, reason: why };
  }


  /**
   * Play one clip. Resolves — never rejects — with the real result.
   *
   * @param {string} assetId
   * @returns {Promise<{status: string, assetId?: string, reason?: string}>}
   */
  async function play(assetId) {
    if (disposed) {
      return { status: PLAY_RESULT.FAILED, assetId, reason: FAILURE.DISPOSED };
    }
    if (owner) return { status: PLAY_RESULT.BUSY, assetId, reason: '' };
    const clip = clips.find((item) => item.assetId === assetId);
    if (!clip) return { status: PLAY_RESULT.FAILED, assetId, reason: FAILURE.NO_CLIP };
    if (!request || !createObjectURL) {
      return { status: PLAY_RESULT.FAILED, assetId, reason: FAILURE.NO_REQUEST };
    }

    activeId = assetId;
    status = AUDITION.LOADING;
    reason = '';
    emit();

    return new Promise((resolve) => {
      const own = { resolve };
      owner = own;

      request(clip.path).then((blob) => {
        if (owner !== own) return;              // stopped or disposed meanwhile
        try {
          objectUrl = createObjectURL(blob);
        } catch (err) {
          fail(assetId, FAILURE.AUDIO_UNAVAILABLE);
          return;
        }
        let element;
        try {
          element = audioFactory(objectUrl);
        } catch (err) {
          fail(assetId, FAILURE.AUDIO_UNAVAILABLE);
          return;
        }
        if (!element || typeof element.play !== 'function'
            || typeof element.addEventListener !== 'function') {
          fail(assetId, FAILURE.AUDIO_UNAVAILABLE);
          return;
        }
        audio = element;
        element.addEventListener('ended', onEnded);
        element.addEventListener('error', onError);
        status = AUDITION.PLAYING;
        emit();
        let started;
        try {
          started = element.play();
        } catch (err) {
          fail(assetId, FAILURE.AUDIO_UNAVAILABLE);
          return;
        }
        // A browser that refuses playback (autoplay policy, codec) rejects this
        // promise. It is reported as a refusal, never as a silent success.
        if (started && typeof started.catch === 'function') {
          started.catch(() => {
            if (owner !== own) return;
            fail(assetId, FAILURE.AUDIO_UNAVAILABLE);
          });
        }
      }).catch((error) => {
        if (owner !== own) return;
        const statusCode = error && typeof error.status === 'number' ? error.status : 0;
        fail(assetId, reasonForStatus(statusCode));
      });
    });
  }

  function dispose() {
    disposed = true;
    const settle = owner;
    owner = null;
    release();
    status = AUDITION.IDLE;
    activeId = '';
    clips = [];
    refused = [];
    if (settle) settle.resolve({ status: PLAY_RESULT.FAILED, reason: FAILURE.DISPOSED });
  }

  return {
    load,
    play,
    stop,
    dispose,
    getState: snapshot,
    isBusy: () => owner !== null,
  };
}
