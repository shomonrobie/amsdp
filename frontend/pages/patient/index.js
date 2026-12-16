import React from 'react';
import { setLocale, tIn } from '../../lib/i18n';
import useLocale from '../../lib/use-locale';

/* VS-09 — patient self-service, mobile-first and bilingual.
 *
 * The server is the authority for every rule: login is fail-closed while the
 * SMS OTP channel is unconfigured, discovery only lists the token's
 * organisation, availability comes from the shared slot calculation, and a
 * booking is made through the same write path as a staff booking.  This page
 * mirrors those outcomes and never invents a successful login or booking.
 */

function todayPlus(days) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
}

export default function PatientSelfService() {
  const locale = useLocale();
  const L = (key) => tIn(locale, key);
  const [token, setToken] = React.useState('');
  const [orgId, setOrgId] = React.useState('');
  const [mobile, setMobile] = React.useState('');
  const [password, setPassword] = React.useState('');
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [doctors, setDoctors] = React.useState([]);
  const [query, setQuery] = React.useState('');
  const [date, setDate] = React.useState(todayPlus(1));
  const [selectedDoctor, setSelectedDoctor] = React.useState('');
  const [availability, setAvailability] = React.useState([]);
  const [appointments, setAppointments] = React.useState([]);
  const [cancelReason, setCancelReason] = React.useState({});

  const authHeaders = React.useCallback(() => (
    token ? { Authorization: `Bearer ${token}` } : {}
  ), [token]);

  const loadDoctors = React.useCallback(async (q = '') => {
    if (!token) return;
    const url = '/api/v1/self/doctors' + (q ? `?q=${encodeURIComponent(q)}` : '');
    const r = await fetch(url, { headers: authHeaders() });
    if (!r.ok) throw new Error('doctors');
    const body = await r.json();
    setDoctors(body.items || []);
  }, [token, authHeaders]);

  const loadAppointments = React.useCallback(async () => {
    if (!token) return;
    const r = await fetch('/api/v1/self/appointments', { headers: authHeaders() });
    if (!r.ok) throw new Error('appointments');
    const body = await r.json();
    setAppointments(body.items || []);
  }, [token, authHeaders]);

  const loadAvailability = React.useCallback(async (doctorId, day) => {
    if (!token || !doctorId) { setAvailability([]); return; }
    const r = await fetch(
      `/api/v1/self/doctors/${encodeURIComponent(doctorId)}/availability?date=${encodeURIComponent(day)}`,
      { headers: authHeaders() });
    if (!r.ok) throw new Error('availability');
    const body = await r.json();
    setAvailability(body.branches || []);
  }, [token, authHeaders]);

  React.useEffect(() => {
    try {
      const saved = sessionStorage.getItem('patient_token');
      if (saved) setToken(saved);
      const savedOrg = sessionStorage.getItem('patient_org');
      if (savedOrg) setOrgId(savedOrg);
    } catch (e) { /* storage unavailable */ }
  }, []);

  React.useEffect(() => {
    if (!token) return undefined;
    let cancelled = false;
    Promise.all([loadDoctors(query), loadAppointments()])
      .catch(() => { if (!cancelled) setError(L('patientFailed')); });
    return () => { cancelled = true; };
  }, [token, loadDoctors, loadAppointments, query]);

  React.useEffect(() => {
    if (!token || !selectedDoctor) { setAvailability([]); return undefined; }
    let cancelled = false;
    loadAvailability(selectedDoctor, date).catch(() => {
      if (!cancelled) setError(L('patientFailed'));
    });
    return () => { cancelled = true; };
  }, [token, selectedDoctor, date, loadAvailability]);

  async function signIn(e) {
    e.preventDefault();
    setError('');
    setNotice('');
    setBusy(true);
    try {
      const r = await fetch('/api/v1/self/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ organization_id: orgId.trim(), mobile: mobile.trim(), password }),
      });
      const body = await r.json().catch(() => ({}));
      const minted = body.access_token || body.token || '';
      if (r.ok && minted) {
        setToken(minted);
        try {
          sessionStorage.setItem('patient_token', minted);
          sessionStorage.setItem('patient_org', orgId.trim());
        } catch (err) { /* ignore */ }
        return;
      }
      if (r.status === 503 || r.status === 403) setError(L('patientLoginUnavailable'));
      else setError(L('patientFailed'));
    } catch (err) {
      setError(L('patientFailed'));
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    setToken('');
    try { sessionStorage.removeItem('patient_token'); } catch (e) { /* ignore */ }
    setDoctors([]);
    setAppointments([]);
    setAvailability([]);
    setSelectedDoctor('');
    setNotice('');
    setError('');
  }

  async function book(doctorId, branchId, startTime) {
    setError('');
    setNotice('');
    setBusy(true);
    try {
      const r = await fetch('/api/v1/self/appointments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({
          doctor_id: doctorId, branch_id: branchId,
          appointment_date: date, start_time: startTime,
        }),
      });
      if (!r.ok) throw new Error('book');
      setNotice(L('patientBooked'));
      await Promise.all([loadAppointments(), loadAvailability(doctorId, date)]);
    } catch (err) {
      setError(L('patientFailed'));
    } finally {
      setBusy(false);
    }
  }

  async function cancel(appointmentId) {
    setError('');
    setNotice('');
    setBusy(true);
    try {
      const r = await fetch(`/api/v1/self/appointments/${encodeURIComponent(appointmentId)}/cancel`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ reason: (cancelReason[appointmentId] || '').trim() }),
      });
      if (!r.ok) {
        if (r.status === 403) setError(L('patientCancelPolicyText'));
        else setError(L('patientFailed'));
        return;
      }
      setNotice(L('patientCancelled'));
      await Promise.all([loadAppointments(),
                         selectedDoctor ? loadAvailability(selectedDoctor, date) : Promise.resolve()]);
    } catch (err) {
      setError(L('patientFailed'));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-4 py-6 text-base">
      <header className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold">{L('patientTitle')}</h1>
          <p className="mt-1 text-sm opacity-80">{L('patientIntro')}</p>
        </div>
        <div className="flex items-center gap-2" role="group" aria-label={L('patientLanguage')}>
          <button type="button" className="min-h-[44px] rounded border px-3"
                  onClick={() => setLocale('bn')} aria-pressed={locale === 'bn'}>{L('langBangla')}</button>
          <button type="button" className="min-h-[44px] rounded border px-3"
                  onClick={() => setLocale('en')} aria-pressed={locale === 'en'}>{L('langEnglish')}</button>
        </div>
      </header>

      {error && <p role="alert" className="mb-3 rounded border border-red-600 p-3 text-red-700">{error}</p>}
      {notice && <p role="status" aria-live="polite" className="mb-3 rounded border border-green-700 p-3 text-green-800">{notice}</p>}

      {!token ? (
        <section className="rounded border p-4" aria-labelledby="patient-login-heading">
          <h2 id="patient-login-heading" className="text-lg font-semibold">{L('patientLogin')}</h2>
          <p className="mt-1 text-sm opacity-80">{L('patientLoginHint')}</p>
          <form className="mt-4 grid gap-3" onSubmit={signIn}>
            <label className="grid gap-1">
              <span>{L('patientOrganization')}</span>
              <input className="min-h-[44px] rounded border px-3" value={orgId}
                     onChange={(e) => setOrgId(e.target.value)} required autoComplete="organization" />
            </label>
            <label className="grid gap-1">
              <span>{L('patientMobile')}</span>
              <input className="min-h-[44px] rounded border px-3" value={mobile}
                     onChange={(e) => setMobile(e.target.value)} required inputMode="tel" autoComplete="tel" />
            </label>
            <label className="grid gap-1">
              <span>{L('patientPassword')}</span>
              <input className="min-h-[44px] rounded border px-3" type="password" value={password}
                     onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" />
            </label>
            <button type="submit" disabled={busy}
                    className="min-h-[44px] rounded bg-blue-700 px-4 text-white disabled:opacity-50">
              {busy ? L('patientLoading') : L('patientSignIn')}
            </button>
          </form>
        </section>
      ) : (
        <div className="grid gap-6">
          <div className="flex justify-end">
            <button type="button" className="min-h-[44px] rounded border px-3" onClick={signOut}>
              {L('patientSignOut')}
            </button>
          </div>
          <section className="rounded border p-4" aria-labelledby="patient-doctors-heading">
            <h2 id="patient-doctors-heading" className="text-lg font-semibold">{L('patientDoctors')}</h2>
            <label className="mt-3 grid gap-1">
              <span>{L('patientSearchDoctors')}</span>
              <input className="min-h-[44px] rounded border px-3" value={query}
                     onChange={(e) => setQuery(e.target.value)} />
            </label>
            {doctors.length === 0 ? (
              <p className="mt-3 text-sm opacity-80">{L('patientNoDoctors')}</p>
            ) : (
              <div className="mt-3 grid gap-3">
                {doctors.map((doctor) => (
                  <article key={doctor.id} className="rounded border p-3">
                    <h3 className="font-semibold">{doctor.name}</h3>
                    <p className="text-sm">{doctor.speciality} {doctor.qualification}</p>
                    {doctor.consultation_fee != null && (
                      <p className="text-sm">{L('patientFee')}: {doctor.consultation_fee}</p>
                    )}
                    <div className="mt-2 grid gap-1 text-sm">
                      {(doctor.branches || []).map((branch) => (
                        <span key={branch.id}>{L('patientBranch')}: {branch.name}</span>
                      ))}
                    </div>
                    <button type="button" className="mt-3 min-h-[44px] rounded border px-3"
                            onClick={() => setSelectedDoctor(doctor.id)}
                            aria-pressed={selectedDoctor === doctor.id}>
                      {L('patientAvailability')}
                    </button>
                  </article>
                ))}
              </div>
            )}
          </section>

          {selectedDoctor && (
            <section className="rounded border p-4" aria-labelledby="patient-slots-heading">
              <h2 id="patient-slots-heading" className="text-lg font-semibold">{L('patientAvailability')}</h2>
              <p className="mt-1 text-sm opacity-80">{L('patientBookHint')}</p>
              <label className="mt-3 grid gap-1">
                <span>{L('patientDate')}</span>
                <input type="date" className="min-h-[44px] rounded border px-3" value={date}
                       onChange={(e) => setDate(e.target.value)} />
              </label>
              {availability.length === 0 ? (
                <p className="mt-3 text-sm opacity-80">{L('patientNoSlots')}</p>
              ) : (
                availability.map((branch) => (
                  <div key={branch.branch_id} className="mt-3">
                    <h3 className="font-semibold">{branch.branch_name}</h3>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {(branch.slots || []).map((slot) => (
                        <button key={`${branch.branch_id}-${slot.start_time}`} type="button"
                                disabled={busy}
                                aria-label={L('patientBook') + ' ' + slot.start_time}
                                className="min-h-[44px] rounded border px-3 disabled:opacity-50"
                                onClick={() => book(selectedDoctor, branch.branch_id, slot.start_time)}>
                          {slot.start_time} ({slot.available})
                        </button>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </section>
          )}
          <section className="rounded border p-4" aria-labelledby="patient-appointments-heading">
            <h2 id="patient-appointments-heading" className="text-lg font-semibold">{L('patientAppointments')}</h2>
            <p className="mt-1 text-sm opacity-80">
              <strong>{L('patientCancelPolicy')}:</strong> {L('patientCancelPolicyText')}
            </p>
            {appointments.length === 0 ? (
              <p className="mt-3 text-sm opacity-80">{L('patientNoAppointments')}</p>
            ) : (
              <div className="mt-3 grid gap-3">
                {appointments.map((appt) => (
                  <article key={appt.id} className="rounded border p-3">
                    <p className="font-semibold">{appt.appointment_date} · {appt.start_time}</p>
                    <p className="text-sm">{L('patientStatus')}: {appt.status}</p>
                    <p className="text-sm">{appt.location_label || appt.branch_id}</p>
                    {appt.cancellable && (
                      <div className="mt-2 grid gap-2">
                        <label className="grid gap-1">
                          <span>{L('patientCancelReason')}</span>
                          <input className="min-h-[44px] rounded border px-3"
                                 placeholder={L('patientReasonPlaceholder')}
                                 value={cancelReason[appt.id] || ''}
                                 onChange={(e) => setCancelReason({
                                   ...cancelReason, [appt.id]: e.target.value,
                                 })} />
                        </label>
                        <button type="button" disabled={busy}
                                className="min-h-[44px] rounded border px-3 disabled:opacity-50"
                                onClick={() => cancel(appt.id)}>
                          {L('patientCancel')}
                        </button>
                      </div>
                    )}
                  </article>
                ))}
              </div>
            )}
          </section>


        </div>
      )}
    </main>
  );
}

