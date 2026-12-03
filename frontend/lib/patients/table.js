/* Patients table: server-side paging, sorting and filtering (DR-SCOPE-01).
 *
 * The table used to fetch 50 rows and offer a search box.  "Load everything and
 * filter in the browser" is not an option here — the patient directory is
 * organization-wide (BR §6) and a doctor's slice is decided by the server — so
 * every control on this screen becomes a **query parameter** and the server
 * applies it after the tenant and doctor scopes.
 *
 * These helpers build that query and decide what the pager can do.  They are
 * decisions, not markup, which is why they live here and are asserted by
 * `tests/doctor-scope-ui.test.mjs`: the page itself ships no DOM renderer.
 */

/** Sortable columns, by the name the API accepts. Mirrors the server's closed set. */
export const PATIENT_SORT_FIELDS = Object.freeze(['created', 'name', 'mobile']);

/** Rows per page the screen offers.  The API accepts 1..100. */
export const PATIENT_PAGE_SIZES = Object.freeze([20, 50, 100]);

function text(value) {
  return value == null ? '' : String(value);
}

function positive(value, fallback) {
  const n = Number(value);
  return Number.isFinite(n) && n >= 1 ? Math.floor(n) : fallback;
}

/**
 * `/api/v1/patients?…` — only what was actually asked for.
 *
 * An absent filter is absent, never an empty string: `name=` would otherwise be
 * sent as a filter for the empty string, which every row matches and which makes
 * the query string lie about what the operator typed.
 */
export function patientQuery({ q, name, mobile, sort, order, page, limit } = {}) {
  const parts = [];
  const add = (key, value) => {
    const v = text(value).trim();
    if (v) parts.push(key + '=' + encodeURIComponent(v));
  };
  add('q', q);
  add('name', name);
  add('mobile', mobile);
  if (sort && PATIENT_SORT_FIELDS.includes(text(sort))) {
    parts.push('sort=' + encodeURIComponent(text(sort)));
  }
  if (order === 'asc' || order === 'desc') parts.push('order=' + order);
  parts.push('page=' + positive(page, 1));
  parts.push('limit=' + positive(limit, PATIENT_PAGE_SIZES[0]));
  return '?' + parts.join('&');
}

/**
 * The next sort state when a column header is clicked.
 *
 * A new column starts ascending (the reading order of a name list); clicking the
 * column already sorted reverses it.  The default view is newest-first, so
 * clicking `created` first asks for the *oldest* first — a deliberate reversal,
 * not a no-op that leaves the operator wondering whether the click registered.
 */
export function toggleSort(current, field) {
  const sort = text(current && current.sort) || 'created';
  const order = current && current.order === 'asc' ? 'asc' : 'desc';
  if (!PATIENT_SORT_FIELDS.includes(field)) return { sort, order };
  if (sort !== field) return { sort: field, order: field === 'created' ? 'desc' : 'asc' };
  return { sort, order: order === 'asc' ? 'desc' : 'asc' };
}

/** `{ page, pages, total, from, to, hasPrev, hasNext }` for one server response. */
export function pageWindow(payload = {}, limit) {
  const total = Number.isFinite(Number(payload.total)) ? Number(payload.total) : 0;
  const size = positive(payload.limit != null ? payload.limit : limit, PATIENT_PAGE_SIZES[0]);
  const pages = total ? Math.ceil(total / size) : 0;
  const page = Math.min(positive(payload.page, 1), Math.max(pages, 1));
  return {
    total,
    pages,
    page,
    from: total === 0 ? 0 : (page - 1) * size + 1,
    to: total === 0 ? 0 : Math.min(page * size, total),
    hasPrev: page > 1,
    hasNext: pages > 0 && page < pages,
  };
}

/** The page a "previous"/"next" click asks for, clamped to the page range. */
export function stepPage({ page, pages }, delta) {
  const n = positive(page, 1) + Number(delta || 0);
  const max = Math.max(positive(pages, 1), 1);
  return Math.min(Math.max(n, 1), max);
}

/** The aria-sort value a column header should carry. */
export function ariaSort(current, field) {
  const sort = text(current && current.sort) || 'created';
  if (sort !== field) return 'none';
  return (current && current.order === 'asc') ? 'ascending' : 'descending';
}
