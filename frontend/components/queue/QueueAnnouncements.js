/* QUE-006 / OD-1 — the operator's audio boundary on the queue page.
 *
 * This file is a thin shell. Every decision lives in `lib/announcements/`
 * (adapter + controller); the component only renders that state and forwards a
 * click. It is deliberately *not* wired to a queue state change: the audible
 * announcement is a separate thing from `call`, from recall, and from an
 * outbound telephone call, and queue operations never await it.
 *
 * The panel renders nothing until mounted: the queue page is server-rendered,
 * and the browser's voice list cannot be known on the server, so rendering the
 * capability before mount would be a hydration mismatch.
 */
import React from 'react';
import { t, getLocale } from '../../lib/i18n';
import { getUser, getToken, apiFetch } from '../../lib/auth';
import { createSpeechSynthesisAdapter } from '../../lib/announcements/speech-synthesis';
import { createPrerecordedPlayer } from '../../lib/announcements/prerecorded-audio';
import { resolveAnnouncementConfig } from '../../lib/announcements/voice-packs';
import {
  PACK_REASON, loadPublishedPack, createAssetAudioFactory,
} from '../../lib/announcements/published-pack';
import { createAnnouncementController, ACTIVATION } from '../../lib/announcements/controller';
import { activationControl } from '../../lib/announcements/activation-control';

/** The state before the browser has been asked anything. */
export const INITIAL_STATE = Object.freeze({
  enabled: true,
  language: 'bn',
  transport: 'prerecorded',
  supported: false,
  capability: 'pending_voices',
  packId: '',
  packVersion: 0,
  voiceLang: null,
  voiceName: null,
  voiceFallback: false,
  activation: ACTIVATION.UNKNOWN,
  requiresActivation: false,
  speaking: false,
  last: null,
});

/**
 * Why the published pack was — or was not — used. `reason` is a `PACK_REASON`.
 *
 * O-P3A6-1. Kept beside the audible state rather than inside it, because it is a
 * diagnostic, not something an operator or a patient should be shown: a terminal
 * that falls back to the built-in pack is a terminal that still works.
 */
export const INITIAL_PACK_INFO = Object.freeze({
  reason: '',
  source: 'builtin',
  status: 0,
});

/**
 * Fetch one pack asset with the caller's own bearer token.
 *
 * The asset routes are authenticated (`queue.view`), so the bytes are read
 * through `fetch` and handed to the player as `blob:` object URLs. Nothing is
 * cached to disk and nothing is written server-side.
 *
 * @param {string} path validated asset path (see `voice-pack-audition.js`)
 * @returns {Promise<Blob>}
 */
async function readAssetBlob(path) {
  const token = getToken();
  const response = await fetch(path, token
    ? { headers: { Authorization: 'Bearer ' + token } }
    : {});
  if (!response.ok) {
    throw Object.assign(new Error('asset_unavailable'), { status: response.status });
  }
  return response.blob();
}

/**
 * Own one adapter + player + controller for the lifetime of the page.
 * @returns {{state: object, announce: Function, activate: Function, cancel: Function}}
 */
export function useQueueAnnouncements() {
  const [state, setState] = React.useState(INITIAL_STATE);
  // O-P3A6-1: why the published pack was or was not used. Held separately from
  // the audible state so the reason survives without becoming an error surface.
  const [packInfo, setPackInfo] = React.useState(INITIAL_PACK_INFO);
  // R-2 (decision O-1): the server's signed assertion of the facility's language,
  // held beside the audible state and handed to the delivery claim. It is not part
  // of `state` because the controller neither speaks with it nor decides from it —
  // it is evidence about *this* configuration read, kept until the pack is loaded
  // again. `''` until the server answers, and `''` when it answers without one.
  const [languageAttestation, setLanguageAttestation] = React.useState('');
  const controllerRef = React.useRef(null);

  React.useEffect(() => {
    // O-P3A6-14: the *facility's* language decides what is spoken, not the
    // operator's interface locale. The locale is only the pre-read default — the
    // value used until the terminal has read its configuration, and the honest
    // fallback when that read is refused — while the authoritative language comes
    // from `GET /api/v1/orgs/{id}/announcement-pack`, which resolves it
    // server-side (`voice_pack_policy.resolve_config`). No request carries a
    // language, so a client cannot choose or override it.
    const localeLanguage = getLocale() === 'en' ? 'en' : 'bn';
    let language = localeLanguage;

    // QUE-006: prerecorded playback is the primary mechanism. The pack is read
    // from the installed catalogue; until it arrives the player reports
    // "pending", never a substituted mechanism.
    let pack = null;
    // P3-2 / A-6: a published organisation or platform pack serves its audio
    // from an authenticated route, so its bytes are held as object URLs and the
    // player resolves a segment's `src` through them. The map is replaced when
    // the pack loads, which is why the factory reads it through a closure.
    let assetUrls = new Map();
    let releaseAssets = null;
    let disposed = false;
    const player = createPrerecordedPlayer({
      packProvider: () => pack,
      audioFactory: createAssetAudioFactory(() => assetUrls),
    });
    const adapter = createSpeechSynthesisAdapter();
    // A speech adapter is still required by the controller: browser speech is
    // the documented alternative transport, chosen explicitly by configuration.
    const controller = createAnnouncementController({ adapter, player, language });
    controllerRef.current = controller;
    const unsubscribe = controller.subscribe(setState);
    controller.start();
    setState(controller.getState());

    const loadPack = async () => {
      // The shipped catalogue is the built-in draft pack: the fallback of last
      // resort, and the only source that works with no session at all. It is
      // language-neutral — one manifest carrying both locales, with every
      // segment id prefixed `<lang>.` — so it is fetched once and *described* for
      // whichever language turns out to be in force (O-P3A6-14).
      let catalogue = null;
      try {
        const response = await fetch('/audio/manifest.json', { cache: 'force-cache' });
        if (response.ok) catalogue = await response.json();
      } catch (err) {
        // Offline or missing catalogue: the panel says so instead of speaking
        // with a different voice or a different language.
      }
      if (disposed) return;
      const builtinFor = (lang) => (catalogue ? {
        id: 'platform.' + lang + '.draft.v1',
        language: lang,
        version: 1,
        scope: 'platform',
        source: 'builtin',
        status: 'draft',
        basePath: '/audio',
        manifest: catalogue,
      } : null);
      let builtin = builtinFor(language);

      // P3-2 / A-6: prefer the pack this organisation has *published*, selected
      // by the same precedence rule the configuration screen shows (W3). Any
      // refusal — no organisation, no published pack, unreadable manifest,
      // unusable audio — returns the built-in pack and the reason is not shown
      // as an error, because a terminal that cannot read its own configuration
      // is still a working terminal.
      //
      // O-P3A6-1: the read is the narrow `GET .../announcement-pack`, which asks
      // for `queue.view` — the capability every queue-operating role holds. It
      // used to ask for the configuration *screen* route, which is gated on
      // `org.read` and therefore refused a `branch_admin`, a `receptionist`, a
      // `doctor` and an `assistant`; the panel additionally pre-checked
      // `can('org.read')` and so never issued the request at all, which made the
      // facility's published pack inaudible and mislabelled it as "no
      // organisation".
      const user = getUser();
      const organizationId = (user && user.organization_id) || '';
      let published = {
        pack: builtin,
        urls: new Map(),
        source: 'builtin',
        status: 0,
        // `no_organization` means exactly one thing here: this session carries no
        // tenant, so there is nothing to ask about. A tenant that exists but
        // whose read was skipped is reported as `no_request`, never as missing.
        reason: organizationId ? PACK_REASON.NO_REQUEST : PACK_REASON.NO_ORGANIZATION,
        revoke: null,
        // R-2: no assertion until the server answers. The delivery claim sends
        // `''` in that case, and the record says why instead of guessing.
        attestation: '',
      };
      if (builtin && organizationId) {
        published = await loadPublishedPack({
          organizationId,
          // The pre-read default only; the loader answers with the language the
          // server resolved, and that value wins below (O-P3A6-14).
          language,
          builtin,
          requestJson: (path) => apiFetch(path),
          requestBlob: readAssetBlob,
          createObjectURL: (blob) => URL.createObjectURL(blob),
          revokeObjectURL: (url) => URL.revokeObjectURL(url),
        });
        if (disposed) {
          if (published.revoke) published.revoke();
          return;
        }
      }

      // O-P3A6-14: the loader reports the language the *server* resolved. Adopt it
      // before the pack is described or announced, so the built-in fallback, the
      // spoken language and the delivery claim all agree with the facility's
      // configuration rather than with this browser's locale. An absent or
      // unsupported value leaves the pre-read default in place.
      if (published.language === 'en' || published.language === 'bn') {
        language = published.language;
      }

      if (published.pack && published.source !== 'builtin') {
        // A published pack: already resolved by the same precedence rule, so it
        // is used as it came back and never re-resolved as a "builtin" source.
        pack = published.pack;
        assetUrls = published.urls || new Map();
        releaseAssets = published.revoke || null;
      } else if (builtin) {
        // The shipped catalogue is the built-in draft pack. Selection still goes
        // through the precedence resolver so an organisation override (W3) only
        // ever has to supply configuration, not a new code path.
        //
        // Re-described for the language in force: the catalogue carries both
        // locales and the segment ids are `<lang>.…`, so this is the facility's
        // language being selected, never one language standing in for another.
        builtin = builtinFor(language);
        const resolved = resolveAnnouncementConfig({ builtin: { [language]: builtin } });
        pack = resolved.packs[language] || null;
      }
      // O-P3A6-1: keep *why* — never discard it. The reason is a diagnostic read
      // by the panel's data attributes (and available to any caller of this hook);
      // it is not rendered as an error, because a fallback is not a failure.
      setPackInfo({
        reason: published.reason || '',
        source: published.source || 'builtin',
        status: typeof published.status === 'number' ? published.status : 0,
      });
      // R-2 (decision O-1): keep the assertion the server returned beside the
      // language, and hand it to the delivery claim. The terminal relays it and
      // never builds one: the queue service records the language *this* proves,
      // not the one this browser says it spoke.
      setLanguageAttestation(
        typeof published.attestation === 'string' ? published.attestation : '');
      // O-P3A6-14: the controller speaks and claims in the facility's language —
      // the delivery claim reads `language: state.language`, so switching here is
      // what makes the announced language, the played clips and the recorded
      // delivery consistent.
      controller.setLanguage(language);
      controller.refresh();
    };
    loadPack();

    return () => {
      disposed = true;
      unsubscribe();
      controller.dispose();
      adapter.dispose();
      player.dispose();
      // An object URL holds its bytes until it is released, so a page that was
      // left open on a published pack does not leak the whole catalogue.
      if (releaseAssets) releaseAssets();
      assetUrls = new Map();
      controllerRef.current = null;
    };
  }, []);

  const announce = React.useCallback(
    (payload, opts) => (controllerRef.current
      ? controllerRef.current.announce(payload, opts)
      : Promise.resolve({ status: 'unavailable' })),
    []
  );
  const activate = React.useCallback(
    () => (controllerRef.current
      ? controllerRef.current.activate()
      : Promise.resolve({ status: 'unavailable' })),
    []
  );
  const cancel = React.useCallback(
    () => { if (controllerRef.current) controllerRef.current.cancel(); },
    []
  );

  return { state, announce, activate, cancel, packInfo, languageAttestation };
}

function badgeClass(state) {
  if (!state.enabled) return 'badge';
  if (state.capability === 'ready' && state.activation === ACTIVATION.GRANTED) return 'badge badge-active';
  if (state.capability === 'unsupported' || state.capability === 'no_voice') return 'badge badge-inactive';
  if (state.activation === ACTIVATION.BLOCKED) return 'badge badge-inactive';
  return 'badge badge-warn';
}

function statusLabel(state) {
  if (!state.enabled) return t('announceAudioOff');
  if (state.capability === 'unsupported') return t('announceAudioUnsupported');
  if (state.capability === 'no_voice') {
    return state.transport === 'prerecorded' ? t('announcePackMissing') : t('announceNoVoice');
  }
  if (state.capability === 'pending_voices') return t('announceAudioPending');
  if (state.activation === ACTIVATION.BLOCKED) return t('announceAudioBlocked');
  if (state.activation !== ACTIVATION.GRANTED) return t('announceAudioOff');
  return t('announceAudioReady');
}

function outcomeLabel(last) {
  if (!last) return '';
  // D-6 (2026-11-22): a finished playback is `completed`; a sentence that
  // started and was stopped is `interrupted`. An interrupted sentence did begin,
  // so it reads as a failed playback rather than as "not played".
  if (last.status === 'completed') return t('announceLastSpoken');
  if (last.status === 'duplicate') return t('announceLastDuplicate');
  if (last.status === 'failed' || last.status === 'interrupted') return t('announceLastFailed');
  return t('announceLastSkipped');
}

/**
 * QUE-006 / W2 — how the *delivery claim* ended, when it is worth saying.
 *
 * A claim that another terminal won, or that the server refused, is not an error:
 * the call is being announced somewhere, or it is no longer the current call.
 * It is reported as a quiet note so an operator watching a second screen knows
 * why their terminal stayed silent. A stale or already-seen event says nothing.
 *
 * The note is deliberately *not* an error: the three reasons below are all
 * "someone else is handling this call", which the operator cannot fix.
 */
function deliveryNote(delivery) {
  if (!delivery || delivery.status !== 'skipped') return '';
  const reason = delivery.reason || '';
  if (reason === 'duplicate_event' || reason === 'not_owner' || reason === 'claim_rejected') {
    return t('announceElsewhere');
  }
  return '';
}

/**
 * @param {{controller: {state: object, activate: Function}, canAnnounce: boolean,
 *          delivery?: object}} props
 */
export default function QueueAnnouncements({ controller, canAnnounce, delivery }) {
  const [mounted, setMounted] = React.useState(false);
  React.useEffect(() => { setMounted(true); }, []);

  const state = (controller && controller.state) || INITIAL_STATE;
  if (!mounted) return null;

  // DR-SCOPE-01: the activation control is now **always** rendered for a caller
  // who may announce, and its state is decided in one place
  // (`lib/announcements/activation-control.js`).  It used to disappear whenever
  // any one condition failed — an unsupported browser, a pending voice list, or
  // audio already enabled — which left the operator with no control and no
  // explanation, and is why the live review reported "no audio activation
  // control" on a page that had one.  Pressing it *is* the user gesture that
  // satisfies the browser's autoplay rule; it calls the announcement controller
  // and nothing else, so enabling audio cannot grant a queue permission.
  const control = activationControl(state, !!canAnnounce);
  // O-P3A6-1: the loader's own account of why this pack is in force.
  const packInfo = (controller && controller.packInfo) || INITIAL_PACK_INFO;

  return (
    <div className="card" role="status" aria-live="polite">
      <div className="flex items-center justify-between flex-wrap" style={{ gap: 8 }}>
        <div>
          <strong>{t('announcements')}</strong>{' '}
          <span className={badgeClass(state)}>{statusLabel(state)}</span>
          {state.voiceFallback && <span className="muted"> · {t('announceVoiceFallback')}</span>}
        </div>
        {control.visible && (
          <button
            type="button"
            className={'btn btn-sm' + (control.mode === 'on' ? ' btn-outline' : '')}
            data-testid="audio-activation"
            data-audio-mode={control.mode}
            aria-pressed={control.mode === 'on'}
            disabled={control.disabled}
            onClick={() => { if (control.actionable) controller.activate(); }}>
            {t(control.labelKey)}
          </button>
        )}
      </div>
      {control.hintKey && <p className="muted">{t(control.hintKey)}</p>}
      {/* P3-2 / A-6: which pack is actually speaking. It reads
          `platform.<lang>.draft.v1` until a published pack is in force, and the
          organisation's or platform's published id once it is, so an operator
          can tell at a glance what their terminal will say.
          O-P3A6-1 adds `data-pack-reason` / `data-pack-source`: why that pack is
          the one in force. They are attributes, not sentences — an authorization
          fallback must stay invisible to a patient while remaining inspectable
          by whoever is diagnosing the terminal. */}
      {state.packId && (
        <p className="muted" data-testid="announce-pack"
           data-pack-reason={(packInfo.reason || '')}
           data-pack-source={(packInfo.source || '')}>
          {t('announcePackInForce')}: {state.packId}
        </p>
      )}
      {state.capability === 'no_voice' && (
        <p className="muted">
          {state.transport === 'prerecorded' ? t('announcePackHint') : t('announceNoVoiceHint')}
        </p>
      )}
      {(state.capability === 'unsupported' || state.capability === 'no_voice'
        || state.activation === ACTIVATION.BLOCKED) && (
        <p className="muted">{t('announceNeverBlocks')}</p>
      )}
      {state.last && (
        <p className="muted">
          {t('announceLast')}: {outcomeLabel(state.last)}
          {state.last.text ? ' — “' + state.last.text + '”' : ''}
        </p>
      )}
      {deliveryNote(delivery) && (
        <p className="muted">{deliveryNote(delivery)}</p>
      )}
    </div>
  );
}
