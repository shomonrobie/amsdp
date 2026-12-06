# AMSDP — O-MP33-6: acceptance evidence package

**Work package:** O-MP33-6 — `purge_org()` never deleted `staff_doctor_assignments`
**Date of this package:** 6 December 2026
**Repository state assembled against:** `hackathon-mvp` = `a4577237293ad6c4c8a75830efb942b33d05b52f` (`a457723`), matching `origin/hackathon-mvp` at the time of writing
**Placement:** `docs/testing/` — an executed-test evidence record (`.clinerules` §11); no migration, no manifest entry
**Purpose:** gather into one place every artefact that grades O-MP33-6, state honestly what each one proves, and identify the gaps. **Nothing here is ACCEPTED.** Acceptance is the Product Owner's act, not this document's.

---

## 1. What this package is, and what it is not

O-MP33-6 is the last open item between MP-33 and its acceptance decision. It has been graded
**IMPLEMENTED · TESTED · VERIFIED · NOT ACCEPTED** since 1–2 December 2026 (register §56, §57.5). That grading was
earned piecemeal, across four documents and several CI runs, and no single record showed the whole chain. This
package is that record.

It is **not**:

* a re-opening of O-MP33-6 — the code and the tests are where the register says they are, checked again on disk
  today (§2.2, §5.4);
* a new test run pretending to be an old one — §5.4 states exactly what was executed on 6 December 2026 and in
  what conditions;
* an acceptance. §8 lists the act the owner is being asked to perform, and §7 says what that act would and would
  not mean.

**One thing found while assembling this package, stated first because it is the largest fact in it.**
The published tree's CI is **red right now**, and has been for several pushes — run **190** failed on `a457723`
itself, a commit containing nothing but documentation (§6). The failure set is
**73 backend tests plus the frontend test step**, it is **measured pre-existing** on baseline `76f3e95` rather than
caused by the recent work (§6.3), and **not one of the failing modules named in the CI annotations is a `purge_org`
module** (§6.4). So this package's verdict on O-MP33-6 is unchanged — but a package handed to the owner for
acceptance that silently omitted a red suite would be worth less than nothing. It is §6, in full, with the gaps
named in §7.

---

## 2. The defect and the change, as measured

### 2.1 What was wrong

`backend/tests/amsdp_test_support.py::purge_org` deletes one organization's business rows in foreign-key order and
deliberately keeps reference rows (organization, branches, doctors, staff users) because the append-only audit trail
references them. It deleted capability grants but **not** `staff_doctor_assignments`.

Since **PO-RBAC-01**, `staff_doctor_assignments` is the authoritative statement of which doctors a staff member may
see, and `common.auth.get_current_user` never falls back to the legacy `doctor.doctor_id` column. A row left behind
therefore does not merely linger — it **grants a scope the next test never asked for**, and the 31 test modules that
call `purge_org` could inherit it.

### 2.2 What the helper does now — read on disk today, not remembered

| Fact | Evidence |
|---|---|
| The assignment rows are deleted, filtered on the tenant key | `backend/tests/amsdp_test_support.py:373-375` — `s.query(StaffDoctorAssignment).filter(StaffDoctorAssignment.organization_id == org_id).delete(synchronize_session=False)` |
| The delete runs **before** the doctor and staff-user rows, because it references both | comment at `amsdp_test_support.py:370-372` |
| The reason is recorded in the code, not only in a report | comment at `amsdp_test_support.py:362-369`, naming O-MP33-6, PO-RBAC-01 and run 67's third id |
| No delete in the helper is unfiltered, and no reference row is deleted | asserted by the guard, `test_purge_org_contract.py` (§3.1) |
| Three refusals still precede any delete | `amsdp_test_support.py:336-341` — `require("purge")`, `refuse_protected_organization`, `verify_session_identity` |

The helper's own docstring now names **both** authority tables in its purge bullet, so a future reader of the
docstring alone would notice a missing one.

### 2.3 What the change was not

No product code, no endpoint, no model, no migration, no seed, no configuration, no `.env`, no deployment. The
files are `backend/tests/amsdp_test_support.py` (modified) plus two new test modules. `audit_events` is untouched
and still append-only (`.clinerules` §3).

---

## 3. The test artefacts, and what each one proves

| Artefact | Size | Tests | Proves |
|---|---:|---:|---|
| `backend/tests/test_purge_org_contract.py` | 7,381 B | 10 | The property survives future edits: read from `purge_org`'s **syntax tree**, not from a list beside it |
| `backend/tests/test_purge_org_assignments.py` | 5,971 B | 3 | The delete **executes** in PostgreSQL, is foreign-key safe, and stays inside one tenant |
| `backend/tests/test_purge_org_safety.py` | 3,677 B | 5 | The three refusals that precede any delete (D-PICK-2 / F-3); pre-existing, re-run with the others |

### 3.1 Why the guard reads the source

A test asserting "this tuple contains `StaffDoctorAssignment`" guards a tuple. The contract is about the helper
every module calls, so it is read from that helper's own syntax tree — the same technique the repository already
uses for the clock work (`backend/tests/test_facility_clock.py`). It asserts: both authority models are queried; no
reference row named in the docstring is deleted; the assignment delete is filtered on `organization_id`; and no
`delete()` in the helper is unfiltered. It also carries its own negative control —
`test_the_guard_reads_the_helper_it_claims_to_guard` — so a guard over a renamed or moved file cannot be vacuously
green.

### 3.2 Why the PostgreSQL module is separate

A source-level guard cannot show that PostgreSQL accepts the delete under the assignment's two foreign keys, nor
that another tenant survives. The three tests do, on throwaway organizations built with `support.uniq()`:
(1) an assignment and a capability grant are both removed by `purge_org`; (2) an assignment in a **different**
organization survives a purge of the first; (3) the doctor, staff user and organization survive their own purge,
because the audit trail references them. Every row the module creates is cleaned up in foreign-key order.

### 3.3 Negative control — three mutations, all caught, file restored byte-identically

| Mutation applied to `amsdp_test_support.py` | Guard result |
|---|---|
| assignment delete **removed** | **2 failed, 8 passed** — caught |
| assignment delete made **unfiltered** | **2 failed, 8 passed** — caught twice over (scoping test and unfiltered-delete test) |
| a reference row deleted (`StaffUser`) | **2 failed, 8 passed** — caught |

`restored byte-identically: True` — SHA-256 before and after
`40b82e506411005b543e9f4b7684f1b83bacb85a295774751f32fa6903acaf7a`. The harness itself lived in `%TEMP%` and was not
committed; §7 G-4 records that as an evidence limitation rather than a second-class result.

---

## 4. Publication

| Item | Value |
|---|---|
| Fix and guard | **`ad76da4`** — `test(O-MP33-6): purge_org now removes staff_doctor_assignments, guarded at the source` |
| Record at the time | **`6b888c6`** — `docs(O-MP33-6): the harness record, register 52 and Docs Index fifth addendum` |
| Published | in **`4a16577..a569ce2`** to `origin/hackathon-mvp` (register §56); remote ref verified then, no force-push, no rewritten history |
| Files | `backend/tests/amsdp_test_support.py` (modified), `test_purge_org_contract.py` (new), `test_purge_org_assignments.py` (new) — plus the record |
| On the current tree | all three files present; `test_purge_org_contract.py` re-executed today (§5.4) |
| Ancestry check | `6b888c6` and `ad76da4` are in the history of `a457723` (§5.1), so the fix is not a discarded branch |

**The warning a reader needs before opening the original report.**
`docs/implementation/AMSDP_O-MP33-6_Test_Harness_Authority_Row_Purge_Report_V1.0.md` (13,695 B) was written **before**
the CI run existed, and its §1 table therefore says *"behavioural half awaiting its CI run"* and *"nothing in this
package is VERIFIED"*. That was true on 1 December 2026 and false on 2 December 2026. The report was **not edited**
(append-only; §11 "never overwrite"), and the operative record is register **§56**/**§57.5** plus §5.2 below. A
reader who takes the report's status table as current will under-grade the item by exactly one step.

---

## 5. Every execution of these tests that is on record

### 5.1 Presence and ancestry, checked on this tree today

| Check | Result |
|---|---|
| `git merge-base --is-ancestor ad76da4 HEAD` | **True** — the fix is in the current history, not a discarded branch |
| `git merge-base --is-ancestor 6b888c6 HEAD` | **True** |
| `git merge-base --is-ancestor a569ce2 HEAD` | **True** — the commit CI run 82 tested is an ancestor of today's HEAD |
| All three test files on disk | present (7,381 B / 5,971 B / 3,677 B) |
| `purge_org` deletes the assignment rows | confirmed by reading the source, `amsdp_test_support.py:373-375` |

### 5.2 CI run 82 — the independent artefact that made the item VERIFIED

| Evidence | Value |
|---|---|
| Run | **#82** — https://github.com/shomonrobie/amsdp/actions/runs/46736377606 — `push` |
| Commit | **`a569ce2`** (then `origin/hackathon-mvp`), started **2026-12-01T20:19:20Z** |
| Conclusion | **success** |
| `Apply migrations` step | success at 20:19:59Z — `alembic upgrade head` applied **`c9a2f4b8d1e7`** to the CI PostgreSQL 16 service |
| Backend job | **1780 passed**, 0 failed, **0 skipped**, 949.79 s |
| Frontend job | success in 36 s |
| Arithmetic | previous green baseline **1744** + this package's **36** new tests = **1780**, so every new test executed |
| The 36 | 17 announcement-delivery contract + 6 PostgreSQL behavioural + **10 `test_purge_org_contract.py`** + **3 `test_purge_org_assignments.py`** |

The last two groups are O-MP33-6's, and run 82 is the first and only place they ever executed together on a
provisioned PostgreSQL. The register's §56 records the arithmetic and identifies the two groups by name; that is the
evidence, not a green tick in isolation. A green job that had *skipped* them would have shown 1767, not 1780; a job
that had not collected them at all would have shown 1767 as well. The count is what makes the claim specific.

### 5.3 Independent re-executions after run 82 — two more channels

| When | Where | Selection | Result | Source |
|---|---|---|---|---|
| 2026-12-04/05 | dedicated test database **`amsdp_test`** (`192.168.68.108:5433`, revision proven in-connection) | `test_purge_org_assignments.py` | **3 passed** in 2.75 s | register §62.2 |
| same window | `amsdp_test` | `test_purge_org_assignments`, `test_denial_audit`, `test_schedule_audit_coverage`, `test_tracking_tokens` | **43 passed** in 13.54 s, exit 0 | register §62.2 |
| same window | `amsdp_test` | `test_purge_org_safety.py` + related | part of **136 passed**, exit 0 | register §62.2 |
| 2026-12-05 | `amsdp_test` | `test_purge_org_safety`, `test_collection_purity`, **`test_purge_org_contract`** | **17 passed** (6.74 s) — 5 purge-safety + 12 collection/contract | register §93 |
| 2026-12-05 | **CI**, run 46872860928 on `00f2702` | whole suite, through the session guard and run lock, every `purge_org` call included | both jobs **success** (backend 14 min 15 s). Per-test count **not quotable**: the job log needs repository auth (API 403) | register §62.4 |

Two channels, then: GitHub Actions (run 82, run 46872860928) and the dedicated test database on the Ubuntu host.
Neither is the other's restatement — they are different PostgreSQL instances, different provisioners, different
working trees.

### 5.4 Executed on 6 December 2026 for this package — exactly what, and in what conditions

The three PostgreSQL tests were **not** re-run: `.clinerules` §13.5 forbids pointing a database-backed, purging
selection at `amsdp` or `amsdp_demo`, and no destructive session was authorised for this task. What *was* run, on
this workstation, in this tree:

| Command | Result |
|---|---|
| `python -m pytest tests/test_purge_org_contract.py -q` with the ambient DSN untouched | **refused before the first test**: `refusing a test session against 'amsdp': it is a reserved database (RESERVED_DATABASES)` … `no tests ran in 0.03s`, **exit 4** |
| the same, with `AMSDP_TEST_MODE=destructive`, `AMSDP_TEST_TARGET`/`AMSDP_DATABASE_URL` = `postgresql+psycopg2://probe@127.0.0.1:1/amsdp_probe_none`, `AMSDP_TEST_CONFIRM=amsdp_probe_none` | **10 passed in 0.04s**, exit 0 |
| `python -m pytest tests/test_purge_org_assignments.py --collect-only -q` (same keys) | **3 tests collected**, exit 0 |

Three things are being claimed there, and no more:

1. **D-PICK-2's protection is live, not documented.** The run with the ambient DSN never reached a test: the session
   guard refused a reserved database by name, which is the behaviour that makes a purging suite safe to have in the
   tree at all. This was an observation, not a rehearsal.
2. **The ten contract guards pass on today's file.** They are pure syntax-tree assertions, and the target named a
   database that does not exist (`127.0.0.1:1`), so no connection could have been made even if one had been
   attempted. That is deliberate: it makes the run's "no database touched" a property of the target rather than a
   promise.
3. **The three PostgreSQL tests are collected, and were not executed.** `3 tests collected` is proof of collection,
   not of passage, and §7 G-1 carries that as a gap.

**One operational note worth recording**, because it cost a failed run: the ambient DSN on this workstation resolves
to the `postgresql://` dialect and psycopg **v3 is not installed** in `.venv`, so any run that creates an engine
fails with `ModuleNotFoundError: No module named 'psycopg'` before the guard is even reached. The working form is
`postgresql+psycopg2://`. That is a workstation fact, not a defect in the tests, and it will mislead the next
operator exactly once.

---

## 6. The state of CI on the published tree — red, and why that does not change this package's verdict

This section exists because gathering the evidence required asking GitHub, not recalling the register. The register's
most recent entries say **"No CI ran"** (§98, §99). That is not true, and the truth matters here.

### 6.1 What the workflow history actually shows

Read from `GET /repos/shomonrobie/amsdp/actions/runs?branch=hackathon-mvp` on **2026-12-06 at ~14:40Z**:

| Run | Commit | Conclusion | Started (UTC) | Run id |
|---:|---|---|---|---|
| **190** | `a457723` (HEAD at publication) | **failure** (completed at ~14:47Z) | 14:29:14 | 47661115646 |
| 189 | `a982008` | **cancelled** | 14:28:54 | 47661084133 |
| 188 | `2ffbd50` | **cancelled** | 14:24:41 | 47660673225 |
| 187 | `63c1fc5` | **cancelled** | 14:24:15 | 47660631226 |
| **186** | `e4c4796` (O-DPICK1-4 code) | **failure** | 14:00:01 | 47658196828 |
| **185** | `96aba70` (docs only) | **failure** | 13:09:54 | 47653352475 |
| 184 | `2f4150a` | **cancelled** | 13:05:58 | 47652969071 |
| **183** | `1eeeed9` (D-PICK-1 code) | **failure** | 12:23:49 | 47649019691 |

So: every push in this window **did** trigger CI. The three latest substantive runs **failed**; four runs were
cancelled because a later push on the same ref superseded them (the cancelled-run rule the register already
documents, §60.2) — a cancelled run is not a result and is not evidence either way.

**Run 190 was watched to its conclusion, and it failed.** It was read first as `in_progress` at 14:29Z and re-read at
~14:47Z as **`completed / failure`** on `a457723` — a commit whose only content is documentation. That is the
cleanest possible demonstration that the red suite is a property of the tree rather than of any one change: adding
two markdown files did not, and could not, fix it. The push that published this very package opened run **191**
(`2512bae`, `in_progress` when last read); by the pattern above it is expected to fail for the same reason, and **no
outcome is claimed for it here.**

### 6.2 What failed, at step level

`GET /actions/runs/47658196828/jobs` — run 186, both jobs, step by step:

| Job | First failing step | Steps after it |
|---|---|---|
| **Backend — pytest on PostgreSQL 16** | step 7 `Run backend tests (destructive class)` → **failure** | step 8 `Run backend tests (seed class)` → **success**; step 9 `Report pytest failures as annotations` → success |
| **Frontend — build and unit tests** | step 6 `Run frontend tests` → **failure** | — |

Everything before the failing step succeeded: checkout, dependencies, and — on the backend — **`Apply migrations`**.
The suite is red at the assertion level, not at provisioning, dependencies or schema.

### 6.3 How many, and whether they are new

The backend job's own annotations (`GET /check-runs/146109465575/annotations`, six of them): one **warning**
(Node 20 deprecation, not a result), **`pytest failures (73)`** published in three parts, **`pytest reasons (40)`**,
and `Process completed with exit code 1`.

Those 73 are **not** caused by the recent work, and that is measured rather than asserted. Register §98 ran the same
selection twice on the dedicated test database:

| Tree | Result |
|---|---|
| D-PICK-1 branch (`1eeeed9`) | **1,412 passed / 73 failed** |
| clean worktree of baseline **`76f3e95`** | **1,397 passed / the same 73 failed** |

The only difference is the 15 new passes D-PICK-1 added. `1eeeed9`'s own commit message records the same comparison.
So the red suite is a **pre-existing condition that the cancelled runs and the "No CI ran" wording concealed**, not a
regression introduced on 6 December.

**Where they came from is a gap, not a finding.** The last zero-failure backend job on record is run **82**
(`a569ce2`, 2 December, 1780 passed / 0 failed / 0 skipped). The 73 are present at `76f3e95`. They therefore appeared
somewhere in `a569ce2..76f3e95` — a range of many commits — and **no register item tracks them**. §6.7 proposes one.

### 6.4 Does the red set touch O-MP33-6? No — and this is how that was checked

The failing tests named in the annotations belong to **seven** modules:

`test_announcement_delivery_reference_contract.py` · `test_e2e.py` · `test_facility_doctor.py` ·
`test_overbooking_api.py` · `test_sequence3.py` · `test_sequence4.py` · `test_tracking_tokens.py`

A regex over the complete annotation text for this run returns **0** occurrences of `purge_org` and **0** of
`test_purge`. None of the three O-MP33-6 modules (`test_purge_org_contract`, `test_purge_org_assignments`,
`test_purge_org_safety`) appears among the failures, and the ten contract guards were re-executed green on this tree
today (§5.4).

**The limitation, stated rather than hidden.** The annotations are GitHub's *summary* of the failures, which is why
`pytest failures (73) part 1/3` exists at all; the authoritative per-test list is the job log, and the log needs
repository authentication (`API 403` — the register hit the same wall in §62.4). "No purge module failed" is
therefore drawn from the annotation text and from the local re-execution, not from the log. That is strong evidence;
it is not the log.

### 6.5 One of the 73, reproduced on this workstation, and its exact cause

`test_announcement_delivery_reference_contract.py::test_the_chain_has_exactly_one_head` is in the red set and it
reproduces here:

```
AssertionError: expected one head, found ['d1a4c7e92b38']
assert {'d1a4c7e92b38'} == {'c9a2f4b8d1e7'}
1 failed, 16 passed in 0.39s   (exit 1)
```

The cause is a **stale pin, not a broken chain**. The revision files on disk today read
`c9a2f4b8d1e7` ← `b8e4c1a7d930`, and `d1a4c7e92b38` ← `c9a2f4b8d1e7`; the chain is linear with exactly one head. The
test hard-codes that head as `c9a2f4b8d1e7`, which was true when O-MP33-7 shipped and stopped being true when
**DR-WORK-04** added `d1a4c7e92b38` (`67b6aeb`) **on top of** it. The schema is right; the assertion outlived its
fact.

That fix is **not** made here, and deliberately: it belongs to O-MP33-7's contract, a one-line correction that would
silently alter another accepted package's test evidence. §7 G-5 and §8 record it as a separate act.

### 6.6 A correction to the record, made by appending rather than by editing

Register **§98** and **§99** both end their "Recorded honestly" paragraphs with **"No CI ran."** For §99 that
sentence sat beside a deployment to the Ubuntu host and a 39-check browser verification, so it is not a small
wording slip: it reads as *"CI is silent, therefore nothing contradicts this"* when CI was in fact running and
failing. The cause of the belief is identifiable — the pushes were made from Windows and the host has no GitHub key,
which is true, but push *triggering* does not depend on the host.

The two sections are **not edited** (append-only, `.clinerules` §11; §1 precedence). The correction is this
paragraph, and it is repeated in the register section that publishes this package.

### 6.7 What remains unexplained, and is not being guessed at

The other **72** failures name symptoms rather than causes: `{"detail":"patient not found"}` from booking, check-in
and token issuance; `assert 422 == 201` and `assert 422 == 404` across `test_overbooking_api.py`; a `KeyError` chain
where a refused booking left no id to carry forward. A plausible reading is a branch or patient scope resolving one
way in fixtures and another in the route — but **nothing in this package's evidence proves that**, the log is not
readable without auth, and the failure predates D-PICK-1 by the §98 measurement. Root-causing it is a work package
of its own; proposing it is not the same as claiming to know its answer.

**Proposed, not authorised: `O-CI-1`** — *the published tree's backend suite has had 73 failures since somewhere in
`a569ce2..76f3e95`, and the frontend test step fails at `e4c4796`; no register item tracks either.* It needs its own
work package, its own log access, and — if it is decided to fix the stale migration pin first — a decision that it is
O-MP33-7's test to correct. **Nothing in this package fixes it, dismisses it, or grades the demo as affected.**

---

## 7. Evidence gaps — enumerated, so acceptance is given with them in view

| Id | Gap | Weight |
|---|---|---|
| **G-1** | **The three PostgreSQL tests have not been executed on today's HEAD.** Their last executions are CI run 82 (`a569ce2`, 2026-12-02) and the `amsdp_test` windows of 2026-12-04/05. Today's evidence is the ten source-level guards (green) and collection of the three (3 collected) — no passage on `a457723`. | Moderate. The code those tests cover has not changed since they passed; the *tree around it* has. |
| **G-2** | **Run 191's conclusion was not observed** — it was opened by this package's own push (`2512bae`) and was `in_progress` when last read; the anonymous rate limit had already returned `403` once on this session's queries. Run **190** *was* watched to completion and **failed on `a457723`**, so the red state is confirmed on the HEAD itself; 191 is expected to fail for the same reason, and **no outcome is claimed for it**. | Small — the red state no longer rests on it. |
| **G-3** | **The job logs are not readable without repository auth** (`API 403`). §6.4's "no purge module failed" rests on GitHub's annotation summary plus today's local green run, not on the authoritative per-test list. | Moderate. Stated in place rather than assumed away. |
| **G-4** | **The negative-control harness was never committed** (it lived in `%TEMP%`). §3.3 is therefore a report-only claim: the mutations and their results are recorded, but a reader cannot re-run them from the repository. The byte-identical restore is evidenced by SHA-256 equality, not by a retained file. | Small — §3.3 is corroborative, not load-bearing. |
| **G-5** | **The tree cannot be made green without touching another package's test.** `test_the_chain_has_exactly_one_head` is a stale pin belonging to O-MP33-7 (§6.5). Correcting it inside this package would rewrite an accepted package's evidence, so it is not done here. | Moderate — it is a barrier to "green tree", not to O-MP33-6. |
| **G-6** | **VERIFIED is not "verified on a green tree today".** It means: named tests passed against named artefacts on 2 December and on the `amsdp_test` windows, and the source-level guards pass today. The grade is no stronger than that, and no weaker. | This is the central definitional gap; it is why §8 asks a question rather than declaring a result. |
| **G-7** | **The origin of the 72 unexplained failures is untracked** (§6.7). Until `O-CI-1` is worked, no one can state whether any of them is a product regression. | Unknown, and honestly unknown. |
| **G-8** | **Accepting O-MP33-6 does not close MP-33.** MP-33's other criteria and its own acceptance decision are separate; this package addresses one item. | Scope, not a defect. |

---

## 8. The decision asked for, and the acts recommended around it

**Asked of the Product Owner — one signature (`.clinerules` §7):** accept, accept-with-conditions, or return
**O-MP33-6** on the evidence in §2–§5. The recommendation is **accept**, with §6 and §7 read first: the item's own
evidence is complete and has been independently reproduced on two channels, and its two gaps (G-1, G-3) are
limitations of the *record*, not signs of a defect.

**Three acts recommended, none performed here:**

1. **Authorise `O-CI-1`** (§6.7) as its own work package, with log access as its first task. It is the largest open
   fact on the tree and it is currently invisible: the register says CI did not run.
2. **Authorise the one-line correction to O-MP33-7's migration-head pin** (§6.5) as *that* package's act, so the
   pin is updated to the truth of the chain rather than relaxed.
3. **Optional, and cheap:** one authorised destructive session on `amsdp_test` to re-run the three purge tests on
   `a457723` — about three seconds of suite time. That would close **G-1** and make this the only open item with no
   execution gap. It is **not** authorised in this task, and the package does not depend on it.

**What none of these three acts is:** an acceptance, a deployment, a database change, or a claim that the demo is
affected by the red suite. §6.7 is explicit that the product-level effect is unknown.

---

## 9. Governance and skill compliance

**Documents read for this package** (`.clinerules` §2 step 3, §12): `docs/governance/AMSDP_Docs_Index_V1.0.md`
(the navigation index, current to Revision 146); `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` —
§51.9, §52, §55, §56, §57.5, §62.2, §62.4, §93, §98, §99; `docs/implementation/AMSDP_O-MP33-6_Test_Harness_Authority_Row_Purge_Report_V1.0.md`
(in full); `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` (§17 via the
register's citation); `docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`
(as the precedent for a testing record and for the `amsdp_test` target). Code read rather than recalled:
`backend/tests/amsdp_test_support.py`, `backend/tests/test_purge_org_assignments.py` (collected),
`backend/common/test_safety.py` (`RESERVED_DATABASES`, `REQUIRED_MODE`, `resolve`, `require`),
`backend/common/operating_branch.py`, the eight `backend/alembic/versions/` files needed to trace the chain head.

**Skill slots:** `.clinerules` §5 — **no skill package is installed** in this workspace, so none was used and none is
claimed. The routing rows that apply are *"Audit / data integrity / reporting"* and *"Dashboard / analytics"* only
insofar as they are adjacent; the governing documents are the register, the Business Rules Part X (audit integrity),
`saas-observability.md` as adapted (denial recording, redaction) and `.clinerules` §7's evidence standard. Stated
rather than implied.

**Non-negotiables honoured (§3).** No secret, token, credential, connection string with a password or private key is
printed, written or committed anywhere in this package — the probe target in §5.4 is a deliberately unreachable
host with a stand-in name and no password. `organization_id` remains the only tenant key discussed. The audit trail
is not touched: no statement here proposes deleting or rewriting an audit row, and the guard's own contract asserts
`AuditEvent` is never deleted. Denials observed during this work (the reserved-database refusal) were *recorded by
the system that produced them*, not swallowed. Nothing unverified is described as verified — §7 exists for exactly
that reason.

**Evidence standard (§7) applied literally.** IMPLEMENTED = the delete exists and is reachable (`amsdp_test_support.py:373-375`).
TESTED = named tests pass in this tree (ten contract guards, executed today). VERIFIED = a second, independent
artefact confirms it (CI run 82 on `a569ce2`; the `amsdp_test` windows; run 46872860928). ACCEPTED = **not claimed,
anywhere.** The one place a reader might mistake a grade is the original report's §1 table, and §4 of this package
says plainly why it is stale.

**Execution boundaries (§9, §13, §13.5).** No database was created, migrated, seeded, reset, dropped or written to on
any host; no container, service or deployment was touched; no `.env`, credential, SSH, firewall or network setting
was changed; no destructive Git command was used. Two test selections were executed, both against a target that
cannot exist (`127.0.0.1:1`). The only network reads were unauthenticated `GET`s against the public GitHub REST API,
which read CI metadata and nothing else. Full suite execution was deliberately **not** attempted: with the ambient
DSN it is refused (§5.4), and pointing it at `amsdp` is precisely what `.clinerules` §13.5 forbids.

**A working-tree fact the next committer needs.** At the time of writing the tree carried unrelated uncommitted work
— modified `frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`, `frontend/lib/auth.js`,
`frontend/pages/_app.js`, `frontend/pages/index.js`, plus untracked `frontend/components/public/`,
`frontend/lib/public/`, `frontend/pages/login.js`, `frontend/pages/public/`, `frontend/styles/public.css`,
`frontend/tests/public-site.test.mjs` and `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`.
**None of it was read for evidence, none of it was modified, and none of it is staged** (§9, §14.2: never destroy or
bundle another's unfinished work to tidy a tree).

---

## 10. Document control

| Field | Value |
|---|---|
| Authority | `.clinerules` §11 (placement), §6 (compliance reporting), §7 (evidence standard), §14 (publication) |
| Placement rule applied | `docs/testing/` — "executed-test evidence records"; the closest existing subfolder for a package whose subject is what was executed |
| Collision check | `docs/testing/` held nine `.md` files; **no** file of this name existed before writing |
| Migration | **None.** No file was moved, renamed, deleted or overwritten; no manifest entry arises |
| Effect on the document count | `docs/` `.md` files **269 → 270**, measured before and after; `docs/testing/` **9 → 10** |
| Docs Index | **Revision 147** registers this file and the correction in §6.6 |
| Register | a new section records the package, the correction and the proposed `O-CI-1` |
| Append-only | No earlier document was edited: register §98 and §99 keep their "No CI ran" wording and are corrected by appending (§6.6) |
| This file | 32,399 B / 440 lines at the time of writing |

*End of package. Nothing here is ACCEPTED; O-MP33-6 remains IMPLEMENTED · TESTED · VERIFIED · NOT ACCEPTED until the
Product Owner signs it.*

---

## 11. Addendum A-1 — 6 December 2026: the three PostgreSQL tests executed on today's HEAD (G-1 closed)

**What this addendum is.** A controlled, authorised execution of the three PostgreSQL-backed O-MP33-6 tests against the
dedicated test database **`amsdp_test`** on the Ubuntu host, on the exact published HEAD, with every mandatory safety
condition proved *before* the first test ran. It is appended, not edited into §5.4, §7 or §8: those sections record
what was true of the earlier task, and §5.4 says in terms that no destructive session was authorised for it. This
addendum **is** that session, and it supersedes exactly three statements — §5.4's "not re-run", §7's **G-1**, and §8's
recommended act 3, which is now performed and no longer pending.

**It changes no grade.** O-MP33-6 stays **IMPLEMENTED · TESTED · VERIFIED · NOT ACCEPTED**. The published tree is still
red (§6, G-2, G-3, G-7 untouched), no other gap closes, and acceptance remains the Product Owner's act alone.

### 11.1 Preflight — read before anything ran

| Item | Observed value |
|---|---|
| Repository, branch | `E:\amsdp`, `hackathon-mvp` |
| HEAD tested | **`1c33c4f92770fabab72346d952d19c1668b34434`** (`1c33c4f`); `git ls-remote origin hackathon-mvp` agreed |
| Working tree | the unrelated public-website paths enumerated in §9 — **eleven**: five modified files, six untracked paths — preserved, not read for evidence, not staged |
| Ubuntu host repository | `/home/shomonrobie/amsdp`, `hackathon-mvp` at **`e4c4796`** — an ancestor of the tested HEAD; **not deployed by this task** |
| Containers | ten services `Up … (healthy)`; `amsdp-db-1` is `postgres:16-alpine`, publishing `5433→5432` |
| PostgreSQL instance | data directory `/var/lib/postgresql/data`, started **2026-12-03 09:01:21Z** — one server, unchanged throughout |
| Database inventory | `amsdp` 25 MB · `amsdp_ci_repro` 9,089 kB · `amsdp_prepush_test` 8,809 kB · `amsdp_seq4_test` 8,897 kB · **`amsdp_test` 16 MB** · `postgres` · `template0` (`datallowconn = f`) · `template1`. **`amsdp_demo` does not exist**, confirming the earlier finding |
| Extensions on the server | `plpgsql` only — **no `dblink`, no `postgres_fdw`**, so no database on this server can reach another's tables |
| Migration revision, before | `amsdp_test` = **`d1a4c7e92b38`** · `amsdp` = **`d1a4c7e92b38`** — both already at the chain head |

### 11.2 The three tests, and every database operation they can reach

The module is `backend/tests/test_purge_org_assignments.py`; the helpers are `backend/tests/amsdp_test_support.py`.

| Test id | What it asserts |
|---|---|
| `test_purge_org_assignments.py::test_purge_org_removes_the_doctor_assignment` | `purge_org` deletes the organisation's `staff_doctor_assignments` and `staff_capability_grants` rows |
| `test_purge_org_assignments.py::test_the_purge_leaves_another_organizations_assignment_alone` | a second organisation's assignment survives the first organisation's purge |
| `test_purge_org_assignments.py::test_the_purge_keeps_the_reference_rows_the_audit_trail_needs` | the `doctor` and `staff_user` rows stay, and the assignment that pointed at them is gone |

**Read, not recalled, before execution.** The module has **no `monkeypatch`**, no `autouse` fixture of its own, no
`pytestmark` other than the destructive class, and no import-time side effect. Its only fixtures are the shared
`_seed` helper and `_teardown`. The complete set of database operations it can perform is:

* `ensure_org` / `ensure_branch` / `ensure_doctor` / `ensure_user` — plain `INSERT`s under ids derived from
  `uuid4().hex` (`purge-org-<hex>`, `purge-br-<hex>`, `purge-doc-<hex>`, `purge-rec-<hex>`);
* `purge_org(...)` — the shared function under test, whose deletes are keyed on that generated organisation id only;
* `_teardown` — deletes by the ids it created, in FK order (assignments, grants, queue entries, staff user, doctor,
  branch, organisation).

**No DDL, no migration, no seed script, no `TRUNCATE`, no `DROP`, no schema recreation, no organisation list, no
`delete()` without a `where` clause, and no live purge of a real tenant** appears anywhere in the module or its
helpers. `purge_org` itself carries three independent refusals that were also read in source: the reserved-database
list (D-PICK-2), the protected-tenant list, and `verify_session_identity`, which re-reads `current_database()` on the
deleting connection and raises unless it is `amsdp_test`. Each of the three tests calls `purge_org` at least once, so
the run contains **three in-connection identity proofs**, not one.

### 11.3 The mandatory safety gate — every condition, proved, with its evidence

| # | Condition | Verdict | Evidence |
|---|---|---|---|
| 1 | The test connection resolves to the intended Ubuntu PostgreSQL instance | **PASS** | `Test-NetConnection 192.168.68.108:5433` → `True`; the probe connected through it and reported its own database identity |
| 2 | The actual database name is exactly `amsdp_test` | **PASS** | `_tools/amsdp_test_db_env.ps1 -Verify` (no `-Migrate`): `connected database = amsdp_test; alembic revision = d1a4c7e92b38`, exit 0 |
| 3 | The connection cannot accidentally resolve to `amsdp` | **PASS** | `common/test_safety.resolve()` in the test process → `database = amsdp_test`, target/database keys agree `True`/`True`; `refuse_reserved_database("amsdp")` → `TargetRefused`; `…("amsdp_demo")` → `TargetRefused`; `…("amsdp_test")` → allowed. The environment script refuses any name outside `amsdp*_test` **before** it reads a credential, and `conftest.py` applies the same refusal to every session |
| 4 | The application remains configured to use `amsdp` | **PASS** | `pg_stat_activity` before and after: every connection is `datname = amsdp` from container addresses `172.19.0.x`; **zero** connections to `amsdp_test`. No `.env`, compose file or service was touched |
| 5 | No fixture or setup hook can redirect the test connection | **PASS** | `common/database.py` binds `DATABASE_URL` and the engine **once at import** from `AMSDP_DATABASE_URL`; no dotenv loader exists in `backend/`; `conftest.py` sets no environment variable; the module under test contains no `monkeypatch`. The only `AMSDP_DATABASE_URL` mutation in the purge modules lives in `test_purge_org_safety.py`, which was **not** in this selection |
| 6 | Destructive operations are limited to the isolated test database | **PASS** | §11.2: deletes keyed on generated ids inside `amsdp_test`, behind three refusals, one of which re-checks `current_database()` on the deleting connection |
| 7 | The test database is safe to modify for this authorised test | **PASS** | `amsdp_test` is a dedicated test database whose contents are test residue: 167 organisations whose ids are hex-suffixed fixtures (`omp33-org-*`, `c1-foreign-*`, `grant-other-org`, `conc_org_*`, `Audit Org A/B`, `Foreign`), plus a seeded demo tenant `demo-org-001` that no service uses. No service is connected to it, no FDW or `dblink` can cross databases, and it is not an application database |
| 8 | No test operation can affect the running application, its database, its volumes or its business records | **PASS** | separate database on the same server; no container, volume, network or compose change in the task; the tests contain no shell, HTTP or Docker call; `amsdp` table counts and audit count are identical before and after (§11.5) |

**Nothing was inferred from a database name, an environment-variable name or a previous run.** Every row above cites a
read-only query or a refusal observed in the process that ran the tests.

### 11.4 Execution — exact command, target and result

```
# Windows workstation, E:\amsdp\backend, after dot-sourcing _tools/amsdp_test_db_env.ps1
python -m pytest tests/test_purge_org_assignments.py -v --tb=short -p no:cacheprovider
```

| Field | Value |
|---|---|
| Started / finished (UTC) | `2026-12-06T15:09:23Z` → `2026-12-06T15:09:30Z` |
| HEAD executed | `1c33c4f92770fabab72346d952d19c1668b34434` |
| Runner | `E:\amsdp\.venv\Scripts\python.exe`, Python 3.13.5, pytest 9.2.0 |
| Safety keys in the process | `AMSDP_TEST_MODE=destructive`, `AMSDP_TEST_TARGET=postgresql://amsdp@192.168.68.108:5433/amsdp_test`, `AMSDP_TEST_CONFIRM=amsdp_test`, `AMSDP_ENV=development` — **no password in any key** |
| Target database | **`amsdp_test`** (Ubuntu host `192.168.68.108:5433`) |
| Collected | 3 |
| Result | **3 passed, 0 failed, 0 skipped, 0 errored — `3 passed in 3.98s`, exit code 0** |
| Run lock | taken and released; no `amsdp-test-run-*.lock` remained afterwards |

```
tests/test_purge_org_assignments.py::test_purge_org_removes_the_doctor_assignment PASSED            [ 33%]
tests/test_purge_org_assignments.py::test_the_purge_leaves_another_organizations_assignment_alone PASSED [ 66%]
tests/test_purge_org_assignments.py::test_the_purge_keeps_the_reference_rows_the_audit_trail_needs PASSED [100%]
============================== 3 passed in 3.98s ==============================
```

**No further test selection was run.** The remaining 31 modules were **not** executed — the whole suite needs a
separate authorisation, and the three tests are isolable, so there was no reason to widen the blast radius.

### 11.5 Post-test verification — both databases, the server and the stack

| Check | Before | After | Verdict |
|---|---|---|---|
| `amsdp_test` revision | `d1a4c7e92b38` | `d1a4c7e92b38` | unchanged — **no migration ran** |
| `amsdp` revision | `d1a4c7e92b38` | `d1a4c7e92b38` | unchanged |
| PostgreSQL start time | `2026-12-03 09:01:21Z` | `2026-12-03 09:01:21Z` | server never restarted |
| `amsdp` rows (org/branch/doctor/staff_user/assignment/grant/patient/appointment/queue/audit) | 421 / 268 / 605 / 1748 / 291 / 0 / 2994 / 2388 / 53 / 21,099 | identical | **no write reached the application database** |
| `amsdp_test` rows (same list) | 167 / 245 / 325 / 471 / 50 / 0 / 445 / 112 / 13 / 6,327 | identical | the tests cleaned up after themselves |
| Connections by database | `amsdp` only | `amsdp` only (23) | nothing lingers on `amsdp_test` |
| Containers | ten `healthy`, `Up 3 days` / `3 hours` / `about an hour` | identical uptimes, all `healthy` | **no container restarted or recreated** |
| Health endpoints | 8 ports `200`, frontend `200` | 8 ports `200`, frontend `200` | application unaffected |

### 11.6 Side effects observed, and the ones that cannot be claimed away

**What was written, precisely.** Row inserts and deletes inside `amsdp_test` only, on the tables named in §11.2, plus the
`purge_org` calls themselves — which are *not* audit-writing: `purge_org` never inserts into, rewrites or deletes an
`audit_events` row, and `amsdp_test`'s audit count is unchanged at 6,327. Nothing was written to `amsdp`, no volume was
touched, no container, network or `.env` was changed, and no database was created, dropped, reset, restored or migrated.

**What cannot be claimed.** `pg_stat_database` counters are **cumulative since the server started** (`stats_reset` is
`NULL`), so they cannot isolate this run: `amsdp` reads `xact_commit` 291,217 / `tup_inserted` 1,045 / `tup_deleted`
273, and `amsdp_test` 144,497 / 23,811 / 17,177. Those figures are recorded as context, **not** as a measurement of
this execution. Likewise, because the module's teardown removes everything it created, no row survives in `amsdp_test`
to point at afterwards — the durable evidence that the writes landed there is that the exact-count assertions
(`== 1` after seeding, `== 0` after the purge, `== 1` for the untouched neighbouring organisation) passed against a
live PostgreSQL round-trip, on a connection that had just re-proved its own `current_database()`.

### 11.7 G-1 — closed, and what closing it does *not* cover

**G-1 asked one thing:** *have the three PostgreSQL tests been executed on today's HEAD?* They have, against a database
whose identity was proved before and inside the run, with a green result and an unchanged application. **G-1 is closed**
for `1c33c4f` on the Windows workstation.

What remains open is stated so the closure cannot be read as more than it is:

| Id | State after this addendum |
|---|---|
| **G-2**, **G-3** | **Open, unchanged.** This addendum says nothing about CI run 191 or about job-log access; the published tree's red state is exactly as §6 measured it |
| **G-4** | **Open.** The negative-control harness is still uncommitted; this addendum does not touch it |
| **G-5** | **Open.** O-MP33-7's stale migration-head pin is untouched — and confirming it, `amsdp_test` and `amsdp` both sit at `d1a4c7e92b38`, so the chain head is real and the pin is the stale side |
| **G-6** | **Partially eased, not closed.** "VERIFIED" no longer rests only on 2 December: named tests passed on named artefacts *today* as well. It still does not mean "green tree" |
| **G-7** | **Open, untouched.** The 72 unexplained failures were not investigated; `O-CI-1` remains proposed and unauthorised |
| **G-8** | **Unchanged.** MP-33 stays open until the owner decides |

**Two limitations this run cannot escape.** (a) pytest's own output does not name the database; the target is established
by the pre-run identity probe, by `verify_session_identity` inside `purge_org` (which would have raised on any other
name), and by the application database's unchanged rows — a chain of three independent artefacts rather than one log
line. (b) The module's teardown is self-cleaning, so the writes cannot be demonstrated post-hoc by leftover rows; §11.6
records why the passing count assertions are the evidence instead.

### 11.8 Status, and what was and was not done to the installation

**Status, kept deliberately distinct:**

| Grade | Applies to |
|---|---|
| **IMPLEMENTED** | the `staff_doctor_assignments` delete inside `purge_org` — reachable, unchanged by this task |
| **TESTED** | the three PostgreSQL tests, **executed on `1c33c4f` against `amsdp_test` on 2026-12-06**: 3 passed, exit 0 |
| **VERIFIED** | confirmed by independent artefacts — the live `amsdp_test` identity probe, the unchanged `amsdp` row counts and audit count, the unchanged migration revision, the unchanged PostgreSQL start time and container uptimes |
| **PUBLISHED** | the tree tested is the published HEAD (`1c33c4f`); this addendum is published by the commit recorded in the register section that carries it |
| **DEPLOYED** | **not claimed.** Nothing was deployed by this task; the Ubuntu host remains at `e4c4796` |
| **ACCEPTED** | **not claimed, and not closeable by a passing test.** Only the Product Owner can sign O-MP33-6 (§7 of `.clinerules`) |

**What this addendum did not do.** No code, test, migration, schema, seed, `.env`, credential or configuration change;
no database created, dropped, reset, restored or migrated; no live `purge_org`; no deployment; no container, service,
volume or network act; no force-push or history rewrite; no edit to §5.4, §7 or §8 — they keep their wording and are
superseded by this addendum where they conflict (§6.6 precedent). The eleven unrelated public-website working paths
(five modified files, six untracked) were preserved and left unstaged.

**Document control.** Placement rule: `docs/testing/`, the file already registered there (§11 of `.clinerules`).
Append-only within this file; no other document was moved, renamed or overwritten, so **no migration-manifest entry
arises**. §10's `32,399 B / 440 lines` line describes the package *before* this addendum and is left as written;
measured after appending, the file is **48,430 B / 619 lines**. Register **§101** and Docs Index **Revision 148**
record this addendum.

*End of addendum A-1. Nothing here is ACCEPTED; O-MP33-6 remains IMPLEMENTED · TESTED · VERIFIED · NOT ACCEPTED until
the Product Owner signs it.*


