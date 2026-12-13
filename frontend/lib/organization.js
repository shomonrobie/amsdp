/* The organisation-type vocabulary — the client mirror of `backend/common/config.py`.
 *
 * `ORG_TYPES`, `ORG_TYPE_DEFAULT` and `ORG_TYPE_LABELS` are declared on the server
 * (POB-01) and copied here because a create form has to offer the approved four
 * *before* the organisation exists: a form that waited for a read would offer
 * nothing when the read is slow or fails.  A copy is only worth having if it is
 * the same, so `tests/organization.test.mjs` parses the Python constants and
 * fails on any divergence, in either direction — the technique
 * `permissions-mirror.test.mjs` already uses for the role matrix.
 *
 * What this is not: the type is a **label on a tenant, not a privilege**.  Choosing
 * `independent_doctor` does not switch doctor-only queue calling on — that default
 * stays driven by the server's own approved set, which is still empty (VS-02 P4,
 * owner decision D).  Nothing in the interface may derive a behaviour from this
 * value beyond how it is displayed.
 *
 * A stored value outside the four is echoed, never guessed: legacy rows keep
 * showing whatever the database holds (the server refuses to *write* an unknown
 * type, but never rewrites what is already there).
 */

/** The approved organisation types, in the order the interface offers them. */
export const ORG_TYPES = Object.freeze([
  'hospital',
  'clinic',
  'diagnostic_center',
  'independent_doctor',
]);

/** What a new organisation is when no type is chosen — the column's own default. */
export const ORG_TYPE_DEFAULT = 'hospital';

/** Both labels for every approved type, keyed by locale like `DICT`. */
export const ORG_TYPE_LABELS = Object.freeze({
  hospital: Object.freeze({ bn: 'হাসপাতাল', en: 'Hospital' }),
  clinic: Object.freeze({ bn: 'ক্লিনিক', en: 'Clinic' }),
  diagnostic_center: Object.freeze({
    bn: 'ডায়াগনস্টিক সেন্টার', en: 'Diagnostic Center',
  }),
  independent_doctor: Object.freeze({
    bn: 'স্বতন্ত্র ডাক্তার / চেম্বার', en: 'Independent Doctor / Chamber',
  }),
});

/** True when *value* is one of the approved slugs. */
export function isOrgType(value) {
  return ORG_TYPES.includes(value);
}

/**
 * The label for *slug* in *locale*.
 *
 * An unknown or empty slug is echoed unchanged: the screen shows what the row
 * holds rather than inventing a fifth type, and an empty value simply renders
 * empty.  The chosen locale falls back to English, then to the slug.
 */
export function orgTypeLabel(slug, locale) {
  if (!slug) return '';
  const labels = ORG_TYPE_LABELS[slug];
  if (!labels) return String(slug);
  return labels[locale] || labels.en;
}

/** `[{ value, label }]` for a `<select>`, in the approved order. */
export function orgTypeOptions(locale) {
  return ORG_TYPES.map((slug) => ({ value: slug, label: orgTypeLabel(slug, locale) }));
}
