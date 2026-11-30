/* Include Doctor's Name in Queue Announcements — the settings screens' rules.
 *
 * Product owner decision, 2026-11-30, **supersedes OD-3 / ANN-007**, the earlier
 * rule that deliberately kept a doctor's name out of the audible queue
 * announcement. The requirement names three authorities and one precedence:
 *
 *   1. an explicit branch value (enabled / disabled);
 *   2. the Organization Admin's organization-wide value;
 *   3. the AMSDP Admin's organization-level policy;
 *   4. the safe default — **disabled**.
 *
 * `backend/common/config.py::get_doctor_name_announcement_config` resolves that
 * server-side and `organization/doctor_name_announcement.py` exposes it:
 *
 *   GET|PUT|DELETE /api/v1/orgs/{org_id}/doctor-name-announcement-config
 *   GET|PUT        /api/v1/orgs/{org_id}/branches/{branch_id}/…-config
 *   GET|PUT        /api/v1/platform/doctor-name-announcement-config
 *
 * This module holds the client half so it can be asserted without a browser:
 *
 *  * how the server's answer is read (`readOrgView`) — only a real `true` reads
 *    as *enabled*, exactly like the resolver, so the screen can never show a
 *    looser rule than the runtime applies;
 *  * the three-valued branch state (`inherit` / `enabled` / `disabled`) — an
 *    explicit override is never collapsed into "the organization's value", and an
 *    inherited branch is never shown as *disabled*;
 *  * what a save may send (`pendingChanges`, `savePlan`) — changed fields only,
 *    so a no-op save writes no audit row, and one ordered plan per save so the
 *    requests cannot be sent in a different order than the precedence they
 *    express;
 *  * who may change what (`mayManageOrganization`, `mayManagePlatform`) — the same
 *    capabilities the routes apply, so the screen never offers a control that is
 *    certain to 403.
 *
 * The screen mirrors the server but never replaces it: the server re-checks every
 * request and answers 403/404/422, and the screen shows what it said. Nothing
 * about the *announcement* is decided here — the queuing service publishes
 * `include_doctor_name` on every queue entry, and no request body can turn a name
 * on.
 */
import { can, hasPermission } from '../auth.js';

/** The path segment both halves of the API share. */
export const CONFIG_SEGMENT = 'doctor-name-announcement-config';

/** ``"inherit"`` — the branch has no value of its own. A state, not a default. */
export const INHERIT = 'inherit';

/** The safe default when no authority has decided (requirement 2.3, step 4). */
export const DEFAULT_INCLUDE_DOCTOR_NAME = false;

/** A branch's three states, in the order the requirement lists them. */
export const BRANCH_VALUES = Object.freeze([INHERIT, 'enabled', 'disabled']);

/** An organization's three states: ``follow`` means "no decision of my own". */
export const ORGANIZATION_VALUES = Object.freeze(['enabled', 'disabled', 'follow']);

/** The AMSDP Admin's three states: ``withdraw`` gives the decision back. */
export const PLATFORM_VALUES = Object.freeze(['enabled', 'disabled', 'withdraw']);

/** `GET|PUT /api/v1/orgs/{org_id}/doctor-name-announcement-config`. */
export function organizationPath(orgId) {
  return '/api/v1/orgs/' + encodeURIComponent(orgId) + '/' + CONFIG_SEGMENT;
}

/**
 * `DELETE …/doctor-name-announcement-config/organization` — withdraw the decision.
 *
 * The backend mounts the withdrawal on its own sub-path rather than as a `DELETE`
 * of the config itself, because `DELETE …/doctor-name-announcement-config` would
 * read as "remove the whole policy object", branches included. This helper exists
 * so the suffix is written once: a client that sent the shorter path would 404
 * with nothing in the UI to say why.
 */
export function organizationWithdrawPath(orgId) {
  return organizationPath(orgId) + '/organization';
}

/** `GET|PUT …/orgs/{org_id}/branches/{branch_id}/doctor-name-announcement-config`. */
export function branchPath(orgId, branchId) {
  return '/api/v1/orgs/' + encodeURIComponent(orgId)
    + '/branches/' + encodeURIComponent(branchId) + '/' + CONFIG_SEGMENT;
}

/** `GET|PUT /api/v1/platform/doctor-name-announcement-config`. */
export function platformPath() {
  return '/api/v1/platform/' + CONFIG_SEGMENT;
}

function text(value) {
  return typeof value === 'string' ? value : '';
}

function flagOrNull(value) {
  return typeof value === 'boolean' ? value : null;
}

function asObject(value) {
  return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
}

/** A stored authority slot: its value, or `null` for "no decision". */
function slot(raw) {
  const block = asObject(raw);
  return {
    value: flagOrNull(block.value),
    updatedAt: text(block.updated_at),
    updatedBy: text(block.updated_by),
  };
}

/** `inherit` / `enabled` / `disabled`, from the server's own vocabulary. */
export function branchState(value) {
  return value === 'enabled' || value === 'disabled' ? value : INHERIT;
}

/** The API's payload for a branch state: `true`, `false`, or `"inherit"`. */
export function branchPayload(value) {
  if (value === 'enabled') return true;
  if (value === 'disabled') return false;
  return INHERIT;
}

/** One branch row: its own override, the value it resolves to, and provenance. */
function readBranchRow(raw) {
  const row = asObject(raw);
  return {
    branchId: text(row.branch_id),
    branchName: text(row.branch_name),
    branchCode: text(row.branch_code),
    // The value the branch actually announces — resolved by the server.
    includeDoctorName: row.include_doctor_name === true,
    source: text(row.source),
    branchValue: branchState(row.branch_value),
    branchOverridesOrganization: row.branch_overrides_organization === true,
    organizationIncludeDoctorName: row.organization_include_doctor_name === true,
    organizationSource: text(row.organization_source),
    updatedAt: text(row.updated_at),
    updatedBy: text(row.updated_by),
  };
}

function readSummary(raw, branches) {
  const summary = asObject(raw);
  const count = (key, fallback) => {
    const value = Number(summary[key]);
    return Number.isFinite(value) ? value : fallback;
  };
  return {
    total: count('total', branches.length),
    inheriting: count('inheriting',
      branches.filter((b) => b.branchValue === INHERIT).length),
    overrideEnabled: count('override_enabled',
      branches.filter((b) => b.branchValue === 'enabled').length),
    overrideDisabled: count('override_disabled',
      branches.filter((b) => b.branchValue === 'disabled').length),
    effectiveEnabled: count('effective_enabled',
      branches.filter((b) => b.includeDoctorName).length),
  };
}

/**
 * Normalise the organization view (`GET`/`PUT`/`DELETE` on the organization path).
 *
 * Only a real `true` is *enabled*: `"yes"`, `1`, `"false"`, a list or a
 * non-object block all read as *disabled*, mirroring the resolver, which
 * type-checks the block for the same reason — a corrupt configuration must never
 * be read as permission to speak a name.
 */
export function readOrgView(payload) {
  const source = asObject(payload);
  const branches = Array.isArray(source.branches)
    ? source.branches.map(readBranchRow)
    : [];
  return {
    orgId: text(source.organization_id),
    orgName: text(source.organization_name),
    facilityType: text(source.facility_type),
    // The effective organization-wide value, with the authority it came from.
    includeDoctorName: source.include_doctor_name === true,
    source: text(source.source),
    defaultIncludeDoctorName: source.default_include_doctor_name === undefined
      ? DEFAULT_INCLUDE_DOCTOR_NAME
      : source.default_include_doctor_name === true,
    // The two authorities' own slots. An Organization Admin's decision is
    // visible here even after an AMSDP Admin write, which is the requirement
    // that it must never be silently overwritten.
    organization: slot(source.organization),
    platform: slot(source.platform),
    branches,
    summary: readSummary(source.branch_summary, branches),
  };
}

/** Does an Organization Admin decision exist for this organization? */
export function organizationOverridesPlatform(view) {
  const current = view && view.organization ? view.organization : {};
  return typeof current.value === 'boolean';
}

/** The organization control's state for one view. */
export function organizationDraftValue(view) {
  const value = view && view.organization ? view.organization.value : null;
  if (value === true) return 'enabled';
  if (value === false) return 'disabled';
  return 'follow';
}

/** The AMSDP Admin control's state for one view. */
export function platformDraftValue(view) {
  const value = view && view.platform ? view.platform.value : null;
  if (value === true) return 'enabled';
  if (value === false) return 'disabled';
  return 'withdraw';
}

/** The editable copy of a view: the org decision and every branch override. */
export function draftFrom(view) {
  const branches = {};
  for (const row of (view && view.branches) || []) {
    branches[row.branchId] = row.branchValue;
  }
  return {
    organization: organizationDraftValue(view),
    platform: platformDraftValue(view),
    branches,
  };
}

/**
 * The fields that differ from the server's answer — changed fields only, so a
 * save that changes nothing does not write an audit row for doing nothing.
 *
 * `platform` is reported whether or not the caller may write it; `savePlan`
 * decides whether that matters, so "the control is not mine" and "the value did
 * not change" never become the same thing.
 */
export function pendingChanges(view, draft) {
  const changes = {};
  const next = draft && typeof draft === 'object' ? draft : {};

  if (ORGANIZATION_VALUES.includes(next.organization)
    && next.organization !== organizationDraftValue(view)) {
    changes.organization = next.organization;
  }
  if (PLATFORM_VALUES.includes(next.platform)
    && next.platform !== platformDraftValue(view)) {
    changes.platform = next.platform;
  }

  const branches = {};
  const rows = (view && view.branches) || [];
  if (next.branches && typeof next.branches === 'object') {
    for (const row of rows) {
      const value = next.branches[row.branchId];
      if (BRANCH_VALUES.includes(value) && value !== row.branchValue) {
        branches[row.branchId] = value;
      }
    }
  }
  if (Object.keys(branches).length) changes.branches = branches;
  return changes;
}

/** Is there anything to save? */
export function isDirty(view, draft) {
  return Object.keys(pendingChanges(view, draft)).length > 0;
}

/**
 * The ordered requests one save must send, or the reason there are none.
 *
 * The order is the precedence, weakest authority first: the AMSDP Admin's policy,
 * then the Organization Admin's organization-wide value, then each branch
 * override. A later, more specific write therefore always lands after the general
 * one, so the audit trail reads in the same direction as the rule.
 *
 * The scopes are independent: an explicit branch override keeps its value when
 * the organization value changes, which is why clearing an override sends only
 * that branch's request.
 */
export function savePlan(view, draft, options) {
  const settings = options && typeof options === 'object' ? options : {};
  const changes = pendingChanges(view, draft);
  const requests = [];

  if (changes.platform !== undefined) {
    // The control only exists for a platform administrator; a caller without
    // `platform.admin` cannot have produced this change, and if one arrives the
    // plan refuses it rather than dropping it silently.
    if (!settings.mayManagePlatform) return { ok: false, error: 'dnaPlatformOnly' };
    requests.push({
      scope: 'platform',
      method: 'PUT',
      path: platformPath(),
      // Scoped to this organization: this is the facility's settings screen, and
      // a policy for every organization is a platform-wide act, not a local one.
      body: {
        include_doctor_name: changes.platform === 'withdraw'
          ? INHERIT : changes.platform === 'enabled',
        organization_ids: [view.orgId],
      },
    });
  }

  if (changes.organization !== undefined) {
    // `follow` is the *absence* of an organization decision, which the API
    // expresses as DELETE — not as `false`, which is a decision to be silent.
    const withdraw = changes.organization === 'follow';
    requests.push({
      scope: 'organization',
      method: withdraw ? 'DELETE' : 'PUT',
      path: withdraw
        ? organizationWithdrawPath(view.orgId) : organizationPath(view.orgId),
      body: withdraw
        ? null : { include_doctor_name: changes.organization === 'enabled' },
    });
  }

  for (const [branchId, value] of Object.entries(changes.branches || {})) {
    requests.push({
      scope: 'branch',
      branchId,
      method: 'PUT',
      path: branchPath(view.orgId, branchId),
      body: { include_doctor_name: branchPayload(value) },
    });
  }

  if (!requests.length) return { ok: false, error: 'dnaNoChanges' };
  return { ok: true, requests };
}

/** The label key for one of the organization control's three states. */
export function organizationChoiceLabelKey(value) {
  switch (value) {
    case 'enabled': return 'dnaEnabled';
    case 'disabled': return 'dnaDisabled';
    default: return 'dnaFollowPlatform';
  }
}

/** The explanation shown beside an organization state. */
export function organizationChoiceHintKey(value) {
  switch (value) {
    case 'enabled': return 'dnaEnabledHint';
    case 'disabled': return 'dnaDisabledHint';
    default: return 'dnaFollowPlatformHint';
  }
}

/** The label key for one branch state. */
export function branchChoiceLabelKey(value) {
  switch (value) {
    case 'enabled': return 'dnaBranchEnabled';
    case 'disabled': return 'dnaBranchDisabled';
    default: return 'dnaBranchInherit';
  }
}

/** The label key for the control of the AMSDP Admin's own slot. */
export function platformChoiceLabelKey(value) {
  switch (value) {
    case 'enabled': return 'dnaEnabled';
    case 'disabled': return 'dnaDisabled';
    default: return 'dnaPlatformWithdraw';
  }
}

/**
 * The sentence for the authority a resolved value came from.
 *
 * `branch` / `organization` / `platform` / `default` are the server's own words
 * (`source` in the resolver); anything else is reported as the safe default
 * rather than being labelled with an authority it might not have.
 */
export function sourceLabelKey(source) {
  switch (source) {
    case 'branch': return 'dnaSourceBranch';
    case 'organization': return 'dnaSourceOrganization';
    case 'platform': return 'dnaSourcePlatform';
    default: return 'dnaSourceDefault';
  }
}

/** The one-word state of an effective value, as an i18n key. */
export function stateLabelKey(value) {
  return value === true ? 'dnaEnabled' : 'dnaDisabled';
}

/** The settings are readable by whoever may look at the queue or manage it. */
export function mayReadSettings(user) {
  return hasPermission(user, 'queue.view') || hasPermission(user, 'org.manage');
}

/** The organization and branch writes: the capability both routes require. */
export function mayManageOrganization(user) {
  return can('org.manage', user);
}

/** The AMSDP Admin surface: `platform.admin`, this role only (Q-1). */
export function mayManagePlatform(user) {
  return can('platform.admin', user);
}

/**
 * Why the controls are disabled, as an i18n key — or `''` when they are not.
 *
 * Two different refusals, two different sentences: a reader may see the rule and
 * still not change it, and an Organization Admin is not a platform administrator.
 */
export function noticeKeyFor(user) {
  if (!mayReadSettings(user)) return 'dnaNoAccess';
  if (!mayManageOrganization(user)) return 'dnaReadOnly';
  return '';
}
