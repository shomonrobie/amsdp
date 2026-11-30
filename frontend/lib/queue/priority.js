/* MP-09 / BR §28 — the staff half of priority management.
 *
 * The server owns the decision: it validates the reason, decides whether the
 * facility's policy moves the row, writes the position history and the audit
 * trail, and refuses anything it does not approve. This module only holds what
 * the screen needs so it can be asserted without a browser:
 *
 *  * which action a row offers (`priorityActionFor`) — the button is a
 *    convenience, never an authorisation;
 *  * the bounded reason rule (`priorityBody`), mirrored from
 *    `backend/queuing/priority.py` so an operator is not made to wait for a
 *    round trip to learn that a reason is too short;
 *  * the facility policy captions (`policyChoices`, `policyHintKey`), which the
 *    settings screen renders from the server's own value.
 *
 * The reason bounds are duplicated here on purpose: they are a *usability* copy
 * of a server rule, and the server re-checks them on every request. If the two
 * ever disagree, the server is right and the screen shows its 422.
 */

/** The server's approved actions; there is no severity scale (BR §28.5). */
export const PRIORITY_ACTIONS = Object.freeze(['assign', 'remove']);

/** BR §28.6 — the facility decides whether the flag reorders the queue. */
export const PRIORITY_POLICIES = Object.freeze(['front_of_queue', 'flag_only']);

/** Mirrors `common.config.DEFAULT_PRIORITY_POLICY`. */
export const DEFAULT_PRIORITY_POLICY = 'front_of_queue';

/** Mirrors `queuing.priority.MIN_REASON_LENGTH` / `MAX_REASON_LENGTH`. */
export const MIN_REASON = 3;
export const MAX_REASON = 200;

/** `POST /api/v1/queue/{entry_id}/priority`. */
export function priorityPath(entryId) {
  return '/api/v1/queue/' + encodeURIComponent(entryId) + '/priority';
}

/** Is this row carrying the flag? Tolerates both payload shapes. */
export function isPrioritised(row) {
  if (!row || typeof row !== 'object') return false;
  if (typeof row.priority === 'boolean') return row.priority;
  return Number(row.priority_level) > 0;
}

/** The action the row's single toggle offers. */
export function priorityActionFor(row) {
  return isPrioritised(row) ? 'remove' : 'assign';
}

/** The caption key for the row's toggle. */
export function priorityToggleKey(row) {
  return isPrioritised(row) ? 'priorityRemove' : 'priorityAssign';
}

/** The dialog body key for the row's toggle. */
export function priorityMessageKey(row) {
  return isPrioritised(row) ? 'priorityMsgRemove' : 'priorityMsgAssign';
}

/** The dialog title key for the row's toggle. */
export function priorityTitleKey(row) {
  return isPrioritised(row) ? 'priorityTitleRemove' : 'priorityTitleAssign';
}

/** The staff-facing reason a row was prioritised (empty when it was not). */
export function priorityReason(row) {
  return row && typeof row.priority_reason === 'string'
    ? row.priority_reason.trim() : '';
}

/**
 * Validate a reason and build the request body.
 *
 * Returns `{ok: true, body}` or `{ok: false, error}` where `error` is an i18n
 * key. The rules are the server's: required, 3–200 characters, one line.
 */
export function priorityBody(row, reason) {
  const action = priorityActionFor(row);
  const text = typeof reason === 'string' ? reason : '';
  if (/[\r\n\t]/.test(text)) return { ok: false, error: 'priorityReasonOneLine' };
  const trimmed = text.trim();
  if (!trimmed) return { ok: false, error: 'priorityReasonRequired' };
  if (trimmed.length < MIN_REASON) return { ok: false, error: 'priorityReasonShort' };
  if (trimmed.length > MAX_REASON) return { ok: false, error: 'priorityReasonLong' };
  return { ok: true, body: { action, reason: trimmed } };
}

/** The facility policy in force, from the server's view or its settings screen. */
export function readPriorityPolicy(source) {
  const value = source && typeof source === 'object' ? source.priority_policy : '';
  return PRIORITY_POLICIES.includes(value) ? value : DEFAULT_PRIORITY_POLICY;
}

/** The two approved policies, each with the caption and hint keys the screen uses. */
export function policyChoices() {
  return PRIORITY_POLICIES.map((value) => ({
    value,
    labelKey: value === 'flag_only' ? 'priorityFlagOnly' : 'priorityFrontOfQueue',
    hintKey: value === 'flag_only' ? 'priorityHintFlagOnly' : 'priorityHintFront',
  }));
}
