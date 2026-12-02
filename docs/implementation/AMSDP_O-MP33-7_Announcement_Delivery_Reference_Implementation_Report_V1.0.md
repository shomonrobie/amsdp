# AMSDP O-MP33-7 — Announcement Delivery Records Outlive Their Queue Entry

**Implementation report — Version 1.0 — 1 December 2026**
**Author:** Cline (agent). **Decision of record:** Product Owner, 1 December 2026, Option A *approved in principle*
(`docs/decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md` §14).
**Status: IMPLEMENTED · TESTED · VERIFIED (CI run 82) · ACCEPTED by the Product Owner (2 December 2026) · APPLIED to
the Ubuntu-hosted `amsdp` development/demo database (2 December 2026, `b8e4c1a7d930 → c9a2f4b8d1e7`) ·
runtime-VERIFIED there (§11). The status line this replaces read "NOT APPLIED … NOT ACCEPTED"; that was accurate until
the owner's decisions of 2 December 2026, is preserved in §10, and is superseded by §11. Nothing here is a production
deployment or a production-readiness claim.**

---

## 1. The decision this implements

`queue_announcement_deliveries` is the persistent record that a queue call *was* actually announced (POD-4), and a
row is never deleted. Its `queue_entry_id` was `NOT NULL` with a plain foreign key (NO ACTION), so the record's
preservation depended on the entry it points at never being deleted: deleting the entry raised a foreign-key
violation, and any cleanup that removes queue entries had to know about the announcement table to get past it.

The Product Owner approved, in principle, making the column nullable and changing the delete behaviour to
`ON DELETE SET NULL`, with ten implementation conditions. This report states what was built against each of them,
what was tested, what was **not** tested, and what was deliberately left alone.

## 2. What changed — five files, and nothing else

| File | Size | Change |
|---|---:|---|
| `backend/alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py` | **11,673 B / 256 lines** | new revision, `down_revision = 'b8e4c1a7d930'`; nullable column + `SET NULL` delete rule, both guarded by catalogue reads |
| `backend/common/models.py` | — | `:1046–1049` — the column is nullable and declares `ondelete="SET NULL"`; `:1024–1037` — the docstring records what a NULL reference means and cites **Business Rules §39.8** instead of the non-existent "W2 reliability report, section 5.3" |
| `backend/queuing/announcements.py` | — | `:37–43` module docstring (the row outlives its entry; a NULL is reported as `null`); `:155–158` `_delivery_view` note; `:200–210` explicit `None`-safe doctor/assistant guard |
| `backend/tests/test_announcement_delivery_reference_contract.py` | **11,084 B / 245 lines** | 17 source/schema tests, no database needed — **all run and passing here** |
| `backend/tests/test_announcement_delivery_set_null.py` | **12,281 B / 275 lines** | 6 PostgreSQL behavioural tests — **collected, unexecuted here**, run on CI |

## 3. The migration, step by step

1. **Guard on existence.** `inspector.has_table` first; a database without the table is left alone.
2. **Read the nullability.** `pg_attribute.attnotnull` (`_NOTNULL_QUERY`, `:139–144`). Only if the column is still
   `NOT NULL` is `op.alter_column(..., nullable=True)` executed. On a database already migrated the upgrade is a
   no-op — forward-only *and* idempotent, checked rather than assumed.
3. **Discover the foreign key.** `pg_constraint` joined to `pg_attribute` through `conkey` (`_FK_QUERY`, `:126–135`),
   filtered on `contype = 'f'` and this column, reading `conname` and `confdeltype`. The constraint was created
   **unnamed** by `a7c3f19d2b64:82`, so PostgreSQL generated its name; discovering it is the difference between a
   migration and a guess. A non-PostgreSQL connection degrades to `inspector.get_foreign_keys` instead of raising.
4. **Replace the delete rule only if it is not `SET NULL`.** PostgreSQL cannot amend a delete rule in place, so the
   constraint is dropped **by its discovered name** and re-created with `ondelete='SET NULL'` under the same name.
   `confdeltype = 'n'` on a second run is the idempotency read. `CASCADE` appears nowhere.
5. **Downgrade refuses.** `_refuse_if_orphans` (`:195–209`) counts rows with a NULL reference and raises
   `RuntimeError` **before any DDL** (`:245`), because restoring `NOT NULL` would require inventing an entry id and the
   alternative — deleting the rows — would destroy the history this decision exists to preserve. Only after that gate
   does it restore the `NO ACTION` rule and then the `NOT NULL` column.

The revision touches no index: `idx_queue_announcement_entry` is left alone because a PostgreSQL B-tree already omits
rows whose key is NULL, and `idx_queue_announcement_org_time` is unaffected either way. It writes no data: there is no
`op.execute`, no `UPDATE`, no `DELETE`, no backfill.

## 4. The readers, and the one behavioural edge

Every reader of the column was re-read from the tree, not recalled:

| Reader | What a NULL does |
|---|---|
| `announcements.py` `_delivery_view` | reports `"queue_entry_id": null` — deliberately **not** normalised to `""`, so "the entry is gone" and "no id was recorded" stay different statements |
| `announcements.py:200–210`, doctor/assistant scope on the outcome route | a NULL reference means no doctor is left to scope against, so the caller receives the same **404** `announcement delivery not found` as for a delivery it cannot see — never 403, never a settlement on an unscoped guess |
| `announcements.py:278–291`, the claim `INSERT` | unaffected: a claim always carries a live entry (`entry.id`), so it can never write NULL |
| `announcements.py:295–296`, duplicate-claim lookup | keyed on `call_event_id`; never reads the reference |
| `announcements.py:221–236`, audit payload | writes `queue_entry_id` into the append-only trail as data, which keeps its own copy — a NULL reference does not remove the identifier from the audit record |

The frontend was checked too: `frontend/lib/announcements/*.js` and `QueueAnnouncements.js` never read
`queue_entry_id` from a delivery response; they use `delivery_id` and `event_id`. No consumer changes behaviour.

The one **documented edge**, recorded rather than hidden: a delivery left in `requested` whose entry has been deleted
can no longer be resolved by a doctor or assistant (404), because there is no doctor to scope the request against. A
receptionist or administrator holding `queue.manage` can still settle it, and
`test_a_desk_user_can_still_settle_the_surviving_record` asserts exactly that.

## 5. Tests: what they prove, and what they do not

### 5.1 The contract tests — run here, 17 passed

`backend/tests/test_announcement_delivery_reference_contract.py` asserts, from the model, the migration source and the
reader source, and needs no database:

- the column is nullable, its single foreign key targets `queue_entries.id`, and its rule is `SET NULL` — with a
  companion assertion that **no** foreign key on the table is `CASCADE`;
- `organization_id` is still `NOT NULL`, and `call_event_id` is still `NOT NULL` **and** the table's only unique
  column;
- both indexes are exactly as they were;
- the revision is chained to `b8e4c1a7d930` and the tree has **exactly one head** (`c9a2f4b8d1e7`) — computed by
  importing every revision module and subtracting parents from revisions, so the two-head failure recorded in
  `a7c3f19d2b64`'s docstring cannot recur unnoticed;
- the migration discovers the constraint name (`pg_constraint`, `conname`, `confdeltype`), is guarded
  (`has_table`, `_column_is_not_null`, `_foreign_key`), drops no table and no index;
- it runs **no** data statement, contains no `DELETE FROM`/`TRUNCATE`/`RETENTION_DAYS`, and calls no delete or purge
  helper (approval condition 6);
- the downgrade refuses **before** it alters anything (approval condition 5);
- the delivery view reports a NULL as `null` and never coerces it to `""`;
- the doctor/assistant guard handles a missing entry and the non-disclosing 404 text is intact;
- no module anywhere in `backend/` (excluding tests and migrations) issues a `QueueAnnouncementDelivery….delete()`;
- `purge_org` still knows nothing about announcements;
- `models.py` no longer cites the non-existent "W2 reliability report, section 5.3" and does cite **§39.8**
  (approval condition 7).

Result on this workstation: **`17 passed in 0.79s`**. That is why the module is a *contract* module: it can run where
PostgreSQL cannot.

### 5.2 The behavioural tests — collected here, unexecuted

`backend/tests/test_announcement_delivery_set_null.py` (6 tests) does what a source guard cannot:

1. `test_a_delivery_survives_the_deletion_of_its_entry` — delete the entry, then read the row back: it exists, its
   reference is NULL, and its `call_event_id`, organization and branch are unchanged.
2. `test_purge_org_keeps_the_announcement_record` — the suite's own cleanup now succeeds and preserves the record it
   used to block.
3. `test_the_doctor_gets_the_non_disclosing_404_once_the_entry_is_gone` — 404 with the unchanged detail, and the row
   is still `requested` (nothing settled on a guess).
4. `test_a_desk_user_can_still_settle_the_surviving_record` — 200, `status: completed`, and the body reports
   `queue_entry_id: null`.
5. `test_the_live_catalogue_carries_set_null` — reads the live catalogue and asserts `confdeltype = 'n'` with a
   nullable column, which is what proves CI's `alembic upgrade head` actually applied this revision.
6. `test_the_downgrade_refuses_while_a_null_reference_exists` — a real orphan row makes `_refuse_if_orphans` raise,
   and the schema is unchanged afterwards.

Each test builds a throwaway organization through `tests/amsdp_test_support.py`, keeps the reference rows
(`audit_events` points at them and the trail is append-only) and removes its own business rows in foreign-key order.
They fail at setup where no database exists; they are **not skipped**, because a skipped test would let a report claim
coverage it does not have. **Unexecuted status is therefore reported, never rounded up to passing.**

## 6. Verification status (`.clinerules` §7)

| Claim | Status | Evidence |
|---|---|---|
| The migration, model column, reader guard and both test modules exist and are reachable | **IMPLEMENTED** | the five files in §2 |
| The contract properties hold in this tree | **TESTED** | `17 passed` — `backend/tests/test_announcement_delivery_reference_contract.py` |
| The revision chain is linear with one head | **TESTED** | `alembic heads` → `c9a2f4b8d1e7 (head)`; `scripts/que-006-w3-voice-config/check_migration_graph.py` → 22 revisions, `heads: c9a2f4b8d1e7` |
| `ON DELETE SET NULL` actually preserves the row on PostgreSQL | **UNEXECUTED** | the six tests in §5.2; no disposable database reaches this workstation |
| The row survives `purge_org` | **UNEXECUTED** | as above |
| The doctor/assistant 404 behaves as described against a live route and a real row | **UNEXECUTED** | as above; the source-level guard is TESTED |
| The migration has been applied anywhere | **NOT APPLIED** | `alembic upgrade` was not run; approval condition 10 |
| O-MP33-7 is closed | **NO — stays OPEN** | nothing is VERIFIED until a CI run is green and a deliberate application confirms the catalogue |
| Product Owner acceptance | **NOT ACCEPTED** | awaiting review of this report |

## 7. What was deliberately not done

- **No migration was run**, not on `amsdp`, not on `amsdp_demo`, not even read-only against either — approval
  condition 10. `alembic heads` is offline; nothing was executed against a database, and nothing was sent to the
  Ubuntu host.
- **No retention or deletion mechanism.** Approval condition 6. Business Rules §39.8 still governs: history is kept
  until an approved policy says otherwise, and nothing purges announcement rows automatically. No sweeper, no cron,
  no `DELETE`.
- **No change to `purge_org` or any fixture.** The fix belongs in the foreign key. Had the helper needed to delete
  deliveries to survive, the history would be going with the entry.
- **No response-shape change** beyond a nullable field. `queue_entry_id` can now be `null`; no field was added,
  removed or renamed, and the `reason`/`outcome_at` conventions are untouched.
- **No product behaviour was re-pointed.** The routes, permissions, capability checks, audit actions and 404 text are
  exactly as they were.

## 8. Observations, deviations and open items

1. **Deviation from the brief, recorded:** the brief listed normalising `queue_entry_id` to `""` as *proposed, not
   performed*. This report keeps it as `null` and pins that with a test. Rationale in §4 and in the docstring.
2. **Defect fixed as approved (condition 7):** `models.py:1024` cited "the W2 reliability report, section 5.3", a
   section that does not exist. It now cites Business Rules §39.8.
3. **Observation, not fixed:** `backend/queuing/tests/test_queue.py:109–118` clears `queue_announcement_deliveries`
   **globally** in an autouse fixture (`session.query(QueueAnnouncementDelivery).delete()`), because the deliveries
   there referred to entries it was about to delete. With the new delete rule that workaround is no longer required —
   but the fixture is a test-scope decision of a different work package (QUE-006/W2), it is not a production code
   path, and this work package deliberately does not touch it. Recorded here so the next reader knows why it is there
   and that it can now be retired deliberately.
4. **Open — O-MP33-7 remains OPEN.** It closes only when a CI run containing this revision is green **and**
   `test_the_live_catalogue_carries_set_null` passes there, and when an approved application to a real database
   confirms `confdeltype = 'n'` with `attnotnull = false`.
5. **Open — applying the migration is a separate decision.** The owner's approval covered implementing it. Applying
   it to the Ubuntu `amsdp` (or a disposable database, or rebuilding images) needs its own approval, its own backup
   (`_tools/pg_backup.sh`) and a recorded `alembic current` before and after.
6. **Open — the retention policy.** These rows are now guaranteed to survive their entries; how long they are kept is
   still governed by BR §39.8's prohibition on automatic purging, and no policy exists yet.
7. **Unchanged dependency:** O-MP33-4's window run and O-MP33-6's CI half remain the reasons MP-33 is open. Nothing in
   this work package touches either.

## 9. Governance and skill compliance

- **Governance applied:** `.clinerules` §1 precedence (verified runtime state → owner instructions → project
  governance); §2 routing — the task spans *database schema, migrations, indexes, data integrity* and *backend API /
  service endpoints*, so `saas-multitenant-data.md` §4–5 and `saas-cicd-workflow.md` §3 apply **as adapted** by
  `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3; §3 non-negotiables (tenant key is
  `organization_id`, audit trail append-only, forward-only idempotent migrations, no capability claimed without
  verification, cross-tenant/cross-branch denial is 404); §6 compliance reporting (this section); §7 evidence standard
  (§6 above keeps IMPLEMENTED / TESTED / VERIFIED / ACCEPTED apart); §9 execution boundaries; §11 placement (this
  report is an implementation report, so `docs/implementation/`); §12 reading policy; §13.1–§13.5 environment and
  test-database safety; §14 git authority.
- **Documents and code read in this session:** `docs/governance/AMSDP_Docs_Index_V1.0.md`;
  `docs/decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`;
  `docs/product/AMSDP_Business_Rules_V1.0.md` §39.8; `backend/common/models.py`;
  `backend/queuing/announcements.py`; `backend/queuing/events.py`;
  `backend/alembic/versions/a7c3f19d2b64_add_queue_announcement_deliveries.py`,
  `b8e4c1a7d930_add_appointment_overbooking.py` and the whole revision chain;
  `backend/tests/amsdp_test_support.py`; `backend/tests/test_purge_org_contract.py`;
  `backend/tests/test_purge_org_assignments.py`; `backend/tests/test_overbooking_contract.py`;
  `backend/queuing/tests/test_queue.py`; `backend/common/permissions.py`; `.github/workflows/ci.yml` (the PostgreSQL 16
  service and the `alembic upgrade head` step that makes the behavioural tests meaningful);
  `scripts/que-006-w3-voice-config/check_migration_graph.py`.
- **Skills:** **none installed** in this workspace (`.clinerules` §5 — verified again: no `.clinerules/skills/`, no
  repo `skills/`). No skill is claimed. Governance documents plus the code were the source of every decision.
- **Tests actually run:** `python -m pytest tests/test_announcement_delivery_reference_contract.py -q` →
  **17 passed**. `python -m pytest tests/test_announcement_delivery_set_null.py --collect-only -q` → **6 collected**
  (not executed). `alembic heads` → one head. `python -m py_compile` on all five files → clean. **No other suite was
  run**, and the PostgreSQL suite was not executed here.
- **Deviations:** one, recorded in §8.1 (reporting the NULL as `null` rather than `""`, the brief's open question).
- **Unresolved:** §8.4–§8.7. **Nothing here is VERIFIED or ACCEPTED.**

## 10. Verification update — CI run 82 executed every test in this report

The statuses in §6 were written before the package reached CI. They are now superseded by this section, which records
what actually ran — **2 December 2026, 02:19 Dhaka**.

| Field | Value |
|---|---|
| Run | **#82** — https://github.com/shomonrobie/amsdp/actions/runs/46736377606 |
| Event / commit | `push`, **`a569ce2`** (this report's commit) |
| Started | **2026-12-01T20:19:20Z** = **2026-12-02 02:19 Dhaka** |
| Conclusion | **success** (frontend job green in 36 s) |
| Backend job | **1780 passed**, 3,752 warnings, 949.79 s (15:49), **no skips** |
| `Apply migrations` step | **success** at 20:19:59Z — `alembic upgrade head` applied **`c9a2f4b8d1e7`** to the CI PostgreSQL 16 service without error |

**The arithmetic that makes it unambiguous.** The last green baseline before this package was **1744 passed** (run 79,
and again in run 81 in the 18:00–24:00 UTC window). The new tests in the tree at `a569ce2` total exactly **36**: 17 in
`test_announcement_delivery_reference_contract.py`, 6 in `test_announcement_delivery_set_null.py`, 10 in
`test_purge_org_contract.py` and 3 in `test_purge_org_assignments.py` (verified by `--collect-only`: 13 for the two
purge modules). 1744 + 36 = **1780**, the total this run reports, with **zero failures and zero skips**. Every one of the
six PostgreSQL behavioural tests therefore executed and passed — including
`test_the_live_catalogue_carries_set_null`, which asserts `confdeltype = 'n'` and a nullable column **read back from the
live catalogue of a database where this migration had just been applied**.

**Revised statuses.**

| Claim | Before run 82 | After run 82 |
|---|---|---|
| The migration applies cleanly to PostgreSQL | UNEXECUTED | **TESTED** (CI `Apply migrations` step, `a569ce2`) |
| `ON DELETE SET NULL` preserves the delivery row | UNEXECUTED | **VERIFIED** — `test_a_delivery_survives_the_deletion_of_its_entry` passed in CI |
| The row survives `purge_org` | UNEXECUTED | **VERIFIED** — `test_purge_org_keeps_the_announcement_record` passed in CI |
| The doctor/assistant 404 with no entry | UNEXECUTED (source only) | **VERIFIED** — `test_the_doctor_gets_the_non_disclosing_404_once_the_entry_is_gone` passed in CI |
| The desk user can still settle the row | UNEXECUTED | **VERIFIED** — `test_a_desk_user_can_still_settle_the_surviving_record` passed in CI |
| The downgrade refuses on a real orphan row | UNEXECUTED | **VERIFIED** — `test_the_downgrade_refuses_while_a_null_reference_exists` passed in CI |
| The live catalogue carries `SET NULL` | UNEXECUTED | **VERIFIED** — `test_the_live_catalogue_carries_set_null` passed in CI |
| Applied to `amsdp` (the development/demo database of record) | NOT APPLIED | **still NOT APPLIED** — deliberately, per approval condition 10 |
| Accepted by the Product Owner | NOT ACCEPTED | **still NOT ACCEPTED** |

**So: O-MP33-7 is IMPLEMENTED · TESTED · VERIFIED · NOT APPLIED · NOT ACCEPTED.** What remains open is not evidence —
it is **authority**: applying the migration to `amsdp` (or to any other long-lived database) is a separate decision that
needs its own approval, its own `alembic current` before and after, and a backup per the deployment runbook. CI's
PostgreSQL is disposable and proves the migration *works*; it does not authorise applying it anywhere else.

**A second package was verified by the same run.** O-MP33-6's behavioural half — the three PostgreSQL tests added in
`ad76da4` — had never executed anywhere either. They are part of the same 36, so run 82's zero skips means they ran and
passed too. That closes O-MP33-6's evidence gap as well; it does not make MP-33 ACCEPTED.




**Not touched, by design:** `backend/tests/amsdp_test_support.py` (and therefore `purge_org`), every fixture, both
existing indexes, `organization_id`, `call_event_id` and its `UNIQUE` constraint, the claim SQL, the audit actions, the
frontend, and any retention policy.

---

## 11. Product Owner decisions, and the application this report now has to account for (2 December 2026)

**Decision 1 — acceptance.** The Product Owner accepted O-MP33-7 on the documented implementation and CI evidence.
Recorded grades: **IMPLEMENTED · TESTED · VERIFIED · ACCEPTED**. `APPLIED` was named separately, and the owner said in
terms that acceptance must not imply the migration had been applied.

**Decision 2 — application.** The owner authorised applying **`c9a2f4b8d1e7` to the existing Ubuntu-hosted `amsdp`**
development/demo database under ten safeguards, terminating with "Stop and report if the live schema differs unexpectedly
or any preflight check fails" and "Do not perform a downgrade."

It was executed on 2 December 2026 and it succeeded. The full evidence — every safeguard answered individually, the
backup digest, the before/after catalogue, the rolled-back behavioural probe, the smoke tests, the preserved row counts,
and the host divergences that were reported instead of repaired — is in
`docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md`.

**Statuses after this section** — §6, §10 and the table above stand as the record of earlier moments and are not edited:

| Dimension | Before §11 | Now |
|---|---|---|
| Implementation | IMPLEMENTED | IMPLEMENTED |
| Tests | TESTED | TESTED (unchanged: 17 contract + 6 behavioural, the latter in CI) |
| CI verification | VERIFIED (run 82) | VERIFIED (run 82) |
| Product Owner acceptance | NOT ACCEPTED | **ACCEPTED** — 2 December 2026 |
| Applied to `amsdp` | NOT APPLIED | **APPLIED** — revision `c9a2f4b8d1e7`, live |
| Runtime verification on `amsdp` | none | **VERIFIED** — §6/§7/§8/§9 of the deployment record |
| Production readiness | not claimed | **still not claimed** |

**One code change was made after the application, and it is comment-only.** The migration's module docstring said the
owner's approval "covers *implementing* it, not applying it to the Ubuntu host". That sentence was true when written and
is now false. Because the revision is already applied and its identity must not move, the file was **not rewritten**: a
dated status note was appended to the docstring, the original text was left in place, and no DDL was touched.
`python -m py_compile` on the file exits `0`, and the 17 contract tests still pass (`17 passed in 2.69s`).

**What this report still does not claim.** No production deployment, no production readiness, and no claim that the
running Ubuntu images carry this code — they do not; they predate `f8672ff` and are forward-compatible with the schema,
which is why the smoke tests were meaningful and also why they proved the *old* code against the *new* schema.

<!-- §11 appended 2026-12-02. §1–§10 preserved unedited. -->
