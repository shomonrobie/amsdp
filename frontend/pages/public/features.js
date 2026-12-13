import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { CAPABILITIES, FAQS } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Features() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/features">
      <PublicHead locale={locale} path="/public/features" title={locale === 'bn' ? 'AMSDP ফিচার' : 'AMSDP Features'} description={t('pubFeaturesBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubFeaturesEyebrow')}</div><h1>{t('pubFeaturesTitle')}</h1><p>{t('pubFeaturesBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-grid pub-grid-3">{CAPABILITIES.map((cap) => <article className="pub-card" key={cap.key}><div className="pub-eyebrow">{t('pubFeatures')}</div><h3>{t(cap.key)}</h3><p>{t(cap.detail)}</p></article>)}</div></section>
      <section className="pub-section pub-band"><div className="pub-container pub-panel"><div className="pub-section-head"><h2>{t('pubFaqTitle')}</h2><p>{t('pubFaqBody')}</p></div><div className="pub-faq">{FAQS.map(([q,a]) => <details key={q}><summary>{t(q)}</summary><p>{t(a)}</p></details>)}</div></div></section>
    </PublicLayout>
  );
}