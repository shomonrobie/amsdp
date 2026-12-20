import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import AppShell from '../components/AppShell';
import PatientHistoryPanel from '../components/PatientHistoryPanel';
import { LoadingState, EmptyState, ErrorAlert, RequireLogin } from '../components/ui/Alert';
import { getUser, apiFetch, getActiveBranch, can } from '../lib/auth';
import { t } from '../lib/i18n';
import {
  activityQuery, activityRows, dashboardQuery, defaultBranchScope,
  perDoctorRows, queueFigures, quickActionsFor, scopeOptions, scopeSummary,
  selectableBranches,
} from '../lib/dashboard';
// DR-WORK-01: a tile now opens the list behind its figure. The mapping, the
// query builders and the row shapes live in `lib/worklist/day.js` so they can be
// asserted; this page only renders them.
import {
  bucketLabelKey, dayQuery, dayRows, pendingByBranch, queueStatusKey,
  tileActionAt, upcomingQuery, upcomingWindows,
} from '../lib/worklist/day';
import { historyPath } from '../lib/patients/history';

// MP-22: the dashboard is the screen an operator lands on, so it carries the
// three things they would otherwise hunt for — the day's figures, the branch and
// date those figures are about (both selectable, both server-checked), and what
// has just happened. Every figure comes from `/api/v1/dashboard/today`, which
// derives the tenant from the token; the selectors narrow the answer and can
// never widen it, because the server answers a non-disclosing 404 for a branch
// the caller does not hold. `date` is the *facility* day: the server defaults it
// to the organization's own today, not the server's UTC date.
//
// Q-2 (approved 2026-11-25): the tiles answer two different questions and must
// not be aliased. **In queue** is `in_queue` — appointment *records* whose status
// is IN_QUEUE, a booking-state tally. The two differ by exactly the walk-ins.
//
// DR-SCOPE-02 (2026-12-03): Q-2 then had **Waiting** read `queue_length`, which is
// every live entry — waiting, called, in consultation and skipped. Live
// verification showed "2 waiting" beside a queue page listing one waiting and one
// called entry. Waiting now reads `queue.waiting` (status `waiting` only); called
// and in-consultation are published by name in the queue panel, and the live total
// is labelled *active*, not *waiting*. `lib/dashboard.js::queueFigures` holds the
// reading and its reasoning; this page only renders it.
// O-DRW03-2 (Product Owner approval, 2026-12-04): an organization-wide role opens
// on the **whole organization** — every branch of its own tenant — instead of the
// single branch the header context carries, which is why `org_admin` used to read
// 0 tiles against a 30-appointment day. A branch is now an explicit choice in the
// selector below, and the scope line states which one the figures cover, from the
// server's own answer (`today.scoped_branch_id`). `lib/dashboard.js::defaultBranchScope`
// holds the rule; a branch-scoped role keeps exactly the branch it had, and the
// server still narrows it to that branch even when none is sent.
export default function Dashboard() {
  const user = getUser();
  const activeBranch = getActiveBranch();
  const [branchId, setBranchId] = React.useState(() => defaultBranchScope(user, activeBranch));
  const [date, setDate] = React.useState('');
  const [branches, setBranches] = React.useState([]);
  const [today, setToday] = React.useState(null);
  const [activity, setActivity] = React.useState([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');
  // DR-WORK-01 — the list a tile opens, the upcoming totals, and one patient's
  // history. All three read the work-list routes, which apply the same token
  // scope as the tiles themselves.
  const [openBucket, setOpenBucket] = React.useState('');
  const [day, setDay] = React.useState(null);
  const [upcoming, setUpcoming] = React.useState(null);
  const [history, setHistory] = React.useState(null);
  const [historyLoading, setHistoryLoading] = React.useState(false);
  const [historyError, setHistoryError] = React.useState('');
  const router = useRouter();

  React.useEffect(() => {
    if (!user || !user.organization_id) return;
    apiFetch('/api/v1/orgs/' + encodeURIComponent(user.organization_id) + '/branches')
      .then((rows) => setBranches(selectableBranches(rows, user)))
      .catch(() => setBranches([]));
  }, [user && user.organization_id]);

  React.useEffect(() => {
    if (!user) return;
    setLoading(true);
    const qs = dashboardQuery({ branchId, date });
    apiFetch('/api/v1/dashboard/today' + qs)
      .then((d) => { setToday(d); setLoading(false); })
      .catch((e) => { setError(String(e && e.message || e)); setLoading(false); });
  }, [user && user.user_id, branchId, date]);

  // DR-SCOPE-01: the recent-activity panel is an *audit* read, and the API now
  // requires `audit.read` (BR §40).  A role without it is not shown an empty panel
  // that looks broken — the section is not rendered at all, and the request is not
  // sent, because the server would answer 403.
  const mayReadAudit = typeof window !== 'undefined' && can('audit.read', user);
  React.useEffect(() => {
    if (!user || !mayReadAudit) return;
    apiFetch('/api/v1/dashboard/audit' + activityQuery({ branchId, limit: 8 }))
      .then((rows) => setActivity(activityRows(rows)))
      .catch(() => setActivity([]));
  }, [user && user.user_id, branchId, mayReadAudit]);

  // DR-WORK-01 — what is coming, for the same branch the tiles are about.  The
  // server owns the 7/30/90-day definition and the pending statuses; this panel
  // renders its answer.
  React.useEffect(() => {
    if (!user) return;
    apiFetch('/api/v1/worklist/upcoming' + upcomingQuery({ branchId }))
      .then((d) => setUpcoming(d))
      .catch(() => setUpcoming(null));
  }, [user && user.user_id, branchId]);

  // DR-WORK-01 — the list behind the tile that was opened.  `counts` comes back
  // for the whole day, so the figures beside the list stay the tiles' figures
  // even while one bucket is selected.
  React.useEffect(() => {
    if (!user || !openBucket) { setDay(null); return; }
    apiFetch('/api/v1/worklist/day' + dayQuery({ branchId, date, bucket: openBucket }))
      .then((d) => setDay(d))
      .catch(() => setDay(null));
  }, [user && user.user_id, branchId, date, openBucket]);

  // DR-WORK-01 — one patient's history, from a row in the day list.  The server
  // applies the branch and doctor scope, so an out-of-scope patient is a 404 and
  // is reported as unavailable rather than as an empty record.
  const openHistory = (patientId) => {
    if (!patientId) return;
    setHistory(null); setHistoryError(''); setHistoryLoading(true);
    apiFetch(historyPath(patientId))
      .then((d) => { setHistory(d); setHistoryLoading(false); })
      .catch((e) => {
        setHistoryError(String((e && e.message) || e || t('permissionDenied')));
        setHistoryLoading(false);
      });
  };

  const activateTile = (index) => {
    const action = tileActionAt(index);
    if (!action) return;
    if (action.kind === 'link') { router.push(action.href); return; }
    setOpenBucket((current) => (current === action.bucket ? '' : action.bucket));
  };

  const queue = queueFigures(today);
  const scope = scopeSummary({ user, branchId, branches, payload: today });
  const cards = today ? [
    { label: t('booked'), value: today.scheduled || 0 },
    { label: t('checkedIn'), value: today.checked_in || 0 },
    { label: t('waiting'), value: queue.waiting },
    { label: t('completedT'), value: today.completed || 0 },
    { label: t('cancelledT'), value: today.cancelled || 0 },
    { label: t('noShow'), value: today.no_show || 0 },
  ] : [];
  const doctors = today ? perDoctorRows(today) : [];
  const actions = quickActionsFor(user);

  return (
    <RequireLogin>
      <AppShell active="/dashboard" breadcrumbs={[{ label: t('dash') }]}>
        <h1 className="page-title">{t('dash')}</h1>

        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end', marginBottom: 12 }}>
          <label style={{ display: 'flex', flexDirection: 'column', fontSize: '0.8rem' }}>
            <span>{t('branch')}</span>
            {/* O-DRW03-2: the options come from `scopeOptions` — the
                organization-wide choice exists only for a role the server answers
                organization-wide for, so a branch user is never offered a filter
                that would silently be narrowed back to their own branch. */}
            <select value={branchId} onChange={(e) => setBranchId(e.target.value)} aria-label={t('branch')}>
              {scopeOptions(branches, user).map((b) => (
                <option key={b.id || 'all'} value={b.id}>
                  {b.organization ? t('allBranches') : b.name}
                </option>
              ))}
            </select>
          </label>
          <label style={{ display: 'flex', flexDirection: 'column', fontSize: '0.8rem' }}>
            <span>{t('date')}</span>
            <input type="date" value={date} onChange={(e) => setDate(e.target.value)} aria-label={t('date')} />
          </label>
          {date && <button type="button" onClick={() => setDate('')}>{t('today')}</button>}
        </div>

        {/* O-DRW03-2 — the active scope, stated before any figure. It is read from
            the server's answer (`today.scoped_branch_id`), so it can never label a
            response with a scope that response was not computed for. */}
        {today && (
          <p role="status" data-testid="dashboard-scope"
            style={{ fontSize: '0.85rem', fontWeight: 600, color: '#1a5c7a', margin: '0 0 8px' }}>
            {t('scopeLabel')}: {
              scope.kind === 'branch'
                ? scope.name
                : t(scope.labelKey || 'branchNone')
            }
            {scope.kind === 'organization' && branches.length > 0
              ? ' · ' + branches.length + ' ' + t('branches') : ''}
          </p>
        )}

        {error && <ErrorAlert>{error}</ErrorAlert>}
        {loading && <LoadingState />}
        {today && (
          <>
            <p role="status" style={{ fontSize: '0.85rem', color: '#555' }}>
              {t('showingDay')}: {today.date}
              {today.facility_today && today.date !== today.facility_today
                ? ' (' + t('facilityToday') + ': ' + today.facility_today + ')' : ''}
            </p>
            <div className="metric-grid">
              {/* DR-WORK-01: each tile is now the entry point to the list behind
                  its figure — a bucket tile opens that bucket for the same day,
                  and the Waiting tile (a queue figure, not an appointment bucket)
                  opens the queue page. `lib/worklist/day.js` holds the mapping. */}
              {cards.map((c, index) => {
                const action = tileActionAt(index);
                const selected = Boolean(action && action.kind === 'bucket'
                  && openBucket === action.bucket);
                const borderColors = ['#1a5c7a', '#0f766e', '#c2410c', '#15803d', '#b91c1c', '#64748b'];
                return (
                  <button key={c.label} type="button" className="metric-card"
                    onClick={() => activateTile(index)}
                    aria-pressed={action && action.kind === 'bucket' ? selected : undefined}
                    style={{
                      borderLeftColor: borderColors[index % borderColors.length],
                      background: selected ? 'var(--primary-subtle, #e6f2f7)' : undefined,
                      cursor: action ? 'pointer' : 'default',
                      textAlign: 'left',
                    }}>
                    <span className="metric-label">{c.label}</span>
                    <span className="metric-value">{c.value}</span>
                    {action && action.kind === 'bucket' && (
                      <span className="metric-sub"><span className="badge badge-active">{selected ? 'Active' : 'View'}</span></span>
                    )}
                  </button>
                );
              })}
            </div>

            <div className="two-col-grid">
              <div>
                <section className="card">
                  <h2 className="card-title" style={{ fontSize: '1.05rem', marginBottom: '0.5rem' }}>{t('queueToday')}</h2>
                  {/* DR-SCOPE-02: every queue status by name, from one server-side
                      breakdown. "Waiting" is the waiting status only; the live total
                      is labelled active, so neither figure stands in for another. */}
                  <p role="status">
                    {t('waitingKey')}: {queue.waiting}
                    {' · '}{t('calledKey')}: {queue.called}
                    {' · '}{t('inConsultationKey')}: {queue.inConsultation}
                    {queue.skipped > 0 ? ' · ' + t('skippedKey') + ': ' + queue.skipped : ''}
                    {' · '}{t('queueActive')}: {queue.active}
                    {' · '}{t('inQueueRecords')}: {today.in_queue == null ? 0 : today.in_queue}
                    {' · '}{t('walkIns')}: {today.walk_ins || 0}
                  </p>
                  <p style={{ fontSize: '0.78rem', color: '#666' }}>{t('queueCountsHint')}</p>
                  {/* DR-SCOPE-01: the roster is the *server's* scoped answer.  For a
                      doctor it holds their own row only (BR §7.4), so the panel can no
                      longer imply it is showing every doctor's bookings. */}
                  {doctors.length === 0
                    ? <EmptyState msg={t('noBookings')} />
                    : (
                      <div className="table-wrap">
                        <table>
                          <thead><tr><th>{t('doctor')}</th><th>{t('booked')}</th></tr></thead>
                          <tbody>
                            {doctors.map((d) => (
                              <tr key={d.doctorId}><td>{d.name}</td><td>{d.count}</td></tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                </section>

                {openBucket && (
                  <section className="card">
                    <h2 className="card-title" style={{ fontSize: '1.05rem', marginBottom: '0.5rem' }}>
                      {t('dayList')} · {bucketLabelKey(openBucket) ? t(bucketLabelKey(openBucket)) : openBucket}
                    </h2>
                    {!day ? <LoadingState /> : (
                      <>
                        <p role="status" style={{ fontSize: '0.85rem', color: '#555' }}>
                          {day.date} · {day.total} / {day.day_total}
                        </p>
                        {dayRows(day).length === 0
                          ? <EmptyState msg={t('noBookings')} />
                          : (
                            <div className="table-wrap">
                              <table>
                                <thead>
                                  <tr>
                                    <th>{t('time')}</th><th>{t('token')}</th><th>{t('reason')}</th>
                                    <th>{t('branch')}</th><th>{t('status')}</th><th>{t('queue')}</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {dayRows(day).map((row) => (
                                    <tr key={row.appointmentId}>
                                      <td>{row.time || '-'}</td>
                                      <td>
                                        <button type="button" onClick={() => openHistory(row.patientId)}
                                          style={{ background: 'none', border: 0, padding: 0, cursor: 'pointer', fontWeight: 600, color: 'var(--primary, #1a5c7a)' }}>
                                          #{String(row.appointmentId || row.patientId || '').slice(0, 6)}
                                        </button>
                                      </td>
                                      <td>{row.reason || '-'}</td>
                                      <td>{row.branchName || '-'}</td>
                                      <td>{bucketLabelKey(row.bucket) ? t(bucketLabelKey(row.bucket)) : row.status}</td>
                                      <td>{queueStatusKey(row.queueStatus) ? t(queueStatusKey(row.queueStatus)) : '-'}</td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            </div>
                          )}
                      </>
                    )}
                  </section>
                )}

                {upcoming && (
                  <section className="card">
                    <h2 className="card-title" style={{ fontSize: '1.05rem', marginBottom: '0.5rem' }}>{t('upcomingAppts')}</h2>
                    <p role="status">
                      {upcomingWindows(upcoming).map((w) => (
                        <span key={w.days}>
                          {t('nextDays')} {w.days}: <strong>{w.count}</strong>{' · '}
                        </span>
                      ))}
                    </p>
                    <h3 style={{ fontSize: '0.9rem', marginBottom: '0.4rem' }}>{t('pendingByBranch')}</h3>
                    {pendingByBranch(upcoming).length === 0
                      ? <EmptyState msg={t('noPending')} />
                      : (
                        <div className="table-wrap">
                          <table>
                            <thead><tr><th>{t('branch')}</th><th>{t('booked')}</th></tr></thead>
                            <tbody>
                              {pendingByBranch(upcoming).map((branch) => (
                                <tr key={branch.branchId}><td>{branch.name}</td><td>{branch.count}</td></tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}
                  </section>
                )}
              </div>

              <div>
                <section className="card">
                  <h2 className="card-title" style={{ fontSize: '1rem', marginBottom: '0.75rem' }}>{t('quickActions')}</h2>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                    <Link href="/appointments" className="btn btn-primary" style={{ justifyContent: 'flex-start' }}>
                      + {t('newAppointment')}
                    </Link>
                    <Link href="/queue" className="btn btn-secondary" style={{ justifyContent: 'flex-start' }}>
                      👥 {t('queue')}
                    </Link>
                    <Link href="/scheduling" className="btn btn-secondary" style={{ justifyContent: 'flex-start' }}>
                      📅 {t('scheduling')}
                    </Link>
                    {actions.filter((a) => !['/appointments', '/queue', '/scheduling'].includes(a.href)).map((a) => (
                      <Link key={a.href} href={a.href} className="btn-outline" style={{ justifyContent: 'flex-start' }}>
                        {t(a.key)}
                      </Link>
                    ))}
                  </div>
                </section>

                <div className="card" style={{ background: 'var(--bg-subtle, #f8fafc)', border: '1px solid var(--border-default, #cbdbe2)' }}>
                  <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-secondary, #334155)', marginBottom: 4 }}>
                    🔒 {t('app')} {t('privacyStandard')}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted, #64748b)', lineHeight: 1.45 }}>
                    {t('privacyNoticeText')}
                  </div>
                </div>

                {mayReadAudit && (
                  <section className="card">
                    <h2 className="card-title" style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>{t('recentActivity')}</h2>
                    {activity.length === 0
                      ? <EmptyState msg={t('noActivity')} />
                      : (
                        <ul style={{ paddingLeft: '1.2rem', margin: 0, fontSize: '0.82rem' }}>
                          {activity.map((row, i) => (
                            <li key={row.action + ':' + i} style={{ marginBottom: '0.35rem' }}>
                              <strong>{row.labelKey ? t(row.labelKey) : row.action}</strong>
                              {row.role ? ' · ' + row.role : ''}
                              {row.when ? ' · ' + row.when : ''}
                            </li>
                          ))}
                        </ul>
                      )}
                  </section>
                )}
              </div>
            </div>
          </>
        )}
        {today && !loading && today.queue_length == null && <EmptyState msg={t('welcome') + ', ' + (user.display_name || user.username || '')} />}
        {/* DR-WORK-01: one patient's record, opened from the day list above. */}
        <PatientHistoryPanel payload={history} error={historyError}
          loading={historyLoading}
          onClose={() => { setHistory(null); setHistoryError(''); }} />
      </AppShell>
    </RequireLogin>
  );
}

