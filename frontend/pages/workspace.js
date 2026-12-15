/* VS-05 — the landing surface for the operational roles.
 *
 * The three supporting roles (receptionist, floor assistant, doctor assistant)
 * and the doctor open on the one surface whose work is theirs; the plan comes
 * from `lib/role-surface.js` so it can be asserted without a browser.  Every
 * link is a navigation shortcut, never an authority: the target page and every
 * write behind it re-check on the server, and a disabled reception shows the
 * honest notice instead of offering receptionist actions (`POB-05`).
 */
import React from 'react';
import Link from 'next/link';
import AppShell from '../components/AppShell';
import { RequireLogin } from '../components/ui/Alert';
import { getUser } from '../lib/auth';
import { t } from '../lib/i18n';
import { landingFor } from '../lib/role-surface';

export default function Workspace() {
  const user = typeof window === 'undefined' ? {} : getUser();
  const surface = landingFor(user);

  return (
    <RequireLogin>
      <AppShell active="/workspace" breadcrumbs={[{ label: t('workspaceTitle') }]}>
        <h1 className="page-title">{t('workspaceTitle')}</h1>
        {surface ? (
          <section className="card" aria-label={t(surface.titleKey)}>
            <h2>{t(surface.titleKey)}</h2>
            {surface.disabled && (
              <p role="status">{t('workspaceReceptionDisabled')}</p>
            )}
            {surface.links.length === 0 && !surface.disabled && (
              <p>{t('workspaceNoSurface')}</p>
            )}
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              {surface.links.map((link) => (
                <Link key={link.href} href={link.href} className="btn btn-primary">
                  {t(link.key)}
                </Link>
              ))}
            </div>
          </section>
        ) : (
          <p>{t('workspaceNoSurface')}</p>
        )}
      </AppShell>
    </RequireLogin>
  );
}
