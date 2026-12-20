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
 * P2 (this revision) adds the **read-only preview** and the **retry of refused
 * rows**:
 *  * publishing is a two-step act.  *Preview* asks the server what it would do
 *    with the current matrix — `POST /branches/{id}/sessions/preview`, one call
 *    per doctor, one verdict per session, no writes at all — and *Publish* is
 *    refused until the configuration that was previewed is the configuration on
 *    screen (`plannedFingerprint`).  A receptionist holds no `schedule.read`, so
 *    the preview is the only way the front desk can see a clash before it happens;
 *  * every row carries its own result: created, refused (with the server's own
 *    reason), failed, or *skipped* — refused by the preview and therefore never
 *    sent.  A created row is final and is never resubmitted;
 *  * *Retry* resubmits only the refused/failed/skipped rows, and re-previews them
 *    first, so a chamber freed in the meantime is retried against current state.
 *
 * P3 adds several doctors per configuration row as one act; P4 adds several
 * branches for an `org_admin`; P5 adds date-bounded rows.  Those are not here
 * yet, and the page does not pretend otherwise: every session is still posted
 * through the single-session endpoint, one request per accepted
 * (weekday × period) pair.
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
import ConfirmDialog from '../components/ui/ConfirmDialog';
import { getUser, apiFetch, can, getActiveBranch, getSchedulingBranch,
  setSchedulingBranch } from '../lib/auth';
import { t, getLocale } from '../lib/i18n';
import {
  WEEKDAYS, dayName, dayListText, roomOptions, toggleDay, windowText,
  activeOnly, rowsProblem, builderSessions, rowSessions, BUILDER_ROW_LIMIT,
  previewGroups, previewPayload, plannedFingerprint, verdictsFor, mayPublish,
  newRun, markResult, retryIndices, runSummary,
} from '../lib/facility';
import { branchLabel } from '../lib/branch/context';

/** Verdict code → the bilingual label the results table shows. */
const VERDICT_KEYS = {
  ok: 'verdictOk',
  duplicate: 'verdictDuplicate',
  doctor_overlap: 'verdictDoctorOverlap',
  chamber_overlap: 'verdictChamberOverlap',
  branch_not_assigned: 'verdictBranchNotAssigned',
  past_date: 'verdictPastDate',
  invalid: 'verdictInvalid',
  covered_by_leave: 'verdictLeave',
  outside_effective_range: 'verdictOutsideRange',
  unpreviewed: 'previewNotRun',
};

/** Row status → its label.  `pending` is never shown as a result. */
const STATUS_KEYS = {
  created: 'statusCreated',
  refused: 'statusRefused',
  failed: 'statusFailed',
  skipped: 'statusSkipped',
};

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
  const [preview, setPreview] = React.useState(null);
  const [err, setErr] = React.useState('');
  // D-PICK-3: "this branch has no doctors or chambers" and "the lists could not
  // be loaded" must never look the same.  The pickers used to be emptied by a
  // failed request (a bare `catch` that set the list to []), which is precisely
  // how an API error came to read as an empty branch.  Each list therefore
  // carries its own terminal state — loaded, or failed with the server's own
  // sentence — and the empty state is rendered only when both reads succeeded.
  const [doctorsState, setDoctorsState] = React.useState({ loaded: false, error: '' });
  const [roomsState, setRoomsState] = React.useState({ loaded: false, error: '' });
  const [notice, setNotice] = React.useState('');
  const [saving, setSaving] = React.useState(false);
  const [confirmOpen, setConfirmOpen] = React.useState(false);
  // Bumped by Retry: it re-runs both reads without remounting the page.
  const [reloadNonce, setReloadNonce] = React.useState(0);

  React.useEffect(() => {
    if (!orgId) return;
    apiFetch('/api/v1/orgs/' + orgId + '/branches?status=active')
      .then((d) => {
        const list = Array.isArray(d) ? d : (d.items || []);
        setBranches(list);
        // D-PICK-4 — the order is deliberate and none of it changes the
        // signed-in person's branch:
        //   1. the operating branch *they* last chose on this page (per user),
        //   2. the session's branch context (`AppShell`'s, from the token),
        //   3. the first branch the server listed.
        // Nothing here re-issues a token or writes `amsdp_branch`, so choosing
        // an operating branch for scheduling leaves every other screen scoped
        // exactly as it was; the server still authorises every request.
        const saved = getActiveBranch();
        const remembered = getSchedulingBranch(user.id);
        const first = list.find((b) => b.id === remembered)
          || list.find((b) => b.id === saved)
          || list[0];
        if (first) setBranchId(first.id);
      })
      .catch((e) => setErr(String(e.message || e)));
    setDoctorsState({ loaded: false, error: '' });
    apiFetch('/api/v1/doctors')
      .then((d) => {
        setDoctors(Array.isArray(d) ? d : (d.items || []));
        setDoctorsState({ loaded: true, error: '' });
      })
      .catch((e) => {
        setDoctors([]);
        setDoctorsState({ loaded: true, error: String((e && (e.body || e.message)) || e) });
      });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [orgId, reloadNonce]);

  React.useEffect(() => {
    if (!branchId) return;
    // The chamber list is what the picker offers.  Conflict warnings are the
    // server's job here (409 per session).  A refused list must leave the page
    // working — but it must not be shown as an empty branch: the failure is kept
    // separately and rendered as an error with a Retry (D-PICK-3).
    setRoomsState({ loaded: false, error: '' });
    apiFetch('/api/v1/branches/' + branchId + '/facility')
      .then((tree) => {
        setRooms((tree && tree.rooms) || []);
        setRoomsState({ loaded: true, error: '' });
      })
      .catch((e) => {
        setRooms([]);
        setRoomsState({ loaded: true, error: String((e && (e.body || e.message)) || e) });
      });
  }, [branchId, reloadNonce]);

  if (!user.id) return null;

  // A doctor can only hold a session at a branch they are actively assigned to;
  // the API answers 422 otherwise, so the picker offers only valid candidates.
  // This is convenience, not authority: naming anyone else is still refused.
  const assignedDoctors = activeOnly(doctors).filter((d) => (d.branches || []).some(
    (a) => a.branch_id === branchId && (a.status || 'active') === 'active'));
  const chamberChoices = roomOptions(rooms);
  // D-PICK-3.  The three states the two pickers can be in are kept apart on
  // purpose: *settling* (a read is still out), *failed* (a read returned an
  // error) and *empty* (both reads succeeded and this branch has nothing to
  // offer).  Only the last one may render the empty-state message; a failure is
  // an error with a Retry, and a read still in flight renders neither, so the
  // page never claims "no doctors" while it simply does not know yet.
  const branchName = (branches.find((b) => b.id === branchId) || {}).name || '';
  const listsFailed = Boolean(doctorsState.error || roomsState.error);
  const listsSettled = Boolean(branchId) && doctorsState.loaded && roomsState.loaded;
  const branchIsEmpty = listsSettled && !listsFailed
    && (assignedDoctors.length === 0 || chamberChoices.length === 0);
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
  const applyPreset = (index, pIndex, start_time, end_time) => setRows((cur) => cur.map(
    (row, i) => (i === index ? {
      ...row,
      periods: (row.periods || []).map((p, j) => (j === pIndex ? { ...p, start_time, end_time } : p)),
    } : row)));

  // The whole matrix, before anything is sent: one line per session this
  // configuration would create.  Rendering it writes nothing.
  const planned = builderSessions(rows.map((row) => ({ ...row, branch_id: branchId })));

  // One label per row, in one place: the preview's verdict before a run and the
  // run's own outcome afterwards.  A refusal keeps the server's own sentence, so
  // the report and the tooltip cannot tell two stories.
  const verdictText = (verdict) => {
    if (!verdict) return t('previewNotRun');
    const label = t(VERDICT_KEYS[verdict.verdict] || 'verdictOther');
    return verdict.reason ? label + ' — ' + verdict.reason : label;
  };
  const statusText = (row) => {
    const label = t(STATUS_KEYS[row.status] || 'verdictOther');
    return row.message ? label + ' — ' + row.message : label;
  };
  // Publish is offered only for the configuration that was previewed (§8.4).
  const previewed = Boolean(preview)
    && preview.fingerprint === plannedFingerprint(planned);
  // What publish would actually send: the rows the server said are publishable.
  const publishable = preview
    ? planned.filter((_, i) => mayPublish(preview.verdicts[i])).length
    : planned.length;
  const summary = runSummary(results);
  const retryable = retryIndices(results);

  const runPreview = async () => {
    setErr('');
    setNotice('');
    if (!mayAuthor) { setErr(t('manageOnly')); return; }
    const problem = rowsProblem(rows);
    if (problem) { setErr(t(problem.code)); return; }
    if (!planned.length) { setErr(t('rowsRequired')); return; }
    setSaving(true);
    try {
      const verdicts = {};
      // One request per doctor: a verdict is about a doctor at this branch, so
      // the doctor is the unit of the batch.  Nothing is written — that is the
      // whole property this step buys (§8.3).
      for (const group of previewGroups(planned)) {
        const payload = await apiFetch(
          '/api/v1/branches/' + branchId + '/sessions/preview', {
            method: 'POST',
            body: JSON.stringify(previewPayload(
              group.doctor_id, group.entries.map((entry) => entry.job))),
          });
        verdictsFor(payload, group.entries, verdicts);
      }
      setPreview({ fingerprint: plannedFingerprint(planned), verdicts });
      setResults(null);
    } catch (e) {
      setErr(String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  // Resolve the doctor's schedule for this branch, creating the **empty**
  // container once when none exists.  A schedule with no sessions and no
  // published hours books nothing, which is why creating it early is harmless —
  // and it is the one write the narrow front-desk capability may make besides a
  // session itself.
  const scheduleFor = async (job, cache) => {
    const key = job.doctor_id + '|' + job.branch_id;
    if (cache[key]) return cache[key];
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
    cache[key] = schedule;
    return schedule;
  };

  /**
   * Send the rows named by `indices`, one session per accepted
   * (weekday × period) — the single-session endpoint, unchanged, so every
   * request keeps its own 409/422 guards, row lock and audit event.
   *
   * A row the preview refused is never attempted: it is recorded as `skipped`
   * with the preview's own reason, which keeps "the server refused it" distinct
   * from "we did not send it".  A created row is final (`markResult`), which is
   * what makes a retry safe rather than a second submit.
   */
  const attempt = async (indices, verdicts, run) => {
    let state = run;
    const cache = {};
    for (const index of indices) {
      const job = planned[index];
      if (!job) continue;
      const verdict = verdicts[index];
      if (verdict && !mayPublish(verdict)) {
        state = markResult(state, index, 'skipped', verdict.status_code,
          verdict.reason);
        setResults(state);
        continue;
      }
      try {
        const schedule = await scheduleFor(job, cache);
        await apiFetch('/api/v1/schedules/' + schedule.id + '/sessions', {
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
        state = markResult(state, index, 'created', 201, '');
      } catch (e) {
        const status = Number(e.status) || 0;
        state = markResult(state, index,
          status >= 400 && status < 500 ? 'refused' : 'failed',
          status, String(e.message || e));
      }
      // The table fills as the loop runs, so a long publish stays visible
      // instead of freezing the button.
      setResults(state);
    }
    return state;
  };
  // %%P2_PUBLISH%%

  const publish = async () => {
    setErr('');
    setNotice('');
    if (!mayAuthor) { setErr(t('manageOnly')); return; }
    const problem = rowsProblem(rows);
    if (problem) { setErr(t(problem.code)); return; }
    if (!planned.length) { setErr(t('rowsRequired')); return; }
    // §8.4 guard 1: publish only what was previewed, and only the configuration
    // that is on screen.  A stale preview is never treated as approval.
    if (!preview || preview.fingerprint !== plannedFingerprint(planned)) {
      setErr(t('previewRequired'));
      return;
    }
    const indices = planned.map((_, i) => i);
    if (!indices.some((i) => mayPublish(preview.verdicts[i]))) {
      setErr(t('nothingToPublish'));
      return;
    }
    setSaving(true);
    try {
      const state = await attempt(indices, preview.verdicts,
        newRun(planned, preview.fingerprint));
      setResults(state);
      // Partial success is named, never smoothed: what was created, what was
      // refused and what was never sent.
      const summary = runSummary(state);
      if (summary.created) {
        setNotice(t('sessionsCreatedOn') + ' — ' + String(summary.created));
      }
    } catch (e) {
      setErr(String(e.message || e));
    } finally {
      setSaving(false);
    }
  };

  const retry = async () => {
    setErr('');
    setNotice('');
    if (!mayAuthor) { setErr(t('manageOnly')); return; }
    if (!results) return;
    // A retry is addressed by row index, so a changed matrix would address the
    // wrong rows.  Refusing is the only honest answer; the operator previews
    // again and gets a fresh record.
    if (results.fingerprint !== plannedFingerprint(planned)) {
      setErr(t('configChangedRepreview'));
      return;
    }
    const indices = retryIndices(results);
    if (!indices.length) { setErr(t('retryNone')); return; }
    setSaving(true);
    try {
      // §8.3 rule 3: a retry previews first, so a row that has since become
      // valid — a chamber freed, an assignment added — is judged against *now*
      // rather than against the state that refused it.
      const verdicts = {};
      const byDoctor = new Map();
      indices.forEach((index) => {
        const key = planned[index].doctor_id;
        if (!byDoctor.has(key)) byDoctor.set(key, []);
        byDoctor.get(key).push({ index, job: planned[index] });
      });
      for (const [doctorId, entries] of byDoctor.entries()) {
        const payload = await apiFetch(
          '/api/v1/branches/' + branchId + '/sessions/preview', {
            method: 'POST',
            body: JSON.stringify(previewPayload(
              doctorId, entries.map((entry) => entry.job))),
          });
        verdictsFor(payload, entries, verdicts);
      }
      // Only the retryable rows are passed in, and `markResult` refuses to
      // touch a created one, so a successful session can never be resubmitted.
      const state = await attempt(indices, verdicts, results);
      setResults(state);
      const merged = Object.assign({}, (preview && preview.verdicts) || {}, verdicts);
      setPreview({ fingerprint: plannedFingerprint(planned), verdicts: merged });
      const summary = runSummary(state);
      if (summary.created) {
        setNotice(t('sessionsCreatedOn') + ' — ' + String(summary.created));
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

          <div className="card" style={{ padding: '0.6rem 1rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem', flexWrap: 'wrap', margin: '0.75rem 0' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontWeight: !previewed && !results ? 700 : 500, color: !previewed && !results ? 'hsl(var(--primary))' : 'inherit' }}>
              <span className="badge" style={{ background: !previewed && !results ? 'hsl(var(--primary))' : '#eef4f8', color: !previewed && !results ? '#fff' : '#1a5c7a' }}>1</span>
              <span>{t('schedStepConfig')}</span>
            </div>
            <span className="muted">→</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontWeight: previewed && !results ? 700 : 500, color: previewed && !results ? 'hsl(var(--primary))' : 'inherit' }}>
              <span className="badge" style={{ background: previewed && !results ? 'hsl(var(--primary))' : '#eef4f8', color: previewed && !results ? '#fff' : '#1a5c7a' }}>2</span>
              <span>{t('schedStepPreview')}</span>
            </div>
            <span className="muted">→</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontWeight: results ? 700 : 500, color: results ? 'hsl(var(--primary))' : 'inherit' }}>
              <span className="badge" style={{ background: results ? 'hsl(var(--primary))' : '#eef4f8', color: results ? '#fff' : '#1a5c7a' }}>3</span>
              <span>{t('schedStepPublish')}</span>
            </div>
          </div>

          <div className="toolbar">
            {/* The branch is visible, not hidden: the operator must see which
                branch they are publishing into.  It is the token's branch; the
                server refuses any other with a non-disclosing 404. */}
            <select aria-label={t('branch')} value={branchId}
              onChange={(e) => {
                const next = e.target.value;
                setBranchId(next);
                // D-PICK-4: an explicit act, remembered for this user on this
                // page only.  `setActiveBranch` is deliberately NOT called —
                // that is the session-wide branch context, and changing it
                // would rescope every other screen.
                setSchedulingBranch(user.id, next);
                setRows([]);
                setResults(null);
              }}
              disabled={branches.length <= 1} style={{ width: 'auto' }}>
              {branches.map((b) => (
                <option key={b.id} value={b.id} title={branchLabel(b)}>
                  {branchLabel(b)}</option>
              ))}
            </select>
            {branches.length > 1 && (
              <span className="muted">{t('schedulingBranchHint')}</span>
            )}
          </div>

          {!mayAuthor && <p className="muted">{t('manageOnly')}</p>}
          {err && <div className="error" role="alert">{err}</div>}
          {notice && <div className="success" role="status">{notice}</div>}

          {mayAuthor && (
            <>
              {/* D-PICK-3 — a failed read is an error, never "this branch is
                  empty".  A `catch` that emptied the list made an API failure
                  indistinguishable from an empty branch, which is exactly what
                  made this page look broken-but-fine. */}
              {listsFailed && (
                <div className="error" role="alert" data-testid="branch-lists-failed">
                  {t('schedulingListsFailed')}
                  {' '}
                  <button className="btn-outline" style={{ width: 'auto' }}
                    onClick={() => setReloadNonce((n) => n + 1)}>{t('retry')}</button>
                </div>
              )}
              {branchIsEmpty && (
                <div className="empty" role="status" data-testid="branch-empty-state">
                  <strong>{t('branch')}: {branchName || branchId}</strong>
                  <div>{t('schedulingEmptyBranch')}</div>
                </div>
              )}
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
                        <span className="muted">{t('noActiveDoctors')}</span>
                      )}
                    </div>

                    {/* A <fieldset>/<legend> names the group for a screen reader
                        without an unassociated <label> — the shape `/schedules`
                        already uses for its weekday ticks. */}
                    <fieldset className="day-group">
                      <legend>{t('daysMulti')}</legend>
                      <div className="flex flex-wrap gap-1 mb-2" role="group" aria-label={t('daysMulti')}>
                        {WEEKDAYS.map((d) => (
                          <button
                            type="button"
                            key={d.value}
                            className={'btn btn-sm ' + (chosenDays.includes(d.value) ? 'btn-primary' : 'btn-outline')}
                            style={{ minWidth: 42, padding: '0.2rem 0.5rem', fontSize: '0.8rem' }}
                            onClick={() => toggleRowDay(index, d.value)}
                          >
                            {dayName(d.value, locale)}
                          </button>
                        ))}
                      </div>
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
                        <div key={pIndex} style={{ borderBottom: (row.periods || []).length > 1 ? '1px dashed #eee' : 'none', paddingBottom: '0.5rem', marginBottom: '0.5rem' }}>
                          <div className="flex flex-wrap gap-1 mb-2" role="group" aria-label={periodLabel(pIndex)}>
                            <button type="button" className="btn btn-sm btn-outline" style={{ fontSize: '0.75rem', padding: '0.15rem 0.45rem' }} onClick={() => applyPreset(index, pIndex, '09:00', '13:00')}>{t('schedPresetMorning')}</button>
                            <button type="button" className="btn btn-sm btn-outline" style={{ fontSize: '0.75rem', padding: '0.15rem 0.45rem' }} onClick={() => applyPreset(index, pIndex, '17:00', '21:00')}>{t('schedPresetEvening')}</button>
                            <button type="button" className="btn btn-sm btn-outline" style={{ fontSize: '0.75rem', padding: '0.15rem 0.45rem' }} onClick={() => applyPreset(index, pIndex, '14:00', '17:00')}>{t('schedPresetAfternoon')}</button>
                          </div>
                          <div className="grid-2">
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
                      <th scope="col">{t('colStatus')}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {planned.map((job, i) => {
                      const verdict = preview ? preview.verdicts[i] : null;
                      const result = results ? results.rows[i] : null;
                      // A finished row shows what happened; until then the row
                      // shows what the preview says would happen.
                      const settled = result && result.status !== 'pending';
                      return (
                        <tr key={i}>
                          <td>{doctorName(job.doctor_id)}</td>
                          <td>{dayName(job.day_of_week, locale)}</td>
                          <td>{windowText(job.start_time, job.end_time)}</td>
                          <td>{settled ? statusText(result) : verdictText(verdict)}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              )}

              {planned.length > 0 && (
                <div className="card" style={{ marginTop: '1rem', padding: '1rem' }}>
                  <h3 className="card-title" style={{ fontSize: '0.98rem', marginBottom: '0.25rem' }}>{t('schedOccupancyTitle')}</h3>
                  <p className="muted" style={{ marginBottom: '0.6rem' }}>{t('schedOccupancyDesc')}</p>
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th scope="col">{t('chamber')}</th>
                          {WEEKDAYS.map((d) => <th key={d.value} scope="col">{dayName(d.value, locale)}</th>)}
                        </tr>
                      </thead>
                      <tbody>
                        {(rooms.length ? rooms : [{ id: '', name: t('noChamber') }]).map((rm) => (
                          <tr key={rm.id || 'unassigned'}>
                            <td style={{ fontWeight: 600 }}>{rm.name || t('noChamber')}</td>
                            {WEEKDAYS.map((d) => {
                              const hits = planned.filter((j) => (j.room_id || '') === (rm.id || '') && Number(j.day_of_week) === d.value);
                              if (!hits.length) return <td key={d.value}><span className="muted" style={{ fontSize: '0.75rem' }}>{t('schedFree')}</span></td>;
                              const hasOverlap = hits.length > 1;
                              return (
                                <td key={d.value}>
                                  {hasOverlap && <span className="badge badge-inactive" style={{ fontSize: '0.65rem', marginBottom: '0.2rem' }}>⚠️ {t('schedClashBadge')}</span>}
                                  {hits.map((h, hi) => (
                                    <div key={hi} style={{ fontSize: '0.75rem', marginBottom: '0.25rem' }}>
                                      <span className="badge badge-active">{doctorName(h.doctor_id)}</span>
                                      <div className="muted">{windowText(h.start_time, h.end_time)}</div>
                                    </div>
                                  ))}
                                </td>
                              );
                            })}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              <div className="toolbar">
                <button className="btn-outline" style={{ width: 'auto' }}
                  disabled={saving || !planned.length} onClick={runPreview}>
                  {t('previewSessions')} — {planned.length}
                </button>
                {' '}
                <button className="btn" style={{ width: 'auto' }}
                  disabled={saving || !previewed} onClick={() => setConfirmOpen(true)}>
                  {t('publishSessions')} — {previewed ? publishable : planned.length}
                </button>
                {retryable.length > 0 && (
                  <>
                    {' '}
                    <button className="btn-outline" style={{ width: 'auto' }}
                      disabled={saving} onClick={retry}>
                      {t('retryRefused')} — {retryable.length}
                    </button>
                  </>
                )}
              </div>
              {planned.length > 0 && !previewed && (
                <p className="muted">{t('previewRequired')}</p>
              )}
            </>
          )}

          {confirmOpen && (
            <ConfirmDialog
              title={t('schedConfirmPublishTitle')}
              message={t('schedConfirmPublishMsg')}
              confirmLabel={t('schedConfirmPublishBtn')}
              onConfirm={() => { setConfirmOpen(false); publish(); }}
              onClose={() => setConfirmOpen(false)}
            />
          )}

          {results && (
            <div>
              <h2 className="section-title">{t('publishResults')}</h2>
              <p role="status">
                {t('sessionsCreatedOn')}: {summary.created}
                {' · '}
                {t('sessionsNotAdded')}: {summary.refused + summary.failed}
                {' · '}
                {t('sessionsSkipped')}: {summary.skipped}
              </p>
              {summary.refused + summary.failed + summary.skipped > 0 && (
                <div role="alert">
                  {results.rows.map((row, i) => {
                    if (row.status === 'created' || row.status === 'pending') return null;
                    // The job is only named when the matrix still matches the run
                    // that produced this record; otherwise the indices no longer
                    // address the rows the operator is looking at.
                    const job = results.fingerprint === plannedFingerprint(planned)
                      ? planned[i] : null;
                    return (
                      <p key={i}>
                        {job ? doctorName(job.doctor_id) + ' · ' : ''}
                        {job ? dayName(job.day_of_week, locale) + ' · ' : ''}
                        {job ? windowText(job.start_time, job.end_time) + ' — ' : ''}
                        {statusText(row)}
                      </p>
                    );
                  })}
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




