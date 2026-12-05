# AMSDP Demo Credential Sheet — V1.0

> **Date:** 2026-11-05  
> **Purpose:** Demo accounts for AMSDP MVP, one per RBAC role.  
> **Login URL:** http://localhost:3100/  
> **API Base:** http://localhost:8110 (Identity Service)

---

## All Accounts

| # | Role | Username | Password | Display Name | Organization | Branch |
|---|------|----------|----------|--------------|--------------|--------|
| 1 | **super_admin** | admin | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Super Admin | org1 | br1 |
| 2 | **org_admin** | org_admin | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Org Admin | org1 | br1 |
| 3 | **branch_admin** | br_admin | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Branch Admin | org1 | br1 |
| 4 | **receptionist** | receptionist | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Receptionist | org1 | br1 |
| 5 | **doctor** | doctor | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Doctor User | org1 | br1 |
| 6 | **assistant** | assistant | `.env` `AMSDP_DEMO_PASSWORD` (shared) | Assistant | org1 | br1 |

> **Rotated 2026-11-11, re-verified 2026-11-12 (finding B-12).** The `super_admin` password is
> deliberately no longer printed here: its earlier value had been published in tracked source files,
> so it was rotated in the running demo database and the new value now lives only in the gitignored
> `.env` (`AMSDP_DEMO_PASSWORD_ADMIN`). This sheet stays the single documented place for the local
> dev/demo seed accounts below — no other file in the tree repeats their passwords; the runtime
> source is always `.env` (key names in `.env.example`).

> **Corrected in place 2026-12-05 (O-D1-2, Product Owner instruction).** All six demo accounts are
> opened by **one** key, `.env` **`AMSDP_DEMO_PASSWORD`**. The `_ADMIN` name in the paragraph above is
> historical: no such key exists in `.env` today, which is why the first authentication attempt of the
> P2 deployment failed (finding F-2 of the P2 deployment record). Verified read-only against the
> running demo database with `bcrypt.checkpw` inside the identity container — the password value was
> read from `.env` via the process environment, never printed, logged or written:
>
> * `AMSDP_DEMO_PASSWORD` validates **6 of 6** accounts (`admin`, `org_admin`, `br_admin`,
>   `receptionist`, `doctor`, `assistant`), all `status=active`;
> * the five literal passwords this sheet used to print validate **0 of 5** — they were stale, not
>   secret, and have been removed; they are deliberately **not repeated here**, in this or any other
>   document;
> * the check issued only `SELECT`s: `audit_events` was `20919` before and `20919` after.
>
> Scope, display-name, organization and branch columns are **unchanged** by this correction. Two of
> those are stale for a different reason and are reported there rather than edited here — the live
> demo organization is `demo-org-001` (not `org1`) and the branch is `demo-br-hq` for `admin` and
> `org_admin` but `demo-br-001` for the other four (not a single `br1`). The receptionist row of the
> RBAC summary below also predates owner decision **D-1**, which added the narrow
> `schedule.session.create` capability. See
> `docs/deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md` §4.

---

## Quick-Start

1. Open http://localhost:3100/ in a browser.
2. Enter **Username** `admin` and the demo password from `.env`
   (`AMSDP_DEMO_PASSWORD` — never committed; see `.env.example`). The same key opens all six
   accounts in the table above (corrected 2026-12-05, O-D1-2).
3. Click **Login** — you will be redirected to the Dashboard.
4. Use the navigation bar to explore Patients, Doctors, Schedules, Appointments, and Queue.

---

## Role Capabilities (RBAC Summary)

| Role | Permissions |
|------|-------------|
| **super_admin** | Everything (`*`) |
| **org_admin** | Org/branch/staff management, all patient/doctor/schedule/appointment/queue ops, audit read |
| **branch_admin** | Branch/staff read, all patient/doctor/schedule/appointment/queue ops, audit read |
| **receptionist** | Patient CRUD, appointment CRUD, queue view/reorder |
| **doctor** | Patient read/search, schedule read, appointment read, queue view |
| **assistant** | Patient read/search, appointment read, queue view |

*Full permission matrix in `backend/identity/permissions.py` (BR §8).*

---

## Demo Data Pre-Loaded

- **Organization:** `UPH-001` (Uposhak Hospital) — *requires POST to `/api/v1/orgs`*
- **Branch:** `BR-UPH-001` (Main Branch) — *requires POST via organization service*
- **Sample Patients, Doctors, Schedules, Appointments, Queue entries** — *created via API calls during E2E test suite*

> **Note:** The in-memory stores are reset when containers restart. Use the E2E test (see below) to re-seed.

## Re-Seed Data (if needed)

```bash
cd /home/shomonrobie/amsdp
python -m pytest backend/tests/test_e2e.py -v
```

This creates org → branch → doctor → patient → staff → login → schedule → appointment → queue → audit entries.