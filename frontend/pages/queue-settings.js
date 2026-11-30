export async function getServerSideProps() { return { props: {} }; }
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin, LoadingState, ErrorAlert, SuccessAlert, EmptyState } from '../components/ui/Alert';
import { apiFetch, can, getUser } from '../lib/auth';
import { t } from '../lib/i18n';
import {
  RESERVE_MODES, buildUpdate, configPath, draftFrom, isDirty, needsReserve,
  policyChoices, policyHintKey, readView, reserveLimit,
} from '../lib/queue/walk-in-config';
import { policyChoices as priorityPolicyChoices } from '../lib/queue/priority';
import DoctorNameAnnouncement from '../components/queue/DoctorNameAnnouncement';


/* MP-10 / W4.1 â€” the walk-in placement settings screen.
 *
 * BR Â§25 assigns the decision to the facility administrator ("Facility Admin
 * selects policy") and the option set to the platform ("Super Admin defines
 * available options/limits"). The API already decides both
 * (`organization/walk_in_config.py`), so this screen *mirrors* it:
 *
 *  * the options offered are the server's `allowed_walk_in_policies`, never the
 *    platform list compiled into the frontend;
 *  * a save sends the changed fields only, so a no-op does not write an audit row;
 *  * the screen refuses nothing on the server's behalf â€” it disables the controls
 *    for a caller without `org.manage` and shows the server's own 403/422 text
 *    when a request is refused anyway. Hiding a button is not authorization.
 *
 * Prospective only: changing the policy touches no queue row (BR Â§25). The screen
 * says so, because an operator who expects waiting patients to move would
 * otherwise think the save failed.
 */

export default function QueueSettings() {
  const user = getUser();
  const orgId = (user && user.organization_id) || '';
  const mayManage = can('org.manage');

  const [view, setView] = React.useState(null);
  const [draft, setDraft] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const [error, setError] = React.useState('');
  const [notice, setNotice] = React.useState('');

  React.useEffect(() => {
    if (!orgId) { setLoading(false); return undefined; }
    let live = true;
    setLoading(true);
    setError('');
    apiFetch(configPath(orgId))
      .then((payload) => {
        if (!live) return;
        const next = readView(payload);
        setView(next);
        setDraft(draftFrom(next));
        setLoading(false);
      })
      .catch((e) => {
        if (!live) return;
        setError((e && e.message) || String(e));
        setLoading(false);
      });
    return () => { live = false; };
  }, [orgId]);

  const save = async () => {
    if (!view || !draft || saving || !mayManage) return;
    const built = buildUpdate(view, draft);
    if (!built.ok) { setError(t(built.error)); setNotice(''); return; }
    setSaving(true); setError(''); setNotice('');
    try {
      const payload = await apiFetch(configPath(orgId), {
        method: 'PUT', body: JSON.stringify(built.body),
      });
      const next = readView(payload);
      setView(next);
      setDraft(draftFrom(next));
      setNotice(t('wcSaved'));
    } catch (e) {
      // The server's refusal is shown verbatim: it names the rule that failed.
      setError(t('wcSaveFailed') + ': ' + ((e && e.message) || e));
    } finally {
      setSaving(false);
    }
  };

  const setPolicy = (policy) => { setDraft({ ...draft, policy }); setNotice(''); };
  const setMode = (mode) => { setDraft({ ...draft, reserveMode: mode }); setNotice(''); };
  const setPriorityPolicy = (priorityPolicy) => {
    setDraft({ ...draft, priorityPolicy });
    setNotice('');
  };
  const setValue = (value) => {
    setDraft({ ...draft, reserveValue: value === '' ? '' : Number(value) });
    setNotice('');
  };

  return (
    <RequireLogin>
      <AppShell active="/queue-settings"
        breadcrumbs={[{ label: t('dash'), href: '/dashboard' }, { label: t('queueSettings') }]}>
        <h1 className="page-title">{t('queueSettings')}</h1>
        <p className="org-ctx">{t('wcIntro')}</p>

        {error && <ErrorAlert>{error}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {!mayManage && <p className="org-ctx" data-testid="wc-read-only">{t('wcReadOnly')}</p>}

        {loading ? <LoadingState /> : !view || !draft ? (
          <EmptyState msg={t('wcUnavailable')} />
        ) : (
          <div className="card" data-testid="wc-form">
            <div className="form-group">
              <label>{t('placementPolicy')}</label>
              {policyChoices(view).map((choice) => (
                <label key={choice.value} className="flex items-center gap-2"
                  data-testid={'wc-policy-' + choice.value}>
                  <input type="radio" name="walk_in_policy" value={choice.value}
                    checked={draft.policy === choice.value} disabled={!mayManage}
                    onChange={() => setPolicy(choice.value)} />
                  <span>{t(choice.labelKey)}</span>
                  <span className="org-ctx">{t(policyHintKey(choice.value))}</span>
                </label>
              ))}
            </div>

            {needsReserve(draft.policy) && (
              <div className="form-group" data-testid="wc-reserve">
                <label>{t('wcReserve')}</label>
                <div className="flex items-center gap-2">
                  <select value={draft.reserveMode} disabled={!mayManage}
                    onChange={(e) => setMode(e.target.value)}>
                    {RESERVE_MODES.map((mode) => (
                      <option key={mode} value={mode}>
                        {t(mode === 'count' ? 'wcModeCount' : 'wcModePercent')}
                      </option>
                    ))}
                  </select>
                  <input type="number" min="0" max={reserveLimit(view, draft.reserveMode)}
                    value={draft.reserveValue} disabled={!mayManage}
                    onChange={(e) => setValue(e.target.value)} style={{ width: 100 }} />
                  <span className="org-ctx">
                    {t('wcReserveMax')} {reserveLimit(view, draft.reserveMode)}
                  </span>
                </div>
                <p className="org-ctx">{t('wcReserveHint')}</p>
              </div>
            )}

            <p className="org-ctx" data-testid="wc-prospective">{t('wcProspective')}</p>

            {/* MP-09 / BR §28.6 — priority ordering is the facility's decision.
                The server validates the value against the platform set and
                audits the change with the rest of `queue_config`. */}
            <div className="form-group" data-testid="wc-priority-policy">
              <label>{t('priorityPolicy')}</label>
              {priorityPolicyChoices().map((choice) => (
                <label key={choice.value} className="flex items-center gap-2"
                  data-testid={'wc-priority-' + choice.value}>
                  <input type="radio" name="priority_policy" value={choice.value}
                    checked={draft.priorityPolicy === choice.value}
                    disabled={!mayManage}
                    onChange={() => setPriorityPolicy(choice.value)} />
                  <span>{t(choice.labelKey)}</span>
                  <span className="org-ctx">{t(choice.hintKey)}</span>
                </label>
              ))}
              <p className="org-ctx">{t('priorityHint')}</p>
            </div>

            {mayManage && (
              <div className="flex items-center gap-2">
                <button className="btn" data-testid="wc-save"
                  disabled={saving || !isDirty(view, draft)} onClick={save}>
                  {saving ? t('pleaseWait') : t('save')}
                </button>
                <button className="btn-outline" data-testid="wc-reset"
                  disabled={saving || !isDirty(view, draft)}
                  onClick={() => { setDraft(draftFrom(view)); setError(''); setNotice(''); }}>
                  {t('cancel')}
                </button>
              </div>
            )}
          </div>
        )}

        {/* Owner decision 2026-11-30 — Include Doctor's Name in Queue
            Announcements (supersedes OD-3 / ANN-007). Separate card, separate
            endpoint, and resolved server-side per entry; this screen only
            chooses the policy. */}
        <DoctorNameAnnouncement orgId={orgId} />
      </AppShell>
    </RequireLogin>
  );
}
