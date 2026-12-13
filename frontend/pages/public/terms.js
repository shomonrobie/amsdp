import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Terms() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/terms">
      <PublicHead locale={locale} path="/public/terms" title={locale === 'bn' ? 'AMSDP শর্তাবলি' : 'AMSDP Terms'} description={t('pubTermsBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubTerms')}</div><h1>{t('pubTermsTitle')}</h1><p>{t('pubTermsBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-panel pub-prose"><p>{t('pubTermsBody')}</p><p>{t('pubPricingBody')}</p></div></section>
    </PublicLayout>
  );
}