import React from 'react';
import Head from 'next/head';
import { SITE } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';

export function getPublicLocale(query) {
  return query && query.lang === 'en' ? 'en' : 'bn';
}

export function PublicHead({ locale, title, description, path }) {
  const origin = SITE.canonicalOrigin;
  const canonical = origin ? origin + path : path;
  return (
    <Head>
      <title>{title}</title>
      <meta name="description" content={description} />
      {origin ? <link rel="canonical" href={canonical} /> : null}
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:type" content="website" />
      <meta property="og:locale" content={locale === 'bn' ? 'bn_BD' : 'en_US'} />
      {origin ? <meta property="og:url" content={canonical} /> : null}
      <meta name="twitter:card" content="summary_large_image" />
    </Head>
  );
}

export default function PublicPage({ locale, active, path, title, description, children }) {
  const t = (key) => publicT(locale, key);
  return (
    <>
      <PublicHead locale={locale} path={path} title={title || t('pubHome')} description={description || t('pubHomeBody')} />
      {children}
    </>
  );
}