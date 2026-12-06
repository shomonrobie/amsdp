export async function getServerSideProps() { return { props: {} }; }
/* DR-WORK-04 — leave and schedule-change requests (BR §15, BR §13.7).
 *
 * Until this screen a doctor had no way to *ask*: leave could only be recorded
 * by an administrator calling `POST /api/v1/schedules/{id}/blocks` (MP-16). The
 * API in `scheduling/requests.py` adds the workflow; this screen is the two
 * halves a person actually needs:
 *
 *  * a **doctor** files a request for one of their own schedules (the doctor
 *    comes from the schedule, never from the form), sees the answer, and can
 *    withdraw a request nobody has decided yet;
 *  * an **administrator** sees the branch's queue, opens one request, and is
 *    shown **exactly which appointments** an approval would sit on top of —
 *    with the count they then have to acknowledge. Nothing is cancelled, moved
 *    or rescheduled: the list is the desk's work list, not a side effect.
 *
 * Authorization is the server's (`schedule.request` to file, `schedule.approve`
 * to decide, branch and doctor scope on every read). This screen disables its
 * controls and prints the server's own refusal when one arrives — a disabled
 * button is not a boundary.
 */
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin, LoadingState, ErrorAlert, SuccessAlert, EmptyState } from '../components/ui/Alert';
import Modal from '../components/ui/Modal';
import { apiFetch, can, getUser, getActiveBranch } from '../lib/auth';
import { branchLabel } from '../lib/branch/context';
import { t, getLocale } from '../lib/i18n';
import { dayName } from '../lib/facility';
import {
  MAX_REQUEST_DAYS, MAX_REASON_LENGTH, MIN_REASON_LENGTH, PENDING, QUEUE_PATH,
  REQUEST_CAPABILITY, REQUEST_TYPES, REVIEW_CAPABILITY, STATUSES,
  canDecide, canWithdraw, decisionPath, emptyDraft, impactHeadline, impactPath,
  isPending, overlappingPending, pendingDecision, pendingRequest, queueQuery,
  readRequests, requestsPath, statusKey, typeKey,
} from '../lib/scheduling/requests';
import { schedulesFromSessions } from '../lib/scheduling/blocks';

/** Today in the browser's own zone — the draft's default start date. */
function today() {
  const now = new Date();
  const pad = (n) => String(n).padStart(2, '0');
  return now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
}

/** "2026-12-01" → "Mon, 2026-12-01" with the weekday in the active locale. */
function dateText(value, locale) {
  if (!value) return '';
  const probe = new Date(value + 'T00:00:00Z');
  if (Number.isNaN(probe.getTime())) return value;
  const day = dayName((probe.getUTCDay() + 6) % 7, locale, true);
  return day + ', ' + value;
}

export default function ScheduleRequests() {
  const user = getUser();
  const orgId = user.organization_id;
  const userId = user.id;
  const locale = getLocale();
  const mayRequest = can(REQUEST_CAPABILITY);
  const mayReview = can(REVIEW_CAPABILITY);

  const [branches, setBranches] = React.useState([]);
  const [branchId, setBranchId] = React.useState('');
  const [schedules, setSchedules] = React.useState([]);
  const [scheduleId, setScheduleId] = React.useState('');
  const [rows, setRows] = React.useState([]);
  const [status, setStatus] = React.useState(PENDING);
  const [loading, setLoading] = React.useState(true);
  const [err, setErr] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [form, setForm] = React.useState(null);
  const [review, setReview] = React.useState(null);
  const [impact, setImpact] = React.useState(null);
  const [decision, setDecision] = React.useState({ reason: '' });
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
        else setLoading(false);
      })
      .catch((e) => { setErr(String(e.message || e)); setLoading(false); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [orgId]);

  /** Branch → its schedules, from the branch's own session list. */
  const loadBranch = React.useCallback(async (id) => {
    if (!id) return;
    try {
      const data = await apiFetch('/api/v1/branches/' + id + '/sessions');
      const list = schedulesFromSessions(Array.isArray(data) ? data : (data.items || []));
      setSchedules(list);
      setScheduleId(list.length ? list[0].scheduleId : '');
    } catch (e) {
      setErr(String(e.message || e));
      setSchedules([]);
    }
  }, []);

  React.useEffect(() => { loadBranch(branchId); }, [branchId, loadBranch]);

  /** The queue for a reviewer; the schedule's own requests for everyone else. */
  const load = React.useCallback(async () => {
    setLoading(true);
    setErr('');
    try {
      if (mayReview) {
        setRows(readRequests(await apiFetch(QUEUE_PATH + queueQuery({ status, branchId }))));
      } else if (scheduleId) {
        setRows(readRequests(
          await apiFetch(requestsPath(scheduleId) + queueQuery({ status })), scheduleId));
      } else {
        setRows([]);
      }
    } catch (e) {
      setErr(String(e.message || e));
      setRows([]);
    } finally {
      setLoading(false);
    }
  }, [mayReview, status, branchId, scheduleId]);

  React.useEffect(() => { load(); }, [load]);

  const submit = async () => {
    if (!form || !scheduleId || saving) return;
    const built = pendingRequest(form);
    if (!built.ok) { setErr(t(built.error)); setNotice(''); return; }
    setSaving(true);
    setErr('');
    setNotice('');
    try {
      await apiFetch(requestsPath(scheduleId), {
        method: 'POST', body: JSON.stringify(built.body),
      });
      setForm(null);
      setNotice(t('scrCreatedNotice'));
      await load();
    } catch (e) {
      setErr(t('scrCreateFailed') + ': ' + String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const openReview = async (row) => {
    setReview(row);
    setImpact(null);
    setDecision({ reason: '' });
    setErr('');
    setNotice('');
    try {
      setImpact(impactHeadline(await apiFetch(impactPath(row.id))));
    } catch (e) {
      setErr(String(e.message || e));
    }
  };

  const decide = async (action) => {
    if (!review || saving) return;
    const built = pendingDecision(action, {
      reason: decision.reason,
      acknowledgeImpact: action === 'approve' && impact ? impact.count : null,
    });
    if (!built.ok) { setErr(t(built.error)); return; }
    setSaving(true);
    setErr('');
    setNotice('');
    try {
      await apiFetch(decisionPath(review.id, action),
        { method: 'POST', body: JSON.stringify(built.body) });
      setReview(null);
      setImpact(null);
      setNotice(t(action === 'approve' ? 'scrApprovedNotice' : 'scrRejectedNotice'));
      await load();
    } catch (e) {
      setErr(t('scrDecisionFailed') + ': ' + String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const withdraw = async (row) => {
    if (!row || saving) return;
    setSaving(true);
    setErr('');
    setNotice('');
    try {
      await apiFetch(decisionPath(row.id, 'withdraw'),
        { method: 'POST', body: JSON.stringify({ reason: '' }) });
      setNotice(t('scrWithdrawnNotice'));
      await load();
    } catch (e) {
      setErr(t('scrDecisionFailed') + ': ' + String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const overlap = form ? overlappingPending(rows, form) : [];

  return (
    <RequireLogin>
      <AppShell active="/schedule-requests"
        breadcrumbs={[{ label: t('dash'), href: '/dashboard' }, { label: t('scheduleRequests') }]}>
        <div className="flex justify-between mb-2">
          <h1 className="page-title">{t('scheduleRequests')}</h1>
          {mayRequest && scheduleId && (
            <button className="btn" style={{ width: 'auto' }} data-testid="scr-add"
              onClick={() => { setErr(''); setNotice(''); setForm(emptyDraft(today())); }}>
              {t('scrAdd')}
            </button>
          )}
        </div>
        <p className="org-ctx">{t('scrIntro')}</p>

        <div className="toolbar">
          <select aria-label={t('branch')} value={branchId} data-testid="scr-branch"
            onChange={(e) => setBranchId(e.target.value)} style={{ width: 'auto' }}>
            {branches.map((b) => (
              <option key={b.id} value={b.id} title={branchLabel(b)}>{branchLabel(b)}</option>
            ))}
          </select>
          {!mayReview && (
            <select aria-label={t('doctor')} value={scheduleId} data-testid="scr-schedule"
              onChange={(e) => setScheduleId(e.target.value)} style={{ width: 'auto' }}>
              {schedules.length === 0 && <option value="">{t('scrNoSchedules')}</option>}
              {schedules.map((s) => (
                <option key={s.scheduleId} value={s.scheduleId}>
                  {s.doctorName || String(s.doctorId).slice(0, 8)}
                </option>
              ))}
            </select>
          )}
          <select aria-label={t('scrFilterStatus')} value={status} data-testid="scr-status"
            onChange={(e) => setStatus(e.target.value)} style={{ width: 'auto' }}>
            <option value="">{t('scrAllStatuses')}</option>
            {STATUSES.map((s) => <option key={s} value={s}>{t(statusKey(s))}</option>)}
          </select>
        </div>

        {err && <ErrorAlert>{err}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {!mayRequest && <p className="org-ctx" data-testid="scr-read-only">{t('scrReadOnly')}</p>}
        {mayRequest && !mayReview && (
          <p className="org-ctx" data-testid="scr-review-only">{t('scrReviewOnly')}</p>
        )}

        {loading ? <LoadingState /> : rows.length === 0 ? (
          <EmptyState msg={t('scrEmpty')} />
        ) : (
          <table>
            <thead>
              <tr>
                <th>{t('scrType')}</th>
                <th>{t('doctor')}</th>
                <th>{t('scrPeriod')}</th>
                <th>{t('scrWindow')}</th>
                <th>{t('scrReason')}</th>
                <th>{t('scrStatus')}</th>
                <th>{t('scrActions')}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id} data-testid={'scr-row-' + row.id}>
                  <td>{t(typeKey(row.requestType))}</td>
                  <td>{row.doctorName || '—'}</td>
                  <td>{row.startDate === row.endDate
                    ? dateText(row.startDate, locale)
                    : dateText(row.startDate, locale) + ' – ' + dateText(row.endDate, locale)}</td>
                  <td>{row.windowLabel}</td>
                  <td>{row.reason || '—'}</td>
                  <td>
                    {t(statusKey(row.status))}
                    {!isPending(row) && row.decisionReason
                      ? <span className="org-ctx"> · {row.decisionReason}</span> : null}
                  </td>
                  <td>
                    {canDecide(row, mayReview) ? (
                      <button className="btn-outline"
                        style={{ width: 'auto', padding: '0.2rem 0.6rem' }}
                        data-testid={'scr-review-' + row.id}
                        onClick={() => openReview(row)}>
                        {t('scrReview')}
                      </button>
                    ) : canWithdraw(row, userId, mayRequest) ? (
                      <button className="btn-outline"
                        style={{ width: 'auto', padding: '0.2rem 0.6rem' }}
                        data-testid={'scr-withdraw-' + row.id}
                        onClick={() => withdraw(row)}>
                        {t('scrWithdraw')}
                      </button>
                    ) : <span className="muted">—</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        <p className="org-ctx" data-testid="scr-no-edit">{t('scrImpactRule')}</p>

        {form && (
          <Modal
            title={t('scrAdd')}
            onClose={() => setForm(null)}
            footer={(
              <>
                <button className="btn-outline" onClick={() => setForm(null)}>{t('cancel')}</button>
                <button className="btn" data-testid="scr-save" disabled={saving} onClick={submit}>
                  {saving ? t('pleaseWait') : t('save')}
                </button>
              </>
            )}
          >
            <div className="form-group">
              <label>{t('scrType')} *</label>
              <select value={form.requestType} data-testid="scr-type"
                onChange={(e) => setForm({ ...form, requestType: e.target.value })}>
                {REQUEST_TYPES.map((type) => (
                  <option key={type} value={type}>{t(typeKey(type))}</option>
                ))}
              </select>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label>{t('blkStartDate')} *</label>
                <input type="date" value={form.startDate} data-testid="scr-start-date"
                  onChange={(e) => setForm({ ...form, startDate: e.target.value })} />
              </div>
              <div className="form-group">
                <label>{t('blkEndDate')}</label>
                <input type="date" value={form.endDate} data-testid="scr-end-date"
                  onChange={(e) => setForm({ ...form, endDate: e.target.value })} />
                <span className="org-ctx">{t('blkEndDateHint')}</span>
              </div>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label>{t('blkStartTime')}</label>
                <input type="time" value={form.startTime} data-testid="scr-start-time"
                  onChange={(e) => setForm({ ...form, startTime: e.target.value })} />
              </div>
              <div className="form-group">
                <label>{t('blkEndTime')}</label>
                <input type="time" value={form.endTime} data-testid="scr-end-time"
                  onChange={(e) => setForm({ ...form, endTime: e.target.value })} />
              </div>
            </div>
            <p className="org-ctx">{t('blkWholeDayHint')} ({MAX_REQUEST_DAYS})</p>
            <div className="form-group">
              <label>{t('scrReason')} *</label>
              <input value={form.reason} maxLength={MAX_REASON_LENGTH} data-testid="scr-reason"
                onChange={(e) => setForm({ ...form, reason: e.target.value })} />
              <span className="org-ctx">{t('blkReasonHint')} ({MIN_REASON_LENGTH})</span>
            </div>
            {overlap.length > 0 && (
              <div className="error" role="status" data-testid="scr-overlap">
                {t('scrOverlapWarning')} ({overlap.length})
              </div>
            )}
          </Modal>
        )}

        {review && (
          <Modal
            title={t('scrImpactTitle')}
            onClose={() => { setReview(null); setImpact(null); }}
            footer={(
              <>
                <button className="btn-outline"
                  onClick={() => { setReview(null); setImpact(null); }}>
                  {t('cancel')}
                </button>
                <button className="btn-outline" data-testid="scr-reject" disabled={saving}
                  onClick={() => decide('reject')}>
                  {t('scrReject')}
                </button>
                <button className="btn" data-testid="scr-approve"
                  disabled={saving || !impact} onClick={() => decide('approve')}>
                  {saving ? t('pleaseWait') : t('scrApprove')}
                </button>
              </>
            )}
          >
            <p data-testid="scr-review-summary">
              {t(typeKey(review.requestType))}
              {' · '}{dateText(review.startDate, locale)}
              {review.endDate !== review.startDate
                ? ' – ' + dateText(review.endDate, locale) : ''}
              {' · '}{review.windowLabel}
              {review.reason ? ' · ' + review.reason : ''}
            </p>
            {!impact ? <LoadingState /> : (
              <>
                <p data-testid="scr-impact-count">
                  {t('scrImpactCount')} <strong>{impact.count}</strong>
                  {' · '}{t('scrImpactDays')} {impact.days}
                  {Object.keys(impact.byStatus).length > 0
                    ? ' · ' + t('scrImpactStatuses') + ' '
                      + Object.entries(impact.byStatus)
                        .map(([name, count]) => name + ' ' + count).join(', ')
                    : ''}
                </p>
                {impact.count === 0 ? <p className="org-ctx">{t('scrImpactNone')}</p> : (
                  <table>
                    <thead>
                      <tr>
                        <th>{t('date')}</th><th>{t('time')}</th>
                        <th>{t('patient')}</th><th>{t('status')}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {impact.listed.map((row) => (
                        <tr key={row.id} data-testid={'scr-impact-' + row.id}>
                          <td>{row.date}</td>
                          <td>{row.start_time || '—'}</td>
                          <td>{row.patient_name || '—'}</td>
                          <td>{row.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
                <p className="org-ctx" data-testid="scr-impact-rule">{t('scrImpactRule')}</p>
                {impact.pastOnly ? (
                  <div className="error" role="status" data-testid="scr-impact-past">
                    {t('scrImpactPastOnly')}
                  </div>
                ) : (
                  <p className="org-ctx" data-testid="scr-impact-enforceable">
                    {t('scrImpactEnforceable')}
                  </p>
                )}
                <p className="org-ctx">{t('scrApproveNote')}</p>
              </>
            )}
            <div className="form-group">
              <label>{t('scrDecisionReason')}</label>
              <input value={decision.reason} data-testid="scr-decision-reason"
                maxLength={MAX_REASON_LENGTH}
                onChange={(e) => setDecision({ reason: e.target.value })} />
              <span className="org-ctx">{t('scrDecisionReasonHint')}</span>
            </div>
          </Modal>
        )}
      </AppShell>
    </RequireLogin>
  );
}
