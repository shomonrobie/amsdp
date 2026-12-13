import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Demo() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/demo">
      <PublicHead locale={locale} path="/public/demo" title={locale === 'bn' ? 'AMSDP ডেমো' : 'AMSDP Demo'} description={t('pubDemoBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubDemoEyebrow')}</div><h1>{t('pubDemoTitle')}</h1><p>{t('pubDemoBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-panel">
        <div className="pub-alert"><strong>{t('pubDemoUnavailable')}</strong><p>{t('pubDemoUnavailableBody')}</p></div>
        <div className="pub-grid pub-grid-2" style={{ marginTop: '1rem' }}>
          <div className="pub-card"><h3>{t('pubDemoRoles')}</h3><p className="pub-muted">{t('pubDemoRoleBody')}</p></div>
          <div className="pub-card"><h3>{t('pubRequestDemo')}</h3><p className="pub-muted">{t('pubContactBody')}</p><a className="pub-btn pub-btn-primary" href={'/public/contact?lang=' + locale}>{t('pubContact')}</a></div>
        </div>
      </div></section>
    </PublicLayout>
  );
}