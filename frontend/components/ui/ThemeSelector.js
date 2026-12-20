/* ThemeSelector — Accessible Theme & Appearance Settings Modal (Milestone 1).
 *
 * Built on the shared Radix `Dialog` primitive (`components/ui/Dialog.js`):
 *   - 6 selectable clinical brand themes (A–F) with multi-stop colour preview pills
 *   - 3 independent appearance modes: Light, Dark, System Default
 *   - Immediate live preview on selection via `previewTheme(theme, appearance)`
 *   - "Apply" commits to user-scoped `localStorage` via `applyPreview()`
 *   - "Cancel", Escape, close button, or backdrop click rolls back via `cancelPreview()`
 *   - "Reset to Default" restores Theme A and System mode via `resetThemeAndAppearance()`
 *   - Full Bangla and English localisation through `lib/i18n.js`
 */
import React, { useState, useEffect } from 'react';
import { Check, Monitor, Moon, Palette, RotateCcw, Sun } from 'lucide-react';
import Dialog from './Dialog';
import Button from './Button';
import { tIn } from '../../lib/i18n';
import { useLocale } from '../../lib/use-locale';
import { cn } from '../../lib/utils';
import {
  THEMES,
  DEFAULT_THEME,
  DEFAULT_APPEARANCE,
  getThemeState,
  subscribeTheme,
  previewTheme,
  applyPreview,
  cancelPreview,
  resetThemeAndAppearance,
} from '../../lib/theme';

const APPEARANCE_ITEMS = [
  { mode: 'light', nameKey: 'appearanceLight', descKey: 'appearanceLightHint', Icon: Sun },
  { mode: 'dark', nameKey: 'appearanceDark', descKey: 'appearanceDarkHint', Icon: Moon },
  { mode: 'system', nameKey: 'appearanceSystem', descKey: 'appearanceSystemHint', Icon: Monitor },
];

export default function ThemeSelector({ open = false, onClose }) {
  const locale = useLocale();
  const [themeState, setThemeState] = useState(() => ({
    theme: DEFAULT_THEME,
    appearance: DEFAULT_APPEARANCE,
    resolvedAppearance: 'light',
    isPreview: false,
  }));

  useEffect(() => {
    setThemeState(getThemeState());
    return subscribeTheme((nextState) => {
      setThemeState(nextState);
    });
  }, [open]);

  const handleSelectTheme = (themeId) => {
    previewTheme(themeId, themeState.appearance);
  };

  const handleSelectAppearance = (mode) => {
    previewTheme(themeState.theme, mode);
  };

  const handleCancel = () => {
    cancelPreview();
    if (onClose) onClose();
  };

  const handleApply = () => {
    applyPreview();
    if (onClose) onClose();
  };

  const handleReset = () => {
    resetThemeAndAppearance();
  };

  const footer = (
    <div className="flex w-full flex-wrap items-center justify-between gap-2">
      <Button
        variant="ghost"
        size="sm"
        onClick={handleReset}
        data-testid="theme-reset-btn"
      >
        <RotateCcw aria-hidden="true" size={14} />
        {tIn(locale, 'themeResetDefault')}
      </Button>
      <div className="flex flex-wrap items-center gap-2">
        <Button
          variant="outline"
          size="md"
          onClick={handleCancel}
          data-testid="theme-cancel-btn"
        >
          {tIn(locale, 'themeCancel')}
        </Button>
        <Button
          variant="primary"
          size="md"
          onClick={handleApply}
          data-testid="theme-apply-btn"
        >
          {tIn(locale, 'themeApply')}
        </Button>
      </div>
    </div>
  );

  return (
    <Dialog
      open={open}
      onClose={handleCancel}
      title={tIn(locale, 'themeModalTitle')}
      description={tIn(locale, 'themeModalDesc')}
      closeLabel={tIn(locale, 'themeCloseDialog')}
      footer={footer}
      size="md"
      testId="theme-selector-dialog"
    >
      <div className="flex flex-col gap-4 py-1">
        {themeState.isPreview && (
          <div
            role="status"
            aria-live="polite"
            data-testid="theme-preview-banner"
            className="flex items-center gap-2 rounded border border-[hsl(var(--primary)/0.35)] bg-accent px-3 py-2 text-xs font-semibold text-accent-foreground"
          >
            <Palette aria-hidden="true" size={15} className="shrink-0 text-primary" />
            <span>{tIn(locale, 'themePreviewActive')}</span>
          </div>
        )}

        {/* 1. Six Selectable Brand Themes */}
        <section aria-labelledby="amsdp-theme-brand-heading">
          <div className="mb-2">
            <h3
              id="amsdp-theme-brand-heading"
              className="text-sm font-bold text-foreground"
            >
              {tIn(locale, 'themeSectionBrand')}
            </h3>
            <p className="text-xs text-muted-foreground">
              {tIn(locale, 'themeSectionBrandHint')}
            </p>
          </div>

          <div
            role="radiogroup"
            aria-labelledby="amsdp-theme-brand-heading"
            className="grid grid-cols-1 gap-2.5 sm:grid-cols-2"
          >
            {THEMES.map((item) => {
              const selected = themeState.theme === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  role="radio"
                  aria-checked={selected}
                  data-testid={`theme-swatch-${item.id}`}
                  onClick={() => handleSelectTheme(item.id)}
                  className={cn(
                    'flex items-start justify-between gap-3 rounded-lg border p-3 text-left transition-colors',
                    selected
                      ? 'border-primary bg-accent shadow-sm'
                      : 'border-border bg-card hover:bg-muted',
                  )}
                >
                  <div className="min-w-0 flex-1">
                    <div className="mb-1.5 flex items-center gap-1.5">
                      {/* Multi-tone colour preview pill */}
                      <span
                        aria-hidden="true"
                        className="inline-flex items-center overflow-hidden rounded-pill border border-border shadow-sm"
                      >
                        <span
                          className="h-4 w-5"
                          style={{ backgroundColor: item.hex }}
                        />
                        <span
                          className="h-4 w-3.5"
                          style={{ backgroundColor: item.darkHex }}
                        />
                        <span
                          className="h-4 w-3.5"
                          style={{ backgroundColor: item.accentHex }}
                        />
                      </span>
                      <span className="rounded bg-muted px-1.5 py-0.5 font-mono text-xs font-bold text-foreground">
                        {item.id}
                      </span>
                      {item.id === DEFAULT_THEME && (
                        <span className="rounded-pill border border-border px-1.5 py-0 text-[0.68rem] font-medium text-muted-foreground">
                          {tIn(locale, 'themeDefaultBadge')}
                        </span>
                      )}
                    </div>
                    <div className="text-sm font-semibold leading-tight text-foreground">
                      {tIn(locale, item.nameKey)}
                    </div>
                    <div className="mt-0.5 text-xs text-muted-foreground">
                      {tIn(locale, item.descKey)}
                    </div>
                  </div>

                  <span
                    aria-hidden="true"
                    className={cn(
                      'mt-0.5 inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-pill border',
                      selected
                        ? 'border-primary bg-primary text-primary-foreground'
                        : 'border-border bg-transparent text-transparent',
                    )}
                  >
                    <Check size={12} />
                  </span>
                </button>
              );
            })}
          </div>
        </section>

        {/* 2. Three Independent Appearance Modes */}
        <section aria-labelledby="amsdp-theme-appearance-heading" className="border-t border-border pt-3">
          <div className="mb-2">
            <h3
              id="amsdp-theme-appearance-heading"
              className="text-sm font-bold text-foreground"
            >
              {tIn(locale, 'themeSectionAppearance')}
            </h3>
            <p className="text-xs text-muted-foreground">
              {tIn(locale, 'themeSectionAppearanceHint')}
            </p>
          </div>

          <div
            role="radiogroup"
            aria-labelledby="amsdp-theme-appearance-heading"
            className="grid grid-cols-1 gap-2.5 sm:grid-cols-3"
          >
            {APPEARANCE_ITEMS.map(({ mode, nameKey, descKey, Icon }) => {
              const selected = themeState.appearance === mode;
              return (
                <button
                  key={mode}
                  type="button"
                  role="radio"
                  aria-checked={selected}
                  data-testid={`appearance-option-${mode}`}
                  onClick={() => handleSelectAppearance(mode)}
                  className={cn(
                    'flex flex-col items-start justify-between gap-1.5 rounded-lg border p-3 text-left transition-colors',
                    selected
                      ? 'border-primary bg-accent shadow-sm'
                      : 'border-border bg-card hover:bg-muted',
                  )}
                >
                  <div className="flex w-full items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-foreground">
                      <Icon aria-hidden="true" size={16} className="text-primary" />
                      {tIn(locale, nameKey)}
                    </span>
                    {selected && (
                      <span
                        aria-hidden="true"
                        className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-pill bg-primary text-primary-foreground"
                      >
                        <Check size={12} />
                      </span>
                    )}
                  </div>
                  <span className="text-xs text-muted-foreground">
                    {tIn(locale, descKey)}
                  </span>
                </button>
              );
            })}
          </div>
        </section>

        <p className="border-t border-border pt-2.5 text-xs text-muted-foreground">
          {tIn(locale, 'themeIsolationNote')}
        </p>
      </div>
    </Dialog>
  );
}
