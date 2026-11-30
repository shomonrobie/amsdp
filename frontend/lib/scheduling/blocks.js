/* MP-16 / W4.2 — the blocked-period screen's rules (BR §15).
 *
 * The API exists and is tested (`backend/scheduling/blocks.py`): create + list +
 * cancel per **schedule**, `schedule.manage` to write, audit `schedule.blocked`
 * and `schedule.block_cancelled` with before/after.  This module is the client
 * half, kept free of React so it can be asserted without a browser:
 *
 *  * which schedules the screen may offer (`schedulesFromSessions` — the branch's
 *    own sessions, so a schedule in another branch cannot be guessed);
 *  * what a new block may contain (`pendingBlock` — the same bounds the service
 *    applies, so the operator gets a sentence instead of a round trip);
 *  * which existing blocks a candidate *overlaps* (`overlappingBlocks`).
 *
 * Three rules this module deliberately does **not** invent:
 *
 *  1. **No edit.** The service has no update route, and MP-16's approved design
 *     is "cancel, never delete": a block that refused bookings is history.  A
 *     correction is a cancellation plus a new block, and the screen says so
 *     rather than offering a control the API would answer 405 to.
 *  2. **Overlap is not refused.** A block is a *union* of unavailable hours, so
 *     two overlapping blocks are harmless and the service accepts them.  The
 *     screen warns (the operator may have meant to extend the first one) but
 *     never blocks the save — the server decides, and it does not refuse.
 *  3. **The doctor is the schedule's.** The service takes `doctor_id` from the
 *     schedule row, never from the body, so the screen never sends one: a body
 *     could block a doctor who never asked for leave.
 */
import { isHhmm, minutesOf, overlaps } from '../facility.js';

/** Mirrors `scheduling/blocks.py`; the service is authoritative. */
export const MAX_BLOCK_DAYS = 366;
export const MIN_REASON_LENGTH = 3;
export const MAX_REASON_LENGTH = 200;

/** The status a block can be cancelled from. */
export const CANCELLABLE = 'active';

/** `GET|POST /api/v1/schedules/{schedule_id}/blocks`. */
export function blocksPath(scheduleId) {
  return '/api/v1/schedules/' + encodeURIComponent(scheduleId) + '/blocks';
}

/** `DELETE /api/v1/schedules/{schedule_id}/blocks/{block_id}?reason=…`. */
export function cancelPath(scheduleId, blockId, reason = '') {
  const base = blocksPath(scheduleId) + '/' + encodeURIComponent(blockId);
  const text = (reason || '').trim();
  return text ? base + '?reason=' + encodeURIComponent(text) : base;
}

/** The list query: a date range plus the cancelled-history switch. */
export function listQuery({ dateFrom = '', dateTo = '', includeCancelled = false } = {}) {
  const parts = [];
  if (dateFrom) parts.push('date_from=' + encodeURIComponent(dateFrom));
  if (dateTo) parts.push('date_to=' + encodeURIComponent(dateTo));
  if (includeCancelled) parts.push('include_cancelled=true');
  return parts.length ? '?' + parts.join('&') : '';
}


// ---------------------------------------------------------------------------
// Dates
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
  // Round-trip through Date: a day that does not exist normalises to another.
  const probe = new Date(Date.UTC(year, month - 1, day));
  return probe.getUTCFullYear() === year
    && probe.getUTCMonth() === month - 1
    && probe.getUTCDate() === day;
}

/** Inclusive day count of `start..end`, or `null` when either side is not a date. */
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

// ---------------------------------------------------------------------------
// Windows
// ---------------------------------------------------------------------------

/** Classify a stored/typed window exactly as `common.schedule_blocks` does. */
export function windowKind(start, end) {
  const hasStart = !!(start && String(start).trim());
  const hasEnd = !!(end && String(end).trim());
  if (!hasStart && !hasEnd) return 'whole_day';
  if (hasStart !== hasEnd) return 'incomplete';
  if (!isHhmm(start) || !isHhmm(end)) return 'malformed';
  if (minutesOf(end) <= minutesOf(start)) return 'malformed';
  return 'window';
}

/** "all day", "09:00–11:00", or the server's own degradation label. */
export function windowLabel(block) {
  const label = block && block.window_label;
  if (label) return label;
  const kind = windowKind(block && block.start_time, block && block.end_time);
  if (kind === 'window') return block.start_time + '–' + block.end_time;
  return 'all day';
}


// ---------------------------------------------------------------------------
// Reading
// ---------------------------------------------------------------------------

const text = (value) => (value === null || value === undefined ? '' : String(value));

/** One block as the table needs it — no field invented, no window guessed. */
export function readBlock(raw, scheduleId = '') {
  const row = raw && typeof raw === 'object' ? raw : {};
  return {
    id: text(row.id),
    scheduleId: text(row.schedule_id) || text(scheduleId),
    doctorId: text(row.doctor_id),
    doctorName: text(row.doctor_name),
    startDate: text(row.start_date),
    endDate: text(row.end_date) || text(row.start_date),
    startTime: text(row.start_time),
    endTime: text(row.end_time),
    wholeDay: row.whole_day === undefined
      ? windowKind(row.start_time, row.end_time) === 'whole_day'
      : !!row.whole_day,
    windowLabel: windowLabel(row),
    reason: text(row.reason),
    status: text(row.status) || 'active',
    createdBy: text(row.created_by),
    createdAt: text(row.created_at),
    cancelledBy: text(row.cancelled_by),
    cancelledAt: text(row.cancelled_at),
    cancelReason: text(row.cancel_reason),
  };
}

/** The list payload, ordered by date then time (whole-day rows first). */
export function readBlocks(payload, scheduleId = '') {
  const list = Array.isArray(payload) ? payload : (payload && payload.items) || [];
  return list
    .map((row) => readBlock(row, scheduleId))
    .sort((a, b) => (a.startDate === b.startDate
      ? (a.startTime || '').localeCompare(b.startTime || '')
      : a.startDate.localeCompare(b.startDate)));
}

/** Is this block still in force? */
export function isActive(block) {
  return ((block && block.status) || 'active') === 'active';
}

/** Only an active block can be cancelled (the service answers 422 otherwise). */
export function canCancel(block) {
  return isActive(block);
}

// ---------------------------------------------------------------------------
// Schedules available to the screen
// ---------------------------------------------------------------------------

/**
 * The branch's schedules, derived from its sessions.
 *
 * The API nests sessions inside a schedule and only writes blocks against a
 * schedule, so the screen needs schedule ids.  It takes them from the branch's
 * own session list (one request, already branch-scoped server-side) — never from
 * free text, so a schedule id from another branch cannot be typed in.
 */
export function schedulesFromSessions(sessions, doctors = []) {
  const list = Array.isArray(sessions) ? sessions : [];
  const byId = new Map();
  list.forEach((row) => {
    const id = text(row.schedule_id);
    if (!id) return;
    if (!byId.has(id)) {
      byId.set(id, {
        scheduleId: id,
        doctorId: text(row.doctor_id),
        doctorName: text(row.doctor_name) || nameOf(doctors, row.doctor_id),
        sessionCount: 0,
      });
    }
    byId.get(id).sessionCount += 1;
  });
  return [...byId.values()].sort((a, b) => a.doctorName.localeCompare(b.doctorName));
}

function nameOf(doctors, doctorId) {
  const list = Array.isArray(doctors) ? doctors : [];
  const found = list.find((d) => d.id === doctorId);
  return found ? text(found.name) : '';
}


// ---------------------------------------------------------------------------
// Writing
// ---------------------------------------------------------------------------

/** A blank draft: today's date, whole day, empty reason. */
export function emptyDraft(today = '') {
  return { startDate: today, endDate: today, startTime: '', endTime: '', reason: '' };
}

/**
 * Validate a draft against the service's own rules and build the `POST` body.
 *
 * Returns `{ok: true, body}` or `{ok: false, error}` where `error` is an i18n key.
 * The body never carries `doctor_id`, `organization_id` or `branch_id`: all three
 * come from the schedule the request is addressed to.
 */
export function pendingBlock(draft) {
  const d = draft && typeof draft === 'object' ? draft : {};
  const startDate = text(d.startDate).trim();
  const endDate = text(d.endDate).trim() || startDate;
  const startTime = text(d.startTime).trim();
  const endTime = text(d.endTime).trim();
  const reason = text(d.reason).trim();

  if (!startDate) return { ok: false, error: 'blkStartRequired' };
  if (!isIsoDate(startDate)) return { ok: false, error: 'blkDateFormat' };
  if (!isIsoDate(endDate)) return { ok: false, error: 'blkDateFormat' };
  if (endDate < startDate) return { ok: false, error: 'blkEndBeforeStart' };
  const days = dayCount(startDate, endDate);
  if (days !== null && days > MAX_BLOCK_DAYS) return { ok: false, error: 'blkTooLong' };

  const kind = windowKind(startTime, endTime);
  if (kind === 'incomplete') return { ok: false, error: 'blkHalfWindow' };
  if (kind === 'malformed') {
    if (!isHhmm(startTime) || !isHhmm(endTime)) return { ok: false, error: 'blkTimeFormat' };
    return { ok: false, error: 'blkWindowOrder' };
  }

  if (!reason) return { ok: false, error: 'blkReasonRequired' };
  if (reason.length < MIN_REASON_LENGTH) return { ok: false, error: 'blkReasonShort' };
  if (reason.length > MAX_REASON_LENGTH) return { ok: false, error: 'blkReasonLong' };

  const body = { start_date: startDate, end_date: endDate, reason };
  if (kind === 'window') {
    body.start_time = startTime;
    body.end_time = endTime;
  }
  return { ok: true, body };
}

/**
 * The active blocks a candidate overlaps — a warning, never a refusal.
 *
 * Two blocks covering the same hour are a union, not a conflict: the service
 * accepts them and the availability read is unchanged.  The screen mentions the
 * overlap because the operator usually meant to extend the existing block, and a
 * silent second row would be discovered only at cancellation time.
 */
export function overlappingBlocks(blocks, draft) {
  const list = Array.isArray(blocks) ? blocks : [];
  const d = draft && typeof draft === 'object' ? draft : {};
  const startDate = text(d.startDate).trim();
  const endDate = text(d.endDate).trim() || startDate;
  if (!isIsoDate(startDate) || !isIsoDate(endDate) || endDate < startDate) return [];
  const kind = windowKind(d.startTime, d.endTime);
  return list.filter((block) => {
    if (!isActive(block)) return false;
    if (!rangesOverlap(startDate, endDate, block.startDate, block.endDate)) return false;
    // A whole-day block (either side) overlaps every window on those dates; a
    // window only overlaps another window when the hours intersect.
    if (kind !== 'window') return true;
    if (block.wholeDay) return true;
    return overlaps(d.startTime, d.endTime, block.startTime, block.endTime);
  });
}

/** The change a cancellation needs: a reason is optional here, as in the API. */
export function pendingCancel(reason) {
  const value = text(reason).trim();
  if (value && value.length < MIN_REASON_LENGTH) {
    return { ok: false, error: 'blkReasonShort' };
  }
  if (value.length > MAX_REASON_LENGTH) return { ok: false, error: 'blkReasonLong' };
  return { ok: true, body: { reason: value } };
}
