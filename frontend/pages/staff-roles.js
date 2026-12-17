/* VS-04 — staff roles and effective-dated changes.
 *
 * One screen for the thing the slice promises (`P2`): choose a person, see the one
 * role they hold now, schedule the next one for a stated instant, and read back the
 * whole history of who held what, where, from when and until when.
 *
 * The browser is never the boundary.  The list is `staff.read`; the change is
 * `staff.manage` and is re-authorised server-side, including the role ladder
 * (`can_grant_role`) and the branch scope.  What this page adds is honesty:
 *
 *  * the effective instant is entered and shown **in Asia/Dhaka** and converted
 *    explicitly — a naive string that the browser silently read as local time
 *    would move a change by hours;
 *  * a scheduled change is labelled *scheduled*, never as the person's current
 *    role, because the server does not promote a row until its instant arrives;
 *  * a `409` means "this person already has an active role" and the page says so
 *    instead of pretending the request was accepted.
 */
import React, { useEffect, useState } from 'react';
import AppShell from '../components/AppShell';
import {
  ErrorAlert, PermissionDenied, RequireLogin, SuccessAlert,
} from '../components/ui/Alert';
import { getUser, apiFetch, can } from '../lib/auth';
import { t } from '../lib/i18n';
import { ROLE_KEYS } from '../lib/staff-policy';
import {
  ASSIGNMENT_STATUS_KEYS, OPERATIONAL_ROLES, canCancelAssignment,
  cancelPath, currentAssignment, dhakaLocalToIso, formatEffective,
  isoToDhakaLocal, nextChange, validateChange,
} from '../lib/staff-roles';

const cell = { padding: '0.35rem 0.5rem', borderBottom: '1px solid #eee', fontSize: '0.9rem' };
const label = { display: 'block', fontWeight: 'bold', marginTop: '0.6rem' };
const field = {
  width: '100%', padding: '0.5rem', border: '1px solid #767676',
  borderRadius: '4px', fontSize: '1rem', boxSizing: 'border-box',
};

function defaultInstant() {
  return isoToDhakaLocal(new Date(Date.now() + 60 * 60 * 1000).toISOString());
}

function StaffRolesBody({ user }) {
  const [staff, setStaff] = useState([]);
  const [selected, setSelected] = useState('');
  const [detail, setDetail] = useState(null);
  const [form, setForm] = useState({ role: '', effective: defaultInstant(), reason: '' });
  const [problems, setProblems] = useState([]);
  const [error, setError] = useState('');
  const [done, setDone] = useState('');
  const [busy, setBusy] = useState(false);
  const mayManage = can('staff.manage', user);

  useEffect(() => {
    apiFetch('/api/v1/staff/users')
      .then((rows) => setStaff(Array.isArray(rows) ? rows : []))
      .catch((err) => setError(String(err.message || err)));
  }, []);

  const load = (userId) => {
    if (!userId) return;
    setError('');
    setDone('');
    apiFetch(`/api/v1/staff/users/${userId}/role-assignments`)
      .then(setDetail)
      .catch((err) => setError(String(err.message || err)));
  };

  const submit = async (event) => {
    event.preventDefault();
    if (busy) return;
    const found = validateChange({ role: form.role, grantorRole: user.role });
    setProblems(found);
    if (found.length) return;
    const iso = dhakaLocalToIso(form.effective);
    if (!iso) {
      setError(t('roleEffectiveHint'));
      return;
    }
    setBusy(true);
    setError('');
    setDone('');
    try {
      await apiFetch(`/api/v1/staff/users/${selected}/role-assignments`, {
        method: 'POST',
        body: JSON.stringify({
          role: form.role, effective_from: iso, reason: form.reason,
        }),
      });
      setDone(t('roleScheduledDone'));
      setForm({ role: '', effective: defaultInstant(), reason: '' });
      load(selected);
    } catch (err) {
      setError(err.status === 409 ? t('roleConflict') : String(err.message || err));
    } finally {
      setBusy(false);
    }
  };

  const cancel = async (assignmentId) => {
    if (busy) return;
    setBusy(true);
    setError('');
    setDone('');
    try {
      await apiFetch(cancelPath(selected, assignmentId), {
        method: 'POST',
        body: JSON.stringify({}),
      });
      setDone(t('roleCancelledDone'));
      load(selected);
    } catch (err) {
      setError(err.status === 409 ? t('roleCancelConflict') : String(err.message || err));
    } finally {
      setBusy(false);
    }
  };

  const assignments = (detail && detail.assignments) || [];
  const history = (detail && detail.history) || [];
  const current = currentAssignment(assignments);
  const upcoming = nextChange(assignments);
  const problemFor = (name) => {
    const hit = problems.find((p) => p.field === name);
    return hit ? t(hit.key) : '';
  };

  return (
    <div style={{ maxWidth: '860px' }}>
      <h1 style={{ color: '#1a5c7a' }}>{t('roleTitle')}</h1>
      <p style={{ color: '#555' }}>{t('roleIntro')}</p>

      <label htmlFor="role-staff" style={label}>{t('roleStaff')}</label>
      <select id="role-staff" style={field} value={selected}
        onChange={(event) => { setSelected(event.target.value); load(event.target.value); }}>
        <option value="">—</option>
        {staff.map((person) => (
          <option key={person.id} value={person.id}>
            {person.display_name} · {t(ROLE_KEYS[person.role] || person.role)}
          </option>
        ))}
      </select>

      {error && <div style={{ marginTop: '0.75rem' }}><ErrorAlert>{error}</ErrorAlert></div>}
      {done && <div style={{ marginTop: '0.75rem' }}><SuccessAlert>{done}</SuccessAlert></div>}

      {detail && (
        <>
          <h2 style={{ fontSize: '1.1rem', marginTop: '1.25rem' }}>{t('roleCurrent')}</h2>
          <p style={{ margin: '0.25rem 0' }}>
            {current
              ? `${t(ROLE_KEYS[current.role] || current.role)} · ${t(ASSIGNMENT_STATUS_KEYS[current.status])} · ${formatEffective(current.effective_from, user.locale || 'en')}`
              : t('roleNoAssignments')}
          </p>
          {upcoming && (
            <p role="status" style={{ margin: '0.25rem 0', color: '#1a5c7a' }}>
              {t('roleScheduled')}: {t(ROLE_KEYS[upcoming.role] || upcoming.role)} ·{' '}
              {formatEffective(upcoming.effective_from, user.locale || 'en')}
            </p>
          )}

          {mayManage && (
            <form onSubmit={submit} style={{ marginTop: '1rem' }}>
              <label htmlFor="role-new" style={label}>{t('roleNewRole')}</label>
              <select id="role-new" style={field} value={form.role}
                aria-invalid={problemFor('role') ? 'true' : 'false'}
                onChange={(event) => setForm({ ...form, role: event.target.value })}>
                <option value="">{t('roleRequired')}</option>
                {OPERATIONAL_ROLES.map((role) => (
                  <option key={role} value={role}>{t(ROLE_KEYS[role] || role)}</option>
                ))}
              </select>
              {problemFor('role') && (
                <p role="alert" style={{ color: '#d32f2f', margin: '0.25rem 0 0', fontSize: '0.85rem' }}>
                  {problemFor('role')}
                </p>
              )}

              <label htmlFor="role-instant" style={label}>{t('roleEffective')}</label>
              <input id="role-instant" type="datetime-local" style={field}
                value={form.effective} aria-describedby="role-instant-hint"
                onChange={(event) => setForm({ ...form, effective: event.target.value })} />
              <p id="role-instant-hint" style={{ color: '#666', fontSize: '0.8rem', margin: '0.25rem 0 0' }}>
                {t('roleEffectiveHint')}
              </p>

              <label htmlFor="role-reason" style={label}>{t('roleReason')}</label>
              <input id="role-reason" type="text" style={field} value={form.reason}
                onChange={(event) => setForm({ ...form, reason: event.target.value })} />

              <button type="submit" disabled={busy || !selected} aria-busy={busy ? 'true' : 'false'}
                style={{
                  marginTop: '1rem', padding: '0.6rem 1.25rem', border: 'none',
                  borderRadius: '4px', color: '#fff', fontSize: '1rem',
                  background: busy ? '#9db7c4' : '#1a5c7a',
                  cursor: busy ? 'progress' : 'pointer',
                }}>
                {t('roleSchedule')}
              </button>
            </form>
          )}

          <h2 style={{ fontSize: '1.1rem', marginTop: '1.5rem' }}>{t('roleAssignmentsTitle')}</h2>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleNewRole')}</th>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleAction')}</th>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleEffective')}</th>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleCancel')}</th>
              </tr>
            </thead>
            <tbody>
              {assignments.map((row) => (
                <tr key={row.id}>
                  <td style={cell}>{t(ROLE_KEYS[row.role] || row.role)}</td>
                  <td style={cell}>{t(ASSIGNMENT_STATUS_KEYS[row.status] || row.status)}</td>
                  <td style={cell}>{formatEffective(row.effective_from, user.locale || 'en')}</td>
                  <td style={cell}>
                    {mayManage && canCancelAssignment(row) ? (
                      <button type="button" onClick={() => cancel(row.id)} disabled={busy}
                        aria-busy={busy ? 'true' : 'false'}
                        style={{
                          padding: '0.3rem 0.75rem', border: '1px solid #b3261e',
                          borderRadius: '4px', color: '#b3261e', background: '#fff',
                          fontSize: '0.85rem', cursor: busy ? 'progress' : 'pointer',
                        }}>
                        {t('roleCancel')}
                      </button>
                    ) : null}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <h2 style={{ fontSize: '1.1rem', marginTop: '1.5rem' }}>{t('roleHistory')}</h2>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleAction')}</th>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleNewRole')}</th>
                <th style={{ ...cell, textAlign: 'left' }}>{t('roleEffective')}</th>
              </tr>
            </thead>
            <tbody>
              {history.map((row) => (
                <tr key={row.id}>
                  <td style={cell}>{t(ASSIGNMENT_STATUS_KEYS[
                    row.action === 'created' ? 'scheduled'
                      : row.action === 'activated' ? 'active'
                      : row.action === 'ended' ? 'ended' : 'cancelled'
                  ])}</td>
                  <td style={cell}>{t(ROLE_KEYS[row.role] || row.role)}</td>
                  <td style={cell}>
                    {formatEffective(row.effective_from, user.locale || 'en')}
                    {row.effective_to ? ` → ${formatEffective(row.effective_to, user.locale || 'en')}` : ''}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default function StaffRoles() {
  const user = typeof window === 'undefined' ? null : getUser();
  if (!user) {
    return <RequireLogin>{null}</RequireLogin>;
  }
  if (!can('staff.read', user)) {
    return (
      <AppShell>
        <PermissionDenied msg={t('permissionDenied')} />
      </AppShell>
    );
  }
  return (
    <AppShell>
      <StaffRolesBody user={user} />
    </AppShell>
  );
}
