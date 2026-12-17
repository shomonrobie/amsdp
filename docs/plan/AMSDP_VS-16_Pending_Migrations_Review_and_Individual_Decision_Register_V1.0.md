# AMSDP — VS-16 — Pending Migrations Review and Individual Decision Register (V1.0)

| | |
|---|---|
| **Document** | `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-16** — release, deployment, monitoring, rollback and Product Owner acceptance (**preparation only**) |
| **Authorisation** | Product Owner standing instruction `AMSDP-PO-STANDING-VS05-16-AUTH-01` (VS-05 … VS-16); `.clinerules` §15.3 (*a routine deployment must never silently run a migration*); Task List §VS-16 P5/P12 |
| **Author** | Cline (agent), on the Windows development workstation (`E:\amsdp`, branch `hackathon-mvp`) |
| **Status** | **REVIEW — NOTHING APPLIED.** Read from the migration source in the published tree. `amsdp` was not migrated; `amsdp_test` was not touched by this review. |
| **What it asks for** | **Nine separate decisions, `D-1.a` … `D-1.i`** — one per migration, each answered on its own (`.clinerules` §15.3: approval for one act is never approval for the next). This document does **not** request blanket migration approval. |

---

## §1 — Why these nine, and where the chain stands

| Fact | Value | How it was read |
|---|---|---|
| Host database `amsdp` revision | **`d1a4c7e92b38`** | `select version_num from alembic_version` in the `db` container (2026-12-17, read-only) |
| Schema head in the published tree | **`a7c4f1e93b58`** | `alembic heads` on the Windows tree — **one** head, no branch |
| Pending revisions | **9** | `alembic history -r d1a4c7e92b38:head` — a single linear chain (below) |
| Dedicated test database `amsdp_test` | **`a7c4f1e93b58`** — already at head | `_tools/amsdp_test_db_env.ps1 -Verify` (this session) |

The chain, oldest first — each `down_revision` names its single parent:

```
d1a4c7e92b38  (host, current)
   └─ b7f3c1a90d24  add_onboarding_and_staff_memberships          D-1.a
        └─ c4e7a1b93f28  add_staff_invitations_and_role_assignments  D-1.b
             └─ d5b9e3f1a742  add_operational_role_floor_scope        D-1.c
                  └─ a3f7c1d9e5b2  add_appointment_hold_expires_at     D-1.d
                       └─ c6f2a9d4e7b1  add_patient_accounts                  D-1.e
                            └─ e9b4c2f7a1d3  add_active_queue_entry_uniqueness  D-1.f
                                 └─ d7c1e9f4a2b6  add_platform_support_grants   D-1.g
                                      └─ f4b2d8e6a1c9  add_account_verification_challenges  D-1.h
                                           └─ a7c4f1e93b58  add_payments_and_refunds (head)  D-1.i
```

Because the chain is linear, **an approved migration can only be applied after every approved migration
underneath it**. If one revision is declined, every revision above it is unreachable: the decision that
matters most is `D-1.a`, and a decline stops the rest.

### What every one of the nine has in common (read from the source, not assumed)

| Property | Finding |
|---|---|
| **Additive only** | New tables, nullable columns, one `NOT NULL` column *with a server default*, new indexes and constraints. No `ALTER TYPE`, no column drop, no rename, no `UPDATE`, no backfill — read from each `upgrade()` |
| **No row rewritten** | None of the nine contains a DML statement against existing rows |
| **Forward-only, idempotent** | Each `upgrade()` inspects the catalog (`sa.inspect`) or uses raw `IF NOT EXISTS` DDL, so a re-run on a database that already has the object is a no-op |
| **`downgrade()` exists** | Each has one and it drops exactly what `upgrade()` created — see the rollback limit in each §3 entry |
| **Old images stay compatible** | Because the change is additive, the image running on the host today (`90a081fb`) continues to work against the migrated schema: a `NOT NULL … DEFAULT` column is filled by the server, nullable columns are ignored, new tables are never read. *The reverse is not true*: the published images need the new schema. This is why the deployment order is **migrations first, images second** (§5 of the deployment checklist) |
| **Not exercised on `amsdp`** | The chain has been applied to `amsdp_test` (already at head) but never to `amsdp`; the demo database is the one at risk |

### Verification already available to the reader

`docker compose -p amsdp exec -T db psql -U amsdp -d amsdp -c "select version_num from alembic_version"`
(read-only) must answer `d1a4c7e92b38` when the migrations are executed; anything else means the host is not
where this review says it is and the deployment stops (`.clinerules` §15.4 B).

---

## §2 — Pre-apply checks that need no approval (read-only)

Run these on the host before the first migration is applied. They change nothing and answer the only two
questions that could make a migration fail on this data:

```sql
-- 1. the starting revision, read independently of Alembic
select version_num from alembic_version;                       -- expect d1a4c7e92b38

-- D-1.f precondition: the partial unique index would fail if one appointment
-- already has two *active* queue entries.  Expect zero rows.
select organization_id, appointment_id, count(*) from queue_entries
 where appointment_id is not null
   and status in ('waiting','called','in_consultation','skipped')
 group by 1, 2 having count(*) > 1;

-- D-1.c/D-1.e referent tables the new foreign keys point at
select to_regclass('public.facility_floors'), to_regclass('public.doctors'),
       to_regclass('public.staff_users'), to_regclass('public.organizations'),
       to_regclass('public.branches'), to_regclass('public.patients'),
       to_regclass('public.appointments');
```

The duplicate-active-entry query is the **only** check in this review whose answer can stop a migration: every
other constraint is created on a table that is new (therefore empty) or on a combination that is unique by
construction (`patients (organization_id, id)` where `id` is the primary key).

---

## §3 — The nine migrations, one by one

### D-1.a — `b7f3c1a90d24` `add_onboarding_and_staff_memberships` — VS-03

| Item | Content |
|---|---|
| Parent | `d1a4c7e92b38` — the revision the host is on |
| Schema effect | Creates `onboarding_requests` (idempotency record: key, payload hash, outcome, the ids provisioning produced, response JSON) and `staff_memberships` (person↔organisation, `managed`, `status`, `withdrawn_at`); FKs to `organizations`, `branches`, `staff_users`; unique `uq_onboarding_idempotency_key`; unique `uq_staff_membership_person_org (staff_user_id, organization_id)`; indexes `idx_onboarding_created`, `idx_staff_membership_org`, `idx_staff_membership_staff`; **partial unique index** `uq_staff_managed_membership ON staff_memberships (staff_user_id) WHERE managed IS TRUE AND withdrawn_at IS NULL` (`POB-21`, raw SQL with `IF NOT EXISTS`) |
| Data effect | **None** — both tables are new and empty; no existing row is read or written |
| Dependencies | The three referent tables exist (created well before `d1a4c7e92b38`) |
| Risks | **Low.** A unique constraint on a new, empty table cannot fail. The only lock is catalog-level (table creation) |
| Rollback limitation | `downgrade()` drops both tables and their indexes — it would destroy any onboarding request or membership the new code wrote after the deployment. Once the new images are live and the onboarding route is reachable, a downgrade is data loss, not a revert |
| Decision requested | **D-1.a** — approve applying `b7f3c1a90d24` to `amsdp`? |

### D-1.b — `c4e7a1b93f28` `add_staff_invitations_and_role_assignments` — VS-04

| Item | Content |
|---|---|
| Parent | `b7f3c1a90d24` (needs `D-1.a`) |
| Schema effect | Creates `staff_invitations` (token **hash** only, never the raw token; `expires_at`; `delivery_status`), `staff_role_assignments` (effective-dated, `scope_type`, `doctor_id`, `occupies_slot`, `superseded_by`, check `ck_staff_assignment_window`), `staff_role_assignment_history` (append-only transitions); FKs to `organizations`, `branches`, `staff_users`, `doctors`; uniques `uq_staff_invitation_token`, `uq_staff_invitation_org_username`; **partial unique index** `uq_staff_one_operational_role ON staff_role_assignments (staff_user_id, organization_id) WHERE occupies_slot IS TRUE`; five indexes |
| Data effect | **None** — three new tables; no existing row is read or written |
| Dependencies | `D-1.a`; referent tables exist |
| Risks | **Low.** Every constraint is on a new, empty table. No existing role column is touched |
| Rollback limitation | `downgrade()` drops the three tables — the invitation and role-assignment history the new code writes is lost. The existing `staff_users.role` value is untouched either way |
| Decision requested | **D-1.b** — approve applying `c4e7a1b93f28` to `amsdp`? |

### D-1.c — `d5b9e3f1a742` `add_operational_role_floor_scope` — VS-05

| Item | Content |
|---|---|
| Parent | `c4e7a1b93f28` (needs `D-1.b`) |
| Schema effect | **Three nullable columns and their foreign keys**: `staff_role_assignments.floor_id` → `facility_floors`, `staff_invitations.floor_id` → `facility_floors`, `staff_invitations.doctor_id` → `doctors` (`fk_staff_role_assignments_floor`, `fk_staff_invitations_floor`, `fk_staff_invitations_doctor`). No index is created |
| Data effect | **None** — nullable, no default, no backfill. Existing rows read as `NULL` |
| Dependencies | `D-1.b`; **`facility_floors` must exist** — created by `f7d2b4c6e8a1`, far below the host revision (checked in §2) |
| Risks | **Low.** Adding a nullable column is catalog-only in PostgreSQL 11+; adding the FK validates the (small, newly created) tables |
| Explicit non-effect | **The `M-12` role-value mapping is not in this migration**: no existing `assistant` row is re-mapped, renamed or removed (`Q-C` / `B-9` is still awaiting its own decision) |
| Rollback limitation | `downgrade()` drops the constraints and the columns — any floor/doctor scope recorded after the deployment is lost |
| Decision requested | **D-1.c** — approve applying `d5b9e3f1a742` to `amsdp`? |

### D-1.d — `a3f7c1d9e5b2` `add_appointment_hold_expires_at` — VS-07

| Item | Content |
|---|---|
| Parent | `d5b9e3f1a742` (needs `D-1.c`) |
| Schema effect | `appointments.hold_expires_at` (`timestamptz`, **nullable**) and index `idx_appt_hold_expiry` on `(status, hold_expires_at)` |
| Data effect | **None** — no backfill; `NULL` means "not a hold". The **first** of the nine to touch an existing table (`appointments`, 2,407 rows on the host, read 2026-12-17) |
| Dependencies | `D-1.c` |
| Risks | **Low.** `ADD COLUMN … NULL` is metadata-only. `CREATE INDEX` (not `CONCURRENTLY`) takes a brief `SHARE` lock on `appointments` — milliseconds over ~2.4k rows. It is not a constraint, so it cannot fail on existing data |
| Rollback limitation | `downgrade()` drops the index and the column — hold deadlines recorded after the deployment are lost. The pre-existing appointment rows and statuses are untouched either way |
| Decision requested | **D-1.d** — approve applying `a3f7c1d9e5b2` to `amsdp`? |

### D-1.e — `c6f2a9d4e7b1` `add_patient_accounts` — VS-08 (architecture §I.7.2–I.7.3, M-13)

| Item | Content |
|---|---|
| Parent | `a3f7c1d9e5b2` (needs `D-1.d`) |
| Schema effect | `organizations.patient_self_service_enabled` (**`BOOLEAN NOT NULL DEFAULT false`** — the only `NOT NULL` column among the nine); **unique index** `uq_patients_org_id` on `patients (organization_id, id)`; new table `patient_accounts` with composite FK `fk_patient_accounts_org_patient (organization_id, patient_id) → patients (organization_id, id)` `ON DELETE RESTRICT`, four CHECK constraints (`ck_patient_identifier_kind`, `ck_patient_link_facts_together`, `ck_patient_active_requires_link`, `ck_patient_status`), unique `uq_patient_accounts_identifier (organization_id, identifier_kind, identifier_normalised)`, partial unique `uq_patient_accounts_patient`, index `idx_patient_accounts_org`; a FK on `account_verification_challenges` **only if that table already exists** — at this point it does not, so that branch is a no-op and migration `f4b2d8e6a1c9` creates the FK itself |
| Data effect | **None.** The default fills every existing organisation row without an `UPDATE`; no patient row is read or rewritten |
| Dependencies | `D-1.d`; `patients` and `organizations` exist |
| Risks | **Low.** `ADD COLUMN … NOT NULL DEFAULT` is metadata-only in PostgreSQL 11+. `uq_patients_org_id` is unique by construction (`id` is the primary key) and cannot fail on existing data. Every CHECK is on the new, empty table |
| Rollback limitation | `downgrade()` drops the FK, the table, the index and the `organizations` column — patient accounts, and the one self-service flag on every organisation, are lost |
| Decision requested | **D-1.e** — approve applying `c6f2a9d4e7b1` to `amsdp`? |

### D-1.f — `e9b4c2f7a1d3` `add_active_queue_entry_uniqueness` — VS-10

| Item | Content |
|---|---|
| Parent | `c6f2a9d4e7b1` (needs `D-1.e`) |
| Schema effect | **One partial unique index**: `uq_queue_active_appointment ON queue_entries (organization_id, appointment_id) WHERE appointment_id IS NOT NULL AND status IN ('waiting','called','in_consultation','skipped')` |
| Data effect | **None** — no row is rewritten; terminal entries stay as history |
| Dependencies | `D-1.e` |
| Risks | **The only migration in the nine that can fail on existing data.** `CREATE UNIQUE INDEX` refuses to build if two *active* entries already exist for one appointment. `queue_entries` holds 49 rows on the host (read 2026-12-17); the read-only query in §2 answers whether any duplicate exists **before** the decision is acted on. If it returns a row, this migration stops and the duplicates become a data question for the Product Owner — not something a migration may silently resolve |
| Rollback limitation | `downgrade()` drops the index only — no data is lost, and the duplicate-active-entry window re-opens |
| Decision requested | **D-1.f** — approve applying `e9b4c2f7a1d3` to `amsdp`? (subject to the §2 duplicate query returning **zero** rows) |

### D-1.g — `d7c1e9f4a2b6` `add_platform_support_grants` — VS-11 (architecture §K.2)

| Item | Content |
|---|---|
| Parent | `e9b4c2f7a1d3` (needs `D-1.f`) |
| Schema effect | New table `platform_support_grants` (tenant-consented, time-boxed platform support entry: `module`, `purpose`, `status`, `requested_by`, `proposed_minutes`, consent/revocation/expiry columns), FK to `organizations`, checks `ck_support_grant_status`, `ck_support_grant_minutes` (`1…60`), indexes `idx_support_grant_org_status`, `idx_support_grant_expiry` |
| Data effect | **None** — new, empty table |
| Dependencies | `D-1.f` |
| Risks | **Low.** No existing row is read or rewritten |
| Rollback limitation | `downgrade()` drops the table — support-entry records written after the deployment are lost |
| Decision requested | **D-1.g** — approve applying `d7c1e9f4a2b6` to `amsdp`? |

### D-1.h — `f4b2d8e6a1c9` `add_account_verification_challenges` — VS-12 (architecture §I.3)

| Item | Content |
|---|---|
| Parent | `d7c1e9f4a2b6` (needs `D-1.g`) |
| Schema effect | New table `account_verification_challenges` (one challenge table for both planes; `owner_kind`, `staff_user_id`, `patient_account_id`, `purpose`, `channel`, masked destination, `destination_hash`, `code_hash`, `code_salt`, `attempts`, `max_attempts`, `sent_at`, `expires_at`, `consumed_at`, `superseded_at`), FKs to `staff_users`, **`patient_accounts`** (created by `D-1.e`) and `organizations`, checks `ck_challenge_one_owner`, `ck_challenge_attempts`; **expression partial unique index** `uq_challenge_live_owner ON (owner_kind, COALESCE(staff_user_id, patient_account_id), purpose) WHERE consumed_at IS NULL AND superseded_at IS NULL` (raw DDL, `IF NOT EXISTS`); index `idx_challenge_org` |
| Data effect | **None** — new, empty table |
| Dependencies | `D-1.g`; **`patient_accounts`** from `D-1.e`; `staff_users` |
| Risks | **Low.** The expression index is on a new, empty table; the code values are hashes and a salt, never a plaintext code |
| Rollback limitation | `downgrade()` drops the index and the table — challenge records written after the deployment are lost |
| Decision requested | **D-1.h** — approve applying `f4b2d8e6a1c9` to `amsdp`? |

### D-1.i — `a7c4f1e93b58` `add_payments_and_refunds` — VS-13 — **head**

| Item | Content |
|---|---|
| Parent | `f4b2d8e6a1c9` (needs `D-1.h`) |
| Schema effect | Three new tables: `payments` (integer minor units, `currency` fixed `'BDT'`, `method IN ('cash','online')`, idempotency per organisation, unique `receipt_number`), `payment_refunds` (`kind IN ('refund','reversal')`), `payment_reconciliation_refs` (unique `(provider, provider_reference)`); FKs to `organizations`, `branches`, `appointments`, `patients` and `payments`; checks `ck_payment_amount_positive`, `ck_payment_currency_bdt`, `ck_payment_method`, `ck_refund_amount_positive`, `ck_refund_kind`, `ck_reconciliation_settled_non_negative`; eight indexes. **No card column exists in any of them** |
| Data effect | **None** — new, empty tables |
| Dependencies | `D-1.h`; `appointments`, `patients`, `branches`, `organizations` |
| Risks | **Low.** No existing row is read or rewritten; no existing table is altered by this revision |
| Rollback limitation | `downgrade()` drops reconciliation refs, refunds and payments in FK order — the money trail written after the deployment is lost. An append-only money trail is the last thing a downgrade should ever touch |
| Decision requested | **D-1.i** — approve applying `a7c4f1e93b58` to `amsdp`? |

---

## §4 — Decision table (to be answered by the Product Owner, one line each)

| Decision | Revision | Applies to `amsdp`? | Answer (PO) | Date / name |
|---|---|---|---|---|
| **D-1.a** | `b7f3c1a90d24` onboarding + memberships | ☑ Yes ☐ No | **APPROVED** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.b** | `c4e7a1b93f28` invitations + role assignments | ☑ Yes ☐ No | **APPROVED** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.c** | `d5b9e3f1a742` operational role floor scope | ☑ Yes ☐ No | **APPROVED** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.d** | `a3f7c1d9e5b2` appointment hold `expires_at` | ☑ Yes ☐ No | **APPROVED** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.e** | `c6f2a9d4e7b1` patient accounts | ☑ Yes ☐ No | **APPROVED** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.f** | `e9b4c2f7a1d3` active queue entry uniqueness | ☐ Yes ☑ No | **HOLD — withheld, do not execute** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.g** | `d7c1e9f4a2b6` platform support grants | ☑ Yes ☐ No | **APPROVED — unreachable while `D-1.f` is held** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.h** | `f4b2d8e6a1c9` account verification challenges | ☑ Yes ☐ No | **APPROVED — unreachable while `D-1.f` is held** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |
| **D-1.i** | `a7c4f1e93b58` payments and refunds (head) | ☑ Yes ☐ No | **APPROVED — unreachable while `D-1.f` is held** | 2026-12-17 · `AMSDP-PO-VS16-DECISIONS-01` |

**What an answer means.** An approved line authorises exactly that one revision, applied once, by the procedure
in `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md` after the verified backup of
`docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md`. It authorises no seed, no
reset, no restore and no other revision. A declined line stops the chain at that point.

**What this document does not do.** It does not apply anything, does not touch `amsdp` or `amsdp_test`, and does
not recommend a blanket answer: the nine are presented so that each can be decided on its own merits.

---

## §5 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §3 (non-negotiables), §7 (evidence standard), §11/§12 (placement and
  registration), §13 (environment and database rules), §15.3 (a migration is excluded from the standing
  deployment authority and needs its own approval), §15.4 (safeguards); Task List §VS-16 P5/P12; the established
  migration procedure recorded in
  `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md` §2–§4.
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Read for this review:** the nine files in `backend/alembic/versions/`: `b7f3c1a90d24_add_onboarding_and_staff_memberships.py`,
  `c4e7a1b93f28_add_staff_invitations_and_role_assignments.py`, `d5b9e3f1a742_add_operational_role_floor_scope.py`,
  `a3f7c1d9e5b2_add_appointment_hold_expires_at.py`, `c6f2a9d4e7b1_add_patient_accounts.py`,
  `e9b4c2f7a1d3_add_active_queue_entry_uniqueness.py`, `d7c1e9f4a2b6_add_platform_support_grants.py`,
  `f4b2d8e6a1c9_add_account_verification_challenges.py`, `a7c4f1e93b58_add_payments_and_refunds.py`.
  **Read-only on the host:** `select version_num from alembic_version`, `docker ps` (project `amsdp`), and the
  business-record count baseline recorded in the deployment checklist §2.
- **Written to:** `docs/plan/` (`.clinerules` §11 — plans and decision registers), registered in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and in
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§160).

---

## §6 — Product Owner decisions recorded 2026-12-17 (`AMSDP-PO-VS16-DECISIONS-01`)

**Record:** `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`.

| Decision | Answer | Effect on this register |
|---|---|---|
| `D-1.a` … `D-1.e` | **APPROVED** individually | the five revisions `b7f3c1a90d24`, `c4e7a1b93f28`, `d5b9e3f1a742`, `a3f7c1d9e5b2`, `c6f2a9d4e7b1` are approved for `amsdp` — **not applied**; `D-2` is not scheduled |
| `D-1.f` | **HOLD** | `e9b4c2f7a1d3` must not be executed; the duplicate-active-queue-entry query in §2 remains its precondition for any future approval |
| `D-1.g` … `D-1.i` | **APPROVED**, unreachable | approved individually but blocked by the linear chain through the held `D-1.f` — must not be skipped to or applied out of order |
| `D-2` | **NOT SCHEDULED** | no deployment, fetch/fast-forward, migration, rebuild, restart or dependency-down drill; the §15.4 C backup gate and §15.4 F rollback demonstration become mandatory prerequisites of any later window |

**Conditions recorded with the approval (instruction item 1):** approval applies only to the exact revisions
listed; `D-1.f` must not be executed; before any execution the revision, parent, contents and ordering are
verified independently against §3 of this register; `D-1.f` blocks itself and every revision above it; no
migration file is modified and no history rewritten.

**Executable set if a window is later authorised:** `D-1.a` → `D-1.b` → `D-1.c` → `D-1.d` → `D-1.e`, stopping at
`c6f2a9d4e7b1`. The database revision afterwards would be `c6f2a9d4e7b1`, not the head `a7c4f1e93b58`.

**Reconciled in:** `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md` §11 (what may and may not run),
`docs/plan/AMSDP_VS-16_Release_Readiness_Preparation_V1.0.md` §10.

**Status preserved: nothing in this register has been applied.** `amsdp` remains on `d1a4c7e92b38`; the host was
not contacted for this record.

---

## §7 — `D-1.f` precondition pre-check, executed read-only 2026-12-17 — result: **zero duplicate rows**

**Authority:** Product Owner instruction, 2026-12-17 (item 1): perform the documented read-only duplicate active
queue-entry pre-check against the correct development/demo database, after independently verifying database
identity; do not execute the migration; report the exact query, result and evidence; wait for the decision.
**`D-1.f` remains HELD.** This section answers the §2 precondition; it approves and applies nothing.

### 7.1 Route and database identity (verified before the query)

One read-only SSH session to the Ubuntu host (`shomonrobie@192.168.68.108`; `.clinerules` §13.1) — no Git fetch,
no rebuild, no restart, no write. State as read:

| Check | Result |
|---|---|
| Host repository | branch `hackathon-mvp`, HEAD `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d`; working tree carries only the three documented host-only untracked paths (`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/`) — untouched |
| `docker compose ps` (project `amsdp`) | ten containers, all `Up … (healthy)`; `amsdp-db-1` = `postgres:16-alpine`, `0.0.0.0:5433->5432/tcp` (unchanged; PO-10 still open) |
| `current_database()` | **`amsdp`** — the development/demo database of record |
| `current_user` | `amsdp` |
| server | PostgreSQL 16.15; `pg_is_in_recovery() = f`; `port = 5432` (container socket; `inet_server_port()` is null over the unix socket) |
| databases on the instance | `amsdp`, `amsdp_test`, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test`, `postgres` — the read was against `amsdp`, **not** a test database |
| `select version_num from alembic_version` | **`d1a4c7e92b38`** — the base revision §1 expects; none of the nine migrations is applied |
| transaction mode | `set default_transaction_read_only = on` — `current_setting('transaction_read_only')` answered `on`; every statement is a `SELECT` |

**Exact command (host side; the SQL script was piped over stdin from the workstation):**

```bash
cd ~/amsdp && docker compose exec -T db psql -U amsdp -d amsdp -X -v ON_ERROR_STOP=1 -t -A -f -
```

The script opened with `\set ON_ERROR_STOP on` and `set default_transaction_read_only = on;`. `-X` ignores any
psqlrc; `-f -` reads the script from stdin — no file was written anywhere on the host.

### 7.2 The documented query (§2, verbatim) and its answer

```sql
select organization_id, appointment_id, count(*) from queue_entries
 where appointment_id is not null
   and status in ('waiting','called','in_consultation','skipped')
 group by 1, 2 having count(*) > 1;
```

**Result: zero rows.** The §2 precondition is met on the data as at the read: no appointment has more than one
active queue entry, so `CREATE UNIQUE INDEX uq_queue_active_appointment` would not fail on existing data.

### 7.3 Independent cross-checks and context (same session, read-only)

| Read | Result |
|---|---|
| duplicate groups (`count(*)` over the same grouping) | **0** |
| active rows with an appointment (`waiting`/`called`/`in_consultation`/`skipped`, `appointment_id IS NOT NULL`) | **28** rows / **28** distinct `(organization_id, appointment_id)` pairs — no duplicate |
| active rows **without** an appointment (outside the index predicate) | 4 |
| `queue_entries` total | **49** (the count §3 recorded) |
| by status | `waiting` 10 · `called` 11 · `in_consultation` 10 · `skipped` 1 · `completed` 16 · `cancelled` 1 |
| `uq_queue_active_appointment` in `pg_indexes`? | **no** (`0`); existing indexes `idx_queue_doctor_date`, `idx_queue_org`, `queue_entries_pkey` — `e9b4c2f7a1d3` is not applied |
| read timestamp (`now()`) | 2026-12-17 11:40:18 UTC |

### 7.4 Effect and next step

- `D-1.f` **stays HELD**; `e9b4c2f7a1d3` was **not** executed; no migration, seed, reset or business-data write of
  any kind occurred in this session.
- What the Product Owner now has is the answer §2 asked for: **zero rows**. The decision is still the Product
  Owner's; an approval of `D-1.f` would also unblock the already-approved `D-1.g`–`D-1.i` in chain order.
- The answer is data-dependent. It was read on the data at 2026-12-17 11:40 UTC; re-run the query immediately
  before any future execution of `e9b4c2f7a1d3` — the §2 precondition is not a one-time certificate.

### 7.5 Governance and skill compliance (`.clinerules` §6)

- **Applied:** `.clinerules` §3 (no secret printed; fail-closed rules untouched), §7 (evidence standard), §11/§12
  (placement and registration), §13.1–§13.4 (SSH route; read before operating), §13.5 (no destructive act),
  §15.3 (a migration needs its own approval — this section approves nothing), §15.4 B (host untouched beyond the
  read).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Written to:** `docs/plan/` (this register); registered in `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (Revision 208) and `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§165).

---

## §8 — Addendum: the `D-1.f` hold is lifted (Product Owner instruction `AMSDP-PO-DEPLOY-PREP-2026-12-17-01`)

**Recorded:** 2026-12-17, later the same day. **This addendum supersedes the disposition of §6 only.** The text of
§6 and §7 stands unchanged as the record of what was decided on 2026-12-17 before this instruction — nothing above
was rewritten, deleted or consolidated away (`.clinerules` §11).

| Item | Before ( §6, §7) | After this instruction |
|---|---|---|
| `D-1.f` (`e9b4c2f7a1d3`) | **HOLD** | **HOLD LIFTED** by the Product Owner |
| Executable set | `D-1.a` … `D-1.e`, stop at `c6f2a9d4e7b1` | **`D-1.a` … `D-1.i`**, the full chain in order |
| Target revision | `c6f2a9d4e7b1` | **`a7c4f1e93b58`** (head) |
| `alembic upgrade head` | prohibited (would cross the held revision) | permitted **in the authorised window only**, and still executed **one revision at a time** |
| `D-1.f` precondition | the §2 duplicate-active-queue query | unchanged and **not waived** — re-run immediately before `e9b4c2f7a1d3`; non-zero ⇒ stop |
| `D-2` deployment window | NOT SCHEDULED | **unchanged — still NOT SCHEDULED.** This instruction is deployment preparation only |

**What the lift does and does not mean.**

- It makes the migration chain **executable**; it does **not** schedule a deployment window, authorise a host
  mutation now, or relax any safeguard. The window, the backup gate (§15.4 C) and the operator checks remain the
  Product Owner's separate acts.
- The chain was **re-verified** from the candidate tree during the preparation that accompanies this addendum:
  every `down_revision` equals its parent's revision id, exactly one head exists (`a7c4f1e93b58`), and all nine
  revisions define `downgrade()`. The duplicate-active-queue query was **re-measured read-only = 0 rows**
  (`AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0.md` §B.3).
- **Status preserved: nothing has been applied.** `amsdp` remains at `d1a4c7e92b38`; no migration ran; the host was
  not mutated.

**Recorded in:** `docs/deployment/AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0.md` §B (chain, lift and
pre-apply checks), `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md` §12 (addendum), and the deployment
readiness report's §I.2 conditions C1–C6.

