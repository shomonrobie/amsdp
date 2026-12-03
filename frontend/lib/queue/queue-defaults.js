/* Queue-page defaults (DR-SCOPE-01) — the parts that are decisions, not markup.
 *
 * The live finding: Dr Anwar opened the queue page and saw an empty board.  Three
 * separate reasons stacked up, and only one of them was the demo data:
 *
 *  1. the page opened with **no doctor selected** (`docId` starts empty), so it
 *     requested nothing and showed the same empty state as a genuinely quiet day;
 *  2. the date came from `new Date().toISOString()`, i.e. the *browser's UTC day*.
 *     Between 00:00 and 06:00 in Dhaka that is yesterday, so a live queue would
 *     have read as empty (the same defect class as MP-44/Q-1, which moved every
 *     other "today" onto the facility's calendar);
 *  3. the doctor picker offered **every doctor in the organization**, so the only
 *     way to reach his own board was to know which row was his — and picking
 *     anyone else is refused by the server anyway (`can_access_doctor`), which
 *     looks exactly like an empty queue.
 *
 * These helpers decide 1-3.  None of them is an authorization boundary: the queue
 * API enforces the doctor scope itself (`queuing/main.py::get_queue`) and answers
 * a foreign doctor with a non-disclosing 404.  This module only stops the screen
 * from opening on the wrong board, the wrong day, or an unexplained blank table.
 */

/** Roles whose whole queue reach is the doctor(s) they are assigned to. */
export const QUEUE_CONFINED_ROLES = Object.freeze(['doctor', 'assistant']);

function text(value) {
  return value == null ? '' : String(value);
}

/** The signed-in user's own doctor record, or ''. */
export function ownDoctorId(user) {
  return text(user && user.doctor_id);
}

/**
 * The doctor ids a confined role may read, or `null` when no confinement applies.
 *
 * Mirrors `AuthContext.doctor_scope()` on the server: `null` for a role with no
 * doctor confinement, `[]` for a doctor/assistant with **no** assignment (fail
 * closed — the server answers 403 and this picks nothing), otherwise the list.
 * `doctor_id` is the legacy single assignment and is used only to fill a list the
 * session did not carry, never to widen one.
 */
export function confinedDoctorIds(user) {
  const role = text(user && user.role);
  if (!QUEUE_CONFINED_ROLES.includes(role)) return null;
  const listed = Array.isArray(user && user.doctor_ids)
    ? user.doctor_ids.map(text).filter(Boolean) : [];
  if (listed.length) return listed;
  const own = ownDoctorId(user);
  return own ? [own] : [];
}

/** The doctor the page should open on: the caller's own, never somebody else. */
export function defaultQueueDoctor(user) {
  const ids = confinedDoctorIds(user);
  return ids && ids.length ? ids[0] : '';
}

/** The doctors the picker may offer — the assigned ones for a confined role. */
export function queueDoctorOptions(doctors, user) {
  const rows = (Array.isArray(doctors) ? doctors : []).filter((d) => d && d.id);
  const ids = confinedDoctorIds(user);
  if (ids === null) return rows;
  return rows.filter((d) => ids.includes(text(d.id)));
}

/**
 * The day the board should show.
 *
 * A day the operator chose always wins.  Otherwise the **facility's** day, as the
 * server reports it (`facility_today`), and only as a last resort the browser's
 * date — never the other way round, or a UTC browser shows the wrong day for six
 * hours every night.
 */
export function resolveQueueDay({ chosen, facilityToday, today } = {}) {
  if (text(chosen)) return text(chosen);
  if (text(facilityToday)) return text(facilityToday);
  return text(today);
}

/**
 * What the empty board should say.  An empty table is three different facts and
 * the screen must not present them as one.
 */
export function queueEmptyHintKey({ doctorId, loading, canLoad } = {}) {
  if (loading) return 'loading';
  if (!text(doctorId)) return canLoad === false ? 'queueNoDoctorAccess' : 'queuePickDoctor';
  return 'queueEmptyToday';
}
