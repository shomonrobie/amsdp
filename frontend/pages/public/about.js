import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function About() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/about">
      <PublicHead locale={locale} path="/public/about" title={locale === 'bn' ? 'AMSDP সম্পর্কে' : 'About AMSDP'} description={t('pubAboutBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubAboutEyebrow')}</div><h1>{t('pubAboutTitle')}</h1><p>{t('pubAboutBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-panel pub-prose"><h2>{t('pubCapTitle')}</h2><p>{t('pubCapBody')}</p><h2>{t('pubTrustTitle')}</h2><p>{t('pubTrustBody')}</p><h2>{t('pubFooterNote')}</h2><p>{t('pubPricingConfigNote')}</p></div></section>
    </PublicLayout>
  );
}