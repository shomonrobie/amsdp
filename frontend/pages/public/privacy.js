import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Privacy() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/privacy">
      <PublicHead locale={locale} path="/public/privacy" title={locale === 'bn' ? 'AMSDP প্রাইভেসি' : 'AMSDP Privacy'} description={t('pubPrivacyBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubPrivacy')}</div><h1>{t('pubPrivacyTitle')}</h1><p>{t('pubPrivacyBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-panel pub-prose"><p>{t('pubPrivacyBody')}</p><p>{t('pubContactBody')}</p></div></section>
    </PublicLayout>
  );
}