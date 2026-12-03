# AMSDP — Product Owner Decisions, 2 December 2026 (DR-SCOPE-01) V1.0

**Status:** RECORDED — decisions taken by the Product Owner; implementation evidence is reported separately
**Written:** 2 December 2026 · **Repository:** `E:\amsdp` · **Branch:** `hackathon-mvp`
**Answers:** **P-DRS-1**, **P-DRS-2** and **P-DRS-3** in
`docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md` §7 — the three questions the
DR-SCOPE-01 work package raised and deliberately did not answer for itself.

This file records decisions the Product Owner has taken. It does not re-price work, does not accept any
deliverable, and does not close any other open item.

---

## 1. Decisions recorded

| Reference | Decision | Scope of the decision |
|---|---|---|
| **P-DRS-1** | **APPROVED — appointment-linked patient scope, unchanged** | A doctor may see only the patients who have appointments assigned to **their own** doctor identity. No organization-wide patient-directory access for a doctor, and **no `patient.create`**, no broadening of any doctor permission, "as part of this decision" |
| **P-DRS-2** | **APPROVED — Management Reports retained, own figures only** | The page stays available to a doctor. All five BR §43 reports use the authenticated doctor's scope, and the same restriction applies to the CSV export and to a direct API request. No branch-wide or organization-wide figures for a doctor |
| **P-DRS-3** | **APPROVED — administrator-configurable, default `own_profile_only`** | An authorized administrator selects between `own_profile_only` (**DEFAULT**, including for existing organizations) and `branch_directory_read_only`. The backend enforces the setting on the directory list, detail and search; the branch mode never reaches another branch or another organization; the access is read-only; sensitive fields are not exposed |

All three are recorded as issued. The agent did not choose any of them.

---

## 2. What each decision settles

### 2.1 P-DRS-1 — doctor patient access

- **Settled:** the reading the code already implemented. A doctor's patient reads stay derived from the
  appointments assigned to them (`patient._scope_patients`, BR §7.4 + §8.5).
- **Required to hold:** that confinement applies to patient lists, search, detail, history, appointment
  details and exports. There is **no separate patient-history or patient-export endpoint** in this
  product — history is read through the appointment routes and the only export is the BR §43 operational
  report — so the requirement is met by the scoped routes that do exist, not by a new one.
- **Not authorised:** `patient.create` for the doctor role, an organization-wide patient directory for a
  doctor, or any change to `common/permissions.py`. The doctor-alone registration scenario stays blocked,
  as it was before DR-SCOPE-01.

### 2.2 P-DRS-2 — Management Reports

- **Settled:** reports stay, own-scoped. BR §43 in this product is **one** report with five dimensions
  (appointments by day / doctor / branch, status counts, walk-ins, queue activity, utilisation), so
  "all five use the caller's scope" is a property of a single builder (`reports._build_report`) rather
  than five independent routes.
- **Required to hold:** the JSON route and `GET /operational.csv` share that builder, so an export cannot
  disagree with the screen; and a `doctor_id` outside the caller's scope stays a non-disclosing `404`.
- **Not authorised:** removing the page; inventing a `report.export` capability; branch-wide figures for
  a doctor.

### 2.3 P-DRS-3 — doctor directory visibility

- **Settled:** two modes, an administrator-owned setting, and the default that has to hold for every
  organization that never sets it.
- **Storage chosen by the agent under the decision's own instruction** ("prefer the existing settings
  mechanism; do not introduce a new settings subsystem"): the existing `organizations.config` JSON, the
  same block mechanism `notification_config` and `queue_config` already use. **No new table and no
  migration were needed** — the "prepare a migration, do not apply it" branch of the instruction was not
  reached.
- **Not authorised:** a third mode; a doctor or assistant changing the setting; widening the assistant's
  assigned-doctor scope; changing any other role's directory; exposing a colleague's personal mobile
  number.

---

## 3. Implementation status at the time of recording

| Reference | Status | Where |
|---|---|---|
| P-DRS-1 | **Satisfied by the existing implementation** — no code change required by this decision | `backend/patient/main.py` (`_scope_patients`), proven in `backend/tests/test_doctor_scope_isolation.py` §2 |
| P-DRS-2 | **Satisfied by the existing implementation** — no code change required by this decision | `backend/appointment/reports.py` (`doctor_scope`, `_narrow_doctor`, `_utilisation`), proven in `backend/tests/test_doctor_scope_isolation.py` §6 and re-proven per mode in `backend/tests/test_doctor_directory_scope.py` |
| P-DRS-3 | **IMPLEMENTED and TESTED** — new setting, new endpoint, enforcement on list/detail/search, new screen | `backend/common/doctor_directory.py`, `backend/organization/doctor_directory_config.py`, `backend/doctor/directory.py`, `backend/doctor/main.py`, `backend/doctor/profile.py`, `frontend/lib/doctors/directory-visibility.js`, `frontend/pages/doctor-directory-settings.js` |

**What was built for P-DRS-3, precisely.**

1. The policy lives in `organizations.config["doctor_directory"]` and defaults to `own_profile_only` for
   an organization with no key, an unknown value or a corrupt block.
2. `GET /api/v1/orgs/{org_id}/doctor-directory-config` — any member of the organization (the doctors
   screen has to know the mode). `PUT` — `org.manage`. A foreign organization is a **non-disclosing 404**,
   an unknown mode is **422** and is not stored, and a save that changes nothing writes **no** audit row.
3. `doctor/directory.py` resolves the caller's scope to the same three states DR-SCOPE-01 established
   (`None` unconfined, `[]` fail closed, `[ids]` confined). An assistant's scope is unchanged in both
   modes; a doctor's own record is always included; the branch mode adds **only** doctors with an active
   assignment to the caller's **token** branch of the caller's **own** organization. An unassigned doctor
   still reads nothing.
4. `scoped_doctor` — the helper behind the doctor detail, photograph, speciality and branch reads —
   applies the same scope, so the per-doctor sub-resources did not stay open behind the directory.
5. A colleague's personal mobile number is blanked and flagged (`mobile_visible: false`), so the screen
   can say *why* a number is absent. The doctor's own record, the assistant's assigned doctor and every
   administrative role keep the number.
6. The screen at `/doctor-directory-settings` (nav: `org.manage`) offers only the server's `allowed_modes`,
   disables the controls without `org.manage`, and states that the default is *in force* rather than
   *chosen* when nothing has been saved.

---

## 4. Evidence

| Run | Command | Result |
|---|---|---|
| New backend module (P-DRS-3) | `pytest tests/test_doctor_directory_scope.py` | **28 passed** |
| DR-SCOPE-01 module (unchanged) | `pytest tests/test_doctor_scope_isolation.py` | **38 passed** |
| Both together | as above, one run | **66 passed** |
| New frontend module | `node --test tests/doctor-directory-visibility.test.mjs` | **16 passed** |
| Whole frontend suite | `node --test tests/*.test.mjs` | **752 tests, 750 pass, 0 fail, 2 pre-existing skips** |
| Frontend build | `npm run build` | **exit 0**, `/doctor-directory-settings` in the manifest |
| Backend collection | `pytest tests --collect-only` | **1,258 collected, 0 errors** |
| Backend DB-free subset | `pytest tests/test_collection_purity.py tests/test_denial_audit_contract.py tests/test_report_export.py` | **64 passed** |

Both new backend modules build a **disposable SQLite** database from the product's own metadata and bind
each service's `SessionFactory` to it, so `amsdp`, `amsdp_demo` and `amsdp_test` are never opened
(`.clinerules` §13.5). The PostgreSQL-backed modules remain **unexecuted**, not passing.

**IMPLEMENTED** and **TESTED** are claimed for P-DRS-3. **VERIFIED is not**: no browser run or live API
call against the deployed stack exists yet. **Nothing is ACCEPTED** — acceptance is the Product Owner's
act alone.

---

## 5. Open items this record does not touch

**DV-6** (two "Uttara Branch" rows), **P10** (the owner's browser walk-through), **D-8** (a restore), and
the deployment question in the DR-SCOPE-01 report §8 — the Ubuntu host runs images older than the fix and
bringing it forward needs the owner's approval (`.clinerules` §14.3).

---

**Where this record lives:** `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`
(`.clinerules` §11 — a product decision belongs in `docs/decisions/`). Registered in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §70,
`docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` Appendix K, and
`docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 112.
