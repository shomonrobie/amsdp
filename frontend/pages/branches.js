import React from 'react';
import AppShell from '../components/AppShell';
import Modal from '../components/ui/Modal';
import { RequireLogin } from '../components/ui/Alert';
import { can, canManageBranch, isOrganizationWide } from '../lib/auth';
import { t } from '../lib/i18n';

function usr(){try{if(typeof window==='undefined')return{};return JSON.parse(sessionStorage.getItem('amsdp_user')||'{}')}catch(e){return{}}}
export default function Branches(){
  const[items,setItems]=React.useState([]);const[loading,setLoading]=React.useState(true);const[err,setErr]=React.useState('');
  const[showForm,setShowForm]=React.useState(false);const[f,setF]=React.useState({name:'',code:'',address:'',phone:''});
  const u=usr();const h={'Authorization':'Bearer '+(typeof window!=='undefined'?sessionStorage.getItem('amsdp_token')||'':'')};
  // DR-SCOPE-01: branch creation is an administrative act (`branch.manage`), and
  // the button used to appear for **every** role except the platform
  // administrator — the condition was literally `u.role !== 'super_admin'`, i.e.
  // inverted *and* unaware of the capability.  That is how a doctor was offered a
  // branch-creation form the server would refuse.  The server still refuses it
  // (`POST /api/v1/branches` requires `branch.manage` **and** an
  // organization-wide caller); this only stops the screen from offering an
  // action that cannot succeed.
  //
  // D-PO-VS02-01 / `POB-32` (2026-12-13): `branch_admin` now holds
  // `branch.manage`, and creation is the one branch act that cannot be confined
  // to a branch — the server therefore additionally requires an
  // organization-wide principal.  The button asks the same two questions, or a
  // branch administrator is offered a form whose request always fails.
  const canCreate = can('branch.manage', u) && isOrganizationWide(u);
  // VS-02 criterion 4: deactivation is a *status change*, never a delete, and the
  // management screen is the one place a retired branch must stay visible — the
  // catalogue it reads is unfiltered, so it can be restored.  Retire and restore
  // are the same audited endpoint, offered in whichever direction the row is in;
  // neither changes the row's identity, so staff and history keep resolving.
  //
  // `POB-32`: the capability is now held by a branch-scoped role as well, so the
  // buttons are also gated by scope — an organization-wide caller manages every
  // row, a branch administrator only the branch in its session.  The server
  // enforces the same rule (`require_branch_access` → non-disclosing 404), so a
  // stale session can still lose the race; this only keeps the screen honest.
  const manageable = b => canManageBranch(u, b);
  const hasManageable = items.some(manageable);
  const load=()=>{const oid=u.organization_id;if(!oid){setItems([]);setLoading(false);return;}
    fetch('/api/v1/orgs/'+oid+'/branches',{headers:h}).then(r=>r.ok?r.json():[]).then(d=>{setItems(Array.isArray(d)?d:[]);setLoading(false)}).catch(e=>{setErr(String(e));setLoading(false)})};
  React.useEffect(load,[]);
  const setStatus=async(b,status)=>{
    const r=await fetch('/api/v1/branches/'+b.id,{method:'PATCH',headers:{'Content-Type':'application/json',...h},body:JSON.stringify({status})});
    if(r.ok){setErr('');load();}else setErr(t('saveFailed'));
  };
  const create=async()=>{
    const r=await fetch('/api/v1/branches',{method:'POST',headers:{'Content-Type':'application/json',...h},body:JSON.stringify({...f,organization_id:u.organization_id})});
    if(r.ok){const d=await r.json();setItems([...items,d]);setShowForm(false);setF({name:'',code:'',address:'',phone:''});}else setErr(t('createFailed'));
  };
  if(!u.id)return null;
  if(loading)return<div className='loading'>{t('loading')}</div>;
  return(<RequireLogin><AppShell active="/branches" breadcrumbs={[{ label: t('brnT') }]}><div>
    <div className='flex justify-between mb-2'><h1 className='page-title'>{t('brnT')}</h1>
      {canCreate&&<button className='btn' onClick={()=>setShowForm(true)}>{t('brnCr')}</button>}</div>
    {err&&<div className='error'>{err}</div>}
    {items.length===0?<div className='empty'>{t('brnNa')}</div>:
    <div className='table-wrap'><table><thead><tr><th>{t('brnN')}</th><th>{t('brnC')}</th><th>{t('brnS')}</th><th>{t('brnA')}</th><th>{t('brnP')}</th>{hasManageable&&<th>{t('actions')}</th>}</tr></thead><tbody>
      {items.map(b=><tr key={b.id}><td>{b.name}</td><td>{b.code}</td><td><span className={'badge '+(b.status==='active'?'badge-active':'badge-inactive')}>{b.status}</span></td><td>{b.address}</td><td>{b.phone||'-'}</td>
        {hasManageable&&<td>{manageable(b)&&(b.status==='inactive'
          ?<button className='btn-outline' onClick={()=>setStatus(b,'active')}>{t('brnRestore')}</button>
          :<button className='btn-outline' onClick={()=>setStatus(b,'inactive')}>{t('brnRetire')}</button>)}</td>}</tr>)}
    </tbody></table></div>}
    {showForm && (
      <Modal
        title={t('brnCr')}
        onClose={() => setShowForm(false)}
        footer={
          <div className='form-actions'>
            <button type='button' className='btn-outline' onClick={() => setShowForm(false)}>{t('cancel')}</button>
            <button type='button' className='btn' onClick={create}>{t('save')}</button>
          </div>
        }
      >
        <div className='form-group'><label>{t('brnN')}</label><input value={f.name} onChange={e=>setF({...f,name:e.target.value})}/></div>
        <div className='form-group'><label>{t('brnC')}</label><input value={f.code} onChange={e=>setF({...f,code:e.target.value})}/></div>
        <div className='form-group'><label>{t('brnA')}</label><input value={f.address} onChange={e=>setF({...f,address:e.target.value})}/></div>
        <div className='form-group'><label>{t('brnP')}</label><input value={f.phone} onChange={e=>setF({...f,phone:e.target.value})}/></div>
      </Modal>
    )}
  </div></AppShell></RequireLogin>);
}
