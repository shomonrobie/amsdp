# AMSDP — `VS-06` Doctor Profile, BMDC Proofing and Doctor-to-Facility Association — Implementation Report V1.0

| Field | Value |
|---|---|
| Slice | **VS-06** — doctor profile, BMDC proofing and doctor-to-facility/branch/floor/room association |
| Authority | Product Owner standing instruction **`AMSDP-PO-STANDING-VS05-16-AUTH-01`** (VS-05 … VS-16); Task List `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-06 (P1–P13) |
| Decisions addressed | `POB-15`, `POB-18`, `POB-02`; Architecture V1.3.3 (doctor profile, BMDC states, doctor-directory visibility) |
| Branch | `hackathon-mvp` |
| Date | 15 December 2026 |
| Status | **IMPLEMENTED · TESTED — READY FOR PO REVIEW** (not `VERIFIED`, not `ACCEPTED`) |

---

## 1. What was delivered

VS-06 is an **additive proofing slice** on the doctor foundation delivered earlier in
`AMSDP-FACILITY-DOCTOR-01` (profile, BMDC state axis, specialities, branch chambers, facility
hierarchy, schedule chamber resolution, appointment location snapshot). This slice adds the
missing acceptance-criteria guards and the boundary the task list requires:

* **Deterministic BMDC format validation** — one canonical shape, one deterministic `422`
  message, applied on create and on update (`backend/doctor/verification.py`).
* **Duplicate conflict within the organisation** — a second doctor on the same BMDC number in
  the same tenant is a `409`; the lookup never leaves the tenant, and the **cross-organisation**
  duplicate policy is carried as the named open item **`VS-06-OPEN-01`**, not invented.
* **Truthful verification state** — changing a doctor's registration number drops a stale
  `verified` back to `unverified` (and clears `bmdc_verified_at`); re-saving the same number
  keeps it. A doctor whose BMDC is not verified is never presented as verified.
* **Verification record** — every verification decision is an append-only
  `doctor.verification.update` audit row with actor, timestamp, transition, the adapter's
  recorded method (`manual-attestation`) and an optional bounded `evidence_ref`; the BMDC
  number itself is **not** echoed into that record or into any log line.
* **Provider-independent adapter boundary (VS-12)** — `BmdcRegistryAdapter` with
  `performs_lookup = False`; `lookup()` returns `not_configured` and contacts nothing. No live
  registry call, no credential (`GATE-CRED`).
* **Frontend mirror** — client-side format check and normalisation in `frontend/lib/facility.js`,
  inline error and evidence-reference field on the doctor screen, both locales.

## 2. Pre-existing foundation relied on (read, not rebuilt)

| Requirement | Where it already lives | Proof in tree |
|---|---|---|
| Doctor profile and chamber assignments | `backend/doctor/profile.py`, `backend/doctor/main.py` | `tests/test_facility_doctor.py` |
| BMDC state axis and transition table (`unverified → pending_verification / verified / rejected`; `verified → rejected` only) | `profile.py::BMDC_STATUSES`, `BMDC_TRANSITIONS`, `set_verification` | `test_bmdc_verification_transitions` |
| Registration policy (`bmdc_required`, `bmdc_verification_required`) blocking activation only | `profile.py::enforce_activation_policy` | `test_registration_policy_blocks_future_activations_only` |
| `DoctorBranch` associations, one primary, retired-not-deleted, history preserved | `profile.py::replace_branch_assignments` | `test_branch_assignments_keep_exactly_one_primary`, `test_retired_assignment_is_reactivated_not_duplicated` |
| Facility floor/department/room hierarchy; chamber must belong to the branch | `backend/facility/` (existing), `room_in_branch` | `TestFacilityHierarchy`, `test_assignment_rejects_a_chamber_from_another_branch` |
| Two-branch scoping of schedule, queue, token and overview | scheduling/appointment/queue scope rules | `tests/test_doctor_multibranch.py`, `tests/test_doctor_schedule_and_queue_scope.py` |
| Directory visibility setting, narrowest default, negative `404` with audit row | `backend/doctor/directory.py` + `common.doctor_directory` | `tests/test_doctor_directory_scope.py`, `tests/test_doctor_read_authorization.py` |

## 3. BMDC number format rule (`backend/doctor/verification.py`)

Canonical form is **upper-case**, 3–30 characters of `A–Z`, `0–9` and `-`, starting and ending
with a letter or digit, containing at least one digit, and no `--`. Surrounding whitespace is
trimmed; internal whitespace is refused rather than silently removed. Blank is allowed and
means "no registration recorded".

Malformed input answers one deterministic message (`BMDC_FORMAT_MESSAGE`):

> BMDC registration number must be 3-30 characters of letters, digits and hyphens, starting and
> ending with a letter or digit, with at least one digit and no double hyphen (for example
> BMDC-A-12345)

The rule accepts existing synthetic data (`BMDC-A-41235`, `BMDC-SYN-11001`, `BMDC-reg-…`),
which was checked against the scenario seed and demo seed values. It is applied before any row
is written on create, and on update before the row is mutated.

## 4. Duplicate policy and open item `VS-06-OPEN-01`

* `assert_bmdc_available(session, organization_id, number, exclude_doctor_id=None)` compares
  `func.upper(Doctor.registration_number)` **within the caller's organisation only**; a match is
  `409` with a fixed message; a doctor re-saving their own number is not a duplicate.
* **Not done:** no database unique index was added. Enforcement is application-level, mirroring
  the existing mobile uniqueness check (`assert_mobile_available`). A partial unique index on
  `(organization_id, upper(registration_number))` would need a forward-only migration under
  `GATE-MIG` and a duplicate audit of existing `amsdp` rows; that is recorded here as a
  follow-up, not performed.
* **`VS-06-OPEN-01` (named open item, PO decision required):** what should happen when the same
  BMDC number is recorded by **two different organisations**? This slice does not invent a rule
  and does not check across tenants; the test records the current (tenant-local) behaviour
  explicitly so a future decision changes it deliberately.

## 5. Verification record and adapter boundary

* `POST /api/v1/doctors/{doctor_id}/verification` (gated on `doctor.manage`) remains the single
  write path for verification. `BmdcVerificationUpdate` now also accepts an optional
  `evidence_ref` (≤ 200 characters; longer is `422`).
* Each accepted decision writes an append-only `AuditEvent` (`service="doctor"`,
  `action="doctor.verification.update"`) whose `before`/`after` hold the state, the timestamp,
  `verification_method` (the adapter's `name`) and `evidence_ref`; the actor and timestamp are on
  the row. The BMDC number is not copied into the verification record.
* The **verification record** required by P10 is therefore the immutable audit trail for the
  doctor (`target_id = doctor.id`), which is already persistent and never rewritten — no new
  table and no migration.
* `BmdcRegistryAdapter` (`performs_lookup = False`) is the provider-independent seam; `lookup()`
  returns `BmdcLookupResult(outcome="not_configured", …)` and performs no network call. A live
  registry adapter is `VS-12` work and needs `GATE-CRED` plus a provider decision.

## 6. Truthfulness of the verification state (criterion 1)

* `PATCH /api/v1/doctors/{doctor_id}` with a `registration_number` whose canonical value differs
  from the stored value resets `bmdc_verification_status` to `unverified` and clears
  `bmdc_verified_at`. Saving the same number in a different case keeps the verification.
* The transition table already refuses `verified → unverified` through the verification endpoint
  (`422`); the reset above happens only because the *registration itself changed*.
* A rejected registration still cannot be activated (`enforce_activation_policy`, existing).
* Frontend: `BmdcBadge` renders only the state the API returned; the new client-side check
  (`normalizeBmdcNumber`) refuses a malformed value before the request and mirrors — never
  replaces — the server rule.

## 7. Criteria 3, 4 and 5 — evidence already in tree

| Criterion | Named tests (existing, re-run green this session where listed) |
|---|---|
| 3 — two-branch doctor's schedule and queue never leak across branches | `tests/test_doctor_multibranch.py` (offer only active assignments, branch claim, branch switch audited, same doctor differently in branch A/B) and `tests/test_doctor_schedule_and_queue_scope.py` |
| 4 — removing an association leaves historical appointments and records intact | `test_retired_chamber_releases_only_with_its_sessions`, `test_snapshot_survives_later_facility_reorganisation` in `tests/test_facility_doctor.py`; assignment retirement is `status="inactive"`, never a delete |
| 5 — directory visibility enforced server-side, negative `404` not a filtered list | `tests/test_doctor_directory_scope.py` (narrowest default, `404`, denial audit row) and `tests/test_doctor_read_authorization.py` |

## 8. Frontend, localisation, mobile

* `frontend/lib/facility.js`: `BMDC_MIN_LEN`, `BMDC_MAX_LEN`, `normalizeBmdcNumber(value)`
  (blank → `''`, malformed → `null`, otherwise canonical upper-case) — mirror of the backend rule.
* `frontend/pages/doctors.js`: the add/edit doctor form validates and normalises
  `registration_number`, shows `invalidBmdc` beside the field, and the verification dialog adds
  the optional evidence-reference field and sends it as `evidence_ref`. Existing `BmdcBadge`,
  `bmdcLabel`, `bmdcTransitions` and the plain-language state labels are unchanged.
* `frontend/lib/i18n.js`: `invalidBmdc` and `bmdcEvidenceRef` added in **both** Bangla and English.
* The doctor screen remains a mobile-first responsive screen (card grid + table are built from
  the same data); this slice adds no new page.
* `GATE-PROTECTED-FE`: no protected file was touched.

## 9. Files changed

**Backend**

* `backend/doctor/verification.py` — **new**: BMDC format rule (`normalize_bmdc_number`,
  `clean_bmdc_number`, `BMDC_FORMAT_MESSAGE`), tenant-scoped duplicate check
  (`bmdc_in_use`, `assert_bmdc_available`), provider-independent adapter boundary
  (`BmdcRegistryAdapter`, `BmdcLookupResult`, `get_bmdc_adapter`).
* `backend/doctor/main.py` — create and update validate/canonicalise the registration number,
  refuse a same-organisation duplicate (`409`), and reset a stale verification when the
  registration number changes. Imported with the same package/script-mode fallback as the
  other `doctor` helpers.
* `backend/doctor/profile.py` — `BmdcVerificationUpdate.evidence_ref`; the verification audit
  row records `verification_method` and `evidence_ref` (bounded, `422` when > 200 characters).

**Tests**

* `backend/tests/test_facility_doctor.py` — five VS-06 tests added to `TestDoctorProfile`
  (format, duplicate/cross-org current behaviour, stale-verification reset, audit
  method/evidence record, adapter boundary). No existing assertion weakened or removed.
* `frontend/tests/bmdc-proofing.test.mjs` — **new**: mirror bounds, malformed list, backend
  pattern/`performs_lookup` source assertions, doctor form wiring, both-locale keys.

**Frontend**

* `frontend/lib/facility.js` — `BMDC_MIN_LEN`, `BMDC_MAX_LEN`, `normalizeBmdcNumber`.
* `frontend/pages/doctors.js` — registration-number validation/normalisation in the form,
  field error, `evidence_ref` in the verification dialog and request body.
* `frontend/lib/i18n.js` — `invalidBmdc`, `bmdcEvidenceRef` (bn + en).

**Docs**

* this report; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§137); 
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 194).

No schema change, no migration, no seed, no `.env`/credential change, no deployment.

## 10. Tests and results (this session, 2026-12-15)

| Command (on `amsdp_test`, never `amsdp`/`amsdp_demo`) | Result |
|---|---|
| `pytest tests/test_facility_doctor.py -k "bmdc_number_format or duplicate_bmdc or stale_verification or verification_decision or registry_adapter or bmdc_verification_transitions or registration_policy or verification_requires" -q` | **8 passed**, 37 deselected |
| `pytest tests/test_facility_doctor.py -q` | **45 passed** |
| `pytest tests/test_doctor_directory_scope.py tests/test_synthetic_scenario_plan.py tests/test_doctor_read_authorization.py -q` | **119 passed** |
| `pytest tests/test_doctor_multibranch.py tests/test_doctor_schedule_and_queue_scope.py -q` | **56 passed** |
| `cd frontend && npm test` (includes `tests/bmdc-proofing.test.mjs`) | **1,124 tests — 1,122 passed, 2 skipped (pre-existing), 0 failed** |
| `node --test tests/bmdc-proofing.test.mjs` | **5 passed** |

Environment: Ubuntu PostgreSQL `amsdp_test` via `_tools/amsdp_test_db_env.ps1`
(`amsdp_test_runner`, destructive test target, `AMSDP_TEST_MODE=destructive` confirmed).
The `amsdp` and `amsdp_demo` databases were not touched. Not run: the remainder of
`backend/tests`, browser/e2e runs, mutation checks.

## 11. Governance and Skill Compliance (`.clinerules` §6)

* **Routing (§4).** Domains: doctor profile / backend API / multi-tenant data / frontend /
  documentation. Governing documents read and applied: `.clinerules` §3, §4, §11, §12, §14;
  Task List §6 VS-06 (P1–P13); `backend/doctor/{main,profile,directory}.py`,
  `backend/common/{models,audit,config}.py`, `frontend/lib/{facility,i18n}.js`,
  `frontend/pages/doctors.js`, existing related tests. The Docs Index was consulted for
  placement and revision.
* **Skills (§5).** No installed skill packages; none claimed. Governance documents used as
  instructed.
* **Non-negotiables (§3).** No secret or credential logged or copied; tenant always from the
  token; cross-tenant BMDC lookup is not performed and cross-tenant reads stay `404`; the BMDC
  number is not written to logs or echoed into the verification record; audit rows are
  append-only; no schema change; no invented capability — the registry adapter explicitly
  reports `not_configured` and makes no network call.
* **Precedence (§1).** Cross-organisation duplicate behaviour was **not** invented; it is the
  named open item `VS-06-OPEN-01` awaiting a Product Owner decision.
* **Evidence level (§7).** `IMPLEMENTED` (code exists and is reachable), `TESTED` (named tests
  pass on `amsdp_test` and in the frontend suite). **Not `VERIFIED`** — no deployment and no
  browser/DB independent artefact this session. **Not `ACCEPTED`.**

## 12. Gates, limits and carried open items

* `GATE-MIG`: not exercised — no migration was required; verification record is the existing
  append-only audit trail. The DB-level unique constraint for BMDC numbers is deferred (§4).
* `GATE-CRED` / `GATE-MSG`: not exercised — no registry credential, no message channel.
* `GATE-PROTECTED-FE`: untouched; protected frontend files not edited.
* Carried open items (unchanged): `VS-04-FU-02` (migration on `amsdp`), `M-12` / `Q-C` legacy
  `assistant`, `Q-3`, `Q-5`, `D-PICK-1`, `GATE-PROTECTED-FE` (`/workspace` unlinked), and the
  new **`VS-06-OPEN-01`** (cross-organisation BMDC duplicate policy).
* `GATE-PO-ACCEPT` is **not** self-granted; this slice awaits Product Owner review.

## 13. Where this report is written

`docs/implementation/AMSDP_VS-06_Doctor_Profile_BMDC_Proofing_Implementation_Report_V1.0.md`
(`.clinerules` §11 — subject subfolder `implementation/`, new file, no collision). No document was
migrated, so no manifest entry is required. Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 194.


