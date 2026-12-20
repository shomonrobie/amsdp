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

const SECTION_MAP = {
  '/dashboard': 'ops',
  '/appointments': 'ops',
  '/queue': 'ops',
  '/queue-history': 'ops',
  '/patients': 'ops',
  '/scheduling': 'clinical',
  '/doctors': 'clinical',
  '/schedules': 'clinical',
  '/schedule-blocks': 'clinical',
  '/schedule-requests': 'clinical',
  '/facilities': 'facility',
  '/branches': 'facility',
  '/queue-settings': 'facility',
  '/queue-displays': 'facility',
  '/voice-packs': 'facility',
  '/doctor-mobile-policy': 'facility',
  '/doctor-directory-settings': 'facility',
  '/staff': 'admin',
  '/notifications': 'admin',
  '/reports': 'admin',
  '/audit': 'admin',
  '/orgs': 'admin',
  '/auth-config': 'admin',
};

const NAV = [
  { href: '/dashboard', perm: '*', key: 'dash' },
  { href: '/orgs', perms: ['org.manage'], key: 'org' },
  // DR-SCOPE-01: branch administration is reached through the capabilities that
  // manage or read branches and staff — **not** through `queue.view`.  Including
  // `queue.view` here put "Branches" in a doctor's and an assistant's menu, which
  // is how a branch-creation form appeared in a doctor's interface.  A page is
  // still not a boundary: `/api/v1/branches` requires `branch.manage` and the
  // page's own create control asks for the same capability.
  { href: '/branches', perms: ['branch.manage', 'branch.read', 'staff.read'], key: 'branches' },
  { href: '/facilities', perms: ['facility.read'], key: 'facilities' },
  { href: '/patients', perms: ['patient.read', 'patient.create'], key: 'patients' },
  { href: '/doctors', perms: ['doctor.*', 'patient.read'], key: 'doctors' },
  { href: '/staff', perms: ['staff.manage'], key: 'staff' },
  // WPA-1 F-2.3 (VS-01 criterion 1) — the timetable pages follow the capability
  // their reads now declare.  `queue.view` used to be an entry point here, which
  // is how a page listing every doctor's timetable (and every leave block's
  // reason) appeared in an assistant's menu: a queue read is not a schedule read,
  // and the API refuses one without `schedule.read`.  The front desk keeps both
  // pages through `schedule.read`; a doctor keeps them directly.
  { href: '/schedules', perms: ['schedule.*', 'schedule.read'], key: 'schedules' },
  // AMSDP-SCHED-MULTI-DIM-01 — the *authoring* workspace, beside the occupancy
  // view rather than inside it (owner decision D-7).  Entry follows the two
  // capabilities the page's requests need: `schedule.manage` for the
  // administrative roles and the narrow `schedule.session.create` for the front
  // desk (D-1).  A hidden entry is still not a boundary — the API decides.
  { href: '/scheduling', perms: ['schedule.manage', 'schedule.session.create'], key: 'scheduling' },
  // MP-16 / W4.2 — a schedule's blocked periods. Readable by anyone who can read
  // the schedule; creating and cancelling need `schedule.manage`, which the screen
  // states and the API enforces.
  { href: '/schedule-blocks', perms: ['schedule.*', 'schedule.read'], key: 'blockedPeriods' },
  // DR-WORK-04 — leave and schedule-change requests. A doctor files their own;
  // an administrator decides. Entry follows the two *acts* the page performs:
  // filing (`schedule.request`, held by a doctor) and deciding (`schedule.*`,
  // held by the administrative roles). It deliberately no longer follows the bare
  // `schedule.read` the front desk now holds for booking — reading a schedule to
  // book into it is not reviewing colleagues' leave requests, so the review queue
  // stays administrative (WPA-1 F-2.3).
  { href: '/schedule-requests', perms: ['schedule.*', 'schedule.request'], key: 'scheduleRequests' },
  { href: '/appointments', perms: ['appointment.read', 'appointment.create'], key: 'appointments' },
  { href: '/queue', perms: ['queue.view'], key: 'queue' },
  // MP-24 / W3.1 — queue history had a page but no way in. Same capability as the
  // live queue: a history read is a queue read.
  { href: '/queue-history', perms: ['queue.view'], key: 'queueHistory' },
  // MP-10 / W4.1 — the facility's walk-in placement policy. Readable by anyone who
  // may see the queue (the queue form has to know whether to ask for a position);
  // the screen itself disables the controls without `org.manage`.
  { href: '/queue-settings', perms: ['queue.view', 'org.manage'], key: 'queueSettings' },
  // MP-17 / W4.3 — the doctor mobile-number duplicate policy. Readable by whoever
  // registers doctors (`doctor.manage`, which the GET requires); only a platform
  // administrator may change it, which the screen states and the PATCH enforces.
  { href: '/doctor-mobile-policy', perms: ['doctor.manage', 'org.manage'], key: 'doctorMobilePolicy' },
  // P-DRS-3 (owner decision, 2026-12-02) — what a signed-in doctor sees in the
  // doctor directory: their own profile (default) or their own branch, read-only.
  // Organization-wide, so it sits with the other `org.manage` settings; the
  // route enforces the same capability, and the doctor service enforces the mode.
  { href: '/doctor-directory-settings', perms: ['org.manage'], key: 'doctorDirectorySettings' },
  { href: '/reports', perms: ['appointment.read'], key: 'reports' },
  { href: '/queue-displays', perms: ['queue.display.manage'], key: 'queueDisplays' },
  { href: '/voice-packs', perms: ['org.read'], key: 'voicePacks' },
  { href: '/notifications', perms: ['org.manage'], key: 'notifications' },
  { href: '/audit', perms: ['audit.read'], key: 'audit' },
  // POB-42 — tenant authentication configuration, AMSDP Admin only
  // (`platform.admin`). The tenant's read-only view lives on the staff-roles
  // page; this entry opens the only write plane there is.
  { href: '/auth-config', perms: ['platform.admin'], key: 'authConfig' },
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
      <div className="sidebar-brand">
        <div className="brand-logo-mark">A</div>
        <span className="brand-text">{tIn(locale, 'app')}</span>
      </div>
      {SECTIONS.map((sec) => {
        const secItems = nav.filter((n) => (SECTION_MAP[n.href] || 'ops') === sec.id);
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
            <div className="user-profile-badge">
              <div className="user-avatar">
                {String((user.display_name || user.username || user.role || 'DR')).slice(0, 2).toUpperCase()}
              </div>
              <span>{user.display_name || user.username || user.role} ({user.role})</span>
            </div>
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
