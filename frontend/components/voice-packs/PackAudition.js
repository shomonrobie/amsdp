/* W6.1 / MP-04 — audition: hearing the pack, not reading about it.
 *
 * The screen's preview panel shows what the server says about a pack. That is
 * not an audition, and a reviewer cannot approve a voice they have not heard.
 * This panel plays one clip at a time from the pack's *own* assets, through the
 * authenticated asset route, using `lib/voice-pack-audition.js` for every
 * decision (path validation, clip selection, single-flight, cleanup).
 *
 * Two honesty rules are visible in the markup rather than implied:
 *
 *  * a clip that played is reported as "played in this browser" — that is a
 *    decode check, never a claim that a facility's speakers are audible;
 *  * a refused clip is listed with its reason, because a pack whose manifest
 *    points at a path the server will not serve is a defect the reviewer must see
 *    before publication, not a silent omission from a list.
 *
 * The controller is created after mount: `URL.createObjectURL` does not exist on
 * the server, and the page is server-rendered.
 */
import React from 'react';
import { t } from '../../lib/i18n';
import { getToken } from '../../lib/auth';
import {
  AUDITION, FAILURE, createAuditionController,
} from '../../lib/voice-pack-audition';

/** Refusal code -> i18n key, so the panel never prints a code to an operator. */
export const FAILURE_KEYS = Object.freeze({
  [FAILURE.NO_REQUEST]: 'vpAuditionUnavailable',
  [FAILURE.UNSAFE_PATH]: 'vpAuditionUnsafe',
  [FAILURE.NO_CLIP]: 'vpAuditionMissing',
  [FAILURE.FORBIDDEN]: 'vpAuditionForbidden',
  [FAILURE.NOT_FOUND]: 'vpAuditionMissing',
  [FAILURE.AUDIO_UNAVAILABLE]: 'vpAuditionUnavailable',
  [FAILURE.MEDIA_ERROR]: 'vpAuditionFailed',
  [FAILURE.TOO_MANY]: 'vpAuditionTooMany',
  [FAILURE.DISPOSED]: 'vpAuditionUnavailable',
});

/** A refusal code as an operator sentence ('' when the code is unknown). */
export function failureLabel(reason) {
  const key = FAILURE_KEYS[reason];
  return key ? t(key) : '';
}

/**
 * The authenticated byte fetch the panel hands the controller.
 *
 * `apiFetch` cannot be reused: it parses JSON unconditionally, and an audio asset
 * is bytes. The token is read at call time, exactly as `apiFetch` does, so a
 * signed-out page cannot replay a stale credential.
 *
 * @param {Function} [fetchImpl]
 */
export function createAssetRequest(fetchImpl) {
  const doFetch = typeof fetchImpl === 'function' ? fetchImpl : fetch;
  return async function request(path) {
    const headers = {};
    const token = getToken();
    if (token) headers.Authorization = 'Bearer ' + token;
    const response = await doFetch(path, { headers });
    if (!response || response.ok !== true) {
      const status = response && typeof response.status === 'number' ? response.status : 0;
      throw Object.assign(new Error('audio_unavailable'), { status });
    }
    return response.blob();
  };
}


/**
 * @param {{descriptor: object|null}} props
 */
export default function PackAudition({ descriptor }) {
  const [state, setState] = React.useState(null);
  const controllerRef = React.useRef(null);

  React.useEffect(() => {
    const controller = createAuditionController({
      request: createAssetRequest(),
      createObjectURL: (blob) => URL.createObjectURL(blob),
      revokeObjectURL: (url) => URL.revokeObjectURL(url),
      onState: setState,
    });
    controllerRef.current = controller;
    setState(controller.getState());
    return () => {
      controller.dispose();
      controllerRef.current = null;
    };
  }, []);

  React.useEffect(() => {
    const controller = controllerRef.current;
    if (!controller || !descriptor) return;
    setState(controller.load(descriptor));
  }, [descriptor]);

  if (!state) return null;

  const clips = state.clips || [];
  const refused = state.refused || [];

  return (
    <div className="mt-3 rounded border border-input bg-card p-3" data-testid="vp-audition">
      <div className="flex items-center justify-between gap-2">
        <strong className="text-sm text-foreground">{t('vpAuditionTitle')}</strong>
        {state.status !== AUDITION.IDLE ? (
          <button type="button" className="btn btn-sm" data-testid="vp-audition-stop"
            onClick={() => controllerRef.current && controllerRef.current.stop()}>
            {t('vpAuditionStop')}
          </button>
        ) : null}
      </div>
      <p className="mt-1 text-xs text-muted-foreground">{t('vpAuditionHint')}</p>

      {clips.length === 0 ? (
        <p className="mt-2 text-sm text-muted-foreground" data-testid="vp-audition-empty">
          {t('vpAuditionEmpty')}
        </p>
      ) : (
        <ul className="mt-2 flex flex-col gap-1">
          {clips.map((clip) => {
            const active = state.assetId === clip.assetId;
            const clipStatus = active ? state.status : AUDITION.IDLE;
            return (
              <li key={clip.assetId} className="flex flex-wrap items-center gap-2">
                <code className="text-xs">{clip.assetId}</code>
                <button type="button" className="btn btn-sm"
                  data-testid={'vp-audition-' + clip.assetId}
                  onClick={() => {
                    const controller = controllerRef.current;
                    if (controller) controller.play(clip.assetId);
                  }}>
                  {t('vpAuditionPlay')}
                </button>
                {clipStatus === AUDITION.LOADING ? (
                  <span className="text-xs text-muted-foreground">{t('vpAuditionLoading')}</span>
                ) : null}
                {clipStatus === AUDITION.PLAYING ? (
                  <span className="text-xs text-muted-foreground">{t('vpAuditionPlaying')}</span>
                ) : null}
                {clipStatus === AUDITION.FAILED ? (
                  <span className="text-xs text-muted-foreground">
                    {failureLabel(state.reason) || t('vpAuditionFailed')}
                  </span>
                ) : null}
              </li>
            );
          })}
        </ul>
      )}

      {refused.length > 0 ? (
        <div className="mt-2 text-xs text-muted-foreground" data-testid="vp-audition-refused">
          {refused.map((item) => (
            <div key={item.assetId}>
              {item.assetId}: {failureLabel(item.reason) || t('vpAuditionFailed')}
            </div>
          ))}
        </div>
      ) : null}

      <p className="mt-2 text-xs text-muted-foreground">{t('vpAuditionNotProof')}</p>
    </div>
  );
}
