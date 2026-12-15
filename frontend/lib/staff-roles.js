/* VS-04 — the client half of effective-dated role assignment. Pure functions.
 *
 * The screen must not be able to disagree with the server about three things,
 * and each is decided here rather than inside the JSX:
 *
 *   1. **What the instant means.**  The API takes an ISO instant; a
 *      ``<input type="datetime-local">`` produces a *naive* local string.  The
 *      conversion is explicit and names its zone — ``Asia/Dhaka``, UTC+06:00, no
 *      daylight saving — because a change that silently activates six hours early
 *      or late is precisely the failure `POB-10` exists to prevent.
 *   2. **Which roles may be granted.**  The ladder is mirrored from
 *      ``backend/common/permissions.py::ROLE_HIERARCHY`` and pinned by the test,
 *      so the screen cannot offer a grant the server answers ``403``.
 *   3. **What "scheduled" means.**  An assignment whose instant has not arrived is
 *      shown as scheduled and *not* as the person's current role — the browser
 *      never promotes a row by looking at the clock, because the server does not.
 */

/** The roles this slice assigns — the mirror of `identity.staff_admin.OPERATIONAL_ROLES`. */
export const OPERATIONAL_ROLES = Object.freeze([
  'receptionist', 'branch_admin', 'assistant', 'doctor',
  'floor_assistant', 'doctor_assistant',
]);

/** The ladder, mirroring `ROLE_HIERARCHY`. Pinned against the Python by the test. */
export const ROLE_LEVEL = Object.freeze({
  assistant: 1, floor_assistant: 1, doctor_assistant: 1, doctor: 2,
  receptionist: 3, branch_admin: 4, org_admin: 5, super_admin: 6,
});

/** The translation key for each assignment state. */
export const ASSIGNMENT_STATUS_KEYS = Object.freeze({
  scheduled: 'roleScheduled',
  active: 'roleActive',
  ended: 'roleEnded',
  cancelled: 'roleCancelled',
});

/** Bangladesh has observed no daylight saving since 2009. */
export const DHAKA_OFFSET_MINUTES = 360;
export const DHAKA_LABEL = 'Asia/Dhaka';

export function roleLevel(role) {
  return ROLE_LEVEL[role] || 0;
}

/** Mirror of `common.permissions.can_grant_role`: never at or above your own. */
export function canGrantRole(grantorRole, targetRole) {
  if (grantorRole === 'super_admin') return true;
  return roleLevel(targetRole) > 0 && roleLevel(targetRole) < roleLevel(grantorRole);
}

/** `"2026-12-14T09:00"` (Dhaka wall time) → `"2026-12-14T03:00:00.000Z"`. */
export function dhakaLocalToIso(value) {
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(
    (value || '').trim());
  if (!match) return null;
  const [, y, mo, d, h, mi, s] = match;
  const utcMillis = Date.UTC(
    Number(y), Number(mo) - 1, Number(d), Number(h), Number(mi), Number(s || 0),
  ) - DHAKA_OFFSET_MINUTES * 60 * 1000;
  return new Date(utcMillis).toISOString();
}

/** The inverse, for prefilling the picker: ISO instant → Dhaka wall time. */
export function isoToDhakaLocal(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return '';
  const shifted = new Date(date.getTime() + DHAKA_OFFSET_MINUTES * 60 * 1000);
  return shifted.toISOString().slice(0, 16);
}

/** A human reading of an instant, always naming the zone it means. */
export function formatEffective(iso, locale = 'en') {
  if (!iso) return '';
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return '';
  const tag = locale === 'bn' ? 'bn-BD' : 'en-GB';
  const text = date.toLocaleString(tag, {
    timeZone: DHAKA_LABEL, dateStyle: 'medium', timeStyle: 'short',
  });
  return `${text} (${DHAKA_LABEL})`;
}

/** The next scheduled change, or null.  Never returns an active row. */
export function nextChange(assignments = []) {
  const scheduled = assignments
    .filter((row) => row.status === 'scheduled')
    .sort((a, b) => String(a.effective_from).localeCompare(String(b.effective_from)));
  return scheduled.length ? scheduled[0] : null;
}

/** What the person holds *now* according to the server's settled rows. */
export function currentAssignment(assignments = []) {
  return assignments.find((row) => row.status === 'active') || null;
}

/** May this assignment be withdrawn?  `O-VS04FU01-7` — a Cancel control is
 *  offered on a `scheduled` row **only**.
 *
 *  An `active` role is ended by a scheduled successor, never cancelled early
 *  (`O-VS04FU01-6`), and a row that has already ended or been cancelled cannot
 *  be cancelled again.  This is the client-side mirror of the server's rule in
 *  `identity.staff_admin.cancel_role_assignment` (409 for any non-`scheduled`
 *  row); the route re-checks it, so hiding the control is convenience, never
 *  the boundary.
 */
export function canCancelAssignment(row) {
  return Boolean(row && row.status === 'scheduled');
}

/** The cancel act: `POST /api/v1/staff/users/{user_id}/role-assignments/{id}/cancel`. */
export function cancelPath(userId, assignmentId) {
  return `/api/v1/staff/users/${userId}/role-assignments/${assignmentId}/cancel`;
}

/** Client-side guard before a request the server would refuse.
 *
 *  One problem per field: an unknown role is reported as unknown, not as "above
 *  your level", because the second sentence would send an administrator looking
 *  for a permission they may in fact hold.
 */
export function validateChange({ role, grantorRole }) {
  if (!role) return [{ field: 'role', key: 'roleRequired' }];
  if (roleLevel(role) === 0) return [{ field: 'role', key: 'roleUnknown' }];
  if (grantorRole && !canGrantRole(grantorRole, role)) {
    return [{ field: 'role', key: 'roleTooHigh' }];
  }
  return [];
}
