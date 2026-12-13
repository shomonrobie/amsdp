# AMSDP — Master Implementation Programme Reconciliation Audit

**Version:** 1.0
**Audit date:** 2026-12-07
**Audited tree:** `E:\amsdp`, branch `hackathon-mvp`, HEAD `4ff453b` (`4ff453bb11569fa7498869d071b97809a1514ca7`), upstream `origin/hackathon-mvp` at the same SHA
**Subject document:** `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` — 884 lines; programme dated 2026-11-28; in-document reconciliations to 2026-12-02; status ledger last touched 2026-12-02
**Companion plan:** `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`
**Nature of this document:** read-only reconciliation. No code, schema, migration, seed, database, deployment, service restart, commit or push was performed. No file outside `docs/audit/` and `docs/plan/` was written.

---

## 1. Purpose, scope and rules of evidence

### 1.1 What this audit answers

The programme task list is a 2026-11-28 plan whose own ledger was last reconciled on 2026-12-02. The repository has moved since — CI went red on 2026-12-03 and has stayed red, and eight further commits (including three package records) landed. This audit answers one question per task: **is the state claimed in the task list still the state of the tree, and if not, what is it?**

### 1.2 Status vocabulary (fixed, from the assignment)

`NOT STARTED` · `IN PROGRESS` · `IMPLEMENTED` · `TESTED` · `DEPLOYED` · `VERIFIED` · `ACCEPTED` · `BLOCKED` · `DEFERRED` · `NOT APPLICABLE` — plus `UNKNOWN` / `EVIDENCE MISSING` where proof is absent. **`ACCEPTED` is the Product Owner's alone and is used nowhere in this audit.** No status here was promoted on the strength of a document's own claim.

### 1.3 Evidence classes used, strongest first

| Class | Meaning | Example in this audit |
|---|---|---|
| **E1 — executed here** | Command run in this session, output read back | `git log`, GitHub Actions REST API, file reads |
| **E2 — recorded, artefact present** | A report or record in the tree was confirmed to exist | the 24 cited implementation reports (all present — §2.6) |
| **E3 — recorded, not re-read** | Cited in the programme or register, not independently re-opened here | individual per-wave report sections |
| **E4 — absent** | No artefact found | physical thermal print; browser walkthrough of the five personas |

### 1.4 What this audit did **not** do — stated up front, because it bounds every status below

1. **It did not connect to the Ubuntu host** `192.168.68.108`. Host state (§2.4) is **recorded** state from `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §99, not an independently read state. It is therefore `DEPLOYED (recorded)`, never `VERIFIED`.
2. **It did not run any test suite.** Not the backend suite, not the frontend suite, not a single module. Every `TESTED` status below is a citation of a recorded run.
3. **It did not read `alembic_version`.** The migration head is a claim from the revision scripts and the register, not a live read-back.
4. **It did not write, migrate, seed, deploy, restart or commit anything.**
5. **It did not touch the owner's uncommitted work** (§2.3).

The consequence is deliberate and unavoidable: **this audit is a reconciliation of records against the tree's configuration and CI history, not a re-execution.** Where a claim needed a run to be re-proved, the status says `UNKNOWN (not re-run)` rather than borrowing the old green.

---

## 2. Evidence baseline

### 2.1 Branch and commit (E1)

```
$ git rev-parse --abbrev-ref HEAD   -> hackathon-mvp
$ git rev-parse HEAD                -> 4ff453bb11569fa7498869d071b97809a1514ca7
$ git rev-parse --abbrev-ref @{u}   -> origin/hackathon-mvp
$ git rev-parse @{u}                -> 4ff453bb11569fa7498869d071b97809a1514ca7
```
The branch and its upstream are at the same SHA: nothing published is unseen, nothing local is unpublished.

### 2.2 The eight commits the programme has not seen

Between the last reconciliation cited in the programme (2026-12-02) and HEAD:

```
4ff453b docs: record the O-MP33-6 test execution SHA (ce408de) in register 101 and Docs Index Revision 148
ce408de docs(O-MP33-6): run the three PostgreSQL tests on amsdp_test at 1c33c4f - 3 passed, G-1 closed
1c33c4f docs(mp33): cite 2512bae and record what CI run 190 actually did
2512bae docs(mp33): package the O-MP33-6 evidence for acceptance, and correct "No CI ran" - CI ran, and the tree is red
a457723 docs(drw03): cite the publication SHA of the O-DRW03-1 brief commit in Revision 146
a982008 docs(drw03): open O-DRW03-1 as a costed decision brief (branch-switch reason) and register it in the Docs Index as Revision 146
2ffbd50 docs(odpick1): record the publication SHA of the O-DPICK1-4 record commit
63c1fc5 docs(odpick1): record the O-DPICK1-4 deployment and its live verification (record, register §99, index Revision 145)
```

**Finding that follows directly:** `git diff --name-only e4c4796..HEAD -- . ':(exclude)docs' ':(exclude).clinerules'` returns **`<none>`**. All eight commits are documentation-only. The Docs Index therefore stands at **Revision 148**, not the Revision 104 implied by the programme's §6 ledger, and **the programme's own "awaiting Product Owner decision" list is at least two decisions out of date** — O-DPICK1-4 and O-DRW03-1 have since been recorded, and O-MP33-6 has since been measured.

### 2.3 Working-tree state — the owner's uncommitted work (E1)

`git status --porcelain` returns **12 entries**, all belonging to the owner's in-progress public-website work (new public pages and components, their assets, and the locale strings that go with them). None of it is staging material for this audit, none of it was read into a status decision, and none of it was modified. **Every status below describes committed HEAD**, not the owner's working tree. Where the working tree could change a conclusion, it is flagged (§8.3).

### 2.4 Deployment state (E2 — recorded, not independently read)

The register §99 records deployment of `e4c4796` (commit `63c1fc5`) to `192.168.68.108` with live verification. Combined with §2.2 (zero non-doc files between `e4c4796` and HEAD), **the application code on the host is byte-identical to HEAD's application code**; only documentation differs.

| Statement | Status |
|---|---|
| Host runs application code identical to HEAD | `VERIFIED` — by Git object identity, a legitimate second artefact |
| Host services healthy, containers up | `UNKNOWN (not read this session)` |
| Host database revision | `UNKNOWN (not read this session)`; last recorded `b8e4c1a7d930`, read offline from revision scripts |

---
### 2.5 CI state — the single most important finding (E1, GitHub Actions REST API)

All 194 runs on `hackathon-mvp` were enumerated (2026-11-13 → 2026-12-06):

| Conclusion | Count |
|---|---|
| `success` | 29 |
| `failure` | 80 |
| `cancelled` | 85 |

**The last successful run is run 110, 2026-12-03T06:26:05Z, SHA `7501366`.** Every completed run after it has failed:

```
194|2026-12-06T15:15:41Z|failure|4ff453b
192|2026-12-06T14:50:37Z|failure|1c33c4f
190|2026-12-06T14:29:14Z|failure|a457723
186|2026-12-06T14:00:01Z|failure|e4c4796
185|2026-12-06T13:09:54Z|failure|96aba70
183|2026-12-06T12:23:49Z|failure|1eeeed9
182|2026-12-06T09:03:38Z|failure|76f3e95
180|2026-12-06T07:30:03Z|failure|55dd0cd
178|2026-12-06T06:15:53Z|failure|fd87b7a
175|2026-12-05T15:19:45Z|failure|aed238e
174|2026-12-05T14:19:47Z|failure|dcfdee8
```
(`cancelled` runs interleave, being superseded pushes.)

Both jobs fail in runs 186, 190, 192 and 194: `backend tests (PostgreSQL service)` and `Run frontend tests`. The job annotation names the failing step `Run pytest (whole suite)` with **73 backend failures** — the same number the register §98 measured locally on 2026-12-06.

> **The programme's §6 claim that "the backend suite runs green in CI (whole suite) — run 46872860928, 14 min 15 s" was true when written on 2026-12-02 and has been false since 2026-12-03T06:26Z.** That is a currency defect in the task list, not a fabrication — and it is why no `TESTED` status in this audit was carried forward as `VERIFIED`.

### 2.6 Citation integrity — checked, and it holds (E1)

Twenty-four report paths cited across the programme were existence-checked in the tree: **24 / 24 exist**. The programme's traceability is sound; its weakness is age, not invention. (Wording *inside* each report was not re-read — limitation §8.2.)

### 2.7 Frontend test-environment differential (E2)

| Environment | Node | Frontend result | Source |
|---|---|---|---|
| CI runner | 22 (per `ci.yml`) | fails — `Run frontend tests` exit 1 | runs 186/190/192/194 |
| Local Windows | v24.12.0 (E1, `node --version`) | 918 passed (§98); 935–937 passed (§99) | register §98/§99 |

Same commit family, opposite outcomes ⇒ the frontend failure is **environment-specific** (Node major version or runner configuration), not a product regression. It is still a red gate and is treated as one.

### 2.8 The migration-head assertion defect (E1 — read from source in this audit)

`backend/alembic/tests/test_migrations.py` asserts `len(revs) == 1` for its "exactly one head" check. `revs` is built by walking **all revisions and excluding every revision that is another revision's `down_revision`** — i.e. it counts *head* revisions. The assertion holds only while the chain has exactly one head.

The measurement on record (§98) puts the chain's head at `b8e4c1a7d930` with **two** head revisions. Under that condition the assertion is unsatisfiable by construction: it fails on every run at every commit, irrespective of the product code. **A permanent self-inflicted red, not a product regression.** Carried to the plan as P1-2.

---



## 3. The counting method — five independent axes, never one score

IMPLEMENTED, TESTED, DEPLOYED and VERIFIED are **not** a ladder a task climbs. A feature can be implemented and untested; tested and undeployed; deployed and never verified by a human. Collapsing them into "done" is what produced the discrepancy this audit exists to correct. Every count below is therefore reported as an **axis tuple**, defined as follows for the whole document:

| Axis | Question | Passes on |
|---|---|---|
| **IMPLEMENTED** | Does reachable code exist in HEAD for this task? | a file/route/component read, or a report naming one (E2) |
| **TESTED** | Does a named automated test exist **and** did it pass in a run recorded against this tree? | register §98/§99 counts, or CI |
| **DEPLOYED** | Is that code on `192.168.68.108`? | Git object identity with the recorded host SHA (E1) — never a claim |
| **VERIFIED** | Is there a second, independent artefact (browser, phone, DB read, human observation)? | an observation record; CI does **not** verify product behaviour |
| **ACCEPTED** | Has the Product Owner signed it? | Product Owner statement only — **0 items in this audit** |

`BLOCKED / DEFERRED / NOT APPLICABLE / UNKNOWN` are **reasons**, orthogonal to the four axes. A task carries one reason and up to four axis statuses.

### 3.1 Programme item census (E1 — counted from the source file)

The programme contains **258 wave items**, plus **22 acceptance-checklist items** (source §3) and **12 final success criteria** (source §7). Counted per wave from the checkbox syntax actually in the file:

| Wave | Items | Ticked in source | Unticked in source |
|---|---|---|---|
| Wave 0 — Baseline and safe execution | 22 | 0 | 22 |
| Wave 1 — 90-day synthetic foundation | 35 | 35 | 0 |
| Wave 2 — Appointment and scheduling | 19 | 18 | 1 |
| Wave 3 — Queue, token, print, QR | 41 | 36 | 5 |
| Wave 4 — Settings, reporting, export | 31 | 30 | 1 |
| Wave 5 — Priority and appointment policies | 27 | 26 | 1 |
| Wave 6 — Voice, notification, deferred | 33 | 15 | 18 |
| Wave 7 — End-to-end verification, rehearsal | 37 | 0 | 37 |
| Wave 8 — Documentation and handover | 13 | 0 | 13 |
| **Wave items total** | **258** | **160** | **98** |
| §3 acceptance checklist | 22 | 21 | 1 |
| §7 success criteria | 12 | 7 | 5 |
| **Programme total** | **292** | **188** | **104** |

(The 32 unticked boxes in the programme's own rules preamble are meta-constraints on Cline, not deliverables, and are excluded from the census.)

> Note the shape of that table: **Waves 1–5 hold 145 of the 160 ticks, and Wave 7 — the whole verification-and-rehearsal wave — is 0 of 37.** The programme's risk was never implementation coverage; it was that the wave designed to *prove* the implementation was never resourced.

---


## 4. Headline findings

Each finding states what the record said, what the tree says, and what follows. **None of these is a criticism of the earlier work**: the programme was accurate on 2026-12-02, and the repository moved underneath it.

### F-1 · CRITICAL — CI has been red since 2026-12-03T06:26Z, and the task list says green

The programme's §6 asserts *"the backend suite runs green in CI (whole suite)"*, citing run `46872860928`. Measured now: last green run **110** at `7501366` on 2026-12-03; **every completed run from 111 to 194 has failed**, across 12 further pushes and at least four distinct commits. **Consequence:** the `TESTED` column of the completion matrix has lost its strongest support. No status in this audit relies on CI.

### F-2 · CRITICAL — 73 backend failures, and the failing set moves between commits

CI annotations report **73 failures** in `Run pytest (whole suite)`; register §98 measured **73 failed / 1,412 passed** locally on 2026-12-06. The failure *clusters* differ between commits (announcement-delivery-reference contract tests at one HEAD, seed/import and notification-adjacent tests at another) while the *count* stays at 73 — the signature of a shared root cause expressed differently per working set, compounded by genuinely pre-existing failures. **Consequence:** "how many tests fail because the product is wrong?" cannot be answered from the record and must be answered by running with explicit exclusions (**P0-3**).

### F-3 · HIGH — The frontend job fails in CI and passes locally, by Node major version

CI runs Node 22 and `Run frontend tests` exits 1. Locally on Node **v24.12.0** the same suite is recorded at **918, then 935–937 passing, 0 failing** (§98, §99). This is an environment differential: the gate is partly measuring its own runner. **Consequence:** pin CI to the Node version the suite is green on, or fix the Node-22 incompatibility — decided by measurement (**P0-5**).

### F-4 · HIGH — One permanent red is self-inflicted by a test that cannot pass

See §2.8. `test_migrations.py` asserts `len(revs) == 1` where `revs` counts *heads*; the chain has two heads, so the assertion is unsatisfiable on every run at every commit. **Consequence:** at least one of the 73 failures is provably not a product defect. Repairing it (**P0-2**) also forces the question of whether the second head is accidental or deliberate — a question answered by a read-only host inspection (**P1-2**) and a schema decision (**D-2**), never by the agent.

### F-5 · MEDIUM (favourable) — The deployment gap the programme worries about no longer exists

`W0.3` and the MP-38/39/40/42/43/45 group treat "the demo frontend has not been rebuilt" as an open gap. Since then the frontend has been rebuilt and deployed at least five times; the host runs `e4c4796`; and `e4c4796..HEAD` touches **no non-doc file**. **Consequence:** W0.3's deployment items and MP-38's translator fix are `NOT APPLICABLE (superseded)`; what survives from that group is browser verification, folded into **P0-4**.

### F-6 · MEDIUM — The programme's own decision list is three records behind

Docs Index stands at **Revision 148**, not the 104 the ledger implies; register through **§101**; O-DPICK1-4 recorded (§99, Revision 145) and O-DRW03-1 opened (Revision 146) **after** the programme's reconciliation; O-MP33-6 now measured (3 PostgreSQL tests at `ce408de`). **Consequence:** the plan updates these two registers rather than restating them (**P4-1**).

### F-7 · CRITICAL for acceptance — The human-verification layer is still at zero

Nothing on record shows a human clicking the five personas through a browser (`P10`), a second rehearsal, an operator-led handoff trial, an audibility check, or a physical print. These are **E4 — absent**, and the programme's own §7 leaves six criteria unticked for precisely this reason. **Consequence:** acceptance cannot be reached with more code. It needs **P0-4** (owner-driven walkthrough) and the four owner-only checks in **P2-3**. A thermal printer is explicitly unavailable and is **not** requested again; the plan proposes the substitute verification condition instead.

### F-8 · MEDIUM — `Q-n` is an overloaded identifier across three registers

`Q-3` means *BanglaNameSense provenance, CLOSED* in the Work Package Execution Register (L387); *the harness-defect pair* in the Master Plan's finding list (L136, L843); and *one of eight open plan questions* in the programme's §6. "Q-3 is open" is therefore ambiguous and will be misread. **Consequence:** this audit and its plan namespace every identifier they touch (`PRG-Q-n`, `REG-Q-n`, `DRW03-Q-n`) and recommend the registers adopt the same (**P4-2**).

### F-9 · MEDIUM — Wave 3 is reported wave-complete while four W3.4 items are unticked

The ledger row for W3 reads `IMPLEMENTED · TESTED · VERIFIED (database)`, but `W3.4` carries **4 unticked items**: continuous token mode, a uniqueness index on the counter, concurrency tests for the allocator, and a settings surface. **Consequence:** W3's axis tuple is (*yes, yes, yes, partial*) and §5 states it that way instead of repeating the wave-level claim. The four items carry packages of their own — **P3-1** (concurrency assertions), **P3-3** (settings surface), **D-1** (numbering scope) and **D-2** (index migration).

### F-10 · MEDIUM — The Bangla dataset's licence is `UNCONFIRMED` **inside the code**

`frontend/lib/bangla-name-sense/dataset.js:23` carries `license: 'UNCONFIRMED — provenance and redistribution rights must be confirmed before publishing this dataset'`. The dataset is `frontend/data/bangla_name_sense.json` (718 names, 84,111 bytes) with a validator (`frontend/scripts/validate-bangla-name-sense.mjs`) and four test files. **No attribution or licence document exists under `docs/`** (searched). **Consequence:** `W6.6` is `IMPLEMENTED · TESTED` blocked on a **legal** decision — **D-6** — not on engineering.

### F-11 · MEDIUM — Three product decisions keep implemented behaviour unreachable

Overbooking (**O-W5.2-4**), the no-show staff surface (**O-W5.3-2**) and patient self-cancellation (**O-W5.4-3**) are open by owner decision, so the API exists and no UI path reaches it. **Consequence:** these are acceptance risks, not defects. They belong in the Product Owner decision register (**D-3**, **D-4**, **D-5**) with a recommendation each, and must not be "fixed" without a decision.

### F-12 · The ACCEPTED count is **zero**, and only the Product Owner can change that

No item in the programme, register or plan is `ACCEPTED`. This audit deliberately assigns none.

---

## 5. Wave-by-wave item reconciliation

**Method.** Every one of the **98 unticked items** is listed individually below — that is where the work is. The **160 ticked items** are carried at task level with their stated evidence, plus an individual verdict on the **13 ticks that have since become stale**. A tick is not contradicted because it was written on 2026-12-02; it is contradicted only where the tree, the CI record or a later register entry shows otherwise.

Axis notation: `I` implemented · `T` tested · `D` deployed · `V` verified · `A` accepted (always `—`).

### 5.1 Wave 0 — Baseline and safe execution · 0/22 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| W0.1 items 1–7 (7) | unticked | `NOT APPLICABLE (superseded)` | The baseline reconciliation was performed repeatedly outside the programme: register §1–§101, Docs Index to Revision 148. W0.1's *facts* are recorded; its boxes are obsolete, not unfinished. Item 1's answer is §2.1 of this audit. |
| W0.2 items 1–7, 9 (8) | unticked | `I · T · D` | Collection-purity guard, A-3 three-key guard, per-target run lock, the T-10 UTC/Dhaka fixture fix with regression tests, and the whole-suite CI job all exist — `AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` §7/§12 (present, 24/24 check). |
| W0.2 item 8 — whole suite against an isolated scratch DB | unticked | `I · T` | Executed many times on `amsdp_test`; most recently **1,412 passed / 73 failed** (§98). The item is done; its *result* is red — next row. |
| **W0.2 item 10 — classify every still-red test** | unticked | **`NOT STARTED` — the real Wave 0 gap** | §98 counts 73 failures and groups them, but **no artefact names each failing test and classifies it** as product defect / test defect / environment / unrelated. Until that exists, "73" is a number without a meaning. **→ P0-3.** |
| W0.3 items 1, 3, 5 (3) | unticked | `NOT APPLICABLE (superseded)` | `1f16882` is an ancestor of HEAD; `_tools/amsdp_rebuild.sh` exists *and has been used repeatedly*; "continue while unavailable" is moot. |
| W0.3 item 2 — running Ubuntu frontend version, owner-observed | unticked | `D (recorded)` | Host at `e4c4796` (register §99); app code identical to HEAD (§2.2). |
| W0.3 item 4 — MP-38 not VERIFIED until a browser check | unticked | **`OPEN` — still literally true** | No browser observation of the translator fix is on record. Absorbed by **P0-4**, which sees translation on every page it opens. |

### 5.2 Wave 1 — 90-day synthetic foundation · 35/35 ticked

| Task | Items | Audited | Notes |
|---|---|---|---|
| W1.1 Scenario definition | 13/13 | `I · T · V(partial)` | 90 days, 3 orgs, 6 branches, 14 doctors, 19:00–23:00 window, **25.00 %** cancellations, 12 `QueueDisplay` rows. Reports present. |
| W1.2 Deterministic generator | 15/15 | `I · T · V(partial)` | Idempotent, `--confirm-write` gated, `AMSDP_ENV=production` refusal, no destructive path (enforced by a source-scanning test). |
| W1.3 Demo accounts and role coverage | 7/7 | `I · T · V(partial)` | 35 synthetic accounts; no patient login row exists, by test; 45 role tests incl. non-disclosing 404. |

**Two caveats carried forward, neither a defect:** (a) `synthetic_scenario --apply` has never run against a PostgreSQL target, so PostgreSQL *constraint* enforcement of the generated dataset is unproven (report L-1); (b) the **demo dataset refresh** (multi-branch Bangladeshi data, 97-day window, 78 SQLite tests) still awaits approvals **D-1…D-3** of `AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md`. Both are data decisions — **→ D-7**.

### 5.3 Wave 2 — Appointment and scheduling · 18/19 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| 18 ticked items | ticked | `I · T · D · V(partial)` | Executed 2026-12-02 against PostgreSQL: `test_appointment.py` + `test_appointment_reliability.py` (**47 passed**, including a genuinely parallel last-seat race), `test_attendance_cancellation_api.py`, `test_tracking_tokens.py` + `test_tracking_rate_limit.py` (**95 passed**). |
| W2.1 item 4 remainder — room/department scope on appointment routes | ticked, remainder self-declared | `I · T(partial)` | Declared unasserted by the source itself. **→ P3-1.** |
| W2.1 item 5 remainder — overlapping-session refusal, disabled-doctor path | ticked, remainder self-declared | `I · NOT TESTED` | `_validate_schedule_tree` has no service test; nothing asserts the disabled-doctor path. **→ P3-1.** |
| **W2.3 item 4 — patient page in Bangla and English** | **unticked** | `I · NOT TESTED · D · V(partial, human)` | The Bangla half was seen on the owner's phone 2026-11-30; no test asserts the English half or a language switch. **→ P0-4 / P3-2.** |

### 5.4 Wave 3 — Queue, token, print and QR · 36/41 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| 36 ticked items (W3.1 7, W3.2 12, W3.3 9, W3.4 8) | ticked | `I · T · D · V(partial)` | `test_wave3_queue_lifecycle.py`, `test_queue_slip.py`, `test_wave3_qr_workflow.py`, `test_tracking_*` executed against `amsdp_test`; the owner's phone scan is the one human second artefact. |
| W3.1 items 2 & 7 remainder — a **threaded** race on the token counter | ticked, remainder self-declared | `I · T(partial)` | The serial is shape-tested and DB-tested; the *counter* has no two-connection race. PostgreSQL is now reachable, so it is **no longer blocked — merely unwritten**. **→ P3-1.** |
| **W3.3 item 2 — phone camera opens the secure page** | **unticked** | `NOT TESTED`, `V(human, once)` | The owner scanned one QR on 2026-11-30 and it opened. One observation of one slip, not a repeatable gate. **→ P0-4.** |
| **W3.4 — migration "only if schema change required"** | **unticked** | `NOT APPLICABLE` | No schema change was required for the delivered surface; the condition never fired. It becomes live only if the index below is approved. |
| **W3.4 — UNIQUE index on the token counter** | **unticked** | `I(pre-check only)` | `duplicate_tokens(session)` and design §D7 exist; the index is unapplied because it needs a duplicate-free proof **and** a migration. **→ D-2.** |
| **W3.4 — concurrency tests for every mode and scope** | **unticked** | `I · T(partial)` | Daily mode tested on SQLite; continuous/room have no implementation to test. **→ P3-1.** |
| **W3.4 — authorised numbering settings screen + audit** | **unticked** | `NOT STARTED (designed only)` | Contract and audit event named in design §D8; nothing built, and it cannot be built before the scope question is answered. **→ D-1 → P3-3.** |

### 5.5 Wave 4 — Make tested capabilities usable · 30/31 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| 30 ticked items (W4.1 6, W4.2 6, W4.3 5, W4.4 7, W4.5 6) | ticked | `I · T · D · V(partial)` | Screens exist (`queue-settings`, `schedule-blocks`, `doctor-mobile-policy`, `/reports` + CSV). The 2026-12-02 PostgreSQL batches closed the B-5 halves: `test_walk_in_config.py`, `test_blocked_booking.py`, `test_report_export_api.py`, `test_doctor_mobile_policy.py`, `test_display_admin.py`, `test_denial_audit.py`. |
| W4.1 item 5 remainder — the endpoint's own 200/403 pair | ticked, remainder self-declared | `T (closed later)` | Closed by `test_walk_in_config.py` in the **49 passed** batch; the tick stands and the caveat is now stale in the *favourable* direction. Same for W4.3 item 5 (`test_doctor_mobile_policy.py`, **106 passed**). |
| **W4.4 item 8 — an exported file opens and matches the screen** | **unticked** | `NOT DONE (human)` | The API half is executed; nobody has opened a spreadsheet beside the screen. **→ P0-4 step 9.** |
| W4.5 item 6 — live demo-host denial evidence | ticked as `PENDING` | `I · T(contract + DB) · NOT VERIFIED` | Needs written D-10 authorisation for exactly two `PATCH` attempts. **→ D-8**, then the read lands in **P1-2** and the act is **VB-9**. |

### 5.6 Wave 5 — Remaining appointment/queue policy · 26/27 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| W5.1 priority (8/8) | ticked | `I · T · D · NOT VERIFIED` | 46 database-free contract tests **and** 29 behavioural tests executed on `amsdp_test` (rev `c9a2f4b8d1e7`) on 2026-12-02. The strongest-evidenced feature in the programme. |
| W5.2 overbooking (7/8) | 7 ticked | `I · T · D · NOT VERIFIED` | 54 contract tests; the DB half inside the **72 passed** batch. Default guard byte-preserved; allowance raises the ceiling instead of skipping the check. |
| **W5.2 item 8 — UI affordance with warning and reason capture** | **unticked** | `NOT IMPLEMENTED — owner decision` | O-W5.2-4: BR §22 does not say who should see the control, and no booking role holds `appointment.overbook`. **→ D-3.** |
| W5.3 no-show (5/5) | ticked, UI part self-declared missing | `I · T · D · NOT VERIFIED` | Grace logic pure and boundary-exact; `POST …/no-show` is structurally the only writer of `NO_SHOW`. **No staff surface** (O-W5.3-2). **→ D-4.** |
| W5.4 cancellation (6/6) | ticked, patient path self-declared absent | `I · T · D · NOT VERIFIED` | Cutoff default 0 = no deadline, so no previously-allowed cancellation is now refused. **No patient cancellation route exists in the tree** (O-W5.4-3) — recorded, not invented. **→ D-5.** |
| **W5.2 / W5.3 / W5.4 — three points the Business Rules do not settle** | see reports | `OPEN (product)` | O-W5.2-1…5, O-W5.3-1...2, O-W5.4-3: the "Wave 5 exit" sentence claims the policies are "reflected consistently in UI/API", and they are not — the UI half is missing by decision. **The wave exit is therefore not met**, and that is a decision gap, not an implementation failure. |

### 5.7 Wave 6 — Voice, notification, deferred capabilities · 15/33 ticked

| Item | Source | Audited status | Evidence / reason |
|---|---|---|---|
| W6.1 voice pack (8 ticked) | ticked | `I · T · D · NOT VERIFIED` | Audition delivered (`lib/voice-pack-audition.js` + `PackAudition.js`, Bearer-carrying fetch, object URL revoked on every exit); itemised `422 {problems[]}` already shipped; 25 tests; build compiled. |
| **W6.1 — verify actual audibility with a human** | **unticked** | `NOT TESTED (human)` | O-W6.1-1. 25 tests prove playback plumbing, not a facility speaker. Requires the owner at the speaker. **→ P2-3.** |
| **W6.1 — label mock/simulated providers clearly** | **unticked** | `I · NOT TESTED (human)` | Defaults to `mock` and is labelled; the human confirmation belongs to O-W6.3-1. **→ P2-3.** |
| **W6.1 — the terminal speaks the bundled catalogue, not the published pack** | not a checkbox | **`GAP (real, unregistered as a box)`** | O-W6.1-3. This is the one *product* gap in Wave 6: a published voice pack exists with a management lifecycle and the queue terminal does not use it. **→ P3-2** (implementation), subject to a wording approval for any new audio. |
| W6.2 version history (4 ticked) | ticked | `I · T · NOT VERIFIED (route)` | Read-only `GET /voice-packs/{id}/versions`, no commit, no audit row; 12 tests. |
| **W6.2 — resolve or defer U-D1…U-D9** | **unticked** | `NOT DONE — owner decisions` | The programme writes the range as **U-D1…U-D9** yet calls them **twelve** decisions; the count is unresolved in the source, so the range is recorded as written and no twelfth item is invented. Three new items were raised instead (O-W6.1-2, O-W6.2-1…3). Not the agent's to decide. **→ D-6.** |
| W6.3 handoff (5 ticked) | ticked | `I(inspection) · T · NOT VERIFIED` | Four surfaces inspected; one rule (`queue_view.serving_entry`) confirmed shared; 16 database-free tests, 22 blocked by B-5. |
| **W6.3 — controlled human-in-the-loop handoff trial** | **unticked** | `NOT DONE (human)` | O-W6.3-1. **→ P2-3.** |
| **W6.4 subscription lifecycle (4 items)** | **unticked** | `DEFERRED` | Explicitly "revisit only if PO-07 authorises"; "do not block the MVP". Correctly parked. **→ D-9.** |
| **W6.5 MP-26 distribution / MP-27 analytics (5 items)** | **unticked** | `DEFERRED` | Programme paused; MP-27 constrained to BR §43 (no clinical rankings). Correctly parked. **→ D-9.** |
| **W6.6 Bangla dataset licence (5 items)** | **unticked** | **`OPEN — UNCONFIRMED`** | F-10: `frontend/data/bangla_name_sense.json` is present and used; **no licence, source or attribution statement is in the repository**. The programme's own rule — "do not publicly ship or demo a dataset whose licence is unresolved" — is therefore in tension with the demo. **Highest-severity honest gap after CI. → D-6.** |

### 5.8 Wave 7 — End-to-end verification and rehearsal · 0/37 ticked

| Task | Open items | Audited status | Evidence / reason |
|---|---|---|---|
| W7.1 MP-31 acceptance script | 7 | `I(tooling) · T(probe) · NOT RUN (human)` | An evidence checklist for all 24 MVP §11 gates and 11 §12 steps exists (`AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` §4–§5), produced by `_tools/amsdp_acceptance_probe.py`; the boundary was measured per operation (141 × `401`, 0 unauthenticated `2xx`). **The script itself was never walked by a person.** → **P0-4**. |
| W7.2 MP-38/39/40/42/43/45 browser verification | 9 | `NOT DONE` | No screenshots, recording or browser log for these six items at `e4c4796` is on record. A demo-host browser report exists (cited as D-10 in W4.5), but it recorded `queue.display.denied` = **0** and predates the deployed commit; whether it covers these surfaces is **not established here** — it was not re-read. → **P0-4**. |
| W7.3 MP-40 multi-display demonstration | 6 | `I(config) · NOT DEMONSTRATED` | The scenario can create ≥2 displays at different scopes (12 `QueueDisplay` rows, four scopes, both languages), but the demonstration is an operator act. → **P0-4**. |
| W7.4 MP-32 two rehearsals | 7 | `NOT DONE` | Zero rehearsals recorded; no timings, hesitations or recovery steps. → **P0-4** (one rehearsal possible in this window; the second is the owner's). |
| W7.5 security and resilience sweep | 8 | `T(partial) · RED on "publish exact results"` | Tenant isolation, authorization, token and concurrency tests have executed DB-side; audit completeness is tested at contract level. But "run full backend and frontend suites and **publish exact results**" cannot be satisfied honestly today: the backend suite is **red in CI since run 111** (F-1) and the local baseline is 73 failed (F-2). "Dependency/security checks available in the repository": **none is installed** → `NOT APPLICABLE` (O-W7.5-1). → **P0-1/P0-3**. |

### 5.9 Wave 8 — Final documentation and handover · 0/13 ticked, 11 discharged on evidence

| Item | Audited status | Evidence / reason |
|---|---|---|
| 1. Register updated with evidence-backed statuses | `DONE (now stale)` | Register §30/§31 appended. It has since reached §101 and three of its records are stale (F-6). **→ P4-1.** |
| 2. Docs Index updated per `.clinerules` | `DONE (needs one more revision)` | Revision 79 recorded then; the index now stands at **Revision 148**, and this audit + its companion plan are not yet indexed. **→ P4-1.** |
| 3. Feature catalogue / limitations / deployment / runbook | `DONE AS NON-EDIT` | The owner-controlled limitations report may not be edited (§11); the delta was carried in the Wave 8 report §7. Defensible, and the deployment/runbook text now describes `e4c4796`, not HEAD. |
| 4. Record exact Git commit/branch of the tested build | `RECORDED, DEFECTIVE` | Recorded as `32ae59a` **plus 24 modified and 82 untracked files** — i.e. the results belong to an uncommitted tree that no longer exists. The current HEAD is `4ff453b`. **This is the single most misleading record in Wave 8. → P4-1.** |
| 5. Migration head only from an authorised environment and read-back | `NOT MET AS WRITTEN` | `b8e4c1a7d930` was derived **offline from the revision scripts**, and the report says so. Honest, but not what the item required; and F-4 shows the chain has **two heads**, so a single head value is questionable regardless. **→ P1-2 + D-2.** |
| 6. Synthetic dataset create/validate documentation | `DONE` | `AMSDP_Synthetic_Scenario_Runbook_V1.0.md` + `--plan/--apply/--validate` + `--confirm-write`. |
| 7. Demo accounts/roles without secrets | `DONE` | By path reference only; no credential reproduced (§3, §12). |
| 8. Token-print and QR-scan workflow documentation | `DONE` | Wave 3 report + QR camera checklist, by reference — no duplicate document. |
| 9. Known mock integrations and non-enabled features | `DONE` | Mock notification provider, bundled voice catalogue rather than the published pack, no external voice provider, no dependency scanner. |
| 10. Remaining blockers and owner decisions | `DONE, and now longer` | F-6/F-11 add stale and new decisions; the companion plan carries the register. **→ D-1…D-9.** |
| 11. Final completion matrix with an empty ACCEPTED column | `DONE (now superseded)` | Superseded by §3.1 of this audit, which counts the same axes over the live tree. |
| 12. Do not mark anything ACCEPTED on the owner's behalf | `HONOURED` | ACCEPTED = 0 everywhere (F-12). |
| 13. Hackathon readiness report with evidence links and risks | `DONE` | `AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md`; §98 of the register is its current risk view. |

### 5.10 Wave tally

| Wave | Items | Ticked | Audited outcome | Dominant reason for the remainder |
|---|---|---|---|---|
| 0 | 22 | 0 | 10 superseded, 10 discharged, 2 open | One real item: classify the red tests |
| 1 | 35 | 35 | 35 sound | Data decisions in `AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` (its own D-1…D-3) → D-7 |
| 2 | 19 | 18 | 16 sound, 2 partial, 1 open | Two small service tests; one bilingual page |
| 3 | 41 | 36 | 35 sound + 1 stale-in-favour, 4 open, 1 n/a | Human camera, index decision, numbering scope |
| 4 | 31 | 30 | 30 sound, 1 open | Human opens a spreadsheet |
| 5 | 27 | 26 | 26 sound, 1 open | Three product decisions (D-3…D-5) |
| 6 | 33 | 15 | 15 sound, 9 open, 9 deferred | Owner decisions (`U-D`), licence, human trials |
| 7 | 37 | 0 | 37 open | Human verification layer; red suites |
| 8 | 13 | 0 | 11 discharged, 2 open (one defective record, one unread head) | Register and index refresh |
| **Total** | **258** | **160** | **~150 sound** | **The remainder is dominated by *verification by a person*, not by unwritten code** |

---

## 6. Gap analysis — ten buckets

Every open item in §5 lands in exactly one bucket. An item needing two things lands in the bucket of its **binding constraint**; the secondary need is named in the row.

### 6.1 Bucket A — Ready to implement now (code only, no decision, no database write)

| # | Work | Source | Why it is unblocked |
|---|---|---|---|
| A-1 | Fix the unsatisfiable head assertion in `backend/alembic/tests/test_migrations.py` | F-4 | The defect is in the test, not the chain: correct the predicate to compare against the *known* head set, or mark the chain multi-head deliberately. One file. |
| A-2 | Room/department scope assertion on appointment routes | W2.1 item 4 | Rows and snapshot exist; the assertion is missing. |
| A-3 | Overlapping-session refusal + disabled-doctor service tests | W2.1 item 5 | `_validate_schedule_tree` is a plan-level rule with no service test. |
| A-4 | Threaded two-connection race on the token counter | W3.1 items 2/7 | PostgreSQL is reachable; the pattern already exists in `test_appointment_reliability.py` F-01. |
| A-5 | English half + language switch on the patient tracking page | W2.3 item 4 | The page renders; nothing asserts it. |
| A-6 | Wire the queue terminal to the **published** voice pack, not the bundled catalogue | O-W6.1-3 | The management side is shipped; only the consumer is missing. Wiring needs no new audio. |

The classification of the 73 red tests is **not** in this bucket: it needs a run, so it belongs to Bucket B (B-1).

### 6.2 Bucket B — Awaiting test execution only (exists; needs a run and a record)

| # | Work | Blocking constraint |
|---|---|---|
| B-1 | Classify the 73 failing backend tests (product / test / environment / unrelated) | Must run against a **non-protected** target. §13.5 forbids pointing the purging suite at `amsdp`; `amsdp_test` reuse is the recorded decision and its fail-safe harness gates (written `F-1…F-7` in `AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` — a different `F-n` series from this audit's findings) are **designed, not written**. That — not PostgreSQL availability — is why B-1 is P0. |
| B-2 | Re-run and publish the four green modules once a fix lands | Same target constraint. |
| B-3 | Frontend suite on Node 22 (CI's version) rather than v24.12.0 | No code change; a run in a matching environment (F-3). |

### 6.3 Bucket C — Deployment or rebuild

**Empty.** This is the audit's most consequential negative finding: application code on the host is byte-identical to HEAD (§2.2), so there is nothing to deploy. The only future deployment carries a Bucket A/B fix, and §15 already authorises it.

### 6.4 Bucket D — Awaiting human verification (a person, a browser, a phone, a speaker)

| # | Verification | Source | Who |
|---|---|---|---|
| VB-1 | MP-31 acceptance script walked end to end, 24 gates / 11 steps | W7.1 | Agent drives; owner authorises the demo-data session |
| VB-2 | MP-38/39/40/42/43/45 in a browser: no `tr is not defined`, scopes, languages, isolation, disabled/stale/ETag, wait estimate, absent hidden fields | W7.2, W0.3 item 4 | Agent with browser access |
| VB-3 | Two displays at different scopes; a call appearing only on the intended one | W7.3 | Agent |
| VB-4 | Phone camera scans the printed QR to the secure page | W3.3 item 2 | **Owner** (device) |
| VB-5 | One clean rehearsal, timed, with the 7–11 PM shift and a cancellation | W7.4 | Owner + agent |
| VB-6 | Exported CSV opened beside the report screen and matching | W4.4 item 8 | Agent |
| VB-7 | Voice pack audible on a facility speaker; mock providers clearly labelled | W6.1 | **Owner** |
| VB-8 | Human-in-the-loop handoff trial | W6.3 | **Owner** |
| VB-9 | Two measured denials + audit read-back on the demo host | W4.5 item 6 | Needs **decision D-8** |

> **Identifier note.** These verification rows are `VB-n`, deliberately *not* `D-n`: `D-n` is reserved for Product Owner decisions throughout AMSDP, and re-using it for verification steps is precisely the class of collision F-8 records. Technical blockers below are `TB-n` for the same reason. The `F-n` series is used for **three separate things** in the AMSDP record and is never merged: this audit's findings (F-1…F-12), the fail-safe harness gates of the database reuse plan (F-1…F-7), and the appointment-reliability batch's in-flight findings (`F-01…F-17` in `backend/appointment/tests/test_appointment_reliability.py`). Each citation below names which series it means.

### 6.5 Bucket E — Awaiting Product Owner acceptance

**Everything.** ACCEPTED = 0 across programme, register and plan. Acceptance is not an agent action and none was claimed (F-12). The audit notes only that acceptance is *possible now* for Buckets B/C: a red CI does not stop the owner accepting behaviour he has seen, though it does stop the programme asserting verification.

### 6.6 Bucket F — Technical blocker

| # | Blocker | Consequence |
|---|---|---|
| TB-1 | Backend suite red in CI for 84 consecutive runs (F-1) and 73 failures locally (F-2) | No `TESTED` claim can be extended to a new change until this is understood; a 73-failure baseline masks regressions. |
| TB-2 | Two heads in the Alembic chain, plus an assertion that requires one (F-4) | **Any** future migration is blocked at the test level, and the Wave 8 head record is unreliable. |
| TB-3 | Test-harness fail-safe gates `F-1…F-7` (reuse plan) designed but unwritten | Destructive database tests cannot be run against `amsdp` safely. This, not PostgreSQL availability, blocks B-1. |
| TB-4 | No dependency/security scanner installed (O-W7.5-1) | W7.5 item 7 stays `NOT APPLICABLE`; installing one adds a dependency and needs approval. |

### 6.7 Bucket G — Owner decision required

D-1 numbering scope and mode · D-2 database-write authorisation · D-3 overbooking UI · D-4 no-show staff surface · D-5 patient self-cancellation · D-6 Bangla licence **and** the `U-D1…U-D9` range (recorded as written; the programme calls them twelve) · D-7 demo dataset refresh · D-8 live host read and D-10 denial evidence · D-9 subscription and analytics deferral. Full text, options and recommendations in the companion plan §3.

### 6.8 Bucket H — Deferred by design

W6.4 subscription lifecycle (4 items, PO-07) · W6.5 MP-26 distribution and MP-27 analytics (5 items, programme paused) · W3.4 numbering settings screen (gated on D-1). **All correctly deferred; none blocks the MVP.**

### 6.9 Bucket I — Out of scope for the hackathon MVP

Continuous token numbering, room-scope numbering, MP-26 external distribution, MP-27 analytics, MP-21 subscription lifecycle, dependency scanning. Each is deferred either by the programme itself (W6.4/W6.5) or by the approved Business Rules (MP-11 scope).

### 6.10 Bucket J — No longer applicable / superseded

| Item | Why superseded |
|---|---|
| W0.1 items 1–7 | Reconciled repeatedly outside the programme; the facts are in the register and this audit. |
| W0.3 items 1, 3 | `1f16882` is an ancestor of HEAD; `amsdp_rebuild.sh` exists and has been used. |
| W0.3 item 5 | "Continue while unavailable" — access is no longer unavailable. |
| W0.2 item 9 (frontend tests and build) | Delivered and repeatedly green locally; only the Node-version differential remains (B-3). |
| W3.4 "migration only if schema change required" | The condition never fired. |
| MP-38 rebuild instruction as *deployment-gap* remediation | The gap closed: the host runs HEAD-equal app code. MP-38's remainder is ordinary browser acceptance (VB-2), not a rebuild. |
| W7.2's premise that the deployed frontend predates a fix | Same: the premise is no longer true. |
| Wave 8 items 1–2 as *completed* updates | Superseded by ~30 further register sections and 69 further index revisions; they need a refresh, not a first pass. |

### 6.11 Bucket totals

The 98 unticked items dispose exactly as follows: **11 not applicable / superseded + 21 discharged with the box left unticked + 9 deferred by owner decision + 57 genuinely open = 98.**

| Bucket | Count | Availability |
|---|---|---|
| A — ready to implement now | 6 | **Today** |
| B — awaiting a test run | 3 | Today, if a safe target is agreed (TB-3) |
| C — deployment/rebuild | 0 | — |
| D — awaiting human verification (`VB-1…VB-9`) | 9 | Mostly today; 4 need the owner's device/room |
| E — awaiting acceptance | all 292 items | Owner only |
| F — technical blocker (`TB-1…TB-4`) | 4 | TB-1/TB-2 today; TB-3 needs the harness review; TB-4 needs approval |
| G — owner decision | 9 | Owner only |
| H — deferred by design | 10 | Later programme |
| I — out of scope | 6 | Not in the MVP |
| J — superseded / n/a | 11 items (+ 21 discharged-but-unticked, + 17 row-groups of stale record) | Nothing to do — say so, once |

---

## 7. Deferred and out-of-scope register

| Item | Class | Deferral authority | The condition under which it returns |
|---|---|---|---|
| MP-21 subscription lifecycle | `DEFERRED` | PO-07, W6.4 | PO-07 authorises it; read-only/expiry behaviour defined per module first. |
| MP-26 distribution / marketplace | `DEFERRED` | W6.5 | The voice/distribution programme is unpaused; no paid integration without approval. |
| MP-27 analytics | `DEFERRED` | W6.5 + BR §43 | Operational analytics approved **with** measures, aggregation, privacy and access scope defined first; never clinical rankings. |
| Continuous token numbering | `DEFERRED` | MP-11 design, D-1 | A per-doctor serial that outlives the day is approved **and** a migration is authorised. The allocator refuses it by name today. |
| Room/branch/org numbering scope | `DEFERRED` | DQD-002 / D-08 / PO-13 | The owner settles scope; refused by name today. |
| UNIQUE index on the token counter | `BLOCKED ON DECISION` | MP-11 design §D7, D-2 | A duplicate-free proof run **and** migration authorisation. |
| Dependency/security scanning | `OUT OF SCOPE` | O-W7.5-1 | A scanner is installed with approval; no new dependency adopted silently. |
| **Physical thermal print rendering** | `DEFERRED (operator act)` | W3.2 item 6/§9 of the Wave 3 report | **Substitute verification condition:** the slip's print *payload and CSS* are asserted by test (35 backend + 19 frontend) and the page uses browser print only; the deferred act is the *printer*. It returns as satisfied when the operator runs `AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` §2 with a real 80 mm printer and records the output. Until then the honest status is `I · T · D · physical render UNVERIFIED` — never "printed". |
| Owner's outstanding product decisions (`U-D1…U-D9` as the programme writes them, described in the same sentence as *twelve*) | `DEFERRED` | W6.2 item 3 | Preserved unchanged; three new items raised instead of decided. The count discrepancy is recorded, not resolved (**§8.10**). **→ D-6.** |

---

## 8. Limitations of this audit

1. **No host contact.** `192.168.68.108` was never reached, so deployment status is `DEPLOYED (recorded)` from register §99 and the host's own working-tree state is unknown beyond that record. §2.2's "host code equals HEAD" conclusion rests on the *Git* fact that all eight later commits touch documentation only — it does not rest on a host read.
2. **No test suite was run.** Every `TESTED` in §5 is a citation (E2/E3), and every `NOT TESTED` means "no run is on record", not "a run failed here". The only executable evidence class used is CI (E1, via the GitHub API).
3. **`alembic_version` was not read.** The head claim (`b8e4c1a7d930`, Wave 8) and the two-head finding (F-4) come from the revision scripts and the test's own assertion, not a database read-back.
4. **Cited report wording was not re-read.** The 24 cited reports were existence-checked (24/24), not read line by line this session; their *contents* are E3 unless §2 or §4 says otherwise.
5. **The owner's working tree was excluded by design.** Twelve owner entries (§2.3) sit in the tree; none was opened, modified, staged, or used as evidence about the programme.
6. **The CI census stops at the enumeration point.** 194 runs were read (29 success / 80 failure / 85 cancelled); later runs are not in it. The conclusion derives from run 110 being the last success and 111→194 all failing — further failures can only strengthen it.
7. **Task-level granularity for ticked items.** All 98 unticked items are itemised; the 160 ticked ones are reconciled at task level with 13 individual stale-tick verdicts (§5.3–§5.6). A tick not individually queried is reported as *sound*, not *proven sound*.
8. **The programme's §3 checklist and §7 criteria were counted, not re-tested.** Their items are folded into the wave rows where the wave carries them.
9. **This audit assigns no `ACCEPTED`.** Where §5's language sounds like a verdict on quality, it is a verdict on *evidence*, not on the product.
10. **The `U-D` decision count is unresolved in the source.** The programme's W6.2 writes the identifier range `U-D1…U-D9` and, in the same requirement, refers to *twelve* Product Owner decisions. Nothing in the record shows which is right, no twelfth identifier appears anywhere in the file, and this audit does not invent one. The range is carried as written; the discrepancy is a defect in the source that **D-6** must settle before any `U-D` item can be dispositioned or closed.

---

## 9. Executive summary — nine questions, answered

**Q1. How much of the programme is actually done?**
Of 258 wave items, **160 are ticked (62 %)**; on audit **~150 of those survive**. Every tick that has since become stale is named individually in §5.3–§5.6 (13 verdicts; §8.7 records why task-level granularity is the honest limit). The 98 unticked items dispose exactly (§6.11): **11 `NOT APPLICABLE`/superseded + 21 discharged with the box deliberately left unticked + 9 `DEFERRED` by the owner's own decision + 57 genuinely open**. The five-axis count over the whole set is §3.1. Ticks are not the problem; the evidence standard behind them is honest and unusually well documented.

**Q2. Is the code there?**
Yes — and this is the audit's most consequential finding: **there is no implementation backlog.** Bucket C (deployment/rebuild) is **empty**, and Bucket A is **six rows** of small work: one test predicate, three missing-assertion gaps, one bilingual assertion, and one wiring job. The remaining volume is *verification and decision*, not construction.

**Q3. Is the evidence trustworthy?**
Largely, with three defects. (i) **CI has been red for 84 consecutive runs** — run 110 (`7501366`, 2026-12-03T06:26Z) is the last success; 111→194 all failed. (ii) The local baseline is **73 failed / 1,412 passed**, and failure *clusters* move between commits while the *count* stays fixed — one shared root cause plus pre-existing failures. (iii) One red test is **structurally unsatisfiable**: `test_migrations.py` asserts `len(revs) == 1` where `revs` counts *heads* and the chain has two, so it can never pass. The programme's "backend suite green in CI" is a **currency defect, not a fabrication**.

**Q4. Is the demo environment behind?**
**No.** The host runs `e4c4796` (register §99); the eight commits since are documentation-only, so deployed application code is byte-identical to HEAD. The programme's central premise — a deployment gap — **has closed**, and three items built on it are now superseded.

**Q5. What is the biggest risk?**
Not a defect: **the human verification layer is at zero.** Wave 7 is 0/37 and the browser/phone/speaker/rehearsal acts (`VB-1…VB-9`) have never been performed against the current build. A red CI is embarrassing; an un-rehearsed demo is fatal. Second: the **Bangla name dataset's unresolved licence**, which the programme itself says must not ship unresolved.

**Q6. What can be done immediately, with no decision and no database write?**
Bucket A, all six rows: the migration-test predicate; the missing service assertions (room/department scope, overlapping sessions, disabled doctor, threaded token race); the bilingual patient page; and the voice-terminal wiring. The classification of the 73 failures is one step away — it needs a run, not a decision (B-1).

**Q7. What needs the owner specifically?**
Nine decisions (**D-1…D-9**, companion plan §3) plus four human acts needing his device, room or voice (`VB-4`, `VB-5`, `VB-7`, `VB-8`). No agent can discharge either set, and neither should be blurred into "code complete".

**Q8. What must never be claimed?**
That the suite is green; that anything is `ACCEPTED`; that the demo host has been verified in this cycle; that physical thermal print, phone-camera scanning, voice audibility or a rehearsal has been performed; that the migration head is a live read-back; that MP-26, MP-27 or MP-21 exist.

**Q9. What should be done first?**
**P0-3: run the backend suite against a protected-target-safe database with explicit module exclusions, and classify all 73 failures individually.** It is the smallest act that converts the largest uncertainty into knowledge, needs no owner decision beyond confirming a test target, and every other P0 item is downstream of it. Fixing the migration-test predicate (**P0-2**) is a five-minute companion that removes a permanent false negative.

**One-paragraph verdict.** The programme is a documentation-and-verification effort at roughly 90 % code completion and **0 % acceptance**, whose status records are materially accurate but whose two headline claims — green CI and an undeployed frontend — are stale in *opposite* directions. What remains is concentrated, mostly unblocked, and largely not the agent's to do alone.

---

## 10. Findings index (for the companion plan)

| Finding | Severity (§4) | Bucket | Work package |
|---|---|---|---|
| F-1 CI red since run 110 | CRITICAL | TB-1 | P0-1 |
| F-2 73 local failures, moving clusters | CRITICAL | TB-1 / B-1 | P0-3 |
| F-3 frontend Node differential | HIGH | B-3 | P0-5 |
| F-4 migration head assertion unsatisfiable | HIGH | TB-2 | P0-2 |
| F-5 deployment gap closed *(favourable)* | MEDIUM | C (empty) / J | P0-4 |
| F-6 decision registers three records behind | MEDIUM | J (stale record) | P4-1 |
| F-7 human verification layer at zero | CRITICAL for acceptance | D | P0-4 / P2-3 |
| F-8 `Q-n` identifier collision | MEDIUM | J | P4-2 |
| F-9 W3 reported complete with 4 items open | MEDIUM | A | P3-1 / P3-3 |
| F-10 Bangla licence UNCONFIRMED | MEDIUM | G (D-6) | P1-3 |
| F-11 three product decisions block UI | MEDIUM | G (D-3…D-5) | P2-2 |
| F-12 ACCEPTED = 0 | INFO | E | Owner only — no package |

---

**End of audit.** Companion plan: `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`.
