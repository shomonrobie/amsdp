/* AMSDP shared auth/session utilities. */
export function getUser() {
  if (typeof window === 'undefined') return {};
  try { return JSON.parse(sessionStorage.getItem('amsdp_user') || '{}'); }
  catch (e) { return {}; }
}

export function getToken() {
  if (typeof window === 'undefined') return '';
  return sessionStorage.getItem('amsdp_token') || '';
}

export function isAuthenticated() {
  return !!getUser().id;
}

/* The client-side mirror of `backend/common/permissions.py::PERMISSIONS`.
 *
 * It exists so the interface can hide what the server would refuse — it is never
 * the boundary.  It is therefore kept *identical* to the server matrix, entry for
 * entry: a screen that asks `can('org.read')` must get the same answer the route
 * would give, or the menu lies in one direction or the other.  The MP-04
 * voice-pack screen is exactly that case: it was gated on `org.read`, which this
 * mirror withheld from `org_admin` while the server granted it, so the one role
 * that may configure a facility's voice saw a permission refusal.
 *
 * `tests/permissions-mirror.test.mjs` parses the Python matrix and fails when the
 * two drift, so the next divergence is caught here rather than in a browser.
 */
export const ROLE_PERMISSIONS = Object.freeze({
  super_admin: Object.freeze([
    // platform administration, this role only (Q-1)
    'platform.admin', 'platform.cross_org',
    'org.create', 'org.read', 'org.manage',
    'branch.read', 'branch.manage',
    'facility.read', 'facility.manage',
    'symptom.read', 'symptom.manage',
    'staff.read', 'staff.manage', 'audit.read',
    // clinic capability namespaces, no wider than the server grants
    'patient.*', 'doctor.*', 'schedule.*', 'appointment.*', 'queue.*',
  ]),
  org_admin: Object.freeze([
    // POB-29 (2026-12-11) — WPA-1 finding F-1: provisioning a tenant is a
    // **platform-level** act.  `org.create` is no longer a grant of `org_admin`
    // and `organization/main.py::create_org` decides on `platform.admin`, so the
    // mirror must withhold it here too or the menu lies. Kept identical to
    // `backend/common/permissions.py`, which `permissions-mirror.test.mjs`
    // enforces in both directions.
    // POB-30 / WPA-1 F-2.4 (VS-01 criterion 1) — the branch directory now
    // declares `branch.read` on the server, and the tenant administrator must
    // hold it or it loses a branch list it can read today. Kept identical to
    // `backend/common/permissions.py`, which `permissions-mirror.test.mjs`
    // enforces in both directions.
    'org.read', 'org.manage', 'branch.read', 'branch.manage',
    'facility.read', 'facility.manage',
    'symptom.read', 'symptom.manage',
    'staff.read', 'staff.manage',
    'patient.read', 'patient.search', 'patient.create', 'patient.update',
    'doctor.*', 'schedule.*', 'appointment.*', 'queue.*', 'audit.read',
  ]),
  branch_admin: Object.freeze([
    // D-PO-VS02-01 / `POB-32` (2026-12-13) — VS-02 `VT-OPEN-1`: a **Branch
    // Administrator administers its own branch**, so the write half of the
    // branch capability moves into the mirror with it.  It opens rename,
    // re-address, retire and restore on `PATCH /api/v1/branches/{id}` — and the
    // server confines it to the branch in the token (`require_branch_access`
    // after the row is loaded → non-disclosing 404 for any other).  It does
    // **not** open branch creation: creating a branch is organization-wide and
    // `pages/branches.js` gates that button on `isOrganizationWide`, mirroring
    // `POST /api/v1/branches`.
    // `POB-34` (2026-12-14) — VS-04 `VT-OPEN-3`: the same role also **manages
    // its own branch's staff**, so `staff.manage` joins the mirror.  The server
    // confines every staff route to the token's branch (invitation and role
    // assignment via `_branch_for`, the roster and the row reads by branch), and
    // keeps capability *grants* at organization authority.  `org.manage` and
    // every platform capability stay withheld.  Kept identical to
    // `backend/common/permissions.py`, which `permissions-mirror.test.mjs`
    // enforces in both directions.
    'branch.read', 'branch.manage',
    'facility.read', 'facility.manage', 'staff.read', 'staff.manage',
    'symptom.read', 'symptom.manage',
    'patient.read', 'patient.search', 'patient.create', 'patient.update',
    'doctor.*', 'schedule.*', 'appointment.*', 'queue.*', 'audit.read',
  ]),
  receptionist: Object.freeze([
    'patient.create', 'patient.read', 'patient.search',
    'facility.read', 'symptom.read',
    // POB-30 / WPA-1 F-2.4 — every operating picker lists the organization's
    // branches, so the front desk holds the read. No `branch.manage`: nothing
    // here lets it create, edit or retire a branch.
    'branch.read',
    'appointment.create', 'appointment.read', 'appointment.modify',
    'appointment.check_in', 'appointment.create_unscheduled',
    'queue.view', 'queue.reorder', 'queue.checkin', 'queue.manage',
    'queue.recover', 'queue.reposition',
    // AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1: the front desk publishes a
    // doctor's clinic sessions for its **own** branch and nothing else — no
    // `schedule.manage`, so no edit, no retire, no hours change.  Kept identical
    // to `backend/common/permissions.py`, which `permissions-mirror.test.mjs`
    // enforces in both directions.
    'schedule.session.create',
    // WPA-1 F-2.3 (VS-01 criterion 1) — the ten scheduling **reads** now declare
    // `schedule.read`, and the front desk holds it: the booking form reads a
    // doctor's schedule and its available slots before it writes an appointment.
    // Least privilege is preserved in the direction that matters — the grant
    // carries no `schedule.manage` (no edit, no retire, no hours, no leave, no
    // branch assignment) and no `schedule.approve`, so the front desk reads
    // schedules and decides nothing about them. Kept identical to
    // `backend/common/permissions.py`, which `permissions-mirror.test.mjs`
    // enforces in both directions.
    'schedule.read',
    // WPA-1 F-5 (VS-01 criterion 1) — the five doctor directory reads now declare
    // `doctor.read`, and the front desk holds it: the booking form loads the
    // doctor it is booking into. The grant is a read and carries no
    // `doctor.manage`, so the front desk sees the directory and curates nothing.
    // Kept identical to `backend/common/permissions.py`, which
    // `permissions-mirror.test.mjs` enforces in both directions.
    'doctor.read',
  ]),
  doctor: Object.freeze([
    'patient.read', 'patient.search', 'facility.read', 'symptom.read',
    // POB-30 / WPA-1 F-2.4 — a doctor works in one or more branches; the
    // directory read that offers them is confined to the token's organization
    // by the server's `require_org_access`.
    'branch.read',
    // WPA-1 F-5: a doctor reaches their own record through the same five reads;
    // `doctor/directory.py` confines it to `own_profile_only` by default, so this
    // is a profile read, not a directory.
    'doctor.read',
    'schedule.read', 'appointment.read', 'queue.view', 'queue.consult',
    // DR-WORK-04: filing a leave/availability request is its own capability, so
    // a doctor gains it without gaining `schedule.manage`. Reviewing
    // (`schedule.approve`) stays with the administrative roles.
    'schedule.request',
    'appointment.create', 'appointment.check_in', 'appointment.create_unscheduled',
    'queue.recover', 'queue.reposition',
  ]),
  // VS-05 (`POB-06`…`POB-08`) — the two distinct assisting roles.  Kept
  // identical to `backend/common/permissions.py` entry for entry, which
  // `tests/permissions-mirror.test.mjs` enforces in both directions.  Neither
  // holds a clinical-record capability (`patient.clinical.*` is not in any
  // role's list); `doctor.read` is the read-only directory capability the
  // worklist resolves its in-scope doctor through, confined by `doctor_scope`.
  floor_assistant: Object.freeze([
    'patient.read', 'patient.search', 'facility.read', 'symptom.read',
    'branch.read', 'doctor.read', 'schedule.read',
    'appointment.read', 'appointment.check_in',
    'appointment.create_unscheduled',
    'queue.view', 'queue.reorder', 'queue.checkin', 'queue.recover',
  ]),
  doctor_assistant: Object.freeze([
    'patient.read', 'patient.search', 'facility.read', 'symptom.read',
    'branch.read', 'doctor.read', 'schedule.read',
    'appointment.read', 'appointment.check_in',
    'queue.view', 'queue.recover',
  ]),
  assistant: Object.freeze([
    'patient.read', 'patient.search', 'facility.read', 'symptom.read',
    // POB-30 / WPA-1 F-2.4 — the worklist and day view open on a branch, so an
    // assistant reads the branch directory for its own organization. The
    // `assigned_doctor_ids` scope that confines the worklist is server-side.
    'branch.read',
    // WPA-1 F-5: the worklist resolves the assigned doctor's record through the
    // same reads; the scope stays `assigned_doctor_ids`, which the server applies.
    'doctor.read',
    'appointment.read', 'queue.view', 'appointment.check_in',
  ]),
});

/**
 * Does *user* hold *perm*?  Pure, so a test can compare it with the server matrix
 * without a browser session.
 */
export function hasPermission(user, perm) {
  const role = (user && user.role) || '';
  // VS-05 (`POB-05`) — the mirror of `AuthContext.has_capability`: when the
  // organisation has disabled reception, a receptionist is offered nothing.
  // `reception_enabled` is carried on the login payload; absent (older
  // payloads, or any other role) means the setting does not withhold anything.
  // This only stops the interface offering what the server refuses.
  if (role === 'receptionist' && user && user.reception_enabled === false) return false;
  const perms = ROLE_PERMISSIONS[role];
  if (!perms) return false;
  return perms.some((p) => perm === p
    || (p.endsWith('.*') && perm.startsWith(p.slice(0, -1))));
}

export function can(perm, user) {
  return hasPermission(user || getUser(), perm);
}

/* D-PO-VS02-01 / `POB-32` (2026-12-13) — VS-02 `VT-OPEN-1`: a Branch
 * Administrator now holds `branch.manage`, but *only for its own branch*.
 *
 * The mirror therefore needs to answer two questions it could not before:
 *
 * 1. *Is this caller organization-wide?* — the screen counterpart of
 *    `common.auth.AuthContext.is_organization_wide` (`org_admin`,
 *    `super_admin`, `platform.cross_org`).  Used for branch **creation**, which
 *    adds a branch to the organization and so has no branch to be confined to;
 *    `POST /api/v1/branches` refuses a branch-scoped caller.
 * 2. *May this caller manage this row?* — `branch.manage` **and** scope.  The
 *    server is still the boundary (`require_branch_access` answers a
 *    non-disclosing 404 for another branch); this only stops the screen from
 *    offering a button whose request would be refused — DR-SCOPE-01's rule,
 *    applied to the first role that holds a scoped write.
 */
const ORGANIZATION_WIDE_ROLES = Object.freeze(['super_admin', 'org_admin']);

export function isOrganizationWide(user) {
  const u = user || getUser();
  return ORGANIZATION_WIDE_ROLES.includes((u && u.role) || '');
}

export function canManageBranch(user, branch, ownBranchId) {
  const u = user || getUser();
  if (!hasPermission(u, 'branch.manage')) return false;
  // No row, no act — checked before the scope answer, so an organization-wide
  // caller is not reported as able to manage a branch that is not there.
  if (!branch || !branch.id) return false;
  if (isOrganizationWide(u)) return true;
  const own = ownBranchId === undefined
    ? getActiveBranch()
    : String(ownBranchId || '');
  return String(branch.id) === own;
}

export async function apiFetch(path, opts = {}) {
  const headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
  const token = getToken();
  if (token) headers.Authorization = 'Bearer ' + token;
  const res = await fetch(path, Object.assign({}, opts, { headers }));
  if (!res.ok) {
    let detail = res.statusText;
    try { const j = await res.json(); detail = j.detail || detail; } catch (e) { /* ignore */ }
    throw Object.assign(new Error(String(detail)), { status: res.status, body: detail });
  }
  return res.json();
}

export function getActiveBranch() {
  if (typeof window === 'undefined') return '';
  const u = getUser();
  const saved = sessionStorage.getItem('amsdp_branch');
  if (saved) return saved;
  return u.branch_id || '';
}

export function setActiveBranch(branchId) {
  if (typeof window === 'undefined') return;
  if (branchId) sessionStorage.setItem('amsdp_branch', branchId);
  else sessionStorage.removeItem('amsdp_branch');
}

/* D-PICK-4 — the *operating branch* a user last chose for the scheduling page.
 *
 * Deliberately a different key from `amsdp_branch`, and deliberately per user:
 *
 * - `amsdp_branch` is the session's branch context.  `AppShell.switchToBranch`
 *   changes it by asking the server to re-issue the token, which rescopes every
 *   screen.  Scheduling must be able to point at another operating branch
 *   without changing any other screen's scope, so it keeps its own key and
 *   never re-issues a token.
 * - The key carries the staff user id because one browser tab can be shared at a
 *   reception desk: without it, the next person to sign in during the same
 *   session would inherit their colleague's chosen branch.
 * - Storage access is wrapped in try/catch, like the queue display's device
 *   preference: private-mode or storage-denied browsing degrades to "no
 *   remembered branch" instead of throwing during render.
 */
const SCHEDULING_BRANCH_PREFIX = 'amsdp_scheduling_branch:';

function schedulingBranchKey(userId) {
  return SCHEDULING_BRANCH_PREFIX + String(userId || 'anonymous');
}

export function getSchedulingBranch(userId) {
  if (typeof window === 'undefined') return '';
  try {
    return sessionStorage.getItem(schedulingBranchKey(userId)) || '';
  } catch (e) {
    return '';
  }
}

export function setSchedulingBranch(userId, branchId) {
  if (typeof window === 'undefined') return;
  try {
    if (branchId) sessionStorage.setItem(schedulingBranchKey(userId), branchId);
    else sessionStorage.removeItem(schedulingBranchKey(userId));
  } catch (e) { /* storage unavailable: the page still works, it just forgets */ }
}

export function signOut() {
  sessionStorage.clear();
  if (typeof window !== 'undefined') window.location.href = '/login';
}