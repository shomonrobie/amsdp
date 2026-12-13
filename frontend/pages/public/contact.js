import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { SITE } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';
import { normalizeMobile } from '../../lib/phone';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Contact() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  const [phone, setPhone] = React.useState('');
  const [error, setError] = React.useState('');
  const [state, setState] = React.useState('idle');
  function submit(e) {
    e.preventDefault();
    try { normalizeMobile(phone); setError(''); } catch (err) { setError(t('pubInvalidPhone')); return; }
    if (!SITE.contactEndpoint) setState('unavailable');
  }
  return (
    <PublicLayout locale={locale} active="/public/contact">
      <PublicHead locale={locale} path="/public/contact" title={locale === 'bn' ? 'AMSDP যোগাযোগ' : 'Contact AMSDP'} description={t('pubContactBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubContactEyebrow')}</div><h1>{t('pubContactTitle')}</h1><p>{t('pubContactBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-two-col">
        <form className="pub-panel pub-form" onSubmit={submit} noValidate>
          <div className="pub-field"><label htmlFor="c-name">{t('pubName')} *</label><input id="c-name" name="name" required /></div>
          <div className="pub-field"><label htmlFor="c-org">{t('pubOrg')}</label><input id="c-org" name="organization" /></div>
          <div className="pub-field"><label htmlFor="c-phone">{t('pubPhone')} *</label><input id="c-phone" name="phone" value={phone} onChange={(e) => setPhone(e.target.value)} required aria-invalid={error ? true : undefined} />{error ? <span role="alert" className="pub-small">{error}</span> : null}</div>
          <div className="pub-field"><label htmlFor="c-email">{t('pubEmail')}</label><input id="c-email" name="email" type="email" /></div>
          <div className="pub-field"><label htmlFor="c-branches">{t('pubBranches')}</label><input id="c-branches" name="branches" type="number" min="1" /></div>
          <div className="pub-field"><label htmlFor="c-message">{t('pubMessage')}</label><textarea id="c-message" name="message" /></div>
          <div className="pub-field"><label htmlFor="c-language">{t('pubPreferredLanguage')}</label><select id="c-language" name="preferred_language" defaultValue={locale}><option value="bn">বাংলা</option><option value="en">English</option></select></div>
          <button className="pub-btn pub-btn-primary" type="submit">{t('pubSubmit')}</button>
          {state === 'unavailable' ? <div className="pub-alert" role="status"><strong>{t('pubSubmitUnavailable')}</strong><p>{t('pubSubmitUnavailableBody')}</p></div> : null}
        </form>
        <aside className="pub-panel pub-prose"><h2>{t('pubContact')}</h2><p className="pub-muted">{t('pubContactBody')}</p><p className="pub-muted">{t('pubDemoUnavailableBody')}</p></aside>
      </div></section>
    </PublicLayout>
  );
}