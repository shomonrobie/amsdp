/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      // Identity & Access
      { source: '/api/v1/staff/:path*', destination: 'http://identity:8000/api/v1/staff/:path*' },
      // Organization
      { source: '/api/v1/orgs/:path*', destination: 'http://organization:8001/api/v1/orgs/:path*' },
      // Organization — VS-03 self-service onboarding. The route is public (its
      // caller has no principal yet) and is served by the organization service,
      // which owns the tables it provisions. Without this rule the new page's
      // fetch would read Next's own 404 through the browser origin — the INT-4
      // defect in a third namespace. It needs no auth header and must not be
      // covered by `/api/v1/orgs`, which would put it behind the tenant prefix.
      { source: '/api/v1/onboarding/:path*', destination: 'http://organization:8001/api/v1/onboarding/:path*' },
      // Scheduling — a branch's clinic sessions. Must precede the generic
      // /api/v1/branches rule below, which would otherwise send this to the
      // organization service (where it does not exist).
      { source: '/api/v1/branches/:branchId/sessions', destination: 'http://scheduling:8004/api/v1/branches/:branchId/sessions' },
      // Scheduling — the read-only preview of a session matrix, which
      // `pages/scheduling.js` POSTs before it publishes anything (F-5). The rule
      // above matches `/branches/:branchId/sessions` **exactly**, so
      // `/branches/:branchId/sessions/preview` matched nothing specific and fell
      // through to the generic `/api/v1/branches/:path*` rule below — reaching the
      // organization service, which does not serve it. The deployed browser got
      // `404 {"detail":"not found"}` with `server: uvicorn` and the verdict column
      // stayed empty. It must stay above the generic branches rule; a rewrite that
      // matches is applied in array order, not by specificity. Pinned by
      // `tests/preview-route-proxy.test.mjs`.
      { source: '/api/v1/branches/:branchId/sessions/preview', destination: 'http://scheduling:8004/api/v1/branches/:branchId/sessions/preview' },
      // Organization — facility records addressed by their own id. The list and
      // create routes live under /branches and are covered below; editing or
      // retiring a floor/department/room/speciality uses these paths, which
      // would otherwise 404 at this proxy.
      { source: '/api/v1/floors/:path*', destination: 'http://organization:8001/api/v1/floors/:path*' },
      { source: '/api/v1/departments/:path*', destination: 'http://organization:8001/api/v1/departments/:path*' },
      { source: '/api/v1/rooms/:path*', destination: 'http://organization:8001/api/v1/rooms/:path*' },
      { source: '/api/v1/specialties/:path*', destination: 'http://organization:8001/api/v1/specialties/:path*' },
      { source: '/api/v1/branches/:path*', destination: 'http://organization:8001/api/v1/branches/:path*' },
      // Authenticated user's branch context
      { source: '/api/v1/me/:path*', destination: 'http://organization:8001/api/v1/me/:path*' },
      // Patient — VS-09 self-service. Discovery, availability, booking and
      // cancellation live on the appointment service beside the shared write
      // path; login and own-profile routes stay on the patient service. The two
      // specific rules must precede the generic /api/v1/self rule: Next applies
      // the first matching rewrite in array order.
      { source: '/api/v1/self/doctors/:path*', destination: 'http://appointment:8005/api/v1/self/doctors/:path*' },
      { source: '/api/v1/self/appointments/:path*', destination: 'http://appointment:8005/api/v1/self/appointments/:path*' },
      { source: '/api/v1/self/:path*', destination: 'http://patient:8002/api/v1/self/:path*' },
      // Patient
      { source: '/api/v1/patients/:path*', destination: 'http://patient:8002/api/v1/patients/:path*' },
      // Doctor
      { source: '/api/v1/doctors/:path*', destination: 'http://doctor:8003/api/v1/doctors/:path*' },
      // Scheduling
      { source: '/api/v1/schedules/:path*', destination: 'http://scheduling:8004/api/v1/schedules/:path*' },
      // Scheduling — a single clinic session (edit / retire)
      { source: '/api/v1/sessions/:path*', destination: 'http://scheduling:8004/api/v1/sessions/:path*' },
      // Scheduling — DR-WORK-04, leave and schedule-change requests: the review
      // queue, the impact preview and the three decisions. Its own prefix because
      // the routes are not nested under a schedule, and it must sit before the
      // `/api/v1/schedules` rule for the fielding route to stay unambiguous.
      { source: '/api/v1/schedule-requests/:path*', destination: 'http://scheduling:8004/api/v1/schedule-requests/:path*' },
      { source: '/api/v1/schedule-requests', destination: 'http://scheduling:8004/api/v1/schedule-requests' },
      // Appointment
      { source: '/api/v1/appointments/:path*', destination: 'http://appointment:8005/api/v1/appointments/:path*' },
      // Appointment — the bilingual symptom catalogue the booking form searches
      // (AMSDP-SYMPTOM-01). Its own prefix, so it cannot be shadowed by the
      // appointments rule above.
      { source: '/api/v1/symptoms/:path*', destination: 'http://appointment:8005/api/v1/symptoms/:path*' },
      // Dashboard (metrics + audit search)
      { source: '/api/v1/dashboard/:path*', destination: 'http://appointment:8005/api/v1/dashboard/:path*' },
      // Appointment — DR-WORK-01, the doctor's work list: the day's bookings,
      // the upcoming totals and one patient's appointment history. Its own
      // prefix (served by the appointment service), so the tiles' lists and the
      // Patients page read them through the browser origin instead of Next's 404.
      { source: '/api/v1/worklist/:path*', destination: 'http://appointment:8005/api/v1/worklist/:path*' },
      // Appointment — BR §43 operational reports (MP-23). Its own prefix, served
      // by the appointment service; without this rule the reports screen would
      // read Next's own 404 through the browser origin.
      { source: '/api/v1/reports/:path*', destination: 'http://appointment:8005/api/v1/reports/:path*' },
      // Queue
      { source: '/api/v1/queue/:path*', destination: 'http://queuing:8006/api/v1/queue/:path*' },
      // Organization — the W3 voice-pack registry (QUE-006). Its own prefix, so
      // the `/orgs` rule above could never have covered it; without this rule
      // the browser origin answered Next's own 404 page (INT-4).
      { source: '/api/v1/voice-packs/:path*', destination: 'http://organization:8001/api/v1/voice-packs/:path*' },
      // Organization — platform-wide announcement defaults (QUE-006 / W3).
      // `/api/v1/platform/announcement-config` is served by the organization
      // service alongside the per-organization override, which is already
      // covered by the `/orgs` rule (INT-4).
      { source: '/api/v1/platform/:path*', destination: 'http://organization:8001/api/v1/platform/:path*' },
      // PQT (tracking) — NO rewrite may cover `/track/:path*`. That path is the
      // **page** (`pages/track/[token].js`) and the URL printed on every slip
      // and encoded into its QR (`common/tracking_tokens.tracking_url`). A rule
      // sending it to the appointment service used to sit here and shadowed the
      // page: a scanned QR answered `404 {"detail":"not found"}` with
      // `server: uvicorn` instead of rendering the page (F-2, Wave 7 §7,
      // owner decision O-3, 2026-11-30). The API has the `/api/v1/track` prefix
      // on the next rule; keep it that way.
      // PQT (tracking) — the path the tracking page itself requests
      // (`pages/track/[token].js` fetches `/api/v1/track/<token>`). Without this
      // rule that fetch answered Next's own 404 page, so the public tracking
      // screen could not read the token it was showing (found by the
      // `next-config-rewrites` scan while verifying INT-4).
      { source: '/api/v1/track/:path*', destination: 'http://appointment:8005/api/v1/track/:path*' },
      // Audit
      { source: '/api/v1/audit/:path*', destination: 'http://audit:8007/api/v1/audit/:path*' },
    ];
  },
};
module.exports = nextConfig;