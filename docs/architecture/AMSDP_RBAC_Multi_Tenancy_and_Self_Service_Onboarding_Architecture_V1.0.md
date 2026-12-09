# AMSDP — RBAC, Multi-Tenancy and Public Self-Service Onboarding Architecture

**Document ID:** `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0`
**Programme:** AMSDP Role-Based Access Control, Multi-Tenancy, Organisation Administration and Public Self-Service Registration
**Work package:** **WPA-0 — Architecture and Implementation Scope Assessment (Gate 0)**
**Date:** 2026-12-09
**Author:** Cline (agent), on the Windows development workstation
**Assessed revision:** `2bb188ad37898e644f16d690061f11862ccb957c`, branch `hackathon-mvp`
**Predecessor:** `docs/architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` (Docs Index Revision 167)
**Status:** **`ASSESSED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**

> **This is a Gate 0 document.** It changes no application code, no schema, no data, no configuration and
> no deployment. It ends at a stop: the next act is the Product Owner's, not the agent's.

---

## §A — Document control, scope and method

### A.1 What this document is

This is the assessment and implementation-scope report required before any code is written for the
programme to make AMSDP a genuinely multi-tenant platform with platform administration, organisation
administration, and public self-service organisation creation.

It does four things and nothing else:

1. **Verifies** the twelve inherited findings (`MT-01`…`MT-12`) against the code at the assessed
   revision, rather than repeating them.
2. **Assesses** the RBAC model, the identity/membership model, the tenancy mechanics, the API surface,
   the schema and migration chain, the frontend and the test coverage as they actually are.
3. **Specifies** the target architecture — RBAC matrix, membership model, organisation context and
   switching, public registration, free organisation provisioning, platform support access, and the
   extension points a future subscription layer needs.
4. **Sequences** the work into gated packages with acceptance criteria, risks and open decisions.

### A.2 The authority this document works under

| Rank | Authority | Used for |
|---|---|---|
| 1 | Verified runtime state (`.clinerules` §1.1, §7) | What the code does. Every claim below cites `path:line` |
| 2 | Product Owner decisions recorded in `docs/product/` and the SaaS decision registry | Business behaviour, scope, deferrals |
| 3 | `.clinerules` | Non-negotiables: 404-not-403, one tenant key, append-only audit, forward-only migrations, secrets |
| 4 | `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` (IAM) | The approved target identity/authorisation design — **O-SaaS-1/2/7/8/10, ADR-SAAS-003, ADR-SAAS-014** |
| 5 | `docs/architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` | The inherited findings `MT-01`…`MT-12` and their evidence |
| 6 | This programme brief (Parts 1–15) | Scope, gates, prohibitions |

**Where the brief and the code disagree, the code wins as evidence of the present and the brief wins as
the statement of intent** — and the disagreement is reported (§W), not silently resolved.

### A.3 Method, and what it does not establish

**Static inspection only.** In this session I read the files named in §A.5 and the exact line ranges
quoted throughout. I did **not**:

- query any database (no `psql`, no SSH, no `select`), so **no row, count or `alembic_version` was read**;
- issue any HTTP request to any service;
- run any test, linter, type-checker or build;
- read a container log, restart count or deployed image;
- deploy anything, and `.clinerules` §15 was not used;
- run a migration, seed, reset, restore or `.env` change (§13.5, §15.3).

Consequences, stated plainly: every finding here is at **IMPLEMENTED** evidence level (§7). Anything that
depends on **data** — how many organisations exist, whether the reported stray record exists, which
roles the seeded users actually hold in the running database — is **unverified**, and §W lists those
items one by one. No statement in this document is `TESTED`, `VERIFIED` or `ACCEPTED`.

**Why tests were not run, specifically.** The backend suite creates and then *purges* fixed test
organisations against whatever database `AMSDP_DATABASE_URL` names. `.clinerules` §13.5 forbids pointing
that suite at `amsdp` or `amsdp_demo`, and the dedicated test database plus its three-way guard do not
exist yet. Running the suite would therefore have been a data-safety violation, not a verification. See
§Q.1 for the test-execution gate this programme needs.

### A.4 Files written by this work package

Three, all documentation, all under the single authoritative docs tree (`.clinerules` §11):

| File | Nature |
|---|---|
| `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0.md` | **New** (this document). Filename collision-checked: did not exist |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **Modified** — one `architecture/` row plus Revision 168 |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **Modified** — one new section registering WPA-0 |

No migration, no manifest entry (nothing was moved or renamed), no `backend/` or `frontend/` file, no
seed, no `.env`, no deployment.

### A.5 Files actually opened in this session

`backend/common/permissions.py` (whole); `backend/common/auth.py:1–617`; `backend/common/models.py:20–90,
196–345, 1395–1470`; `backend/common/audit.py:40–95`; `backend/identity/models.py:1–150`;
`backend/identity/main.py:140–400`; `backend/identity/routes.py:60–135`; `backend/doctor/main.py:80–145`;
`backend/doctor/profile.py` (targeted); `backend/patient/main.py:60–100, 170–235`;
`backend/scheduling/main.py:100–135, 200–305`; `backend/organization/main.py:200–360`;
`backend/audit/main.py:55–115`; `backend/seed/seed_demo.py:88–112, 379–400`;
`docker-compose.yml` (structure); `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md:61–162,
348–430, 451–570`; `docs/governance/AMSDP_Docs_Index_V1.0.md:1225–1240, 8935–8975`;
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md:9690–9708`; `frontend/lib/auth.js:1–90`;
`frontend/components/AppShell.js` (targeted); `frontend/pages/orgs.js` (targeted).

Route, schema and test facts were extracted by scripted search over `backend/**/*.py`,
`backend/alembic/versions/*.py` and the repository tree — method and counts in §C.1 and §M.1.

### A.6 Status vocabulary used in this document

| Label | Meaning (`.clinerules` §7) |
|---|---|
| `VERIFIED (static)` | The code at the assessed revision demonstrably does this, at the cited lines |
| `IMPLEMENTED` | The code exists and is reachable |
| `AUTHORED` / `DESIGNED` | Specified here; **no code exists** |
| `NOT REPRODUCED` | The inherited finding could not be confirmed at this revision |
| `UNVERIFIED` | Requires data or a running service; not established in this session |

---

## §B — Executive summary

### B.1 The one-paragraph answer

AMSDP's tenancy is **sound and single-tenant in shape**. Every clinical row carries one `organization_id`;
the tenant of every write is taken from the authenticated token; a foreign organisation or branch is a
non-disclosing `404` and is recorded; branch and doctor scopes are enforced on reads as well as writes;
capability grants and doctor assignments are reloaded on **every** request. What is missing is not
isolation — it is the **approved multi-membership model** (`ADR-SAAS-014` / O-SaaS-7, IAM §8.1) and the
**platform identity plane** (`ADR-SAAS-003` / O-SaaS-1, IAM §7). Three platform constructs already exist
in anticipation of that plane and are inert or only partly wired: `PLATFORM_ROLES`
(`common/permissions.py:183–201`) is unreachable, `platform.cross_org` is consulted in exactly two
guards, and `platform_audit_events` is written only by three organisation-configuration modules. Public
self-service onboarding **does not exist in any layer**: no registration endpoint, no verification, no
membership, no provisioning workflow — only an owner-authored, still-untracked public *marketing* site.

### B.2 The five things the Product Owner most needs to know

1. **A clinical record created by a `super_admin` is created inside the organisation named by that
   account's `staff_users.organization_id`** — `common/auth.py:346, 373–375` with `doctor/main.py:111`,
   `patient/main.py:194`, `scheduling/main.py:294–297`, `appointment/main.py:2163`. *Correction to the
   inherited framing:* in the seed there is **no separate platform organisation**. The demo has exactly
   one organisation, `demo-org-001` "Uposhak Hospital" (`seed_demo.py:92–94`), and the `super_admin`
   account `admin` is a staff member of it (`seed_demo.py:381–383`). The record therefore does not land
   in an abstract "platform tenant"; it lands **inside the demo hospital** — which is why a clinic could
   see it, or fail to see it, depending on branch scope.
2. **The most dangerous authorisation defect is not `MT-01` but `MT-04`.** `org.create` is held by
   `org_admin` (`permissions.py:54`) and `POST /api/v1/orgs` requires nothing else
   (`organization/main.py:232–253`): any tenant administrator can mint an organisation, the UI offers it
   (`frontend/pages/orgs.js:14`), and nothing records an owner, a membership or a first administrator.
   The result is an **ownerless tenant** — unreachable by every tenant role, reachable only by the
   platform administrator. No foreign data leaks; the platform accumulates orphan tenants.
3. **Nothing enforces role or organisation freshness.** `get_current_user` re-reads the staff row for
   *status* only; `role` and `org` come straight from the token claims (`auth.py:346–347, 373–375`) with a
   12-hour TTL (`identity/models.py:25`). A demoted `org_admin` keeps `org_admin` authority for up to 12
   hours on an already-minted token. Grants and doctor assignments, by contrast, revoke immediately.
4. **`MT-02`/`MT-03` are safe but untruthful contracts.** `ScheduleCreate.organization_id` is *required*
   (`scheduling/main.py:120`) and never read again; `PatientCreate.organization_id` defaults to `""`
   (`patient/main.py:82`) and is never read at all. Both are discarded in favour of the token. No leak
   exists — the doctor and branch are resolved inside the caller's own tenant
   (`scheduling/main.py:233–242`), and the patient is written with `auth.organization_id`
   (`patient/main.py:192–200`) — but the schema tells a client it may choose a tenant, and it may not.
5. **Public self-service onboarding is a subsystem, not a screen.** It needs a global identity, a
   membership, a verification challenge and an atomic provisioning transaction — three of which do not
   exist in the schema (§N). It cannot be built before the identity/membership decision (`D-4`) is
   answered, because `staff_users.organization_id` is `NOT NULL` (`models.py:201`) and a registered person
   with no organisation yet has nowhere to live.

### B.3 Recommendation

Proceed with an eleven-package programme (§U), the first two being decisions and tests rather than code:

`WPA-1` decisions → `WPA-2` failing tests → `WPA-3` tenant-explicit clinical writes → `WPA-4` membership
model and migration → `WPA-5` session freshness and organisation switching → `WPA-6` platform plane and
platform provisioning → `WPA-7` public registration and verification → `WPA-8` self-service
provisioning → `WPA-9` organisation/branch administration surfaces → `WPA-10` frontend context and
onboarding → `WPA-11` security and regression verification.

**No code may be written before `D-2` (what a platform administrator's clinical create means) and `D-4`
(whether a global identity may exist without a membership) are answered.** Six of the eleven packages
depend on one or both, and the dependency table in §U.2 is explicit.

---

## §C — Current architecture, as built

### C.1 Runtime topology and the size of the surface

Verified from `docker-compose.yml` and a scripted search over `backend/**/*.py` (route decorators only,
`tests/` excluded).

| Component | Container port → host | Entry file | Routes |
|---|---|---:|---|
| `identity` | 8000 → 8110 | `backend/identity/main.py` + `routes.py` | 12 |
| `organization` | 8001 → 8111 | `backend/organization/main.py` + 10 modules | 74 |
| `patient` | 8002 → 8112 | `backend/patient/main.py` | 4 |
| `doctor` | 8003 → 8113 | `backend/doctor/main.py` + `profile.py` | 20 |
| `scheduling` | 8004 → 8114 | `backend/scheduling/main.py` + `sessions/blocks/requests` | 22 |
| `appointment` | 8005 → 8115 | `backend/appointment/main.py` + `worklist/dashboard/reports/tracking/symptoms` | 28 |
| `queuing` | 8006 → 8116 | `backend/queuing/main.py` + `announcements/displays/display/priority/recovery/slip` | 15 |
| `audit` | 8007 → 8117 | `backend/audit/main.py` | 2 |
| `app` | — (shared) | `backend/app/main.py`, `common/health.py` | 3 |
| `frontend` | 3000 → 3100 | Next.js `frontend/pages/` | 25 authenticated pages + public site |
| `db` | 5432 → 5433 | PostgreSQL (`amsdp_pg_data` volume) | 23 Alembic revisions |

**Totals: 168 route decorators — 90 write routes (`POST`/`PUT`/`PATCH`/`DELETE`) and 78 read/health/root
routes.** `backend/app/main.py` is a composition root (`/` only); `common/health.py` adds `/health` and
`/health/ready`. There is **no** `platform` service, **no** `notifications` service and **no**
`announcement` service: the `notifications` and `platform` table *services* named in
`common/models.py` (`__service__ = "notifications"`, `"platform"`) have no deployable counterpart.

Per-module route counts (the basis of §M.1): `organization/facility.py` 17,
`doctor/profile.py` 16, `appointment/main.py` 13, `organization/voice_packs.py` 13, `organization/main.py`
9, `identity/routes.py` 8, `scheduling/requests.py` 7, `scheduling/sessions.py` 7,
`organization/announcement_config.py` 6, `queuing/main.py` 6, `scheduling/main.py` 5, `doctor/main.py` 4,
`identity/main.py` 4, `patient/main.py` 4, `appointment/tracking.py` 4, `appointment/worklist.py` 4,
`appointment/dashboard.py` 3, `queuing/displays.py` 3, `scheduling/blocks.py` 3,
`organization/doctor_name_announcement.py` 3, `organization/notification_config.py` 3,
`appointment/reports.py` 2, `appointment/symptoms.py` 2, `audit/main.py` 2, `common/health.py` 2,
`organization/appointment_config.py` 2, `organization/doctor_directory_config.py` 2,
`organization/queue_calling_config.py` 2, `organization/walk_in_config.py` 2,
`queuing/announcements.py` 2, `queuing/recovery.py` 2, `queuing/slip.py` 2, `app/main.py` 1,
`common/auth.py` 1 (docstring example), `queuing/display.py` 1, `queuing/priority.py` 1.

### C.2 Data model: one tenant key, 32 tables, four tenant-inheriting children

`backend/common/models.py` declares **32 tables**. **23 carry `organization_id` directly**; **nine do
not**:

| Table without `organization_id` | Why | Tenant reachable through |
|---|---|---|
| `organizations` | it *is* the tenant | itself |
| `doctor_specialties` | child of a doctor | `doctors.organization_id` |
| `doctor_branches` | child of a doctor + branch | `doctors.organization_id` |
| `queue_sequences` | per-branch counter | `queue_entries` / branch |
| `queue_display_doctors` | association for a display | `queue_displays.organization_id` |
| `tracking_tokens` | public patient tracking reference | `appointments.organization_id` |
| `tracking_rate_buckets` | throttle bucket | none (operational) |
| `login_attempts` | login throttle bucket | none (operational, `models.py:325–363`) |
| `platform_audit_events` | platform-only events, deliberately tenant-free | none (`models.py:1400–1427`) |

The four **tenant-inheriting children** are exactly the `MT-11` surface: they are safe only for as long as
every read and write goes through a parent that is already org-scoped. Two platform-adjacent tables exist
and are **not** in the migration chain as domain tables: `platform_audit_events` (written — see §K.3) and
`notifications` (declared, no service, no endpoint).

The `organizations` row carries **no ownership, no provenance and no lifecycle state**
(`models.py:31–44`): `id`, `name`, `code` (globally unique), `timezone`, `locale`, `facility_type`,
`address`, `config` (JSON), `status`, `created_at`. `config` is the only extensible slot, and it already
holds token numbering, walk-in policy, doctor-name announcement and duplicate-mobile allowance
(`seed_demo.py:105`; `doctor/main.py:102–109`).

### C.3 Identity, token and session — the mechanical root of `MT-01`/`MT-05`

| Property | As built | Evidence |
|---|---|---|
| Principal table | `staff_users` — one row = one login = **one organisation** | `models.py:196–221` |
| Tenant column | `organization_id` **NOT NULL**, FK to `organizations.id` | `models.py:201` |
| Branch column | `branch_id` nullable | `models.py:202` |
| Role | `role` text on the same row | `models.py:207` |
| Username | **globally** `unique=True` | `models.py:204` |
| Contact | `email`, `mobile` — neither unique, neither verified | `models.py:208–209` |
| Status | `active` / other; re-read on every request | `models.py:211`, `auth.py:355–356` |
| Token | HS256, one symmetric secret, claims `sub`/`org`/`branch`/`role`/`exp` | `identity/main.py:289–294` |
| TTL | 12 hours, no refresh, no `jti`, no `token_version` | `identity/models.py:25` |
| Login | global username lookup, bcrypt, DB-backed throttle per (IP, username) | `identity/main.py:262–297` |
| Branch switching | `POST /api/v1/staff/session/branch` re-mints the token, server computes the permitted set, audits `session.branch.switched` | `identity/main.py:307–380` |
| Organisation switching | **does not exist** | no route; no membership to switch to |

The branch-switch endpoint is the **exact pattern to copy** for organisation switching (§H.2): the client's
choice is a *request*, the permitted set is computed server-side (`common/branch_scope.permitted_branches`
at `identity/main.py:346–354`), a non-permitted id is a non-disclosing `404` (`:355–356`), and a real change
is audited (`:366–375`).

### C.4 The authorisation chain as implemented, against the approved nine factors

IAM §9.1 specifies nine factors. The tree implements **six of them, and three of those differently**:

| # | IAM factor | Implemented? | Evidence |
|---|---|---|---|
| 1 | token valid, unexpired | **yes** | `auth.py:172–179` |
| 2 | **plane matches route** (`scope`) | **no** — no plane, no `scope` claim | `auth.py:346–349` |
| 3 | principal exists and is active | **yes** (status only) | `auth.py:352–356` |
| 4 | **token version current** (`ver`) | **no** — no `token_version` column, no `jti` | `models.py:196–221` |
| 5 | tenant/branch scope | **yes**, as `404` for a foreign tenant/branch | `auth.py:547–568`, `:571–597` |
| 6 | **lifecycle permits the method** | **no** — `organizations` has `status`, not `lifecycle_state` | `models.py:43` |
| 7 | role holds the permission | **yes**, plus delegable grants | `auth.py:433–485`, `permissions.py:232–256` |
| 8 | **module entitled** | **no** — no entitlement resolver, no module gate | — |
| 9 | resource belongs to the tenant | **yes**, by query filter in every handler read | e.g. `patient/main.py:67`, `audit/main.py:112–115` |

Two additions the IAM set does not name, both correct and load-bearing: **doctor-assignment scope**
(`auth.py:223–279`) and **capability-grant reload per request** (`auth.py:70–89, 365–366`). Both fail
closed: an empty assignment list denies reads rather than widening them (`patient/main.py:68–72`).

**The single most important asymmetry in the tree:** factors 7 and 9 are enforced *freshly* on every
request, while the **inputs** to factor 7 for a token-holder — `role` and `org` — are read from the
token (`auth.py:346–347, 373–375`) and never compared with the staff row. `staff_users.role` and
`staff_users.organization_id` are fetched (`user` object) but only `status`, `locale`, `username` and
`doctor_id` are used from it.

### C.5 How a tenant is decided: three shapes, all safe, one untruthful

| Shape | Meaning | Routes (verified examples) |
|---|---|---|
| **Derived** | tenant is the caller's token; no tenant id accepted | `doctor/main.py:86–138` (`:111`), `patient/main.py:178–218` (`:194`), `appointment/main.py:1051`/`:2163`, `queuing/main.py:348`/`:486`, `audit/main.py:101–115` |
| **Inbound-and-checked** | a tenant id may be supplied; it is checked against the caller's, foreign → `404` | `organization/main.py:270–320` (`require_org_access`), `:326–352` (branch create), `audit/main.py:85–98` (`_scoped_org`) |
| **Inbound-and-discarded** | a tenant id is accepted by the schema and **never read** | `scheduling/main.py:118–125` vs `:294–297`; `patient/main.py:81–88` vs `:192–200` |

No route takes its tenant from the body **and trusts it**. That is the property that makes the current
system safe despite `MT-02`/`MT-03`; it is also the property that `WPA-3` must not weaken while it makes
the contracts honest.

### C.6 Frontend as built

- **25 authenticated pages** under `frontend/pages/` (`orgs`, `branches`, `staff`, `doctors`, `patients`,
  `appointments`, `queue*`, `schedules`, `scheduling`, `reports`, `audit`, `voice-packs`, …), plus
  dynamic `queue-display/[org]/[branch].js`, `slip/[entryId].js`, `track/[token].js`.
- An **owner-authored public site** exists as untracked work only: `pages/public/*` (10 pages),
  `pages/login.js`, `components/public/`, `lib/public/`, `styles/public.css`, `tests/public-site.test.mjs`.
  It is *marketing*, not registration: no account creation, no verification, no organisation creation.
- `frontend/lib/auth.js:30–84` is a **hand-maintained mirror** of the server capability matrix, kept
  honest by `frontend/tests/permissions-mirror.test.mjs` (which parses the Python matrix). Any change to
  `PERMISSIONS` therefore requires the mirror in the same commit or that test fails.
- Role-shaped UI is `can('…')` + a nav table; the server remains the boundary
  (`frontend/components/AppShell.js:16–64`).
- **Organisation context is a raw id**: `AppShell.js:263` renders `user.organization_id` from
  `sessionStorage`, i.e. whatever the token carried at login. There is no name, no switcher, and no
  indication that a `super_admin` is acting inside a tenant rather than across tenants.

---

## §D — Verified findings `MT-01`…`MT-12`

### D.1 Verdict table

Each finding was re-derived from the code in this session. "Prior severity" is the inherited audit's; the
"assessed severity" column is this assessment's, after verification.

| ID | Subject | Verdict at `2bb188a` | Prior | Assessed |
|---|---|---|---|---|
| `MT-01` | Single-organisation staff model drives the token's tenant | **VERIFIED, with a factual correction** (§D.2.1) | Critical | **Critical** |
| `MT-02` | `ScheduleCreate.organization_id` accepted and discarded | **VERIFIED exactly** (§D.2.2) | High | **Medium** (contract, not leak) |
| `MT-03` | `PatientCreate.organization_id` accepted and ignored | **VERIFIED exactly** (§D.2.3) | Medium | **Low** |
| `MT-04` | `org_admin` holds `org.create`; endpoint unguarded | **VERIFIED, and worse than described** (§D.2.4) | High | **High** |
| `MT-05` | Stale role/organisation claims | **VERIFIED exactly** (§D.2.5) | Medium | **High** (12 h window) |
| `MT-06` | Multi-membership unimplemented | **VERIFIED** (§D.2.6) | Medium | **High** (blocks onboarding) |
| `MT-07` | Global username uniqueness | **VERIFIED** (§D.2.7) | Medium | **Medium** |
| `MT-08` | Platform support requires impersonation | **VERIFIED, with a correction** (§D.2.8) | High | **High** |
| `MT-09` | Duplicate model definitions | **VERIFIED — five classes defined twice** (§D.2.9) | Low | **Low** |
| `MT-10` | Misleading organisation-id contracts/comments | **VERIFIED, narrowed** (§D.2.10) | Low | **Low** |
| `MT-11` | Inherited tenant relationships | **VERIFIED as currently correct** (§D.2.11) | Low | **Low (preserve)** |
| `MT-12` | Frontend shows home organisation | **VERIFIED** (§D.2.12) | Low | **Medium** (UX + support confusion) |

**Nothing was `NOT REPRODUCED`.** Two findings needed correction of fact rather than of severity
(`MT-01`, `MT-08`), and one needed narrowing (`MT-10`).

### D.2 Findings in detail

#### D.2.1 `MT-01` — the token's tenant is the staff row's single organisation

*Evidence.* `staff_users.organization_id` is one `NOT NULL` FK (`models.py:201`); no membership table
exists anywhere in `backend/alembic/versions/*.py` (§D.2.6); login mints `org` from that column
(`identity/main.py:290`); every request takes `auth.organization_id` from the claim (`auth.py:346, 373–375`);
every clinical write uses it (`doctor/main.py:111`, `patient/main.py:194`, `scheduling/main.py:294–297`,
`appointment/main.py:2163`, `appointment/main.py:1183`).

*Correction to the inherited framing.* The prior audit described the destination as "the platform
organisation". There is no such row in the seed: `DEMO_ORG` is a single organisation
(`seed_demo.py:92–94`) and the `super_admin` account is staff of it (`seed_demo.py:381–383`). A runtime
database *may* hold more (21 legacy organisations are recorded in the programme brief, Part 9 item 10),
but that is data and is **unverified** here. The precise statement is therefore:

> A `super_admin`'s clinical write is created in **the organisation its own staff row names** — in the
> demo, the hospital the demo tenant uses — and *not* in any organisation the caller chose, because no
> route lets it choose one.

*Implications, per the brief's list.* Identity: one row per organisation per person. Memberships: none.
Role assignments: on the identity row, so a role is global to the person even though it is applied to one
tenant. Login: resolves a person, mints one tenant. Tokens: carry that tenant. Active organisation:
whatever was minted. Switching: branch only (`identity/main.py:307`). API authorisation: correct but
single-tenant. Audit attribution: `actor_id` is the real principal, `organization_id` is the affected
tenant — so the trail already distinguishes actor from tenant (§K.3).

#### D.2.2 `MT-02` — schedule organisation id: required, then discarded

`ScheduleCreate.organization_id: str` is **required** (`scheduling/main.py:118–125`, field at `:120`). The
handler never reads it again. Before writing, it checks branch reachability (`:226–227`), doctor scope
(`:232`) and then resolves **both the doctor and the branch inside `auth.organization_id`**
(`:233–242`), refusing either with `404`. The row is written with `auth.organization_id` (`:294–297`) and
audited against it (`:301–304`).

**Consequence:** a client that omits the field gets `422`; a client that sends *another tenant's* id is
silently served as if it had sent its own. No cross-tenant write is possible; the API simply lies about
who chooses the tenant. Severity is a **contract defect**, not an isolation defect — which is why it drops
from High to Medium here while remaining a required fix in `WPA-3`.

#### D.2.3 `MT-03` — patient organisation id: accepted with a default and ignored

`PatientCreate.organization_id: str = ""` (`patient/main.py:81–88`); `register_patient` never reads it and
writes `organization_id=auth.organization_id` (`:192–200`). Duplicate detection is org-scoped (`:204–208`).
Same verdict as `MT-02`, one severity lower because the field is optional and therefore cannot break a
client.

#### D.2.4 `MT-04` — `org_admin` holds `org.create`, and the endpoint enforces nothing else

- `permissions.py:53–71` grants `org.create` to `org_admin` (line 54). The same capability is on
  `super_admin` (`:42`).
- `POST /api/v1/orgs` depends only on `require_permission("org.create")` (`organization/main.py:232–236`)
  and builds the row from the request body (`:240`). There is **no** platform-only guard, **no**
  `require_org_access`, **no** ownership column, **no** membership, **no** first-administrator creation.
- The frontend exposes it to anyone with `org.manage` in the nav (`AppShell.js:16`) and posts directly
  (`pages/orgs.js:14`).

**Why this is the most serious finding in the programme.** A tenant administrator can create an
organisation that *no tenant role can administer*: there is no membership to grant, and the only principal
that can reach it afterwards is a `super_admin` via `platform.cross_org`. The platform accumulates
tenants nobody owns. It also violates the brief's Part 4 requirement in terms ("`org_admin` must not
receive `org.create` as an unrestricted platform capability"), and closing it **changes an approved matrix
entry** — a product decision (`D-1`), not an agent edit.

#### D.2.5 `MT-05` — stale role and organisation claims (12-hour window)

Verified in full: `get_current_user` decodes the token (`auth.py:344`), takes `uid`, `org`, `role` from it
(`:345–349`), re-reads the row (`:352`) and rejects only a missing/inactive account (`:353–356`). Role and
organisation used downstream are **the claim values** (`:373–375`). The same is true of
`get_optional_user` (`:391–428`).

What *is* fresh: capability grants (`:366`), doctor assignments (`:358`), and a switched doctor branch
(`:370`, `_reject_unpermitted_doctor_branch` at `:92–129`). Nothing bumps, revokes or compares
`role`/`org`. There is no `token_version` and no `jti` (§C.3), and the TTL is 12 h
(`identity/models.py:25`), so:

| Change | Takes effect |
|---|---|
| account deactivated | **next request** (`403`) |
| capability grant revoked | next request |
| doctor assignment removed | next request |
| **role downgraded** | when the token expires (≤ 12 h) |
| **organisation membership revoked** | N/A today; with memberships it must be next-request (`D-6`) |
| password changed | never, on existing tokens (no revocation primitive) |
| logout | client-side only |

The IAM design answers this with `ver` + `jti` (IAM §3.2, §4.3); `WPA-5` implements the minimum that makes
revocation next-request without inventing a session store.

#### D.2.6 `MT-06` — multi-membership is not implemented

A scripted search over `backend/alembic/versions/*.py` for `membership` returns **two hits, both in one
docstring** (`d3f5a7b91c24_add_queue_displays.py:18–19`), about a *queue-display* association. No
`organization_memberships`, no join table, no per-membership role. The approved target (IAM §8.1,
`ADR-SAAS-014`) is therefore **entirely unimplemented**, and the superseded one-organisation model
(`ADR-SAAS-013`, recorded `SUPERSEDED`) is what runs.

#### D.2.7 `MT-07` — username is globally unique; contact identifiers are not identities

`username` is `unique=True` (`models.py:204`); `email` and `mobile` are plain nullable strings
(`:208–209`) with no uniqueness, no normalisation and no verification anywhere in the identity service.
Login resolves **username only** (`identity/main.py:278–280`).

Implications for onboarding: a person's global identity will be **email (or mobile)**, and the username
must become a per-membership *display handle* or be retired from the login path. Neither may be changed
without a migration **and** a login-compatibility plan (brief `MT-07`), because every seeded account and
every existing token subject is keyed on today's username. The target (IAM §8.1, `EQ-1`) keeps
`staff_users` as the global identity; the uniqueness question is therefore "unique person identifier"
(e-mail) plus "unique handle per organisation" — recorded as `D-5` (§W).

#### D.2.8 `MT-08` — platform support is only possible by impersonating a tenant user

Verified, with one correction.

- There is **no** `platform_users` table, no platform login, no `scope` claim, no support-grant table
  (§C.3, §C.4).
- `PLATFORM_ROLES` (`permissions.py:183–201`) declares `platform_admin`, `platform_ops`,
  `platform_support` — but **no principal can hold them**: `create_staff_user` rejects any role not in
  `PERMISSIONS` (`identity/main.py:179–180`), and `PLATFORM_ROLES` is not `PERMISSIONS`.
- A second, local notion exists: `organization/voice_pack_policy.py:67` defines
  `PLATFORM_ROLES = ("super_admin",)`. Two different meanings of the same name coexisting is a hazard
  (`MT-09`-adjacent).
- **Correction to the inherited claim that `platform_audit_events` is unused.** It *is* written — by
  `record_platform_audit` (`common/audit.py:58–83`) from three organisation-configuration modules:
  `announcement_config.py:285`, `doctor_name_announcement.py:547`, `voice_packs.py:207`. What does **not**
  exist is a platform-*access* trail: cross-tenant access is recorded into the **target tenant's**
  `audit_events` as `platform.cross_org.access` (`auth.py:504–544`), which is the correct tenant-facing
  behaviour but is not a platform-plane record of the same act.

Because clinical writes derive the tenant from the caller's own staff row (`MT-01`), a platform
administrator *cannot* create or read clinical data in a chosen tenant without a staff row inside it — and
the only way to obtain one is to create a user in that tenant and log in as it, losing the real actor.
**That is the impersonation path.**

#### D.2.9 `MT-09` — five API models are defined twice in one file

`backend/identity/models.py` defines each of `StaffUserCreate`, `StaffUserLogin`, `StaffUserUpdate`,
`StaffUserResponse` and `TokenResponse` **twice**: at `:27/:38/:42/:50/:60` (first) and
`:70/:85/:89/:105/:123` (second). The second definition shadows the first for every importer. The file
itself admits it (`:133–138`: "both are declared twice above for historical reasons, and the later
definition is the one the app uses").

The two sets are **not identical**: the first `StaffUserCreate` has no `doctor_id`/`doctor_ids`; the first
`StaffUserUpdate` has no `branch_id`/`doctor_id(s)`; the first `StaffUserResponse` has no `doctor_id(s)`,
`email` or `mobile`. The shadowed copies are therefore not merely redundant — they are **wrong**, and a
future reader who removes the "duplicate" by deleting the second block would silently strip fields the API
returns. Low severity, non-zero risk; `WPA-3` removes the dead block in a dedicated, test-covered commit.

#### D.2.10 `MT-10` — misleading organisation-id contracts (narrowed)

The inherited finding suggested misleading comments. What is actually present is subtler:

- Two request schemas advertise tenant control that does not exist (`scheduling/main.py:120`,
  `patient/main.py:82`) — the same defect as `MT-02`/`MT-03`.
- The comments that *describe* this are **accurate**: `scheduling/main.py:221–225` says "`organization_id`
  comes from the token (never the body)" and `:266–268` repeats it for the effective-date floor. The author
  knew; the schema was never brought into line.
- One comment is now incomplete: `organization/main.py:232–253` documents `create_org` without noting that
  the caller's own tenant plays no part in the created row and that no owner is recorded.

Verdict: **no misleading comment found**; the misleading artefact is the field. Narrowed to "two dishonest
schemas", fixed by `WPA-3`.

#### D.2.11 `MT-11` — inherited tenant relationships are currently scoped correctly

The four tables without `organization_id` (§C.2) are reached only through scoped parents, and the scoping
is explicit where it matters:

- branch assignments: `profile.py:321` (`Branch.organization_id == org_id`) and `doctor/main.py:203–205`
  (`DoctorBranch.branch_id` + `status`);
- specialties: `profile.py:423` (`Specialty.organization_id == org_id`) and `:632`
  (`Specialty.organization_id == doctor.organization_id`);
- doctor lookups by id: `doctor/main.py:180` (`Doctor.organization_id == auth.organization_id`).

**Verdict: correct today; preserve.** The risk is prospective: any new route touching these four tables
without an org-scoped parent re-opens the finding. `WPA-3` therefore adds a *test per child table*, not a
code change.

#### D.2.12 `MT-12` — the frontend shows a raw home-organisation id

`AppShell.js:263` renders `user.organization_id` — the id from `sessionStorage`, i.e. the token's tenant —
with no name, no switcher and no "acting as platform administrator" affordance. Combined with `MT-01`, the
one screen that should tell an operator *which tenant they are writing into* tells them nothing a human can
read. `MT-12` rises from Low to Medium for that reason: it is the missing control that would have made
`MT-01` visible.

**The file is protected** (owner-modified in the working tree, §T). Any change to it needs explicit
approval.

### D.3 What the findings add up to

Three of them are one defect each, one is the same defect twice (`MT-02`/`MT-03`), and the rest are
consequences:

| Cluster | Findings | Root |
|---|---|---|
| **Identity shape** | `MT-01`, `MT-06`, `MT-07` | `staff_users` is both person and membership |
| **Platform plane absent** | `MT-04`, `MT-08` | no platform principal, no ownership, no support grant |
| **Claim freshness** | `MT-05` | no `ver`/`jti`, role and org taken from the token |
| **Contract honesty** | `MT-02`, `MT-03`, `MT-10` | schemas advertise tenant control that the server ignores |
| **Hygiene** | `MT-09`, `MT-12` | shadowed models; raw id in the shell |

Fixing the first cluster properly (`WPA-4`) also fixes the second half of the fourth, because once a
membership names the active tenant, an inbound `organization_id` has somewhere to be *checked* rather than
discarded.

---

## §E — Existing role and capability inventory

Six tenant roles, one declarative matrix (`backend/common/permissions.py`), one closed delegable list, one
hierarchy, and three **declared but unreachable** platform roles. The frontend mirrors the matrix
(`frontend/lib/auth.js:30–84`) and a test enforces the mirror (`frontend/tests/permissions-mirror.test.mjs`).

### E.1 Tenant roles and what they hold

| Role | Capabilities (verbatim from `permissions.py`) | Level |
|---|---|---:|
| `super_admin` (`:38–52`) | `platform.admin`, `platform.cross_org`, `org.create`, `org.read`, `org.manage`, `branch.read`, `branch.manage`, `facility.read`, `facility.manage`, `symptom.read`, `symptom.manage`, `staff.read`, `staff.manage`, `audit.read`, `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | 6 |
| `org_admin` (`:53–71`) | **`org.create`**, `org.read`, `org.manage`, `branch.manage`, `facility.read`, `facility.manage`, `symptom.read`, `symptom.manage`, `staff.read`, `staff.manage`, `patient.read`, `patient.search`, `patient.create`, `patient.update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | 5 |
| `branch_admin` (`:72–81`) | `branch.read`, `facility.read`, `facility.manage`, `staff.read`, `symptom.read`, `symptom.manage`, `patient.read`, `patient.search`, `patient.create`, `patient.update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*`, `audit.read` | 4 |
| `receptionist` (`:82–120`) | `patient.create`, `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `appointment.create`, `appointment.read`, `appointment.modify`, `appointment.check_in`, `appointment.create_unscheduled`, `queue.view`, `queue.reorder`, `queue.checkin`, `queue.manage`, `queue.recover`, `queue.reposition`, `schedule.session.create` | 3 |
| `doctor` (`:121–147`) | `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `schedule.read`, `schedule.request`, `appointment.read`, `appointment.create`, `appointment.check_in`, `appointment.create_unscheduled`, `queue.view`, `queue.consult`, `queue.recover`, `queue.reposition` | 2 |
| `assistant` (`:148–158`) | `patient.read`, `patient.search`, `facility.read`, `symptom.read`, `appointment.read`, `appointment.check_in`, `queue.view` | 1 |

### E.2 The three cross-cutting mechanisms

1. **Namespace wildcards.** `check()` matches exactly or by a trailing `.*` (`:232–245`). A bare `"*"` is
   **not** honoured; an unknown resource is denied to every role including `super_admin` (Q-1). This is a
   genuine security property and must survive any matrix change.
2. **Delegable grants.** `DELEGABLE_CAPABILITIES` (`:168–177`) is a closed list of exactly three —
   `appointment.book_cross_branch`, `appointment.create_unscheduled`, `appointment.check_in` — widened
   per staff member, optionally per branch, loaded fresh per request (`auth.py:70–89`), revoked without a
   cache (`:281–298`). Nothing delegable can invent authority the role lacks.
3. **Self-escalation guards.** `ROLE_HIERARCHY` (`:206–213`); `can_grant_role()` (`:221–229`) — nobody but
   `super_admin` may grant a role at or above their own level — enforced on staff creation
   (`identity/main.py:184–187`) and on update, including a self-escalation refusal for `super_admin` too
   (`identity/routes.py:194–199`), plus a last-`org_admin` invariant (`auth.py:133–149`).

### E.3 The platform roles that no principal can hold

| Declared role (`permissions.py:183–201`) | Capabilities | Status |
|---|---|---|
| `platform_admin` | `platform.admin`, `platform.cross_org`, `audit.read` | **Unreachable** — no table; staff creation rejects it |
| `platform_ops` | `platform.cross_org`, `audit.read` | **Unreachable** |
| `platform_support` | `platform.cross_org`, `audit.read` | **Unreachable** |

They are a *design stub* (PO-RBAC-05 / O-SaaS-8), not a working plane. Useful nonetheless: the target matrix
extends them rather than inventing a second vocabulary.

### E.4 Observations that constrain the target design

| # | Observation | Consequence |
|---|---|---|
| E-1 | `org_admin` holds `org.create`; no other tenant role does | `D-1`; it must leave the tenant matrix |
| E-2 | `branch_admin` holds `staff.read` but **not** `staff.manage` | A branch administrator cannot create staff; keep, state it, test it |
| E-3 | `branch_admin` holds no `branch.manage` | Cannot create branches — correct per the brief, worth an explicit test |
| E-4 | `audit.read` is held by `org_admin`/`branch_admin`; **branch** scope is applied in the handler (`audit/main.py:76–82`) | A membership model must keep the branch filter, not only the capability |
| E-5 | `super_admin` holds tenant clinical namespaces **and** platform capabilities in one role | The single reason `D-2` is unavoidable: the role straddles both planes |
| E-6 | No capability expresses "manage this organisation's members" | Target adds `membership.manage` rather than overloading `staff.manage` |
| E-7 | No capability expresses "provision a tenant on the platform's behalf" | Target adds `platform.tenant.provision` (route-scoped) — `D-3` |

---

## §F — Target RBAC model

### F.1 Three planes, one vocabulary

No second permission system. The existing `PERMISSIONS` / `check()` / `check_granted()` framework is
extended; the planes are separated by **principal type**, not by a flag on a tenant role (IAM §7.1).

| Plane | Principal | Tenant key | Roles | Purpose |
|---|---|---|---|---|
| **Platform** | platform operator (`platform_users`, IAM §7.2) | **none** | `platform_admin`, `platform_ops`, `platform_support` | Provision and oversee tenants; authorised support |
| **Tenant** | person + membership (`organization_memberships`) | the membership's organisation | `org_admin`, `branch_admin`, `receptionist`, `doctor`, `assistant` | Run one organisation |
| **Branch** | the same membership, `branch_id` set | membership organisation + one branch | unchanged role names | Run one branch of it |

**Invariants (each fails closed):**

- **F-I1** A tenant token never carries a platform capability; a platform token never carries a tenant
  context. MVP: the existing matrix refuses it (`403`). Target: `401 WRONG_PLANE` once the `scope` claim
  exists (IAM §7.2) — `D-3`.
- **F-I2** No tenant role may grant `super_admin`, and no tenant path may create one. Today
  `create_staff_user` refuses an unknown role (`identity/main.py:179–180`) but `can_grant_role` lets a
  `super_admin` grant `super_admin` (`permissions.py:227–229`); after `WPA-6` the platform plane owns that
  decision.
- **F-I3** Platform capabilities reach **metadata and provisioning**, never clinical content. Clinical
  access from the platform plane requires a support grant (§K.2), never a role.
- **F-I4** Branch scope is a *scope*, not a capability: holding `appointment.read` never widens the branch
  set (`auth.py:600–617`; `common/branch_scope.py`).

### F.2 The target capability matrix

Platform column = the platform plane; the rest are tenant roles. `—` means not held. Everything not listed
is denied by `check()`.

| Capability | plat_admin | plat_ops | plat_support | org_admin | branch_admin | receptionist | doctor | assistant |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| `platform.tenant.read` (new) | ✓ | ✓ | ✓ | — | — | — | — | — |
| `platform.tenant.manage` (new) | ✓ | ✓ | — | — | — | — | — | — |
| `platform.tenant.provision` (new) | ✓ | — | — | — | — | — | — | — |
| `platform.audit.read` (new) | ✓ | ✓ | — | — | — | — | — | — |
| `platform.support.grant` (new) | — | — | — | — | — | — | — | — |
| `platform.admin` (existing) | ✓ | — | — | — | — | — | — | — |
| `platform.cross_org` (existing) | ✓ | ✓ | ✓ | — | — | — | — | — |
| `audit.read` | ✓ | ✓ | — | ✓ | ✓ | — | — | — |
| `org.create` | — | — | — | **— (removed)** | — | — | — | — |
| `org.read` / `org.manage` | metadata | metadata | read | ✓ / ✓ | — | — | — | — |
| `branch.read` / `branch.manage` | metadata | metadata | — | ✓ / ✓ | ✓ / — | — | — | — |
| `facility.read` / `.manage` | — | — | — | ✓ / ✓ | ✓ / ✓ | read | read | read |
| `symptom.read` / `.manage` | — | — | — | ✓ / ✓ | ✓ / ✓ | read | read | read |
| `staff.read` / `staff.manage` | — | — | — | ✓ / ✓ | read | — | — | — |
| **`membership.read` / `.manage` (new)** | metadata | metadata | — | ✓ / ✓ | read (own branch) | — | — | — |
| `patient.read` / `.search` | — | — | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| `patient.create` / `.update` | — | — | — | ✓ / ✓ | ✓ / ✓ | create | — | — |
| `doctor.*` | — | — | — | ✓ | ✓ | — | — | — |
| `schedule.*` | — | — | — | ✓ | ✓ | `session.create` | read + request | — |
| `appointment.*` | — | — | — | ✓ | ✓ | create/read/modify/check_in/unscheduled | read/create/check_in/unscheduled | read/check_in |
| `queue.*` | — | — | — | ✓ | ✓ | view/reorder/checkin/manage/recover/reposition | view/consult/recover/reposition | view |

**Reading the matrix.** `super_admin` as a *tenant* role is replaced on the platform plane by
`platform_admin`; its tenant clinical namespaces are deliberately **not** carried across (F-I3). Whether the
name `super_admin` survives as a tenant role at all is IAM §7.4's staged rename R-1/R-2/R-3 — **not** part of
this programme, and `D-7` records the deferral rather than performing it.

### F.3 Delegation, membership and invitation

| Question | Answer |
|---|---|
| Who may invite/create a member? | `org_admin` (`membership.manage` + `staff.manage`); a `branch_admin` may read members of its branch (E-2 preserved) |
| Who may assign a role? | `org_admin`, bounded by `can_grant_role` — never a role ≥ their own, never `super_admin` |
| Who may remove a member? | `org_admin`, refused for the last active `org_admin` (`auth.py:133–149`) |
| May a member edit their own role or membership? | **No.** Self-escalation is refused on update (`identity/routes.py:194–199`); the new membership endpoints must repeat the rule |
| May an `org_admin` grant a branch-scoped capability? | Yes — existing `staff_capability_grants`, still limited to `DELEGABLE_CAPABILITIES` |
| May a platform operator join a tenant? | **Never** without a support grant (§K.2); a platform operator holds no membership |
| Audit requirement | Every membership create / role change / revoke writes `audit_events` in **that** organisation with the real actor |

### F.4 What deliberately does **not** change

- The six tenant role names stay (R-3 is out of scope).
- The closed delegable list stays closed.
- `"*"` stays unhonoured.
- `can_grant_role` semantics stay; only the platform plane gains the right to create a `super_admin`.
- The frontend mirror must be updated in the same commit as any `PERMISSIONS` change
  (`frontend/tests/permissions-mirror.test.mjs` will fail otherwise — a useful enforced invariant, not an
  obstacle).

---

## §G — Organisation and membership model

### G.1 The model (ADR-SAAS-014 as approved, made concrete)

```
staff_users (global identity — the person)
   id, username, password_hash, display_name, email*, mobile*, locale, status, token_version*, created_at
        │ 1
        │
        │ *
organization_memberships (the person's role in one organisation)
   id, staff_user_id, organization_id, role, branch_id?, status, is_primary*,
   granted_by, granted_at, revoked_by, revoked_at, updated_at
        │ *
        │ 1
organizations (the tenant — unchanged)
```

`*` = proposed column. `organization_id` remains the **only** tenant key: the membership is a *join* and adds
no second tenant column to any business table — the ruling already recorded for `O-SaaS-7` (F-1).

### G.2 Why `staff_users.organization_id` must change, and how far

Today the column is `NOT NULL` (`models.py:201`). A registered person who has not yet created an organisation
has no value for it, and inventing one (a placeholder organisation) would manufacture exactly the artefact
`MT-01` punishes. Three options were considered:

| Option | Shape | Verdict |
|---|---|---|
| **G-A** Make `staff_users.organization_id` nullable; role moves to the membership | one identity table, one join | **Recommended** — IAM §8.1's model (`D-4`) |
| **G-B** Keep it `NOT NULL`; public identities live in a separate `accounts` table until promoted | two identity tables | Rejected: duplicates the identity model — the cost `MT-09` already demonstrates |
| **G-C** Placeholder "unassigned" organisation for new registrations | one identity table, fake tenant | Rejected outright: manufactures a tenant and pollutes every aggregate |

**Sequencing matters more than the shape.** The column cannot become nullable in the same release that starts
reading `role` from a membership unless the application already tolerates both. So `WPA-4` lands the table and
the backfill, `WPA-5` switches the token and the read path, and a later migration relaxes the column (§N.3),
honouring `EQ-1`'s "forward-only, no data loss".

### G.3 Invariants

| # | Invariant | Enforcement |
|---|---|---|
| G-I1 | One active membership per (person, organisation) | partial unique index on `(staff_user_id, organization_id) WHERE status='active'` |
| G-I2 | A token names exactly one membership and one organisation | `mem` + `org` claims; `mem` resolved on every request |
| G-I3 | The effective role is the membership's role — never a union | `AuthContext.role` from the membership row |
| G-I4 | A revoked/suspended membership fails on the **next request** | per-request membership load; refusal is `403` (about the caller's own session, not an existence oracle) |
| G-I5 | At least one active `org_admin` per active organisation | `count_active_org_admins` (`auth.py:133–149`), extended to memberships |
| G-I6 | A membership never carries a platform capability | matrix forbids it; write-time validation refuses platform/unknown capabilities |
| G-I7 | A person is never deleted; a membership is revoked, never removed | append-only audit + `status='revoked'` |

### G.4 `doctor_id`, `branch_id` and the two grant tables

- `staff_users.branch_id` / `doctor_id` remain the **default** session context of the person's primary
  membership (compatibility); a membership's `branch_id`, when set, is authoritative.
- `staff_capability_grants` (`models.py:281–318`) already carries `organization_id` and optional `branch_id`.
  It is kept, joined by `staff_user_id`, and **must be filtered by the active organisation** — today
  `AuthContext.has_capability` (`auth.py:281–298`) trusts the loaded rows without that filter, which is
  harmless while one person has one organisation and wrong the moment memberships exist. One-line fix in
  `WPA-4`.
- `staff_doctor_assignments` (`models.py:234–261`) carries `organization_id` too; same rule, same package.

### G.5 Backfill (design only — no data touched)

For every existing `staff_users` row, insert exactly one membership
`(staff_user_id, organization_id, role, branch_id, status='active', is_primary=true)` with
`granted_by='migration:WPA-4'`. Properties: idempotent (`ON CONFLICT DO NOTHING` on the person+org key); no
row deleted; no role changed; no organisation created; reconcilable by two counts (`staff_users` rows =
membership rows; `count(distinct (staff_user_id, organization_id))` = membership rows). Preflight,
backup and reconciliation are specified in §N.4, because `.clinerules` §13.5 and brief Part 9 require them
before any backfill executes.

---

## §H — Organisation context and switching

### H.1 The token after `WPA-5`

| Claim | Today | Target | Why |
|---|---|---|---|
| `sub` | `staff_users.id` | unchanged | the person |
| `org` | from the staff row | from the **membership** | the tenant is chosen by an authorised act |
| `branch` | from the staff row | unchanged (membership default) | one branch per session |
| `role` | from the staff row | from the **membership** | one role per tenant, never a union |
| `mem` | — | membership id | names *which* membership this session acts on |
| `ver` | — | `staff_users.token_version` | one UPDATE revokes every outstanding token |
| `jti` | — | opaque id | names the session in the audit trail |
| `scope` | — | `tenant` \| `platform` | the plane boundary (`WPA-6`, IAM §3.2) |

Claims alone never grant: `WPA-5` makes `get_current_user` **resolve the membership row** and compare `org`,
`role` and `ver` against it on every request. That converts `MT-05` from a 12-hour window into next-request
enforcement, using the same shape as the doctor-branch re-check that already exists (`auth.py:92–129`).

### H.2 Organisation switching — copy the branch switch, do not invent one

`POST /api/v1/auth/session/organization` (new, `WPA-5`), modelled line-for-line on
`identity/main.py:307–380`:

1. Body: `{"membership_id": "…"}` (or `organization_id`; one, not both).
2. Load the caller's memberships, `status='active'`, `staff_user_id = token.sub`.
3. Not in that set → **`404`** (non-disclosing, the same answer an unknown id gets; `.clinerules` §3); the
   denial is recorded by the existing denial middleware.
4. Re-mint the token with the membership's `org`, `role`, `mem`; audit `session.organization.switched` with
   `before`/`after` organisation, in the **target** organisation's trail, attributing the real actor.
5. Return the token **and** the permitted-membership list, so the client never guesses.

No other route may accept a tenant from the request: the tenant comes from this session.

### H.3 Capability discovery for the frontend

`GET /api/v1/auth/me` (new, `WPA-5`), per IAM §9.3: principal id, active organisation (**id and name**),
role, branch, effective capabilities, memberships, and — once the platform plane exists — `support_access`.
The frontend renders from this payload and still shows the server's `403`/`404` verbatim when a cached
capability is stale.

### H.4 What the UI needs, minimally

| Need | Minimum change | Protected? |
|---|---|---|
| Show the **name** of the active organisation | `auth/me` + a shell badge | `AppShell.js` — **needs approval** (§T) |
| Switch organisation | picker calling `POST /auth/session/organization` | `AppShell.js` — **needs approval** |
| Show "no organisation yet" | new onboarding route (`pages/onboarding/*`) | no |
| Show platform context separately | new `pages/platform/*` | no |

The **only** unavoidable protected-file change in the programme is the organisation badge/switch in
`AppShell.js`. Everything else can be built in new files (§O, §T).

---

## §I — Public registration and verification

### I.1 What exists today: nothing, in any layer

| Layer | State | Evidence |
|---|---|---|
| Backend route | none — the unauthenticated surface is reads/tracking only | §M.5 |
| Schema | no account table without a tenant, no verification table | §C.2, §D.2.6 |
| Credential policy | bcrypt with `gensalt()`; **no** password policy, no reset path | `identity/main.py:211`; IAM §2.1 |
| Contact verification | never; `email`/`mobile` are unverified strings | `models.py:208–209` |
| Throttle | DB-backed per (IP, username) on login only | `identity/main.py:262–297` |
| Public site | owner-authored marketing pages, **untracked** | `frontend/pages/public/*` |

### I.2 Required workflow (designed, `WPA-7`)

| # | Step | Endpoint (new) | Notes |
|---|---|---|---|
| 1 | Request an account | `POST /api/v1/public/accounts` | name, email **or** mobile, password, terms acknowledgement; uniform `202` whatever the outcome |
| 2 | Challenge issued | internal | single-use, hashed token, 24 h TTL, `used_at`, `issued_at`, attempt counter |
| 3 | Verify | `POST /api/v1/public/accounts/verify` | sets `email_verified_at` / `mobile_verified_at`; replay or expiry → `410` |
| 4 | Resend | `POST /api/v1/public/accounts/verify/resend` | throttled per identity and per IP |
| 5 | Sign in | `POST /api/v1/staff/login` (extended) | resolves identity by **verified** email/mobile, with username compatibility |
| 6 | Create organisation | `POST /api/v1/onboarding/organizations` | §J |
| 7 | Configure | existing endpoints | §J.3 |

### I.3 The verification channel — the honest constraint

**No email or SMS provider is configured anywhere in this repository.** The `notifications` table exists
(`models.py:1434+`) but has no service, no endpoint and no adapter, and the brief forbids inventing one or
exposing secrets. Therefore:

- `WPA-7` implements the **challenge mechanism and its state machine** in full, behind a channel interface.
- Exactly two channels ship: `console` (development only — the code is written to the local service output)
  and `disabled`.
- With `AMSDP_ENV != development`, `verified` can **only** be reached through a configured real channel. If
  none is configured the endpoint returns `503 CHANNEL_NOT_CONFIGURED`, the account stays
  `pending_verification`, and **provisioning is refused**. There is no silent "verified" path — the brief's
  instruction and `.clinerules` §3 both require that.
- The dependency to record for the owner: a transactional e-mail provider (or SMS gateway), its credentials
  in `.env`, and an outbound-network decision. That is a **deployment** prerequisite, listed in §W.

### I.4 Abuse and enumeration controls

| Threat | Control | Where |
|---|---|---|
| Account enumeration | identical `202` for new / existing / invalid; no timing divergence | `WPA-7` |
| Registration flood | per-IP and per-identity buckets reusing the `login_attempts` shape (new table, same pattern) | `WPA-7` |
| Verification spam | resend throttled; one active challenge per identity | `WPA-7` |
| Verification replay | single-use hashed token + `used_at` + TTL | `WPA-7` |
| Duplicate identity | unique index on the **normalised** verified identifier (e-mail `lower(trim())`; mobile canonicalised like `clean_mobile`) | migration `M-3` |
| Weak passwords | minimum length + common-password refusal (IAM §4.6); never a silent maximum truncation | `WPA-7` |
| Credential stuffing | existing login throttle + generic `401` | already present |
| CSRF | bearer token in a header, no cookie session | already present |
| Mass assignment | explicit Pydantic request models; **no** `data.dict()` into an ORM constructor for public input | `WPA-7` |
| Unverified account doing anything | every tenant-mutating route requires an active membership; a person with none has none | `WPA-4`/`WPA-5` |

---

## §J — Free self-service organisation provisioning

### J.1 Two provisioning paths, one transaction, different gates

| Path | Caller | Gate | Created by |
|---|---|---|---|
| **Platform provisioning** | platform operator | `platform.tenant.provision` (+ `platform.tenant.manage`) | an operator, on behalf of a customer; the first `org_admin` is invited/appointed explicitly |
| **Self-service provisioning** | a verified person with no membership in that organisation | **no capability** — a constrained workflow: verified identity + policy | the creator, automatically its first `org_admin` |
| *(retired)* | `org_admin` via `POST /api/v1/orgs` | `org.create` | **removed** (`D-1`) — this is the orphan-tenant path |

`POST /api/v1/orgs` is therefore **re-scoped**, not deleted: it keeps its path and becomes
platform-only, so existing platform tooling still works, while a tenant `org_admin` loses both the
capability and the UI affordance.

### J.2 The atomic provisioning transaction (`WPA-8`)

`POST /api/v1/onboarding/organizations`, one database transaction, one commit:

```
BEGIN
  1. resolve principal from token (WPA-5) and re-read status + verification flags
  2. refuse if the principal already has a membership (policy, D-8)          → 409 POLICY_ONE_ORG
  3. validate payload (name, facility_type, timezone, address, locale)       → 422
  4. derive a unique organisation code; retry on collision                   → 409 CODE_TAKEN (never reuse)
  5. INSERT organizations (status='active', provisioning_source='self_service',
                           created_by_user_id=<principal>)
  6. INSERT organization_memberships (role='org_admin', status='active', is_primary=true,
                                      granted_by=<principal>)
  7. record_audit(organization.created, actor=<principal>, org=<new org>, after={…})
  8. record_platform_audit(tenant.provisioned, actor=<principal>, after={source:'self_service'})
COMMIT
```

Failure at any step rolls back the whole transaction: **no partially created organisation, and no
organisation without its first administrator** (brief §5.2). The `record_audit` write happens inside the same
transaction, so an organisation that exists always has its creation event; the platform-audit row is the
same transaction too (it has no tenant key, so it cannot block on a tenant FK).

### J.3 The onboarding journey after provisioning

| Step | Endpoint used | New? |
|---|---|---|
| Confirm organisation details | `PATCH /api/v1/orgs/{org_id}` | existing (needs `org.manage`, which the creator now holds) |
| Create the first branch | `POST /api/v1/branches` | existing |
| Add doctors | `POST /api/v1/doctors` (+ specialties, branches) | existing |
| Add staff | `POST /api/v1/staff/users` | existing |
| Configure schedules/sessions | `POST /api/v1/schedules`, `…/sessions` | existing |
| Operational settings | org config endpoints (walk-in, notification, queue calling) | existing |
| Start operating | appointments, queue, check-in | existing |

No new endpoint is needed beyond provisioning and membership management — a deliberate outcome: the
programme adds a *front door*, not a parallel building.

### J.4 Duplicate and abuse policy (proposed values, owner to confirm — `D-8`)

| Control | Proposed MVP rule | Rationale |
|---|---|---|
| Organisations per person | **1** self-service organisation; a second requires platform provisioning | prevents farming free tenants; the brief asks for a control, not a specific number |
| Duplicate **name** | allowed, with a warning payload (`similar_organisations: [...]` count only, no ids) | matching names do not imply one legal entity |
| Duplicate **code** | impossible — server-derived, collision-retried | `code` is globally unique (`models.py:37`) |
| Duplicate verified identity | one account per normalised identifier | `M-3` unique index |
| Rapid repeat submissions | same payload within 10 minutes → idempotent replay of the created org (no second insert) | protects against double-click and retry storms |
| Registration/verification rate | per-IP + per-identity buckets | §I.4 |
| Suspicious signup | recorded (`account.created`, `tenant.provisioned`) for later review; **no** automatic block | audit first, policy later |

---

## §K — Platform administration and support attribution (`MT-08`)

### K.1 What a platform administrator may do — and may not

| May | May not |
|---|---|
| List and read organisation **metadata** (name, code, type, status, counts, timestamps) | Read any clinical row (patients, appointments, queue, doctor records) |
| Provision an organisation and appoint its first `org_admin` | Create a clinical record in any tenant through an ordinary tenant route (`D-2`) |
| Suspend / reactivate a tenant (two-person rule, `O-SaaS-14/16`; out of scope here) | Become a member of a tenant, or hold a tenant role |
| Read the platform audit trail | Read a tenant's audit trail except through a support grant or the audited `platform.cross_org.access` path |
| Grant, and be refused, support access | Impersonate a tenant user — **never** |

### K.2 Support access: the approved mechanism vs the MVP stopgap

IAM §7.3 specifies the complete mechanism: a `platform_support_grants` row (one organisation, one module, one
purpose, ≤ 60 minutes, auto-expiring, single-operator), tenant acceptance or a pre-approved policy, an
`X-AMSDP-Support-Access` header plus a tenant banner, and full audit at grant, use and expiry.

**That is `WPA-6`/`WPA-11` scope and is not built here.** The MVP stopgap — already implemented and correct as
far as it goes — is the `platform.cross_org` capability plus `record_platform_access` (`auth.py:504–544`):
every cross-tenant use is written into the **target** organisation's trail as `platform.cross_org.access`,
carrying `actor_id`, `actor_role`, `actor_organization_id` and `target_organization_id` (`:525–536`).

**That is the answer to `MT-08`'s attribution concern for support reads**: the acting person is already
recorded, by identity, in the tenant's own trail. What is missing is (a) a reason/reference, (b) an expiry,
(c) a tenant-visible notice, and (d) any equivalent for *writes* — because there is no legitimate way for a
platform administrator to write into a tenant at all. `WPA-3`/`WPA-6` close (a) and (b) by requiring a reason
on the platform path; (c) and the write case remain `WPA-11`. No impersonation is used at any point.

### K.3 Audit attribution today — what already works

| Event class | Written to | Actor captured | Gap |
|---|---|---|---|
| Tenant business events (`organization.created`, `doctor.create`, `staff.created`, `branch.created/updated`, `schedule.created`, queue transitions, …) | `audit_events` with `organization_id` | `actor_id`, `actor_role` | none material (append-only by policy) |
| Platform cross-org access | `audit_events` in the **target** tenant | real actor id + own org | no reason/expiry (§K.2) |
| Platform configuration policy (announcement config, doctor-name announcement, voice packs) | `platform_audit_events` via `record_platform_audit` | operator id + role | **not used** for tenant provisioning or support |
| Denials (`403`/`404`/`422`) | `audit_events` (`common/denial_audit.py`) | caller | — |
| Login failures | `login_attempts` (operational, pruned) + denial audit | IP + username | correct by design |

`WPA-8` adds `tenant.provisioned` / `tenant.self_provisioned` to `platform_audit_events`; `WPA-6` adds
`platform.support.granted/used/expired` to the target tenant's trail **and** the platform trail.

### K.4 The one thing that must never be built

An "act as tenant" flag on a platform token that silently widens clinical access. If act-as-tenant is ever
wanted, it must be the explicit, time-boxed, tenant-visible support grant of IAM §7.3 — not a session that
looks like a tenant user. This report recommends **against** implementing act-as-tenant in the MVP (`D-2`
option C is recorded but not recommended).

---

## §L — Tenant and branch administration boundaries

### L.1 Who may do what, by plane

| Operation | Platform | `org_admin` | `branch_admin` | Other roles |
|---|---|---|---|---|
| Create organisation | ✓ (provision) / self-service (verified person) | **✗ (removed)** | ✗ | ✗ |
| Read organisation metadata | ✓ (all) | ✓ (own) | ✗ | ✗ |
| Update organisation profile/config | metadata only | ✓ | ✗ | ✗ |
| Create/retire branch | ✗ | ✓ | ✗ (E-3) | ✗ |
| Create/retire facility (floor/room/specialty) | ✗ | ✓ | ✓ (`facility.manage`) | ✗ |
| Invite/create member | ✗ | ✓ | ✗ (E-2) | ✗ |
| Assign role | ✗ | ✓ (bounded by `can_grant_role`) | ✗ | ✗ |
| Grant a delegable capability | ✗ | ✓ | ✗ | ✗ |
| Create doctor | ✗ | ✓ | ✓ | ✗ |
| Create patient | ✗ | ✓ | ✓ | receptionist |
| Book/modify appointment | ✗ | ✓ | ✓ | receptionist; doctor: create/own; assistant: read |
| Check in | ✗ | ✓ | ✓ | receptionist, doctor, assistant |
| Queue operations | ✗ | ✓ | ✓ | matrix; `queue.consult` doctor only |
| Read audit trail | platform trail only; tenant trail via grant | ✓ (org + branch filter) | ✓ (own branch) | ✗ |
| Read another tenant's clinical data | **✗ without a support grant** | ✗ | ✗ | ✗ |

### L.2 Prohibitions the tenant plane must keep (IAM §8.3, extended)

- **TP-1** — a tenant principal may never create, read, reset or enumerate a platform operator.
- **TP-2** — no tenant role, tenant `config` value or request body may confer a `platform.*` capability.
- **TP-3** — no tenant principal may create an organisation other than through the self-service workflow, and
  never one it will not administer.
- **TP-4** — no tenant principal may change its own role or membership (`identity/routes.py:194–199` already
  refuses self-escalation; the membership endpoints must repeat it).
- **TP-5** — no tenant principal may widen its own branch scope.

### L.3 Existing invariants that must survive every package

1. Non-disclosing `404` for a foreign organisation or branch (`auth.py:547–597`).
2. Denials audited, never swallowed (`.clinerules` §3).
3. Doctor scope fail-closed on an empty assignment (`auth.py:239–243`; `patient/main.py:68–72`).
4. `"*"` never honoured (`permissions.py:232–245`).
5. Capability grants loaded per request (`auth.py:365–366`) and now **filtered by active organisation** (§G.4).
6. Last-`org_admin` invariant (`auth.py:133–149`).
7. Branch codes unique per organisation (`models.py:63–65`), not globally.

---

## §M — API endpoint inventory

### M.1 Method, coverage and the declared gap

**Method.** Scripted extraction of every `@app.<verb>("…")` / `@router.<verb>("…")` decorator under
`backend/**/*.py`, `tests/` excluded: **168 routes — 90 writes** (`POST`/`PUT`/`PATCH`/`DELETE`) and 78 reads.
Per-module counts are in §C.1.

**Coverage, stated honestly.** This section enumerates all 168 routes by module, and documents tenant source,
capability, branch scope and audit behaviour **for the handlers opened and read in this session**. The
handler-level table for the remaining routes is **not** produced here: asserting a capability or tenant source
I did not read would violate the evidence standard (`.clinerules` §7). It is a **`WPA-1` deliverable**, by this
exact method — extract the `Depends(require_…)` line and the first tenant-source line per route, then review
the generated table by hand.

### M.2 Clinical and administrative writes — handlers read in this session

| Route | Handler | Capability | Tenant source | Branch scope | Audit |
|---|---|---|---|---|---|
| `POST /api/v1/doctors` | `doctor/main.py:86` | `doctor.*` | token (`:111`) | assignments validated in-org (`profile.py:321`) | `doctor.create` (`:130`) |
| `PATCH /api/v1/doctors/{id}` | `doctor/main.py:235` | `doctor.*` | token (lookup scoped `:180`) | in-org | yes |
| `POST /api/v1/patients` | `patient/main.py:178` | `patient.create` | token (`:194`); body id **ignored** | none (org-wide) | **none** — duplicate check only |
| `PATCH /api/v1/patients/{id}` | `patient/main.py:311` | `patient.update` | token (query scoped) | doctor scope | in-module |
| `POST /api/v1/schedules` | `scheduling/main.py:191` | `schedule.*` \| `schedule.session.create` | token (`:294–297`); body id **required and discarded** | `branch_accessible` (`:226`) | `schedule.created` (`:301–304`) |
| `PATCH /api/v1/schedules/{id}` | `scheduling/main.py:360` | `schedule.*` | token | schedule's branch | in-module |
| `POST /api/v1/appointments` | `appointment/main.py:1051` | `appointment.create` | token (`:1134`, `:1183`) | `booking_target` + branch check | `:1281` |
| `POST /api/v1/appointments/walk-in` | `appointment/main.py:2094` | `appointment.create` | token (`:2163`) | branch (`:2133`) | `:2189` |
| `…/status`, `…/cancel`, `…/reschedule`, `…/check-in`, `…/no-show`, `…/transfer` | `appointment/main.py:1668, 1690, 1745, 1896, 1985, 2230` | `appointment.modify` / `appointment.check_in` | token (scoped load) | branch scope | audit rows at `:829`, `:902`, `:1313` |
| `POST /api/v1/queue/check-in`, `/enqueue` | `queuing/main.py:348`, `:486` | `appointment.check_in` / `queue.checkin` | token | branch | in-module |
| `PATCH /api/v1/queue/{id}`, `POST /queue/reorder` | `queuing/main.py:645`, `:735` | `queue.manage` / `queue.reorder` | token | branch | in-module |
| `GET /api/v1/audit/organization/{org_id}` | `audit/main.py:85` | `audit.read` | **inbound-checked** (`:61–73`) | branch filter (`:76–82`) | platform access recorded (`:73`) |
| `GET /api/v1/audit/{target_id}` | `audit/main.py:101` | `audit.read` | token only | branch filter | — |
| `POST /api/v1/staff/users` | `identity/main.py:172` | `staff.manage` | **body checked** against token (`:182`) | branch validated | `staff.created` (`:244`) |
| `PATCH /api/v1/staff/users/{id}` | `identity/routes.py:124` | `staff.manage` | row-scoped, foreign → `404` (`:114`) | branch rule (`:116–118`) | in-module |
| `POST /api/v1/orgs` | `organization/main.py:232` | **`org.create`** | **none** — creates a new tenant | none | `organization.created` (`:243`) |
| `PATCH /api/v1/orgs/{id}` | `organization/main.py:286` | `org.manage` | **inbound-checked** (`:291`) | none | before/after (`:297–313`) |
| `POST /api/v1/branches` | `organization/main.py:326` | `branch.manage` | **inbound-checked** (`:331`) | new branch | `branch.created` |
| `PATCH /api/v1/branches/{id}` | `organization/main.py:408` | `branch.manage` | branch → org | yes | before/after (`:206–225`) |

**Two audit gaps worth naming.** `POST /api/v1/patients` writes **no** `audit_events` row (it returns
duplicates instead), and a created organisation records its tenant only in the event's `org_id`, never on the
row (§C.2). Both are addressed in `WPA-3` / `WPA-8`.

### M.3 Modules with no handler read in this session (declared gap)

`organization/facility.py` (17), `organization/voice_packs.py` (13), `organization/announcement_config.py` (6),
`organization/appointment_config.py` (2), `organization/doctor_directory_config.py` (2),
`organization/doctor_name_announcement.py` (3), `organization/notification_config.py` (3),
`organization/queue_calling_config.py` (2), `organization/walk_in_config.py` (2), `doctor/profile.py` (16, partly
read), `scheduling/sessions.py` (7), `scheduling/blocks.py` (3), `scheduling/requests.py` (7),
`appointment/worklist.py` (4), `appointment/dashboard.py` (3), `appointment/reports.py` (2),
`appointment/tracking.py` (4), `appointment/symptoms.py` (2), `queuing/displays.py` (3), `queuing/display.py`
(1), `queuing/priority.py` (1), `queuing/recovery.py` (2), `queuing/slip.py` (2), `queuing/announcements.py`
(2), `identity/routes.py` capability endpoints (4 of 8).

Their tenant behaviour is covered by the **three shapes** of §C.5 rather than assumed: each must be classified
in `WPA-1`, and any module found taking a tenant from the body without `require_org_access` is a new finding.

### M.4 The unauthenticated surface (attack surface, not tenant surface)

| Route | Module | Auth | Tenant |
|---|---|---|---|
| `GET /` | `app/main.py:20` | none | none |
| `GET /health`, `GET /health/ready` | `common/health.py:35, 39` | none | none |
| `GET …/{org_code}/{branch_code}` (public display JSON) | `queuing/display.py:386` | none, by design | resolved from **codes** |
| `GET /track/{token}`, `/track/{token}/qr` | `appointment/tracking.py:268, 321` | opaque token + rate limit | resolved from the token |
| `GET …/{entry_id}/slip` | `queuing/slip.py:359` | see module | from the queue entry |

These are the only surfaces an unauthenticated caller can reach, and none accepts a tenant id that it trusts
for a **write**. Registration (`WPA-7`) adds four more, all `POST`, all throttled — the first new
unauthenticated **writes** the platform will have.

---

## §N — Database model and migration plan

### N.1 The chain as it stands

**23 revision files** in `backend/alembic/versions/`; the newest by modification time is
`d1a4c7e92b38_add_schedule_change_requests.py`. **The deployed head was not read** — `alembic_version` is
database state and no database was queried (§A.3). The chain contains **no** membership, subscription,
lifecycle, provisioning, `token_version` or `created_by` column: a scripted search for those words returns only
the queue-display docstring already cited (§D.2.6).

### N.2 Proposed migrations (each forward-only, idempotent, no destructive step)

| ID | Package | Change | Reversible? |
|---|---|---|---|
| `M-1` | `WPA-4` | `CREATE TABLE organization_memberships` + FKs + partial unique index `(staff_user_id, organization_id) WHERE status='active'` + indexes on `organization_id`, `staff_user_id` | Yes — drop the table |
| `M-2` | `WPA-4` | Backfill one membership per existing `staff_users` row (`ON CONFLICT DO NOTHING`) | Data-only; reversing it means deleting rows it created — which needs its own approval **before** it runs |
| `M-3` | `WPA-7` | `CREATE TABLE account_verification_challenges`; add `token_version` (default 1), `email_verified_at`, `mobile_verified_at`; partial unique index on the normalised identifier | Yes — drop table/columns |
| `M-4` | `WPA-8` | `ALTER organizations ADD created_by_user_id, provisioning_source, provisioned_at` (nullable/defaulted) | Yes — drop columns |
| `M-5` | `WPA-6` | `CREATE TABLE platform_users`, `CREATE TABLE platform_support_grants` | Yes |
| `M-6` | after `WPA-5` | `ALTER staff_users ALTER COLUMN organization_id DROP NOT NULL` — **only when** every read path resolves the membership first | Partly — `SET NOT NULL` succeeds only if no row lacks an organisation, which is the safety property |
| `M-7` | `WPA-4` | **No schema change** to `staff_capability_grants` / `staff_doctor_assignments`; the change is the query filter in `auth.py` | n/a |

Nothing here deletes, truncates or rewrites business data. Nothing here adds a second tenant column to a
business table. `M-6` is the only step that relaxes an existing constraint, and it is deliberately last.

### N.3 Ordering, and why `M-6` cannot come first

`WPA-4` (table + backfill) → `WPA-5` (token and read path resolve the membership) → `M-6` (relax the column) →
`WPA-7` (registration can now create a person with no organisation). Doing `M-6` earlier would permit a
`staff_users` row with no organisation while `auth.py:346–375` still trusts the token's `org` — a person whose
token names an organisation they hold no membership in. That is the exact failure mode this programme exists to
remove, so the sequence is a **security requirement**, not a preference.

### N.4 Backfill safety (brief Part 9; `.clinerules` §13.5, §15.3)

A backfill is a **data act** and needs its own written approval. The procedure of record:

1. **Preflight (read-only):** counts of `staff_users`, of `staff_users where organization_id is null`, of
   distinct `(staff_user_id, organization_id)` pairs, and of `organizations` — recorded in the package report.
2. **Backup:** `_tools/pg_backup.sh`; archive verified; size and SHA-256 recorded; never a credential.
3. **Transaction:** one forward-only migration; the backfill is a single `INSERT … SELECT`.
4. **Reconciliation:** `memberships = staff_users` and `distinct (user, org) = memberships`; both must hold
   exactly, or the package fails and rolls back.
5. **Audit check:** `audit_events` count before/after — a backfill writes **no** business audit rows; the
   evidence lives in the package report, not in the append-only trail.
6. **No deletes, no role changes, no organisation creation** at any step.

This report performs **none** of these steps. They are written down so the next gate can be executed without
re-deriving them.

---

## §O — Frontend impact

### O.1 What must change, and where

| # | Need | Files | New? | Protected? |
|---|---|---|---|---|
| O-1 | Login against a global identity (email/username) | `pages/login.js` (owner-authored, untracked), `lib/api.js` | modified | **owner file** — untracked, do not touch |
| O-2 | Public registration + verification screens | `pages/public/register.js`, `pages/public/verify.js` | new | no |
| O-3 | Onboarding: create organisation, then guided setup | `pages/onboarding/index.js`, `pages/onboarding/setup.js` | new | no |
| O-4 | Active organisation badge + switcher | `components/AppShell.js`, `lib/auth.js` | modified | **approval required** |
| O-5 | `auth/me` capability payload instead of a local mirror | `lib/auth.js` | modified | **approval required** |
| O-6 | Platform console (tenant list, provision, support grants) | `pages/platform/*` | new | no |
| O-7 | Hide the "create organisation" form from tenant admins | `pages/orgs.js` | modified | no |
| O-8 | Membership management (invite, role, revoke, last-admin guard) | `pages/staff.js` or a new `pages/members.js` | modified/new | no |

### O.2 The mirror problem

`frontend/lib/auth.js` duplicates `PERMISSIONS` and `frontend/tests/permissions-mirror.test.mjs` fails if the
two drift. Every matrix change in `WPA-3`/`WPA-4`/`WPA-6` must land in **both** files in the same commit. After
`WPA-5`, `auth/me` becomes the source of truth for *what this session may do*; the mirror remains only for
routes the client cannot call `auth/me` for. That is a simplification to make deliberately, not by accident.

### O.3 What the frontend must never do

- Never decide access. `403`/`404` from the server is displayed verbatim, never pre-empted by hiding.
- Never store a second tenant id. The organisation comes from the token and from `auth/me`.
- Never offer an organisation switcher built from a remembered list — it is rendered from the server's
  permitted-membership payload.

---

## §P — Security threat assessment

Each row states what the tree does **today** (verified) and the control the target adds.

| # | Threat | Today | Target control | Pkg |
|---|---|---|---|---|
| T-01 | Horizontal escalation via a forged body `organization_id` | **Safe** — tenant from the token; body ids discarded (`MT-02/03`) | Make the contract honest; where a tenant is accepted, `require_org_access` | `WPA-3` |
| T-02 | Cross-tenant read via a path id | **Safe** — `404`, audited (`auth.py:547–597`) | Keep; add a test per entity | `WPA-11` |
| T-03 | Vertical escalation by granting a role | **Guarded** — `can_grant_role`, self-escalation refusal | Keep; extend to memberships; platform-only `super_admin` | `WPA-4`, `WPA-6` |
| T-04 | `org_admin` minting organisations | **Open** (`MT-04`) | Remove `org.create`; platform/self-service paths only | `WPA-3`/`WPA-8` |
| T-05 | Stale role after demotion | **Open** — 12 h window (`MT-05`) | `ver` + per-request membership resolution | `WPA-5` |
| T-06 | Stale organisation after membership revocation | **N/A today**; would be open | per-request membership resolution → `403` next request | `WPA-5` |
| T-07 | Suspended account | **Closed** — status re-read (`auth.py:355`) | Keep | — |
| T-08 | Disabled organisation | **Open** — `organizations.status` never consulted per request | `403 TENANT_INACTIVE` **after** the tenant check (never before — IAM §9.2) | `WPA-6` |
| T-09 | Token replay after a password change | **Open** — no revocation primitive | `ver` bump on password change | `WPA-5` |
| T-10 | Registration abuse / enumeration | **N/A** — no registration | uniform `202`, throttles, single-use challenges | `WPA-7` |
| T-11 | Verification replay | **N/A** | hashed single-use token, `used_at`, TTL | `WPA-7` |
| T-12 | Duplicate organisations for one identity | **N/A** | policy `D-8`, idempotent replay, one-org rule | `WPA-8` |
| T-13 | Mass assignment on public input | **N/A** (no public write) | explicit request models; never `data.dict()` | `WPA-7` |
| T-14 | Unauthorised role assignment at invite | **N/A** | `can_grant_role` at membership create | `WPA-4` |
| T-15 | Audit tampering | **Closed by design** — append-only, no update/delete path; denial audit | Keep; provisioning also writes platform audit | all |
| T-16 | Platform support misuse | **Partial** — audited reads; no reason/expiry; impersonation is the only write path | support grants + reason + expiry; **no** impersonation | `WPA-6`/`WPA-11` |
| T-17 | Branch escalation by changing a branch id | **Closed** — `branch_accessible` / `404` | Keep; test per entity | `WPA-11` |
| T-18 | Secret exposure through logs/errors | **Closed by policy**; no credential logged | Keep; support-grant tokens never logged | all |
| T-19 | Activation of a foreign tenant's public display | resolved from **codes**, read-only | Keep; codes unique per organisation/branch | — |
| T-20 | Denial of service via registration | **N/A** | per-IP + per-identity buckets, DB-backed like `login_attempts` | `WPA-7` |

**Fail-closed rule, everywhere:** when membership, capability or scope cannot be established, the answer is
denial — not a default, not a fallback, and never a widening.

---

## §Q — Test strategy

### Q.1 The prerequisite nobody can skip: a test database

The backend suite creates and purges fixed test organisations. `.clinerules` §13.5 forbids running it against
`amsdp`/`amsdp_demo`; the brief (Part 9) forbids using them as test databases; the dedicated `amsdp_test`
database and its three-way guard do not exist. **Consequence:** every database-backed test in this programme is
**authorable now and executable only after** the owner authorises a test database. Package reports must state
which tests were authored and which were executed — never blur the two.

| Test class | Runs without a DB? | Notes |
|---|---|---|
| Pure unit (matrix, `can_grant_role`, schema validation, token mint/decode) | yes | no DB, no network |
| Frontend node tests (`permissions-mirror.test.mjs`) | yes | parses the Python matrix |
| API tests via `TestClient` | **needs DB** — the app opens a session per request | executed only under the guard |
| Cross-tenant adversarial API tests | needs DB | same |
| Browser/UI | needs the whole stack | only in a deployment package |

### Q.2 Test matrix per package

| Pkg | Required tests (names indicative) |
|---|---|
| `WPA-2` | `test_super_admin_clinical_create_has_explicit_target`, `test_org_admin_cannot_create_org`, `test_org_admin_can_create_own_branch`, `test_org_admin_cannot_manage_foreign_branch`, `test_patient_create_body_org_is_rejected`, `test_schedule_create_body_org_is_rejected` — **all must fail before `WPA-3`, pass after** |
| `WPA-3` | the above + `test_child_table_*` for the four tenant-inheriting tables (`MT-11`) + `test_identity_models_have_no_duplicate_classes` |
| `WPA-4` | membership CRUD; one-active-per-org uniqueness; last-`org_admin` over memberships; grant isolation between two memberships of one person; backfill reconciliation counts |
| `WPA-5` | role downgrade effective next request; membership revocation effective next request; switching mints a token naming the chosen membership; switching to a non-membership is `404`; `auth/me` matches the matrix |
| `WPA-6` | platform token cannot call a tenant route and vice versa; `org.create` refused for `org_admin`; provisioning writes both audit trails; support grant expires and is tenant-visible |
| `WPA-7` | valid/invalid registration; unverified cannot provision; expiry; replay (`410`); duplicate identity; throttle; weak password; non-development without a channel → `503` |
| `WPA-8` | creator becomes first `org_admin`; creator never `super_admin`; failure mid-transaction leaves no organisation; repeat submission idempotent; the new organisation sees no other tenant's rows |
| `WPA-9` | branch/facility/staff administration inside the tenant; foreign branch `404`; branch_admin limits (E-2/E-3) |
| `WPA-10` | mirror test; `auth/me`-driven navigation; no client-side authorisation decisions |
| `WPA-11` | the full isolation matrix (§Q.3) |

### Q.3 The isolation matrix (every entity, allowed **and** denied)

Entities: organisations, branches, doctors, staff/members, patients, schedules, appointments, queue entries,
announcements/displays, notifications (when a service exists), reports, audit trails. For each: read, create,
update, deactivate — as the owning tenant (allowed), as a foreign tenant (denied, `404`), as a branch-scoped
user outside the branch (denied, `404`), as a platform operator (metadata only; denied without a grant).

**Adversarial inputs:** organisation id in path, body and query; branch id in path, body and query; a membership
id not belonging to the caller; a token from another tenant; a token whose `mem` was revoked; a token with a
hand-edited `role`.

### Q.4 What will **not** be claimed

No test in this document has been executed. No suite was run against any database. Package reports will state
`AUTHORED` until the guard exists, then `TESTED` with the command, the database identity and the counts.

---

## §R — Future subscription readiness

**Payment and billing are not in this programme** and no payment code, table or screen is proposed. What is
proposed is only what the approved architecture justifies, and only where a column is needed *now* for
attribution:

| Extension point | Needed now? | Decision |
|---|---|---|
| `organizations.created_by_user_id` | **Yes** — self-service provisioning must attribute the creator | add in `M-4` (`WPA-8`) |
| `organizations.provisioning_source` (`platform` \| `self_service` \| `seed`) | **Yes** — the brief's §1.6 provenance requirement, and it distinguishes the two provisioning paths | add in `M-4` |
| `organizations.provisioned_at` | Yes, cheap and useful for reconciliation | add in `M-4` |
| Organisation `lifecycle_state` | **No** — `status` already exists; `O-SaaS-5` records that a second field needs a retirement plan for the first | defer (`D-6`) |
| Subscription row, plan, entitlement, usage counters | **No** — speculative; no approved plan vocabulary in code | defer entirely |
| Module keys / entitlement resolver | **No** — specified in the SaaS architecture set (§6) but not implemented; the fixed keys are the extension point | defer |
| `organizations.config` | exists; remains the home for tenant-level `token_numbering`, walk-in policy, announcements | do not overload it with billing |

**The one architectural rule that keeps the future open:** every entitlement decision must read from data per
request (IAM P-6), never from a token. No claim in this design carries a plan, a module list or a quota — so
adding subscriptions later is additive and cannot invalidate an outstanding token.

---

## §S — Deferred features (explicitly not in this programme)

| Deferred | Why | Where it belongs |
|---|---|---|
| Payment, billing, plans, renewals, paid-plan enforcement | Brief §1.6, §14 | a separate subscription programme |
| Clinical documentation, prescriptions, billing/receipts | Brief §1.7 | out of MVP scope |
| MFA for platform operators (`O-SaaS-15`) | requires a TOTP/SMS dependency; a production precondition, not an MVP one | IAM §13.2 |
| Staged rename of `super_admin` (R-1/R-2/R-3) | one-way door, needs token-age gating | IAM §7.4 (`D-7`) |
| Two-person tenant suspension/closure (`O-SaaS-14/16`) | lifecycle design not in this programme | tenant spec |
| Account self-service password reset | needs the same e-mail channel as verification | IAM §6.3 |
| Hard deletion of people/organisations | append-only policy; retention rules undecided | governance |
| Patient portal / patient login | patients are not principals (IAM §3.1) | future |
| Uttara branch retirement, the 21 legacy organisations | brief Part 9 item 10 — separately scoped | a dedicated clean-up task |
| Voice-pack / announcement configuration | brief Part 9 items 11–12 | untouched |

---

## §T — Protected files and owner work

**Untouched in this session, and must remain untouched without explicit approval:**

| Path | State | Note |
|---|---|---|
| `frontend/components/AppShell.js` | **modified** in the working tree | the only file the programme needs to change (§H.4) |
| `frontend/components/ui/Alert.js` | modified | no programme need |
| `frontend/lib/auth.js` | modified | needed later (`WPA-10`, `O-5`) |
| `frontend/pages/_app.js`, `pages/index.js` | modified | no programme need |
| `frontend/pages/login.js`, `pages/public/*`, `components/public/*`, `lib/public/*`, `styles/public.css`, `tests/public-site.test.mjs` | **untracked owner work** | registration screens are new files, deliberately *beside* these, not rewrites of them |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`, `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`, `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` | untracked | preserved byte-for-byte |

**Approval requests that will be needed, each in its own package:**

1. `WPA-10` — modify `frontend/components/AppShell.js` (organisation badge + switcher) and `frontend/lib/auth.js`
   (capability payload). Impact: the shell is shared by all 25 pages; the change is additive and must keep the
   existing `active`/breadcrumb contract. Alternative if refused: a separate organisation banner component
   rendered by each page — more churn, same result.
2. `WPA-10` — if `pages/login.js` must accept an e-mail identifier, that is owner-authored untracked work: the
   change would be a **diff against the owner's uncommitted file**, which I will not stage or rewrite without an
   explicit instruction.

No other protected file is required by the design.

---

## §U — Implementation work packages

### U.1 Numbering, and a declared collision

The brief labels packages **`WP-0` … `WP-10`**. The predecessor audit already registered **`WP-1` … `WP-9`**
with different meanings (Docs Index Revision 167, register §121). Reusing those identifiers would make the
register ambiguous — the one thing a register must not be. This programme therefore uses **`WPA-0` … `WPA-11`**
(`WPA` = *Work Package, Access programme*), and the mapping is given here so no reader has to guess:

| Brief label | This programme | Predecessor label with the same subject |
|---|---|---|
| `WP-0` | **`WPA-0`** (this document) | — (the audit's §L.1 proposals) |
| `WP-1` RBAC foundation | `WPA-3` + `WPA-4` | `WP-1`…`WP-3` (decisions → failing tests → fix) |
| `WP-2` multi-membership | **`WPA-4`** | `WP-8` |
| `WP-3` session freshness | **`WPA-5`** | `WP-6` |
| `WP-4` platform provisioning | **`WPA-6`** | `WP-4` |
| `WP-5` public registration | **`WPA-7`** | — (not in the predecessor) |
| `WP-6` free self-service creation | **`WPA-8`** | `WP-5` (partially) |
| `WP-7` org/branch administration | **`WPA-9`** | — |
| `WP-8` frontend context | **`WPA-10`** | `WP-5` (client support) |
| `WP-9` platform support/audit | **`WPA-6`** + `WPA-11` | `WP-9` (hygiene), `WP-4` |
| `WP-10` security verification | **`WPA-11`** | `WP-7` (uniqueness), `WP-9` |
| — | **`WPA-1`** (decisions), **`WPA-2`** (failing tests) | `WP-1`, `WP-2` |

### U.2 Packages, scope and dependencies

| Pkg | Name | Gate | Scope | Depends on | Blocked by |
|---|---|---|---|---|---|
| **`WPA-0`** | Assessment | **done (this)** | verify, design, sequence | — | — |
| **`WPA-1`** | Decisions and the full route inventory | **next** | answer `D-1`…`D-8`; deliver the handler-level 168-route table; no code | `WPA-0` | **PO decisions** |
| **`WPA-2`** | Failing tests | — | the tests of §Q.2 that must fail today; no production code | `WPA-1` | test DB for execution |
| **`WPA-3`** | Tenant-explicit clinical writes | — | remove `org.create` from `org_admin`; make `ScheduleCreate`/`PatientCreate` tenant fields honest; explicit target for platform writes; `MT-09` hygiene; patient-create audit; the `MT-11` tests | `WPA-2` | `D-1`, `D-2` |
| **`WPA-4`** | Membership model | — | `M-1`, `M-2`; `organization_memberships`; grant/assignment org filtering; membership admin endpoints; backfill | `WPA-3` | `D-4`, backfill approval |
| **`WPA-5`** | Session freshness and switching | — | `M-3` (token_version); `mem`/`ver`/`jti`; per-request membership resolution; `POST /auth/session/organization`; `GET /auth/me`; `M-6` | `WPA-4` | `D-6` |
| **`WPA-6`** | Platform plane | — | `M-5`; `platform_users`; platform login/`scope`; named platform capabilities; `org.create` platform-only; disabled-tenant gate | `WPA-5` | `D-3`, `D-7` |
| **`WPA-7`** | Public registration | — | `M-3` tables; challenges; channel interface; login by verified identifier; throttles | `WPA-5` | `D-4`, `D-5`; channel decision |
| **`WPA-8`** | Self-service provisioning | — | `M-4`; atomic provisioning + first `org_admin`; duplicate/abuse policy; platform audit | `WPA-7` | `D-8` |
| **`WPA-9`** | Org/branch administration surfaces | — | membership UI endpoints wiring, branch/facility/staff boundaries, `E-2`/`E-3` tests | `WPA-8` | — |
| **`WPA-10`** | Frontend context and onboarding | — | `O-1`…`O-8` | `WPA-9` | **`AppShell.js` approval** |
| **`WPA-11`** | Security and regression verification | — | full isolation matrix, adversarial suite, support-grant completion, browser checks | `WPA-10` | test DB; deployment authority |

**Sequencing rule.** `WPA-1` and `WPA-2` produce **no production code**. `WPA-3` is the first package that
changes behaviour, and it may not start before `D-1` and `D-2` are answered. Nothing after `WPA-4` can be
publishable before `D-4` is answered, because the migration is irreversible in practice once memberships exist.

### U.3 Rollback per package (summary; detail in §X)

| Pkg | Rollback |
|---|---|
| `WPA-3` | `git revert` the commit; no schema change → no data implication |
| `WPA-4` | revert the code, then drop the membership table **only** if the backfill has not been used to serve traffic; otherwise leave it inert |
| `WPA-5` | revert code; `token_version` column stays (harmless) and tokens minted with `ver` remain valid |
| `WPA-6` | revert code; `platform_users`/grants tables stay inert |
| `WPA-7` | revert code; challenge table stays inert; accounts created remain but cannot provision |
| `WPA-8` | revert code; `created_by`/`provisioning_source` stay nullable and unfilled for new rows |
| `WPA-10` | revert the frontend commit; the shell returns to the raw id badge |

No rollback deletes business data, and **no rollback restores a database**.

---

## §V — Acceptance criteria

Measurable, per package. "Accepted" is the Product Owner's word alone; this document only proposes the test.

| Pkg | Acceptance criteria |
|---|---|
| `WPA-1` | `D-1`…`D-8` answered in writing; the 168-route table reviewed and complete; every route classified into one of the three tenant shapes |
| `WPA-2` | The named tests exist, **fail** at `WPA-2`, and the failure output is recorded |
| `WPA-3` | `org_admin` receives `403` from `POST /api/v1/orgs`; a platform administrator must name a target organisation and that target is checked by `require_org_access`; `ScheduleCreate`/`PatientCreate` no longer accept a tenant they ignore; patient creation writes an audit event; all `WPA-2` tests pass; `permissions-mirror.test.mjs` passes |
| `WPA-4` | One membership per existing staff row after backfill, reconciled exactly; a person with two memberships sees two different roles; a grant held in organisation A never answers in organisation B; last-`org_admin` guard holds over memberships |
| `WPA-5` | A role downgrade is effective on the next request; a revoked membership is effective on the next request; a switch to a non-membership is `404`; `auth/me` equals `check()` for the active membership; no route accepts a tenant from the body |
| `WPA-6` | A platform token cannot call a tenant route, and a tenant token cannot call a platform route; `POST /api/v1/orgs` succeeds only with a platform capability; provisioning writes `platform_audit_events`; a disabled tenant is refused **after** the tenant check |
| `WPA-7` | Registration → verification → login works end to end **with a configured channel**; without one, verification is refused (`503`) and provisioning blocked; replay returns `410`; duplicate identity refused; enumeration yields an identical response |
| `WPA-8` | The creator is the first (and only) `org_admin`; the creator is never `super_admin`; a forced mid-transaction failure leaves **no** organisation; a repeat submission within the window creates nothing new; the new organisation's reads see zero rows from any other tenant |
| `WPA-9` | Branch/facility/staff administration works inside the tenant and is `404` outside it; `branch_admin` cannot create staff or branches (`E-2`/`E-3`) |
| `WPA-10` | The active organisation is shown **by name**; the switcher lists exactly the server's permitted memberships; every page still works for a single-membership user; all 25 existing pages render |
| `WPA-11` | The §Q.3 matrix passes for every entity, allowed and denied; no regression in appointments, queue, schedules, announcements; results reported with the command and the database identity |

---

## §W — Risks, conflicts and open decisions

### W.1 Decisions the Product Owner must make

| ID | Decision | Why it blocks |
|---|---|---|
| **`D-1`** | Does a tenant `org_admin` keep `org.create`? **Recommendation: no** — remove it; platform provisioning and self-service are the only creation paths | It is an approved matrix entry; changing it needs an owner ruling, and `MT-04` cannot be fixed without one |
| **`D-2`** | What does a platform administrator's *clinical* create **mean**? (A) refuse it; (B) accept an explicit target organisation checked by `require_org_access`; (C) act-as-tenant behind a support grant. **Recommendation: (B) now; (C) only as the §K.2 grant, never as a silent scope** | Blocks `WPA-3`/`WPA-6`; it is the predecessor's unanswered question |
| **`D-3`** | Platform identity: separate `platform_users` + `scope` claim (IAM §7.2), or keep `super_admin` as a tenant role holding `platform.*` for the MVP? **Recommendation: build the plane in `WPA-6`; grant no platform capability to a tenant role for new work** | Blocks `WPA-6` |
| **`D-4`** | May `staff_users.organization_id` become nullable so a person can exist before an organisation? **Recommendation: yes, in the order §N.3 specifies** | Blocks `WPA-4`/`WPA-7`; without it registration needs a second identity table |
| **`D-5`** | Login identifier: verified e-mail (recommended), mobile, or keep the global username? Does `username` become per-organisation? | Blocks `WPA-7`; changes a unique constraint and the login path |
| **`D-6`** | Session-freshness strength: `ver` only, or `ver` + `jti` + explicit session rows? **Recommendation: `ver` in `WPA-5`, `jti` for audit** | Blocks `WPA-5`'s schema |
| **`D-7`** | Is the `super_admin` → `org_super_admin` rename (IAM §7.4 R-1…R-3) in scope? **Recommendation: no — record the deferral** | Affects the matrix and every seeded account |
| **`D-8`** | Self-service policy: one organisation per verified person (recommended), duplicate-name handling, registration/verification rate limits | Blocks `WPA-8` |

### W.2 Conflicts and risks, stated plainly

| # | Item | Assessment |
|---|---|---|
| W-1 | **The brief's Part 4 requirement contradicts `permissions.py:54`** (tenant `org.create`) | Not a defect in either document — a decision never taken. `D-1` resolves it |
| W-2 | **`MT-01`'s record-recovery question cannot be answered statically** | The predecessor's §J.2 read-only diagnostics remain the right first step; no repair is authorised here |
| W-3 | **No test database exists** | Every DB-backed acceptance criterion is unexecutable until one is authorised (§Q.1). The largest risk to *evidence*, not to *security* |
| W-4 | **No e-mail/SMS channel exists** | Registration verification cannot be verified end to end in any environment without one (§I.3) |
| W-5 | **`AppShell.js` is owner work in flight** | `WPA-10` cannot proceed without explicit approval; a diff against uncommitted owner work is the riskiest change in the programme |
| W-6 | **The membership migration is effectively one-way once traffic depends on it** | Hence the backfill approval and reconciliation gate (§N.4) |
| W-7 | **`is_super_admin` is derived from the token role** (`auth.py:301–309`) | Any `PERMISSIONS` edit changes who counts as a platform administrator; matrix edits and the platform plane must land together |
| W-8 | **Two `PLATFORM_ROLES` definitions exist** (`common/permissions.py:183`, `organization/voice_pack_policy.py:67`) | `WPA-6` unifies them; until then a reader may believe the wrong one |
| W-9 | **21 legacy organisations and a stray Uttara branch are recorded but unverified** | Brief Part 9 item 10 defers them; this report neither counts nor touches them |
| W-10 | **The programme cannot be delivered in one release** | Nine packages change behaviour; one deployment would be unreviewable and unsafe. Each gate is deliberate |

### W.3 What this document asserts with confidence, and what it does not

**Confident (static, cited):** the tenant source of every write path it names; the absence of membership,
platform-identity, lifecycle and verification schema; the capability matrix; the route count; the audit
behaviour of the handlers it read; the frontend's raw-id organisation chip.

**Not confident, explicitly marked:** anything depending on data (organisation count, the stray record, the
roles held by the seeded accounts in the running database); the tenant behaviour of the §M.3 modules; the
deployed revision and `alembic_version` on the Ubuntu host.

---

## §X — Rollback and recovery approach

### X.1 Application code

Every package is a single commit (or an import-closed layer, per `.clinerules` §14.2). Rollback is
`git revert <sha>` — never `reset --hard`, never `clean`, never a rebase of published history. A reverted
package leaves its schema in place; every migration above is designed so an inert table or an unused nullable
column harms nothing.

### X.2 Schema

| Migration | If it must be undone |
|---|---|
| `M-1` membership table | drop it **only** before any membership is used to serve a request; otherwise leave inert |
| `M-2` backfill | **not** automatically reversible: deleting rows the backfill created is a data act needing its own approval |
| `M-3` challenges / `token_version` | drop the table; the column may stay (defaulted, ignored by old code) |
| `M-4` organisation provenance | drop the columns; no business row loses meaning |
| `M-5` platform tables | drop them; nothing tenant-facing depends on them |
| `M-6` nullable organisation | `SET NOT NULL` succeeds only if no row lacks a value — a genuine safety check |

**No rollback restores, replaces or resets a database.** A failed package is rolled back in code, reported,
and repaired forward.

### X.3 The reported clinical record (`MT-01`)

Nothing in this report authorises a repair, and nothing about the repair changes:

- the predecessor's **§J.2 read-only diagnostics** (including "how many other clinical rows are in the same
  state") remain the mandatory first step;
- **§J.3** remains the menu of options, with **fix-forward** recommended;
- manual `UPDATE`, deletion, re-seed and impersonation remain **prohibited** as repair mechanisms.

One factual correction carries forward: since the demo has no separate platform organisation (`§D.2.1`), a
record created by `super_admin` lives **inside the tenant the admin's staff row names**, not in an ownerless
"platform tenant". Any repair plan must therefore start by identifying that organisation and those rows —
which is precisely what the read-only diagnostics do.

---

## §Y — Implementation and deployment boundaries

### Y.1 What this document did

- Read code and documentation; ran read-only repository inspection and scripted search.
- Wrote this document, one Docs Index revision and one register section.

### Y.2 What this document did **not** do — and nothing else may do either without separate approval

| Not done | Authority required next time |
|---|---|
| Any application-code change | Gate 1 approval of `WPA-3` |
| Any schema change or migration | Explicit migration approval (§13.5, §15.3) |
| Any seed, reset, restore or data mutation | Explicit data approval, with backup + reconciliation |
| Any database query | read-only diagnostics approval (predecessor §J.2) |
| Any deployment to the Ubuntu host | `.clinerules` §15 covers *deployment*, not migration or data |
| Any `.env` or credential change | Explicit approval (§15.3) |
| Any protected frontend file change | `WPA-10` approval (§T) |
| Any live registration activation or public launch | Brief Part 14 — out of scope entirely |
| Any external communication (e-mail/SMS campaign) | Brief Part 14 — out of scope |
| Any `super_admin` rename (R-1…R-3) | IAM §7.4 + `D-7` |

---

## §Z — Governance and skill compliance

### Z.1 Documents read for this assessment (`.clinerules` §12)

| Document | Used for |
|---|---|
| `.clinerules` | precedence, non-negotiables, docs placement, DB/SSH rules, git authority, deployment authority |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | navigation; row insertion; Revision 167 as the predecessor's registration |
| `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` §2–§3, §7.2–§7.4, §8, §9 | the approved identity, platform-plane, membership and authorisation-chain design |
| `docs/architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` | `MT-01`…`MT-12`, §J.2/§J.3, §L.1 |
| `docs/governance/AMSDP_Hybrid_SaaS_Decision_Reconciliation_Report_V1.0.md` (via search hits) | the `O-SaaS-7` ruling that a membership join adds no second tenant key |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §121 | the predecessor package and the `WP-1`…`WP-9` identifiers this programme avoids reusing |

Routing-table rows applied (`.clinerules` §4): *Backend API/service endpoints*, *Authentication, login,
sessions, RBAC, permissions*, *Multi-tenant data, org/branch isolation*, *Database schema, migrations*,
*Frontend UI/components/pages*, *Audit/data integrity/reporting*, *Documentation* — and, for scope only, *Docker,
deployment* and *LLM/AI tooling* (no action taken under either).

### Z.2 Skills

**No skill was available or used.** Verified: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`
directory exists, and no Cline skill configuration is present in this workspace (`.clinerules` §5). The
governance documents above were used instead, and this section says so rather than implying otherwise.

### Z.3 Verification actually performed

| Check | Result |
|---|---|
| Assessed revision recorded | `2bb188ad37898e644f16d690061f11862ccb957c`, branch `hackathon-mvp` |
| Working tree inspected before any write | 5 modified + 10 untracked owner paths; none staged, none touched |
| Route count | 168 decorators (90 writes) — scripted, `tests/` excluded |
| Table count | 32 tables, 23 with `organization_id` — scripted |
| Migration search for membership/lifecycle/provisioning/`token_version` | two docstring hits only |
| Filename collision check | destination did not exist before creation |
| Tests run | **none** — and the reason is recorded (§A.3, §Q.1) |
| Database queried | **none** |
| Deployment performed | **none**; `.clinerules` §15 not used |
| Protected files modified | **none** |

### Z.4 Placement and index obligations (`.clinerules` §11, §12)

- Written to `docs/architecture/` — an existing subfolder, chosen because this is an architecture and
  implementation-scope document. **No new folder was created.**
- Docs Index **Revision 168** records it, with one `architecture/` table row and its byte size.
- Register section **§122** records the package, its status and its open items.
- **No migration manifest entry**: nothing was moved, renamed or deleted. No owner-controlled document was
  modified.
- No secret, credential, token or connection string appears anywhere in this document.

### Z.5 What this document is not

It is not an approval, not an acceptance, and not evidence of runtime behaviour. It is
**`ASSESSED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**, and §W.3 lists precisely
which claims are static and which are unestablished.

**End of document.**
