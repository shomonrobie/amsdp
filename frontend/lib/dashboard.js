/* Dashboard rules (MP-22) — the parts that are decisions rather than markup.
 *
 * The screen itself is JSX and this project ships no DOM renderer, so anything
 * that decides *what the dashboard offers* lives here where it can be asserted:
 * which branches the selector may list, which quick actions a role is offered,
 * how a query string is built, and how an audit event becomes a readable row.
 *
 * **None of it is an authorization boundary.** Every figure on the dashboard
 * comes from `/api/v1/dashboard/today`, which derives the tenant and the branch
 * from the token: a branch user who forges `branch_id` in the URL gets the
 * server's non-disclosing 404, not another branch's numbers. Filtering the
 * selector here is a courtesy that avoids offering a choice that will fail.
 */

/** Roles whose reach is the whole organization, so every branch is selectable. */
export const BRANCH_WIDE_ROLES = Object.freeze(['org_admin', 'super_admin']);

/** Roles that live in the queue rather than in scheduling or registration. */
export const QUEUE_ROLES = Object.freeze([
  'doctor', 'assistant', 'floor_assistant', 'doctor_assistant',
]);

export function mayChooseAnyBranch(user) {
  const role = String((user && user.role) || '');
  return BRANCH_WIDE_ROLES.includes(role);
}

/**
 * The branches this user may pick from.
 *
 * A branch-scoped user is offered their own branch only — and if the roster does
 * not contain it (an archived branch, or a stale roster) the list is empty rather
 * than silently falling back to "all", which is how a selector ends up offering
 * a tenant's entire tree to a front-desk user.
 */
export function selectableBranches(branches, user) {
  const rows = (Array.isArray(branches) ? branches : [])
    .filter((b) => b && (b.status || 'active') === 'active');
  if (mayChooseAnyBranch(user)) return rows;
  const own = String((user && user.branch_id) || '');
  if (!own) return [];
  return rows.filter((b) => String(b.id) === own);
}

/**
 * The scope the dashboard opens on (O-DRW03-2, Product Owner approval 2026-12-04).
 *
 * An **organization-wide** role opens on the whole organization: every branch of
 * the tenant the token belongs to, not the single branch the session happens to
 * carry.  That is the defect the live run measured — `org_admin`'s tiles read
 * **0** while the organization held **30** appointments that day, because the
 * screen sent the header's branch and the server honestly answered for it.  The
 * organization is now the default, and a branch is an explicit choice.
 *
 * Every other role keeps exactly the branch rule it had (`getActiveBranch()` —
 * the branch the fresh token carries, or the one the doctor switched to), so the
 * doctor's branch picker and every branch-scoped restriction are untouched.
 * Returning `''` is not "no filter": the server narrows a branch-scoped caller to
 * its own branch when none is named (`appt_filters.scoped_branch_id`), so nothing
 * here can widen what a receptionist may read.
 */
export function defaultBranchScope(user, activeBranch) {
  if (mayChooseAnyBranch(user)) return '';
  const saved = String(activeBranch || '');
  if (saved) return saved;
  return String((user && user.branch_id) || '');
}

/**
 * The branch selector's options.
 *
 * The organization-wide choice (`id: ''`) is offered only to a role the server
 * would actually answer organization-wide for.  A branch-scoped user gets their
 * own branch and nothing else — a blank option would be a choice the server
 * silently narrows back to their branch, which reads as a broken "all branches".
 */
export function scopeOptions(branches, user) {
  const rows = (Array.isArray(branches) ? branches : [])
    .map((b) => ({ id: String((b && b.id) || ''), name: String((b && (b.name || b.id)) || '') }))
    .filter((b) => b.id);
  if (!mayChooseAnyBranch(user)) return rows;
  return [{ id: '', name: '', organization: true }].concat(rows);
}

/**
 * What the figures on screen actually cover, as a label the page can render.
 *
 * The **server's** answer wins: `payload.scoped_branch_id` (and its companion
 * `payload.scope`) is what the counts were computed for, so a stale client value
 * can never mislabel a response.  Three honest outcomes:
 *
 *  * `organization` — an organization-wide principal, every branch of the tenant;
 *  * `branch` — one named branch (the roster supplies its name);
 *  * `none` — a branch-scoped principal with no branch of its own: the server
 *    read nothing, and the screen says so instead of implying "all branches".
 */
export function scopeSummary({ user, branchId, branches, payload } = {}) {
  const rows = Array.isArray(branches) ? branches : [];
  const nameOf = (id) => {
    const found = rows.find((b) => String((b && b.id) || '') === String(id));
    return String((found && (found.name || found.id)) || '') || String(id || '');
  };
  const serverScoped = payload && typeof payload.scoped_branch_id === 'string'
    ? payload.scoped_branch_id
    : null;
  const effective = serverScoped !== null ? String(serverScoped) : String(branchId || '');
  if (effective) {
    return { kind: 'branch', branchId: effective, name: nameOf(effective), labelKey: '' };
  }
  if (mayChooseAnyBranch(user)) {
    return { kind: 'organization', branchId: '', name: '', labelKey: 'scopeOrganization' };
  }
  return { kind: 'none', branchId: '', name: '', labelKey: 'branchNone' };
}

/**
 * Navigation shortcuts. They are links, not authority: every target page and
 * every write behind it enforces its own permission, so the only question here
 * is which surfaces are worth one click for this role.
 */
export function quickActionsFor(user) {
  const role = String((user && user.role) || '');
  const all = [
    { href: '/appointments/new', key: 'newAppointment' },
    { href: '/queue', key: 'queue' },
    { href: '/patients', key: 'patients' },
    { href: '/schedules', key: 'schedules' },
  ];
  if (QUEUE_ROLES.includes(role)) {
    return all.filter((a) => a.key === 'queue' || a.key === 'newAppointment');
  }
  return all;
}

/** `/api/v1/dashboard/today?branch_id=…&date=…`, omitting what was not chosen. */
export function dashboardQuery({ branchId, date } = {}) {
  const parts = [];
  if (branchId) parts.push('branch_id=' + encodeURIComponent(branchId));
  if (date) parts.push('date=' + encodeURIComponent(date));
  return parts.length ? '?' + parts.join('&') : '';
}

/** `/api/v1/dashboard/audit?…` for the recent-activity panel. */
export function activityQuery({ branchId, limit } = {}) {
  const parts = ['limit=' + encodeURIComponent(String(limit || 8))];
  if (branchId) parts.push('branch_id=' + encodeURIComponent(branchId));
  return '?' + parts.join('&');
}

/** Actions worth naming in the panel; anything else renders as its own slug. */
export const ACTIVITY_LABELS = Object.freeze({
  'appointment.created': 'newAppointment',
  'appointment.cancelled': 'cancelledT',
  'appointment.rescheduled': 'rescheduledT',
  'appointment.status_change': 'status',
  'queue.enqueue': 'queue',
  'queue.call': 'queue',
  'queue.recall': 'queue',
  'queue.complete': 'completedT',
  'doctor.create': 'doctor',
  'staff.user.create': 'staffT',
  'schedule.updated': 'schedules',
});

/**
 * One audit event as a displayable row.
 *
 * `labelKey` is an i18n key when the action is one we have words for, and the
 * raw action otherwise — an unknown event is shown as itself rather than
 * dropped, because a dashboard that hides activity is worse than one that shows
 * an untranslated action name.
 */
export function activityRow(event) {
  const action = String((event && event.action) || '');
  return {
    action,
    labelKey: ACTIVITY_LABELS[action] || '',
    actor: String((event && event.actor_id) || ''),
    role: String((event && event.actor_role) || ''),
    target: String((event && event.target_id) || ''),
    when: String((event && event.timestamp) || ''),
  };
}

export function activityRows(events) {
  return (Array.isArray(events) ? events : []).map(activityRow);
}

/**
 * The queue figures the dashboard displays (DR-SCOPE-02).
 *
 * Q-2 established that the dashboard answers two different questions — live queue
 * entries and appointment records in `IN_QUEUE` — and that neither may stand in
 * for the other.  The live finding on 2026-12-03 was the same mistake one level
 * down: the tile labelled **Waiting** read `queue_length`, which is *every* live
 * entry (waiting, called, in consultation, skipped), so one waiting and one called
 * entry displayed as "2 waiting" beside a queue page that showed them by name.
 *
 * `today.queue` is now a per-status breakdown computed server-side
 * (`common.queue_view.status_counts`), and this function is the client's reading
 * of it:
 *
 *  * `waiting` — status `waiting` only.  The only figure labelled "Waiting";
 *  * `called`, `inConsultation`, `skipped` — shown by name, never merged;
 *  * `active` — the four above: the board's population, labelled as such;
 *  * `completed` — consultations finished today (never part of `active`).
 *
 * A payload without the breakdown (an older backend) falls back to
 * `queue_length` for `active` and reports `waiting` as unknown-by-zero rather than
 * re-labelling the active total — showing a number under a name it does not have
 * is the defect, so the honest answer is zero until the server says otherwise.
 */
export function queueFigures(today) {
  const q = (today && today.queue) || null;
  const count = (key) => Math.max(0, Number(q && q[key]) || 0);
  const waiting = count('waiting');
  const called = count('called');
  const inConsultation = count('in_consultation');
  const skipped = count('skipped');
  const completed = count('completed');
  const active = q ? (Number.isFinite(Number(q.active))
    ? Math.max(0, Number(q.active))
    : waiting + called + inConsultation + skipped)
    : Math.max(0, Number(today && today.queue_length) || 0);
  return { waiting, called, inConsultation, skipped, completed, active };
}

/** A doctor's share of the day, for the queue panel. */
export function perDoctorRows(today, doctorNames) {
  const rows = (today && Array.isArray(today.per_doctor)) ? today.per_doctor : [];
  const names = doctorNames || {};
  return rows
    .map((r) => ({
      doctorId: String(r.doctor_id || ''),
      name: names[String(r.doctor_id || '')] || String(r.doctor_id || ''),
      count: Number(r.count) || 0,
    }))
    .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
}
