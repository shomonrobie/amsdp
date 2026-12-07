# AMSDP — P0-2: Migration-Head Test Correction (V1.0)

> **Task ID:** `AMSDP-P0-2-MIGRATION-HEAD-TEST-CORRECTION-2026-12-07`
> **Date:** 2026-12-07 · **Branch:** `hackathon-mvp` · **Repository:** `shomonrobie/amsdp`
> **Work package:** **P0-2** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2, **retargeted under
> explicit Product Owner instruction (Option A)** — the plan's stated target does not exist (§2 below).
> **Status:** the unsatisfiable assertion is **corrected and green locally**; **CI is still red** — this fix removes
> **one** of the 73 backend failures, and nothing here re-runs, dismisses or certifies the other 72. Audit finding
> **F-4** is answered for its real defect; the finding's *description* remains wrong (§9).
> **Changed:** one test file — `backend/tests/test_announcement_delivery_reference_contract.py` — **26 insertions,
> 3 deletions**. No migration, no application code, no workflow, no seed, no schema, no `.env`, no credential, no
> database, no service, no deployment.

---

## 1. Scope, authority, and what the order asked for

**What P0-2 asked for**, as recorded in the plan and in register §102 cause 3: *"the migration-head pin
(`test_the_chain_has_exactly_one_head`) that asserts the chain's head equals the test file's own revision. Replace it
with a head-set assertion pinned to the actual heads — asserted explicitly as `{head_a, head_b}` … In the same
package, repair or remove any other stale head pin in that family, with a declared negative control. Touching migration
files is limited to … if a merge revision is genuinely needed."*

**What the order also required.** §3 of the same order: if the migration graph contradicts the premise, **stop and
report the graph discrepancy — do not invent expected revision identifiers**. That clause is what this report obeys,
because the premise did not survive contact with the tree.

**The one authority note that matters.** The plan and the audit exist **only in the Windows working tree** — neither is
committed (`git log --all` has no commit for either) and neither is in `origin/hackathon-mvp`. They are the authority in
force here and are cited as such, but a reader of the repository alone cannot see them. That is **O-P0102-1** in
register §102, raised by P0-1 and **still open**; this report does not publish them.

---

## 2. The premise, checked: three findings that moved the target

Every one of these was verified before any edit, read-only, against the tree at **`89c60e0`**.

| # | The premise said | The tree says | Method |
|---|---|---|---|
| 1 | the failing pin lives in `backend/alembic/tests/test_migrations.py` | **no such file, and never was one** — no `backend/alembic/tests/` directory at all | `git ls-files backend/alembic` → `README`, `env.py`, `script.py.mako` + 23 version modules; `git log --all -- <path>` empty; `git ls-files '*test_migrations*'` empty |
| 2 | the pin reads `len(revs)` | **no tracked Python contains `len(revs)`** | `git grep -n 'len(revs)' -- '*.py'` empty; the string occurs only in the two *untracked* owner documents that describe the finding |
| 3 | the chain has **two heads** | the chain has **exactly one head, `d1a4c7e92b38`** — 23 revisions, no duplicates, no dangling parent | two independent, database-free computations agree: an AST parse of all 23 modules and Alembic's own `ScriptDirectory.from_config(...).get_heads()` |

**Finding 3 in detail, because it decides the whole package.** The migration `d1a4c7e92b38` (DR-WORK-04,
"add schedule change requests") declares `down_revision = 'c9a2f4b8d1e7'`. The merge revision `a9c4e1f7b2d8` has two
parents (`b3d7e91f6a24`, `f8a2b3c4d5e6`) and is long since merged. `b8e4c1a7d930` — the identifier the audit quotes as
a head — is **two revisions behind** `c9a2f4b8d1e7`, hence an ancestor of the single head, not a second head.

**Therefore: no merge revision, no `down_revision` edit and no new migration was needed or made.** Had the order's
premise been implemented literally — "assert the head equals `{head_a, head_b}`" — the result would have been a *third*
unsatisfiable assertion, pinning the chain to two heads it has never had.

---

## 3. The real defect: a stale pin in a different file, with different semantics

| | |
|---|---|
| **File** | `backend/tests/test_announcement_delivery_reference_contract.py` |
| **Lines at HEAD** | **128–141**, the assertion at **140** |
| **Assertion at HEAD** | `assert heads == {MIGRATION_PATH.stem.split("_")[0]}` — *"the chain's head must be this file's own migration"* |
| **This file's migration** | `c9a2f4b8d1e7` |
| **Why it passed once** | it was written **2026-12-01** in `fbf0ff5`, when `c9a2f4b8d1e7` **was** the head |
| **Why it can never pass again** | **`67b6aeb`** (DR-WORK-04, **2026-12-04**) chained `d1a4c7e92b38` on top of `c9a2f4b8d1e7`, and the head has moved forward since |
| **What the old failure said** | `AssertionError: expected one head, found ['d1a4c7e92b38']` |

**This is a stale pin, not a broken chain** — the same *signature* as **O-MP33-7** (P0-1's "Signature B"), but not the
same *defect*: the old assertion pinned **file identity** (my revision *is* the head), not a **count**. That distinction is
why the audit's F-4 description is wrong even though the defect F-4 points at is real.

**Timeline precision, so nothing is mis-attributed.** `67b6aeb` is **not** an ancestor of `f9d5394` (run 111, the first
red) nor of `7501366` (run 110, the last green). The head-pin therefore **did not start** the 84-run streak; it is a
**later, additional** red. P0-1's four-independent-causes conclusion stands unchanged.

---

## 4. The change, exactly

One file. The computation is untouched — it still parses every module in `backend/alembic/versions/`, collects
`revision` and `down_revision`, and derives `heads = revisions - parents`. What changed is **what the result is compared
against**, and what else the test is willing to notice.

**Before** (line 140):

```python
    heads = revisions - parents
    assert heads == {MIGRATION_PATH.stem.split("_")[0]}, (
        f"expected one head, found {sorted(heads)}")
```

**After** (new module-level constant at 135, assertion at 156, 26 insertions / 3 deletions):

```python
#: The head set the repository is expected to carry. One head today: DR-WORK-04
#: (``d1a4c7e92b38``) is chained onto ``c9a2f4b8d1e7``, so this module's own
#: revision stopped being the head on 2026-12-04 and an assertion pinned to it
#: could never pass again. The pin stays strict — an unexpected extra head, a
#: missing head or a re-pointed ``down_revision`` all fail. Moving it is a
#: one-line act; merging or re-basing the chain is a migration decision (D-2),
#: never a side effect of a test change.
EXPECTED_HEADS = {"d1a4c7e92b38"}


def test_the_chain_has_exactly_one_head():
    """Two heads make ``alembic upgrade head`` refuse — the a7c3f19d2b64 lesson.

    The expected value is the repository's *current* head set, not this module's
    own revision. Pinning ``c9a2f4b8d1e7`` made the assertion unsatisfiable the
    moment ``d1a4c7e92b38`` was chained onto it, and no product change could fix
    it — the red it produced said nothing about the migration it guarded.
    """
    ...
    assert heads == EXPECTED_HEADS, (
        f"expected heads {sorted(EXPECTED_HEADS)}, found {sorted(heads)}; "
        "move EXPECTED_HEADS in the commit that moves the head")
    # A head set alone cannot see a hole in the middle of the chain: delete a
    # middle revision and the survivor is still the only head, while
    # ``alembic upgrade head`` cannot reach it. A dangling parent is the tell.
    assert parents <= revisions, (
        "down_revision names a revision with no file: "
        f"{sorted(parents - revisions)}")
```

**What the assertion still refuses.** Same strictness, no weakness added:

- an **extra** head (the two-head condition the test exists for) — fails, listing both sets;
- a **missing** or renamed head — fails;
- a **re-pointed** `down_revision` that changes the head — fails;
- and now also a **dangling parent**, which a pure head-set comparison cannot see: deleting a middle revision leaves the
  survivor as the only head while `alembic upgrade head` cannot reach it.

**What it no longer does** is demand the property that made it unsatisfiable: that *this test file's own migration* be
the head. That was never a property of a healthy chain, it was a property of one afternoon in December.

**Why a constant rather than a bare literal.** The pin is now visible, named and greppable, and the failure message tells
the next person what to do (`move EXPECTED_HEADS in the commit that moves the head`). A new migration that becomes the
head will fail this test once, on purpose, in the commit that introduces it — which is the correct amount of friction,
and is exactly the friction the old assertion applied in the wrong place.


---

## 5. Verification: what was executed, and what each execution proves

Every run below is a real command executed on this workstation against this tree, with its output re-read from a file
before being written here. **No database was opened and none was needed** — the target for the pytest run was chosen so
that a connection would have been *impossible* (§5.1).

### 5.1 The module, under pytest — **17 passed, exit 0**

```
cd backend
AMSDP_DATABASE_URL=postgresql+psycopg2://nobody:nopass@127.0.0.1:5433/amsdp_test
python -m pytest tests/test_announcement_delivery_reference_contract.py -q -p no:cacheprovider --no-header
.................                                                        [100%]
17 passed in 0.41s
exit=0
```

Two things about that command are deliberate, and both are honest limitations avoided rather than hidden:

- **Why the DSN was set at all.** On this host the default DSN resolves to `amsdp`, and the suite's own guard refuses
  such a session **before the first test** (`common.test_safety.refuse_reserved_database`, `.clinerules`
  §13.5, D-PICK-2) — a correct refusal. The guard only *parses* the target name; the in-connection identity proof
  belongs to the delete operation, which keeps the session hook free of a database connection (`backend/conftest.py`
  279–291).
- **Why `amsdp_test` on `127.0.0.1:5433`.** `amsdp_test` is not a reserved name, and **nothing listens on port 5433 on
  Windows** (that port is meaningful on the Ubuntu host only). Every test in this module parses files with `ast`/`importlib`
  and asserts on the parsed values. Had any of them wanted a connection, the run would have **errored**, not passed. It
  passed — which is the proof that the module is database-free.
- **Before the fix the same command produced `1 failed, 16 passed`** (P0-1's evidence, and reproduced here as the
  negative control in §5.3). The delta is exactly the one assertion.

### 5.2 The corrected function, called directly — **PASSED**

Bypassing pytest entirely (import the module, call the function), which is independent of the pytest machinery and of
the collection guard:

```
function        = test_the_chain_has_exactly_one_head
modules parsed  = 23
observed heads  = ['d1a4c7e92b38']
EXPECTED_HEADS  = ['d1a4c7e92b38']
dangling parents= none

RESULT: PASSED
```

`23` modules is the whole `versions/` directory; the observed head set matches the pinned set; there is no dangling
parent in the real chain, so the new assertion is a genuine pass and not a vacuous one.

### 5.3 Negative control 1 — the assertion is live (**declared control: the pin widened to three heads**)

The pin was temporarily set to `{"d1a4c7e92b38", "c9a2f4b8d1e7", "b8e4c1a7d930"}` — three heads the chain does not have:

```
.......F.........                                                        [100%]
FAILED tests/test_announcement_delivery_reference_contract.py::test_the_chain_has_exactly_one_head
E   AssertionError: expected heads ['b8e4c1a7d930', 'c9a2f4b8d1e7', 'd1a4c7e92b38'],
    found ['d1a4c7e92b38']; move EXPECTED_HEADS in the commit that moves the head
E   assert {'d1a4c7e92b38'} == {'b8e4c1a7d93...d1a4c7e92b38'}
E     Extra items in the right set: 'b8e4c1a7d930', 'c9a2f4b8d1e7'
1 failed, 16 passed in 0.52s
exit=1
```

The corrected test **fails when the expectation is wrong**, fails on the intended assertion, and names both sets. A test
that passes everything proves nothing; this one is shown refusing a false expectation.

**Restoration, proved byte-for-byte.** The fixed file was backed up before the control and restored from that backup
afterwards. SHA-256 of the fixed file **before** the control and **after** the restore are the same value —
`BFB94157CBF913A7E170D783DA97B48DDD3913C546A360446374F00BFC2298B9` — the backup hash matches it, `git diff --numstat`
is again `26 3`, the control's marker string appears **0 times**, and the re-run after restoration is **17 passed,
exit 0**. The control left no trace in the tree.

### 5.4 Negative control 2 — the dangling-parent assertion (**no file touched**)

A pure head-set comparison cannot see a hole in the middle of a chain. That assertion was exercised without editing any
migration: the harness replaced the loader so the **root** revision reported `down_revision = 'ghost0000000'` while the
23 real files stayed exactly as they are.

```
RESULT: FAILED as intended
AssertionError: down_revision names a revision with no file: ['ghost0000000']
the ghost parent is named: True
```

The head set was untouched by that mutation (still `{d1a4c7e92b38}`), which is precisely why the second assertion had to
exist: the first one would have passed.

### 5.5 Static checks and non-regression

| Check | Result |
|---|---|
| `python -m py_compile` on the edited file | **exit 0** |
| tests collected by the module | **17**, unchanged before and after — no test was added, removed or renamed |
| `git status --porcelain -- backend/alembic` | **empty** — **no migration file was read-modified, added or deleted** |
| Alembic's own view of the chain | `get_heads() = ['d1a4c7e92b38']`, 23 revisions — unchanged by this package |
| Em dash / encoding | the file keeps its original UTF-8 bytes (`E2 80 94`); the diff shows only the intended lines |


---

## 6. What this package did **not** do

| Boundary | Evidence |
|---|---|
| No migration file created, edited, renamed or deleted | `git status --porcelain -- backend/alembic` → empty |
| No merge revision — none was needed (§2) | the chain already has one head; no `down_revision` was rewritten |
| No database opened, created, migrated, reset, seeded or dropped | the pytest target was unreachable by construction (§5.1); no `psql`, no `alembic` command was run |
| No application code touched | one file under `backend/tests/` |
| No CI workflow changed, and **no run re-triggered** | `.github/workflows/ci.yml` untouched; nothing was pushed to GitHub by this task before the publication in §10 |
| No claim that CI is green | 72 other backend failures and the frontend cause remain (P0-1 §5); this package removes **one** of 73 |
| No test added, removed, renamed or skipped | 17 collected before and after |
| Owner's working-tree material preserved | the five modified frontend files, nine untracked paths, the untracked plan, audit and public-website report — untouched, unstaged |
| No `git add -A`, no force-push, no history rewrite | files staged by explicit path only (§10) |
| The audit and the plan **not** amended | both are owner-controlled and untracked; the proposed corrections are **O-P02-2** (§9) |

---

## 7. Grading, by `.clinerules` §7, term by term

| Grade | Applies? | Basis |
|---|---|---|
| **IMPLEMENTED** | **yes** | the correction exists in `backend/tests/test_announcement_delivery_reference_contract.py` (245 → 268 lines) and is reachable; this report exists at the stated path |
| **TESTED** | **yes** | the module was **executed**: `17 passed`, exit 0, plus two declared negative controls (`1 failed, 16 passed`, and the dangling-parent assertion firing on `ghost0000000`), plus `py_compile` exit 0 |
| **VERIFIED** | **partial, and stated as such** | two *independent* executions agree — pytest and a direct function call that bypasses pytest entirely, plus Alembic's own `get_heads()`. What is **not** verified is the one artefact that matters most: **a CI run on the published commit**. The pipeline that has been red for 84 runs has not yet seen this fix |
| **ACCEPTED** | **no** | no Product Owner has signed it, and nothing here assigns that grade |

**F-4's status after this package.** The *defect* F-4 names is **answered**: the unsatisfiable pin is corrected and green
locally. The *description* F-4 gives — file path, `len(revs)` semantics, two heads — is **wrong on all three counts**
(§2), and correcting it is an act on an owner-controlled document, raised as **O-P02-2**. **F-1 stays OPEN**: a green run
over the whole pipeline is still required, and 72 other backend failures and the frontend cause stand between here and it.


---

## 8. Governance and Skill Compliance (`.clinerules` §6)

**Domains, by the §4 routing table.** *Database schema, migrations, indexes, data integrity* (the migration chain and its
head); *Backend API / service endpoints* only insofar as the test guards a schema contract; *Documentation* (§11 writing,
§12 reading). Two rows applied.

**Governing documents read or applied.**

| Document | How it was used |
|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` (§12 step 3) | read first, to locate the plan, the audit and the register; updated to **Revision 150** in the same task |
| `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` P0-2 (untracked, owner-controlled) | the work package definition; **its stated target was falsified**, so the retarget was raised rather than assumed |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` §2.8 F-4 / A-1 / Q3 (untracked, owner-controlled) | the finding being closed; its description was checked and found wrong, and is **not** silently rewritten |
| `docs/testing/AMSDP_P0_1_CI_Failure_Diagnosis_V1.0.md` | cause 3 (the head pin) and cause 4 (`cancel-in-progress`), and the 73-failure census this package dents by one |
| `.clinerules` §3 (non-negotiables), §7 (evidence), §9 (execution boundaries), §11 (output location), §12 (reading), §13.5 (database safety), §14 (publication) | the constraints this task was executed under; see §6 above and §10 below |
| `saas-multitenant-data.md` §4–5 and `saas-cicd-workflow.md` §3, **as adapted** by `AMSDP_Engineering_Governance_Assessment.md` §3 | the migration-integrity conventions the corrected assertion enforces (single head, no dangling parent, forward-only chain) |
| `backend/conftest.py`, `backend/common/test_safety.py` | read to establish *why* the pytest session was refused and whether the DSN it accepts could reach a database — it cannot connect from this hook |

**Skills.** **None installed** (`.clinerules` §5 verified: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`).
No skill was used, and none is claimed. Governance documents carried the work.

**Non-negotiables honoured.** No secret, token or credential was printed, stored or quoted — the run's DSN carries the
literal placeholder `nobody:nopass` and no real credential exists in it; the application's own credentials were never
read. No cross-tenant or authorisation behaviour is touched. No audit record was written or rewritten (no database
write of any kind). Nothing served as a substitute for server-side enforcement, because no enforcement changed.

**Deviations, and their authority.**

1. **The work package was retargeted** from the plan's `backend/alembic/tests/test_migrations.py` to the real file. This
   is a deviation from the *plan text*, made under an **explicit Product Owner instruction (Option A)** after the order's
   own §3 stop-and-report clause fired. It is not a silent substitution.
2. **A process-local `AMSDP_DATABASE_URL` was set** for the pytest invocation, to an unreserved name on a port where
   nothing listens. `.clinerules` §13 governs *database acts*; no database was contacted, and §5.1 explains why the run is
   itself the proof that none could be.
3. **No `amsdp_test` run, no CI trigger, no deployment.** §13.5 and §15.3 were respected: this is a code change that
   needs no data act, and publishing it (§14) authorises deploying it only within §15.


---

## 9. Open items raised by this package

| Id | State | Question / action needed |
|---|---|---|
| **O-P02-1** | **needs a decision** | **CI has not yet seen this fix.** Confirmation requires a run on the published commit; until then "the module is green" is a local, reproducible result, not a pipeline result. Nothing in this package triggered one |
| **O-P02-2** | **needs a decision** | The audit's **F-4** text (wrong path, wrong `len(revs)` semantics, "two heads") and the plan's **P0-2** text (same wrong path) remain uncorrected. Both documents are owner-controlled and untracked; the corrections are drafted but **not applied** — publishing or amending them is the owner's act (see **O-P0102-1**) |
| **O-P02-3** | **needs a decision** | The next migration to become the head will fail this test **once, by design**. Whoever writes it must move `EXPECTED_HEADS` in the same commit. A `pre-commit` reminder is not proposed here — it is only noted as friction accepted on purpose |
| **O-P0102-1** | **still open** | publish the plan and the audit, or confirm they are intentionally local |
| **O-P0102-2** | **still open** | `concurrency.cancel-in-progress: true` — remove or scope it, so a code push is not cancelled by the register push that follows it |
| **O-P0102-3** | **still open** | give the frontend job an annotation step, so a frontend failure is diagnosable without an authenticated account |
| **D-2** | **open, untouched** | P0-3 (isolating the booking `422`) is still **gated by D-2**. This package does not move it |
| **P0-5 / F-3** | **open, untouched** | the Node 22 / Node 24 differential |

**Carried forward, deliberately not touched.** P0-1's open questions, the 72-failure booking cause (P0-3, gated by
**D-2**), the frontend test cause (P0-5), MP-33 and `O-CI-1` are exactly as P0-1 left them.

---

## 10. Record, counts, and where this document was written

**Written to** `docs/testing/AMSDP_P0_2_Migration_Head_Test_Correction_V1.0.md` — the §11 location for executed-test
evidence, under the §11 filename convention. **No migration-manifest entry is due:** nothing was moved, renamed or
deleted; one file was created and one existing test file was edited.

**Counts, measured not assumed.** `docs/` `.md` files (filesystem) **273 → 274**; `docs/testing/` **11 → 12**;
Git-tracked `.md` under `docs/` **270 → 271** on publication, leaving the **three** untracked `.md` documents that belong
to the owner's programme (the plan, the audit, the public-website report).

**Publication.** The test correction, register **§103** and Docs Index **Revision 150** were staged by explicit path —
never `git add -A` — reviewed with `git diff --cached`, and published together on `hackathon-mvp` (§14). The commit's own
SHA cannot be cited inside it, so it is named by the follow-up commit that carries it (§93 precedent, as §100–§102 did).

**Verification evidence retained** outside the repository, in `E:\Temp\p02\`: `pytest_module.txt`, `final_pytest.txt`,
`neg_pytest.txt`, `verify_fixed.txt`, `final_direct.txt`, `neg_direct.txt`, `control_dangling_out.txt`, `restore.txt`,
`final_diff.txt`, `fixed_backup.py` (the byte-identical pre-control copy), `counts.txt`, `sizes.txt`, `eol.txt`. They are
working artefacts, not deliverables: everything needed to re-derive the claims above is a command in §5.

