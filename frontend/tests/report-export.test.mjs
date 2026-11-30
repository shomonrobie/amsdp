/* W4.4 — the operational report's CSV download, from the browser's side.
 *
 * The file itself is the server's: `backend/tests/test_report_export.py` proves the
 * renderer, and `test_report_export_api.py` proves the route.  What no backend test
 * can reach is the half that lives here, so this file guards it:
 *
 *   * the export asks for *the filters the screen is showing* — asserted against
 *     `reportQuery`, the function the report body uses, so the two cannot drift;
 *   * a refused download is reported by status (401 / 403 / 404 / 422) and never
 *     saved as a file, so a JSON refusal cannot land on a receptionist's disk as a
 *     `.csv` full of `{`;
 *   * the filename comes from the server, with a fallback that matches the server's
 *     own convention — read out of `report_export.py` rather than assumed;
 *   * the page builds no CSV of its own.  If it ever grew a `join(',')`, the file
 *     would stop being the server's answer and could disagree with the screen.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { reportQuery } from '../lib/operational-report.js';
import {
  DEFAULT_FILENAME, EXPORT_URL_SUFFIX, exportErrorKey, exportUrl,
  fallbackFilename, fetchExport, filenameFromDisposition, saveFile,
} from '../lib/report-export.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const REPO = path.resolve(FE, '..');

const PAGE = fs.readFileSync(path.join(FE, 'pages', 'reports.js'), 'utf8');
const EXPORT_PY = fs.readFileSync(
  path.join(REPO, 'backend', 'appointment', 'report_export.py'), 'utf8');

const DAY = { mode: 'day', day: '2026-03-10', from: '', to: '', branchId: '', doctorId: '' };
const RANGE = {
  mode: 'range', day: '2026-03-10', from: '2026-03-01', to: '2026-03-10',
  branchId: '', doctorId: '',
};

/** A minimal stand-in for a `fetch` Response. */
function response({ status = 200, disposition = null, body = 'x' } = {}) {
  const calls = { blob: 0 };
  return {
    calls,
    ok: status >= 200 && status < 300,
    status,
    headers: { get: (name) => (name === 'Content-Disposition' ? disposition : null) },
    blob: async () => { calls.blob += 1; return { csv: body }; },
  };
}

/** A `fetch` that records what it was asked for and answers with `res`. */
function recorder(res) {
  const seen = [];
  const impl = async (url, init) => { seen.push({ url, init }); return res; };
  impl.seen = seen;
  return impl;
}

// ---------------------------------------------------------------------------
// The export answers the screen's question, not a similar one
// ---------------------------------------------------------------------------

test('the export URL is the report URL with the file suffix', () => {
  for (const filters of [DAY, RANGE, { ...DAY, branchId: 'br-1', doctorId: 'doc-1' }]) {
    const report = reportQuery(filters);
    const file = exportUrl(filters);
    assert.equal(file, report.replace('/operational', '/operational.csv'));
    assert.equal(file.replace(EXPORT_URL_SUFFIX, '/operational'), report);
  }
});

test('a day export asks for a day and a range export asks for a range', () => {
  assert.equal(exportUrl(DAY), '/api/v1/reports/operational.csv?date=2026-03-10');
  assert.equal(
    exportUrl(RANGE),
    '/api/v1/reports/operational.csv?from_date=2026-03-01&to_date=2026-03-10');
  assert.ok(!exportUrl(RANGE).includes('?date='), 'a range export sent a day');
});

test('an unset filter is omitted rather than sent empty', () => {
  assert.ok(!exportUrl(DAY).includes('branch_id'));
  assert.ok(!exportUrl(DAY).includes('doctor_id'));
  const scoped = exportUrl({ ...DAY, branchId: 'br-1', doctorId: 'doc-1' });
  assert.ok(scoped.endsWith('&branch_id=br-1&doctor_id=doc-1'), scoped);
});

test('a filter value is encoded, so it cannot add a parameter', () => {
  const url = exportUrl({ ...DAY, doctorId: 'a b&from_date=1999-01-01' });
  assert.ok(url.includes('doctor_id=a%20b%26from_date%3D1999-01-01'), url);
  assert.equal(url.split('from_date=').length, 1);
});

test('the suffix is the CSV route and not a second report', () => {
  assert.equal(EXPORT_URL_SUFFIX, '/operational.csv');
  assert.ok(!PAGE.includes("'/api/v1/reports/operational'"));
});

// ---------------------------------------------------------------------------
// The filename: the server's, or the server's convention
// ---------------------------------------------------------------------------

test('the server filename is read from Content-Disposition', () => {
  assert.equal(
    filenameFromDisposition('attachment; filename="amsdp-operational-report_2026-03-10.csv"'),
    'amsdp-operational-report_2026-03-10.csv');
  assert.equal(filenameFromDisposition('attachment;filename=x-y.csv'), 'x-y.csv');
  assert.equal(filenameFromDisposition('attachment; FILENAME = " spaced.csv "'),
    'spaced.csv');
});

test('a header with no usable filename yields nothing rather than a guess', () => {
  assert.equal(filenameFromDisposition(''), '');
  assert.equal(filenameFromDisposition(null), '');
  assert.equal(filenameFromDisposition(undefined), '');
  assert.equal(filenameFromDisposition(42), '');
  assert.equal(filenameFromDisposition('attachment'), '');
  assert.equal(filenameFromDisposition('attachment; filename=""'), '');
  /* The route does not send RFC 5987 names, and this does not pretend to read them. */
  assert.equal(filenameFromDisposition("attachment; filename*=UTF-8''x.csv"), '');
});

test('the fallback name is the server\'s own convention', () => {
  assert.equal(fallbackFilename(DAY), 'amsdp-operational-report_2026-03-10.csv');
  assert.equal(fallbackFilename(RANGE),
    'amsdp-operational-report_2026-03-01_to_2026-03-10.csv');
  assert.equal(fallbackFilename({ ...RANGE, from: '2026-03-10' }),
    'amsdp-operational-report_2026-03-10.csv');
  assert.equal(fallbackFilename({}), DEFAULT_FILENAME);
  assert.equal(fallbackFilename(), DEFAULT_FILENAME);
  assert.ok(!fallbackFilename(DAY).includes('/'));
});

test('the fallback prefix is the one the backend writes', () => {
  const match = /return "([a-z0-9-]+)_%s\.csv" % first/.exec(EXPORT_PY);
  assert.ok(match, 'download_filename could not be located in report_export.py');
  assert.ok(fallbackFilename(DAY).startsWith(match[1] + '_2026-03-10'));
  assert.equal(DEFAULT_FILENAME, match[1] + '.csv');
});

// ---------------------------------------------------------------------------
// Refusals become messages, never files
// ---------------------------------------------------------------------------

test('each refusal has its own message', () => {
  assert.equal(exportErrorKey(401), 'loginRequired');
  assert.equal(exportErrorKey(403), 'repNoAccess');
  assert.equal(exportErrorKey(404), 'repNotFound');
  assert.equal(exportErrorKey(422), 'repBadRange');
  assert.equal(exportErrorKey(500), 'repExportFailed');
  assert.equal(exportErrorKey(undefined), 'repExportFailed');
  assert.equal(exportErrorKey(0), 'repExportFailed');
});

test('every message an export can show exists in both languages', () => {
  const keys = ['repExport', 'repExporting', 'repExportHint', 'repExportDone',
    'repExportFailed', 'repNoAccess', 'repNotFound', 'repBadRange', 'loginRequired'];
  for (const key of keys) {
    assert.ok(DICT.bn[key] && DICT.bn[key].trim(), 'bn is missing ' + key);
    assert.ok(DICT.en[key] && DICT.en[key].trim(), 'en is missing ' + key);
  }
  for (const key of ['repExport', 'repExporting', 'repExportHint', 'repExportDone',
    'repExportFailed']) {
    assert.notEqual(DICT.bn[key], DICT.en[key], key + ' is not translated');
  }
});

test('the success message names the file, so the download can be checked', () => {
  assert.ok(PAGE.includes("t('repExportDone') + ': ' + exported"));
  assert.ok(PAGE.includes('data-testid="rep-export-done"'));
});

// ---------------------------------------------------------------------------
// fetchExport — the only place the browser asks for the file
// ---------------------------------------------------------------------------

test('the export is a credentialed GET that is never cached', async () => {
  const impl = recorder(response({
    disposition: 'attachment; filename="amsdp-operational-report_2026-03-10.csv"',
  }));
  const out = await fetchExport(impl, exportUrl(DAY), 'jwt-abc');
  assert.equal(impl.seen.length, 1);
  assert.equal(impl.seen[0].url, '/api/v1/reports/operational.csv?date=2026-03-10');
  assert.equal(impl.seen[0].init.method, 'GET');
  assert.equal(impl.seen[0].init.cache, 'no-store');
  assert.equal(impl.seen[0].init.headers.Authorization, 'Bearer jwt-abc');
  assert.equal(out.filename, 'amsdp-operational-report_2026-03-10.csv');
  assert.deepEqual(out.blob, { csv: 'x' });
});

test('a caller with no token sends no Authorization header at all', async () => {
  const impl = recorder(response());
  await fetchExport(impl, exportUrl(DAY), '');
  assert.equal('Authorization' in impl.seen[0].init.headers, false);
});

test('a missing Content-Disposition falls back, it does not break the download', async () => {
  const out = await fetchExport(recorder(response()), exportUrl(DAY), 'jwt');
  assert.equal(out.filename, '');
  assert.equal(out.filename || fallbackFilename(DAY),
    'amsdp-operational-report_2026-03-10.csv');
});

test('a refusal throws with its status and is never read as a file', async () => {
  for (const status of [401, 403, 404, 422, 500]) {
    const res = response({ status });
    let caught = null;
    try {
      await fetchExport(recorder(res), exportUrl(DAY), 'jwt');
    } catch (e) {
      caught = e;
    }
    assert.ok(caught, 'status ' + status + ' did not throw');
    assert.equal(caught.status, status);
    assert.equal(res.calls.blob, 0, 'status ' + status + ' read a body as a file');
  }
});

test('a network failure with no response still throws', async () => {
  await assert.rejects(() => fetchExport(async () => null, exportUrl(DAY), 'jwt'));
});

// ---------------------------------------------------------------------------
// saveFile — and an honest answer when there is nothing to save into
// ---------------------------------------------------------------------------

test('outside a browser saveFile reports that it saved nothing', () => {
  assert.equal(typeof document, 'undefined');
  assert.equal(saveFile({ csv: 'x' }, 'a.csv'), false);
});

// ---------------------------------------------------------------------------
// The page: a button, not a second implementation
// ---------------------------------------------------------------------------

test('the page asks the lib rather than assembling a file', () => {
  assert.ok(PAGE.includes("from '../lib/report-export'"));
  for (const call of ['exportUrl(filters)', 'fetchExport(fetch', 'saveFile(blob, name)',
    'exportErrorKey(e && e.status)']) {
    assert.ok(PAGE.includes(call), 'the page does not call ' + call);
  }
  /* No CSV, no escaping, no object URL: the file is the server's. */
  assert.ok(!PAGE.includes('text/csv'), 'the page names a media type');
  assert.ok(!PAGE.includes('createObjectURL'), 'the page builds a blob URL');
  assert.ok(!/\.join\(['"]?,['"]?\)/.test(PAGE), 'the page joins CSV cells');
  assert.ok(!PAGE.includes('\\r\\n'), 'the page writes line endings');
});

test('the export is authorized by the route, not by the button', () => {
  /* The screen reuses the capability the report is already gated on. */
  assert.ok(PAGE.includes("can('appointment.read')"));
  assert.ok(!PAGE.includes('report.export'), 'the page invents a capability');
  /* A screen that refuses to draw an invalid range must not offer its file. */
  assert.ok(PAGE.includes('disabled={loading || badRange'));
  assert.ok(PAGE.includes('if (!mayRead || exporting || loading || badRange) return;'));
});

test('the export button is a labelled, non-committing action', () => {
  assert.ok(PAGE.includes('data-testid="rep-export"'));
  assert.ok(PAGE.includes('variant="outline"'));
  assert.ok(PAGE.includes('data-testid="rep-export-hint"'));
  assert.ok(PAGE.includes("t('repExportHint')"));
  /* `Button` defaults to type="button": an export must never submit a form. */
  assert.ok(!PAGE.includes('type="submit"'));
});
