/* The branch context a screen reads, and the one act that changes it.
 *
 * DR-WORK-03.  A session works in **one** branch: the token carries it, and every
 * backend read takes its scope from that claim (`.clinerules` §3 — the principal's
 * branch is derived from the authenticated token, never from the request body).
 * This module is the client's side of that rule and nothing more:
 *
 *  - `branchState` says whether the picker is offered at all (no branch, one
 *    branch, or several) — the *server* decided which branches are in the list;
 *  - `activeBranchId` resolves which of them the screens should query, preferring
 *    the branch the session already holds so a display default can never disagree
 *    with the token;
 *  - `overviewRows` normalises the read-only all-branches payload so a table cannot
 *    render `undefined`, and keeps each branch's figures separate;
 *  - `branchLabel` is the one label a branch picker shows — the name, then the code
 *    the facility assigned, so two branches that share a name stay distinguishable
 *    (O-DPICK1-4);
 *  - `switchPayload` is the request body of the branch-selection act, which the
 *    server re-validates against the permitted set before it re-issues a token.
 *
 * **None of it is an authorization boundary.**  A forged branch id is answered by
 * the server with the non-disclosing 404 the scope helpers give, and the switch
 * endpoint refuses a branch outside the permitted set; there is no client-side
 * filter anywhere in this file that a server does not also apply.
 */

/** Where the permitted set is read from (organization service). */
export const PERMITTED_BRANCHES_PATH = '/api/v1/me/branches';

/** The branch-selection act: re-issues the session token for one branch. */
export const BRANCH_SWITCH_PATH = '/api/v1/staff/session/branch';

/** The all-branches overview (appointment service) — read-only, counts only. */
export const BRANCH_OVERVIEW_PATH = '/api/v1/worklist/branches';

/** How many branches a principal may work in, as far as the UI cares. */
export const BRANCH_STATES = Object.freeze({
  none: 'none',      // no active assignment — say so, do not offer a picker
  single: 'single',  // one branch: no switching, no extra choice
  multi: 'multi',    // several: the picker is offered
});

/** `'none' | 'single' | 'multi'` for a permitted-branch list from the server. */
export function branchState(permitted) {
  const rows = Array.isArray(permitted) ? permitted : [];
  if (rows.length === 0) return BRANCH_STATES.none;
  return rows.length === 1 ? BRANCH_STATES.single : BRANCH_STATES.multi;
}

/**
 * O-DPICK1-4 — the branch label a picker shows: its **name**, then its **code**.
 *
 * A branch *name* is chosen by the facility and is not unique: two branches of one
 * organization may legitimately carry the same name (a renamed or re-created
 * branch, two "Main Branch" rows, a legacy row beside its replacement).  A name on
 * its own therefore cannot answer "which branch is this?" — the operator has to be
 * told something only one branch can have, and the one thing the catalogue already
 * holds is the **code** the facility itself assigned.
 *
 * Deliberate properties:
 *
 *  - **Name first.**  The code is added beside the name, never instead of it: the
 *    name is what a human recognises and what the bilingual interface already
 *    localises around ("Main Branch" / "প্রধান শাখা" is facility data, not a
 *    translated key, but the surrounding labels still are).
 *  - **Never invents an identifier.**  A row with no code renders its name alone; a
 *    row with no name renders its code, then its id.  Nothing here appends a
 *    truncated uuid, so a code-less catalogue looks exactly as it did before.
 *  - **Identical values are not repeated.**  A row whose code repeats its name
 *    renders once (`name === code`), which is what the seeded `Head Office` row and
 *    some imported rows look like.
 *  - **Display only.**  This is a label.  It is not consulted by any request, it
 *    cannot widen a permitted set, and the server re-validates every chosen branch
 *    (`.clinerules` §3 — the interface is never the safety boundary).
 *
 * The separator is `' · '` — a middle dot, not a word, so the string needs no
 * translation in either language and screen readers pause rather than read a
 * hyphenated code as one token.
 */
export const BRANCH_LABEL_SEPARATOR = ' · ';

/** `"Name · CODE"` for a branch row — name when there is no code, `''` for none. */
export function branchLabel(row) {
  const source = row || {};
  const name = String(source.name || '').trim();
  const code = String(source.code || '').trim();
  const id = String(source.id || '').trim();
  if (!name && !code) return id;
  if (!code) return name;
  if (!name) return code;
  if (code.toLowerCase() === name.toLowerCase()) return name;
  return name + BRANCH_LABEL_SEPARATOR + code;
}

/** The permitted branches as picker options — unnamed branches render their id. */
export function branchOptions(permitted) {
  const rows = Array.isArray(permitted) ? permitted : [];
  return rows
    .map((row) => ({
      id: String((row && row.id) || ''),
      name: String((row && (row.name || row.id)) || ''),
      code: String((row && row.code) || ''),
      isPrimary: !!(row && row.is_primary),
      isStaffBranch: !!(row && row.is_staff_branch),
      status: String((row && row.status) || ''),
    }))
    .filter((option) => option.id)
    .map((option) => ({ ...option, label: branchLabel(option) }));
}

/**
 * D-PICK-1 — is this branch row an *operating* branch?
 *
 * A branch is retired by setting `status` to `inactive`; it is never deleted, so
 * the shell can still read the row and say what happened to it.  A blank status is
 * read as operating, exactly as the backend's `branch_scope.is_operating_status`
 * reads it (rows that predate the status column were never explicitly retired).
 *
 * This is a **display** decision only.  What actually excludes a retired branch is
 * the permitted set the server publishes (`permitted_branches` filters on status),
 * and what actually refuses new work in one is the service-side guard.  Nothing
 * here is consulted by the server, and no client-side answer can widen either.
 */
export function branchIsOperating(row) {
  const status = String((row && row.status) || '').trim().toLowerCase();
  return status === '' || status === 'active';
}

/**
 * The branch the screens should query, from three facts the session already has.
 *
 * Order matters.  A value already saved is honoured only while it is still
 * permitted, and otherwise the branch the staff record holds wins — because that
 * is the branch the freshly issued token carries.  Returning `''` (rather than
 * picking something) is deliberate: the caller then either switches explicitly or
 * shows "no active branch", and no screen ever sends a `branch_id` the token does
 * not hold.
 */
export function activeBranchId(permitted, saved, staffBranch) {
  const ids = branchOptions(permitted).map((option) => option.id);
  const keep = String(saved || '');
  if (keep && ids.indexOf(keep) !== -1) return keep;
  const own = String(staffBranch || '');
  if (own && ids.indexOf(own) !== -1) return own;
  return '';
}

/** The branch to offer first when nothing is saved: the primary, else the first. */
export function defaultBranchId(permitted) {
  const options = branchOptions(permitted);
  const primary = options.find((option) => option.isPrimary);
  return (primary || options[0] || {}).id || '';
}

/** The body of the branch-selection request — one named branch, nothing else. */
export function switchPayload(branchId) {
  return { branch_id: String(branchId || '') };
}

/**
 * One branch of the overview, normalised: counts separate, never merged.
 *
 * `queueWaiting` is the branch's **own** waiting figure.  Adding two branches'
 * waiting counts is a figure, not a queue — nothing here ever combines entries,
 * and the payload carries no patient row to combine.
 */
export function overviewRow(row) {
  const source = row || {};
  const counts = source.counts || {};
  const queue = source.queue || {};
  const windows = Array.isArray(source.pending_windows) ? source.pending_windows : [];
  const windowCount = (days) => {
    const found = windows.find((w) => Number(w && w.days) === days);
    return Math.max(0, Number(found && found.count) || 0);
  };
  const number = (value) => Math.max(0, Number(value) || 0);
  return {
    branchId: String(source.branch_id || ''),
    name: String(source.branch_name || source.branch_id || ''),
    isPrimary: !!source.is_primary,
    isActive: !!source.is_active_branch,
    todayTotal: number(source.today_total),
    booked: number(counts.scheduled),
    confirmed: number(counts.confirmed),
    checkedIn: number(counts.checked_in),
    completed: number(counts.completed),
    cancelled: number(counts.cancelled),
    noShow: number(counts.no_show),
    queueWaiting: number(queue.waiting),
    queueCalled: number(queue.called),
    queueInConsultation: number(queue.in_consultation),
    pendingTotal: number(source.pending_total),
    pending7: windowCount(7),
    pending30: windowCount(30),
    pending90: windowCount(90),
    nextDate: String(source.next_appointment_date || ''),
  };
}

/** Every branch of the overview, in the order the server sent them. */
export function overviewRows(payload) {
  const rows = payload && Array.isArray(payload.branches) ? payload.branches : [];
  return rows.map(overviewRow);
}

/**
 * The totals the server published, zero-filled.
 *
 * These are **sums of figures**, and the payload says so (`actionable: false`):
 * no screen may treat them as one combined queue, because there is no such queue
 * in this product.
 */
export function overviewTotals(payload) {
  const totals = (payload && payload.totals) || {};
  const counts = totals.counts || {};
  const queue = totals.queue || {};
  const windows = Array.isArray(totals.pending_windows) ? totals.pending_windows : [];
  const windowCount = (days) => {
    const found = windows.find((w) => Number(w && w.days) === days);
    return Math.max(0, Number(found && found.count) || 0);
  };
  const number = (value) => Math.max(0, Number(value) || 0);
  return {
    todayTotal: number(totals.today_total),
    booked: number(counts.scheduled),
    confirmed: number(counts.confirmed),
    checkedIn: number(counts.checked_in),
    completed: number(counts.completed),
    cancelled: number(counts.cancelled),
    noShow: number(counts.no_show),
    queueWaiting: number(queue.waiting),
    queueCalled: number(queue.called),
    queueInConsultation: number(queue.in_consultation),
    pendingTotal: number(totals.pending_total),
    pending7: windowCount(7),
    pending30: windowCount(30),
    pending90: windowCount(90),
  };
}

/** True when the overview is the read-only aggregate this screen renders. */
export function isReadOnly(payload) {
  return !!(payload && payload.read_only === true && payload.actionable === false);
}
