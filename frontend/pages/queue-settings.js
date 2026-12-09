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
  /* A load failure and a save failure belong in different places: the first at the
     top of the page (there is no card to put it in), the second beside the button
     that failed. One shared `error` put both above the cards, where a save at the
     bottom of the page scrolled it out of sight. (O-P3A6-24) */
  const [loadError, setLoadError] = React.useState('');
  const [saveError, setSaveError] = React.useState('');
  const [notice, setNotice] = React.useState('');

  React.useEffect(() => {
    if (!orgId) { setLoading(false); return undefined; }
    let live = true;
    setLoading(true);
    setLoadError('');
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
        setLoadError((e && e.message) || String(e));
        setLoading(false);
      });
    return () => { live = false; };
  }, [orgId]);

  const save = async () => {
    if (!view || !draft || saving || !mayManage) return;
    const built = buildUpdate(view, draft);
    if (!built.ok) { setSaveError(t(built.error)); setNotice(''); return; }
    setSaving(true); setSaveError(''); setNotice('');
    try {
      const payload = await apiFetch(configPath(orgId), {
        method: 'PUT', body: JSON.stringify(built.body),
      });
      const next = readView(payload);
      setView(next);
      setDraft(draftFrom(next));
      // Set only after the server answered: a notice is a confirmation, not a hope.
      setNotice(t('wcSaved'));
    } catch (e) {
      // The server's refusal is shown verbatim: it names the rule that failed.
      setSaveError(t('wcSaveFailed') + ': ' + ((e && e.message) || e));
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
        <p className="help-text">{t('wcIntro')}</p>

        {loadError && <ErrorAlert>{loadError}</ErrorAlert>}
        {!mayManage && <p className="help-text" data-testid="wc-read-only">{t('wcReadOnly')}</p>}

        {loading ? <LoadingState /> : !view || !draft ? (
          <EmptyState msg={t('wcUnavailable')} />
        ) : (
          <div className="card" data-testid="wc-form">
            {/* `<fieldset>`/`<legend>`, not a bare `<label>` above a stack of
                radios: the legend is what gives the group an accessible name, and
                it also makes the browser treat the radios as one group. The
                precedents are `doctor-directory-settings.js` and
                `queue-displays.js`. (O-P3A6-24) */}
            <fieldset className="form-group" data-testid="wc-policy-group">
              <legend>{t('placementPolicy')}</legend>
              {policyChoices(view).map((choice) => (
                <label key={choice.value} className="choice-row"
                  data-testid={'wc-policy-' + choice.value}>
                  <input type="radio" name="walk_in_policy" value={choice.value}
                    checked={draft.policy === choice.value} disabled={!mayManage}
                    onChange={() => setPolicy(choice.value)} />
                  <span className="choice-hint">{t(choice.labelKey)}</span>
                  <span className="org-ctx">{t(policyHintKey(choice.value))}</span>
                </label>
              ))}

              {needsReserve(draft.policy) && (
                <div className="form-group" data-testid="wc-reserve" role="group"
                  aria-label={t('wcReserve')}>
                  <label htmlFor="wc-reserve-mode">{t('wcReserve')}</label>
                  <div className="flex items-center gap-2">
                    <select id="wc-reserve-mode" value={draft.reserveMode}
                      disabled={!mayManage}
                      aria-label={t('wcReserveModeLabel')}
                      onChange={(e) => setMode(e.target.value)}>
                      {RESERVE_MODES.map((mode) => (
                        <option key={mode} value={mode}>
                          {t(mode === 'count' ? 'wcModeCount' : 'wcModePercent')}
                        </option>
                      ))}
                    </select>
                    <input type="number" min="0" max={reserveLimit(view, draft.reserveMode)}
                      value={draft.reserveValue} disabled={!mayManage}
                      aria-label={t('wcReserveAmount')}
                      onChange={(e) => setValue(e.target.value)} style={{ width: 100 }} />
                    <span className="org-ctx">
                      {t('wcReserveMax')} {reserveLimit(view, draft.reserveMode)}
                    </span>
                  </div>
                  <p className="help-text">{t('wcReserveHint')}</p>
                </div>
              )}

              {/* Inside the group it explains, immediately after the control it is
                  about — it used to sit between the two policy groups, where it
                  read as a heading for the priority setting instead. */}
              <p className="help-text" data-testid="wc-prospective">{t('wcProspective')}</p>
            </fieldset>

            {/* MP-09 / BR §28.6 — priority ordering is the facility's decision.
                The server validates the value against the platform set and
                audits the change with the rest of `queue_config`. It is an
                independent setting, so it gets its own group and its own divider;
                the walk-in policy above neither implies nor changes it. */}
            <div className="card-section">
              <fieldset className="form-group" data-testid="wc-priority-policy">
                <legend>{t('priorityPolicy')}</legend>
                {priorityPolicyChoices().map((choice) => (
                  <label key={choice.value} className="choice-row"
                    data-testid={'wc-priority-' + choice.value}>
                    <input type="radio" name="priority_policy" value={choice.value}
                      checked={draft.priorityPolicy === choice.value}
                      disabled={!mayManage}
                      onChange={() => setPriorityPolicy(choice.value)} />
                    <span className="choice-hint">{t(choice.labelKey)}</span>
                    <span className="org-ctx">{t(choice.hintKey)}</span>
                  </label>
                ))}
                <p className="help-text">{t('priorityHint')}</p>
              </fieldset>
            </div>

            {mayManage && (
              <div className="card-section">
                {/* The feedback lives beside the buttons that produced it. The
                    success region is always mounted, because a live region that
                    appears together with its text is frequently not announced.
                    Failures keep `role="alert"` from ErrorAlert in a separate
                    region, so a refusal can never be read out as a save. */}
                <div className="card-feedback" role="status" aria-live="polite"
                  data-testid="wc-feedback">
                  {notice && <SuccessAlert>{notice}</SuccessAlert>}
                </div>
                <div className="card-feedback" data-testid="wc-feedback-error">
                  {saveError && <ErrorAlert>{saveError}</ErrorAlert>}
                </div>
                <div className="flex items-center gap-2">
                  {/* Both cards on this page have a button labelled "Save". The
                      visible label stays — the design does not change — and the
                      accessible name says which setting it saves, so a
                      screen-reader user is not offered two identical buttons. */}
                  <button className="btn" data-testid="wc-save"
                    aria-label={t('save') + ' — ' + t('placementPolicy')}
                    disabled={saving || !isDirty(view, draft)} onClick={save}>
                    {saving ? t('pleaseWait') : t('save')}
                  </button>
                  <button className="btn-outline" data-testid="wc-reset"
                    aria-label={t('cancel') + ' — ' + t('placementPolicy')}
                    disabled={saving || !isDirty(view, draft)}
                    onClick={() => { setDraft(draftFrom(view)); setSaveError(''); setNotice(''); }}>
                    {t('cancel')}
                  </button>
                  {/* `wcNoChanges` was unreachable: the Save button is disabled
                      until something differs, so the sentence could never appear.
                      The button stays disabled — enabling a no-op action just to
                      show a message would be worse — and the sentence explains the
                      disabled state instead. */}
                  {!isDirty(view, draft) && (
                    <span className="help-text" data-testid="wc-no-changes">
                      {t('wcNoChanges')}
                    </span>
                  )}
                </div>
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
