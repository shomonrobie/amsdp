/* QUE-006 / INT-4 — every service the browser calls must be reachable through
 * the application's own origin.
 *
 * The defect: `next.config.js` rewrote 18 prefixes but not `/api/v1/voice-packs`
 * or `/api/v1/platform/**`, so through the browser origin those routes answered
 * Next's own HTML 404 while the service behind it was healthy (G11 in the
 * acceptance-readiness report). No shipped UI called them, which is why no test
 * caught it.
 *
 * This file therefore does three things, and the third is the one that keeps
 * working:
 *   1. pins the routes the merge had to add (voice packs, platform defaults, the
 *      organization setting surfaces);
 *   2. pins the tracking pair — the page at `/track/<token>` and the API at
 *      `/api/v1/track/<token>` — which F-2 showed can silently swap roles;
 *   3. **derives** both sets from the frontend's own source — the
 *      `/api/v1/<prefix>` paths it calls, and the page routes it serves — and
 *      asserts that every call is proxied and that no page route is. So the next
 *      feature that forgets a rewrite, or adds one too broad, fails here instead
 *      of in a browser.
 *
 * Nothing here starts Next: `rewrites()` is a pure configuration function.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const config = require('../next.config.js');

/** Does one Next.js rewrite `source` match `target`? */
function matches(source, target) {
  const src = source.split('/');
  const tgt = target.split('/');
  for (let i = 0; i < src.length; i += 1) {
    const part = src[i];
    if (part.startsWith(':')) {
      // `:path*` — zero or more remaining segments.
      if (part.endsWith('*')) return true;
      if (i >= tgt.length) return false;
      continue;                        // a single segment parameter
    }
    if (i >= tgt.length || part !== tgt[i]) return false;
  }
  return src.length === tgt.length;
}

/** The rewrites that would receive `target`. */
function proxyFor(rewrites, target) {
  return rewrites.filter((rule) => matches(rule.source, target));
}

/** Every file whose source may contain a browser-issued API path.
 *
 * `tests/` is excluded on purpose: this file's own negative controls use
 * `/api/v1/unknown-thing`, which is not a route anybody calls.
 */
function frontendSources(dir) {
  const out = [];
  const roots = ['pages', 'components', 'lib'];
  (function walk(current) {
    for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
      if (entry.name === 'node_modules' || entry.name === '.next') continue;
      const full = path.join(current, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (/\.(js|jsx|mjs)$/.test(entry.name)) out.push(full);
    }
  })(dir);
  return out.filter((file) => roots.some(
    (root) => file.startsWith(path.join(dir, root) + path.sep)));
}

const rewrites = await config.rewrites();

test('the rewrite list is a non-empty array of source/destination pairs', () => {
  assert.ok(Array.isArray(rewrites) && rewrites.length > 0);
  for (const rule of rewrites) {
    assert.equal(typeof rule.source, 'string');
    assert.match(rule.destination, /^https?:\/\/[a-z-]+:\d{4}\//, rule.destination);
    // No rewrite may point at the frontend itself (a loop).
    assert.ok(!rule.destination.includes('frontend:'), rule.destination);
  }
});

test('INT-4: the voice-pack registry is proxied to the organization service', () => {
  for (const target of ['/api/v1/voice-packs',
                        '/api/v1/voice-packs/demo-pack-001',
                        '/api/v1/voice-packs/demo-pack-001/manifest',
                        '/api/v1/voice-packs/demo-pack-001/approve']) {
    const hits = proxyFor(rewrites, target);
    assert.equal(hits.length, 1, target);
    assert.equal(hits[0].destination.split('/api/')[0],
                 'http://organization:8001', target);
  }
});

test('INT-4: the platform announcement defaults are proxied', () => {
  for (const target of ['/api/v1/platform/announcement-config']) {
    const hits = proxyFor(rewrites, target);
    assert.equal(hits.length, 1, target);
    assert.equal(hits[0].destination.split('/api/')[0],
                 'http://organization:8001', target);
  }
});

test('the organization settings surfaces are proxied by the /orgs rule', () => {
  for (const target of [
    '/api/v1/orgs/demo-org-001/announcement-config',
    '/api/v1/orgs/demo-org-001/announcement-config/rollback',
    '/api/v1/orgs/demo-org-001/appointment-config',
    '/api/v1/orgs/demo-org-001/queue-calling-config',
  ]) {
    const hits = proxyFor(rewrites, target);
    assert.equal(hits.length, 1, target);
    assert.equal(hits[0].destination.split('/api/')[0],
                 'http://organization:8001', target);
  }
});

test('an unknown path is not captured by any rewrite', () => {
  for (const target of ['/api/v1/unknown-thing', '/api/v2/patients',
                        '/api/v1/', '/health', '/queue', '/']) {
    assert.deepEqual(proxyFor(rewrites, target), [], target);
  }
});

test('the more specific scheduling rule still wins over the generic one', () => {
  const hits = proxyFor(rewrites, '/api/v1/branches/m5-branch/sessions');
  assert.ok(hits.length >= 1);
  assert.equal(hits[0].destination.split('/')[2], 'scheduling:8004');
});

test('the tracking page can read the token it displays', () => {
  // `pages/track/[token].js` fetches `/api/v1/track/<token>` and draws its QR
  // from `/api/v1/track/<token>/qr`. Both were unproxied at different times:
  // the same class of defect as INT-4, found by the derived scan below.
  for (const target of ['/api/v1/track/' + 'a'.repeat(43),
                        '/api/v1/track/' + 'a'.repeat(43) + '/qr']) {
    const hits = proxyFor(rewrites, target);
    assert.equal(hits.length, 1, target);
    assert.equal(hits[0].destination.split('/api/')[0],
                 'http://appointment:8005', target);
  }
});

test('F-2: /track/<token> is the page, so no rewrite may capture it', () => {
  // The URL printed on every slip and encoded into its QR is
  // `{public base}/track/{token}` — `common/tracking_tokens.tracking_url` —
  // which is the page `pages/track/[token].js`. A `/track/:path*` rewrite used
  // to send exactly that path to the appointment service, so a scanned QR
  // answered `404 {"detail":"not found"}` with `server: uvicorn` instead of
  // rendering the page (Wave 7 record §7 F-2; owner decision O-3, 2026-11-30).
  // Deleting that one rule is the whole fix; this pins the deletion.
  assert.ok(fs.existsSync(path.join(FE, 'pages', 'track', '[token].js')),
            'the tracking page must still exist for this test to mean anything');
  for (const target of ['/track/abc123', '/track/' + 'a'.repeat(43)]) {
    assert.deepEqual(proxyFor(rewrites, target), [],
                     target + ' must reach the page, never a proxy');
  }
});

/** Every route the frontend serves as a page, dynamic segments sampled.
 *
 * `pages/track/[token].js` becomes `/track/sample`. `_app`, `_document` and
 * `_error` are not routes and are skipped.
 */
function pageRoutes(dir) {
  const out = [];
  (function walk(current, prefix) {
    for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
      const rel = prefix ? prefix + '/' + entry.name : entry.name;
      if (entry.isDirectory()) { walk(path.join(current, entry.name), rel); continue; }
      if (!entry.name.endsWith('.js') || entry.name.startsWith('_')) continue;
      const stem = entry.name.slice(0, -3);
      if (stem === 'index') out.push('/' + prefix);
      else if (/^\[.+\]$/.test(stem)) out.push('/' + (prefix ? prefix + '/' : '') + 'sample');
      else out.push('/' + (prefix ? prefix + '/' : '') + stem);
    }
  })(dir, '');
  return out.map((route) => route.replace(/\/$/, '') || '/');
}

test('no rewrite captures a page route (a proxy must never shadow a screen)', () => {
  // The general form of F-2: a rewrite that matches a *page* path hands the
  // browser a service response where a screen should have been, and no test
  // notices because the service answers something. Derived from `pages/`, so a
  // new screen is covered the day it is added.
  const routes = pageRoutes(path.join(FE, 'pages'));
  assert.ok(routes.length >= 15, 'the page walk must find the screens: ' + routes.join(', '));
  assert.ok(routes.includes('/track/sample'), routes.join(', '));
  const shadowed = routes.filter((route) => proxyFor(rewrites, route).length > 0);
  assert.deepEqual(shadowed, [],
                   'page routes answered by a proxy instead of a page: ' + shadowed.join(', '));
});

test('every /api/v1 prefix the frontend calls has a rewrite', () => {
  const prefixes = new Set();
  for (const file of frontendSources(FE)) {
    const source = fs.readFileSync(file, 'utf8');
    for (const match of source.matchAll(/\/api\/v1\/([A-Za-z0-9_-]+)/g)) {
      prefixes.add(match[1]);
    }
  }
  assert.ok(prefixes.size >= 10, [...prefixes].sort().join(', '));
  const unproxied = [...prefixes].sort().filter(
    (prefix) => proxyFor(rewrites, `/api/v1/${prefix}`).length === 0);
  assert.deepEqual(unproxied, [], 'unproxied API prefixes: ' + unproxied.join(', '));
});

test('a prefix added to the UI cannot be left unproxied (negative control)', () => {
  // The check above would be vacuous if the matcher matched everything; this
  // pins that it does not.
  assert.equal(proxyFor(rewrites, '/api/v1/not-a-service').length, 0);
  assert.equal(proxyFor(rewrites, '/api/v1/voice-packs/a/b/c').length, 1);
});

test('the repositories the source scan depends on are present', () => {
  assert.ok(fs.existsSync(path.join(REPO, 'backend', 'common', 'permissions.py')));
  assert.ok(fs.existsSync(path.join(FE, 'pages', 'queue.js')));
});
