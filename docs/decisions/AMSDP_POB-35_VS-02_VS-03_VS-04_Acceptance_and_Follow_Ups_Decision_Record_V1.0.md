# AMSDP — PO Decision `POB-35`: `VS-02`, `VS-03` and `VS-04` Accepted, With Every Outstanding Limitation Logged as a Follow-Up

**Status:** `RECORDED · ACCEPTANCE OF VS-02, VS-03 AND VS-04 (2026-12-14) · FOLLOW-UPS LOGGED · NOTHING IMPLEMENTED BY THIS RECORD`
**Decision date:** 2026-12-14
**Recorded:** 2026-12-14
**Authority:** Product Owner instruction of 2026-12-14, given in the working session to the standing AI delegation loop (`AMSDP-AI-DELEGATION-LOOP-001`). The instruction is recorded here **in the agent's own words**; it is not a verbatim quotation and no sentence below is presented as the Product Owner's exact wording.
**Register position:** the next valid identifier after `POB-34` (2026-12-14). No earlier identifier is reused and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's act. The acceptance is the Product Owner's; the reconciliation, the follow-up identifiers and the analysis below are the agent's.

---

## 1. The act recorded

The Product Owner **accepts** the three vertical slices that stood as three separate `READY FOR PO REVIEW` deliverables:

| Slice | Deliverable | Acceptance-facing report opened | Criteria | `GATE-PO-ACCEPT` |
|---|---|---|---|---|
| `VS-02` | Organisation profile, organisation types, branches/facilities, optional floors and rooms | `docs/implementation/AMSDP_VS-02_Completion_Report_V1.0.md` | 5 of 5 met — report §13 | **PASSED 2026-12-14** |
| `VS-03` | Self-service onboarding, memberships and organisation/tenant identity | `docs/implementation/AMSDP_VS-03_Completion_Report_V1.0.md` | 5 of 5 met — report §2 | **PASSED 2026-12-14** |
| `VS-04` | Staff, invitations, memberships and effective-dated scoped roles with history | `docs/implementation/AMSDP_VS-04_Completion_Report_V1.0.md` | 7 of 7 met — report §2, criterion 4 amended by §12 (`POB-34`) | **PASSED 2026-12-14** |

Accepted **together with** the second half of the instruction: the outstanding limitations recorded in those reports are **not** waived, corrected or quietly dropped. Each is logged as a named follow-up in §4, with the report section it comes from.

## 2. What this acceptance is, and what it is not

- **It is the Product Owner's signature on the deliverable** (`.clinerules` §7: ACCEPTED = the project owner has signed it). `GATE-PO-ACCEPT` is recorded **PASSED** for the three slices, per-act, on 2026-12-14.
- **It does not upgrade the evidence level.** All three slices remain `IMPLEMENTED · TESTED` and **not `VERIFIED`**: nothing was deployed and no browser was driven against a deployed build; `next build` was not run for `VS-03` or `VS-04` (§4, `VS-02-FU-02`, `VS-03-FU-03`, `VS-04-FU-03`). Acceptance is a signature, not an independent artefact.
- **It does not close a gate that was open when the slice was reviewed.** `GATE-MIG` for `amsdp` remains open (`VS-04-FU-02`); `GATE-MSG` is unpassed (`VS-03-FU-01`); `GATE-PROTECTED-FE` was not passed for `AppShell.js` or `pages/login.js` (`VS-04-FU-01`).
- **It does not authorise `VS-05`.** No further slice is authorised by this record or by the instruction it records.
- **It does not amend the reports.** Each completion report keeps its `READY FOR PO REVIEW` status line as the record of what it said when it was issued; this record is the acceptance, exactly as `POB-34` was the closure of `VT-OPEN-3`. Nothing in a published report is rewritten to say `ACCEPTED`.

## 3. What was relied on

| Source | Used for |
|---|---|
| `docs/implementation/AMSDP_VS-02_Completion_Report_V1.0.md` §7, §11, §13 | the criteria, the `POB-32`/`POB-33` corrections and the limitations accepted with `VS-02` |
| `docs/implementation/AMSDP_VS-03_Completion_Report_V1.0.md` §2, §7 | the five criteria and the limitations accepted with `VS-03` |
| `docs/implementation/AMSDP_VS-04_Completion_Report_V1.0.md` §2, §8, §12.7 | the seven criteria, the two operational gaps and the unlinked pages accepted with `VS-04` |
| `docs/decisions/AMSDP_POB-34_Branch_Administrator_Staff_Management_Decision_Record_V1.0.md` | the state `VS-04` is accepted in: `VT-OPEN-3` closed, criterion 4 proved at both halves over HTTP |
| `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4.1, §`VS-02`…§`VS-04` | the gate register (`GATE-PO-ACCEPT` is per-act) and each slice's `P7`/`P12` |

None of those documents was modified by this record.

---

## 4. The follow-up register — every accepted limitation, named

A follow-up is a **logged, unclosed limitation**. It is not a plan, not an authorisation and not a commitment to a
date. Each carries the identifier it will be referred to by, the report section that raised it, and the gate or act
that would let it start.

| Follow-up | Raised in | The limitation, as the report states it | State | What a start would need |
|---|---|---|---|---|
| **`VS-04-FU-01`** | `VS-04` report §8.4, §8.5, §12.7.5 | No cancellation endpoint for a scheduled assignment; `settle_assignments` runs on read and on write rather than on a timer, so a scheduled change is not guaranteed to take effect for a person who never opens the screen; `/staff-roles` and `/onboarding` are not linked from `AppShell.js` | **`PROPOSED — PREPARATION PACKAGE DELIVERED`** (`docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md`). **No code, schema, migration, database, build or deployment change** | `GATE-IMPL` for this package, `GATE-PROTECTED-FE` for `AppShell.js`/`pages/login.js`, and a Product Owner answer to the questions the package raises (its §10.5) |
| **`VS-04-FU-02`** | `VS-04` report §8.1, §12.7.1 (and `VS-03` report §7.1) | `GATE-MIG` for `amsdp` is open: `b7f3c1a90d24` (`VS-03`) and `c4e7a1b93f28` (`VS-04`, `down_revision = b7f3c1a90d24`) are applied to `amsdp_test` and to nothing else. `amsdp` reports `d1a4c7e92b38` and has not been migrated, seeded or reset. The chain forces the two together: one cannot be applied without the other | **OPEN** | `GATE-MIG`, per migration, plus the §15.3 stop-and-ask rule before any routine deployment that would need it |
| **`VS-03-FU-01`** | `VS-03` report §7.5 (and `VS-04` `P5`) | Invitation delivery and requester contact verification are not delivered: `GATE-MSG` is unpassed. Invitations answer `delivery: "channel_unavailable"` and the token is handed to the administrator; verification is **not faked** | **OPEN** | `GATE-MSG` — a provider selected and configured (`VS-12`) |
| **`VS-03-FU-02`** | `VS-03` report §7.4 and §6 row 7 | Pre-existing `alembic check` drift — `announcement_platform_config` and `voice_packs` exist in the database but are not modelled, plus two nullability differences. Reported, **not repaired**: repairing it would be an unapproved schema change | **OPEN** | `GATE-MIG` for the repair, with the drift enumerated first |
| **`VS-02-FU-01`** | `VS-02` report §7.7 | The doctor-only queue-calling policy (owner decision **D**) remains open and is **off for every organisation**; `ORG_TYPES` is a validation vocabulary, not a privilege — nothing in interface or API derives behaviour from the type | **OPEN — Product Owner decision** | the Product Owner's decision D |
| **`VS-02-FU-02`** | `VS-02` report §7.1 | Not `VERIFIED`: nothing deployed, no health or readiness endpoint read, no browser driven. The frontend was compiled locally (`npm run build`) and that is all | **OPEN** | a routine, §15-authorised deployment plus a browser run. One deployment closes `VS-02-FU-02`, `VS-03-FU-03` and `VS-04-FU-03` together |
| **`VS-03-FU-03`** | `VS-03` report §7.2 | Not `VERIFIED`: nothing deployed, no browser driven; the interface evidence is the Node suite plus the page's source contract; `next build` was **not** run for the slice | **OPEN** | the same deployment and browser run |
| **`VS-04-FU-03`** | `VS-04` report §8.2, §12.7.2 | Not `VERIFIED`: nothing deployed, no browser driven, `next build` not run; the evidence is `TestClient` against `amsdp_test` plus the JS unit suite | **OPEN** | the same deployment and browser run |

**Items a reader might expect here that are *not* follow-ups, and why.** `VT-OPEN-3` is **closed** by `POB-34`, not
deferred; `VS-02`'s `branch_admin` branch-management gap is **closed** by `POB-32`; `VT-OPEN-2` (the two-heads claim) was
**false** and closed by `POB-33`. Those were defects or decisions resolved inside the slices and are recorded in their
own reports.

**Follow-up identifiers are not slice numbers.** `VS-04-FU-01` was named by the Product Owner in the 2026-12-14
instruction; the remaining identifiers follow that shape (`VS-nn-FU-nn`) and are the agent's assignment for this record.
No existing identifier was reused.

---

## 5. What this record does not authorise

- **No new work.** It accepts three slices; it does not authorise `VS-05`, `VS-06` or any other phase, and it does not
  authorise implementation of any follow-up in §4.
- **No deployment, no migration, no seed, no DDL, no reset.** `amsdp` is untouched; `GATE-MIG` stays open
  (`VS-04-FU-02`).
- **No change to `.env`, credentials or configuration** (`.clinerules` §3, §15.3).
- **No answer to `Q-3` or `Q-5`,** which remain the Product Owner's open questions and are carried inside
  `VS-04-FU-01` (its §10.4 quotes them verbatim and recommends; it decides nothing).
- **No amendment of any published report, decision record or register entry.** Earlier text stands as written.

---

## 6. What was delivered with this record

| Document | What it is |
|---|---|
| `docs/plan/AMSDP_VS-04-FU-01_Scheduled_Role_Operations_and_Staff_Workflow_Integration_Preparation_Package_V1.0.md` | the **preparation-only** package for `VS-04-FU-01`: approach and architecture impact, the exact routes/services/models/frontend files, the migration assessment, the authorization and tenant/branch isolation analysis, failure/retry/concurrency/timing, test plan and acceptance criteria, gate assessment, dependencies and risks, the open Product Owner questions, and a sequence with an estimate |
| this record | the acceptance, the follow-up register and the limits of both |

Neither document changes a line of application code, a schema, a migration, a database row or a container.

---

## 7. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** documentation — reading and writing (§11, §12), the Docs Index, the
  numbered task list's gate register, the execution register; and, for the package's authorization analysis,
  authentication/RBAC (`saas-auth-and-authorisation.md` as adapted, Business Rules §7–8, `common/auth.py`,
  `common/permissions.py`), multi-tenant and branch isolation (`saas-multitenant-data.md`, the fail-closed `404` of
  §3), queue/workflow transitions (`saas-api-throttling.md`, adapted, for the concurrency and timing analysis) and
  audit (`saas-observability.md`, adapted, for the settlement and cancellation audit events).
- **Skills: none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** no secret read, quoted or written; no capability claimed that was not verified; no test
  claimed as run that was not run; nothing marked `VERIFIED` that was not independently confirmed; evidence levels
  stated as they are rather than as they would read better.
- **Level reached by this record:** `RECORDED`. It is the agent's record of the Product Owner's act, with the follow-up
  register derived from the reports that were actually opened in this session.
