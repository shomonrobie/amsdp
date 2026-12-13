import React from 'react';
import { useRouter } from 'next/router';
import PublicLayout, { PublicIcon } from '../../components/public/PublicLayout';
import { PublicHead, getPublicLocale } from '../../components/public/PublicPage';
import { CAPABILITIES, FAQS, SEGMENTS, priceForBranches } from '../../lib/public/config';
import { publicT } from '../../lib/public/content';




export default function PublicHome() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);
  const price = priceForBranches(1);
  return (
    <PublicLayout locale={locale} active="/public">
      <PublicHead locale={locale} path="/public" title={locale === 'bn' ? 'AMSDP — অ্যাপয়েন্টমেন্ট ও কিউ ব্যবস্থাপনা' : 'AMSDP — Appointment and Queue Management'} description={t('pubHomeBody')} />
      <section className="pub-hero">
        <div className="pub-container pub-hero-grid">
          <div>
            <div className="pub-eyebrow">{t('pubHomeEyebrow')}</div>
            <h1>{t('pubHomeTitle')}</h1>
            <p>{t('pubHomeBody')}</p>
            <div className="pub-actions">
              <a className="pub-btn pub-btn-primary" href={'/public/features?lang=' + locale}>{t('pubExploreFeatures')}</a>
              <a className="pub-btn pub-btn-secondary" href={'/public/pricing?lang=' + locale}>{t('pubViewPricing')}</a>
              <a className="pub-btn pub-btn-secondary" href={'/public/demo?lang=' + locale}>{t('pubRequestDemo')}</a>
            </div>
            <p className="pub-note">{t('pubHeroNote')}</p>
          </div>
          <div className="pub-illustration" aria-label={t('pubPreviewTitle')}>
            <div className="pub-board">
              <div className="pub-board-head"><div><div className="pub-board-title">{t('pubBoardToday')}</div><div className="pub-board-date">AMSDP · Bangladesh</div></div><span className="pub-chip pub-chip-now">{t('pubBoardNow')}</span></div>
              <div className="pub-metric-row">
                <div className="pub-metric"><strong>24</strong><span>{t('pubBoardToday')}</span></div>
                <div className="pub-metric"><strong>06</strong><span>{t('pubBoardWaiting')}</span></div>
                <div className="pub-metric"><strong>18</strong><span>{t('pubBoardDone')}</span></div>
              </div>
              {[
                ['T-014', 'pubCapPatients', 'pubChipNow', 'pubBoardNow'],
                ['T-015', 'pubCapAppointments', 'pubChipWait', 'pubBoardWaiting'],
                ['T-016', 'pubCapQueue', 'pubChipDone', 'pubBoardDone'],
              ].map((row) => (
                <div className="pub-queue-row" key={row[0]}>
                  <span className="pub-token">{row[0]}</span>
                  <span><span className="pub-queue-name">{t(row[1])}</span><br/><span className="pub-queue-doc">{t('pubCapDoctors')}</span></span>
                  <span className={'pub-chip ' + (row[2] === 'pubChipNow' ? 'pub-chip-now' : row[2] === 'pubChipWait' ? 'pub-chip-wait' : 'pub-chip-done')}>{t(row[3])}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="pub-section">
        <div className="pub-container">
          <div className="pub-section-head"><div className="pub-eyebrow">{t('pubFeatures')}</div><h2>{t('pubCapTitle')}</h2><p>{t('pubCapBody')}</p></div>
          <div className="pub-grid pub-grid-3">
            {CAPABILITIES.map((cap) => <article className="pub-card" key={cap.key}><div className="pub-icon"><PublicIcon name={cap.icon}/></div><h3>{t(cap.key)}</h3><p>{t(cap.detail)}</p></article>)}
          </div>
        </div>
      </section>

      <section className="pub-section pub-band">
        <div className="pub-container pub-split">
          <div><div className="pub-eyebrow">{t('pubSolutions')}</div><h2>{t('pubSegmentsTitle')}</h2><p className="pub-muted">{t('pubSegmentsBody')}</p></div>
          <div className="pub-steps">
            {SEGMENTS.map((seg) => <div className="pub-step" key={seg.title}><div className="pub-step-num"><PublicIcon name={seg.icon} size={18}/></div><div><h3>{t(seg.title)}</h3><p>{t(seg.body)}</p><ul className="pub-list">{seg.points.map((p) => <li key={p}>{t(p)}</li>)}</ul></div></div>)}
          </div>
        </div>
      </section>

      <section className="pub-section">
        <div className="pub-container">
          <div className="pub-section-head"><div className="pub-eyebrow">{t('pubHowTitle')}</div><h2>{t('pubFlowTitle')}</h2><p>{t('pubFlowBody')}</p></div>
          <div className="pub-grid pub-grid-2">
            {[1,2,3,4].map((n) => <div className="pub-card" key={n}><div className="pub-step-num">{n}</div><h3>{t('pubFlow' + n)}</h3><p>{t('pubFlow' + n + 'Body')}</p></div>)}
          </div>
        </div>
      </section>

      <section className="pub-section pub-band">
        <div className="pub-container pub-split">
          <div className="pub-panel"><div className="pub-eyebrow">{t('pubTrustTitle')}</div><h2>{t('pubPreviewTitle')}</h2><p className="pub-muted">{t('pubPreviewBody')}</p><div className="pub-badge-row"><span className="pub-badge">{t('pubCapAccess')}</span><span className="pub-badge">{t('pubCapBranches')}</span><span className="pub-badge">{t('pubCapQueue')}</span></div></div>
          <div className="pub-board"><div className="pub-board-head"><div><div className="pub-board-title">{t('pubCapQueue')}</div><div className="pub-board-date">T-014 · T-015 · T-016</div></div></div>{[1,2,3].map((n) => <div className="pub-queue-row" key={n}><span className="pub-token">T-01{n}</span><span><span className="pub-queue-name">{t('pubCapPatients')}</span><br/><span className="pub-queue-doc">{t('pubCapDoctors')}</span></span><span className="pub-chip pub-chip-wait">{t('pubBoardWaiting')}</span></div>)}</div>
        </div>
      </section>

      <section className="pub-section">
        <div className="pub-container">
          <div className="pub-section-head"><div className="pub-eyebrow">{t('pubPricing')}</div><h2>{t('pubPricingTitle')}</h2><p>{t('pubPricingBody')}</p></div>
          <div className="pub-panel pub-two-col">
            <div><span className="pub-badge">{t('pubDraftPricing')}</span><h2>{t('pubPricingTitle')}</h2><p className="pub-muted">{t('pubPricingBody')}</p><p className="pub-muted">{t('pubPricingConfigNote')}</p><a className="pub-btn pub-btn-primary" href={'/public/pricing?lang=' + locale}>{t('pubViewPricing')}</a></div>
            <div className="pub-calc-output"><span className="pub-small">{t('pubPerBranch')}</span><strong>{locale === 'bn' ? '৳ ' + price.perBranch.toLocaleString('bn-BD') : 'Tk ' + price.perBranch.toLocaleString('en-GB')}</strong><span className="pub-small">{t('pubMonthlyTotal')}</span></div>
          </div>
        </div>
      </section>

      <section className="pub-section pub-band">
        <div className="pub-container pub-split">
          <div><div className="pub-eyebrow">{t('pubFaq')}</div><h2>{t('pubFaqTitle')}</h2><p className="pub-muted">{t('pubFaqBody')}</p><a className="pub-btn pub-btn-secondary" href={'/public/faq?lang=' + locale}>{t('pubFaq')}</a></div>
          <div className="pub-faq">{FAQS.slice(0,3).map(([q,a]) => <details key={q}><summary>{t(q)}</summary><p>{t(a)}</p></details>)}</div>
        </div>
      </section>

      <section className="pub-section">
        <div className="pub-container pub-panel"><div className="pub-eyebrow">{t('pubDemo')}</div><h2>{t('pubCtaTitle')}</h2><p className="pub-muted">{t('pubCtaBody')}</p><div className="pub-actions"><a className="pub-btn pub-btn-primary" href={'/public/demo?lang=' + locale}>{t('pubRequestDemo')}</a><a className="pub-btn pub-btn-secondary" href={'/public/contact?lang=' + locale}>{t('pubContact')}</a></div></div>
      </section>
    </PublicLayout>
  );
}