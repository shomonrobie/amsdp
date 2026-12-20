export async function getServerSideProps(){return{props:{}}}
/* Appointments — calendar-first booking.
 *
 * The week/day grid is the primary surface: a receptionist clicks an empty slot
 * and books into it, or clicks a card to act on that appointment. The table is
 * kept as the "তালিকা" view, now paged, searchable and sortable *on the server*
 * (GET /api/v1/appointments/list) so one appointment can be found among
 * thousands — walk-in, cancel-with-reason and check-in keep their original API
 * calls, and no scheduling or lifecycle rule lives on this page.
 *
 * All calendar arithmetic lives in lib/calendar/grid.js and all list-query
 * arithmetic in lib/calendar/list.js (both unit-tested); this page only fetches,
 * holds state and renders.
 */
import React from 'react';
import { Search as SearchIcon } from 'lucide-react';
import AppShell from '../components/AppShell';
import AppointmentCalendar from '../components/AppointmentCalendar';
import { RequireLogin } from '../components/ui/Alert';
import Button from '../components/ui/Button';
import EmptyState from '../components/ui/EmptyState';
import PageHeader from '../components/ui/PageHeader';
import SearchInput from '../components/ui/SearchInput';
import StatusBadge from '../components/ui/StatusBadge';
import Toolbar, { Filter } from '../components/ui/Toolbar';
import { Select } from '../components/ui/Input';
import BranchSelect from '../components/shared/BranchSelect';
import Modal from '../components/ui/Modal';
import ConfirmDialog from '../components/ui/ConfirmDialog';
import SymptomPicker, { OnsetField } from '../components/SymptomPicker';
import { getUser, apiFetch } from '../lib/auth';
import { statusLabel } from '../lib/status';
import {
  rangeFor, shiftAnchor, formatRange, formatDayLong, todayIso, slotsForDate,
  slotKeyOf, ACTIVE_STATUSES,
} from '../lib/calendar/grid';
import {
  LIST_PAGE_SIZES, emptyQuery, isFiltered, clearFilters, setFilter, setPage, setLimit,
  toggleSort, ariaSort, buildFilterParams, buildListParams, parseEnvelope, pageWindow,
} from '../lib/calendar/list';
import {
  MATCHES_PATH, buildMatchParams, parseMatchIndex, matchSummary, nearestMatchDate,
  matchesBannerKey,
} from '../lib/calendar/matches';
/* F-18/F-19 — the booking dialog's two explanations: how full a slot is, said in
   words, and what a refusal means, said in the receptionist's language. */
import {
  seatsWord, refusalCode, REFUSAL_KEYS, bookingMode, typeLabelKey, typeBadgeKey,
  overrideProblem,
} from '../lib/calendar/booking';
import { t } from '../lib/i18n';
import { useLocale } from '../lib/use-locale';

/** Dynamic keys (server refusals, list views) share the `apt` namespace. */
function aptKey(k) {
  const s = String(k || '');
  return 'apt' + s.charAt(0).toUpperCase() + s.slice(1);
}



/** Bangla is the default locale and the AppShell toggle writes this key. */
function locale() {
  if (typeof window === 'undefined') return 'bn';
  return sessionStorage.getItem('locale') || 'bn';
}
/**
 * Fill a `{token}` template, emphasising the values it substitutes.
 *
 * The same convention `labels.more` uses (`'আরও {n}'`), so a translated sentence
 * keeps its number next to the words around it rather than at a fixed offset.
 * The substituted values get `<strong>` because they are the fact being
 * reported — how many matches, on how many dates.
 */
function withNumbers(template, values) {
  return String(template).split(/(\{\w+\})/).map((part, i) => {
    const token = /^\{\w+\}$/.test(part) ? part.slice(1, -1) : '';
    if (token && token in values) return <strong key={i}>{values[token]}</strong>;
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

/** Fill a `{token}` template as plain text — button labels and tooltips. */
function fill(template, values) {
  return String(template).replace(/\{(\w+)\}/g,
    (whole, key) => (key in values ? String(values[key]) : whole));
}

/**
 * F-19 — the server's refusal, said in the reader's language.
 *
 * The dialog used to append `String(e.message || e)`, which put an English
 * sentence from `backend/appointment/main.py` inside a Bangla screen and named
 * concepts (a "session window") the dialog never showed.  `refusalCode` maps the
 * refusal to a caption that carries a next step, and an unrecognised answer is
 * reported as unrecognised rather than pasted verbatim.
 */
function refusalText(err) {
  return t(aptKey(REFUSAL_KEYS[refusalCode(err)] || 'errUnknown'));
}

/* The lifecycle order the status filter offers. Labels and tones come from
   lib/status, so the filter, the badge and the calendar card cannot drift. */
const LIFECYCLE = ['BOOKED', 'AWAITING_CONFIRMATION', 'CONFIRMED', 'CHECKED_IN',
  'IN_QUEUE', 'IN_CONSULTATION', 'COMPLETED', 'CANCELLED', 'NO_SHOW', 'RESCHEDULED'];
const ACTIONS = { BOOKED:['CONFIRMED','CANCELLED'], CONFIRMED:['CHECKED_IN','CANCELLED'],
  CHECKED_IN:['IN_QUEUE'], IN_QUEUE:['IN_CONSULTATION','CANCELLED'],
  IN_CONSULTATION:['COMPLETED'] };
const CAN_BOOK = ['super_admin', 'org_admin', 'branch_admin', 'receptionist'];

/** Column-header styling, shared by the plain and the sortable headers.
 *  The colour of a header cell comes from `global.css` (`th`), which paints the
 *  app's existing table header; only the metrics are set here. */
const TH = 'whitespace-nowrap px-2 py-1.5 text-left text-[0.68rem] font-semibold '
  + 'uppercase tracking-wide';

/** A column that cannot be sorted (token, time, actions). */
function Th({ label }) {
  return <th scope='col' className={TH}>{label}</th>;
}

/**
 * A sortable column header.
 *
 * `aria-sort` lives on the <th> and the button carries the action, so a screen
 * reader announces both the current order and what pressing it will do. The ▲/▼
 * is decorative: the order is already stated by `aria-sort`. `border-0
 * bg-transparent p-0` is required: Tailwind's preflight is deliberately off in
 * this app (see `tailwind.config.js`), so a bare <button> would otherwise paint
 * the browser's own chrome inside the header cell.
 */
function SortTh({ column, label, query, onSort }) {
  const active = query.sort === column;
  return (
    <th scope='col' aria-sort={ariaSort(query, column)} className={TH}>
      <button type='button' onClick={() => onSort(column)}
        aria-label={label + ' — ' + t('aptSortBy')}
        className={'inline-flex items-center gap-1 border-0 bg-transparent p-0 uppercase '
          + 'tracking-wide hover:opacity-80 ' + (active ? 'font-bold' : '')}>
        {label}
        {active ? <span aria-hidden='true'>{query.order === 'asc' ? '▲' : '▼'}</span> : null}
      </button>
    </th>
  );
}

/** Patient type-ahead — the same search endpoint the patients page uses. */
function PatientSearch({ selected, onPick, onClear }) {
  const [query, setQuery] = React.useState('');
  const [rows, setRows] = React.useState([]);
  const [busy, setBusy] = React.useState(false);

  React.useEffect(() => {
    const text = query.trim();
    if (selected || text.length < 2) { setRows([]); return undefined; }
    let alive = true;
    setBusy(true);
    const timer = setTimeout(() => {
      apiFetch('/api/v1/patients?q=' + encodeURIComponent(text) + '&page=1&limit=20')
        .then((d) => { if (alive) { setRows((d && d.items) || []); setBusy(false); } })
        .catch(() => { if (alive) { setRows([]); setBusy(false); } });
    }, 250);
    return () => { alive = false; clearTimeout(timer); };
  }, [query, selected]);

  if (selected) {
    return (
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center',
        border:'1px solid #cfe0e9', background:'#eef4f8', borderRadius:4, padding:'0.45rem 0.6rem' }}>
        <span><strong>{selected.name}</strong>{selected.mobile ? ' · ' + selected.mobile : ''}</span>
        <button type='button' className='btn btn-sm btn-outline' onClick={onClear}>{t('aptChange')}</button>
      </div>
    );
  }
  return (
    <div>
      <input value={query} onChange={(e) => setQuery(e.target.value)}
        placeholder={t('aptSearchPatient')} aria-label={t('aptSearchPatient')} />
      {busy && <div className='loading' style={{ padding:'0.4rem' }}>…</div>}
      {rows.length > 0 && (
        <ul className='bns-list' style={{ position:'static', marginTop:4, maxHeight:180 }}>
          {rows.map((p) => (
            <li key={p.id}>
              <button type='button' className='bns-option'
                style={{ width:'100%', border:'none', background:'transparent', textAlign:'left' }}
                onClick={() => onPick(p)}>
                <span className='bns-name'>{p.name}</span>
                <span className='bns-alias'>{p.mobile}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
      {!busy && query.trim().length >= 2 && rows.length === 0 && (
        <div className='empty' style={{ padding:'0.4rem' }}>{t('aptNotFound')}</div>
      )}
    </div>
  );
}

/**
 * Slot buttons for the chosen doctor + date, with the live booked count.
 *
 * O-P3A6-23 — the count is keyed by the published **window** the booking is
 * charged to (`slotKeyOf`), not by the minute it was typed at. `_guard_slot` on
 * the server counts `start_time >= slot.start AND start_time < slot.end`, so a
 * 09:07 booking occupies the 09:00 seat. Keying it under `'09:07'` here made the
 * 09:00 button report itself free while the server refused the next booking — and
 * on a capacity-N slot it let the operator book the same window more times than
 * they believed it held. The badge and the guard must count the same rows.
 */
function slotsForBooking({ schedules, doctorId, date, dayRows }) {
  if (!date) return [];
  const doctorSchedules = (schedules || []).filter((s) => s.doctor_id === doctorId);
  const slots = slotsForDate(doctorSchedules, date);
  const counts = {};
  (dayRows || []).forEach((a) => {
    if (!ACTIVE_STATUSES.includes(a.status)) return;
    const key = slotKeyOf(a, slots);
    counts[key] = (counts[key] || 0) + 1;
  });
  return slots.map((slot) => {
    const booked = counts[slot.start] || 0;
    return { ...slot, booked, full: booked >= slot.capacity };
  });
}

export default function Appointments() {
  const user = getUser();
  /* O-P3A6-22 — a language switch has to reach this page's captions; `t()`
     alone does not re-render anything. */
  useLocale();
  const sessionUser = getUser();
  const defaultViewForRole = () => {
    const role = String((sessionUser && sessionUser.role) || '');
    if (['receptionist', 'doctor_assistant', 'floor_assistant'].includes(role)) return 'serial';
    if (role === 'doctor') return 'hybrid';
    return 'week';
  };
  const [view, setView] = React.useState(defaultViewForRole);
  const [anchor, setAnchor] = React.useState(() => todayIso());
  const [doctorId, setDoctorId] = React.useState('');
  const [appointments, setAppointments] = React.useState([]);
  const [schedules, setSchedules] = React.useState([]);
  const [doctors, setDoctors] = React.useState([]);
  const [names, setNames] = React.useState({});
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [detail, setDetail] = React.useState(null);
  const [cancelTarget, setCancelTarget] = React.useState(null);
  const [book, setBook] = React.useState(null);
  const [dayRows, setDayRows] = React.useState([]);
  const [bookError, setBookError] = React.useState('');
  const [saving, setSaving] = React.useState(false);
  const [walk, setWalk] = React.useState(null);
  /* AMSDP-SYMPTOM-01 — the bilingual catalogue, fetched once for the session
     and searched in memory (see components/SymptomPicker.js).  An empty
     payload is a legitimate state: the form then offers free text only. */
  const [catalogue, setCatalogue] = React.useState(
    { items: [], onset_options: [], max_symptoms: 20 });
  /* AMSDP-APPT-LIST-UX — the list view's query, its answer and its own busy
     state.  `query` is the single source of the search, the filters, the sort
     and the page; `list.items === null` means "not fetched yet". */
  const [query, setQuery] = React.useState(emptyQuery);
  const [searchText, setSearchText] = React.useState('');
  const [list, setList] = React.useState(
    { items: null, total: 0, page: 1, limit: LIST_PAGE_SIZES[0], pages: 0 });
  const [listBusy, setListBusy] = React.useState(false);
  const [listError, setListError] = React.useState('');
  /* Bumped after every booking/status change so the list refetches without the
     page having to know which of its two data sources changed. */
  const [listTick, setListTick] = React.useState(0);
  /* AMSDP-CALENDAR-FILTER-01 (D-2) — where the current search matched *outside*
     the dates on screen.  Counts only, `null` while nothing narrows the
     calendar; a failed request leaves it `null` rather than inventing a number. */
  const [matches, setMatches] = React.useState(null);
  const [matchesBusy, setMatchesBusy] = React.useState(false);
  const [branches, setBranches] = React.useState([]);

  const today = todayIso();
  const gridView = view === 'list' ? 'week' : view;
  const range = React.useMemo(() => rangeFor(gridView, anchor), [gridView, anchor]);
  const canBook = CAN_BOOK.includes(user.role);

  /* One request per visible range *and* per filter change: the grid reads
     exactly what the list reads.  `buildFilterParams` is the same builder the
     paged list uses, so the search box, the status filter, the doctor filter and
     the branch picker cannot apply to one view and not the other
     (AMSDP-CALENDAR-FILTER-01, F-1/F-2). */
  const gridParams = React.useMemo(
    () => new URLSearchParams(
      buildFilterParams(query, { from: range.from, to: range.to })).toString(),
    [query, range.from, range.to],
  );
  const load = React.useCallback(async () => {
    setLoading(true); setError('');
    try {
      const data = await apiFetch('/api/v1/appointments?' + gridParams);
      setAppointments(Array.isArray(data) ? data : []);
    } catch (e) {
      setError(t('aptLoadErr') + ': ' + String(e.message || e));
    } finally {
      setLoading(false);
    }
  }, [gridParams]);

  React.useEffect(() => { if (user.id) load(); }, [load, user.id]);

  /* Refresh both data sources together: a booking or a status change must be
     visible in the grid *and* in the paged list. */
  const refresh = React.useCallback(async () => {
    await load();
    setListTick((n) => n + 1);
  }, [load]);

  /* The branches this token may switch to (`/me/branches` is already scoped to
     it, so the picker can never offer an out-of-scope id).  One branch means no
     choice to offer — the control stays away rather than showing one option. */
  React.useEffect(() => {
    if (!user.id) return undefined;
    let alive = true;
    apiFetch('/api/v1/me/branches')
      .then((d) => {
        if (!alive) return;
        const items = Array.isArray(d) ? d : (d && d.items) || [];
        setBranches(items.filter((b) => b && b.id));
      })
      .catch(() => { if (alive) setBranches([]); });
    return () => { alive = false; };
  }, [user.id]);

  /* Typing is debounced before it becomes a request; the input itself stays
     synchronous, so the caret never jumps while the receptionist types. */
  React.useEffect(() => {
    const timer = setTimeout(() => {
      setQuery((q) => (q.q === searchText ? q : setFilter(q, 'q', searchText)));
    }, 300);
    return () => clearTimeout(timer);
  }, [searchText]);

  /* One request per query change, and only while the list is on screen.  The
     request is rebuilt from `lib/calendar/list.js`, so the server does the
     search, the filtering, the sorting and the paging. */
  const listParams = React.useMemo(
    () => new URLSearchParams(buildListParams(query, { from: range.from, to: range.to })).toString(),
    [query, range.from, range.to],
  );
  React.useEffect(() => {
    if (!user.id || view !== 'list') return undefined;
    let alive = true;
    const params = new URLSearchParams(listParams);
    const limit = Number(params.get('limit')) || LIST_PAGE_SIZES[0];
    setListBusy(true); setListError('');
    apiFetch('/api/v1/appointments/list?' + listParams)
      .then((d) => { if (alive) { setList(parseEnvelope(d)); setListBusy(false); } })
      .catch((e) => {
        if (!alive) return;
        setListError(t('aptLoadErr') + ': ' + String(e.message || e));
        setList({ items: [], total: 0, page: 1, limit, pages: 0 });
        setListBusy(false);
      });
    return () => { alive = false; };
  }, [user.id, view, listParams, listTick]);

  /* D-2 — a search reaches every date the token may read, so the Week/Day grid
     has to say where the matches it cannot show are.  The index is asked for
     counts only, with the same filters as the grid but *without* the date
     window; the banner then states a number and offers the nearest other date.
     Only the index's own vocabulary counts as "a search" here: a date bound on
     its own is not a query whose other dates mean anything, so it never starts
     one. */
  const searchActive = isFiltered(query);
  const matchFilters = React.useMemo(() => buildMatchParams(query), [query]);
  const matchIndexWanted = Object.keys(matchFilters).length > 0;
  const matchesParams = React.useMemo(() => {
    if (view === 'list' || !matchIndexWanted) return '';
    return new URLSearchParams({ ...matchFilters, near: anchor }).toString();
  }, [view, matchIndexWanted, matchFilters, anchor]);
  React.useEffect(() => {
    if (!user.id || !matchesParams) {
      setMatches(null); setMatchesBusy(false); return undefined;
    }
    let alive = true;
    setMatchesBusy(true);
    apiFetch(MATCHES_PATH + '?' + matchesParams)
      .then((d) => { if (alive) { setMatches(parseMatchIndex(d)); setMatchesBusy(false); } })
      .catch(() => { if (alive) { setMatches(null); setMatchesBusy(false); } });
    return () => { alive = false; };
  }, [user.id, matchesParams, listTick]);
  const matchesSummary = React.useMemo(
    () => (matches ? matchSummary(matches, { from: range.from, to: range.to }) : null),
    [matches, range.from, range.to],
  );
  const nearestOther = matchesSummary ? nearestMatchDate(matchesSummary, anchor) : '';

  /* O-P3A6-22 — the branch this screen is *showing*.
   *
   * The page's own branch filter is the control in front of the operator, so it
   * wins.  Otherwise a branch-scoped token names its own branch, and everything
   * below has to respect it: that is the live finding "doctors who are not
   * assigned to this branch are listed".  `getActiveBranch()` is deliberately not
   * used here — it falls back to the shell's selected branch, which would turn a
   * deliberate "all branches" choice into a one-branch view without saying so.
   * Empty therefore means organisation-wide, and it says so honestly.
   */
  const branchContext = String((query && query.branch_id) || (user && user.branch_id) || '');

  /* Schedules are read once for the token's reach, then scoped here.  A doctor
     who also works another branch must not publish *that* branch's hours into
     this grid — the cross-branch merge that put a slot on screen in a branch
     where nobody works at that hour, and then booked it somewhere else. */
  const branchSchedules = React.useMemo(
    () => (branchContext
      ? (schedules || []).filter((s) => s && s.branch_id === branchContext)
      : (schedules || [])),
    [schedules, branchContext],
  );

  /* The bookable doctors: the branch's own directory, as the server returns it.
     The old code fell back to *every* doctor whenever the scoped list came back
     empty, which is precisely the defect — an empty answer now stays empty, and
     the dialog asks for a doctor instead of quietly offering another branch's. */
  React.useEffect(() => {
    if (!user.id) return undefined;
    let alive = true;
    const url = '/api/v1/doctors'
      + (branchContext ? '?branch_id=' + encodeURIComponent(branchContext) : '');
    apiFetch(url)
      .then((d) => { if (alive) setDoctors((d && d.items) || []); })
      .catch(() => { if (alive) setDoctors([]); });
    return () => { alive = false; };
  }, [user.id, branchContext]);

  React.useEffect(() => {
    if (!user.id) return undefined;
    let alive = true;
    apiFetch('/api/v1/schedules')
      .then((d) => { if (alive) setSchedules(Array.isArray(d) ? d : []); })
      .catch(() => { if (alive) setSchedules([]); });
    return () => { alive = false; };
  }, [user.id]);

  /* The symptom catalogue: one request, no request per keystroke.  A failure
     is not fatal — booking, and free-text symptom recording, still work. */
  React.useEffect(() => {
    if (!user.id) return undefined;
    let alive = true;
    apiFetch('/api/v1/symptoms')
      .then((d) => {
        if (!alive || !d) return;
        setCatalogue({
          items: Array.isArray(d.items) ? d.items : [],
          onset_options: Array.isArray(d.onset_options) ? d.onset_options : [],
          max_symptoms: Number.isInteger(d.max_symptoms) ? d.max_symptoms : 20,
        });
      })
      .catch(() => { if (alive) setCatalogue({ items: [], onset_options: [], max_symptoms: 20 }); });
    return () => { alive = false; };
  }, [user.id]);

  /* Chip names: only the rows whose patient name did not come with the
     appointment need a lookup — normally none of them. */
  React.useEffect(() => {
    if (!user.id) return undefined;
    const missing = [...new Set(appointments
      .filter((a) => a && a.patient_id && !a.patient_name && !names[a.patient_id])
      .map((a) => a.patient_id))];
    if (!missing.length) return undefined;
    let alive = true;
    Promise.all(missing.map(async (id) => {
      try {
        const p = await apiFetch('/api/v1/patients/' + encodeURIComponent(id));
        return [id, (p && p.name) || '#' + id.slice(0, 6)];
      } catch (e) {
        return [id, '#' + id.slice(0, 6)];
      }
    })).then((pairs) => {
      if (!alive) return;
      setNames((prev) => {
        const next = { ...prev };
        pairs.forEach(([id, name]) => { next[id] = name; });
        return next;
      });
    });
    return () => { alive = false; };
  }, [appointments, names, user.id]);

  /* The slot picker needs the chosen day's bookings even outside the range. */
  const bookDate = book && book.date;
  const bookDoctor = book && book.doctorId;
  React.useEffect(() => {
    if (!bookDate) return undefined;
    let alive = true;
    const params = new URLSearchParams({ date: bookDate });
    if (bookDoctor) params.set('doctor_id', bookDoctor);
    apiFetch('/api/v1/appointments?' + params.toString())
      .then((d) => { if (alive) setDayRows(Array.isArray(d) ? d : []); })
      .catch(() => { if (alive) setDayRows([]); });
    return () => { alive = false; };
  }, [bookDate, bookDoctor]);

  const openBooking = (opts = {}) => {
    setBookError(''); setDayRows([]);
    const date = opts.date || (view === 'day' ? anchor : today);
    const time = opts.time || '';
    const chosen = opts.doctorId || preferredDoctor(date, time);
    /* Which branch published the cell that was clicked (O-P3A6-22).  The
       organisation-wide grid merges branches, so in it the branch has to come
       from the slot rather than from the caller's session — otherwise clicking
       16:00 could book a branch that never published 16:00. */
    const published = (time && chosen)
      ? slotsForDate(branchSchedules.filter((s) => s.doctor_id === chosen), date)
        .find((s) => s.start === time)
      : null;
    setBook({
      date,
      time,
      doctorId: chosen,
      branchId: opts.branchId || (published && published.branch_id) || '',
      patient: null,
      notes: '',
      // AMSDP-SYMPTOM-01 — the two optional questions start empty, always.  No
      // symptom is pre-selected, and the booking is complete without them.
      symptoms: { ids: [], texts: [] },
      onset: '',
      onsetNote: '',
      // AMSDP-APPT-OWNER-DECISIONS-01 (Q1) — the override reason, empty until
      // the dialog decides the requested time falls outside published sessions.
      overrideReason: '',
    });
  };

  const saveBooking = async () => {
    if (!book) return;
    if (!book.patient) { setBookError(t('aptNeedPatient')); return; }
    if (!book.doctorId) { setBookError(t('aptNeedDoctor')); return; }
    if (!book.date) { setBookError(t('aptNeedDate')); return; }
    /* Q1: with no published slot the booking is an explicit outside-hours
       acceptance, so it carries the type and a reason.  A typed time is still
       recorded (it places the card on the day), but it is no longer presented or
       sent as a confirmed slot. */
    const mode = bookingMode(slotChoices).mode;
    const unscheduled = mode === 'unscheduled';
    if (unscheduled) {
      const problem = overrideProblem({ reason: book.overrideReason });
      if (problem) { setBookError(t(aptKey(problem))); return; }
    }
    const time = (book.time || '').slice(0, 5);
    if (!time && !unscheduled) { setBookError(t('aptNeedTime')); return; }
    setSaving(true); setBookError('');
    try {
      const created = await apiFetch('/api/v1/appointments', {
        method: 'POST',
        body: JSON.stringify({
          patient_id: book.patient.id,
          doctor_id: book.doctorId,
          /* O-P3A6-22 — the branch the operator was looking at.  The server
             enforces it (strict resolution) instead of picking a branch from the
             caller's session, so the slot on screen and the branch written into
             the record cannot disagree.  Empty falls back to the token's branch. */
          branch_id: book.branchId || branchContext || '',
          appointment_date: book.date,
          start_time: time || null,
          appointment_type: unscheduled ? 'unscheduled' : 'scheduled',
          override_reason: unscheduled ? String(book.overrideReason).trim() : '',
          notes: book.notes || '',
          booking_source: 'reception',
          // Empty lists are the normal case, not a special one.
          symptom_ids: (book.symptoms && book.symptoms.ids) || [],
          symptom_texts: (book.symptoms && book.symptoms.texts) || [],
          symptom_onset: book.onset || null,
          symptom_onset_note: book.onsetNote || '',
        }),
      });
      const token = created && created.token_number;
      setNotice(t('aptBookedOk') + (token ? ' — ' + t('aptTk') + ': ' + token : ''));
      setBook(null);
      await refresh();
    } catch (e) {
      setBookError(t('aptBookErr') + ': ' + refusalText(e));
    } finally {
      setSaving(false);
    }
  };

  const changeStatus = async (appt, status, reason = '') => {
    try {
      await apiFetch('/api/v1/appointments/' + appt.id + '/status',
        { method: 'PATCH', body: JSON.stringify({ status, reason }) });
      setDetail(null);
      await refresh();
    } catch (e) {
      setError(t('aptActionErr') + ': ' + refusalText(e));
    }
  };

  const checkIn = async (appt) => {
    try {
      await apiFetch('/api/v1/appointments/' + appt.id + '/check-in',
        { method: 'POST', body: JSON.stringify({ status: 'CHECKED_IN', reason: '' }) });
      setDetail(null);
      await refresh();
    } catch (e) {
      setError(t('aptActionErr') + ': ' + refusalText(e));
    }
  };

  const registerWalkIn = async () => {
    if (!walk) return;
    if (!walk.patient) { setBookError(t('aptNeedPatient')); return; }
    if (!walk.doctorId) { setBookError(t('aptNeedDoctor')); return; }
    setSaving(true); setBookError('');
    try {
      await apiFetch('/api/v1/appointments/walk-in', {
        method: 'POST',
        body: JSON.stringify({
          patient_id: walk.patient.id,
          doctor_id: walk.doctorId,
          notes: walk.notes || '',
          /* Q1: the server decides whether this arrival is inside a published
             session.  A reason is required when it is not, and is recorded with
             the appointment; it is simply ignored when a session covers it. */
          reason: (walk.reason || '').trim(),
          symptom_ids: (walk.symptoms && walk.symptoms.ids) || [],
          symptom_texts: (walk.symptoms && walk.symptoms.texts) || [],
          symptom_onset: walk.onset || null,
          symptom_onset_note: walk.onsetNote || '',
        }),
      });
      setWalk(null); setNotice(t('aptWalkOk'));
      await refresh();
    } catch (e) {
      setBookError(t('aptBookErr') + ': ' + refusalText(e));
    } finally {
      setSaving(false);
    }
  };

  const doctorName = (id) => (doctors.find((d) => d.id === id) || {}).name
    || '#' + String(id || '').slice(0, 6);

  /**
   * Which doctor a click on an empty cell should book into.
   *
   * With a doctor filter the answer is that doctor. In the combined "all
   * doctors" timetable the cell is the union of every doctor's hours, so pick a
   * doctor who still has capacity in that slot; failing that, one who publishes
   * the slot at all, so the booking dialog can show it as full rather than
   * silently offering a time nobody works.
   */
  function preferredDoctor(date, time) {
    if (doctorId) return doctorId;
    const ids = [...new Set(branchSchedules.map((s) => s.doctor_id).filter(Boolean))];
    if (!date || !time || !ids.length) return ids[0] || (doctors[0] && doctors[0].id) || '';
    /* O-P3A6-23 — each doctor's bookings are charged to the window that doctor
       publishes, so the "who still has room at 09:00" answer counts a 09:07 row
       against the 09:00 window exactly as `_guard_slot` will. */
    const slotCache = {};
    const slotsOf = (id) => {
      if (!slotCache[id]) {
        slotCache[id] = slotsForDate(
          branchSchedules.filter((s) => s.doctor_id === id), date);
      }
      return slotCache[id];
    };
    const counts = {};
    appointments.forEach((a) => {
      if (!ACTIVE_STATUSES.includes(a.status)) return;
      if (a.appointment_date !== date) return;
      if (slotKeyOf(a, slotsOf(a.doctor_id)) !== time) return;
      counts[a.doctor_id] = (counts[a.doctor_id] || 0) + 1;
    });
    const slotOfDoctor = (id) => slotsOf(id).find((s) => s.start === time);
    const withRoom = ids.find((id) => {
      const slot = slotOfDoctor(id);
      return slot && (counts[id] || 0) < slot.capacity;
    });
    return withRoom || ids.find((id) => Boolean(slotOfDoctor(id))) || ids[0];
  }

  /* The grid rows carry the patient's name now (the read joins it), so the
     calendar no longer issues one patient request per name on screen.  The
     lookup map stays as the fallback for a row whose patient record is gone,
     which must still read as something rather than a blank card. */
  const patientName = (a) => a.patient_name || names[a.patient_id]
    || '#' + String(a.patient_id || '').slice(0, 6);

  /* AMSDP-SYMPTOM-01 — labels and rendering helpers for the two optional
     questions.  The catalogue supplies its own bilingual wording for the
     symptoms and onset options; these are only the surrounding captions, which
     follow the page's existing `T()` convention. */
  const symptomLabels = {
    title: t('aptSy'), optional: t('aptSyOptional'), prompt: t('aptSyPrompt'),
    placeholder: t('aptSyPlaceholder'), selected: t('aptSySelected'), none: t('aptSyNone'),
    remove: t('aptSyRemove'), freeText: t('aptSyFreeText'), addFree: t('aptSyAddFree'),
    alreadySelected: t('aptSyAlready'), full: t('aptSyFull'), hint: t('aptSyHint'),
    listLabel: t('aptSyList'), onsetTitle: t('aptOnsetPrompt'),
    onsetNotAsked: t('aptOnsetNotAsked'), onsetNote: t('aptOnsetNote'),
    onsetNotePlaceholder: t('aptOnsetNotePlaceholder'),
  };

  /**
   * The selected doctor's speciality codes — the *only* booking context the
   * symptom search sees.  It reorders equally good text matches and nothing
   * else: no symptom is added, hidden or suggested because of it, and neither
   * the patient's age nor sex is passed at all.
   */
  const specialtyCodesFor = (selectedDoctorId) => {
    const doc = doctors.find((d) => d.id === selectedDoctorId);
    if (!doc) return [];
    const codes = (doc.specialties || []).map((s) => s.code).filter(Boolean);
    if (!codes.length && doc.speciality) {
      codes.push(String(doc.speciality).toLowerCase().replace(/[^a-z]+/g, ' ').trim());
    }
    return codes;
  };

  const symptomLine = (a) => {
    const list = (a && a.symptoms) || [];
    if (!list.length) return '-';
    return list.map((s) => (s.kind === 'catalogue'
      ? (locale() === 'en' ? (s.name_en || s.name_bn) : (s.name_bn || s.name_en))
      : s.text + ' (' + t('aptSyFreeText') + ')')).join(', ');
  };

  const onsetLine = (a) => {
    if (!a || !a.symptom_onset) return '-';
    const option = (catalogue.onset_options || [])
      .find((o) => o.code === a.symptom_onset);
    const label = option
      ? (locale() === 'en' ? option.name_en : option.name_bn)
      : a.symptom_onset;
    return a.symptom_onset_note ? label + ' — ' + a.symptom_onset_note : label;
  };

  const scopedSchedules = doctorId
    ? branchSchedules.filter((s) => s.doctor_id === doctorId) : branchSchedules;
  const slotChoices = book
    ? slotsForBooking({ schedules: branchSchedules, doctorId: book.doctorId,
                        date: book.date, dayRows })
    : [];
  /* One vocabulary for every status on this page: the badge, the filter options
     and the action buttons all read lib/status. */
  const actionLabel = (act) => (act === 'CANCELLED' ? t('aptCc')
    : act === 'CHECKED_IN' ? t('aptCi') : statusLabel(act, locale()));

  /* --- the list view's derived handles ------------------------------------ */
  /** The list payload already carries the patient's name; no lookup needed. */
  const listPatientName = (a) => a.patient_name || patientName(a);
  /** The doctor filter drives the grid *and* the list; keep them one state. */
  const setDoctor = (value) => {
    setDoctorId(value);
    setQuery((q) => setFilter(q, 'doctor_id', value));
  };
  const sortBy = (key) => setQuery((q) => toggleSort(q, key));
  const resetFilters = () => {
    setDoctorId('');
    setSearchText('');
    setQuery((q) => clearFilters(q));
  };
  const pageItems = list.items || [];
  const pageWin = pageWindow(list.page, list.pages);
  const firstRow = list.total ? (list.page - 1) * list.limit + 1 : 0;
  const lastRow = list.total ? Math.min(list.total, firstRow + pageItems.length - 1) : 0;

  if (!user.id) return null;

  return (
    <RequireLogin>
      <AppShell active='/appointments' breadcrumbs={[{ label: t('aptT') }]}>
        <div>
          <PageHeader
            title={t('aptT')}
            subtitle={t('aptSubtitle')}
            meta={<>
              <span>{t('aptView')}: <strong>{t(aptKey(view))}</strong></span>
              <span>{gridView === 'day'
                ? formatDayLong(anchor, locale())
                : formatRange(range.from, range.to, locale())}</span>
              {/* Each view reports its own data: the grid's count describes the
                  cards on screen, the list states its own total next to the
                  pager.  Printing both at once invites comparing two numbers
                  that are scoped differently (see report §11, open item).
                  When a filter is on, the label says so — "this week" alone
                  would describe a total the grid is no longer showing. */}
              {view !== 'list' && (
                <span>{(gridView === 'day'
                  ? (searchActive ? t('aptDayMatches') : t('aptDayTotal'))
                  : (searchActive ? t('aptWeekMatches') : t('aptWeekTotal')))}{' '}
                  {appointments.length}</span>
              )}
            </>}
            actions={<>
              <Button variant='outline' size='sm' aria-label={t('aptPrev')}
                onClick={() => setAnchor(shiftAnchor(gridView, anchor, -1))}>‹</Button>
              <Button variant='outline' size='sm'
                onClick={() => setAnchor(today)}>{t('aptToday')}</Button>
              <Button variant='outline' size='sm' aria-label={t('aptNext')}
                onClick={() => setAnchor(shiftAnchor(gridView, anchor, 1))}>›</Button>
              <div role='group' aria-label={t('aptView')} className='flex flex-wrap gap-1'>
                {['week', 'day', 'timeline', 'serial', 'hybrid', 'list'].map((v) => (
                  <Button key={v} size='sm' aria-pressed={view === v}
                    variant={view === v ? 'primary' : 'outline'}
                    onClick={() => setView(v)}>{t(aptKey(v))}</Button>
                ))}
              </div>
              {canBook && <Button size='sm' onClick={() => openBooking()}>{t('aptBk')}</Button>}
              {canBook && (
                <Button size='sm' variant='outline'
                  onClick={() => {
                    setBookError('');
                    setWalk({ patient: null, doctorId: doctorId || (doctors[0] && doctors[0].id) || '', notes: '',
                      /* Q1: empty until the arrival turns out to be outside every
                         published session — then the server requires it. */
                      reason: '',
                      symptoms: { ids: [], texts: [] }, onset: '', onsetNote: '' });
                  }}>{t('aptWi')}</Button>
              )}
            </>}
          />

          <Toolbar label={t('aptFilters')} end={<>
            {isFiltered(query) && (
              <Button size='sm' variant='ghost' onClick={resetFilters}>{t('aptClearFilters')}</Button>
            )}
            {view === 'list' && (
              <Filter label={t('aptPageSize')} htmlFor='appt-page-size' className='w-24'>
                <Select id='appt-page-size' value={query.limit}
                  onChange={(e) => setQuery((q) => setLimit(q, Number(e.target.value)))}>
                  {LIST_PAGE_SIZES.map((n) => <option key={n} value={n}>{n}</option>)}
                </Select>
              </Filter>
            )}
          </>}>
            <SearchInput id='appt-search' value={searchText} onChange={setSearchText}
              placeholder={t('aptSearchAppt')} label={t('aptSearchAppt')}
              className='w-full sm:w-72' />
            <Filter label={t('aptD')} htmlFor='appt-doctor' className='w-44'>
              <Select id='appt-doctor' value={doctorId}
                onChange={(e) => setDoctor(e.target.value)}>
                <option value=''>{t('aptAllDoctors')}</option>
                {doctors.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </Select>
            </Filter>
            <Filter label={t('aptSt')} htmlFor='appt-status' className='w-44'>
              <Select id='appt-status' value={query.status}
                onChange={(e) => setQuery((q) => setFilter(q, 'status', e.target.value))}>
                <option value=''>{t('aptAllStatus')}</option>
                {LIFECYCLE.map((s) => (
                  <option key={s} value={s}>{statusLabel(s, locale())}</option>
                ))}
              </Select>
            </Filter>
            {branches.length > 1 && (
              <Filter label={t('aptBranch')} htmlFor='appt-branch' className='w-44'>
                <BranchSelect id='appt-branch' branches={branches} value={query.branch_id}
                  onChange={(v) => setQuery((q) => setFilter(q, 'branch_id', v))}
                  allowAll allLabel={t('aptAllBranches')} label={t('aptBranch')} />
              </Filter>
            )}
          </Toolbar>

          {/* D-2 — the search reached past the dates on screen.  The calendar
              says how many and where, and offers one click to the nearest other
              date; the List view is offered too, because "show me all of them"
              is a legitimate next move.  Counts only: no name ever appears here
              that the calendar has not been authorised to fetch. */}
          {view !== 'list' && matchesSummary && matchesSummary.outOfRange > 0 && (
            <div className='appt-matches' role='status' aria-live='polite'>
              <span>{withNumbers(t(aptKey(matchesBannerKey(matchesSummary))),
                { n: matchesSummary.outOfRange, d: matchesSummary.otherDateCount })}</span>
              {matchesSummary.truncated && <span>{t('aptOtherDatesTruncated')}</span>}
              {nearestOther && (
                <Button size='sm' variant='outline'
                  onClick={() => setAnchor(nearestOther)}>
                  {t('aptGotoNearest')} — {formatDayLong(nearestOther, locale())}
                </Button>
              )}
              <Button size='sm' variant='ghost' onClick={() => setView('list')}>
                {t('aptSeeAllMatches')}
              </Button>
            </div>
          )}
          {view !== 'list' && matchesBusy && (
            <div className='sr-only' role='status' aria-live='polite'>{t('aptSearchingOtherDates')}</div>
          )}

          {notice && <div className='success'>{notice}</div>}
          {error && <div className='error'>{error}</div>}

          {view === 'list' ? (
            <div>
              {listError && <div className='error' role='alert'>{listError}</div>}
              {list.items === null && listBusy ? (
                <div className='loading'>{t('aptLoading')}</div>
              ) : listError && pageItems.length === 0 ? null : list.total === 0 ? (
                <EmptyState icon={SearchIcon} title={t('aptNoResults')} hint={t('aptNoResultsHint')}
                  action={isFiltered(query) ? (
                    <Button size='sm' variant='outline'
                      onClick={resetFilters}>{t('aptClearFilters')}</Button>
                  ) : undefined} />
              ) : (
                <>
                  <div className='overflow-x-auto'>
                    <table className='w-full border-collapse text-sm'>
                      <thead>
                        <tr className='border-b border-border'>
                          <Th label={t('aptTk')} />
                          <SortTh column='patient' label={t('aptP')} query={query} onSort={sortBy} />
                          <SortTh column='doctor' label={t('aptD')} query={query} onSort={sortBy} />
                          <SortTh column='date' label={t('aptDt')} query={query} onSort={sortBy} />
                          <Th label={t('aptTm')} />
                          <SortTh column='status' label={t('aptSt')} query={query} onSort={sortBy} />
                          <Th label={t('aptActions')} />
                        </tr>
                      </thead>
                      <tbody>
                        {pageItems.map((a) => {
                          const bad = a.status === 'CANCELLED' || a.status === 'NO_SHOW';
                          return (
                            <tr key={a.id}
                              className={'border-b border-border last:border-0'
                                + (bad ? ' text-muted-foreground' : '')}>
                              <td className='px-2 py-1.5 font-mono text-xs'>{a.token_number || '-'}</td>
                              <td className='px-2 py-1.5'>
                                <button type='button' onClick={() => setDetail(a)}
                                  className='border-0 bg-transparent p-0 text-left font-medium hover:underline'>
                                  {listPatientName(a)}
                                </button>
                                {a.patient_mobile ? (
                                  <span className='block text-xs text-muted-foreground'>
                                    {a.patient_mobile}
                                  </span>
                                ) : null}
                              </td>
                              <td className='px-2 py-1.5'>{a.doctor_name || doctorName(a.doctor_id)}</td>
                              <td className='whitespace-nowrap px-2 py-1.5'>{a.appointment_date}</td>
                              <td className='whitespace-nowrap px-2 py-1.5'>{a.start_time || '-'}</td>
                              <td className='px-2 py-1.5'><StatusBadge status={a.status} size='sm' /></td>
                              <td className='px-2 py-1.5'>
                                <div className='flex flex-wrap gap-1'>
                                  {(ACTIONS[a.status] || []).map((act) => (
                                    <Button key={act} size='sm'
                                      variant={act === 'CANCELLED' ? 'danger' : 'secondary'}
                                      onClick={() => (act === 'CANCELLED'
                                        ? setCancelTarget(a) : changeStatus(a, act, ''))}>
                                      {actionLabel(act)}
                                    </Button>
                                  ))}
                                  {/* Check-in is offered on every row (the desk may
                                      need it whatever the status), but never twice:
                                      a transition list that already contains
                                      CHECKED_IN supplies the button above. */}
                                  {!(ACTIONS[a.status] || []).includes('CHECKED_IN') && (
                                    <Button size='sm' variant='outline'
                                      onClick={() => checkIn(a)}>{t('aptCi')}</Button>
                                  )}
                                </div>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>

                  <div className='mt-2 flex flex-wrap items-center justify-between gap-2 text-sm text-muted-foreground'>
                    <span role='status' aria-live='polite'>
                      {t('aptShowing')} {firstRow}–{lastRow} · {t('aptTotal')}{' '}
                      <strong>{list.total}</strong>
                    </span>
                    <nav aria-label={t('aptPages')} className='flex items-center gap-1'>
                      <Button size='sm' variant='outline' disabled={list.page <= 1}
                        aria-label={t('aptPrevPage')}
                        onClick={() => setQuery((q) => setPage(q, list.page - 1))}>‹</Button>
                      {pageWin.truncatedStart ? <span aria-hidden='true' className='px-1'>…</span> : null}
                      {pageWin.numbers.map((n) => (
                        <Button key={n} size='sm'
                          variant={n === list.page ? 'primary' : 'outline'}
                          aria-current={n === list.page ? 'page' : undefined}
                          aria-label={t('aptPages') + ' ' + n}
                          onClick={() => setQuery((q) => setPage(q, n))}>{n}</Button>
                      ))}
                      {pageWin.truncatedEnd ? <span aria-hidden='true' className='px-1'>…</span> : null}
                      <Button size='sm' variant='outline' disabled={list.page >= list.pages}
                        aria-label={t('aptNextPage')}
                        onClick={() => setQuery((q) => setPage(q, list.page + 1))}>›</Button>
                    </nav>
                  </div>
                </>
              )}
            </div>
          ) : loading ? (
            <div className='loading'>{t('aptLoading')}</div>
          ) : (
            <AppointmentCalendar
              dates={range.dates}
              appointments={appointments}
              schedules={scopedSchedules}
              today={today}
              lang={locale()}
              viewMode={view}
              labels={{ time: t('aptTm'), full: t('aptFull'), closed: t('aptClosed'),
                past: t('aptPast'), bookAt: t('aptBk'), grid: t('aptT'), more: t('aptMore'),
                timeline: t('calViewTimeline'), serial: t('calViewSerial'), hybrid: t('calViewHybrid'),
                /* Q1: a walk-in or outside-hours card says so on its face, so it
                   can never be read as an ordinary confirmed slot. */
                typeWalkIn: t(aptKey(typeBadgeKey('walk_in'))),
                typeUnscheduled: t(aptKey(typeBadgeKey('unscheduled'))) }}
              patientName={(a) => a.token_number ? (t('token') + ' #' + a.token_number) : (a.appointment_type === 'walk_in' ? t('walkIn') : ('#' + String(a.id || a.patient_id || '').slice(0, 6)))}
              doctorName={(a) => a.doctor_name || doctorName(a.doctor_id)}
              /* The committed search term, not the keystroke buffer: what is
                 marked is what the server was asked for. */
              highlightTerm={query.q}
              showDoctor={!doctorId}
              showCapacity={Boolean(doctorId)}
              onSlotClick={(date, time) => openBooking({ date, time })}
              onEventClick={(appt) => setDetail(appt)}
              onDayClick={(iso) => { setAnchor(iso); setView('day'); }}
            />
          )}

          {book && (
            <Modal title={t('aptBk')} onClose={() => setBook(null)}
              footer={<>
                <button type='button' className='btn-outline'
                  onClick={() => setBook(null)}>{t('aptBack')}</button>
                <button type='button' className='btn' disabled={saving}
                  onClick={saveBooking}>{saving ? t('aptSaving') : t('aptSave')}</button>
              </>}>
              {bookError && <div className='error'>{bookError}</div>}
              <div className='form-group'>
                <label>{t('aptP')}</label>
                <PatientSearch selected={book.patient}
                  onPick={(p) => setBook({ ...book, patient: p })}
                  onClear={() => setBook({ ...book, patient: null })} />
              </div>
              <div className='form-group'>
                <label>{t('aptD')}</label>
                <select value={book.doctorId} aria-label={t('aptD')}
                  onChange={(e) => setBook({ ...book, doctorId: e.target.value, time: '' })}>
                  <option value=''>—</option>
                  {doctors.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                </select>
              </div>
              <div className='form-group'>
                <label>{t('aptDt')}</label>
                <input type='date' value={book.date} aria-label={t('aptDt')}
                  onChange={(e) => setBook({ ...book, date: e.target.value, time: '' })} />
              </div>
              <div className='form-group'>
                <label>{t('aptChooseSlot')}</label>
                {slotChoices.length === 0 ? (
                  <>
                    <div style={{ fontSize:'0.8rem', color:'#8a6d00', marginBottom:4 }}>
                      {t('aptNoSlots')}
                    </div>
                    {/* F-18 — the free-text field is a walk-in fallback, not a
                        slot, and the dialog says what the booking will then be.
                        Keeping the field is the documented current behaviour
                        (owner decision Q1 on outside-session bookings is still
                        open); presenting it as equivalent to a slot is not. */}
                    <input type='time' value={book.time} aria-label={t('aptTm')}
                      onChange={(e) => setBook({ ...book, time: e.target.value })} />
                    <div style={{ fontSize:'0.75rem', color:'#8a6d00', marginTop:4 }}>
                      {t('aptNoSlotsHint')}
                    </div>
                  </>
                ) : (
                  <div className='flex flex-wrap' role='radiogroup' aria-label={t('aptChooseSlot')}
                    style={{ maxHeight: 190, overflowY: 'auto' }}>
                    {slotChoices.map((s) => {
                      /* F-19 — a full or nearly full slot says so in words; the
                         arithmetic alone read the same at 3/4 and 4/4. */
                      const word = seatsWord(s);
                      const seats = word
                        ? fill(t(aptKey(word.key)), { n: word.n })
                        : s.booked + '/' + s.capacity;
                      return (
                        <button key={s.start} type='button' role='radio'
                          aria-checked={book.time === s.start} disabled={s.full}
                          className={'btn btn-sm' + (book.time === s.start ? '' : ' btn-outline')}
                          style={{ opacity: s.full ? 0.45 : 1, margin: 1 }}
                          title={t('aptCapacity') + ': ' + s.capacity + ' · ' + seats}
                          onClick={() => setBook({
                            ...book,
                            time: s.start,
                            /* Remember which branch published this slot: the two
                               can differ for a doctor who works several branches. */
                            branchId: s.branch_id || book.branchId,
                          })}>
                          {s.start}{' '}
                          <span style={{ fontSize: '0.68rem' }}>{seats}</span>
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
              {/* Q1 — when nothing is published for this doctor/day the only honest
                  path is an outside-hours acceptance, which carries a reason.  The
                  field is asked for here, before the round trip, instead of letting
                  the server refuse a booking the dialog already knew was special. */}
              {bookingMode(slotChoices).requiresReason ? (
                <div className='form-group'>
                  <label htmlFor='book-override-reason'>{t('aptOverrideReason')}</label>
                  <input id='book-override-reason' value={book.overrideReason || ''}
                    aria-label={t('aptOverrideReason')}
                    placeholder={t('aptOverrideReasonPlaceholder')}
                    aria-describedby='book-override-hint'
                    onChange={(e) => setBook({ ...book, overrideReason: e.target.value })} />
                  <small id='book-override-hint' className='muted'>{t('aptOverrideHint')}</small>
                </div>
              ) : null}
              {/* F-19 — a day whose slots are all full is stated, not left to a row
                  of equally grey buttons. */}
              {bookingMode(slotChoices).mode === 'allFull' ? (
                <div style={{ fontSize: '0.78rem', color: '#8a6d00' }}>
                  {t('aptAllFullHint')}
                </div>
              ) : null}
              {/* AMSDP-SYMPTOM-01 — optional, empty by default, and the
                  booking completes with nothing recorded here. */}
              <SymptomPicker
                id='book-symptoms'
                catalogue={catalogue.items}
                value={book.symptoms}
                maxSymptoms={catalogue.max_symptoms}
                lang={locale()}
                contextSpecialtyCodes={specialtyCodesFor(book.doctorId)}
                labels={symptomLabels}
                onChange={(next) => setBook({ ...book, symptoms: next })} />
              <OnsetField
                id='book-onset'
                value={book.onset}
                note={book.onsetNote}
                options={catalogue.onset_options}
                labels={symptomLabels}
                onChange={(code) => setBook({ ...book, onset: code, onsetNote: code ? book.onsetNote : '' })}
                onNoteChange={(text) => setBook({ ...book, onsetNote: text })} />
              <div className='form-group'>
                <label>{t('aptNotes')}</label>
                <input value={book.notes} aria-label={t('aptNotes')}
                  onChange={(e) => setBook({ ...book, notes: e.target.value })} />
              </div>
            </Modal>
          )}

          {detail && (
            <Modal title={t('aptDetail')} onClose={() => setDetail(null)}
              footer={<>
                {(ACTIONS[detail.status] || []).map((act) => (
                  <button key={act} type='button'
                    className={'btn' + (act === 'CANCELLED' ? ' btn-danger' : '')}
                    onClick={() => (act === 'CANCELLED'
                      ? setCancelTarget(detail) : changeStatus(detail, act, ''))}>
                    {actionLabel(act)}
                  </button>
                ))}
                {!(ACTIONS[detail.status] || []).includes('CHECKED_IN') && (
                  <button type='button' className='btn btn-outline'
                    onClick={() => checkIn(detail)}>{t('aptCi')}</button>
                )}
                <button type='button' className='btn-outline'
                  onClick={() => setDetail(null)}>{t('aptBack')}</button>
              </>}>
              <table style={{ boxShadow: 'none' }}>
                <tbody>
                  {[[t('aptP'), patientName(detail)], [t('aptD'), doctorName(detail.doctor_id)],
                    [t('aptDt'), detail.appointment_date], [t('aptTm'), detail.start_time || '-'],
                    [t('aptTk'), detail.token_number || '-'],
                    [t('aptSt'), <StatusBadge key='st' status={detail.status} size='sm' />],
                    // Q1: the persisted type is always stated, and an outside-hours
                    // acceptance always shows the reason it was recorded with.
                    [t('aptTypeLabel'), t(aptKey(typeLabelKey(detail.appointment_type)))],
                    [t('aptOverrideReasonLabel'), detail.override_reason || '-'],
                    [t('aptLoc'), detail.location_label || '-'],
                    [t('aptSource'), detail.booking_source || '-'],
                    [t('aptSy'), symptomLine(detail)],
                    [t('aptOnset'), onsetLine(detail)],
                    [t('aptNotes'), detail.notes || '-']].map(([label, value]) => (
                    <tr key={label}>
                      <td style={{ fontWeight: 600, background: '#f6f9fc', width: '38%' }}>{label}</td>
                      <td>{value}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Modal>
          )}

          {cancelTarget && (
            <ConfirmDialog title={t('aptCancelTitle')} message={t('aptCancelMsg')} requireReason
              onConfirm={(reason) => {
                const target = cancelTarget;
                setCancelTarget(null);
                changeStatus(target, 'CANCELLED', reason);
              }}
              onClose={() => setCancelTarget(null)} />
          )}

          {walk && (
            <Modal title={t('aptWi')} onClose={() => setWalk(null)}
              footer={<>
                <button type='button' className='btn-outline'
                  onClick={() => setWalk(null)}>{t('aptBack')}</button>
                <button type='button' className='btn' disabled={saving}
                  onClick={registerWalkIn}>{saving ? t('aptSaving') : t('aptSave')}</button>
              </>}>
              {bookError && <div className='error'>{bookError}</div>}
              <div className='form-group'>
                <label>{t('aptP')}</label>
                <PatientSearch selected={walk.patient}
                  onPick={(p) => setWalk({ ...walk, patient: p })}
                  onClear={() => setWalk({ ...walk, patient: null })} />
              </div>
              <div className='form-group'>
                <label>{t('aptD')}</label>
                <select value={walk.doctorId} aria-label={t('aptD')}
                  onChange={(e) => setWalk({ ...walk, doctorId: e.target.value })}>
                  <option value=''>—</option>
                  {doctors.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                </select>
              </div>
              <SymptomPicker
                id='walk-symptoms'
                catalogue={catalogue.items}
                value={walk.symptoms}
                maxSymptoms={catalogue.max_symptoms}
                lang={locale()}
                contextSpecialtyCodes={specialtyCodesFor(walk.doctorId)}
                labels={symptomLabels}
                onChange={(next) => setWalk({ ...walk, symptoms: next })} />
              <OnsetField
                id='walk-onset'
                value={walk.onset}
                note={walk.onsetNote}
                options={catalogue.onset_options}
                labels={symptomLabels}
                onChange={(code) => setWalk({ ...walk, onset: code, onsetNote: code ? walk.onsetNote : '' })}
                onNoteChange={(text) => setWalk({ ...walk, onsetNote: text })} />
              <div className='form-group'>
                <label htmlFor='walk-reason'>{t('aptWalkInReason')}</label>
                <input id='walk-reason' value={walk.reason || ''}
                  aria-label={t('aptWalkInReason')}
                  placeholder={t('aptOverrideReasonPlaceholder')}
                  aria-describedby='walk-reason-hint'
                  onChange={(e) => setWalk({ ...walk, reason: e.target.value })} />
                {/* Q1: why the field exists, said before the refusal happens. */}
                <small id='walk-reason-hint' className='muted'>{t('aptWalkInHint')}</small>
              </div>
              <div className='form-group'>
                <label>{t('aptNotes')}</label>
                <input value={walk.notes} aria-label={t('aptNotes')}
                  onChange={(e) => setWalk({ ...walk, notes: e.target.value })} />
              </div>
            </Modal>
          )}
        </div>
      </AppShell>
    </RequireLogin>
  );
}



