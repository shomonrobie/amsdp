# AMSDP — PO Decision `POB-29`: Organization Creation Is a Platform-Level Responsibility

**Status:** `RECORDED · IMPLEMENTED · TESTED (authorization + database-backed, 2026-12-11) · NOT VERIFIED live · NOT ACCEPTED`
**Decision date:** 2026-12-11
**Recorded:** 2026-12-11
**Authority:** Product Owner instruction of 2026-12-11 to the AI delegation loop `AMSDP-AI-DELEGATION-LOOP-001`
**Closes:** `WPA-1` finding **`F-1`** (High) — "`org.create` held by `org_admin` with `POST /orgs` unscopeable", `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md` §F.1
**Register position:** the next valid identifier after `POB-28` (registered in Docs Index Revision 177). No earlier identifier is reused and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision itself is the Product Owner's; the reasoning and the evidence below are the agent's.

---

## 1. The decision, as issued

> **Decision:** An Organization Admin must NOT be allowed to create another organization. Organization creation is a platform-level responsibility.
>
> **No additional product decision is required for F-1.**

That is the whole of the decision. Everything in this record is either its narrow implementation or the evidence that the implementation is what the decision says.

## 2. What this decision settles

`POB-29` answers the question `WPA-1` §F.1 raised and explicitly refused to answer for itself: *"should `org.create` remain with `org_admin`, or move to platform roles alone?"*

It settles three things, and only three:

1. **Tenant administrators do not provision tenants.** The `org_admin` role is a role *inside* one organization. Creating organizations is not a thing that role does.
2. **Organization creation remains possible.** The decision withdraws a tenant capability; it does not withdraw the platform's ability to provision. Authorized platform-level creation is preserved, and a stated test proves it.
3. **`F-1` needs no further product input.** The remaining work on `F-1` is engineering, not decision-making.

## 3. What it does *not* settle

`POB-29` is silent on, and this record therefore does not touch:

- `F-1.2` — that `PLATFORM_ROLES` (`backend/common/permissions.py:183–201`) is defined but never read by `check()` (line 241), so the *effective* platform definition is `PLATFORM_CAPABILITIES` / `AuthContext.is_super_admin`. This record **relies on** that finding (see §5.2); it does not fix it. The two documents must be reconciled together or not at all — that is its own work package.
- `F-2.*`, `F-3`, `F-4`, `F-5`, `F-6`, `F-7` — the other eleven `WPA-1` findings. Unchanged.
- Any other capability, role grant or route. `POB-29` removes **one** grant from **one** role and re-gates **one** route. Instruction §5 was explicit: no general permission refactor, no unrelated role grants.
- `Q-A`, `Q-O`, `Q-P`, `Q-S`, the `D-PICK-1` branch proposal, the architecture versions, `GATE-TESTDB`, `GATE-PROTECTED-FE`.

## 4. The finding this closes — and why it mattered

`WPA-1` §F.1 recorded that `POST /api/v1/orgs` was gated on the capability `org.create`:

```python
def create_org(
    data: OrgCreate,
    auth: AuthContext = Depends(require_permission("org.create")),
):
```

and that `common/permissions.py` granted `org.create` to **`org_admin`** as well as `super_admin`. The route cannot be scoped by `require_org_access`, because a tenant that does not exist yet has no id to compare against: the body *is* the new tenant's identity. The result was a capability no tenancy check could bound — **any Organization Admin could create organizations, without limit, and the platform had no say in it.**

Three definitions of "platform-level" were in play (`F-1.2`), which is why `F-1` needed a decision rather than a refactor: a role list that nothing reads (`PLATFORM_ROLES`), a capability list that is read (`PLATFORM_CAPABILITIES` → `platform.admin`, `platform.cross_org`), and a boolean (`AuthContext.is_super_admin`). `POB-29` decides the **business** question; §5.1 decides the engineering one and says why.

---

## 5. What was changed

Four files, one of them new. Nothing else.

### 5.1 The endpoint — `backend/organization/main.py`

```python
@app.post("/api/v1/orgs", status_code=201)
def create_org(
    data: OrgCreate,
    auth: AuthContext = Depends(require_permission(PLATFORM_ADMIN)),
):
```

`PLATFORM_ADMIN` is the constant `common/auth.py` already exports (`"platform.admin"`), imported alongside the module's existing auth imports — no new abstraction.

**Why the *platform capability* and not simply "`org.create`, now that `org_admin` no longer holds it".** Removing the grant alone would leave the route deciding on a capability that appears in a list other editors can extend: the rule would survive only until someone re-granted `org.create`. Gating the route on `platform.admin` means the rule is enforced at the route, and the matrix change is the second line of defence rather than the only one — a test proves the difference (§6.1). `platform.admin` is also the capability `PLATFORM_CAPABILITIES` exists for (owner decision `Q-1`) and the one `AuthContext.is_super_admin` actually reads, so the route now names the effective platform definition out loud instead of by implication.

Nothing else was added to the handler. There is no prior tenant, so `require_org_access` has nothing to compare; the `organization.created` audit event is untouched and still records the actor, the actor's role and the new organization. A refusal by the dependency is a `403` recorded by the existing `install_denial_audit` middleware (`.clinerules` §3 — denials are audited, never swallowed). This record does not re-prove that middleware: its own suite needs a database.

### 5.2 The matrix — `backend/common/permissions.py`

`"org.create"` was removed from `PERMISSIONS["org_admin"]` and from nowhere else. The list now opens with `org.read`, `org.manage`, `branch.manage` … — everything an Organization Admin needs *inside its own tenant*, unchanged. `super_admin` keeps `org.create` (and `platform.admin`); no other role ever held it.

The removal carries an in-code comment naming `POB-29` and this record, so the next reader of the matrix sees why the entry is absent instead of re-adding it.

### 5.3 Tests

| File | Change |
|---|---|
| `backend/tests/test_org_create_authority.py` | **New.** 18 authorization-decision assertions in 7 test functions; database-free (§6.1) |
| `backend/tests/test_role_coverage.py` | `org.create` moved into `org_admin`'s **denied** tuple (line 87) — the existing role-coverage contract now fails if the grant returns |
| `backend/organization/tests/test_organization.py` | `test_create_org` → **`test_the_platform_administrator_creates_an_org`** (posts as a seeded `super_admin`); **new** `test_an_org_admin_may_not_create_an_org` (expects `403` *and* proves no row was written); module docstring updated to state the new rule |

`test_organization.py` asserted a `201` for `org_admin` before this decision. That assertion was **inverted on purpose, not deleted**: the test now states what the decision says, and the diff shows the inversion.

---

## 6. Evidence

### 6.1 What ran, and what it showed

`backend/tests/test_org_create_authority.py` is deliberately database-free: it reads the **mounted** endpoint's own `Depends(...)` object via `inspect.signature` and calls it with principals built by `common.auth.AuthContext`, so every refusal happens before a session is opened. The assertions cover:

- the `POST /api/v1/orgs` route on the service app **is** `organization.main.create_org` (one route, not a stale copy);
- every tenant role — `org_admin`, `branch_admin`, `receptionist`, `doctor`, `assistant` — is refused with `403`;
- `super_admin` is admitted, so platform creation is preserved;
- no tenant role holds `platform.admin` or `org.create` in the matrix, while `super_admin` holds both;
- `org_admin` keeps its in-tenant capabilities (`org.read`, `org.manage`, `branch.manage`, `facility.manage`, `staff.manage`, `audit.read`) — the decision was narrow;
- a principal carrying **every** `DELEGABLE_CAPABILITIES` grant is still refused, and a stale grant row naming `org.create` does not help — no grant can restore tenant creation;
- neither `org.create` nor `platform.admin` is in `DELEGABLE_CAPABILITIES`;
- a hypothetical role holding **only** `org.create` is refused — the regression guard that distinguishes the new gate from the old one, since today's denials alone cannot.

**Result: 18 assertion sites, all 18 exercised, across 18 test cases (five of them parametrised over the tenant roles) — 18/18 test cases passed, 0 failed, 39 assert executions once the parametrised repeats are counted** (2026-12-11, Windows workstation, `.venv`, the module's functions called directly — see §6.2 for why not under `pytest`).

### 6.2 Gate position — and the boundary it draws

| Gate | Position after this work | Consequence |
|---|---|---|
| `GATE-TESTDB` | **`MET` — 2026-12-11** (was `UNMET` at the time §6.1 was written) | The Product Owner's execution directive `AMSDP-PO-EXECUTION-RESUME-01` §3.3 authorised resolving the gate. A least-privilege role `amsdp_test_runner` (`NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`) now holds DML on the existing `amsdp_test` database, whose password lives **on the Ubuntu host, outside the repository**, at `~/.config/amsdp/test_runner_password` (mode 600). `_tools/amsdp_test_db_env.ps1` defaults to that role and reads the credential over SSH; it never reaches the Windows filesystem or a log. The original obstacle is recorded unchanged: at the time of §6.1 the session hook refused every target, so the 18 assertions were first executed by importing the module and calling its functions directly. They have since been executed **under `pytest`** — see §11. |
| `GATE-PROTECTED-FE` | **`MET` — 2026-12-11, Product Owner-authorised** | The Product Owner authorised this specific one-line frontend correction in directive `AMSDP-PO-EXECUTION-RESUME-01` §3. The correction is applied and the mirror test passes — see §11 and §6.3. |

### 6.3 The frontend mirror now drifts — recorded, not hidden

`frontend/lib/auth.js` carries a client-side copy of the server matrix, and `frontend/tests/permissions-mirror.test.mjs` **parses `backend/common/permissions.py` and fails on any divergence in either direction**. The Python change therefore makes that test fail, and it does:

```
node --test tests/permissions-mirror.test.mjs
x every role holds exactly the capabilities the server grants
  AssertionError [ERR_ASSERTION]: org_admin invents: org.create
tests 4 - pass 3 - fail 1
```

The correction is one deletion — `'org.create'` from the `org_admin` array at `frontend/lib/auth.js:43` — but that file is one of the **protected frontend files** (`GATE-PROTECTED-FE` is `UNMET`, and the file carries another work package's uncommitted work). Instruction §6 is explicit: stop at the gate. The drift is therefore **reported with its failing test as evidence, and left uncorrected**, and registered as open item `POB29-1`.

**Blast radius today: nothing a user can see.** The screen already treats creation as platform-only — `frontend/pages/orgs.js:21` renders the create button only for `u.role==='super_admin'` — and no page calls `can('org.create')`. The stale mirror entry is inert in the browser and fatal only in the mirror test. That is the honest description; it is not a reason to leave it.

> **Correction and resolution (2026-12-11) — `POB29-1` discharged.**
>
> Two things in the paragraph above are corrected here rather than rewritten, because the paragraph is the historical record of what this task could do at the time:
>
> 1. **Attribution corrected.** The phrase *"another work package's uncommitted work"* implied an external contributor. It was wrong. **Cline is the sole worker in this repository** (`.clinerules` §14); every uncommitted change in the working tree is accumulated Cline work from earlier turns of this same delegation loop — the public-website package (`frontend/pages/public/`, `frontend/lib/public/`, `frontend/components/public/`, `pages/login.js`, `AppShell.js`, `Alert.js`, `_app.js`, `pages/index.js`) and the architecture/documentation chain (V1.2 → V1.3.3, `POB-27`, `POB-28`, the PO baseline, the Task List, `docs/po-recovery/`). No other agent or person contributed a line of it. The Director's ruling stands recorded in `docs/audit/AMSDP_Working_Tree_Change_Inventory_11_December_2026_V1.0.md`.
> 2. **The gate was passed and the fix applied.** The Product Owner authorised *this specific correction* in `AMSDP-PO-EXECUTION-RESUME-01` §3 (`GATE-PROTECTED-FE`, per-act). `'org.create'` is gone from the `org_admin` mirror in `frontend/lib/auth.js`; `super_admin`'s grant is untouched; no other frontend behaviour changed. `node --test tests/permissions-mirror.test.mjs` now reports **4 tests, 4 pass, 0 fail** — the previously red test is green in both directions.

---

## 7. Consequences, and what is left behind on purpose

1. **`org.create` now decides no route.** It stays in `PERMISSIONS["super_admin"]` (removing it would touch a role this decision did not address), so `WPA-1` §E.2's count of never-deciding tokens is now **12**, not 11. Retiring the token entirely is a separate, small cleanup; it is **not** done here.
2. **Platform administration remains a single role.** `super_admin` is the only role holding `platform.admin` (owner decision `Q-1`). If the platform plane is later split into operator/support roles (`F-1.2`), this route moves with `platform.admin` and needs no further change.
3. **The route's audit record is unchanged** — `organization.created`, actor, role, new organization id — so the decision removes an actor class, not a trace of one.
4. **`F-1` is closed as a finding; `F-1.2` is not.** The register entry for `F-1` reads `REMEDIATED — POB-29 (2026-12-11)`; `F-1.2`'s `PLATFORM_ROLES` / `check()` reconciliation remains open.

## 8. What this record does not authorise

It authorises no deployment, no migration, no seed, no database act of any kind (`.clinerules` §13, §15), no push of unverified work, and no acceptance. It does not amend `.clinerules` §3 or §11. It does not touch the `D-PICK-1` branch proposal, `Q-A`, `Q-O`, `Q-P`, `Q-S`, or any other `WPA-1` finding. Publication of the accompanying code follows `.clinerules` §14 and is recorded in the Work Package Execution Register, not here.

## 9. Open items

| Item | Description | Status (2026-12-11) |
|---|---|---|
| `POB29-1` | Remove `'org.create'` from the `org_admin` array in `frontend/lib/auth.js:43` so `frontend/tests/permissions-mirror.test.mjs` passes again. One line; changes no behaviour. | **`CLOSED`** — authorised by `AMSDP-PO-EXECUTION-RESUME-01` §3 and applied; mirror test **4 pass / 0 fail** (§6.3, §11.2) |
| `POB29-2` | Execute the new and inverted assertions in `organization/tests/test_organization.py` (the `201` path for `super_admin`, and the `403`-plus-no-row proof for `org_admin`) against a real database. | **`CLOSED`** — `GATE-TESTDB` met; executed under `pytest` against `amsdp_test` as the least-privilege role. **84 passed, 0 failed** for the three POB-29 modules; **126 passed** for the wider authorization/safety set (§11.1) |
| `POB29-3` | Decide whether `org.create` should now be retired from `PERMISSIONS["super_admin"]` entirely, since no route decides on it. | **`OPEN`** — Product Owner (a decision, not an edit). Not actioned by any agent instruction so far |

## 10. Governance and skill compliance

**Documents read for this task, in this session** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md` (the `decisions/`, `implementation/` and Revision 177 regions), `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md` §F.1 / §E.2, and the code itself — `backend/common/permissions.py`, `backend/common/auth.py`, `backend/organization/main.py`, `backend/tests/test_role_coverage.py`, `backend/organization/tests/test_organization.py`, `frontend/lib/auth.js`, `frontend/pages/orgs.js`, `frontend/tests/permissions-mirror.test.mjs`, `backend/conftest.py`. `.clinerules` §3 and §13 were applied directly, not via a summary.

**Skills:** none installed in this workspace (`.clinerules` §5 — verified: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`). No skill was used and none is claimed; the applicable governance documents stood in for the absent skill slot, as §4 requires.

**Non-negotiables upheld:** server-side enforcement remains the boundary (§3) — the fix is a route dependency, not a hidden button, and the frontend is unchanged; the tenant key is untouched (`organization_id`); the audit trail is untouched and denials remain audited by the existing middleware; no secret was read, printed or written; no schema change, so no Alembic revision.

**Evidence levels reached (`.clinerules` §7), as at 2026-12-11 after §11:** `IMPLEMENTED` — yes: five files (four backend, one frontend), code reachable. `TESTED` — **yes, at the module level**: the authorization assertions, the role-coverage tuple and the database-backed organization lifecycle all execute and pass under `pytest` against a real PostgreSQL test database (§11.1), plus the frontend mirror test (§11.2). `VERIFIED` — **no**: no second independent artefact (no live API call against a running deployment, no browser run) confirms the behaviour on the deployed system. `ACCEPTED` — **no**, and not claimed.

**Deviations and exceptions:** the 18 assertions were first run outside `pytest` (§6.2) because the session guard refused to start; that is superseded — they now run under `pytest` (§11.1). `frontend/lib/auth.js` was deliberately left stale in the first pass (§6.3) and is now corrected under a per-act Product Owner authorisation (§11.2). One attribution error in §6.3 is corrected there and in §11.3. No deviation remains open.



---

## 11. Amendment A-1 (2026-12-11) — gates passed, POB-29 closed to the limit of its evidence

Added under the Product Owner directive `AMSDP-PO-EXECUTION-RESUME-01` (§2 accounting, §3 finish POB-29). Nothing above is deleted or rewritten; this section states what changed after it was written.

### 11.1 `GATE-TESTDB` met — an isolated, least-privilege test database

**What the gate required:** a dedicated test database, reachable without touching `amsdp`, owned/used by a role that is **not** the application role (`.clinerules` §13.5; Task List §4.1 `B-1`).

**What was done (authorised by directive §3.3), all read-back verified:**

| Step | Result |
|---|---|
| Database inventory on the Ubuntu host | `amsdp` (owner `amsdp`), plus `amsdp_test`, `amsdp_seq4_test`, `amsdp_prepush_test`, `amsdp_ci_repro` — **every one owned by `amsdp`**, which is why the gate was recorded `UNMET (partial)` |
| Schema state of `amsdp_test` | **35 tables, `alembic_version = d1a4c7e92b38`** — identical to `amsdp`, so no migration was needed and none was run |
| Role created | `amsdp_test_runner` — `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`, verified: `rolsuper=f, rolcreatedb=f, rolcreaterole=f, rolbypassrls=f` |
| Privileges | `CONNECT` on `amsdp_test`; `USAGE` on schema `public`; `SELECT/INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER` on all tables; `USAGE/SELECT/UPDATE` on all sequences; `EXECUTE` on functions; matching default privileges. **No DDL authority, no ownership of the application database** |
| Credential handling | Generated **on the host** (`openssl rand -hex 24`), stored at `~/.config/amsdp/test_runner_password` (mode 600), outside the repository. `_tools/amsdp_test_db_env.ps1` now defaults to `-DbUser amsdp_test_runner` and reads it over SSH; it is never printed, never written to disk on Windows, never passed as an argument (§3, §12) |
| In-connection proof | `connected database = amsdp_test; role = amsdp_test_runner; alembic revision = d1a4c7e92b38` and `least-privilege check: role amsdp_test_runner holds no superuser/createdb/createrole` — the probe now **refuses** a superuser/createdb/createrole target (`exit 3`) |
| Consequence for `amsdp` | **Untouched.** No migration, seed, reset, truncate or delete was issued against it, and no test process ran with it as a target |

### 11.2 Tests executed — the previously unexecuted files now run

Commands (Windows workstation, `.venv`, env prepared by `_tools/amsdp_test_db_env.ps1`):

```
cd E:\amsdp\backend
. ..\_tools\amsdp_test_db_env.ps1 -Verify
python -m pytest tests/test_role_coverage.py tests/test_org_create_authority.py \
                 organization/tests/test_organization.py -q
```

| Run | Result |
|---|---|
| The three POB-29 modules (`test_role_coverage.py`, `test_org_create_authority.py`, `organization/tests/test_organization.py`) | **84 passed, 0 failed** (44.98 s) — includes `test_the_platform_administrator_creates_an_org` (the `201` path) and `test_an_org_admin_may_not_create_an_org` (the `403`-plus-no-row path) |
| Wider authorization and safety set (`test_denial_audit.py`, `test_role_coverage.py`, `test_test_safety_guard.py`, `test_purge_org_safety.py`) | **126 passed, 0 failed** (6.41 s) |
| Frontend mirror — `node --test tests/permissions-mirror.test.mjs` | **4 tests, 4 pass, 0 fail** — *"every role holds exactly the capabilities the server grants"* now green; the `org_admin invents: org.create` failure is gone |

`POB29-2` and `POB29-1` are therefore **closed**. This is `TESTED`. It is **not** `VERIFIED`: no live API call and no browser run against a deployment were performed, and none is claimed.

### 11.3 The attribution error — corrected

The first pass recorded that `frontend/lib/auth.js` *"carries another work package's uncommitted work"*, implying an external contributor. **That was wrong and is retracted.** Cline is the only worker in this repository; the uncommitted tree is Cline's own accumulated work from earlier turns (public-website package, architecture V1.2→V1.3.3 documentation chain, `POB-27`/`POB-28`, PO baseline, Task List, `docs/po-recovery/`). The same class of error appeared in the Docs Index Revision 178 and in `AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` §2.2/§13; each now carries a dated correction. The full inventory is `docs/audit/AMSDP_Working_Tree_Change_Inventory_11_December_2026_V1.0.md`.

### 11.4 What remains open

| Item | State |
|---|---|
| `POB29-3` — retire `org.create` from `PERMISSIONS["super_admin"]` | **OPEN** — Product Owner decision |
| `VERIFIED` evidence for POB-29 | **NOT OBTAINED** — needs a deployed environment and a live call; publication was not authorised by this directive |
| Publication of this work package | **NOT DONE** — directive §7 forbids commit/push in this cycle |


