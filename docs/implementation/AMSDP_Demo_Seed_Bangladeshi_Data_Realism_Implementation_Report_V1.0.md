# AMSDP — Demo Seed Bangladeshi Data Realism: Implementation Report

**Version:** 1.0
**Date:** 2026-12-02
**Work package:** the mandatory demo-data requirement — *"the seeded AMSDP demonstration must look and behave like a plausible Bangladeshi healthcare organisation, with realistic but entirely synthetic people and contact details."*
**Code:** `backend/seed/seed_demo.py`, `backend/tests/test_demo_seed_data.py` (new), `backend/tests/test_seed_demo.py`
**Owner-visible effect:** the demo's staff are named people, the patient population includes children and the country's other communities, one chamber runs a 7–11 PM evening session, and one queue entry carries a facility priority flag with its reason and trail.

---

## 1. The requirement, restated so it can be checked

The Product Owner made this a mandatory requirement, not an enhancement. Six things were asked for: (1)
realistic Bangladeshi identities across gender, age and community; (2) Bangladesh-formatted, unique, synthetic
mobile numbers that are never dialled; (3) Bangladesh healthcare context (facility and branch names, districts,
specialities, schedules, Asia/Dhaka, BDT); (4) a coherent, relationally valid scenario — no orphan or
contradictory rows; (5) coverage of the demo's real workflows, including edge cases; (6) a deterministic,
repeatable seed that preserves the safety protections and never silently overwrites or deletes.

Every one of those is either **met and tested**, or **named as something the current schema cannot express**
(§6). Nothing in this report is claimed beyond what §8 shows was executed.

## 2. Inspected before changing anything

`seed_demo.py` (1,306 lines after the change), `common/models.py` (`Organization`, `Branch`, `Patient`,
`StaffUser`, `Doctor`, `QueueEntry`), `common/permissions.py` (`ROLE_HIERARCHY`), `common/phone.py` (the
canonical mobile rule), `common/config.py` (`PRIORITY_POLICIES`), `queuing/priority.py` (the exact
`priority_history` shape), `seed/scenario_spec.py` (the 90-day synthetic dataset, which already met this
requirement and is *not* re-seeded here), `docs/demo/AMSDP_Demo_Credentials_V1.0.md` (owner-controlled —
read only, and its usernames are preserved exactly), and every test that imports the seed module.

Two conflicts were found and resolved conservatively rather than by rewriting history:

| Conflict | Resolution |
|---|---|
| `docs/demo/AMSDP_Demo_Credentials_V1.0.md` is owner-controlled and names the organisation `Uposhak Hospital` (code `UPH-001`) | the organisation **keeps** its name, code and id. Renaming it would have made an owner-controlled document wrong, and a facility name is not part of the realism gap |
| the branch at a Banani address was called *"Gulshan Clinic"* | renamed **`Dhanmondi Branch`** and its address corrected to Dhanmondi, matching its own name — a name/address disagreement is exactly the incoherence the requirement rules out. `BR-UPH-002` and the id are unchanged, so nothing that references it moves |

## 3. What changed

| Area | Before | After |
|---|---|---|
| Staff | `display_name` was the *role label*: "Super Admin", "Org Admin", "Branch Admin", "Receptionist", "Doctor User", "Assistant" | six named people: **Md. Shafiqur Rahman** (super admin), **Nusrat Jahan Chowdhury** (org admin), **Md. Tanvir Hasan** (branch admin), **Sabina Akter** (receptionist), **Dr. Kamal Hossain** (doctor — the name of the doctor the account is assigned to), **Rakibul Islam** (assistant). Usernames, roles and locales unchanged |
| Staff contact | `staff_users.mobile` never seeded | each account carries a synthetic mobile in the same block as the doctors' (`0171100010x`) |
| Patients | 30, all Bengali-Muslim names, **one** child, two rows with neither a DOB nor an age | **40** — 20 male / 20 female, **6 children** (ages 2, 6, 7, 7, 9, 13), 7 patients aged 60+, and households from the country's main communities: Hindu (**Das**, **Roy**, **Saha**), Buddhist (**Barua**) and Christian (**Gomes**). The two incomplete rows now carry a reported age |
| Doctors | 10, all Muslim names | **Dr. Subrata Kumar Das** replaces one name, so the consultant list is not drawn from a single community; the rest, their BMDC numbers, fees (BDT) and chambers are unchanged |
| Branch | "Gulshan Clinic" at a Banani address; generic phone numbers | `Dhanmondi Branch` at a Dhanmondi address; Dhaka-form landlines `+880-2-5566780x`; organisation address in Bangladeshi house/road form |
| Schedule | no 19:00–23:00 chamber | one general-medicine evening chamber runs **19:00–23:00** (`demo-dr-006`), the window the programme names |
| Queue | 8 entries, no priority case | same 8, and the wheelchair-assisted walk-in carries `priority_level=1`, a facility reason, and a **`priority_history`** entry in the shape `queuing/priority.py` writes |
| Existing databases | a re-seed skipped every existing row, so improved constants never reached a seeded demo | new **opt-in** `--refresh-identity` (§7) |

## 4. The data, measured (not estimated)

Read from the module itself, 2026-12-02:

| Measure | Value |
|---|---|
| Patients | **40** — male **20**, female **20**; children (<18) **6**; aged 60+ **7**; youngest **2**, oldest **74** |
| Doctors | 10, across 8 specialities, 2 branches, 10 chambers |
| Staff | 6 — one per canonical role (`super_admin`, `org_admin`, `branch_admin`, `receptionist`, `doctor`, `assistant`) |
| Facility | 1 organisation, 2 branches, 4 floors, 8 departments, 10 rooms, 8 specialities (bilingual), 2 queue displays |
| Appointment plan | **38** appointments over **−3 … +3** days: `COMPLETED` 12, `BOOKED` 7, `CONFIRMED` 6, `CANCELLED` 4, `NO_SHOW` 3, `AWAITING_CONFIRMATION` 3, `CHECKED_IN` 1, `IN_QUEUE` 1, `IN_CONSULTATION` 1 |
| Queue | 8 entries over 3 chambers: `waiting` 4, `in_consultation` 2, `completed` 2; one priority row, one walk-in that never booked |
| Communities | Hindu surnames 3 distinct families, Buddhist (Barua) 1, Christian (Gomes) 1, the rest Bengali Muslim |
| Addresses | Dhaka (11 areas), Chattogram, Sylhet, Khulna, Rajshahi, Barishal, Rangpur, Mymensingh, Comilla, Jessore, Bogura, Kushtia, Natore, Naogaon, Narsingdi, Brahmanbaria, Savar |

**On the "20–30 % cancelled" programme target.** That target belongs to the 90-day synthetic scenario, not to
this week-long demo board, and it is already met there: `seed/scenario_spec.py` realises **25.00 %**, asserted by
`test_synthetic_scenario_plan.py` and recorded in `AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md`
§2. The demo week deliberately shows a *mix* instead — 4 cancellations (10.5 %) and 3 no-shows (7.9 %) among 38
appointments — because a chamber in which a quarter of the board is cancelled reads as a broken clinic on the
screen a reviewer is looking at.

## 5. Contact details: the synthetic-data contract

* Every mobile number matches the national canonical form `01[3-9]\d{8}` (`common/phone.py`), so the validators,
  the token slip and the UI see realistic input.
* Patient numbers sit inside **one** sequential block (`01811220001`–`01811220040`) so a reviewer can recognise
  the entire set as demo data at a glance; doctors use `01711111111`–`01711111120`, staff `01711000101`–`01711000106`.
  The three blocks are disjoint — asserted.
* They are **synthetic values, not anybody's contact detail**, and they are **not claimed to be unallocated**;
  that was not established and this report does not claim it. Nothing in the repository sends an SMS or places
  a call, and no number was scraped or copied from any source.
* Fees are in **BDT**; the schema has no currency column, so the unit is stated once in the module docstring
  rather than duplicated per row.

## 6. What the schema cannot express — named, not omitted

The owner's instruction was to report fields the current schema cannot support instead of silently dropping
them. Four are named here and pinned by a test
(`test_the_requirements_the_schema_cannot_express_are_named`):

| Requirement | Why it cannot be expressed | What was done instead |
|---|---|---|
| **Nurses** | `ROLE_HIERARCHY` has six roles; none is `nurse`. Adding a role is an RBAC product decision (and a permission-matrix change), not seed data | a nurse is seeded as `assistant` — the canonical role that checks patients in and reads symptoms — and this report says so plainly |
| **Bangla facility names** | `organizations`, `branches` and `doctors` each carry a single `name` column. The bilingual content that *does* exist is the speciality catalogue, the ~60-symptom catalogue and the queue-display footers, all of which are seeded in both scripts | no Bangla facility name was fabricated into the English column, which would have produced half-Bangla strings in the English UI |
| **Doctor designation** ("Consultant, Cardiology") | no such column; the product records `qualification` + `speciality` | those two carry the information the product actually models |
| **Currency** | `consultation_fee` is a bare `Float` | BDT stated in the docstring; no column invented |

## 7. Repeatability, idempotency and the opt-in refresh

* `plan_appointments()` is generated from a **fixed** `random.Random(20261116)`, so the same facility day always
  produces the same board — asserted by `test_the_plan_is_deterministic_for_a_given_day`.
* Every writer is `ensure`-shaped: it looks the row up by a natural key and skips it. The keys are unique inside
  the seed's own tables — asserted.
* **`--refresh-identity`** (new, opt-in) is the one path that *changes* an existing row, because otherwise an
  already-seeded database would keep the old role labels and the child-less patient list for ever. It is
  deliberately not automatic:
  * it runs only when the operator passes the flag, and it is guarded by the same three-key `require("seed")`;
  * it touches only rows the seed identifies by **its own** keys (the six demo usernames in `demo-org-001`, the
    ten `demo-dr-*` ids, the seed's own patient mobiles) and only descriptive fields;
  * it writes no status, position, appointment, credential or **audit** row, inserts nothing and deletes nothing;
  * it prints every field group it changes and reports `0` when the database already matches (idempotent).
* The queue entry case is narrower still: an existing queue row is refreshed **only** if `added_by ==
  "demo-seed"`, and then only its date and its declared priority flag — a status or position a staff member
  changed during a demonstration is never overwritten.
* **No audit event is fabricated.** `audit_events` records actions people took; a seeded "action" would be a
  false record in an append-only trail (`‎.clinerules` §3). The priority row therefore carries its own
  `priority_history` (the operational trail) and no audit row, and §3 of the report says so.



## 8. Evidence — what was executed, with the counts it produced

| Check | Command | Result |
|---|---|---|
| The data contract, **no database** | `python -m pytest tests/test_demo_seed_data.py -q` | **29 passed** in 0.65 s |
| The seed, its guard and the refresh, on the dedicated test database | `AMSDP_TEST_MODE=seed python -m pytest tests/test_seed_demo.py tests/test_demo_seed_data.py -q` | **37 passed** in 12.97 s (8 + 29), target `amsdp_test`, Alembic revision `c9a2f4b8d1e7` |
| The modules that import the seed | `python -m pytest tests/test_role_coverage.py tests/test_token_numbering.py tests/test_wave2_scheduling_window.py tests/test_symptom_catalogue.py tests/test_synthetic_scenario_plan.py tests/test_collection_purity.py -q` | **149 passed** in 20.58 s |
| Read-back from the database (independent of the seed's own claims) | a direct `SessionFactory()` query after the run | `organizations` address `House 12, Road 113, Gulshan 2, Dhaka 1212`; branches `Main Branch` / `Dhanmondi Branch` with the two Dhaka landlines; `patients` in `demo-org-001` = **40**; all six staff rows carry the new names and mobiles; `T-DR004-002` → `priority_level=1`, reason `Wheelchair user, escorted by family (facility priority)`, `priority_set_by=demo-seed`, `priority_history` length **1**; doctors = **10** |
| Guard, unchanged behaviour | `python -m pytest tests/test_test_safety_guard.py tests/test_purge_org_safety.py -q` | **57 passed** — a seed changes the data, not the safety contract |

**What "VERIFIED" means here** (`.clinerules` §7): the read-back is a second, independent artefact — it reads
rows the seed wrote, from a database connection the seed had already closed, and it disagrees with nothing in
§4. The refused destinations are unchanged and were not touched: neither `amsdp` nor `amsdp_demo` was contacted,
no reset was run, no migration was applied, and no service was restarted.

## 9. Governance and skill compliance (`.clinerules` §6)

| Requirement | How it was met |
|---|---|
| §2 routing (frontend? backend? data?) | Backend/data domain → `saas-multitenant-data.md` (adapted), Business Rules, the seed implementation reports, and this task's own constraint: *synthetic data only* |
| §3 non-negotiables | no real patient data anywhere; no secret quoted; tenant key stayed `organization_id` and every seeded row carries `demo-org-001`; **no audit row fabricated**; no schema change, so no migration |
| §13.5 database safety | the only database contacted was the dedicated test database `amsdp_test`, behind the `.clinerules` §14 three-key guard; `amsdp` and `amsdp_demo` were not touched |
| §7 evidence | IMPLEMENTED (code + tests), TESTED (149 + 37 + 29 + 57 passes), VERIFIED (database read-back §8) — **ACCEPTED: nothing.** Only the Product Owner accepts |
| §12 documentation | read the Docs Index, the demo credentials (read-only), the Wave-1 synthetic report and this package's own predecessors before writing |

**Skills used: none.** No AMSDP skill package is installed (`.clinerules` §5), so the governance documents above
are the instruction set — stated here rather than implying a skill was invoked.

## 10. What is not done, and what would unlock it

1. **No demo re-seed against `amsdp` or `amsdp_demo`.** Seeding the demo database is an owner-approved
   operation under §13/§14; the work here is proven against `amsdp_test` and by read-back.
2. **The existing demo database still needs the operator step** — `--refresh-identity` (or the A-6 reset window
   when it is approved) — for the new names, branches and children to appear there. On a freshly created
   database the plain seed is enough.
3. **No browser observation** of the improved data on a screen. The data is in the database and read back; how
   it renders is the browser-verification work package's claim, not this report's.
4. **Nurse role, Bangla facility names, designation and currency remain schema gaps** (§6), not seed tasks.
5. **Nothing is ACCEPTED.** Acceptance is the Product Owner's.

## 11. Publication

Recorded in the Work Package Execution Register and the Docs Index with the commit this report ships in (a
commit cannot carry its own SHA — register §61.3's rule). No document was moved, renamed or deleted, so no
migration-manifest entry is due.

<!-- Written 2026-12-02. No database was reset, seeded, migrated or dropped outside the dedicated test database; `amsdp` and `amsdp_demo` were not contacted; no secret quoted; no audit row fabricated. Evidence in §8 cites runs performed in this window. -->


