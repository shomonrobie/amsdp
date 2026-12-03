/* MP-12 / W3.2 — the staff token slip's client-side decisions.
 *
 * The slip itself is drawn by `pages/slip/[entryId].js`; everything this module
 * decides is testable without React:
 *
 *  * **which token is printed** — `payload.token`, the string the queue entry
 *    already carries. Nothing here formats, pads or recomputes a token, so the
 *    printed slip, the queue list, the waiting-room board and the patient's own
 *    page cannot disagree;
 *  * **which lines appear** — `slipFields` drops empty values, so a walk-in slip
 *    prints the token and the doctor instead of "Room:" followed by nothing;
 *  * **which paper** — `thermal` (80 mm) or `a4`; `pageSizeCss` is what the page
 *    injects as `@page`, because a class cannot change a page box;
 *  * **why there is no QR** — `qrNoticeKey` turns the server's named refusal into
 *    a sentence, so the operator is told what happened rather than shown a blank
 *    square.
 *
 * Printing is the browser's own dialog. There is no server-rendered PDF: the
 * patient token card (MP-25) already prints this way and a second mechanism would
 * be a second thing to keep correct on a thermal printer.
 */

/** Paper layouts the server accepts (`queuing/slip.py: SLIP_LAYOUTS`). */
export const SLIP_LAYOUTS = ['thermal', 'a4'];

export const DEFAULT_SLIP_LAYOUT = 'thermal';

/** `GET /api/v1/queue/{id}/slip` — the preview (read-only). */
export function slipPath(entryId) {
  return '/api/v1/queue/' + encodeURIComponent(entryId) + '/slip';
}

/** `POST /api/v1/queue/{id}/slip/print` — records the print and returns the slip. */
export function printPath(entryId) {
  return slipPath(entryId) + '/print';
}

/** The request body for a print. `issue_qr` is asked for once, on the first print. */
export function printBody({ layout, issueQr } = {}) {
  return { layout: layoutFor(layout), issue_qr: issueQr === true };
}

/** Never trust a query parameter or a stale state value with the paper size. */
export function layoutFor(value) {
  return SLIP_LAYOUTS.includes(value) ? value : DEFAULT_SLIP_LAYOUT;
}

/** The `@page` rule for a layout. Injected by the page, not applied by a class. */
export function pageSizeCss(layout) {
  return layoutFor(layout) === 'a4'
    ? '@page { size: A4 portrait; margin: 12mm; }'
    : '@page { size: 80mm auto; margin: 3mm; }';
}

/**
 * The lines the slip prints, in reading order.
 *
 * Only non-empty values are returned: a walk-in entry has no appointment, so it
 * has no department, room or start time, and an empty labelled line would read as
 * missing information rather than as "not applicable".
 */
export function slipFields(payload) {
  if (!payload) return [];
  const rows = [
    { key: 'doctor_name', labelKey: 'doctor' },
    { key: 'department', labelKey: 'slipDepartment' },
    { key: 'room', labelKey: 'room' },
    { key: 'branch_name', labelKey: 'branch' },
    { key: 'date', labelKey: 'date' },
    { key: 'start_time', labelKey: 'time' },
  ];
  return rows
    .filter((row) => String(payload[row.key] || '').trim() !== '')
    .map((row) => ({ ...row, value: String(payload[row.key]) }));
}

/** The canonical token, exactly as stored. Empty only when the server sent none. */
export function tokenLine(payload) {
  return payload && payload.token ? String(payload.token) : '';
}

/** The QR image the slip shows, or '' when this print has none. */
export function qrSrc(payload) {
  return payload && payload.qr_url ? String(payload.qr_url) : '';
}

const QR_NOTICE_KEYS = {
  not_requested: 'slipQrNotRequested',
  no_appointment: 'slipQrNoAppointment',
  not_authorised: 'slipQrNotAuthorised',
  already_issued: 'slipQrAlreadyIssued',
};

/** The sentence explaining why a slip has no QR ('' when it has one). */
export function qrNoticeKey(payload) {
  if (!payload || qrSrc(payload)) return '';
  return QR_NOTICE_KEYS[payload.qr_unavailable] || 'slipQrNoQr';
}

/** `?print=1` — the check-in flow opens the slip ready to print. */
export function wantsAutoPrint(search) {
  const query = String(search || '');
  return /[?&]print=1(&|$)/.test(query);
}

/** The staff URL for an entry's slip; `auto` opens it already printing. */
export function slipHref(entryId, { auto } = {}) {
  return '/slip/' + encodeURIComponent(entryId) + (auto ? '?print=1' : '');
}

/**
 * May this row offer its slip action? (DR-SCOPE-02)
 *
 * The live finding: a doctor was offered a slip link for a queue entry belonging
 * to another doctor, and clicking it produced the slip page's "that queue entry
 * was not found, or you may not view it".  The server was right to refuse it; the
 * screen should never have offered it.
 *
 * Two conditions, both required:
 *
 *  * the role mirror (`canPrintSlip`) — the capability check the page has always
 *    applied, so a role that can never print is not offered the action; and
 *  * the **server's** per-entry answer `slip_available`, computed by
 *    `queuing/slip.py::may_open_slip` from the caller's doctor scope and print
 *    capability.  It is required to be exactly `true`: a missing field (an older
 *    backend) hides the action rather than guessing, because offering an action
 *    that 404s is the defect being fixed.
 *
 * This is not the authorization boundary.  `GET /api/v1/queue/{id}/slip` and the
 * print route still refuse a foreign entry; this only decides what is drawn.
 */
export function slipAvailable(entry, canPrintSlip) {
  if (!canPrintSlip) return false;
  return !!(entry && entry.slip_available === true);
}

/** The queue entry id in `/slip/<id>` — the page reads it from the path. */
export function entryIdFromPath(pathname) {
  const match = String(pathname || '').match(/\/slip\/([^/?#]+)/);
  return match ? decodeURIComponent(match[1]) : '';
}
