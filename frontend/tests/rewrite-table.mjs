/* The rewrite-table arithmetic the frontend's proxy tests share.
 *
 * `next.config.js` is a plain object whose `rewrites()` returns an ordered
 * table, so the whole proxy contract can be interrogated without starting
 * Next. Two test files depend on that and must agree on what "this rule
 * matches this path" means:
 *
 *   * `next-config-rewrites.test.mjs` — the INT-4 / F-2 pins and the derived
 *     scan that no API call is unproxied and no page route is proxied;
 *   * `preview-route-proxy.test.mjs` — F-5: the session-matrix preview POST
 *     must reach the scheduling service and never the organization service.
 *
 * The matcher lives here so the two cannot drift into disagreeing. `firstMatch`
 * and `serviceFor` exist next to `proxyFor` because Next.js applies the
 * **first** matching rewrite in array order: a path claimed by two rules is a
 * routing decision made by position, not by specificity.
 *
 * Not a test module — `npm test` runs `tests/*.test.mjs`.
 */

/** Does one rewrite `source` match `target`?
 *
 * One path segment per segment: a `:param` consumes exactly one, and a
 * `:path*` consumes the remainder — zero or more segments, which is why
 * `/api/v1/schedules/:path*` also matches `/api/v1/schedules` itself.
 */
export function matches(source, target) {
  const src = source.split('/');
  const tgt = target.split('/');
  for (let i = 0; i < src.length; i += 1) {
    const part = src[i];
    if (part.startsWith(':')) {
      // `:path*` — zero or more remaining segments.
      if (part.endsWith('*')) return true;
      if (i >= tgt.length) return false;
      continue;                        // a single segment parameter
    }
    if (i >= tgt.length || part !== tgt[i]) return false;
  }
  return src.length === tgt.length;
}

/** Every rule that would receive `target`, in table order. */
export function proxyFor(rewrites, target) {
  return rewrites.filter((rule) => matches(rule.source, target));
}

/** The rule Next.js actually applies to `target`: the first match, or null. */
export function firstMatch(rewrites, target) {
  return rewrites.find((rule) => matches(rule.source, target)) || null;
}

/** The backend a path reaches, e.g. `scheduling:8004`, or null when no rule
 * claims it (the path then falls through to a page or to Next's own 404).
 */
export function serviceFor(rewrites, target) {
  const rule = firstMatch(rewrites, target);
  return rule ? rule.destination.split('/')[2] : null;
}
