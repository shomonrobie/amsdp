import React from 'react';
import { ErrorAlert, LoadingState, SuccessAlert, EmptyState } from '../ui/Alert';
import { apiFetch, getUser } from '../../lib/auth';
import { t } from '../../lib/i18n';
import {
  BRANCH_VALUES, INHERIT, ORGANIZATION_VALUES, PLATFORM_VALUES,
  branchChoiceLabelKey, draftFrom, isDirty, mayManageOrganization,
  mayManagePlatform, organizationChoiceHintKey, organizationChoiceLabelKey,
  organizationOverridesPlatform, organizationPath, platformChoiceLabelKey,
  readOrgView, savePlan, sourceLabelKey, stateLabelKey,
} from '../../lib/queue/doctor-name-announcement';

/* Include Doctor's Name in Queue Announcements — owner decision, 2026-11-30.
 *
 * This card supersedes OD-3 / ANN-007, which deliberately kept the doctor's name
 * out of the audible announcement. The new requirement gives three authorities and
 * one precedence: an explicit branch value, then the Organization Admin's
 * organization-wide value, then the AMSDP Admin's organization-level policy, then
 * the safe default — disabled.
 *
 * The server resolves that (`common/config.py::get_doctor_name_announcement_config`)
 * and publishes `include_doctor_name` on every queue entry, so nothing here decides
 * what is spoken. This card only *chooses* the policy, and it mirrors the same three
 * states the API accepts:
 *
 *  * organization: enabled / disabled / follow-the-AMSDP-Admin-policy (`follow` is
 *    the absence of a decision, sent as DELETE — never as `false`, which is a
 *    decision to stay silent);
 *  * each branch: inherit / enabled / disabled, with the value that actually
 *    results and the authority it came from, so an override is never mistaken for
 *    an inherited value;
 *  * and, for a platform administrator only, the AMSDP Admin slot — shown
 *    *alongside* an Organization Admin decision rather than replacing it, because
 *    the requirement is that one authority's write never silently erases
 *    another's.
 *
 * Saving is one ordered plan (weakest authority first) built by `savePlan`, so the
 * requests cannot be reordered in the UI, and only changed scopes are sent. The
 * screen repeats the server's own refusal text when a write is refused: a hidden
 * control is not authorization, and neither is a disabled one.
 */
export default function DoctorNameAnnouncement({ orgId }) {
  const user = getUser();
  const mayWrite = mayManageOrganization(user);
  const mayPlatform = mayManagePlatform(user);

  const [view, setView] = React.useState(null);
  const [draft, setDraft] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  /* Two errors, not one. A *load* failure leaves nothing to show and belongs at the
     top of the page; a *save* failure has to appear where the operator already is —
     beside the controls that failed. Collapsing them into a single `error` put every
     save message above the cards, off-screen after a save at the bottom of a long
     page. (O-P3A6-24) */
  const [loadError, setLoadError] = React.useState('');
  const [saveError, setSaveError] = React.useState('');
  const [notice, setNotice] = React.useState('');

  const adopt = (payload) => {
    const next = readOrgView(payload);
    setView(next);
    setDraft(draftFrom(next));
    return next;
  };

  React.useEffect(() => {
    if (!orgId) { setLoading(false); return undefined; }
    let live = true;
    setLoading(true);
    setLoadError('');
    apiFetch(organizationPath(orgId))
      .then((payload) => { if (live) { adopt(payload); setLoading(false); } })
      .catch((e) => {
        if (!live) return;
        setLoadError((e && e.message) || String(e));
        setLoading(false);
      });
    return () => { live = false; };
  }, [orgId]);

  const save = async () => {
    if (!view || !draft || saving || !mayWrite) return;
    const plan = savePlan(view, draft, { mayManagePlatform: mayPlatform });
    if (!plan.ok) { setSaveError(t(plan.error)); setNotice(''); return; }
    setSaving(true); setSaveError(''); setNotice('');
    try {
      for (const request of plan.requests) {
        await apiFetch(request.path, {
          method: request.method,
          body: request.body === null ? undefined : JSON.stringify(request.body),
        });
      }
      // Re-read rather than trusting the last response: the platform write
      // answers about the platform slot, not about this organization's branches.
      adopt(await apiFetch(organizationPath(orgId)));
      setNotice(t('dnaSaved'));
    } catch (e) {
      // A refusal mid-plan may have applied the earlier, weaker writes, so the
      // card re-reads before it reports — and keeps the server's own message.
      const message = (e && e.message) || String(e);
      try { adopt(await apiFetch(organizationPath(orgId))); } catch (ignored) { /* keep the first error */ }
      setSaveError(t('dnaSaveFailed') + ': ' + message);
    } finally {
      setSaving(false);
    }
  };

  if (!orgId) return null;
  if (loading && !view) return <LoadingState />;
  if (!view || !draft) return <EmptyState msg={t('dnaUnavailable')} />;

  const rows = view.branches;
  const dirty = isDirty(view, draft);
  const setOrganization = (value) => { setDraft({ ...draft, organization: value }); setNotice(''); };
  const setPlatform = (value) => { setDraft({ ...draft, platform: value }); setNotice(''); };
  const setBranch = (branchId, value) => {
    setDraft({ ...draft, branches: { ...draft.branches, [branchId]: value } });
    setNotice('');
  };


  return (
    <div className="card" data-testid="dna-panel">
      <h2 className="card-title" data-testid="dna-title">{t('dnaTitle')}</h2>
      <p className="help-text">{t('dnaIntro')}</p>

      {loadError && <ErrorAlert>{loadError}</ErrorAlert>}
      {!mayWrite && <p className="help-text" data-testid="dna-read-only">{t('dnaReadOnly')}</p>}

      {/* The Organization Admin's organization-wide value. `follow` is the
          absence of a decision, not "disabled": the two differ, and the radio
          group keeps them apart. A `<fieldset>`/`<legend>` gives the group an
          accessible name; a bare `<label>` beside the radios named nothing and
          left a screen reader announcing three unlabelled radio buttons. */}
      <fieldset className="form-group" data-testid="dna-organization">
        <legend>{t('dnaOrganizationTitle')}</legend>
        {ORGANIZATION_VALUES.map((value) => (
          <label key={value} className="choice-row"
            data-testid={'dna-organization-' + value}>
            <input type="radio" name="organization_include_doctor_name" value={value}
              checked={draft.organization === value} disabled={!mayWrite}
              onChange={() => setOrganization(value)} />
            <span className="choice-hint">{t(organizationChoiceLabelKey(value))}</span>
            <span className="org-ctx">{t(organizationChoiceHintKey(value))}</span>
          </label>
        ))}
        <p className="help-text" data-testid="dna-organization-effective">
          {t('dnaEffective')}: {t(stateLabelKey(view.includeDoctorName))}
          {' · '}{t(sourceLabelKey(view.source))}
        </p>
        {view.organization.updatedBy && (
          <p className="help-text" data-testid="dna-organization-updated">
            {t('dnaUpdatedBy')}: {view.organization.updatedBy}
          </p>
        )}
        <p className="help-text">{t('dnaOrganizationHint')}</p>
      </fieldset>

      {/* The AMSDP Admin slot. Shown to a platform administrator only, and shown
          even when the Organization Admin has decided — the point is that both
          decisions are visible and neither erases the other. */}
      {mayPlatform && (
        <fieldset className="form-group" data-testid="dna-platform">
          <legend>{t('dnaPlatformTitle')}</legend>
          {PLATFORM_VALUES.map((value) => (
            <label key={value} className="choice-row"
              data-testid={'dna-platform-' + value}>
              <input type="radio" name="platform_include_doctor_name" value={value}
                checked={draft.platform === value}
                onChange={() => setPlatform(value)} />
              <span className="choice-hint">{t(platformChoiceLabelKey(value))}</span>
            </label>
          ))}
          <p className="help-text">{t('dnaPlatformHint')}</p>
          {organizationOverridesPlatform(view) && (
            <p className="help-text" data-testid="dna-platform-overridden">
              {t('dnaPlatformOverridden')}
            </p>
          )}
        </fieldset>
      )}

      {/* Per-branch overrides. Absence is `inherit`; an override is named as an
          override, and the resolved value beside it is the server's own. */}
      {rows.length > 0 && (
        <fieldset className="form-group" data-testid="dna-branches">
          <legend>{t('dnaBranchesTitle')}</legend>
          <p className="help-text" data-testid="dna-branch-summary">
            {view.summary.effectiveEnabled}{' / '}{view.summary.total}
            {' '}{t('dnaAnnouncing')}
            {' · '}{view.summary.inheriting}{' '}{t('dnaBranchInherit')}
          </p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>{t('dnaBranch')}</th>
                  <th>{t('dnaBranchSetting')}</th>
                  <th>{t('dnaEffective')}</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={row.branchId} data-testid={'dna-branch-' + row.branchId}>
                    {/* The name is not an identity: two branches in the demo
                        organization are both called "Uttara Branch". The code is
                        what tells them apart, so it is printed, not hidden — no
                        record is renamed, merged or removed. (O-P3A6-24) */}
                    <td>
                      <span data-testid={'dna-branch-name-' + row.branchId}>
                        {row.branchName || row.branchCode || row.branchId}
                      </span>
                      {row.branchCode && row.branchName && (
                        <span className="branch-code">
                          {' '}<span data-testid={'dna-branch-code-' + row.branchId}>{row.branchCode}</span>
                        </span>
                      )}
                    </td>
                    <td>
                      <select value={draft.branches[row.branchId] || INHERIT}
                        disabled={!mayWrite}
                        aria-label={t('dnaBranchSetting') + ': '
                          + (row.branchName || row.branchCode || row.branchId)}
                        data-testid={'dna-branch-setting-' + row.branchId}
                        onChange={(e) => setBranch(row.branchId, e.target.value)}>
                        {BRANCH_VALUES.map((value) => (
                          <option key={value} value={value}>{t(branchChoiceLabelKey(value))}</option>
                        ))}
                      </select>
                    </td>
                    <td>
                      {t(stateLabelKey(row.includeDoctorName))}
                      {' · '}{t(sourceLabelKey(row.source))}
                      {row.branchOverridesOrganization && (
                        <span className="org-ctx"> {t('dnaOverridesOrganization')}</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="help-text">{t('dnaBranchesHint')}</p>
        </fieldset>
      )}

      {/* Two limits stated, because both surprise operators: a recorded voice
          pack cannot say an arbitrary name, and an unspeakable name must never
          silence an announcement. Neither is a bug, so neither is hidden. */}
      <p className="help-text" data-testid="dna-voice-note">{t('dnaVoiceNote')}</p>
      <p className="help-text">{t('dnaUnspeakable')}</p>

      {mayWrite && (
        <div className="card-section">
          {/* Feedback sits *here*, beside the button that produced it, and the
              region is in the DOM before the text arrives — a `role="status"`
              added at the same moment as its content is often not announced.
              Success is `status` (polite); a failure keeps `alert` (assertive)
              from the shared ErrorAlert, and is never mixed into the same
              region, so a refusal cannot be read out as a success. */}
          <div className="card-feedback" role="status" aria-live="polite"
            data-testid="dna-feedback">
            {notice && <SuccessAlert>{notice}</SuccessAlert>}
          </div>
          <div className="card-feedback" data-testid="dna-feedback-error">
            {saveError && <ErrorAlert>{saveError}</ErrorAlert>}
          </div>
          <div className="flex items-center gap-2">
            <button className="btn" data-testid="dna-save"
              aria-label={t('save') + ' — ' + t('dnaTitle')}
              disabled={saving || !dirty} onClick={save}>
              {saving ? t('pleaseWait') : t('save')}
            </button>
            {/* The identifier used to be `doctorNameDraft`, which is defined
                nowhere and not imported: pressing Cancel threw a ReferenceError
                and the draft stayed changed. The function that restores the
                persisted values is `draftFrom`, the same one `adopt` uses.
                (O-P3A6-24) */}
            <button className="btn-outline" data-testid="dna-reset"
              aria-label={t('cancel') + ' — ' + t('dnaTitle')}
              disabled={saving || !dirty}
              onClick={() => { setDraft(draftFrom(view)); setSaveError(''); setNotice(''); }}>
              {t('cancel')}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

