# AMSDP — O-MP33-6: the shared test helper never purged `staff_doctor_assignments`

**Work package:** O-MP33-6 (register §51.9, "new and open"; closed here)
**Date:** 1 December 2026
**Branch:** `hackathon-mvp`, from `4a1657706c2fc04ae3a5ebb2c6b9d6b09d67664f`
**Placement:** `docs/implementation/` — recorded per `.clinerules` §11; no migration, no manifest entry

---

## 1. Status, stated before anything else

| Item | Grade | Basis |
|---|---|---|
| The helper now purges `staff_doctor_assignments` | **IMPLEMENTED** | `backend/tests/amsdp_test_support.py`, one delete plus its comment |
| A source-level contract guards it | **TESTED** | `backend/tests/test_purge_org_contract.py` — **10 passed** on this workstation, plus a three-mutation negative control (§4.2) |
| The row is really gone from PostgreSQL afterwards | **IMPLEMENTED, UNVERIFIED here** | `backend/tests/test_purge_org_assignments.py` needs a database; unexecuted on the Windows workstation (`.clinerules` §13.5) and runs on CI (§4.3) |
| O-MP33-6 | **CLOSED for the source contract; behavioural half awaiting its CI run** | §4.3 |
| MP-33 | **unchanged — not complete, not ACCEPTED** | O-MP33-4 is a separate, still-open item |

Nothing in this package is VERIFIED or ACCEPTED. Verified requires a second, independent artefact (§7); the independent artefact here is a GitHub backend job, and it has not run on this tree yet.

---

## 2. The defect, as measured — not as remembered

The register described the gap in one sentence: *"`purge_org` deletes `DoctorBranch` and capability grants but never `staff_doctor_assignments`"*. A sentence is not a measurement, so the class was enumerated first, from the models themselves: every class in `backend/common/models.py` carrying an `organization_id` column, checked against the model names `purge_org` actually deletes. Twelve were not purged:

```
purge_org deletes: 13 model(s)
  NOT PURGED  audit_events                  AuditEvent
  NOT PURGED  branches                      Branch
  NOT PURGED  doctors                       Doctor
  NOT PURGED  facility_departments          FacilityDepartment
  NOT PURGED  facility_floors               FacilityFloor
  NOT PURGED  facility_rooms                FacilityRoom
  NOT PURGED  queue_announcement_deliveries QueueAnnouncementDelivery
  NOT PURGED  queue_displays                QueueDisplay
  NOT PURGED  slot_allocations              SlotAllocation
  NOT PURGED  specialties                   Specialty
  NOT PURGED  staff_doctor_assignments      StaffDoctorAssignment
  NOT PURGED  staff_users                   StaffUser
```

The twelve are not one defect; they are four different answers, and only one of them was wrong:

| Group | Tables | Verdict |
|---|---|---|
| **Reference rows, kept by design** | `branches`, `doctors`, `staff_users`, `facility_floors`, `facility_departments`, `facility_rooms`, `specialties`, `audit_events` | **Correct.** The helper's docstring promises reference rows are never deleted, because the append-only audit trail references them; `audit_events` is stronger still (`.clinerules` §3) |
| **Deleted by the database, not by the helper** | `slot_allocations` | **Correct.** `appointment_id` carries `ondelete="CASCADE"` (`models.py:778–780`), and `purge_org` deletes the appointments |
| **Authority row, missed** | `staff_doctor_assignments` | **The defect — O-MP33-6** |
| **Business rows a fixture purges itself** | `queue_displays`, `queue_announcement_deliveries` | **Not this package.** `test_display_admin.py` and `test_multidisplay.py` delete their own displays; the delivery table is deliberately never deleted and is raised as O-MP33-7 (§6) |

### 2.1 Why an authority row is worse than a leftover

Since **PO-RBAC-01**, `staff_doctor_assignments` is the authoritative statement of which doctors a staff member may see, and `common.auth.get_current_user` never falls back to the legacy `doctor.doctor_id` column. Two consequences follow, and they point in opposite directions:

* a test that writes only the legacy column has an **empty** effective scope, so an authorization test can pass or 404 for the wrong reason — exactly what run 67's third id was, diagnosed in register §51.9(a);
* a test that **inherits** a previous test's assignment has a scope it never asked for — and, once `purge_org` is the only cleanup a module runs, nothing removed that row.

The suite already depended on the second half being false. `backend/tests/test_queue_priority.py` had to hand-write its own `_purge()` that deletes assignments, precisely because the shared helper did not — a workaround that changes nothing for the other database-backed modules that call `purge_org` and never touch an assignment.

---

## 3. The change

Three files, two of them new. No product code, no schema, no migration, no seed, no configuration.

| File | Change |
|---|---|
| `backend/tests/amsdp_test_support.py` | Imports `StaffDoctorAssignment`; `purge_org` deletes the organization's assignment rows, filtered on `organization_id`, immediately after the capability grants it deletes; the module docstring's purge bullet now names both authority tables and cites O-MP33-6 |
| `backend/tests/test_purge_org_contract.py` *(new)* | Ten source-level guards over `purge_org`'s syntax tree — the property that must survive future edits |
| `backend/tests/test_purge_org_assignments.py` *(new)* | Three PostgreSQL tests — the property that the delete executes, is foreign-key safe, and stays inside one tenant |

### 3.1 Why the guard reads the source and not a list

A test that asserts "this tuple contains `StaffDoctorAssignment`" guards a tuple. The contract asserted here is about the helper every module actually calls, so it is read from that helper's own syntax tree:

* both authority models are queried by `purge_org` (the assignment half pinned to O-MP33-6);
* no reference row named in the docstring — organization, branch, doctor, staff user — and never `AuditEvent`;
* the assignment delete is filtered on `StaffDoctorAssignment.organization_id`, so it cannot cross a tenant;
* **no** `delete()` anywhere in the helper is unfiltered.

This mirrors the AST guard already used for the clock work (`backend/tests/test_facility_clock.py`), the repository's established way of pinning a property a future edit could quietly remove.

The guard carries its own negative control (`test_the_guard_reads_the_helper_it_claims_to_guard`): a guard over a file that was renamed or moved would be vacuously green, so the subject is asserted to be the file it claims to be.

### 3.2 What the PostgreSQL module adds

A source-level guard cannot show that the delete executes, that PostgreSQL accepts it under the assignment's two foreign keys, or that another tenant is untouched. `test_purge_org_assignments.py` does, on three throwaway organizations built with `support.uniq()`:

1. an assignment and a capability grant are removed by `purge_org` (and the grant's own purge did not regress while the new one was added);
2. an assignment in a **different** organization survives a purge of the first — the property that makes the helper safe to call at all;
3. the doctor, staff user and organization survive their own purge, because the audit trail references them.

Every row the module creates is removed in foreign-key order afterwards, so a shared development database is left as it was found.



---

## 4. Tests and verification actually performed

### 4.1 On this workstation — executed

| Command | Result |
|---|---|
| `python -m py_compile` on all three files | exit 0 |
| `python -m pytest tests/test_purge_org_contract.py -q` | **10 passed in 0.24s** |
| `python -m pytest tests/test_facility_clock.py tests/test_purge_org_contract.py -q` | **24 passed in 0.68s** — the pre-existing clock guard is unaffected |

The mutation harness lives outside the repository (`%TEMP%\mutate_purge.py`); it is not committed, and this report is the record of what it printed.

### 4.2 Negative control — three mutations, all caught, file restored byte-identically

Each mutation was applied to `amsdp_test_support.py`, the guard ran, and the file was restored from the bytes read before the run:

| Mutation | Guard result |
|---|---|
| assignment delete **removed** | **2 failed, 8 passed** — caught |
| assignment delete made **unfiltered** | **2 failed, 8 passed** — caught by both the scoping test and the unfiltered-delete test |
| a reference row deleted (`StaffUser`) | **2 failed, 8 passed** — caught |

`restored byte-identically: True 40b82e506411005b543e9f4b7684f1b83bacb85a295774751f32fa6903acaf7a` — the SHA-256 before and after the three mutations is identical, so no mutation survived into the tree.

**What this proves and what it does not.** It proves the ten guards are not vacuous: each of the three ways the contract could be broken fails a named test. It does not prove the PostgreSQL delete works — that is §4.3's job.

### 4.3 On CI — not yet run, and it is the only place the behavioural half can run

---

## 5. What this package does not claim

* It does not close **MP-33**. MP-33 needs a green backend job **and** O-MP33-4's divergent-window run; neither is produced by this package.
* It does not close **O-MP33-4**. That item is a suite run begun between 18:00 and 24:00 UTC, and nothing here changes the clock.
* It does not repair or reopen **any product behaviour**. No endpoint, model, capability, migration or seed file is touched.
* It does not change how any other database-backed module passes. The assignment purge only removes rows no test asserts the continued existence of; if it did otherwise, the next CI run would show it and the change would be reverted rather than argued for.
* It does not turn a green suite into a VERIFIED claim (§7).

---

## 6. Open items this package opens or touches

| Id | Item | Why it is open |
|---|---|---|
| **O-MP33-6** | Closed for the source contract; behavioural half awaiting CI | §4.3 |
| **O-MP33-7** *(new)* | `queue_announcement_deliveries` is never deleted — by design — but `queue_entry_id` is a plain foreign key with no cascade (`models.py:1033`), so a module that both announces and purges with `purge_org` would meet a foreign-key violation. No module does both today (CI is green), so this is latent, not active | Deleting those rows would be the wrong fix: the table is the persisted answer to "was this call announced" and its retention follows the audit trail's. A fix is either a cascade or a documented per-module cleanup — **a product/design decision for the Product Owner, not an agent edit** |

---

## 7. Governance and skill compliance

**Documents read for this work** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation index, current to its fourth addendum); `docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (§5, §6, Appendices D and H); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§2, §7, §12, §31, §32, §51.9–§51.10); `docs/plan/AMSDP_Feature_Key_Register_V1.0.md`.

**Skill slots:** `.clinerules` §5 — **no skill package is installed** in this workspace, so none was used and none is claimed. The routing table's "Backend API / service endpoints" and "Audit / data integrity" rows apply; with no skill installed, the governing documents are the Business Rules Parts II–X, `saas-observability.md` as adapted (denial recording, redaction) and the register. Stated rather than implied.

**Non-negotiables honoured** (§3): no secret, token or credential is printed, written or committed; the audit trail is not touched by the new delete and the guard asserts it never will be; `organization_id` remains the only tenant key; every delete the helper performs is filtered; no schema change, therefore no migration question; nothing unverified is described as verified.

**Execution boundaries** (§9, §13.5): no database was contacted, created, migrated, seeded or purged on any host; no container, service or deployment was touched; no destructive git command was used. The only mutations performed were on a test file, inside a script that restored it byte-identically (§4.2).

**Evidence standard** (§7): IMPLEMENTED and TESTED are used as defined; VERIFIED is **not** claimed anywhere for this package.

---

## 8. Document control

| Field | Value |
|---|---|
| Authority | `.clinerules` §11 (placement), §6 (compliance reporting), §14 (publication) |
| Placement rule applied | `docs/implementation/` — an implementation work package's evidence record |
| Migration | None. No file moved, renamed, deleted or overwritten; no manifest entry arises |
| Docs Index | Fifth addendum records this file; the `.md` count under `docs/` moves 220 → 221 |
| Append-only | No earlier report, register section or index revision was edited by this work |

*End of report.*


The three tests in `test_purge_org_assignments.py` need PostgreSQL. `.clinerules` §13.5 forbids pointing a database-backed suite at `amsdp` or `amsdp_demo`, and no approved disposable test database exists on the Windows workstation, so they are **unexecuted here and reported as unexecuted**. The GitHub backend job provisions its own PostgreSQL service, so it is the verification channel — and the publication of this package is deliberately sequenced so that the CI run carrying this tree also supplies that evidence.

**Until that job reports, the behavioural half is IMPLEMENTED-and-unverified.**
