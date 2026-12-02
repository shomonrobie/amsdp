# AMSDP O-MP33-7 — Announcement Delivery Records, the Queue-Entry Reference, and the Retention Decision

**Version 1.0 — 1 December 2026**
**Status: APPROVED IN PRINCIPLE by the Product Owner on 1 December 2026, IMPLEMENTED as code and migration (§14) and
VERIFIED by CI run 82 (§15) — NOT APPLIED to `amsdp` and NOT ACCEPTED. O-MP33-7 remains OPEN on authority, not on
evidence.**
**Author:** Cline (agent). **Supersedes:** nothing; this is the first document on the subject.

---

## 1. The question, and the direction it has to answer to

The Product Owner's direction of 1 December 2026, recorded verbatim in substance:

1. `queue_announcement_deliveries` is to be **preserved as historical operational record**.
2. **No `ON DELETE CASCADE`**, and no deletion of delivery rows as part of organisation or queue-entry cleanup.
3. Investigate whether `queue_entry_id` can safely become **nullable with `ON DELETE SET NULL`**, considering
   schema constraints and indexes, whether the record keeps enough historical context, organisation ownership and
   purge behaviour, audit/privacy/retention, and existing queries and test expectations.
4. Present the design for approval **before** any schema, migration or cleanup change. **O-MP33-7 stays OPEN.**

This brief answers that with a recommendation and the migration it would require. It changes no code, creates no
migration, and alters no cleanup behaviour.

## 2. The defect being solved — measured, not assumed

| Fact | Evidence read in this session |
|---|---|
| `queue_entry_id` is `NOT NULL` with a plain foreign key, no cascading rule | `backend/common/models.py:1033`; `backend/alembic/versions/a7c3f19d2b64_add_queue_announcement_deliveries.py:61` and `:82` |
| Rows are never deleted, by design and by policy | `models.py:1022–1024` (“Rows are never deleted: they are the audit counterpart…”); migration docstring `:32–33` |
| The suite's shared purge **deletes queue entries** and never touches deliveries | `backend/tests/amsdp_test_support.py:357–359` (inside `purge_org`) |
| So any module that announces **and** purges meets the foreign key | `queue_announcement_deliveries_queue_entry_id_fkey`, `NO ACTION` → violation, not cascade |
| Today no module does both, which is why the suite is green | `backend/queuing/tests/test_queue.py:109–118` clears deliveries *globally* before entries in an autouse fixture — a test-local workaround, not a contract |
| No **production** code path deletes a queue entry | recursive scan of `backend/` excluding `tests/`: the only `query(...).delete()` sites are `common/login_throttle.py:138,168,187`, `doctor/profile.py:413`, `identity/routes.py:252,280`, `queuing/displays.py:338` |

**The blast radius today is the test harness; the constraint is still wrong** for a table that must outlive the row
it refers to. That combination — latent, real, and unfixable by deleting records — is exactly what O-MP33-7 records.

## 3. Recommendation

**Option A — make `queue_entry_id` nullable and give the foreign key `ON DELETE SET NULL`. Recommended.**

| Option | What it does | Verdict |
|---|---|---|
| **A. Nullable + `ON DELETE SET NULL`** | The delivery survives; the reference is cleared when the entry is purged | **Recommended** — preserves the record (direction 1), deletes nothing (direction 2), and removes the landmine |
| B. Keep `NOT NULL`, document “announcements and `purge_org` never mix” | No change at all | Rejected: encodes a process rule in a comment, leaves the FK to fail in a future module, and makes an independent test module's correctness depend on another module's fixture |
| C. Keep `NOT NULL`, purge deliveries in `purge_org` | Cleanup deletes records | Rejected by direction 2 |
| D. `ON DELETE CASCADE` | Purge silently destroys announcement history | Rejected by directions 1 and 2 |

The decisive point is not convenience. It is that **the record's identity does not live in the foreign key** (§5), so
the reference can be cleared without losing the fact the record exists to preserve.


## 4. Criterion 1 — existing schema constraints and indexes

- **One constraint depends on the column**: the foreign key to `queue_entries.id` (`a7c3f19d2b64:82`). It carries no
  explicit name in the creating migration, so its live name is Postgres's default,
  `queue_announcement_deliveries_queue_entry_id_fkey`. **The migration must look the name up from the inspector, not
  assume it** — the default name is a convention, not a contract.
- **Nothing else does.** No unique, check or primary key involves `queue_entry_id`. The claim mechanism is
  `call_event_id UNIQUE` (`models.py:1034`, `a7c3f19d2b64:83–84`), which this change does not touch.
- **`idx_queue_announcement_entry` stays sound.** A Postgres B-tree omits entries whose key is entirely NULL, so rows
  whose reference was cleared add no dead index entries and cost nothing to maintain. Keep the index as it is;
  converting it to a partial index (`WHERE queue_entry_id IS NOT NULL`) would be premature micro-optimisation of a
  table that gains one nullable row per purged announcement. No index change is proposed.
- **Postgres cannot alter a constraint's delete rule in place.** The revision must `DROP CONSTRAINT` and `ADD
  CONSTRAINT` with `ondelete='SET NULL'`, and must drop the `NOT NULL` before any row-level delete can succeed. Both
  are DDL-only: no table rewrite, no data change.
- **Two guard conditions are available from the catalogue**, which is what makes the revision idempotent:
  `pg_constraint.confdeltype` is `'a'` (`NO ACTION`) today and `'n'` (`SET NULL`) after the change — so “already
  applied” is a read, not an assumption; and `attnotnull` on `pg_attribute` says whether the `NOT NULL` still stands.

## 5. Criterion 2 — does the delivery retain sufficient historical context after the reference is cleared?

**Yes, because the queue-entry identity is duplicated inside the record itself.**

`call_event_id` is server-generated as **`qce:<entry id>:<history index>`** (`backend/queuing/events.py:23`, produced
by `current_call_event`, `:98–115`). After `SET NULL`, the delivery row still says *which entry, and which call on
it*, in a column that is `UNIQUE` and indexed. The foreign key was always a convenience join; it was never the
record's identity.

Everything that makes the row a historical operational record survives untouched:

| Column | After `SET NULL` |
|---|---|
| `organization_id` / `branch_id` | unchanged — the row stays owned and scoped |
| `call_event_id` | unchanged — carries `qce:<entry id>:<index>` |
| `language`, `voice_pack_id`, `voice_pack_version`, `transport` | unchanged — *what* was spoken and how |
| `requested_by`, `requested_by_role`, `requested_at` | unchanged — *who* asked, *when*, in what role |
| `status`, `outcome_at`, `outcome_reason` | unchanged — *whether it was heard* |
| `queue_entry_id` | `NULL` once the entry is gone |

**What is actually lost** is one thing only: the database's guarantee that the referenced entry row still exists. That
guarantee is precisely what a preserved-record table cannot have. What stays answerable after a purge: which call,
on which entry (from `call_event_id`), in which organisation and branch, in which language and voice pack version,
over which transport, requested by whom and when, and whether the audio completed, failed, was blocked, interrupted
or skipped, with a reason and a timestamp.

## 6. Criterion 3 — organisation ownership and purge behaviour

- **Ownership does not depend on the entry.** `organization_id` is `NOT NULL` and untouched; tenant scoping of the
  outcome endpoint filters on `delivery.organization_id` (`announcements.py:182`), never on the entry. The
  `idx_queue_announcement_org_time` index (`organization_id`, `requested_at`) continues to serve per-organisation,
  per-period reporting with no change.
- **Purge becomes correct instead of blocked.** With `SET NULL`, `purge_org`'s existing entry delete
  (`amsdp_test_support.py:357–359`) succeeds and leaves the announcement history of that organisation intact and
  org-scoped — which is the operational meaning of “preserve as historical operational records”. No cleanup code has
  to learn about announcements at all; that is the point of putting the rule in the schema rather than in a helper.
- **No cross-tenant effect is introduced.** The column takes part in no authorisation decision (§8), so clearing it
  cannot widen or narrow a scope. A purged organisation's deliveries stay invisible to every other tenant because
  `organization_id` still governs.

## 7. Criterion 4 — audit, privacy and data-retention requirements

- **The table stores no patient data.** “It stores no patient, doctor, phone or clinical data: identifiers only”
  (`announcements.py:35–36`). The queue entry is its *only* route to a patient, so clearing the reference when the
  entry is purged makes the preserved record **less** identifying, not more.
- **The audit trail is independent and stays append-only.** `audit_events` already records `queue_entry_id` in the
  `after` payload and `call_event_id` as `target_id` (`announcements.py:204–218`, `:290–301`). Neither this proposal
  nor any later step touches it; `.clinerules` §3 forbids rewriting the audit trail, and nothing here proposes to.
- **No retention job is proposed, and one is forbidden by the rules.** Business Rules **§39.8** (Part IX, *Expiry
  and suspension*, `docs/product/AMSDP_Business_Rules_V1.0.md:914–916`): “Permanent deletion/retention periods follow
  a separately configured legal/product retention policy. **Until one exists, retain data securely and do not
  automatically purge it.**” `SET NULL` relaxes a *reference*; it deletes no record.
- **Business Rules §41.2–41.3** (Part X, *Data minimization*, `:948–950`): do not collect unnecessary clinical,
  financial or identity data; do not expose patient personal data on public displays. The table complies before and
  after, and the change strictly reduces what a surviving row points at.
- **Consequence to accept explicitly**: a delivery row may outlive its queue entry. That is the intended behaviour of
  a preserved operational record, and it is why §5 carries the weight it does.

## 8. Criterion 5 — existing application queries and test expectations

Every reader of the column, found by recursive search of `backend/` and `frontend/`:

| Reader | What it does | Effect of `NULL` |
|---|---|---|
| `queuing/announcements.py:151` (`_delivery_view`) | returns the field in the claim/outcome JSON | emits `null`; the frontend never reads it |
| `queuing/announcements.py:185–192` | for `doctor`/`assistant`, loads the entry to check doctor scope | entry not found → **404** (non-disclosing), the same answer the code already gives for a missing entry |
| `queuing/announcements.py:213`, `:296` | writes `queue_entry_id` into the audit payload at claim/outcome time | unaffected — written while the entry exists |
| `queuing/tests/test_queue.py:1598–1608` | reads `r.queue_entry_id` inside a test that still owns the entry | unaffected |
| `frontend/lib/announcements/delivery.js:76–81`, `call-announcer.js:132–186` | use `delivery_id`, `status`, `reason` only | none |

- **No join, report, dashboard, export or notification path reads the column.** `common/notifications/outbox.py:68,99`
  and `models.py:1312` are a different column on a different table.
- **One behaviour edge, to be documented when the change is implemented**: if an entry is purged while a delivery is
  still `requested`, a doctor or assistant can no longer settle it — the entry lookup yields nothing and the endpoint
  answers 404, which is already its answer for an unresolvable entry and discloses nothing. A manager or receptionist
  can still settle it, and the audit row records `queue_entry_id: null`. This is a test-harness scenario today; no
  product flow purges entries.
- **JSON shape**: `_delivery_view` would emit `"queue_entry_id": null`. Normalising it to `""` (like `reason`) would
  be consistent, but it is a response change and is therefore **proposed, not performed** — it can ride with the
  migration once approved.
- **Tests expecting a populated field are safe**: the delivery assertions in `test_queue.py` (sixteen calls to
  `_deliveries`, `:1731–1955`) all read it while the entry still exists, so a nullable column changes none of them.


## 9. The migration this would require — described, not created

**One** new revision, forward-only and idempotent, recording `down_revision = 'b8e4c1a7d930'` (the single head:
`a9c4e1f7b2d8` is a merge revision that consumes `f8a2b3c4d5e6`, so the chain is single-headed). The implementing
task must confirm that with `alembic heads` against the target database first, and reparent if a newer head exists —
the two-head incident in `a7c3f19d2b64`'s own docstring is the precedent for checking.

Five guarded steps, all DDL, no data change:

1. **Read the catalogue**: the foreign key whose `constrained_columns == ['queue_entry_id']` (name discovered, never
   assumed), its `confdeltype`, and `attnotnull` for the column.
2. **Drop `NOT NULL`** only if `attnotnull` is still true.
3. **Drop the existing foreign key** only if `confdeltype` is not `'n'`.
4. **Add the foreign key** back on the same column, `references queue_entries(id)`, `ondelete='SET NULL'`, with the
   explicit name `queue_announcement_deliveries_queue_entry_id_fkey`.
5. **Touch nothing else**: no index change, no row update, no backfill, no delete. Existing rows keep their non-null
   value; only future entry deletions null the reference.

**Model change** in the same package: `models.py:1033` becomes
`Column(String, ForeignKey("queue_entries.id", ondelete="SET NULL"), nullable=True)`. Without it the ORM's declared
schema and the database would disagree, and the next autogenerate diff would try to undo the migration.

**Downgrade policy.** The change is reversible in schema terms (drop FK, re-add `NO ACTION`, `SET NOT NULL`) but
**irreversible in data terms once any row is NULL** — restoring `NOT NULL` would require inventing a reference. The
revision should therefore refuse with a clear message when
`SELECT count(*) FROM queue_announcement_deliveries WHERE queue_entry_id IS NULL` is non-zero, and otherwise reverse
cleanly. This matches the project's forward-only stance: no silent backfill, no guessed data.

**Post-deploy verification** (read-only, one query): the constraint exists with `confdeltype = 'n'`, the column is
nullable, and existing rows are non-null — `count(*) WHERE queue_entry_id IS NULL` returns the pre-migration value
(0 today). The deployment-parity gate applies unchanged: `alembic heads` must equal `alembic_version` on the target
database, and every image carrying `common/models.py` must be rebuilt (`queuing` is the only runtime writer).

**Behavioural verification belongs to a test database**, not to `amsdp` (`.clinerules` §13.5): one test inserts a
delivery, deletes the entry, and asserts the row survives with `queue_entry_id IS NULL`. The PostgreSQL module
`backend/tests/test_purge_org_assignments.py` is the pattern to copy, and it is already the CI channel for
harness-level database behaviour.

## 10. Alternatives rejected, and why

| Alternative | Why it is not recommended |
|---|---|
| `ON DELETE CASCADE` | Deletes announcement history when an entry is purged — contradicts directions 1 and 2, and destroys the only record of whether a call was announced |
| `purge_org` deletes deliveries first | Same objection, moved into the test helper; also makes the helper the owner of a product retention rule |
| Per-module cleanup in every announcing module | Relocates the trap rather than removing it: correctness would depend on every future module remembering, and a forgotten module fails with a foreign-key error rather than a clear rule |
| Keep `NOT NULL`, forbid announcing + purging | Zero change and the cheapest option today — but it encodes a process constraint in a comment and leaves a live foreign key that fails only in the situation nobody is testing |
| Store the reference as text with no FK | Loses referential integrity for *live* rows, which is the one job the FK does well |

## 11. Risks this creates, and how they are contained

1. **A delivery can outlive its entry.** Contained by §5: `call_event_id` retains the entry id, and `organization_id`
   retains ownership. Any future report wanting entry columns must `LEFT JOIN` — no current query joins at all.
2. **A `requested` row for a purged entry can never be settled by a doctor/assistant.** Contained by answering 404
   (already the code's answer for an unresolvable entry) and by the fact that no product flow deletes entries.
3. **Documentation drift found while reading.** The model docstring cites “the W2 reliability report, section 5.3” for
   retention (`models.py:1024`), but `docs/implementation/QUE-006_W2_RELIABILITY_COMPLETION_REPORT.md` has no §5.3 —
   its §5 is “Refresh design and its trade-offs”. The citation should point at Business Rules **§39.8** and the
   migration docstring instead, whichever way the Product Owner decides. This brief records the defect; it does not
   fix it.


## 12. What this brief does not do

No schema change, no migration file, no model edit, no change to `purge_org`, no change to any fixture, no change to
`announcements.py`, no data touched, nothing deployed. **O-MP33-7 remains OPEN** and moves only on the Product
Owner's decision. The related but separate item **O-MP33-6** (the assignment purge) is already implemented and its
database half is awaiting CI; it is unaffected by this brief.

## 13. Governance and skill compliance

- **Governance applied**: `.clinerules` §1 precedence; §3 non-negotiables (audit append-only, `organization_id` the
  only tenant key, no ad-hoc schema change, no capability claimed without verification); §4 rows for *multi-tenant
  data* and *database schema, migrations, indexes, data integrity*; §7 evidence standard; §11 placement (this is a
  decision document, so `docs/decisions/`, which already holds
  `AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md` and `AMSDP_MP-23_Operational_Reports_Decision_Brief_V1.0.md`);
  §12 reading policy; §13.5 test-database safety.
- **Documents and code opened in this session**: `docs/governance/AMSDP_Docs_Index_V1.0.md`;
  `docs/product/AMSDP_Business_Rules_V1.0.md` (§39.8 at `:914–916`, §41.2–41.3 at `:948–950`);
  `docs/implementation/QUE-006_W2_RELIABILITY_COMPLETION_REPORT.md` (section list);
  `backend/common/models.py` (`QueueEntry`, `QueueAnnouncementDelivery`); `backend/queuing/announcements.py`;
  `backend/queuing/events.py`; `backend/alembic/versions/a7c3f19d2b64_add_queue_announcement_deliveries.py`; the
  full revision chain (21 revisions, one head); `backend/tests/amsdp_test_support.py` (`purge_org`);
  `backend/queuing/tests/test_queue.py` (fixture and delivery assertions); `frontend/lib/announcements/*.js`.
- **Skills**: none installed in this workspace (`.clinerules` §5). This work used the governance documents and the
  code itself; no skill is claimed.
- **Evidence standard**: every claim above is a file path with a line number read in this session. No test was run,
  because the brief changes no executable behaviour; the migration it describes is not written, so nothing here is
  TESTED or VERIFIED and neither is claimed. **Status at the time of writing: PROPOSAL — awaiting approval;
  superseded by §14 (approved in principle and implemented as code, still unverified).**

---

## 14. Product Owner decision (1 December 2026), and what was implemented against it

**Decision, recorded faithfully:** *"I approve Option A in principle: make
`queue_announcement_deliveries.queue_entry_id` nullable and change its foreign-key deletion behaviour to
`ON DELETE SET NULL`. The objective is to preserve announcement delivery history when its associated queue entry is
deleted."* Implementation was authorised, with permission to run permitted tests, and an explicit stop before
applying the migration to the running Ubuntu database.

The ten conditions, each with where it is satisfied and how far it is verified:

| # | Condition | Where it is satisfied | Status |
|---|---|---|---|
| 1 | Preserve `organization_id` as NOT NULL | `models.py:1044` unchanged; the migration never touches it; `test_the_tenant_key_stayed_not_null` | IMPLEMENTED, TESTED (source) |
| 2 | Preserve `call_event_id` and its uniqueness | `models.py:1035` unchanged; the `UNIQUE` constraint is untouched; `test_the_claim_identity_is_unchanged` | IMPLEMENTED, TESTED (source) |
| 3 | Discover the actual FK name from catalogue metadata | `_FK_QUERY` reads `pg_constraint.conname`/`confdeltype` joined through `conkey` (`:126–135`), `_foreign_key` (`:164–186`); `test_the_foreign_key_name_is_discovered_not_assumed` | IMPLEMENTED, TESTED (source) |
| 4 | Guarded Alembic migration + matching ORM change | `alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py` (`down_revision = 'b8e4c1a7d930'`, one head, both steps read the catalogue first); `models.py:1046–1049` | IMPLEMENTED, TESTED (chain), **UNVERIFIED on PostgreSQL** |
| 5 | Downgrade refuses while NULL `queue_entry_id` values exist | `_refuse_if_orphans` (`:195–209`) called first in `downgrade` (`:245`); `test_the_downgrade_refuses_before_it_changes_anything` | IMPLEMENTED, TESTED (source), behavioural **UNEXECUTED** |
| 6 | No automatic retention or deletion mechanism | no data statement (`op.execute` absent) and no delete/purge call; `test_no_retention_or_deletion_path_was_added`, `test_no_module_deletes_delivery_rows` | HELD, TESTED (source) |
| 7 | Correct the W2 §5.3 reference to Business Rules §39.8 | `models.py:1024–1025` cites **§39.8**; `test_the_retention_reference_points_at_the_business_rules` | FIXED, TESTED (source) |
| 8 | Verify all affected readers and the doctor/assistant 404 | `announcements.py:155–158` (a NULL is reported as `null`, not `""`), `:200–210` (no entry ⇒ the same non-disclosing 404); behavioural proof `test_the_doctor_gets_the_non_disclosing_404_once_the_entry_is_gone` | IMPLEMENTED, TESTED (source), behavioural **UNEXECUTED** |
| 9 | Behavioural tests on a **disposable** PostgreSQL database | `backend/tests/test_announcement_delivery_set_null.py` — six tests, a throwaway organization each, reference rows kept because `audit_events` needs them | **UNEXECUTED** here; runs on CI |
| 10 | Do not run the migration against `amsdp` or deploy it without separate approval | no `alembic upgrade` was run at all; `alembic heads` is offline; nothing was sent to the Ubuntu host | HELD |

**What changed, and nothing else** (sizes measured after the edits):

- `backend/alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py` — **11,673 B / 256 lines**, new.
- `backend/common/models.py` — the column (`:1046–1049`) and the docstring (`:1024–1037`, which now also records what
  a NULL reference means).
- `backend/queuing/announcements.py` — the module docstring (`:37–43`), the `_delivery_view` note (`:155–158`) and the
  explicit `None`-safe doctor/assistant guard (`:200–210`). No route, permission, audit action or response field was
  added or removed.
- `backend/tests/test_announcement_delivery_reference_contract.py` — **11,084 B / 245 lines**, 17 source/schema tests,
  all passing on the workstation.
- `backend/tests/test_announcement_delivery_set_null.py` — **12,281 B / 275 lines**, 6 PostgreSQL tests, unexecuted here.
- **No** change to `tests/amsdp_test_support.py`, any fixture, the indexes, `organization_id`, `call_event_id`, the
  claim SQL, the retention policy or the frontend.

**Decisions taken inside the approval (agent, stated rather than assumed).**

1. **`queue_entry_id` is reported as `null`, not normalised to `""`.** This brief left that open. `null` says "the
   entry is gone"; `""` would conflate that with "no id was ever recorded". Nothing reads the field, so no consumed
   behaviour changes, and the choice is pinned by a test.
2. **The claim path is unchanged.** It still writes a real `queue_entry_id` (`announcements.py:282`); only a *later*
   entry deletion can produce a NULL.
3. **`idx_queue_announcement_entry` stays.** A PostgreSQL B-tree already omits all-NULL keys, and dropping it would
   remove a lookup the live rows use.
4. **The behavioural tests keep reference rows** (organization, branch, doctor, staff users) instead of deleting them,
   because `audit_events` references them and the trail is append-only.

**Status, in the §7 vocabulary of the evidence standard.**

- **IMPLEMENTED** — the migration, the model column, the reader guard, the contract tests and the behavioural tests all
  exist and are reachable in this tree.
- **TESTED** — the 17 contract tests pass on the workstation (`17 passed`). The chain resolves to exactly one head,
  `c9a2f4b8d1e7`, from two independent artefacts: `alembic heads`, and
  `scripts/que-006-w3-voice-config/check_migration_graph.py` reporting 22 revisions with one head.
- **UNEXECUTED** — the six PostgreSQL behavioural tests. No disposable database is reachable from this workstation and
  `.clinerules` §13.5 forbids pointing them at `amsdp`/`amsdp_demo`; they run on CI, which owns a disposable
  PostgreSQL service and applies `alembic upgrade head` before pytest.
- **NOT VERIFIED**, **NOT ACCEPTED** and **NOT APPLIED** to any database — the migration has never executed anywhere.
  **O-MP33-7 stays OPEN** until a CI run is green *and* a live catalogue read confirms `confdeltype = 'n'` with
  `attnotnull = false` on a database where it was deliberately applied.

**What this still does not do.** It creates no retention policy (BR §39.8 remains the rule: nothing is purged
automatically), it re-points no product behaviour, and it does not close MP-33 — O-MP33-4's window run and O-MP33-6's
CI half are still the open items.

## 15. Verification update — CI run 82 (2 December 2026, 02:19 Dhaka)

Run **#82** (https://github.com/shomonrobie/amsdp/actions/runs/46736377606) on **`a569ce2`**, a `push` event begun
**2026-12-01T20:19:20Z**, concluded **success**: its `Apply migrations` step applied **`c9a2f4b8d1e7`** to the CI
PostgreSQL 16 service at 20:19:59Z, and the backend job reported **1780 passed with no skips**.

That total is the arithmetic of the evidence: the previous green baseline was **1744**, and the package adds exactly
**36** tests (17 contract + 6 PostgreSQL behavioural in this decision's modules, 13 in the two `purge_org` modules), so
every new test executed and passed — including `test_the_live_catalogue_carries_set_null`, which reads `confdeltype =
'n'` and a nullable column back from the catalogue of the database the migration had just been applied to.

**Revised statuses** (§14's table stands as the record of the moment it was written; this supersedes its verifications):

- Conditions **1, 2, 3, 6, 7** — unchanged: satisfied and TESTED.
- Conditions **4, 5, 8** — now **VERIFIED** in CI, not merely TESTED at source: the migration applies, the downgrade
  refuses on a real orphan row, and the doctor/assistant 404 with no entry is observed against a live route and a real
  row (a desk user can still settle it).
- Condition **9** — satisfied: the behavioural tests ran on a **disposable** PostgreSQL database.
- Condition **10** — **still held**: the migration has **not** been applied to `amsdp` or to any long-lived database.

**O-MP33-7 is therefore IMPLEMENTED · TESTED · VERIFIED · NOT APPLIED · NOT ACCEPTED.** The only thing left open is
**authority**: applying this migration to the development/demo database of record — with `alembic current` before and
after and a backup per the runbook — remains a separate decision that needs the Product Owner's explicit approval, and
nothing in this brief or that run grants it.

---

## 16. Product Owner decision (2 December 2026): accepted, then applied — the two are not the same fact

§15 ended by saying the only open thing was authority. The owner supplied it the same day, in two separate decisions,
and kept them separate on purpose.

**Decision 1 — acceptance.** O-MP33-7 is **ACCEPTED** on the documented implementation and CI evidence. The recorded
grades are **IMPLEMENTED · TESTED · VERIFIED · ACCEPTED**, and the owner instructed that **`APPLIED` remain a separate
status** — acceptance must not be read as "the migration has been applied".

**Decision 2 — authorisation to apply.** Applied to the Ubuntu-hosted `amsdp` development/demo database under ten
safeguards: confirm branch/clean tree/synchronised remote; create **and verify** a fresh backup; confirm the current
revision is `b8e4c1a7d930`; inspect the live foreign key and column nullability; apply **only** `c9a2f4b8d1e7`; verify
the new revision and `ON DELETE SET NULL` in PostgreSQL; run non-destructive application smoke tests; preserve all
existing synthetic data; no reset, reseed, drop or unrelated change; stop and report on any unexpected schema or failed
preflight. No downgrade.

**Outcome, recorded rather than asserted:** the run was executed on **2 December 2026** and every safeguard was met.
Live revision `b8e4c1a7d930 → c9a2f4b8d1e7`; `attnotnull = f`; `confdeltype = 'n'`; four indexes unchanged; the two
sibling foreign keys still `'a'`; a second `upgrade` was a no-op; row counts identical (421 / 2 963 / 12); the delete rule
was exercised on the live database inside a **rolled-back** transaction and left the delivery row with
`queue_entry_id IS NULL` and `call_event_id = qce:qe_om33_probe:0`; 8/8 services ready, three protected GETs `401`, no
error in the logs, no container restarted. Evidence:
`docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md`.

**What the brief's §12 ("what this brief does not do") still holds.** This document never wrote the migration and never
applied it; §14 records the implementation decision, §15 the CI evidence, §16 the acceptance and the application. The
brief remains a design record, and no migration, schema object or row was changed by it.

<!-- §16 appended 2026-12-02. §1–§15 preserved unedited. -->



