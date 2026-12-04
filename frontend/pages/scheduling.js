export async function getServerSideProps() { return { props: {} }; }
/* Scheduling — the multi-dimensional authoring workspace. AMSDP-SCHED-MULTI-DIM-01.
 *
 * This page is *authoring*; `/schedules` stays the chamber-occupancy view.  The
 * two are deliberately separate (owner decision D-7): `/schedules` is verified,
 * cheap and read-mostly, and growing a matrix editor inside it would put a
 * working screen behind a new workflow.  Nothing here replaces it.
 *
 * P1 scope — several **time periods** per configuration row:
 *  * a row is one configuration (a doctor, a set of weekdays, a chamber and its
 *    capacities) and it may declare more than one window, because a doctor
 *    commonly works a morning and an evening clinic in the same chamber;
 *  * publishing resolves the row into one `POST /api/v1/schedules/{id}/sessions`
 *    per (weekday × period).  There is no bulk endpoint — owner decision **D-2**
 *    rejected one — so every session keeps the endpoint's own 409/422 guards, its
 *    row lock, its audit event and its own place in a partial-success report;
 *  * refused sessions are never rolled back: what the operator watched succeed
 *    stays, and each refusal is shown with the server's own reason.
 *
 * P2 adds the read-only preview and the retry of refused rows; P3 adds several
 * doctors per publish; P4 adds several branches for an `org_admin`; P5 adds
 * date-bounded rows.  Those are not here yet, and the page does not pretend
 * otherwise: it publishes through the single-session endpoint and says so.
 *
 * Authorisation is server-side, always: `schedule.manage` for the administrative
 * roles and the narrow `schedule.session.create` for the front desk (owner
 * decision **D-1**).  `can(...)` below only decides what to render; every request
 * is refused by the API if the caller may not make it, and the branch is the
 * token's branch — a hand-made request for another branch is a 404.
 */
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin } from '../components/ui/Alert';
import { getUser, apiFetch, can, getActiveBranch } from '../lib/auth';
import { t, getLocale } from '../lib/i18n';
import {
  WEEKDAYS, dayName, dayListText, roomOptions, toggleDay, windowText,
  activeOnly, rowsProblem, builderSessions, rowSessions, BUILDER_ROW_LIMIT,
} from '../lib/facility';

/** A fresh configuration row: one weekday set, one period, no chamber. */
function emptyRow() {
  return {
    doctor_id: '',
    days_of_week: [],
    periods: [{ start_time: '09:00', end_time: '13:00' }],
    room_id: '',
    slot_duration_minutes: '15',
    max_patients: '4',
  };
}

export default function Scheduling() {
  const user = getUser();
  const orgId = user.organization_id;
  const locale = getLocale();
  // D-1: the administrative roles author through `schedule.manage`; the front
  // desk authors through the narrow `schedule.session.create`, which opens the
  // session-create route (and the empty schedule container it needs) only.
  const mayAuthor = can('schedule.manage') || can('schedule.session.create');
  // Retiring and editing an existing session stay administrative (D-1's
  // exclusions).  This page creates sessions; it never edits one, which is why
  // the only thing this flag does is offer the verified page that can.
  const mayEditExisting = can('schedule.manage');

  const [branches, setBranches] = React.useState([]);
  const [branchId, setBranchId] = React.useState('');
  const [doctors, setDoctors] = React.useState([]);
  const [rooms, setRooms] = React.useState([]);
  const [rows, setRows] = React.useState([]);
  const [results, setResults] = React.useState(null);
  const [err, setErr] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [saving, setSaving] = React.useState(false);

  React.useEffect(() => {
    if (!orgId) return;
    apiFetch('/api/v1/orgs/' + orgId + '/branches')
      .then((d) => {
        const list = Array.isArray(d) ? d : (d.items || []);
        setBranches(list);
        const saved = getActiveBranch();
        const first = list.find((b) => b.id === saved) || list[0];
        if (first) setBranchId(first.id);
      })
      .catch((e) => setErr(String(e.message || e)));
    apiFetch('/api/v1/doctors')
      .then((d) => setDoctors(Array.isArray(d) ? d : (d.items || [])))
      .catch(() => setDoctors([]));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [orgId]);

  React.useEffect(() => {
    if (!branchId) return;
    // The chamber list is what the picker offers.  Conflict warnings are the
    // server's job here (409 per session); a receptionist holds no
    // `schedule.read`, so a refused list must leave the page working rather than
    // break it — the rooms read and the session read are independent.
    apiFetch('/api/v1/branches/' + branchId + '/facility')
      .then((tree) => setRooms((tree && tree.rooms) || []))
      .catch(() => setRooms([]));
  }, [branchId]);

  if (!user.id) return null;

  // A doctor can only hold a session at a branch they are actively assigned to;
  // the API answers 422 otherwise, so the picker offers only valid candidates.
  // This is convenience, not authority: naming anyone else is still refused.
  const assignedDoctors = activeOnly(doctors).filter((d) => (d.branches || []).some(
    (a) => a.branch_id === branchId && (a.status || 'active') === 'active'));
  const chamberChoices = roomOptions(rooms);
  const doctorName = (id) => {
    const found = doctors.find((x) => x.id === id);
    return found ? found.name : String(id || '').slice(0, 8);
  };

  const updateRow = (index, patch) => setRows((cur) => cur.map(
    (row, i) => (i === index ? { ...row, ...patch } : row)));
  const addRow = () => setRows((cur) => (cur.length >= BUILDER_ROW_LIMIT
    ? cur : [...cur, emptyRow()]));
  const removeRow = (index) => setRows((cur) => cur.filter((_, i) => i !== index));
  const copyRow = (index) => setRows((cur) => {
    if (cur.length >= BUILDER_ROW_LIMIT) return cur;
    const copy = {
      ...cur[index],
      days_of_week: [...(cur[index].days_of_week || [])],
      periods: (cur[index].periods || []).map((p) => ({ ...p })),
    };
    return [...cur.slice(0, index + 1), copy, ...cur.slice(index + 1)];
  });
  const toggleRowDay = (index, day) => setRows((cur) => cur.map((row, i) => (i === index
    ? { ...row, days_of_week: toggleDay(row.days_of_week, day) } : row)));
  const updatePeriod = (index, pIndex, key, value) => setRows((cur) => cur.map(
    (row, i) => (i === index ? {
      ...row,
      periods: (row.periods || []).map((p, j) => (j === pIndex ? { ...p, [key]: value } : p)),
    } : row)));
  const addPeriod = (index) => setRows((cur) => cur.map((row, i) => (i === index
    ? { ...row, periods: [...(row.periods || []), { start_time: '17:00', end_time: '21:00' }] }
    : row)));
  const removePeriod = (index, pIndex) => setRows((cur) => cur.map(
    (row, i) => (i === index ? {
      ...row, periods: (row.periods || []).filter((_, j) => j !== pIndex),
    } : row)));

  // The whole matrix, before anything is sent: one line per session this
  // configuration would create.  Rendering it writes nothing.
  const planned = builderSessions(rows.map((row) => ({ ...row, branch_id: branchId })));

  const publish = async () => {
    setErr('');
    setNotice('');
    setResults(null);
    if (!mayAuthor) { setErr(t('manageOnly')); return; }
    const problem = rowsProblem(rows);
    if (problem) { setErr(t(problem.code)); return; }
    const jobs = builderSessions(rows.map((row) => ({ ...row, branch_id: branchId })));
    if (!jobs.length) { setErr(t('rowsRequired')); return; }
    setSaving(true);
    const created = [];
    const refused = [];
    const schedules = {};
    try {
      for (const job of jobs) {
        try {
          // Sessions live inside a schedule, so resolve the doctor's schedule for
          // this branch once per publish, and create the **empty** container only
          // when none exists.  A schedule with no sessions and no published hours
          // books nothing, which is why creating it early is harmless — and it is
          // the one write the narrow front-desk capability is allowed to make.
          const key = job.doctor_id + '|' + job.branch_id;
          if (!schedules[key]) {
            const found = await apiFetch('/api/v1/schedules?doctor_id='
              + encodeURIComponent(job.doctor_id)
              + '&branch_id=' + encodeURIComponent(job.branch_id));
            const list = Array.isArray(found) ? found : (found.items || []);
            let schedule = list.find((s) => (s.status || 'active') === 'active');
            if (!schedule) {
              schedule = await apiFetch('/api/v1/schedules', {
                method: 'POST',
                body: JSON.stringify({
                  doctor_id: job.doctor_id,
                  organization_id: orgId,
                  branch_id: job.branch_id,
                  appointment_model: 'time_slot',
                  slot_templates: [],
                }),
              });
            }
            schedules[key] = schedule;
          }
          // One request per session: the single-session endpoint keeps its own
          // 409/422 guards, its row lock and its one audit event per created
          // session, and row 3 of this loop sees row 1 because each call commits
          // before the next begins.
          await apiFetch('/api/v1/schedules/' + schedules[key].id + '/sessions', {
            method: 'POST',
            body: JSON.stringify({
              day_of_week: job.day_of_week,
              start_time: job.start_time,
              end_time: job.end_time,
              room_id: job.room_id || null,
              slot_duration_minutes: job.slot_duration_minutes,
              max_patients: job.max_patients,
            }),
          });
          created.push(job);
        } catch (e) {
          refused.push({ ...job, message: String(e.message || e) });
        }
        // The result list fills as the loop runs, so a long publish is visible
        // rather than a frozen button.
        setResults({ created: created.slice(), refused: refused.slice() });
      }
      // Partial success is never rolled back and never hidden: every accepted
      // session is a real, individually audited row that the operator watched
      // succeed.  The refusals keep the server's own reason, row by row.
      if (created.length) {
        setNotice(t('sessionsCreatedOn') + ' — ' + String(created.length));
      }
    } catch (e) {
      setErr(String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const periodLabel = (pIndex) => t('period') + ' ' + String(pIndex + 1);

  return (
    <RequireLogin>
      <AppShell active="/scheduling"
        breadcrumbs={[{ label: t('schedules'), href: '/schedules' }, { label: t('scheduling') }]}>
        <div>
          <h1 className="page-title">{t('scheduling')}</h1>
          <p className="org-ctx">{t('schedulingIntro')}</p>

          <div className="toolbar">
            {/* The branch is visible, not hidden: the operator must see which
                branch they are publishing into.  It is the token's branch; the
                server refuses any other with a non-disclosing 404. */}
            <select aria-label={t('branch')} value={branchId}
              onChange={(e) => { setBranchId(e.target.value); setRows([]); setResults(null); }}
              disabled={branches.length <= 1} style={{ width: 'auto' }}>
              {branches.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
          </div>

          {!mayAuthor && <p className="muted">{t('manageOnly')}</p>}
          {err && <div className="error" role="alert">{err}</div>}
          {notice && <div className="success" role="status">{notice}</div>}

          {mayAuthor && (
            <>
              <h2 className="section-title">{t('configRows')}</h2>
              {rows.length === 0 && <div className="empty">{t('rowsRequired')}</div>}
              {rows.map((row, index) => {
                const chosenDays = row.days_of_week || [];
                const rowNumber = String(index + 1);
                return (
                  <div className="card" key={index} data-testid={'config-row-' + rowNumber}>
                    <div className="flex justify-between mb-2">
                      <strong>{t('configRows')} {rowNumber}</strong>
                      <span>
                        <button className="btn-outline" style={{ width: 'auto' }}
                          onClick={() => copyRow(index)}>{t('duplicateRow')}</button>
                        {' '}
                        <button className="btn-outline" style={{ width: 'auto' }}
                          onClick={() => removeRow(index)}>{t('removeRow')}</button>
                      </span>
                    </div>

                    <div className="form-group">
                      <label>{t('doctor')} *</label>
                      <select value={row.doctor_id}
                        aria-label={t('doctor') + ' ' + rowNumber}
                        onChange={(e) => updateRow(index, { doctor_id: e.target.value })}>
                        <option value="">{t('select')}</option>
                        {assignedDoctors.map((d) => (
                          <option key={d.id} value={d.id}>{d.name}</option>
                        ))}
                      </select>
                      {assignedDoctors.length === 0 && (
                        <span className="muted">{t('assignBranches')}</span>
                      )}
                    </div>

                    {/* A <fieldset>/<legend> names the group for a screen reader
                        without an unassociated <label> — the shape `/schedules`
                        already uses for its weekday ticks. */}
                    <fieldset className="day-group">
                      <legend>{t('daysMulti')}</legend>
                      <div className="grid-2">
                        {WEEKDAYS.map((d) => (
                          <label className="checkbox-row" key={d.value}>
                            <input type="checkbox"
                              checked={chosenDays.includes(d.value)}
                              onChange={() => toggleRowDay(index, d.value)} />
                            {dayName(d.value, locale)}
                          </label>
                        ))}
                      </div>
                    </fieldset>

                    <fieldset className="day-group">
                      <legend>{t('timePeriods')}</legend>
                      {(row.periods || []).map((period, pIndex) => (
                        <div className="grid-2" key={pIndex}>
                          <div className="form-group">
                            <label>{periodLabel(pIndex)} — {t('start')}</label>
                            <input type="time" value={period.start_time}
                              aria-label={periodLabel(pIndex) + ' ' + t('start')}
                              onChange={(e) => updatePeriod(index, pIndex, 'start_time', e.target.value)} />
                          </div>
                          <div className="form-group">
                            <label>{periodLabel(pIndex)} — {t('end')}</label>
                            <input type="time" value={period.end_time}
                              aria-label={periodLabel(pIndex) + ' ' + t('end')}
                              onChange={(e) => updatePeriod(index, pIndex, 'end_time', e.target.value)} />
                            {' '}
                            {(row.periods || []).length > 1 && (
                              <button className="btn-outline" style={{ width: 'auto' }}
                                onClick={() => removePeriod(index, pIndex)}>
                                {t('removePeriod')}
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                      <button className="btn-outline" style={{ width: 'auto' }}
                        onClick={() => addPeriod(index)}>{t('addPeriod')}</button>
                    </fieldset>

                    <div className="grid-2">
                      <div className="form-group">
                        <label>{t('chamber')}</label>
                        <select value={row.room_id}
                          aria-label={t('chamber') + ' ' + rowNumber}
                          onChange={(e) => updateRow(index, { room_id: e.target.value })}>
                          <option value="">{t('noChamber')}</option>
                          {chamberChoices.map((o) => (
                            <option key={o.value} value={o.value}>{o.label}</option>
                          ))}
                        </select>
                      </div>
                      <div className="form-group">
                        <label>{t('slotLength')}</label>
                        <input type="number" min="5" max="480" step="5"
                          value={row.slot_duration_minutes}
                          aria-label={t('slotLength') + ' ' + rowNumber}
                          onChange={(e) => updateRow(index, { slot_duration_minutes: e.target.value })} />
                      </div>
                      <div className="form-group">
                        <label>{t('capacity')}</label>
                        <input type="number" min="1" max="500" step="1"
                          value={row.max_patients}
                          aria-label={t('capacity') + ' ' + rowNumber}
                          onChange={(e) => updateRow(index, { max_patients: e.target.value })} />
                      </div>
                    </div>

                    {chosenDays.length > 0 && (
                      <p className="muted">
                        {rowSessions(row).length} × {t('sessionsToCreate')}
                        {' — '}{dayListText(chosenDays, locale)}
                      </p>
                    )}
                  </div>
                );
              })}

              <button className="btn-outline" style={{ width: 'auto' }} onClick={addRow}>
                {t('addRow')}
              </button>

              {planned.length > 0 && (
                <table>
                  <caption>{t('sessionsToCreate')} — {planned.length}</caption>
                  <thead>
                    <tr>
                      <th scope="col">{t('doctor')}</th>
                      <th scope="col">{t('weekday')}</th>
                      <th scope="col">{t('window')}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {planned.map((job, i) => (
                      <tr key={i}>
                        <td>{doctorName(job.doctor_id)}</td>
                        <td>{dayName(job.day_of_week, locale)}</td>
                        <td>{windowText(job.start_time, job.end_time)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}

              <div className="toolbar">
                <button className="btn" style={{ width: 'auto' }} disabled={saving}
                  onClick={publish}>
                  {t('publishSessions')} — {planned.length}
                </button>
              </div>
            </>
          )}

          {results && (
            <div>
              <h2 className="section-title">{t('publishResults')}</h2>
              <p role="status">
                {t('sessionsCreatedOn')}: {results.created.length}
                {' · '}
                {t('sessionsNotAdded')}: {results.refused.length}
              </p>
              {results.refused.length > 0 && (
                <div role="alert">
                  {results.refused.map((row, i) => (
                    <p key={i}>
                      {doctorName(row.doctor_id)} · {dayName(row.day_of_week, locale)} ·{' '}
                      {windowText(row.start_time, row.end_time)} — {row.message}
                    </p>
                  ))}
                </div>
              )}
            </div>
          )}

          {mayEditExisting && (
            <p className="muted"><a href="/schedules">{t('schedules')}</a></p>
          )}
        </div>
      </AppShell>
    </RequireLogin>
  );
}




