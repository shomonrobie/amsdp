/* W4.4 — the operational report as a downloadable CSV file.
 *
 * This module is the browser's half of the export and nothing else.  Three rules
 * shape it:
 *
 *  1. **The file is the server's.**  There is no CSV assembled here — no string
 *     joins, no escaping, no totals.  The screen asks `/reports/operational.csv`
 *     for the filters it is showing and saves what comes back, which is why the
 *     file cannot disagree with the screen and cannot show a caller anything the
 *     server would refuse them.  The authorization boundary is the route's
 *     `require_permission("appointment.read")`; hiding this button is not one.
 *
 *  2. **The filters are literally the screen's.**  `exportUrl` is built from
 *     `reportQuery`, the same function the report body uses, so a filter that
 *     changes shape in one place changes in both.  `tests/report-export.test.mjs`
 *     asserts the two strings differ only in the path suffix.
 *
 *  3. **Nothing here needs a browser to be tested.**  Parsing the filename,
 *     choosing a fallback name, turning a status into a message key and reading
 *     a response are all pure or injectable; only `saveFile` touches the DOM, and
 *     it says so by returning `false` when there is no document.
 */
import { reportQuery } from './operational-report.js';

/** The export route, next to the report it renders. */
export const EXPORT_URL_SUFFIX = '/operational.csv';

/** The name a file gets when the response carries no `Content-Disposition`. */
export const DEFAULT_FILENAME = 'amsdp-operational-report.csv';

/**
 * The URL for the export of exactly these filters.
 *
 * Built by rewriting the *screen's* own query rather than by repeating it: one
 * list of parameter names, one set of omissions, no chance of the file answering
 * a different question from the report above it.
 */
export function exportUrl(filters) {
  return reportQuery(filters).replace('/operational', EXPORT_URL_SUFFIX);
}

/**
 * The filename in a `Content-Disposition` header, or `''` when there is none.
 *
 * The server already reduces the name to `[A-Za-z0-9._-]` before writing the
 * header (`backend/appointment/report_export.py`), so this only has to read it,
 * not sanitise it — and it refuses to invent one.
 */
export function filenameFromDisposition(header) {
  if (typeof header !== 'string' || !header) return '';
  const quoted = /filename\s*=\s*"([^"]*)"/i.exec(header);
  if (quoted && quoted[1].trim()) return quoted[1].trim();
  const bare = /filename\s*=\s*([^;]+)/i.exec(header);
  if (!bare) return '';
  /* An unquoted name may still arrive quoted, and `filename=""` names nothing. */
  return bare[1].trim().replace(/^"(.*)"$/, '$1').trim();
}

/**
 * A local name for the download when the server's is unreadable.
 *
 * It mirrors the server's convention (`amsdp-operational-report_<day>.csv`), so a
 * fallback is indistinguishable from the normal case, and a day and a range never
 * share a name.
 */
export function fallbackFilename(filters) {
  const p = filters || {};
  const first = p.mode === 'range' ? p.from : p.day;
  const last = p.mode === 'range' ? p.to : p.day;
  if (!first) return DEFAULT_FILENAME;
  if (!last || last === first) return 'amsdp-operational-report_' + first + '.csv';
  return 'amsdp-operational-report_' + first + '_to_' + last + '.csv';
}

/**
 * Turn an export failure into the message key the screen should show.
 *
 * `403` is the caller's own capability gap; `404` is the non-disclosing answer to
 * a branch or doctor outside their scope — the same 404 the report body shows as
 * "not found".  Neither is allowed to fall through to a generic error, because a
 * generic error reads like a transient bug.
 */
export function exportErrorKey(status) {
  if (status === 401) return 'loginRequired';
  if (status === 403) return 'repNoAccess';
  if (status === 404) return 'repNotFound';
  if (status === 422) return 'repBadRange';
  return 'repExportFailed';
}

/**
 * Ask the server for the file.  Returns `{ blob, filename }` or throws with the
 * HTTP status attached.
 *
 * `fetchImpl` is injected so the whole path — status handling, header parsing,
 * body reading — is testable without a browser.  An error body is never parsed as
 * a file: a JSON refusal would otherwise be saved as a `.csv` full of `{`.
 */
export async function fetchExport(fetchImpl, url, token) {
  const headers = {};
  if (token) headers.Authorization = 'Bearer ' + token;
  const response = await fetchImpl(url, {
    method: 'GET',
    headers,
    cache: 'no-store',
  });
  if (!response || !response.ok) {
    const status = response ? response.status : 0;
    throw Object.assign(new Error('export failed: ' + status), { status });
  }
  const blob = await response.blob();
  const header = response.headers && typeof response.headers.get === 'function'
    ? response.headers.get('Content-Disposition') : '';
  return { blob, filename: filenameFromDisposition(header) };
}

/**
 * Hand a blob to the browser's download machinery.
 *
 * Returns `false` when there is no document (server rendering, node tests) rather
 * than throwing, so a caller can report honestly instead of pretending a file was
 * saved.  The object URL is revoked immediately: the download has already taken
 * its own reference, and leaving it alive leaks the whole report.
 */
export function saveFile(blob, filename) {
  if (typeof document === 'undefined' || typeof URL === 'undefined'
      || typeof URL.createObjectURL !== 'function') {
    return false;
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename || DEFAULT_FILENAME;
  link.rel = 'noopener';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
  return true;
}
