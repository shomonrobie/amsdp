import React from 'react';
import AppShell from '../components/AppShell';
import Modal from '../components/ui/Modal';
import { RequireLogin } from '../components/ui/Alert';
import { can } from '../lib/auth';
import { getLocale, t } from '../lib/i18n';
import { ORG_TYPE_DEFAULT, orgTypeLabel, orgTypeOptions } from '../lib/organization';
export async function getServerSideProps(){return{props:{}}}

function usr(){try{if(typeof window==='undefined')return{};return JSON.parse(sessionStorage.getItem('amsdp_user')||'{}')}catch(e){return{}}}
const BLANK={name:'',code:'',address:'',facility_type:ORG_TYPE_DEFAULT,status:'active'};
export default function Orgs(){
  const[items,setItems]=React.useState([]);const[loading,setLoading]=React.useState(true);const[err,setErr]=React.useState('');
  const[showForm,setShowForm]=React.useState(false);const[f,setF]=React.useState(BLANK);
  // VS-02: the profile — including the organisation *type* — is editable on its own
  // audited endpoint (`PATCH /api/v1/orgs/{org_id}`, `org.manage`).  Create and edit
  // reuse one form shape so a field cannot exist in one and be silently dropped by
  // the other.
  const[edit,setEdit]=React.useState(null);
  const u=usr();const h={'Authorization':'Bearer '+(typeof window!=='undefined'?sessionStorage.getItem('amsdp_token')||'':'')};
  const locale=getLocale();
  // POB-29: provisioning a tenant is platform-level (`platform.admin`); editing an
  // existing one is the tenant administrator's (`org.manage`).  Two capabilities,
  // two buttons — the server refuses each independently.
  const canCreate=can('platform.admin',u);
  const canEdit=can('org.manage',u);
  const load=()=>{fetch('/api/v1/orgs',{headers:h}).then(r=>r.ok?r.json():[]).then(d=>{setItems(Array.isArray(d)?d:[]);setLoading(false)}).catch(e=>{setErr(String(e));setLoading(false)})};
  React.useEffect(load,[]);
  const create=async()=>{
    // The profile only: organisation settings have their own audited endpoints, and
    // `POST /api/v1/orgs` refuses a `config` blob rather than opening an unaudited
    // second write path (VS-02 P4 — stored here, activated later).
    const r=await fetch('/api/v1/orgs',{method:'POST',headers:{'Content-Type':'application/json',...h},body:JSON.stringify({name:f.name,code:f.code,address:f.address,facility_type:f.facility_type})});
    if(r.ok){setShowForm(false);setF(BLANK);setErr('');load();}else setErr(t('createFailed'));
  };
  const save=async()=>{
    const r=await fetch('/api/v1/orgs/'+edit.id,{method:'PATCH',headers:{'Content-Type':'application/json',...h},body:JSON.stringify({name:f.name,address:f.address,facility_type:f.facility_type,status:f.status})});
    if(r.ok){setEdit(null);setF(BLANK);setErr('');load();}else setErr(t('saveFailed'));
  };
  const openEdit=(o)=>{setEdit(o);setF({name:o.name||'',code:o.code||'',address:o.address||'',facility_type:o.facility_type||ORG_TYPE_DEFAULT,status:o.status||'active'})};
  if(!u.id)return null;
  if(loading)return<div className='loading'>{t('loading')}</div>;
  const options=orgTypeOptions(locale);

  return(<RequireLogin><AppShell active="/orgs" breadcrumbs={[{ label: t('orgT') }]}><div>
    <div className='flex justify-between mb-2'><h1 className='page-title'>{t('orgT')}</h1>
      {canCreate&&<button className='btn' onClick={()=>{setF(BLANK);setShowForm(true)}}>{t('orgCr')}</button>}</div>
    {err&&<div className='error'>{err}</div>}
    {items.length===0?<div className='empty'>{t('orgNa')}</div>:
    <div className='table-wrap'><table><thead><tr><th>{t('orgN')}</th><th>{t('orgC')}</th><th>{t('orgTy')}</th><th>{t('orgS')}</th><th>{t('orgA')}</th>{canEdit&&<th>{t('actions')}</th>}</tr></thead><tbody>
      {items.map(o=><tr key={o.id}><td>{o.name}</td><td>{o.code}</td><td data-testid="org-type">{orgTypeLabel(o.facility_type,locale)}</td><td><span className={'badge '+(o.status==='active'?'badge-active':'badge-inactive')}>{o.status==='active'?t('orgStatusActive'):t('orgStatusInactive')}</span></td><td>{o.address}</td>{canEdit&&<td><button className='btn-outline' onClick={()=>openEdit(o)}>{t('orgE')}</button></td>}</tr>)}
    </tbody></table></div>}
    {showForm && (
      <Modal
        title={t('orgCr')}
        onClose={() => setShowForm(false)}
        footer={
          <div className='form-actions'>
            <button type='button' className='btn-outline' onClick={() => setShowForm(false)}>{t('cancel')}</button>
            <button type='button' className='btn' onClick={create}>{t('save')}</button>
          </div>
        }
      >
        <div className='form-group'><label>{t('orgN')}</label><input value={f.name} onChange={e=>setF({...f,name:e.target.value})}/></div>
        <div className='form-group'><label>{t('orgC')}</label><input value={f.code} onChange={e=>setF({...f,code:e.target.value})}/></div>
        <div className='form-group'><label>{t('orgTy')}</label>
          <select value={f.facility_type} onChange={e=>setF({...f,facility_type:e.target.value})}>
            {options.map(o=><option key={o.value} value={o.value}>{o.label}</option>)}
          </select></div>
        <div className='form-group'><label>{t('orgA')}</label><input value={f.address} onChange={e=>setF({...f,address:e.target.value})}/></div>
      </Modal>
    )}
    {edit && (
      <Modal
        title={t('orgE')}
        onClose={() => setEdit(null)}
        footer={
          <div className='form-actions'>
            <button type='button' className='btn-outline' onClick={() => setEdit(null)}>{t('cancel')}</button>
            <button type='button' className='btn' onClick={save}>{t('save')}</button>
          </div>
        }
      >
        <div className='form-group'><label>{t('orgN')}</label><input value={f.name} onChange={e=>setF({...f,name:e.target.value})}/></div>
        <div className='form-group'><label>{t('orgTy')}</label>
          <select value={f.facility_type} onChange={e=>setF({...f,facility_type:e.target.value})}>
            {options.map(o=><option key={o.value} value={o.value}>{o.label}</option>)}
          </select></div>
        <div className='form-group'><label>{t('orgS')}</label>
          <select value={f.status} onChange={e=>setF({...f,status:e.target.value})}>
            <option value='active'>{t('orgStatusActive')}</option><option value='inactive'>{t('orgStatusInactive')}</option>
          </select></div>
        <div className='form-group'><label>{t('orgA')}</label><input value={f.address} onChange={e=>setF({...f,address:e.target.value})}/></div>
      </Modal>
    )}
  </div></AppShell></RequireLogin>);
}
