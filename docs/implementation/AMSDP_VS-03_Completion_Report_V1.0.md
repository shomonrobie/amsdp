# AMSDP `VS-03` Completion Report — self-service organisation onboarding with idempotent, replay-safe provisioning

**Version:** 1.0 · **Date:** 2026-12-13 · **Slice:** `VS-03` (task list §`VS-03`, `P1`–`P13`)
**Status:** **`READY FOR PO REVIEW`** — 5 of 5 acceptance criteria met
**Evidence level (`.clinerules` §7):** **`IMPLEMENTED` · `TESTED`** — **not `VERIFIED`** (nothing deployed, no browser
driven against a deployed build) and **not `ACCEPTED`**.

> **Authorisation.** Continued under the Product Owner's batch instruction (2026-12-13) to proceed with `VS-03` and then
> `VS-04` without waiting for a separate `VS-02` acceptance decision, under the standing delegation
> `AMSDP-AI-DELEGATION-LOOP-001`. `GATE-IMPL` for this slice is that instruction. **`GATE-MIG` is per-migration and was
> engaged only for the dedicated test database** — see §7, where the one open item is stated.

---

## §1 What the slice set out to prove

`P2`: a requester submits the onboarding form, retries after a timeout, and gets **one** organisation — not two — with
themselves as Org Admin and able to sign in (`POB-17`).

The mechanism, in one paragraph. The idempotency key is a **column with a unique constraint**, not a service check. The
first submission inserts the key row, the organisation, its optional first branch, the Org Admin's staff row, that
person's **managed** membership and one audit event in a **single transaction**; the stored response is the body the
caller received, so a replay reproduces it rather than recomputing it. A loser in a race blocks on the unique index
until the winner commits, then reads the winner's committed row and answers `200` with the same body. A failure at any
point rolls the key back with the half-built tenant, so the retry the caller makes after a `500` provisions properly.
A refusal is audited **outside** the rolled-back act, which is the two-audit-classes rule architecture `JR-08` records.

## §2 Acceptance criteria — result

| # | Criterion (`P7`) | Where it is proved | Result |
|---|---|---|---|
| 1 | Replaying the same request returns the original result and creates nothing new (organisation count unchanged) | `test_replay_returns_the_original_result_and_creates_nothing` — compares the replay body to the first body for equality, and the four counts (orgs, memberships, keys, audit) before/after | **PASS** |
| 2 | The same key with a different payload returns `409` and creates nothing | `test_same_key_different_payload_is_refused_and_creates_nothing` — `409`, org count unchanged, no second key row, one `onboarding.rejected` audit row added | **PASS** |
| 3 | Twenty concurrent identical submissions produce exactly one organisation and one membership | `test_twenty_concurrent_identical_submissions_produce_one_tenant` — twenty concurrent calls to the route function itself (not a single-threaded client), asserting exactly one `201`, nineteen `200`, one distinct body, one organisation, one membership, one key, one audit event | **PASS** |
| 4 | A failure mid-provision leaves **no ownerless tenant** — proved by fault injection | `test_failure_mid_provision_leaves_no_ownerless_tenant` — `_create_admin_membership` (which runs *after* the organisation and branch were flushed) is patched to raise; the test asserts no organisation, no user and **no key row** survive, then retries and gets `201` | **PASS** |
| 5 | Every provisioning outcome, including a rejected duplicate, is audited exactly once | Criterion 1 asserts one `organization.onboarded`; criterion 2 asserts exactly one added `onboarding.rejected`; the replay test asserts the count does **not** move. A replay is the same outcome, not a second one | **PASS** |

Two further properties the slice states are pinned in the same module: a taken organisation code and a taken username
are answered with the **same** status and the **same** sentence (`test_duplicate_code_and_duplicate_username_are_indistinguishable`),
and the key itself is required and bounded (`test_the_idempotency_key_is_required_and_bounded`).

## §3 Data and schema

**Migration `b7f3c1a90d24_add_onboarding_and_staff_memberships.py`**, `down_revision = 'd1a4c7e92b38'` (the single head
`POB-33` re-confirmed). Forward-only, idempotent: every object is created only when it is absent, and the partial index is
`CREATE UNIQUE INDEX IF NOT EXISTS`. `downgrade()` drops exactly what `upgrade()` created.

| Table | Columns that matter | Constraint that does the work |
|---|---|---|
| `onboarding_requests` | `idempotency_key`, `payload_hash` (SHA-256 of canonical JSON), `outcome`, `organization_id`, `first_branch_id`, `admin_staff_user_id`, `response` (JSON) | `uq_onboarding_idempotency_key` — the arbiter for every replay and every race |
| `staff_memberships` | `staff_user_id`, `organization_id`, `branch_id`, `role`, `managed`, `status`, `withdrawn_at` | `uq_staff_membership_person_org`; **`uq_staff_managed_membership`** — `UNIQUE (staff_user_id) WHERE managed IS TRUE AND withdrawn_at IS NULL` |

`POB-21` is enforced by that last index, not by a service check: `branch_admin` is not a managed role, `org_admin` and
`amsdp_admin` are, and a **suspended** membership still occupies the slot (`D-03`); only withdrawal frees it.
`MANAGED_ROLES` names the set in the module so the index and the writer cannot disagree.

`P10`'s "no existing row rewritten" holds: both tables are new. Nothing in `organizations`, `branches` or `staff_users`
is altered, backfilled or re-typed.

## §4 Security, tenancy and audit (`P9`)

| Requirement | How it holds |
|---|---|
| The requester cannot attach the request to an existing organisation | The route accepts **no** organisation identifier. The tenant is created; it is never selected |
| The new Org Admin's scope derives from the new organisation only | The staff row and the membership are written with `org.id` in the same transaction; the token the person later receives carries that organisation |
| Differing responses must not reveal whether a username or organisation exists | One sentence (`_DUPLICATE`) for both collisions, asserted equal in the test. The idempotency-key refusal has its own sentence because it discloses nothing about tenants |
| Denials are recorded | `_audit_refusal` commits a refusal on its own, to `audit_events` when a tenant can be identified and to `platform_audit_events` when none can — never invented, never swallowed |
| No secret in a log, report or commit | The password is hashed with bcrypt inside the transaction and never logged; this report carries no credential |

**One design note a reviewer should weigh.** The route is the only unauthenticated write in the platform, so it is also
the only place where an "exactly once" guarantee is asked of an anonymous caller. Two of its refusals are deliberately
**coarse**: `409` for a taken code and `409` with the same words for a taken username. That is `P9` obeyed literally —
no existence oracle — and it means the form cannot tell a requester *which* field clashed. The alternative (a precise
message) is one probe away from an account-enumeration endpoint, and the owner's rule is that a public interface is not
allowed to become one.

## §5 Frontend (`P11`)

| Piece | What it is |
|---|---|
| `frontend/pages/onboarding.js` | Public, mobile-first form: labels above full-width inputs, a native `<select>` for the type, `noValidate` with our own messages, `aria-invalid`/`aria-describedby` per field, `role="alert"` for errors and `role="status"` for progress and success |
| `frontend/lib/onboarding.js` | The pure helpers: canonical JSON, payload building, validation as `{field, key}`, one **key per form held in `sessionStorage` against a form fingerprint**, `readOutcome`, `OUTCOME_KEYS` |
| `frontend/lib/i18n.js` | 24 new keys in **both** locales (`bn` first) |
| `frontend/next.config.js` | `/api/v1/onboarding/:path*` → organization service. Without it the page's fetch reads Next's own 404 through the browser origin — the `INT-4` defect, caught by the existing `next-config-rewrites` scan on the first full run |

Three properties the page must not break, and does not: **one click is one request** (`if (busy) return` plus a disabled
button), **no success screen before the server confirms** (the panel is reachable only from `created`/`replayed`), and
**a network failure keeps the key** so the retry takes the replay path. An edited form gets a new key, because the same
key with a different payload is the server's `409`.

## §6 Evidence — commands and real results

Every database act below was a `pytest` run against the **dedicated test database** `amsdp_test` on the Ubuntu host,
reached with `_tools/amsdp_test_db_env.ps1` and executed as the least-privilege role `amsdp_test_runner`.

| # | Run | Result |
|---|---|---|
| 1 | `. _tools/amsdp_test_db_env.ps1 -DbUser amsdp -Migrate` | `Running upgrade d1a4c7e92b38 -> b7f3c1a90d24` — the chain applied to `amsdp_test` only |
| 2 | Same script with the default `-DbUser amsdp_test_runner -Migrate` (attempted first) | **Refused**: `permission denied for schema public`. Useful evidence, not a defect — the test role is genuinely DML-only, so DDL is a separate, named act |
| 3 | `. _tools/amsdp_test_db_env.ps1 -Verify` | `connected database = amsdp_test; role = amsdp_test_runner; alembic revision = b7f3c1a90d24`; least-privilege check passed |
| 4 | `pytest tests/test_onboarding_provisioning.py -q` | **8 passed, 0 failed** (6.89 s), 32 warnings — all the pre-existing Pydantic `.dict()` deprecation |
| 5 | `pytest tests/test_role_coverage.py tests/test_collection_purity.py -q` | **47 passed, 0 failed** (9.05 s) |
| 6 | Independent read of the database (psycopg2, no product code) | Indexes present: `uq_onboarding_idempotency_key`, `uq_staff_membership_person_org`, `uq_staff_managed_membership`, `idx_onboarding_created`, `idx_staff_membership_org`, `idx_staff_membership_staff`, both primary keys. Predicate read back verbatim: `CREATE UNIQUE INDEX uq_staff_managed_membership ON public.staff_memberships USING btree (staff_user_id) WHERE ((managed IS TRUE) AND (withdrawn_at IS NULL))`. `alembic_version` = `b7f3c1a90d24` |
| 7 | `alembic check` | Reports drift — **all of it pre-existing and none of it this slice's**: `announcement_platform_config` and `voice_packs` exist in the database but are not modelled, two nullability mismatches (`platform_audit_events.reason`, `schedule_blocks.status`) and the removed index `idx_rate_bucket_window`. It reports **no** drift for `onboarding_requests` or `staff_memberships`, which is the check that matters here |
| 8 | `frontend && npm test` (first full run) | **1091 tests, 1088 passed, 1 failed, 2 skipped** — the failure was `next-config-rewrites`: `/api/v1/onboarding` had no proxy rule. Fixed by adding the rewrite, not by weakening the scan |
| 9 | `frontend && npm test` (after the fix) | **1091 tests: 1089 passed, 2 skipped, 0 failed**, exit 0 |
| 10 | `frontend && node --test tests/onboarding.test.mjs` | **13 passed, 0 failed** |

**One test was written wrongly first and corrected.** `an edited form gets a new key` injected a deterministic generator
that returned the *same* constant for both calls, so it could not distinguish "new key" from "held key". The generator
now returns a distinct value per call; the assertion was strengthened, not relaxed.

## §7 What this report does not claim, and what stays open

1. **`GATE-MIG` for `amsdp` is open.** The migration has been applied to `amsdp_test` and to nothing else. It has **not**
   been applied to `amsdp`, the development/demo database of record, and a deployment that needs it must stop and ask
   (`.clinerules` §15.3). No `upgrade`, `downgrade`, `stamp`, DDL or seed touched `amsdp` in this cycle.
2. **Not `VERIFIED`.** Nothing was deployed and no browser was driven against a deployed build. The interface evidence is
   the Node test suite plus the page's source contract; a `next build` was **not** run for this slice.
3. **The page is not linked from the shell.** `frontend/components/AppShell.js` is owner-authored and needs
   `GATE-PROTECTED-FE`. `/onboarding` is reachable by URL; adding a navigation entry is a separate, approved act.
4. **Pre-existing `alembic check` drift** (§6 row 7) is reported, not repaired — repairing it would be an unapproved
   schema change outside this slice.
5. **Out of scope by `P5`, not by omission:** the platform admin console (VS-11), subscription/billing (VS-13), and
   e-mail/SMS verification of the requester — verification is **not faked** while `GATE-MSG` is unpassed.
6. **No deployment** was made. `.clinerules` §15 permits a routine one; it was not needed for the slice to be reviewable,
   and the batch instruction for this cycle is implementation and publication.

## §8 Governance and skill compliance (`.clinerules` §2 step 11, §6)

| Item | Evidence |
|---|---|
| Documents read before coding (§12) | `docs/governance/AMSDP_Docs_Index_V1.0.md` (implementation and decision tables, Revisions 179–185); `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4 gates and `VS-03` `P1`–`P13`; `docs/decisions/AMSDP_POB-33_Alembic_Head_Reconciliation_Decision_Record_V1.0.md`; `docs/decisions/AMSDP_POB-32_…Decision_Record_V1.0.md`; `docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md` (`D-03`, `C-03`) and the `POB-21` reconciliation rows; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §125–§126 as the entry format |
| Governance domains applied (§4) | Backend API/service; multi-tenant data; database schema and migrations; auth/authorisation (the one unauthenticated act); audit; frontend UX and i18n; documentation |
| Skills | **None installed.** None claimed. The governance documents in §4's rows were used instead, as §5 requires |
| §3 non-negotiables | No secret logged or committed; the tenant is created, never selected from the request; one tenant key (`organization_id`); audit append-only with denials recorded outside the refused act; forward-only idempotent migration; no capability claimed that was not run |
| §7 evidence standard | `IMPLEMENTED` (code exists and is reachable through the service's router) · `TESTED` (8 named backend tests and 13 frontend tests pass in this tree). Not `VERIFIED`, not `ACCEPTED` |
| §13.5 database safety | Destructive-capable module ran only against `amsdp_test` through the three-key guard and the least-privilege role; `amsdp` was never addressed |
| §14 publication | Two commits, staged by path, diff reviewed, credential scan over staged content; SHAs in §10 |

## §9 Files touched

| File | Change |
|---|---|
| `backend/common/models.py` | **new** `OnboardingRequest`, `StaffMembership` (with the `POB-21` partial unique index) |
| `backend/alembic/versions/b7f3c1a90d24_add_onboarding_and_staff_memberships.py` | **new**, idempotent, forward-only |
| `backend/organization/onboarding.py` | **new** — the route, the transaction, the replay/conflict logic, the audit split |
| `backend/organization/main.py` | mounts the onboarding router |
| `backend/tests/test_onboarding_provisioning.py` | **new**, 8 tests for the five criteria |
| `frontend/pages/onboarding.js` | **new** public form |
| `frontend/lib/onboarding.js` | **new** pure helpers |
| `frontend/lib/i18n.js` | 24 keys × 2 locales |
| `frontend/next.config.js` | `/api/v1/onboarding/:path*` proxy rule |
| `frontend/tests/onboarding.test.mjs` | **new**, 13 tests |
| This report; the register entry; Docs Index Revision 186 | documentation |

## §10 Publication

On `hackathon-mvp`, staged by path, the complete diff reviewed, and a credential scan over the staged content clean (no
private key, no `sk-` key, no DSN carrying a password, no `AKIA` id):

| SHA | Subject |
|---|---|
| `fadcfd0` | `feat(vs-03)` — the two models, the migration, the onboarding router and its mount, the backend test module, the page and helpers, the i18n keys, the proxy rule and the frontend test module |
| `af4c0ff` | `docs(vs-03)` — this report, register §127 and Docs Index Revision 186 |

`git push` was a fast-forward (`2c83181 → fadcfd0 → af4c0ff`) and the remote was verified with
`git ls-remote origin hackathon-mvp` → `af4c0ffac4e0d71a4c28c168bb0f0f6f9e88191e`. The register's table records these
SHAs; a commit cannot contain its own hash, so `af4c0ff` is identified here rather than inside itself. **No deployment
followed the push**: the Ubuntu application was not touched, and the only database act of this cycle was the migration and
test run against `amsdp_test` described in §6.

---

**Position.** `VS-03` is **`READY FOR PO REVIEW`** at 5 of 5 criteria. Per the Product Owner's batch instruction the
cycle continues to `VS-04`; `VS-03` is **not** marked accepted, and no `VS-02` acceptance decision was requested or
waited for.
