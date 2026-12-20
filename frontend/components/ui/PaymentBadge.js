/* PaymentBadge — dedicated accessible monetary status pill with currency prefix.
 *
 * AMSDP Milestone 4: Strictly separates financial status from clinical appointment
 * lifecycle status (e.g., CONFIRMED vs PAID).
 */
import React from 'react';
import { tIn } from '../../lib/i18n';
import { useLocale } from '../../lib/use-locale';

const VARIANTS = {
  PAID: { bg: 'var(--pay-paid-bg, #ecfdf5)', text: 'var(--pay-paid-text, #065f46)', border: 'var(--pay-paid-border, #a7f3d0)', key: 'payPaid' },
  ADVANCE: { bg: 'var(--pay-adv-bg, #f0fdfa)', text: 'var(--pay-adv-text, #115e59)', border: 'var(--pay-adv-border, #99f6e4)', key: 'payAdv' },
  UNPAID: { bg: 'var(--pay-unpaid-bg, #fef2f2)', text: 'var(--pay-unpaid-text, #991b1b)', border: 'var(--pay-unpaid-border, #fecaca)', key: 'payUnpaid' },
  PARTIAL: { bg: 'var(--pay-due-bg, #fffbeb)', text: 'var(--pay-due-text, #92400e)', border: 'var(--pay-due-border, #fde68a)', key: 'payDue' },
  REFUNDED: { bg: '#f8fafc', text: '#475569', border: '#cbd5e1', key: 'payRefunded' },
};

function normalizePayment(status) {
  const s = String(status || '').toUpperCase().trim();
  if (s.includes('PAID') && !s.includes('UN') && !s.includes('ADV') && !s.includes('PART')) return 'PAID';
  if (s.includes('ADV')) return 'ADVANCE';
  if (s.includes('UN') || s.includes('DUE') || s === 'PENDING') return 'UNPAID';
  if (s.includes('PART')) return 'PARTIAL';
  if (s.includes('REFUND')) return 'REFUNDED';
  return 'UNPAID';
}

export default function PaymentBadge({ status = 'UNPAID', label, className = '' }) {
  const locale = useLocale();
  const norm = normalizePayment(status);
  const cfg = VARIANTS[norm] || VARIANTS.UNPAID;
  const currency = locale === 'bn' ? '৳' : 'Tk';
  const text = label || tIn(locale, cfg.key);

  return (
    <span
      className={`pay-badge inline-flex items-center gap-1 font-bold text-xs rounded border px-1.5 py-0.5 whitespace-nowrap ${className}`}
      style={{
        background: cfg.bg,
        color: cfg.text,
        borderColor: cfg.border,
        fontVariantNumeric: 'tabular-nums',
      }}
      title={`${currency} ${text}`}
    >
      <span aria-hidden="true" style={{ fontSize: '0.85em', opacity: 0.9 }}>{currency}</span>
      <span>{text}</span>
    </span>
  );
}
