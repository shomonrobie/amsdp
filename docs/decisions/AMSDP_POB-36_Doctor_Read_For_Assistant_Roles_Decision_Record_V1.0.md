# AMSDP — PO Decision `POB-36`: `doctor.read` Approved for `floor_assistant` and `doctor_assistant`, Restricted by `doctor_scope()`

**Status:** `RECORDED · APPROVED BY PRODUCT OWNER (2026-12-15) · IMPLEMENTATION ALREADY PRESENT, VERIFIED BY TEST · NOTHING CHANGED IN THE MATRIX BY THIS RECORD`
**Decision date:** 2026-12-15
**Recorded:** 2026-12-15
**Authority:** Product Owner instruction `AMSDP-PO-VS05-CLOSURE-01` of 2026-12-15, item 1, given to the standing AI delegation loop. Recorded here in the agent's own words; no sentence is presented as the Product Owner's exact wording.
**Resolves:** the `VS-05` report §9 deviation (a) — `doctor.read` granted to the two new assistant roles although Architecture V1.3.3 §F.3 shows `doctor.*` as “—”.
**Register position:** the next valid identifier after `POB-35` (2026-12-14). No earlier identifier is reused; no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the verification and the text are the agent's.

---

## 1. The decision

> `doctor.read` is approved for both `floor_assistant` and `doctor_assistant`. The access is restricted by the existing
> `doctor_scope()` authorisation boundary. The grant is read-only and does not extend to clinical records.

## 2. What this settles

1. **The grant stands as implemented.** `common/permissions.py` already lists `doctor.read` in both baskets
   (`floor_assistant`, `doctor_assistant`). This record approves that grant; it does not add or remove a capability, and
   no application code was changed to record it.
2. **The confinement is `doctor_scope()`, not the grant.** `common/auth.py::AuthContext.doctor_scope()` returns `[]`
   for an unassigned assistant (fail-closed), the assigned doctor for a `doctor_assistant`, and the doctors with an
   active `schedule_sessions` row on its floor/branch for a `floor_assistant` (`DOCTOR_SCOPED_ROLES`). Every route that
   declares `doctor.read` — the directory list and the four single-doctor reads in `doctor/main.py` and
   `doctor/profile.py` — resolves through `doctor/directory.py::scope_ids` / `may_view_doctor` (`scoped_doctor`), so
   an out-of-scope doctor is answered with the non-disclosing `404`. `doctor.manage`, `doctor.*` and the entire
   `patient.clinical.*` namespace remain denied for both roles (`POB-08`; `check()` denies everything unlisted).

## 3. Verification (2026-12-15, `amsdp_test`, `amsdp_test_runner`)

| Check | Result |
|---|---|
| `tests/test_operational_role_surfaces.py::test_pob36_doctor_read_is_granted_to_both_assistant_roles_within_doctor_scope` (new) | **passed** — `doctor.read` true; `doctor.manage` / `doctor.*` / `patient.clinical.read` false; directory list for the floor assistant = `{DOC_A, DOC_C}` (its floor only); out-of-scope `DOC_B` = `404`; directory list for the doctor assistant = `{DOC_A}`; `DOC_B` and `DOC_C` = `404`; `PATCH /api/v1/doctors/{DOC_A}` = `403` |
| `tests/test_operational_role_surfaces.py` (whole module, 11 tests) | **11 passed** (22.02 s) |
| `tests/test_doctor_read_authorization.py`, `test_doctor_directory_scope.py`, `test_doctor_scope_isolation.py`, `test_role_coverage.py`, `test_read_gate_declarations.py`, `test_branch_read_authorization.py`, `test_vs01_tenant_authorization.py` | **227 passed** (24.43 s) |
| `organization/tests/test_organization.py` | **21 passed** (34.55 s) |

## 4. What this record does not authorise

- **No schema, migration, seed, deployment or `.env` change.** `amsdp` is untouched; `VS-04-FU-02` stays open.
- **No widening of the grant.** `doctor.read` is not a licence to read clinical records, staff contact data or another
  tenant's doctors; the scope and the non-disclosing `404` remain the boundary (`.clinerules` §3).
- **No closure of `M-12` / `Q-C`** (legacy `assistant` mapping), `Q-3`, `Q-5`, `D-PICK-1` or `GATE-PROTECTED-FE`.
- **No amendment of the published VS-05 report text**; the report's §11 records this decision.

## 5. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** authentication/RBAC (business rules §7–8, `common/permissions.py`,
  `common/auth.py`), multi-tenant isolation (§3 fail-closed `404`), documentation (§11, §12).
- **Skills: none installed** (`.clinerules` §5); none claimed.
- **Non-negotiables honoured:** no secret read or written; tenant from the token only; non-disclosing `404`;
  evidence level stated as measured, not upgraded.
- **Level reached:** `RECORDED` (the decision) · implementation `IMPLEMENTED · TESTED`; **not `VERIFIED`** live.
