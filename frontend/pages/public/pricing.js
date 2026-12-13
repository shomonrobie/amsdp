import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout from '../../components/public/PublicLayout';
import { PRICING, priceForBranches } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';
import { getPublicLocale, PublicHead } from '../../components/public/PublicPage';


function money(locale, value) {
  if (value === null || value === undefined) return tCustom(locale);
  return (locale === 'bn' ? '৳ ' : 'Tk ') + Number(value).toLocaleString(locale === 'bn' ? 'bn-BD' : 'en-GB');
}
function tCustom(locale) { return locale === 'bn' ? 'কাস্টম কোটেশন' : 'Custom quote'; }

export default function Pricing() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  const [branches, setBranches] = React.useState(1);
  const quote = priceForBranches(branches);
  return (
    <PublicLayout locale={locale} active="/public/pricing">
      <PublicHead locale={locale} path="/public/pricing" title={locale === 'bn' ? 'AMSDP প্রাইসিং' : 'AMSDP Pricing'} description={t('pubPricingBody')} />
      <section className="pub-page-hero"><div className="pub-container"><div className="pub-eyebrow">{t('pubPricingEyebrow')}</div><h1>{t('pubPricingTitle')}</h1><p>{t('pubPricingBody')}</p><div className="pub-badge-row"><span className="pub-badge">{t('pubDraftPricing')}</span></div></div></section>
      <section className="pub-section"><div className="pub-container">
        <div className="pub-grid pub-grid-3">
          <article className="pub-card pub-price-card featured"><div className="pub-eyebrow">{locale === 'bn' ? 'একক শাখা' : 'Single branch'}</div><div className="pub-price">{money(locale, PRICING.singleBranchMonthly)}</div><p className="pub-small">{locale === 'bn' ? 'প্রতি মাস' : 'per month'}</p><p className="pub-muted">{t('pubDraftPricing')}</p></article>
          {PRICING.tiers.slice(0,2).map((tier) => <article className="pub-card pub-price-card" key={tier.minBranches}><div className="pub-eyebrow">{tier.minBranches}–{tier.maxBranches} {t('pubBranches')}</div><div className="pub-price">{money(locale, tier.perBranchMonthly)}</div><p className="pub-small">{t('pubPerBranch')} / {locale === 'bn' ? 'মাস' : 'month'}</p><p className="pub-muted">{t('pubDraftPricing')}</p></article>)}
        </div>
        <div className="pub-panel" style={{ marginTop: '1rem' }}>
          <div className="pub-section-head"><h2>{t('pubBranchCalculator')}</h2><p>{t('pubPricingConfigNote')}</p></div>
          <div className="pub-calc">
            <div className="pub-field"><label htmlFor="branch-count">{t('pubBranches')}</label><input id="branch-count" type="number" min="1" max="99" value={branches} onChange={(e) => setBranches(Math.max(1, Math.min(99, Number(e.target.value) || 1)))} /></div>
            <div className="pub-calc-output"><span className="pub-small">{quote.custom ? t('pubCustomQuote') : t('pubPerBranch')}</span><strong>{quote.custom ? t('pubCustomQuote') : money(locale, quote.perBranch)}</strong><span className="pub-small">{t('pubMonthlyTotal')}</span><strong>{quote.custom ? t('pubCustomQuote') : money(locale, quote.total)}</strong></div>
          </div>
          <p className="pub-muted">16+ {t('pubBranches')}: {t('pubCustomQuote')}. {t('pubPricingConfigNote')}</p>
        </div>
        <div className="pub-grid pub-grid-2">
          {PRICING.tiers.map((tier) => <article className="pub-card" key={tier.minBranches}><div className="pub-eyebrow">{tier.maxBranches ? tier.minBranches + '–' + tier.maxBranches : tier.minBranches + '+'} {t('pubBranches')}</div><div className="pub-price">{tier.perBranchMonthly === null ? t('pubCustomQuote') : money(locale, tier.perBranchMonthly)}</div><p className="pub-small">{tier.perBranchMonthly === null ? t('pubCustomQuote') : t('pubPerBranch') + ' / ' + (locale === 'bn' ? 'মাস' : 'month')}</p><p className="pub-muted">{t('pubDraftPricing')}</p></article>)}
          {Object.entries(PRICING.configurable).map(([key, value]) => <article className="pub-card" key={key}><h3>{key}</h3><p className="pub-muted">{value}</p></article>)}
        </div>
      </div></section>
    </PublicLayout>
  );
}