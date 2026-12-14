/* D-PO-VS02-01 / `POB-32` — a Branch Administrator manages **its own** branch.
 *
 * The Product Owner extended `branch.manage` to `branch_admin` "within their
 * assigned branch only", and expressly not organization-wide.  Two client-side
 * facts follow, and both are only worth having if they match the server:
 *
 *   1. the **creation** button is organization-wide (the server additionally
 *      requires `is_organization_wide` on `POST /api/v1/branches`), so a branch
 *      administrator must not be offered a form whose request always fails;
 *   2. the **retire/restore** buttons on a row are gated by scope, so the screen
 *      does not invite a request the server answers with a non-disclosing 404.
 *
 * The server remains the boundary (`require_branch_access`); these helpers only
 * keep the interface honest.  Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  ROLE_PERMISSIONS, canManageBranch, hasPermission, isOrganizationWide,
} from '../lib/auth.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FE = path.resolve(HERE, '..');
const PAGE = fs.readFileSync(path.join(FE, 'pages', 'branches.js'), 'utf8');

const OWN_BRANCH = 'br-own';
const OTHER_BRANCH = 'br-other';

const branchAdmin = { role: 'branch_admin', branch_id: OWN_BRANCH };
const orgAdmin = { role: 'org_admin', branch_id: OWN_BRANCH };
const superAdmin = { role: 'super_admin', branch_id: '' };
const receptionist = { role: 'receptionist', branch_id: OWN_BRANCH };

/* ------------------------------------------------------------------------- */
/* The mirror agrees with the decision                                        */
/* ------------------------------------------------------------------------- */

test('the mirror grants the branch write to the branch administrator', () => {
  assert.equal(hasPermission(branchAdmin, 'branch.manage'), true);
  assert.equal(ROLE_PERMISSIONS.branch_admin.includes('branch.manage'), true);
});

test('the operational roles gain no branch write', () => {
  for (const role of ['receptionist', 'doctor', 'assistant']) {
    assert.equal(hasPermission({ role }, 'branch.manage'), false, role);
  }
});

test('the branch administrator gains nothing organization-wide', () => {
  for (const cap of ['org.manage', 'org.create',
    'platform.admin', 'platform.cross_org']) {
    assert.equal(hasPermission(branchAdmin, cap), false, cap);
  }
});

test('POB-34: the branch administrator manages staff, and it is not org-wide', () => {
  // Granted for its own branch only — the server confines every staff route to
  // the token's branch, so the capability is not an organization-wide one.
  assert.equal(hasPermission(branchAdmin, 'staff.manage'), true);
  assert.equal(ROLE_PERMISSIONS.branch_admin.includes('staff.manage'), true);
  assert.equal(isOrganizationWide(branchAdmin), false,
    'the grant is scoped by the route, not by the role list');
  // The organization administrator keeps what it always had.
  assert.equal(hasPermission(orgAdmin, 'staff.manage'), true);
});

/* ------------------------------------------------------------------------- */
/* Organization-wide, as the server means it                                  */
/* ------------------------------------------------------------------------- */

test('only the tenant and platform administrators are organization-wide', () => {
  assert.equal(isOrganizationWide(orgAdmin), true);
  assert.equal(isOrganizationWide(superAdmin), true);
  assert.equal(isOrganizationWide(branchAdmin), false,
    'POB-32 grants a branch, never the organization');
  assert.equal(isOrganizationWide(receptionist), false);
});

/* ------------------------------------------------------------------------- */
/* Row-level management                                                       */
/* ------------------------------------------------------------------------- */

test('an organization-wide administrator manages every branch row', () => {
  assert.equal(canManageBranch(orgAdmin, { id: OTHER_BRANCH }), true);
  assert.equal(canManageBranch(superAdmin, { id: OTHER_BRANCH }), true);
});

test('a branch administrator manages only the branch in its session', () => {
  assert.equal(canManageBranch(branchAdmin, { id: OWN_BRANCH }, OWN_BRANCH), true);
  assert.equal(canManageBranch(branchAdmin, { id: OTHER_BRANCH }, OWN_BRANCH),
    false, 'the server answers 404 for this request; the screen must not offer it');
});

test('a missing branch row is never manageable', () => {
  assert.equal(canManageBranch(orgAdmin, null), false);
  assert.equal(canManageBranch(branchAdmin, {}, OWN_BRANCH), false);
});

test('a role without the capability manages nothing, whoever it is', () => {
  assert.equal(canManageBranch(receptionist, { id: OWN_BRANCH }, OWN_BRANCH),
    false);
});

/* ------------------------------------------------------------------------- */
/* What the page actually does                                                */
/* ------------------------------------------------------------------------- */

test('creation is gated on organization-wide scope, not the capability alone', () => {
  assert.match(
    PAGE,
    /const canCreate = can\('branch\.manage', u\) && isOrganizationWide\(u\)/,
    'the creation button must ask the second question the server asks');
});

test('the row actions are gated by scope', () => {
  assert.match(PAGE, /canManageBranch\(u, b\)/);
  assert.match(PAGE, /\{hasManageable&&<td>\{manageable\(b\)/);
});
