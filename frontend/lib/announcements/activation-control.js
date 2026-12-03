/* The queue page's audio activation control (DR-SCOPE-01).
 *
 * The finding was "the Queue page does not offer an audio activation control" —
 * and the live screenshot agreed, because the control that existed was rendered
 * only when *every* condition held at once:
 *
 *   canAnnounce && state.supported && state.enabled && activation !== GRANTED
 *
 * So before the first gesture on a browser whose capability was still `pending`
 * there was no button at all, and on an unsupported browser there was neither a
 * button nor an explanation.  The requested label — অডিও চালু করুন — existed in
 * the dictionary (`enableAudio`) but could be hidden for the whole session.
 *
 * This module decides what the control shows, in one place, so the page renders a
 * single always-present element with an honest state:
 *
 *   * `action`   — the operator can press it, and pressing it is the user gesture
 *                  that unlocks playback (browser autoplay rules);
 *   * `on`       — already unlocked; the control is shown as enabled and inert;
 *   * `blocked`  — the browser refused; another press is the way to retry;
 *   * `off`      — announcements are disabled by configuration for this facility;
 *   * `unsupported` — this browser cannot speak and there is no pack to play.
 *
 * Enabling audio grants nothing: it calls the announcement controller, never a
 * queue endpoint, and every queue action keeps its own capability check.
 */
import { ACTIVATION } from './controller.js';

export const ACTIVATION_MODES = Object.freeze({
  ACTION: 'action',
  ON: 'on',
  BLOCKED: 'blocked',
  OFF: 'off',
  UNSUPPORTED: 'unsupported',
  PENDING: 'pending',
});

/**
 * @param {object} state the controller state (`useQueueAnnouncements`)
 * @param {boolean} canAnnounce the caller holds `queue.manage` or `queue.consult`
 * @returns {{visible: boolean, mode: string, disabled: boolean, actionable: boolean,
 *            labelKey: string, stateKey: string, hintKey: string}}
 */
export function activationControl(state, canAnnounce) {
  const s = state || {};
  if (!canAnnounce) {
    // No capability, no control: a role that may not announce is not offered a
    // button the controller would refuse.  The server decides that capability.
    return {
      visible: false, mode: ACTIVATION_MODES.UNSUPPORTED, disabled: true,
      actionable: false, labelKey: 'enableAudio', stateKey: 'announceAudioOff',
      hintKey: '',
    };
  }
  const granted = s.activation === ACTIVATION.GRANTED;
  if (s.enabled === false) {
    return {
      visible: true, mode: ACTIVATION_MODES.OFF, disabled: true, actionable: false,
      labelKey: 'enableAudio', stateKey: 'announceAudioOff',
      hintKey: 'announceAudioDisabledHint',
    };
  }
  if (s.supported === false && s.capability !== 'pending_voices') {
    return {
      visible: true, mode: ACTIVATION_MODES.UNSUPPORTED, disabled: true,
      actionable: false, labelKey: 'enableAudio',
      stateKey: 'announceAudioUnsupported', hintKey: 'announceAudioUnsupportedHint',
    };
  }
  if (s.capability === 'pending_voices') {
    // The voice list (or the installed pack) has not arrived yet.  The control is
    // present and pressable: pressing it is still a valid user gesture, and the
    // controller keeps it for the first sentence it can speak.
    return {
      visible: true, mode: ACTIVATION_MODES.PENDING, disabled: false,
      actionable: true, labelKey: 'enableAudio', stateKey: 'announceAudioPending',
      hintKey: 'announceActivationHint',
    };
  }
  if (granted) {
    return {
      visible: true, mode: ACTIVATION_MODES.ON, disabled: true, actionable: false,
      labelKey: 'audioEnabledLabel', stateKey: 'announceAudioReady', hintKey: '',
    };
  }
  if (s.activation === ACTIVATION.BLOCKED) {
    return {
      visible: true, mode: ACTIVATION_MODES.BLOCKED, disabled: false,
      actionable: true, labelKey: 'enableAudio', stateKey: 'announceAudioBlocked',
      hintKey: 'announceAudioBlockedHint',
    };
  }
  if (s.capability === 'no_voice') {
    return {
      visible: true, mode: ACTIVATION_MODES.UNSUPPORTED, disabled: true,
      actionable: false, labelKey: 'enableAudio', stateKey: 'announceAudioUnsupported',
      hintKey: 'announceNoVoiceHint',
    };
  }
  return {
    visible: true, mode: ACTIVATION_MODES.ACTION, disabled: false, actionable: true,
    labelKey: 'enableAudio', stateKey: 'announceAudioOff',
    hintKey: 'announceActivationHint',
  };
}
