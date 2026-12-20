/* Patients — the organization's patient directory (BR §6, §10).
 *
 * DR-SCOPE-01 turned this screen from "fetch 50 rows and search by hand" into a
 * paged, sorted, filtered **server** read: every control here is a query
 * parameter, and the server applies it after the tenant scope (BR §6.1) and the
 * doctor scope (BR §7.4/§8.5, so a doctor sees only their own patients).  The
 * decisions live in `lib/patients/table.js` and are asserted by
 * `tests/doctor-scope-ui.test.mjs`; this file is the markup that uses them.
 */
import React from 'react';
import AppShell from '../components/AppShell';
import BanglaNameSense from '../components/BanglaNameSense';
import PatientHistoryPanel from '../components/PatientHistoryPanel';
import Modal from '../components/ui/Modal';
import { RequireLogin, ErrorAlert } from '../components/ui/Alert';
import { can } from '../lib/auth';
import { t } from '../lib/i18n';
import { historyPath } from '../lib/patients/history';
import {
  PATIENT_PAGE_SIZES, ariaSort, pageWindow, patientQuery, stepPage, toggleSort,
} from '../lib/patients/table';

function ageCell(p) {
  if (p.age_source === 'dob' && p.age_from_dob != null) return p.age_from_dob + ' (' + t('patDobHint') + ')';
  if (p.age_source === 'reported' && p.age != null) return p.age + ' (' + t('patRpt') + ')';
  return '-';
}

function usr() {
  try {
    if (typeof window === 'undefined') return {};
    return JSON.parse(sessionStorage.getItem('amsdp_user') || '{}');
  } catch (e) { return {}; }
}

const EMPTY_FORM = { name: '', mobile: '', sex: 'male', address: '', date_of_birth: '', age: '' };

export default function Patients() {
  const u = usr();
  const [rows, setRows] = React.useState([]);
  const [pager, setPager] = React.useState(pageWindow({}, PATIENT_PAGE_SIZES[0]));
  const [loading, setLoading] = React.useState(true);
  const [err, setErr] = React.useState('');
  const [query, setQuery] = React.useState('');
  const [name, setName] = React.useState('');
  const [mobile, setMobile] = React.useState('');
  const [sort, setSortState] = React.useState({ sort: 'created', order: 'desc' });
  const [page, setPage] = React.useState(1);
  const [limit, setLimit] = React.useState(PATIENT_PAGE_SIZES[0]);
  const [showReg, setShowReg] = React.useState(false);
  const [f, setF] = React.useState(EMPTY_FORM);
  const [dupes, setDupes] = React.useState([]);
  const [refresh, setRefresh] = React.useState(0);
  // DR-WORK-01: one patient's appointment history, opened from a row. The
  // server applies the branch and doctor scope; an out-of-scope patient is a
  // 404 and is reported as unavailable, never as "no appointments".
  const [history, setHistory] = React.useState(null);
  const [historyLoading, setHistoryLoading] = React.useState(false);
  const [historyError, setHistoryError] = React.useState('');

  const canRegister = can('patient.create', u);
  const h={'Authorization':'Bearer '+(typeof window!=='undefined'?sessionStorage.getItem('amsdp_token')||'':'')};

  const openHistory = (patientId) => {
    if (!patientId) return;
    setHistory(null); setHistoryError(''); setHistoryLoading(true);
    fetch(historyPath(patientId), { headers: h })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(t('permissionDenied')))))
      .then((d) => { setHistory(d); setHistoryLoading(false); })
      .catch(() => {
        setHistoryError(t('permissionDenied'));
        setHistoryLoading(false);
      });
  };

  React.useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    let live = true;
    setLoading(true);
    setErr('');
    const qs = patientQuery({ q: query, name, mobile, sort: sort.sort, order: sort.order, page, limit });
    fetch('/api/v1/patients' + qs, { headers: h })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(t('searchFailed')))))
      .then((d) => {
        if (!live) return;
        setRows(Array.isArray(d.items) ? d.items : []);
        setPager(pageWindow(d, limit));
        setLoading(false);
      })
      .catch(() => { if (live) { setErr(t('searchFailed')); setLoading(false); } });
    return () => { live = false; };
  }, [query, name, mobile, sort.sort, sort.order, page, limit, refresh]);

  const submitSearch = (e) => {
    if (e) e.preventDefault();
    setPage(1);
    setRefresh((n) => n + 1);
  };

  const onSort = (field) => { setSortState((cur) => toggleSort(cur, field)); setPage(1); };

  const register = async () => {
    const payload={...f};
    if(!payload.date_of_birth)delete payload.date_of_birth;
    if(payload.age===''||payload.age==null)delete payload.age;
    const r=await fetch('/api/v1/patients',{method:'POST',headers:{'Content-Type':'application/json',...h},body:JSON.stringify(payload)});
    if (r.ok) {
      const d = await r.json();
      setDupes(d.duplicates||[]);
      setShowReg(false);
      setF(EMPTY_FORM);
      setRefresh((n) => n + 1);
    } else setErr(t('registerFailed'));
  };

  const header = (field, labelKey) => (
    <th aria-sort={ariaSort(sort, field)}>
      <button type="button" onClick={() => onSort(field)}
        style={{ background: 'none', border: 0, padding: 0, cursor: 'pointer', fontWeight: 600 }}>
        {t(labelKey)}{sort.sort === field ? (sort.order === 'asc' ? ' ▲' : ' ▼') : ''}
      </button>
    </th>
  );

  if(!u.id)return null;
  return (
    <RequireLogin>
      <AppShell active="/patients" breadcrumbs={[{ label: t('patT') }]}>
        <div>
          <div className="flex justify-between mb-2">
            <h1 className="page-title">{t('patT')}</h1>
            {canRegister && <button className="btn" onClick={() => setShowReg(true)}>{t('patRg')}</button>}
          </div>

          <form className="flex mb-2 flex-wrap" onSubmit={submitSearch}>
            <input placeholder={t('patQ')} aria-label={t('patQ')} value={query}
              onChange={(e) => setQuery(e.target.value)} />
            <input placeholder={t('patFilterName')} aria-label={t('patFilterName')} value={name}
              onChange={(e) => setName(e.target.value)} style={{ marginLeft: '0.5rem' }} />
            <input placeholder={t('patFilterMobile')} aria-label={t('patFilterMobile')} value={mobile}
              onChange={(e) => setMobile(e.target.value)} style={{ marginLeft: '0.5rem' }} />
            <button className="btn" type="submit" style={{ marginLeft: '0.5rem', width: 'auto' }}>{t('patSr')}</button>
            <label style={{ marginLeft: '0.5rem', fontSize: '0.8rem' }}>
              {t('patRows')}{' '}
              <select value={limit} onChange={(e) => { setLimit(Number(e.target.value)); setPage(1); }}>
                {PATIENT_PAGE_SIZES.map((n) => <option key={n} value={n}>{n}</option>)}
              </select>
            </label>
          </form>

          {err && <ErrorAlert>{err}</ErrorAlert>}
          {dupes.length > 0 && <div className="error">{t('patDup')}: {dupes.map((d) => d.name).join(', ')}</div>}

          <p className="org-ctx" role="status">
            {t('patShowing')} {pager.from}–{pager.to} / {pager.total}
          </p>

          {loading ? <div className="loading">{t('loading')}</div>
            : rows.length === 0 ? <div className="empty">{t('patNa')}</div>
              : (
                <table>
                  <thead>
                    <tr>
                      {header('name', 'patN')}
                      {header('mobile', 'patM')}
                      <th>{t('patAge')}</th>
                      <th>{t('patS')}</th>
                      <th>{t('patA')}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((p) => (
                      <tr key={p.id}>
                        <td>
                          <button type="button" onClick={() => openHistory(p.id)}
                            style={{ background: 'none', border: 0, padding: 0, cursor: 'pointer', fontWeight: 600 }}>
                            {p.name}
                          </button>
                        </td>
                        <td>{p.mobile}</td><td>{ageCell(p)}</td>
                        <td>{p.sex || '-'}</td><td>{p.address || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}

          <div className="flex items-center mt-2" style={{ gap: 8 }}>
            <button className="btn-outline" type="button" disabled={!pager.hasPrev}
              onClick={() => setPage(stepPage(pager, -1))}>{t('patPrev')}</button>
            <span role="status">{t('patPageOf')} {pager.page} {t('patOf')} {Math.max(pager.pages, 1)}</span>
            <button className="btn-outline" type="button" disabled={!pager.hasNext}
              onClick={() => setPage(stepPage(pager, 1))}>{t('patNext')}</button>
          </div>



          {showReg && (
            <Modal
              title={t('patRg')}
              onClose={() => setShowReg(false)}
              footer={
                <div className='form-actions'>
                  <button type='button' className='btn-outline' onClick={() => setShowReg(false)}>{t('cancel')}</button>
                  <button type='button' className='btn' onClick={register}>{t('save')}</button>
                </div>
              }
            >
              <div className='form-group'><BanglaNameSense id='patient-name' name='name' label={t('patN')} required value={f.name} onChange={v=>setF({...f,name:v})} labels={{count:t('patSg')}} /></div>
              <div className='form-group'><label>{t('patM')}*</label><input value={f.mobile} onChange={e=>setF({...f,mobile:e.target.value})}/></div>
              <div className='form-group'><label>{t('patS')}</label><select value={f.sex} onChange={e=>setF({...f,sex:e.target.value})}><option value='male'>{t('male')}</option><option value='female'>{t('female')}</option></select></div>
              <div className='form-group'><label>{t('patA')}</label><input value={f.address} onChange={e=>setF({...f,address:e.target.value})}/></div>
              <div className='form-group'><label>{t('patDob')}</label><input type='date' value={f.date_of_birth} onChange={e=>setF({...f,date_of_birth:e.target.value})}/></div>
              <div className='form-group'><label>{t('patAge')} <small>({t('patRpt')})</small></label><input type='number' min='0' max='150' value={f.age} onChange={e=>setF({...f,age:e.target.value})}/></div>
            </Modal>
          )}

          {/* DR-WORK-01: previous and upcoming appointments for the patient
              whose name was activated — read through the work-list route, which
              applies the same doctor/branch scope as the directory. */}
          <PatientHistoryPanel payload={history} error={historyError}
            loading={historyLoading}
            onClose={() => { setHistory(null); setHistoryError(''); }} />
        </div>
      </AppShell>
    </RequireLogin>
  );
}
