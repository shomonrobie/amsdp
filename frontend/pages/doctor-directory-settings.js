export async function getServerSideProps() { return { props: {} }; }
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin, LoadingState, ErrorAlert, SuccessAlert, EmptyState } from '../components/ui/Alert';
import { apiFetch, getUser } from '../lib/auth';
import { t } from '../lib/i18n';
import {
  buildUpdate, configPath, draftFrom, isDirty, mayChangeVisibility,
  noticeKeyFor, readView, visibilityChoices,
} from '../lib/doctors/directory-visibility';

/* P-DRS-3 — the doctor-directory visibility setting (owner decision 2026-12-02).
 *
 * The Product Owner made this **administrator-configurable** with two modes:
 * `own_profile_only` (the default) and `branch_directory_read_only`. The API
 * already decides it (`organization/doctor_directory_config.py`: `GET` for any
 * member, `PUT` for `org.manage`), so this screen *mirrors* it:
 *
 *  * the options offered are the server's `allowed_modes`, never a list compiled
 *    into the frontend;
 *  * a save sends the changed field only, so a no-op writes no audit row;
 *  * the controls are disabled for a caller without `org.manage` — and the
 *    screen says the server is what refuses, because hiding a button has never
 *    been authorization in this project;
 *  * the effective mode is described in the words a doctor would use, since that
 *    is whose experience the setting changes.
 *
 * Nothing here restarts a service or moves data: the mode is read on the next
 * request by the doctor service, so a change applies immediately and touches no
 * doctor record.
 */

export default function DoctorDirectorySettings() {
  const user = getUser();
  const orgId = (user && user.organization_id) || '';
  const mayManage = mayChangeVisibility(user);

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

  const pick = (visibility) => { setDraft({ visibility }); setNotice(''); };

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
      setNotice(t('ddSaved'));
    } catch (e) {
      // The server's refusal is shown verbatim: it names the rule that failed.
      setError(t('ddSaveFailed') + ': ' + ((e && e.message) || e));
    } finally {
      setSaving(false);
    }
  };

  const readOnlyKey = noticeKeyFor(user);

  return (
    <RequireLogin>
      <AppShell active="/doctor-directory-settings"
        breadcrumbs={[{ label: t('dash'), href: '/dashboard' },
          { label: t('doctorDirectorySettings') }]}>
        <h1 className="page-title">{t('doctorDirectorySettings')}</h1>
        <p className="org-ctx">{t('ddIntro')}</p>

        {error && <ErrorAlert>{error}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {readOnlyKey && (
          <p className="org-ctx" data-testid="dd-read-only">{t(readOnlyKey)}</p>
        )}

        {loading ? <LoadingState /> : !view || !draft ? (
          <EmptyState msg={t('ddUnavailable')} />
        ) : (
          <div className="card" data-testid="dd-form">
            <fieldset className="form-group" disabled={!mayManage}>
              <legend>{t('ddMode')}</legend>
              {visibilityChoices(view).map((choice) => (
                <label key={choice.value} className="flex items-center gap-2"
                  data-testid={'dd-mode-' + choice.value}>
                  <input type="radio" name="visibility" value={choice.value}
                    checked={draft.visibility === choice.value}
                    disabled={!mayManage}
                    onChange={() => pick(choice.value)} />
                  <span>{t(choice.labelKey)}</span>
                  <span className="org-ctx">{t(choice.hintKey)}</span>
                </label>
              ))}
            </fieldset>

            <p className="org-ctx" data-testid="dd-effective">
              {view.branchDirectory ? t('ddDoctorBranchNotice') : t('ddDoctorOwnNotice')}
            </p>
            {/* An organization that has never saved the setting is *using* the
                default rather than having chosen it; saying so prevents an
                operator from mistaking the default for a decision. */}
            {!view.stored && (
              <p className="org-ctx" data-testid="dd-default">{t('ddDefaultNote')}</p>
            )}
            {view.stored && (
              <p className="org-ctx" data-testid="dd-updated">
                {t('ddUpdated')}: {view.updatedAt}
              </p>
            )}

            {mayManage && (
              <div className="flex items-center gap-2">
                <button className="btn" data-testid="dd-save"
                  disabled={saving || !isDirty(view, draft)} onClick={save}>
                  {saving ? t('pleaseWait') : t('save')}
                </button>
                <button className="btn-outline" data-testid="dd-reset"
                  disabled={saving || !isDirty(view, draft)}
                  onClick={() => { setDraft(draftFrom(view)); setError(''); setNotice(''); }}>
                  {t('cancel')}
                </button>
              </div>
            )}
          </div>
        )}
      </AppShell>
    </RequireLogin>
  );
}
