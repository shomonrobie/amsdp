# AMSDP Public Website Implementation Report

**Date:** 2026-12-06  
**Scope:** Public website implementation inside `frontend` only.  
**Status:** Implemented and verified by frontend tests and production build.

## 1. Existing architecture discovered

- Frontend: Next.js Pages Router (`frontend/pages`), React 18, Tailwind CSS, existing AMSDP design tokens in `frontend/styles/tokens.css`.
- Existing app shell: `frontend/components/AppShell.js` for authenticated staff screens.
- Existing i18n: `frontend/lib/i18n.js` with Bangla/English dictionaries and session locale helpers.
- Existing API proxying: `frontend/next.config.js` rewrites browser `/api/v1/*` calls to internal Docker service hostnames.
- Existing backend: FastAPI services for identity, organization, patient, doctor, scheduling, appointment, queuing, audit, plus shared SQLAlchemy models and RBAC in `backend/common/permissions.py`.
- Existing public operational pages: token slip at `/slip/[entryId]`, patient tracking at `/track/[token]`, and waiting-room display at `/queue-display/[org]/[branch]`.

## 2. Verified capability inventory

### Verified in code

- Organization and branch management.
- Staff accounts and role-based access control.
- Doctor records, specialties, chambers, schedules, leave and schedule-change requests.
- Patient registration, search, demographics and appointment history.
- Appointment creation, reschedule, cancellation, check-in, no-show, walk-in and transfer workflows.
- Queue operations: unified queue, call/rerecall, reorder, priority, recovery/reposition, history and audit.
- Dashboards, operational reports, CSV export, audit views and printing.
- Bangla/English i18n in the staff application.
- Token-only queue slips and QR-backed personal tracking.
- Public waiting-room queue display with no patient PII.
- Organization-level WhatsApp/SMS notification configuration model.

### Not advertised as guaranteed

- Live WhatsApp/SMS delivery is provider-, credential- and verification-dependent. The website says delivery is not guaranteed.
- No public lead/contact endpoint was found, so the contact form does not claim submission success.
- No verified isolated public demo backend was found, so the demo page shows a safe unavailable state.
- No payment, EMR/EHR, prescription, telemedicine, pharmacy, laboratory, radiology, bed management or AI diagnosis capability is advertised.

## 3. Routes implemented

Public website routes:

- `/public` — Home
- `/public/features`
- `/public/solutions`
- `/public/pricing`
- `/public/about`
- `/public/contact`
- `/public/demo`
- `/public/faq`
- `/public/privacy`
- `/public/terms`

Existing application routing preserved:

- Staff login moved from `/` to `/login`; `/` now redirects to `/login`.
- Existing authenticated routes such as `/dashboard`, `/appointments`, `/queue`, `/track/[token]`, `/slip/[entryId]` and `/queue-display/[org]/[branch]` remain in place.

## 4. New components and configuration

- `frontend/lib/public/config.js` — site config, provisional pricing, public routes, capability and segment metadata.
- `frontend/lib/public/content.js` — Bangla/English public copy.
- `frontend/components/public/PublicLayout.js` — public header, language switcher, footer and icons.
- `frontend/components/public/PublicPage.js` — shared SEO head helpers and locale selection.
- `frontend/styles/public.css` — public-only responsive design system layered on existing tokens.
- `frontend/pages/public/*.js` — public pages.
- `frontend/pages/login.js` — preserved staff login workflow.
- `frontend/tests/public-site.test.mjs` — tests for routes, bilingual copy, pricing calculations and safe demo/contact behavior.

## 5. Translation approach

The public site uses a lightweight local dictionary in `frontend/lib/public/content.js`, selected by `?lang=bn|en`. The selected language is preserved across public navigation links. Existing staff i18n remains unchanged.

## 6. Pricing configuration and status

Pricing is centralized in `frontend/lib/public/config.js`.

The current figures are provisional:

- Single branch: BDT 2,490/month.
- 2–3 branches: BDT 2,290 per branch/month.
- 4–7 branches: BDT 1,990 per branch/month.
- 8–15 branches: BDT 1,790 per branch/month.
- 16+ branches: custom quote.

`SITE.pricingApproved` and `PRICING.approved` are both `false`. The pricing page is clearly marked as draft/pending approval. Remove or disable the public pricing page before production launch until the owner approves commercial figures.

## 7. Demo integration status

No verified isolated public demo backend exists in the repository. The demo page deliberately shows an unavailable/request-demo state. It does not connect to `amsdp`, `amsdp_test`, `amsdp_demo`, development credentials or production services.

Required backend/infrastructure before enabling a public demo:

- Separate synthetic-data environment.
- Resettable disposable database, never the development or demo databases of record.
- Public-safe demo accounts with no real credentials.
- Rate limiting and monitoring.
- Explicit owner approval for public exposure.

## 8. Contact form integration status

No suitable public lead/contact endpoint was found. The form validates required fields and Bangladeshi mobile numbers, then displays an unavailable state when `SITE.contactEndpoint` is not configured. It does not store personal data in local storage or claim successful submission.

Required backend contract when a lead endpoint is approved:

- `POST` endpoint accepting name, organization, phone, optional email, branch count, message and preferred language.
- Server-side validation and rate limiting.
- Spam/abuse protection.
- Privacy-compliant storage and access control.

## 9. SEO work

Implemented:

- Unique page titles and descriptions.
- Open Graph metadata.
- Configurable canonical origin via `NEXT_PUBLIC_AMSDP_SITE_ORIGIN`; no domain is invented.
- Semantic landmarks, heading hierarchy, descriptive labels and public skip link.

Not added:

- Sitemap/robots generation, structured data or production domain configuration, because no approved production origin exists.

## 10. Tests executed and results

Executed from `frontend`:

- `npm test` — passed: 939 tests passed, 0 failed, 2 skipped. The two skips are pre-existing environment limitations (`next/dist/build/swc unavailable in this install`).
- `npm run build` — passed: Next.js production build compiled successfully and generated 25 static pages, including all `/public/*` routes.

## 11. Known limitations

- Pricing is provisional and must not be treated as approved.
- Public demo backend is not implemented or connected.
- Public contact endpoint is not implemented or connected.
- No production domain, sitemap, robots or structured data is configured.
- Browser console/network QA was not run because no public site server/browser session was started; build and source-level tests were run.

## 12. Remaining owner decisions

- Approve or replace provisional pricing.
- Approve public contact endpoint and data handling policy.
- Approve isolated demo infrastructure and synthetic account policy.
- Provide production canonical origin/domain before launch.
- Decide whether the public website should be mounted at root in a future deployment; current implementation preserves the existing app by using `/public/*` and `/login`.

## 13. How to run and build

From `frontend`:

```bash
npm run dev
npm test
npm run build
```

Public website entry: `/public`. Staff login: `/login`.