/* F-5 / O-D1-5 / O-D1-6 — the session-matrix preview must reach `scheduling`.
 *
 * The defect, as measured on the deployed stack (P2 post-deployment
 * verification, record §F-5): `pages/scheduling.js` POSTs
 * `/api/v1/branches/{branch}/sessions/preview` before it publishes anything,
 * but the rewrite table carried only
 *
 *     /api/v1/branches/:branchId/sessions    → scheduling:8004   (exact)
 *     /api/v1/branches/:path*                → organization:8001 (generic)
 *
 * The exact rule cannot match a fourth segment, so the preview matched the
 * generic one and was forwarded to the organization service, which does not
 * serve it: the browser got `404 {"detail":"not found"}` with `server: uvicorn`
 * and the verdict column stayed empty. The API was healthy the whole time — a
 * request replay straight to `scheduling` returned real verdicts — which is why
 * this is a proxy-table defect and nothing else.
 *
 * What this file pins, per O-D1-6:
 *   1. the preview path resolves to the scheduling service;
 *   2. exactly one rule claims it, and that rule is narrow;
 *   3. it sits **before** the generic branches rule — Next.js applies the first
 *      match in array order, so ordering is the whole fix, not specificity;
 *   4. removing the rule restores the exact historical mis-route (mutation
 *      proof, so the guard cannot pass vacuously);
 *   5. the neighbouring session routes this page uses are unchanged;
 *   6. the page's own URL template is the one the table proxies.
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
import { matches, proxyFor, firstMatch, serviceFor } from './rewrite-table.mjs';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

const config = require('../next.config.js');
const rewrites = await config.rewrites();

const BRANCH = 'demo-br-001';
const PREVIEW = '/api/v1/branches/' + BRANCH + '/sessions/preview';
const PREVIEW_SOURCE = '/api/v1/branches/:branchId/sessions/preview';
const GENERIC_BRANCHES = '/api/v1/branches/:path*';
const EXACT_SESSIONS = '/api/v1/branches/:branchId/sessions';

test('F-5: the preview POST resolves to the scheduling service', () => {
  assert.equal(serviceFor(rewrites, PREVIEW), 'scheduling:8004');
  const applied = firstMatch(rewrites, PREVIEW);
  assert.ok(applied, 'something must claim the preview');
  assert.equal(applied.source, PREVIEW_SOURCE,
               'the rule applied must be the preview rule, not: ' + applied.source);
  // The forwarded path is the requested path — a rewrite may not silently
  // rename the resource or drop the branch id.
  assert.equal(applied.destination,
               'http://scheduling:8004/api/v1/branches/:branchId/sessions/preview');
});

test('F-5: it cannot fall through to the organization service', () => {
  // The generic branches rule matches this path too, and always will — so the
  // question is which rule is **applied**. Next.js takes the first match in
  // array order, and the applied one must be scheduling's.
  const applied = firstMatch(rewrites, PREVIEW);
  assert.ok(applied, 'something must claim the preview');
  assert.equal(applied.destination.split('/')[2], 'scheduling:8004',
               'the applied rule must be the scheduling rule, not: ' + applied.source);
  // Both halves pinned: the generic rule is still in the table and still
  // matches, so the ordering guard below is testing a real contest.
  assert.ok(proxyFor(rewrites, PREVIEW).some(
    (rule) => rule.source === GENERIC_BRANCHES),
    'the generic branches rule must still match it, or the guard is vacuous');
});

test('the guard is not vacuous: without the rule it mis-routes again', () => {
  // This is the deployed defect reproduced from the table itself (O-D1-6). If
  // this assertion ever stops holding, the generic rule changed and the first
  // test above no longer proves what it claims.
  const withoutPreview = rewrites.filter(
    (rule) => !rule.source.endsWith('/sessions/preview'));
  assert.equal(serviceFor(withoutPreview, PREVIEW), 'organization:8001',
               'the generic branches rule must be what claimed the preview before the fix');
});


test('the preview rule precedes the generic branches rule (shadowing guard)', () => {
  // Next.js applies the **first** match in array order. Two rules match this
  // path; only position decides which one wins, so position is asserted.
  const previewAt = rewrites.findIndex((rule) => rule.source === PREVIEW_SOURCE);
  const genericAt = rewrites.findIndex((rule) => rule.source === GENERIC_BRANCHES);
  const exactAt = rewrites.findIndex((rule) => rule.source === EXACT_SESSIONS);
  assert.ok(previewAt >= 0, 'the preview rule must exist');
  assert.ok(genericAt >= 0, 'the generic branches rule must exist');
  assert.ok(exactAt >= 0, 'the exact /sessions rule must exist');
  assert.ok(previewAt < genericAt,
            `the preview rule (at ${previewAt}) must precede the generic branches `
            + `rule (at ${genericAt}), or the generic one wins`);
  assert.ok(exactAt < genericAt,
            `the exact /sessions rule (at ${exactAt}) must precede the generic `
            + `branches rule (at ${genericAt})`);
});

test('the preview rule is narrow: it shadows nothing else', () => {
  // A `:path*` here would have swept up every other branches sub-route, which
  // is the mistake the generic rule already made once.
  assert.equal(matches(PREVIEW_SOURCE, '/api/v1/branches/' + BRANCH + '/sessions'), false);
  assert.equal(matches(PREVIEW_SOURCE, '/api/v1/branches/' + BRANCH), false);
  assert.equal(matches(PREVIEW_SOURCE, PREVIEW + '/more'), false);
  assert.equal(matches(PREVIEW_SOURCE,
                       '/api/v1/orgs/demo-org-001/branches/' + BRANCH + '/sessions/preview'),
               false);
});

test('exactly one rewrite claims the preview, so none can disagree with it', () => {
  const claiming = rewrites.filter((rule) => rule.source.includes('preview'));
  assert.equal(claiming.length, 1,
               'competing preview rules: ' + claiming.map((rule) => rule.source).join(', '));
  assert.equal(claiming[0].destination.split('/')[2], 'scheduling:8004');
});

test('the session routes the page also calls are unchanged', () => {
  // The preview rule must not have displaced the neighbours it now sits among.
  const expected = [
    // every write the page performs, and the schedule it resolves first
    ['/api/v1/branches/' + BRANCH + '/sessions', 'scheduling:8004'],
    ['/api/v1/schedules', 'scheduling:8004'],
    ['/api/v1/schedules/demo-sch-001/sessions', 'scheduling:8004'],
    ['/api/v1/sessions/demo-ses-001', 'scheduling:8004'],
    ['/api/v1/schedule-requests', 'scheduling:8004'],
    // everything else the page reads
    ['/api/v1/staff/login', 'identity:8000'],
    ['/api/v1/orgs/demo-org-001/branches', 'organization:8001'],
    ['/api/v1/branches/' + BRANCH + '/facility', 'organization:8001'],
    ['/api/v1/doctors', 'doctor:8003'],
  ];
  for (const [target, service] of expected) {
    assert.equal(serviceFor(rewrites, target), service, target);
  }
});

test('the page posts to exactly the path the table proxies', () => {
  // Drift guard: if the page's URL template changes, this fails here rather
  // than as an empty verdict column in a browser.
  const page = fs.readFileSync(path.join(FE, 'pages', 'scheduling.js'), 'utf8');
  const calls = [...page.matchAll(
    /['"]\/api\/v1\/branches\/['"]\s*\+\s*branchId\s*\+\s*['"]\/sessions\/preview['"]/g)];
  assert.equal(calls.length, 2,
               'Preview and Retry each POST it; found ' + calls.length);
  assert.ok(matches(PREVIEW_SOURCE, PREVIEW),
            'what the page builds must be what the rule matches');
});

test('the matcher is not vacuous (negative control)', () => {
  assert.equal(firstMatch(rewrites, '/api/v1/unknown-thing'), null);
  assert.equal(serviceFor(rewrites, '/api/v2/branches/x/sessions/preview'), null);
  assert.equal(serviceFor(rewrites, '/api/v1/branch/x/sessions/preview'), null);
});
