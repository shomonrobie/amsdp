export async function getServerSideProps() { return { props: {} }; }
/* MP-16 / W4.2 — blocked periods of a doctor's schedule (BR §15).
 *
 * BR §15 makes "blocked dates and periods" part of schedule configuration, and
 * the MVP acceptance requires that a blocked period cannot be booked.  The API
 * already implements that (`scheduling/blocks.py`), but until this screen the
 * only way to create a block was an API call — so the capability existed and was
 * unusable, which is exactly what Wave 4 is for.
 *
 * What this screen offers, and why nothing more:
 *
 *  * **create** a period for one schedule (the doctor comes from the schedule,
 *    never from the form), with a mandatory reason;
 *  * **read** the schedule's periods, including cancelled history on request;
 *  * **cancel** one — the API has no update route and MP-16's approved design is
 *    "cancel, never delete", so an edit control would be a lie.  The screen says
 *    so and offers the two steps that replace it;
 *  * a **warning** when the new period overlaps an existing one.  Overlap is a
 *    union of unavailable hours, which the service accepts; refusing it here
 *    would invent a rule the backend does not have.
 *
 * Authorization is the server's: `schedule.manage` on create and cancel, branch
 * scope on read, and the organization always from the token.  This screen only
 * disables its controls and prints the server's own refusal when one arrives.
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
  MAX_BLOCK_DAYS, MIN_REASON_LENGTH, blocksPath, cancelPath, canCancel, emptyDraft,
  isActive, listQuery, overlappingBlocks, pendingBlock, pendingCancel, readBlocks,
  schedulesFromSessions, windowLabel,
} from '../lib/scheduling/blocks';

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

export default function ScheduleBlocks() {
  const user = getUser();
  const orgId = user.organization_id;
  const locale = getLocale();
  const mayManage = can('schedule.manage');

  const [branches, setBranches] = React.useState([]);
  const [branchId, setBranchId] = React.useState('');
  const [schedules, setSchedules] = React.useState([]);
  const [scheduleId, setScheduleId] = React.useState('');
  const [blocks, setBlocks] = React.useState([]);
  const [includeCancelled, setIncludeCancelled] = React.useState(false);
  const [loading, setLoading] = React.useState(true);
  const [err, setErr] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [form, setForm] = React.useState(null);
  const [cancelling, setCancelling] = React.useState(null);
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

  /** Branch → its schedules.  The ids come from the branch's own sessions. */
  const loadBranch = React.useCallback(async (id) => {
    if (!id) return;
    setLoading(true);
    setErr('');
    try {
      const rows = await apiFetch('/api/v1/branches/' + id + '/sessions');
      const list = schedulesFromSessions(Array.isArray(rows) ? rows : (rows.items || []));
      setSchedules(list);
      setScheduleId(list.length ? list[0].scheduleId : '');
      if (!list.length) setBlocks([]);
    } catch (e) {
      setErr(String(e.message || e));
      setSchedules([]);
      setBlocks([]);
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => { loadBranch(branchId); }, [branchId, loadBranch]);

  const loadBlocks = React.useCallback(async (id, withCancelled) => {
    if (!id) { setBlocks([]); return; }
    setLoading(true);
    setErr('');
    try {
      const rows = await apiFetch(
        blocksPath(id) + listQuery({ includeCancelled: withCancelled }));
      setBlocks(readBlocks(rows, id));
    } catch (e) {
      setErr(String(e.message || e));
      setBlocks([]);
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => { loadBlocks(scheduleId, includeCancelled); },
    [scheduleId, includeCancelled, loadBlocks]);

  const schedule = schedules.find((s) => s.scheduleId === scheduleId) || null;

  const create = async () => {
    if (!form || !scheduleId || saving) return;
    const built = pendingBlock(form);
    if (!built.ok) { setErr(t(built.error)); setNotice(''); return; }
    setSaving(true);
    setErr('');
    setNotice('');
    try {
      await apiFetch(blocksPath(scheduleId), {
        method: 'POST', body: JSON.stringify(built.body),
      });
      setForm(null);
      setNotice(t('blkCreatedNotice'));
      await loadBlocks(scheduleId, includeCancelled);
    } catch (e) {
      // The server's own sentence names the rule that failed.
      setErr(t('blkCreateFailed') + ': ' + String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const cancel = async () => {
    if (!cancelling || saving) return;
    const built = pendingCancel(cancelling.reason);
    if (!built.ok) { setErr(t(built.error)); return; }
    setSaving(true);
    setErr('');
    setNotice('');
    try {
      await apiFetch(cancelPath(scheduleId, cancelling.block.id, built.body.reason),
        { method: 'DELETE' });
      setCancelling(null);
      setNotice(t('blkCancelNotice'));
      await loadBlocks(scheduleId, includeCancelled);
    } catch (e) {
      setErr(t('blkCancelFailed') + ': ' + String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const overlap = form ? overlappingBlocks(blocks, form) : [];

  return (
    <RequireLogin>
      <AppShell active="/schedule-blocks"
        breadcrumbs={[{ label: t('dash'), href: '/dashboard' }, { label: t('blockedPeriods') }]}>
        <div className="flex justify-between mb-2">
          <h1 className="page-title">{t('blockedPeriods')}</h1>
          {mayManage && scheduleId && (
            <button className="btn" style={{ width: 'auto' }} data-testid="blk-add"
              onClick={() => { setErr(''); setNotice(''); setForm(emptyDraft(today())); }}>
              {t('blkAdd')}
            </button>
          )}
        </div>
        <p className="org-ctx">{t('blkIntro')}</p>

        <div className="toolbar">
          <select aria-label={t('branch')} value={branchId} data-testid="blk-branch"
            onChange={(e) => setBranchId(e.target.value)} style={{ width: 'auto' }}>
            {branches.map((b) => (
              <option key={b.id} value={b.id} title={branchLabel(b)}>{branchLabel(b)}</option>
            ))}
          </select>
          <select aria-label={t('doctor')} value={scheduleId} data-testid="blk-schedule"
            onChange={(e) => setScheduleId(e.target.value)} style={{ width: 'auto' }}>
            {schedules.length === 0 && <option value="">{t('blkNoSchedules')}</option>}
            {schedules.map((s) => (
              <option key={s.scheduleId} value={s.scheduleId}>
                {s.doctorName || String(s.doctorId).slice(0, 8)}
              </option>
            ))}
          </select>
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={includeCancelled} data-testid="blk-history"
              onChange={(e) => setIncludeCancelled(e.target.checked)} />
            <span>{t('blkShowCancelled')}</span>
          </label>
        </div>

        {err && <ErrorAlert>{err}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {!mayManage && <p className="org-ctx" data-testid="blk-read-only">{t('blkReadOnly')}</p>}

        {loading ? <LoadingState /> : !scheduleId ? (
          <EmptyState msg={t('blkNoSchedules')} />
        ) : blocks.length === 0 ? (
          <EmptyState msg={t('blkEmpty')} />
        ) : (
          <table>
            <thead>
              <tr>
                <th>{t('blkDates')}</th>
                <th>{t('blkWindow')}</th>
                <th>{t('blkReason')}</th>
                <th>{t('status')}</th>
                <th>{t('blkCreated')}</th>
                <th>{t('actions')}</th>
              </tr>
            </thead>
            <tbody>
              {blocks.map((b) => (
                <tr key={b.id} data-testid={'blk-row-' + b.id}>
                  <td>{dateText(b.startDate, locale)}{b.endDate !== b.startDate
                    ? ' – ' + dateText(b.endDate, locale) : ''}</td>
                  <td>{windowLabel(b)}</td>
                  <td>{b.reason || '—'}</td>
                  <td>
                    {isActive(b) ? t('blkActive') : t('blkCancelled')}
                    {!isActive(b) && b.cancelReason
                      ? <span className="org-ctx"> · {b.cancelReason}</span> : null}
                  </td>
                  <td className="org-ctx">{b.createdAt}</td>
                  <td>
                    {canCancel(b) && mayManage ? (
                      <button className="btn-outline"
                        style={{ width: 'auto', padding: '0.2rem 0.6rem' }}
                        data-testid={'blk-cancel-' + b.id}
                        onClick={() => { setErr(''); setNotice(''); setCancelling({ block: b, reason: '' }); }}>
                        {t('blkCancelAction')}
                      </button>
                    ) : <span className="muted">—</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        <p className="org-ctx" data-testid="blk-no-edit">{t('blkNoEdit')}</p>

        {form && (
          <Modal
            title={t('blkAdd')}
            onClose={() => setForm(null)}
            footer={(
              <>
                <button className="btn-outline" onClick={() => setForm(null)}>{t('cancel')}</button>
                <button className="btn" data-testid="blk-save" disabled={saving} onClick={create}>
                  {saving ? t('pleaseWait') : t('save')}
                </button>
              </>
            )}
          >
            <p className="org-ctx">{t('blkScope')} {(schedule && schedule.doctorName) || ''}</p>
            <div className="grid-2">
              <div className="form-group">
                <label>{t('blkStartDate')} *</label>
                <input type="date" value={form.startDate} data-testid="blk-start-date"
                  onChange={(e) => setForm({ ...form, startDate: e.target.value })} />
              </div>
              <div className="form-group">
                <label>{t('blkEndDate')}</label>
                <input type="date" value={form.endDate} data-testid="blk-end-date"
                  onChange={(e) => setForm({ ...form, endDate: e.target.value })} />
                <span className="org-ctx">{t('blkEndDateHint')}</span>
              </div>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label>{t('blkStartTime')}</label>
                <input type="time" value={form.startTime} data-testid="blk-start-time"
                  onChange={(e) => setForm({ ...form, startTime: e.target.value })} />
              </div>
              <div className="form-group">
                <label>{t('blkEndTime')}</label>
                <input type="time" value={form.endTime} data-testid="blk-end-time"
                  onChange={(e) => setForm({ ...form, endTime: e.target.value })} />
              </div>
            </div>
            <p className="org-ctx">{t('blkWholeDayHint')} ({MAX_BLOCK_DAYS})</p>
            <div className="form-group">
              <label>{t('blkReason')} *</label>
              <input value={form.reason} maxLength={200} data-testid="blk-reason"
                placeholder={t('blkReasonPlaceholder')}
                onChange={(e) => setForm({ ...form, reason: e.target.value })} />
              <span className="org-ctx">{t('blkReasonHint')} ({MIN_REASON_LENGTH})</span>
            </div>
            {overlap.length > 0 && (
              <div className="error" role="status" data-testid="blk-overlap">
                {t('blkOverlapWarning')} ({overlap.length})
              </div>
            )}
          </Modal>
        )}

        {cancelling && (
          <Modal
            title={t('blkCancelTitle')}
            onClose={() => setCancelling(null)}
            footer={(
              <>
                <button className="btn-outline" onClick={() => setCancelling(null)}>{t('cancel')}</button>
                <button className="btn btn-danger" data-testid="blk-cancel-confirm"
                  disabled={saving} onClick={cancel}>
                  {saving ? t('pleaseWait') : t('blkCancelAction')}
                </button>
              </>
            )}
          >
            <p data-testid="blk-cancel-summary">
              {cancelling.block.startDate === cancelling.block.endDate
                ? dateText(cancelling.block.startDate, locale)
                : dateText(cancelling.block.startDate, locale) + ' – '
                  + dateText(cancelling.block.endDate, locale)}
              {' · '}{windowLabel(cancelling.block)}
              {cancelling.block.reason ? ' · ' + cancelling.block.reason : ''}
            </p>
            <div className="form-group">
              <label>{t('blkCancelReason')}</label>
              <input value={cancelling.reason} data-testid="blk-cancel-reason"
                placeholder={t('blkCancelReasonPlaceholder')}
                onChange={(e) => setCancelling({ ...cancelling, reason: e.target.value })} />
            </div>
            <p className="org-ctx" data-testid="blk-cancel-kept">{t('blkCancelKept')}</p>
          </Modal>
        )}
      </AppShell>
    </RequireLogin>
  );
}

