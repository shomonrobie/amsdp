# AMSDP — Multi-Tenancy and Access-Control Audit

**Version 1.0 · 2026-12-09 · branch `hackathon-mvp` · audited revision `0cbfa3974f4ddc2a8c0bcb870304e46ca6d0a986`**

| Field | Value |
|---|---|
| Document class | Read-only architectural audit — **no code, schema, data, test or deployment change was made** |
| Author | Cline (agent), Windows development workstation `E:\amsdp` |
| Trigger | Product Owner observation: resources created by `super_admin` appear in the AMSDP **platform** organization, not in the intended tenant |
| Status | Findings `static` (code read in this tree). **Nothing in this document is `VERIFIED`** — no API call, browser session or database read was performed (§7) |
| Authoritative neighbours | `architecture/AMSDP_System_Architecture_V1.0.md` (design of record, **R**); `architecture/saas/AMSDP_Hybrid_SaaS_Architecture_Specification_V1.0.md`; `architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md`; `architecture/saas/AMSDP_Tenant_and_Organization_Management_Specification_V1.0.md`; `product/AMSDP_Business_Rules_V1.0.md` §4–§8 |

---

## A. Scope, method and evidence standard

### A.1 The two questions this document answers

1. **Why do resources created by `super_admin` land in the AMSDP platform organization** instead of the organization the operator believed they were working in?
2. **How does organisation / role / membership isolation actually work** in the code as built — what is enforced, server-side, and on which axis?

### A.2 What was read

Backend, at the audited revision:

| File | What it establishes |
|---|---|
| `backend/common/models.py` | the tenancy columns, their nullability and their unique constraints |
| `backend/common/auth.py` (`:150–:470`) | how the authenticated principal and its `organization_id` are constructed |
| `backend/common/permissions.py` (`:18–:88`) | the role → capability matrix and the platform-reserved capabilities |
| `backend/identity/main.py`, `backend/identity/routes.py`, `backend/identity/models.py` | login, token issuance, staff CRUD and its tenant handling |
| `backend/organization/main.py` | organisation and branch CRUD, and where `require_org_access` is (and is not) applied |
| `backend/doctor/main.py`, `backend/patient/main.py`, `backend/scheduling/main.py`, `backend/appointment/main.py` | the derived-tenant create paths |
| `backend/alembic/versions/*` | whether a membership table exists |
| `backend/tests/*` | what tenant isolation is actually tested |

Frontend: `frontend/lib/auth.js`, `frontend/components/AppShell.js`, `frontend/pages/orgs.js`, `frontend/pages/branches.js`, `frontend/pages/staff.js`, `frontend/pages/doctors.js`, `frontend/pages/schedules.js`, `frontend/pages/scheduling.js`.

Design authority: the Hybrid SaaS architecture set (`architecture/saas/`), specifically the multi-membership decision **O-SaaS-7 / ADR-SAAS-014**.

### A.3 Method and its limits

The audit is **static**: every claim below is traced to a file and line in this working tree. It reads the tree; it does not execute the system. Consequently:

- A finding that a route *derives* the tenant from the token is proven by the code that writes the row. That is `IMPLEMENTED`-grade evidence.
- A finding that no client can express a cross-tenant create is proven by the absence of the field in both the Pydantic schema and the browser payload. Absence of evidence is, here, the evidence — but it is still static.
- **No statement about runtime behaviour, database contents, or a specific record (including the record the Product Owner raised) is verified.** §J deliberately stops before any query is run.
- No database was contacted. No destructive test was run. `amsdp` and `amsdp_demo` were not touched (§13.5).

### A.4 Working-tree state

The tree carries the Product Owner's in-flight public-site work and its untracked `public-site.test.mjs`. **This audit read around it and modified nothing there.** No path outside `docs/` was written; inside `docs/`, exactly three files: this document (new), one entry in the work-package execution register (§121), and one row plus Revision 167 in `docs/governance/AMSDP_Docs_Index_V1.0.md` (`.clinerules` §12).

---

## B. Executive answer

**The behaviour the Product Owner observed is not a display bug, a cache, or a stale screen. It is the designed behaviour of the tenancy model as currently built, reached through the only path the API offers.**

Three facts compose to produce it:

1. **A staff user belongs to exactly one organisation, stored as a NOT NULL column on the user row** — `staff_users.organization_id` (`common/models.py:201`). There is **no membership table**: a `Select-String` across every Alembic revision for `membership` returns one unrelated docstring in `d3f5a7b91c24_add_queue_displays.py`, which describes a composite key on a queue-display association, not staff membership. "Membership" therefore means *the single organisation on the user's own row*, not a set of tenancies a person belongs to.

2. **The tenant of every request is taken from the JWT `org` claim, not resolved and not accepted from the body.** `get_current_user` reads `payload.get("org")` (`common/auth.py:346`) and returns it unchanged as `AuthContext.organization_id` (`:373–375`). Nothing in the request can change it for a caller that lacks `platform.cross_org`.

3. **The create routes for clinical resources have no `organization_id` field in their request schema at all, and write `organization_id=auth.organization_id`.** `DoctorCreate` carries no tenant; `create_doctor` writes the caller's (`doctor/main.py:110–111`). `patient/main.py:192–194` and `scheduling/main.py:294–295` do the same.

Compose them for a `super_admin`: the platform administrator's own `staff_users.organization_id` is the AMSDP platform organisation, so the token's `org` claim is the platform organisation, so `auth.organization_id` is the platform organisation, and every doctor, patient or schedule that administrator creates is written **into the platform organisation**. There is no request shape — no header, no body field, no query parameter — by which the same administrator could have asked for a different tenant on those routes.

**The interesting part is that this is an omission, not a decision.** The platform administrator *is* given a cross-organisation capability — `platform.cross_org`, declared at `permissions.py:34` and surfaced as `AuthContext.can_cross_org` (`auth.py:311–319`) — but the clinical create paths never consult it. They are written as single-tenant routes and simply inherit the caller's tenant. The capability exists and is unused where it would matter. That mismatch, not the routing itself, is the defect.

**On isolation, the model is sound where it was built deliberately and thin where it was inherited.** Reads and writes are confined to `auth.organization_id`; cross-tenant and cross-branch refusals are non-disclosing `404`s and are audited (`Q-2`); branch and doctor scoping are enforced on reads as well as writes; capability grants are reloaded per request so revocation is immediate. What is *not* present is the approved multi-membership model (**O-SaaS-7 / ADR-SAAS-014**, `OWNER-APPROVED`, recorded as the target at `AMSDP_Identity_and_Access_Management_Specification_V1.0.md:75` and `:453`) — so one human needing to work in two organisations needs two accounts, and the platform administrator's account is structurally pinned to the platform tenant.

### B.1 The one-line answer to "where does it go?"

| Actor | `auth.organization_id` | Where a created doctor/patient/schedule is written | Can the actor choose otherwise? |
|---|---|---|---|
| `org_admin` | its own org (token `org`) | that same org | Not applicable — it is the intended org |
| `branch_admin` | its own org | that same org | No |
| `super_admin` | **the platform org** (its own `staff_users` row) | **the platform org** | **No — the schema has no field for it** |

The right-hand column is the whole finding. Everything else in this document is the mechanism, the boundaries, and what to do about it.

---

## C. The tenancy data model as built

### C.1 One tenant column, on every tenant-bearing table, always NOT NULL

The tenant key is `organization_id`, a `ForeignKey("organizations.id")` rendered `nullable=False` on every table that holds tenant data. Sampled from `common/models.py`:

| Table | Line | Tenant column | Nullable |
|---|---|---|---|
| `branches` | `:52` | `organization_id` | **NOT NULL** |
| `facility_floors` / `facility_departments` / `facility_rooms` | `:93`, `:117`, `:139` | `organization_id` | **NOT NULL** |
| `specialties` | `:178` | `organization_id` | **NOT NULL** |
| `staff_users` | `:201` | `organization_id` | **NOT NULL** |
| `staff_doctor_assignments` | `:247` | `organization_id` | **NOT NULL** |
| `staff_capability_grants` | `:293` | `organization_id` | **NOT NULL** |
| `doctors` | `:369` | `organization_id` | **NOT NULL** |
| `patients` | `:469` | `organization_id` | **NOT NULL** |
| `schedules` / `schedule_sessions` / `schedule_blocks` / `schedule_change_requests` | `:502`, `:545`, `:623`, `:707` | `organization_id` | **NOT NULL** |
| `appointments` | `:769` | `organization_id` | **NOT NULL** |
| `slot_allocations` | `:878` | `organization_id` | **NOT NULL** |

Two structural conclusions follow directly:

- **There is exactly one tenant key and it is never optional.** `.clinerules` §3's "the tenant key is `organization_id` — never introduce a second tenant column" is satisfied in the schema. No `tenant_id`, no `org_id`, no duplicate.
- **Every tenant table is indexed on it** (`idx_floor_org`, `idx_staff_org`, `idx_doctor_org`, `idx_patient_org`, `idx_schedule_org`, `idx_session_org`, `idx_block_org`, `idx_request_org`, `idx_staff_doctor_assignment_org`, `idx_staff_capability_org`, …), so tenant filtering is cheap and an unfiltered scan is a visible mistake in review rather than a performance necessity.

Two association tables deliberately carry **no** `organization_id`: `DoctorSpecialty` (`:406`, keyed on `doctor_id` + `specialty_id`) and `DoctorBranch` (`:425`, keyed on `doctor_id` + `branch_id`, with the partial unique `uq_doctor_one_primary` at `:454`). They inherit the tenant transitively through the doctor. That is safe **only while every path that reaches them resolves the doctor under an org filter first** — which the audited routes do (`doctor/main.py` loads the doctor by id *and* `auth.organization_id`). It is a design constraint to preserve, not a defect in itself; it is recorded as **MT-11** because nothing in the schema prevents a future caller from joining straight to `doctor_specialties`.

### C.2 "Membership" is a column, not a table

This is the single most important structural fact in the document, and it is the reason the platform administrator cannot act as a tenant user.

- `staff_users.organization_id` (`:201`) is **one value, NOT NULL**. A staff principal is a member of exactly one organisation, for its whole lifetime.
- **No membership table exists.** There is no `staff_memberships`, no `user_organizations`, no join table of any kind: a search over `backend/alembic/versions/*.py` for `membership` returns exactly one hit — a docstring in `d3f5a7b91c24_add_queue_displays.py:18–19` about a composite primary key on a *queue-display* association. It is not about staff.
- The approved target is different, and it is owner-approved. `architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md:75` states "The approved target is **multi-membership** (O-SaaS-7, ADR-SAAS-014)"; `:453` opens "### 8.1 Model: multi-membership (ADR-SAAS-014, `OWNER-APPROVED`)"; `:470` records the ruling "| Which model | **multi-membership** — `OWNER-APPROVED` (O-SaaS-7) |". `ADR-SAAS-013` (one-org-per-identity) is recorded as `SUPERSEDED`.

**So the code implements the superseded model.** Every symptom in this audit is a downstream consequence of that one divergence: a person who must work in two organisations needs two accounts, and — decisively for Problem A — the person who must work in *all* organisations cannot do so through any tenant while remaining a tenant member.

### C.3 Uniqueness: which names are global and which are per-tenant

The schema mixes both scopes, and the mixed scope is itself a multi-tenancy defect:

| Constraint | Line | Scope | Consequence |
|---|---|---|---|
| `organizations.code` `unique=True` | `:37` | **global** | two tenants cannot both be `AMSDP` — acceptable for a platform-level identifier |
| `staff_users.username` `unique=True` | `:204` | **global** | **two tenants cannot both have username `admin`** — not acceptable, see MT-06 |
| `uq_branch_org_code` (`organization_id`,`code`) | `:64` | per-org | correct |
| `uq_floor_branch_code`, `uq_department_branch_code`, `uq_room_branch_code` | `:106`, `:128`, `:158` | per-branch | correct |
| `uq_specialty_org_code` (`organization_id`,`code`) | `:187` | per-org | correct |
| `uq_doctor_specialty`, `uq_doctor_branch` | `:420`, `:452` | per-pair | correct |
| `slot_allocations` (`doctor_id`,`appointment_date`,`slot_key`,`seat_number`) | `:894` | per-slot | correct |
| `idx_patient_org_mobile`, `idx_doctor_org_mobile` | `:488`, `:402` | per-org, **non-unique index** | duplicate patients/doctors remain possible inside one tenant — a known, separately-reported behaviour, not a tenancy defect |

`staff_users.username` being globally unique has two effects, and only one of them is cosmetic:

1. **Provisioning friction.** Tenant B's receptionist cannot be called `reception1` if tenant A already used that name. Tenant B is forced into a naming convention it did not choose — exactly the cross-tenant coupling multi-tenancy exists to remove.
2. **Cross-tenant information disclosure.** A `409 Conflict` on `POST /api/v1/staff/users` tells tenant B's administrator that a username exists **somewhere on the platform**, including in a tenant they can neither see nor address. It is a small leak, and it is avoidable: the constraint should be `(organization_id, username)`, matching `uq_specialty_org_code` two tables away.

Note the asymmetry with `branches`: branch codes were scoped per organisation from the start (`uq_branch_org_code`), and `AMSDP_Tenant_and_Organization_Management_Specification_V1.0.md` treats branch codes as tenant-local identifiers. `username` simply did not receive the same treatment.

---

## D. Authentication: how the organisation context is built

### D.1 The principal is constructed once, at login, and carried in the token

`POST /api/v1/staff/login` (`identity/main.py:262–297`) looks the user up by username (`:278–280`), verifies bcrypt (`:283`), refuses an inactive account (`:285`) and then mints:

```python
payload = {
    "sub": user.id, "org": user.organization_id,     # :290
    "branch": user.branch_id, "role": user.role,      # :291
    "exp": ... + timedelta(hours=_TOKEN_HOURS),       # :292
}
```

Three details matter and each is a finding:

- **`org` is `user.organization_id`, not anything the request supplied.** There is no `organization_id` in `StaffUserLogin`, and `frontend/pages/login.js:16` posts exactly `{username, password}`. So the tenant is a property of the account, and cannot be requested at login even by the platform administrator.
- **`role` is `user.role`** — the token carries the authoritative role, and `AuthContext.is_super_admin` / `can_cross_org` (`auth.py:300–319`) both resolve `self.role`, i.e. the claim.
- **`_TOKEN_HOURS = 12`** (`identity/models.py:25`). Every isolation decision below is made against a claim that is up to twelve hours old.

### D.2 What is re-checked on every request — and what is not

`get_current_user` (`common/auth.py:338–384`) re-reads the database on every call, which is the right instinct. But it re-reads some facts and not others:

| Fact | Source at request time | Re-validated against the DB? |
|---|---|---|
| User exists | `staff_users` by `sub` (`:352`) | **yes** — `403` if absent (`:353–354`) |
| Account active | `user.status` (`:355`) | **yes** — `403` if not (`:356`) |
| Doctor assignments | `staff_doctor_assignments` (`:358`) | **yes** — revocation effective next call |
| Capability grants | `staff_capability_grants` (`:366`) | **yes** — loaded `status='active'` only |
| Switched doctor branch | `_reject_unpermitted_doctor_branch` (`:370`) | **yes** |
| **Organisation** | token claim (`:346`) | **no** — `user.organization_id` is loaded at `:352` and never compared to `org` |
| **Role** | token claim (`:347`) | **no** — `user.role` is loaded and never compared to `role` |
| Branch | token claim (`:375`) | only via the doctor-branch rule (`:370`) |

The `AuthContext` is then assembled with `organization_id=org` and `role=role` (`:373–375`) — **both taken from the claim**, while the freshly-read `user` object is used only for `username`, `locale`, `status` and `doctor_id`.

**This is not an authentication bypass.** The token is server-signed HS256 with a secret that refuses to start in a non-development environment without `AMSDP_JWT_SECRET` (`auth.py:160–169`), so a client cannot mint an `org` claim. The defect is **staleness**, and its shape is worse than it sounds:

- Revoking a *capability grant* takes effect on the next request.
- Revoking *tenant access* — by moving `staff_users.organization_id` — takes effect **in up to twelve hours**, because the token keeps asserting the old organisation and nothing compares the two.
- Demoting a *role* — including demoting a `super_admin` to a tenant role — likewise leaves the platform capabilities live until the token expires, because `is_super_admin` and `can_cross_org` read the claim.

The system is therefore **more careful about a per-user grant than about the tenant boundary itself.** Recorded as **MT-05**. The fix is one comparison in `get_current_user`, but it is a behaviour change (it will invalidate live sessions on any org/role edit) and belongs in a reviewed package, not in an audit.

### D.3 There is no tenant switch — and that is why the platform administrator is stuck

The identity service exposes exactly four routes (`identity/main.py`):

| Route | Line | What it changes |
|---|---|---|
| `POST /api/v1/staff/users` | `:172` | creates a staff row |
| `POST /api/v1/staff/login` | `:262` | issues a token from `user.organization_id` |
| `POST /api/v1/staff/session/branch` | `:307` | **re-issues the token with a new `branch`** (`:360–361`), within the same organisation, gated by `require_branch_access`, audited as `session.branch.switched` (`:304`, `:369`) |
| `GET /api/v1/staff/validate` | `:384` | validates a token |

**No route changes the `org` claim.** The only way the organisation in a live session changes is to authenticate as a **different staff row**. Consequently, for the platform administrator the *only* route into a tenant is:

1. create a staff user **in that tenant** — `POST /api/v1/staff/users` is the single route in the entire codebase that honours a body-supplied `organization_id`, and only for `super_admin` (`identity/main.py:182–183`: non-super-admins get `422` "cannot create user in a different organization");
2. choose that user's password (the administrator supplies it), and
3. log in as that user.

That is not cross-tenant support; it is **account minting plus credential-based impersonation**. It is recorded as **MT-12** because of its consequence, which is a governance consequence rather than a technical one: every subsequent action is written to the audit trail under the *tenant user's* id, and the audit trail contains no record that the platform administrator was the actor. An append-only trail that cannot attribute the real actor is worth very little at exactly the moment it is needed.

---

## E. The authorisation layer as built

### E.1 The capability matrix, and the two platform-reserved names

`common/permissions.py:37` holds one matrix. The platform capabilities are declared separately so that they can be *reserved*, not merely granted:

```python
PLATFORM_CAPABILITIES = ("platform.admin", "platform.cross_org")   # :30–35
```

| Role | Tenant-configuration capabilities | Clinical namespaces | Platform pair |
|---|---|---|---|
| `super_admin` | `org.create`, `org.read`, `org.manage`, `branch.*`, `facility.*`, `symptom.*`, `staff.*`, `audit.read` (`:42–49`) | `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` (`:51`) | **`platform.admin`, `platform.cross_org`** (`:40`) |
| `org_admin` | **`org.create`**, `org.read`, `org.manage`, `branch.manage`, `facility.*`, `symptom.*`, `staff.*` (`:53–65`) | `patient.create/read/search/update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` (`:68–70`) | none |
| `branch_admin` | `branch.read`, `facility.*`, `symptom.*`, `staff.read` (`:73–75`) | `patient.create/read/search/update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` (`:78–80`) | none |
| `receptionist` | `facility.read` (`:87`) | `patient.create/read/search`, … (`:83`) | none |

Two lines in that table deserve to be pulled out, because both matter later:

- **`org_admin` holds `org.create`** (`:54`). Organisation *provisioning* is not reserved to the platform administrator by the matrix. Whether that is intentional is a product question (§K, decision **D-1**); it is at minimum a scope question, and §F.2 shows the route does not compensate.
- **`super_admin` reaches the clinical namespaces only through their own organisation**, because no route resolves a target tenant for it — see §F.

### E.2 Capability checks, and the grant overlay

- `require_permission(resource)` (`auth.py:433–453`) and `require_any_permission(*resources)` (`:456–485`) both call `permissions.check_granted(resource, auth.role, granted)` where `granted` is the caller's explicit grant list loaded from `staff_capability_grants`. The role matrix is the baseline; a grant can add one named capability.
- `AuthContext.has_capability(capability, branch_id=None)` (`:281–298`) narrows an org-wide grant to a branch: "a grant recorded for Branch B does not answer yes for Branch C."
- An unknown resource is denied for **every** role including `super_admin`, and a bare `"*"` is no longer honoured (`permissions.py:23–24`). That is a good, deliberately closed design.

### E.3 `require_org_access` — correct, complete, and under-used

`common/auth.py:547–568` is the tenant boundary helper, and it is exactly the right shape:

```python
if auth.organization_id == target_org_id:      # :562  own tenant — allowed
    return auth
if not auth.can_cross_org:                     # :564
    raise HTTPException(404, "not found")      # :565  non-disclosing, never 403
record_platform_access(auth, target_org_id, service=service)   # :566
return auth
```

- A foreign tenant is a **`404`, never a `403`** — `.clinerules` §3's non-disclosure rule, implemented at `:555–559` with the reasoning written into the docstring.
- Cross-tenant access is **audited into the target tenant's own trail**, not the actor's: `record_platform_access` (`:504–544`) writes `action="platform.cross_org.access"` with the actor's organisation preserved in `after.actor_organization_id`, and states the intent — "the row is written into the **target** organization's trail, so the tenant that owns the data can see that platform support touched it" (`:511–513`). It is best-effort and never converts an authorised request into an error (`:512–515`).
- The helper is applied at every organisation/branch mutation route: `organization/main.py:275`, `:291`, `:331`, `:380`, `:402`, `:418`.

**So the cross-organisation machinery is fully built.** The tenant boundary helper exists, the platform capability exists, the audit attribution exists, and the non-disclosure rule is honoured. What does not exist is a clinical route that offers it a target to check. That is the whole of §F.

### E.4 Branch scope — a second, independent axis

- `require_branch_access(target_branch_id, service)` (`:571–597`): `org_admin` passes for any branch in its organisation (`:585`); a branch-scoped caller must match its token branch (`:587`) or hold `platform.cross_org`; a mismatch is a `404` (`:589`), and a *missing* target for a branch-scoped caller is a `403` "branch scope required" (`:594–595`) — deliberately not a `404`, because it discloses nothing about another tenant, only about the caller's own token.
- `branch_accessible(auth, branch_id)` (`:600–617`) is the non-raising form used by list/read paths; its docstring records the layering that matters: "Organization scope is enforced separately (the queried rows are already filtered to `auth.organization_id`), so this helper only decides branch reachability within that tenant."

### E.5 The chain, in the order it actually executes

For any authenticated request passing through the standard dependencies:

1. **Token signature and expiry** — `decode_token` (`:172–179`), HS256, `401` on expiry or invalid.
2. **Claims present** — `sub`, `org`, `role`, else `401` (`:348–349`).
3. **Principal exists** — `StaffUser` by id, `403` if not (`:353–354`).
4. **Principal active** — `403` if not (`:355–356`).
5. **Assignments and grants reloaded from the database** (`:358`, `:366`); a switched doctor branch re-validated (`:370`).
6. **Capability** — role matrix plus any explicit grant, via `require_permission` / `require_any_permission` / `has_capability`.
7. **Organisation** — `require_org_access` *where it is called*; otherwise the handler filters by `auth.organization_id`.
8. **Branch** — `require_branch_access` / `branch_accessible` *where it is called*, or a branch filter on the query.
9. **Doctor scope** — `doctor_scope()` / `may_read_doctor()` (`:245–279`) for the `doctor` and `assistant` roles, applied on reads as well as writes, failing closed on an empty assignment list.

Steps 1–6 and 8–9 are consistently present. **Step 7 is where the composition breaks** — not because it is missing, but because on the clinical create routes there is no target to check, so the step collapses into "whatever the caller's own tenant is". §F traces that mechanically.

---

## F. Root cause of Problem A, endpoint by endpoint

### F.1 Three shapes of tenant handling, and only one of them is safe

Every create route in the backend falls into one of three shapes:

| Shape | Tenant arrives from | Server behaviour | Verdict |
|---|---|---|---|
| **(a) Inbound + checked** | the request body | `require_org_access(data.organization_id)(auth)` decides | **correct** |
| **(b) Derived** | the token only — no field in the schema | writes `auth.organization_id` | safe for tenant users, **unusable for a platform admin** |
| **(c) Inbound + discarded** | the request body | ignores it and writes `auth.organization_id` | **the worst shape** — see F.2 |

Shape (a) is used for every organisation and branch mutation (`organization/main.py:275`, `:291`, `:331`, `:380`, `:402`, `:418`). It is correct, it honours a cross-org caller, and it audits the access into the target tenant's trail.

Shape (b) and shape (c) are used for **every clinical create**, and neither consults `can_cross_org`.

### F.2 The audit of every write that derives its tenant

A recursive search across `backend/**/main.py` for `organization_id=auth.organization_id` returns 13 sites. The create paths:

| Route | Schema `organization_id`? | Server writes | Cross-org possible? |
|---|---|---|---|
| `POST /api/v1/doctors` — `DoctorCreate` (`doctor/main.py:55–65`) | **absent** | `auth.organization_id` (`:111`) | **No** |
| `POST /api/v1/patients` — `PatientCreate` (`patient/main.py:81–88`) | **present: `organization_id: str = ""`** (`:82`) | `auth.organization_id` (`:194`) | **No — field accepted and ignored** |
| `POST /api/v1/schedules` — `ScheduleCreate` (`scheduling/main.py:118–125`) | **present and REQUIRED: `organization_id: str`** (`:120`) | `auth.organization_id` (`:295`) | **No — field required and ignored** |
| `POST /api/v1/appointments` — `AppointmentCreate` (`appointment/main.py:236–262`) | **absent** (carries `branch_id`, honoured) | `auth.organization_id` (`:2163`) | **No** |
| Queuing writes (`queuing/main.py:536`, `:546`) | absent | `auth.organization_id` | **No** |
| `POST /api/v1/branches` — `BranchCreate` | **present** | `data.organization_id`, after `require_org_access` (`organization/main.py:331`) | **Yes — correct** |
| `POST /api/v1/staff/users` — `StaffUserCreate` | **present** (`identity/models.py:27`/`:70`) | `data.organization_id`, `super_admin` only (`identity/main.py:182–183`) | **Yes — staff only** |

Read the second and third rows again. They are the sharpest finding in this document:

- **`PatientCreate.organization_id` defaults to the empty string** (`patient/main.py:82`) and is never read. A caller may send any organisation id; the row is written under the caller's own.
- **`ScheduleCreate.organization_id` is a *required* string** (`scheduling/main.py:120`). The caller **cannot omit it** — FastAPI returns `422` without it — and the value is then thrown away and replaced with `auth.organization_id` (`:295`). The route's own comment is explicit about the substitution: *"The judgement uses the authenticated organization, never the body's `organization_id`, so a spoofed tenant cannot pick a friendlier time zone for the floor"* (`scheduling/main.py:266–268`).

That comment is correct about **safety** — substituting the token's tenant is the fail-closed direction and it defeats tenant spoofing. It is silent about **truthfulness**: the API compels every client to state a tenant, validates that the field is present, and then behaves as though it had not been sent. Today the divergence is invisible because the only client (`schedules.js:218`, `scheduling.js:309`) sends the caller's own organisation, which happens to equal the substituted one. The first time a genuine cross-tenant caller — or any future client that trusts the field it was required to send — uses this route, the request will *appear* to succeed while landing somewhere else. **MT-02.**

The contrast with `branch_id` on the same class of route is telling. `AppointmentCreate.branch_id` (`appointment/main.py:239–246`) was added specifically so that "the booking lands in that branch or is refused", with a comment explaining the earlier bug it fixed. **The codebase already knows how to honour a caller-specified location and enforce it. It did so for the branch and not for the organisation.**

### F.3 Why only the platform administrator can see this

For `org_admin`, `branch_admin` and `receptionist`, the token's organisation **is** the organisation they intend to work in, so shape (b) and shape (c) are indistinguishable from shape (a): the derived tenant and the intended tenant coincide, always. The defect is therefore invisible to every tenant role, and to every test written from a tenant's point of view.

It becomes visible only for the role whose own organisation is **not** the one it is working in — `super_admin`. For that role it is not a corner case; it is every clinical write. The platform administrator's `staff_users.organization_id` is the AMSDP platform organisation, so:

- every doctor created by the platform administrator is a doctor **of the platform organisation**;
- every patient, schedule, appointment and queue entry is likewise;
- and those records are then correctly, consistently and invisibly hidden from the tenant they were meant for, because every read path filters on the tenant that owns them.

Nothing is "leaking" in the sense of one tenant seeing another's data. **The data is landing in a tenant that is not the intended one, and the isolation rules are faithfully concealing the mistake.** That is precisely why it looks like a mystery from the outside and is a one-line explanation from the code.

---

## G. The frontend: what the operator actually sees

### G.1 The session exposes exactly one organisation, and there is no selector

`AppShell.js:263` renders the org context from the logged-in user's own `organization_id` and displays its name — the platform organisation, for a platform administrator. Every create page then takes its tenant from that same session value:

| Page | Line | What it sends |
|---|---|---|
| `staff.js` | `:151–165` | `organization_id: orgId` — with the comment *"The tenant comes from this session, and the server checks it against the token anyway: `organization_id` in a body is never trusted"* |
| `branches.js` | `:20`, `:24` | `organization_id` — honest, and the server honours it |
| `schedules.js` | `:218` | `organization_id: orgId` — **required by the schema, discarded by the server (MT-02)** |
| `scheduling.js` | `:309` | `organization_id: orgId` — same |
| `doctors.js` | `:368` | **no `organization_id`** — the schema has none |

The comment in `staff.js:154–155` is worth pausing on, because it is *nearly* right and its near-rightness is the bug. "`organization_id` in a body is never trusted" is true of `POST /api/v1/schedules` and `POST /api/v1/patients` (the value is discarded) and true of `POST /api/v1/staff/users` for a non-platform caller (`422`). It is **not** true for `super_admin` on `/api/v1/staff/users`, where the body value *is* honoured (`identity/main.py:182–183`), nor for `POST /api/v1/branches`, where it is honoured after `require_org_access`. The rule the comment states is a good rule; the codebase does not implement it uniformly, so the comment teaches a false invariant to the next reader.

### G.2 There is no organisation picker, so the operator cannot express intent

`orgs.js` manages organisations — it lists, creates and edits them — but it is a *platform metadata* screen, not a tenant selector. No clinical create form offers a target organisation, and no client can obtain one: the session holds a single `organization_id` and no route re-issues a token for another organisation (§D.3).

So the operator's experience is exactly what the Product Owner reported: the screen says "AMSDP platform" at the top, the operator fills in a doctor for a real clinic, the request succeeds, and the doctor is nowhere to be found in that clinic. **No client-side field was omitted by mistake — there is nowhere to put one.**

### G.3 A related presentation defect, recorded not fixed

`AppShell.js:263` shows the platform organisation as *the* organisation in the header. For a `super_admin` this is accurate but misleading: it reads as "you are working in AMSDP platform", which is true of the session and false of the operator's intent. Whatever is decided in §K, the header should distinguish "your home organisation" from "the tenant you are currently acting on" once acting-on-a-tenant becomes possible.

---

## H. Findings register

Severity is about consequence in the current demo/dev environment, not about exploitability on the public internet. `Status` is `open` (defect), `decision` (behaviour is defensible but unauthorised — needs the Product Owner), or `by design` (recorded so it is not "fixed" by mistake).

| ID | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| **MT-01** | **Critical** | Clinical create routes derive the tenant from the token and no request can direct them to another tenant. A `super_admin` therefore writes every doctor, patient, schedule, appointment and queue entry into the platform organisation. | `doctor/main.py:111`; `patient/main.py:194`; `scheduling/main.py:295`; `appointment/main.py:2163`; `queuing/main.py:536`, `:546`; schemas `doctor/main.py:55–65` and `appointment/main.py:236–262` carry no `organization_id`; no tenant-switch route (§D.3) | open |
| **MT-02** | **High** | `ScheduleCreate.organization_id` is a **required** field that the server discards and replaces with `auth.organization_id`. The API forces the client to state a tenant and then ignores it. | required at `scheduling/main.py:120`; discarded at `:295`; intent stated at `:266–268`; client sends it at `schedules.js:218`, `scheduling.js:309` | open |
| **MT-03** | Medium | `PatientCreate.organization_id` is accepted (defaulting to `""`) and never read. | `patient/main.py:82` vs `:194` | open |
| **MT-04** | **High** | Organisation *provisioning* is not platform-reserved: `org_admin` holds `org.create`, and `create_org` applies no `require_org_access`. Whether a tenant administrator should be able to create further tenants is a product question, not a code accident. | `permissions.py:54`; `organization/main.py:233` (no guard, unlike `:275`, `:291`, `:331`, `:380`, `:402`, `:418`) | **decision** |
| **MT-05** | Medium | The token's `org` and `role` claims are never compared to the `staff_users` row on each request, so a tenant move or role downgrade stays effective for up to 12 hours, while a revoked capability grant is effective immediately. | `auth.py:346–356`, `:373–375`; `identity/models.py:25` (`_TOKEN_HOURS = 12`); grants reloaded at `auth.py:366` | open |
| **MT-06** | Medium | No membership table exists: one identity belongs to exactly one organisation, so the approved multi-membership model is not implemented and a platform administrator cannot also be a member of a tenant. | `models.py:201`; no membership table in any revision; `AMSDP_Identity_and_Access_Management_Specification_V1.0.md:75`, `:453`, `:470` (O-SaaS-7 / ADR-SAAS-014, `OWNER-APPROVED`) | open (approved target) |
| **MT-07** | Medium | `staff_users.username` is **globally** unique, so two tenants cannot both have `admin`, and a `409` discloses that a username exists somewhere off-tenant. Every comparable code in the same file is tenant-scoped. | `models.py:204` vs `uq_specialty_org_code` at `:187`, `uq_branch_org_code` at `:64` | open |
| **MT-08** | **High** | Cross-tenant support is achievable only by minting a staff account inside the target tenant and logging in as it; every resulting action is audited under the tenant user, never as the platform administrator. | `identity/main.py:172–187` (the one route honouring a body tenant, `super_admin` only) + `:290` (`org` from `user.organization_id`); the audit actor is `auth.user_id` | open |
| **MT-09** | Low | Six request/response models are declared **twice** in `identity/models.py`; the second set silently shadows the first, and the two `StaffUserResponse` definitions differ. An edit to the first copy is a no-op. | `identity/models.py:27,38,42,50,60,64` then `:70,85,89,105,123,127` | open |
| **MT-10** | Low | The comment at `staff.js:154–155` asserts a body `organization_id` "is never trusted". That is false for `super_admin` staff creation and for branch creation, so the comment teaches a false invariant. | `staff.js:154–155` vs `identity/main.py:182–183` and `organization/main.py:331` | open |
| **MT-11** | Low | `DoctorSpecialty` / `DoctorBranch` carry no `organization_id` and inherit the tenant through the doctor. Correct today because every path loads the doctor org-first; nothing in the schema prevents a future direct join. | `models.py:406`, `:425` | by design (constraint to preserve) |
| **MT-12** | Low | `AppShell.js:263` presents the caller's home organisation as *the* organisation, conflating "home tenant" with "tenant being acted on". | `AppShell.js:263` | open (presentation) |

### H.1 What is correct, and must not be lost in the fix

An audit that lists only defects invites a fix that breaks the working parts. These are deliberate, correct and load-bearing:

1. **One tenant key, always NOT NULL, always indexed** (§C.1) — `.clinerules` §3 satisfied in the schema.
2. **Non-disclosing `404` for a foreign tenant or branch**, never `403` (`auth.py:555–559`, `:579–582`), with the reason written down in the docstring.
3. **Cross-org access is written into the *target* tenant's audit trail** (`auth.py:504–544`) so the tenant can see that support touched its data.
4. **Capability grants and doctor assignments reloaded per request**, so revocation is immediate (`auth.py:358`, `:366`).
5. **Doctor scope fails closed**: a doctor or assistant with no active assignment reads nothing rather than everything (`auth.py:239–243`, `:255–269`).
6. **An unknown capability is denied for every role**, `super_admin` included, and `"*"` is not honoured (`permissions.py:23–24`).
7. **Platform capabilities are reserved by declaration, not by convention** (`permissions.py:30–35`), and `is_super_admin` / `can_cross_org` ask the matrix instead of comparing a string (`auth.py:300–319`).
8. **Branch codes and every facility code are tenant- or branch-scoped** (§C.3) — the pattern MT-07 should copy.

---

## I. Test coverage: what the suite does and does not prove

### I.1 The isolation tests that exist

| File | What it establishes |
|---|---|
| `test_platform_admin.py` | 18 tests. No bare `"*"`; `super_admin` capabilities enumerated; unknown permission denied for every role; platform capabilities reserved; `require_org_access` returns **404** for every tenant role; own organisation allowed; platform admin allowed **and audited**; foreign branch 404; branch users need a branch scope; cross-org **read** audited; `org_admin` cross-org read is 404 **and creates no platform-access record**; cross-org **staff update** audited; `org_admin` cannot update foreign staff. |
| `test_denial_audit.py`, `test_denial_audit_contract.py` | Denials are recorded, and the record's shape is contractual. |
| `test_doctor_scope_isolation.py`, `test_doctor_directory_scope.py`, `test_doctor_schedule_and_queue_scope.py` | Read paths honour doctor scope and fail closed. |
| `test_dashboard_org_scope.py` | Dashboard aggregates are tenant-scoped. |
| `test_appointment_branch_scope_contract.py` | The branch-scope contract on booking (the `branch_id` honoured-or-refused behaviour of §F.2). |
| `test_purge_org_assignments.py`, `test_purge_org_contract.py`, `test_purge_org_safety.py` | The guarded purge path — §13.5's safety net expressed as tests. |
| `test_schedule_audit_coverage.py` | Every schedule mutation boundary is audited. |

This is a genuinely strong isolation suite, and it is also why MT-01 was never caught: **every one of these tests exercises shape (a) — an inbound organisation the server checks — or a read path.** Not one test performs a clinical create as `super_admin` and asserts where the row landed.

### I.2 The precise coverage gap

The suite proves, for a platform administrator:

- that it may *read* across organisations (and is audited);
- that it may *update a foreign staff user* (and is audited);
- that it is not refused on its own organisation.

It does **not** once assert, for a platform administrator:

- that `POST /api/v1/doctors` writes into a chosen tenant — it cannot (MT-01);
- that `POST /api/v1/schedules` honours or refuses `organization_id` — it ignores it (MT-02);
- that `POST /api/v1/patients` discards `organization_id` silently (MT-03).

A single test of the form *"as `super_admin`, create a doctor naming organisation X; assert the row's `organization_id` is X, or that the request is refused"* would have failed on the day it was written, and would have surfaced MT-01 before a human found it. **Its absence is the real reason this arrived as a bug report rather than as a red test.** Proposed as WP-2 in §L.3.

### I.3 Tests that exist but were not run for this document

Per `.clinerules` §13.5 the database-backed modules create and then purge fixed test organisations; pointed at `amsdp` they would destroy development data and append to the append-only audit trail. **No test was executed for this audit.** §I.1 is a reading of test source, not a record of a run, and this document makes no claim that any test passes.

---

## J. The reported case: recovering a doctor created into the wrong tenant

**This section is a proposal. Nothing in it has been executed, and nothing in it is authorised by this document.** Data correction is outside read-only audit scope and requires its own approval (`.clinerules` §15.3).

### J.1 What the code predicts, stated as a prediction

Given MT-01, the code predicts the observed symptom exactly:

1. the platform administrator signs in — its token carries the platform organisation as `org`;
2. it opens the doctor form and submits a doctor for a tenant clinic;
3. `DoctorCreate` has no `organization_id` (`doctor/main.py:55–65`), so the route writes `auth.organization_id` (`:111`);
4. the doctor row's `organization_id` is therefore the **platform** organisation;
5. every read path filters doctors by `auth.organization_id`, so the tenant does not see it.

Note step 5's nuance: the record is not necessarily invisible to the platform administrator itself. If it lists doctors while scoped to the platform organisation, the record appears; the tenant it was meant for never sees it. That asymmetry is itself consistent with the report.

### J.2 The read-only diagnostic that should precede any correction

Before changing a single row, establish the facts. All steps are reads, run on the Ubuntu host per §13.3, with the account that owns `/home/shomonrobie/amsdp`:

| # | Question | Read |
|---|---|---|
| 1 | Which organisation is the platform administrator in? | the `staff_users` row for that username |
| 2 | Which organisation owns the reported doctor? | the `doctors` row for that doctor |
| 3 | Do those ids match, and is either one the AMSDP platform organisation? | compare against the platform tenant's `organizations` row |
| 4 | How many other clinical rows are in the same situation? | doctors / patients / schedules / appointments grouped by `organization_id`, joined to the creating actor in the audit trail |
| 5 | What did the audit trail record? | the create event for that doctor — actor, `organization_id`, timestamp |
| 6 | Is the tenant's own org id what the operator believed? | the `organizations` / `branches` rows for the named clinic |

Step 4 is the important one, and the reason not to treat this as a single-record repair: if the platform administrator has been onboarding for a while, the same defect has been writing every clinical record they created into the platform organisation, and correcting one doctor would leave the rest as silent litter.

### J.3 Correction options, for the Product Owner to choose

Presented in order of preference. **None is authorised yet.**

- **Option 1 — Fix forward, then re-create properly (recommended).** Land WP-1…WP-3 (§L.3) so the correct path exists; then have the tenant re-create the affected records under a tenant-scoped session, and retire the mis-tenanted originals through the application's own deactivation path. Preserves the audit trail, uses no manual SQL, and leaves a demonstrable record of the fix.
- **Option 2 — One-off data migration, separately approved.** A forward-only, idempotent Alembic revision that moves the identified rows and their dependants to the correct `organization_id`, with the affected ids enumerated and the count asserted. Requires approval under §13.5 and §15.3, a verified backup first (§15.4 C), and an audit record of the act. It rewrites the tenant attribution of existing rows, which is why it is not the default.
- **Option 3 — Leave in place, document as a demo artefact.** Acceptable only if the record has no onward references and the demo narrative can absorb it. Cheapest, least honest.

### J.4 What must not be done

- No `UPDATE` by hand against `amsdp`.
- No delete of the mis-tenanted record to "tidy up" — the audit trail refers to it.
- No re-seed or reset to make it disappear (§13.5, §15.3).
- No impersonating a tenant user to re-create it as a workaround for MT-08, because that would reproduce MT-08's attribution defect.

---

## K. Decisions the Product Owner must make

Three questions have no defensible default. Each is a product decision, and picking one silently would be exactly the failure this audit is about.

### D-1 — Should a tenant administrator be able to create organisations? (MT-04)

`org_admin` holds `org.create` (`permissions.py:54`), and `create_org` applies no cross-org guard (`organization/main.py:233`). Either answer is coherent:

- **Platform-reserved** — strip `org.create` from `org_admin`; tenancy becomes something only the operator grants.
- **Intentional self-service** — keep it, document it as such, and add the missing audit context so a created organisation records who provisioned it.

The audit's view: for a multi-tenant *platform*, provisioning is the operator's act; for a white-label deployment where a partner manages many tenants, it is not. **It is a business-model question, not a code question.** No change should be made until it is answered.

### D-2 — What should a platform administrator's *clinical* create mean? (MT-01/02/03)

The current answer is accidental: "create it in the platform organisation." Three viable intended answers:

- **(a) Refuse.** A `super_admin` may not create clinical records at all, because clinical records belong to tenants. Simplest, smallest, safest; it makes the wrong-tenant outcome impossible rather than merely visible — `403` with a clear message ("sign in as a tenant user to create clinical records").
- **(b) Require an explicit target.** Clinical create schemas gain a required `organization_id`, and the routes call `require_org_access(...)` — shape (a) everywhere, matching branches and staff. A platform administrator names the tenant per request; a tenant user's value is checked against their token and passes.
- **(c) Act-as-tenant.** A real tenant scope: the session names the tenant being acted on, the header shows it, and all writes inherit it while platform-admin attribution is preserved in the audit trail. Largest change, best operator experience, and the only option that also fixes MT-08's attribution defect.

The audit's view: **(b) is the correct MVP answer** — it is small, it makes intent explicit, and it reuses machinery that already exists and is already tested (`require_org_access` and its target-tenant audit). **(c) is the correct long-term answer.** **(a) is the correct answer if clinical data entry is not the platform administrator's job at all** — worth asking directly, because it would make this entire class of bug vanish.

### D-3 — Should support actions be attributable to the person who performed them? (MT-08)

Today cross-tenant work is done by logging in as a tenant user, which erases who really did it. If the operator must be able to support a tenant, the audit trail needs both identities — acting user **and** the session's tenant — which is part of option (c) above. If support-by-impersonation is acceptable for the MVP, that should be written down as an accepted limitation rather than left implied.

---

## L. Proposed remediation work packages

**Proposals only.** No work package below is authorised, started or scheduled by this document; each needs a Product Owner decision and its own register entry (§14, §15). They are ordered so that each is publishable and testable on its own, and so that the cheapest safety win lands first.

### L.1 Dependency and order

| WP | Title | Fixes | Depends on | Risk if deferred |
|---|---|---|---|---|
| **WP-1** | Decide D-1, D-2, D-3 | — | PO | Every later package guesses at intent |
| **WP-2** | Failing isolation tests for platform-admin clinical writes | — (pins MT-01/02/03) | WP-1's D-2 | The defect stays invisible to CI |
| **WP-3** | Make clinical creates tenant-explicit (`require_org_access`) | MT-01, MT-02, MT-03 | WP-2 | Every platform-admin clinical record keeps landing in the platform org |
| **WP-4** | Platform-admin scope for org provisioning | MT-04 | WP-1's D-1 | Tenants can mint tenants |
| **WP-5** | Client support for acting on a tenant | MT-12 | WP-3 | Correct server, unusable UI |
| **WP-6** | Per-request org/role re-validation | MT-05 | — | Up to 12 h of stale authority |
| **WP-7** | `(organization_id, username)` uniqueness | MT-07 (+ residue of MT-08) | PO approval (migration) | Two tenants can never both have `admin` |
| **WP-8** | Membership table per ADR-SAAS-014 | MT-06, MT-08 | WP-3, WP-7 | Multi-tenant staff impossible |
| **WP-9** | Hygiene: duplicate models, misleading comments | MT-09, MT-10 | — | Future edits land on the shadowed copy |

### L.2 The one-line reason WP-2 comes before WP-3

Fixing a defect that no test can see means the next refactor can silently reintroduce it. WP-2 is the cheap insurance: it fails today, and it passes only when WP-3 is genuinely done.

### L.3 Package detail

**WP-2 — failing tests first.** New module `backend/tests/test_platform_admin_clinical_writes.py`:
`test_super_admin_doctor_create_lands_in_named_org_or_is_refused`,
`…_patient_create_…`, `…_schedule_create_…`, `…_appointment_create_…`,
plus `test_schedule_create_organization_id_is_honoured_or_refused` (MT-02)
and `test_patient_create_organization_id_is_rejected_not_ignored` (MT-03).
Written against the D-2 answer, they fail on the current tree and document the defect in executable form. **These are the tests that would have caught this.**

**WP-3 — make the tenant explicit.** Add a required `organization_id` to `DoctorCreate` (`doctor/main.py:55`), `PatientCreate` (`patient/main.py:81`, removing the dead `= ""` default) and `AppointmentCreate` (`appointment/main.py:236`); make `ScheduleCreate` honour the field it already requires (`scheduling/main.py:120`, `:295`). Each route resolves the target through `require_org_access(data.organization_id)` before writing, so cross-tenant creation is audited into the target tenant's trail exactly as branch creation already is (`organization/main.py:331`). Under D-2(a), the same edit instead returns `403` for `super_admin` on these routes — the packages differ only in the last mile.

**WP-4 — provisioning scope.** Per D-1: either remove `org.create` from `org_admin` (`permissions.py:54`) and add a test asserting the refusal, or keep it and audit `actor` + provisioning context on create (`organization/main.py:233`).

**WP-5 — client.** Give the platform administrator a target-organisation picker on the clinical create forms (reusing the org list `orgs.js` already fetches), send the chosen id, and show it in `AppShell` as the *acting* tenant, distinct from the home organisation (`AppShell.js:263`).

**WP-6 — token freshness.** Either shorten `_TOKEN_HOURS` (`identity/models.py:25`), or re-read `organization_id`, `role` and `status` from `staff_users` in `get_current_user` and reject on mismatch (`auth.py:346–375`), or add a token version column bumped on role/tenant/status change. Whichever is chosen, a test should assert that a deactivated user's live token stops working immediately — matching the immediacy that capability grants already have.

**WP-7 — username scope.** Replace the global unique on `staff_users.username` (`models.py:204`) with `UniqueConstraint("organization_id", "username")`, following `uq_specialty_org_code` (`:187`). Requires a migration (PO approval, §15.3) and a decision about platform-admin login, which is currently username-only.

**WP-8 — membership.** Introduce the membership table ADR-SAAS-014 already describes (`AMSDP_Identity_and_Access_Management_Specification_V1.0.md:453`, `:470`), backfilled from `staff_users.organization_id`, with `organization_id` retained on the user as the home tenant. This is the structural fix for MT-06 and the enabler for D-2(c)/D-3; it is also the largest change and should not be attempted before WP-3.

**WP-9 — hygiene.** Delete the shadowed first set of models in `identity/models.py` (`:27–64` vs `:70–127`), and correct the comment in `staff.js:154–155` so it states the rule the code actually intends rather than a rule three routes break.

---

## M. What this audit does **not** establish

The evidence standard (`.clinerules` §7) requires this to be stated plainly. This document is **static analysis at IMPLEMENTED level and nothing more.** It is **not** VERIFIED and it is **not** ACCEPTED.

| Not established | Why |
|---|---|
| The actual `organization_id` of the reported doctor | No database read was performed. MT-01 *predicts* it; the prediction is not an observation. |
| Which organisation **is** the AMSDP platform organisation in the running database | Not read. The platform organisation is identified here only by the code's behaviour, never by an id. |
| That the defect has produced more than the one reported record | Not counted; §J.2 step 4 is the query that would answer it. |
| That any test in §I passes, or that the suite is green | No test was run (§I.3; §13.5 forbids pointing the purging suite at `amsdp`). |
| Runtime behaviour of any route | No API call, no browser session, no container inspected. |
| That the deployed Ubuntu revision equals the audited revision | The audited revision is the Windows working tree / `origin/hackathon-mvp`; the host's deployed SHA was not read for this audit. |

Everything asserted above is traceable to a file and a line number at revision `0cbfa3974f4ddc2a8c0bcb870304e46ca6d0a986`. Where the code's behaviour is *inferred* — for instance that a given route writes the platform organisation — the inference is from a literal `organization_id=auth.organization_id` assignment on that route's own path, not from a general claim about the framework.

---

## N. Governance and skill compliance

Per `.clinerules` §6.

### N.1 Applicable governance and what was applied

| Domain (§4 row) | Document / artefact | How it was applied |
|---|---|---|
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (as adapted, Assessment §3); Business Rules §4–6; `backend/common/auth.py` scope checks; `backend/common/models.py` | §C and §E audit the tenant key, its NOT NULL-ness and the scope checks against these. |
| Authentication, RBAC, permissions | `saas-auth-and-authorisation.md` (adapted); Business Rules §7–8; `backend/common/permissions.py`; IAM specification | §D, §E.1–E.2 and D-1 derive from them. |
| Backend API / service endpoints | `saas-application-security.md` (adapted); Business Rules Parts II–X | §E.5 and §F trace the request path per endpoint. |
| Frontend UI | `saas-frontend-ux.md` (adapted); shared components; `frontend/lib/i18n.js` | §G. |
| Audit / data integrity | `saas-observability.md` (adapted); `backend/common/audit.py`; Business Rules Part X | §E.3 and MT-08 concern audit attribution and denial recording. |
| Documentation placement | `.clinerules` §11, §12; `AMSDP_Docs_Index_V1.0.md` | Report written to `docs/architecture/` per §11; the index was consulted before reading and is updated in the same task. |

Conflicts found: none between a governance document and the observed code. The single substantive conflict is **inside the code** — `identity/main.py:182–183` honours a body tenant while `scheduling/main.py:295` discards one — and it is reported (§F.2, MT-02/MT-03) rather than resolved, because resolving it is D-2.

### N.2 Skills

**No skill was used, because none is installed.** Verified per §5: no `.clinerules/skills/`, no `.claude/skills/`, no repository `skills/` directory. The governance documents in N.1 were used instead, as §5 directs. No skill is claimed and none was simulated.

### N.3 Evidence of the work performed

- **Read** (source, this session): `backend/common/{models,auth,permissions}.py`; `backend/identity/{main,models,routes}.py`; `backend/organization/main.py`; `backend/{doctor,patient,scheduling,appointment}/main.py`; the Alembic chain (membership search); the IAM specification; the docs index; the execution register; and the frontend files in §G.1.
- **Written:** this document, one entry in `AMSDP_Work_Package_Execution_Register_V1.0.md` (§121), and its registration row plus Revision 167 in `docs/governance/AMSDP_Docs_Index_V1.0.md` (`.clinerules` §12: an unindexed document is an incomplete task).
- **Not executed, deliberately:** any database query, any HTTP request, any test run, any deployment, any code or schema change. **This audit was read-only and left the system exactly as it found it.**

### N.4 Deviations and limitations

1. **No runtime verification** — by design (§13.5) and by scope. Recorded in §M.
2. **Terminal enumeration was partially unreliable** in this session; the findings it touched were re-derived by directly reading the cited files, so every line reference in §F rests on a file read, not on a search hit. The searches that did succeed (`identity/models.py` class list; the `backend/tests/` isolation-file list) are corroborated by direct reads of the same files.
3. **Severity is judgement, not measurement.** The `Critical` on MT-01 reflects that the platform administrator has no correct path for a core workflow — not a measured incident count.

---

## O. The answer in one paragraph

A `super_admin` creates resources in the AMSDP platform organisation because the tenant of every clinical write is taken from the login token rather than from the request, and that token carries the platform administrator's own `organization_id`. There is no membership model and no tenant-switch route, so the platform administrator has no way to say "this doctor belongs to that clinic" — and the create schemas either omit the organisation field, accept it and ignore it, or, worst of all, require it and then discard it. Isolation itself is implemented well: one NOT NULL tenant key, non-disclosing `404`s, target-tenant audit for cross-org access, and fail-closed doctor scoping. The defect is not that isolation is broken; **it is that a legitimate operator need was never given an authorised path, so the system silently substituted the operator's own tenant and then faithfully hid the result.** The fix is a small, explicit tenant target on the clinical create paths (WP-3), decided first (D-2), and pinned by the test that should have existed from the beginning (WP-2).

---

**End of document.**
