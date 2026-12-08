/* O-P3A6-22 — the locale as React state, so a switch re-renders the page.
 *
 * `lib/i18n.js` `t()` reads the session locale; a component that never
 * subscribed therefore kept rendering the language it was mounted with. The
 * operator-visible symptom was a Bangla voice-pack screen that only became English
 * after navigating away and back. `useLocale()` subscribes to the one locale
 * setter (`setLocale`), so every caption in the calling subtree updates in place.
 *
 * `useSyncExternalStore` is the React-18 way to read a browser-only store without
 * a hydration mismatch: the server snapshot is the default locale, exactly what
 * the server-rendered HTML contains, and React swaps to the session locale on the
 * first client render.
 */
import { useSyncExternalStore } from 'react';
import { getLocale, subscribeLocale } from './i18n';

/** The locale the server rendered: `DICT`'s default, never the session's. */
function serverLocale() {
  return 'bn';
}

export function useLocale() {
  return useSyncExternalStore(subscribeLocale, getLocale, serverLocale);
}

export default useLocale;
