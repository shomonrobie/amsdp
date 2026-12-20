/* AppShell — shared application shell: sidebar, header, breadcrumbs.
   Role-aware nav; responsive drawer on mobile; branch-context selector. */
import { useState, useEffect } from 'react';
import { Palette } from 'lucide-react';
import { getUser, signOut, getActiveBranch, setActiveBranch, apiFetch, can } from '../lib/auth';
import { tIn, setLocale } from '../lib/i18n';
import { useLocale } from '../lib/use-locale';
import { publicT } from '../lib/public/content';
import { initTheme } from '../lib/theme';
import ThemeSelector from './ui/ThemeSelector';
import {
  BRANCH_SWITCH_PATH, PERMITTED_BRANCHES_PATH,
  activeBranchId, branchIsOperating, branchLabel, branchState, defaultBranchId,
  switchPayload,
} from '../lib/branch/context';

const SECTIONS = [
  { id: 'ops', key: 'navOperations' },
  { id: 'clinical', key: 'navClinical' },
  { id: 'facility', key: 'navFacility' },
  { id: 'admin', key: 'navAdmin' },
];

const NAV = [
  // Operations
  { href: '/dashboard', perm: '*', key: 'dash', section: 'ops' },
  { href: '/appointments', perms: ['appointment.read', 'appointment.create'], key: 'appointments', section: 'ops' },
  { href: '/queue', perms: ['queue.view'], key: 'queue', section: 'ops' },
  { href: '/queue-history', perms: ['queue.view'], key: 'queueHistory', section: 'ops' },
  { href: '/patients', perms: ['patient.read', 'patient.create'], key: 'patients', section: 'ops' },

  // Clinical & Practice
  // AMSDP-SCHED-MULTI-DIM-01 — the authoring workspace
  { href: '/scheduling', perms: ['schedule.manage', 'schedule.session.create'], key: 'scheduling', section: 'clinical' },
  { href: '/doctors', perms: ['doctor.*', 'patient.read'], key: 'doctors', section: 'clinical' },
  { href: '/schedules', perms: ['schedule.*', 'schedule.read'], key: 'schedules', section: 'clinical' },
  { href: '/schedule-blocks', perms: ['schedule.*', 'schedule.read'], key: 'blockedPeriods', section: 'clinical' },
  { href: '/schedule-requests', perms: ['schedule.*', 'schedule.request'], key: 'scheduleRequests', section: 'clinical' },

  // Facility Configuration
  { href: '/facilities', perms: ['facility.read'], key: 'facilities', section: 'facility' },
  { href: '/branches', perms: ['branch.manage', 'branch.read', 'staff.read'], key: 'branches', section: 'facility' },
  { href: '/queue-settings', perms: ['queue.view', 'org.manage'], key: 'queueSettings', section: 'facility' },
  { href: '/queue-displays', perms: ['queue.display.manage'], key: 'queueDisplays', section: 'facility' },
  { href: '/voice-packs', perms: ['org.read'], key: 'voicePacks', section: 'facility' },
  { href: '/doctor-mobile-policy', perms: ['doctor.manage', 'org.manage'], key: 'doctorMobilePolicy', section: 'facility' },
  { href: '/doctor-directory-settings', perms: ['org.manage'], key: 'doctorDirectorySettings', section: 'facility' },

  // Administration
  { href: '/staff', perms: ['staff.manage'], key: 'staff', section: 'admin' },
  { href: '/notifications', perms: ['org.manage'], key: 'notifications', section: 'admin' },
  { href: '/reports', perms: ['appointment.read'], key: 'reports', section: 'admin' },
  { href: '/audit', perms: ['audit.read'], key: 'audit', section: 'admin' },
  { href: '/orgs', perms: ['org.manage'], key: 'org', section: 'admin' },
  { href: '/auth-config', perms: ['platform.admin'], key: 'authConfig', section: 'admin' },
];

/**
 * Nav visibility is a convenience, not an authorization boundary: every page and
 * every endpoint checks the capability again server-side.  Hiding an entry the
 * role cannot read keeps the menu honest (a receptionist sees Facilities but not
 * Staff), and a role that reaches a page by URL still gets the server's answer.
 */
function visible(user, item) {
  if (!user.role) return false;
  if (item.perm === '*') return true;
  return (item.perms || []).some((p) => can(p));
}

export default function AppShell({ active, breadcrumbs = [], children }) {
  // The session and the preferred locale live in sessionStorage, which the server
  // cannot see.  Reading them during render made the first client pass disagree
  // with the server HTML, so React threw the server tree away (error #418 →
  // #423) and the shell flashed empty.  The session is read once after mount instead:
  // server HTML and the first client render now agree, and the shell fills in.
  const [user, setUser] = useState({});
  /* O-P3A6-22 — the locale is a subscription, not a copy.  The shell kept its own
     state, so a switch re-rendered the navigation and left the page below it in the
     old language until the operator navigated.  `useLocale()` reads the one store
     every screen renders from, so one switch updates all of them. */
  const locale = useLocale();
  const [drawer, setDrawer] = useState(false);
  const [themeOpen, setThemeOpen] = useState(false);
  const [branches, setBranches] = useState([]);
  const [branchesLoaded, setBranchesLoaded] = useState(false);
  const [retiredBranch, setRetiredBranch] = useState(false);
  const [activeBranch, setAB] = useState('');
  const [branchErr, setBranchErr] = useState('');
  const [switching, setSwitching] = useState(false);

  useEffect(() => {
    const session = getUser();
    setUser(session);
    if (session.id) {
      setAB(getActiveBranch());
      initTheme({ userId: session.id });
    }
  }, []);

  /**
   * DR-WORK-03 — the picker's options come from the server, and choosing one is a
   * server act: `POST /api/v1/staff/session/branch` re-validates the branch
   * against the permitted set and re-issues the token, which every read then
   * scopes from.  The page reload is what makes every screen re-read that token;
   * nothing is switched in the browser alone.
   */
  async function switchToBranch(branchId, isDefault) {
    if (!branchId) return;
    setSwitching(true);
    setBranchErr('');
    try {
      const data = await apiFetch(BRANCH_SWITCH_PATH, {
        method: 'POST', body: JSON.stringify(switchPayload(branchId)),
      });
      if (data && data.token) sessionStorage.setItem('amsdp_token', data.token);
      const chosen = (data && data.active_branch_id) || branchId;
      setActiveBranch(chosen);
      setAB(chosen);
      window.location.reload();
    } catch (e) {
      setBranchErr(String((e && (e.body || e.message)) || e) || tIn(locale, 'branchSwitchFailed'));
      if (isDefault) setActiveBranch('');
    } finally {
      setSwitching(false);
    }
  }

  useEffect(() => {
    if (!user.id) return;
    apiFetch(PERMITTED_BRANCHES_PATH)
      .then((d) => {
        const list = Array.isArray(d) ? d : [];
        setBranches(list);
        setBranchesLoaded(true);
        // A saved branch is honoured only while it is still permitted; the branch
        // the staff record holds wins next, because that is the branch a freshly
        // issued token carries.  Neither is an authorization decision — every
        // read is scoped by the token server-side.
        const current = activeBranchId(list, getActiveBranch(), (getUser() || {}).branch_id);
        // D-PICK-1 (Product Owner approval, 2026-12-06) — a branch can be retired
        // while a session still holds it.  When the branch this session carries is
        // **not** in the permitted set, ask the server whether that is because it
        // was retired (a `status` the row still reports) or for some other reason
        // (unknown, or another tenant's — then this says nothing).  Only a retired
        // row produces the explicit-selection notice; the session's branch is never
        // switched for the user, and no token is re-issued here.
        const sessionBranch = String(getActiveBranch() || '');
        const offered = list.map((row) => String((row && row.id) || ''));
        if (sessionBranch && offered.indexOf(sessionBranch) === -1) {
          apiFetch('/api/v1/branches/' + encodeURIComponent(sessionBranch))
            .then((row) => {
              if (branchIsOperating(row)) return;
              setRetiredBranch(true);
              // Display only: the header must not claim a branch the token does not
              // hold while the notice asks for a real choice.  Clearing the saved
              // value changes no scope — the token still decides every read.
              setActiveBranch('');
              setAB('');
            })
            .catch(() => { /* unknown or refused: not a retirement claim */ });
        }
        if (current) {
          setActiveBranch(current);
          setAB(current);
          return;
        }
        if (!list.length) {
          setActiveBranch('');
          setAB('');
          return;
        }
        // Assigned to a branch, but the staff record holds none: a **doctor**
        // takes the server-offered default (primary, else first) through the
        // audited switch endpoint once.  Organization-wide roles are deliberately
        // left alone — their default is the whole organization, and narrowing it
        // here would silently change what their dashboard reports.  If the switch
        // is refused the shell says so; no screen pretends to be somewhere else.
        if ((getUser() || {}).role !== 'doctor') return;
        switchToBranch(defaultBranchId(list), true);
      })
      .catch(() => { setBranches([]); setBranchesLoaded(true); });
  }, [user.id]);

  const switchBranch = (e) => { switchToBranch(e.target.value, false); };

  const toggleLocale = () => { setLocale(locale === 'bn' ? 'en' : 'bn'); };
  const nav = NAV.filter((n) => visible(user, n));
  const chosen = branches.find((b) => b.id === activeBranch) || {};
  const activeBranchName = chosen.name || '';
  // O-DPICK1-4 — the operator is shown the code beside the name, in the closed
  // control, its tooltip and the single-branch label, because a branch name is not
  // unique and the header is the one place that says which branch a session is in.
  const activeBranchLabel = branchLabel(chosen);
  const state = branchState(branches);

  const sidebar = (
    <div className="app-sidebar">
      <div className="brand">{tIn(locale, 'app')}</div>
      {SECTIONS.map((sec) => {
        const secItems = nav.filter((n) => n.section === sec.id);
        if (!secItems.length) return null;
        return (
          <div key={sec.id} className="nav-group">
            <div className="nav-section-title">{tIn(locale, sec.key)}</div>
            {secItems.map((n) => (
              <a
                key={n.href}
                href={n.href}
                className={active === n.href ? 'active' : ''}
                onClick={() => setDrawer(false)}
              >
                {tIn(locale, n.key)}
              </a>
            ))}
          </div>
        );
      })}
    </div>
  );

  return (
    <div className="app-root">
      {drawer && <div className="drawer-backdrop" onClick={() => setDrawer(false)} />}
      {drawer && <div className="drawer">{sidebar}</div>}
      <aside className="sidebar-desktop">{sidebar}</aside>
      <div className="content">
        <header className="header">
          <button className="btn-outline menu-btn" onClick={() => setDrawer(true)} aria-label={tIn(locale, 'menuLabel')}>☰</button>
          <nav className="crumbs" aria-label={tIn(locale, 'breadcrumbLabel')}>
            {breadcrumbs.map((b, i) => (
              <span key={i}>{i > 0 && <span className="crumb-sep">/</span>}
                {b.href ? <a href={b.href}>{b.label}</a> : <strong>{b.label}</strong>}</span>
            ))}
          </nav>
          <div className="user-info">
            <span>{user.display_name} ({user.role})</span>
            {/* DR-WORK-03 — the picker is offered only when the principal may
                work in more than one branch, and its options are exactly the
                branches the server said they are assigned to.  One branch: the
                name is shown, nothing is selectable.  None: that is said plainly
                rather than defaulting to the organization. */}
            {state === 'multi' && (
              <>
                <label className="branch-select-label">{tIn(locale, 'branch')}:</label>
                <select
                  className="branch-select"
                  aria-label={tIn(locale, 'branch')}
                  data-testid="branch-picker"
                  value={activeBranch || ''}
                  onChange={switchBranch}
                  disabled={switching}
                  title={activeBranchLabel}>
                  {branches.map((b) => (
                    <option key={b.id} value={b.id}>{branchLabel(b)}</option>
                  ))}
                </select>
                <a href="/branch-overview" className="btn-outline btn-sm" data-testid="branch-overview-link">
                  {tIn(locale, 'branchOverview')}</a>
              </>
            )}
            {state === 'single' && (activeBranchLabel || activeBranchName) && (
              <span className="org-ctx" data-testid="branch-single">
                {activeBranchLabel || activeBranchName}</span>
            )}
            {retiredBranch && branchesLoaded && (
              <span className="org-ctx" data-testid="branch-retired">
                {tIn(locale, 'branchRetired')}</span>
            )}
            {!retiredBranch && state === 'none' && branchesLoaded && user.id && (
              <span className="org-ctx" data-testid="branch-none">{tIn(locale, 'branchNone')}</span>
            )}
            {branchErr && <span className="org-ctx" data-testid="branch-error">{branchErr}</span>}
            {user.organization_id && <span className="org-ctx">{user.organization_id}</span>}
            <button
              type="button"
              className="btn-outline btn-sm"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}
              onClick={() => setThemeOpen(true)}
              aria-label={tIn(locale, 'themeBtnLabel')}
              title={tIn(locale, 'themeBtnLabel')}
              data-testid="theme-settings-trigger"
            >
              <Palette aria-hidden="true" size={14} />
              <span>{tIn(locale, 'themeBtn')}</span>
            </button>
            <a href="/" onClick={(e) => { e.preventDefault(); toggleLocale(); }}>
              {locale === 'bn' ? 'English' : 'বাংলা'}</a>
            <a href={'/public?lang=' + locale} className="org-ctx">{publicT(locale, 'pubHome')}</a>
            <a href="#" className="btn btn-sm btn-danger" onClick={(e) => { e.preventDefault(); signOut(); }}>
              {tIn(locale, 'logout')}</a>
          </div>
        </header>
        <main className="main">{children}</main>
      </div>
      <ThemeSelector open={themeOpen} onClose={() => setThemeOpen(false)} />
    </div>
  );
}
