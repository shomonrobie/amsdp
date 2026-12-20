export async function getServerSideProps(){return{props:{}}}
import React from 'react';
import AppShell from '../components/AppShell';
import { RequireLogin, LoadingState, EmptyState, ErrorAlert, SuccessAlert } from '../components/ui/Alert';
import DataTable from '../components/ui/DataTable';
import Modal from '../components/ui/Modal';
import ConfirmDialog from '../components/ui/ConfirmDialog';
import StatusBadge from '../components/ui/StatusBadge';
import PaymentBadge from '../components/ui/PaymentBadge';
import QueueAnnouncements, { useQueueAnnouncements } from '../components/queue/QueueAnnouncements';
import { trackCalledTransitions } from '../lib/announcements/queue-transitions';
import { createCallAnnouncer } from '../lib/announcements/call-announcer';
import { createQueueRefresher } from '../lib/queue/queue-refresh';
import { createCallGate, isCallable, isRecallable, performCall, RECALL_ACTION } from '../lib/queue/queue-call';
import { buildEnqueueBody, effectivePolicy, needsPosition, policyLabelKey } from '../lib/queue/walk-in';
import { slipAvailable, slipHref } from '../lib/queue/slip';
import { queueCounts, queueSummary } from '../lib/queue/counts';
import {
  isPrioritised, priorityActionFor, priorityBody, priorityMessageKey,
  priorityPath, priorityReason, priorityTitleKey, priorityToggleKey,
} from '../lib/queue/priority';

import { moveWithin, positionLabel, reorderRowProps } from '../lib/a11y';
import { getUser, apiFetch, can, getActiveBranch } from '../lib/auth';
import {
  defaultQueueDoctor, queueDoctorOptions, queueEmptyHintKey, resolveQueueDay,
} from '../lib/queue/queue-defaults';
import { t } from '../lib/i18n';

const ST = { waiting: 'waiting', called: 'called', in_consultation: 'in_consultation', skipped: 'skipped', completed: 'completed', cancelled: 'cancelled', no_show: 'no_show' };
const ST_LABELS = {
  waiting: 'waitingKey', called: 'calledKey', in_consultation: 'inConsultationKey', skipped: 'skippedKey',
  completed: 'completedKey', cancelled: 'cancelledKey', no_show: 'noShowKey',
};

export default function Queue(){
  const user = getUser();
  const branchId = getActiveBranch();
  const [doctors, setDoctors] = React.useState([]);
  const [patients, setPatients] = React.useState([]);
  const [appointments, setAppointments] = React.useState([]);
  const [docId, setDocId] = React.useState(() => defaultQueueDoctor(getUser()));
  // DR-SCOPE-01: the day is the *facility's*, resolved on mount — not
  // `new Date().toISOString()`, which is the browser's UTC date and is yesterday
  // between 00:00 and 06:00 in Dhaka.  A day the operator picks always wins.
  const [date, setDate] = React.useState('');
  const [dayFromFacility, setDayFromFacility] = React.useState(false);
  const [entries, setEntries] = React.useState([]);
  // DR-SCOPE-02 — the day's counts by status, as the server computed them. The
  // dashboard renders the same breakdown from the same helper, so the two screens
  // read as one report instead of two opinions.
  const [counts, setCounts] = React.useState(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState('');
  const [showCi, setShowCi] = React.useState(false);
  const [showWi, setShowWi] = React.useState(false);
  const [ciAppt, setCiAppt] = React.useState('');
  const [wiPat, setWiPat] = React.useState('');
  // MP-10 / BR §25 — the facility's walk-in placement policy, read from the
  // server. The form never chooses it; where the policy is `staff_placement`
  // the operator is asked for the position, which the server validates.
  const [placement, setPlacement] = React.useState(null);
  const [wiPosition, setWiPosition] = React.useState('');
  const [cancelTarget, setCancelTarget] = React.useState(null);
  // MP-09 / BR §28 — the row whose priority toggle is open.  The dialog carries
  // the reason; the server validates it again and writes the audit row.
  const [priorityTarget, setPriorityTarget] = React.useState(null);
  // Sequence 3 / BR §27A — missed-turn + recovery state
  const [missedTarget, setMissedTarget] = React.useState(null);
  const [recoverTarget, setRecoverTarget] = React.useState(null);
  const [recoverMode, setRecoverMode] = React.useState('end_of_queue');
  const [recoverPosition, setRecoverPosition] = React.useState('1');
  const [recoverReason, setRecoverReason] = React.useState('');
  const [busy, setBusy] = React.useState('');
  const [notice, setNotice] = React.useState('');
  // MP-29: a reorder moves a row the user cannot see moving — the list is
  // re-read from the server. The new position is announced instead of shown.
  const [announce, setAnnounce] = React.useState('');
  // QUE-006 / POD-12 — the entry whose `call` request is in flight, if any.
  const [calling, setCalling] = React.useState('');
  // QUE-006 / W2 — the last delivery-claim result, shown as a quiet note (it is
  // never rendered as an error: losing a claim is normal on a second terminal).
  const [delivery, setDelivery] = React.useState(null);
  // QUE-006 / DEV-1 (owner decision D) — whether *this* organization lets its
  // doctors call their own patients. Read from the server; the UI only mirrors
  // it, because the backend enforces the same policy on the `call` action.
  const [doctorCallingEnabled, setDoctorCallingEnabled] = React.useState(false);
  // MP-12 / W3.2 — the entry just checked in or registered, so the operator can
  // print its slip without hunting for the row.
  const [slipEntry, setSlipEntry] = React.useState(null);
  const callGate = React.useRef(createCallGate());

  const canManage = can('queue.manage');
  const canConsult = can('queue.consult');
  const canRecover = can('queue.recover');
  const canReposition = can('queue.reposition');
  // MP-09 / BR §28 — priority is authorised by the capability that already
  // governs changing the order of a queue.  The server decides; this only hides
  // a button that would be refused.
  const canPrioritise = can('queue.reorder');
  // MP-12 / W3.2 — who may print a slip. Mirrors the server's capability set
  // (`queuing/slip.py: SLIP_CAPABILITIES`); the server decides, this only hides a
  // button that would be refused.
  const canPrintSlip = canManage || canConsult || can('appointment.check_in');

  // The Call control: `queue.manage` holders always have it; a doctor (or any
  // caller holding queue.consult without queue.manage) has it only where the
  // organization enabled doctor queue-calling.
  // PO decision AMSDP-DOCTOR-SELF-SERVICE-01: An assistant assigned to a doctor
  // also has the control when queue calling is enabled for the chamber.
  const isChamberAssistant = user && (user.role === 'doctor_assistant' || user.role === 'floor_assistant');
  const canCall = canManage || (canConsult && doctorCallingEnabled) || (isChamberAssistant && doctorCallingEnabled);

  // QUE-006 / OD-1: the audible announcement is a client-side mechanism. It is
  // offered to the roles the catalogue names as triggers (front desk and doctor)
  // and it never changes queue state — `call` and recall stay separate actions.
  const canAnnounce = canManage || canConsult || (isChamberAssistant && doctorCallingEnabled);
  const announcements = useQueueAnnouncements();

  const announceEntry = (entry) => {
    announcements.announce(
      {
        queueEntryId: entry.id,
        action: 'announce',
        // The server identity, when the backend provides one. An operator repeat
        // is deliberate (`source: 'operator'`), so it is neither claimed nor
        // suppressed: one call event has one delivery record, and a repeat is
        // not a second delivery.
        eventId: entry.call_event_id,
        token: entry.token,
        // Doctor's name — 2026-11-30 supersession of OD-3 / ANN-007.
        // The name is spoken only when the *server* says so on this entry:
        // `include_doctor_name` is resolved from the platform/organization/branch
        // policy (`backend/queuing/announcement_policy.py`) and passed straight
        // through. This page never decides it — a missing field reads as `false`,
        // so an older backend keeps today's approved name-less sentence.
        includeDoctorName: entry.include_doctor_name === true,
        doctorName: entry.doctor_name,
        // TRIAL MERGE (F4 retained): the queue payload carries the appointment's
        // *booking snapshot* as `room_name` (backend `_entry_to_dict`), not the
        // `entry.room` placeholder neither lineage's backend ever sent. Reading
        // `room_name` is F4's intent and what the boundary test pins. D-4 is
        // decided (product owner, 2026-11-22): a configured room *is* announced,
        // and an entry without one uses the approved room-less sentence. The
        // automatic path (`call-announcer.js`) reads the same field.
        room: entry.room_name,
      },
      { source: 'operator', userGesture: true }
    );
  };

  // QUE-006 / W2 — the delivery claim (V-12) and the persisted outcome (POD-4).
  //
  // This is the only place in the page that writes an announcement record, and
  // it writes it *outside* the queue transaction: the call has already committed
  // by the time a transition is observed, so a claim or a lost outcome report can
  // never reverse it.
  //
  // The controller state is read through a ref: `useQueueAnnouncements` returns a
  // fresh object on every render, and the voice pack arrives after mount. A
  // captured copy would claim with an empty pack id for the rest of the session.
  const announcementsRef = React.useRef(announcements);
  React.useEffect(() => { announcementsRef.current = announcements; });
  const callAnnouncer = React.useMemo(() => createCallAnnouncer({
    announce: (payload, opts) => announcementsRef.current.announce(payload, opts),
    describe: () => {
      const state = announcementsRef.current.state || {};
      return {
        enabled: state.enabled,
        language: state.language,
        // R-2 (decision O-1): the assertion the pack read returned, relayed so the
        // queue service can record the facility's *resolved* language instead of
        // this browser's account of it. Empty until that read answers (or if it
        // never does) — the claim then records `''` and says why.
        languageAttestation: announcementsRef.current.languageAttestation,
        voicePackId: state.packId,
        voicePackVersion: state.packVersion,
        transport: state.transport,
      };
    },
    post: (path, body) => apiFetch(path, { method: 'POST', body: JSON.stringify(body) }),
  }), []);

  // QUE-006 / W2 — the queue-call trigger.
  //
  // A `call` (waiting → called) makes the entry audible. The announcement is
  // fired and *forgotten*: the queue transaction has already committed on the
  // server and this page never awaits audio, so a playback failure cannot
  // reverse a successful call. The announcer first claims the server-generated
  // call event, so exactly one terminal speaks, and then reports the outcome.
  //
  // There is now a `call` control (QUE-006 / POD-12, below). It does not speak:
  // it PATCHes the entry and lets the refetch produce the transition this seam
  // observes. Audio therefore stays optional — a failed request never refreshes
  // the list, so it never announces.
  const announceOnCall = (entry) => {
    callAnnouncer.announceCall(entry, { source: 'event' }).then(setDelivery);
  };

  // QUE-006 / W2 — a background refresh must not flash a spinner over a list the
  // operator is reading, and a failed refresh must not empty it: the previous
  // entries stay, and only the error surface changes.
  const loadQueue = (opts = {}) => {
    const quiet = opts.quiet === true;
    if (!docId || !date) { setEntries([]); setCounts(null); return Promise.resolve(); }
    if (!quiet) { setLoading(true); setError(''); }
    return apiFetch(`/api/v1/queue?doctor_id=${encodeURIComponent(docId)}&date=${encodeURIComponent(date)}`)
      .then((d) => {
        setEntries(d.entries || []);
        setCounts(queueCounts(d));
        if (!quiet) setLoading(false);
      })
      .catch((e) => {
        setError(t('queueLoadFailed') + ': ' + (e.message || e));
        if (!quiet) {
          // DR-SCOPE-02: a *requested* board that could not be read must not be
          // replaced by the previous one. The live finding was a doctor's screen
          // still showing another doctor's rows — each with its own slip button —
          // after a refused read; the slip route then answered "not found, or you
          // may not view it", which is exactly the dead action being removed.
          // The background refresh keeps its entries (QUE-006 / W2: a failed
          // refresh must not blank a list the operator is reading).
          setEntries([]);
          setCounts(null);
        }
        if (!quiet) setLoading(false);
      });
  };

  const loadRefs = () => {
    // DR-SCOPE-01: the picker offers the doctors this caller may read.  The
    // server already answers only those (`/api/v1/doctors` applies the doctor
    // scope), and this keeps the two in step for a stale session.
    apiFetch('/api/v1/doctors').then((d) => setDoctors(queueDoctorOptions(d && d.items, user))).catch(() => {});
    apiFetch('/api/v1/patients?page=1&limit=100').then((d) => setPatients(d.items || [])).catch(() => {});
    // Only once a day is known: `/appointments?date=` with an empty value is read
    // by the API as "no bounds" (a ±180-day window), which must not be spent on
    // the first paint before the facility's day has arrived.
    if (date) {
      apiFetch('/api/v1/appointments?date=' + date).then((d) => setAppointments(Array.isArray(d) ? d : [])).catch(() => {});
    }
  };

  React.useEffect(() => { loadRefs(); }, [date]);
  React.useEffect(() => { loadQueue(); }, [docId, date]);

  // DR-SCOPE-01: open on the facility's day.  The queue response carries
  // `facility_today` for exactly this, but it can only be read once a queue has
  // been requested, so the day comes from the dashboard's facility clock — the
  // same server-side source (BR §8) the dashboard itself uses.  A failed read is
  // not fatal: the browser's date is used, which is what the page did before.
  React.useEffect(() => {
    let live = true;
    const browserDay = new Date().toISOString().slice(0, 10);
    apiFetch('/api/v1/dashboard/today')
      .then((d) => {
        if (!live) return;
        const facility = (d && d.facility_today) || '';
        setDate((prev) => (prev ? prev
          : resolveQueueDay({ chosen: '', facilityToday: facility, today: browserDay })));
        if (facility) setDayFromFacility(true);
      })
      .catch(() => {
        if (live) setDate((prev) => resolveQueueDay({ chosen: prev, today: browserDay }));
      });
    return () => { live = false; };
  }, []);

  // QUE-006 / DEV-1 (owner decision D) — read the organization's doctor
  // queue-calling policy once, and only when it can change this page's
  // behaviour (`queue.manage` holders have the control regardless). A failed
  // read leaves the control hidden, which is the safe direction: with the
  // policy off the server refuses the call anyway.
  React.useEffect(() => {
    if (canManage || !user.organization_id) return undefined;
    let live = true;
    apiFetch('/api/v1/orgs/' + encodeURIComponent(user.organization_id)
      + '/queue-calling-config')
      .then((cfg) => {
        if (live) setDoctorCallingEnabled(cfg.doctor_queue_calling_enabled === true);
      })
      .catch(() => { if (live) setDoctorCallingEnabled(false); });
    return () => { live = false; };
  }, [canManage, user.organization_id]);

  // QUE-006 / W2 — cross-terminal delivery and safe refresh.
  //
  // The queuing service publishes no events, so a second terminal only sees a
  // call by re-reading the queue. The refresher re-reads while the tab is
  // visible (interval, focus, back-online, tab shown) and never while it is
  // hidden; the announcer then decides — from the server's `call_event_id` and
  // its freshness — whether anything found there may still be spoken. The
  // latest `loadQueue` is read through a ref so a direction or date change is
  // picked up without tearing the listeners down.
  const loadQueueRef = React.useRef(loadQueue);
  React.useEffect(() => { loadQueueRef.current = loadQueue; });

  React.useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const refresher = createQueueRefresher({
      refresh: () => loadQueueRef.current({ quiet: true }),
      document: typeof document === 'undefined' ? null : document,
      window,
      onError: (e) => setError(t('queueRefreshFailed') + ': ' + ((e && e.message) || e)),
    });
    refresher.start();
    return () => refresher.stop();
  }, []);

  // QUE-006 / W2: announce the transition into `called`, once. The tracker is
  // seeded on first observation, so entries already called when the page loads
  // stay silent; the controller's event key suppresses a repeat of the same
  // entry. The call is not awaited — the queue operation has already committed.
  const calledTracker = React.useRef(new Map());
  React.useEffect(() => {
    const { next, transitioned } = trackCalledTransitions(calledTracker.current, entries);
    calledTracker.current = next;
    transitioned.forEach((entry) => announceOnCall(entry));
  }, [entries]);

  // QUE-006 / POD-12 — the approved queue Call action (gap QOP-001).
  //
  // `call` is the existing server transition: PATCH /api/v1/queue/{id} with
  // action "call". It is authorised by `queue.manage` — or, where the
  // organization enables doctor queue-calling (owner decision D), by the doctor
  // for their own patients; the server decides and this gate only mirrors it so
  // the control is not offered where the request would be refused. The gate also
  // stops a second click from sending a second request while the first is
  // pending, and the list is refreshed *only* when the server answered
  // successfully, so a failed call cannot produce a `called` row (and therefore
  // cannot be announced). The announcement itself is the refetch's job.
  const callEntry = async (entry) => {
    if (!canCall || !isCallable(entry)) return;     // UI mirror; the server decides
    if (callGate.current.current()) return;         // one call at a time
    setCalling(entry.id); setError(''); setNotice('');
    const result = await performCall({
      entry,
      authorised: canCall,
      gate: callGate.current,
      request: (id, payload) => apiFetch('/api/v1/queue/' + id,
        { method: 'PATCH', body: JSON.stringify(payload) }),
    });
    setCalling('');
    if (result.status === 'called') {
      setNotice(t('calledNotice'));
      loadQueue();
    } else if (result.status === 'failed') {
      setError(t('callFailed') + ': ' + ((result.error && result.error.message) || result.error));
    }
  };

  // MP-08 — recall: call a patient who is already `called`, again.
  //
  // The server refuses a repeated `call` from `called` with 422, deliberately,
  // so a retried or double-submitted request cannot produce a second
  // announcement. A real recall is therefore its own action (`recall`), gated by
  // the same permission and sharing the same single-flight gate. Nothing about
  // the announcement changes: the refetch publishes a new `call_event_id`, and
  // the tracker (lib/announcements/queue-transitions.js) treats a new event as a
  // new call even though the status never left `called`.
  const recallEntry = async (entry) => {
    if (!canCall || !isRecallable(entry)) return;   // UI mirror; the server decides
    if (callGate.current.current()) return;         // one call at a time
    setCalling(entry.id); setError(''); setNotice('');
    const result = await performCall({
      entry,
      authorised: canCall,
      gate: callGate.current,
      action: RECALL_ACTION,
      request: (id, payload) => apiFetch('/api/v1/queue/' + id,
        { method: 'PATCH', body: JSON.stringify(payload) }),
    });
    setCalling('');
    if (result.status === 'called') {
      setNotice(t('recalledNotice'));
      loadQueue();
    } else if (result.status === 'failed') {
      setError(t('recallFailed') + ': ' + ((result.error && result.error.message) || result.error));
    }
  };

  const doAction = async (id, action, reason) => {
    try {
      await apiFetch('/api/v1/queue/' + id, { method: 'PATCH', body: JSON.stringify({ action, reason: reason || '' }) });
      loadQueue();
    } catch (e) { setError(t('actionFailed') + ': ' + e.message); }
  };

  const checkIn = async () => {
    try {
      // W3.2 — the check-in answer is the queue entry the slip prints from, so it
      // is kept rather than discarded: the token on the paper is the token the
      // server has just allocated, not one this page reconstructed.
      const entry = await apiFetch('/api/v1/queue/check-in', { method: 'POST', body: JSON.stringify({ appointment_id: ciAppt }) });
      setShowCi(false); setCiAppt('');
      setSlipEntry(entry && entry.id ? entry : null);
      loadQueue();
    }
    catch (e) { setError(t('checkInFailed') + ': ' + e.message); }
  };

  const walkIn = async () => {
    // MP-10: the body is built by `lib/queue/walk-in.js` — it never carries a
    // policy, and carries a position only where the facility asks staff for one.
    const built = buildEnqueueBody({
      doctorId: docId, patientId: wiPat, config: placement, position: wiPosition,
    });
    if (!built.ok) {
      setError(built.error === 'position_required' ? t('positionRequired') : t('select'));
      return;
    }
    try {
      const entry = await apiFetch('/api/v1/queue/enqueue', { method: 'POST',
        body: JSON.stringify(built.body) });
      setShowWi(false); setWiPat(''); setWiPosition('');
      setSlipEntry(entry && entry.id ? entry : null);
      loadQueue();
    }
    catch (e) { setError(t('walkInFailed') + ': ' + e.message); }
  };

  // MP-10 / BR §25 — read the facility's placement policy when the walk-in form
  // opens. A failed read is not fatal: the form then sends no policy (there is
  // no field any more) and the server applies the facility's setting anyway.
  const openWalkIn = () => {
    setError(''); setWiPosition(''); setShowWi(true);
    if (!user.organization_id) return;
    apiFetch('/api/v1/orgs/' + encodeURIComponent(user.organization_id) + '/walk-in-config')
      .then((cfg) => setPlacement(cfg))
      .catch(() => setPlacement(null));
  };

  // Sequence 3 / BR §27A — staff-confirmed missed turn. The token and the
  // appointment are preserved server-side; this UI never decides scope.
  const markMissedTurn = async (id, reason) => {
    if (busy) return;                        // duplicate-submit guard
    setBusy(id + ':missed'); setError(''); setNotice('');
    try {
      await apiFetch('/api/v1/queue/' + id + '/missed-turn',
        { method: 'POST', body: JSON.stringify({ reason: reason || '' }) });
      setNotice(t('missedTurnRecorded'));
      setMissedTarget(null);
      loadQueue();
    } catch (e) { setError(t('missedTurnFailed') + ': ' + e.message); }
    finally { setBusy(''); }
  };

  // Sequence 3 / BR §27A.3 — recovery. Default re-entry is the end of the
  // queue; a position override needs queue.reposition and a written reason
  // (the server rejects a missing reason with 422 — the UI is not the boundary).
  const recoverEntry = async () => {
    if (!recoverTarget || busy) return;      // duplicate-submit guard
    const override = recoverMode === 'position_override';
    if (override && !recoverReason.trim()) {
      setError(t('recoveryReason') + ' *');
      return;
    }
    setBusy(recoverTarget.id + ':recover'); setError(''); setNotice('');
    const body = override
      ? { target_position: Number(recoverPosition), reason: recoverReason.trim() }
      : { reason: recoverReason.trim() };
    try {
      await apiFetch('/api/v1/queue/' + recoverTarget.id + '/recover',
        { method: 'POST', body: JSON.stringify(body) });
      setNotice(t('recoveredNotice'));
      setRecoverTarget(null); setRecoverReason(''); setRecoverMode('end_of_queue');
      loadQueue();
    } catch (e) { setError(t('recoveryFailed') + ': ' + e.message); }
    finally { setBusy(''); }
  };

  const move = async (idx, dir) => {
    // MP-29: the index must be a real position. Before this change the table
    // handed the cell renderer only the row, so `idx` was `undefined`, the swap
    // wrote `undefined` into `entry_ids`, and every reorder was refused by the
    // server. A missing index is now a no-op instead of a corrupt payload.
    const ids = entries.map((e) => e.id);
    const next = moveWithin(ids, idx, dir);
    if (!next.moved) return;
    try {
      await apiFetch('/api/v1/queue/reorder', { method: 'POST',
        body: JSON.stringify({ entry_ids: next.list,
          reason: dir < 0 ? 'manual_move_up' : 'manual_move_down' }) });
      setAnnounce(t('movedTo') + ' ' + positionLabel(next.to, ids.length));
      loadQueue();
    }
    catch (e) { setError(t('reorderFailed') + ': ' + e.message); }
  };

  // MP-09 / BR §28 — assign or remove priority.  The reason is validated by the
  // shared rule first (so a typo never costs a round trip) and by the server
  // again (which is the authority); the row is reloaded afterwards because the
  // policy may have moved it.
  const setPriority = async (row, reason) => {
    const built = priorityBody(row, reason);
    if (!built.ok) { setError(t(built.error)); return; }
    setBusy(row.id); setError(''); setNotice('');
    try {
      await apiFetch(priorityPath(row.id), {
        method: 'POST', body: JSON.stringify(built.body),
      });
      setNotice(t(built.body.action === 'assign' ? 'prioritySaved'
        : 'priorityCleared'));
      setPriorityTarget(null);
      loadQueue();
    } catch (e) {
      setError(t('priorityFailed') + ': ' + e.message);
    } finally { setBusy(''); }
  };

  const bookable = appointments.filter((a) => ['CONFIRMED'].includes(a.status));
  // DR-SCOPE-02: the same status breakdown the dashboard shows, from the same
  // server-side computation — so "2 waiting" can never again sit beside a table
  // holding one waiting and one called row.
  const summary = queueSummary(counts);
  const nowServingEntry = entries.find((e) => e.status === 'in_consultation');
  const calledEntry = entries.find((e) => e.status === 'called') || entries.find((e) => e.status === 'waiting');
  const waitingCount = entries.filter((e) => e.status === 'waiting' || e.status === 'checked_in').length;
  const missedCount = entries.filter((e) => e.status === 'skipped').length;
  const nextCallable = entries.find((e) => isCallable(e));

return (
    <RequireLogin>
      <AppShell active="/queue" breadcrumbs={[{ label: t('dash'), href: '/dashboard' }, { label: t('queue') }]}>
        <div className="flex justify-between mb-2">
          <h1 className="page-title">{t('queue')}</h1>
          {canManage && (
            <div className="flex items-center gap-2">
              <button className="btn" onClick={() => setShowCi(true)}>{t('checkIn')}</button>
              <button className="btn" onClick={openWalkIn}>{t('walkIn')}</button>
            </div>
          )}
        </div>

        <div className="queue-cockpit">
          <div className="cockpit-card">
            <div className="cockpit-title">{t('servingNow')}</div>
            <div className="cockpit-number" style={{ color: '#6b21a8' }}>
              {nowServingEntry ? ('#' + nowServingEntry.token) : '—'}
            </div>
            <span className="badge badge-consulting" style={{ marginTop: 4 }}>
              {nowServingEntry ? t('inConsultationKey') : t('empty')}
            </span>
          </div>
          <div className="cockpit-card">
            <div className="cockpit-title">{t('nextPatient')}</div>
            <div className="cockpit-number" style={{ color: '#3730a3' }}>
              {calledEntry ? ('#' + calledEntry.token) : '—'}
            </div>
            <span className="badge badge-called" style={{ marginTop: 4 }}>
              {calledEntry ? (calledEntry.status === 'called' ? t('calledKey') : t('waitingKey')) : t('empty')}
            </span>
          </div>
          <div className="cockpit-card">
            <div className="cockpit-title">{t('inHallWaiting')}</div>
            <div className="cockpit-number">{waitingCount}</div>
            <span className="badge badge-waiting" style={{ marginTop: 4 }}>{t('queueActive')}</span>
          </div>
          <div className="cockpit-card">
            <div className="cockpit-title">{t('missedTurn')}</div>
            <div className="cockpit-number" style={{ color: '#b45309' }}>{missedCount}</div>
            <span className="badge badge-warn" style={{ marginTop: 4 }}>{t('awaitingRecovery')}</span>
          </div>
        </div>

        <div className="queue-control-strip">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
            {canCall && nextCallable && (
              <button
                type="button"
                className="btn btn-primary btn-lg"
                disabled={!!busy || !!calling}
                onClick={() => callEntry(nextCallable)}
              >
                {calling === nextCallable.id ? t('pleaseWait') : t('callNext')}
              </button>
            )}
            {canManage && (
              <>
                <button type="button" className="btn btn-secondary" onClick={() => setShowCi(true)}>+ {t('checkIn')}</button>
                <button type="button" className="btn btn-secondary" onClick={openWalkIn}>+ {t('walkIn')}</button>
              </>
            )}
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span className="muted" style={{ fontSize: '0.75rem', fontWeight: 600 }}>{t('notificationSettings')}:</span>
            <span className="badge badge-active">{t('active')}</span>
          </div>
        </div>
        <div className="flex mb-2 flex-wrap">
          <select value={docId} onChange={(e) => setDocId(e.target.value)} style={{ width: 220 }}>
            <option value="">{t('doctor')}</option>
            {doctors.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
          <input type="date" value={date} onChange={(e) => { setDate(e.target.value); setDayFromFacility(false); }} style={{ width: 160 }} />
          <button className="btn" onClick={loadQueue} style={{ width: 'auto' }}>{t('search')}</button>
        </div>
        {counts && (
          <p className="org-ctx" data-testid="queue-counts" role="status">
            {summary.rows.map((row, i) => (
              <React.Fragment key={row.status}>
                {i > 0 ? ' · ' : ''}{t(row.labelKey)}: {row.count}
              </React.Fragment>
            ))}
            {summary.rows.length ? ' · ' : ''}{t('queueActive')}: {summary.active}
          </p>
        )}
        {dayFromFacility && <p className="org-ctx">{t('queueDayIsFacility')}</p>}
        {error && <ErrorAlert>{error}</ErrorAlert>}
        {notice && <SuccessAlert>{notice}</SuccessAlert>}
        {slipEntry && slipAvailable(slipEntry, canPrintSlip) && (
          <SuccessAlert>
            <span data-testid="slip-ready">{t('slipReady')} </span>
            <a href={slipHref(slipEntry.id, { auto: true })} target="_blank"
              rel="noreferrer" data-testid="slip-open">
              {t('slipPrint')} · {slipEntry.token}
            </a>
          </SuccessAlert>
        )}
        <QueueAnnouncements controller={announcements} canAnnounce={canAnnounce} delivery={delivery} />
        <p className="sr-only" role="status" aria-live="polite">{announce}</p>
        {loading ? <LoadingState /> : entries.length === 0
          ? <EmptyState msg={t(queueEmptyHintKey({ doctorId: docId, loading: false, canLoad: doctors.length > 0 }))} />
          : (
          <div className="table-wrap">
            <DataTable rowKey="id" rows={entries}
              rowProps={(r, i) => reorderRowProps({
                index: i, total: entries.length, canMove: !!canManage,
                label: t('token') + ' ' + r.token,
                onMove: move,
              })}
              columns={[
                { key: 'position', label: '#' },
                { key: 'token', label: t('token') },
                { render: (r) => <PaymentBadge status={r.payment_status || (r.is_paid ? 'PAID' : 'UNPAID')} />, label: t('payment') },
                { key: 'entry_source', label: t('source') },
                { render: (r) => (<span><StatusBadge status={r.status} label={t(ST_LABELS[r.status] || r.status) || r.status} />
                  {r.status === 'skipped' && <span className="org-ctx"> {t('awaitingRecovery')}</span>}</span>), label: t('status') },
                { render: (r) => (isPrioritised(r) ? (
                    <span className="badge badge-warn" data-testid="priority-badge"
                      title={canPrioritise ? (priorityReason(r) || t('priorityHint')) : t('priorityBadge')}>
                      {t('priorityBadge')}
                    </span>
                  ) : null), label: t('priority') },
                { render: (r, i) => (
                  <div className="flex flex-wrap">
                    {slipAvailable(r, canPrintSlip) && (
                      <a className="btn btn-sm btn-outline" href={slipHref(r.id)}
                        target="_blank" rel="noreferrer"
                        aria-label={t('slipPrint') + ' ' + r.token}
                        data-testid="slip-row">{t('slip')}</a>
                    )}
                    {canManage && <><button className="btn btn-sm btn-outline"
                      aria-label={t('moveUp') + ' ' + r.token}
                      disabled={i === 0} onClick={() => move(i, -1)}>↑</button>
                      <button className="btn btn-sm btn-outline"
                        aria-label={t('moveDown') + ' ' + r.token}
                        disabled={i === entries.length - 1} onClick={() => move(i, 1)}>↓</button></>}
                    {canCall && isCallable(r) && (
                      <button className="btn btn-sm" disabled={!!busy || !!calling}
                        onClick={() => callEntry(r)}>
                        {calling === r.id ? t('pleaseWait') : t('call')}
                      </button>
                    )}
                    {canCall && isRecallable(r) && (
                      <button className="btn btn-sm btn-outline" disabled={!!busy || !!calling}
                        onClick={() => recallEntry(r)}>
                        {calling === r.id ? t('pleaseWait') : t('recall')}
                      </button>
                    )}
                    {canConsult && r.status === 'waiting' && <button className="btn btn-sm" onClick={() => doAction(r.id, 'start_consultation')}>{t('start')}</button>}
                    {canConsult && r.status === 'in_consultation' && <button className="btn btn-sm" style={{ background: '#2e7d32' }} onClick={() => doAction(r.id, 'complete_consultation')}>{t('complete')}</button>}
                    {canManage && r.status === 'waiting' && <button className="btn btn-sm btn-danger" onClick={() => setCancelTarget(r.id)}>{t('cancel')}</button>}
                    {canAnnounce && r.status === 'called' && (
                      <button className="btn btn-sm btn-outline" disabled={!!busy}
                        onClick={() => announceEntry(r)}>{t('announce')}</button>
                    )}
                    {canRecover && ['waiting', 'called'].includes(r.status) && (
                      <button className="btn btn-sm btn-outline" disabled={!!busy}
                        onClick={() => { setError(''); setNotice(''); setMissedTarget(r); }}>
                        {t('missedTurn')}</button>)}
                    {canRecover && r.status === 'skipped' && (
                      <button className="btn btn-sm btn-outline" disabled={!!busy}
                        onClick={() => { setError(''); setNotice(''); setRecoverTarget(r); }}>
                        {t('recover')}</button>)}
                    {canPrioritise && (
                      <button className="btn btn-sm btn-outline" disabled={!!busy}
                        data-testid="priority-row"
                        onClick={() => { setError(''); setNotice(''); setPriorityTarget(r); }}>
                        {t(priorityToggleKey(r))}</button>)}
                  </div>
                ), label: t('actions') },
              ]}
            />
          </div>
        )}

        {showCi && (
          <Modal title={t('checkIn')} onClose={() => setShowCi(false)}
            footer={<><button className="btn-outline" onClick={() => setShowCi(false)}>{t('cancel')}</button>
              <button className="btn" onClick={checkIn}>{t('checkIn')}</button></>}>
            <div className="form-group"><label>{t('appointments')}</label>
              <select value={ciAppt} onChange={(e) => setCiAppt(e.target.value)}>
                <option value="">{t('select')}...</option>
                {bookable.map((a) => <option key={a.id} value={a.id}>
                  {(a.token_number || a.id.substring(0, 8)) + ' · ' + a.patient_id.substring(0, 8) + ' @' + a.appointment_date}</option>)}
              </select></div>
          </Modal>
        )}

        {showWi && (
          <Modal title={t('walkIn')} onClose={() => setShowWi(false)}
            footer={<><button className="btn-outline" onClick={() => setShowWi(false)}>{t('cancel')}</button>
              <button className="btn" onClick={walkIn}>{t('submit')}</button></>}>
            <div className="form-group"><label>{t('patients')}</label>
              <select value={wiPat} onChange={(e) => setWiPat(e.target.value)}>
                <option value="">{t('select')}...</option>
                {patients.map((p) => <option key={p.id} value={p.id}>{p.name} ({p.mobile})</option>)}
              </select></div>
            {/* MP-10 / BR §25 — the placement policy is the facility's, so it is
                shown, not chosen. Where it is staff placement the operator is
                asked for the position; the server validates the range. */}
            <div className="form-group"><label>{t('placementPolicy')}</label>
              <p className="org-ctx">{t(policyLabelKey(effectivePolicy(placement)))}</p></div>
            {needsPosition(placement) && (
              <div className="form-group"><label>{t('position')} *</label>
                <input type="number" min="1" value={wiPosition}
                  onChange={(e) => setWiPosition(e.target.value)} /></div>
            )}
          </Modal>
        )}

        {missedTarget && (
          <ConfirmDialog title={t('missedTurnTitle')} message={t('missedTurnMsg')}
            onClose={() => setMissedTarget(null)}
            onConfirm={(reason) => markMissedTurn(missedTarget.id, reason)} />
        )}

        {recoverTarget && (
          <Modal title={t('recoverTitle')} onClose={() => setRecoverTarget(null)}
            footer={<><button className="btn-outline" onClick={() => setRecoverTarget(null)}>{t('cancel')}</button>
              <button className="btn"
                disabled={!!busy || (recoverMode === 'position_override' && !recoverReason.trim())}
                onClick={recoverEntry}>{busy ? t('pleaseWait') : t('confirm')}</button></>}>
            <p>{t('recoverMsg')}</p>
            <div className="form-group"><label>{t('recoveryMode')}</label>
              <select value={recoverMode} onChange={(e) => setRecoverMode(e.target.value)}>
                <option value="end_of_queue">{t('endOfQueue')}</option>
                {canReposition && <option value="position_override">{t('atPosition')}...</option>}
              </select></div>
            {recoverMode === 'position_override' && (
              <div className="form-group"><label>{t('position')}</label>
                <select value={recoverPosition} onChange={(e) => setRecoverPosition(e.target.value)}>
                  {Array.from({ length: entries.length + 1 }, (_, n) => n + 1)
                    .map((n) => <option key={n} value={n}>{n}</option>)}
                </select></div>
            )}
            <div className="form-group">
              <label>{t('recoveryReason')}{recoverMode === 'position_override' ? ' *' : ''}</label>
              <input value={recoverReason} onChange={(e) => setRecoverReason(e.target.value)} />
            </div>
            {recoverTarget.token && <p className="org-ctx">{t('token')}: {recoverTarget.token}</p>}
          </Modal>
        )}

        {priorityTarget && (
          <ConfirmDialog title={t(priorityTitleKey(priorityTarget))}
            message={t(priorityMessageKey(priorityTarget))} requireReason
            busy={busy === priorityTarget.id}
            onClose={() => setPriorityTarget(null)}
            onConfirm={(reason) => setPriority(priorityTarget, reason)} />
        )}

        {cancelTarget && (
          <ConfirmDialog title={t('cancelQueueTitle')} message={t('cancelQueueMsg')} requireReason
            onClose={() => setCancelTarget(null)}
            onConfirm={(reason) => { doAction(cancelTarget, 'cancel', reason); setCancelTarget(null); }} />
        )}
      </AppShell>
    </RequireLogin>
  );
}