/* DR-WORK-04 — the leave / schedule-change request screen's rules.
 *
 * The workflow exists server-side (`backend/scheduling/requests.py`) and its
 * rules are proved by `backend/tests/test_schedule_request_contract.py`.  This
 * module is the client half, kept free of React so it can be asserted without a
 * browser:
 *
 *  * what a filed request may contain (`pendingRequest` — the same bounds the
 *    service applies, so the doctor gets a sentence instead of a round trip);
 *  * what a decision needs (`pendingDecision` — an approval must repeat the
 *    affected count the server showed, a rejection must say why);
 *  * which rows this person may act on (`canDecide`, `canWithdraw`);
 *  * which pending requests a new one would collide with (`overlappingPending`).
 *
 * Three things this module deliberately does not invent:
 *
 *  1. **No edit.** A request is filed, decided or withdrawn; there is no update
 *     route, and a screen that offered one would be offering a 405.
 *  2. **The approval is never sent with a guessed count.** `acknowledgeImpact`
 *     is a parameter the caller must have obtained from the impact preview; the
 *     service refuses a mismatch with 409.
 *  3. **No scope fields.** `doctor_id`, `branch_id` and `organization_id` come
 *     from the schedule the request is addressed to, so the screen never sends
 *     them — a body that named a doctor could file leave for a colleague.
 */
import { isHhmm, minutesOf, overlaps } from '../facility.js';

/** Mirrors `common/schedule_requests.py`; the service is authoritative. */
export const REQUEST_TYPES = ['planned_leave', 'sick_leave', 'adjusted_hours',
  'schedule_change'];
export const STATUSES = ['pending', 'approved', 'rejected', 'withdrawn'];
export const PENDING = 'pending';
export const MAX_REQUEST_DAYS = 366;
export const MIN_REASON_LENGTH = 3;
export const MAX_REASON_LENGTH = 200;

/** i18n key per request type — one table, asserted complete by the tests. */
export const TYPE_KEYS = {
  planned_leave: 'scrTypePlannedLeave',
  sick_leave: 'scrTypeSickLeave',
  adjusted_hours: 'scrTypeAdjustedHours',
  schedule_change: 'scrTypeScheduleChange',
};

/** i18n key per status. */
export const STATUS_KEYS = {
  pending: 'scrStatusPending',
  approved: 'scrStatusApproved',
  rejected: 'scrStatusRejected',
  withdrawn: 'scrStatusWithdrawn',
};

/**
 * The capabilities the screen gates on.  The mirror of the server matrix in
 * `lib/auth.js` answers `can()`; the API enforces the same two names.
 */
export const REQUEST_CAPABILITY = 'schedule.request';
export const REVIEW_CAPABILITY = 'schedule.approve';


// ---------------------------------------------------------------------------
// Paths
// ---------------------------------------------------------------------------

/** `GET|POST /api/v1/schedules/{schedule_id}/requests`. */
export function requestsPath(scheduleId) {
  return '/api/v1/schedules/' + encodeURIComponent(scheduleId) + '/requests';
}

/** `GET /api/v1/schedule-requests` — the review queue. */
export const QUEUE_PATH = '/api/v1/schedule-requests';

/** `GET /api/v1/schedule-requests/{id}/impact`. */
export function impactPath(requestId) {
  return QUEUE_PATH + '/' + encodeURIComponent(requestId) + '/impact';
}

/** `POST /api/v1/schedule-requests/{id}/{approve|reject|withdraw}`. */
export function decisionPath(requestId, action) {
  const safe = ['approve', 'reject', 'withdraw'].includes(action) ? action : '';
  return QUEUE_PATH + '/' + encodeURIComponent(requestId) + '/' + safe;
}

/** The queue query string — only the filters that were given. */
export function queueQuery({ status = '', requestType = '', branchId = '',
  dateFrom = '', dateTo = '' } = {}) {
  const parts = [];
  if (status) parts.push('status=' + encodeURIComponent(status));
  if (requestType) parts.push('request_type=' + encodeURIComponent(requestType));
  if (branchId) parts.push('branch_id=' + encodeURIComponent(branchId));
  if (dateFrom) parts.push('date_from=' + encodeURIComponent(dateFrom));
  if (dateTo) parts.push('date_to=' + encodeURIComponent(dateTo));
  return parts.length ? '?' + parts.join('&') : '';
}


// ---------------------------------------------------------------------------
// Dates and windows
// ---------------------------------------------------------------------------

/** `YYYY-MM-DD` that names a real calendar day (2026-02-30 is not one). */
export function isIsoDate(text) {
  if (typeof text !== 'string') return false;
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text.trim());
  if (!m) return false;
  const year = Number(m[1]);
  const month = Number(m[2]);
  const day = Number(m[3]);
  if (month < 1 || month > 12 || day < 1 || day > 31) return false;
  const probe = new Date(Date.UTC(year, month - 1, day));
  return probe.getUTCFullYear() === year
    && probe.getUTCMonth() === month - 1
    && probe.getUTCDate() === day;
}

/** Inclusive day count of `start..end`, or `null` when either side is bad. */
export function dayCount(start, end) {
  if (!isIsoDate(start) || !isIsoDate(end)) return null;
  const a = Date.parse(start + 'T00:00:00Z');
  const b = Date.parse(end + 'T00:00:00Z');
  if (Number.isNaN(a) || Number.isNaN(b) || b < a) return null;
  return Math.round((b - a) / 86400000) + 1;
}

/** Do two inclusive date ranges share a day? */
export function rangesOverlap(aStart, aEnd, bStart, bEnd) {
  const aS = Date.parse(String(aStart) + 'T00:00:00Z');
  const aE = Date.parse(String(aEnd || aStart) + 'T00:00:00Z');
  const bS = Date.parse(String(bStart) + 'T00:00:00Z');
  const bE = Date.parse(String(bEnd || bStart) + 'T00:00:00Z');
  if ([aS, aE, bS, bE].some((v) => Number.isNaN(v))) return false;
  return aS <= bE && bS <= aE;
}

/** Classify a typed window the way `common.schedule_blocks` classifies one. */
export function windowKind(start, end) {
  const hasStart = !!(start && String(start).trim());
  const hasEnd = !!(end && String(end).trim());
  if (!hasStart && !hasEnd) return 'whole_day';
  if (hasStart !== hasEnd) return 'incomplete';
  if (!isHhmm(start) || !isHhmm(end)) return 'malformed';
  if (minutesOf(end) <= minutesOf(start)) return 'malformed';
  return 'window';
}

/** `all day`, `09:00–11:00`, or the server's own label when it sent one. */
export function windowLabel(row) {
  const label = row && row.window_label;
  if (label) return label;
  const kind = windowKind(row && row.start_time, row && row.end_time);
  if (kind === 'window') return row.start_time + '–' + row.end_time;
  return 'all day';
}


// ---------------------------------------------------------------------------
// Reading
// ---------------------------------------------------------------------------

const text = (value) => (value === null || value === undefined ? '' : String(value));

/** One request as the table needs it — no field invented. */
export function readRequest(raw, scheduleId = '') {
  const row = raw && typeof raw === 'object' ? raw : {};
  const status = text(row.status) || PENDING;
  const impact = row.impact && typeof row.impact === 'object' ? row.impact : {};
  return {
    id: text(row.id),
    organizationId: text(row.organization_id),
    branchId: text(row.branch_id),
    scheduleId: text(row.schedule_id) || text(scheduleId),
    doctorId: text(row.doctor_id),
    doctorName: text(row.doctor_name),
    requestType: text(row.request_type),
    startDate: text(row.start_date),
    endDate: text(row.end_date) || text(row.start_date),
    startTime: text(row.start_time),
    endTime: text(row.end_time),
    wholeDay: row.whole_day === undefined
      ? windowKind(row.start_time, row.end_time) === 'whole_day'
      : !!row.whole_day,
    windowLabel: windowLabel(row),
    reason: text(row.reason),
    status,
    requestedBy: text(row.requested_by),
    requestedAt: text(row.requested_at),
    decidedBy: text(row.decided_by),
    decidedAt: text(row.decided_at),
    decisionReason: text(row.decision_reason),
    appliedBlockId: text(row.applied_block_id),
    impactCount: Number(impact.count || 0),
    acknowledged: Number(impact.acknowledged || 0),
  };
}

/** The queue payload, pending first, then by the period the request covers. */
export function readRequests(payload, scheduleId = '') {
  const list = Array.isArray(payload) ? payload : (payload && payload.items) || [];
  return list
    .map((row) => readRequest(row, scheduleId))
    .sort((a, b) => {
      const aPending = a.status === PENDING ? 0 : 1;
      const bPending = b.status === PENDING ? 0 : 1;
      if (aPending !== bPending) return aPending - bPending;
      return a.startDate === b.startDate
        ? a.startDate.localeCompare(b.startDate) || a.id.localeCompare(b.id)
        : a.startDate.localeCompare(b.startDate);
    });
}

export function isPending(row) {
  return ((row && row.status) || PENDING) === PENDING;
}

/** Only a reviewer may decide, and only while the request is pending. */
export function canDecide(row, mayReview) {
  return !!mayReview && isPending(row);
}

/** Only the person who filed it may withdraw it (the service answers 403). */
export function canWithdraw(row, userId, mayRequest) {
  return !!mayRequest && isPending(row)
    && !!userId && text(row && row.requestedBy) === String(userId);
}

export function typeKey(requestType) {
  return TYPE_KEYS[requestType] || 'scrTypePlannedLeave';
}

export function statusKey(status) {
  return STATUS_KEYS[status] || 'scrStatusPending';
}

/** The impact payload's own headline, for the confirmation dialog. */
export function impactHeadline(preview) {
  const body = preview && typeof preview === 'object' ? preview : {};
  const impact = body.impact && typeof body.impact === 'object' ? body.impact : {};
  const enforcement = body.enforceable && typeof body.enforceable === 'object'
    ? body.enforceable : {};
  return {
    count: Number(impact.count || 0),
    days: Number(impact.days || 0),
    byStatus: impact.by_status && typeof impact.by_status === 'object'
      ? impact.by_status : {},
    enforceable: enforcement.enforceable === true,
    pastOnly: enforcement.past_only === true,
    listed: Array.isArray(body.appointments) ? body.appointments : [],
    truncated: impact.truncated === true,
  };
}


// ---------------------------------------------------------------------------
// Writing
// ---------------------------------------------------------------------------

/** A blank draft for the "file a request" dialog. */
export function emptyDraft(today = '') {
  return {
    requestType: 'planned_leave', startDate: today, endDate: today,
    startTime: '', endTime: '', reason: '',
  };
}

/**
 * Validate a draft against the service's own rules and build the `POST` body.
 *
 * Returns `{ok: true, body}` or `{ok: false, error}` where `error` is an i18n
 * key.  The body never carries `doctor_id`, `branch_id`, `organization_id` or
 * `status`: all four are the server's to decide.
 */
export function pendingRequest(draft) {
  const d = draft && typeof draft === 'object' ? draft : {};
  const requestType = text(d.requestType).trim();
  const startDate = text(d.startDate).trim();
  const endDate = text(d.endDate).trim() || startDate;
  const startTime = text(d.startTime).trim();
  const endTime = text(d.endTime).trim();
  const reason = text(d.reason).trim();

  if (!REQUEST_TYPES.includes(requestType)) return { ok: false, error: 'scrTypeRequired' };
  if (!startDate) return { ok: false, error: 'scrStartRequired' };
  if (!isIsoDate(startDate) || !isIsoDate(endDate)) return { ok: false, error: 'scrDateFormat' };
  if (endDate < startDate) return { ok: false, error: 'scrEndBeforeStart' };
  const days = dayCount(startDate, endDate);
  if (days !== null && days > MAX_REQUEST_DAYS) return { ok: false, error: 'scrTooLong' };

  const kind = windowKind(startTime, endTime);
  if (kind === 'incomplete') return { ok: false, error: 'scrHalfWindow' };
  if (kind === 'malformed') {
    if (!isHhmm(startTime) || !isHhmm(endTime)) return { ok: false, error: 'scrTimeFormat' };
    return { ok: false, error: 'scrWindowOrder' };
  }

  if (!reason) return { ok: false, error: 'scrReasonRequired' };
  if (reason.length < MIN_REASON_LENGTH) return { ok: false, error: 'scrReasonShort' };
  if (reason.length > MAX_REASON_LENGTH) return { ok: false, error: 'scrReasonLong' };

  const body = { request_type: requestType, start_date: startDate, end_date: endDate, reason };
  if (kind === 'window') {
    body.start_time = startTime;
    body.end_time = endTime;
  }
  return { ok: true, body };
}

/**
 * Validate a decision and build its body.
 *
 * An approval **must** carry the affected count the server showed
 * (`acknowledgeImpact`); without it the service answers 409, so refusing here
 * with a caption is the honest mirror rather than an invention.  A rejection
 * must state a reason — the service requires one too.
 */
export function pendingDecision(action, { reason = '', acknowledgeImpact = null } = {}) {
  const value = text(reason).trim();
  if (action === 'approve') {
    // A missing count is not zero: `Number(null)` would quietly approve a
    // request the reviewer never looked at.
    if (acknowledgeImpact === null || acknowledgeImpact === undefined
        || acknowledgeImpact === '') {
      return { ok: false, error: 'scrImpactMissing' };
    }
    const count = Number(acknowledgeImpact);
    if (!Number.isInteger(count) || count < 0) {
      return { ok: false, error: 'scrImpactMissing' };
    }
    if (value && value.length < MIN_REASON_LENGTH) return { ok: false, error: 'scrReasonShort' };
    if (value.length > MAX_REASON_LENGTH) return { ok: false, error: 'scrReasonLong' };
    return { ok: true, body: { acknowledge_impact: count, reason: value } };
  }
  if (action === 'reject') {
    if (!value) return { ok: false, error: 'scrDecisionReasonRequired' };
    if (value.length < MIN_REASON_LENGTH) return { ok: false, error: 'scrReasonShort' };
    if (value.length > MAX_REASON_LENGTH) return { ok: false, error: 'scrReasonLong' };
    return { ok: true, body: { reason: value } };
  }
  if (action === 'withdraw') {
    if (value && value.length < MIN_REASON_LENGTH) return { ok: false, error: 'scrReasonShort' };
    if (value.length > MAX_REASON_LENGTH) return { ok: false, error: 'scrReasonLong' };
    return { ok: true, body: { reason: value } };
  }
  return { ok: false, error: 'scrActionUnknown' };
}

/**
 * The pending requests a new draft would collide with.
 *
 * A warning before the round trip, because the service answers **409** for an
 * overlap or a duplicate and the doctor should see why before submitting.  The
 * rule is the server's: a whole-day request overlaps every window on its dates,
 * two windows overlap only where the hours intersect, and touching windows do
 * not overlap.  It never refuses locally — the server decides.
 */
export function overlappingPending(rows, draft) {
  const list = Array.isArray(rows) ? rows : [];
  const d = draft && typeof draft === 'object' ? draft : {};
  const startDate = text(d.startDate).trim();
  const endDate = text(d.endDate).trim() || startDate;
  if (!isIsoDate(startDate) || !isIsoDate(endDate) || endDate < startDate) return [];
  const kind = windowKind(d.startTime, d.endTime);
  return list.filter((row) => {
    if (!isPending(row)) return false;
    if (!rangesOverlap(startDate, endDate, row.startDate, row.endDate)) return false;
    if (kind !== 'window') return true;
    if (row.wholeDay) return true;
    return overlaps(d.startTime, d.endTime, row.startTime, row.endTime);
  });
}
