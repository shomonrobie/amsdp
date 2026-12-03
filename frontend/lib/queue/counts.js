/* Queue status counts (DR-SCOPE-02) — one reading of "how many of each".
 *
 * The live finding: the dashboard tile labelled *Waiting* read 2 while the queue
 * page showed one `waiting` and one `called` entry.  Both were computed from the
 * same day and the same doctor; the dashboard simply published `queue_length`
 * (every live entry) under a label that names one status.
 *
 * So the counts are published per status, by the server, and this module is the
 * client's reading of them:
 *
 *  * `QUEUE_STATUSES` is the lifecycle order the two screens show, matching
 *    `backend/common/queue_view.ALL_QUEUE_STATUSES`;
 *  * `countByStatus` recomputes the breakdown from the rows the page already has,
 *    which is the fallback when a queue payload carries no `counts` (an older
 *    backend) — the page then still shows the same numbers as its own table;
 *  * `activeQueueCount` is the four live statuses: the population a waiting-room
 *    board publishes.  It is *not* "waiting", and nothing here labels it so.
 *
 * Nothing in this module decides access; the queue API scopes the rows.
 */

/** Lifecycle order, matching `common/queue_view.ALL_QUEUE_STATUSES`. */
export const QUEUE_STATUSES = Object.freeze([
  'waiting', 'called', 'in_consultation', 'skipped',
  'completed', 'cancelled', 'no_show',
]);

/** The statuses that still occupy the queue — `ACTIVE_QUEUE_STATUSES`. */
export const ACTIVE_QUEUE_STATUSES = Object.freeze([
  'waiting', 'called', 'in_consultation', 'skipped',
]);

/** Every status present as a number, from a list of queue entries. */
export function countByStatus(entries) {
  const counts = {};
  QUEUE_STATUSES.forEach((status) => { counts[status] = 0; });
  (Array.isArray(entries) ? entries : []).forEach((entry) => {
    const status = String((entry && entry.status) || '');
    if (status in counts) counts[status] += 1;
  });
  counts.active = activeQueueCount(counts);
  return counts;
}

/** How many entries still occupy the queue, from a status breakdown. */
export function activeQueueCount(counts) {
  const source = counts || {};
  return ACTIVE_QUEUE_STATUSES.reduce(
    (total, status) => total + (Number(source[status]) || 0), 0);
}

/**
 * The counts a screen should display.
 *
 * The server's `counts` block wins when present (it is the authoritative
 * breakdown for the same query), and the rows are counted locally otherwise.
 * `active` is always recomputed from the statuses so the two can never disagree
 * about the total.
 */
export function queueCounts(payload) {
  const body = payload || {};
  const counts = body.counts && typeof body.counts === 'object'
    ? body.counts
    : countByStatus(body.entries);
  const normalised = {};
  QUEUE_STATUSES.forEach((status) => {
    normalised[status] = Math.max(0, Number(counts[status]) || 0);
  });
  normalised.active = activeQueueCount(normalised);
  return normalised;
}

/**
 * The lines the queue page prints under its title: waiting, called, in
 * consultation, skipped (when any) and the active total.
 *
 * Ordered so the figure the dashboard labels *Waiting* appears first, which is
 * what makes the two screens read as one report rather than two.
 */
export function queueSummary(counts) {
  const c = counts || {};
  const rows = [
    { status: 'waiting', labelKey: 'waitingKey' },
    { status: 'called', labelKey: 'calledKey' },
    { status: 'in_consultation', labelKey: 'inConsultationKey' },
    { status: 'skipped', labelKey: 'skippedKey' },
  ].map((row) => ({ ...row, count: Math.max(0, Number(c[row.status]) || 0) }));
  return {
    rows: rows.filter((row) => row.status !== 'skipped' || row.count > 0),
    active: activeQueueCount(c),
  };
}
