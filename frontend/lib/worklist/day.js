/* The doctor's day view and upcoming panel — the decisions, not the markup.
 *
 * DR-WORK-01.  The dashboard already shows the day's figures; this module is the
 * rule that turns a figure into something an operator can act on: which tile
 * opens which list, how the day list is queried and read, and how the upcoming
 * totals are labelled.
 *
 * **None of it is an authorization boundary.**  Every figure, row and total comes
 * from `/api/v1/worklist/*`, which derives the tenant, the branch and the
 * doctor's assignment scope from the token.  A doctor who forges `branch_id` or
 * `doctor_id` gets the server's non-disclosing 404; nothing here can widen that.
 *
 * The one rule worth stating twice: a tile and the list it opens must agree.  The
 * tile labelled *Booked* counts the `scheduled` bucket (BOOKED +
 * AWAITING_CONFIRMATION, `common.appointment_view`), so the tile must open the
 * `scheduled` **bucket**, not a single raw status.  `TILE_ACTIONS` is that
 * mapping, and the API validates the bucket it is given (422, never an empty
 * page), so the two cannot drift silently.
 */

/** What each dashboard tile does when it is activated. */
export const TILE_ACTIONS = Object.freeze({
  booked: Object.freeze({ kind: 'bucket', bucket: 'scheduled' }),
  checkedIn: Object.freeze({ kind: 'bucket', bucket: 'checked_in' }),
  // Waiting is a *queue* figure, not an appointment bucket (DR-SCOPE-02): the
  // list that explains it is the queue page, which shows the entries by name.
  waiting: Object.freeze({ kind: 'link', href: '/queue' }),
  completedT: Object.freeze({ kind: 'bucket', bucket: 'completed' }),
  cancelledT: Object.freeze({ kind: 'bucket', bucket: 'cancelled' }),
  noShow: Object.freeze({ kind: 'bucket', bucket: 'no_show' }),
});

/**
 * The action for a tile label, or `null` when the tile is not interactive.
 * `null` rather than a default keeps an unlabelled tile inert instead of
 * silently opening some other status's list.
 */
export function tileAction(label) {
  const key = String(label || '');
  return Object.prototype.hasOwnProperty.call(TILE_ACTIONS, key) ? TILE_ACTIONS[key] : null;
}

/**
 * The tile labels in page order.
 *
 * The dashboard renders `{ label: t('…'), value: … }` entries and its contract
 * test pins exactly that shape, so the page cannot carry the i18n key beside the
 * value.  It maps a tile to its action by position instead, and the frontend
 * test asserts that this order equals the order of `t('…')` keys in the page —
 * so a tile added, removed or reordered without updating this list fails the
 * suite rather than opening the wrong list.
 */
export const TILE_ORDER = Object.freeze([
  'booked', 'checkedIn', 'waiting', 'completedT', 'cancelledT', 'noShow',
]);

/** The action of the tile at `index`, or `null` when the tile is not interactive. */
export function tileActionAt(index) {
  return tileAction(TILE_ORDER[index]);
}

/** i18n keys for a queue entry's own status — never merged into one figure. */
export const QUEUE_STATUS_LABELS = Object.freeze({
  waiting: 'repQsWaiting',
  called: 'repQsCalled',
  in_consultation: 'repQsInConsultation',
  skipped: 'repQsSkipped',
  completed: 'repQsCompleted',
  cancelled: 'repQsCancelled',
  no_show: 'repQsNoShow',
});

export function queueStatusKey(status) {
  return QUEUE_STATUS_LABELS[String(status || '')] || '';
}

/** i18n key for a bucket name.  Unknown buckets render as themselves. */
export const BUCKET_LABELS = Object.freeze({
  scheduled: 'stScheduled',
  confirmed: 'repStConfirmed',
  checked_in: 'checkedIn',
  in_queue: 'inQueueRecords',
  in_consultation: 'inConsultationKey',
  completed: 'completedKey',
  cancelled: 'cancelledKey',
  no_show: 'noShowKey',
  rescheduled: 'rescheduledT',
});

export function bucketLabelKey(bucket) {
  return BUCKET_LABELS[String(bucket || '')] || '';
}

/** `/api/v1/worklist/day?branch_id=…&date=…&bucket=…`, omitting what was not chosen. */
export function dayQuery({ branchId, date, bucket } = {}) {
  const parts = [];
  if (branchId) parts.push('branch_id=' + encodeURIComponent(branchId));
  if (date) parts.push('date=' + encodeURIComponent(date));
  if (bucket) parts.push('bucket=' + encodeURIComponent(bucket));
  return parts.length ? '?' + parts.join('&') : '';
}

/** `/api/v1/worklist/upcoming?…` — the horizon is the server's fixed 90 days. */
export function upcomingQuery({ branchId, doctorId } = {}) {
  const parts = [];
  if (branchId) parts.push('branch_id=' + encodeURIComponent(branchId));
  if (doctorId) parts.push('doctor_id=' + encodeURIComponent(doctorId));
  return parts.length ? '?' + parts.join('&') : '';
}

/** One row of the day list, normalised so the table cannot render `undefined`. */
export function dayRow(item) {
  const row = item || {};
  return {
    appointmentId: String(row.appointment_id || ''),
    patientId: String(row.patient_id || ''),
    patientName: String(row.patient_name || ''),
    patientMobile: String(row.patient_mobile || ''),
    doctorName: String(row.doctor_name || ''),
    branchName: String(row.branch_name || ''),
    time: String(row.appointment_time || ''),
    date: String(row.appointment_date || ''),
    status: String(row.status || ''),
    bucket: String(row.status_bucket || ''),
    queueStatus: String(row.queue_status || ''),
    token: String(row.token_number || ''),
    reason: String(row.reason || ''),
    location: String(row.location_label || ''),
  };
}

export function dayRows(payload) {
  const items = payload && Array.isArray(payload.items) ? payload.items : [];
  return items.map(dayRow);
}

/** The server's bucket counts, zero-filled, so the panel shows the same six figures. */
export function dayCounts(payload) {
  const counts = (payload && payload.counts) || {};
  const out = {};
  Object.keys(BUCKET_LABELS).forEach((key) => {
    out[key] = Math.max(0, Number(counts[key]) || 0);
  });
  return out;
}

/** The fixed 7/30/90-day windows, labelled for the panel. */
export function upcomingWindows(payload) {
  const rows = payload && Array.isArray(payload.windows) ? payload.windows : [];
  return rows.map((w) => ({
    days: Number(w.days) || 0,
    count: Math.max(0, Number(w.count) || 0),
    to: String(w.to || ''),
  }));
}

/**
 * Pending appointments per branch, name-resolved and largest first.
 *
 * This is the multi-branch answer: a doctor who works at two branches reads
 * where their pending work sits instead of one merged total.  An unnamed branch
 * renders its id — a renamed or archived branch must not make the row vanish.
 */
export function pendingByBranch(payload) {
  const rows = payload && Array.isArray(payload.by_branch) ? payload.by_branch : [];
  return rows
    .map((r) => ({
      branchId: String((r && r.branch_id) || ''),
      name: String((r && r.branch_name) || (r && r.branch_id) || ''),
      count: Math.max(0, Number(r && r.count) || 0),
    }))
    .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
}
