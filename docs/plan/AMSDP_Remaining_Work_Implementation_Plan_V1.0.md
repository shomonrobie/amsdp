# AMSDP — Remaining Work Implementation Plan

**Version:** 1.0
**Prepared:** 2026-12-07
**Repository:** `E:\amsdp`, branch `hackathon-mvp`, HEAD `4ff453b`
**Companion audit:** `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`
**Subject:** the 884-line `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`
**Nature:** planning document. It authorises nothing, decides nothing and changes no code. No file outside `docs/audit/` and `docs/plan/` was written in producing it.

---

## 1. How this plan is derived, and what it is not

The audit found the programme's *code* work essentially complete and its *verification* work essentially undone. This plan therefore orders work by **what unblocks knowledge**, not by feature value — there is no feature backlog to order.

It is **not** a replacement for the programme. The programme's waves remain the map of the product; this plan is the sequence for the **57** genuinely open items, the 11 not-applicable ones said once, and the 9 owner decisions gathered in one place.

### 1.1 Priority definitions

| Priority | Meaning | Who can start it |
|---|---|---|
| **P0** | Blocks every other claim. Until these are done, no status above `IMPLEMENTED` can be extended to anything new. | Agent, except where marked |
| **P1** | Removes a structural blocker or an honesty risk that survives P0. | Agent, after its gate |
| **P2** | Requires the Product Owner (decision or physical presence). | Owner |
| **P3** | Real product/verification work, safe to do any time after P0. | Agent |
| **P4** | Bookkeeping: the records must match reality before handover. | Agent |

### 1.2 Fields used for every work package

`Objective` · `Scope` · `Prerequisites` · `Sequence` (parallel / sequential) · `Database impact` · `Verification` · `Approval gate` · `Done when` · `Programme items closed`.

### 1.3 Standing constraints (they apply to every package below)

- **`.clinerules` §13.5** — `amsdp` and `amsdp_demo` are the development/demo databases of record, not scratch. The backend suite purges fixed test organisations; it must run against a **dedicated test database** (`amsdp_test`), never against `amsdp`.
- **`.clinerules` §15** — routine application deployment needs no further approval; **no migration, seed, reset or volume operation is covered by it**.
- **`.clinerules` §3, §12** — no secret is quoted into any report, log, commit or reply, including the DSNs used below (redact the password).
- **No `ACCEPTED` status is assigned by this plan.** Only the Product Owner accepts.

---

## 2. Work packages

### P0-1 · Diagnose why CI has been red for 84 runs

| Field | Value |
|---|---|
| **Objective** | Establish the *first* failing step per workflow and the failure clusters that move between commits, so "red" becomes a named cause rather than a colour. |
| **Scope** | Read-only. GitHub Actions logs for runs 111–120 and the head of the current failing run; `git log` around `7501366`. No code change. |
| **Prerequisites** | None. |
| **Sequence** | **Parallel** with P0-2 and P0-5. |
| **Database impact** | None — CI logs only. |
| **Verification** | A short written finding: per-workflow first failing step, error signature, and whether it is one root cause or several. Recorded in `docs/testing/`. |
| **Approval gate** | None (read-only). |
| **Done when** | The failure is attributable to a named cause with a log excerpt, or the report states plainly that the logs are unavailable. |
| **Closes** | F-1; supports W7.5 item 8. |

### P0-2 · Fix the structurally unsatisfiable migration-head assertion

| Field | Value |
|---|---|
| **Objective** | Stop `backend/alembic/tests/test_migrations.py` asserting `len(revs) == 1` when `revs` is a set of **heads** and the chain has two. A permanent false negative masks real migration defects. |
| **Scope** | One test file. The assertion becomes either (a) a comparison against the **known head set**, asserted explicitly as `{head_a, head_b}` with a comment naming the merge obligation, or (b) a deliberate multi-head allowance with an explicit `xfail`/marker documenting why. **No migration is written, merged or edited.** |
| **Prerequisites** | Read the chain in `backend/alembic/versions/` and confirm which two revisions are heads. |
| **Sequence** | **Parallel** with P0-1 and P0-5. |
| **Database impact** | None — the test reads revision scripts, not a live database. |
| **Verification** | The module passes; and a negative control (temporarily asserting `len(revs) == 3`) fails, proving the assertion is live. Restore byte-identically. |
| **Approval gate** | None for the test fix. **A merge of the two heads is a migration act and needs decision D-2.** |
| **Done when** | The module is green and the multi-head fact is documented in the test's own comment. |
| **Closes** | audit **F-4**; the false half of Wave 8 item 5. |

### P0-3 · Classify the 73 backend failures, one by one

| Field | Value |
|---|---|
| **Objective** | Convert "73 failed / 1,412 passed" into a per-test verdict: product defect, harness artefact, environment differential, or known-and-accepted. This is the single highest-value act in the plan. |
| **Scope** | Run the backend suite against **`amsdp_test`**, with an explicit exclusion list for modules whose purge behaviour is unverified, and produce a table: test id → verdict → evidence line. No production code change here. |
| **Prerequisites** | **D-2** acknowledged (test-target confirmation); the target is `amsdp_test`, not `amsdp`; DSN password redacted in every artefact. |
| **Sequence** | **Blocked until D-2.** Then **sequential before** P3-1, P3-2 and P4-1 — their verdicts depend on it. |
| **Database impact** | **Writes.** Creates and purges fixed test organisations in `amsdp_test` only. No migration, no schema change. |
| **Verification** | The classification table plus the raw run summary; a re-run at HEAD shows the same counts. |
| **Approval gate** | **D-2.** |
| **Done when** | Every one of the 73 has a verdict, and the verdicts reconcile to 73. |
| **Closes** | W0.2 item 10; F-2; bucket B-1. |

### P0-4 · First browser acceptance pass against the current build

| Field | Value |
|---|---|
| **Objective** | Wave 7 is 0/37. Nothing in the programme has ever been looked at in a browser on the current build. |
| **Scope** | An agent-driven pass over the five persona entry points with a written checklist of what was **observed**, not inferred; the four owner-only acts stay with the owner (P2-3). |
| **Prerequisites** | A running frontend; credentials that are **never quoted** (§3/§12). |
| **Sequence** | **Parallel** with P0-1/P0-2/P0-5; **must precede** P4-1's status rewrite. |
| **Database impact** | Reads business records; creates none. Any write observed is recorded. |
| **Verification** | A per-screen walked/not-walked table with textual observations; every claim tied to a screen. |
| **Approval gate** | None beyond credential use; **no business record may be created or changed** for it. |
| **Done when** | Each of `VB-1`, `VB-2`, `VB-3`, `VB-6`, `VB-9` is performed-and-recorded or explicitly listed as not performed (`VB-9` only once **D-8** authorises it). |
| **Closes** | W7.1, W7.2, W7.3 (agent-checkable halves); F-7. |

### P0-5 · Reproduce the frontend build on the declared Node version

| Field | Value |
|---|---|
| **Objective** | The documented frontend evidence was produced on Node 22; the workstation is on v24.12.0. Establish whether the frontend suite and build are green on the **declared** version and record the differential. |
| **Scope** | Frontend test/build only. No dependency upgrades; no lockfile churn unless the differential forces it (that would be its own package). |
| **Prerequisites** | Node 22 available alongside v24 (version manager or container). |
| **Sequence** | **Parallel.** |
| **Database impact** | None. |
| **Verification** | Both runs recorded — v24 result and Node 22 result — with pass/fail counts and the build exit code. |
| **Approval gate** | None. |
| **Done when** | The differential is stated as a fact in one table, with the version string on each row. |
| **Closes** | audit **F-3**; bucket B-3; W7.3's frontend half. |

---

### P1-1 · Write the fail-safe test harness gates `F-1…F-7` (reuse plan)

| Field | Value |
|---|---|
| **Objective** | The 2026-11-29 reuse decision is conditional on gates that do not exist. Until they do, every suite run depends on a human remembering not to point it at `amsdp`. |
| **Scope** | Environment guard refusing a destructive run against a protected database; protected-organisation list; run lock; loud banner naming the target. Code only — no database act. |
| **Prerequisites** | P0-3's classification, to know which modules purge. |
| **Sequence** | **After P0-3**; parallel with P1-2 and P1-3. |
| **Database impact** | None. |
| **Verification** | A deliberate attempt to point the harness at a protected target is **refused**, and the refusal is logged. |
| **Approval gate** | None for writing the guard; **D-2 remains the gate for any run against a protected target**. |
| **Done when** | The guard refuses, demonstrably. |
| **Closes** | Bucket **TB-3** (audit §6.6). |

### P1-2 · Read the migration state on the host (read-only)

| Field | Value |
|---|---|
| **Objective** | Wave 8's head claim and audit **F-4**'s two-head finding are both unverified here. One read-only query settles the live state. |
| **Scope** | `select version_num from alembic_version;` on the host, plus `docker compose ps`. Read-only over the established SSH access. |
| **Prerequisites** | None. |
| **Sequence** | **Parallel** with P1-1 and P1-3. |
| **Database impact** | **Read-only.** No DDL, no DML. |
| **Verification** | The returned value recorded verbatim; if it names one head while the scripts hold two, that discrepancy is itself a finding. |
| **Approval gate** | None (read-only), but it must not be bundled with a deployment. |
| **Done when** | The live revision is quoted in a report, or the read failed and that is stated. |
| **Closes** | The read-back half of Wave 8 item 5. |

### P1-3 · Resolve the Bangla name-dataset licence

| Field | Value |
|---|---|
| **Objective** | The programme says the dataset must not ship with an unresolved licence. It is currently `UNCONFIRMED`. |
| **Scope** | Identify the data's provenance, determine its licence or its absence, and state the options: keep with attribution, replace with owner-authored data, or remove the feature. Analysis only. |
| **Prerequisites** | None. |
| **Sequence** | **Parallel**; the outcome is needed before any demo shows the feature. |
| **Database impact** | None. |
| **Verification** | A written provenance record: origin, licence, evidence for the claim. |
| **Approval gate** | **D-6.** |
| **Done when** | D-6 is answerable in one line with a citation. |
| **Closes** | F-10; W6.5 (5 items). |

---

### P2-1 · Obtain the nine owner decisions

| Field | Value |
|---|---|
| **Objective** | Unblock everything that is waiting on a person rather than a machine. The register is §3 of this plan. |
| **Scope** | Presentation of D-1…D-9 with the evidence each needs; recording the answers; propagating them into the programme and the register. |
| **Prerequisites** | P1-3 for D-6. |
| **Sequence** | **Sequential gate** for P2-2, P3-3, P2-4. |
| **Database impact** | None to ask; **each answer may authorise its own act, which then needs its own gate**. |
| **Verification** | Each decision recorded as an owner statement with date, in a document under `docs/plan/` or `docs/product/` as appropriate. |
| **Approval gate** | It *is* the gate. |
| **Done when** | D-1…D-9 each have a dated answer or an explicit "not yet". |
| **Closes** | Bucket G. |

### P2-2 · Apply the three product decisions that block the UI

| Field | Value |
|---|---|
| **Objective** | Three product decisions block UI work: **D-3** overbooking UI, **D-4** the no-show staff surface, **D-5** patient self-cancellation. Until each is answered, the affected screen cannot be finished honestly. |
| **Scope** | Implement exactly what is decided, in the existing components; no restyling beyond the decision. |
| **Prerequisites** | **D-3, D-4, D-5.** |
| **Sequence** | **After P2-1**; parallel with P2-3 and P2-4. |
| **Database impact** | None expected; any persistence question is a schema question — stop and ask if so. |
| **Verification** | The specific screens re-walked after the change, with the decision quoted against each observation. |
| **Approval gate** | D-3/D-4/D-5. |
| **Done when** | Each decision is visible in the product and named in the record. |
| **Closes** | F-11; the W5 open items that depend on the three decisions. |

### P2-3 · Perform the four owner-only human checks

| Field | Value |
|---|---|
| **Objective** | `VB-4`, `VB-5`, `VB-7`, `VB-8` need the owner's phone, room, voice and presence. No agent can substitute. |
| **Scope** | Phone-camera scanning of a printed token; a physical thermal print; voice audibility in the real room; the end-to-end rehearsal. |
| **Prerequisites** | A printed artefact and a speaker in the room. |
| **Sequence** | **After P0-4**; before any acceptance claim. |
| **Database impact** | Normal application behaviour only; no bulk data creation. |
| **Verification** | The owner's own written observation, with date and device. |
| **Approval gate** | **D-7** (demo data) if new records are needed for the rehearsal. |
| **Done when** | Each act is performed and recorded, or recorded as knowingly not performed. |
| **Closes** | W6.1 items 1–2, W6.3; F-7. |

### P2-4 · Decide and apply the demo-data state

| Field | Value |
|---|---|
| **Objective** | The demo needs records the current data may not contain; changing them is a business-data act that is not authorised by any standing rule. |
| **Scope** | Whatever D-7 authorises, and nothing else. |
| **Prerequisites** | **D-7.** |
| **Sequence** | **After P2-1**; before P2-3's rehearsal. |
| **Database impact** | **Writes business data.** Requires explicit approval per act (§15.3). |
| **Verification** | Before/after counts for the affected tables; the audit trail shows exactly the intended writes. |
| **Approval gate** | D-7. |
| **Done when** | The demo data is as decided, with counts reconciled. |
| **Closes** | The demo-readiness half of Wave 7. |

---

### P3-1 · Add the four missing service assertions

| Field | Value |
|---|---|
| **Objective** | Four scope/isolation behaviours are implemented but not proved by any test: room/department scope, overlapping-session rejection, disabled-doctor rejection, and the threaded token race. |
| **Scope** | Add tests only. If a test finds the behaviour missing, that is a product defect and its fix is a **separate** package — do not widen this one. |
| **Prerequisites** | **P0-3** (so a new red is unambiguous), D-2 for the run. |
| **Sequence** | **After P0-3**; the four tests are independent of each other. |
| **Database impact** | Test database only. |
| **Verification** | Each test fails before the assertion exists where a negative control is possible, and passes after; reported per test. |
| **Approval gate** | D-2 (run target). |
| **Done when** | Four named tests exist and run green against `amsdp_test`. |
| **Closes** | Bucket A-1…A-4. |

### P3-2 · Bilingual patient page and voice-terminal wiring

| Field | Value |
|---|---|
| **Objective** | The patient page renders one language where it should render the chosen one; the queue terminal reads the bundled audio catalogue instead of the published voice pack. |
| **Scope** | Two small, independent changes using existing `i18n.js` and the existing voice-pack endpoint. |
| **Prerequisites** | None for the voice wiring. The patient page's *scope* may widen under **D-5** (self-cancellation), so land the bilingual fix first and revisit only what D-5 adds. If the voice pack is empty on the target, wiring alone changes nothing visible — record that plainly. |
| **Sequence** | Independent; **parallel** with everything in P3. |
| **Database impact** | None. |
| **Verification** | Language toggle observed in a browser, both directions; terminal plays a published clip, evidenced by the network request, not by hearing it (hearing is `VB-7`). |
| **Approval gate** | None. |
| **Done when** | Both observed, with the request/response named in the record. |
| **Closes** | Bucket A-5, A-6. |

### P3-3 · The numbering settings screen

| Field | Value |
|---|---|
| **Objective** | The continuous and room-scope numbering modes are supported by the backend and unreachable from the UI. |
| **Scope** | One settings surface listing the modes **as the programme numbers them**, using the programme's own labels so the labels stop diverging. |
| **Prerequisites** | **D-5** (display rule) and **D-1** (whether the UI is in scope at all). |
| **Sequence** | **After P2-1.** |
| **Database impact** | Reads settings; writes only through existing endpoints. |
| **Verification** | Each mode selected, saved, reloaded, and the resulting token series observed. |
| **Approval gate** | D-1, D-5. |
| **Done when** | A token series changes as the selected mode predicts. |
| **Closes** | The numbering-settings open item (W3.4). |

### P4-1 · Reconcile the records with reality

| Field | Value |
|---|---|
| **Objective** | The programme's ledger, the execution register and the docs index currently describe a world that has moved. |
| **Scope** | Update the programme's status ledger to what P0–P3 established; add register entries §102+ for the packages done; add a Docs Index revision. **No historical claim is deleted** — superseded statements are marked superseded, with the date and reason. |
| **Prerequisites** | P0-1…P0-5 complete, so the rewrite is evidence-based. |
| **Sequence** | **Last.** |
| **Database impact** | None. |
| **Verification** | Every changed status line traceable to a finding or a run; `git diff` reviewed for accidental deletions. |
| **Approval gate** | None; **but the programme is an owner-facing document — announce the edit, do not silently rewrite it.** |
| **Done when** | Register, index and programme agree with the audit. |
| **Closes** | audit **F-6**; bucket J's 17 stale row-groups. |

### P4-2 · Adopt the identifier namespacing rule

| Field | Value |
|---|---|
| **Objective** | `F-n`, `Q-n`, `D-n` and `W-n` are all in use with different meanings in different documents; two of them already collided. |
| **Scope** | Publish the rule below and apply it to **new** identifiers only — no retroactive renaming of published records. |
| **Prerequisites** | None. |
| **Sequence** | **Parallel**; cheap and prevents a repeat of audit F-8. |
| **Database impact** | None. |
| **Verification** | The rule appears in the docs index; the next document to use an identifier cites it. |
| **Approval gate** | None. |
| **Done when** | The rule is published and one subsequent document follows it. |
| **Closes** | audit **F-8**. |

---

## 3. Product Owner decision register

Nine decisions, matching audit §6.7. Each states the question, the options, this plan's recommendation, and what approval would authorise — **one approval authorises one act, never its successor** (`.clinerules` §15.3).

### D-1 · Token-numbering scope and mode

**Question:** Are the **continuous** and **room-scope** numbering modes in the hackathon MVP, and if so which is the default?
**Options:** (a) Neither — the daily-per-room series stays the only mode, and the deferred notices stand; (b) continuous only; (c) room-scope only; (d) both, selectable in settings.
**Recommendation:** **(a) for the demo; (c)/(d) recorded as deferred.** MP-11 already scopes them out, and adding a settings surface two days before a demo adds a screen nobody has walked.
**Approval would authorise:** the numbering settings screen (P3-3) and the token-series verification it needs.
**Unblocks:** W3.4 settings screen; Bucket H.

### D-2 · Database-write authorisation for testing and migrations

**Question:** May destructive tests run against **`amsdp_test`**, with an explicit module exclusion list; and may the two Alembic heads be merged?
**Options:** (a) Yes to `amsdp_test` and yes to merging heads; (b) yes to `amsdp_test`, heads left split with the test asserting two; (c) no database writes at all (P0-3 stays unexecuted).
**Recommendation:** **(b) now, (a)'s merge deferred.** A split chain is a wart, not a demo risk; an unclassified 73-failure baseline *is* an evidence risk. Never `amsdp` (`.clinerules` §13.5).
**Approval would authorise:** P0-3, P1-1's negative control, P3-1's runs. The merge, if chosen, is a **separate** act with its own gate.
**Unblocks:** P0-3, P1-1, P3-1.

### D-3 · Overbooking behaviour in the UI

**Question:** When a slot is already taken, does the UI warn-and-allow, warn-and-block, or silently allow?
**Options:** (a) warn and block; (b) warn and allow with reason; (c) no UI signal.
**Recommendation:** **(a)** — it is the only option that cannot be mistaken for a bug on stage, and the backend already rejects what it must.
**Approval would authorise:** the overbooking UI change only.

### D-4 · No-show handling: staff surface

**Question:** Where does staff see and act on a no-show — queue screen, appointment list, both, or neither for the MVP?
**Options:** (a) queue screen only; (b) both; (c) neither (status exists, no surface).
**Recommendation:** **(a)** — one surface, already the operational hub.
**Approval would authorise:** that surface and nothing else.

### D-5 · Patient self-cancellation

**Question:** May a patient cancel from the patient-facing page?
**Options:** (a) no — read-only status page; (b) yes — cancel with a token check; (c) yes — cancel plus reschedule.
**Recommendation:** **(a) for the MVP**, with (b) as the next increment. Self-service mutation adds an unauthenticated write path on the least-tested surface.
**Approval would authorise:** nothing beyond (a)'s read-only page; (b)/(c) would need a fresh gate.

### D-6 · Bangla name-dataset licence, and the `U-D` decision range

**Question:** What is the dataset's licence, and how are the owner's raised user decisions (the programme writes the range **U-D1…U-D9** but calls them *twelve*, so the count is unresolved) to be dispositioned?
**Options:** keep with attribution · replace with owner-authored data · remove the feature. Plus a binary disposition per `U-D` item.
**Recommendation:** **resolve the licence before the demo** (P1-3 gives the evidence); **defer the `U-D` items** except any that change a screen already being walked.
**Approval would authorise:** publishing the dataset, or its removal.

### D-7 · Demo dataset refresh

**Question:** May the demo business records be created, amended or reassigned for rehearsal?
**Options:** (a) no — rehearse on existing data; (b) yes, within a named list of records; (c) full reseed (**not recommended — it is a data-destroying act**).
**Recommendation:** **(b)**, scoped to a written list, so the audit trail shows exactly the intended writes.
**Approval would authorise:** those records only. It does **not** cover the stray Uttara branch (`907face5…`), whose disposition (D-PICK-1) remains separately unapproved.

### D-8 · Live host read and the D-10 denial evidence

**Question:** May the read-only host queries run (P1-2), and may the two MP-46 denials from the browser verification report's D-10 run against the live host?
**Options:** (a) yes to both; (b) read-only queries only; (c) neither.
**Recommendation:** **(a)** — both are read-only in effect, and together they convert the last two "recorded" claims into read facts.
**Approval would authorise:** those reads, and the audit-trail writes that the denial probing necessarily produces.

### D-9 · Subscription and analytics deferral

**Question:** Confirm MP-21 (subscription lifecycle), MP-26 (external distribution) and MP-27 (analytics) stay deferred for the MVP.
**Options:** (a) confirmed deferred; (b) MP-27 only, in scope; (c) all three in scope.
**Recommendation:** **(a).** Each is a programme of its own; none is demoable this week.
**Approval would authorise:** nothing to build — it closes the question.

---

## 4. Sequence, and the register bookkeeping this plan obliges

### 4.1 Dependency order

```
            ┌─ P0-1  CI diagnosis ────────────┐
Day 1  ─────┼─ P0-2  migration-test fix ──────┼── parallel, no gate
            ├─ P0-4  browser pass (VB-1/2/3/6/9)
            ├─ P0-5  Node-22 differential ────┘
            └─ P1-2  host read (D-8)  ·  P1-3 licence analysis  ·  P4-2 namespacing

Day 2  ───── P0-3  classify 73 failures   [gate D-2]  ──► P1-1 harness ──► P3-1 assertions
                                                       └──► P3-2, P3-3 (P3-3 also gated on D-1)

Owner  ───── P2-1  nine decisions ──► P2-2 (D-3/4/5)   ·   P2-4 (D-7) ──► P2-3 human checks

Last   ───── P4-1  reconcile programme + register + index
```

**Parallelisable:** P0-1, P0-2, P0-4, P0-5, P1-3, P4-2 — six packages with neither an ordering constraint nor a gate between them (P0-4 additionally needs a running frontend; P1-2 joins this group the moment D-8 is answered).
**Strictly sequential:** P0-3 → P1-1 → P3-1; P2-1 → P2-2/P2-4 → P2-3; everything → P4-1.
**Five gates block the start of a package** — never the plan: **D-8** (P1-2), **D-2** (P0-3 and P3-1), **D-7** (P2-4), **D-1/D-3/D-4/D-5** (P2-2, P3-3). The six packages above can begin today; P2-1 collects every decision in one sitting so the remaining gates are answered together rather than one at a time.

### 4.2 Database-touching packages, in one list

| Package | Touches a database | Guard |
|---|---|---|
| P0-3 | **yes** — `amsdp_test` only | D-2; explicit exclusion list; no `amsdp` |
| P1-1 | no (writes the guard) | negative control proves it refuses |
| P1-2 | **read-only** | D-8 |
| P2-4 | **yes** — business data | D-7, per-act approval, before/after counts |
| P3-1 | **yes** — `amsdp_test` | D-2 |
| All others | no | — |

No package in this plan requires a migration, a seed, a reset or a volume operation. **P0-2 explicitly does not write a migration.**

### 4.3 Register and index bookkeeping

The register currently ends at **§101**; the Docs Index at **Revision 148**. Each completed package owes:

1. A new register section — **§102 onwards, one section per package, chronologically** — in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, carrying: the package id, the SHA if committed, the real test results, the evidence class reached (`IMPLEMENTED`/`TESTED`/`VERIFIED`), and what remains. `§98`–`§101` must **not** be edited: they record what was true then.
2. A Docs Index revision — **Revision 149 onwards** — in `docs/governance/AMSDP_Docs_Index_V1.0.md`, naming any new document written and, for this audit and plan, the two files created on 2026-12-07.
3. A compliance section in any report the package produces, per `.clinerules` §6.

### 4.4 What must be recorded, not decided, by the agent

- The 73-failure classification table (P0-3) is **evidence**, and may not be summarised into "harness noise" without the per-test verdicts behind it.
- A stale programme tick is corrected by **annotation**, never by deleting the tick and its date.
- Any package that finds a product defect **stops and reports**; it does not silently widen.

---

## 5. Identifier namespacing — the rule to adopt (P4-2)

| Prefix | Owner document | Meaning |
|---|---|---|
| `F-n` | **this audit** (§4, F-1…F-12) | audit finding |
| `D-n` | **this plan** (and, historically, several others) | Product Owner decision |
| `VB-n` | this audit (§6.4, VB-1…VB-9) | human/browser verification act |
| `TB-n` | this audit (§6.6, TB-1…TB-4) | technical blocker |
| `P<n>-<m>` | this plan | work package |
| `PRG-Q-n` | programme corrections | a question raised *against the programme* |
| `REG-Q-n` | execution register | a question raised against the register |
| `DRW03-Q-n` | O-DRW03 decision brief | that brief's own questions |
| `W-n.m` | the programme | wave and item — **never reassign** |

**One prefix, three series — the `F-n` trap.** `F-1…F-7` is *also* the numbering of the fail-safe harness gates in `AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`, and `F-01…F-17` is the numbering of the appointment-reliability batch's in-flight findings in `backend/appointment/tests/test_appointment_reliability.py`. Those are three unrelated series that happen to share a prefix. This plan therefore always writes the series owner: **"audit F-4"**, **"harness gate F-3"**, **"reliability finding F-01"**. An unqualified `F-n` means *this audit* and nothing else.

**Historical collision, for the record.** `D-n` has meant different things in at least four documents — `AMSDP_Appointment_Calendar_Filter_Diagnosis_V1.0.md` (D-1 calendar branch scope), `AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` (D-08…D-12 deferrals), `AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` (D-6, D-6a, D-10 actions), and the execution register (D-3, a defect). This audit therefore renumbered its own verification acts to `VB-n` rather than add a fifth meaning. **The rule governs new identifiers only** — retro-renaming published records would break citations, which is worse than the collision.

Where a new document needs to cite another document's `D-n`, it must write the source document's name beside it: `D-6 (browser verification report)`.

---

## 6. Coverage check — where the 57 open items land

| Open cluster | Count | Packages | Note |
|---|---|---|---|
| W0.2 item 10 + W0.3 item 4 | 2 | P0-3, P0-4 | the root of everything else |
| W2.3 (notification/product decision) | 1 | P2-2 (D-4) | decision, not build |
| W3.3–W3.4 (camera, index, concurrency, settings) | 4 | P0-4, P3-1, P3-3 | camera stays human (`VB-5`) |
| W4.4 (calendar/scheduling item) | 1 | P2-2 | decision, not build |
| W5.2 (patient/notification item) | 1 | P2-2 (D-5) | decision, not build |
| W6.1–W6.3 (audibility, mock labelling, U-D1…U-D9, handoff) | 4 | P2-3, D-6 | needs the owner's room and voice |
| W6.5 (Bangla licence) | 5 | P1-3 + D-6 | one decision closes five items |
| W7.1–W7.5 (the whole verification wave) | 37 | P0-1, P0-4, P2-3, P4-1, D-8, D-9 | ~4 are owner-only, ~5 are scanner/CI items |
| W8 items 4–5 (stale record, unread head) | 2 | P0-2, P1-2, P4-1 | |

**Residual risk, stated plainly.** Eleven of the 57 are closed by a *decision* rather than by code, so "open = 0" will never mean "built = 57". Ten more sit in Wave 7 and depend on the owner's presence or device. The honest end-state of this plan is therefore: **~36 items built or verified by the agent, ~11 decided, ~10 performed by the owner** — and a programme ledger that says so in those words.

---

## 7. Compliance, and the limits of this plan

### 7.1 Governance applied

| Domain (`.clinerules` §4) | Documents applied |
|---|---|
| Documentation reading/writing (§11, §12) | `docs/governance/AMSDP_Docs_Index_V1.0.md`; this file written to `docs/plan/` (ratified 2026-11-24) |
| Database, migrations, test safety (§13) | `.clinerules` §13.5; `docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` (five gates; four unmet) |
| Deployment (§15) | `.clinerules` §15.2/§15.3; `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` Amendment A-2 |
| Audit / reporting (§6, §7) | `docs/governance/AMSDP_Engineering_Governance_Assessment.md`; evidence classes E1–E4 as defined in the companion audit §1.3 |
| Product scope | `docs/product/AMSDP_Business_Rules_V1.0.md` (MP-11 scope); `docs/product/AMSDP_MVP_SCOPE_V1.0.md` |

**Skills:** none installed (`.clinerules` §5 — verified: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`). No skill was used or claimed; governance documents filled the slot, as §4 requires.

### 7.2 What this plan did **not** do

1. **No host contact** — `192.168.68.108` was not reached; P1-2 and D-8 exist precisely because that read is outstanding.
2. **No test suite run, no database read** — every figure quoted is inherited from the audit, which quoted it from a record or a CI read.
3. **No code, schema, migration, seed, deployment, restart, commit or push.**
4. **No decision made.** Where a recommendation appears, it is a recommendation; each D-n remains the owner's.
5. **No status above `PLANNED`.** Not one package here is `IMPLEMENTED`, and nothing is `ACCEPTED`.

### 7.3 Open items this plan cannot close

- **P0-3's target.** `amsdp_test` exists and was used on 2026-12-06 (register §101), but the *authorisation* to repeat it at scale is D-2, not a precedent.
- **The two Alembic heads.** Neither merged nor declared safe. Deferred by D-2's recommendation.
- **The dependency scanner.** No scanner is installed; W7.5 item 7 stays `NOT APPLICABLE` until one is approved (audit **TB-4**).
- **`ACCEPTED`.** Zero, and it will stay zero until the Product Owner says otherwise.

### 7.4 Document status

`PLANNED` — a proposal for sequencing, written to `docs/plan/` on 2026-12-07, uncommitted at the time of writing so the owner can review it before it becomes a record. It creates nothing and authorises nothing; every act it describes needs the gate it names.

---

**End of plan.** Companion audit: `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`.