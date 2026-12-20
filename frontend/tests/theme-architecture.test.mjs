/* Milestone 1 — Theme & Appearance Architecture Test Suite.
 *
 * Verifies:
 *   1. Theme definitions (A–F) and appearance modes (light, dark, system).
 *   2. User-scoped localStorage persistence, global fallback, and user isolation.
 *   3. Subscription listener dispatch and fault isolation.
 *   4. Live preview (`previewTheme`), commit (`applyPreview`), and rollback (`cancelPreview`).
 *   5. System dark mode media query matching (`prefers-color-scheme: dark`).
 *   6. Public display exclusion rule (`/queue-display/*` vs `/queue-displays`).
 *   7. CSS token definitions, dark-mode status/payment badge WCAG AA contrast,
 *      bilingual i18n keys, and `_app.js` / `AppShell.js` / `ThemeSelector.js` contracts.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  THEMES,
  THEME_IDS,
  THEME_MAP,
  APPEARANCE_MODES,
  DEFAULT_THEME,
  DEFAULT_APPEARANCE,
  THEME_STORAGE_KEY,
  APPEARANCE_STORAGE_KEY,
  SYSTEM_DARK_MEDIA_QUERY,
  isValidTheme,
  isValidAppearance,
  isPublicDisplayRoute,
  themeStorageKey,
  appearanceStorageKey,
  getTheme,
  getAppearance,
  getThemeState,
  setTheme,
  setAppearance,
  resetThemeAndAppearance,
  subscribeTheme,
  previewTheme,
  cancelPreview,
  applyPreview,
  isPreviewActive,
  resolveAppearance,
  initTheme,
  stopSystemAppearanceListener,
} from '../lib/theme.js';
import { DICT } from '../lib/i18n.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');

/* ---------- lightweight browser harness for Node `node:test` ---------- */

function createStorage() {
  const map = new Map();
  return {
    getItem(k) {
      return map.has(String(k)) ? map.get(String(k)) : null;
    },
    setItem(k, v) {
      map.set(String(k), String(v));
    },
    removeItem(k) {
      map.delete(String(k));
    },
    clear() {
      map.clear();
    },
    dump() {
      return Object.fromEntries(map.entries());
    },
  };
}

function createMockEnv({ pathname = '/dashboard', systemDark = false, user = null } = {}) {
  const localStorage = createStorage();
  const sessionStorage = createStorage();
  if (user) {
    sessionStorage.setItem('amsdp_user', JSON.stringify(user));
  }

  const attrs = {};
  const documentElement = {
    style: {},
    setAttribute(name, value) {
      attrs[name] = String(value);
    },
    getAttribute(name) {
      return Object.prototype.hasOwnProperty.call(attrs, name) ? attrs[name] : null;
    },
    removeAttribute(name) {
      delete attrs[name];
    },
    hasAttribute(name) {
      return Object.prototype.hasOwnProperty.call(attrs, name);
    },
  };

  let darkMatches = systemDark;
  const mediaListeners = new Set();
  const mql = {
    media: SYSTEM_DARK_MEDIA_QUERY,
    get matches() {
      return darkMatches;
    },
    addEventListener(type, fn) {
      if (type === 'change') mediaListeners.add(fn);
    },
    removeEventListener(type, fn) {
      if (type === 'change') mediaListeners.delete(fn);
    },
  };

  const win = {
    localStorage,
    sessionStorage,
    location: { pathname },
    document: { documentElement },
    matchMedia(query) {
      assert.equal(query, SYSTEM_DARK_MEDIA_QUERY);
      return mql;
    },
  };

  const prevWindow = globalThis.window;
  const prevDocument = globalThis.document;
  globalThis.window = win;
  globalThis.document = win.document;

  return {
    window: win,
    localStorage,
    sessionStorage,
    documentElement,
    attrs,
    setPathname(nextPath) {
      win.location.pathname = nextPath;
    },
    setUser(nextUser) {
      if (nextUser) sessionStorage.setItem('amsdp_user', JSON.stringify(nextUser));
      else sessionStorage.removeItem('amsdp_user');
    },
    setSystemDark(nextDark) {
      darkMatches = Boolean(nextDark);
      mediaListeners.forEach((fn) => fn({ matches: darkMatches }));
    },
    listenerCount() {
      return mediaListeners.size;
    },
    restore() {
      stopSystemAppearanceListener();
      cancelPreview();
      if (prevWindow === undefined) delete globalThis.window;
      else globalThis.window = prevWindow;
      if (prevDocument === undefined) delete globalThis.document;
      else globalThis.document = prevDocument;
    },
  };
}

/* ---------- WCAG contrast helpers ---------- */

function hexToRgb(hex) {
  const s = hex.replace('#', '');
  const full = s.length === 3 ? s.split('').map((c) => c + c).join('') : s;
  return [0, 2, 4].map((i) => parseInt(full.slice(i, i + 2), 16));
}

function luminance([r, g, b]) {
  const ch = (c) => {
    const v = c / 255;
    return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b);
}

function contrastRatio(hexA, hexB) {
  const [hi, lo] = [luminance(hexToRgb(hexA)), luminance(hexToRgb(hexB))].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

/* ==========================================================================
   1. Theme Definitions (A–F) & Appearance Modes
   ========================================================================== */

test('defines all 6 selectable clinical brand themes (A–F) and 3 appearance modes', () => {
  assert.deepEqual(THEME_IDS, ['A', 'B', 'C', 'D', 'E', 'F']);
  assert.deepEqual(APPEARANCE_MODES, ['light', 'dark', 'system']);
  assert.equal(DEFAULT_THEME, 'A');
  assert.equal(DEFAULT_APPEARANCE, 'system');

  const expected = [
    { id: 'A', hex: '#125873', hsl: '197 73% 26%' },
    { id: 'B', hex: '#1d4ed8', hsl: '224 76% 48%' },
    { id: 'C', hex: '#15803d', hsl: '142 72% 29%' },
    { id: 'D', hex: '#4338ca', hsl: '244 58% 51%' },
    { id: 'E', hex: '#be123c', hsl: '345 82% 43%' },
    { id: 'F', hex: '#0891b2', hsl: '192 91% 36%' },
  ];

  assert.equal(THEMES.length, 6);
  for (const exp of expected) {
    const found = THEME_MAP[exp.id];
    assert.ok(found, `Theme ${exp.id} missing from THEME_MAP`);
    assert.equal(found.hex.toLowerCase(), exp.hex);
    assert.equal(found.hsl, exp.hsl);
    assert.equal(isValidTheme(exp.id), true);
  }

  assert.equal(isValidTheme('G'), false);
  assert.equal(isValidTheme(''), false);
  assert.equal(isValidAppearance('light'), true);
  assert.equal(isValidAppearance('dark'), true);
  assert.equal(isValidAppearance('system'), true);
  assert.equal(isValidAppearance('sepia'), false);
});

test('theme selection and appearance selection are completely independent across all combinations', (t) => {
  const env = createMockEnv({ user: { id: 'doc-1' }, systemDark: false });
  t.after(() => env.restore());

  for (const themeId of THEME_IDS) {
    for (const mode of APPEARANCE_MODES) {
      setTheme(themeId);
      setAppearance(mode);
      assert.equal(getTheme(), themeId);
      assert.equal(getAppearance(), mode);
      assert.equal(env.documentElement.getAttribute('data-theme'), themeId);
      assert.equal(env.documentElement.getAttribute('data-appearance'), mode);
    }
  }
});

/* ==========================================================================
   2. Storage Persistence, Fallback & User Isolation
   ========================================================================== */

test('persists user-scoped preferences and isolates staff accounts on a shared workstation', (t) => {
  const env = createMockEnv({ pathname: '/dashboard' });
  t.after(() => env.restore());

  assert.equal(themeStorageKey('user-1'), 'amsdp_theme_user-1');
  assert.equal(appearanceStorageKey('user-1'), 'amsdp_appearance_user-1');
  assert.equal(themeStorageKey(''), THEME_STORAGE_KEY);
  assert.equal(appearanceStorageKey(''), APPEARANCE_STORAGE_KEY);

  // Staff 1 signs in and selects Theme E + dark mode
  env.setUser({ id: 'staff-alpha', role: 'receptionist' });
  setTheme('E');
  setAppearance('dark');

  assert.equal(env.localStorage.getItem('amsdp_theme_staff-alpha'), 'E');
  assert.equal(env.localStorage.getItem('amsdp_appearance_staff-alpha'), 'dark');
  assert.equal(env.localStorage.getItem('amsdp_theme'), null);
  assert.equal(getTheme(), 'E');
  assert.equal(getAppearance(), 'dark');

  // Staff 2 signs in on the same browser: does NOT inherit Staff 1's E/dark
  env.setUser({ id: 'staff-beta', role: 'doctor' });
  initTheme();
  assert.equal(getTheme(), 'A');
  assert.equal(getAppearance(), 'system');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'A');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'system');

  // Staff 2 chooses Theme C + light
  setTheme('C');
  setAppearance('light');
  assert.equal(env.localStorage.getItem('amsdp_theme_staff-beta'), 'C');
  assert.equal(env.localStorage.getItem('amsdp_appearance_staff-beta'), 'light');

  // Switching back to Staff 1 restores E + dark untouched
  env.setUser({ id: 'staff-alpha', role: 'receptionist' });
  initTheme();
  assert.equal(getTheme(), 'E');
  assert.equal(getAppearance(), 'dark');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'E');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'dark');
});

test('falls back to global amsdp_theme and amsdp_appearance when user-scoped keys are absent', (t) => {
  const env = createMockEnv({ pathname: '/dashboard' });
  t.after(() => env.restore());

  env.localStorage.setItem('amsdp_theme', 'D');
  env.localStorage.setItem('amsdp_appearance', 'dark');

  env.setUser({ id: 'new-staff-99' });
  assert.equal(getTheme(), 'D');
  assert.equal(getAppearance(), 'dark');

  // Resetting restores Theme A and System mode for that user even when global fallback exists
  resetThemeAndAppearance();
  assert.equal(getTheme(), 'A');
  assert.equal(getAppearance(), 'system');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'A');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'system');

  // Invalid values are ignored
  setTheme('INVALID');
  setAppearance('INVALID');
  assert.equal(getTheme(), 'A');
  assert.equal(getAppearance(), 'system');
});

/* ==========================================================================
   3. Subscription Listener Dispatch
   ========================================================================== */

test('dispatches state updates to subscribers and isolates faulty listeners', (t) => {
  const env = createMockEnv({ user: { id: 'u-sub' }, systemDark: false });
  t.after(() => env.restore());

  const events = [];
  const unsubBroken = subscribeTheme(() => {
    throw new Error('simulated subscriber error');
  });
  const unsubValid = subscribeTheme((state) => {
    events.push(state);
  });

  setTheme('B');
  setAppearance('dark');
  resetThemeAndAppearance();

  assert.equal(events.length, 3);
  assert.equal(events[0].theme, 'B');
  assert.equal(events[1].appearance, 'dark');
  assert.equal(events[1].resolvedAppearance, 'dark');
  assert.equal(events[2].theme, 'A');
  assert.equal(events[2].appearance, 'system');

  unsubBroken();
  unsubValid();

  setTheme('F');
  assert.equal(events.length, 3, 'unsubscribed listener must not be called again');
});

/* ==========================================================================
   4. Live Preview & Cancellation Rollback
   ========================================================================== */

test('live preview updates DOM immediately without writing storage, rolls back on cancel, and persists on apply', (t) => {
  const env = createMockEnv({ user: { id: 'u-preview' }, systemDark: false });
  t.after(() => env.restore());

  setTheme('A');
  setAppearance('light');

  // User clicks through multiple options inside ThemeSelector
  previewTheme('C', 'light');
  assert.equal(isPreviewActive(), true);
  assert.equal(env.documentElement.getAttribute('data-theme'), 'C');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'light');
  // Storage must still hold committed A / light
  assert.equal(env.localStorage.getItem('amsdp_theme_u-preview'), 'A');
  assert.equal(env.localStorage.getItem('amsdp_appearance_u-preview'), 'light');

  previewTheme('F', 'dark');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'F');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'dark');
  assert.equal(env.localStorage.getItem('amsdp_theme_u-preview'), 'A');

  // Cancel rolls all the way back to original committed A + light
  const rolledBack = cancelPreview();
  assert.equal(isPreviewActive(), false);
  assert.equal(rolledBack.theme, 'A');
  assert.equal(rolledBack.appearance, 'light');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'A');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'light');

  // Preview again and commit with applyPreview()
  previewTheme('D', 'dark');
  const committed = applyPreview();
  assert.equal(isPreviewActive(), false);
  assert.equal(committed.theme, 'D');
  assert.equal(committed.appearance, 'dark');
  assert.equal(getTheme(), 'D');
  assert.equal(getAppearance(), 'dark');
  assert.equal(env.localStorage.getItem('amsdp_theme_u-preview'), 'D');
  assert.equal(env.localStorage.getItem('amsdp_appearance_u-preview'), 'dark');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'D');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'dark');
});

/* ==========================================================================
   5. System Dark Mode Media Matching
   ========================================================================== */

test('tracks OS prefers-color-scheme: dark automatically when appearance is system', (t) => {
  const env = createMockEnv({ user: { id: 'u-sys' }, systemDark: false });
  t.after(() => env.restore());

  setTheme('B');
  setAppearance('system');
  initTheme();

  assert.equal(resolveAppearance('system'), 'light');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'system');
  assert.equal(env.documentElement.getAttribute('data-resolved-appearance'), 'light');
  assert.equal(env.documentElement.style.colorScheme, 'light');

  const updates = [];
  const unsub = subscribeTheme((s) => updates.push(s));

  // Flip OS preference to dark
  env.setSystemDark(true);
  assert.equal(resolveAppearance('system'), 'dark');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'system');
  assert.equal(env.documentElement.getAttribute('data-resolved-appearance'), 'dark');
  assert.equal(env.documentElement.style.colorScheme, 'dark');
  assert.equal(updates.length, 1);
  assert.equal(updates[0].resolvedAppearance, 'dark');

  // Explicit light mode ignores OS dark mode
  setAppearance('light');
  assert.equal(getThemeState().resolvedAppearance, 'light');
  assert.equal(env.documentElement.getAttribute('data-resolved-appearance'), 'light');

  unsub();
});

/* ==========================================================================
   6. Public Display Exclusion Rule (`/queue-display/*`)
   ========================================================================== */

test('strictly isolates public queue displays (/queue-display/*) from staff theme and dark mode', (t) => {
  assert.equal(isPublicDisplayRoute('/queue-display'), true);
  assert.equal(isPublicDisplayRoute('/queue-display/dhaka-clinic/uttara'), true);
  assert.equal(isPublicDisplayRoute('/queue-display/[org]/[branch]'), true);
  assert.equal(isPublicDisplayRoute('/queue-display/org1/br1?display=lobby&lang=bn'), true);

  // Staff admin page `/queue-displays` is NOT a public TV board!
  assert.equal(isPublicDisplayRoute('/queue-displays'), false);
  assert.equal(isPublicDisplayRoute('/dashboard'), false);
  assert.equal(isPublicDisplayRoute('/queue'), false);
  assert.equal(isPublicDisplayRoute('/login'), false);

  const env = createMockEnv({
    pathname: '/dashboard',
    user: { id: 'staff-tv-check', role: 'org_admin' },
    systemDark: true,
  });
  t.after(() => env.restore());

  // Staff sets Crimson Theme E + Dark mode on /dashboard
  setTheme('E');
  setAppearance('dark');
  assert.equal(env.documentElement.getAttribute('data-theme'), 'E');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'dark');

  // Same browser opens public waiting-room TV `/queue-display/org-1/main`
  env.setPathname('/queue-display/org-1/main');
  initTheme({ pathname: '/queue-display/org-1/main' });

  assert.equal(env.documentElement.getAttribute('data-theme'), null,
    'public queue display must not inherit data-theme');
  assert.equal(env.documentElement.getAttribute('data-appearance'), null,
    'public queue display must not inherit data-appearance');
  assert.equal(env.documentElement.getAttribute('data-resolved-appearance'), null);
  assert.equal(env.documentElement.style.colorScheme, '');

  // Navigating back to /queue-displays (staff admin) restores staff's Theme E + dark
  env.setPathname('/queue-displays');
  initTheme({ pathname: '/queue-displays' });
  assert.equal(env.documentElement.getAttribute('data-theme'), 'E');
  assert.equal(env.documentElement.getAttribute('data-appearance'), 'dark');
});

/* ==========================================================================
   7. Stylesheet, Badge Contrast, Bilingual i18n & Component Integration
   ========================================================================== */

test('tokens.css defines all 6 themes, dark mode surfaces, dark sidebar canvas, and accessible status/payment badges', () => {
  const css = fs.readFileSync(path.join(FE, 'styles', 'tokens.css'), 'utf8');

  for (const id of ['A', 'B', 'C', 'D', 'E', 'F']) {
    assert.ok(css.includes(`[data-theme="${id}"]`), `missing [data-theme="${id}"] in tokens.css`);
  }
  assert.ok(css.includes('[data-appearance="dark"]'), 'missing [data-appearance="dark"]');
  assert.ok(css.includes('@media (prefers-color-scheme: dark)'), 'missing prefers-color-scheme media query');
  assert.ok(css.includes('[data-appearance="system"]'), 'missing [data-appearance="system"]');

  // Required dark mode surface/text/border/sidebar tokens
  for (const tokenSnippet of [
    '222 47% 11%', '#0f172a',
    '222 47% 15%', '#1e293b',
    '210 40% 98%', '#f8fafc',
    '215 20% 65%', '#94a3b8',
    '215 16% 47%', '#64748b',
    '217 33% 24%', '#334155',
    '#09111e', '#0a1628',
  ]) {
    assert.ok(css.includes(tokenSnippet), `expected dark token ${tokenSnippet} in tokens.css`);
  }

  // Required appointment status and payment badge classes + WCAG AA >= 4.5:1 verification
  const badgeClasses = [
    'st-scheduled', 'st-confirmed', 'st-waiting',
    'st-in-consultation', 'st-missed', 'st-cancelled',
    'pay-paid', 'pay-unpaid', 'pay-advance', 'pay-due',
  ];

  for (const cls of badgeClasses) {
    const lightMatch = new RegExp(`\\.${cls}\\s*\\{\\s*background:\\s*(#[0-9a-fA-F]{6});\\s*color:\\s*(#[0-9a-fA-F]{6})`).exec(css);
    assert.ok(lightMatch, `missing light badge rule for .${cls}`);
    const lightRatio = contrastRatio(lightMatch[1], lightMatch[2]);
    assert.ok(lightRatio >= 4.5, `.${cls} light contrast ${lightRatio.toFixed(2)}:1 is below 4.5:1`);

    const darkMatch = new RegExp(`\\[data-appearance="dark"\\] \\.${cls}\\s*\\{\\s*background:\\s*(#[0-9a-fA-F]{6});\\s*color:\\s*(#[0-9a-fA-F]{6})`).exec(css);
    assert.ok(darkMatch, `missing dark badge rule for .${cls}`);
    const darkRatio = contrastRatio(darkMatch[1], darkMatch[2]);
    assert.ok(darkRatio >= 4.5, `.${cls} dark contrast ${darkRatio.toFixed(2)}:1 is below 4.5:1`);
  }
});

test('ThemeSelector, AppShell, _app.js, and i18n dictionary are completely wired in English and Bengali', () => {
  const requiredKeys = [
    'themeBtn', 'themeBtnLabel', 'themeModalTitle', 'themeModalDesc',
    'themeSectionBrand', 'themeSectionAppearance', 'themePreviewActive',
    'themeNameA', 'themeNameB', 'themeNameC', 'themeNameD', 'themeNameE', 'themeNameF',
    'themeDescA', 'themeDescB', 'themeDescC', 'themeDescD', 'themeDescE', 'themeDescF',
    'appearanceLight', 'appearanceDark', 'appearanceSystem',
    'themeApply', 'themeCancel', 'themeResetDefault', 'themeCloseDialog',
  ];

  for (const key of requiredKeys) {
    assert.ok(DICT.bn[key], `missing Bangla key: ${key}`);
    assert.ok(DICT.en[key], `missing English key: ${key}`);
    assert.notEqual(DICT.bn[key], DICT.en[key], `${key} must be translated in Bangla`);
  }

  const appSrc = fs.readFileSync(path.join(FE, 'pages', '_app.js'), 'utf8');
  assert.match(appSrc, /initTheme/);

  const shellSrc = fs.readFileSync(path.join(FE, 'components', 'AppShell.js'), 'utf8');
  assert.match(shellSrc, /ThemeSelector/);
  assert.match(shellSrc, /data-testid="theme-settings-trigger"/);

  const selectorSrc = fs.readFileSync(path.join(FE, 'components', 'ui', 'ThemeSelector.js'), 'utf8');
  assert.match(selectorSrc, /import Dialog from '\.\/Dialog'/);
  assert.match(selectorSrc, /previewTheme/);
  assert.match(selectorSrc, /applyPreview/);
  assert.match(selectorSrc, /cancelPreview/);
  assert.match(selectorSrc, /resetThemeAndAppearance/);
});
