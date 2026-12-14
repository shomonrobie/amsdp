/* VS-03 — the client half of replay-safe onboarding. Pure functions only.
 *
 * The server owns the guarantee; this module exists so the browser cannot
 * undermine it.  Three properties are load-bearing, and each lives here rather
 * than inside the page so it can be tested without a DOM:
 *
 *   1. **One key per form, kept across reloads.**  The key is generated once and
 *      held in `sessionStorage` against a fingerprint of the form's contents.  A
 *      reload, a dropped connection or a timeout therefore retries with the
 *      *same* key — the replay path — instead of a fresh one that would provision
 *      a second tenant.  Editing the form changes the fingerprint, and a new key
 *      is generated, because the same key with a different payload is a 409 by
 *      design.
 *   2. **The payload is canonicalised before it is fingerprinted.**  Key order
 *      and whitespace must not manufacture a "different request" out of the same
 *      one; the canonical form is sorted and trimmed.
 *   3. **The vocabulary is the shared one.**  The type list comes from
 *      `lib/organization.js`, which `tests/organization.test.mjs` already pins
 *      against `backend/common/config.py`, so this form cannot offer a type the
 *      server will refuse.
 */
import { ORG_TYPES, ORG_TYPE_DEFAULT, ORG_TYPE_LABELS } from './organization.js';

/** Where the held key lives in `sessionStorage`. */
export const KEY_STORAGE = 'amsdp_onboarding_key';

export { ORG_TYPES, ORG_TYPE_DEFAULT, ORG_TYPE_LABELS };

const ORG_CODE = /^[A-Za-z0-9][A-Za-z0-9_-]{1,49}$/;
const USERNAME = /^[A-Za-z0-9][A-Za-z0-9._-]{2,59}$/;

/** Stable JSON: sorted keys, recursively, so equal forms fingerprint equally. */
export function canonicalJson(value) {
  if (Array.isArray(value)) {
    return '[' + value.map(canonicalJson).join(',') + ']';
  }
  if (value && typeof value === 'object') {
    return '{' + Object.keys(value).sort()
      .map((k) => JSON.stringify(k) + ':' + canonicalJson(value[k]))
      .join(',') + '}';
  }
  return JSON.stringify(value === undefined ? null : value);
}

/** A 32-hex-character correlation key.  Not a credential — a `Math.random`
 *  source is enough, and using it keeps the page free of a crypto dependency
 *  that older browsers on clinic hardware may lack. */
export function newIdempotencyKey(rng = Math.random) {
  let out = '';
  while (out.length < 32) {
    out += Math.floor(rng() * 16).toString(16);
  }
  return out.slice(0, 32);
}

function text(value) {
  return (value === undefined || value === null ? '' : String(value)).trim();
}

/** The request body the API expects, from the page's flat form state.
 *
 *  A branch is sent only when a name was typed: an empty section means "no
 *  branch yet", which is a valid first tenant, rather than a branch with an
 *  empty name the server would refuse.
 */
export function buildPayload(form = {}) {
  const payload = {
    organization_name: text(form.orgName),
    organization_code: text(form.orgCode),
    facility_type: text(form.facilityType) || ORG_TYPE_DEFAULT,
    address: text(form.address),
    admin: {
      username: text(form.adminUsername),
      password: form.adminPassword || '',
      display_name: text(form.adminDisplayName),
      mobile: text(form.adminMobile) || null,
      locale: text(form.locale) || 'bn',
    },
  };
  const branchName = text(form.branchName);
  if (branchName) {
    payload.branch = {
      name: branchName,
      code: text(form.branchCode) || null,
      address: text(form.branchAddress),
    };
  }
  return payload;
}

/** The fingerprint the held key is bound to. */
export function formFingerprint(form = {}) {
  return canonicalJson(buildPayload(form));
}

/** Field-level problems, as `[{field, key}]` — keys, not sentences, so the page
 *  translates them and a missing translation shows up as a bare key. */
export function validateOnboarding(form = {}) {
  const problems = [];
  if (!text(form.orgName)) problems.push({ field: 'orgName', key: 'onboardRequired' });
  if (!ORG_CODE.test(text(form.orgCode))) {
    problems.push({ field: 'orgCode', key: 'onboardRequired' });
  }
  if (!USERNAME.test(text(form.adminUsername))) {
    problems.push({ field: 'adminUsername', key: 'onboardRequired' });
  }
  if ((form.adminPassword || '').length < 8) {
    problems.push({ field: 'adminPassword', key: 'onboardRequired' });
  }
  if (!text(form.adminDisplayName)) {
    problems.push({ field: 'adminDisplayName', key: 'onboardRequired' });
  }
  return problems;
}

function readHeld(storage) {
  try {
    const raw = storage.getItem(KEY_STORAGE);
    if (!raw) return null;
    const held = JSON.parse(raw);
    if (held && typeof held.key === 'string' && held.key.length >= 8) return held;
  } catch (error) {
    /* An unreadable store is treated as empty: a new key is safe, a crash is not. */
  }
  return null;
}

export function rememberKey(storage, fingerprint, key) {
  try {
    storage.setItem(KEY_STORAGE, JSON.stringify({ fingerprint, key }));
  } catch (error) {
    /* Private-mode storage failures must not block a submission. */
  }
  return key;
}

export function clearKey(storage) {
  try {
    storage.removeItem(KEY_STORAGE);
  } catch (error) {
    /* Idempotent by intent: nothing to do if the store refuses. */
  }
}

/** The key this submission must use: the held one for this exact form, or new. */
export function keyForForm(storage, fingerprint, makeKey = newIdempotencyKey) {
  const held = readHeld(storage);
  if (held && held.fingerprint === fingerprint) return held.key;
  return rememberKey(storage, fingerprint, makeKey());
}

/** How to read a response.  `kind` drives the message; nothing else does. */
export function readOutcome(status, body = {}) {
  const detail = typeof body.detail === 'string' ? body.detail : '';
  if (status === 201) return { kind: 'created', id: body.organization_id || '' };
  if (status === 200) return { kind: 'replayed', id: body.organization_id || '' };
  if (status === 409 && /idempotency key/i.test(detail)) {
    return { kind: 'key-conflict', detail };
  }
  if (status === 409) return { kind: 'conflict', detail };
  if (status === 422) return { kind: 'invalid', detail };
  return { kind: 'error', detail };
}

/** The `kind` → translation key the page shows. */
export const OUTCOME_KEYS = Object.freeze({
  created: 'onboardSuccess',
  replayed: 'onboardReplayed',
  'key-conflict': 'onboardKeyConflict',
  conflict: 'onboardConflict',
  invalid: 'onboardInvalid',
  error: 'onboardConflict',
});
