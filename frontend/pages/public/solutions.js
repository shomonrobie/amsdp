import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { SEGMENTS } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


export default function Solutions() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  return (
    <PublicLayout locale={locale} active="/public/solutions">
      <PublicHead locale={locale} path="/public/solutions" title={locale === 'bn' ? 'AMSDP সমাধান' : 'AMSDP Solutions'} description={t('pubSolutionsBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubSolutionsEyebrow')}</div><h1>{t('pubSolutionsTitle')}</h1><p>{t('pubSolutionsBody')}</p></div></section>
      <section className="pub-section"><div className="pub-container pub-grid pub-grid-3">{SEGMENTS.map((seg) => <article className="pub-card" key={seg.title}><div className="pub-icon"><span>{seg.icon.slice(0,1).toUpperCase()}</span></div><h3>{t(seg.title)}</h3><p>{t(seg.body)}</p><ul className="pub-list">{seg.points.map((p) => <li key={p}>{t(p)}</li>)}</ul></article>)}</div></section>
      <section className="pub-section pub-band"><div className="pub-container pub-panel pub-prose"><h2>{t('pubCapBranches')}</h2><p>{t('pubCapBranchesDetail')}</p><h2>{t('pubCapAccess')}</h2><p>{t('pubCapAccessDetail')}</p></div></section>
    </PublicLayout>
  );
}