# AMSDP — P0-1: CI Failure Diagnosis (V1.0)

> **Task ID:** `AMSDP-P0-1-CI-FAILURE-DIAGNOSIS-2026-12-07`
> **Date:** 2026-12-07 · **Branch:** `hackathon-mvp` · **Repository:** `shomonrobie/amsdp`
> **Work package:** **P0-1** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2 (lines 43–55)
> **Status:** diagnosis **COMPLETE for the observable evidence**; **CI IS STILL RED — nothing in this report fixes,
> re-runs or dismisses a single failure.** It closes audit finding **F-1**'s diagnosis half only; F-1 stays open until a
> green run exists.
> **Read-only:** no application, test, workflow, migration, seed, schema, `.env`, credential or deployment change was
> made. No database was opened, no suite was executed, no service was touched. Every number below comes from the public
> GitHub API, the public job pages, `git` on this workstation and the source in this tree.

---

## 1. Scope, method, and the evidence that was reachable

**What P0-1 asked for** (plan, lines 47–54): the *first* failing step per workflow, the error signature, and whether the
red is **one root cause or several**, recorded in `docs/testing/`; read-only; *done when* "the failure is attributable to
a named cause with a log excerpt, or the report states plainly that the logs are unavailable".

**What was available.**

| Source | Reachable? | Used for |
|---|---|---|
| Public REST API `…/actions/runs` (2 pages) | **yes**, unauthenticated | the census of all **194** runs |
| Public REST API `…/runs/{id}/jobs` | **yes**, unauthenticated | per-run job and per-step conclusions, start/end times (24 runs) |
| Public job pages on `github.com` | **yes** | the published check-run **annotation** text |
| **Raw job logs** (`download logs`) | **NO — requires an authenticated account.** The `gh` CLI is not installed on this workstation and no GitHub connection is active | the frontend failure's *text* |
| `git` in `e:\amsdp`, the source tree | **yes** | bracketing the onset commit of each regression |
| Running the suites locally | **deliberately not done** (`.clinerules` §9) | — |

**Consequence, stated up front.** The backend job publishes its failures as **public annotations**
(`.github/workflows/ci.yml` step *Report pytest failures as annotations*, line 175), so the backend evidence is
**first-hand**. The frontend job publishes **no annotation body** — only `Process completed with exit code 1` — and its
log needs authentication, so the frontend's error text is **not recoverable unauthenticated**. Section 5 therefore
separates what is *confirmed* from what is *inferred*, and does not invent the missing text.

There is exactly **one workflow** in the repository — `.github/workflows/ci.yml` (14,832 B, `name: CI`) — carrying **two
independent jobs**: `Backend — pytest on PostgreSQL 16` and `Frontend — build and unit tests`. "Per workflow" and "per
job" are therefore the same question here, and both are answered in §3.

**Note on the documents this report cites.** The plan that defines P0-1 and the audit that records F-1…F-4 were read from
the **Windows working tree**, and **neither is published**: `git log --all` has no commit for either, and neither exists in
`origin/hackathon-mvp`. They are cited because they are the authority in force here, but a reader of the repository alone
cannot see them. This is disclosed as finding **O-P0102-1** in register §102, not silently relied on; publishing them is
the Product Owner's decision, not this diagnosis's act.

---

## 2. Census of the pipeline: what "red for 84 runs" actually is

All **194** runs were read (run numbers **1 … 194, none missing**), conclusion for conclusion:

| Conclusion | All runs (1–194) | Runs 110–194 |
|---|---|---|
| `success` | 29 | **1** (run **110** only) |
| `failure` | 80 | 39 |
| `cancelled` | 85 | 45 |

**Runs 111 to 194 inclusive are 84 runs, and not one of them succeeded.** That is the "84 runs" of the plan and of
`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` F-1: it is not 84 distinct defects, it is 84
consecutive runs with no green. The last green run is **#110**, commit **`7501366`**, 2026-12-03 06:26 — a **docs-only**
commit (`docs(demo): bring the 29-account credential sheet…`), which is why it was the last state that could pass: the
green belongs to the tree *before* `2b2b894`, not to `7501366` itself.

Of the 84: **39 genuinely failed** and **45 were cancelled** by the workflow's own concurrency rule (§4). Anything that
counts "84 red runs" as 84 product defects overstates the case by roughly a factor of two; anything that counts only the
39 failures understates how much CI evidence was destroyed.

**Sampled job-by-job** (24 runs: 111–121, 123, 130, 140, 150, 160, 167, 170, 180, 183, 186, 190, 192, 194). The pattern is
stable across both regimes:

- The **frontend job fails on every completed run** from 111 onward.
- The **backend job was `success` in runs 112, 116 and 119**, first failed in **121**, and fails on every completed run
  from **167** to **194**.

---

## 3. Per-workflow first failing step

Both jobs pass every step that could indicate an infrastructure problem — checkout, language setup, dependency install,
`alembic upgrade head`, `npm ci`, `npm run build`. **The red is test-level, not plumbing.**

| Workflow / job | **First failing step** | Steps before it (all green in every completed run sampled) | Signature |
|---|---|---|---|
| **CI · `Backend — pytest on PostgreSQL 16`** | **`Run backend tests (destructive class)`** — `ci.yml:134` (`python -m pytest -q --tb=line -m "not seed"`) | checkout, setup-python, PostgreSQL 16 service, install, `alembic upgrade head` | `FAILED` ids plus one `--tb=line` reason each, republished as **public annotations** by `ci.yml:175`; the job runs ~13 min before failing (run 167's backend job: 13 m 02 s) |
| **CI · `Frontend — build and unit tests`** | **`Run frontend tests`** — `ci.yml:315` (`npm test` → `node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/*.test.mjs`, `frontend/package.json:9`) | checkout, setup-node **22** (`ci.yml:303`), `npm ci`, `npm run build` | **`Process completed with exit code 1`** in **2–3 seconds**; no test name is published (measured: run 112 = 2 s, 121 = 3 s, 170 = 2 s, 194 = 2 s) |

The 2–3 second runtime is itself evidence: `node --test` over 70 files cannot have executed 700+ assertions and then
failed in two seconds. The suite **dies early and exits non-zero**, which is the signature of cancelled subtests rather
than of assertion failures (§5).

**A second, misleading step failure.** On cancelled runs the backend job reports `Run backend tests (seed class)` as
`failure` while the destructive step is `cancelled` (e.g. runs 111, 113, 114, 115, 117, 118, 120, 140, 150, 160). That
step is declared `if: always()` (`ci.yml:150`), so it starts *after* the destructive process was killed mid-run and fails
as an artefact of the cancellation. **Inferred, no product significance** — and its detail is invisible, because the
annotation step is skipped on a cancelled job.

---

## 4. Cluster C — concurrency cancellation: 45 of the 84 red runs produced no verdict at all

`ci.yml:23–25`:

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

The programme's publication cadence is *code commit, then a register/docs commit a minute or two later*. The second push
cancels the first run. The census shows this as an almost mechanical pairing — 111 `cancelled` / 112 `failure`,
119 / 120, 135 / 136 — and, decisively, as a **36-run hole**: runs **131 to 166 were all cancelled**, so there is **no
completed run at all** between 2026-12-03 13:12 (run 130) and 2026-12-05 08:17 (run 167). That hole is why the onset of
the backend regime in §7 **cannot be observed**, only bracketed.

| | |
|---|---|
| **Category** | CI configuration |
| **Grade** | **CONFIRMED** — the config line, the pairing and the 36-run hole are read directly |
| **Product impact** | none **directly**; it is why 54 % of the red runs carry no evidence, and why the diagnosis below could not be narrowed further |
| **Note** | Changing it is a workflow change and was **not** made — a read-only diagnosis does not alter the pipeline |

---

## 5. Cluster F — the frontend job: one new test file with an unclosed `test()` callback

**Onset is bracketed to a single commit.** Run **110** (`7501366`) had a green frontend job; run **111** (`f9d5394`) had
a failing one. The range `7501366..f9d5394` holds exactly two commits (`git log --oneline 7501366..f9d5394`):

```
f9d5394  docs(security): record the doctor scope review and correction (DR-SCOPE-01)   → 3 files, all docs, +408
2b2b894  fix(security): enforce the doctor role's assignment scope on every read (DR-SCOPE-01)
```

`f9d5394` touches nothing but `docs/` (verified with `git show --stat`: two `.md` files plus the register), so
**`2b2b894` is the only possible cause.** It shipped 21 files, one of them **new**:
`frontend/tests/doctor-scope-ui.test.mjs` (255 lines).

**The defect in that file is structural and measurable.** Two `test()` callbacks are opened and never closed, so the
rest of the file is registered as *children of a parent that has already finished*:

- Line **94** `test('an empty board says which of the three facts it is', () => {` — its body is never closed; the next
  closer in the file is line 115, which belongs to the test opened at line 109. The stray `});` at line **254** is the
  one that finally ends it.
- Line **162** `test('the panel renders the control from the helper…', () => {` — likewise never closed; the stray
  `});` at line **252** ends it, and the assertions at lines **249–251** (`data-audio-mode`, "never touches a queue
  endpoint") sit orphaned at the end of that body.

A mechanical scan of **all 71** `frontend/tests/*.test.mjs` files found this pattern in **exactly one file** — this one.
Of the file's **24** `test()` calls, **18** are registered inside the callback opened at line 94.

**This is not a new failure mode; it is a recurrence of a documented one.** The register records the earlier instance and
its mechanism twice:

> `AMSDP_Work_Package_Execution_Register_V1.0.md:3393` — "**Frontend job red on the CI runtime only.** Node 22.23.5: 712
> tests, **3 failed, 22 cancelled**, every failure `cancelledByParent` — three test files had a **missing `});`**, so the
> rest of each file became un-awaited children. **Node 24 finished them, which is why the local suite was green**".
> Fixed then by commit `4b3cf73`, after which the frontend job went green in runs 55–57.
>
> `…:629` — "two test files had an unclosed `test()` callback, so later tests were nested inside a finished parent.
> Node 24 tolerates it; Node 22 cancels them (`cancelledByParent`) — CI failed in ~1 s at `Run frontend tests` while
> `npm ci` and `next build` had both passed".

`2b2b894`'s own message reports "frontend 736 tests, **734 pass, 0 fail**, 2 pre-existing skips" — the *local* result,
on the workstation's Node 24. That is the same green-locally / red-in-CI split the register documented, produced the same
way: the author's runner tolerates nested tests, the CI runtime does not.

| | |
|---|---|
| **First failing step** | `Run frontend tests` (`ci.yml:315`) — the build had already passed |
| **Signature** | exit code 1 in 2–3 s, no test name, no annotation body |
| **Cause** | test code — `frontend/tests/doctor-scope-ui.test.mjs`, unclosed `test()` callbacks at lines 94 and 162 |
| **Onset commit** | **`2b2b894`** — the only code commit between the last green run and the first red one |
| **Root cause (one or several)** | **one** |
| **Grade — onset** | **CONFIRMED** (single-commit bracket, unique structural defect across all 71 test files, identical precedent documented) |
| **Grade — mechanism** | **INFERRED**: the `cancelledByParent` text itself could not be recovered, because the CI log requires authentication and this job publishes no annotation. The 2–3 s exit, the Node 22 pin at `ci.yml:303`, and the two prior register entries are the evidence that makes the inference strong rather than speculative. |

**Node 22 vs Node 24 is the *mask*, not the defect.** The defect is a missing `});`. Fixing the environment would hide it
again; fixing the file is what the register did the first time. The environment question itself is **P0-5** (audit F-3).

---

## 6. Cluster B1 — the first backend failure (runs 121–130): one dashboard test

The backend job was green at runs **112, 116 and 119** and red at **121**. Between run 119 (`e8ff2e1`) and run 121
(`f97c1d3`) there are exactly three commits, and only one touches code:

```
f97c1d3  docs(register): record DR-SCOPE-02 publication SHAs and the verified push      → docs
716482a  docs(doctor-scope): record DR-SCOPE-02 — scope, slip offer and count …        → docs
28af6ad  fix(doctor-scope): enforce schedule scope, gate slip actions, reconcile queue counts  → 21 files
```

So **`28af6ad` is the only possible onset commit for the first backend regression**, confirmed by the same logic as §5.
Its annotation for runs 121 and 130 carries a **single** failure:

> `tests/test_dashboard.py::TestDashboardToday::test_waiting_and_in_queue_are_different_populations`
> — `AssertionError: a completed entry has left the queue`

**This failure is no longer failing.** It does not appear anywhere in the 73-failure set of runs 167–194 (§7), so it was
fixed incidentally between run 130 (2026-12-03 13:12) and run 167 (2026-12-05 08:17) — the dashboard's scope and count
logic was rewritten in that window (`5a91f37`, `feat(dashboard): organization-wide scope for org_admin…`). It is
recorded here because it explains the *first* red backend job, not the one that exists today.

| | |
|---|---|
| **First failing step** | `Run backend tests (destructive class)` |
| **Signature** | one `FAILED`, `a completed entry has left the queue`, in the dashboard suite |
| **Onset commit** | **`28af6ad`** (bracketed to one code commit) |
| **Category** | application code — queue/dashboard count reconciliation |
| **Grade** | onset **CONFIRMED**; the failure itself is **SUPERSEDED** (absent from the current regime, so not re-verified as fixed — nobody has seen it pass) |

---

## 7. Cluster B2 — the backend regime that is failing today (runs 167–194)

Run 194's annotations were read in full and parsed: **73 `FAILED` lines**, in seven modules.

| Module | FAILED |
|---|---|
| `test_overbooking_api.py` | **24** |
| `test_tracking_tokens.py` | 12 |
| `test_sequence3.py` | 11 |
| `test_sequence4.py` | 10 |
| `test_e2e.py` | 9 |
| `test_facility_doctor.py` | 6 |
| `test_announcement_delivery_reference_contract.py` | 1 |
| **total** | **73** |

That is **the same 73** that audit finding **F-2** records — two independent artefacts agreeing, which is the strongest
corroboration available here.

### 7.1 Signature A — the patient cannot be found when booking (the dominant class)

Most of those 73 are one event seen from two angles. `--tb=line` gives either the status or the body of the same
refusal. Classified mechanically, the 73 unique annotation lines of run 194 divide like this — with **no line left
unclassified**:

| Observed form | Count | What it is |
|---|---|---|
| `AssertionError: {"detail":"patient not found"}` / `{'detail': 'patient not found'}` (and one `assert 'session' in '{"detail":"patient not found"}'`) | **44** | the refusal's **body**, surfaced where the test reads the response |
| `AssertionError: assert 422 == 201` | **17** | the refusal's **status** — the booking was expected to create and did not |
| `AssertionError: assert 422 == 404` | **1** | `test_another_organizations_doctor_cannot_be_overbooked` — the cross-tenant `404` is pre-empted by the booking refusal |
| `KeyError: 'appointment_id'` / `'queue_entry_id'` / `'room_name'` / `'id'` | **9** | **cascade**: the shared booking helper never returned an id, so the follow-on step cannot read one |
| `assert 0 == 1` | **1** | `test_11_the_slot_is_now_taken` — the count stayed at zero because nothing was created |
| `AssertionError: expected one head, found ['d1a4c7e92b38']` | **1** | Signature B (§7.2) — a different cause entirely |
| **total** | **73** | |

**72 of the 73 are Signature A or its cascade; exactly one belongs to Signature B.**

The pair comes from an **organisation-scoped patient lookup** in `backend/appointment/main.py`. On the booking path it is
at 1099–1101, inside `create_appointment` (`def` at 1025):

```python
# backend/appointment/main.py:1099–1101, under the comment "Verify patient exists and is in org"
patient = session.query(Patient).filter(Patient.id == data.patient_id,
    Patient.organization_id == auth.organization_id).first()
if not patient: raise HTTPException(422, "patient not found")
```

`422` is the status, `patient not found` is the detail, and the refusal is inside `create_appointment` — so the
"422 == 201" failures and the "patient not found" failures are **one root cause: booking no longer resolves a patient
that exists**. The same refusal appears a second time at line **2067**, on the walk-in path (`register_walk_in`, `def` at
2041), which strengthens rather than weakens the reading: **both** org-scoped lookups answer the same way, so a single
mismatch between the requesting principal's organisation and the stored patient rows explains both.

The remaining failures are the **cascade** of that refusal: the shared booking helper never gets an id back, so
`test_e2e.py`'s check-in, queue and audit steps fail with `KeyError: 'appointment_id'` / `KeyError: 'queue_entry_id'`,
`test_facility_doctor.py` with `KeyError: 'room_name'`, and `assert 0 == 1` where an appointment count stayed at zero.
`test_tracking_tokens.py` and `test_sequence3/4` fail on the same refusal.

**Why the lookup misses is not established.** The lookup line itself is unchanged since the initial service commit
(`git log -S'Patient.organization_id == auth.organization_id' -- backend/appointment/main.py` returns only `1448612`),
so the defect is in what feeds it — the patient rows, or `auth.organization_id`. In the bracketing window (§7.3) the two
commits that touch `backend/common/auth.py` are `4248d5e` (branch claims for the doctor picker; its diff adds no
`organization_id` change) and `b85f730` (no organisation hunk at all), and `backend/patient/main.py` is touched only by
`5a91f37`. None of them visibly rewrites the org derivation, which is why this is left **not isolated** rather than
guessed.

### 7.2 Signature B — a stale migration-head pin (a separate, independent cause)

`test_announcement_delivery_reference_contract.py:140` fails with — quoted verbatim from run 194's public annotations —
`AssertionError: expected one head, found ['d1a4c7e92b38']`. The test is `test_the_chain_has_exactly_one_head`
(lines 128–141) and its assertion (line 140) requires the set of heads to **equal the head of its own migration file** —
`c9a2f4b8d1e7`. Reading all **23** modules in `backend/alembic/versions/` (`revision` and `down_revision`, including the
tuple parents of the merge revision `a9c4e1f7b2d8`) shows the chain has **exactly one** head: **`d1a4c7e92b38`**, the
DR-WORK-04 migration, which was added on top of `c9a2f4b8d1e7` after this module was written. Every migration published
after this module therefore fails the test **by construction**: it is a **permanently unsatisfiable assertion**, the same
species as audit **F-4** and the plan's **P0-2**, and it belongs to that work package's family (with O-MP33-7's stale head
pin, **G-5**). It is **not** related to Signature A and will keep a red backend job on its own.

### 7.3 Onset: bracketed to six commits, and not observable

- Last completed backend verdict of the **B1** regime: run **130**, `dc34ddf`, 2026-12-03 13:12 (1 failure).
- First completed backend verdict of the **B2** regime: run **167**, `a6a863c`, 2026-12-05 08:17 (**already the full 73**).
- Between them: **runs 131–166, all cancelled** (§4). There is **no completed run in the window**, so no localisation is
  possible from CI evidence.

The code commits in `dc34ddf..a6a863c` that touch the modules the failures live in are exactly six — 41 commits lie in
the window, and `git log --oneline dc34ddf..a6a863c -- backend/appointment backend/patient backend/scheduling
backend/queuing` returns these six and nothing else:

| Commit | Subject | Touches |
|---|---|---|
| `4248d5e` | DR-WORK-03 branch sessions, picker, all-branches overview | `common/auth.py`, `patient/`, `appointment/` |
| `5a91f37` | organization-wide dashboard scope + **the tenant boundary on a named branch** | `patient/main.py`, `appointment/dashboard.py` |
| `67b6aeb` | DR-WORK-04 leave and schedule-change requests | `scheduling/`, `appointment/` |
| `b85f730` | SCHED-MULTI-DIM-01 P1: multiple time periods per configuration row | `scheduling/`, `common/auth.py`, `queuing/` |
| `28fa90d` | SCHED P2 read-only session preview, D-6 past `effective_from` | `scheduling/`, `appointment/` |
| `1deebd3` | D-6 on `POST /api/v1/schedules`, *two test defects corrected* | `scheduling/`, **six failing test modules** |

`1deebd3` is the only commit in the window that also touches the failing **test** modules, which makes it as plausible a
source as the five application commits. **This report does not pick one.** Isolating it is P0-3 work, and P0-3 is gated
by decision **D-2**.

### 7.4 It is a deterministic regime, not a flake

The published failure set on run **167** (2026-12-05 08:17, `a6a863c`) and on run **194** (2026-12-06 15:15, `4ff453b`)
is the same set — same modules, same lines, same reasons — 31 hours and many commits apart. Every completed run from 167
to 194 that was sampled (167, 170, 180, 183, 186, 190, 192, 194) fails the same step. Nothing here is intermittent.

| | |
|---|---|
| **First failing step** | `Run backend tests (destructive class)` |
| **Signature A** | `422 WHERE 201` + `patient not found` from `appointment/main.py:1101`, then the `KeyError` cascade |
| **Signature B** | `expected one head, found ['d1a4c7e92b38']` — stale head pin |
| **Root cause** | **two** independent causes (§7.1, §7.2) |
| **Grade — Signature A site** | **CONFIRMED** (one code site produces both observed forms; the 73-count is corroborated by F-2) |
| **Grade — Signature A trigger** | **UNKNOWN / not isolated** (six candidate commits, zero completed CI runs in the window) |
| **Grade — Signature B** | **CONFIRMED** — the assertion is read in the tree and is unsatisfiable by construction |
| **Category** | A: application code or its inputs; B: test code |

---

## 8. Attribution: one root cause or several?

**Four causes, not one** — and the count matters, because fixing any single one leaves the pipeline red:

| # | Cluster | Cause | Category | Grade |
|---|---|---|---|---|
| 1 | **F** (frontend, runs 111→194) | unclosed `test()` callbacks in `frontend/tests/doctor-scope-ui.test.mjs` (lines 94, 162) introduced by **`2b2b894`** | test code | **CONFIRMED** onset · **INFERRED** mechanism (no log text) |
| 2 | **B2·A** (backend, runs 167–194) | booking refused: `POST /appointments` cannot resolve the patient — `appointment/main.py:1099–1101` returns `422 patient not found`; **72 of the 73** failures are this or its cascade (44 direct, 17 `422`/201, 1 `422`/404, 9 `KeyError`, 1 zero count) | application code / its inputs | **CONFIRMED** site · **UNKNOWN** trigger |
| 3 | **B2·B** (backend, runs 167–194) | `test_the_chain_has_exactly_one_head` pins the head to its own migration; the chain's head is `d1a4c7e92b38` | test code (unsatisfiable assertion) | **CONFIRMED** |
| 4 | **C** (45 of 84 red runs) | `cancel-in-progress: true` couples the red count to the push cadence and erased runs 131–166 | CI configuration | **CONFIRMED** |

Cluster **B1** (the dashboard test, runs 121–130) is a fifth, historical cause: real when it appeared, **superseded**
now, and never observed passing again.

**Not implicated, having been checked:** authentication and install steps (green throughout); the PostgreSQL service
container (healthy; `alembic upgrade head` passes before the tests fail); `npm ci` / `next build` (green; the frontend
fails in `npm test`); flakiness (identical failure sets 31 hours apart); the test database being absent (the suite reaches
assertions, so it connected).

---

## 9. What could not be determined, and why

| Gap | Why | Consequence |
|---|---|---|
| The **frontend failure's literal text** (`cancelledByParent` and the file it names) | job logs require an authenticated GitHub account; `gh` is absent here and no GitHub connection is active; this job publishes **no annotation body** | §5's mechanism is graded **INFERRED**; the onset commit is still **CONFIRMED** by the single-commit bracket and the unique structural defect |
| The **backend trigger commit** (which of the six) | runs **131–166** were all cancelled; no completed run in the window | P0-3's job, gated by **D-2** |
| Whether the **422 trigger** is data (a patient row outside the principal's org) or code (`auth.organization_id`) | requires executing the suite against a database — excluded by `.clinerules` §9 and by the §13.5 destructive-test rules | stated as **not isolated**, not guessed |
| **Check-run annotation bodies for the frontend job** | the API returns them only with a token; the public summary field is empty | same as row 1 |
| A **complete** sampling of every run | the unauthenticated API allows 60 requests/hour and the allowance was largely consumed by the census; 24 runs were sampled | the conclusion rests on 24 sampled runs plus the full-run census; no completed run sampled contradicts the pattern |
| The **published** text of the plan and the audit this report cites | both exist only in the Windows working tree and are not in `origin/hackathon-mvp` | cited as the authority in force, with the gap disclosed here and as **O-P0102-1** in register §102 |

**A note on the truth of this session's working.** Several intermediate findings were produced by commands whose stdout
was discarded by the shell integration; those findings were **re-derived into files and re-read** before being written
here. Every fact in this report was re-checked against a file or a fetched source in this session. Nothing is carried
over on memory.

---

## 10. What this report does not claim

- **It does not claim CI is fixed, green, or closer to green.** Not one test was executed, not one run was re-triggered,
  no workflow, test, application, migration or seed file was changed.
- **It does not grade itself VERIFIED.** Titles and statuses follow `.clinerules` §7: this document is **IMPLEMENTED**
  (it exists and is reachable) and its evidence is **second-hand-from-the-pipeline** — public API and public pages, read
  in this session. It is **not ACCEPTED**: no Product Owner has signed it. Grading is the Product Owner's act.
- **It does not close F-1.** F-1 asks for a green CI run. F-1's *diagnosis* half is now answered; the finding stays open.
- **It does not revive or resolve `O-CI-1`.** No CI-configuration decision is taken or proposed here beyond naming
  Cluster C as a cause.
- **It does not assert the dashboard failure of §6 is fixed** — only that it no longer appears.
- **It does not fix causes 2 or 3** of §8. The causes are named; the repairs belong to P0-2 (Signature B / F-4 family)
  and P0-3 (Signature A), and P0-3 is gated by **D-2**.

---

## 11. Follow-ups

| Ref | Action | Gate |
|---|---|---|
| **P0-2** | repair the *packet* of unsatisfiable migration-chain assertions, including §7.2's stale head pin and O-MP33-7 / G-5 | plan-declared work package; needs approval to change test code |
| **P0-3** | isolate which of the six window commits broke booking; decide code vs data; then fix | **gated by D-2** |
| **P0-5** | the Node 22 / Node 24 differential (audit **F-3**) — the reason §5 was green locally | plan-declared; a workflow change |
| **New (Cluster C)** | decide whether `cancel-in-progress: true` should be removed or scoped so that a code push is never cancelled by the register/docs push that follows it | **needs a Product Owner decision** — not proposed as pre-approved |
| **New (evidence)** | give the frontend job an annotation step like the backend's (`ci.yml:175`), so a future frontend failure is diagnosable without an account | **needs a Product Owner decision** |
| **Practice** | stop reading "84 red runs" as 84 defects; read "39 failures + 45 cancellations, 4 causes" | documentation practice, no gate |
| **New (publication)** | publish the plan and the audit this diagnosis rests on — both are untracked in the Windows tree and absent from `origin/hackathon-mvp` (**O-P0102-1**) | **needs a Product Owner decision** |

---

## 12. Governance and skill compliance (`.clinerules` §6)

**Docs read before acting (§12).** `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation index, read first);
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` (P0-1 definition, §2);
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (prior frontend `cancelledByParent` history at ~3349–3400 and
~626–634; §101 tail); the workflow `.github/workflows/ci.yml`; `frontend/package.json`;
`frontend/tests/doctor-scope-ui.test.mjs`; `backend/appointment/main.py`;
`backend/tests/test_announcement_delivery_reference_contract.py`; `backend/tests/test_overbooking_api.py`;
audit finding ids F-1…F-4 as cited by the plan.

**Applicable governance (per §4 routing).** *Documentation / reporting* row and *Docker, deployment, infrastructure /
CI* row: `saas-cicd-workflow.md` **as adapted** by
`docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3 — specifically its **"honest CI state"** requirement,
which is why §2 distinguishes *failed* from *cancelled* and why §1 and §10 state what was not obtainable. *Audit and
reporting* row: `saas-observability.md` as adapted, in the sense of not overstating an inferred cause as a confirmed one.
The **evidence standard** (§7) is applied term by term in §10.

**Skills.** **No skill is installed in this workspace** — verified: no `.clinerules/skills/`, no `.claude/skills/`, no
repo `skills/` directory, no Cline skill configuration. **No skill was used, and none is claimed.** Governance documents
stood in, as §4 prescribes for an empty skill slot, and this report says so rather than implying skill use.

**Non-negotiables honoured.** No secret, token, connection string or credential was read, echoed or written (§3, §12
"secrets never travel"); the API calls were unauthenticated and carried no credential. No database was opened, changed,
seeded or reset (§13). No destructive git act; nothing was rewritten. **No capability is claimed that was not performed**:
the report says which evidence was unreachable instead of filling the gap (§3).

**Execution boundary.** `.clinerules` §9 was followed: **no test suite was run, no server started, no service touched** —
the diagnosis rests on published CI evidence, `git` history and source reading. Files written: **this report only**,
plus the two bookkeeping edits (§11 register, §12 index).

**Deviations and open items.** (a) The frontend log text is unobtainable without an authenticated GitHub connection —
raised in §11 as a follow-up rather than worked around. (b) The unauthenticated rate limit capped the per-run sampling at
24 runs. (c) Cause 2's trigger is left unisolated by design, because isolation requires executing the suite and D-2 has
not authorised that work.

---

**Related documents.** `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` (P0-1…P0-5);
`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` (F-1…F-4, G-5);
`docs/testing/AMSDP_Backend_Test_Execution_Report_V1.0.md`; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
(§102 records this diagnosis).

**Change history.**

| Version | Date | Change |
|---|---|---|
| **V1.0** | 2026-12-07 | First issue. Read-only CI failure diagnosis: 194-run census, per-job first failing step, four named causes (frontend unclosed `test()` callbacks from `2b2b894`; booking `422 patient not found` from `appointment/main.py:1101`; the stale migration-head pin; concurrency cancellation), one superseded cause, and an explicit statement of the evidence that could not be obtained. **CI remains red.** |

