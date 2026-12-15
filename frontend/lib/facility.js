/* AMSDP facility + chamber model — pure helpers for the doctor and facility
 * screens (AMSDP-FACILITY-DOCTOR-01).
 *
 * The facility tree (floor → department → room) and the clinic session
 * (weekday + window + chamber) are server-owned; this module only shapes what
 * the API returns so the pages stay thin and the rules are unit-testable:
 *
 *  * a chamber reads as "৩য় তলা · কার্ডিওলজি · রুম ৩০২", skipping the parts a
 *    room does not have, so a room with no floor still names itself;
 *  * weekday numbering is 0 = Monday, exactly as `Schedule.slot_templates` and
 *    `schedule_sessions.day_of_week` store it;
 *  * `windowConflicts` mirrors the service's 409 rules (same doctor overlapping,
 *    same chamber overlapping, active rows only) so the form can warn *before*
 *    the request, while the server remains the authority that decides.
 */

/** Weekdays in the storage convention: 0 = Monday (never JavaScript's 0 = Sunday). */
export const WEEKDAYS = [
  { value: 0, en: 'Monday', enShort: 'Mon', bn: 'সোমবার', bnShort: 'সোম' },
  { value: 1, en: 'Tuesday', enShort: 'Tue', bn: 'মঙ্গলবার', bnShort: 'মঙ্গল' },
  { value: 2, en: 'Wednesday', enShort: 'Wed', bn: 'বুধবার', bnShort: 'বুধ' },
  { value: 3, en: 'Thursday', enShort: 'Thu', bn: 'বৃহস্পতিবার', bnShort: 'বৃহঃ' },
  { value: 4, en: 'Friday', enShort: 'Fri', bn: 'শুক্রবার', bnShort: 'শুক্র' },
  { value: 5, en: 'Saturday', enShort: 'Sat', bn: 'শনিবার', bnShort: 'শনি' },
  { value: 6, en: 'Sunday', enShort: 'Sun', bn: 'রবিবার', bnShort: 'রবি' },
];

/** BMDC verification states, in the order the backend accepts them. */
export const BMDC_STATUSES = ['unverified', 'pending_verification', 'verified', 'rejected'];

/** Permitted verification transitions — mirror of `profile.BMDC_TRANSITIONS`. */
export const BMDC_TRANSITIONS = {
  unverified: ['pending_verification', 'verified', 'rejected'],
  pending_verification: ['verified', 'rejected'],
  verified: ['rejected'],
  rejected: ['pending_verification', 'verified'],
};

/** Room types accepted by `facility.ROOM_TYPES`. */
export const ROOM_TYPES = ['consultation', 'procedure', 'ward', 'diagnostic', 'other'];

function localeOf(locale) {
  return locale === 'en' ? 'en' : 'bn';
}

/** "সোমবার" / "Monday", or the short form. Unknown days render as ''. */
export function dayName(day, locale = 'bn', short = false) {
  const row = WEEKDAYS.find((d) => d.value === Number(day));
  if (!row) return '';
  const l = localeOf(locale);
  return l === 'en' ? (short ? row.enShort : row.en) : (short ? row.bnShort : row.bn);
}

/** Minutes since midnight for `HH:MM`, or `null` when the value is not HH:MM. */
export function minutesOf(hhmm) {
  if (typeof hhmm !== 'string') return null;
  const m = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(hhmm.trim());
  if (!m) return null;
  return Number(m[1]) * 60 + Number(m[2]);
}

/** True when `value` is a 24-hour `HH:MM` string. */
export function isHhmm(value) {
  return minutesOf(value) !== null;
}

/** "09:00–12:00" — the window as the session list prints it. */
export function windowText(start, end) {
  if (!start || !end) return '';
  return `${start}–${end}`;
}

/** Half-open overlap: touching windows (09:00–10:00, 10:00–11:00) do not clash. */
export function overlaps(aStart, aEnd, bStart, bEnd) {
  const as = minutesOf(aStart);
  const ae = minutesOf(aEnd);
  const bs = minutesOf(bStart);
  const be = minutesOf(bEnd);
  if (as === null || ae === null || bs === null || be === null) return false;
  return as < be && bs < ae;
}

/**
 * Conflicts the service would answer with 409, computed ahead of the request.
 *
 * `candidate` is `{ id?, doctor_id?, room_id?, day_of_week, start_time,
 * end_time }`; `sessions` are session payloads from
 * `GET /api/v1/doctors/{id}/sessions` and/or
 * `GET /api/v1/branches/{id}/sessions`.  Retired rows never conflict, and a
 * candidate never conflicts with itself.
 *
 * Returns `{ doctor: [...], chamber: [...] }` — the caller decides which
 * message to show; the server still owns the decision.
 */
export function windowConflicts(candidate, sessions) {
  const result = { doctor: [], chamber: [] };
  if (!candidate) return result;
  const day = Number(candidate.day_of_week);
  const start = minutesOf(candidate.start_time);
  const end = minutesOf(candidate.end_time);
  if (!Number.isInteger(day) || start === null || end === null || end <= start) {
    return result;
  }
  (sessions || []).forEach((s) => {
    if (!s) return;
    if ((s.status || 'active') !== 'active') return;
    if (candidate.id && s.id === candidate.id) return;
    if (Number(s.day_of_week) !== day) return;
    if (!overlaps(candidate.start_time, candidate.end_time, s.start_time, s.end_time)) return;
    if (candidate.doctor_id && s.doctor_id === candidate.doctor_id) result.doctor.push(s);
    if (candidate.room_id && s.room_id === candidate.room_id) result.chamber.push(s);
  });
  return result;
}

/* ------------------------------------------------------------------------- */
/* AMSDP-SCHEDULE-MULTIDAY-01 — publish one window on several weekdays       */
/* ------------------------------------------------------------------------- */

/**
 * Add `day` to a selected-days array, or remove it when already selected.
 *
 * The result is always sorted 0..6 without duplicates, because that order is
 * both the order the API is called in and the order a day list is printed in.
 * An order that followed click order would make the same selection read
 * differently in the confirmation and in the partial-failure report.
 */
export function toggleDay(days, day) {
  const value = Number(day);
  const chosen = new Set((days || []).map(Number)
    .filter((d) => Number.isInteger(d) && d >= 0 && d <= 6));
  if (!Number.isInteger(value) || value < 0 || value > 6) return [...chosen].sort((a, b) => a - b);
  if (chosen.has(value)) chosen.delete(value);
  else chosen.add(value);
  return [...chosen].sort((a, b) => a - b);
}

/** "সোম, বুধ, শুক্র" / "Mon, Wed, Fri" — the days as one localised list. */
export function dayListText(days, locale = 'bn', short = true) {
  return (days || []).map((d) => dayName(d, locale, short)).filter(Boolean).join(', ');
}

/**
 * The conflicts each selected weekday would hit, for the *same* window and
 * chamber created on several days.
 *
 * `windowConflicts` answers one candidate at a time; repeating a session is
 * still one candidate per day, and the operator needs to see which days clash
 * before the request goes out. Only clashing days are returned, so an empty
 * array means "nothing to warn about" — the server still decides.
 */
export function dayConflicts(candidate, days, sessions) {
  if (!candidate) return [];
  return (days || []).map(Number)
    .filter((d) => Number.isInteger(d) && d >= 0 && d <= 6)
    .sort((a, b) => a - b)
    .map((day) => ({ day, ...windowConflicts({ ...candidate, day_of_week: day }, sessions) }))
    .filter((row) => row.doctor.length > 0 || row.chamber.length > 0);
}

/**
 * One `POST /schedules/{id}/sessions` body per selected day — the same window,
 * chamber and capacity repeated across the chosen weekdays.
 *
 * Kept pure so the request set is asserted rather than described: the screen
 * must never send a day the operator did not tick, nor drop one they did.
 */
export function sessionBodies(window, days) {
  return (days || []).map(Number)
    .filter((d) => Number.isInteger(d) && d >= 0 && d <= 6)
    .sort((a, b) => a - b)
    .map((day) => ({ ...window, day_of_week: day }));
}

/* ------------------------------------------------------------------------- */
/* AMSDP-SCHED-MULTI-DIM-01 — a configuration row declares several periods   */
/* ------------------------------------------------------------------------- */

/**
 * A row's periods, normalised to `{start_time, end_time}` string pairs.
 *
 * The row editor starts with one period and lets the operator add more, so the
 * shape it holds is whatever the inputs produced.  Every reader below goes
 * through this function, which is what keeps a half-typed period from reaching
 * the cross product as `undefined`.
 */
export function normalisePeriods(periods) {
  return (periods || []).map((p) => ({
    start_time: String((p && p.start_time) || '').trim(),
    end_time: String((p && p.end_time) || '').trim(),
  }));
}

/**
 * What is wrong with a row's period list — `''` when nothing is.
 *
 * A closed vocabulary (`'empty' | 'incomplete' | 'inverted' | 'overlap'`) rather
 * than a message: the page maps the code to its own bilingual string, so this
 * module stays free of both languages, exactly as `windowConflicts` does.
 *
 * Touching periods (09:00–12:00 then 12:00–15:00) are accepted — the service's
 * overlap rule is half-open, and two windows that meet at a boundary do not
 * clash.  Only a real intersection is `'overlap'`, because the row would ask the
 * service for two sessions it is guaranteed to refuse.
 */
export function periodsProblem(periods) {
  const rows = normalisePeriods(periods);
  if (!rows.length) return 'empty';
  const windows = [];
  for (const row of rows) {
    const start = minutesOf(row.start_time);
    const end = minutesOf(row.end_time);
    if (start === null || end === null) return 'incomplete';
    if (end <= start) return 'inverted';
    windows.push([start, end]);
  }
  const sorted = windows.slice().sort((a, b) => a[0] - b[0]);
  for (let i = 1; i < sorted.length; i += 1) {
    if (sorted[i][0] < sorted[i - 1][1]) return 'overlap';
  }
  return '';
}

/**
 * One entry per session a row would create: the cross product of its chosen
 * weekdays and its periods, ordered by weekday then start.
 *
 * The order is fixed rather than click-ordered because it is the order the
 * requests go out in and the order a partial-failure report is read in; two
 * operators making the same selection must not see two different sequences.
 */
export function rowSessions(row) {
  if (!row) return [];
  const days = (row.days_of_week || []).map(Number)
    .filter((d) => Number.isInteger(d) && d >= 0 && d <= 6)
    .sort((a, b) => a - b);
  const periods = normalisePeriods(row.periods);
  const out = [];
  for (const day of days) {
    for (const period of periods) {
      out.push({
        day_of_week: day,
        start_time: period.start_time,
        end_time: period.end_time,
      });
    }
  }
  return out.sort((a, b) => (a.day_of_week - b.day_of_week)
    || ((minutesOf(a.start_time) || 0) - (minutesOf(b.start_time) || 0)));
}

/** A ceiling on rows in one publish, so the act's size stays visible (R1). */
export const BUILDER_ROW_LIMIT = 50;

/**
 * The complete request set for a matrix of configuration rows.
 *
 * One body per (row, weekday, period) — the same shape the single-session
 * endpoint already accepts, carrying `row_index` so a refusal can be reported
 * against the row that caused it.  There is deliberately **no** bulk payload
 * here: the owner rejected a bulk write endpoint (D-2), so the page posts these
 * one at a time through `POST /api/v1/schedules/{id}/sessions`.
 */
export function builderSessions(rows) {
  const out = [];
  (rows || []).forEach((row, index) => {
    for (const session of rowSessions(row)) {
      out.push({
        row_index: index,
        doctor_id: (row && row.doctor_id) || '',
        branch_id: (row && row.branch_id) || '',
        day_of_week: session.day_of_week,
        start_time: session.start_time,
        end_time: session.end_time,
        room_id: (row && row.room_id) || null,
        slot_duration_minutes: Number(row && row.slot_duration_minutes) || 15,
        max_patients: Number(row && row.max_patients) || 1,
      });
    }
  });
  return out;
}

/**
 * The first thing that stops the whole matrix being published, or `null`.
 *
 * Returns `{ row_index, code }` with the same closed vocabulary style as
 * `periodsProblem`.  The page refuses in this order — an empty matrix, then a
 * row without a doctor, then a row without a day, then a row whose periods do
 * not make sense — so the operator is told the first thing to fix rather than a
 * list they have to triage.  The server still decides; this only saves the round
 * trip, and every field it checks is re-validated there.
 */
export function rowsProblem(rows) {
  const list = rows || [];
  if (!list.length) return { row_index: -1, code: 'rowsRequired' };
  if (list.length > BUILDER_ROW_LIMIT) return { row_index: -1, code: 'rowLimit' };
  for (let i = 0; i < list.length; i += 1) {
    const row = list[i] || {};
    if (!row.doctor_id) return { row_index: i, code: 'rowDoctorRequired' };
    if (!(row.days_of_week || []).length) return { row_index: i, code: 'rowDaysRequired' };
    const problem = periodsProblem(row.periods);
    if (problem) {
      return {
        row_index: i,
        code: {
          empty: 'periodEmpty',
          incomplete: 'periodIncomplete',
          inverted: 'periodInverted',
          overlap: 'periodOverlap',
        }[problem],
      };
    }
  }
  return null;
}

/* ------------------------------------------------------------------------- */
/* AMSDP-SCHED-MULTI-DIM-01 / P2 — preview and the per-row publication record */
/* ------------------------------------------------------------------------- */

/**
 * The planned jobs grouped per doctor — the shape the preview endpoint takes.
 *
 * The preview is keyed on one doctor at a branch (the whole verdict is about
 * that doctor), so a matrix naming several doctors becomes one request per
 * doctor.  Each entry keeps its **global** index in `planned`, because that is
 * what the results table and the retry set are addressed by; the server's
 * per-row `index` is local to its own batch and is never used as an identity.
 */
export function previewGroups(planned) {
  const groups = new Map();
  (planned || []).forEach((job, index) => {
    const key = (job && job.doctor_id) || '';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push({ index, job });
  });
  return [...groups.entries()].map(([doctor_id, entries]) => ({ doctor_id, entries }));
}

/**
 * The POST body for one doctor's preview.
 *
 * Deliberately not `builderSessions` output: the preview takes exactly the
 * session fields, and sending `row_index`/`doctor_id` per row would be a second
 * shape of the same request that the server would then have to ignore.
 */
export function previewPayload(doctorId, jobs) {
  return {
    doctor_id: doctorId || '',
    sessions: (jobs || []).map((job) => ({
      day_of_week: Number(job.day_of_week),
      start_time: job.start_time,
      end_time: job.end_time,
      room_id: job.room_id || null,
      slot_duration_minutes: Number(job.slot_duration_minutes) || 15,
      max_patients: Number(job.max_patients) || 1,
    })),
  };
}

/**
 * A stable fingerprint of the planned set, used to refuse a stale publish.
 *
 * Publish is only allowed for the configuration that was previewed (§8.4 guard
 * 1).  The fingerprint is the *plan*, not the form: editing a row in a way that
 * changes no request (a chamber the operator then un-picks) must not force a new
 * preview, and changing any of these eight values must.
 */
export function plannedFingerprint(planned) {
  return JSON.stringify((planned || []).map((job) => [
    job.doctor_id || '', job.branch_id || '', Number(job.day_of_week),
    job.start_time, job.end_time, job.room_id || '',
    Number(job.slot_duration_minutes) || 15, Number(job.max_patients) || 1,
  ]));
}

/** A verdict for a row the server did not answer for — never publishable. */
export const UNPREVIEWED_VERDICT = Object.freeze({
  verdict: 'unpreviewed',
  status_code: 0,
  reason: '',
  publishable: false,
  warning: false,
});

/**
 * Fold one preview response into the page's verdict map, keyed by global index.
 *
 * A row the server did not answer for is recorded as `unpreviewed` and is **not**
 * publishable: the fail-closed direction is the only safe one when the two lists
 * disagree, and it can then only cost a request, never a bad write.
 */
export function verdictsFor(payload, entries, into = {}) {
  const verdicts = (payload && payload.verdicts) || [];
  (entries || []).forEach((entry, position) => {
    const verdict = verdicts[position];
    into[entry.index] = verdict
      ? Object.assign({}, verdict, { index: entry.index })
      : Object.assign({}, UNPREVIEWED_VERDICT, { index: entry.index });
  });
  return into;
}

/**
 * May this verdict be published?
 *
 * The server decides — `publishable` is its own statement about what publish will
 * do — and anything else, including a code this client has never seen, is a no.
 * Re-deriving the rule here from a list of codes would be a second authority that
 * could drift from the first.
 */
export function mayPublish(verdict) {
  return Boolean(verdict && verdict.publishable === true);
}

/** A fresh per-row record for one publish (or retry) pass. */
export function newRun(planned, fingerprint) {
  return {
    fingerprint: fingerprint || plannedFingerprint(planned),
    rows: (planned || []).map((job, index) => ({
      index,
      status: 'pending',
      status_code: 0,
      message: '',
    })),
  };
}

/** The statuses a retry may resubmit — never `created`, never `pending`. */
export const RETRYABLE_STATUSES = Object.freeze(['refused', 'failed', 'skipped']);

/**
 * Record one row's outcome.
 *
 * A `created` row is **final**: it is never demoted, never marked refused and
 * never resubmitted, because the session it names is a real, individually audited
 * row that a person watched succeed (§8.3 rule 1).  That is enforced here rather
 * than at each call site, so no later edit can reintroduce a double submit.
 */
export function markResult(run, index, status, statusCode = 0, message = '') {
  if (!run) return run;
  const rows = run.rows.map((row) => {
    if (row.index !== index) return row;
    if (row.status === 'created') return row;
    return Object.assign({}, row, {
      status,
      status_code: statusCode,
      message: String(message || ''),
    });
  });
  return Object.assign({}, run, { rows });
}

/** The row indices a retry may resubmit, in plan order. */
export function retryIndices(run) {
  return ((run && run.rows) || [])
    .filter((row) => RETRYABLE_STATUSES.includes(row.status))
    .map((row) => row.index);
}

/** The counts behind the summary line: created / refused / failed / skipped. */
export function runSummary(run) {
  const rows = (run && run.rows) || [];
  const out = { total: rows.length, pending: 0, created: 0, refused: 0,
    failed: 0, skipped: 0 };
  rows.forEach((row) => {
    if (out[row.status] === undefined) return;
    out[row.status] += 1;
  });
  return out;
}

/** "৩য় তলা · কার্ডিওলজি · রুম ৩০২" for any payload carrying chamber names. */
export function chamberText(row) {
  if (!row) return '';
  const parts = [row.floor_name, row.department_name, row.room_name]
    .map((p) => (p || '').trim())
    .filter(Boolean);
  return parts.join(' · ');
}

/** The chamber of a room record ("২য় তলা · মেডিসিন · রুম ২০১").
 *
 * A room record names itself `name`, while a session payload names it
 * `room_name`; mapping here keeps `chamberText` single-purpose and means the
 * picker label cannot silently lose the room number.
 */
export function roomChamberText(room) {
  if (!room) return '';
  return chamberText({
    floor_name: room.floor_name,
    department_name: room.department_name,
    room_name: room.name || room.room_name || '',
  });
}

/** Active rows only — the default view of every facility list. */
export function activeOnly(rows) {
  return (rows || []).filter((r) => (r.status || 'active') === 'active');
}

/**
 * Rooms grouped under their floor for the facility tree.
 *
 * Floors sort by `level` (then name); rooms with no floor come last under
 * `floor: null`, because "unassigned" is a state the operator must see rather
 * than a room that silently disappears.
 */
export function groupRoomsByFloor(rooms, floors) {
  const activeFloors = (floors || []).slice().sort((a, b) => {
    const la = a.level === null || a.level === undefined ? 999 : Number(a.level);
    const lb = b.level === null || b.level === undefined ? 999 : Number(b.level);
    if (la !== lb) return la - lb;
    return String(a.name || '').localeCompare(String(b.name || ''));
  });
  const groups = activeFloors.map((floor) => ({
    floor,
    rooms: (rooms || []).filter((r) => r.floor_id === floor.id),
  }));
  const orphans = (rooms || []).filter(
    (r) => !r.floor_id || !activeFloors.some((f) => f.id === r.floor_id));
  if (orphans.length) groups.push({ floor: null, rooms: orphans });
  return groups;
}

/** Rooms grouped by department (a room may sit on a floor *and* in a department). */
export function groupRoomsByDepartment(rooms, departments) {
  const groups = (departments || []).map((dept) => ({
    department: dept,
    rooms: (rooms || []).filter((r) => r.department_id === dept.id),
  }));
  const orphans = (rooms || []).filter(
    (r) => !r.department_id || !(departments || []).some((d) => d.id === r.department_id));
  if (orphans.length) groups.push({ department: null, rooms: orphans });
  return groups;
}

/**
 * `{ value, label }` options for a chamber picker — the label is the full
 * chamber so two rooms named "রুম ১" on different floors stay distinguishable.
 */
export function roomOptions(rooms) {
  return activeOnly(rooms)
    .slice()
    .sort((a, b) => roomChamberText(a).localeCompare(roomChamberText(b)))
    .map((r) => ({ value: r.id, label: roomChamberText(r) || r.name }));
}

/** How many active sessions occupy each room — the facility screen's usage column. */
export function roomUsage(sessions) {
  const counts = {};
  (sessions || []).forEach((s) => {
    if (!s || !s.room_id) return;
    if ((s.status || 'active') !== 'active') return;
    counts[s.room_id] = (counts[s.room_id] || 0) + 1;
  });
  return counts;
}

/** Totals for the facility header ("৩ তলা · ২ বিভাগ · ৮ কক্ষ"). */
export function facilityCounts(tree) {
  return {
    floors: ((tree && tree.floors) || []).length,
    departments: ((tree && tree.departments) || []).length,
    rooms: ((tree && tree.rooms) || []).length,
  };
}

const HONORIFICS = ['ডা.', 'ডাঃ', 'ডাক্তার', 'dr.', 'dr', 'doctor'];

/** Two-character avatar text for a doctor with no photograph ("ডা. রহিম উদ্দিন" → "রউ"). */
export function initials(name) {
  const parts = String(name || '').trim().split(/\s+/)
    .filter((p) => p && !HONORIFICS.includes(p.toLowerCase()));
  if (!parts.length) return '?';
  if (parts.length === 1) return parts[0].slice(0, 2);
  return parts[0].charAt(0) + parts[1].charAt(0);
}

/** "ধানমন্ডি শাখা — ২য় তলা · রুম ২০১", or the branch plus the caller's "no chamber" label. */
export function assignmentText(assignment, roomsById, unassignedLabel) {
  if (!assignment) return '';
  const branch = assignment.branch_name || '';
  const room = roomsById && assignment.room_id ? roomsById[assignment.room_id] : null;
  const chamber = room ? roomChamberText(room) : (assignment.room_name || '');
  const place = chamber || unassignedLabel || '';
  return branch && place ? `${branch} — ${place}` : (branch || place);
}

/** Localised label for a BMDC verification state. */
export function bmdcLabel(status, locale = 'bn') {
  const l = localeOf(locale);
  const table = {
    unverified: { bn: 'যাচাই হয়নি', en: 'Unverified' },
    pending_verification: { bn: 'যাচাই চলছে', en: 'Pending verification' },
    verified: { bn: 'যাচাইকৃত', en: 'Verified' },
    rejected: { bn: 'যাচাই প্রত্যাখ্যাত', en: 'Rejected' },
  };
  const row = table[status] || table.unverified;
  return row[l];
}

/** Badge class for a verification state — verified green, rejected red, in-flight amber. */
export function bmdcBadgeClass(status) {
  if (status === 'verified') return 'badge badge-active';
  if (status === 'rejected') return 'badge badge-inactive';
  if (status === 'pending_verification') return 'badge badge-warn';
  return 'badge';
}

/** The states a doctor may move to from `status`, current state first. */
export function bmdcTransitions(status) {
  const current = BMDC_STATUSES.includes(status) ? status : 'unverified';
  return [current, ...(BMDC_TRANSITIONS[current] || [])];
}

/** BMDC number shape — mirror of `backend/doctor/verification.py`. */
export const BMDC_MIN_LEN = 3;
export const BMDC_MAX_LEN = 30;
const BMDC_PATTERN = /^[A-Z0-9][A-Z0-9-]*[A-Z0-9]$/;

/**
 * Canonical BMDC registration number, `''` when blank, or `null` when
 * malformed. The server still decides; this only spares an obvious round trip.
 */
export function normalizeBmdcNumber(value) {
  const raw = String(value == null ? '' : value).trim().toUpperCase();
  if (!raw) return '';
  if (raw.length < BMDC_MIN_LEN || raw.length > BMDC_MAX_LEN) return null;
  if (!BMDC_PATTERN.test(raw) || raw.includes('--') || !/[0-9]/.test(raw)) return null;
  return raw;
}

/** A speciality's display name in the active locale, falling back to the other. */
export function specialityName(specialty, locale = 'bn') {
  if (!specialty) return '';
  const bn = (specialty.name_bn || '').trim();
  const en = (specialty.name_en || '').trim();
  return localeOf(locale) === 'en' ? (en || bn) : (bn || en);
}
