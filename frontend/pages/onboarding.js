/* VS-03 — the self-service onboarding form.
 *
 * Public by design: the person filling this in has no principal yet, so the page
 * carries no token and calls no authenticated read.  What it must *not* do is
 * promise something the server has not confirmed — the success panel appears
 * only after `201`/`200`, and every other outcome is a message with a retry
 * that is safe by construction.
 *
 * The retry safety is not in this file: it is `lib/onboarding.js` holding one
 * idempotency key per form in `sessionStorage`.  This page's part is to disable
 * the button while a submission is in flight (so one click is one request), to
 * keep the key when the network fails, and to discard it only when the outcome
 * is final.
 *
 * Mobile-first and keyboard-usable: labels above full-width inputs, native
 * controls, a native `<select>` for the type, and visible focus.  Every string
 * comes from `t()`, so both locales are real and a missing key is visible.
 */
import React, { useState } from 'react';
import { t, getLocale, setLocale } from '../lib/i18n';
import {
  ORG_TYPES, ORG_TYPE_LABELS, OUTCOME_KEYS, buildPayload, clearKey,
  formFingerprint, keyForForm, readOutcome, validateOnboarding,
} from '../lib/onboarding';

const label = { display: 'block', fontWeight: 'bold', marginTop: '0.75rem' };
const field = {
  width: '100%', padding: '0.6rem', border: '1px solid #767676',
  borderRadius: '4px', fontSize: '1rem', boxSizing: 'border-box',
};
const box = {
  maxWidth: '560px', margin: '1rem auto', background: '#fff',
  padding: '1.25rem', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
};

/** One labelled field.  A field-level problem is announced, not coloured only. */
function Field({ id, textKey, value, onChange, type = 'text', problem, hint }) {
  return (
    <div>
      <label htmlFor={id} style={label}>{t(textKey)}</label>
      <input
        id={id} name={id} type={type} value={value || ''} onChange={onChange}
        style={field} autoComplete="off"
        aria-invalid={problem ? 'true' : 'false'}
        aria-describedby={problem ? `${id}-problem` : hint ? `${id}-hint` : undefined}
      />
      {problem && (
        <p id={`${id}-problem`} role="alert" style={{ color: '#d32f2f', margin: '0.25rem 0 0', fontSize: '0.85rem' }}>
          {t(problem)}
        </p>
      )}
      {!problem && hint && (
        <p id={`${id}-hint`} style={{ color: '#666', margin: '0.25rem 0 0', fontSize: '0.8rem' }}>
          {t(hint)}
        </p>
      )}
    </div>
  );
}

export default function Onboarding() {
  const [form, setForm] = useState({ facilityType: 'hospital' });
  const [problems, setProblems] = useState([]);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState(null);
  const [done, setDone] = useState(null);

  const set = (name) => (event) => setForm({ ...form, [name]: event.target.value });
  const problemFor = (name) => {
    const hit = problems.find((p) => p.field === name);
    return hit ? hit.key : '';
  };

  const submit = async (event) => {
    event.preventDefault();
    if (busy) return;
    const found = validateOnboarding(form);
    setProblems(found);
    if (found.length) {
      setNotice({ tone: 'error', text: t('onboardInvalid') });
      return;
    }
    setBusy(true);
    setNotice({ tone: 'progress', text: t('onboardSubmitting') });
    const state = { ...form, locale: getLocale() };
    const storage = window.sessionStorage;
    const key = keyForForm(storage, formFingerprint(state));
    try {
      const response = await fetch('/api/v1/onboarding/requests', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Idempotency-Key': key },
        body: JSON.stringify(buildPayload(state)),
      });
      const body = await response.json().catch(() => ({}));
      const outcome = readOutcome(response.status, body);
      if (outcome.kind === 'created' || outcome.kind === 'replayed') {
        clearKey(storage);
        setDone({ kind: outcome.kind, id: outcome.id });
        setNotice(null);
      } else {
        if (outcome.kind === 'key-conflict') clearKey(storage);
        setNotice({ tone: 'error', text: t(OUTCOME_KEYS[outcome.kind]) });
      }
    } catch (error) {
      /* The request may or may not have reached the server.  The key stays, so
       * the retry takes the replay path and creates nothing new. */
      setNotice({ tone: 'error', text: t('onboardNetwork') });
    } finally {
      setBusy(false);
    }
  };

  const toggleLocale = (event) => {
    event.preventDefault();
    setLocale(getLocale() === 'bn' ? 'en' : 'bn');
    window.location.reload();
  };

  if (done) {
    return (
      <main style={box}>
        <h1 style={{ color: '#1a5c7a', marginTop: 0 }}>{t('onboardTitle')}</h1>
        <div role="status" style={{ background: '#e8f5e9', border: '1px solid #a5d6a7', borderRadius: '6px', padding: '1rem' }}>
          <p style={{ margin: 0 }}>{t(OUTCOME_KEYS[done.kind])}</p>
          {done.id && (
            <p style={{ margin: '0.5rem 0 0', fontSize: '0.8rem', color: '#555' }}>
              {done.id}
            </p>
          )}
        </div>
        <p style={{ marginTop: '1rem' }}>
          <a href="/login" style={{ color: '#1a5c7a' }}>{t('goLogin')}</a>
        </p>
      </main>
    );
  }

  return (
    <main style={box}>
      <h1 style={{ color: '#1a5c7a', marginTop: 0, fontSize: '1.4rem' }}>
        {t('onboardTitle')}
      </h1>
      <p style={{ color: '#555', marginTop: 0 }}>{t('onboardIntro')}</p>

      <form onSubmit={submit} noValidate>
        <h2 style={{ fontSize: '1.05rem', marginBottom: 0 }}>{t('onboardOrgSection')}</h2>
        <Field id="orgName" textKey="onboardOrg" value={form.orgName}
          onChange={set('orgName')} problem={problemFor('orgName')} />
        <Field id="orgCode" textKey="onboardOrgCode" value={form.orgCode}
          onChange={set('orgCode')} problem={problemFor('orgCode')} />
        <div>
          <label htmlFor="facilityType" style={label}>{t('onboardType')}</label>
          <select id="facilityType" name="facilityType" value={form.facilityType}
            onChange={set('facilityType')} style={field}>
            {ORG_TYPES.map((value) => (
              <option key={value} value={value}>
                {ORG_TYPE_LABELS[value][getLocale()] || ORG_TYPE_LABELS[value].en}
              </option>
            ))}
          </select>
        </div>
        <Field id="address" textKey="onboardAddress" value={form.address}
          onChange={set('address')} />

        <h2 style={{ fontSize: '1.05rem', marginBottom: 0 }}>{t('onboardAdminSection')}</h2>
        <Field id="adminUsername" textKey="onboardUsername" value={form.adminUsername}
          onChange={set('adminUsername')} problem={problemFor('adminUsername')} />
        <Field id="adminPassword" textKey="onboardPassword" type="password"
          value={form.adminPassword} onChange={set('adminPassword')}
          problem={problemFor('adminPassword')} />
        <Field id="adminDisplayName" textKey="onboardDisplayName"
          value={form.adminDisplayName} onChange={set('adminDisplayName')}
          problem={problemFor('adminDisplayName')} />
        <Field id="adminMobile" textKey="onboardMobile" type="tel"
          value={form.adminMobile} onChange={set('adminMobile')} />

        <h2 style={{ fontSize: '1.05rem', marginBottom: 0 }}>{t('onboardBranchSection')}</h2>
        <Field id="branchName" textKey="onboardBranch" value={form.branchName}
          onChange={set('branchName')} />
        <Field id="branchCode" textKey="onboardBranchCode" value={form.branchCode}
          onChange={set('branchCode')} />

        <button type="submit" disabled={busy} aria-busy={busy ? 'true' : 'false'}
          style={{
            marginTop: '1.25rem', width: '100%', padding: '0.7rem',
            background: busy ? '#9db7c4' : '#1a5c7a', color: '#fff', border: 'none',
            borderRadius: '4px', fontSize: '1rem', cursor: busy ? 'progress' : 'pointer',
          }}>
          {busy ? t('onboardSubmitting') : t('onboardSubmit')}
        </button>
      </form>

      {notice && (
        <p role={notice.tone === 'error' ? 'alert' : 'status'}
          style={{
            marginTop: '1rem',
            color: notice.tone === 'error' ? '#d32f2f' : '#1a5c7a',
          }}>
          {notice.text}
        </p>
      )}

      <p style={{ fontSize: '0.8rem', color: '#666' }}>{t('onboardRetrySafe')}</p>
      <p style={{ textAlign: 'center', marginBottom: 0 }}>
        <a href="#" onClick={toggleLocale} style={{ color: '#1a5c7a' }}>
          {t('homeT')}
        </a>
      </p>
    </main>
  );
}
