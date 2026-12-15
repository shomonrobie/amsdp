/* P-DRS-3 (owner decision, 2026-12-02) — the doctor directory's two modes.
 *
 * The Product Owner made the doctor directory **administrator-configurable**:
 *
 *   `own_profile_only`            DEFAULT — a doctor sees only their own record;
 *   `branch_directory_read_only`  a doctor also sees a read-only directory of the
 *                                doctors assigned to their own branch.
 *
 * `backend/organization/doctor_directory_config.py` owns `GET|PUT
 * /api/v1/orgs/{org_id}/doctor-directory-config` (`PUT` needs `org.manage`), and
 * `backend/doctor/directory.py` enforces the mode on the doctor service. This
 * module holds the client half so it can be asserted without a browser:
 *
 *  * how the server's answer is read (`readView`) — an unknown or malformed
 *    visibility reads as the **default**, exactly like
 *    `common.doctor_directory.get_doctor_directory_config`, so the screen can
 *    never display a looser rule than the server enforces;
 *  * what the `PUT` body may contain (`buildUpdate`) — the one field and nothing
 *    else; the organization, the actor and the timestamp are the server's;
 *  * who may change it (`mayChangeVisibility`) — `org.manage`, the capability the
 *    route requires, so no control is offered that is certain to 403;
 *  * what a doctor and an assistant are told (`bannerKey`), because a widening
 *    nobody can see is as bad as one nobody can control;
 *  * how a redacted number is rendered (`mobileHidden`, `mobileLabelKey`) — the
 *    server blanks `mobile` and sets `mobile_visible: false`; the screen says
 *    *why* rather than showing an empty cell that looks like missing data.
 *
 * The screen mirrors the server and never replaces it: every request is
 * re-checked server-side, and a refusal is shown with the API's own message.
 */
import { can } from '../auth.js';

/** Only the doctor's own record is inside the directory (the default). */
export const OWN_PROFILE_ONLY = 'own_profile_only';
/** The doctor's own record, plus a read-only view of their own branch. */
export const BRANCH_DIRECTORY_READ_ONLY = 'branch_directory_read_only';

/** What an organization with no stored setting behaves as. */
export const DEFAULT_VISIBILITY = OWN_PROFILE_ONLY;

/** The closed set of approved modes, in the order the screen offers them. */
export const VISIBILITY_MODES = Object.freeze([
  OWN_PROFILE_ONLY, BRANCH_DIRECTORY_READ_ONLY,
]);

/** Each mode with the strings that explain it. */
export const VISIBILITY_CHOICES = Object.freeze([
  Object.freeze({
    value: OWN_PROFILE_ONLY, labelKey: 'ddOwnOnly', hintKey: 'ddOwnOnlyHint',
  }),
  Object.freeze({
    value: BRANCH_DIRECTORY_READ_ONLY, labelKey: 'ddBranch',
    hintKey: 'ddBranchHint',
  }),
]);

/** `GET|PUT /api/v1/orgs/{org_id}/doctor-directory-config`. */
export function configPath(orgId) {
  return '/api/v1/orgs/' + encodeURIComponent(orgId)
    + '/doctor-directory-config';
}

function text(value) {
  return typeof value === 'string' ? value : '';
}

/**
 * Normalise the server's view.
 *
 * Only an exact, approved mode is taken; anything else reads as the default, for
 * the same reason the server does it — a corrupt configuration must never be
 * read as permission. `stored` distinguishes "an administrator chose this" from
 * "nobody has chosen anything yet", which is what the provenance line reports.
 */
export function readView(payload) {
  const source = payload && typeof payload === 'object' ? payload : {};
  const visibility = VISIBILITY_MODES.includes(source.visibility)
    ? source.visibility : DEFAULT_VISIBILITY;
  const allowed = Array.isArray(source.allowed_modes)
    ? source.allowed_modes.filter((m) => VISIBILITY_MODES.includes(m))
    : [];
  const updatedAt = text(source.updated_at);
  return {
    orgId: text(source.organization_id),
    visibility,
    defaultVisibility: VISIBILITY_MODES.includes(source.default_visibility)
      ? source.default_visibility : DEFAULT_VISIBILITY,
    branchDirectory: visibility === BRANCH_DIRECTORY_READ_ONLY,
    allowed: allowed.length ? allowed : [...VISIBILITY_MODES],
    updatedAt,
    updatedBy: text(source.updated_by),
    // Provenance exists only after a save, so it is the honest test for "chosen".
    stored: updatedAt !== '',
  };
}

/** The options this organization may choose from, each with its label keys. */
export function visibilityChoices(view) {
  const allowed = view && Array.isArray(view.allowed) ? view.allowed : VISIBILITY_MODES;
  return VISIBILITY_CHOICES.filter((c) => allowed.includes(c.value));
}

/** The editable copy of a view. */
export function draftFrom(view) {
  return {
    visibility: VISIBILITY_MODES.includes(view && view.visibility)
      ? view.visibility : DEFAULT_VISIBILITY,
  };
}

/** The changed field, or `{}` — a save that changes nothing writes no audit row. */
export function pendingChanges(view, draft) {
  const current = VISIBILITY_MODES.includes(view && view.visibility)
    ? view.visibility : DEFAULT_VISIBILITY;
  const next = draft && draft.visibility;
  if (!VISIBILITY_MODES.includes(next) || next === current) return {};
  return { visibility: next };
}

/** Whether the save button means anything. */
export function isDirty(view, draft) {
  return Object.keys(pendingChanges(view, draft)).length > 0;
}

/**
 * The `PUT` body, or the reason there is none.
 *
 * A draft naming a mode outside the approved set is refused here (`ddInvalid`)
 * rather than sent: the server answers 422, and the operator would not learn
 * which control was wrong.
 */
export function buildUpdate(view, draft) {
  const next = draft && draft.visibility;
  if (!VISIBILITY_MODES.includes(next)) return { ok: false, error: 'ddInvalid' };
  const body = pendingChanges(view, draft);
  if (!Object.keys(body).length) return { ok: false, error: 'ddNoChanges' };
  return { ok: true, body };
}

/**
 * `org.manage` — the capability the `PUT` route requires.
 *
 * Read from the permission mirror rather than a role string, so this stays honest
 * if the matrix changes (`lib/auth.js` mirrors `backend/common/permissions.py`;
 * a doctor, an assistant, a receptionist and a branch administrator do not hold
 * it).
 */
export function mayChangeVisibility(user) {
  return can('org.manage', user);
}

/** Why the controls are disabled, as an i18n key — or `''`. */
export function noticeKeyFor(user) {
  return mayChangeVisibility(user) ? '' : 'ddReadOnly';
}

/**
 * What a clinical role should be told about the directory it can see — or `''`.
 *
 * A doctor is told which mode is in force, because it changes what the screen
 * contains; an assistant is told that their reach is their assigned doctor,
 * because that is deliberate and unaffected by the setting (P-DRS-3). Every
 * other role gets no banner: for the front desk and administrators the directory
 * is simply their job.
 */
export function bannerKey(role, view) {
  if (role === 'doctor') {
    return view && view.branchDirectory ? 'ddDoctorBranchNotice'
      : 'ddDoctorOwnNotice';
  }
  if (role === 'assistant' || role === 'floor_assistant'
    || role === 'doctor_assistant') return 'ddAssistantNotice';
  return '';
}

/** True when the caller reads this directory without being able to change it. */
export function isReadOnlyDirectory(role) {
  return role === 'doctor' || role === 'assistant'
    || role === 'floor_assistant' || role === 'doctor_assistant';
}

/**
 * True when the server deliberately removed this entry's mobile number.
 *
 * The flag, not the empty string, is the signal: a doctor whose number simply
 * was not recorded must not read as "withheld", and a withheld number must not
 * read as "missing data".
 */
export function mobileHidden(doctor) {
  return !!doctor && doctor.mobile_visible === false;
}

/** The caption a redacted number is rendered with — `''` when it is visible. */
export function mobileLabelKey(doctor) {
  return mobileHidden(doctor) ? 'ddMobileHidden' : '';
}
