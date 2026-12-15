# AMSDP — PO Decision `POB-38`: `VS-05` Accepted, With `POB-36` and `POB-37` Recorded and the Outstanding Limitations Carried

**Status:** `RECORDED · VS-05 PO-ACCEPTED (2026-12-15) · GATE-PO-ACCEPT PASSED FOR VS-05 · NOTHING DEPLOYED`
**Decision date:** 2026-12-15
**Recorded:** 2026-12-15
**Authority:** Product Owner instruction `AMSDP-PO-VS05-CLOSURE-01` of 2026-12-15, item 3, given to the standing AI delegation loop (`AMSDP-PO-STANDING-VS05-16-AUTH-01` is the standing implementation authorisation it complements). The instruction is recorded here in the agent's own words; no sentence is presented as the Product Owner's exact wording.
**Relies on:** `POB-36` and `POB-37` (both 2026-12-15), and the closure evidence recorded in the VS-05 report §11.
**Register position:** immediately after `POB-37` (2026-12-15). No earlier identifier is reused; no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's act. The acceptance is the Product Owner's; the evidence summary and the analysis below are the agent's.

---

## 1. The act recorded

The Product Owner **accepts `VS-05` — Operational Role Surfaces** (receptionist, optional and branch-scoped; floor
assistant; doctor assistant; no clinical capability for any of them), subject to the two decisions of the closure
instruction (`POB-36`, `POB-37`) and the evidence that accompanies them. `GATE-PO-ACCEPT` is recorded **PASSED** for
`VS-05` on **2026-12-15**.

| Item | Status |
|---|---|
| `VS-05` criteria 1–6 (report §7, tests in `backend/tests/test_operational_role_surfaces.py`) | 6 of 6 met at test level; module **11 passed** after the two closure tests were added |
| `GATE-PO-ACCEPT` | **PASSED 2026-12-15** (this record) |
| Evidence level of the deliverable | `IMPLEMENTED · TESTED` — **not `VERIFIED`** (nothing deployed, no browser run) |

## 2. What was required before acceptance, and what was done

| Closure action (`AMSDP-PO-VS05-CLOSURE-01`) | Outcome |
|---|---|
| 1. Record the decisions with the next valid identifiers | `POB-36` (`doctor.read` for both assistant roles, confined by `doctor_scope()`) and `POB-37` (reception enabled by default; the organisation administrator may disable it) — two new decision records in `docs/decisions/` |
| 2. Update the VS-05 report and the execution register | VS-05 report new **§11**; execution register **§135** (this closure) and **§136** (publication) |
| 3. Verify `doctor.read` is limited by `doctor_scope()` and grants no clinical access | `test_pob36_…`: capability probes (`doctor.manage`, `doctor.*`, `patient.clinical.read` all false), floor-assistant directory = its floor's doctors, doctor-assistant directory = its one doctor, out-of-scope ids `404`, `PATCH` `403`; route inspection: all five `doctor.read` routes resolve through `scope_ids` / `may_view_doctor` |
| 4. Verify the reception default and organisation-level disable | `test_pob37_…`: default `true`, `PUT` refused `403` for receptionist/floor assistant/doctor assistant, organisation administrator disables (`200`) and `GET` reads `false`; disable behaviour (server-side refusal, login flag, prospective only) unchanged from `POB-05` |
| 5. Run permission, tenant-isolation, reception-config and regression tests | `test_operational_role_surfaces.py` **11 passed**; doctor read/scope/directory + role coverage + read-gate declarations + branch-read + tenant-authorisation **227 passed**; `organization/tests/test_organization.py` **21 passed** — all on `amsdp_test`, `amsdp_test_runner` |
| 6. Publish under the repository's rules | commits and SHAs in execution register §136; Docs Index Revision 193 |
| 7. Report evidence and outstanding limitations | this record §3, report §11.4 |

## 3. Limitations carried — not waived by this acceptance

| Limitation | State after acceptance |
|---|---|
| **Not `VERIFIED`** — no deployment, no live call, no browser run; evidence is `TestClient` against `amsdp_test` plus the Node unit suite | **OPEN** — closes only with a §15-authorised deployment and a browser run |
| **`GATE-PROTECTED-FE`** — `/workspace` is not linked from the protected `AppShell.js`; `pages/login.js` and `pages/public/index.js` untouched | **OPEN** |
| **`VS-04-FU-02`** — migration `d5b9e3f1a742` applied to `amsdp_test` only; `amsdp` still at `d1a4c7e92b38` | **OPEN** — `GATE-MIG`, per migration |
| **`M-12` / `Q-C`** — legacy `assistant` role unchanged and unmapped | **OPEN — Product Owner data decision** |
| **`Q-3`, `Q-5`** | **OPEN** — unchanged |
| **`D-PICK-1`** — branch `907face5-…` status proposal | **OPEN** — unchanged; not approved by this record |
| Remaining `backend/tests` modules outside the ones named, browser/e2e suite, mutation checks | **NOT RUN** for this closure |

## 4. What this record does not authorise

- **No deployment, migration, seed, DDL or reset.** `amsdp` is untouched; `VS-04-FU-02` stays open.
- **No `VERIFIED` claim.** Acceptance is a signature (`.clinerules` §7), not an independent artefact.
- **No widening of any grant, and no answer to `Q-3`, `Q-5`, `M-12`/`Q-C` or `D-PICK-1`.**
- **No amendment of the published VS-05 report text** (§1–§10 stand; §11 records the decisions and this acceptance).

## 5. Continuation

The standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01` continues to cover `VS-06` … `VS-16`; this record
neither adds to nor narrows it.

## 6. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** documentation (§11, §12), authentication/RBAC and multi-tenant
  isolation for the verification, methodology and evidence standard (§7).
- **Skills: none installed** (`.clinerules` §5); none claimed.
- **Non-negotiables honoured:** no secret read or written; every test named was run in this session and its real
  result recorded; acceptance recorded only after the evidence was complete.
