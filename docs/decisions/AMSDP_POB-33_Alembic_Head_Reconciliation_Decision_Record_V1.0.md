# AMSDP — PO Decision `POB-33`: Alembic Head Reconciliation — No Merge Revision Is Required, and the Reported Second Head Does Not Exist

**Status:** `RECORDED · INSPECTED (2026-12-13) · NO MIGRATION PREPARED (none is necessary or possible) · NOT EXECUTED (nothing was executed) · NOT VERIFIED live (no schema change to verify)`
**Decision date:** 2026-12-13
**Recorded:** 2026-12-13
**Authority:** Product Owner directive `AMSDP-PO-VS02-DECISIONS-01` of 2026-12-13 to the AI delegation loop `AMSDP-AI-DELEGATION-LOOP-001`, §2 ("APPROVED FOR PREPARATION ONLY") and §3
**Responds to:** `VS-02` open item **`VT-OPEN-2`** — `docs/implementation/AMSDP_VS-02_Completion_Report_V1.0.md` §8 and §9, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §125.7
**Register position:** the next valid identifier after `POB-32` (same directive, same day). No earlier identifier is reused.
**Owner of this document:** the AI delegation loop. The *authorisation* is the Product Owner's; the inspection, the conclusion and the correction below are the agent's.

---

## 1. The authorisation, as issued

> **2. VT-OPEN-2 — Alembic migration reconciliation**
>
> **Decision: APPROVED FOR PREPARATION ONLY.**
>
> The two reported migration heads are: `d1a4c7e92b38`, `f8a2b3c4d5e6`.
>
> You are authorized to: inspect the complete Alembic migration graph; identify the ancestry and dependencies of both heads; inspect relevant database revision state without modifying it; **determine whether a merge revision is safe and necessary**; prepare a proposed merge revision; add documentation explaining its purpose, dependencies and expected effect; prepare validation and rollback considerations.
>
> **STRICT RESTRICTION:** do not execute the merge revision; do not run `alembic upgrade`, downgrade or any other migration command that changes database state; do not modify existing applied migrations; do not reset, seed or alter database records; do not claim the migration is executed or verified.

## 2. The finding, in one sentence

**There is one head, not two.** `d1a4c7e92b38` is the single head of a 23-revision chain that contains **one base** (`5f3fce6757cf`) and **one merge revision** (`a9c4e1f7b2d8`, whose parents are `b3d7e91f6a24` and `f8a2b3c4d5e6`). `f8a2b3c4d5e6` is therefore **a parent of an applied merge**, not a second head. The premise of `VT-OPEN-2` is false, so **no merge revision was prepared**: there is nothing to merge, and a fabricated merge would *create* the second head the item claimed to be fixing.

## 3. The inspection (steps 1 and 2 of the authorisation)

Two independent, database-free artefacts were taken on the tree produced by this directive, before any file was written:

| Artefact | Command | Result |
|---|---|---|
| Alembic's own script graph | `ScriptDirectory.from_config(Config('alembic.ini'))` → `get_heads()`, `get_current_head()`, `walk_revisions()` | `HEADS: ['d1a4c7e92b38']` · `CURRENT: d1a4c7e92b38` · `COUNT: 23` |
| The module sources | `grep '^revision' / '^down_revision'` over `backend/alembic/versions/*.py` | 23 modules, 23 distinct revision ids, no duplicate ids, no dangling parent |

The ancestry, oldest first (a `|--` line branches from the line above it):

```
5f3fce6757cf  (base; down_revision = None)
  ccf34da72c1b -> c7d3601e2486 -> 9d8a1f2b3c4d -> 3c8e5d0a9b2f
    -> a1f2b3c4d5e6 -> b7c1e4d90a52 -> d4b2c8e1f7a3 -> e6c1a9b3d5f8
       |-- f8a1b2c3d4e5 -> f8a2b3c4d5e6 -----------------|
       |-- f7d2b4c6e8a1 -> b3d7e91f6a24 -----------------|
                                                         v
                       a9c4e1f7b2d8  MERGE (parents b3d7e91f6a24, f8a2b3c4d5e6)
                         -> a7c3f19d2b64 -> c4d8e2a91f60 -> b2e5c7d91a04
                         -> d3f5a7b91c24 -> e1b7c4a9d236 -> f2c8d1a4b907
                         -> b8e4c1a7d930 -> c9a2f4b8d1e7 -> d1a4c7e92b38  HEAD
```

`a9c4e1f7b2d8`'s own header states it: `Revises: b3d7e91f6a24, f8a2b3c4d5e6`. The merge has existed since 2026-11-19 and has been applied — the database records it as an ancestor of the current revision.

## 4. The database state (step 3 — read-only)

No migration command was run. Each read is a `SELECT`, over the established SSH path (`.clinerules` §13):

| Target | Query | Result |
|---|---|---|
| `amsdp` (development/demo database of record) | `select version_num from alembic_version` | `d1a4c7e92b38` |
| `amsdp` | `select count(*) from alembic_version` | `1` — one row, one head |
| `amsdp` | `\dt platform_audit_events` | present — the `f8a2b3c4d5e6` migration **is applied** |
| `amsdp_test` (dedicated test database) | `select version_num from alembic_version` | `d1a4c7e92b38`, re-read by `_tools/amsdp_test_db_env.ps1 -Verify` |

`platform_audit_events` existing is the decisive read: a revision whose table is present cannot be an unapplied second head.

## 5. Was a merge revision safe or necessary? (step 4 — the question the authorisation asks)

**Neither.** Concretely:

1. **Not necessary** — the chain has one head and both databases already sit on it. There is no divergence for a merge to resolve.
2. **Not possible in the sense asked** — an Alembic *merge* revision takes two or more parents. With one head, a file declaring a single parent is not a merge; it is a wrapper step on a linear chain.
3. **Actively harmful** — a revision claiming a fabricated second parent creates a dangling reference and an `alembic upgrade` failure; a revision declaring itself a second head *manufactures* the very condition the item described.
4. **Contradicted by earlier work** — `docs/testing/AMSDP_P0_2_Migration_Head_Test_Correction_V1.0.md` §2 established on **2026-12-04**, from two independent computations, that the chain has exactly one head, and that `b8e4c1a7d930` (the identifier an earlier audit quoted) is an ancestor, not a head.

**No migration file was created, none was edited, and no migration command was executed.** The deliverable of the preparation is this analysis plus §6 and §7.

## 6. The existing guard, and where the false claim came from

The repository already pins the single head, and the pin is *live* — it asks Alembic rather than counting files:

```python
# backend/tests/test_announcement_delivery_reference_contract.py
EXPECTED_HEADS = {"d1a4c7e92b38"}
...
assert heads == EXPECTED_HEADS, (
    f"expected heads {sorted(EXPECTED_HEADS)}, found {sorted(heads)}; "
    "move EXPECTED_HEADS in the commit that moves the head")
```

That test passed in this cycle's regression run — an independent artefact, not a claim.

**The false `VT-OPEN-2` text was mine.** It was written into `docs/implementation/AMSDP_VS-02_Completion_Report_V1.0.md` §8, repeated in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §125.7, and repeated in `docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 184. The same index states the correct graph at its line ~4485 (*"one base (`5f3fce6757cf`), one merge revision (`a9c4e1f7b2d8` ← `b3d7e91f6a24`, `f8a2b3c4d5e6`), no dangling parents"*), so the repository carried both the right and the wrong statement for two days.

What this correction does, and does not, do:

| Act | Done? |
|---|---|
| Correct the VS-02 report's §8/§9, and mark the correction rather than deleting the original claim | yes |
| Correct the register entry (§126) | yes |
| Mark Revision 184's sentence as corrected in place, keeping the original text visible | yes |
| Delete or rewrite the history of the published documents | **no** — the wrong claim stays legible, with the correction attached |

The lesson recorded for later cycles: a migration-graph claim is verified by running the graph, never by reading a filename list. `f8a2b3c4d5e6` *looks* like a head because its name is not referenced by another filename — it is referenced by a **tuple** inside `a9c4e1f7b2d8`, which a filename-level reading misses.

## 7. Validation and rollback considerations (steps 6 and 7 of the authorisation, applied to the next schema change)

Although no revision was prepared, the checks a *future* migration must pass are now written down, because they are what would have caught this:

**Before writing any new revision**

1. `python -c "from alembic.script import ScriptDirectory; ...print(get_heads())"` (or `alembic heads`) must print **exactly one** id, and it must equal the `version_num` read from the target database.
2. The new module's `down_revision` must be that id — not a filename that merely looks terminal, and never a hand-typed guess.
3. `backend/tests/test_announcement_delivery_reference_contract.py` fails on any unexpected head, missing head or re-pointed `down_revision`; moving `EXPECTED_HEADS` is part of the commit that moves the head.

**After applying (separately authorised, never routine — `.clinerules` §15.3)**

4. `select version_num from alembic_version` equals the new revision in **both** `amsdp` and `amsdp_test`; the table has one row.
5. `alembic current` and `alembic heads` agree; the upgrade is idempotent (re-running changes nothing).
6. The business-record counts and the audit trail are unchanged except for the rows the change is meant to create.

**Rollback**

7. Application code and images roll back by the documented procedure (§15.4 F). **A database restore is never part of an automatic rollback.** A migration rollback is a separate, separately authorised act with its own evidence.
8. Nothing in this record authorises a downgrade: `downgrade()` in this chain is documented, not promised (see `a9c4e1f7b2d8`'s header on grant history).

## 8. What this record does not authorise

No migration was prepared, executed or applied; no schema, `alembic_version` row or business record was changed; no existing migration module was edited. The read-only `SELECT`s in §4 are the only database contact, and `.clinerules` §13.5 (no destructive act against `amsdp`/`amsdp_demo`) stands unchanged. A future schema change still needs its own approval, its own revision and its own evidence.

## 9. Governance and skill compliance

- **Applicable governance (`.clinerules` §4):** database schema, migrations, indexes, data integrity (`saas-multitenant-data.md` §4–5, `saas-cicd-workflow.md` §3 as adapted, the Alembic chain, `backend/common/models.py`); documentation placement (§11, `docs/decisions/`); the evidence standard of §7.
- **Skills:** **none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** no migration was executed on the strength of a preparation authorisation; no database content was modified; no claim of `VERIFIED` or `APPLIED` is made anywhere in this document; the correction of my own earlier claim is stated as a correction.
- **Level reached:** `INSPECTED`, with two independent artefacts plus two database reads. There is no `IMPLEMENTED`, `TESTED` or `VERIFIED` to claim, because the decision's outcome is *no change*.

