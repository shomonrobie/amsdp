/* MP-10 / W4.1 — the walk-in placement policy screen's rules.
 *
 * BR §25 splits the decision in two: *"Super Admin defines available options/limits.
 * Facility Admin selects policy."* The API already implements exactly that
 * (`backend/organization/walk_in_config.py`: `GET` for any member, `PUT` for
 * `org.manage`, platform-only narrowing of the option set). This module holds the
 * client half so it can be asserted without a browser:
 *
 *  * which options the screen may offer (`policyChoices` — the server's
 *    `allowed_walk_in_policies`, never the local platform list);
 *  * what the reserve control may say (`reserveLimit`, `needsReserve`);
 *  * what the `PUT` body may contain (`buildUpdate` — changed fields only, so a
 *    save that changes nothing writes no audit row);
 *  * when nothing has changed (`isDirty`), so the button can be honest.
 *
 * The screen mirrors the server's validation but never replaces it: the server
 * re-checks every value and answers 422/403, and the screen shows what it said.
 */
import { PLACEMENT_POLICIES, policyLabelKey } from './walk-in.js';
import {
  PRIORITY_POLICIES, readPriorityPolicy,
} from './priority.js';

/** The policy whose reserve split only means something. */
export const RESERVE_POLICY = 'reserved_capacity';

/** How a reserve may be expressed: a share of the published seats, or a count. */
export const RESERVE_MODES = Object.freeze(['percent', 'count']);

/** Used only when the server omits `limits`; the server's own bounds win. */
export const DEFAULT_LIMITS = Object.freeze({ percent: 100, count: 100 });

/** `GET|PUT /api/v1/orgs/{org_id}/walk-in-config`. */
export function configPath(orgId) {
  return '/api/v1/orgs/' + encodeURIComponent(orgId) + '/walk-in-config';
}

function asInt(value, fallback) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? Math.trunc(parsed) : fallback;
}

/**
 * Normalise the server's view. A missing or malformed field falls back to the
 * server's own default (`end_of_queue`), never to a stricter or looser rule.
 */
export function readView(payload) {
  const source = payload && typeof payload === 'object' ? payload : {};
  const allowed = Array.isArray(source.allowed_walk_in_policies)
    ? source.allowed_walk_in_policies.filter((p) => PLACEMENT_POLICIES.includes(p))
    : [];
  const limits = source.limits && typeof source.limits === 'object' ? source.limits : {};
  return {
    policy: PLACEMENT_POLICIES.includes(source.walk_in_policy)
      ? source.walk_in_policy : 'end_of_queue',
    reserveMode: RESERVE_MODES.includes(source.walk_in_reserve_mode)
      ? source.walk_in_reserve_mode : 'percent',
    reserveValue: Math.max(0, asInt(source.walk_in_reserve_value, 0)),
    allowed: allowed.length ? allowed : [...PLACEMENT_POLICIES],
    // MP-09 / BR §28.6 — the same block carries the priority policy, so one
    // screen (and one audit row) covers the facility's queue behaviour.
    priorityPolicy: readPriorityPolicy(source),
    limits: {
      percent: Math.max(1, asInt(limits.percent, DEFAULT_LIMITS.percent)),
      count: Math.max(1, asInt(limits.count, DEFAULT_LIMITS.count)),
    },
  };
}

/** Accept either shape: the server's payload or an already-normalised view.
 *
 * The page normalises once and keeps the result, while `isDirty`/`buildUpdate` may
 * be handed either. One helper means "already normalised" can never be mistaken
 * for "every field is missing", which would turn a no-op save into a change.
 */
function normalise(view) {
  if (view && typeof view === 'object' && 'policy' in view) return view;
  return readView(view);
}

/** The options this facility may choose from, each with its label key. */
export function policyChoices(view) {
  const allowed = view && Array.isArray(view.allowed) ? view.allowed : PLACEMENT_POLICIES;
  return PLACEMENT_POLICIES
    .filter((policy) => allowed.includes(policy))
    .map((policy) => ({ value: policy, labelKey: policyLabelKey(policy) }));
}

/** The one-line explanation of what a policy does to the queue. */
export function policyHintKey(policy) {
  switch (policy) {
    case 'first_come': return 'wcHintFirstCome';
    case 'reserved_capacity': return 'wcHintReserved';
    case 'staff_placement': return 'wcHintStaff';
    default: return 'wcHintEndOfQueue';
  }
}

/** Does this policy use the reserve split? */
export function needsReserve(policy) {
  return policy === RESERVE_POLICY;
}

/** The upper bound for a reserve value under *mode*, from the server's limits. */
export function reserveLimit(view, mode) {
  const limits = (view && view.limits) || DEFAULT_LIMITS;
  return asInt(mode === 'count' ? limits.count : limits.percent, 100);
}

/** The editable state of the form, derived from what the server sent. */
export function draftFrom(view) {
  const normalised = normalise(view);
  return {
    policy: normalised.policy,
    reserveMode: normalised.reserveMode,
    reserveValue: normalised.reserveValue,
    priorityPolicy: normalised.priorityPolicy,
  };
}

/** The changed fields only — an empty object means "nothing to save".
 *
 * *view* must be a **normalised** view (`readView`); the page normalises once and
 * keeps that object, so the controls and this comparison can never disagree about
 * what the current value is.
 */
export function pendingChanges(view, draft) {
  const current = normalise(view);
  const next = draft && typeof draft === 'object' ? draft : {};
  const changes = {};
  if (next.policy !== undefined && next.policy !== current.policy) {
    changes.walk_in_policy = next.policy;
  }
  // MP-09 / BR §28.6 — the ordering behaviour of a priority flag travels on its
  // own field; it is independent of which walk-in placement policy is chosen.
  if (next.priorityPolicy !== undefined
    && next.priorityPolicy !== current.priorityPolicy) {
    changes.priority_policy = next.priorityPolicy;
  }
  // The reserve only travels while the policy that uses it is (or is becoming)
  // `reserved_capacity`; otherwise it is noise in the audit trail.
  const policy = next.policy === undefined ? current.policy : next.policy;
  if (needsReserve(policy)) {
    if (next.reserveMode !== undefined && next.reserveMode !== current.reserveMode) {
      changes.walk_in_reserve_mode = next.reserveMode;
    }
    const mode = next.reserveMode === undefined ? current.reserveMode : next.reserveMode;
    if (next.reserveValue !== undefined) {
      // Kept as entered: a `2.5` or a `"abc"` must reach the validation below and be
      // *refused*, not silently truncated into a value the operator never chose.
      const candidate = Number(next.reserveValue);
      if (!Number.isFinite(candidate) || candidate !== current.reserveValue) {
        changes.walk_in_reserve_value = candidate;
        // The server validates the value against the mode it will be stored with,
        // so a new value always travels with its mode.
        if (changes.walk_in_reserve_mode === undefined) {
          changes.walk_in_reserve_mode = mode;
        }
      }
    }
  }
  return changes;
}

/** Is there anything to save? */
export function isDirty(view, draft) {
  return Object.keys(pendingChanges(view, draft)).length > 0;
}

/**
 * Validate *draft* against the server's rules and build the `PUT` body.
 *
 * Returns `{ok: true, body}` or `{ok: false, error}` where `error` is an i18n key.
 * Nothing is sent when nothing changed: a no-op save must not create an audit row.
 */
export function buildUpdate(view, draft) {
  // The page may hold either the raw server payload or a normalised view; both
  // are accepted, so "nothing changed" cannot be mistaken for a change (or the
  // reverse) depending on which shape the caller kept.
  const current = normalise(view);
  const body = pendingChanges(current, draft);
  if (!Object.keys(body).length) return { ok: false, error: 'wcNoChanges' };

  if (body.walk_in_policy !== undefined
    && !current.allowed.includes(body.walk_in_policy)) {
    return { ok: false, error: 'wcPolicyNotAllowed' };
  }
  if (body.walk_in_reserve_mode !== undefined
    && !RESERVE_MODES.includes(body.walk_in_reserve_mode)) {
    return { ok: false, error: 'wcReserveMode' };
  }
  // MP-09 / BR §28.6 — the platform set is closed; an unknown value is refused
  // here as well as on the server, so nothing is ever sent that will be stored
  // as a default the operator did not choose.
  if (body.priority_policy !== undefined
    && !PRIORITY_POLICIES.includes(body.priority_policy)) {
    return { ok: false, error: 'priorityPolicyUnknown' };
  }
  if (body.walk_in_reserve_value !== undefined) {
    const mode = body.walk_in_reserve_mode || current.reserveMode;
    const limit = reserveLimit(current, mode);
    const value = body.walk_in_reserve_value;
    if (!Number.isInteger(value) || value < 0 || value > limit) {
      return { ok: false, error: 'wcReserveRange' };
    }
  }
  return { ok: true, body };
}

