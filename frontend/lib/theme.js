/* ---------------------------------------------------------------------------
 * AMSDP Theme & Appearance Architecture (Milestone 1).
 *
 * Responsibilities:
 *   1. Six selectable brand themes (A–F) and three independent appearance
 *      modes (`light`, `dark`, `system`), producing 12 distinct combinations
 *      plus automatic OS dark-mode tracking.
 *   2. User-scoped `localStorage` persistence (`amsdp_theme_${userId}`,
 *      `amsdp_appearance_${userId}`) falling back to `amsdp_theme` and
 *      `amsdp_appearance`, with zero backend or database changes.
 *   3. In-memory subscription bus (`subscribeTheme`, `getTheme`,
 *      `getAppearance`, `setTheme`, `setAppearance`, `resetThemeAndAppearance`).
 *   4. Live preview (`previewTheme`, `cancelPreview`, `applyPreview`) that
 *      updates `document.documentElement` immediately without writing storage
 *      until committed, rolling back cleanly on cancel.
 *   5. System `prefers-color-scheme: dark` media query listener.
 *   6. Strict public-display isolation: routes matching `/queue-display/*`
 *      never inherit a staff operator's personal theme or dark-mode setting.
 * --------------------------------------------------------------------------- */

export const DEFAULT_THEME = 'A';
export const DEFAULT_APPEARANCE = 'system';

export const THEME_STORAGE_KEY = 'amsdp_theme';
export const APPEARANCE_STORAGE_KEY = 'amsdp_appearance';
export const SYSTEM_DARK_MEDIA_QUERY = '(prefers-color-scheme: dark)';

export const THEMES = Object.freeze([
  Object.freeze({
    id: 'A',
    name: 'Modern Healthcare Teal',
    hex: '#125873',
    hsl: '197 73% 26%',
    hoverHex: '#0d4257',
    accentHex: '#e1f0f6',
    darkHex: '#38bdf8',
    nameKey: 'themeNameA',
    descKey: 'themeDescA',
  }),
  Object.freeze({
    id: 'B',
    name: 'Contemporary Blue',
    hex: '#1d4ed8',
    hsl: '224 76% 48%',
    hoverHex: '#1e40af',
    accentHex: '#dbeafe',
    darkHex: '#60a5fa',
    nameKey: 'themeNameB',
    descKey: 'themeDescB',
  }),
  Object.freeze({
    id: 'C',
    name: 'Calm Clinical Green',
    hex: '#15803d',
    hsl: '142 72% 29%',
    hoverHex: '#166534',
    accentHex: '#dcfce7',
    darkHex: '#4ade80',
    nameKey: 'themeNameC',
    descKey: 'themeDescC',
  }),
  Object.freeze({
    id: 'D',
    name: 'Premium Indigo / Slate',
    hex: '#4338ca',
    hsl: '244 58% 51%',
    hoverHex: '#3730a3',
    accentHex: '#e0e7ff',
    darkHex: '#818cf8',
    nameKey: 'themeNameD',
    descKey: 'themeDescD',
  }),
  Object.freeze({
    id: 'E',
    name: 'Warm Rose / Health Crimson',
    hex: '#be123c',
    hsl: '345 82% 43%',
    hoverHex: '#9f1239',
    accentHex: '#ffe4e6',
    darkHex: '#fb7185',
    nameKey: 'themeNameE',
    descKey: 'themeDescE',
  }),
  Object.freeze({
    id: 'F',
    name: 'Modern Slate / Nordic Cyan',
    hex: '#0891b2',
    hsl: '192 91% 36%',
    hoverHex: '#0e7490',
    accentHex: '#cffafe',
    darkHex: '#22d3ee',
    nameKey: 'themeNameF',
    descKey: 'themeDescF',
  }),
]);

export const THEME_IDS = Object.freeze(THEMES.map((item) => item.id));

export const THEME_MAP = Object.freeze(
  THEMES.reduce((acc, item) => {
    acc[item.id] = item;
    return acc;
  }, {}),
);

export const APPEARANCE_MODES = Object.freeze(['light', 'dark', 'system']);

/* ---------- validation & routing helpers ---------- */

export function isValidTheme(value) {
  return typeof value === 'string' && THEME_IDS.includes(value);
}

export function isValidAppearance(value) {
  return typeof value === 'string' && APPEARANCE_MODES.includes(value);
}

export function normaliseTheme(value) {
  return isValidTheme(value) ? value : null;
}

export function normaliseAppearance(value) {
  return isValidAppearance(value) ? value : null;
}

/**
 * Returns true when the given pathname belongs to a public waiting-room queue
 * display (`/queue-display` or `/queue-display/*`).
 *
 * Note: `/queue-displays` is the authenticated staff administration screen and
 * deliberately returns `false` so staff keep their personal preferences there.
 */
export function isPublicDisplayRoute(pathname) {
  const raw = typeof pathname === 'string'
    ? pathname
    : getCurrentPathname();
  if (!raw) return false;
  const clean = String(raw).split(/[?#]/)[0];
  return clean === '/queue-display' || clean.startsWith('/queue-display/');
}

/* ---------- safe browser environment access ---------- */

function getWin() {
  return typeof window !== 'undefined' ? window : null;
}

function getDocElement() {
  if (typeof document !== 'undefined' && document && document.documentElement) {
    return document.documentElement;
  }
  const win = getWin();
  if (win && win.document && win.document.documentElement) {
    return win.document.documentElement;
  }
  return null;
}

function getCurrentPathname() {
  const win = getWin();
  if (win && win.location && typeof win.location.pathname === 'string') {
    return win.location.pathname;
  }
  return '';
}

function getStore(kind) {
  const win = getWin();
  try {
    if (win && win[kind]) return win[kind];
  } catch (e) { /* blocked storage */ }
  try {
    if (kind === 'localStorage' && typeof localStorage !== 'undefined') return localStorage;
    if (kind === 'sessionStorage' && typeof sessionStorage !== 'undefined') return sessionStorage;
  } catch (e) { /* blocked storage */ }
  return null;
}

function storageRead(kind, key) {
  const store = getStore(kind);
  if (!store || typeof store.getItem !== 'function') return null;
  try {
    return store.getItem(key);
  } catch (e) {
    return null;
  }
}

function storageWrite(kind, key, value) {
  const store = getStore(kind);
  if (!store || typeof store.setItem !== 'function') return false;
  try {
    store.setItem(key, value);
    return true;
  } catch (e) {
    return false;
  }
}

function readSessionUserId() {
  const raw = storageRead('sessionStorage', 'amsdp_user');
  if (!raw) return '';
  try {
    const parsed = JSON.parse(raw);
    return parsed && parsed.id != null ? String(parsed.id).trim() : '';
  } catch (e) {
    return '';
  }
}

function resolveScope(optionsOrUserId) {
  if (typeof optionsOrUserId === 'string' || typeof optionsOrUserId === 'number') {
    return {
      userId: String(optionsOrUserId).trim(),
      pathname: getCurrentPathname(),
    };
  }
  if (optionsOrUserId && typeof optionsOrUserId === 'object') {
    const hasExplicitUser = Object.prototype.hasOwnProperty.call(optionsOrUserId, 'userId');
    const uid = hasExplicitUser
      ? (optionsOrUserId.userId != null ? String(optionsOrUserId.userId).trim() : '')
      : readSessionUserId();
    const pathname = typeof optionsOrUserId.pathname === 'string'
      ? optionsOrUserId.pathname
      : getCurrentPathname();
    return { userId: uid, pathname };
  }
  return {
    userId: readSessionUserId(),
    pathname: getCurrentPathname(),
  };
}

export function themeStorageKey(userId) {
  const uid = userId != null ? String(userId).trim() : '';
  return uid ? `${THEME_STORAGE_KEY}_${uid}` : THEME_STORAGE_KEY;
}

export function appearanceStorageKey(userId) {
  const uid = userId != null ? String(userId).trim() : '';
  return uid ? `${APPEARANCE_STORAGE_KEY}_${uid}` : APPEARANCE_STORAGE_KEY;
}

/* ---------- OS system dark-mode detection & media listener ---------- */

export function prefersSystemDark() {
  const win = getWin();
  if (!win || typeof win.matchMedia !== 'function') return false;
  try {
    const mql = win.matchMedia(SYSTEM_DARK_MEDIA_QUERY);
    return !!(mql && mql.matches);
  } catch (e) {
    return false;
  }
}

export function resolveAppearance(appearance = DEFAULT_APPEARANCE) {
  const mode = normaliseAppearance(appearance) || DEFAULT_APPEARANCE;
  if (mode === 'dark') return 'dark';
  if (mode === 'light') return 'light';
  return prefersSystemDark() ? 'dark' : 'light';
}

/* ---------- in-memory subscription & live preview state ---------- */

const themeListeners = new Set();
let previewBaseline = null;
let previewDraft = null;
let detachSystemMedia = null;

export function subscribeTheme(listener) {
  if (typeof listener !== 'function') return () => {};
  themeListeners.add(listener);
  return () => {
    themeListeners.delete(listener);
  };
}

function notifyThemeListeners(payload) {
  themeListeners.forEach((listener) => {
    try {
      listener(payload);
    } catch (e) {
      // One faulty subscriber must never block other components from updating.
    }
  });
}

/* ---------- persisted getters ---------- */

export function getTheme(optionsOrUserId) {
  const { userId } = resolveScope(optionsOrUserId);
  if (userId) {
    const userVal = normaliseTheme(storageRead('localStorage', themeStorageKey(userId)));
    if (userVal) return userVal;
  }
  const fallbackVal = normaliseTheme(storageRead('localStorage', THEME_STORAGE_KEY));
  return fallbackVal || DEFAULT_THEME;
}

export function getAppearance(optionsOrUserId) {
  const { userId } = resolveScope(optionsOrUserId);
  if (userId) {
    const userVal = normaliseAppearance(storageRead('localStorage', appearanceStorageKey(userId)));
    if (userVal) return userVal;
  }
  const fallbackVal = normaliseAppearance(storageRead('localStorage', APPEARANCE_STORAGE_KEY));
  return fallbackVal || DEFAULT_APPEARANCE;
}

export function isPreviewActive() {
  return previewDraft !== null;
}

export function getThemeState(optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  const committedTheme = getTheme(scope);
  const committedAppearance = getAppearance(scope);
  const activeTheme = previewDraft ? previewDraft.theme : committedTheme;
  const activeAppearance = previewDraft ? previewDraft.appearance : committedAppearance;
  const resolvedAppearance = resolveAppearance(activeAppearance);
  const publicDisplay = isPublicDisplayRoute(scope.pathname);
  return {
    theme: activeTheme,
    appearance: activeAppearance,
    resolvedAppearance,
    isPreview: previewDraft !== null,
    committedTheme,
    committedAppearance,
    isPublicDisplay: publicDisplay,
  };
}

/* ---------- DOM attribute synchronisation ---------- */

function removeAttr(el, name) {
  if (typeof el.removeAttribute === 'function') {
    el.removeAttribute(name);
  } else if (el.attributes && typeof el.attributes === 'object') {
    delete el.attributes[name];
  }
}

function setAttr(el, name, val) {
  if (typeof el.setAttribute === 'function') {
    el.setAttribute(name, val);
  } else if (el.attributes && typeof el.attributes === 'object') {
    el.attributes[name] = val;
  }
}

/**
 * Applies `data-theme` and `data-appearance` to `document.documentElement`,
 * strictly isolating public queue displays (`/queue-display/*`).
 */
export function syncDocumentTheme(theme, appearance, pathname) {
  const root = getDocElement();
  const isolated = isPublicDisplayRoute(pathname);
  if (!root) {
    return { applied: false, isolated };
  }
  if (isolated) {
    removeAttr(root, 'data-theme');
    removeAttr(root, 'data-appearance');
    removeAttr(root, 'data-resolved-appearance');
    if (root.style && typeof root.style === 'object') {
      root.style.colorScheme = '';
    }
    return { applied: false, isolated: true };
  }

  const validTheme = normaliseTheme(theme) || DEFAULT_THEME;
  const validAppearance = normaliseAppearance(appearance) || DEFAULT_APPEARANCE;
  const resolved = resolveAppearance(validAppearance);

  setAttr(root, 'data-theme', validTheme);
  setAttr(root, 'data-appearance', validAppearance);
  setAttr(root, 'data-resolved-appearance', resolved);
  if (root.style && typeof root.style === 'object') {
    root.style.colorScheme = resolved;
  }
  return {
    applied: true,
    isolated: false,
    theme: validTheme,
    appearance: validAppearance,
    resolvedAppearance: resolved,
  };
}

/* ---------- persisted setters & reset ---------- */

export function setTheme(theme, optionsOrUserId) {
  const next = normaliseTheme(theme);
  const scope = resolveScope(optionsOrUserId);
  if (!next) return getTheme(scope);

  previewBaseline = null;
  previewDraft = null;

  storageWrite('localStorage', themeStorageKey(scope.userId), next);
  const currentAppearance = getAppearance(scope);
  syncDocumentTheme(next, currentAppearance, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return next;
}

export function setAppearance(appearance, optionsOrUserId) {
  const next = normaliseAppearance(appearance);
  const scope = resolveScope(optionsOrUserId);
  if (!next) return getAppearance(scope);

  previewBaseline = null;
  previewDraft = null;

  storageWrite('localStorage', appearanceStorageKey(scope.userId), next);
  const currentTheme = getTheme(scope);
  if (next === 'system') ensureSystemMediaListener();
  syncDocumentTheme(currentTheme, next, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return next;
}

export function resetThemeAndAppearance(optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  previewBaseline = null;
  previewDraft = null;

  storageWrite('localStorage', themeStorageKey(scope.userId), DEFAULT_THEME);
  storageWrite('localStorage', appearanceStorageKey(scope.userId), DEFAULT_APPEARANCE);
  ensureSystemMediaListener();
  syncDocumentTheme(DEFAULT_THEME, DEFAULT_APPEARANCE, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return state;
}

/* ---------- live preview workflow ---------- */

export function previewTheme(theme, appearance, optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  if (!previewBaseline) {
    previewBaseline = {
      theme: getTheme(scope),
      appearance: getAppearance(scope),
    };
  }
  const currentTheme = previewDraft ? previewDraft.theme : previewBaseline.theme;
  const currentAppearance = previewDraft ? previewDraft.appearance : previewBaseline.appearance;

  const nextTheme = normaliseTheme(theme) || currentTheme;
  const nextAppearance = normaliseAppearance(appearance) || currentAppearance;

  previewDraft = {
    theme: nextTheme,
    appearance: nextAppearance,
  };

  if (nextAppearance === 'system') ensureSystemMediaListener();
  syncDocumentTheme(nextTheme, nextAppearance, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return state;
}

export function cancelPreview(optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  const restored = previewBaseline || {
    theme: getTheme(scope),
    appearance: getAppearance(scope),
  };
  previewBaseline = null;
  previewDraft = null;

  syncDocumentTheme(restored.theme, restored.appearance, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return state;
}

export function applyPreview(optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  const toCommit = previewDraft || {
    theme: getTheme(scope),
    appearance: getAppearance(scope),
  };
  previewBaseline = null;
  previewDraft = null;

  storageWrite('localStorage', themeStorageKey(scope.userId), toCommit.theme);
  storageWrite('localStorage', appearanceStorageKey(scope.userId), toCommit.appearance);
  if (toCommit.appearance === 'system') ensureSystemMediaListener();
  syncDocumentTheme(toCommit.theme, toCommit.appearance, scope.pathname);

  const state = getThemeState(scope);
  notifyThemeListeners(state);
  return state;
}

/* ---------- system media query listener & app initialisation ---------- */

export function attachSystemAppearanceListener(onChange) {
  const win = getWin();
  if (!win || typeof win.matchMedia !== 'function') return () => {};

  let mql;
  try {
    mql = win.matchMedia(SYSTEM_DARK_MEDIA_QUERY);
  } catch (e) {
    return () => {};
  }
  if (!mql) return () => {};

  const handler = () => {
    const scope = resolveScope();
    const activeAppearance = previewDraft ? previewDraft.appearance : getAppearance(scope);
    if (activeAppearance === 'system') {
      const activeTheme = previewDraft ? previewDraft.theme : getTheme(scope);
      syncDocumentTheme(activeTheme, 'system', scope.pathname);
      const state = getThemeState(scope);
      notifyThemeListeners(state);
      if (typeof onChange === 'function') onChange(state);
    }
  };

  if (typeof mql.addEventListener === 'function') {
    mql.addEventListener('change', handler);
    return () => {
      try { mql.removeEventListener('change', handler); } catch (e) { /* ignore */ }
    };
  }
  if (typeof mql.addListener === 'function') {
    mql.addListener(handler);
    return () => {
      try { mql.removeListener(handler); } catch (e) { /* ignore */ }
    };
  }
  return () => {};
}

function ensureSystemMediaListener() {
  if (!detachSystemMedia) {
    detachSystemMedia = attachSystemAppearanceListener();
  }
}

export function stopSystemAppearanceListener() {
  if (detachSystemMedia) {
    detachSystemMedia();
    detachSystemMedia = null;
  }
}

/**
 * Initialise theme and appearance for the current route and signed-in user.
 * Automatically isolates `/queue-display/*` routes from personal preferences,
 * and subscribes to OS `prefers-color-scheme: dark` updates.
 */
export function initTheme(optionsOrUserId) {
  const scope = resolveScope(optionsOrUserId);
  stopSystemAppearanceListener();

  if (isPublicDisplayRoute(scope.pathname)) {
    previewBaseline = null;
    previewDraft = null;
    syncDocumentTheme(DEFAULT_THEME, DEFAULT_APPEARANCE, scope.pathname);
    return () => {};
  }

  const activeTheme = previewDraft ? previewDraft.theme : getTheme(scope);
  const activeAppearance = previewDraft ? previewDraft.appearance : getAppearance(scope);

  syncDocumentTheme(activeTheme, activeAppearance, scope.pathname);
  ensureSystemMediaListener();

  return () => {
    stopSystemAppearanceListener();
  };
}
