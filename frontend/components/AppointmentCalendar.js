/* AppointmentCalendar — week/day booking grid.
 *
 * A thin rendering shell: every decision about which days, which times, whether
 * a cell is bookable, how many patients already occupy it and how many cards fit
 * comes from `lib/calendar/grid.js`, which `tests/calendar-grid.test.mjs`
 * covers. This file only turns that model into rows, cards and "+" buttons.
 *
 * Layout notes
 *  - CSS grid with a sticky time column, so it scrolls horizontally on a narrow
 *    receptionist screen instead of collapsing into unreadable columns.
 *  - A chip is a <button> and reads as a small card: patient name first, then
 *    `time · doctor`, then the status in words and colour, then the chamber.
 *    Opening an appointment is a real control, reachable by keyboard, never a
 *    click handler on a <div>.
 *  - A week cell is about three cards tall. Anything past that becomes a
 *    "+N more" control that opens the day view, so no appointment is ever
 *    silently clipped out of view.
 *  - When a search narrows the calendar, the chip marks the substring that
 *    matched (`lib/calendar/highlight.js`), so the card visibly answers the
 *    question it appeared for without hiding the rest of the name.
 */
import React from 'react';
import {
  bucketAppointments, cellState, chipLayout, gridTimes, dayLabel, moreLabel, todayIso,
  focusTime,
} from '../lib/calendar/grid';
import { highlightSegments } from '../lib/calendar/highlight';
import { statusLabel } from '../lib/status';

/** Status → colour. Reads the same tokens as StatusBadge, so the calendar and
 *  the tables never drift apart. The value is a CSS colour: `hsl(var(--x))`,
 *  because tokens.css stores bare HSL channels. */
const TONE = {
  BOOKED: 'hsl(var(--status-scheduled))',
  AWAITING_CONFIRMATION: 'hsl(var(--warning))',
  CONFIRMED: 'hsl(var(--status-confirmed))',
  CHECKED_IN: 'hsl(var(--status-checked-in))',
  IN_QUEUE: 'hsl(var(--status-waiting))',
  IN_CONSULTATION: 'hsl(var(--status-in-consultation))',
  COMPLETED: 'hsl(var(--status-completed))',
  CANCELLED: 'hsl(var(--status-cancelled))',
  NO_SHOW: 'hsl(var(--status-no-show))',
  RESCHEDULED: 'hsl(var(--status-rescheduled))',
};

/** Friday and Saturday — the weekend a Bangladeshi chamber actually closes on. */
const WEEKEND_DAYS = [5, 6];
const isWeekend = (iso) => WEEKEND_DAYS.includes(new Date(`${iso}T00:00:00`).getDay());


const S = {
  // 15-minute slots across a whole week are tall; the grid scrolls inside its own
  // box with the day header and the time gutter pinned, like any booking calendar.
  wrap: { overflow: 'auto', maxHeight: '68vh', background: 'hsl(var(--card))', borderRadius: 6,
    boxShadow: '0 1px 3px rgba(0,0,0,0.08)', overscrollBehavior: 'contain',
    scrollbarGutter: 'stable' },
  grid: { display: 'grid', minWidth: 88 },
  corner: { position: 'sticky', left: 0, top: 0, zIndex: 5,
    background: 'hsl(var(--primary))', color: 'hsl(var(--primary-foreground))',
    padding: '0.5rem 0.4rem', fontSize: '0.75rem', display: 'flex',
    alignItems: 'flex-end', justifyContent: 'center' },
  head: { position: 'sticky', top: 0, zIndex: 4, background: 'hsl(var(--primary))',
    color: 'hsl(var(--primary-foreground))',
    border: 'none', borderLeft: '1px solid hsl(var(--primary-hover))',
    padding: '0.4rem 0.3rem', font: 'inherit', cursor: 'pointer', textAlign: 'center',
    display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2, minWidth: 0 },
  headToday: { background: 'hsl(var(--info))', boxShadow: 'inset 0 -3px 0 hsl(var(--warning))' },
  headDay: { fontSize: '0.95rem', fontWeight: 700, lineHeight: 1.1 },
  headWd: { fontSize: '0.7rem', opacity: 0.9 },
  headCount: { fontSize: '0.65rem', background: 'hsl(var(--primary-foreground) / 0.22)',
    borderRadius: 8, padding: '0 0.35rem' },
  timeCell: { position: 'sticky', left: 0, zIndex: 2, background: 'hsl(var(--muted))',
    color: 'hsl(var(--muted-foreground))',
    fontSize: '0.72rem', padding: '0.35rem 0.3rem', textAlign: 'right',
    borderTop: '1px solid hsl(var(--border))', display: 'flex', alignItems: 'flex-start',
    justifyContent: 'flex-end', fontVariantNumeric: 'tabular-nums' },
  cell: { borderTop: '1px solid hsl(var(--border))', borderLeft: '1px solid hsl(var(--border))',
    padding: 3, minHeight: 54, display: 'flex', flexDirection: 'column', gap: 3,
    position: 'relative' },
  cellOpen: { background: 'hsl(var(--card))' },
  cellClosed: { background: 'hsl(var(--muted))' },
  // Weekends and today never rely on colour alone: the closed/past tags still
  // spell out why a cell is unusable.
  cellWeekend: { background: 'hsl(var(--secondary))' },
  cellToday: { background: 'hsl(var(--accent))' },
  cellHour: { borderTop: '2px solid hsl(var(--border))' },
  /* A chip is a small card, patient first: the name is what the receptionist
     scans for, the time and doctor explain which clinic it belongs to, the
     status is spelled out in words as well as colour, and the chamber line says
     where to send the patient.  Everything wraps to one line each, so a long
     Bangla name never pushes the status out of the cell. */
  card: { display: 'flex', flexDirection: 'column', gap: 1, width: '100%', textAlign: 'left',
    border: 'none', borderLeft: '3px solid', borderRadius: 4, padding: '0.22rem 0.35rem',
    font: 'inherit', fontSize: '0.72rem', color: 'hsl(var(--foreground))', cursor: 'pointer',
    lineHeight: 1.25, background: 'hsl(var(--secondary))', minWidth: 0, fontFamily: 'inherit' },
  cardTop: { display: 'flex', alignItems: 'center', gap: 4, minWidth: 0 },
  cardName: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
    flex: 1, fontWeight: 600 },
  cardToken: { flexShrink: 0, fontSize: '0.62rem',
    color: 'hsl(var(--muted-foreground))', background: 'hsl(var(--card))', borderRadius: 3,
    padding: '0 0.2rem' },
  /* Q1: the type badge.  Deliberately quiet (an outline, not a colour): it must
     be readable in a 3-card-tall cell without competing with the status colour,
     which is the card's primary signal. */
  cardType: { flexShrink: 0, fontSize: '0.56rem', fontWeight: 700, lineHeight: 1.3,
    color: 'hsl(var(--primary))', background: 'hsl(var(--card))', borderRadius: 3,
    border: '1px solid hsl(var(--primary) / 0.45)', padding: '0 0.18rem',
    whiteSpace: 'nowrap' },
  cardMeta: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
    fontSize: '0.65rem', color: 'hsl(var(--muted-foreground))' },
  cardStatus: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
    fontSize: '0.62rem', fontWeight: 700 },
  cardWhere: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
    fontSize: '0.62rem', color: 'hsl(var(--muted-foreground))' },
  dot: { width: 6, height: 6, borderRadius: '50%', flexShrink: 0 },
  /* "+N more" — a real control when the grid can open the day, a plain summary
     when it cannot.  Either way it states how many rows it stands for. */
  more: { width: '100%', border: '1px dashed hsl(var(--border))', borderRadius: 4,
    background: 'transparent', color: 'hsl(var(--primary))', fontSize: '0.62rem',
    lineHeight: 1.2, padding: '0.1rem 0.2rem', cursor: 'pointer', textAlign: 'center' },
  moreStatic: { width: '100%', border: 'none', background: 'transparent',
    color: 'hsl(var(--muted-foreground))', fontSize: '0.62rem', lineHeight: 1.2,
    padding: '0.1rem 0.2rem', textAlign: 'center' },
  dot: { width: 6, height: 6, borderRadius: '50%', flexShrink: 0 },
  add: { width: '100%', minHeight: 22, border: '1px dashed hsl(var(--border))', borderRadius: 4,
    background: 'hsl(var(--card))', color: 'hsl(var(--primary))', fontSize: '0.85rem', lineHeight: 1,
    cursor: 'pointer' },
  tag: { fontSize: '0.62rem', color: 'hsl(var(--muted-foreground))', textAlign: 'center' },
  capTag: { position: 'absolute', top: 2, right: 3, fontSize: '0.6rem',
    color: 'hsl(var(--muted-foreground))' },
};


/**
 * `text` with the part the search matched marked.
 *
 * The segments come from `lib/calendar/highlight.js` (substring match, never a
 * RegExp, never HTML), so a patient whose name contains `<` or `*` is rendered
 * as the text it is.  `<mark>` carries the semantic meaning; the stylesheet adds
 * the underline as a second, non-colour cue, and the chip's accessible name
 * stays the plain name so a screen reader hears it once.
 */
function Highlighted({ text, term }) {
  if (!term) return text;
  return (
    <>
      {highlightSegments(text, term).map((segment, i) => (segment.match
        ? <mark key={i} className="appt-cal-hit">{segment.text}</mark>
        : <React.Fragment key={i}>{segment.text}</React.Fragment>))}
    </>
  );
}

function Chip({ appt, color, patient, doctor, showDoctor, lang, onOpen, highlightTerm, labels = {} }) {
  const time = (appt.start_time || '').slice(0, 5);
  const cancelled = appt.status === 'CANCELLED' || appt.status === 'NO_SHOW';
  const status = statusLabel(appt.status, lang);
  const where = appt.location_label || '';
  /* Q1: ``appointment_type`` is persisted, so the card states it instead of
     guessing from a missing time.  An ordinary scheduled booking shows nothing —
     the badge exists to flag the two exceptions. */
  const typeBadge = appt.appointment_type === 'walk_in' ? labels.typeWalkIn
    : appt.appointment_type === 'unscheduled' ? labels.typeUnscheduled
      : '';
  // The tooltip keeps the machine status; the card states it in words, so the
  // chip reads correctly in Bangla and screenshot-diffs stay stable.
  const title = `${time} · ${patient}${appt.token_number ? ' · ' + appt.token_number : ''} · ${appt.status}`
    + (typeBadge ? ' · ' + typeBadge : '');
  return (
    <button type="button" className="appt-cal-chip"
      style={{ ...S.card, borderLeft: `3px solid ${color}`,
        background: cancelled ? 'hsl(var(--danger-soft))' : 'hsl(var(--secondary))',
        textDecoration: cancelled ? 'line-through' : 'none' }}
      title={title}
      aria-label={`${patient} · ${time}${showDoctor && doctor ? ' · ' + doctor : ''} · ${status}`
        + (typeBadge ? ' · ' + typeBadge : '')}
      onClick={() => onOpen && onOpen(appt)}>
      <span style={S.cardTop}>
        <span style={{ ...S.dot, background: color }} aria-hidden="true" />
        <span style={S.cardName}><Highlighted text={patient} term={highlightTerm} /></span>
        {typeBadge ? <span style={S.cardType}>{typeBadge}</span> : null}
        {appt.token_number
          ? <span style={S.cardToken}><Highlighted text={appt.token_number} term={highlightTerm} /></span>
          : null}
      </span>
      <span style={S.cardMeta}>{showDoctor && doctor ? time + ' · ' + doctor : time}</span>
      <span style={{ ...S.cardStatus, color }}>{status}</span>
      {where ? <span style={S.cardWhere} title={where}>{where}</span> : null}
    </button>
  );
}

/** "+N more" — counts the rows the cell could not show, names them on hover. */
function MoreChip({ names, label, onOpen }) {
  if (!onOpen) {
    return <span style={S.moreStatic} title={names}>{label}</span>;
  }
  return (
    <button type="button" className="appt-cal-more" style={S.more}
      title={names} aria-label={`${label} — ${names}`} onClick={onOpen}>
      {label}
    </button>
  );
}

export default function AppointmentCalendar({
  dates, appointments = [], schedules = [], today, lang = 'bn', labels = {},
  onSlotClick, onEventClick, onDayClick, patientName, doctorName, showDoctor = false,
  showCapacity = true, chipLimit = 3, highlightTerm = '', viewMode = 'grid',
}) {
  const todayDate = today || todayIso();
  const activeDate = dates[0] || todayDate;
  /* O-P3A6-23 — bucket each appointment under the published window it is charged
     to, so the cell that shows its card is the cell whose `booked` badge counts
     it (a 09:07 row belongs to the 09:00 window). */
  const byDate = React.useMemo(
    () => bucketAppointments(appointments, { schedules }), [appointments, schedules]);
  const times = React.useMemo(
    () => gridTimes({ schedules, dates, appointments }), [schedules, dates, appointments],
  );
  const resolvePatient = patientName || ((a) => (a.token_number ? ('#' + a.token_number) : (a.patient_id ? ('#' + String(a.patient_id).slice(0, 6)) : '—')));
  const resolveDoctor = doctorName || ((a) => a.doctor_id || '');

  /* Open on the clinic's day, not on whatever row happens to be earliest.
     `focusTime` decides *which* row (now → first published hour → 09:00 → first
     row); this effect only moves the scroll box, once per visible range, so it
     never fights a receptionist who has scrolled somewhere else. */
  const wrapRef = React.useRef(null);
  const positionKey = dates.join(',') + '|' + times.join(',');
  React.useEffect(() => {
    const box = wrapRef.current;
    if (!box || typeof box.querySelector !== 'function') return;
    const target = focusTime({
      times, dates, schedules, today: todayDate, now: new Date(),
    });
    if (!target) return;
    const row = box.querySelector(`[data-time="${target}"]`);
    if (!row || typeof row.getBoundingClientRect !== 'function') return;
    const offset = row.getBoundingClientRect().top
      - box.getBoundingClientRect().top + box.scrollTop;
    box.scrollTop = Math.max(offset - 2, 0);
    // Deliberately keyed on the range and the row set, not on every render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [positionKey]);

  // Perspective 2: Daily Timeline View
  if (viewMode === 'timeline') {
    const dayAppts = (appointments || [])
      .filter((a) => !a.appointment_date || a.appointment_date === activeDate)
      .sort((a, b) => String(a.start_time || '').localeCompare(String(b.start_time || '')));

    return (
      <div style={S.wrap} className="appt-cal-wrap p-4">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <strong style={{ fontSize: '1rem', color: 'hsl(var(--foreground))' }}>{dayLabel(activeDate, lang)} — {labels.timeline || (lang === 'bn' ? 'দৈনিক টাইমলাইন' : 'Daily Timeline')}</strong>
            <span className="badge badge-active">{dayAppts.length} {labels.grid || (lang === 'bn' ? 'অ্যাপয়েন্টমেন্ট' : 'Appointments')}</span>
          </div>
          {dayAppts.length === 0 ? (
            <div className="empty" style={{ padding: '2rem' }}>{labels.empty || (lang === 'bn' ? 'এই দিনে কোনো অ্যাপয়েন্টমেন্ট নেই' : 'No appointments on this date')}</div>
          ) : (
            dayAppts.map((appt) => {
              const time = (appt.start_time || '').slice(0, 5) || '—';
              const color = TONE[appt.status] || '#607d8b';
              const status = statusLabel(appt.status, lang);
              const isPaid = appt.is_paid || appt.payment_status === 'PAID';
              const isAdv = appt.payment_status === 'ADVANCE_PAID';
              const payText = isPaid ? (lang === 'bn' ? '৳ পরিশোধিত' : 'Tk Paid')
                : isAdv ? (lang === 'bn' ? '৳ অগ্রিম' : 'Tk Adv')
                : (lang === 'bn' ? '৳ বকেয়া' : 'Tk Unpaid');
              return (
                <div key={appt.id} className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', margin: 0, padding: '0.75rem 1rem', borderLeft: `4px solid ${color}` }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: '0.9rem', color: 'hsl(var(--muted-foreground))', minWidth: 60 }}>{time}</span>
                    <div>
                      <strong style={{ fontSize: '0.95rem', color: 'hsl(var(--foreground))' }}>{resolvePatient(appt)}</strong>
                      {showDoctor && <span className="muted" style={{ marginLeft: 8 }}>· {resolveDoctor(appt)}</span>}
                      {appt.location_label && <div className="muted" style={{ fontSize: '0.75rem' }}>{appt.location_label}</div>}
                    </div>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span className="badge" style={{ borderLeft: `2px solid ${color}` }}>{status}</span>
                    <span className="pay-badge" style={{ background: isPaid ? 'var(--pay-paid-bg, #ecfdf5)' : isAdv ? 'var(--pay-adv-bg, #f0fdfa)' : 'var(--pay-unpaid-bg, #fef2f2)', color: isPaid ? 'var(--pay-paid-text, #065f46)' : isAdv ? 'var(--pay-adv-text, #115e59)' : 'var(--pay-unpaid-text, #991b1b)', padding: '2px 6px', borderRadius: 4, fontSize: '0.75rem', fontWeight: 700 }}>{payText}</span>
                    <button type="button" className="btn btn-sm btn-outline" onClick={() => onEventClick && onEventClick(appt)}>{labels.viewBtn || (lang === 'bn' ? 'দেখুন' : 'View')}</button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    );
  }

  // Perspective 3: Serial / Token Queue Board View (40-80 High Volume)
  if (viewMode === 'serial') {
    const dayAppts = (appointments || [])
      .filter((a) => !a.appointment_date || a.appointment_date === activeDate)
      .sort((a, b) => {
        const numA = parseInt(a.token_number, 10) || 0;
        const numB = parseInt(b.token_number, 10) || 0;
        if (numA && numB) return numA - numB;
        return String(a.start_time || '').localeCompare(String(b.start_time || ''));
      });

    return (
      <div style={S.wrap} className="appt-cal-wrap p-4">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
          <strong style={{ fontSize: '1rem', color: 'hsl(var(--foreground))' }}>{dayLabel(activeDate, lang)} — {labels.serial || (lang === 'bn' ? 'সিরিয়াল কিউ বোর্ড' : 'Serial Queue Board')}</strong>
          <span className="badge badge-active">{dayAppts.length} {labels.grid || (lang === 'bn' ? 'সিরিয়াল টোকেন' : 'Tokens')}</span>
        </div>
        {dayAppts.length === 0 ? (
          <div className="empty" style={{ padding: '2rem' }}>{labels.empty || (lang === 'bn' ? 'এই দিনে কোনো সিরিয়াল নেই' : 'No serial appointments')}</div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: '0.75rem' }}>
            {dayAppts.map((appt, idx) => {
              const color = TONE[appt.status] || '#607d8b';
              const status = statusLabel(appt.status, lang);
              const time = (appt.start_time || '').slice(0, 5) || '—';
              const tokenNum = appt.token_number ? `#${appt.token_number}` : `#${idx + 1}`;
              const isPaid = appt.is_paid || appt.payment_status === 'PAID';
              const isAdv = appt.payment_status === 'ADVANCE_PAID';
              const payText = isPaid ? (lang === 'bn' ? '৳ পরিশোধিত' : 'Tk Paid')
                : isAdv ? (lang === 'bn' ? '৳ অগ্রিম' : 'Tk Adv')
                : (lang === 'bn' ? '৳ বকেয়া' : 'Tk Unpaid');
              return (
                <div key={appt.id} className="card" style={{ margin: 0, padding: '0.75rem', borderLeft: `4px solid ${color}`, display: 'flex', flexDirection: 'column', gap: '0.4rem', cursor: 'pointer' }} onClick={() => onEventClick && onEventClick(appt)}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '1.2rem', fontWeight: 900, fontFamily: 'var(--font-mono)', color: 'hsl(var(--primary))' }}>{tokenNum}</span>
                    <span style={{ fontSize: '0.75rem', color: 'hsl(var(--muted-foreground))' }}>{time}</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.2rem' }}>
                    <span className="badge" style={{ fontSize: '0.7rem' }}>{status}</span>
                    <span style={{ fontSize: '0.72rem', fontWeight: 700, color: isPaid ? '#15803d' : isAdv ? '#0e7490' : '#b91c1c' }}>{payText}</span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    );
  }

  // Perspective 4: Hybrid Operational View
  if (viewMode === 'hybrid') {
    const dayAppts = (appointments || [])
      .filter((a) => !a.appointment_date || a.appointment_date === activeDate)
      .sort((a, b) => String(a.start_time || '').localeCompare(String(b.start_time || '')));
    const activeAppt = dayAppts.find((a) => a.status === 'IN_CONSULTATION') || dayAppts[0];
    const nextAppt = dayAppts.find((a) => a.status === 'CALLED' || a.status === 'WAITING' || a.status === 'CHECKED_IN');

    return (
      <div style={S.wrap} className="appt-cal-wrap p-4">
        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(280px, 1fr) 2fr', gap: '1.5rem' }}>
          <div>
            <div className="card" style={{ background: 'hsl(var(--primary))', color: 'hsl(var(--primary-foreground))', padding: '1.2rem', marginBottom: '1rem' }}>
              <div style={{ fontSize: '0.8rem', textTransform: 'uppercase', opacity: 0.85, fontWeight: 700 }}>{lang === 'bn' ? 'বর্তমানে পরামর্শরত' : 'Now Serving'}</div>
              <div style={{ fontSize: '2.5rem', fontWeight: 900, fontFamily: 'var(--font-mono)', margin: '0.4rem 0' }}>{activeAppt ? (activeAppt.token_number ? `#${activeAppt.token_number}` : '#01') : '—'}</div>
              <div style={{ fontSize: '0.85rem', opacity: 0.9 }}>{activeAppt ? `${(activeAppt.start_time || '').slice(0, 5)} · ${statusLabel(activeAppt.status, lang)}` : (lang === 'bn' ? 'কোনো রোগী নেই' : 'No active consult')}</div>
            </div>

            <div className="card" style={{ padding: '1rem' }}>
              <div style={{ fontSize: '0.78rem', textTransform: 'uppercase', color: 'hsl(var(--muted-foreground))', fontWeight: 700 }}>{lang === 'bn' ? 'পরবর্তী রোগী' : 'Next in Line'}</div>
              <div style={{ fontSize: '1.6rem', fontWeight: 800, fontFamily: 'var(--font-mono)', color: 'hsl(var(--primary))', margin: '0.2rem 0' }}>{nextAppt ? (nextAppt.token_number ? `#${nextAppt.token_number}` : '#02') : '—'}</div>
              <div className="muted" style={{ fontSize: '0.8rem' }}>{nextAppt ? `${(nextAppt.start_time || '').slice(0, 5)} · ${statusLabel(nextAppt.status, lang)}` : '—'}</div>
            </div>
          </div>

          <div className="card" style={{ margin: 0, padding: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
              <strong style={{ fontSize: '0.95rem' }}>{dayLabel(activeDate, lang)} — {labels.hybrid || (lang === 'bn' ? 'লাইভ সেশন ক্রম' : 'Live Session Stream')}</strong>
              <span className="badge badge-active">{dayAppts.length} {labels.grid || 'Tokens'}</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '55vh', overflowY: 'auto' }}>
              {dayAppts.map((appt) => (
                <div key={appt.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0.75rem', background: 'hsl(var(--muted))', borderRadius: 4, cursor: 'pointer' }} onClick={() => onEventClick && onEventClick(appt)}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 800, color: 'hsl(var(--primary))' }}>#{appt.token_number || (appt.id || '').slice(0, 6)}</span>
                    <span className="muted" style={{ fontSize: '0.8rem' }}>{(appt.start_time || '').slice(0, 5)}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span className="badge" style={{ fontSize: '0.7rem' }}>{statusLabel(appt.status, lang)}</span>
                    <span style={{ fontSize: '0.72rem', fontWeight: 700, color: appt.is_paid || appt.payment_status === 'PAID' ? '#15803d' : '#b91c1c' }}>{appt.is_paid || appt.payment_status === 'PAID' ? (lang === 'bn' ? '৳ পরিশোধিত' : 'Tk Paid') : (lang === 'bn' ? '৳ বকেয়া' : 'Tk Unpaid')}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Perspective 1: Default Traditional Week/Day Grid View
  return (
    <div style={S.wrap} className="appt-cal-wrap" ref={wrapRef}>
      <div role="grid" aria-label={labels.grid || labels.title || 'calendar'}
        style={{ ...S.grid, gridTemplateColumns: `88px repeat(${dates.length}, minmax(150px, 1fr))` }}>
        <div style={S.corner}>{labels.time}</div>
        {dates.map((iso) => {
          const dayTotal = byDate[iso] ? Object.values(byDate[iso]).reduce((n, l) => n + l.length, 0) : 0;
          const label = dayLabel(iso, lang);
          const [weekday, day] = label.split(' ');
          return (
            <button type="button" key={iso} onClick={onDayClick ? () => onDayClick(iso) : undefined}
              style={{ ...S.head, ...(iso === todayDate ? S.headToday : {}) }}
              aria-current={iso === todayDate ? 'date' : undefined}
              title={`${label} · ${dayTotal}`}>
              <span style={S.headWd}>{weekday}</span>
              <span style={S.headDay}>{day}</span>
              {dayTotal > 0 && <span style={S.headCount}>{dayTotal}</span>}
            </button>
          );
        })}

        {times.map((time) => (
          <React.Fragment key={time}>
            <div data-time={time} style={S.timeCell}>{time}</div>
            {dates.map((iso) => {
              const state = cellState({ iso, time, schedules, byDate, today: todayDate });
              const caption = state.booked + '/' + state.capacity;
              const isToday = iso === todayDate;
              // Closed wins over the ambient tints: a shut day must look shut.
              const tone = state.closed
                ? S.cellClosed
                : isToday
                  ? S.cellToday
                  : isWeekend(iso)
                    ? S.cellWeekend
                    : S.cellOpen;
              return (
                <div key={iso + time} role="gridcell"
                  className={'appt-cal-cell' + (state.closed ? ' is-closed' : '')}
                  style={{ ...S.cell, ...(time.endsWith(':00') ? S.cellHour : null), ...tone }}
                  aria-label={`${dayLabel(iso, lang)} ${time} — ${caption}`}>
                  {showCapacity && state.capacity > 1 && state.booked > 0 && (
                    <span style={S.capTag}>{caption}</span>
                  )}
                  {(() => {
                    // In the week view a cell is ~3 cards tall, so the rest is
                    // summarised rather than clipped.  The day view has the whole
                    // column, so it shows every card.
                    const layout = chipLayout(state.items,
                      { max: dates.length > 1 ? chipLimit : Infinity });
                    const hidden = state.items.slice(layout.shown.length);
                    return (
                      <>
                        {layout.shown.map((appt) => (
                          <Chip key={appt.id} appt={appt} color={TONE[appt.status] || '#607d8b'}
                            patient={resolvePatient(appt)} doctor={resolveDoctor(appt)}
                            showDoctor={showDoctor} lang={lang} onOpen={onEventClick}
                            highlightTerm={highlightTerm} labels={labels} />
                        ))}
                        {layout.overflow && (
                          <MoreChip
                            label={moreLabel(labels.more, layout.hidden)}
                            names={hidden.map(resolvePatient).join(', ')}
                            onOpen={onDayClick ? () => onDayClick(iso) : undefined} />
                        )}
                      </>
                    );
                  })()}
                  {state.bookable && (
                    <button type="button" className="appt-cal-add" style={S.add}
                      aria-label={`${labels.bookAt || 'Book'} ${dayLabel(iso, lang)} ${time}`}
                      onClick={() => onSlotClick && onSlotClick(iso, time)}>+</button>
                  )}
                  {!state.bookable && state.full && state.items.length === 0 && (
                    <span style={S.tag}>{labels.full}</span>
                  )}
                  {state.closed && state.items.length === 0 && (
                    <span style={S.tag}>{labels.closed}</span>
                  )}
                  {state.past && !state.closed && state.items.length === 0 && (
                    <span style={S.tag}>{labels.past}</span>
                  )}
                </div>
              );
            })}
          </React.Fragment>
        ))}
      </div>
    </div>
  );
}

