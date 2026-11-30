export async function getServerSideProps() { return { props: {} }; }
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin, LoadingState, ErrorAlert, SuccessAlert, EmptyState } from '../components/ui/Alert';
import { apiFetch, getUser } from '../lib/auth';
import { t } from '../lib/i18n';
import {
  POLICY_OPTIONS, buildUpdate, draftFrom, isDirty, mayChangePolicy, mayReadPolicy,
  noticeKeyFor, policyPath, readView,
} from '../lib/doctors/mobile-policy';

/* MP-17 / W4.3 — the doctor mobile-number duplicate policy screen.
 *
 * BR §9.6 makes a doctor's mobile number unique inside an organization; BR §9.7
 * names the platform administrator as the only role that may relax that, and
 * only as an exception the facility is given. The API already decides both
 * (`doctor/profile.py`: `GET` needs `doctor.manage`, `PATCH` needs `org.manage`
 * **and** `platform.admin`), so this screen *mirrors* it:
 *
 *  * the rule shown is the server's answer, never a frontend default: a missing
 *    or corrupt block reads as *unique*, exactly as the server reads it;
 *  * a save sends the one changed field only, so a no-op writes no audit row;
 *  * the controls are disabled — and the reason stated — for a caller the route
 *    would refuse, while the server still enforces it independently. A disabled
 *    radio button is not authorization.
 *
 * Prospective only: flipping the switch touches no doctor row (BR §9.6). It
 * decides whether the next colliding write is a refused save, and withdrawing it
 * does not merge or delete the duplicates created while it was on — those rows
 * are referenced by appointments and by the append-only audit trail. The screen
 * says so, because an operator who expects rows to merge would otherwise think
 * the save failed.
 */

export default function DoctorMobilePolicy() {
  const user = getUser();
  const orgId = (user && user.organization_id) || '';
  const mayRead = mayReadPolicy(user);
  const mayChange = mayChangePolicy(user);
  const noticeKey = noticeKeyFor(user);

  const [view, setView] = React.useState(null);
  const [draft, setDraft] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const [error, setError] = React.useState('');
  const [notice, setNotice] = React.useState('');

  React.useEffect(() => {
    if (!orgId || !mayRead) { setLoading(false); return undefined; }
    let live = true;
    setLoading(true);
    setError('');
    apiFetch(policyPath(orgId))
      .then((payload) => {
        if (!live) return;
        const next = readView(payload);
        setView(next);
        setDraft(draftFrom(next));
        setLoading(false);
      })
      .catch((e) => {
        if (!live) return;
        // The organization comes from the token; a foreign one is a 404 and the
        // message is shown as it arrived rather than reworded.
        setError((e && e.message) || String(e));
        setLoading(false);
      });
    return () => { live = false; };
  }, [orgId, mayRead]);

  const save = async () => {
    if (!view || !draft || saving || !mayChange) return;
    const built = buildUpdate(view, draft);
    if (!built.ok) { setError(t(built.error)); setNotice(''); return; }
    setSaving(true); setError(''); setNotice('');
    try {
      const payload = await apiFetch(policyPath(orgId), {
        method: 'PATCH', body: JSON.stringify(built.body),
      });
      const next = readView(payload);
      setView(next);
      setDraft(draftFrom(next));
      setNotice(t('dmSaved'));
    } catch (e) {
      // The server's refusal is shown verbatim: it names the rule that failed
      // (the 403 for a non-platform administrator, the 422 for an empty change).
      setError(t('dmSaveFailed') + ': ' + ((e && e.message) || e));
    } finally {
      setSaving(false);
    }
  };

  const choose = (value) => {
    setDraft({ allowDuplicateMobile: value });
    setNotice('');
  };

  return (
    <RequireLogin>
      <AppShell active="/doctor-mobile-policy"
        breadcrumbs={[{ label: t('dash'), href: '/dashboard' }, { label: t('doctorMobilePolicy') }]}>
        <h1 className="page-title">{t('doctorMobilePolicy')}</h1>
        <p className="org-ctx">{t('dmIntro')}</p>

        {error && <ErrorAlert>{error}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {noticeKey ? (
          <p className="org-ctx" data-testid="dm-read-only">{t(noticeKey)}</p>
        ) : null}

        {loading ? <LoadingState /> : !view || !draft ? (
          <EmptyState msg={t('dmUnavailable')} />
        ) : (
          <div className="card" data-testid="dm-form">
            <div className="form-group">
              <label>{t('dmQuestion')}</label>
              {POLICY_OPTIONS.map((choice) => (
                <label key={String(choice.value)} className="flex items-center gap-2"
                  data-testid={'dm-option-' + String(choice.value)}>
                  <input type="radio" name="allow_duplicate_mobile"
                    value={String(choice.value)}
                    checked={draft.allowDuplicateMobile === choice.value}
                    disabled={!mayChange}
                    onChange={() => choose(choice.value)} />
                  <span>{t(choice.labelKey)}</span>
                  <span className="org-ctx">{t(choice.hintKey)}</span>
                </label>
              ))}
            </div>

            <p className="org-ctx" data-testid="dm-prospective">{t('dmProspective')}</p>
            <p className="org-ctx" data-testid="dm-gates">{t('dmGates')}</p>

            {view.updatedAt && (
              <p className="org-ctx" data-testid="dm-updated">
                {t('dmLastChanged')} {view.updatedAt}
              </p>
            )}

            {mayChange && (
              <div className="flex items-center gap-2">
                <button className="btn" data-testid="dm-save"
                  disabled={saving || !isDirty(view, draft)} onClick={save}>
                  {saving ? t('pleaseWait') : t('save')}
                </button>
                <button className="btn-outline" data-testid="dm-reset"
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
