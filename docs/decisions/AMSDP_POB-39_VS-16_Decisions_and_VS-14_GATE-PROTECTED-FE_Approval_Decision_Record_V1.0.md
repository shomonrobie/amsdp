# AMSDP — PO Decisions `POB-39`: `VS-16` `D-1` (nine migrations, `D-1.f` held), `D-2` not scheduled, `D-3` `GATE-PROTECTED-FE` approved and implemented, `D-4` deferred

**Status:** `RECORDED · D-1.a–e APPROVED · D-1.f HOLD · D-1.g–i APPROVED (BLOCKED BY D-1.f) · D-2 NOT SCHEDULED · D-3 APPROVED AND IMPLEMENTED · D-4 DEFERRED · NOTHING DEPLOYED`
**Decision date:** 2026-12-17
**Recorded:** 2026-12-17
**Authority:** Product Owner instruction `AMSDP-PO-VS16-DECISIONS-01` of 2026-12-17. The instruction is recorded here in the agent's own words; no sentence is presented as the Product Owner's exact wording. It complements the standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`.
**Relies on:** `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` (the nine reviewed migrations), `docs/plan/AMSDP_VS-16_Release_Readiness_Preparation_V1.0.md` §… (where `D-1`…`D-4` were raised), `docs/decisions/AMSDP_VS-14_GATE-PROTECTED-FE_Change_Request_V1.0.md` (the exact change `D-3` approves), `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md`, `docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md`, `docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md`.
**Register position:** immediately after `POB-38` (2026-12-15). No earlier identifier is reused; no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's acts. The decisions are the Product Owner's; the implementation record and evidence below are the agent's.

---

## 1. The act recorded

The Product Owner answered the four `VS-16` open decisions, each on its own terms:

| Decision | Question | PO answer (2026-12-17) |
|---|---|---|
| **`D-1`** | Apply which of the nine pending migrations to `amsdp`? | **Eight approved individually (`D-1.a`–`e`, `D-1.g`–`i`); `D-1.f` HELD** — see §2 |
| **`D-2`** | Confirm the deployment window, the §15.4 C backup and the §15.4 F rollback demonstration | **NOT SCHEDULED** — see §3 |
| **`D-3`** | `GATE-PROTECTED-FE` — the `VS-14` change request | **APPROVED, exact changes only** — implemented, see §4 |
| **`D-4`** | `GATE-PO-ACCEPT` for the `VS-16` deliverable | **DEFERRED** — see §5 |

**Nothing is deployed, fetched, migrated, rebuilt or restarted by this instruction or by this record.** The
migration approvals are not deployment authorisation; the gate approval is not a release.

---

## 2. `D-1` — the nine pending migrations, decided individually

The review is `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §3.
Each line below answers exactly one revision, on its own:

| Decision | Revision | Migration | PO decision 2026-12-17 |
|---|---|---|---|
| `D-1.a` | `b7f3c1a90d24` | onboarding and memberships (`add_onboarding_and_staff_memberships`) | **APPROVED** |
| `D-1.b` | `c4e7a1b93f28` | invitations and role assignments (`add_staff_invitations_and_role_assignments`) | **APPROVED** |
| `D-1.c` | `d5b9e3f1a742` | role floor scope (`add_operational_role_floor_scope`) | **APPROVED** |
| `D-1.d` | `a3f7c1d9e5b2` | appointment hold expiry (`add_appointment_hold_expires_at`) | **APPROVED** |
| `D-1.e` | `c6f2a9d4e7b1` | patient accounts (`add_patient_accounts`) | **APPROVED** |
| `D-1.f` | `e9b4c2f7a1d3` | active queue-entry uniqueness (`add_active_queue_entry_uniqueness`) | **HOLD — not approved** |
| `D-1.g` | `d7c1e9f4a2b6` | platform support grants (`add_platform_support_grants`) | **APPROVED** |
| `D-1.h` | `f4b2d8e6a1c9` | verification challenges (`add_account_verification_challenges`) | **APPROVED** |
| `D-1.i` | `a7c4f1e93b58` | payments and refunds (`add_payments_and_refunds`) — head | **APPROVED** |

### 2.1 Conditions recorded with the approval

1. Approval applies **only to the exact revisions** listed above — not to "the chain", not to `head`.
2. **`D-1.f` is withheld**: migration `e9b4c2f7a1d3` must **not** be executed.
3. Before any migration execution, its exact revision, parent, contents and ordering must be **verified
   independently** against the reviewed register (`AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` §3).
4. The chain is linear: `D-1.f` blocks itself **and every revision above it**. `D-1.g`, `D-1.h` and `D-1.i` are
   approved but **unreachable** while `D-1.f` is held — they must not be skipped to or applied out of order.
5. No migration file may be modified and no migration history rewritten.
6. The approved revisions and the held revision are recorded in the PO register (this document) and reconciled
   into the review register, the release-readiness preparation and the deployment checklist.

### 2.2 What the decision set actually permits today

| Revision | Approved? | Reachable? | May it be applied today? |
|---|---|---|---|
| `b7f3c1a90d24` (`D-1.a`) | yes | yes (parent is the host revision `d1a4c7e92b38`) | **no** — `D-2` is not scheduled; nothing runs outside an authorised window |
| `c4e7a1b93f28` (`D-1.b`) | yes | yes (needs `D-1.a`) | **no** — same |
| `d5b9e3f1a742` (`D-1.c`) | yes | yes (needs `D-1.b`) | **no** — same |
| `a3f7c1d9e5b2` (`D-1.d`) | yes | yes (needs `D-1.c`) | **no** — same |
| `c6f2a9d4e7b1` (`D-1.e`) | yes | yes (needs `D-1.d`) | **no** — same |
| `e9b4c2f7a1d3` (`D-1.f`) | **HELD** | — | **no** — withheld |
| `d7c1e9f4a2b6` (`D-1.g`) | yes | **no** — its parent `D-1.f` is held | **no** |
| `f4b2d8e6a1c9` (`D-1.h`) | yes | **no** — parent chain crosses `D-1.f` | **no** |
| `a7c4f1e93b58` (`D-1.i`) | yes | **no** — parent chain crosses `D-1.f` | **no** |

**Effective boundary if a deployment window is later authorised:** the executable set is `D-1.a` … `D-1.e`
(five revisions), the chain stops at `c6f2a9d4e7b1`, and the host database's `alembic_version` would read
`c6f2a9d4e7b1` afterwards — **not** head. `D-1.g`–`D-1.i` would remain actions for a later instruction after
`D-1.f` is answered. The read-only pre-apply queries (review register §2) still apply, including the
duplicate-active-queue-entry query — which guards the **held** migration and is therefore not a precondition of
the five approved ones.

---

## 3. `D-2` — deployment window: **NOT SCHEDULED**

The window is not opened. Consequently, until a later instruction schedules one:

- **no deployment** to the Ubuntu host (`192.168.68.108`);
- **no fetch and no fast-forward** of the host repository for deployment;
- **no migration** applied to `amsdp`;
- **no rebuild, restart or replacement** of host services;
- **no dependency-down drill** (explicitly **not** authorised by this instruction);
- the migration approvals of §2 **are not deployment authorisation**.

### 3.1 Mandatory prerequisites for any future deployment window (recorded now)

| Prerequisite | Requirement |
|---|---|
| **§15.4 C — backup** | The approved database backup is produced **during** the authorised window; archive integrity verified by the documented procedure; **completion marker, table/COPY counts, pre-migration evidence, SHA-256 and an off-host copy** all verified (`docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md`); **any backup gate failure stops the deployment immediately** |
| **§15.4 F — rollback demonstration** | Performed and documented **during** the authorised window; the database preserved; **no** database downgrade, volume deletion, destructive restore or `docker compose down -v`; the documented application rollback procedure and its verification are demonstrated (`docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md`) |
| **Dependency-down readiness drill** | **NOT authorised** by this instruction; needs its own approval |

---

## 4. `D-3` — `GATE-PROTECTED-FE`: **APPROVED, exact changes only — and implemented**

The Product Owner approved the precise changes of
`docs/decisions/AMSDP_VS-14_GATE-PROTECTED-FE_Change_Request_V1.0.md`:

1. `aria-label="Menu"` → the `menuLabel` dictionary lookup;
2. `aria-label="Breadcrumb"` → the `breadcrumbLabel` dictionary lookup;
3. two `border:'1px solid #ccc'` declarations → `#767676`;
4. the English login demo hint → the `loginDemoHint` dictionary lookup, at `var(--muted-foreground)`;
5. the three dictionary keys (`menuLabel`, `breadcrumbLabel`, `loginDemoHint`) added to `frontend/lib/i18n.js`
   in **both** `DICT.bn` and `DICT.en`.

**Restrictions honoured.** Only those changes were made. No AppShell, login, authentication, layout or navigation
redesign; the login flow, session handling, `/api/v1/staff/login` call, redirect and language toggle are
untouched; no new dependency; no file outside the approved list was edited for this act (the two test files
updated are the verification the change request itself names, §4: the sweep's protected-file block and the
contrast suite).

### 4.1 The exact diff (working tree, published in the commit that carries this record)

| File | Change |
|---|---|
| `frontend/lib/i18n.js` | three keys added to `DICT.bn` after `homeT`: `menuLabel: 'মেনু'`, `breadcrumbLabel: 'ব্রেডক্রাম্ব'`, `loginDemoHint: 'ডেমো: admin · পাসওয়ার্ড হোস্টের .env ফাইলে (AMSDP_DEMO_PASSWORD)'`; the same three keys after `homeT` in `DICT.en`: `'Menu'`, `'Breadcrumb'`, `'Demo: admin · password in the host .env (AMSDP_DEMO_PASSWORD)'` |
| `frontend/components/AppShell.js` line 228 | `aria-label="Menu"` → `aria-label={tIn(locale, 'menuLabel')}` |
| `frontend/components/AppShell.js` line 229 | `aria-label="Breadcrumb"` → `aria-label={tIn(locale, 'breadcrumbLabel')}` |
| `frontend/pages/login.js` lines 32, 34 | `border:'1px solid #ccc'` → `border:'1px solid #767676'` (the two sign-in fields) |
| `frontend/pages/login.js` line 39 | `color:'#888'` + the English text node → `color:'var(--muted-foreground)'` + `{t('loginDemoHint')}` |
| `frontend/tests/vs14-localisation-sweep.test.mjs` | protected-file block flipped to a zero-findings assertion for the two files (no exemption list left); the D-3 act pinned; the three keys asserted in Bangla and English |
| `frontend/tests/vs14-contrast.test.mjs` | new test: sign-in fields `#767676` ≥ 3:1 on card and canvas, `#888` gone, `--muted-foreground` ≥ 4.5:1 |

**Recorded implementation detail — one, and it is deliberate.** The change request wrote `t('menuLabel')` /
`t('breadcrumbLabel')`. In `AppShell.js` the approved lookup is written **`tIn(locale, 'menuLabel')` /
`tIn(locale, 'breadcrumbLabel')`** — the helper the shell already uses for every other string, including the
sibling `aria-label={tIn(locale, 'branch')}` on the branch picker. The reason is stated in `frontend/lib/i18n.js`
itself: `t()` reads the session locale, which the server cannot see, so a server-rendered component that calls
`t()` produces Bangla HTML on the server and English on the first client render — "a hydration mismatch that
makes React throw away the server tree (error #418/#423)". The shell renders on the server, so `t()` there
would have introduced that defect; `tIn(locale, …)` renders **exactly** the approved strings (`মেনু` / `Menu`,
`ব্রেডক্রাম্ব` / `Breadcrumb`) from the same dictionary keys. No import line is touched. If the Product Owner
prefers the literal `t('menuLabel')` form, it is a one-line change per attribute and is left as an open note —
not a blocker, because the rendered value, the key and the attribute are the approved ones.

### 4.2 Evidence (real runs, 2026-12-17, Windows workstation)

| Check | Result |
|---|---|
| `frontend/tests/vs14-localisation-sweep.test.mjs`, `vs14-contrast.test.mjs`, `i18n-coverage.test.mjs`, `a11y.test.mjs`, `vs14-responsive.test.mjs` (together) | **37 passed, 0 failed** |
| Whole frontend suite (`npm test`, `node --test tests/*.test.mjs`) | **1,162 tests — 1,160 pass, 0 fail, 2 skipped** (the 2 skips are the pre-existing `calendar-render` SWC run-order artefact, `VS-14-OPEN-03`) |
| `npx next build` | **Compiled successfully**, 29/29 static pages generated, no warning or error |
| Prerendered `/login` HTML (`.next/server/pages/login.html`) | contains the Bangla hint `ডেমো: admin · পাসওয়ার্ড হোস্টের .env ফাইলে (AMSDP_DEMO_PASSWORD)`; the old English hint (`password in the host`) is **absent** — server-rendered Bangla evidence |
| English | asserted at dictionary level (`DICT.en.menuLabel === 'Menu'`, `DICT.en.breadcrumbLabel === 'Breadcrumb'`, `DICT.en.loginDemoHint === 'Demo: admin · password in the host .env (AMSDP_DEMO_PASSWORD)'`); the Bangla values are asserted in the same test and the two differ |
| Browser evidence | **NOT PRODUCED** — no headless browser is installed; the deployed frontend image predates this change and nothing is deployed. `VS-14-OPEN-02` remains **OPEN**; no live-browser verification is claimed |

### 4.3 `VS-14` status after the act

`VS-14` criterion 4 ("the two protected files are reported, never silently passed") is now **TESTED** in its
post-approval form: the two formerly protected files are **asserted clean**, not reported. `GATE-PROTECTED-FE`
is **CLOSED for this act** (`VS-14-OPEN-01` closed for the gate).

**`VS-14` = `IMPLEMENTED · TESTED`** — the "PARTIAL, GATE-PROTECTED-FE OPEN" qualifier is retired.
**Not `VERIFIED`** (no browser run, no independent artefact), **not `ACCEPTED`** (`D-4` is deferred).

---

## 5. `D-4` — `GATE-PO-ACCEPT`: **DEFERRED**

No `VS-14`, `VS-15` or `VS-16` Product Owner acceptance is granted by this instruction. `GATE-PO-ACCEPT`
remains open until the deployment evidence exists and the Product Owner signs.

---

## 6. What this record authorises — and what it does not

**Authorised by the instruction recorded here:** recording the decisions; implementing and testing the exact
`D-3` changes; continuing `VS-14`/`VS-15`/`VS-16` documentation and read-only preparation; reconciling the
migration register and deployment checklist with `D-1.f` held.

**Not authorised:** any deployment-window operation; any migration against `amsdp`; any action that would cross
the held `D-1.f`; any protected-file edit outside the exact `D-3` changes; any destructive database, volume or
credential operation; any production deployment or public launch; any PO acceptance claim.

**State of the environment after this work package:** the Ubuntu host and the `amsdp` database are **unchanged**
(no fetch, fast-forward, rebuild, restart, migration, seed, reset, volume or credential act); the host remains
on its pre-existing revision and the nine migrations remain **unapplied** to `amsdp`.

---

## 7. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** frontend UI/UX (§11/§12 placement, shared components,
  `lib/i18n.js`); database schema/migrations; Docker/deployment; documentation. Documents read for this record:
  the change request; the pending-migrations review register; the deployment checklist; the rollback procedure;
  the backup verification requirements; `frontend/lib/i18n.js` (`tIn` contract), `use-locale.js`, the sweep and
  contrast suites; the `VS-14` implementation report; the `VS-15` closure evidence record; `POB-38` (format
  precedent).
- **Skills: none installed** (`.clinerules` §5); none claimed.
- **Non-negotiables honoured:** no secret read or written (the demo hint names the environment variable and
  prints no password); every test named was run in this session and its real result recorded; nothing deployed;
  the held migration left held; no capability claimed beyond what was verified.
- **Written to:** `docs/decisions/` (`.clinerules` §11), registered in `docs/governance/AMSDP_Docs_Index_V1.0.md`
  and in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. No document was moved or renamed, so no
  migration-manifest entry applies.



