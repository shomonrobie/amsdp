import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { FAQS } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Faq() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/faq">
      <PublicHead locale={locale} path="/public/faq" title={locale === 'bn' ? 'AMSDP প্রশ্নোত্তর' : 'AMSDP FAQ'} description={t('pubFaqBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubFaq')}</div><h1>{t('pubFaqTitle')}</h1><p>{t('pubFaqBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-panel"><div className="pub-faq">{FAQS.map(([q,a]) => <details key={q}><summary>{t(q)}</summary><p>{t(a)}</p></details>)}</div></div></section>
    </PublicLayout>
  );
}