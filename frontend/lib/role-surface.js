/* VS-05 — one landing surface per operational role (Task List VS-05 P11).
 *
 * The three supporting roles are phone-first: each opens on the one surface
 * whose work it is — reception on the front desk, a floor assistant on the
 * floor queue, a doctor assistant on the assigned doctor's queue.  These are
 * the *decisions* (what each role lands on, and what is withheld when reception
 * is disabled); the page renders them, and none of it is an authorization
 * boundary — every target page and every write re-checks on the server.
 */

export const ROLE_SURFACES = Object.freeze({
  receptionist: Object.freeze({
    key: 'reception',
    titleKey: 'workspaceReception',
    links: Object.freeze([
      Object.freeze({ href: '/appointments', key: 'workspaceOpenAppointments' }),
      Object.freeze({ href: '/queue', key: 'workspaceOpenQueue' }),
    ]),
  }),
  floor_assistant: Object.freeze({
    key: 'floor_assistant',
    titleKey: 'roleFloorAssistant',
    links: Object.freeze([Object.freeze({ href: '/queue', key: 'workspaceOpenQueue' })]),
  }),
  doctor_assistant: Object.freeze({
    key: 'doctor_assistant',
    titleKey: 'roleDoctorAssistant',
    links: Object.freeze([Object.freeze({ href: '/queue', key: 'workspaceOpenQueue' })]),
  }),
  doctor: Object.freeze({
    key: 'doctor',
    titleKey: 'roleDoctor',
    links: Object.freeze([Object.freeze({ href: '/queue', key: 'workspaceOpenQueue' })]),
  }),
});

/**
 * The landing surface for *user*, or `null` for a role without one.
 *
 * `POB-05` / VS-05 criterion 1: when reception is disabled for the
 * organisation, a receptionist is offered **no** receptionist surface — the
 * plan carries an empty link list and the notice key, mirroring the server's
 * refusal (`AuthContext.has_capability`).  The server remains the boundary.
 */
export function landingFor(user) {
  const role = String((user && user.role) || '');
  const surface = ROLE_SURFACES[role] || null;
  if (!surface) return null;
  if (role === 'receptionist' && user && user.reception_enabled === false) {
    return {
      key: surface.key,
      titleKey: surface.titleKey,
      links: [],
      disabled: true,
      noticeKey: 'workspaceReceptionDisabled',
    };
  }
  return {
    key: surface.key,
    titleKey: surface.titleKey,
    links: surface.links.map((link) => ({ ...link })),
    disabled: false,
    noticeKey: '',
  };
}

/** Where a role is sent on arrival: its first surface link, else the dashboard. */
export function landingPathFor(user) {
  const surface = landingFor(user);
  if (surface && surface.links.length) return surface.links[0].href;
  return '/dashboard';
}
