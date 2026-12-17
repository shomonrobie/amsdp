# AMSDP — PO Decisions `POB-40`: `D-5` `VS-14` contrast follow-up approved and implemented, `D-6` foreign branch-session read retained

**Status:** `RECORDED · D-5 APPROVED AND IMPLEMENTED · D-6 RETAIN CURRENT BEHAVIOR · D-1...D-4 UNCHANGED · NOTHING DEPLOYED`
**Decision date:** 2026-12-17
**Recorded:** 2026-12-17
**Authority:** Product Owner instruction `AMSDP-PO-DECISIONS-D5-D6-01` of 2026-12-17. The instruction is recorded here in the agent's own words; no sentence is presented as the Product Owner's exact wording. It complements the standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01` and does not amend `AMSDP-PO-VS16-DECISIONS-01`.
**Relies on:** `docs/decisions/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Change_Request_V1.0.md` (the exact change `D-5` approves), `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md` (the reaffirmed `D-1`…`D-4`), `docs/testing/AMSDP_VS-15_Closure_Evidence_Record_V1.0.md` §12.2 (the finding `D-6` answers), `docs/implementation/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Implementation_Report_V1.0.md` (the implementation evidence of `D-5`).
**Register position:** immediately after `POB-39` (2026-12-17). No earlier identifier is reused; no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's acts. The decisions are the Product Owner's; the implementation record and evidence below are the agent's.

---

## 1. The acts recorded

| Decision | Question | PO answer (2026-12-17) |
|---|---|---|
| **`D-5`** | Approve the `VS-14` contrast follow-up change request? | **APPROVED — exact changes only** — see §2 |
| **`D-6`** | Should `GET /api/v1/branches/{branch}/sessions` answer a foreign `org_admin` with 404 instead of `200 []`? | **RETAIN CURRENT BEHAVIOR** — see §3 |

**Nothing is deployed, fetched, migrated, rebuilt or restarted by this instruction or by this record.** `D-5` is
an approved code change with no deployment; `D-6` approves the behaviour that already exists.

---

## 2. `D-5` — `VS-14` contrast follow-up: **APPROVED, exact changes only — and implemented**

The Product Owner approved the precise changes of
`docs/decisions/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Change_Request_V1.0.md`:

1. `frontend/pages/onboarding.js` — the two affected inline field borders `#ccc` → `#767676`;
2. `frontend/pages/staff-roles.js` — the four affected inline field borders `#ccc` → `#767676`;
3. the exact proposed contrast regression test added to `frontend/tests/vs14-contrast.test.mjs`;
4. the test verifies the minimum **3:1** non-text contrast ratio and catches the original defect;
5. the relevant frontend tests and the complete frontend test suite run;
6. `npx next build` run;
7. real results, exact file changes and evidence recorded in the `VS-14` follow-up report, the execution register
   and the Docs Index;
8. committed and published through the existing authorised publication procedure (`.clinerules` §14).

**Restrictions honoured.** Only the two identified pages and the one authorised test file were changed for this
follow-up. `frontend/components/AppShell.js` and `frontend/pages/login.js` were **not** touched. No form was
redesigned, no unrelated styling changed, no dictionary key or copy changed, no `--border` token decided
(`VS-14-OPEN-05` stays open). No live-browser verification is claimed; no overall `VS-14` verification and no
Product Owner acceptance is claimed (`D-4` remains DEFERRED).

### 2.1 The exact diff (published in the commit that carries this record)

| File | Line | Change |
|---|---|---|
| `frontend/pages/onboarding.js` | 28 (`const field = { … }`) | `border: '1px solid #ccc'` → `border: '1px solid #767676'` (the style object applied by the one `<input>` and one `<select>`) |
| `frontend/pages/staff-roles.js` | 36 (`const field = { … }`) | `border: '1px solid #ccc'` → `border: '1px solid #767676'` (the style object applied by two `<select>` and two `<input>`) |
| `frontend/tests/vs14-contrast.test.mjs` | appended test | `the onboarding and staff-roles field borders meet the 3:1 non-text floor` — verbatim from the change request §3; no existing assertion changed |

### 2.2 Evidence (real runs, 2026-12-17, Windows workstation)

| Check | Result |
|---|---|
| New test against the **unmodified** pages (test-first run) | **failed** — `onboarding.js: the field border is back on the 1.61:1 #ccc grey`; the test catches the original defect |
| `frontend/tests/vs14-contrast.test.mjs` after the two edits | **10 tests — 10 pass, 0 fail** |
| Whole frontend suite (`npm test`) | **1,163 tests — 1,161 pass, 0 fail, 2 skipped** (the pre-existing `calendar-render` skips, `VS-14-OPEN-03`) |
| `frontend/tests/vs14-localisation-sweep.test.mjs` | **6 tests — 6 pass, 0 fail** (a colour value does not enter that sweep) |
| `npx next build` | **Compiled successfully**, static pages **29/29**, no warning or error |
| Browser evidence | **NOT PRODUCED** — no headless browser is installed and nothing is deployed; `VS-14-OPEN-02` remains OPEN; no live-browser verification is claimed |

The full report is `docs/implementation/AMSDP_VS-14_CONTRAST-FOLLOW-UP_Implementation_Report_V1.0.md`.

---

## 3. `D-6` — foreign branch-session read: **RETAIN CURRENT BEHAVIOR**

**Route:** `GET /api/v1/branches/{branch}/sessions`.
**Finding recorded 2026-12-17:** probed with another tenant's branch as `org_admin`, the route answers
**`200 []`** when the branch belongs to another organization and no caller-visible sessions exist
(`docs/testing/AMSDP_VS-15_Closure_Evidence_Record_V1.0.md` §12.2). An unknown branch id answers the identical
`200 []`, so the endpoint is not an existence oracle.

**PO decision (2026-12-17): RETAIN CURRENT BEHAVIOR.** The requirements recorded with it:

1. The behaviour is **not** changed to 404.
2. Access is **not** broadened and no foreign session data is exposed.
3. Organization-scoped filtering is preserved (`list_branch_sessions` filters on
   `ScheduleSession.organization_id == auth.organization_id`).
4. The regression test proving the current response is retained:
   `test_the_branch_session_read_is_scoped_rather_than_refused` in
   `backend/tests/test_vs15_behavioural_isolation_sweep.py`.
5. Recorded in the PO decision register (this document, `POB-40`).
6. The response is an **intentional, approved exception** to the otherwise common foreign-resource **404**
   behaviour: the route is admitted by `require_branch_access`, treats branch scope as a within-tenant control,
   and answers a caller-filtered list rather than refusing the request. The exception is approved because the
   response discloses nothing (no row crosses tenants; a missing id and a foreign id are indistinguishable).
7. Kept **distinct** from the separate audit-target read finding recorded earlier in the VS-15 closure record,
   which remains its own documented non-404 with its own pin — `D-6` decides only the branch-session list.
8. The finding and its test evidence are preserved in the VS-15 documentation (closure record §12.2, and the
   `D-6` addendum §13).

### 3.1 Evidence that the behaviour is unchanged (real run, 2026-12-17)

- **No production code was changed for `D-6`.** The only backend file in the carry-over work package is the
  test module `backend/tests/test_vs15_behavioural_isolation_sweep.py`, as published in commit `17b68e2`.
- The sweep re-ran on the dedicated test database: `amsdp_test`, role `amsdp_test_runner`, connected database
  and least-privilege verified by `_tools/amsdp_test_db_env.ps1 -Verify` (test-database Alembic revision
  `a7c4f1e93b58`). Result: **6 passed in 21.01 s**, including
  `test_the_branch_session_read_is_scoped_rather_than_refused` (foreign probe → `200 []`; unknown id → `200 []`).
- `amsdp` (the development/demo database of record) was not touched by this work package.

**Scope note.** `D-6` decides the branch-session list only. It is not a general statement about other scoped
reads, it amends no other route, and it does not authorise broadening any access.

---

## 4. Existing decisions reaffirmed and unchanged

| Decision | State after this instruction |
|---|---|
| `D-1.a` … `D-1.e` | Individually approved — unchanged |
| `D-1.f` (`e9b4c2f7a1d3`) | **HOLD — do not execute** — unchanged. The zero-row pre-check recorded 2026-12-17 (`docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §7) **does not authorise execution** of that migration |
| `D-1.g` … `D-1.i` | Approved but **unreachable** while `D-1.f` blocks the linear migration chain — unchanged |
| `D-2` | Deployment window **NOT SCHEDULED** — unchanged |
| `D-3` | Exact protected frontend changes previously approved and implemented — unchanged |
| `D-4` | PO acceptance **DEFERRED** — unchanged |

---

## 5. Deployment and database restrictions recorded with this instruction

No deployment authorisation is granted. The instruction forbids: applying migrations to `amsdp`; fetching or
fast-forwarding the Ubuntu host for deployment; rebuilding, restarting or replacing host services; changing
database data, volumes or credentials; executing a deployment-window operation; performing the dependency-down
drill. Development and test work continues in the authorised environments, verifying database identity and
using `amsdp_test_runner` for test-database execution.

**State of the environment after this work package:** the Ubuntu host and the `amsdp` database are **unchanged**
by this work package — no deployment, migration, fetch, fast-forward, rebuild, restart, seed, reset, volume or
credential change was made on the host. The only host-side activity was the **read-only test-database sweep**,
run from the Windows workstation against `amsdp_test` on the Ubuntu PostgreSQL over TCP with the least-privilege
role `amsdp_test_runner`; `amsdp` was not touched. *(Wording corrected 2026-12-17: the sentence previously read
"no host contact at all was made", which overstated the position against the same paragraph's own `amsdp_test`
mention. The decision itself is unchanged; the correction is recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §169.)*

---

## 6. What this record authorises — and what it does not

**Authorised by the instruction recorded here:** implementing, testing and publishing the exact `D-5` changes;
recording `D-6` and retaining its regression test and documentation; continuing `VS-15` closure evidence,
arranging the human second-operator walkthrough, and continuing `VS-16` read-only release preparation.

**Not authorised:** any deployment, migration execution, broader protected-file change, dependency-down drill,
data/volume/credential change, or final PO acceptance. `D-5` authorises the exact contrast follow-up; `D-6`
approves retention of the existing response behaviour. Neither is a release.

**Continuation after this work package (instruction §5):** `VS-15` closure evidence continues;
`VS-15-OPEN-01` (second-operator walkthrough) still needs a **person other than Cline** to sign the worksheet
(`docs/operations/AMSDP_Second_Operator_Runbook_Walkthrough_V1.0.md` §6); `VS-16` read-only release preparation
continues with `D-2` NOT SCHEDULED; every unresolved gate and open item is preserved as listed in
`docs/testing/AMSDP_VS-15_Closure_Evidence_Record_V1.0.md` §8 and §12, and no verification, deployment or PO
acceptance is claimed without the corresponding evidence and explicit approval.

---

## 7. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** frontend UI/UX (`saas-frontend-ux.md` as adapted, shared
  components, `frontend/tests/`); backend API (the retained scoped read); multi-tenant data (organization-scoped
  filtering preserved); documentation (§11/§12 placement and registration).
- **Documents read for this record:** the contrast follow-up change request; `POB-39` (format precedent); the
  `VS-15` closure evidence record §12; the `VS-14` implementation report §7/§9; `frontend/pages/onboarding.js`,
  `frontend/pages/staff-roles.js`, `frontend/tests/vs14-contrast.test.mjs`,
  `backend/tests/test_vs15_behavioural_isolation_sweep.py`; `docs/governance/AMSDP_Docs_Index_V1.0.md` (the
  `decisions/` table).
- **Skills: none installed** (`.clinerules` §5); none claimed.
- **Non-negotiables honoured:** no secret read or written; every test named was run in this session and its
  real result recorded; nothing deployed; `D-1.f` left held; no capability claimed beyond what was verified; the
  access rules were not weakened by `D-6` (scoping unchanged, no row crosses tenants).
- **Written to:** `docs/decisions/` (`.clinerules` §11), registered in `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (Revision 209) and in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§167, §168). No document was
  moved or renamed, so no migration-manifest entry applies (`.clinerules` §11).

