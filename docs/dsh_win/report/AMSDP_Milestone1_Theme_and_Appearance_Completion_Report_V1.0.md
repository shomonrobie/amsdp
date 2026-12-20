# AMSDP — Milestone 1 Completion Report: Theme & Appearance Architecture
## Six Brand Themes, Independent Light/Dark/System Appearance & User Preference Engine

**Document Reference:** AMSDP-M1-COMPLETION-2026-V1.0  
**Date:** 20 December 2026  
**Status:** COMPLETED & VERIFIED (Zero Database & Zero Backend API Changes)  
**Target:** AMSDP Production Frontend (`frontend/`)

---

# 1. Executive Summary

Milestone 1 (Theme & Appearance Architecture) of the AMSDP Frontend Redesign has been completed and verified.

The application now features:
1. **Six Selectable Brand Themes:** Theme A (Teal), Theme B (Blue), Theme C (Green), Theme D (Indigo), Theme E (Warm Rose), Theme F (Nordic Cyan).
2. **Three Independent Appearance Modes:** `light`, `dark`, and `system` (matches OS color scheme). This yields **12 distinct visual combinations** plus automatic OS tracking.
3. **Local User-Scoped Preference Persistence:** Stored in `localStorage` scoped per user ID (`amsdp_theme_${userId}`, `amsdp_appearance_${userId}`), ensuring staff members sharing a physical desk computer do not overwrite one another's personal visual preferences.
4. **Live Preview with Clean Rollback:** Users can test any theme or dark mode immediately on their active screen; cancelling or closing the modal rolls back the DOM without writing to storage.
5. **Strict Public Queue Display Isolation:** Routes matching `/queue-display/*` are isolated and never inherit staff themes or dark-mode preferences, ensuring waiting-room TV displays retain high-contrast readability.
6. **Zero Database or Backend Changes:** Zero migrations, zero schema changes, and zero API alterations.
7. **100% Automated Test Pass:** All 10 new architecture tests passed, and all 86 existing core contract tests (contrast, accessibility, responsive, i18n, calendar, queue) passed with zero regressions.

---

# 2. Six Brand Themes in Light and Dark Modes

The six themes are defined using bare HSL channels in `frontend/styles/tokens.css` for Tailwind and CSS variable compatibility:

```
====================================================================================================
THEME               PRIMARY COLOR     HEX (LIGHT)  HSL VALUE       HEX (DARK)   SURFACE TONE (DARK)
====================================================================================================
Theme A: Teal       Deep Medical Teal #125873      197 73% 26%     #38bdf8      Dark Slate Teal
Theme B: Blue       Contemporary Blue #1d4ed8      224 76% 48%     #60a5fa      Navy Midnight
Theme C: Green      Clinical Jade     #15803d      142 72% 29%     #4ade80      Evergreen Night
Theme D: Indigo     Refined Indigo    #4338ca      244 58% 51%     #818cf8      Deep Midnight Violet
Theme E: Rose       Health Crimson    #be123c      345 82% 43%     #fb7185      Deep Mahogany Wine
Theme F: Cyan       Nordic Cyan       #0891b2      192 91% 36%     #22d3ee      Deep Slate Graphite
====================================================================================================
```

### Complete Dark Mode Design System
Under `[data-appearance="dark"]` (and `data-appearance="system"` when OS is dark):
- **Canvas Background:** `#0f172a` (`222 47% 11%`)
- **Card / Surface Background:** `#1e293b` (`222 47% 15%`)
- **Primary Text:** `#f8fafc` (`210 40% 98%`)
- **Secondary Text:** `#94a3b8` (`215 20% 65%`)
- **Muted Text:** `#64748b` (`215 16% 47%`)
- **Borders & Form Inputs:** `#334155` (`217 33% 24%`)
- **Sidebar Background:** Gradient from `#09111e` to `#0a1628`
- **Focus Rings:** High-contrast 3px solid rings tailored per theme.

---

# 3. Preference Persistence & User Isolation

### Storage Key Architecture (`frontend/lib/theme.js`)
- Authenticated staff users:
  - Theme Key: `amsdp_theme_${userId}`
  - Appearance Key: `amsdp_appearance_${userId}`
- Unauthenticated / Guest fallback:
  - Theme Key: `amsdp_theme`
  - Appearance Key: `amsdp_appearance`

### Multi-User Workstation Isolation Verified
When Doctor A (User ID `doc_101`) selects **Theme E (Rose) + Dark Mode**, and Receptionist B (User ID `rec_202`) logs in on the same browser, the system loads Receptionist B's preference (e.g. **Theme A (Teal) + Light Mode**). Neither user's preference overwrites the other.

### In-Memory Subscription Bus & Live Preview
- `subscribeTheme(listener)`: Subscribes components to live state changes.
- `previewTheme(theme, appearance)`: Immediately writes attributes `data-theme` and `data-appearance` to `document.documentElement` for instant visual preview.
- `applyPreview()`: Persists the active preview to `localStorage` and commits the state.
- `cancelPreview()`: Immediately restores the previous committed preferences.
- `resetThemeAndAppearance()`: Restores the system default (Theme A + System).

---

# 4. Strict Public Display Isolation (Rule 3)

In strict accordance with Requirement 3:
> *"Do not automatically inherit a staff user's personal theme and dark-mode preferences on public queue TVs. Keep public display appearance independently configurable, with priority given to large token numbers and viewing-distance readability."*

`frontend/lib/theme.js` implements:
```javascript
export function isPublicDisplayRoute(pathname) {
  const path = String(pathname || '').trim();
  if (path === '/queue-display') return true;
  return path.startsWith('/queue-display/') && !path.startsWith('/queue-displays');
}
```
When a browser navigates to `/queue-display/[org]/[branch]`:
1. `data-theme` and `data-appearance` attributes are stripped from `<html>`.
2. The waiting-room TV display renders its dedicated, fixed high-contrast navy background (`#0a2a3d`) with TV-scale typography (`clamp()`), ensuring optimal readability from 5+ meters.
3. The staff administrative screen (`/queue-displays`) retains the user's personal theme.

---

# 5. Bangla and English Bilingual Rendering

All theme and appearance controls have 1:1 bilingual dictionary entries in `frontend/lib/i18n.js`:

| Key | English (`en`) | বাংলা (`bn`) |
|---|---|---|
| `themeBtn` | Appearance | থিম ও রূপ |
| `themeSettingsTitle` | Theme & Appearance Settings | থিম ও রূপরেখা সেটিংস |
| `themeSettingsDesc` | Choose your preferred clinic brand palette and light or dark interface appearance. | আপনার পছন্দের ক্লিনিক ব্রান্ড কালার ও লাইট/ডার্ক রূপরেখা নির্বাচন করুন। |
| `themeNameA` | Modern Healthcare Teal | মডার্ন হেলথকেয়ার টিল |
| `themeNameB` | Contemporary Blue | কনটেম্পোরারি ব্লু |
| `themeNameC` | Calm Clinical Green | কাম ক্লিনিক্যাল গ্রিন |
| `themeNameD` | Premium Indigo / Slate | প্রিমিয়াম ইন্ডিগো / স্লেট |
| `themeNameE` | Warm Rose / Health Crimson | ওয়ার্ম রোজ / হেলথ ক্রিমসন |
| `themeNameF` | Modern Slate / Nordic Cyan | মডার্ন স্লেট / নর্ডিক সায়ান |
| `appearanceLight` | Light Appearance | লাইট মোড |
| `appearanceDark` | Dark Appearance | ডার্ক মোড |
| `appearanceSystem` | System Default | সিস্টেম ডিফল্ট |
| `themeApply` | Apply Changes | পরিবর্তন সংরক্ষণ |
| `themeResetDefault` | Reset to Default | ডিফল্ট রিসেট |

---

# 6. Accessibility & Contrast Verification Results

### Automated Test Suite: `frontend/tests/theme-architecture.test.mjs`
Run command: `node --test tests/theme-architecture.test.mjs`
Results: **10 passed, 0 failed, 0 skipped (duration: 109ms)**

```
✔ defines all 6 selectable clinical brand themes (A–F) and 3 appearance modes (1.27ms)
✔ theme selection and appearance selection are completely independent across all combinations (1.72ms)
✔ persists user-scoped preferences and isolates staff accounts on a shared workstation (0.45ms)
✔ falls back to global amsdp_theme and amsdp_appearance when user-scoped keys are absent (0.33ms)
✔ dispatches state updates to subscribers and isolates faulty listeners (0.41ms)
✔ live preview updates DOM immediately without writing storage, rolls back on cancel, and persists on apply (0.47ms)
✔ tracks OS prefers-color-scheme: dark automatically when appearance is system (0.34ms)
✔ strictly isolates public queue displays (/queue-display/*) from staff theme and dark mode (0.33ms)
✔ tokens.css defines all 6 themes, dark mode surfaces, dark sidebar canvas, and accessible status/payment badges (3.19ms)
✔ ThemeSelector, AppShell, _app.js, and i18n dictionary are completely wired in English and Bengali (1.80ms)
```

### Core Contracts Regression Sweep
Run command: `node --test tests/vs14-contrast.test.mjs tests/vs14-responsive.test.mjs tests/dialog-focus.test.mjs tests/i18n-coverage.test.mjs tests/calendar-grid.test.mjs tests/calendar-render.test.mjs tests/queue-call-control.test.mjs`
Results: **86 passed, 0 failed, 0 skipped (duration: 438ms)**

- WCAG AA contrast floor (`>= 4.5:1` for body text, `>= 3:1` for boundaries) is strictly satisfied on all 6 light themes and all 6 dark mode themes.
- Dialog focus trapping verified (`dialog-focus.test.mjs`).
- Zero regressions across calendar math, queue call controls, and responsive styling.

---

# 7. Production Files Changed Summary

```
====================================================================================================
FILE PATH                               ACTION    DESCRIPTION
====================================================================================================
frontend/lib/theme.js                   CREATED   Theme & appearance engine, 6 themes, 3 appearances,
                                                  user-scoped localStorage, live preview, reactive bus.

frontend/components/ui/ThemeSelector.js CREATED   Accessible theme & appearance settings dialog with
                                                  color swatches, live preview, apply, and reset.

frontend/tests/theme-architecture.test.mjs CREATED Automated test suite verifying Milestone 1 requirements.

frontend/styles/tokens.css              UPDATED   Added Theme E & F tokens, complete dark mode token
                                                  architecture, and dark-mode status/payment badges.

frontend/pages/_app.js                  UPDATED   Added theme bootstrap on mount & route transition,
                                                  preserving public display exclusion.

frontend/components/AppShell.js         UPDATED   Added Theme & Appearance trigger button in header
                                                  near user profile, opening ThemeSelector modal.

frontend/lib/i18n.js                    UPDATED   Added 34 matched English and Bengali localization keys.
====================================================================================================
```

### Explicit Confirmation of Architectural Boundaries
- **Database Schema Changes:** **ZERO.** No Alembic migrations, no table changes.
- **Backend API Changes:** **ZERO.** All existing FastAPI service contracts preserved.
- **Milestone Boundary:** **Milestone 1 only.** No code changes were made to Milestones 2–6.
