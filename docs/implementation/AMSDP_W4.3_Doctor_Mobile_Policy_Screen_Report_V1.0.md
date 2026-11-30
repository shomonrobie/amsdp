# AMSDP — W4.3 / MP-17 Doctor Mobile-Policy Settings Screen — Implementation Report v1.0

- **Date:** 2026-11-28
- **Work package:** WP-08 (Master Implementation Programme **W4.3**, feature **MP-17**)
- **Domain(s):** frontend UI (settings), authorization and platform-level policy, tenant isolation, audit preservation
- **Status, stated per artefact —** IMPLEMENTED **yes** · TESTED (frontend rules, server mirror, source
  contract, production build) **yes** · TESTED (backend endpoints) **no — PostgreSQL BLOCKED (B-5)** ·
  VERIFIED **no** (no browser run and no live API call on this host)
- **Report location:** `docs/implementation/` (§11). No document was moved, renamed or overwritten;
  no migration-manifest entry is required.

---

## 1. What the package asked for, and what governs it

The programme's W4.3 checklist (lines 350–356 of
`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`) asks to inspect the tested API
and current mobile policy behaviour, build the relevant admin/doctor settings UI, **clearly explain the
effect of each setting**, enforce permission and tenant scope **server-side**, and add tests proving the
policy is reflected in the doctor workflow.

Governing documents read before any code was written (§4 routing rows *Frontend UI*, *Authentication,
login, sessions, RBAC, permissions*, *Multi-tenant data* and *Backend API*):

| Document | What it decided here |
|---|---|
| `docs/product/AMSDP_Business_Rules_V1.0.md` §9.6–§9.8 | A doctor's mobile number is unique **inside an organization** (§9.8: the lookup is org-scoped, so the same number stays free at another tenant). §9.7 names the **platform administrator** — not the facility — as the only role that may relax it, and only as an exception the facility is *given*. |
| `docs/implementation/AMSDP_MP-17_Doctor_Mobile_Duplicate_Allowance_Implementation_Report_V1.0.md` | The API contract that already exists (`GET`/`PATCH /api/v1/orgs/{id}/doctor-mobile-policy`), its audit event, its default and its prospective-only semantics. This screen mirrors it. |
| `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3 (adapted `saas-frontend-ux.md`, `saas-auth-and-authorisation.md`, `saas-multitenant-data.md`) | The UI is never the safety boundary; a hidden or disabled control is not authorization; the principal's organization comes from the token, never from the request body; no second tenant column. |
| `.clinerules` §3 | Cross-tenant access fails closed as **404** (non-disclosing); audit events are append-only; a denial is recorded, never swallowed; every schema change is a forward-only migration (none here). |

The API was **read, not changed**: `backend/doctor/profile.py` already implements BR §9.6–§9.7 in full.
This package adds the missing screen and nothing on the server — **no schema change, no migration, no
backend production file modified**.

---

## 2. The API the screen mirrors (verified by reading the source, not by trusting a summary)

| Method | Route | Authority applied by the route | Notes read from the code |
|---|---|---|---|
| `GET` | `/api/v1/orgs/{org_id}/doctor-mobile-policy` | `Depends(require_permission("doctor.manage"))` + `require_org_access(org_id, service=SERVICE)(auth)` | Returns `{"organization_id", "doctor_mobile_policy": get_doctor_mobile_policy(row.config)}`. No `doctor` row is touched. |
| `PATCH` | same route | `Depends(require_permission("org.manage"))` + `require_org_access(...)` **plus** `if not getattr(auth, "is_super_admin", False): raise HTTPException(403, "only a platform administrator may change the doctor mobile-number duplicate policy")` | Body model `DoctorMobilePolicyUpdate` carries **one** field, `allow_duplicate_mobile: Optional[bool] = None`; `None` is refused as `422 "no changes supplied"`. `updated_at` (`datetime.now(timezone.utc).isoformat()`) and `updated_by` (`auth.user_id`) are written **server-side**. Audit: `organization.doctor_mobile_policy.update`, `target_type="organization"`, `target_id=row.id`, `before=before`, `after=after`, `reason="doctor mobile-number duplicate allowance"`. |

Two consequences the screen had to respect, both visible only by reading the source:

1. **The route refuses with 403, not 404**, and it does so *after* the org-scope check. A facility
   administrator can therefore **read** the policy and still **not change** it (BR §9.7). The screen
   states exactly that, rather than hiding the screen or pretending the control works.
2. **`is_super_admin` is a capability, not a role string.** `AuthContext.is_super_admin` derives from
   `platform.admin` (Q-1), so the client mirror reads the capability through `can('platform.admin', user)`
   instead of comparing a role name — if the permission matrix changes, the mirror changes with it.

---


## 3. What was built

### 3.1 `frontend/lib/doctors/mobile-policy.js` — the rules, React-free

Everything the screen decides lives in one module that a test can import without a browser:

| Export | What it decides, and why it is there |
|---|---|
| `DEFAULT_ALLOW_DUPLICATE = false` | The default is **unique**, the same value `DEFAULT_DOCTOR_MOBILE_POLICY` holds. The screen never starts from *allow*. |
| `POLICY_OPTIONS` | Exactly two choices, in BR §9.6/§9.7 order: `false` → `dmUnique` / `dmUniqueHint`, `true` → `dmAllow` / `dmAllowHint`. Frozen, so a page cannot append a third option. |
| `policyPath(orgId)` | `/api/v1/orgs/{encodeURIComponent(orgId)}/doctor-mobile-policy` — one builder for both methods, so the GET and the PATCH cannot drift apart. |
| `readView(payload)` | Reads the server's answer. **Only `=== true` counts as allow.** A missing block, a non-object block, a list, `"yes"`, `1`, or `"false"` all read as *unique* — mirroring `get_doctor_mobile_policy`, which type-checks the block for exactly that reason. A corrupt configuration must never be read as permission. |
| `draftFrom(view)` | The editable copy; starts clean, so `isDirty` is false on first paint. |
| `pendingChanges(view, draft)` | **Changed field only**: `{}` when the draft equals the server's answer, `{allow_duplicate_mobile}` when it does not. A no-op save therefore writes no audit row. |
| `isDirty(view, draft)` | Whether the save/cancel buttons mean anything. |
| `buildUpdate(view, draft)` | The PATCH body, or the reason there is none: `dmInvalid` if the draft is not a boolean (refused **before** the request, so the operator learns which control was wrong instead of receiving a coercion), `dmNoChanges` if nothing moved. The body contains `allow_duplicate_mobile` and **nothing else** — no `organization_id`, no `updated_by`, no `updated_at`. |
| `optionHintKey(value)` | The explanation shown beside a choice. |
| `isPlatformAdmin(user)`, `mayReadPolicy(user)`, `mayChangePolicy(user)` | The route's own conditions: `platform.admin`; `doctor.manage`; `org.manage` **and** `platform.admin`. |
| `noticeKeyFor(user)` | `dmNoAccess` for a caller who may not even read the rule, `dmPlatformOnly` for one who may read and not change it (BR §9.7), `''` when the controls are usable. |

### 3.2 `frontend/pages/doctor-mobile-policy.js` — the screen

One `GET` on mount — issued **only** when an organization id and `doctor.manage` are both present, so a
caller without the capability does not even send the request — then two radio buttons, a save and a cancel.

- **The rule shown is the server's answer**, never a frontend default (`readView` on the payload, both on
  first load and after a successful PATCH).
- **Two distinct refusals, in the server's own terms.** No `doctor.manage` → `dmNoAccess` ("reading this
  policy needs the `doctor.manage` capability"), and no request is made. Can-read-cannot-change →
  `dmPlatformOnly` ("only a platform administrator may change this policy (BR §9.7); you can see it, but
  not change it"), radios disabled, save/cancel not rendered (`{mayChange && (`).
- **The effect of each setting is stated, not implied.** Each option carries a one-line hint
  (`dmUniqueHint` / `dmAllowHint`); a `dm-prospective` paragraph says a change is **prospective** — no
  doctor row is created, merged or deleted, and withdrawing the allowance leaves existing duplicates in
  place because appointments and the append-only audit trail reference them; a `dm-gates` paragraph says
  the platform administrator is the only role that may change it.
- **The save is only offered when it means something** (`disabled={saving || !isDirty(view, draft)}`), and
  the operator can cancel back to the server's answer.
- **`updatedAt` is displayed only when the server sends it** — the `GET` does not report it, the `PATCH`
  does — and it is never computed on the client.
- **Errors are shown as they arrived.** A 404 for a foreign organization, a 403 and a 422 are rendered
  verbatim (`t('dmSaveFailed') + ': ' + e.message`); nothing is reworded into a friendlier claim.
- Test ids for the suite: `dm-form`, `dm-option-true`, `dm-option-false`, `dm-read-only`,
  `dm-prospective`, `dm-gates`, `dm-updated`, `dm-save`, `dm-reset`.

**A disabled radio button is not authorization.** The screen states a limit; the route still enforces both
capabilities and the `is_super_admin` check independently, on every request.

### 3.3 Navigation and language

- `frontend/components/AppShell.js` — one navigation entry, `{ href: '/doctor-mobile-policy', perms:
  ['doctor.manage', 'org.manage'], key: 'doctorMobilePolicy' }`, beside the other settings entries. The
  permission list matches the routes: `doctor.manage` to see the screen, `org.manage` to reach the
  settings area.
- `frontend/lib/i18n.js` — **19** `dm*` keys plus `doctorMobilePolicy`, added in **both** `bn` and `en`
  (the single dictionary introduced by MP-28). No page-local dictionary and no page-local translator.

## 4. Tests and evidence

`frontend/tests/doctor-mobile-policy.test.mjs` — **22 tests, all green** (`node --test
tests/doctor-mobile-policy.test.mjs`).

| Group | What is asserted |
|---|---|
| Endpoint | `policyPath` builds `/api/v1/orgs/{org}/doctor-mobile-policy` and **escapes** the id. |
| Default and read rule | `DEFAULT_ALLOW_DUPLICATE === false`; `readView({})`, `null`, `''`, a non-object block, a list, `"yes"`, `1` and `"false"` **all** read as unique; only `true` reads as allow; `organization_id`, `updated_at`, `updated_by` are carried when present. |
| Draft and body | A fresh draft is clean; a no-op yields `{ok: false, error: 'dmNoChanges'}`; one change yields `{ok: true, body: {allow_duplicate_mobile}}` and **exactly one key**; a non-boolean draft is refused as `dmInvalid` before any request is built. |
| Options | Exactly two, in BR order, each with a distinct hint key. |
| Authority | `mayReadPolicy` ⇔ `doctor.manage`; `mayChangePolicy` ⇔ `org.manage` **and** `platform.admin`; `noticeKeyFor` returns `dmNoAccess` / `dmPlatformOnly` / `''` in the three cases. |
| **Server mirror** | The test opens `backend/doctor/profile.py` and asserts the contract it mirrors *still exists*: `require_permission("doctor.manage")` on the GET, `require_permission("org.manage")` **plus** `is_super_admin` on the PATCH, the `"only a platform administrator may change the doctor "` refusal, `"no changes supplied"`, the audit `"organization.doctor_mobile_policy.update"` with `target_type="organization"` and `before=`/`after=`, `updated_at`/`updated_by` written server-side, `require_org_access`, and **no** `data.organization_id` (the tenant never comes from the body). The helper mirror is pinned too: `get_doctor_mobile_policy` with `isinstance(block, dict)` inside the read, `doctor_mobile_must_be_unique`, and `merge_doctor_mobile_policy`. |
| Source contract | The page PATCHes the tested path, contains **no** `PUT`/`DELETE`, builds **no** inline body, and carries neither `organization_id:` nor `updated_by:`; `disabled={!mayChange}` and the `{mayChange && (` gate are present; the file closes like a component file. |
| Reachability | The `/doctor-mobile-policy` navigation entry exists in `AppShell.js` and requires the two capabilities. |
| i18n parity | Every caption the screen uses exists and is **non-empty in both** `bn` and `en`; the `dm*` key sets are equal across languages; the Bangla block is a real translation (length floor), not a copy of English. |

**Suite and build, as run in this window**

| Command | Result |
|---|---|
| `node --test tests/doctor-mobile-policy.test.mjs` | **`tests 22 · pass 22 · fail 0`** |
| `npm test` (whole frontend suite) | **`tests 606 · pass 604 · fail 0 · skipped 2`** (from 584/582/0/2 — the 22 new tests, and nothing else moved); captured to `var/w43_fe_tests.txt` |
| `npm run build` | **✓ Compiled successfully**; `/doctor-mobile-policy` **1.71 kB / 113 kB**, prerendered, like its neighbouring settings pages; captured to `var/w43_build.txt` |
| `pytest` on the doctor mobile-policy tests | **not run** — no PostgreSQL on this host (B-5) |

The two skipped tests are the pre-existing skips, unchanged; there are **no failing tests and none
suppressed**.

### 4.1 What is *not* tested, and why

| Unproven | Why | Where it would be proven |
|---|---|---|
| The route's own `200` / `403` pair (a facility administrator refused, a platform administrator allowed) | Needs a live database and a token | `backend/doctor/tests/test_doctor_mobile_duplicates.py` (12 tests — they **collect**, `12 tests collected in 2.40s`, and stop at `pool.connect()`) |
| The audit row's `before`/`after` and the persisted `updated_at` / `updated_by` | Same | Same file, plus a `psql` read-back |
| A cross-tenant `404` on both methods | Same | Same file (the `require_org_access` case) |
| The browser round trip: choose *allow*, save, reload, see *allow*, and a second doctor with the same number now registering | Needs a running API and browser | A demo walkthrough; recorded as **not performed** |
| "The policy is reflected in the doctor workflow" (W4.3's last checklist item) | The create/update paths (`mobile_in_use` → `assert_mobile_available`) are MP-17's code and already carry 29 database-free tests; **this package changed none of them** | `backend/tests/test_doctor_mobile_policy.py`, `test_doctor_mobile_enforcement.py` (green in MP-17), plus the API tests above |

No claim in this report rests on a test that did not run.

---


## 5. Defects found and repaired on the way

1. **`frontend/tests/queue-settings.test.mjs` carried two stray `});`** (around lines 84 and 198). Each one
   closed a `test(...)` block early, so the remaining `assert` calls in those tests ran as bare statements
   at file scope — they still threw on failure, but the tests no longer reported as tests, and the file no
   longer said what it did. Both repaired. This is the same brace-closure class of defect that W4.2 found
   in a *page*; here it was in a *test*, which is worse, because a broken test file can look green.
2. **The closure regression guard was extended** from `['schedule-blocks.js', 'queue-settings.js']` to
   include `'doctor-mobile-policy.js'` (`frontend/tests/schedule-blocks.test.mjs`), so the new page cannot
   regress into "compiles but renders nothing" without turning the suite red.
3. Two of my own test-file defects were caught by running the file and fixed: a source-scan window too
   small for the helper it reads (`{0,400}` → `{0,1200}`) and a Bangla length floor set above what a
   correct translation needs (`>= 18` → `>= 16`). Both were over-strict assertions, not product defects.

---

## 6. Limitations and open items

- **Nothing is VERIFIED** (`.clinerules` §7). No browser run, no live API call, no database read-back:
  PostgreSQL remains **BLOCKED (B-5)** on this host. The screen's behaviour against a real server is
  reasoned from the source and pinned by source-level tests, not observed.
- **The organization id comes from `getUser()`** — the authenticated token on the client — and the route
  independently applies `require_org_access`. A foreign id in a request would be a `404`, never a `403`; the
  screen offers no field to type one.
- **A platform administrator who does not hold `doctor.manage`** cannot read the policy, because the GET's
  capability is `doctor.manage`, not `platform.admin`. That asymmetry is the server's, not the screen's, and
  it is reported rather than papered over: the screen shows `dmNoAccess` in that case.
- **The screen cannot relax the platform gate.** There is no bypass, override or force control, by design:
  BR §9.7 makes the allowance a platform-level exception the facility is *given*.
- **No CSRF, throttling or payload-size change** was made; the PATCH goes through the existing `apiFetch`
  path like every other settings screen.

---

## 7. Governance and skill compliance (`.clinerules` §6)

**Applicable governance documents** (§4 rows *Frontend UI*, *Authentication / RBAC*, *Multi-tenant data*,
*Backend API*): `saas-frontend-ux.md`, `saas-auth-and-authorisation.md`, `saas-multitenant-data.md`,
`saas-application-security.md` — each **as adapted** in
`docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3. Product authority:
`docs/product/AMSDP_Business_Rules_V1.0.md` §9.6–§9.8. Navigation: `docs/governance/AMSDP_Docs_Index_V1.0.md`
read first, then the MP-17 implementation report for the API contract.

**Skills: none installed and none used** (`.clinerules` §5). No skill package exists in this workspace, so
the governance documents did the work; no skill usage is claimed.

**How the instructions were followed, with evidence**

- *UI is never the safety boundary* — the page only disables controls and states the requirement; the
  route's `require_permission` and `is_super_admin` are asserted by the mirror tests (§4).
- *Principal's org from the token, never the body* — the body is one field; `organization_id:` and
  `updated_by:` are asserted **absent** from the page, and `data.organization_id` absent from the route.
- *Cross-tenant fails closed as 404* — the screen names no organization it was not given;
  `require_org_access` is asserted present in both routes.
- *Audit is append-only; a no-op writes nothing* — `pendingChanges` returns `{}` when nothing moved, so the
  screen cannot cause an empty audit row; the audit action, target type and `before`/`after` are asserted as
  read from the source.
- *Denials are recorded, never silent* — the 403 message is displayed verbatim, and the screen's own refusal
  texts (`dmNoAccess`, `dmPlatformOnly`) say which rule applies.
- *Secrets never travel* — nothing in the new files reads, logs or transmits a credential, token or hash.
- *No ad-hoc schema change* — no schema change and no migration in this package.
- *Evidence standard* — IMPLEMENTED and TESTED are claimed with the commands and their output quoted above;
  VERIFIED is **not** claimed, and §4.1 states what would be needed to earn it.

**Deviations and exceptions:** none from the governance rules. The only deliberate non-invention is the
absence of any bypass control, which BR §9.7 requires.

---

*Written to `docs/implementation/` per `.clinerules` §11. No document was moved, renamed or overwritten, so
no migration-manifest entry applies. Registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 72
and in the Work Package Execution Register as **WP-08**.*

---
