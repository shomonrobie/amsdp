import React from 'react';
import { publicT } from '../../lib/public/content';
import { PUBLIC_ROUTES, SITE } from '../../lib/public/config';

function Icon({ name, size = 20 }) {
  const common = {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.8,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    'aria-hidden': true,
  };
  if (name === 'calendar') return <svg {...common}><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/><path d="M8 14h2M14 14h2M8 18h2"/></svg>;
  if (name === 'users') return <svg {...common}><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>;
  if (name === 'stethoscope') return <svg {...common}><path d="M6 3v5a4 4 0 0 0 8 0V3"/><path d="M4 3h4M12 3h4"/><path d="M10 12v3a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="10" r="2"/></svg>;
  if (name === 'layers') return <svg {...common}><path d="M12 2 2 7l10 5 10-5-10-5Z"/><path d="m2 12 10 5 10-5M2 17l10 5 10-5"/></svg>;
  if (name === 'list') return <svg {...common}><path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r=".5"/><circle cx="3.5" cy="12" r=".5"/><circle cx="3.5" cy="18" r=".5"/></svg>;
  if (name === 'shield') return <svg {...common}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>;
  if (name === 'user') return <svg {...common}><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>;
  if (name === 'building') return <svg {...common}><path d="M3 21h18M5 21V5l7-3 7 3v16M9 8h1M14 8h1M9 12h1M14 12h1M9 16h1M14 16h1"/></svg>;
  if (name === 'network') return <svg {...common}><rect x="9" y="2" width="6" height="5" rx="1"/><rect x="2" y="17" width="6" height="5" rx="1"/><rect x="16" y="17" width="6" height="5" rx="1"/><path d="M12 7v5M5 17v-5h14v5"/></svg>;
  return null;
}

export function PublicIcon({ name, size = 20 }) {
  return <Icon name={name} size={size} />;
}

export default function PublicLayout({ locale, active, children }) {
  const t = (key) => publicT(locale, key);
  const other = locale === 'bn' ? 'en' : 'bn';
  const switchHref = (href) => href + '?lang=' + other;
  return (
    <div className="pub-root" data-locale={locale}>
      <a className="pub-skip" href="#main">{t('pubSkip')}</a>
      <header className="pub-header">
        <div className="pub-container pub-header-inner">
          <a className="pub-brand" href={'/public?lang=' + locale} aria-label={SITE.name}>
            <span className="pub-brand-mark" aria-hidden="true">A</span>
            <span>{SITE.name}</span>
          </a>
          <nav className="pub-nav" aria-label={t('pubNav')}>
            {PUBLIC_ROUTES.slice(1).map((route) => (
              <a key={route.href} href={switchHref(route.href)} className={active === route.href ? 'active' : ''} aria-current={active === route.href ? 'page' : undefined}>
                {t(route.key)}
              </a>
            ))}
          </nav>
          <div className="pub-header-actions">
            <a className="pub-lang" href={switchHref(active || '/public')} aria-label={t('pubLang') + ': ' + other}>{other === 'bn' ? 'বাংলা' : 'English'}</a>
            <a className="pub-login" href="/login">{t('pubStaffLogin')}</a>
          </div>
        </div>
      </header>
      <main id="main">{children}</main>
      <footer className="pub-footer">
        <div className="pub-container pub-footer-grid">
          <div>
            <div className="pub-brand pub-footer-brand"><span className="pub-brand-mark" aria-hidden="true">A</span><span>{SITE.name}</span></div>
            <p className="pub-muted">{t('pubFooterNote')}</p>
          </div>
          <div>
            <h2 className="pub-footer-title">{t('pubNav')}</h2>
            <div className="pub-footer-links">
              {PUBLIC_ROUTES.map((route) => <a key={route.href} href={switchHref(route.href)}>{t(route.key)}</a>)}
            </div>
          </div>
          <div>
            <h2 className="pub-footer-title">{SITE.fullName}</h2>
            <p className="pub-muted">{t('pubTrustBody')}</p>
            <p className="pub-muted">© {new Date().getFullYear()} {SITE.name}. {t('pubRights')}</p>
          </div>
        </div>
      </footer>
    </div>
  );
}