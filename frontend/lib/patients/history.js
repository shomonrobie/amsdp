/* One patient's appointment history — the client's reading of the server's split.
 *
 * DR-WORK-01.  `GET /api/v1/worklist/patients/{id}/appointments` answers with
 * `previous` and `upcoming` already split on the **facility's** today, already
 * ordered, and already confined to the caller's branch and doctor scope.  The
 * browser therefore does not decide what "today" is (a browser-computed date
 * disagrees with the hospital calendar around midnight) and does not filter the
 * rows: it renders what the server sent, and says so when the history is
 * truncated.
 *
 * Nothing here is an authorization boundary: an out-of-scope patient is the
 * server's 404, identical to an unknown id.
 */

/** The history path for one patient. */
export function historyPath(patientId) {
  return '/api/v1/worklist/patients/' + encodeURIComponent(String(patientId || ''))
    + '/appointments';
}

/** The patient header, normalised — never invented. */
export function historyPatient(payload) {
  const p = (payload && payload.patient) || {};
  return {
    id: String(p.id || ''),
    name: String(p.name || ''),
    mobile: String(p.mobile || ''),
    sex: String(p.sex || ''),
    dateOfBirth: String(p.date_of_birth || ''),
  };
}

function historyRow(item) {
  const row = item || {};
  return {
    appointmentId: String(row.appointment_id || ''),
    date: String(row.appointment_date || ''),
    time: String(row.appointment_time || ''),
    status: String(row.status || ''),
    bucket: String(row.status_bucket || ''),
    queueStatus: String(row.queue_status || ''),
    doctorName: String(row.doctor_name || ''),
    branchName: String(row.branch_name || ''),
    reason: String(row.reason || ''),
    location: String(row.location_label || ''),
    token: String(row.token_number || ''),
  };
}

/** `{previous, upcoming, truncated, facilityToday}` — the server's own split. */
export function splitHistory(payload) {
  const body = payload || {};
  return {
    previous: (Array.isArray(body.previous) ? body.previous : []).map(historyRow),
    upcoming: (Array.isArray(body.upcoming) ? body.upcoming : []).map(historyRow),
    truncated: body.truncated === true,
    facilityToday: String(body.facility_today || ''),
  };
}

/** True when the patient has no recorded visit at all (not "loading", not "failed"). */
export function isEmptyHistory(payload) {
  const split = splitHistory(payload);
  return split.previous.length === 0 && split.upcoming.length === 0;
}
