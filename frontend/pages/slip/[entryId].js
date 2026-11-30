import React from 'react';
import { tIn } from '../../lib/i18n';
import { apiFetch } from '../../lib/auth';
import {
  SLIP_LAYOUTS, entryIdFromPath, layoutFor, pageSizeCss, printBody,
  printPath, qrNoticeKey, qrSrc, slipFields, slipPath, tokenLine, wantsAutoPrint,
} from '../../lib/queue/slip';

/* MP-12 / W3.2 — the staff token slip.
 *
 * This is the same paper a receptionist hands over at check-in: the canonical
 * queue token, where to go (branch / department / room), when, and a QR that
 * opens the patient's own status page. No patient name, no mobile number, no
 * record id — the server builds the payload that way (`queuing/slip.py`) and this
 * page renders only the fields it is given.
 *
 * Printing is `window.print()`: the page the operator can see is the page that
 * comes out. The QR is drawn by the existing tracking endpoint
 * (`/api/v1/track/{token}/qr`), so the slip and the patient's own card cannot
 * point at different pages.
 *
 * The layout switch changes `@page` rather than a CSS class, because a class
 * cannot change a page box: 80 mm thermal roll by default, A4 on request.
 */

const LAYOUT_KEYS = { thermal: 'slipThermal', a4: 'slipA4' };

export default function SlipPage() {
  const [entryId, setEntryId] = React.useState('');
  const [slip, setSlip] = React.useState(null);
  const [layout, setLayout] = React.useState('thermal');
  const [lang, setLang] = React.useState('bn');
  const [loading, setLoading] = React.useState(true);
  const [err, setErr] = React.useState('');
  const [printing, setPrinting] = React.useState(false);
  const [pendingPrint, setPendingPrint] = React.useState(false);
  const [qrReady, setQrReady] = React.useState(false);
  const [printed, setPrinted] = React.useState(false);
  const autoFired = React.useRef(false);

  React.useEffect(() => {
    try {
      setLang(window.sessionStorage.getItem('locale') === 'en' ? 'en' : 'bn');
    } catch (e) { /* storage unavailable: Bangla is the default */ }
    setEntryId(entryIdFromPath(window.location.pathname));
  }, []);

  /* Preview first. The read issues nothing and records nothing: a print is the
     audited action, and it is what mints the QR when one is needed. */
  React.useEffect(() => {
    if (!entryId) return undefined;
    let live = true;
    setLoading(true);
    setErr('');
    apiFetch(slipPath(entryId))
      .then((payload) => {
        if (!live) return;
        setSlip(payload);
        setQrReady(!qrSrc(payload));
        setLoading(false);
      })
      .catch((e) => {
        if (!live) return;
        setErr((e && e.message) || String(e));
        setLoading(false);
      });
    return () => { live = false; };
  }, [entryId]);

  const printSlip = React.useCallback(async () => {
    if (!entryId || printing) return;
    setPrinting(true);
    setErr('');
    try {
      /* `issue_qr: true` on every print: the server issues one the first time and
         answers `already_issued` afterwards, so a patient's existing card is never
         invalidated by a reprint. */
      const payload = await apiFetch(printPath(entryId), {
        method: 'POST',
        body: JSON.stringify(printBody({ layout, issueQr: true })),
      });
      setSlip(payload);
      setQrReady(!qrSrc(payload));
      setPendingPrint(true);
    } catch (e) {
      setErr(tIn(lang, 'slipPrintFailed') + ': ' + ((e && e.message) || e));
    } finally {
      setPrinting(false);
    }
  }, [entryId, lang, layout, printing]);

  /* The dialog opens only once the QR image is on the page: printing before the
     image loads produces a slip with an empty square. */
  React.useEffect(() => {
    if (!pendingPrint) return;
    if (qrSrc(slip) && !qrReady) return;
    setPendingPrint(false);
    setPrinted(true);
    try { window.print(); } catch (e) { /* no print dialog available */ }
  }, [pendingPrint, qrReady, slip]);

  /* `?print=1` — the check-in / walk-in success flow lands here ready to print. */
  React.useEffect(() => {
    if (!slip || autoFired.current) return;
    if (!wantsAutoPrint(window.location.search)) return;
    autoFired.current = true;
    printSlip();
  }, [slip, printSlip]);

  const tr = (k) => tIn(lang, k);
  const token = tokenLine(slip);
  const fields = slipFields(slip);
  const qr = qrSrc(slip);
  const notice = slip ? qrNoticeKey(slip) : '';

  if (err && !slip) {
    return (
      <div className="slip-root"><div className="slip-sheet">
        <p className="slip-error" data-testid="slip-error">{err}</p>
        <p className="slip-hint">{tr('slipEntryMissing')}</p>
      </div></div>
    );
  }
  if (loading) {
    return (
      <div className="slip-root"><div className="slip-sheet">
        <p className="slip-hint">{tr('loading')}</p>
      </div></div>
    );
  }
  if (!slip) return null;

  return (
    <div className="slip-root">
      {/* One page box per layout. `@page` cannot be class-scoped, so the selected
          paper is injected here instead of applied as a class. */}
      <style>{pageSizeCss(layout)}</style>

      <div className="slip-sheet" data-testid="slip-sheet" data-layout={layoutFor(layout)}>
        <div className="slip-head">
          <strong className="slip-title">{tr('slipTitle')}</strong>
          <span className="slip-branch">{slip.branch_name || ''}</span>
        </div>

        {/* The canonical token, copied from the queue entry - the largest thing on
            the paper, because it is the only thing the patient is called by. */}
        <div className="slip-token" data-testid="slip-token">{token}</div>

        <dl className="slip-fields" data-testid="slip-fields">
          {fields.map((row) => (
            <React.Fragment key={row.key}>
              <dt>{tr(row.labelKey)}</dt>
              <dd>{row.value}</dd>
            </React.Fragment>
          ))}
        </dl>

        {slip.position ? (
          <p className="slip-hint">{tr('position')}: {slip.position}</p>
        ) : null}

        {/* Reuses the patient card's print block (`pqt-print-block` + `pqt-qr`), so
            one print stylesheet covers both surfaces. */}
        <div className="pqt-print-block slip-qr-block">
          {qr ? (
            <img className="pqt-qr" alt={tr('slipQrAlt')} data-testid="slip-qr"
              src={qr} onLoad={() => setQrReady(true)}
              onError={() => setQrReady(true)} />
          ) : (
            <div className="slip-qr-placeholder" data-testid="slip-qr-missing">
              <span>{tr('slipNoQr')}</span>
            </div>
          )}
          <div className="pqt-print-side">
            <p className="pqt-print-hint">
              <strong>{token}</strong>
            </p>
            <p className="pqt-print-hint">
              {qr ? tr('slipQrHint') : tr(notice)}
            </p>
          </div>
        </div>

        <p className="slip-privacy" data-testid="slip-privacy">{tr('slipPrivacy')}</p>
        {slip.booking_token ? (
          <p className="slip-hint">
            {tr('slipBookingToken')}: {slip.booking_token}
          </p>
        ) : null}
        {slip.reprint ? (
          <p className="slip-hint" data-testid="slip-reprint">
            {tr('slipReprintNotice')} {slip.print_count}
          </p>
        ) : null}

        {/* Screen furniture: hidden by `@media print`. */}
        <div className="slip-controls">
          <label className="slip-layout-label">
            {tr('slipLayout')}
            <select value={layout} onChange={(e) => setLayout(layoutFor(e.target.value))}
              data-testid="slip-layout">
              {SLIP_LAYOUTS.map((value) => (
                <option key={value} value={value}>{tr(LAYOUT_KEYS[value])}</option>
              ))}
            </select>
          </label>
          <button type="button" className="btn" disabled={printing}
            data-testid="slip-print" onClick={printSlip}>
            {printing ? tr('pleaseWait') : tr('slipPrint')}
          </button>
          <a className="btn btn-outline" href="/queue">{tr('backToQueue')}</a>
          {printed ? <span className="pqt-print-hint" data-testid="slip-printed">
            {tr('pqtPrinted')}
          </span> : null}
        </div>

        {err ? <p className="slip-error" data-testid="slip-error">{err}</p> : null}
      </div>
    </div>
  );
}

