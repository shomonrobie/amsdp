import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PUBLIC_ROUTES, PRICING, SITE, priceForBranches } from '../lib/public/config.js';
import { PUBLIC_COPY, publicT } from '../lib/public/content.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

test('public routes are present and unique', () => {
  const hrefs = PUBLIC_ROUTES.map((r) => r.href);
  assert.equal(new Set(hrefs).size, hrefs.length);
  assert.ok(hrefs.includes('/public'));
  assert.ok(hrefs.includes('/public/pricing'));
  for (const route of PUBLIC_ROUTES) {
    const rel = route.href === '/public' ? 'index.js' : route.href.split('/').pop() + '.js';
    assert.ok(fs.existsSync(path.join(FE, 'pages', 'public', rel)), route.href + ' missing page');
  }
});

test('public copy has matching keys in Bangla and English', () => {
  const bn = Object.keys(PUBLIC_COPY.bn);
  const en = Object.keys(PUBLIC_COPY.en);
  assert.deepEqual(en.filter((k) => !bn.includes(k)), []);
  assert.deepEqual(bn.filter((k) => !en.includes(k)), []);
  assert.equal(publicT('en', 'pubHome'), 'Home');
  assert.equal(publicT('bn', 'pubHome'), 'হোম');
});

test('draft pricing calculates per active branch and custom quote', () => {
  assert.equal(SITE.pricingApproved, false);
  assert.equal(PRICING.approved, false);
  assert.deepEqual(priceForBranches(1), { perBranch: 2490, total: 2490, custom: false });
  assert.deepEqual(priceForBranches(3), { perBranch: 2290, total: 6870, custom: false });
  assert.deepEqual(priceForBranches(7), { perBranch: 1990, total: 13930, custom: false });
  assert.deepEqual(priceForBranches(15), { perBranch: 1790, total: 26850, custom: false });
  assert.equal(priceForBranches(16).custom, true);
});

test('demo and contact are honest about missing infrastructure', () => {
  assert.equal(SITE.demoBackendReady, false);
  assert.ok(fs.readFileSync(path.join(FE, 'pages', 'public', 'demo.js'), 'utf8').includes('pubDemoUnavailable'));
  const contact = fs.readFileSync(path.join(FE, 'pages', 'public', 'contact.js'), 'utf8');
  assert.match(contact, /SITE\.contactEndpoint/);
  assert.match(contact, /pubSubmitUnavailable/);
});