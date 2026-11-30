/* MP-17 / W4.3 — the doctor mobile-number duplicate policy screen's rules.
 *
 * BR §9.6 makes a doctor's mobile number unique inside an organization. BR §9.7
 * lets **only** the platform administrator relax that — the allowance is an
 * exception the facility is *given*, not one it can grant itself. The API
 * already implements exactly that (`backend/doctor/profile.py`):
 *
 *   GET   /api/v1/orgs/{org_id}/doctor-mobile-policy   `doctor.manage`
 *   PATCH /api/v1/orgs/{org_id}/doctor-mobile-policy   `org.manage` + `platform.admin`
 *
 * This module holds the client half so it can be asserted without a browser:
 *
 *  * how the server's answer is read (`readView`) — a missing, corrupt or
 *    non-boolean value reads as *unique*, exactly like `get_doctor_mobile_policy`
 *    in `backend/common/config.py`, so the screen can never display a looser rule
 *    than the server enforces;
 *  * what the PATCH body may contain (`buildUpdate`) — the one field and nothing
 *    else: no organization id, no actor, no `updated_at`, all of which the server
 *    derives from the token and the clock;
 *  * who may change it (`mayChangePolicy`) — the same two conditions the route
 *    applies, so the screen does not offer a control that is certain to 403;
 *  * when nothing has changed (`isDirty`), so a no-op save writes no audit row.
 *
 * The screen mirrors the server but never replaces it: the server re-checks and
 * answers 403/422, and the screen shows what it said.
 */
import { can, hasPermission } from '../auth.js';

/** BR §9.6's default, the same value `DEFAULT_DOCTOR_MOBILE_POLICY` holds. */
export const DEFAULT_ALLOW_DUPLICATE = false;

/** The two settings, in the order BR §9.6/§9.7 present them. */
export const POLICY_OPTIONS = Object.freeze([
  Object.freeze({ value: false, labelKey: 'dmUnique', hintKey: 'dmUniqueHint' }),
  Object.freeze({ value: true, labelKey: 'dmAllow', hintKey: 'dmAllowHint' }),
]);

/** `GET|PATCH /api/v1/orgs/{org_id}/doctor-mobile-policy`. */
export function policyPath(orgId) {
  return '/api/v1/orgs/' + encodeURIComponent(orgId) + '/doctor-mobile-policy';
}

function text(value) {
  return typeof value === 'string' ? value : '';
}

/**
 * Normalise the server's view.
 *
 * `{organization_id, doctor_mobile_policy: {allow_duplicate_mobile, ...}}` comes
 * back from both methods. Only a real `true` turns the allowance on: `"yes"`,
 * `1`, `"false"`, a list or a non-object block all read as *unique*, mirroring
 * `get_doctor_mobile_policy`, which type-checks the block for the same reason —
 * a corrupt configuration must never be read as permission.
 */
export function readView(payload) {
  const source = payload && typeof payload === 'object' ? payload : {};
  const raw = source.doctor_mobile_policy;
  const block = raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
  return {
    orgId: text(source.organization_id),
    allowDuplicateMobile: block.allow_duplicate_mobile === true,
    // Present only after a PATCH; the GET does not report them.
    updatedAt: text(block.updated_at),
    updatedBy: text(block.updated_by),
  };
}

/** The editable copy of a view. */
export function draftFrom(view) {
  return { allowDuplicateMobile: !!(view && view.allowDuplicateMobile === true) };
}

/**
 * The fields that differ from the server's answer — changed fields only, so a
 * save that changes nothing does not write an audit row for doing nothing.
 */
export function pendingChanges(view, draft) {
  const next = draft && typeof draft.allowDuplicateMobile === 'boolean'
    ? draft.allowDuplicateMobile : null;
  const current = !!(view && view.allowDuplicateMobile === true);
  if (next === null || next === current) return {};
  return { allow_duplicate_mobile: next };
}

/** Whether the save button means anything. */
export function isDirty(view, draft) {
  return Object.keys(pendingChanges(view, draft)).length > 0;
}

/**
 * The PATCH body, or the reason there is none.
 *
 * A draft that is not a boolean is refused here (`dmInvalid`) rather than sent:
 * the server's `Optional[bool]` would coerce or reject it, and either way the
 * operator would not learn which control was wrong.
 */
export function buildUpdate(view, draft) {
  const next = draft && typeof draft.allowDuplicateMobile === 'boolean'
    ? draft.allowDuplicateMobile : null;
  if (next === null) return { ok: false, error: 'dmInvalid' };
  const changes = pendingChanges(view, draft);
  if (!Object.keys(changes).length) return { ok: false, error: 'dmNoChanges' };
  return { ok: true, body: changes };
}

/** The explanation shown beside a choice. */
export function optionHintKey(value) {
  return value === true ? 'dmAllowHint' : 'dmUniqueHint';
}

/**
 * `platform.admin` — the capability `AuthContext.is_super_admin` derives from
 * (`backend/common/auth.py`, Q-1). Reading the capability rather than comparing
 * a role string is what keeps this mirror honest if the matrix changes.
 */
export function isPlatformAdmin(user) {
  return can('platform.admin', user);
}

/** The GET's capability: whoever registers doctors needs to know the rule. */
export function mayReadPolicy(user) {
  return hasPermission(user, 'doctor.manage');
}

/** The PATCH's two conditions, in the route's order. */
export function mayChangePolicy(user) {
  return can('org.manage', user) && can('platform.admin', user);
}

/**
 * Why the controls are disabled, as an i18n key — or `''` when they are not.
 *
 * Two different refusals, two different sentences: a reader without
 * `doctor.manage` may not even see the rule, while a facility administrator may
 * see it and still not be allowed to change it (BR §9.7).
 */
export function noticeKeyFor(user) {
  if (!mayReadPolicy(user)) return 'dmNoAccess';
  if (!mayChangePolicy(user)) return 'dmPlatformOnly';
  return '';
}
